"""Create neutral placeholder assets so the example build runs before the real assets arrive.

Every file it writes is labelled "PLACEHOLDER" — replace each one with the student's real material
(logo, screenshots, thumbnails, teaser clips, style previews) before the storyboard.
Existing files are never overwritten.

Usage: /usr/bin/python3 make_placeholders.py <project_dir>
"""
import pathlib
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

proj = pathlib.Path(sys.argv[1]) / "hf" / "assets"
PAL = [((24, 32, 28), (180, 245, 87)), ((14, 30, 40), (67, 224, 194)), ((20, 22, 46), (124, 140, 255)),
       ((36, 26, 20), (255, 158, 122)), ((28, 20, 40), (196, 150, 255)), ((18, 34, 26), (120, 230, 150))]


def card(path, w, h, label, k=0, blur=0):
    path = proj / path
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    a, b = PAL[k % len(PAL)]
    im = Image.new("RGB", (w, h), a)
    d = ImageDraw.Draw(im)
    for y in range(h):  # soft diagonal glow
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * 0.35 * t) for i in range(3)))
    d.rounded_rectangle([w * 0.06, h * 0.08, w * 0.94, h * 0.92], radius=int(min(w, h) * 0.06), outline=b, width=max(2, w // 200))
    d.text((w * 0.1, h * 0.12), f"PLACEHOLDER\n{label}", fill=b, font_size=max(14, int(min(w, h) * 0.08)))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im.save(path, quality=88)


def clip(path, w, h, dur, k):
    path = proj / path
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    a, b = PAL[k % len(PAL)]
    c0 = "0x%02x%02x%02x" % a
    c1 = "0x%02x%02x%02x" % b
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    f"gradients=s={w}x{h}:c0={c0}:c1={c1}:speed=0.02:d={dur}", "-r", "30",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(path)], check=True)


card("img/logo.png", 629, 369, "logo")
card("img/devices.jpg", 1200, 800, "laptop + phone", 1)
card("img/team.jpg", 1200, 800, "audience photo", 2)
card("img/site.jpg", 1920, 1080, "website screenshot", 3)
card("img/site-blur.jpg", 1920, 1080, "website (blurred)", 3, blur=18)
card("img/endcard.jpg", 900, 668, "hero card / thumbnail", 4)
for i in range(1, 8):
    card(f"modules/m0{i}.jpg", 1280, 720, f"thumbnail {i}", i)
card("modules/cover.jpg", 1280, 720, "cover", 5)
for i in range(1, 7):
    card(f"vault/p{i}.jpg", 270, 480, f"style {i}", i)
    clip(f"clips/clip{i}.mp4", 540, 960, 4, i)
clip("teaser/teaser1.mp4", 960, 540, 3.2, 1)
clip("teaser/teaser2.mp4", 960, 540, 3.2, 2)
vo = proj / "audio" / "vo.mp3"
if not vo.exists():
    vo.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "54",
                    "-c:a", "libmp3lame", "-b:a", "128k", str(vo)], check=True)
print("placeholders ready in", proj)
