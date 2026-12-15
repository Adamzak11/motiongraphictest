"""High Motion UI — example build (11 scenes, 16:9, 57 s). Writes hf/index.html + hf/compositions/*.html.

This is a WORKING EXAMPLE, not a fixed layout. Per video: keep the helpers (scene(), floats(), CURSOR,
themes, slides, glass) and rewrite the scene blocks for the new script. Every anchor is a word time from
hf/assets/audio/transcript.json written as scene-local seconds (absolute time minus the scene start);
run scripts/word_times.py to list them. All copy and assets below are neutral placeholders: swap in
the student's own brand, logo, screenshots and claims.
"""
import pathlib
import re

HERE = pathlib.Path(__file__).parent
HF = HERE / "hf"
(HF / "compositions").mkdir(exist_ok=True)

FONTS = ""  # Inter and JetBrains Mono are bundled with HyperFrames
TOKENS = """
:root { --bg:#05070A; --panel:rgba(255,255,255,.07); --line:rgba(255,255,255,.12); --olive:rgba(180,245,87,.14); --lime:#B4F557; --ink:#F5F7FA; --grey:rgba(245,247,250,.62); --warn:#FF5A4E; }
"""
BASE = """
#root { position:absolute; inset:0; overflow:hidden; background:transparent; color:var(--ink); font-family:'Inter',sans-serif; }
.__S-board { position:absolute; inset:0; overflow:hidden; background:#05070A; color:var(--ink); }
.__S-bg { position:absolute; inset:-12%; background:
  radial-gradient(38% 42% at 18% 82%, rgba(180,245,87,.30), transparent 70%),
  radial-gradient(36% 40% at 84% 16%, rgba(64,220,200,.24), transparent 70%),
  radial-gradient(34% 38% at 72% 84%, rgba(96,118,255,.22), transparent 70%),
  radial-gradient(30% 30% at 40% 10%, rgba(255,255,255,.06), transparent 70%), #05070A; }
.__S-cam { position:absolute; inset:0; }
.__S-head { font-family:'Inter',sans-serif; font-weight:700; letter-spacing:-0.045em; line-height:0.98; }
.__S-mono { font-family:'JetBrains Mono',monospace; }
.__S-lime { background:linear-gradient(95deg,#D2FF7A 0%,#9BEF5A 45%,#43E0C2 100%); -webkit-background-clip:text; background-clip:text; color:transparent; }
.__S-kick { font-family:'Inter',sans-serif; font-weight:600; font-size:30px; letter-spacing:0.02em; color:var(--grey); }
.__S-glass { background:linear-gradient(160deg, rgba(255,255,255,.13), rgba(255,255,255,.04)) !important; border:1px solid rgba(255,255,255,.16) !important;
  backdrop-filter:blur(34px) saturate(170%); -webkit-backdrop-filter:blur(34px) saturate(170%);
  box-shadow:0 30px 80px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.22) !important; }
.__S-fl { position:absolute; border-radius:30%; display:flex; align-items:center; justify-content:center; color:#E9FFD0;
  background:linear-gradient(150deg, rgba(255,255,255,.22), rgba(255,255,255,.04)); border:1px solid rgba(255,255,255,.25);
  backdrop-filter:blur(20px); -webkit-backdrop-filter:blur(20px); box-shadow:0 24px 60px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.35); }
"""

CURSOR = """<div id="__S-cur" class="__S-cur" data-layout-ignore style="position:absolute;left:0;top:0;width:200px;height:110px;z-index:50">
  <svg width="40" height="56" viewBox="-2 -2 40 56"><polygon points="0,0 0,44 12,33 21,52 29,48 20,30 36,30" fill="#F7F8F3" stroke="#080B09" stroke-width="2.5"/></svg>
  <div style="position:absolute;left:30px;top:46px;background:#D97757;color:#fff;font:600 22px 'Inter',sans-serif;padding:6px 14px;border-radius:10px;white-space:nowrap">Claude</div>
</div>"""


def svg_inline(path, prefix, view_box=None, extra_attr=""):
    s = (HF / "assets" / "img" / path).read_text()
    s = re.sub(r"<\?xml[^>]*\?>\s*", "", s)
    s = re.sub(r"<title>.*?</title>\s*", "", s)
    s = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', s)
    s = re.sub(r'url\(#([^)]+)\)', lambda m: f"url(#{prefix}{m.group(1)})", s)
    s = re.sub(r'\swidth="[^"]+"\s+height="[^"]+"', "", s, count=1)
    if view_box:
        s = re.sub(r'viewBox="[^"]+"', f'viewBox="{view_box}"', s, count=1)
    return s.replace("<svg ", f"<svg {extra_attr} ", 1)


T_SLIDE = 0.55
ORDER = ["s1-week", "s2-cost", "s3-code", "s4-intro", "s5-steps", "s6-vault", "s7-styles", "s8-who", "s9-trust", "s10-offer", "s11-cta"]
DUR = {"s1-week": 4.25, "s2-cost": 6.70, "s3-code": 7.65, "s4-intro": 6.70, "s5-steps": 4.60, "s6-vault": 3.75,
       "s7-styles": 3.30, "s8-who": 4.75, "s9-trust": 3.78, "s10-offer": 5.02, "s11-cta": 6.50}
LIGHT = {"s2-cost", "s5-steps", "s7-styles", "s9-trust"}
# board pans between a dark and a light page (direction the board moves)
SLIDES = {("s1-week", "s2-cost"): "left", ("s2-cost", "s3-code"): "up", ("s4-intro", "s5-steps"): "left",
          ("s5-steps", "s6-vault"): "down", ("s6-vault", "s7-styles"): "right", ("s7-styles", "s8-who"): "up",
          ("s8-who", "s9-trust"): "left", ("s9-trust", "s10-offer"): "down"}
OFF = {"left": ("x", 1920), "right": ("x", -1920), "up": ("y", 1080), "down": ("y", -1080)}
LIGHT_CSS = """
.__S-board.light { background:#EEF2F6; --ink:#0B0F14; --grey:rgba(11,15,20,.6); --lime:#3F9B14; --line:rgba(11,15,20,.1); }
.__S-board.light .__S-bg { background:
  radial-gradient(38% 42% at 18% 82%, rgba(180,245,87,.45), transparent 70%),
  radial-gradient(36% 40% at 84% 16%, rgba(64,220,200,.35), transparent 70%),
  radial-gradient(34% 38% at 72% 84%, rgba(120,140,255,.28), transparent 70%), #EEF2F6; }
.__S-board.light .__S-glass { background:linear-gradient(160deg, rgba(255,255,255,.9), rgba(255,255,255,.58)) !important; border:1px solid rgba(255,255,255,.95) !important;
  box-shadow:0 30px 80px rgba(30,45,70,.14), inset 0 1px 0 #fff !important; }
.__S-board.light .__S-lime { background:linear-gradient(95deg,#4FAE1E,#0E9F86); -webkit-background-clip:text; background-clip:text; color:transparent; }
"""


def scene(sid, css, html, js):
    p = sid.split("-")[0]  # short prefix, e.g. s4
    i = ORDER.index(sid)
    tin = SLIDES.get((ORDER[i - 1], sid)) if i > 0 else None
    tout = SLIDES.get((sid, ORDER[i + 1])) if i + 1 < len(ORDER) else None
    light = sid in LIGHT
    trans = ""
    if tin:
        ax, v = OFF[tin]
        trans += f'tl.fromTo("#__S-board", {{ {ax}: {v} }}, {{ {ax}: 0, duration: {T_SLIDE}, ease: "power3.inOut" }}, 0);\n'
    if tout:
        ax, v = OFF[tout]
        trans += (f'tl.fromTo("#__S-board", {{ {ax}: 0 }}, {{ {ax}: {-v}, duration: {T_SLIDE}, ease: "power3.inOut", '
                  f'immediateRender: false }}, {DUR[sid]});\n')
    body = f"""<template>
<style>
{FONTS}{TOKENS}{BASE}{LIGHT_CSS if light else ""}{css}
</style>
<div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
<div id="__S-board" class="__S-board{" light" if light else ""}">
  <div class="__S-bg"></div>
{html}
</div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo(".__S-bg", {{ x: -60, y: 30, rotation: -3 }}, {{ x: 60, y: -30, rotation: 3, duration: 8, ease: "none" }}, 0);
{trans}{js}
window.__timelines["{sid}"] = tl;
</script>
</template>
"""
    body = body.replace("__S", p)
    (HF / "compositions" / f"{sid}.html").write_text(body)


SCENES = []  # (sid, start, duration)


def floats(p, spots):
    html = ""
    for k, (x, y, size, blur, ico) in enumerate(spots):
        html += (f'<div class="{p}-fl {p}-flk" id="{p}-f{k}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;'
                 f'font-size:{int(size * 0.42)}px;filter:blur({blur}px);z-index:{40 if blur < 3 else 1}" data-layout-ignore>{ico}</div>')
    return html


def floats_js(p, t0, dur):
    return (f'tl.fromTo(".{p}-flk", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.9, ease: "expo.out", stagger: 0.07 }}, {t0});\n'
            f'tl.fromTo(".{p}-flk", {{ y: 30, rotation: -6 }}, {{ y: -50, rotation: 6, duration: {dur}, ease: "none", stagger: 0.1 }}, 0);\n')


# ---------------------------------------------------------------- s1 week (0.00 – 4.25)
days = ["ISN", "SEL", "RAB", "KHA", "JUM", "SAB", "AHD"]
cols = ""
for d in days:
    tiles = "".join(f'<div class="s1-tile s1-r{r}"><i></i></div>' for r in range(3))
    cols += f'<div class="s1-col s1-glass"><div class="s1-day">{d}</div>{tiles}</div>'
scene("s1-week", """
#s1-kick { position:absolute; left:160px; top:120px; }
#s1-cal { position:absolute; left:160px; top:190px; width:1600px; display:grid; grid-template-columns:repeat(7,1fr); gap:18px; }
.s1-col { height:650px; border-radius:30px; padding:18px; }
.s1-day { font:500 28px 'JetBrains Mono',monospace; color:var(--grey); letter-spacing:.12em; margin-bottom:16px; }
.s1-tile { height:160px; margin-bottom:16px; border-radius:18px; background:linear-gradient(160deg, rgba(180,245,87,.22), rgba(67,224,194,.08)); border:1px solid rgba(210,255,122,.35); position:relative; }
.s1-tile i { position:absolute; left:50%; top:50%; margin:-18px 0 0 -10px; border-left:30px solid var(--lime); border-top:18px solid transparent; border-bottom:18px solid transparent; }
#s1-head { position:absolute; left:0; right:0; top:400px; text-align:center; font-size:200px; }
#s1-head span { display:inline-block; }
""", f"""
<div id="s1-cam" class="s1-cam">
  <div id="s1-kick" class="s1-kick">Owner bisnes</div>
  <div id="s1-cal">{cols}</div>
  <div id="s1-head" class="s1-head"><span id="s1-w1">SETIAP</span> <span id="s1-w2" class="s1-lime">MINGGU.</span></div>
</div>
""", """
tl.fromTo("#s1-cam", { scale: 1 }, { scale: 1.06, duration: 4.25, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo("#s1-kick", { opacity: 1, y: 0 }, { opacity: 1, y: 0, duration: 0.01 }, 0);
tl.fromTo(".s1-col", { y: 0 }, { y: -8, duration: 4.0, ease: "none" }, 0);
tl.fromTo(".s1-r0", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.4)", stagger: 0.1 }, 0.55);
tl.fromTo(".s1-r1", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(1.4)", stagger: 0.07 }, 1.45);
tl.fromTo(".s1-r2", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.2, ease: "back.out(1.4)", stagger: 0.045 }, 2.2);
tl.to("#s1-cal", { opacity: 0.22, scale: 0.96, duration: 0.35, ease: "power2.out", transformOrigin: "50% 50%" }, 3.1);
tl.fromTo("#s1-w1", { opacity: 0, scale: 1.4, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 3.28);
tl.fromTo("#s1-w2", { opacity: 0, scale: 1.4, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 3.6);
""")
SCENES.append(("s1-week", 0.0, 4.25))

