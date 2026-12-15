"""Kit Video AI (Beginner) — High Motion UI build (9 scenes, 16:9, 33.5 s).

Based on .claude/skills/high-motion-ui/template/build_example.py (helpers kept: scene(), floats(), CURSOR,
themes, board slides, glass). Accent = the brand's yellow (#FED600) instead of the template lime.
Every anchor is a VO word time from hf/assets/audio/transcript.json, written as scene-local seconds.
Writes hf/index.html + hf/compositions/*.html.
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).parent
HF = HERE / "hf"
(HF / "compositions").mkdir(parents=True, exist_ok=True)

GRAD = "linear-gradient(95deg,#FFEB7A 0%,#FED600 45%,#FFB21E 100%)"
GRAD_L = "linear-gradient(95deg,#D9A300,#C46A00)"
TOKENS = """
:root { --line:rgba(255,255,255,.12); --lime:#FED600; --ink:#F5F7FA; --grey:rgba(245,247,250,.62); --warn:#FF5A4E; }
"""
BASE = """
#root { position:absolute; inset:0; overflow:hidden; background:transparent; color:var(--ink); font-family:'Inter',sans-serif; }
.__S-board { position:absolute; inset:0; overflow:hidden; background:#05070A; color:var(--ink); }
.__S-bg { position:absolute; inset:-12%; background:
  radial-gradient(38% 42% at 18% 82%, rgba(254,214,0,.24), transparent 70%),
  radial-gradient(36% 40% at 84% 16%, rgba(255,150,40,.20), transparent 70%),
  radial-gradient(34% 38% at 72% 84%, rgba(96,118,255,.16), transparent 70%),
  radial-gradient(30% 30% at 40% 10%, rgba(255,255,255,.05), transparent 70%), #05070A; }
.__S-cam { position:absolute; inset:0; }
.__S-head { font-family:'Inter',sans-serif; font-weight:700; letter-spacing:-0.045em; line-height:0.98; }
.__S-mono { font-family:'JetBrains Mono',monospace; }
.__S-lime { background:__GRAD; -webkit-background-clip:text; background-clip:text; color:transparent; }
.__S-kick { font-family:'Inter',sans-serif; font-weight:700; font-size:32px; letter-spacing:0.02em; color:var(--grey); }
.__S-glass { background:linear-gradient(160deg, rgba(255,255,255,.13), rgba(255,255,255,.04)) !important; border:1px solid rgba(255,255,255,.16) !important;
  backdrop-filter:blur(34px) saturate(170%); -webkit-backdrop-filter:blur(34px) saturate(170%);
  box-shadow:0 30px 80px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.22) !important; }
.__S-fl { position:absolute; border-radius:30%; display:flex; align-items:center; justify-content:center; color:#FFF3B0;
  background:linear-gradient(150deg, rgba(255,255,255,.22), rgba(255,255,255,.04)); border:1px solid rgba(255,255,255,.25);
  backdrop-filter:blur(20px); -webkit-backdrop-filter:blur(20px); box-shadow:0 24px 60px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.35); }
.__S-btn { background:__GRAD; color:#05070A; border-radius:999px; font-weight:700; box-shadow:0 20px 60px rgba(254,214,0,.30), inset 0 1px 0 rgba(255,255,255,.6); }
""".replace("__GRAD", GRAD)

LIGHT_CSS = """
.__S-board.light { background:#EEF2F6; --ink:#0B0F14; --grey:rgba(11,15,20,.6); --lime:#B98A00; --line:rgba(11,15,20,.1); }
.__S-board.light .__S-bg { background:
  radial-gradient(38% 42% at 18% 82%, rgba(254,214,0,.42), transparent 70%),
  radial-gradient(36% 40% at 84% 16%, rgba(255,170,60,.32), transparent 70%),
  radial-gradient(34% 38% at 72% 84%, rgba(120,140,255,.22), transparent 70%), #EEF2F6; }
.__S-board.light .__S-glass { background:linear-gradient(160deg, rgba(255,255,255,.9), rgba(255,255,255,.58)) !important; border:1px solid rgba(255,255,255,.95) !important;
  box-shadow:0 30px 80px rgba(30,45,70,.14), inset 0 1px 0 #fff !important; }
.__S-board.light .__S-lime { background:__GRADL; -webkit-background-clip:text; background-clip:text; color:transparent; }
.__S-board.light .__S-fl { color:#8A6500; background:linear-gradient(150deg, rgba(255,255,255,.95), rgba(255,255,255,.55)); border:1px solid #fff; box-shadow:0 24px 60px rgba(30,45,70,.16), inset 0 1px 0 #fff; }
""".replace("__GRADL", GRAD_L)

CURSOR = """<div id="__S-cur" class="__S-cur" data-layout-ignore style="position:absolute;left:0;top:0;width:200px;height:110px;z-index:80">
  <svg width="40" height="56" viewBox="-2 -2 40 56"><polygon points="0,0 0,44 12,33 21,52 29,48 20,30 36,30" fill="#F7F8F3" stroke="#080B09" stroke-width="2.5"/></svg>
  <div style="position:absolute;left:30px;top:46px;background:#FED600;color:#05070A;font:700 22px 'Inter',sans-serif;padding:6px 14px;border-radius:10px;white-space:nowrap">Korang</div>
</div>"""

T_SLIDE = 0.55
ORDER = ["s1-hook", "s2-pening", "s3-kit", "s4-ladder", "s5-support", "s6-silibus", "s7-bonus", "s8-lifetime", "s9-cta"]
# Scene starts on the ORIGINAL VO's word times; the silent gaps listed in CUTS were then cut out of the VO
# (hf/assets/audio/vo.mp3), so every time is passed through warp(): starts, scene-local anchors and SFX cues.
START_ORIG = {"s1-hook": 0.0, "s2-pening": 2.86, "s3-kit": 6.44, "s4-ladder": 9.40, "s5-support": 13.62,
              "s6-silibus": 16.44, "s7-bonus": 20.20, "s8-lifetime": 24.56, "s9-cta": 28.54}
CUTS = [(0.10, 0.45), (16.85, 0.23), (22.78, 0.36), (25.16, 0.15)]  # (original time, seconds removed)


def warp(t):
    out = t
    for cs, ln in CUTS:
        if t >= cs + ln:
            out -= ln
        elif t > cs:
            out -= t - cs
    return out


START = {sid: round(warp(t), 2) for sid, t in START_ORIG.items()}
VO_LEN = 29.9
TOTAL = 31.3  # VO ends 29.66; the end card holds ~1.6 s more over the music fade
DUR = {sid: round((START[ORDER[i + 1]] if i + 1 < len(ORDER) else TOTAL) - START[sid], 2) for i, sid in enumerate(ORDER)}
LIGHT = {"s2-pening", "s5-support", "s8-lifetime"}
SLIDES = {("s1-hook", "s2-pening"): "left", ("s2-pening", "s3-kit"): "up", ("s4-ladder", "s5-support"): "left",
          ("s5-support", "s6-silibus"): "down", ("s7-bonus", "s8-lifetime"): "right", ("s8-lifetime", "s9-cta"): "up"}
OFF = {"left": ("x", 1920), "right": ("x", -1920), "up": ("y", 1080), "down": ("y", -1080)}


def warp_js(sid, js):
    """Move every timeline position in a scene by the VO cuts that fall inside that scene."""
    t0 = START_ORIG[sid]
    wl = lambda t: round(warp(t0 + t) - warp(t0), 2)
    js = re.sub(r"\}, (\d+(?:\.\d+)?)\);", lambda m: f"}}, {wl(float(m.group(1)))});", js)
    js = re.sub(r"clickMenu\((\d), (\d+(?:\.\d+)?),", lambda m: f"clickMenu({m.group(1)}, {wl(float(m.group(2)))},", js)
    return js


def scene(sid, css, html, js):
    js = warp_js(sid, js)
    p = sid.split("-")[0]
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
{TOKENS}{BASE}{LIGHT_CSS if light else ""}{css}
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


def floats(p, spots):
    html = ""
    for k, (x, y, size, blur, ico) in enumerate(spots):
        html += (f'<div class="{p}-fl {p}-flk" id="{p}-f{k}" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;'
                 f'font-size:{int(size * 0.42)}px;filter:blur({blur}px);z-index:{40 if blur < 3 else 1}" data-layout-ignore>{ico}</div>')
    return html


def floats_js(p, t0, dur):
    return (f'tl.fromTo(".{p}-flk", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.9, ease: "expo.out", stagger: 0.07 }}, {t0});\n'
            f'tl.fromTo(".{p}-flk", {{ y: 30, rotation: -6 }}, {{ y: -50, rotation: 6, duration: {dur}, ease: "none", stagger: 0.1, immediateRender: false }}, 0);\n')


def blur_in(ids_times, y=50, dur=0.6, blur=18):
    return "".join(f'tl.fromTo("{i}", {{ opacity: 0, y: {y}, filter: "blur({blur}px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: {dur}, ease: "expo.out" }}, {t});\n'
                   for i, t in ids_times)


def logo_svg(p, w, extra=""):
    """Kit Video AI wordmark as separate pieces (ids p-lg_top, p-lg_kit, p-lg_video, p-lg_ai, p-lg_tag, p-lg_us)."""
    h = int(w * 0.4)
    return f"""<svg id="{p}-svg" {extra} width="{w}" height="{h}" viewBox="0 0 1000 400" overflow="visible" data-layout-allow-overlap>
  <defs><clipPath id="{p}-cpT"><rect id="{p}-rT" x="0" y="0" width="0" height="100"/></clipPath></defs>
  <g clip-path="url(#{p}-cpT)"><text id="{p}-lg_top" x="4" y="72" font-family="Inter, sans-serif" font-weight="700" font-size="62" letter-spacing="8" fill="#FED600" textLength="600" lengthAdjust="spacingAndGlyphs">PAKEJ PANDUAN</text></g>
  <text id="{p}-lg_kit" x="0" y="252" font-family="Oswald, sans-serif" font-weight="700" font-size="190" fill="#F5F7FA" textLength="235" lengthAdjust="spacingAndGlyphs">KIT</text>
  <text id="{p}-lg_video" x="268" y="252" font-family="Oswald, sans-serif" font-weight="700" font-size="190" fill="#F5F7FA" textLength="430" lengthAdjust="spacingAndGlyphs">VIDEO</text>
  <g id="{p}-lg_ai"><rect x="732" y="98" width="250" height="168" rx="34" fill="#FED600"/>
    <text x="857" y="245" text-anchor="middle" font-family="Oswald, sans-serif" font-weight="700" font-size="170" fill="#05070A" textLength="150" lengthAdjust="spacingAndGlyphs">AI</text></g>
  <g id="{p}-lg_tag"><rect x="2" y="296" width="430" height="92" rx="46" fill="rgba(254,214,0,.10)" stroke="#FED600" stroke-width="4"/>
    <text x="217" y="360" text-anchor="middle" font-family="Inter, sans-serif" font-weight="700" font-size="54" letter-spacing="10" fill="#FED600" textLength="330" lengthAdjust="spacingAndGlyphs">BEGINNER</text></g>
  <rect id="{p}-lg_us" x="452" y="352" width="66" height="22" rx="4" fill="#FED600"/>
</svg>"""


def blink(p, start, end, step=0.4):
    out, t, k = "", start, 0
    while t < end:
        out += f'tl.set("#{p}-lg_us", {{ opacity: {k % 2} }}, {round(t, 2)});\n'
        t += step
        k += 1
    return out


# ================================================================ s1 hook (0.00 – 2.86) dark
scene("s1-hook", """
#s1-punch { position:absolute; inset:0; }
#s1-prompt { position:absolute; left:410px; top:150px; width:1100px; height:120px; border-radius:60px; display:flex; align-items:center; padding:0 22px; gap:22px; }
#s1-chip { display:flex; align-items:center; gap:10px; font:700 30px 'Inter',sans-serif; background:rgba(254,214,0,.14); color:#FED600; padding:12px 20px; border-radius:18px; }
#s1-typewrap { flex:1; overflow:hidden; white-space:nowrap; position:relative; height:46px; }
#s1-type { position:absolute; left:0; top:0; font:500 34px 'JetBrains Mono',monospace; color:var(--ink); clip-path:inset(0 100% 0 0); }
#s1-send { width:78px; height:78px; border-radius:50%; background:#FED600; display:flex; align-items:center; justify-content:center; }
#s1-send i { border-left:24px solid #080B09; border-top:14px solid transparent; border-bottom:14px solid transparent; margin-left:6px; }
#s1-l1 { position:absolute; left:0; right:0; top:390px; text-align:center; font-size:150px; }
#s1-l2 { position:absolute; left:0; right:0; top:570px; text-align:center; font-size:200px; }
#s1-l1 span, #s1-l2 span { display:inline-block; }
""", f"""
<div id="s1-cam" class="s1-cam"><div id="s1-punch">
  <div id="s1-prompt" class="s1-glass"><div id="s1-chip">✦ AI</div><div id="s1-typewrap"><div id="s1-type">buat video AI sendiri…</div></div><div id="s1-send"><i></i></div></div>
  <div id="s1-l1" class="s1-head"><span id="s1-w1">Siapa</span> <span id="s1-w2">nak</span> <span id="s1-w3">belajar</span></div>
  <div id="s1-l2" class="s1-head"><span id="s1-w4">buat</span> <span id="s1-w5" class="s1-lime">video</span> <span id="s1-w6" class="s1-lime">AI?</span></div>
  {floats("s1", [(130, 120, 150, 7, "▶"), (210, 760, 110, 0, "✦"), (1640, 110, 128, 3, "◎"), (1700, 640, 170, 10, "▶"), (1540, 900, 96, 0, "✎"), (70, 470, 90, 11, "AI")])}
</div></div>
""", """
tl.fromTo("#s1-cam", { scale: 1 }, { scale: 1.05, duration: 3.4, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo("#s1-punch", { scale: 1 }, { scale: 1.03, duration: 0.5, ease: "expo.out", transformOrigin: "50% 62%" }, 2.62);
""" + floats_js("s1", 0.0, 3.4) + """
tl.fromTo("#s1-prompt", { opacity: 0, y: 40, scale: 0.96 }, { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "expo.out" }, 0.0);
tl.fromTo("#s1-type", { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.85, ease: "steps(22)" }, 0.22);
tl.to("#s1-send", { scale: 0.86, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.inOut" }, 1.12);
""" + blur_in([("#s1-w1", 0.27), ("#s1-w2", 1.24), ("#s1-w3", 1.49), ("#s1-w4", 1.98), ("#s1-w5", 2.28)]) + """
tl.fromTo("#s1-w6", { opacity: 0, scale: 1.4, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, 2.65);
""")

# ================================================================ s2 pening (2.86 – 6.44) light
cards = ""
for k in range(18):
    hue = ["#FFD84A,#FF9E3D", "#7C8CFF,#4A5BD8", "#43E0C2,#1E9C86", "#FF7A6B,#D9434F", "#FFB65C,#E07A1E", "#9E8CFF,#6A52E0"][k % 6]
    cards += (f'<div class="s2-card" id="s2-c{k}"><div class="s2-thumb" style="background:linear-gradient(160deg,{hue})"><i></i></div>'
              f'<div class="s2-lab">Cara {k + 1}</div></div>')
order = [7, 2, 13, 4, 16, 9, 0, 11, 5, 15, 3, 10, 17, 1, 8, 14, 6, 12]
pile = ""
for k, (x, y, r) in enumerate([(840, 160, -8), (1180, 300, 6), (980, 520, -4), (1460, 180, 9), (1320, 600, -10), (900, 680, 7)]):
    hue = ["#FFB65C,#E07A1E", "#7C8CFF,#4A5BD8", "#FF7A6B,#D9434F", "#43E0C2,#1E9C86", "#FFD84A,#FF9E3D", "#9E8CFF,#6A52E0"][k]
    pile += (f'<div class="s2-card s2-pc" id="s2-p{k}" style="left:{x}px;top:{y}px" data-layout-allow-overlap data-layout-allow-occlusion>'
             f'<div class="s2-thumb" style="background:linear-gradient(160deg,{hue})"><i></i></div><div class="s2-lab">Cara {19 + k * 4}</div></div>')
times2 = [round(0.5 + 2.45 * ((j / 17) ** 0.5), 2) for j in range(18)]
pop2 = "".join(f'tl.fromTo("#s2-c{c}", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.4)" }}, {t});\n'
               for c, t in zip(order, times2))
pile_js = "".join(f'tl.fromTo("#s2-p{k}", {{ opacity: 0, scale: 1.5, y: -60, rotation: 0 }}, {{ opacity: 1, scale: 1, y: 0, rotation: {r}, duration: 0.28, ease: "power3.out" }}, {t});\n'
                  for k, (t, r) in enumerate(zip([2.55, 2.66, 2.76, 2.85, 2.93, 3.0], [-8, 6, -4, 9, -10, 7])))
scene("s2-pening", """
#s2-head { position:absolute; left:150px; top:120px; font-size:124px; }
#s2-head span { display:inline-block; }
#s2-tt { position:absolute; left:150px; top:400px; display:flex; align-items:center; gap:16px; font:700 44px 'Inter',sans-serif; padding:18px 34px; border-radius:999px; }
#s2-tt i { width:44px; height:44px; border-radius:12px; background:#0B0F14; position:relative; }
#s2-tt i::after { content:""; position:absolute; left:16px; top:12px; border-left:16px solid #FED600; border-top:10px solid transparent; border-bottom:10px solid transparent; }
#s2-sub { position:absolute; left:154px; top:530px; font:700 40px 'Inter',sans-serif; color:var(--grey); width:560px; line-height:1.25; }
#s2-stack { position:absolute; inset:0; }
#s2-grid { position:absolute; left:760px; top:110px; width:1010px; display:grid; grid-template-columns:repeat(6,150px); gap:22px; }
.s2-card { width:150px; height:250px; border-radius:22px; padding:8px; background:#fff; border:1px solid rgba(11,15,20,.06); box-shadow:0 18px 40px rgba(30,45,70,.16); }
.s2-pc { position:absolute; width:190px; height:316px; }
.s2-thumb { width:100%; height:calc(100% - 44px); border-radius:16px; position:relative; }
.s2-thumb i { position:absolute; left:50%; top:50%; margin:-16px 0 0 -9px; border-left:28px solid rgba(255,255,255,.95); border-top:16px solid transparent; border-bottom:16px solid transparent; }
.s2-lab { font:700 22px 'JetBrains Mono',monospace; color:#0B0F14; text-align:center; line-height:40px; }
#s2-stamp { position:absolute; left:930px; top:420px; white-space:nowrap; border:10px solid var(--warn); color:var(--warn); font:900 150px 'Inter',sans-serif; letter-spacing:-0.04em; padding:6px 44px; border-radius:26px; background:rgba(255,255,255,.88); z-index:50; }
""", f"""
<div id="s2-cam" class="s2-cam">
  <div id="s2-head" class="s2-head"><span id="s2-w1">Banyak</span><br><span id="s2-w2" class="s2-lime">sangat…</span></div>
  <div id="s2-tt" class="s2-glass"><i></i><span>dekat TikTok</span></div>
  <div id="s2-sub"><span id="s2-s1">cara nak buat,</span><br><span id="s2-s2">sampai…</span></div>
  <div id="s2-stack" data-layout-allow-overlap data-layout-allow-occlusion><div id="s2-grid">{cards}</div>{pile}</div>
  <div id="s2-stamp" data-layout-allow-overlap>PENING?</div>
</div>
""", """
tl.fromTo("#s2-cam", { scale: 1 }, { scale: 1.04, duration: 4.1, ease: "none", transformOrigin: "60% 50%" }, 0);
""" + blur_in([("#s2-w1", 0.28), ("#s2-w2", 0.70)]) + """
tl.fromTo("#s2-tt", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.4)" }, 1.44);
""" + blur_in([("#s2-s1", 2.02, ), ("#s2-s2", 2.74)], y=24) + pop2 + pile_js + """
tl.to("#s2-stack", { opacity: 0.45, scale: 0.96, filter: "blur(8px)", duration: 0.3, ease: "power2.out", transformOrigin: "65% 50%" }, 3.12);
tl.to("#s2-stack", { x: -16, duration: 0.05, yoyo: true, repeat: 5, ease: "none" }, 3.18);
tl.fromTo("#s2-stamp", { opacity: 0, scale: 2.6, rotation: -24 }, { opacity: 1, scale: 1, rotation: -8, duration: 0.24, ease: "power4.in" }, 2.94);
tl.to("#s2-stamp", { x: 10, duration: 0.05, yoyo: true, repeat: 3, ease: "none" }, 3.2);
""")

# ================================================================ s3 kit (6.44 – 9.40) dark — live logo build
scene("s3-kit", """
#s3-punch { position:absolute; inset:0; }
#s3-bar { position:absolute; left:360px; top:64px; width:600px; height:76px; border-radius:38px; display:flex; align-items:center; justify-content:space-around; padding:0 20px; }
#s3-bar b { width:48px; height:48px; border-radius:50%; display:flex; align-items:center; justify-content:center; font:700 26px 'Inter',sans-serif; color:rgba(245,247,250,.8); }
#s3-bar b.on { background:#FED600; color:#05070A; }
#s3-art { position:absolute; left:110px; top:190px; width:1100px; height:690px; border:1px solid rgba(255,255,255,.14); border-radius:36px; background:rgba(255,255,255,.04); }
#s3-arttag { position:absolute; left:116px; top:158px; font:500 22px 'JetBrains Mono',monospace; color:var(--grey); }
#s3-svg { position:absolute; left:160px; top:330px; overflow:visible; }
#s3-size { position:absolute; left:780px; top:780px; font:600 20px 'JetBrains Mono',monospace; color:#05070A; background:#FED600; padding:5px 12px; border-radius:8px; }
.s3-sel { position:absolute; border:2px solid rgba(254,214,0,.95); border-radius:6px; }
.s3-sel i { position:absolute; width:16px; height:16px; background:#fff; border:2px solid #FED600; border-radius:50%; }
.s3-sel i:nth-child(1){left:-8px;top:-8px} .s3-sel i:nth-child(2){right:-8px;top:-8px} .s3-sel i:nth-child(3){left:-8px;bottom:-8px} .s3-sel i:nth-child(4){right:-8px;bottom:-8px}
#s3-boxwrap { position:absolute; left:1270px; top:170px; width:560px; perspective:1500px; }
#s3-box { width:560px; border-radius:36px; padding:16px; }
#s3-box img { width:528px; height:528px; object-fit:cover; display:block; border-radius:24px; }
#s3-cap { font:700 40px 'Inter',sans-serif; letter-spacing:-0.02em; padding:20px 10px 8px; }
#s3-cap span { display:inline-block; }
""", f"""
<div id="s3-cam" class="s3-cam"><div id="s3-punch">
  <div id="s3-bar" class="s3-glass" data-layout-ignore><b class="on">↖</b><b>#</b><b>✎</b><b>T</b><b>◯</b><b>▢</b></div>
  <div id="s3-arttag" data-layout-ignore>kit-video-ai.svg</div>
  <div id="s3-art"></div>
  {logo_svg("s3", 1000)}
  <div class="s3-sel" id="s3-selT" style="left:150px;top:330px;width:630px;height:96px"><i></i><i></i><i></i><i></i></div>
  <div class="s3-sel" id="s3-selM" style="left:148px;top:418px;width:1010px;height:180px"><i></i><i></i><i></i><i></i></div>
  <div class="s3-sel" id="s3-selG" style="left:150px;top:618px;width:452px;height:110px"><i></i><i></i><i></i><i></i></div>
  <div id="s3-size" data-layout-ignore>1000 × 400</div>
  <div id="s3-boxwrap"><div id="s3-box" class="s3-glass"><img src="assets/img/product_box.jpg">
    <div id="s3-cap"><span id="s3-c1">Pakej</span> <span id="s3-c2" class="s3-lime">panduan</span> <span id="s3-c3">belajar.</span></div></div></div>
  {floats("s3", [(1180, 60, 120, 8, "▶"), (60, 900, 96, 0, "✦"), (1780, 860, 110, 6, "◎"), (1220, 930, 80, 0, "✎")])}
  {CURSOR.replace("__S", "s3")}
</div></div>
""", """
tl.fromTo("#s3-cam", { scale: 1 }, { scale: 1.04, duration: 2.96, ease: "none", transformOrigin: "40% 50%" }, 0);
tl.fromTo("#s3-punch", { scale: 1 }, { scale: 1.03, duration: 0.5, ease: "expo.out", transformOrigin: "60% 50%" }, 1.8);
""" + floats_js("s3", 0.2, 2.96) + """
tl.fromTo("#s3-bar", { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out" }, 0.1);
tl.fromTo("#s3-art", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.5, ease: "expo.out", transformOrigin: "50% 50%" }, 0.1);
tl.fromTo("#s3-arttag", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 0.25);
tl.set(["#s3-lg_kit", "#s3-lg_video", "#s3-lg_ai", "#s3-lg_tag", "#s3-lg_us", "#s3-selT", "#s3-selM", "#s3-selG", "#s3-size"], { opacity: 0 }, 0);
tl.fromTo("#s3-cur", { x: 1500, y: 1100 }, { x: 760, y: 360, duration: 0.4, ease: "power3.out" }, 0.3);
// top line wipes in under the cursor
tl.fromTo("#s3-rT", { attr: { width: 0 } }, { attr: { width: 620 }, duration: 0.36, ease: "steps(8)" }, 0.45);
tl.to("#s3-selT", { opacity: 1, duration: 0.12 }, 0.5);
tl.to("#s3-selT", { opacity: 0, duration: 0.12 }, 0.84);
// KIT · VIDEO · AI land one by one
tl.to("#s3-cur", { x: 1080, y: 520, duration: 0.3, ease: "power3.inOut" }, 0.78);
tl.fromTo("#s3-lg_kit", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, 0.84);
tl.fromTo("#s3-lg_video", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, 0.98);
tl.fromTo("#s3-lg_ai", { opacity: 0, scale: 0, rotation: -20, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, rotation: 0, duration: 0.35, ease: "back.out(1.4)" }, 1.12);
tl.to("#s3-selM", { opacity: 1, duration: 0.12 }, 0.9);
tl.to("#s3-selM", { opacity: 0, duration: 0.12 }, 1.32);
// BEGINNER tag on "package"
tl.to("#s3-cur", { x: 560, y: 690, duration: 0.25, ease: "power3.inOut" }, 1.12);
tl.fromTo("#s3-lg_tag", { opacity: 0, scale: 0.6, transformOrigin: "0% 50%" }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.4)" }, 1.36);
tl.to("#s3-selG", { opacity: 1, duration: 0.12 }, 1.38);
tl.to("#s3-size", { opacity: 1, duration: 0.12 }, 1.4);
tl.to(["#s3-selG", "#s3-size"], { opacity: 0, duration: 0.15 }, 1.78);
tl.to("#s3-cur", { x: 1500, y: 1100, opacity: 0, duration: 0.4, ease: "power2.in" }, 1.8);
""" + blink("s3", 1.55, 2.96) + """
// the real product box swings in on "panduan"
tl.fromTo("#s3-box", { opacity: 0, x: 160, rotationY: -30, scale: 0.9 }, { opacity: 1, x: 0, rotationY: -10, scale: 1, duration: 0.6, ease: "expo.out" }, 1.76);
""" + blur_in([("#s3-c1", 1.82), ("#s3-c2", 2.25), ("#s3-c3", 2.30)], y=24) + """
tl.fromTo("#s3-box img", { scale: 1.06 }, { scale: 1, duration: 1.2, ease: "none" }, 1.76);
""")

# ================================================================ s4 ladder (9.40 – 13.62) dark
thumbs4, pts4 = "", []
for i in range(9):
    x, y = 500 + i * 128, 830 - i * 80
    pts4.append(f"{x + 140},{y + 78}")
    thumbs4 += f'<div class="s4-th" id="s4-m{i + 1}" style="left:{x}px;top:{y}px;z-index:{10 + i}" data-layout-allow-overlap><img src="assets/parts/part{i + 1}.jpg"></div>'
scene("s4-ladder", """
#s4-punch { position:absolute; inset:0; }
#s4-head1 { position:absolute; left:130px; top:120px; font-size:84px; }
#s4-head2 { position:absolute; left:126px; top:214px; font-size:132px; }
#s4-head1 span { display:inline-block; }
.s4-chip { position:absolute; left:130px; display:flex; align-items:center; gap:16px; font:700 34px 'Inter',sans-serif; padding:16px 30px; border-radius:999px; }
.s4-chip b { font:700 28px 'JetBrains Mono',monospace; color:#05070A; background:#FED600; padding:4px 12px; border-radius:10px; }
#s4-basic { top:430px; } #s4-adv { top:530px; }
#s4-big { position:absolute; left:1060px; top:60px; font-size:116px; }
.s4-th { position:absolute; width:280px; height:156px; border-radius:20px; overflow:hidden; box-shadow:0 30px 70px rgba(0,0,0,.55); border:1px solid rgba(255,255,255,.25); }
.s4-th img { width:100%; height:100%; object-fit:cover; display:block; }
#s4-path { position:absolute; inset:0; }
""", f"""
<div id="s4-cam" class="s4-cam"><div id="s4-punch">
  <div id="s4-head1" class="s4-head"><span id="s4-w1">Lengkap</span> <span id="s4-w2">untuk</span></div>
  <div id="s4-head2" class="s4-head"><span id="s4-w3" class="s4-lime" style="display:inline-block">beginner.</span></div>
  <div id="s4-basic" class="s4-chip s4-glass"><b>1–4</b>Basic</div>
  <div id="s4-adv" class="s4-chip s4-glass"><b>5–9</b>Advance</div>
  <svg id="s4-path" width="1920" height="1080"><polyline id="s4-pl" points="{' '.join(pts4)}" fill="none" stroke="#FED600" stroke-width="3" stroke-dasharray="2 12" stroke-linecap="round" opacity=".8"/></svg>
  {thumbs4}
  <div id="s4-big" class="s4-head s4-lime">ADVANCE.</div>
  {floats("s4", [(120, 820, 120, 8, "▶"), (360, 680, 84, 0, "✦"), (1760, 520, 110, 6, "◎"), (1700, 900, 90, 0, "✎")])}
</div></div>
""", """
tl.fromTo("#s4-cam", { scale: 1, x: 0, y: 0 }, { scale: 1.04, x: -30, y: 24, duration: 4.77, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo("#s4-punch", { scale: 1 }, { scale: 1.03, duration: 0.5, ease: "expo.out", transformOrigin: "75% 30%" }, 3.56);
""" + floats_js("s4", 0.1, 4.77) + """
for (let i = 1; i <= 9; i++) {
  tl.fromTo("#s4-m" + i, { opacity: 0, y: 80, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.4)" }, 0.08 + (i - 1) * 0.12);
}
tl.fromTo("#s4-pl", { attr: { "stroke-dashoffset": 1800 }, opacity: 0 }, { attr: { "stroke-dashoffset": 0 }, opacity: 0.8, duration: 1.3, ease: "power1.inOut" }, 0.15);
""" + blur_in([("#s4-w1", 0.45), ("#s4-w2", 1.24)]) + """
tl.fromTo("#s4-w3", { opacity: 0, scale: 1.3, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out", transformOrigin: "0% 50%" }, 1.53);
tl.fromTo("#s4-basic", { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.5, ease: "expo.out" }, 2.57);
tl.fromTo(["#s4-m1", "#s4-m2", "#s4-m3", "#s4-m4"], { boxShadow: "0 30px 70px rgba(0,0,0,.55)" }, { boxShadow: "0 0 0 4px rgba(254,214,0,1), 0 0 50px rgba(254,214,0,.4)", duration: 0.25, stagger: 0.05 }, 2.6);
tl.to(["#s4-m1", "#s4-m2", "#s4-m3", "#s4-m4"], { boxShadow: "0 30px 70px rgba(0,0,0,.55)", duration: 0.3 }, 3.55);
tl.fromTo("#s4-adv", { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.5, ease: "expo.out" }, 3.18);
tl.fromTo(["#s4-m5", "#s4-m6", "#s4-m7", "#s4-m8", "#s4-m9"], { boxShadow: "0 30px 70px rgba(0,0,0,.55)" }, { boxShadow: "0 0 0 4px rgba(254,214,0,1), 0 0 50px rgba(254,214,0,.4)", duration: 0.25, stagger: 0.05 }, 3.56);
tl.fromTo("#s4-big", { opacity: 0, scale: 1.5, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 3.56);
""")

# ================================================================ s5 support (13.62 – 16.44) light
scene("s5-support", """
#s5-q { position:absolute; left:150px; top:170px; font-size:136px; }
#s5-r { position:absolute; left:150px; top:330px; font-size:104px; }
#s5-q span, #s5-r span { display:inline-block; }
#s5-pill { position:absolute; left:150px; top:540px; display:flex; align-items:center; gap:18px; font:700 54px 'Inter',sans-serif; letter-spacing:-0.02em; padding:24px 44px; }
#s5-pill i { width:52px; height:52px; border-radius:50%; background:#05070A; color:#FED600; font:700 32px 'Inter',sans-serif; display:flex; align-items:center; justify-content:center; font-style:normal; }
#s5-sub { position:absolute; left:160px; top:690px; font:700 44px 'Inter',sans-serif; color:var(--grey); }
#s5-wrap { position:absolute; left:1200px; top:80px; width:430px; perspective:1500px; }
#s5-phone { width:430px; height:900px; border-radius:60px; padding:14px; }
#s5-screen { width:100%; height:100%; border-radius:46px; overflow:hidden; position:relative; background:#fff; }
#s5-screen img { width:100%; display:block; }
#s5-typing { position:absolute; left:1150px; top:800px; display:flex; gap:10px; padding:22px 26px; border-radius:30px; z-index:30; }
#s5-typing i { width:16px; height:16px; border-radius:50%; background:#B98A00; }
#s5-ring { position:absolute; left:1330px; top:900px; width:90px; height:90px; margin:-45px 0 0 -45px; border-radius:50%; border:4px solid #FED600; opacity:0; z-index:70; }
""", f"""
<div id="s5-cam" class="s5-cam">
  <div id="s5-q" class="s5-head"><span id="s5-w1">Tak</span> <span id="s5-w2">faham?</span></div>
  <div id="s5-r" class="s5-head"><span id="s5-w3">Jangan</span> <span id="s5-w4" class="s5-lime">risau.</span></div>
  <div id="s5-pill" class="s5-btn"><i>✓</i>Group Support</div>
  <div id="s5-sub"><span id="s5-s1" style="display:inline-block">disediakan sekali.</span></div>
  <div id="s5-wrap"><div id="s5-phone" class="s5-glass"><div id="s5-screen"><img id="s5-shot" src="assets/img/group_support.jpg"></div></div></div>
  <div id="s5-typing" class="s5-glass"><i id="s5-d1"></i><i id="s5-d2"></i><i id="s5-d3"></i></div>
  <div id="s5-ring"></div>
  {floats("s5", [(1000, 120, 110, 7, "?"), (1730, 220, 96, 0, "✦"), (1760, 760, 130, 9, "◎"), (980, 860, 84, 0, "✎")])}
  {CURSOR.replace("__S", "s5")}
</div>
""", """
tl.fromTo("#s5-cam", { scale: 1 }, { scale: 1.04, duration: 3.37, ease: "none", transformOrigin: "50% 50%" }, 0);
""" + floats_js("s5", 0.2, 3.37) + """
tl.fromTo("#s5-phone", { opacity: 0, x: 200, rotationY: -26 }, { opacity: 1, x: 0, rotationY: -8, duration: 0.7, ease: "expo.out" }, 0.2);
tl.fromTo("#s5-shot", { y: 40 }, { y: 0, duration: 2.6, ease: "power1.out" }, 0.2);
""" + blur_in([("#s5-w1", 0.30), ("#s5-w2", 0.36), ("#s5-w3", 0.77), ("#s5-w4", 0.96)]) + """
tl.fromTo("#s5-pill", { opacity: 0, scale: 0.6, transformOrigin: "0% 50%" }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.4)" }, 1.36);
""" + blur_in([("#s5-s1", 1.82)], y=24) + """
tl.fromTo("#s5-cur", { x: 1700, y: 1100 }, { x: 1320, y: 890, duration: 0.45, ease: "power3.out" }, 1.45);
tl.to("#s5-cur", { scale: 0.85, duration: 0.05, yoyo: true, repeat: 1, ease: "power2.inOut" }, 1.95);
tl.fromTo("#s5-ring", { opacity: 0.9, scale: 0.6 }, { opacity: 0, scale: 1.6, duration: 0.45, ease: "power2.out" }, 1.96);
tl.fromTo("#s5-typing", { opacity: 0, scale: 0.6, transformOrigin: "100% 100%" }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.4)" }, 2.05);
["#s5-d1", "#s5-d2", "#s5-d3"].forEach((d, i) => tl.fromTo(d, { y: 0, opacity: 0.4 }, { y: -10, opacity: 1, duration: 0.2, yoyo: true, repeat: 3, ease: "sine.inOut" }, 2.15 + i * 0.1));
""")

# ================================================================ s6 / s7 shared app window
MENU = ["Mula", "Silibus", "Bonus", "Update", "Group"]
MI_Y0 = 64 + 26 + 150   # first menu row inside the window (below the logo card)
MI_H = 64
WX, WY = 90, 110
TRACKS = [("TRACK 1", "BASIC", [(1, "Pengenalan Flow & ChatGPT"), (2, "Teknik 1: Text to Video"), (3, "Teknik 2: Frame to Video"), (4, "Teknik 3: Ingredients")]),
          ("TRACK 2", "ADVANCE", [(5, "Guna muka sendiri"), (6, "Guna produk"), (7, "Muka + produk"), (8, "Kekalkan watak, tempat sama"), (9, "Kekalkan watak, tempat berbeza")]),
          ("TRACK 3", "EDITING", [("e", "Gabung scene dalam CapCut")])]


def win_css(p):
    return f"""
#{p}-win {{ position:absolute; left:{WX}px; top:{WY}px; width:1740px; height:860px; border-radius:40px; overflow:hidden; }}
#{p}-top {{ height:64px; display:flex; align-items:center; gap:12px; padding:0 26px; border-bottom:1px solid rgba(255,255,255,.1); }}
#{p}-top i {{ width:16px; height:16px; border-radius:50%; }}
#{p}-ttl {{ margin-left:18px; font:700 24px 'Inter',sans-serif; color:rgba(245,247,250,.75); }}
#{p}-side {{ position:absolute; left:0; top:64px; bottom:0; width:330px; padding:26px 18px; background:rgba(0,0,0,.22); border-right:1px solid rgba(255,255,255,.08); }}
#{p}-brand {{ display:flex; align-items:center; gap:14px; margin:0 0 36px 8px; height:96px; }}
#{p}-brand img {{ width:96px; height:96px; border-radius:18px; object-fit:cover; }}
#{p}-brand span {{ font:700 26px/1.15 'Inter',sans-serif; }}
#{p}-hl {{ position:absolute; left:14px; top:{MI_Y0 - 64}px; width:302px; height:56px; border-radius:16px; background:linear-gradient(95deg, rgba(254,214,0,.32), rgba(255,160,40,.14)); border:1px solid rgba(254,214,0,.5); box-shadow:0 8px 30px rgba(254,214,0,.18); }}
.{p}-mi {{ position:relative; height:{MI_H}px; line-height:56px; font:700 26px 'Inter',sans-serif; color:rgba(245,247,250,.55); padding:0 18px; white-space:nowrap; }}
#{p}-pages {{ position:absolute; left:380px; top:100px; right:40px; bottom:30px; }}
.{p}-pg {{ position:absolute; inset:0; }}
.{p}-h {{ font:700 64px 'Inter',sans-serif; letter-spacing:-0.045em; }}
.{p}-sub {{ font:700 28px 'Inter',sans-serif; color:rgba(245,247,250,.6); margin:8px 0 22px; }}
.{p}-row {{ display:flex; align-items:flex-start; gap:16px; margin-bottom:14px; position:relative; }}
.{p}-rl {{ width:140px; padding-top:30px; font:700 20px/1.3 'JetBrains Mono',monospace; color:rgba(245,247,250,.55); }}
.{p}-rl b {{ display:block; color:#FED600; font-size:24px; }}
.{p}-pt {{ width:210px; }}
.{p}-pt img {{ width:210px; height:118px; object-fit:cover; display:block; border-radius:14px; border:1px solid rgba(255,255,255,.18); box-shadow:0 14px 30px rgba(0,0,0,.4); }}
.{p}-pt span {{ display:block; font:700 17px/1.25 'Inter',sans-serif; color:rgba(245,247,250,.8); margin-top:8px; height:44px; overflow:hidden; }}
#{p}-ph {{ position:absolute; left:156px; top:120px; width:4px; height:540px; background:#FED600; box-shadow:0 0 18px #FED600; border-radius:2px; }}
"""


def win_html(p, active, pages_html):
    on = ' style="color:#F5F7FA"'
    menu = "".join(f'<div class="{p}-mi" id="{p}-m{i}"{on if i == active else ""}>{m}</div>' for i, m in enumerate(MENU))
    return f"""<div id="{p}-win" class="{p}-glass">
    <div id="{p}-top"><i style="background:#FF5F57"></i><i style="background:#FEBC2E"></i><i style="background:#28C840"></i><span id="{p}-ttl">Kit Video AI (Beginner)</span></div>
    <div id="{p}-side"><div id="{p}-brand"><img src="assets/img/product_box.jpg"><span>Kit Video AI<br>Beginner V2</span></div><div id="{p}-hl"></div>{menu}</div>
    <div id="{p}-pages">{pages_html}</div>
  </div>"""


def silibus_page(p, pid):
    rows = ""
    for k, (tr, name, items) in enumerate(TRACKS):
        pts = "".join(f'<div class="{p}-pt" id="{p}-pt{n}"><img src="assets/parts/{"editing" if n == "e" else "part" + str(n)}.jpg"><span data-layout-ignore>{"" if n == "e" else "Part " + str(n) + " · "}{t}</span></div>' for n, t in items)
        rows += f'<div class="{p}-row" id="{p}-r{k}"><div class="{p}-rl">{tr}<b>{name}</b></div>{pts}</div>'
    return f"""<div class="{p}-pg" id="{pid}">
        <div class="{p}-h"><span id="{p}-sh" style="display:inline-block">Silibus.</span></div>
        <div class="{p}-sub">9 part video panduan, dari basic ke advance.</div>
        <div id="{p}-rows">{rows}</div><div id="{p}-ph"></div>
      </div>"""


def menu_click_js(p):
    return f"""
const MI = (i) => ({MI_Y0} + i * {MI_H});
const clickMenu = (i, t, pageOut, pageIn) => {{
  tl.to("#{p}-cur", {{ x: {WX} + 130, y: {WY} + MI(i) + 14, duration: 0.28, ease: "power3.inOut" }}, t - 0.28);
  tl.to("#{p}-cur", {{ scale: 0.85, duration: 0.05, yoyo: true, repeat: 1, ease: "power2.inOut" }}, t);
  tl.to("#{p}-hl", {{ y: i * {MI_H}, duration: 0.3, ease: "expo.out" }}, t);
  tl.to("#{p}-m" + i, {{ color: "#F5F7FA", duration: 0.15 }}, t);
  if (pageOut) tl.to(pageOut, {{ opacity: 0, x: -40, filter: "blur(10px)", duration: 0.15, ease: "power2.in" }}, t);
  tl.fromTo(pageIn, {{ opacity: 0, x: 60, filter: "blur(14px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }}, t + 0.06);
}};
"""


# ---------------------------------------------------------------- s6 silibus (16.44 – 20.20) dark
pageA6 = """<div class="s6-pg" id="s6-pA">
        <div class="s6-h">Kit Video AI (Beginner)</div>
        <div class="s6-sub">E-Book V2 + video panduan step-by-step guna Flow dan ChatGPT.</div>
        <div id="s6-mula"><img id="s6-eb" src="assets/img/ebook_v2.jpg"><img id="s6-pl" src="assets/img/playlist.jpg"></div>
      </div>"""
scene("s6-silibus", win_css("s6") + """
#s6-cam { perspective:1800px; }
#s6-punch { position:absolute; inset:0; }
#s6-mula { display:flex; gap:26px; }
#s6-eb { width:420px; height:460px; object-fit:cover; border-radius:22px; }
#s6-pl { width:260px; height:460px; object-fit:cover; object-position:top; border-radius:22px; }
#s6-banyak { position:absolute; left:1250px; top:860px; font:700 76px 'Inter',sans-serif; letter-spacing:-0.045em; padding:16px 44px; border-radius:999px; z-index:60; }
""", f"""
<div id="s6-cam" class="s6-cam"><div id="s6-punch">
  {win_html("s6", 0, pageA6 + silibus_page("s6", "s6-pB"))}
  <div id="s6-banyak" class="s6-glass" data-layout-allow-overlap><span class="s6-lime">Banyak, kan?</span></div>
  {floats("s6", [(20, 30, 92, 7, "▶"), (1810, 40, 80, 0, "✦"), (30, 980, 110, 9, "◎")])}
  {CURSOR.replace("__S", "s6")}
</div></div>
""", menu_click_js("s6") + """
tl.fromTo("#s6-cam", { scale: 1 }, { scale: 1.035, duration: 3.76, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo("#s6-punch", { scale: 1 }, { scale: 1.03, duration: 0.5, ease: "expo.out", transformOrigin: "70% 60%" }, 3.2);
""" + floats_js("s6", 0.2, 3.76) + """
tl.fromTo("#s6-win", { opacity: 0, rotationY: 18, x: -120, scale: 0.95 }, { opacity: 1, rotationY: 0, x: 0, scale: 1, duration: 0.7, ease: "expo.out" }, 0.1);
tl.fromTo(".s6-mi", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.5, ease: "expo.out", stagger: 0.04 }, 0.2);
tl.set("#s6-pB", { opacity: 0 }, 0);
tl.fromTo("#s6-pA", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out" }, 0.3);
tl.fromTo("#s6-cur", { x: 1500, y: 1100 }, { x: 900, y: 700, duration: 0.3, ease: "power3.out" }, 0.3);
clickMenu(1, 1.14, "#s6-pA", "#s6-pB");
tl.to("#s6-m0", { color: "rgba(245,247,250,.55)", duration: 0.1 }, 1.14);
tl.fromTo(".s6-row", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: "expo.out", stagger: 0.14 }, 1.25);
tl.fromTo(".s6-pt", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.4)", stagger: 0.04 }, 1.3);
tl.fromTo("#s6-ph", { x: 0, opacity: 0 }, { x: 1100, opacity: 1, duration: 2.4, ease: "none" }, 1.3);
tl.fromTo("#s6-sh", { opacity: 0.25, filter: "blur(10px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, 2.13);
tl.to("#s6-cur", { x: 1380, y: 760, duration: 0.6, ease: "power2.inOut" }, 1.6);
tl.fromTo("#s6-banyak", { opacity: 0, scale: 0.6, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: 0.45, ease: "back.out(1.4)" }, 3.2);
""")

# ---------------------------------------------------------------- s7 bonus (20.20 – 24.56) dark
BONUS = [("group_support", "Group Support"), ("group_prompt", "Group Arahan Prompt"),
         ("master_prompt_affiliate", "Master Prompt Affiliate"), ("omni_prompt", "Omni Prompt Generator")]
bonus_cards = "".join(f'<div class="s7-bc s7-glass" id="s7-b{k}"><img src="assets/img/{f}.jpg"><span>{n}</span></div>' for k, (f, n) in enumerate(BONUS))
pageC7 = f"""<div class="s7-pg" id="s7-pC">
        <div class="s7-h">Bonus<span class="s7-lime">.</span></div>
        <div class="s7-sub">Semua ini bersama kit anda.</div>
        <div id="s7-grid">{bonus_cards}</div>
        <div id="s7-vchip" class="s7-glass">▶ &nbsp;Video panduan</div>
      </div>"""
# step positions of each part thumbnail inside the window (for the highlight sweep)
hlpos = []
for k, (_, _, items) in enumerate(TRACKS[:2]):
    for j, _ in enumerate(items):
        hlpos.append((WX + 380 + 156 + j * 226 - 4, WY + 100 + 144 + k * (118 + 52 + 14) - 4))
digits = "".join(f"<div>{d}</div>" for d in range(1, 10))
scene("s7-bonus", win_css("s7") + """
#s7-cam { perspective:1800px; }
#s7-punch { position:absolute; inset:0; }
#s7-hlbox { position:absolute; left:0; top:0; width:218px; height:126px; border-radius:16px; border:4px solid #FED600; box-shadow:0 0 40px rgba(254,214,0,.5); z-index:40; }
#s7-cnt { position:absolute; left:1380px; top:40px; width:380px; height:150px; border-radius:75px; overflow:hidden; z-index:60; }
#s7-cl { position:absolute; left:44px; top:0; line-height:150px; font:700 46px 'JetBrains Mono',monospace; color:rgba(245,247,250,.6); }
#s7-dg { position:absolute; left:220px; top:0; }
#s7-dg div { height:150px; line-height:150px; font:900 120px 'Inter',sans-serif; letter-spacing:-0.04em; background:linear-gradient(95deg,#FFEB7A,#FED600,#FFB21E); -webkit-background-clip:text; background-clip:text; color:transparent; }
#s7-grid { display:flex; gap:20px; }
.s7-bc { width:300px; height:470px; border-radius:26px; overflow:hidden; padding:10px; }
.s7-bc img { width:100%; height:380px; object-fit:cover; object-position:top; display:block; border-radius:18px; }
.s7-bc span { display:block; font:700 26px/1.2 'Inter',sans-serif; padding:14px 8px 0; }
#s7-vchip { display:inline-block; margin-top:22px; font:700 30px 'Inter',sans-serif; padding:14px 30px; border-radius:999px; }
#s7-upd { position:absolute; left:1240px; top:880px; display:flex; align-items:center; gap:18px; font:700 58px 'Inter',sans-serif; letter-spacing:-0.03em; padding:22px 46px; z-index:60; }
#s7-upd i { width:56px; height:56px; border-radius:50%; background:#05070A; color:#FED600; font:700 32px 'Inter',sans-serif; display:flex; align-items:center; justify-content:center; font-style:normal; }
""", f"""
<div id="s7-cam" class="s7-cam"><div id="s7-punch">
  {win_html("s7", 1, silibus_page("s7", "s7-pB") + pageC7)}
  <div id="s7-hlbox" data-layout-allow-overlap></div>
  <div id="s7-cnt" class="s7-glass" data-layout-allow-overlap><div id="s7-cl">PART</div><div id="s7-dg">{digits}</div></div>
  <div id="s7-upd" class="s7-btn" data-layout-allow-overlap><i>✓</i>Update percuma</div>
  {floats("s7", [(20, 30, 92, 7, "▶"), (1810, 300, 80, 0, "✦"), (30, 980, 110, 9, "◎")])}
  {CURSOR.replace("__S", "s7")}
</div></div>
""", menu_click_js("s7") + """
tl.fromTo("#s7-cam", { scale: 1.035 }, { scale: 1.0, duration: 4.91, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo("#s7-punch", { scale: 1 }, { scale: 1.025, duration: 0.45, ease: "expo.out", transformOrigin: "75% 15%" }, 0.79);
tl.to("#s7-punch", { scale: 1, duration: 0.6, ease: "expo.inOut" }, 1.4);
""" + floats_js("s7", 0.0, 4.91) + """
tl.set("#s7-pC", { opacity: 0 }, 0);
tl.set("#s7-hl", { y: 1 * """ + str(MI_H) + """ }, 0);
tl.fromTo("#s7-cur", { x: 1380, y: 760 }, { x: 1100, y: 640, duration: 0.6, ease: "power2.inOut" }, 0.0);
// highlight sweeps Part 1 -> 9 while the counter rolls to 9
const HL = """ + json.dumps(hlpos) + """;
tl.fromTo("#s7-hlbox", { x: HL[0][0], y: HL[0][1], opacity: 0 }, { x: HL[0][0], y: HL[0][1], opacity: 1, duration: 0.05 }, 0.0);
for (let i = 1; i < 9; i++) tl.to("#s7-hlbox", { x: HL[i][0], y: HL[i][1], duration: 0.07, ease: "power2.out" }, 0.05 + i * 0.09);
tl.to("#s7-hlbox", { opacity: 0, duration: 0.2 }, 1.3);
tl.fromTo("#s7-cnt", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.4)" }, 0.0);
for (let i = 1; i < 9; i++) tl.to("#s7-dg", { y: -150 * i, duration: 0.08, ease: "power2.out" }, 0.05 + i * 0.09);
tl.fromTo("#s7-cnt", { boxShadow: "0 0 0 0 rgba(254,214,0,0)" }, { boxShadow: "0 0 0 4px rgba(254,214,0,1), 0 0 60px rgba(254,214,0,.4)", duration: 0.25, immediateRender: false }, 0.8);
tl.to("#s7-cnt", { opacity: 0, y: -30, duration: 0.3, ease: "power2.in" }, 1.45);
// Bonus page on "bonus"
clickMenu(2, 1.54, "#s7-pB", "#s7-pC");
tl.to("#s7-m1", { color: "rgba(245,247,250,.55)", duration: 0.1 }, 1.54);
tl.fromTo(".s7-bc", { opacity: 0, y: 50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "expo.out", stagger: 0.08 }, 1.62);
tl.to("#s7-cur", { x: 1500, y: 860, duration: 0.5, ease: "power2.inOut" }, 1.75);
tl.fromTo("#s7-vchip", { opacity: 0, scale: 0.6, transformOrigin: "0% 50%" }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.4)" }, 2.26);
tl.fromTo("#s7-upd", { opacity: 0, scale: 0.5, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: 0.45, ease: "back.out(1.4)" }, 3.06);
tl.to("#s7-cur", { opacity: 0, duration: 0.3 }, 3.2);
""")

# ================================================================ s8 lifetime (24.56 – 28.54) light
scene("s8-lifetime", """
#s8-punch { position:absolute; inset:0; }
#s8-inf { position:absolute; left:660px; top:100px; overflow:visible; }
#s8-kick { position:absolute; left:0; right:0; top:420px; text-align:center; font:700 44px 'Inter',sans-serif; color:var(--grey); }
#s8-head { position:absolute; left:0; right:0; top:480px; text-align:center; font-size:196px; }
#s8-head span, #s8-line span { display:inline-block; }
#s8-line { position:absolute; left:0; right:0; top:740px; text-align:center; font:700 70px 'Inter',sans-serif; letter-spacing:-0.03em; }
""", f"""
<div id="s8-cam" class="s8-cam"><div id="s8-punch">
  <svg id="s8-inf" width="600" height="300" viewBox="0 0 600 300"><defs><linearGradient id="s8-g" x1="0" x2="1"><stop offset="0" stop-color="#E8B400"/><stop offset="1" stop-color="#E07A10"/></linearGradient></defs>
    <path id="s8-ip" d="M300,150 C240,60 120,40 90,150 C60,260 240,240 300,150 C360,60 540,40 510,150 C480,260 360,240 300,150 Z" fill="none" stroke="url(#s8-g)" stroke-width="34" stroke-linecap="round" stroke-dasharray="1400" stroke-dashoffset="1400"/></svg>
  <div id="s8-kick"><span id="s8-k1" style="display:inline-block">Pakej ni,</span></div>
  <div id="s8-head" class="s8-head"><span id="s8-w1" class="s8-lime">Lifetime</span> <span id="s8-w2">Access.</span></div>
  <div id="s8-line"><span id="s8-l1">Boleh</span> <span id="s8-l2">belajar</span> <span id="s8-l3">sampai</span> <span id="s8-l4" class="s8-lime">faham.</span></div>
  {floats("s8", [(150, 160, 140, 8, "∞"), (260, 760, 100, 0, "✦"), (1640, 140, 120, 4, "▶"), (1690, 700, 160, 10, "◎"), (1500, 930, 90, 0, "✓")])}
</div></div>
""", """
tl.fromTo("#s8-cam", { scale: 1 }, { scale: 1.04, duration: 4.53, ease: "none", transformOrigin: "50% 50%" }, 0);
tl.fromTo("#s8-punch", { scale: 1 }, { scale: 1.035, duration: 0.5, ease: "expo.out", transformOrigin: "50% 55%" }, 1.46);
""" + floats_js("s8", 0.3, 4.53) + """
tl.fromTo("#s8-ip", { attr: { "stroke-dashoffset": 1400 } }, { attr: { "stroke-dashoffset": 0 }, duration: 1.1, ease: "power2.inOut" }, 0.4);
""" + blur_in([("#s8-k1", 0.97)], y=20) + """
tl.fromTo("#s8-w1", { opacity: 0, scale: 1.4, filter: "blur(18px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.6, ease: "expo.out" }, 1.44);
""" + blur_in([("#s8-w2", 1.85), ("#s8-l1", 2.36), ("#s8-l2", 2.65), ("#s8-l3", 3.04), ("#s8-l4", 3.39)]) + """
""")

# ================================================================ s9 cta (28.54 – 33.50) dark
scene("s9-cta", """
@font-face { font-family:'Caveat'; src:url('assets/fonts/caveat-700.woff2') format('woff2'); font-weight:700; }
#s9-svg { position:absolute; left:140px; top:170px; overflow:visible; }
#s9-kick { position:absolute; left:146px; top:560px; font:700 46px 'Inter',sans-serif; color:var(--grey); }
#s9-btn { position:absolute; left:140px; top:640px; font:700 64px 'Inter',sans-serif; letter-spacing:-0.03em; padding:30px 60px; }
#s9-ring { position:absolute; left:140px; top:640px; width:620px; height:140px; border-radius:999px; border:3px solid rgba(254,214,0,.95); opacity:0; }
#s9-herowrap { position:absolute; left:1110px; top:120px; width:660px; perspective:1500px; }
#s9-hero { width:660px; border-radius:40px; padding:14px; }
#s9-hero img { width:632px; height:632px; object-fit:cover; display:block; border-radius:28px; }
#s9-by { position:absolute; left:1130px; top:808px; font:700 30px 'Inter',sans-serif; color:var(--grey); letter-spacing:.02em; }
#s9-sig { position:absolute; left:1110px; top:820px; overflow:visible; }
""", f"""
<div id="s9-cam" class="s9-cam">
  {logo_svg("s9", 820)}
  <div id="s9-kick"><span id="s9-k1" style="display:inline-block">Jadi, kalau nak…</span></div>
  <div id="s9-ring"></div>
  <div id="s9-btn" class="s9-btn">Klik link di bio →</div>
  <div id="s9-herowrap"><div id="s9-hero" class="s9-glass"><img src="assets/img/product_box.jpg"></div></div>
  <div id="s9-by">Oleh</div>
  <svg id="s9-sig" width="640" height="190" viewBox="0 0 640 190"><defs><clipPath id="s9-cps"><rect id="s9-rs" x="0" y="0" width="0" height="190"/></clipPath></defs>
    <g clip-path="url(#s9-cps)"><text x="14" y="150" font-family="Caveat, cursive" font-weight="700" font-size="120" fill="#FED600">Mamat Kilat</text></g></svg>
  {floats("s9", [(40, 40, 96, 10, "✦"), (960, 70, 116, 4, "▶"), (1800, 40, 92, 0, "✦"), (1830, 860, 120, 8, "◎"), (960, 860, 84, 0, "✎"), (820, 980, 118, 6, "AI")])}
  {CURSOR.replace("__S", "s9")}
</div>
""", """
tl.fromTo("#s9-cam", { scale: 1 }, { scale: 1.03, duration: 4.96, ease: "none", transformOrigin: "50% 50%" }, 0);
""" + floats_js("s9", 0.2, 4.96) + """
tl.set(["#s9-lg_kit", "#s9-lg_video", "#s9-lg_ai", "#s9-lg_tag", "#s9-lg_us"], { opacity: 0 }, 0);
tl.fromTo("#s9-rT", { attr: { width: 0 } }, { attr: { width: 620 }, duration: 0.3, ease: "steps(8)" }, 0.3);
tl.fromTo("#s9-lg_kit", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, 0.45);
tl.fromTo("#s9-lg_video", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }, 0.55);
tl.fromTo("#s9-lg_ai", { opacity: 0, scale: 0, rotation: -20, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, rotation: 0, duration: 0.35, ease: "back.out(1.4)" }, 0.65);
tl.fromTo("#s9-lg_tag", { opacity: 0, scale: 0.6, transformOrigin: "0% 50%" }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.4)" }, 0.78);
""" + blink("s9", 1.0, 4.96) + """
tl.fromTo("#s9-hero", { opacity: 0, x: 140, rotationY: -28 }, { opacity: 1, x: 0, rotationY: -10, duration: 0.7, ease: "expo.out" }, 0.25);
tl.fromTo("#s9-hero img", { scale: 1.08 }, { scale: 1, duration: 4.7, ease: "none" }, 0.25);
""" + blur_in([("#s9-k1", 0.59)], y=20) + """
tl.fromTo("#s9-btn", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.4)" }, 0.7);
tl.fromTo("#s9-cur", { x: 1000, y: 1100 }, { x: 600, y: 700, duration: 0.5, ease: "expo.out" }, 0.72);
tl.to("#s9-btn", { scale: 0.93, duration: 0.08, yoyo: true, repeat: 1, ease: "power2.inOut", transformOrigin: "50% 50%" }, 1.24);
tl.fromTo("#s9-ring", { opacity: 0.9, scale: 1 }, { opacity: 0, scale: 1.35, duration: 0.5, ease: "power2.out", transformOrigin: "50% 50%" }, 1.26);
tl.to("#s9-btn", { scale: 1.04, duration: 0.15, yoyo: true, repeat: 1, ease: "power2.inOut", transformOrigin: "50% 50%" }, 1.99);
tl.to("#s9-cur", { x: 820, y: 1000, opacity: 0, duration: 0.5, ease: "power2.in" }, 2.3);
tl.fromTo("#s9-by", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 1.9);
tl.fromTo("#s9-rs", { attr: { width: 0 } }, { attr: { width: 640 }, duration: 1.4, ease: "power1.inOut" }, 2.05);
""")

# ================================================================ root
hosts = []
for i, sid in enumerate(ORDER):
    nxt = ORDER[i + 1] if i + 1 < len(ORDER) else None
    du = round(DUR[sid] + (T_SLIDE if (sid, nxt) in SLIDES else 0), 2)
    hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{START[sid]}" '
                 f'data-duration="{du}" data-track-index="{i + 1}" data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
root = f"""<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #05070A; }}
      #root {{ width: 100%; height: 100%; position: relative; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
{chr(10).join(hosts)}
      <audio id="vo" class="clip" data-start="0" data-duration="{VO_LEN}" data-track-index="20" data-volume="1" src="assets/audio/vo.mp3"></audio>
<!--AUDIO-->
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
audio_extra = (HERE / "audio_tags.html").read_text() if (HERE / "audio_tags.html").exists() else ""
(HF / "index.html").write_text(root.replace("<!--AUDIO-->", audio_extra))
print("scenes:", [(s, START[s], DUR[s]) for s in ORDER])
