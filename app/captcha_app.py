"""
COMP3000HK Computing Project - Human Usability Testing UI
Title: Testing AI-Generated Images as a New CAPTCHA Against Automated Vision Bots

Features:
- 3x3 image CAPTCHA grid across 3 categories (ai_glitches, unusual_semantics, control_street)
- Randomized challenge order and tile positions to reduce bias
- Automatic completion timer (seconds)
- Anonymous GDPR-compliant CSV logging (no personal data collected)
- Optional Pilot Test mode to collect per-puzzle clarity ratings (for the 3-peer pilot test)
- Built-in Analytics tab for live demos and supervisor stand-up meetings
"""

from __future__ import annotations

import csv
import random
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

# ---------------------------------------------------------------------------
# Paths & Constants
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
METADATA_PATH = DATASET_DIR / "metadata.csv"
RESULTS_DIR = BASE_DIR / "results"
RESULTS_CSV = RESULTS_DIR / "human_trials.csv"

CATEGORY_LABELS = {
    "ai_glitches": "AI Visual Glitches",
    "unusual_semantics": "Unusual Semantic Combinations",
    "control_street": "Control: Traditional Street Objects",
}

CSV_FIELDNAMES = [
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


# ---------------------------------------------------------------------------
# Data Helpers
# ---------------------------------------------------------------------------
@st.cache_data
def load_metadata(path: Path) -> pd.DataFrame:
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


def build_challenges(df: pd.DataFrame) -> list[dict]:
    """Group metadata rows into valid 3x3 (9-tile) challenges."""
    challenges = []
    for challenge_id, group in df.groupby("challenge_id", sort=False):
        if len(group) < 9:
            continue
        tiles = group.head(9).to_dict(orient="records")
        challenges.append(
            {
                "challenge_id": str(challenge_id),
                "category": str(tiles[0]["category"]),
                "challenge_prompt": str(tiles[0]["challenge_prompt"]),
                "has_placeholders": any(t.get("is_placeholder", False) for t in tiles),
                "tiles": tiles,
            }
        )
    return challenges


def append_trial_result(row: dict) -> None:
    """Immediately append a single trial record to CSV to prevent data loss."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    file_exists = RESULTS_CSV.exists() and RESULTS_CSV.stat().st_size > 0
    with RESULTS_CSV.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def load_results() -> pd.DataFrame:
    if not RESULTS_CSV.exists() or RESULTS_CSV.stat().st_size == 0:
        return pd.DataFrame(columns=CSV_FIELDNAMES)
    return pd.read_csv(RESULTS_CSV)


# ---------------------------------------------------------------------------
# Session State Management
# ---------------------------------------------------------------------------
def init_session_state() -> None:
    defaults = {
        "started": False,
        "finished": False,
        "session_id": "",
        "test_mode": "standard",
        "challenges": [],
        "current_idx": 0,
        "trial_start_time": None,
        "session_results": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def start_new_session(challenges: list[dict], test_mode: str) -> None:
    shuffled_challenges = []
    for ch in challenges:
        tiles_copy = list(ch["tiles"])
        random.shuffle(tiles_copy)
        shuffled_challenges.append({**ch, "tiles": tiles_copy})
    random.shuffle(shuffled_challenges)

    st.session_state.started = True
    st.session_state.finished = False
    st.session_state.session_id = str(uuid.uuid4())[:8]
    st.session_state.test_mode = test_mode
    st.session_state.challenges = shuffled_challenges
    st.session_state.current_idx = 0
    st.session_state.trial_start_time = time.perf_counter()
    st.session_state.session_results = []


# ---------------------------------------------------------------------------
# UI Components
# ---------------------------------------------------------------------------
def render_test_tab(challenges: list[dict]) -> None:
    if not challenges:
        st.error(
            "No valid 9-image challenges found in `dataset/metadata.csv`. "
            "Run `python scripts/generate_placeholders.py` or add your dataset images first."
        )
        return

    # 1. Welcome / Consent Screen
    if not st.session_state.started:
        st.subheader("Welcome to the Image CAPTCHA Usability Study")
        st.markdown(
            """
            Thank you for taking part in this COMP3000HK Computing Project experiment.

            **What you will do:**
            - You will see a series of **3×3 image grids**.
            - For each grid, read the prompt carefully and select **all matching images**, then click **Verify & Next**.

            **Privacy & Ethics Notice (GDPR Compliant):**
            - Participation is completely **anonymous and voluntary**.
            - **No personal data** (no name, email address, student ID, or IP address) is collected.
            - Only a random session code, your tile selections, pass/fail accuracy, and completion time (in seconds) are logged to a local CSV file for academic analysis.
            """
        )

        if any(c["has_placeholders"] for c in challenges):
            st.info(
                "Note: Placeholder images are currently loaded for UI testing/demo. "
                "Replace them with your generated AI and control images before running the real experiment."
            )

        test_mode = st.radio(
            "Select testing mode:",
            options=["standard", "pilot"],
            format_func=lambda m: (
                "Standard Experiment (15–20 participants)"
                if m == "standard"
                else "Pilot Test Mode (3 peers — includes puzzle clarity rating)"
            ),
            horizontal=True,
        )

        consent = st.checkbox("I understand that my responses are anonymous and agree to participate.")
        if st.button("Start CAPTCHA Test", type="primary", disabled=not consent):
            start_new_session(challenges, test_mode)
            st.rerun()
        return

    # 2. Completion Screen
    if st.session_state.finished:
        st.success("All challenges completed! Thank you for participating.")
        results_df = pd.DataFrame(st.session_state.session_results)
        if not results_df.empty:
            pass_rate = results_df["is_pass"].mean() * 100
            avg_time = results_df["time_seconds"].mean()
            c1, c2, c3 = st.columns(3)
            c1.metric("Challenges Completed", len(results_df))
            c2.metric("Pass Rate", f"{pass_rate:.1f}%")
            c3.metric("Avg. Completion Time", f"{avg_time:.2f} s")

            st.caption(f"Anonymous Session ID: `{st.session_state.session_id}` (saved to `results/human_trials.csv`)")

        if st.button("Start Another Session"):
            st.session_state.started = False
            st.session_state.finished = False
            st.rerun()
        return

    # 3. Active 3x3 CAPTCHA Trial Screen
    idx = st.session_state.current_idx
    total = len(st.session_state.challenges)
    challenge = st.session_state.challenges[idx]

    if st.session_state.trial_start_time is None:
        st.session_state.trial_start_time = time.perf_counter()

    st.progress((idx) / total, text=f"Challenge {idx + 1} of {total}")

    # Prompt banner
    st.markdown(
        f"""
        <div style="background-color:#1f4e79;color:white;padding:14px 18px;border-radius:8px;margin-bottom:12px;">
            <div style="font-size:13px;opacity:0.85;">CAPTCHA Prompt</div>
            <div style="font-size:20px;font-weight:700;">{challenge['challenge_prompt']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_ids: list[str] = []
    tiles = challenge["tiles"]

    # Render 3x3 grid
    for row_i in range(3):
        cols = st.columns(3)
        for col_i in range(3):
            tile_num = row_i * 3 + col_i
            tile = tiles[tile_num]
            img_path = DATASET_DIR / str(tile["filename"])
            with cols[col_i]:
                if img_path.exists():
                    img = Image.open(img_path)
                    st.image(img, use_container_width=True)
                else:
                    st.warning(f"Missing: {tile['filename']}")
                checked = st.checkbox(
                    f"Select #{tile_num + 1}",
                    key=f"chk_{st.session_state.session_id}_{idx}_{tile['image_id']}",
                )
                if checked:
                    selected_ids.append(str(tile["image_id"]))

    # Optional Pilot Test clarity feedback
    pilot_rating = ""
    pilot_comment = ""
    if st.session_state.test_mode == "pilot":
        st.divider()
        st.markdown("**Pilot Test Feedback (for filtering ambiguous puzzles):**")
        pilot_rating = st.slider(
            "How clear and fair was this puzzle? (1 = Very confusing, 5 = Very clear)",
            min_value=1,
            max_value=5,
            value=4,
            key=f"pilot_rating_{st.session_state.session_id}_{idx}",
        )
        pilot_comment = st.text_input(
            "Optional note (e.g., which image was ambiguous?)",
            key=f"pilot_comment_{st.session_state.session_id}_{idx}",
        )

    st.divider()
    if st.button("Verify & Next", type="primary", use_container_width=True):
        elapsed = round(time.perf_counter() - st.session_state.trial_start_time, 2)
        target_ids = sorted(str(t["image_id"]) for t in tiles if t["is_target"])
        selected_sorted = sorted(selected_ids)
        all_ids = {str(t["image_id"]) for t in tiles}

        is_pass = selected_sorted == target_ids
        selected_set = set(selected_sorted)
        target_set = set(target_ids)
        correct_tiles = len(selected_set & target_set) + len((all_ids - selected_set) & (all_ids - target_set))
        tile_accuracy_pct = round((correct_tiles / 9.0) * 100.0, 1)

        record = {
            "session_id": st.session_state.session_id,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "test_mode": st.session_state.test_mode,
            "trial_index": idx + 1,
            "challenge_id": challenge["challenge_id"],
            "category": challenge["category"],
            "challenge_prompt": challenge["challenge_prompt"],
            "selected_ids": ";".join(selected_sorted),
            "target_ids": ";".join(target_ids),
            "is_pass": is_pass,
            "tile_accuracy_pct": tile_accuracy_pct,
            "time_seconds": elapsed,
            "pilot_clarity_rating": pilot_rating,
            "pilot_comment": pilot_comment,
        }
        append_trial_result(record)
        st.session_state.session_results.append(record)

        if idx + 1 < total:
            st.session_state.current_idx += 1
            st.session_state.trial_start_time = time.perf_counter()
        else:
            st.session_state.finished = True
        st.rerun()


def render_analytics_tab() -> None:
    st.subheader("Experiment Results & Quick Analytics")
    df = load_results()
    if df.empty:
        st.info("No trial records logged yet. Complete a test in the first tab to see live results here.")
        return

    df["is_pass"] = df["is_pass"].astype(str).str.lower().isin(["true", "1"])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Unique Sessions", df["session_id"].nunique())
    c2.metric("Total Trials", len(df))
    c3.metric("Overall Pass Rate", f"{df['is_pass'].mean() * 100:.1f}%")
    c4.metric("Mean Time", f"{df['time_seconds'].mean():.2f} s")

    st.markdown("### Performance by CAPTCHA Category")
    summary = (
        df.groupby("category", as_index=False)
        .agg(
            trials=("is_pass", "count"),
            pass_rate_pct=("is_pass", lambda s: round(s.mean() * 100, 1)),
            avg_tile_accuracy_pct=("tile_accuracy_pct", lambda s: round(s.mean(), 1)),
            avg_time_sec=("time_seconds", lambda s: round(s.mean(), 2)),
        )
    )
    summary["Category Name"] = summary["category"].map(lambda c: CATEGORY_LABELS.get(c, c))
    st.dataframe(
        summary[["Category Name", "trials", "pass_rate_pct", "avg_tile_accuracy_pct", "avg_time_sec"]],
        use_container_width=True,
        hide_index=True,
    )

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Pass Rate (%) by Category**")
        st.bar_chart(summary.set_index("Category Name")["pass_rate_pct"])
    with col_b:
        st.markdown("**Average Completion Time (s) by Category**")
        st.bar_chart(summary.set_index("Category Name")["avg_time_sec"])

    with st.expander("View Raw CSV Log (`results/human_trials.csv`)"):
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="human_trials.csv",
            mime="text/csv",
        )


# ---------------------------------------------------------------------------
# Main App
# ---------------------------------------------------------------------------
def main() -> None:
    st.set_page_config(
        page_title="AI-Image CAPTCHA Usability Test",
        page_icon="🛡️",
        layout="centered",
    )
    init_session_state()

    st.title("🛡️ AI-Generated Image CAPTCHA Study")
    st.caption("COMP3000HK Computing Project — Human Usability & Bot Resistance Evaluation")

    df_meta = load_metadata(METADATA_PATH)
    challenges = build_challenges(df_meta)

    tab_test, tab_analytics = st.tabs(["🧪 CAPTCHA Test UI", "📊 Live Results & Analytics"])
    with tab_test:
        render_test_tab(challenges)
    with tab_analytics:
        render_analytics_tab()


if __name__ == "__main__":
    main()
