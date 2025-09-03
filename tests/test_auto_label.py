from app.services.auto_label import AutoLabeler
from PIL import Image

def test_add_label_basic():
    img = Image.new('RGB', (320, 240), color=(120, 140, 160))
    labeler = AutoLabeler()
    out = labeler.add_label(img, 'Hello')
    assert out.size == img.size
    # Ensure some difference (rectangle drawn). Compare pixels.
    diff = sum(1 for a,b in zip(img.getdata(), out.convert('RGB').getdata()) if a != b)
    assert diff > 0