# ---------------------------------------------------------------- s2 cost (4.25 – 10.95)
rows = [("Edit 1 video", "RM ••••"), ("Revisi", "RM •••"), ("Motion graphic", "RM ••••"), ("Rush order", "RM •••")]
inv_rows = "".join(f'<div class="s2-row"><span>{a}</span><b>{b}</b></div>' for a, b in rows)
tracks = [("V3", [(40, 160, "rgba(120,130,150,.35)"), (260, 120, "rgba(120,130,150,.35)")]),
          ("V2", [(0, 220, "rgba(67,224,194,.55)"), (250, 180, "rgba(67,224,194,.55)"), (470, 200, "rgba(67,224,194,.55)")]),
          ("V1", [(0, 330, "linear-gradient(90deg,#D2FF7A,#9BEF5A)"), (340, 260, "linear-gradient(90deg,#B4F557,#7FE07A)"), (610, 120, "linear-gradient(90deg,#D2FF7A,#9BEF5A)")]),
          ("A1", [(0, 720, "rgba(96,118,255,.5)")]),
          ("A2", [(80, 300, "rgba(96,118,255,.35)"), (420, 250, "rgba(96,118,255,.35)")])]
tr_html = ""
for name, clips in tracks:
    blocks = "".join(f'<div class="s2-blk" style="left:{x}px;width:{w}px;background:{c}"></div>' for x, w, c in clips)
    tr_html += f'<div class="s2-track" data-layout-ignore><span>{name}</span><div class="s2-lane">{blocks}</div></div>'
scene("s2-cost", """
#s2-inv { position:absolute; left:150px; top:130px; width:640px; height:830px; background:rgba(245,247,250,.92); color:#0B0F14; border-radius:34px; box-shadow:0 40px 100px rgba(0,0,0,.5); padding:52px; }
#s2-inv h3 { font:700 64px 'Inter',sans-serif; letter-spacing:-0.02em; margin:0 0 6px; }
#s2-inv .s2-sub { font:500 28px 'JetBrains Mono',monospace; color:#516C5B; margin-bottom:40px; }
.s2-row { display:flex; justify-content:space-between; font:600 32px 'Inter',sans-serif; padding:22px 0; border-bottom:2px dashed #CFD6C8; }
.s2-row b { font-family:'JetBrains Mono',monospace; color:#0C120D; }
#s2-total { display:flex; justify-content:space-between; font:700 40px 'Inter',sans-serif; padding-top:30px; }
#s2-stamp { position:absolute; left:130px; top:690px; white-space:nowrap; border:8px solid var(--warn); color:var(--warn); font:700 70px 'Inter',sans-serif; padding:10px 30px; border-radius:16px; letter-spacing:-0.01em; background:rgba(255,90,60,.06); }
#s2-tl { position:absolute; left:860px; top:170px; width:910px; height:720px; border-radius:34px; padding:40px; }
#s2-clockrow { display:flex; align-items:center; gap:26px; margin-bottom:40px; }
#s2-hours { position:relative; width:420px; height:90px; }
#s2-hours div { position:absolute; left:0; top:0; font:700 80px 'Inter',sans-serif; letter-spacing:-0.03em; }
.s2-track { display:flex; align-items:center; gap:18px; height:74px; margin-bottom:14px; }
.s2-track span { font:500 22px 'JetBrains Mono',monospace; color:var(--grey); width:48px; }
.s2-lane { position:relative; flex:1; height:58px; background:rgba(0,0,0,.25); border-radius:14px; }
.s2-blk { position:absolute; top:6px; height:46px; border-radius:12px; }
#s2-ph { position:absolute; left:106px; top:186px; width:4px; height:450px; background:var(--lime); box-shadow:0 0 18px var(--lime); }
#s2-big { position:absolute; right:150px; top:840px; font-size:150px; }
#s2-tag { position:absolute; right:156px; top:800px; font-size:30px; color:var(--grey); }
""", f"""
<div id="s2-cam" class="s2-cam">
  <div id="s2-inv" data-layout-allow-overlap><h3>INVOIS</h3><div class="s2-sub">Upah editor video</div>{inv_rows}
    <div id="s2-total"><span>JUMLAH</span><span class="s2-mono">RM •••••</span></div>
    <div id="s2-stamp" data-layout-allow-overlap data-layout-allow-occlusion>BUKAN MURAH</div></div>
  <div id="s2-tl" class="s2-glass">
    <div id="s2-clockrow">
      <svg width="96" height="96" viewBox="-50 -50 100 100"><circle r="44" fill="none" stroke="#B4F557" stroke-width="6"/>
        <line id="s2-hh" x1="0" y1="0" x2="0" y2="-22" style="stroke:var(--ink)" stroke-width="7" stroke-linecap="round"/>
        <line id="s2-mh" x1="0" y1="0" x2="0" y2="-34" stroke="#B4F557" stroke-width="5" stroke-linecap="round"/></svg>
      <div id="s2-hours"><div id="s2-h1">1 jam</div><div id="s2-h2">2 jam</div><div id="s2-h3">3 jam</div><div id="s2-h4" class="s2-lime">4 jam+</div></div>
    </div>
    {tr_html}
    <div id="s2-ph"></div>
  </div>
  <div id="s2-tag" class="s2-mono">untuk satu video</div>
  <div id="s2-big" class="s2-head s2-lime">BERJAM-JAM.</div>
</div>
""", """
tl.fromTo("#s2-cam", { scale: 1 }, { scale: 1.04, duration: 6.7, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo("#s2-inv", { opacity: 0, x: -140, rotation: -4 }, { opacity: 1, x: 0, rotation: -2, duration: 0.6, ease: "expo.out" }, 0.0);
tl.fromTo(".s2-row", { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.6, ease: "expo.out", stagger: 0.12 }, 0.4);
tl.fromTo("#s2-total", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 1.0);
tl.fromTo("#s2-stamp", { opacity: 0, scale: 2.6, rotation: -24 }, { opacity: 1, scale: 1, rotation: -12, duration: 0.28, ease: "power4.in" }, 1.72);
tl.to("#s2-inv", { x: -14, duration: 0.06, yoyo: true, repeat: 3, ease: "none" }, 2.0);
tl.to("#s2-inv", { opacity: 0.35, scale: 0.95, duration: 0.4, ease: "power2.out" }, 2.35);
tl.fromTo("#s2-tl", { opacity: 0, x: 160 }, { opacity: 1, x: 0, duration: 0.6, ease: "expo.out" }, 2.3);
tl.fromTo(".s2-blk", { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: 1, duration: 0.6, ease: "expo.out", stagger: 0.05 }, 2.55);
tl.fromTo("#s2-ph", { x: 0 }, { x: 760, duration: 4.0, ease: "none" }, 2.6);
tl.fromTo("#s2-mh", { rotation: 0, svgOrigin: "0 0" }, { rotation: 1440, svgOrigin: "0 0", duration: 4.0, ease: "power1.in" }, 2.6);
tl.fromTo("#s2-hh", { rotation: 0, svgOrigin: "0 0" }, { rotation: 120, svgOrigin: "0 0", duration: 4.0, ease: "power1.in" }, 2.6);
const hrs = [["#s2-h1", 2.6], ["#s2-h2", 3.55], ["#s2-h3", 4.45], ["#s2-h4", 5.5]];
hrs.forEach(([id, t], i) => {
  tl.fromTo(id, { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, t);
  if (i < hrs.length - 1) tl.to(id, { opacity: 0, y: -40, duration: 0.18, ease: "power2.in" }, hrs[i + 1][1] - 0.12);
});
tl.fromTo("#s2-big", { opacity: 0, y: 70, scale: 1.1 }, { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "expo.out" }, 4.48);
tl.fromTo("#s2-tag", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 5.4);
""")
SCENES.append(("s2-cost", 4.25, 6.70))

# ---------------------------------------------------------------- s3 code (10.95 – 18.60)
code_lines = [
    '<span class="c-t">&lt;div</span> <span class="c-a">data-composition-id</span>=<span class="c-s">"iklan-vgc"</span><span class="c-t">&gt;</span>',
    '  <span class="c-t">&lt;h1</span> <span class="c-a">class</span>=<span class="c-s">"clip"</span> <span class="c-a">data-start</span>=<span class="c-s">"0.4"</span><span class="c-t">&gt;</span>Edit Video Guna Code<span class="c-t">&lt;/h1&gt;</span>',
    '  <span class="c-t">&lt;video</span> <span class="c-a">src</span>=<span class="c-s">"broll.mp4"</span> <span class="c-a">muted</span><span class="c-t">&gt;&lt;/video&gt;</span>',
    '<span class="c-t">&lt;/div&gt;</span>',
    'tl.<span class="c-f">fromTo</span>(<span class="c-s">"#title"</span>, { scale: <span class="c-n">1.4</span> }, { scale: <span class="c-n">1</span> });',
    'tl.<span class="c-f">to</span>(<span class="c-s">"#cam"</span>, { zoom: <span class="c-n">1.2</span>, ease: <span class="c-s">"power3.out"</span> });',
]
code_html = "".join(f'<div class="s3-ln">{ln}</div>' for ln in code_lines)
nodes = [("Claude", -0.78), ("ChatGPT", 0.78), ("GitHub", 2.36), ("HyperFrames", 3.92)]
import math
node_html = ""
line_html = ""
for k, (lab, ang) in enumerate(nodes):
    x = 960 + 330 * math.sin(ang)
    y = 430 - 260 * math.cos(ang)
    node_html += f'<div class="s3-node s3-glass" id="s3-n{k}" style="left:{x - 150:.0f}px;top:{y - 40:.0f}px">{lab}</div>'
    line_html += f'<line class="s3-spoke" x1="960" y1="430" x2="{x:.0f}" y2="{y:.0f}" stroke="#B4F557" stroke-width="3" stroke-dasharray="420" stroke-dashoffset="420" opacity=".6"/>'
