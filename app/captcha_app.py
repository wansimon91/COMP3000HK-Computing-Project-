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

import random
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.captcha_core import (
    BOT_RESULTS_CSV,
    CATEGORY_LABELS,
    DATASET_DIR,
    HUMAN_CSV_FIELDNAMES,
    HUMAN_RESULTS_CSV,
    METADATA_PATH,
    append_csv_row,
    build_challenges,
    grade_selection,
    load_metadata,
)


# ---------------------------------------------------------------------------
# Data Helpers
# ---------------------------------------------------------------------------
@st.cache_data
def get_cached_metadata(path: Path) -> pd.DataFrame:
    return load_metadata(path)


def load_human_results() -> pd.DataFrame:
    if not HUMAN_RESULTS_CSV.exists() or HUMAN_RESULTS_CSV.stat().st_size == 0:
        return pd.DataFrame(columns=HUMAN_CSV_FIELDNAMES)
    return pd.read_csv(HUMAN_RESULTS_CSV)


def load_bot_results() -> pd.DataFrame:
    if not BOT_RESULTS_CSV.exists() or BOT_RESULTS_CSV.stat().st_size == 0:
        return pd.DataFrame()
    return pd.read_csv(BOT_RESULTS_CSV)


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

        real_challenges = [c for c in challenges if not c["has_placeholders"]]
        placeholder_challenges = [c for c in challenges if c["has_placeholders"]]

        include_incomplete = False
        if placeholder_challenges and real_challenges:
            include_incomplete = st.checkbox(
                f"Include {len(placeholder_challenges)} incomplete puzzle(s) that still contain placeholder tiles (for layout testing)",
                value=False,
            )
            active_challenges = challenges if include_incomplete else real_challenges
            st.caption(f"Ready for this session: {len(active_challenges)} complete 3×3 puzzle(s).")
        else:
            active_challenges = challenges
            if placeholder_challenges:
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
            start_new_session(active_challenges, test_mode)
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

            st.caption(f"Anonymous Session ID: `{st.session_state.session_id}` (logged to `results/human_trials.csv`)")
            st.download_button(
                "Download My Anonymous Result (CSV)",
                data=results_df.to_csv(index=False).encode("utf-8"),
                file_name=f"captcha_result_{st.session_state.test_mode}_{st.session_state.session_id}.csv",
                mime="text/csv",
            )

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
        grade = grade_selection(tiles, selected_ids)

        record = {
            "session_id": st.session_state.session_id,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "test_mode": st.session_state.test_mode,
            "trial_index": idx + 1,
            "challenge_id": challenge["challenge_id"],
            "category": challenge["category"],
            "challenge_prompt": challenge["challenge_prompt"],
            "selected_ids": ";".join(grade.selected_ids),
            "target_ids": ";".join(grade.target_ids),
            "is_pass": grade.is_pass,
            "tile_accuracy_pct": grade.tile_accuracy_pct,
            "time_seconds": elapsed,
            "pilot_clarity_rating": pilot_rating,
            "pilot_comment": pilot_comment,
        }
        append_csv_row(HUMAN_RESULTS_CSV, HUMAN_CSV_FIELDNAMES, record)
        st.session_state.session_results.append(record)

        if idx + 1 < total:
            st.session_state.current_idx += 1
            st.session_state.trial_start_time = time.perf_counter()
        else:
            st.session_state.finished = True
        st.rerun()


def render_analytics_tab() -> None:
    st.subheader("Experiment Results & Quick Analytics")
    df = load_human_results()
    if df.empty:
        st.info("No human trial records logged yet. Complete a test in the first tab to see live results here.")
    else:
        df["is_pass"] = df["is_pass"].astype(str).str.lower().isin(["true", "1"])

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Unique Sessions", df["session_id"].nunique())
        c2.metric("Total Trials", len(df))
        c3.metric("Overall Pass Rate", f"{df['is_pass'].mean() * 100:.1f}%")
        c4.metric("Mean Time", f"{df['time_seconds'].mean():.2f} s")

        st.markdown("### Human Performance by CAPTCHA Category")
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

        with st.expander("Per-Puzzle Breakdown (`challenge_id`)"):
            by_puzzle = (
                df.groupby(["challenge_id", "category"], as_index=False)
                .agg(
                    trials=("is_pass", "count"),
                    pass_rate_pct=("is_pass", lambda s: round(s.mean() * 100, 1)),
                    avg_time_sec=("time_seconds", lambda s: round(s.mean(), 2)),
                )
            )
            st.dataframe(by_puzzle, use_container_width=True, hide_index=True)

        with st.expander("View Raw Human CSV Log (`results/human_trials.csv`)"):
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                "Download Human CSV",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="human_trials.csv",
                mime="text/csv",
            )

    df_bot = load_bot_results()
    if not df_bot.empty:
        st.divider()
        st.markdown("### Automated Bot Evaluation Results (`results/bot_trials.csv`)")
        df_bot["is_pass"] = df_bot["is_pass"].astype(str).str.lower().isin(["true", "1"])
        bot_summary = (
            df_bot.groupby(["bot_model", "category"], as_index=False)
            .agg(
                trials=("is_pass", "count"),
                bypass_rate_pct=("is_pass", lambda s: round(s.mean() * 100, 1)),
                avg_tile_accuracy_pct=("tile_accuracy_pct", lambda s: round(s.mean(), 1)),
                avg_latency_sec=("latency_seconds", lambda s: round(s.mean(), 2)),
            )
        )
        st.dataframe(bot_summary, use_container_width=True, hide_index=True)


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

    df_meta = get_cached_metadata(METADATA_PATH)
    challenges = build_challenges(df_meta, exclude_placeholders=False)

    tab_test, tab_analytics = st.tabs(["🧪 CAPTCHA Test UI", "📊 Live Results & Analytics"])
    with tab_test:
        render_test_tab(challenges)
    with tab_analytics:
        render_analytics_tab()


if __name__ == "__main__":
    main()
