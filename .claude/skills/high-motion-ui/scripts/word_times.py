"""Print the VO's word times as readable lines, so every scene anchor can be set to a spoken word.

Usage: python3 word_times.py <project_dir>/hf/assets/audio/transcript.json [--gap 0.45]
A new line starts at every pause longer than --gap seconds.
"""
import json
import sys

path = sys.argv[1]
gap = float(sys.argv[sys.argv.index("--gap") + 1]) if "--gap" in sys.argv else 0.45
d = json.load(open(path))
words = d if isinstance(d, list) else d.get("words") or d.get("segments")
line, last = [], None
for w in words:
    t = w.get("text") or w.get("word")
    s, e = w.get("start"), w.get("end")
    if last is not None and s - last > gap and line:
        print("  ".join(line))
        line = []
    line.append(f"{s:6.2f} {t}")
    last = e
if line:
    print("  ".join(line))
