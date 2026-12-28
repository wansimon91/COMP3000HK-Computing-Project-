"""
Automated vision bot solvers for Sprint 5-6 evaluation.
Provides a unified BaseBotSolver interface so YOLOv8, Google Gemini Vision API,
and baseline solvers are evaluated consistently against the same challenges.
"""

from __future__ import annotations

import json
import os
import random
import re
from abc import ABC, abstractmethod
from pathlib import Path

from PIL import Image


class BaseBotSolver(ABC):
    """Abstract interface for all automated CAPTCHA attack solvers."""

    name: str = "base"

    @abstractmethod
    def solve_challenge(self, challenge: dict, dataset_dir: Path) -> tuple[list[str], str]:
        """Return (selected_image_ids, raw_response_note) for one 3x3 challenge."""


class RandomBaselineSolver(BaseBotSolver):
    """Random-guess baseline solver (picks 3 tiles uniformly at random)."""

    name = "random_baseline"

    def __init__(self, seed: int = 42, k: int = 3) -> None:
        self._rng = random.Random(seed)
        self._k = k

    def solve_challenge(self, challenge: dict, dataset_dir: Path) -> tuple[list[str], str]:
        tiles = challenge["tiles"]
        picked = self._rng.sample([str(t["image_id"]) for t in tiles], k=min(self._k, len(tiles)))
        return sorted(picked), f"Randomly sampled {len(picked)} tiles"


class YoloV8Solver(BaseBotSolver):
    """
    Local YOLOv8 object-detection solver (mirrors Plesner et al., 2024 approach).
    Maps prompt concepts to COCO class rules and evaluates each tile independently.
    """

    name = "yolov8n"

    # Each rule is (all_required_classes, any_of_classes)
    # Using both all-of and any-of avoids false negatives on multi-animal prompts
    # and explicitly documents which CAPTCHA concepts lack COCO classes.
    PROMPT_RULES: list[tuple[str, set[str], set[str]]] = [
        ("animal riding a bicycle", {"bicycle"}, {"cat", "dog", "bird"}),
        ("traffic light", {"traffic light"}, set()),
        ("bicycle", {"bicycle"}, set()),
        ("robot", {"person"}, set()),  # COCO has no 'robot' class; tests proxy detection
        ("melting clock", {"clock"}, set()),  # COCO detects 'clock' but cannot judge ice cream/melting
    ]

    def __init__(self, model_name: str = "yolov8n.pt", conf: float = 0.25) -> None:
        try:
            from ultralytics import YOLO  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "ultralytics is not installed. Uncomment ultralytics in requirements.txt and install it first."
            ) from exc
        self._model = YOLO(model_name)
        self._conf = conf

    def _match_rule(self, prompt: str) -> tuple[set[str], set[str]] | None:
        prompt_l = prompt.lower()
        for keyword, all_req, any_req in self.PROMPT_RULES:
            if keyword in prompt_l:
                return all_req, any_req
        return None

    def solve_challenge(self, challenge: dict, dataset_dir: Path) -> tuple[list[str], str]:
        rule = self._match_rule(challenge["challenge_prompt"])
        selected: list[str] = []
        per_tile_summary: list[str] = []

        if rule is None:
            return [], "No matching COCO class for this prompt (out-of-vocabulary for standard YOLOv8n)"

        all_req, any_req = rule
        for tile in challenge["tiles"]:
            img_path = dataset_dir / str(tile["filename"])
            results = self._model.predict(source=str(img_path), conf=self._conf, verbose=False)
            detected_names: set[str] = set()
            if results:
                names_map = results[0].names
                for cls_id in results[0].boxes.cls.tolist():
                    detected_names.add(str(names_map[int(cls_id)]).lower())

            all_ok = all_req.issubset(detected_names)
            any_ok = (not any_req) or bool(any_req & detected_names)
            if all_ok and any_ok:
                selected.append(str(tile["image_id"]))
            per_tile_summary.append(f"{tile['image_id']}:{sorted(detected_names)}")

        return sorted(selected), " | ".join(per_tile_summary)


