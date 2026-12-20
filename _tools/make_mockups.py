"""Render the home page phones and the social preview from _tools/mockups-src/*.html (needs Google Chrome + pillow).

    python3 _tools/make_mockups.py

hero -> assets/img/hero-1280|760 (.webp + .png, transparent), landing1/2/4 -> assets/img, app-* -> assets/blog/*/app, og -> assets/og-image.jpg.
stats.jpg / add.jpg / alarm.jpg are cropped from the 2.0.1 App Store screenshots; the calendar is drawn in cal.js.
"""
import pathlib, subprocess, tempfile
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_tools" / "mockups-src"
IMG = ROOT / "assets" / "img"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
tmp = pathlib.Path(tempfile.mkdtemp())

def shot(name, w, h):
    out = tmp / f"{name}.png"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={tmp / ('p-' + name)}",
                    "--allow-file-access-from-files", "--default-background-color=00000000", "--force-device-scale-factor=2",
                    "--hide-scrollbars", f"--window-size={w},{h}", f"--screenshot={out}", (SRC / f"{name}.html").as_uri()],
                   check=True, capture_output=True, timeout=50)
    return Image.open(out)

hero = shot("hero", 1280, 1024)
for w in (1280, 760):
    im = hero.resize((w, round(1024 * w / 1280)), Image.LANCZOS)
    im.save(IMG / f"hero-{w}.webp", quality=86, method=6)
    im.save(IMG / f"hero-{w}.png", optimize=True)  # fallback for browsers without WebP
for n, out in (("app-cal", "pitman-schedule"), ("app-stats", "shift-differential-pay"), ("app-both", "about")):
    im = shot(n, 1280, 872).convert("RGB").resize((1280, 872), Image.LANCZOS)
    (ROOT / "assets" / "blog" / out).mkdir(exist_ok=True)
    im.save(ROOT / "assets" / "blog" / out / "app.jpg", quality=86, optimize=True, progressive=True)
    im.save(ROOT / "assets" / "blog" / out / "app.webp", quality=84, method=6)
for n in ("landing1", "landing2", "landing4"):
    im = shot(n, 780, 692).convert("RGB").resize((780, 692), Image.LANCZOS)
    im.save(IMG / f"{n}.jpg", quality=86, optimize=True, progressive=True)
    im.save(IMG / f"{n}.webp", quality=84, method=6)
shot("og", 1200, 630).convert("RGB").resize((1200, 630), Image.LANCZOS).save(ROOT / "assets" / "og-image.jpg", quality=88, optimize=True)
