"""Image prep before the model sees anything."""
from __future__ import annotations

import io

from PIL import Image


def downscale(image_bytes: bytes, max_side: int = 1024, quality: int = 85) -> bytes:
    """Return JPEG bytes with the longest side at most max_side."""
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    w, h = img.size
    scale = max_side / max(w, h)
    if scale < 1:
        img = img.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=quality, optimize=True)
    return out.getvalue()
