# High Motion UI — exact numbers

All values are the ones in `template/build_example.py` (the approved VGC build). Canvas 1920×1080, 30 fps.

## Tokens

| Token | Dark page | Light page |
|---|---|---|
| Board background | `#05070A` | `#EEF2F6` |
| Mesh glows (radial, 70 % falloff) | lime `rgba(180,245,87,.30)` at 18 % / 82 %, teal `rgba(64,220,200,.24)` at 84 % / 16 %, blue `rgba(96,118,255,.22)` at 72 % / 84 %, white `.06` at 40 % / 10 % | same positions at `.45` / `.35` / `.28` |
| `--ink` | `#F5F7FA` | `#0B0F14` |
| `--grey` | `rgba(245,247,250,.62)` | `rgba(11,15,20,.6)` |
| `--lime` (solid accent) | `#B4F557` | `#3F9B14` |
| Gradient words | `#D2FF7A → #9BEF5A → #43E0C2` (95°) | `#4FAE1E → #0E9F86` |
| Warning (stamp only) | `#FF5A4E` | same |
| AI tag (cursor "Claude") | `#D97757` | same |

The mesh layer is `inset: -12 %` and drifts `x −60 → 60, y 30 → −30, rotate −3° → 3°` over 8 s in every scene.

## Glass

```css
background: linear-gradient(160deg, rgba(255,255,255,.13), rgba(255,255,255,.04));
border: 1px solid rgba(255,255,255,.16);
backdrop-filter: blur(34px) saturate(170%);
box-shadow: 0 30px 80px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.22);
/* light page */
background: linear-gradient(160deg, rgba(255,255,255,.9), rgba(255,255,255,.58));
border: 1px solid rgba(255,255,255,.95);
box-shadow: 0 30px 80px rgba(30,45,70,.14), inset 0 1px 0 #fff;
```
Radii: cards 30–40, app window 40, inputs 20, chips and buttons 999. The CTA pill uses the gradient with an
inset white highlight and a soft accent glow `0 20px 60px rgba(120,230,150,.35)`.

## Type

| Use | Size / weight |
|---|---|
| Hook / big statement | Inter 700, 150–200 px, −0.045 em |
| Section headline | 96–132 px |
| Card titles | 50–64 px |
| Body, list rows | 28–34 px (never under 28 for reading text) |
| Kicker | Inter 600, 30–32 px, `--grey` |
| Code, prompt, labels | JetBrains Mono 21–32 px |

## Motion

| Move | Value |
|---|---|
| Entrance | `expo.out`, 0.6 s, y 24–50 px, opacity 0 → 1 |
| Word blur-in | blur 18 px → 0 with the entrance, on the spoken word's start (−0.03 s) |
| Pop | `back.out(1.4)`, 0.3–0.5 s (chips, checks, floats, play glyphs) |
| Exit inside a scene | `power2.in`, 0.15–0.25 s, blur 10, x −40 |
| Camera | push 1 → 1.03–1.06 over the scene (`none`); punch +2–3 % `expo.out` 0.5 s on the key action; pans `expo.inOut` 0.6 s |
| Typing | `clip-path: inset(0 100% 0 0) → inset(0 0 0 0)`, `steps(12–48)` |
| Slot roll | word list in a pill window, `y` steps of the row height, `back.out(1.4)` 0.35 s, pill pulse 1.05 |
| Board slide | 0.55 s `power3.inOut`; outgoing `x/y 0 → ∓1920/1080`, incoming `±1920/1080 → 0`, same clock |
| Floats | size 80–180, blur 0–11 px (sharp ones z-index 40, blurred behind), drift y 30 → −50, rotate −6° → 6° over the scene, entrance stagger 0.07 |

## Audio

| Layer | Level |
|---|---|
| VO | about −19 LUFS integrated (ElevenLabs as delivered) |
| Music bed | about 14 LU under the VO (≈ −33 LUFS), fade-in 0.3, fade-out 2.0 |
| SFX | peak at −6 dBFS + per-cue gain (−2 to −12 dB) |
| Master | about −15.5 LUFS, true peak ≤ −1 dBTP |
