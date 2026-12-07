"""Independent Pillow check of benchmark exports; no Paint decoder is used."""
import json
import sys
from PIL import Image, ImageChops, __version__

source, output, task = sys.argv[1:]
with Image.open(source) as image:
    before = image.convert('RGBA')
with Image.open(output) as image:
    after = image.convert('RGBA')
assert before.size == after.size, (before.size, after.size)
result = {'validator': f'Pillow {__version__}', 'size': list(after.size)}
if task == 'roundtrip':
    # Compare visible premultiplied colors; hidden RGB and browser integer
    # rounding must not make identical visible content look like corruption.
    def premultiplied(image):
        r, g, b, a = image.split()
        return Image.merge('RGBA', tuple(ImageChops.multiply(c, a) for c in (r, g, b)) + (a,))
    extrema = ImageChops.difference(premultiplied(before), premultiplied(after)).getextrema()
    maximum = max(high for low, high in extrema)
    result['max_premultiplied_channel_error'] = maximum
    assert maximum <= 3, result
elif task == 'annotate':
    color = after.getpixel((700, 150))
    result['rectangle_pixel'] = list(color)
    assert color == (217, 119, 6, 255), color
    result['label_regions_changed'] = []
    for box in [(30, 20, 180, 90), (190, 50, 340, 120), (350, 80, 500, 150)]:
        delta = ImageChops.difference(before.crop(box), after.crop(box)).convert('RGB')
        changed = max(high for low, high in delta.getextrema()) > 16
        result['label_regions_changed'].append(changed)
        assert changed, f'No visible label in {box}'
    # Untouched transparent area must still be transparent.
    assert after.getpixel((10, 500))[3] == before.getpixel((10, 500))[3]
else:
    raise ValueError(f'Unknown task {task}')
print(json.dumps(result))
