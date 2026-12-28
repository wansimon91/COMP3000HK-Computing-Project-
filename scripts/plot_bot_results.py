"""
Generate publication-ready comparison charts from results/bot_trials.csv
saved to docs/bot_comparison_chart.png.

Usage:
    python scripts/plot_bot_results.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
BOT_CSV = BASE_DIR / "results" / "bot_trials.csv"
OUT_PATH = BASE_DIR / "docs" / "bot_comparison_chart.png"

CAT_ORDER = ["control_street", "ai_glitches", "unusual_semantics"]
CAT_LABELS = ["Control:\nStreet Objects", "AI Visual\nGlitches", "Unusual Semantic\nCombinations"]
MODEL_ORDER = ["random_baseline", "yolov8n", "yolov8s-worldv2"]
MODEL_LABELS = {
    "random_baseline": "Random Baseline",
    "yolov8n": "YOLOv8n (COCO-80)",
    "yolov8s-worldv2": "YOLO-World v2 (Open-Vocab VLM)",
}
MODEL_COLORS = {
    "random_baseline": "#9AA5B1",
    "yolov8n": "#2E75B6",
    "yolov8s-worldv2": "#ED7D31",
}


def main() -> None:
    df = pd.read_csv(BOT_CSV)
    df["is_pass"] = df["is_pass"].astype(str).str.lower().isin(["true", "1"])

    models = [m for m in MODEL_ORDER if m in df["bot_model"].unique()]
    x = np.arange(len(CAT_ORDER))
    width = 0.25

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=200)

    # Panel 1: Exact Pass Rate (Bot Bypass Rate %)
    for idx, model in enumerate(models):
        vals = []
        for cat in CAT_ORDER:
            sub = df[(df["bot_model"] == model) & (df["category"] == cat)]
            vals.append(sub["is_pass"].mean() * 100.0 if not sub.empty else 0.0)
        offset = (idx - (len(models) - 1) / 2.0) * width
        bars = ax1.bar(x + offset, vals, width, label=MODEL_LABELS.get(model, model), color=MODEL_COLORS.get(model, "#666666"))
        for b, v in zip(bars, vals):
            ax1.text(b.get_x() + b.get_width() / 2.0, v + 2.0, f"{v:.0f}%", ha="center", va="bottom", fontsize=7.5)

    ax1.set_title("Bot Bypass Rate (%) by Category\n(Lower = Stronger Defense)", fontsize=10.5, fontweight="bold", color="#1F4E79")
    ax1.set_xticks(x)
    ax1.set_xticklabels(CAT_LABELS, fontsize=9)
    ax1.set_ylim(0, 118)
    ax1.set_ylabel("Exact Pass Rate (%)")
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel 2: Mean Tile Accuracy (%)
    for idx, model in enumerate(models):
        vals = []
        for cat in CAT_ORDER:
            sub = df[(df["bot_model"] == model) & (df["category"] == cat)]
            vals.append(sub["tile_accuracy_pct"].mean() if not sub.empty else 0.0)
        offset = (idx - (len(models) - 1) / 2.0) * width
        bars = ax2.bar(x + offset, vals, width, label=MODEL_LABELS.get(model, model), color=MODEL_COLORS.get(model, "#666666"))
        for b, v in zip(bars, vals):
            ax2.text(b.get_x() + b.get_width() / 2.0, v + 1.8, f"{v:.1f}%", ha="center", va="bottom", fontsize=7.2)

    ax2.set_title("Mean Tile Accuracy (%) by Category\n(9 Tiles per 3×3 Grid)", fontsize=10.5, fontweight="bold", color="#1F4E79")
    ax2.set_xticks(x)
    ax2.set_xticklabels(CAT_LABELS, fontsize=9)
    ax2.set_ylim(0, 115)
    ax2.set_ylabel("Mean Tile Accuracy (%)")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=len(models), frameon=False, fontsize=9, bbox_to_anchor=(0.5, 1.02))
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PATH, dpi=200)
    print(f"Saved bot comparison chart to {OUT_PATH}")


if __name__ == "__main__":
    main()