scene("s3-code", """
#s3-a { position:absolute; inset:0; }
#s3-prompt { position:absolute; left:360px; top:150px; width:1200px; height:130px; border-radius:65px; display:flex; align-items:center; padding:0 26px; gap:22px; }
#s3-chip { display:flex; align-items:center; gap:10px; font:600 30px 'Inter',sans-serif; background:rgba(255,255,255,.1); padding:12px 18px; border-radius:16px; }
#s3-chip i { width:14px; height:14px; border-radius:50%; background:#D97757; }
#s3-typewrap { flex:1; overflow:hidden; white-space:nowrap; position:relative; height:44px; }
#s3-type { position:absolute; left:0; top:0; font:500 32px 'JetBrains Mono',monospace; color:var(--ink); clip-path: inset(0 100% 0 0); }
#s3-send { width:78px; height:78px; border-radius:50%; background:var(--lime); display:flex; align-items:center; justify-content:center; }
#s3-send i { border-left:24px solid #080B09; border-top:14px solid transparent; border-bottom:14px solid transparent; margin-left:6px; }
#s3-codepanel { position:absolute; left:360px; top:320px; width:1200px; padding:30px 36px; border-radius:30px; font:500 25px/1.75 'JetBrains Mono',monospace; color:var(--grey); white-space:pre; }
.c-t { color:#7ED9F3; } .c-a { color:#B4F557; } .c-s { color:#F2C97D; } .c-f { color:#F7F8F3; } .c-n { color:#FF9E7A; }
#s3-headA { position:absolute; left:0; right:0; top:800px; text-align:center; font-size:132px; }
#s3-headA span, #s3-headB2 span { display:inline-block; }
#s3-b { position:absolute; inset:0; }
#s3-wheel { position:absolute; inset:0; }
#s3-core { position:absolute; left:830px; top:300px; width:260px; height:260px; border-radius:50%; border:1px solid rgba(255,255,255,.3); background:radial-gradient(circle at 35% 30%, rgba(210,255,122,.55), rgba(67,224,194,.25) 55%, rgba(255,255,255,.04) 75%); backdrop-filter:blur(30px); display:flex; align-items:center; justify-content:center; box-shadow:0 0 60px rgba(180,245,87,.25); }
#s3-core i { border-left:70px solid var(--lime); border-top:42px solid transparent; border-bottom:42px solid transparent; margin-left:16px; }
.s3-node { position:absolute; width:300px; height:80px; border-radius:40px; display:flex; align-items:center; justify-content:center; font:700 34px 'Inter',sans-serif; }
#s3-headB1 { position:absolute; left:0; right:0; top:800px; text-align:center; font:500 40px 'Inter',sans-serif; color:var(--grey); }
#s3-headB2 { position:absolute; left:0; right:0; top:860px; text-align:center; font-size:120px; }
#s3-betul { background:linear-gradient(95deg,#D2FF7A,#43E0C2); color:#05070A; padding:0 26px; border-radius:24px; }
""", f"""
<div id="s3-cam" class="s3-cam">
  <div id="s3-a">
    <div id="s3-prompt" class="s3-glass"><div id="s3-chip"><i></i>Claude</div><div id="s3-typewrap"><div id="s3-type">Edit video ni guna code. Tambah caption.</div></div><div id="s3-send"><i></i></div></div>
    <div id="s3-codepanel" class="s3-glass" data-layout-ignore>{code_html}</div>
    <div id="s3-headA" class="s3-head"><span id="s3-a1">EDIT</span> <span id="s3-a2">VIDEO</span> <span id="s3-a3">GUNA</span> <span id="s3-a4" class="s3-lime">CODE.</span></div>
  </div>
  <div id="s3-b">
    <svg id="s3-wheel" width="1920" height="1080">{line_html}</svg>
    <div id="s3-core"><i></i></div>
    {node_html}
    <div id="s3-headB1">Korang cuma perlu tahu</div>
    <div id="s3-headB2" class="s3-head"><span id="s3-b1">ARAHAN</span> <span id="s3-b2">YANG</span> <span id="s3-betul">BETUL.</span></div>
  </div>
</div>
""", """
tl.fromTo("#s3-cam", { scale: 1.03 }, { scale: 1, duration: 7.65, ease: "none", transformOrigin: "50% 40%" }, 0);
tl.fromTo("#s3-prompt", { opacity: 0, y: 40, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "expo.out" }, 0.05);
tl.fromTo("#s3-chip", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.6, ease: "expo.out" }, 1.9);
tl.fromTo("#s3-type", { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 1.3, ease: "steps(48)" }, 0.6);
tl.to("#s3-send", { scale: 0.86, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.inOut" }, 2.3);
tl.fromTo("#s3-codepanel", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 2.4);
tl.fromTo(".s3-ln", { opacity: 0, x: -16 }, { opacity: 1, x: 0, duration: 0.18, ease: "power2.out", stagger: 0.16 }, 2.5);
[["#s3-a1", 2.49], ["#s3-a2", 3.3], ["#s3-a3", 3.7], ["#s3-a4", 4.15]].forEach(([id, t]) =>
  tl.fromTo(id, { opacity: 0, y: 50, filter: "blur(18px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, t));
tl.to("#s3-a", { opacity: 0, y: -60, duration: 0.22, ease: "power2.in" }, 4.62);
tl.fromTo("#s3-b", { opacity: 0 }, { opacity: 1, duration: 0.01 }, 4.82);
tl.fromTo("#s3-core", { scale: 0, rotation: -90 }, { scale: 1, rotation: 0, duration: 0.5, ease: "back.out(1.4)" }, 4.82);
tl.fromTo(".s3-spoke", { attr: { "stroke-dashoffset": 420 } }, { attr: { "stroke-dashoffset": 0 }, duration: 0.5, ease: "power2.out", stagger: 0.12 }, 4.95);
tl.fromTo(".s3-node", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.4)", stagger: 0.14 }, 5.05);
tl.fromTo("#s3-headB1", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 4.85);
[["#s3-b1", 6.33], ["#s3-b2", 6.75]].forEach(([id, t]) =>
  tl.fromTo(id, { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, t));
tl.fromTo("#s3-betul", { opacity: 0, scale: 1.6, rotation: -6 }, { opacity: 1, scale: 1, rotation: -2, duration: 0.3, ease: "back.out(1.4)" }, 7.05);
""")
SCENES.append(("s3-code", 10.95, 7.65))

# ---------------------------------------------------------------- s4 intro (18.60 – 25.30)
logo4 = svg_inline("logo-build.svg", "s4-", view_box="100 320 1080 640",
                   extra_attr='id="s4-svg" width="1080" height="640"')
logo4 = logo4.replace("<defs>", "<defs>", 1) if "<defs>" in logo4 else logo4.replace(">", "><defs></defs>", 1)
logo4 = logo4.replace("<defs>", '<defs><clipPath id="s4-cpE"><rect id="s4-rE" x="120" y="320" width="0" height="180"/></clipPath>'
                      '<clipPath id="s4-cpV"><rect id="s4-rV" x="120" y="495" width="0" height="200"/></clipPath>', 1)
logo4 = logo4.replace('<g id="s4-lg_edit"', '<g clip-path="url(#s4-cpE)"><g id="s4-lg_edit"', 1)
logo4 = logo4.replace('<g id="s4-lg_videoguna"', '<g clip-path="url(#s4-cpV)"><g id="s4-lg_videoguna"', 1)


def close_after(svg, gid):
    i = svg.index(f'<g id="{gid}"')
    depth, pos = 0, i
    while True:
        m = re.search(r"<g\b[^>]*?(/?)>|</g>", svg[pos:])
        tok = m.group(0)
        if tok.startswith("</"):
            depth -= 1
        elif m.group(1) != "/":
            depth += 1
        pos += m.end()
        if depth == 0:
            return svg[:pos] + "</g>" + svg[pos:]


logo4 = close_after(logo4, "s4-lg_edit")
logo4 = close_after(logo4, "s4-lg_videoguna")

thumbs = ""
for i in range(7):
    x, y = 250 + i * 190, 760 - i * 95
    thumbs += f'<div class="s4-th" id="s4-m{i + 1}" style="left:{x}px;top:{y}px"><img src="assets/modules/m0{i + 1}.jpg"></div>'
