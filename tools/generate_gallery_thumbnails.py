import json
from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
GALLERY_DIR = ROOT / "gallery"
THUMBNAILS_DIR = GALLERY_DIR / "thumbs"
MAX_SIZE = (1600, 1600)


def main():
    manifest = json.loads((GALLERY_DIR / "photos.json").read_text(encoding="utf-8"))
    main_image = manifest.get("mainImage")
    images = manifest.get("images")
    if not isinstance(main_image, str) or not isinstance(images, list):
        raise ValueError("gallery/photos.json must contain a mainImage and images list")

    filenames = [main_image, *images]
    THUMBNAILS_DIR.mkdir(parents=True, exist_ok=True)

    for filename in filenames:
        if not isinstance(filename, str) or Path(filename).name != filename:
            raise ValueError(f"Invalid gallery filename: {filename!r}")

        source = GALLERY_DIR / filename
        if not source.is_file():
            raise FileNotFoundError(f"Gallery image not found: {source}")

        thumbnail = THUMBNAILS_DIR / f"{filename}.webp"
        with Image.open(source) as image:
            image = ImageOps.exif_transpose(image)
            image.thumbnail(MAX_SIZE, Image.Resampling.LANCZOS)
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGBA" if "transparency" in image.info else "RGB")
            image.save(thumbnail, format="WEBP", quality=82, method=6)

        original_size = source.stat().st_size
        thumbnail_size = thumbnail.stat().st_size
        print(f"{filename}: {original_size:,} -> {thumbnail_size:,} bytes")


if __name__ == "__main__":
    main()
