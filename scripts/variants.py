"""Build immutable WebP previews for site photos. Never modify originals."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageOps


def generate(root):
    output = root / "variants"
    output.mkdir(exist_ok=True)
    entries = {}
    for group in ("copy", "memos", "picwall"):
        for path in sorted((root / "img" / group).rglob("*")):
            if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
                continue
            if not path.is_file() or path.is_symlink():
                continue
            data = path.read_bytes()
            with Image.open(BytesIO(data)) as src:
                if getattr(src, "is_animated", False):
                    continue
                image = ImageOps.exif_transpose(src)
            widths = (96, 480, 960) if group == "copy" else (480, 960)
            variants = {}
            for width in sorted({min(image.width, n) for n in widths}):
                height = max(1, round(image.height * width / image.width))
                preview = image.resize((width, height), Image.Resampling.LANCZOS)
                buf = BytesIO()
                preview.save(buf, format="WEBP", quality=80, method=4)
                encoded = buf.getvalue()
                if len(encoded) >= len(data):
                    continue
                name = sha256(encoded).hexdigest()[:24] + ".webp"
                target = output / name
                if not target.exists():
                    target.write_bytes(encoded)
                elif target.read_bytes() != encoded:
                    raise ValueError(f"Invalid existing preview: {target}")
                variants[width] = name
            entries[path.relative_to(root).as_posix()] = {
                "width": image.width, "height": image.height,
                "sha256": sha256(data).hexdigest(), "variants": variants,
            }
    manifest = output / "v1.json"
    manifest.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    return entries


if __name__ == "__main__":
    print(len(generate(Path(__file__).resolve().parents[1])), "originals")
