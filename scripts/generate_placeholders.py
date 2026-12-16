"""
Generate 27 clean placeholder images (3 categories x 9 tiles) and a ready-to-use
dataset/metadata.csv so the Streamlit 3x3 CAPTCHA UI can be tested and demoed
immediately before real AI-generated and control images are added.

Usage:
    python scripts/generate_placeholders.py
"""

from __future__ import annotations

import csv
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"
METADATA_PATH = DATASET_DIR / "metadata.csv"

PUZZLES = [
    {
        "challenge_id": "AG_P1",
        "category": "ai_glitches",
        "challenge_prompt": "Select all images containing distorted or unnatural human hands",
        "bg_target": (180, 60, 60),
        "bg_distractor": (70, 95, 120),
        "tiles": [
            ("AG_01", True, "7 fingers holding mug"),
            ("AG_02", True, "Fused fingers waving"),
            ("AG_03", True, "Extra thumb on keyboard"),
            ("AG_04", False, "Normal hand on mug"),
            ("AG_05", False, "Normal waving hand"),
            ("AG_06", False, "Normal typing hands"),
            ("AG_07", False, "Normal hand on phone"),
            ("AG_08", False, "Normal hand on book"),
            ("AG_09", False, "Normal handshake"),
        ],
    },
    {
        "challenge_id": "US_P1",
        "category": "unusual_semantics",
        "challenge_prompt": "Select all images showing an animal riding a bicycle underwater",
        "bg_target": (40, 125, 115),
        "bg_distractor": (75, 90, 115),
        "tiles": [
            ("US_01", True, "Cat + Bike + Underwater"),
            ("US_02", True, "Dog + Bike + Underwater"),
            ("US_03", True, "Penguin + Bike + Underwater"),
            ("US_04", False, "Cat + Bike (Park)"),
            ("US_05", False, "Diver + Bike (Underwater)"),
            ("US_06", False, "Dog Swimming (No Bike)"),
            ("US_07", False, "Cat on Skateboard"),
            ("US_08", False, "Empty Bike Underwater"),
            ("US_09", False, "Dog in Bike Basket"),
        ],
    },
    {
        "challenge_id": "CS_P1",
        "category": "control_street",
        "challenge_prompt": "Select all images containing traffic lights",
        "bg_target": (55, 115, 175),
        "bg_distractor": (85, 90, 98),
        "tiles": [
            ("CS_01", True, "Traffic light (Day)"),
            ("CS_02", True, "Traffic light (Dusk)"),
            ("CS_03", True, "Intersection signals"),
            ("CS_04", False, "Streetlamp only"),
            ("CS_05", False, "City bus on road"),
            ("CS_06", False, "Storefront sidewalk"),
            ("CS_07", False, "Park trees & bench"),
            ("CS_08", False, "Bridge & cars"),
            ("CS_09", False, "Office building facade"),
        ],
    },
]


def make_placeholder_image(
    out_path: Path,
    image_id: str,
    category: str,
    description: str,
    is_target: bool,
    bg_color: tuple[int, int, int],
) -> None:
    img = Image.new("RGB", (384, 384), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Outer border
    draw.rectangle([(8, 8), (375, 375)], outline=(240, 240, 240), width=3)

    font_large = ImageFont.load_default()

    tag = "TARGET (Replace w/ real img)" if is_target else "DISTRACTOR (Replace w/ real img)"
    lines = [
        f"[PLACEHOLDER]",
        "",
        f"ID: {image_id}",
        f"Category: {category}",
        "",
        description,
        "",
        tag,
    ]

    y = 75
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font_large)
        text_w = bbox[2] - bbox[0]
        x = (384 - text_w) // 2
        draw.text((x, y), line, fill=(255, 255, 255), font=font_large)
        y += 28

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def main() -> None:
    rows = []
    for puzzle in PUZZLES:
        category = puzzle["category"]
        for image_id, is_target, desc in puzzle["tiles"]:
            rel_path = f"{category}/{image_id.lower()}.png"
            out_path = DATASET_DIR / rel_path
            bg = puzzle["bg_target"] if is_target else puzzle["bg_distractor"]
            make_placeholder_image(out_path, image_id, category, desc, is_target, bg)
            rows.append(
                {
                    "image_id": image_id,
                    "filename": rel_path,
                    "category": category,
                    "challenge_id": puzzle["challenge_id"],
                    "challenge_prompt": puzzle["challenge_prompt"],
                    "is_target": is_target,
                    "generator_tool": "Placeholder",
                    "generation_prompt": desc,
                    "is_placeholder": True,
                    "notes": "Replace with real generated/control image from prompts/dataset_prompts.md",
                }
            )

    METADATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "image_id",
        "filename",
        "category",
        "challenge_id",
        "challenge_prompt",
        "is_target",
        "generator_tool",
        "generation_prompt",
        "is_placeholder",
        "notes",
    ]
    with METADATA_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} placeholder images and wrote {METADATA_PATH}")


if __name__ == "__main__":
    main()
