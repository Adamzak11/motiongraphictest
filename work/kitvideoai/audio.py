"""Music bed + premium SFX for this build (adapted from .claude/skills/high-motion-ui/scripts/build_audio.py:
same level rules, but each cue names its file so every hit is chosen on purpose)."""
import pathlib, re, shutil, subprocess
P = pathlib.Path(__file__).parent
HF = P / "hf"
SFX = P / "../../input/sfx"
MUSIC = P / "../../input/music/ES_Dont Funk with Me - Daniel Fridell.mp3"
OFFSET, UNDER, LENGTH = 44.21, 14.0, 31.3
import importlib.util as _u
_spec = _u.spec_from_file_location("cuts", P / "cuts.py"); _c = _u.module_from_spec(_spec); _spec.loader.exec_module(_c)
# (film time, file, gain dB, max duration)
CUES = [
    (0.20, "typing_apple_keyboard", -14, 0.85), (1.12, "click_apple_key_press", -8, None),
    (2.80, "whoosh_tech_data_08", -5, 1.2), (3.30, "click_apple_mouse", -12, None),
    (5.75, "whoosh_fast_airy_zoom", -10, 0.6), (5.98, "impact_cinematic_slam", -3, 1.6), (6.04, "glitch_transition_02", -12, 0.6),
    (6.38, "whoosh_tech_data_09", -5, 1.2), (6.92, "click_apple_mouse", -8, None), (7.56, "click_apple_key_press", -8, None),
    (7.80, "click_apple_mouse", -7, None), (8.18, "whoosh_medium_transition", -9, 1.0),
    (9.38, "whoosh_fast_airy_zoom", -9, 0.8), (12.96, "impact_stinger_suspense_hit", -4, 1.8),
    (13.58, "whoosh_tech_data_10", -5, 1.2), (15.00, "click_ui_menu_open_08", -12, 0.5), (15.57, "click_apple_mouse", -6, None),
    (16.40, "whoosh_tech_data_11", -5, 1.2), (17.58, "click_apple_mouse", -5, None), (19.66, "sub_bass_dive_short", -6, None),
    (20.99, "impact_cinematic_slam", -9, 1.2), (21.74, "click_apple_mouse", -5, None), (21.80, "whoosh_medium_transition", -12, 0.7),
    (23.26, "boom_dark_low_hit", -5, 2.0),
    (24.52, "whoosh_tech_data_08", -5, 1.2), (26.00, "boom_cinematic_deep", -3, 2.2), (26.02, "sub_bass_dive_50hz", -6, 2.0),
    (28.50, "whoosh_tech_data_09", -5, 1.2), (28.90, "riser_fast_short_clean", -8, 0.9), (29.78, "click_apple_mouse", -3, None),
    (29.80, "sub_bass_dive_short", -10, None),
]

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def lufs(path, start=None, dur=None):
    cmd = ["ffmpeg", "-nostats"] + (["-ss", str(start)] if start else []) + ["-i", str(path)] + (["-t", str(dur)] if dur else []) + ["-af", "ebur128", "-f", "null", "-"]
    v = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", run(cmd).stderr, re.M)
    return float(v[-1])

def peak(path):
    return float(re.search(r"max_volume: (-?[\d.]+)", run(["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"]).stderr).group(1))

def dur(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).stdout)

out = HF / "assets" / "sfx"; out.mkdir(parents=True, exist_ok=True)
tags, ends = [], {}
for k, (t, name, gain, maxd) in enumerate(CUES):
    t = round(_c.warp(t), 2)
    src = SFX / f"{name}.mp3"; dst = out / src.name
    if not dst.exists(): shutil.copy(src, dst)
    d = round(min(dur(dst), maxd or 99, LENGTH - t), 2)
    vol = round(max(0.05, min(1.0, 10 ** ((-6 + gain - peak(dst)) / 20))), 3)
    tr = next((n for n in sorted(ends) if ends[n] <= t), None) or 22 + len(ends)
    ends[tr] = t + d
    tags.append(f'      <audio id="sfx{k:02d}" class="clip" data-start="{t}" data-duration="{d}" data-track-index="{tr}" data-volume="{vol}" data-fade-out="0.08" src="assets/sfx/{dst.name}"></audio>')
mdst = HF / "assets" / "audio" / "music.mp3"; shutil.copy(MUSIC, mdst)
vo_l, mu_l = lufs(HF / "assets/audio/vo.mp3"), lufs(mdst, OFFSET, LENGTH)
mvol = round(max(0.02, min(1.0, 10 ** (((vo_l - UNDER) - mu_l) / 20))), 3)
print(f"VO {vo_l} LUFS, music {mu_l} LUFS -> music volume {mvol} ({UNDER} LU under)")
tags.append(f'      <audio id="music" class="clip" data-start="0" data-duration="{LENGTH}" data-media-start="{OFFSET}" data-track-index="21" data-volume="{mvol}" data-fade-in="0.3" data-fade-out="2.0" src="assets/audio/music.mp3"></audio>')
(P / "audio_tags.html").write_text("\n".join(tags) + "\n")
print(len(tags), "audio tags")
