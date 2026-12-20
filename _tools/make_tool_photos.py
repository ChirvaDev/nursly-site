"""Tool card photos: _tools/tool-photos-src/<name>.(jpg|png) -> assets/img/tools/<name>.(webp|jpg), 800x330.
Usage: python3 _tools/make_tool_photos.py [name ...] [--y=0.5]   (--y = vertical crop focus, 0 top … 1 bottom)
Then add `photo: <name>` to the tool in _data/tools.yml."""
import sys, pathlib
from PIL import Image, ImageOps
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "_tools/tool-photos-src", ROOT / "assets/img/tools"
y = 0.5
names = []
for a in sys.argv[1:]:
    if a.startswith("--y="): y = float(a[4:])
    else: names.append(a)
OUT.mkdir(parents=True, exist_ok=True)
for f in sorted(SRC.glob("*")):
    if f.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or (names and f.stem not in names): continue
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(f)).convert("RGB"), (800, 330), Image.LANCZOS, centering=(0.5, y))
    im.save(OUT / f"{f.stem}.jpg", quality=82, optimize=True, progressive=True)
    im.save(OUT / f"{f.stem}.webp", quality=80, method=6)
    print(f"{f.name} -> assets/img/tools/{f.stem}.(jpg|webp)")