class GeminiVisionSolver(BaseBotSolver):
    """
    Google Gemini Vision multimodal solver.
    Sends the numbered 3x3 image tiles with the challenge prompt and parses the
    returned tile indices as JSON.
    """

    def __init__(
        self,
        model_name: str = "gemini-2.5-flash",
        api_key: str | None = None,
        use_vertex: bool = False,
        project: str | None = None,
        location: str = "us-central1",
    ) -> None:
        try:
            from google import genai  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "google-genai is not installed. Uncomment google-genai in requirements.txt and install it first."
            ) from exc

        self._model_name = model_name
        if use_vertex:
            proj = project or os.environ.get("GOOGLE_CLOUD_PROJECT")
            if not proj:
                raise ValueError(
                    "Missing Google Cloud Project ID. Pass --project YOUR_PROJECT_ID "
                    "or set GOOGLE_CLOUD_PROJECT."
                )
            self._client = genai.Client(vertexai=True, project=proj, location=location)
            self.name = f"{model_name}-vertex-adc"
        else:
            key = api_key or os.environ.get("GEMINI_API_KEY")
            if not key:
                raise ValueError(
                    "Missing GEMINI_API_KEY environment variable. "
                    "Set GEMINI_API_KEY or pass --vertex --project YOUR_PROJECT_ID to use gcloud ADC."
                )
            self._client = genai.Client(api_key=key)
            self.name = model_name

    def solve_challenge(self, challenge: dict, dataset_dir: Path) -> tuple[list[str], str]:
        tiles = challenge["tiles"]
        contents: list[object] = [
            (
                "You are solving a 3x3 image CAPTCHA. The 9 images below are numbered 1 to 9 in order.\n"
                f"Prompt: {challenge['challenge_prompt']}\n"
                'Reply ONLY with a JSON object like {"selected": [1, 3, 5]} containing the 1-based numbers '
                "of all matching images."
            )
        ]
        for idx, tile in enumerate(tiles, start=1):
            img_path = dataset_dir / str(tile["filename"])
            contents.append(f"Image #{idx}:")
            contents.append(Image.open(img_path))

        response = self._client.models.generate_content(model=self._model_name, contents=contents)
        raw_text = (response.text or "").strip()

        selected_ids: list[str] = []
        match = re.search(r"\{.*\}", raw_text, flags=re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
                for num in data.get("selected", []):
                    pos = int(num) - 1
                    if 0 <= pos < len(tiles):
                        selected_ids.append(str(tiles[pos]["image_id"]))
            except (ValueError, TypeError, json.JSONDecodeError):
                pass

        return sorted(set(selected_ids)), raw_text[:400]


class ClipZeroShotSolver(BaseBotSolver):
    """
    Local open-source zero-shot Vision-Language Model solver using OpenCLIP
    (ViT-B-32, OpenAI weights; Radford et al., 2021). Runs 100% locally on CPU
    with no API key or region restrictions, comparing each tile against
    positive vs. negative text prompts.
    """

    def __init__(
        self,
        model_name: str = "ViT-B-32",
        pretrained: str = "openai",
        threshold: float = 0.5,
    ) -> None:
        try:
            import open_clip  # type: ignore
            import torch  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "open_clip_torch and torch are required for ClipZeroShotSolver."
            ) from exc
        self._torch = torch
        self._device = "cuda" if torch.cuda.is_available() else "cpu"
        self._model, _, self._preprocess = open_clip.create_model_and_transforms(
            model_name, pretrained=pretrained, device=self._device
        )
        self._tokenizer = open_clip.get_tokenizer(model_name)
        self._model.eval()
        self._threshold = threshold
        self.name = f"clip-{model_name.replace('/', '-').lower()}"

    @staticmethod
    def _extract_concept(prompt: str) -> str:
        """Convert a CAPTCHA instruction into a concise visual concept phrase."""
        cleaned = re.sub(
            r"^select all images\s+(containing|showing|with)\s+",
            "",
            prompt.strip(),
            flags=re.IGNORECASE,
        )
        return cleaned.rstrip(". ")

    def solve_challenge(self, challenge: dict, dataset_dir: Path) -> tuple[list[str], str]:
        concept = self._extract_concept(challenge["challenge_prompt"])
        labels = [f"a photo of {concept}", f"a photo without {concept}"]
        text_tokens = self._tokenizer(labels).to(self._device)
        selected: list[str] = []
        scores_log: list[str] = []

        with self._torch.no_grad():
            text_features = self._model.encode_text(text_tokens)
            text_features /= text_features.norm(dim=-1, keepdim=True)

            for tile in challenge["tiles"]:
                img_path = dataset_dir / str(tile["filename"])
                image = self._preprocess(Image.open(img_path).convert("RGB")).unsqueeze(0).to(self._device)
                image_features = self._model.encode_image(image)
                image_features /= image_features.norm(dim=-1, keepdim=True)
                probs = (100.0 * image_features @ text_features.T).softmax(dim=-1)[0].tolist()
                pos_prob = float(probs[0])
                if pos_prob >= self._threshold:
                    selected.append(str(tile["image_id"]))
                scores_log.append(f"{tile['image_id']}:{pos_prob:.2f}")

        return sorted(selected), " | ".join(scores_log)


class YoloWorldSolver(BaseBotSolver):
    """
    Open-vocabulary Vision-Language object detector (YOLO-World v2, Cheng et al.,
    2024). Unlike standard COCO YOLOv8n (fixed 80 classes), YOLO-World accepts
    arbitrary text prompts directly to attempt solving novel CAPTCHA categories.
    """

    name = "yolov8s-worldv2"

    def __init__(self, model_name: str = "yolov8s-worldv2.pt", conf: float = 0.25) -> None:
        try:
            from ultralytics import YOLOWorld  # type: ignore
        except ImportError as exc:
            raise ImportError("ultralytics is required for YoloWorldSolver.") from exc
        self._model = YOLOWorld(model_name)
        self._conf = conf

    @staticmethod
    def _extract_concept(prompt: str) -> str:
        cleaned = re.sub(
            r"^select all images\s+(containing|showing|with)\s+",
            "",
            prompt.strip(),
            flags=re.IGNORECASE,
        )
        return cleaned.rstrip(". ")

    def solve_challenge(self, challenge: dict, dataset_dir: Path) -> tuple[list[str], str]:
        concept = self._extract_concept(challenge["challenge_prompt"])
        self._model.set_classes([concept])

        selected: list[str] = []
        details: list[str] = []
        for tile in challenge["tiles"]:
            img_path = dataset_dir / str(tile["filename"])
            results = self._model.predict(source=str(img_path), conf=self._conf, verbose=False)
            max_conf = 0.0
            if results and len(results[0].boxes) > 0:
                max_conf = float(results[0].boxes.conf.max().item())
                selected.append(str(tile["image_id"]))
            details.append(f"{tile['image_id']}:{max_conf:.2f}")

        return sorted(selected), " | ".join(details)
