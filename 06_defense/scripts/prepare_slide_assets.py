"""Prepare a slide-only crop without modifying the Stage 1 numbering figure."""

from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "01_structure" / "camphor_numbered.png"
OUTPUT = ROOT / "06_defense" / "assets" / "camphor_numbered_structure.png"


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(SOURCE) as image:
        crop = image.crop((260, 40, 1435, 900))
        crop.save(OUTPUT, format="PNG", optimize=True)
    print(f"Wrote: {OUTPUT}")


if __name__ == "__main__":
    main()
