from PIL import Image, ImageOps
from pathlib import Path


def load_image(image_path: str) -> Image.Image:
    """
    Load a single invoice image with EXIF orientation normalized.
    """
    img = Image.open(image_path)
    img = ImageOps.exif_transpose(img)  # 🔑 THIS LINE FIXES EVERYTHING
    img = img.convert("RGB")
    return img


def list_images(directory: str):
    """
    List all image files in a directory.
    """
    exts = {".png", ".jpg", ".jpeg"}
    return sorted(
        p for p in Path(directory).iterdir()
        if p.suffix.lower() in exts
    )
