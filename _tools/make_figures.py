"""Render article infographics from _tools/figures/*.html -> assets/... .webp + .jpg

    pip install pillow && python3 _tools/make_figures.py [name ...]

Each figure is plain HTML with the element to capture as #f and its output path in
<meta name="out" content="assets/blog/<slug>/<name>">. Width 640 (figures) or 600 (covers),
rendered at 2x by WebKit (render_figure.swift, needs Xcode command line tools).
Insert in a post: {% include figure.html src="/assets/blog/<slug>/<name>" w=1280 h=… alt="…" caption="…" %}
"""
import pathlib, re, subprocess, sys, tempfile
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIG = ROOT / "_tools" / "figures"

tmp = pathlib.Path(tempfile.mkdtemp())
renderer = tmp / "render_figure"
subprocess.run(["xcrun", "swiftc", "-O", "-o", str(renderer), str(ROOT / "_tools" / "render_figure.swift")], check=True)

only = set(sys.argv[1:])
for html in sorted(FIG.glob("*.html")):
    m = re.search(r'<meta name="out" content="([^"]+)"', html.read_text())
    if not m or (only and html.stem not in only):
        continue
    out = ROOT / m.group(1)
    out.parent.mkdir(parents=True, exist_ok=True)
    png = tmp / f"{html.stem}.png"
    subprocess.run([str(renderer), str(html), str(png), str(ROOT)], check=True)
    im = Image.open(png).convert("RGB")
    width = 1200 if "cover" in html.stem else 1280
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(out.with_suffix(".jpg"), quality=86, optimize=True, progressive=True)
    if "cover" not in html.stem:
        im.save(out.with_suffix(".webp"), quality=84, method=6)
    print(f"{html.name} -> {m.group(1)} {im.size[0]}x{im.size[1]}")
