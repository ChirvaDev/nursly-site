"""Round object photos for the "who it's for" row on the home page: _tools/audience-src/grid.jpg -> assets/img/audience/*.webp

    pip install pillow numpy && python3 _tools/make_audience.py

The grid is one image with 4 columns and 3 rows, in the order of NAMES, objects on black. Used by `pills` in _data/i18n.yml (i: name).
CSS makes them round; 108 px = 36 px at 3x.
"""
import pathlib
import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = ["stethoscope", "blood-pressure", "towels", "suitcase", "calendar", "oximeter", "fob-watch", "baby-hat", "badge", "notebook", "glasses", "lamp"]
OUT = ROOT / "assets" / "img" / "audience"
OUT.mkdir(parents=True, exist_ok=True)
im = Image.open(ROOT / "_tools" / "audience-src" / "grid.jpg").convert("RGB")
w, h = im.width / 4, im.height / 3
SIZE, FILL = 108, .86  # FILL: how much of the circle the object takes
for i, n in enumerate(NAMES):
    x, y = i % 4 * w, i // 4 * h
    c = im.crop([round(v) for v in (x + 12, y + 12, x + w - 12, y + h - 12)])  # inside the white lines
    # Objects sit on black: find the object, center it and scale it so that nothing is cut by the circle.
    mask = np.asarray(c.convert("L").filter(ImageFilter.MedianFilter(5))) > 40
    ys, xs = np.nonzero(mask)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    r = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2).max() / FILL
    canvas = Image.new("RGB", (round(2 * r),) * 2, "black")
    canvas.paste(c, (round(r - cx), round(r - cy)))
    canvas.resize((SIZE, SIZE), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.6, 60, 0)).save(OUT / f"{n}.webp", quality=88, method=6)
print(len(NAMES), "photos,", sum(f.stat().st_size for f in OUT.iterdir()) // 1024, "KB")