pts = " ".join(f"{250 + i * 190 + 200},{760 - i * 95 + 112}" for i in range(7))
scene("s4-intro", """
#s4-stage { position:absolute; inset:0; }
#s4-bar { position:absolute; left:660px; top:70px; width:600px; height:76px; border-radius:38px; display:flex; align-items:center; justify-content:space-around; padding:0 20px; box-shadow:0 20px 50px rgba(0,0,0,.5); }
#s4-bar b { width:48px; height:48px; border-radius:50%; display:flex; align-items:center; justify-content:center; font:600 26px 'Inter',sans-serif; color:rgba(245,247,250,.8); }
#s4-bar b.on { background:var(--lime); color:#05070A; }
#s4-art { position:absolute; left:400px; top:200px; width:1120px; height:690px; border:1px solid rgba(255,255,255,.14); border-radius:36px; background:rgba(255,255,255,.04); }
#s4-arttag { position:absolute; left:400px; top:160px; font:500 22px 'JetBrains Mono',monospace; color:var(--grey); }
#s4-kick { position:absolute; left:400px; top:920px; }
#s4-teaser { position:absolute; inset:0; perspective:1600px; }
.s4-tv { position:absolute; width:860px; height:484px; border-radius:34px; overflow:hidden; padding:10px; }
.s4-tv video { width:100%; height:100%; object-fit:cover; display:block; border-radius:26px; }
#s4-tA { left:110px; top:250px; } #s4-tB { left:950px; top:330px; }
#s4-tchip { position:absolute; left:0; right:0; margin:0 auto; top:120px; width:max-content; font:700 46px 'Inter',sans-serif; letter-spacing:-0.03em; padding:18px 38px; border-radius:999px; }
#s4-svg { position:absolute; left:420px; top:220px; overflow:visible; }
.s4-sel { position:absolute; border:2px solid rgba(210,255,122,.9); border-radius:6px; }
.s4-sel i { position:absolute; width:16px; height:16px; background:#fff; border:2px solid #9BEF5A; border-radius:50%; }
.s4-sel i:nth-child(1){left:-8px;top:-8px} .s4-sel i:nth-child(2){right:-8px;top:-8px} .s4-sel i:nth-child(3){left:-8px;bottom:-8px} .s4-sel i:nth-child(4){right:-8px;bottom:-8px}
.s4-th { position:absolute; width:400px; height:225px; border-radius:22px; overflow:hidden; box-shadow:0 30px 70px rgba(0,0,0,.55); border:1px solid rgba(255,255,255,.25); }
.s4-th img { width:100%; height:100%; object-fit:cover; display:block; }
#s4-path { position:absolute; inset:0; }
#s4-zero { position:absolute; left:90px; top:640px; font-size:100px; }
#s4-expert { position:absolute; right:110px; top:60px; font-size:100px; }
""", f"""
<div id="s4-cam" class="s4-cam">
  <div id="s4-teaser">
    <div class="s4-tv s4-glass" id="s4-tA"><video id="s4-vA" class="clip" muted playsinline data-start="0" data-duration="3.2" data-track-index="1" src="assets/teaser/teaser1.mp4"></video></div>
    <div class="s4-tv s4-glass" id="s4-tB"><video id="s4-vB" class="clip" muted playsinline data-start="0" data-duration="3.2" data-track-index="2" src="assets/teaser/teaser2.mp4"></video></div>
    <div id="s4-tchip" class="s4-glass">Hasil kerja Nama Kau</div>
  </div>
  <div id="s4-stage">
    <div id="s4-bar" class="s4-glass" data-layout-ignore><b class="on">↖</b><b>#</b><b>✎</b><b>T</b><b>◯</b><b>▢</b></div>
    <div id="s4-arttag" data-layout-ignore>logo.svg — VectorCraft</div>
    <div id="s4-art"></div>
    <div id="s4-kick" class="s4-kick">Nama Kau bina</div>
    {logo4}
    <div class="s4-sel" id="s4-selE" style="left:440px;top:230px;width:400px;height:160px"><i></i><i></i><i></i><i></i></div>
    <div class="s4-sel" id="s4-selV" style="left:438px;top:396px;width:1030px;height:190px"><i></i><i></i><i></i><i></i></div>
    <div class="s4-sel" id="s4-selC" style="left:438px;top:596px;width:1050px;height:256px"><i></i><i></i><i></i><i></i></div>
  </div>
  <svg id="s4-path" width="1920" height="1080"><polyline id="s4-pl" points="{pts}" fill="none" stroke="#D2FF7A" stroke-width="3" stroke-dasharray="2 12" stroke-linecap="round" opacity=".8"/></svg>
  {thumbs}
  <div id="s4-zero" class="s4-head s4-lime">ZERO</div>
  <div id="s4-expert" class="s4-head">EXPERT.</div>
  {floats("s4", [(110, 170, 150, 6, "▶"), (220, 690, 104, 0, "✦"), (1600, 120, 128, 3, "⌘"), (1690, 560, 176, 9, "◎"), (1580, 900, 96, 0, "✎"), (80, 920, 86, 11, "T")])}
  {CURSOR}
</div>
""".replace("__S", "s4"), """
tl.fromTo("#s4-cam", { scale: 1 }, { scale: 1.03, duration: 6.7, ease: "none", transformOrigin: "50% 50%" }, 0);
""" + floats_js("s4", 0.3, 4.1) + """
// sneak peek of the owner's real work while the VO introduces them
tl.fromTo("#s4-tA", { opacity: 0, x: -160, rotationY: 30, scale: 0.9 }, { opacity: 1, x: 0, rotationY: 14, scale: 1, duration: 0.8, ease: "expo.out" }, 0.0);
tl.fromTo("#s4-tB", { opacity: 0, x: 160, rotationY: -30, scale: 0.9 }, { opacity: 1, x: 0, rotationY: -14, scale: 1, duration: 0.8, ease: "expo.out" }, 0.25);
tl.fromTo("#s4-tchip", { opacity: 0, y: 20, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 0.85);
tl.fromTo(["#s4-tA", "#s4-tB"], { y: 0 }, { y: -24, duration: 2.0, ease: "none" }, 0.0);
tl.to("#s4-tA", { x: -420, y: -260, scale: 0.55, opacity: 0.35, filter: "blur(10px)", duration: 0.5, ease: "expo.inOut" }, 1.9);
tl.to("#s4-tB", { x: 420, y: 260, scale: 0.55, opacity: 0.35, filter: "blur(10px)", duration: 0.5, ease: "expo.inOut" }, 1.9);
tl.to("#s4-tchip", { opacity: 0, y: -20, duration: 0.25, ease: "power2.in" }, 1.85);
tl.to(["#s4-tA", "#s4-tB"], { opacity: 0, duration: 0.3 }, 2.85);
// then the live logo build
tl.fromTo("#s4-bar", { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 1.95);
tl.fromTo("#s4-art", { scale: 0.85, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.45, ease: "expo.out", transformOrigin: "50% 50%" }, 1.95);
tl.fromTo("#s4-arttag", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 2.1);
tl.fromTo("#s4-kick", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 2.1);
tl.fromTo("#s4-cur", { x: 1500, y: 1100 }, { x: 860, y: 380, duration: 0.4, ease: "power3.out" }, 1.95);
tl.fromTo("#s4-rE", { attr: { width: 0 } }, { attr: { width: 420 }, duration: 0.35, ease: "steps(4)" }, 2.38);
tl.fromTo("#s4-selE", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power3.out" }, 2.45);
tl.to("#s4-selE", { opacity: 0, duration: 0.15 }, 2.8);
tl.to("#s4-cur", { x: 1470, y: 590, duration: 0.4, ease: "power3.inOut" }, 2.6);
tl.fromTo("#s4-rV", { attr: { width: 0 } }, { attr: { width: 1040 }, duration: 0.55, ease: "power2.inOut" }, 2.75);
tl.fromTo("#s4-selV", { opacity: 0, scale: 0.95 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power3.out" }, 3.0);
tl.to("#s4-selV", { opacity: 0, duration: 0.15 }, 3.55);
tl.to("#s4-cur", { x: 1490, y: 850, duration: 0.35, ease: "power3.inOut" }, 3.3);
tl.fromTo(["#s4-lg_c", "#s4-lg_o", "#s4-lg_d", "#s4-lg_e"], { opacity: 0, scale: 0, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.4)", stagger: 0.08 }, 3.62);
tl.fromTo("#s4-lg_play", { opacity: 0, scale: 0, rotation: -90, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, rotation: 0, duration: 0.35, ease: "back.out(1.4)" }, 3.95);
tl.fromTo("#s4-lg_us", { opacity: 0, scaleX: 0, transformOrigin: "0% 50%" }, { opacity: 1, scaleX: 1, duration: 0.6, ease: "expo.out" }, 4.0);
tl.fromTo("#s4-selC", { opacity: 0, scale: 0.95 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power3.out" }, 3.75);
tl.to("#s4-selC", { opacity: 0, duration: 0.15 }, 4.15);
tl.to("#s4-cur", { opacity: 0, duration: 0.2 }, 4.1);
tl.to(["#s4-bar", "#s4-art", "#s4-arttag", "#s4-kick", ".s4-flk"], { opacity: 0, duration: 0.25 }, 4.1);
tl.to("#s4-stage", { scale: 0.3, x: -560, y: -330, duration: 0.6, ease: "power3.inOut", transformOrigin: "50% 50%" }, 4.13);
for (let i = 1; i <= 7; i++) {
  tl.fromTo("#s4-m" + i, { opacity: 0, y: 80, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.4)" }, 4.25 + (i - 1) * 0.2);
}
tl.fromTo("#s4-pl", { attr: { "stroke-dashoffset": 1800 }, opacity: 0 }, { attr: { "stroke-dashoffset": 0 }, opacity: 0.7, duration: 1.4, ease: "power1.inOut" }, 4.3);
tl.fromTo("#s4-zero", { opacity: 0, scale: 1.5, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 5.16);
tl.fromTo("#s4-expert", { opacity: 0, scale: 1.5, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 6.08);
[4.6, 5.0, 5.4, 5.8, 6.2].forEach((t, i) => tl.to("#s4-lg_us", { opacity: i % 2 ? 1 : 0, duration: 0.01 }, t));
""")
SCENES.append(("s4-intro", 18.60, 6.70))

# ---------------------------------------------------------------- s5 steps (25.30 – 29.90)
mods = ["Modul 1 · Tajuk modul", "Modul 2 · Tajuk modul", "Modul 3 · Tajuk modul", "Modul 4 · Tajuk modul",
        "Modul 5 · Tajuk modul", "Modul 6 · Tajuk modul", "Modul 7 · Tajuk modul", "Modul 8 · Tajuk modul"]
lst = "".join(f'<div class="s5-row" id="s5-r{i}"><span class="s5-num">0{i + 1}</span><span class="s5-t">{t}</span><span class="s5-ck" id="s5-c{i}">✓</span></div>' for i, t in enumerate(mods))
shots = "".join(f'<img class="s5-shot" id="s5-s{i}" src="assets/modules/m0{i + 1}.jpg">' for i in range(7))
shots += '<img class="s5-shot" id="s5-s7" src="assets/modules/cover.jpg">'


def card(cid, img, kick, title, sub):
    return (f'<div class="s5-card s5-glass" id="{cid}"><img src="{img}"><div class="s5-cb"><div class="s5-kick">{kick}</div>'
            f'<div class="s5-ct">{title}</div><div class="s5-btn">▶ Buka</div></div></div>')


