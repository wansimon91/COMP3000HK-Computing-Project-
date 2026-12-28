"""
Core domain logic shared across the Streamlit human testing UI, automated bot
evaluation scripts, and unit tests (keeps grading and dataset rules DRY).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
METADATA_PATH = DATASET_DIR / "metadata.csv"
RESULTS_DIR = BASE_DIR / "results"
HUMAN_RESULTS_CSV = RESULTS_DIR / "human_trials.csv"
BOT_RESULTS_CSV = RESULTS_DIR / "bot_trials.csv"

CATEGORY_LABELS: dict[str, str] = {
    "ai_glitches": "AI Visual Glitches",
    "unusual_semantics": "Unusual Semantic Combinations",
    "control_street": "Control: Traditional Street Objects",
}

HUMAN_CSV_FIELDNAMES: list[str] = [
    "session_id",
    "timestamp_utc",
    "test_mode",
    "trial_index",
    "challenge_id",
    "category",
    "challenge_prompt",
    "selected_ids",
    "target_ids",
    "is_pass",
    "tile_accuracy_pct",
    "time_seconds",
    "pilot_clarity_rating",
    "pilot_comment",
]

BOT_CSV_FIELDNAMES: list[str] = [
    "run_id",
    "timestamp_utc",
    "bot_model",
    "challenge_id",
    "category",
    "challenge_prompt",
    "selected_ids",
    "target_ids",
    "is_pass",
    "tile_accuracy_pct",
    "latency_seconds",
    "raw_response",
]


@dataclass(frozen=True)
class TrialGrade:
    selected_ids: list[str]
    target_ids: list[str]
    is_pass: bool
    tile_accuracy_pct: float


def load_metadata(path: Path = METADATA_PATH) -> pd.DataFrame:
    """Load dataset/metadata.csv with normalised boolean columns."""
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    df["is_target"] = df["is_target"].astype(str).str.strip().str.lower().isin(["true", "1", "yes"])
    if "is_placeholder" in df.columns:
        df["is_placeholder"] = (
            df["is_placeholder"].astype(str).str.strip().str.lower().isin(["true", "1", "yes"])
        )
    else:
        df["is_placeholder"] = False
    return df


def build_challenges(df: pd.DataFrame, exclude_placeholders: bool = False) -> list[dict]:
    """Group metadata rows into valid 3x3 (9-tile) CAPTCHA challenges."""
    if df.empty:
        return []
    challenges: list[dict] = []
    for challenge_id, group in df.groupby("challenge_id", sort=False):
        if len(group) < 9:
            continue
        tiles = group.head(9).to_dict(orient="records")
        has_placeholders = any(bool(t.get("is_placeholder", False)) for t in tiles)
        if exclude_placeholders and has_placeholders:
            continue
        challenges.append(
            {
                "challenge_id": str(challenge_id),
                "category": str(tiles[0]["category"]),
                "challenge_prompt": str(tiles[0]["challenge_prompt"]),
                "has_placeholders": has_placeholders,
                "tiles": tiles,
            }
        )
    return challenges


def grade_selection(tiles: list[dict], selected_ids: list[str]) -> TrialGrade:
    """Grade selected tile IDs against ground-truth target IDs for a 3x3 grid."""
    target_ids = sorted(str(t["image_id"]) for t in tiles if t["is_target"])
    selected_sorted = sorted(str(i) for i in selected_ids)
    all_ids = {str(t["image_id"]) for t in tiles}

    selected_set = set(selected_sorted)
    target_set = set(target_ids)
    correct_tiles = len(selected_set & target_set) + len(
        (all_ids - selected_set) & (all_ids - target_set)
    )
    tile_accuracy_pct = round((correct_tiles / float(len(all_ids) or 9)) * 100.0, 1)

    return TrialGrade(
        selected_ids=selected_sorted,
        target_ids=target_ids,
        is_pass=(selected_sorted == target_ids),
        tile_accuracy_pct=tile_accuracy_pct,
    )


def append_csv_row(csv_path: Path, fieldnames: list[str], row: dict) -> None:
    """Immediately append one record to CSV to prevent data loss on interruption."""
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = csv_path.exists() and csv_path.stat().st_size > 0
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)
