"""
Batch-standardize all images inside dataset/{ai_glitches,unusual_semantics,control_street}
to square 512x512 RGB PNGs so there are no resolution or aspect-ratio clues for bots.

Usage:
    python scripts/standardize_images.py
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageOps

DATASET_DIR = Path(__file__).resolve().parent.parent / "dataset"
CATEGORIES = ["ai_glitches", "unusual_semantics", "control_street"]
EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def main() -> None:
    count = 0
    for cat in CATEGORIES:
        folder = DATASET_DIR / cat
        if not folder.exists():
            continue
        for img_path in sorted(folder.iterdir()):
            if img_path.suffix.lower() not in EXTS:
                continue
            with Image.open(img_path) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                if im.size != (512, 512) or img_path.suffix.lower() != ".png":
                    im_sq = ImageOps.fit(im, (512, 512), method=Image.Resampling.LANCZOS)
                    out_path = img_path.with_suffix(".png")
                    im_sq.save(out_path, format="PNG", optimize=True)
                    if out_path != img_path:
                        img_path.unlink()
                    count += 1
    print(f"Standardized {count} image(s) to 512x512 PNG.")


if __name__ == "__main__":
    main()
