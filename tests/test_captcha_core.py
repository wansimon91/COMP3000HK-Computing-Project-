"""
Automated Verification & Validation (V&V) tests for dataset integrity,
challenge grouping, grading logic, and bot baseline execution.

Run:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.bot_solvers import RandomBaselineSolver
from src.captcha_core import (
    DATASET_DIR,
    METADATA_PATH,
    build_challenges,
    grade_selection,
    load_metadata,
)


class TestCaptchaCoreAndDataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.df = load_metadata(METADATA_PATH)

    def test_metadata_not_empty_and_no_duplicate_ids(self) -> None:
        self.assertFalse(self.df.empty, "dataset/metadata.csv should not be empty")
        self.assertEqual(
            self.df["image_id"].nunique(),
            len(self.df),
            "Duplicate image_id detected in metadata.csv",
        )

    def test_all_metadata_files_exist_on_disk(self) -> None:
        for _, row in self.df.iterrows():
            img_path = DATASET_DIR / str(row["filename"])
            self.assertTrue(img_path.exists(), f"Missing image file: {img_path}")

    def test_challenges_have_nine_tiles_and_targets(self) -> None:
        all_challenges = build_challenges(self.df, exclude_placeholders=False)
        self.assertGreaterEqual(len(all_challenges), 3)
        for ch in all_challenges:
            self.assertEqual(len(ch["tiles"]), 9, f"{ch['challenge_id']} must have 9 tiles")
            targets = [t for t in ch["tiles"] if t["is_target"]]
            self.assertGreaterEqual(len(targets), 1, f"{ch['challenge_id']} has no target tiles")

    def test_exclude_placeholders_filter(self) -> None:
        real_only = build_challenges(self.df, exclude_placeholders=True)
        for ch in real_only:
            self.assertFalse(ch["has_placeholders"])

    def test_grade_selection_exact_and_partial(self) -> None:
        tiles = [{"image_id": f"T{i}", "is_target": (i <= 3)} for i in range(1, 10)]
        perfect = grade_selection(tiles, ["T3", "T1", "T2"])
        self.assertTrue(perfect.is_pass)
        self.assertEqual(perfect.tile_accuracy_pct, 100.0)

        one_miss = grade_selection(tiles, ["T1", "T2"])
        self.assertFalse(one_miss.is_pass)
        self.assertEqual(one_miss.tile_accuracy_pct, 88.9)

    def test_random_baseline_solver_returns_valid_ids(self) -> None:
        challenges = build_challenges(self.df, exclude_placeholders=True)
        solver = RandomBaselineSolver(seed=123, k=3)
        selected, note = solver.solve_challenge(challenges[0], DATASET_DIR)
        valid_ids = {str(t["image_id"]) for t in challenges[0]["tiles"]}
        self.assertEqual(len(selected), 3)
        self.assertTrue(set(selected).issubset(valid_ids))
        self.assertIn("Randomly sampled", note)


if __name__ == "__main__":
    unittest.main()
