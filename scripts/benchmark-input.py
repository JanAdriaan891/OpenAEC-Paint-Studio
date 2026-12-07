"""Deterministic screenshot/diagram input shared by automation adapters."""
import sys
from PIL import Image, ImageDraw

path, width, height = sys.argv[1:]
w, h = int(width), int(height)
image = Image.new('RGBA', (w, h), (245, 245, 245, 255))
draw = ImageDraw.Draw(image)
draw.rectangle((0, 0, w // 8 - 1, h - 1), fill=(40, 100, 160, 128))
for y in range(40, h, 120):
    draw.line((w // 8, y, w - 1, y), fill=(180, 180, 180, 255), width=2)
for x in range(w // 8 + 30, w, 160):
    draw.rectangle((x, 50, min(x + 90, w - 1), h - 60), outline=(30, 60, 90, 255), width=3)
image.save(path, compress_level=6)