scene("s5-steps", """
#s5-a { position:absolute; inset:0; }
#s5-list { position:absolute; left:150px; top:150px; width:860px; }
.s5-row { display:flex; align-items:center; gap:22px; height:88px; border-bottom:1px solid var(--line); }
.s5-num { font:600 30px 'JetBrains Mono',monospace; color:var(--lime); width:50px; }
.s5-t { flex:1; font:600 32px 'Inter',sans-serif; }
.s5-ck { width:46px; height:46px; border-radius:50%; background:linear-gradient(135deg,#D2FF7A,#43E0C2); color:#080B09; font:700 28px 'Inter',sans-serif; display:flex; align-items:center; justify-content:center; }
#s5-shots { position:absolute; left:1070px; top:260px; width:720px; height:405px; border-radius:30px; overflow:hidden; }
.s5-shot { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
#s5-langkah { position:absolute; left:1070px; top:700px; font-size:64px; }
#s5-b { position:absolute; inset:0; perspective:1400px; }
.s5-card { position:absolute; top:150px; width:740px; height:780px; border-radius:36px; overflow:hidden; }
.s5-card img { width:100%; height:416px; object-fit:cover; display:block; }
.s5-cb { padding:30px 36px; }
.s5-ct { font:700 50px 'Inter',sans-serif; letter-spacing:-0.02em; margin:10px 0 8px; }
.s5-cs { font:500 28px 'Inter',sans-serif; color:var(--grey); margin-bottom:26px; }
.s5-btn { display:inline-block; background:linear-gradient(95deg,#D2FF7A,#9BEF5A); color:#05070A; border-radius:999px !important; font:700 28px 'Inter',sans-serif; padding:16px 28px; border-radius:14px; }
#s5-lap { left:180px; } #s5-phone { left:1000px; }
""", f"""
<div id="s5-cam" class="s5-cam">
  <div id="s5-a">
    <div id="s5-list">{lst}</div>
    <div id="s5-shots" class="s5-glass">{shots}</div>
    <div id="s5-langkah" class="s5-head">Langkah demi <span class="s5-lime">langkah.</span></div>
  </div>
  <div id="s5-b">
    {card("s5-lap", "assets/modules/cover.jpg", "LAPTOP / KOMPUTER", "Versi Laptop", "Langkah demi langkah.")}
    {card("s5-phone", "assets/img/devices.jpg", "PHONE / TABLET", "Versi Phone", "Terus dari peranti di tangan.")}
  </div>
</div>
""", """
tl.fromTo("#s5-cam", { scale: 1 }, { scale: 1.03, duration: 4.6, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo(".s5-row", { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.6, ease: "expo.out", stagger: 0.05 }, 0.0);
tl.fromTo("#s5-shots", { opacity: 0, scale: 0.9, rotation: 3 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.6, ease: "expo.out" }, 0.1);
tl.fromTo("#s5-langkah", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 0.26);
for (let i = 0; i < 8; i++) {
  const t = 0.3 + i * 0.17;
  tl.fromTo("#s5-c" + i, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.18, ease: "back.out(1.4)" }, t);
  tl.fromTo("#s5-s" + i, { opacity: 0 }, { opacity: 1, duration: 0.08 }, t);
}
tl.to("#s5-a", { opacity: 0, x: -80, duration: 0.3, ease: "power2.in" }, 1.75);
tl.fromTo("#s5-lap", { opacity: 0, rotationY: 30, x: -120 }, { opacity: 1, rotationY: 8, x: 0, duration: 0.6, ease: "expo.out" }, 2.0);
tl.fromTo("#s5-lap", { boxShadow: "0 0 0 0 rgba(180,245,87,0)" }, { boxShadow: "0 0 0 4px rgba(180,245,87,1), 0 0 60px rgba(180,245,87,.35)", duration: 0.25 }, 2.42);
tl.to("#s5-lap", { boxShadow: "0 0 0 0 rgba(180,245,87,0)", opacity: 0.6, duration: 0.3 }, 3.35);
tl.fromTo("#s5-phone", { opacity: 0, rotationY: -30, x: 120 }, { opacity: 1, rotationY: -8, x: 0, duration: 0.6, ease: "expo.out" }, 3.3);
tl.fromTo("#s5-phone", { boxShadow: "0 0 0 0 rgba(180,245,87,0)" }, { boxShadow: "0 0 0 4px rgba(180,245,87,1), 0 0 60px rgba(180,245,87,.35)", duration: 0.25 }, 4.2);
""")
SCENES.append(("s5-steps", 25.30, 4.60))

# ---------------------------------------------------------------- s6 app tour (29.90 – 33.65)
# Feature tour of the student's own app/product, rebuilt as a live glass app:
# click feature A -> its page, feature B -> its page, Fast Track -> form; then isi / copy / paste on the VO words.
menu6 = ["Fitur 1", "Fast Track", "Reference → DNA", "Galeri Style", "Fitur 5", "Fitur 6", "Fitur 7", "Fitur 8"]
menu6_html = "".join(f'<div class="s6-mi" id="s6-m{i}">{m}</div>' for i, m in enumerate(menu6))
MI_Y = 64 + 26 + 100  # first menu row inside the window
MI_H = 58

styles6 = ["p1", "p2", "p3", "p4", "p5", "p6"]
names6 = ["Style 1", "Style 2", "Style 3", "Style 4", "Style 5", "Style 6"]
grid6 = "".join(f'<div class="s6-st"><img src="assets/vault/{s}.jpg"><span>{n}</span></div>' for s, n in zip(styles6, names6))

fields6 = [("Produk / Servis / Topik", "Produk kau"), ("Target Audience", "Audience kau"), ("Mesej / CTA", "Daftar hari ni")]
fields6_html = "".join(
    f'<div class="s6-f"><div class="s6-flab">{lab}</div><div class="s6-fi"><span class="s6-ft" id="s6-t{k}">{val}</span><i class="s6-car" id="s6-c{k}"></i></div></div>'
    for k, (lab, val) in enumerate(fields6))
prompt6 = ["PROMPT · NAMA BRAND", "Use HyperFrames as the composition, animation",
           "and video-rendering framework for this project.", "Produk: Produk kau",
           "Audience: Audience kau", "Size: Landscape 16:9 · CTA: Daftar hari ni"]
prompt6_html = "".join(f'<div class="s6-pl{" s6-pl0" if i == 0 else ""}">{t}</div>' for i, t in enumerate(prompt6))
bars6 = "".join(f'<div class="s6-bar" style="left:{i * 384}px;background:{c}"></div>' for i, c in enumerate(
    ["linear-gradient(180deg,#D2FF7A,#9BEF5A)", "linear-gradient(180deg,#43E0C2,#2BB59C)", "#F5F7FA",
     "linear-gradient(180deg,#7C8CFF,#5A6CF0)", "linear-gradient(180deg,#D2FF7A,#43E0C2)"]))
cur6 = CURSOR.replace("__S", "s6").replace(">Claude<", ">Korang<").replace("background:#D97757", "background:#4BE3C4;color:#05070A")

