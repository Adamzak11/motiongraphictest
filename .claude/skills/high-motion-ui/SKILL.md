---
name: high-motion-ui
description: >-
  "High Motion UI": Coach Am's locked 16:9 motion-ad style for selling a digital product, course or app, 100 %
  motion over a voice-over. Apple-style glass UI (frosted panels, drifting mesh gradient, Inter, lime-to-teal
  accents) with smooth "live design" motion: a named cursor builds the logo on an artboard, the product's real
  features are demoed as clickable UI (click a menu, the page changes, then fill, copy and paste on the VO words),
  depth-of-field glass floats, blur-in words, slot rolls, a module ladder, real teaser clips with real faces, and a
  handwritten signature on the end card. Dark and light pages alternate, joined by board-pan slides. Upbeat funk
  bed well under the voice, premium SFX only. Use whenever the user says "High Motion UI", "style High Motion",
  "macam iklan VGC tu" or asks for a premium Apple-style UI motion ad for a course, app or digital product.
  Built with HyperFrames; renders the real MP4.
---

# High Motion UI

First shipped as Coach Am's **VGC "Edit Video Guna Code" tutorial ad** (16 Nov 2026, 57 s, 16:9, VO by an
ElevenLabs voice). Approved after ten storyboard rounds with "aku suka laa style motion ni". The motion language
was studied from a viral "Motion Graphic with Claude" ad (see `references/reference_breakdown.md`); the look is
Apple-ecosystem glass. Nothing from either source is copied: the student's own brand, product and claims only.

What changes per video and what stays locked:
- **Per video:** the script, the scene list and beats, which devices to use (`references/motion_vocabulary.md`),
  every word on screen, the real assets, the music track, runtime.
- **Locked:** the identity table below. Every video should feel like the same family, never like a re-skin of the
  VGC ad.

Where everything lives:
- `references/pipeline.md`: project layout, timing model, commands, audio, optional VectorCraft logo build, render
  and verify. Read it before building.
- `references/style_spec.md`: exact numbers (tokens, glass CSS, light theme, type, eases, slides, floats, levels).
- `references/motion_vocabulary.md`: the 16 devices, when to use each and where it lives in the example build.
- `references/lessons_and_qc.md`: Coach Am's feedback history and the QC checklist. Read before the first storyboard.
- `references/reference_breakdown.md`: the benchmark ad, beat by beat.
- `template/build_example.py`: the working 11-scene example (all copy and assets are neutral placeholders).
- `scripts/`: `make_placeholders.py`, `build_logo.py`, `word_times.py`, `build_audio.py`.

## Locked identity

| Layer | Rule |
|---|---|
| Stage | Two themes. **Dark**: `#05070A` with a drifting mesh of lime / teal / blue glows. **Light**: `#EEF2F6` with the same glows in pastel. Never 100 % dark: alternate, e.g. hook dark → problem light → solution dark. Roughly a third of the pages are light |
| Glass | Every panel is frosted glass: 160° white gradient (13 % → 4 % on dark, 90 % → 58 % on light), 1 px white border, `backdrop-filter: blur(34px) saturate(170%)`, deep soft shadow, inset top highlight. Radius 28–40, pills 999 |
| Type | **Inter** 700, tracking −0.045 em, tight leading. Key words in the lime → teal gradient (`#D2FF7A → #43E0C2` on dark, `#4FAE1E → #0E9F86` on light). JetBrains Mono for prompts, code and labels. Min 28 px for reading text |
| Accent | The student's brand colour drives the accent; the VGC build used lime `#B4F557`. One accent family per video |
| Motion | Entrances `expo.out` 0.6 s; words blur in (18 px → 0) on their spoken word; restrained `back.out(1.4)` only for pops. The camera never sits still: slow push 3–6 % per scene, punch +3 % on the key action |
| Live build | A cursor with a name tag ("Claude", or "Korang" for the viewer) builds the logo on a glass artboard: selection boxes with round handles, a size tag, pieces landing one by one, a blinking cursor bar |
| Feature tour | The product is shown working, never as a flat screenshot: a glass app window, a highlight pill slides to each menu item, each click swaps the page (blur-slide), then form fill → "Copy prompt" → the prompt sheet flies into the AI panel on the VO's own words |
| Depth | 3–6 glass floats per scene with icons, some sharp, some blurred 6–11 px (depth of field), drifting slowly |
| Transitions | Within a theme: cut on the word. **Dark ↔ light: board pan** (the outgoing page and the incoming page move together, left / up / right / down in turn, 0.55 s `power3.inOut`), so the whole ad reads as one seamless board |
| Real material | Real logo, real screenshots rebuilt as live UI, real thumbnails, real teaser clips that show real faces (the owner and a client), the student's own preview videos. Placeholders never ship |
| Audio | Upbeat advertising funk (≈ 110–125 BPM) about **14 LU under the VO**, measured. Premium SFX only: whoosh on every slide, dry clicks on real cursor clicks, impact / boom / sub on the 2–3 key words, one riser into the CTA. No cartoon pops, bubbles, chimes or sparkles |
| End card | Logo built from pieces, gradient pill CTA with the user's label clicked by the cursor, a real hero card on the right, "Diajar oleh" + handwritten signature drawn on, floats, cursor bar blinking. Holds ≥ 2.5 s |
| Honesty | No invented prices, results, testimonials or scarcity. Unconfirmed offers stay out of the video. Blur private data in screenshots |

