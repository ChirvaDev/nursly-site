"""Guide card photos: _tools/thumbs-src/<post-slug>.(png|jpg|jpeg|webp) -> assets/blog/<slug>/thumb.webp + .jpg (1200x600, centre crop).

    pip install pillow && python3 _tools/make_thumbs.py [slug ...] [--y=0.2]
    --y moves the crop: 0 keeps the top of the photo, 1 the bottom (default 0.45).

Then add to the post's front matter:  thumb: /assets/blog/<slug>/thumb
Used only in the cards on /guides/. The article cover and social preview stay the infographic `image:`.
"""
import pathlib, sys
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 1200, 600
y = next((float(a[4:]) for a in sys.argv[1:] if a.startswith("--y=")), 0.45)
only = {a for a in sys.argv[1:] if not a.startswith("--")}
for src in sorted((ROOT / "_tools" / "thumbs-src").iterdir()):
    if src.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"} or (only and src.stem not in only):
        continue
    out = ROOT / "assets" / "blog" / src.stem
    out.mkdir(parents=True, exist_ok=True)
    im = ImageOps.fit(ImageOps.exif_transpose(Image.open(src)).convert("RGB"), (W, H), Image.LANCZOS, centering=(0.5, y))
    im.save(out / "thumb.jpg", quality=84, optimize=True, progressive=True)
    im.save(out / "thumb.webp", quality=80, method=6)
    print(f"{src.name} -> assets/blog/{src.stem}/thumb.(webp|jpg)")