scene("s6-vault", """
#s6-cam { perspective:1800px; }
#s6-win { position:absolute; left:80px; top:130px; width:1220px; height:830px; border-radius:40px; overflow:hidden; }
#s6-top { height:64px; display:flex; align-items:center; gap:12px; padding:0 26px; border-bottom:1px solid rgba(255,255,255,.1); }
#s6-top i { width:16px; height:16px; border-radius:50%; }
#s6-ttl { margin-left:18px; font:600 26px 'Inter',sans-serif; color:rgba(245,247,250,.75); }
#s6-side { position:absolute; left:0; top:64px; bottom:0; width:340px; padding:26px 18px; background:rgba(0,0,0,.2); border-right:1px solid rgba(255,255,255,.08); }
#s6-side img { width:150px; height:88px; object-fit:contain; margin:0 0 12px 12px; display:block; }
#s6-hl { position:absolute; left:14px; top:__MIYpx; width:312px; height:52px; border-radius:16px; background:linear-gradient(95deg, rgba(210,255,122,.30), rgba(67,224,194,.14)); border:1px solid rgba(210,255,122,.45); box-shadow:0 8px 30px rgba(120,230,150,.18); }
.s6-mi { position:relative; height:__MIHpx; line-height:52px; font:500 23px 'Inter',sans-serif; color:rgba(245,247,250,.6); padding:0 16px; white-space:nowrap; }
#s6-pages { position:absolute; left:380px; top:96px; right:36px; bottom:24px; }
.s6-pg { position:absolute; inset:0; }
.s6-h { font:700 54px 'Inter',sans-serif; letter-spacing:-0.045em; }
.s6-sub { font:500 24px 'Inter',sans-serif; color:rgba(245,247,250,.6); margin:10px 0 26px; }
#s6-grid { display:grid; grid-template-columns:repeat(6,1fr); gap:14px; }
.s6-st { border-radius:18px; overflow:hidden; position:relative; height:340px; border:1px solid rgba(255,255,255,.2); box-shadow:0 18px 40px rgba(0,0,0,.4); }
.s6-st img { width:100%; height:100%; object-fit:cover; display:block; }
.s6-st span { position:absolute; left:8px; right:8px; bottom:8px; font:700 17px 'Inter',sans-serif; padding:7px 8px; border-radius:10px; background:rgba(5,7,10,.6); text-align:center; white-space:nowrap; }
#s6-gridcta { display:flex; gap:12px; margin-top:22px; }
#s6-gridcta span, .s6-chip { font:600 22px 'Inter',sans-serif; padding:10px 18px; border-radius:999px; background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.14); }
#s6-dna { display:flex; align-items:center; gap:26px; }
#s6-ref { width:190px; height:338px; border-radius:20px; overflow:hidden; position:relative; border:1px solid rgba(255,255,255,.2); }
#s6-ref img { width:100%; height:100%; object-fit:cover; }
#s6-scan { position:absolute; left:0; right:0; top:0; height:6px; background:#D2FF7A; box-shadow:0 0 24px #D2FF7A; }
.s6-arrow { font:700 46px 'Inter',sans-serif; color:rgba(210,255,122,.85); }
#s6-chips { display:flex; flex-direction:column; gap:14px; }
#s6-dnacard { width:300px; padding:24px; border-radius:26px; }
#s6-dnacard b { display:block; font:700 30px 'Inter',sans-serif; margin-bottom:12px; background:linear-gradient(95deg,#D2FF7A,#43E0C2); -webkit-background-clip:text; background-clip:text; color:transparent; }
.s6-rule { font:500 21px/1.5 'Inter',sans-serif; color:rgba(245,247,250,.82); }
#s6-steps { display:flex; gap:12px; margin:14px 0 24px; }
#s6-steps span { font:600 21px 'Inter',sans-serif; padding:9px 16px; border-radius:999px; background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.12); color:rgba(245,247,250,.8); }
.s6-f { margin-bottom:18px; }
.s6-flab { font:600 21px 'Inter',sans-serif; color:rgba(245,247,250,.6); margin-bottom:8px; }
.s6-fi { position:relative; height:68px; border-radius:20px; background:rgba(0,0,0,.25); border:1px solid rgba(255,255,255,.14); padding:0 24px; display:flex; align-items:center; }
.s6-ft { font:600 29px 'Inter',sans-serif; color:#F5F7FA; white-space:nowrap; clip-path:inset(0 100% 0 0); }
.s6-car { width:3px; height:34px; background:#D2FF7A; margin-left:4px; opacity:0; }
#s6-copy { position:absolute; left:0; bottom:0; display:flex; align-items:center; gap:14px; background:linear-gradient(95deg,#D2FF7A,#43E0C2); color:#05070A; font:700 32px 'Inter',sans-serif; padding:20px 38px; border-radius:999px; box-shadow:0 18px 50px rgba(120,230,150,.35), inset 0 1px 0 rgba(255,255,255,.6); }
#s6-toast { position:absolute; left:780px; top:880px; font:600 28px 'Inter',sans-serif; padding:14px 26px; border-radius:999px; z-index:30; }
#s6-pill { position:absolute; left:1350px; top:130px; width:490px; height:150px; border-radius:75px; overflow:hidden; }
#s6-gt { position:absolute; left:44px; top:40px; font:600 54px 'JetBrains Mono',monospace; color:rgba(245,247,250,.55); }
#s6-words { position:absolute; left:120px; top:0; }
#s6-words div { height:150px; line-height:150px; font:700 90px 'Inter',sans-serif; letter-spacing:-0.045em; background:linear-gradient(95deg,#D2FF7A,#43E0C2); -webkit-background-clip:text; background-clip:text; color:transparent; }
#s6-claude { position:absolute; left:1350px; top:320px; width:490px; height:640px; border-radius:40px; }
#s6-ch { display:flex; align-items:center; gap:12px; padding:30px 30px 0; font:700 32px 'Inter',sans-serif; }
#s6-ch i { width:18px; height:18px; border-radius:50%; background:#D97757; }
#s6-chsub { padding:6px 30px 0; font:500 22px 'Inter',sans-serif; color:rgba(245,247,250,.55); }
#s6-in { position:absolute; left:24px; right:24px; bottom:24px; height:96px; border-radius:30px; background:rgba(0,0,0,.28); border:1px solid rgba(255,255,255,.16); display:flex; align-items:center; padding:0 24px; font:500 24px 'Inter',sans-serif; color:rgba(245,247,250,.45); }
#s6-send { position:absolute; right:18px; top:16px; width:62px; height:62px; border-radius:50%; background:linear-gradient(135deg,#D2FF7A,#43E0C2); }
#s6-send b { position:absolute; left:23px; top:19px; border-left:20px solid #05070A; border-top:12px solid transparent; border-bottom:12px solid transparent; }
#s6-card { position:absolute; left:600px; top:540px; width:660px; padding:26px 30px; border-radius:30px; z-index:35; }
.s6-pl { font:500 21px/1.55 'JetBrains Mono',monospace; color:rgba(245,247,250,.78); white-space:nowrap; }
.s6-pl0 { color:#D2FF7A; font-weight:700; margin-bottom:6px; }
.s6-bar { position:absolute; top:0; width:386px; height:1080px; z-index:60; }
""".replace("__MIY", str(MI_Y - 64)).replace("__MIH", str(MI_H)), f"""
<div id="s6-cam" class="s6-cam">
  <div id="s6-win" class="s6-glass">
    <div id="s6-top"><i style="background:#FF5F57"></i><i style="background:#FEBC2E"></i><i style="background:#28C840"></i><span id="s6-ttl">App Kau — Nama Brand</span></div>
    <div id="s6-side"><img src="assets/img/logo.png"><div id="s6-hl"></div>{menu6_html}</div>
    <div id="s6-pages">
      <div class="s6-pg" id="s6-pA">
        <div class="s6-h">Galeri Style.</div>
        <div class="s6-sub">Preview, copy prompt, guna.</div>
        <div id="s6-grid">{grid6}</div>
        <div id="s6-gridcta"><span>▶ Preview 5 saat</span><span>⧉ Copy prompt</span><span>↓ Download skill</span></div>
      </div>
      <div class="s6-pg" id="s6-pB">
        <div class="s6-h">Reference → DNA.</div>
        <div class="s6-sub">Ambil cara edit, bukan copy video asal.</div>
        <div id="s6-dna">
          <div id="s6-ref"><img src="assets/vault/p1.jpg"><div id="s6-scan"></div></div>
          <div class="s6-arrow">→</div>
          <div id="s6-chips"><span class="s6-chip">Pacing</span><span class="s6-chip">Text</span><span class="s6-chip">Motion</span><span class="s6-chip">Audio</span></div>
          <div class="s6-arrow">→</div>
          <div id="s6-dnacard" class="s6-glass"><b>Editing DNA</b><div class="s6-rule">Rule yang boleh diguna</div><div class="s6-rule">pada footage sendiri,</div><div class="s6-rule">dalam project yang sama.</div></div>
        </div>
      </div>
      <div class="s6-pg" id="s6-pC">
        <div class="s6-h">Fast Track · Motion Ad</div>
        <div id="s6-steps"><span>1 · Bahan + brief</span><span>2 · Preview gambar</span><span>3 · Approve → MP4</span></div>
        {fields6_html}
        <div id="s6-copy">⧉ Copy prompt</div>
      </div>
    </div>
  </div>
  <div id="s6-pill" class="s6-glass"><div id="s6-gt">&gt;</div><div id="s6-words"><div>Isi</div><div>Copy</div><div>Paste</div></div></div>
  <div id="s6-claude" class="s6-glass">
    <div id="s6-ch"><i></i>Claude</div><div id="s6-chsub">Claude · projek kau</div>
    <div id="s6-in"><span id="s6-ph">Paste prompt di sini…</span><div id="s6-send"><b></b></div></div>
  </div>
  <div id="s6-card" class="s6-glass" data-layout-ignore>{prompt6_html}</div>
  <div id="s6-toast" class="s6-glass">✓ Prompt disalin</div>
  {floats("s6", [(1290, 40, 92, 7, "⌘"), (30, 990, 110, 9, "✦"), (1820, 990, 80, 0, "▶")])}
  {cur6}
</div>
""", """
const MI = (i) => (64 + 26 + 100 + i * 58);     // menu row y inside the window
const WX = 80, WY = 130;                         // window origin on the canvas
tl.fromTo("#s6-cam", { scale: 1, x: 0 }, { scale: 1.04, x: 20, duration: 1.55, ease: "power1.inOut", transformOrigin: "30% 50%" }, 0);
tl.to("#s6-cam", { scale: 1.07, x: 10, duration: 0.6, ease: "expo.out", transformOrigin: "35% 60%" }, 1.55);
tl.to("#s6-cam", { scale: 1.09, x: -40, duration: 0.5, ease: "expo.out" }, 2.42);
tl.to("#s6-cam", { scale: 1.05, x: -80, duration: 0.6, ease: "expo.inOut" }, 3.0);
""" + floats_js("s6", 0.2, 3.75) + """
tl.fromTo("#s6-win", { opacity: 0, rotationY: 26, x: -160, scale: 0.94 }, { opacity: 1, rotationY: 7, x: 0, scale: 1, duration: 0.7, ease: "expo.out" }, 0.0);
tl.fromTo(".s6-mi", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.5, ease: "expo.out", stagger: 0.03 }, 0.1);
tl.fromTo("#s6-pill", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.6, ease: "back.out(1.4)" }, 0.45);
tl.fromTo("#s6-claude", { opacity: 0, x: 80 }, { opacity: 1, x: 0, duration: 0.7, ease: "expo.out" }, 0.6);
tl.set(["#s6-pA", "#s6-pB", "#s6-pC"], { opacity: 0 }, 0);

// click helper: cursor travels to a menu row, presses, highlight slides there, page swaps
const clickMenu = (i, t, pageOut, pageIn) => {
  tl.to("#s6-cur", { x: WX + 120, y: WY + MI(i) + 12, duration: 0.2, ease: "power3.inOut" }, t - 0.2);
  tl.to("#s6-cur", { scale: 0.85, duration: 0.05, yoyo: true, repeat: 1, ease: "power2.inOut" }, t);
  tl.to("#s6-hl", { y: (i - 0) * 58, duration: 0.3, ease: "expo.out" }, t);
  tl.to("#s6-m" + i, { color: "#F5F7FA", fontWeight: 700, duration: 0.15 }, t);
  if (pageOut) tl.to(pageOut, { opacity: 0, x: -40, filter: "blur(10px)", duration: 0.15, ease: "power2.in" }, t);
  tl.fromTo(pageIn, { opacity: 0, x: 60, filter: "blur(14px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, t + 0.06);
};
tl.fromTo("#s6-cur", { x: 1500, y: 1100 }, { x: WX + 160, y: WY + MI(3) + 30, duration: 0.12, ease: "power3.out" }, 0.0);
tl.fromTo("#s6-hl", { y: 3 * 58, opacity: 0 }, { y: 3 * 58, opacity: 1, duration: 0.02 }, 0.3);
// 1) Repo Styles -> style grid
clickMenu(3, 0.32, null, "#s6-pA");
tl.fromTo(".s6-st", { opacity: 0, y: 40, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "expo.out", stagger: 0.035 }, 0.4);
tl.to("#s6-m3", { color: "rgba(245,247,250,.6)", fontWeight: 500, duration: 0.1 }, 0.86);
// 2) Reference -> DNA -> Editing DNA
clickMenu(2, 0.86, "#s6-pA", "#s6-pB");
tl.fromTo("#s6-scan", { y: 0 }, { y: 330, duration: 0.45, ease: "power1.inOut" }, 0.95);
tl.fromTo(".s6-chip", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.3, ease: "expo.out", stagger: 0.05 }, 1.0);
tl.fromTo("#s6-dnacard", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.4, ease: "expo.out" }, 1.15);
tl.to("#s6-m2", { color: "rgba(245,247,250,.6)", fontWeight: 500, duration: 0.1 }, 1.4);
// 3) Fast Track -> form, then isi / copy / paste
clickMenu(1, 1.4, "#s6-pB", "#s6-pC");
const typing = [[0, 1.6, 0.3, 980], [1, 1.92, 0.3, 1000], [2, 2.24, 0.16, 860]];
typing.forEach(([k, t, d, cx]) => {
  tl.fromTo("#s6-t" + k, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: d, ease: "steps(12)" }, t);
  tl.fromTo("#s6-c" + k, { opacity: 0 }, { opacity: 1, duration: 0.01 }, t);
  tl.to("#s6-c" + k, { opacity: 0, duration: 0.01 }, t + d + 0.02);
  tl.to("#s6-cur", { x: cx, y: WY + 96 + 186 + k * 112, duration: d, ease: "power1.inOut" }, t);
});
tl.fromTo("#s6-words", { y: 150 }, { y: 0, duration: 0.35, ease: "back.out(1.4)" }, 1.92);
tl.to("#s6-cur", { x: WX + 380 + 150, y: WY + 830 - 70, duration: 0.12, ease: "power3.inOut" }, 2.3);
tl.to("#s6-copy", { scale: 0.92, duration: 0.07, yoyo: true, repeat: 1, ease: "power2.inOut" }, 2.44);
tl.to("#s6-words", { y: -150, duration: 0.35, ease: "back.out(1.4)" }, 2.42);
tl.fromTo("#s6-card", { opacity: 0, scale: 0.3, x: -200, y: 250, rotation: 0 }, { opacity: 1, scale: 1, x: 0, y: 0, rotation: -4, duration: 0.47, ease: "expo.out" }, 2.47);
tl.fromTo(".s6-pl", { opacity: 0, x: -14 }, { opacity: 1, x: 0, duration: 0.3, ease: "expo.out", stagger: 0.03 }, 2.55);
tl.fromTo("#s6-toast", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }, 2.52);
tl.to("#s6-toast", { opacity: 0, duration: 0.2 }, 3.0);
tl.to("#s6-words", { y: -300, duration: 0.35, ease: "back.out(1.4)" }, 3.09);
tl.to("#s6-cur", { x: 1500, y: 860, duration: 0.3, ease: "power3.inOut" }, 2.9);
tl.to("#s6-card", { x: 665, y: 50, scale: 0.68, rotation: 0, duration: 0.42, ease: "expo.inOut" }, 2.95);
tl.to("#s6-ph", { opacity: 0, duration: 0.1 }, 3.2);
tl.fromTo("#s6-in", { boxShadow: "0 0 0 0 rgba(210,255,122,0)" }, { boxShadow: "0 0 0 3px rgba(210,255,122,.9), 0 0 50px rgba(120,230,150,.35)", duration: 0.25, ease: "power2.out" }, 3.2);
tl.to("#s6-send", { scale: 1.18, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.inOut" }, 3.3);
""")
SCENES.append(("s6-vault", 29.90, 3.75))