## Storyboard first (must)

Use `storyboard-frames` before any MP4 render: build, snapshot one still per beat (plus one frame inside every
board slide), let the student refine frame by frame, render only after "ok storyboard".

## Workflow

1. **Script and VO.** Read `vgc-master-knowledge` (SEEIUWTOA ≈ 45–55 s suits this style). The student makes or
   approves the VO; transcribe it and list word times with `scripts/word_times.py`.
2. **Assets.** Ask for: logo, product screenshots or live site URL (capture it with `npx hyperframes capture`),
   module or product thumbnails, 1–2 short teaser clips that show real people, preview videos, a hero image for the
   end card. Use `make_placeholders.py` only to start building before they arrive.
3. **Plan.** A beat table (time | VO words | page theme | device | real asset) and the slide map (which cuts are
   board pans). Wait for "ok".
4. **Build.** Copy `template/build_example.py` into `work/<name>/`, `npx hyperframes init hf --example blank`,
   `build_logo.py` (or the student's logo rebuilt as pieces), then rewrite the scene blocks for the new beats.
   Keep the helpers. `npx hyperframes check` must show 0 errors.
5. **Audio.** `build_audio.py --music … --sfx …` with a cue list from the scene timings; rerun the build.
6. **Storyboard → render → verify** (`references/pipeline.md`): 1920×1080, 30 fps, about −15 LUFS, peak ≤ −1 dBTP,
   music ≈ 14 LU under VO, no blank stretch (scan, see QC).

## Known gotchas

- **Never give an element an id equal to a scene id** (e.g. `#s3-code` inside scene `s3-code`). The selector then
  hits the scene host and the whole page stays black until that tween runs. Check every new id against `ORDER`.
- Two tweens on the same property need `immediateRender: false` on the later one; shorten entrance durations
  when a later tween on the same element starts within 0.6 s (the check reports `overlapping_gsap_tweens`).
- Board slides need the outgoing scene's slot extended by `T_SLIDE`; `scene()` and the host builder do it from
  `SLIDES`. The scene root is transparent and the board carries the background, or the incoming page hides the
  outgoing one.
- A class named `<prefix>-fl` is taken by the floats; don't reuse it for labels.
- Blur on footage goes through `media-treatment`; pre-blur still images with ffmpeg instead of CSS on photos.
- Videos inside scenes: time the `<video>` (class `clip`, `muted`), animate only its wrapper.
- Paths with `[VGC]` break shell globs; quote them. Use `/usr/bin/python3` for Pillow.

## Communication

Reply in Bahasa Melayu santai (aku/korang), short. On-screen copy uses the user's exact words. Say what was
measured versus heard: you cannot listen to the mix.
