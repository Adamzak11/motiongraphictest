"""Build the live-build wordmark and the signature as SVG pieces with fixed ids.

The scenes animate these ids one by one (cursor + selection boxes), so every piece must exist:
  lg_edit       small word on top (accent colour)
  lg_videoguna  main line (white)
  lg_c lg_o lg_d lg_e   four hero tiles (accent), drawn in this order
  lg_play       accent glyph inside lg_o
  lg_us         blinking cursor bar
Geometry sits in a 1254x1254 artboard; the scenes crop it with viewBox "100 320 1080 640".

Default: writes plain SVG (no extra software). If the student has their own logo, rebuild it as
pieces with the same ids — by hand, or in VectorCraft (`vectorcraft-cli run`, see references/pipeline.md).

Usage:
  python3 build_logo.py <project_dir> --top "nama" --main "BRAND KAU" --tiles LOGO --sign "Nama Kau" [--accent "#B4F557"]
"""
import argparse
import html
import pathlib

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--top", default="nama")
ap.add_argument("--main", default="BRAND KAU")
ap.add_argument("--tiles", default="LOGO", help="exactly 4 characters")
ap.add_argument("--sign", default="Nama Kau")
ap.add_argument("--accent", default="#B4F557")
ap.add_argument("--ink", default="#F7F8F3")
a = ap.parse_args()
assert len(a.tiles) == 4, "--tiles needs exactly 4 characters"
out = pathlib.Path(a.project) / "hf" / "assets" / "img"
out.mkdir(parents=True, exist_ok=True)
e = html.escape

tiles = ""
xs = [(128, 345), (362, 578), (598, 797), (815, 1003)]
for (x0, x1), ch, pid in zip(xs, a.tiles, ["lg_c", "lg_o", "lg_d", "lg_e"]):
    cx = (x0 + x1) / 2
    tiles += (f'<g id="{pid}"><rect x="{x0}" y="705" width="{x1 - x0}" height="220" rx="40" fill="{a.accent}"/>'
              f'<text x="{cx}" y="880" text-anchor="middle" font-family="Inter, sans-serif" font-weight="800" '
              f'font-size="190" fill="#05070A">{e(ch)}</text></g>')
logo = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1254" height="1254" viewBox="0 0 1254 1254">
<g id="Layer_1">
<g id="lg_edit"><text x="130" y="478" font-family="Inter, sans-serif" font-weight="700" font-size="150" fill="{a.accent}">{e(a.top)}</text></g>
<g id="lg_videoguna"><text x="128" y="676" font-family="Inter, sans-serif" font-weight="800" font-size="200" letter-spacing="-6" fill="{a.ink}" textLength="1000" lengthAdjust="spacingAndGlyphs">{e(a.main)}</text></g>
{tiles}
<polygon id="lg_play" points="532,724 562,742 532,760" fill="#05070A"/>
<path id="lg_us" d="M1025 902 L1153 902 L1153 940 L1025 940 Z" fill="{a.accent}"/>
</g>
</svg>
"""
(out / "logo-build.svg").write_text(logo)
sign = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300">
<g id="sig"><text x="40" y="210" font-family="'Snell Roundhand', 'Brush Script MT', cursive" font-weight="700" font-size="170" fill="{a.accent}">{e(a.sign)}</text></g>
</svg>
"""
(out / "signature.svg").write_text(sign)
print("wrote", out / "logo-build.svg", "and", out / "signature.svg")
