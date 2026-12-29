"""
Analyze real Pilot Test responses (test_mode == 'pilot') from results/human_trials.csv
(or from an optional CSV path / folder of downloaded participant CSVs).

Usage:
    python scripts/analyze_pilot.py
    python scripts/analyze_pilot.py path/to/pilot_results.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CSV = BASE_DIR / "results" / "human_trials.csv"
CLARITY_THRESHOLD = 3.5


def load_pilot_dataframe(target: Path) -> pd.DataFrame:
    if target.is_dir():
        files = sorted(target.glob("*.csv"))
        if not files:
            return pd.DataFrame()
        df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    elif target.exists() and target.stat().st_size > 0:
        df = pd.read_csv(target)
    else:
        return pd.DataFrame()

    if "test_mode" in df.columns:
        df = df[df["test_mode"].astype(str).str.lower() == "pilot"].copy()
    return df


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV
    df = load_pilot_dataframe(target)

    if df.empty:
        print(f"No pilot-test rows (test_mode='pilot') found in: {target}")
        print("Ask 3 peers to complete the Streamlit app in Pilot Test Mode, then re-run this script.")
        return

    df["is_pass"] = df["is_pass"].astype(str).str.lower().isin(["true", "1"])
    df["pilot_clarity_rating"] = pd.to_numeric(df["pilot_clarity_rating"], errors="coerce")

    print(f"Pilot Sessions Found: {df['session_id'].nunique()} | Total Pilot Trials: {len(df)}")
    print("-" * 78)

    summary = (
        df.groupby(["challenge_id", "category"], as_index=False)
        .agg(
            n=("is_pass", "count"),
            pass_rate_pct=("is_pass", lambda s: round(s.mean() * 100, 1)),
            avg_time_sec=("time_seconds", lambda s: round(s.mean(), 2)),
            avg_clarity=("pilot_clarity_rating", lambda s: round(s.mean(), 2)),
        )
        .sort_values("challenge_id")
    )
    summary["status"] = summary["avg_clarity"].apply(
        lambda x: "REPLACE (< 3.5)" if pd.notna(x) and x < CLARITY_THRESHOLD else "KEEP"
    )
    print(summary.to_string(index=False))

    flagged = summary[summary["status"] != "KEEP"]
    print("-" * 78)
    if flagged.empty:
        print("Result: All tested puzzles scored >= 3.5/5 clarity and are ready for the main study.")
    else:
        print("Flagged puzzles to review/replace:", ", ".join(flagged["challenge_id"].tolist()))

    comments = df[df["pilot_comment"].notna() & (df["pilot_comment"].astype(str).str.strip() != "")]
    if not comments.empty:
        print("\nPeer Comments:")
        for _, row in comments.iterrows():
            print(f"  [{row['challenge_id']}] (rating={row['pilot_clarity_rating']}) {row['pilot_comment']}")


if __name__ == "__main__":
    main()
