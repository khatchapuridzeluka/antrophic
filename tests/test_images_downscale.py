import io

from PIL import Image

from src.images import downscale


def _jpeg(w: int, h: int) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (w, h), color=(240, 240, 240)).save(buf, format="JPEG")
    return buf.getvalue()


def test_downscale_caps_longest_side_at_1024():
    out = downscale(_jpeg(3000, 2000))
    img = Image.open(io.BytesIO(out))
    assert max(img.size) == 1024
    assert img.format == "JPEG"


def test_downscale_does_not_upscale_small_images():
    out = downscale(_jpeg(400, 300))
    img = Image.open(io.BytesIO(out))
    assert img.size == (400, 300)
