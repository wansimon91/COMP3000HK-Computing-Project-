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
    Maps prompt keywords to COCO class names and checks each tile independently.
    """

    name = "yolov8n"

    PROMPT_TO_COCO: dict[str, set[str]] = {
        "traffic light": {"traffic light"},
        "bicycle": {"bicycle"},
        "animal riding a bicycle": {"bicycle", "cat", "dog", "bird"},
        "robot": {"person"},  # COCO lacks a robot class; illustrates OOD failure
    }

    def __init__(self, model_name: str = "yolov8n.pt", conf: float = 0.25) -> None:
        try:
            from ultralytics import YOLO  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "ultralytics is not installed. Uncomment ultralytics in requirements.txt and install it first."
            ) from exc
        self._model = YOLO(model_name)
        self._conf = conf

    def _required_classes(self, prompt: str) -> set[str]:
        prompt_l = prompt.lower()
        for key, classes in self.PROMPT_TO_COCO.items():
            if key in prompt_l:
                return classes
        return set()

    def solve_challenge(self, challenge: dict, dataset_dir: Path) -> tuple[list[str], str]:
        required = self._required_classes(challenge["challenge_prompt"])
        selected: list[str] = []
        per_tile_summary: list[str] = []

        for tile in challenge["tiles"]:
            img_path = dataset_dir / str(tile["filename"])
            results = self._model.predict(source=str(img_path), conf=self._conf, verbose=False)
            detected_names: set[str] = set()
            if results:
                names_map = results[0].names
                for cls_id in results[0].boxes.cls.tolist():
                    detected_names.add(str(names_map[int(cls_id)]).lower())

            if required and required.issubset(detected_names):
                selected.append(str(tile["image_id"]))
            elif not required and detected_names:
                selected.append(str(tile["image_id"]))
            per_tile_summary.append(f"{tile['image_id']}:{sorted(detected_names)}")

        return sorted(selected), " | ".join(per_tile_summary)


class GeminiVisionSolver(BaseBotSolver):
    """
    Google Gemini Vision multimodal solver.
    Sends the numbered 3x3 image tiles with the challenge prompt and parses the
    returned tile indices as JSON.
    """

    def __init__(self, model_name: str = "gemini-2.5-flash", api_key: str | None = None) -> None:
        try:
            from google import genai  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "google-genai is not installed. Uncomment google-genai in requirements.txt and install it first."
            ) from exc
        key = api_key or os.environ.get("GEMINI_API_KEY")
        if not key:
            raise ValueError("Missing GEMINI_API_KEY environment variable.")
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

        response = self._client.models.generate_content(model=self.name, contents=contents)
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
