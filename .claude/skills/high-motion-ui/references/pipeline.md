# High Motion UI — pipeline

## Project layout

```
work/<name>/
  build_example.py      copied from template/, then edited (scenes, ORDER, DUR, LIGHT, SLIDES)
  audio_tags.html       written by scripts/build_audio.py, injected into hf/index.html
  hf/                   npx hyperframes init hf --example blank --non-interactive
    index.html          generated: scene hosts + VO + music + SFX
    compositions/*.html generated: one file per scene
    assets/audio/vo.mp3, transcript.json
    assets/img|modules|vault|clips|teaser|sfx/
    storyboard/
output/<name>_16x9.mp4, <name>_storyboard_p1.jpg …
```

## Steps

1. `cp .claude/skills/high-motion-ui/template/build_example.py work/<name>/` and `cd work/<name>`;
   `npx hyperframes init hf --example blank --non-interactive`.
2. VO into `hf/assets/audio/vo.mp3`; `npx hyperframes transcribe hf/assets/audio/vo.mp3 -d hf -e whisper -m small -l ms`;
   `python3 .claude/skills/high-motion-ui/scripts/word_times.py hf/assets/audio/transcript.json`.
3. Assets into `hf/assets/…` (same names as the example, or change the paths in the scene blocks).
   To start before they arrive: `/usr/bin/python3 …/scripts/make_placeholders.py .` (never ship placeholders).
4. Logo pieces: `python3 …/scripts/build_logo.py . --top "nama" --main "BRAND" --tiles LOGO --sign "Nama"`,
   or rebuild the real logo as pieces with the same ids (see "VectorCraft" below).
5. Edit `build_example.py`:
   - `ORDER` and `DUR` (scene slots), `LIGHT` (light pages), `SLIDES` (board pans and their direction).
   - One `scene(...)` block per scene; `SCENES.append((id, start, duration))` after it. Anchor every tween to a word:
     local time = word start − scene start.
   - New ids must be unique across all scenes and must never equal a scene id.
6. `python3 build_example.py`, then `cd hf && npx hyperframes check` (0 errors; review warnings).
7. Audio: `/usr/bin/python3 …/scripts/build_audio.py . --music input/music.mp3 --sfx input/sfx --offset <s>`;
   edit its `CUES` from your scene timings first (whoosh on every slide, click on every visible click, impact/boom
   on 2–3 key words, one riser into the CTA). Rerun `build_example.py`.
8. Storyboard (`storyboard-frames`): one frame per beat at the readable instant + one mid-slide frame per board
   pan. Loop until "ok storyboard".
9. Render: `cd hf && npx hyperframes render --output ../output/<name>_16x9.mp4`.
10. Verify:
    - `ffmpeg -nostats -i out.mp4 -af ebur128=peak=true -f null -` → I ≈ −15.5 LUFS, peak ≤ −1 dBTP.
    - Measure the bed alone at its volume vs the VO; keep ≈ 14 LU between them.
    - Blank scan: sample 10 fps at 192×108 and flag any ≥ 0.3 s run with luminance std-dev < 10.
    - Look at one frame per scene from the MP4 itself.
    - Say clearly that the mix was measured, not heard.

## Choosing music

Search the student's library (or Epidemic Sound with their account) for **advertising funk**: Funk / Beats,
Happy or Restless, 110–125 BPM, a groove from bar one. Avoid corporate-uplifting and documentary pads, and
trailer tracks with big drops (they swamp the voice). Profile the track's loudness every 2 s with ffmpeg and start
on a full-groove bar; `build_audio.py` sets the level from measured LUFS.

## VectorCraft (optional, Mac)

For a pixel-faithful logo build, rebuild the student's logo in VectorCraft headless and export SVG with outlined
text, one named object per piece:
```bash
brew install vectorcraft-cli
vectorcraft-cli run --commands logo-commands.json --export logo.png
```
`logo-commands.json` is a list of `{"command": ..., "params": ...}`: `file.new` (1254×1254 px), `text.create`,
`path.create` (`d` = SVG path; holes drawn the opposite way round), `paint.setFill`, `paint.setStroke` (`none: true`
— new shapes get a black stroke by default), `object.setProps` (`name` becomes the SVG id), and finally
`document.export` with `{"path": "hf/assets/img/logo-build.svg", "svg": {"outlineText": true}}`. Refer to an earlier
step's result with `"$N.id"`. Font styles a family lacks are silently replaced by the closest one, so check the PNG.
Without VectorCraft, `build_logo.py` writes the pieces as plain SVG.