# ---------------------------------------------------------------- s7 styles (33.50 – 36.95)
styles = [f"clip{(i % 6) + 1}" for i in range(15)]  # placeholder clips; use the real ones
tiles7 = "".join(f'<div class="s7-tile"><video id="s7-v{i}" class="clip" muted playsinline data-start="0" data-duration="3.3" '
                 f'data-track-index="{i + 1}" src="assets/clips/{s}.mp4"></video></div>' for i, s in enumerate(styles))
bars7 = "".join(f'<div class="s7-bar" style="left:{i * 384}px;background:{c}"></div>' for i, c in enumerate(["linear-gradient(180deg,#D2FF7A,#9BEF5A)", "linear-gradient(180deg,#43E0C2,#2BB59C)", "#F5F7FA", "linear-gradient(180deg,#7C8CFF,#5A6CF0)", "linear-gradient(180deg,#D2FF7A,#43E0C2)"]))
scene("s7-styles", """
#s7-n { position:absolute; left:130px; top:150px; font-size:380px; line-height:.9; }
#s7-l { position:absolute; left:150px; top:520px; font-size:88px; }
#s7-sub { position:absolute; left:154px; top:640px; font:500 34px 'Inter',sans-serif; color:var(--grey); width:560px; }
#s7-wall { position:absolute; left:820px; top:70px; width:1000px; height:940px; perspective:1500px; }
#s7-plane { position:absolute; inset:0; display:grid; grid-template-columns:repeat(5,168px); grid-auto-rows:298px; gap:18px; justify-content:center; align-content:center; }
.s7-tile { border-radius:22px; overflow:hidden; background:#111; border:1px solid rgba(255,255,255,.2); box-shadow:0 24px 50px rgba(0,0,0,.5); }
.s7-tile video { width:100%; height:100%; object-fit:cover; display:block; }
.s7-bar { position:absolute; top:0; width:386px; height:1080px; z-index:60; }
""", f"""
<div id="s7-cam" class="s7-cam">
  <div id="s7-n" class="s7-head s7-lime">15</div>
  <div id="s7-l" class="s7-head">STYLE VIDEO</div>
  <div id="s7-sub">Dah siap untuk korang guna.</div>
  <div id="s7-wall"><div id="s7-plane">{tiles7}</div></div>
</div>
""", """
tl.fromTo("#s7-plane", { rotationY: -24, rotationX: 8, x: 60 }, { rotationY: -12, rotationX: 4, x: 0, duration: 3.3, ease: "none" }, 0);
tl.fromTo(".s7-tile", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.4)", stagger: { each: 0.05, from: "center" } }, 0.18);
tl.fromTo("#s7-n", { opacity: 0, scale: 1.6, filter: "blur(20px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out", transformOrigin: "0% 50%" }, 0.08);
tl.fromTo("#s7-l", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 0.53);
tl.fromTo("#s7-sub", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 1.77);
""")
SCENES.append(("s7-styles", 33.65, 3.30))

# ---------------------------------------------------------------- s8 who (36.95 – 41.70)
shop_svg = """<svg width="240" height="200" viewBox="0 0 240 200" fill="none" stroke="#B4F557" stroke-width="8" stroke-linejoin="round" stroke-linecap="round">
<path d="M30 70 L50 20 H190 L210 70 Z"/><path d="M30 70 q22 26 45 0 q22 26 45 0 q22 26 45 0 q22 26 45 0"/><path d="M45 92 V180 H195 V92"/><path d="M95 180 V125 H145 V180"/></svg>"""
scene("s8-who", """
#s8-kick { position:absolute; left:0; right:0; top:110px; text-align:center; font-size:32px; }
#s8-stage { position:absolute; inset:0; perspective:1500px; }
.s8-card { position:absolute; top:200px; width:680px; height:560px; border-radius:36px; overflow:hidden; }
#s8-own { left:240px; } #s8-team { left:1000px; }
#s8-own .s8-ico { height:340px; display:flex; align-items:center; justify-content:center; background:radial-gradient(circle at 50% 60%, rgba(180,245,87,.22), transparent 70%); }
#s8-team img { width:100%; height:340px; object-fit:cover; display:block; }
.s8-ct { font:700 64px 'Inter',sans-serif; letter-spacing:-0.02em; padding:44px 44px 0; }
#s8-tag { position:absolute; left:0; right:0; top:830px; text-align:center; }
#s8-tag span { display:inline-block; background:linear-gradient(95deg,#D2FF7A,#43E0C2); color:#05070A; border-radius:999px !important; font:700 60px 'Inter',sans-serif; padding:18px 40px; border-radius:20px; letter-spacing:-0.02em; }
""", f"""
<div id="s8-cam" class="s8-cam">
  <div id="s8-kick" class="s8-kick">Sesuai untuk</div>
  <div id="s8-stage">
    <div class="s8-card s8-glass" id="s8-own"><div class="s8-ico">{shop_svg}</div><div class="s8-ct">Owner SME</div></div>
    <div class="s8-card s8-glass" id="s8-team"><img src="assets/img/team.jpg"><div class="s8-ct">Team marketing</div></div>
  </div>
  <div id="s8-tag"><span id="s8-tagi">Tak pernah edit video? Boleh.</span></div>
</div>
""", """
tl.fromTo("#s8-cam", { scale: 1.03 }, { scale: 1, duration: 4.75, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo("#s8-kick", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 0.02);
tl.fromTo("#s8-own", { opacity: 0, y: 100, rotationX: 25 }, { opacity: 1, y: 0, rotationX: 0, duration: 0.6, ease: "expo.out" }, 0.8);
tl.fromTo("#s8-team", { opacity: 0, y: 100, rotationX: 25 }, { opacity: 1, y: 0, rotationX: 0, duration: 0.6, ease: "expo.out" }, 1.82);
tl.fromTo("#s8-tagi", { opacity: 0, scale: 0.5, rotation: -6 }, { opacity: 1, scale: 1, rotation: -2, duration: 0.4, ease: "back.out(1.4)" }, 3.28);
""")
SCENES.append(("s8-who", 36.95, 4.75))

# ---------------------------------------------------------------- s9 trust (41.70 – 45.48)
scene_rows = SCENES + [("s9-trust", 41.70, 3.78), ("s10-offer", 45.48, 5.02), ("s11-cta", 50.50, 6.50)]
blocks9 = ""
for sid, st, du in scene_rows:
    blocks9 += f'<div class="s9-blk" style="left:{st / 57 * 1500:.1f}px;width:{du / 57 * 1500 - 4:.1f}px"><span>{sid}</span></div>'
wave = "".join(f'<i style="height:{12 + (k * 37 % 46)}px"></i>' for k in range(150))
scene("s9-trust", """
#s9-frame { position:absolute; left:320px; top:150px; width:1280px; height:720px; border-radius:40px; overflow:hidden; background:#05070A; box-shadow:0 40px 90px rgba(30,45,70,.3); box-shadow:0 40px 90px rgba(0,0,0,.6); }
#s9-frame .s9-ib { position:absolute; inset:0; background-image:radial-gradient(rgba(181,188,176,0.12) 1.6px, transparent 1.6px); background-size:30px 30px; }
#s9-frame img { position:absolute; left:340px; top:170px; width:600px; }
#s9-prog { position:absolute; left:40px; right:40px; bottom:36px; height:8px; background:#20271B; border-radius:4px; }
#s9-progf { width:78%; height:100%; background:linear-gradient(90deg,#D2FF7A,#43E0C2); border-radius:4px; }
#s9-chip { position:absolute; left:320px; top:90px; font:600 30px 'Inter',sans-serif; color:var(--grey); letter-spacing:.02em; }
#s9-head { position:absolute; left:800px; top:150px; width:1000px; font-size:104px; }
#s9-head span { display:inline-block; }
#s9-tag { position:absolute; left:806px; top:400px; font:500 28px 'JetBrains Mono',monospace; color:var(--grey); }
#s9-ed { position:absolute; left:150px; top:540px; width:1620px; height:400px; border-radius:36px; padding:30px 60px; }
#s9-ruler { font:500 18px 'JetBrains Mono',monospace; color:#6E786A; display:flex; justify-content:space-between; width:1500px; margin-bottom:16px; }
#s9-lane { position:relative; width:1500px; height:110px; }
.s9-blk { position:absolute; top:0; height:110px; background:linear-gradient(160deg, rgba(210,255,122,.28), rgba(67,224,194,.12)); border:1px solid rgba(210,255,122,.4); border-radius:14px; overflow:hidden; }
.s9-blk span { position:absolute; left:10px; top:10px; font:500 16px 'JetBrains Mono',monospace; color:var(--lime); white-space:nowrap; transform-origin:0 0; }
#s9-wave { display:flex; align-items:center; gap:4px; width:1500px; height:90px; margin-top:22px; }
#s9-wave i { flex:1; background:rgba(124,140,255,.6); border-radius:3px; }
#s9-ph { position:absolute; left:60px; top:30px; width:4px; height:340px; background:var(--lime); box-shadow:0 0 16px var(--lime); }
""", f"""
<div id="s9-cam" class="s9-cam">
  <div id="s9-chip">IKLAN INI</div>
  <div id="s9-frame"><div class="s9-ib"></div><img src="assets/img/logo.png"><div id="s9-prog"><div id="s9-progf"></div></div></div>
  <div id="s9-head" class="s9-head"><span id="s9-h1">DIBINA</span> <span id="s9-h2">GUNA</span><br><span id="s9-h3">CARA</span> <span id="s9-h4">YANG</span> <span id="s9-h5" class="s9-lime">SAMA.</span></div>
  <div id="s9-tag">HyperFrames + Claude</div>
  <div id="s9-ed" class="s9-glass"><div id="s9-ruler" data-layout-ignore><span>0s</span><span>10s</span><span>20s</span><span>30s</span><span>40s</span><span>50s</span></div>
    <div id="s9-lane" data-layout-ignore>{blocks9}</div><div id="s9-wave">{wave}</div><div id="s9-ph"></div></div>
</div>
""", """
tl.fromTo("#s9-frame", { opacity: 0, scale: 1.08 }, { opacity: 1, scale: 1, duration: 0.6, ease: "expo.out" }, 0.0);
tl.fromTo("#s9-chip", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 0.2);
tl.to("#s9-frame", { scale: 0.36, x: -540, y: -160, duration: 0.6, ease: "power3.inOut", transformOrigin: "50% 50%" }, 1.3);
tl.to("#s9-chip", { x: -170, y: 30, duration: 0.6, ease: "power3.inOut" }, 1.3);
tl.fromTo("#s9-ed", { opacity: 0, y: 120 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 1.45);
tl.fromTo(".s9-blk", { opacity: 0, scaleY: 0, transformOrigin: "50% 100%" }, { opacity: 1, scaleY: 1, duration: 0.6, ease: "expo.out", stagger: 0.04 }, 1.6);
tl.fromTo("#s9-wave i", { scaleY: 0 }, { scaleY: 1, duration: 0.3, ease: "power2.out", stagger: 0.003 }, 1.7);
tl.fromTo("#s9-ph", { x: 0 }, { x: 1180, duration: 2.0, ease: "none" }, 1.78);
[["#s9-h1", 2.02], ["#s9-h2", 2.4], ["#s9-h3", 2.65], ["#s9-h4", 3.02], ["#s9-h5", 3.29]].forEach(([id, t]) =>
  tl.fromTo(id, { opacity: 0, y: 50, filter: "blur(18px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, t));
tl.fromTo("#s9-tag", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 2.5);
""")
SCENES.append(("s9-trust", 41.70, 3.78))

