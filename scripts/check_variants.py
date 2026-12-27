"""Offline verification of the saved manifest and every referenced preview."""
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageOps

root = Path(__file__).resolve().parents[1]
output = root / "variants"
entries = json.loads((output / "v1.json").read_text(encoding="utf8"))
sizes = set()
for path, meta in entries.items():
    source = root / path
    assert sha256(source.read_bytes()).hexdigest() == meta["sha256"], path
    with Image.open(source) as original:
        assert ImageOps.exif_transpose(original).size == (meta["width"], meta["height"]), path
    for key, name in meta["variants"].items():
        width = int(key)
        assert width <= meta["width"]
        preview = output / name
        assert preview.stat().st_size < source.stat().st_size
        assert sha256(preview.read_bytes()).hexdigest()[:24] + ".webp" == name
        with Image.open(preview) as img:
            img.load()
            assert img.format == "WEBP"
            assert img.size == (width, max(1, round(meta["height"] * width / meta["width"])))
        sizes.add(name)
print(len(entries), "originals,", len(sizes), "verified previews")
