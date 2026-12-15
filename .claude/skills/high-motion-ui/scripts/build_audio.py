"""Write <project>/audio_tags.html: the music bed + premium SFX for a High Motion UI build.

House rules (from Coach Am's feedback):
- SFX are premium only: whoosh / dry click / impact / boom / sub / riser / typing. No cartoon pops,
  bubbles, chimes, pings or sparkles. Never the same file twice in a row.
- The voice stays on top: the bed is set ~14 LU under the VO (measured, not guessed).
- One whoosh on every board slide / scene change; clicks only on visible cursor clicks.

Usage:
  /usr/bin/python3 build_audio.py <project_dir> --music input/music.mp3 --sfx input/sfx [--offset 0] [--under 14]
SFX files are picked by keyword in their file name (e.g. "whoosh", "click", "impact", "boom", "sub", "riser", "typing").
Edit CUES below for every new video: (film time, role, gain dB, max duration or None).
Then rerun the scene build so the tags are included in hf/index.html.
"""
import argparse
import math
import pathlib
import re
import shutil
import subprocess

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--music", default=None)
ap.add_argument("--sfx", default=None)
ap.add_argument("--offset", type=float, default=0.0, help="seconds into the song where the film starts")
ap.add_argument("--under", type=float, default=14.0, help="LU the bed sits under the VO")
ap.add_argument("--length", type=float, default=57.0)
a = ap.parse_args()
P = pathlib.Path(a.project)
HF = P / "hf"

ROLES = {"whoosh": ["whoosh", "swoosh", "swish", "transition"], "click": ["click", "key press", "mouse", "tap"],
         "impact": ["impact", "hit", "stinger", "slam"], "boom": ["boom"], "sub": ["sub", "bass drop", "bass dive"],
         "riser": ["riser"], "typing": ["typing", "keyboard"]}
BANNED = ["cartoon", "bubble", "boing", "chime", "ping", "ting", "sparkle", "twinkle", "pop"]

# Example cue sheet (the 57 s example build). Rewrite per video from the scene timings.
CUES = [
    (3.26, "whoosh", -4, None), (4.22, "whoosh", -4, None), (5.95, "impact", -2, None), (8.71, "impact", -3, None),
    (10.92, "whoosh", -4, None), (11.55, "typing", -10, 1.3), (13.25, "click", -4, None), (18.0, "click", -4, None),
    (18.57, "sub", -2, None), (18.6, "whoosh", -6, None), (20.98, "click", -6, None), (22.22, "click", -5, None),
    (22.71, "whoosh", -5, None), (24.68, "impact", -6, None), (25.28, "whoosh", -5, None), (27.3, "whoosh", -7, None),
    (29.88, "whoosh", -5, None), (30.22, "click", -5, None), (30.76, "click", -5, None), (31.3, "click", -5, None),
    (32.34, "click", -3, None), (32.84, "whoosh", -5, None), (33.62, "whoosh", -4, None), (33.72, "boom", -3, None),
    (36.93, "whoosh", -6, None), (40.23, "click", -5, None), (41.68, "whoosh", -5, None), (44.99, "impact", -5, None),
    (45.46, "whoosh", -6, None), (49.5, "riser", -6, None), (50.5, "boom", -2, None), (50.8, "click", -3, None),
]


def lufs(path, vol=1.0, start=None, dur=None):
    cmd = ["ffmpeg", "-nostats"]
    if start:
        cmd += ["-ss", str(start)]
    cmd += ["-i", str(path)]
    if dur:
        cmd += ["-t", str(dur)]
    cmd += ["-af", f"volume={vol},ebur128", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    vals = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", r.stderr, re.M)
    return float(vals[-1]) if vals else None


def peak(path):
    r = subprocess.run(["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"max_volume: (-?[\d.]+)", r.stderr)
    return float(m.group(1)) if m else 0.0


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout)


tags = []
if a.sfx:
    lib = {k: [] for k in ROLES}
    for f in sorted(pathlib.Path(a.sfx).glob("*")):
        n = f.name.lower()
        if f.suffix.lower() not in (".mp3", ".wav", ".m4a") or any(b in n for b in BANNED):
            continue
        for role, keys in ROLES.items():
            if any(k in n for k in keys):
                lib[role].append(f)
                break
    out = HF / "assets" / "sfx"
    out.mkdir(parents=True, exist_ok=True)
    rot, last, ends = {k: 0 for k in lib}, None, {}
    for k, (t, role, gain, maxd) in enumerate(CUES):
        files = lib.get(role) or []
        if not files:
            print("no", role, "sound found; cue at", t, "skipped")
            continue
        f = files[rot[role] % len(files)]
        if f == last and len(files) > 1:
            rot[role] += 1
            f = files[rot[role] % len(files)]
        rot[role] += 1
        last = f
        short = re.sub(r"[^a-z0-9]+", "_", f.stem.lower())[:48].strip("_") + f.suffix.lower()
        dst = out / short
        if not dst.exists():
            shutil.copy(f, dst)
        d = round(min(dur(dst), maxd or 99, a.length - t), 2)
        vol = round(max(0.05, min(1.0, 10 ** ((-6 + gain - peak(dst)) / 20))), 3)
        tr = next((n for n in sorted(ends) if ends[n] <= t), None) or 22 + len(ends)
        ends[tr] = t + d
        tags.append(f'      <audio id="sfx{k:02d}" class="clip" data-start="{t}" data-duration="{d}" '
                    f'data-track-index="{tr}" data-volume="{vol}" src="assets/sfx/{short}"></audio>')

if a.music:
    dst = HF / "assets" / "audio" / ("music" + pathlib.Path(a.music).suffix.lower())
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(a.music, dst)
    vo = HF / "assets" / "audio" / "vo.mp3"
    vo_l = lufs(vo) if vo.exists() else None
    mu_l = lufs(dst, start=a.offset, dur=a.length)
    vol = 0.1 if vo_l is None or mu_l is None else 10 ** (((vo_l - a.under) - mu_l) / 20)
    vol = round(max(0.02, min(vol, 1.0)), 3)
    print(f"VO {vo_l} LUFS, music {mu_l} LUFS -> music volume {vol} ({a.under} LU under)")
    tags.append(f'      <audio id="music" class="clip" data-start="0" data-duration="{a.length}" data-media-start="{a.offset}" '
                f'data-track-index="21" data-volume="{vol}" data-fade-in="0.3" data-fade-out="2.0" src="assets/audio/{dst.name}"></audio>')

(P / "audio_tags.html").write_text("\n".join(tags) + ("\n" if tags else ""))
print(len(tags), "audio tags ->", P / "audio_tags.html")