# ---------------------------------------------------------------- s10 offer (45.48 – 50.50)
items = [("s10-i1", "▶", "Produk utama", "Apa yang student dapat"),
         ("s10-i2", "⌘", "Bonus 1", "Satu baris manfaat"),
         ("s10-i3", "✈", "Bonus 2", "Satu baris manfaat")]
items_html = "".join(f'<div class="s10-it s10-glass" id="{i}"><div class="s10-ic">{ic}</div><div><div class="s10-t">{t}</div><div class="s10-s">{s}</div></div><div class="s10-ck">✓</div></div>' for i, ic, t, s in items)
scene("s10-offer", """
#s10-bgi { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; opacity:.55; }
#s10-dim { position:absolute; inset:0; background:linear-gradient(90deg, rgba(5,7,10,.9) 0%, rgba(5,7,10,.65) 55%, rgba(5,7,10,.35) 100%); }
#s10-head { position:absolute; left:150px; top:150px; font-size:110px; }
#s10-head span { display:inline-block; }
#s10-list { position:absolute; left:150px; top:420px; width:900px; }
.s10-it { display:flex; align-items:center; gap:30px; height:130px; padding:0 30px; margin-bottom:18px; border-radius:30px; }
.s10-ic { width:84px; height:84px; border-radius:24px; background:linear-gradient(135deg,#D2FF7A,#43E0C2); color:#05070A; font:700 44px 'Inter',sans-serif; display:flex; align-items:center; justify-content:center; }
.s10-t { font:700 54px 'Inter',sans-serif; letter-spacing:-0.02em; }
.s10-s { font:500 28px 'Inter',sans-serif; color:var(--grey); margin-top:4px; }
.s10-ck { margin-left:auto; width:58px; height:58px; border-radius:50%; background:rgba(255,255,255,.9); color:#080B09; font:700 34px 'Inter',sans-serif; display:flex; align-items:center; justify-content:center; }
#s10-wrap { position:absolute; left:1120px; top:230px; width:700px; perspective:1500px; }
#s10-win { width:700px; border-radius:28px; overflow:hidden; }
#s10-chrome { height:40px; background:rgba(255,255,255,.08); display:flex; align-items:center; gap:9px; padding:0 16px; }
#s10-chrome i { width:12px; height:12px; border-radius:50%; background:#3A4236; }
#s10-chrome span { margin-left:16px; font:500 15px 'JetBrains Mono',monospace; color:#7D8678; }
#s10-win img { width:100%; display:block; }
""", f"""
<div id="s10-cam" class="s10-cam">
  <img id="s10-bgi" src="assets/img/site-blur.jpg"><div id="s10-dim"></div>
  <div id="s10-head" class="s10-head"><span id="s10-w1">Dapatkan</span> <span id="s10-w2">akses</span><br><span id="s10-w3" class="s10-lime">penuh.</span></div>
  <div id="s10-list">{items_html}</div>
  <div id="s10-wrap"><div id="s10-win" class="s10-glass"><div id="s10-chrome" data-layout-ignore><i></i><i></i><i></i><span>namabrand.com</span></div><img src="assets/img/site.jpg"></div></div>
</div>
""", """
tl.fromTo("#s10-cam", { scale: 1 }, { scale: 1.03, duration: 5.02, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo("#s10-bgi", { scale: 1.1 }, { scale: 1, duration: 5.02, ease: "none" }, 0);
[["#s10-w1", 0.02], ["#s10-w2", 0.63], ["#s10-w3", 1.1]].forEach(([id, t]) =>
  tl.fromTo(id, { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, t));
tl.fromTo("#s10-win", { opacity: 0, rotationY: -30, x: 120 }, { opacity: 1, rotationY: -12, x: 0, duration: 0.6, ease: "power3.out" }, 0.2);
[["#s10-i1", 1.48], ["#s10-i2", 2.66], ["#s10-i3", 3.45]].forEach(([id, t]) => {
  tl.fromTo(id, { opacity: 0, x: -50 }, { opacity: 1, x: 0, duration: 0.6, ease: "expo.out" }, t);
  tl.fromTo(id + " .s10-ck", { scale: 0 }, { scale: 1, duration: 0.25, ease: "back.out(1.4)" }, t + 0.25);
});
""")
SCENES.append(("s10-offer", 45.48, 5.02))

# ---------------------------------------------------------------- s11 cta (50.50 – 56.00)
logo11 = svg_inline("logo-build.svg", "s11-", view_box="100 320 1080 640",
                    extra_attr='id="s11-svg" width="864" height="512"')
sig = svg_inline("signature.svg", "s11-", extra_attr='id="s11-sigsvg" width="600" height="200"')
sig = sig.replace("<defs>", "<defs>", 1)
sig = re.sub(r"(<svg[^>]*>)", r'\1<defs><clipPath id="s11-cps"><rect id="s11-rs" x="0" y="0" width="0" height="300"/></clipPath></defs><g clip-path="url(#s11-cps)">', sig, count=1)
sig = sig.replace("</svg>", "</g></svg>")
words = "Mula edit video pertama korang hari ni.".split()
line11 = " ".join(f'<span id="s11-w{i}">{w}</span>' for i, w in enumerate(words))
scene("s11-cta", """
#s11-svg { position:absolute; left:120px; top:120px; overflow:visible; }
#s11-btn { position:absolute; left:150px; top:700px; background:linear-gradient(95deg,#D2FF7A,#43E0C2); color:#05070A; font:700 54px 'Inter',sans-serif; padding:26px 56px; border-radius:999px; letter-spacing:-0.03em; box-shadow:0 20px 60px rgba(120,230,150,.35), inset 0 1px 0 rgba(255,255,255,.6); }
#s11-ring { position:absolute; left:150px; top:700px; width:500px; height:120px; border-radius:999px; border:3px solid rgba(210,255,122,.9); opacity:0; }
#s11-line { position:absolute; left:154px; top:870px; font:600 46px 'Inter',sans-serif; }
#s11-line span { display:inline-block; }
#s11-dev { position:absolute; left:1000px; top:110px; width:820px; height:626px; border-radius:40px; overflow:hidden; padding:12px; }
#s11-dev img { border-radius:28px; }
#s11-dev img { width:100%; height:100%; object-fit:cover; display:block; }
#s11-sigsvg { position:absolute; left:1120px; top:792px; }
#s11-by { position:absolute; left:1130px; top:768px; font:600 28px 'Inter',sans-serif; color:var(--grey); letter-spacing:.02em; }
""", f"""
<div id="s11-cam" class="s11-cam">
  {logo11}
  <div id="s11-ring"></div>
  <div id="s11-btn">Dapatkan Sekarang →</div>
  <div id="s11-line">{line11}</div>
  <div id="s11-dev" class="s11-glass"><img src="assets/img/endcard.jpg"></div>
  <div id="s11-by">Diajar oleh</div>
  {sig}
  {floats("s11", [(40, 40, 96, 10, "✦"), (890, 80, 116, 4, "▶"), (1770, 40, 92, 0, "⌘"), (1840, 800, 120, 8, "◎"), (880, 770, 84, 0, "✎"), (760, 960, 118, 6, "✦")])}
  {CURSOR.replace("__S", "s11")}
</div>
""", """
tl.fromTo("#s11-cam", { scale: 1 }, { scale: 1.03, duration: 6.5, ease: "none", transformOrigin: "50% 50%" }, 0);
""" + floats_js("s11", 0.2, 6.5) + """
tl.fromTo("#s11-svg", { opacity: 0, scale: 0.92 }, { opacity: 1, scale: 1, duration: 0.6, ease: "expo.out", transformOrigin: "0% 0%" }, 0.0);
tl.fromTo("#s11-dev", { opacity: 0, x: 120, rotation: 3 }, { opacity: 1, x: 0, rotation: 0, duration: 0.6, ease: "expo.out" }, 0.05);
tl.fromTo("#s11-dev img", { scale: 1.08 }, { scale: 1, duration: 6.5, ease: "none" }, 0);
tl.fromTo("#s11-btn", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(1.4)" }, 0.0);
tl.fromTo("#s11-cur", { x: 900, y: 1000 }, { x: 520, y: 760, duration: 0.6, ease: "expo.out" }, 0.0);
tl.to("#s11-btn", { scale: 0.93, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.inOut", transformOrigin: "50% 50%" }, 0.3);
tl.fromTo("#s11-ring", { opacity: 0.9, scale: 1 }, { opacity: 0, scale: 1.35, duration: 0.5, ease: "power2.out", transformOrigin: "50% 50%" }, 0.32);
tl.to("#s11-cur", { x: 700, y: 1000, opacity: 0, duration: 0.5, ease: "power2.in" }, 0.7);
const wt = [0.85, 1.07, 1.36, 1.89, 2.23, 2.67, 3.04];
wt.forEach((t, i) => tl.fromTo("#s11-w" + i, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, t));
tl.fromTo("#s11-by", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 2.0);
tl.fromTo("#s11-rs", { attr: { width: 0 } }, { attr: { width: 900 }, duration: 1.4, ease: "power1.inOut" }, 2.1);
[0.6, 1.0, 1.4, 1.8, 2.2, 2.6, 3.0, 3.4, 3.8, 4.2, 4.6, 5.0].forEach((t, i) => tl.to("#s11-lg_us", { opacity: i % 2 ? 1 : 0, duration: 0.01 }, t));
""")
SCENES.append(("s11-cta", 50.50, 6.50))

# ---------------------------------------------------------------- root
hosts = "\n".join(
    f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" '
    f'data-duration="{round(du + (T_SLIDE if (sid, ORDER[i + 1] if i + 1 < len(ORDER) else None) in SLIDES else 0), 2)}" data-track-index="{i + 1}" data-track-kind="graphics" data-width="1920" data-height="1080"></div>'
    for i, (sid, st, du) in enumerate(SCENES))
root = f"""<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #080B09; }}
      #root {{ width: 100%; height: 100%; position: relative; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="57" data-width="1920" data-height="1080">
{hosts}
      <audio id="vo" class="clip" data-start="0" data-track-index="20" data-volume="1" src="assets/audio/vo.mp3"></audio>
<!--AUDIO-->
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
audio_extra = (HERE / "audio_tags.html").read_text() if (HERE / "audio_tags.html").exists() else ""  # written by scripts/build_audio.py
(HF / "index.html").write_text(root.replace("<!--AUDIO-->", audio_extra))
print("scenes:", [s[0] for s in SCENES])
