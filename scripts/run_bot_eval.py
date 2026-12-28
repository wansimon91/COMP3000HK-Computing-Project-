"""
Run automated CAPTCHA bot evaluations against the dataset (Sprint 5-6).
Supports rate-limit sleep delays and immediate per-trial CSV logging to
results/bot_trials.csv to match the project Risk Assessment plan.

Usage examples:
    python scripts/run_bot_eval.py --solver random
    python scripts/run_bot_eval.py --solver yolo --delay 0
    python scripts/run_bot_eval.py --solver gemini --delay 4.0
"""

from __future__ import annotations

import argparse
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.bot_solvers import (
    BaseBotSolver,
    ClipZeroShotSolver,
    GeminiVisionSolver,
    RandomBaselineSolver,
    YoloV8Solver,
    YoloWorldSolver,
)
from src.captcha_core import (
    BOT_CSV_FIELDNAMES,
    BOT_RESULTS_CSV,
    DATASET_DIR,
    METADATA_PATH,
    append_csv_row,
    build_challenges,
    grade_selection,
    load_metadata,
)


def create_solver(
    solver_name: str,
    model_name: str | None,
    use_vertex: bool = False,
    project: str | None = None,
    location: str = "us-central1",
) -> BaseBotSolver:
    if solver_name == "random":
        return RandomBaselineSolver()
    if solver_name == "yolo":
        return YoloV8Solver(model_name=model_name or "yolov8n.pt")
    if solver_name == "yoloworld":
        return YoloWorldSolver(model_name=model_name or "yolov8s-worldv2.pt")
    if solver_name == "clip":
        return ClipZeroShotSolver(model_name=model_name or "ViT-B-32")
    if solver_name == "gemini":
        return GeminiVisionSolver(
            model_name=model_name or "gemini-2.5-flash",
            use_vertex=use_vertex,
            project=project,
            location=location,
        )
    raise ValueError(f"Unknown solver: {solver_name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate automated vision bots on AI-image CAPTCHAs.")
    parser.add_argument("--solver", choices=["random", "yolo", "yoloworld", "clip", "gemini"], default="random")
    parser.add_argument("--model", default=None, help="Optional model name override.")
    parser.add_argument("--vertex", action="store_true", help="Use Google Cloud Vertex AI with gcloud ADC (no API key needed).")
    parser.add_argument("--project", default=None, help="Google Cloud Project ID (for --vertex mode).")
    parser.add_argument("--location", default="us-central1", help="Vertex AI region (default: us-central1).")
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds to sleep between API calls.")
    parser.add_argument("--include-placeholders", action="store_true", help="Include puzzles with placeholder tiles.")
    args = parser.parse_args()

    df = load_metadata(METADATA_PATH)
    challenges = build_challenges(df, exclude_placeholders=not args.include_placeholders)
    if not challenges:
        print("No eligible 9-tile challenges found.")
        return

    solver = create_solver(
        args.solver,
        args.model,
        use_vertex=args.vertex,
        project=args.project,
        location=args.location,
    )
    run_id = str(uuid.uuid4())[:8]
    print(f"Running solver='{solver.name}' (run_id={run_id}) across {len(challenges)} challenge(s)...")

    passed = 0
    for idx, ch in enumerate(challenges):
        t0 = time.perf_counter()
        selected_ids, raw_resp = solver.solve_challenge(ch, DATASET_DIR)
        latency = round(time.perf_counter() - t0, 2)
        grade = grade_selection(ch["tiles"], selected_ids)
        passed += int(grade.is_pass)

        row = {
            "run_id": run_id,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "bot_model": solver.name,
            "challenge_id": ch["challenge_id"],
            "category": ch["category"],
            "challenge_prompt": ch["challenge_prompt"],
            "selected_ids": ";".join(grade.selected_ids),
            "target_ids": ";".join(grade.target_ids),
            "is_pass": grade.is_pass,
            "tile_accuracy_pct": grade.tile_accuracy_pct,
            "latency_seconds": latency,
            "raw_response": raw_resp,
        }
        append_csv_row(BOT_RESULTS_CSV, BOT_CSV_FIELDNAMES, row)
        print(
            f"  [{ch['challenge_id']}] ({ch['category']}) pass={grade.is_pass} "
            f"tile_acc={grade.tile_accuracy_pct}% latency={latency}s"
        )

        if idx + 1 < len(challenges) and args.delay > 0:
            time.sleep(args.delay)

    print(f"Done. Bot bypass rate: {passed}/{len(challenges)} ({passed / len(challenges) * 100:.1f}%). Saved to {BOT_RESULTS_CSV}")


if __name__ == "__main__":
    main()
