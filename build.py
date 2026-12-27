"""Turn items/*.json and photos/ into the small files the website loads.

Phone photos are turned upright, shrunk, and saved without hidden data such as
location. An item with a missing or unreadable photo is skipped, not fatal.
"""
import hashlib, io, json, pathlib, sys

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "_site")
(out / "photos").mkdir(parents=True, exist_ok=True)

items = []
for f in sorted((root / "items").glob("*.json"), reverse=True):  # newest first
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        src = root / "photos" / pathlib.PurePosixPath(d["photo"]).name
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        im.thumbnail((1400, 1400))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=80, optimize=True, progressive=True)
        name = hashlib.sha256(buf.getvalue()).hexdigest()[:16] + ".jpg"
        (out / "photos" / name).write_bytes(buf.getvalue())
        items.append({
            "name": str(d["name"]).strip(),
            "photo": "photos/" + name,
            "price": str(d.get("price") or "").strip(),
            "details": str(d.get("details") or "").strip(),
            "sold": bool(d.get("sold")),
        })
    except Exception as e:
        print(f"::warning::Skipped {f.name}: {type(e).__name__}: {e}")

(out / "decor.json").write_text(json.dumps({"items": items}, ensure_ascii=False), encoding="utf-8")
print(f"{len(items)} item(s) ready")
