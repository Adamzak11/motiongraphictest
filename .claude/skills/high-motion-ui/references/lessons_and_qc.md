# High Motion UI — lessons and QC

## Feedback history (VGC tutorial ad, Nov 2026)

| Round | Coach Am said | What changed |
|---|---|---|
| 1 | A generic dark template "nampak macam template kosong, boring" | Pull the real brand: site colours, fonts, logo, real screenshots, real thumbnails |
| 2 | Script too short; the tutorial is the product, the vault is only a feature | SEEIUWTOA ~54 s, product first, features as supporting proof |
| 3 | Wants "Glassmorphic Apple vibe", clean and professional, with the studied ad's smoothness | Frosted glass, mesh gradient, Inter, expo eases, deeper blur-in, DOF floats |
| 4 | The vault scene (a tilted flat screenshot) "tak capai benchmark" | Rebuilt as a live feature tour: click menu → page changes, then fill / copy / paste |
| 5 | Show the owner's real work when the VO names him; show a client's face | Teaser cards with real clips; the client clip chosen where his face and a strong line are on screen |
| 6 | End card should feel alive | Real hero card (the site's "watch first" card with the owner's thumbnail) instead of a stock photo |
| 7 | "Blank page lama sangat" | A scene stayed black 2.5 s: an element id equalled the scene id. Fixed; blank scan added to QC |
| 8 | "Tak nak 100 % gelap" — like the reference, dark then bright pages | Light theme pages alternate with dark ones |
| 9 | Dark ↔ light needs slide left / up / down / right, "macam satu board yang seamless" | Board-pan transitions with the outgoing slot extended under the incoming page |
| 10 | Corporate bed rejected; trailer bed "kuat sampai suara tenggelam" | Upbeat advertising funk, measured ≈ 14 LU under the VO |

Standing preferences (from earlier work too): premium SFX only (no cute pops, bubbles, chimes, sparkles); the voice
is never drowned; no overlays on faces; use the student's own music/SFX library when they have one.

## QC checklist (before every storyboard and every render)

- [ ] `npx hyperframes check`: 0 errors; no `overlapping_gsap_tweens` left on purpose.
- [ ] No element id equals a scene id; ids unique across scenes.
- [ ] Every page has a visible change at least every ~1.5 s; no static frame > 2 s except the end card.
- [ ] Blank scan of the render: no ≥ 0.3 s run of near-uniform frames.
- [ ] Every board slide: both pages move together, no gap, no flash of the root background.
- [ ] Text ≥ 28 px for reading, inside 90 % action-safe; gradient words readable on both themes.
- [ ] Real assets only (logo, screenshots, thumbnails, teasers); no placeholder labels; private data blurred.
- [ ] Words land on their spoken word (±0.1 s); key words punch.
- [ ] Music ≈ 14 LU under VO; master ≈ −15.5 LUFS, peak ≤ −1 dBTP; SFX premium, none repeated back to back.
- [ ] No price, result or offer that the owner has not confirmed.
- [ ] Say what was measured versus heard.
