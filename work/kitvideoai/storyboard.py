"""Numbered storyboard sheets: one frame per beat (+ one inside every board slide), time and VO line under each."""
import glob, sys, pathlib
from PIL import Image, ImageDraw, ImageFont
snap = sys.argv[1]; out = pathlib.Path(sys.argv[2]); tag = sys.argv[3] if len(sys.argv) > 3 else "v1"
F = [
 (2.75, "Scene 1 · Hook (gelap)", "Ok, siapa sini yang nak belajar buat video AI"),
 (3.15, "Slide kiri: gelap → cerah", "(pertukaran page)"),
 (5.0, "Scene 2 · Kad tutorial bertimbun (cerah)", "tapi banyak sangat dekat TikTok tu cara nak buat"),
 (6.3, "Scene 2 · Cop PENING?", "sampai pening?"),
 (6.72, "Slide atas: cerah → gelap", "(pertukaran page)"),
 (7.6, "Scene 3 · Cursor bina logo live", "Meh, dapatkan saya punya package"),
 (9.2, "Scene 3 · Kotak produk masuk", "panduan belajar."),
 (11.3, "Scene 4 · Ladder Part 1–9", "Dalam ni lengkap … untuk beginner"),
 (13.4, "Scene 4 · ADVANCE", "daripada basic sampai technique advanced."),
 (13.9, "Slide kiri: gelap → cerah", "(pertukaran page)"),
 (15.0, "Scene 5 · Group Support (cerah)", "Kalau tak faham, jangan risau. Grup support"),
 (16.3, "Scene 5 · Tap + sedang menaip", "disediakan sekali."),
 (16.72, "Slide bawah: cerah → gelap", "(pertukaran page)"),
 (17.5, "Scene 6 · Klik menu Silibus", "Dekat dalam ni, tengok"),
 (19.9, "Scene 6 · Silibus penuh", "apa yang ada syllabus. Banyak kan?"),
 (21.1, "Scene 7 · Kaunter Part 9", "Sampai part yang ke-9"),
 (22.6, "Scene 7 · Klik Bonus", "dan ada bonus lagi … video"),
 (24.3, "Scene 7 · Update percuma", "dan dapat update percuma lagi."),
 (24.85, "Slide kanan: gelap → cerah", "(pertukaran page)"),
 (26.6, "Scene 8 · ∞ Lifetime Access (cerah)", "Dan saya punya package ni, Lifetime Access."),
 (28.4, "Scene 8 · Belajar sampai faham", "Boleh belajar sampai faham."),
 (28.83, "Slide atas: cerah → gelap", "(pertukaran page)"),
 (29.85, "Scene 9 · CTA diklik", "Jadi kalau nak, klik link dekat bio."),
 (33.3, "Scene 9 · End card + tandatangan", "(tahan, tiada VO)"),
]
files = sorted(glob.glob(f"{snap}/frame-*.png"))
assert len(files) == len(F), (len(files), len(F))
fb = "/root/.cache/hyperframes/fonts"
def font(sz, bold=True):
    for c in glob.glob("/usr/share/fonts/**/*.ttf", recursive=True):
        if ("Bold" in c) == bold and "DejaVuSans" in c and "Mono" not in c and "Condensed" not in c and "Oblique" not in c:
            return ImageFont.truetype(c, sz)
    return ImageFont.load_default()
fN, fT, fV = font(34), font(22), font(24, False)
TW, TH = 640, 360; CAP = 120; PAD = 24; COLS = 3; ROWS = 4
per = COLS * ROWS
for page in range((len(F) + per - 1) // per):
    W = PAD + COLS * (TW + PAD); H = 90 + ROWS * (TH + CAP + PAD)
    sheet = Image.new("RGB", (W, H), (14, 16, 20)); d = ImageDraw.Draw(sheet)
    d.text((PAD, 28), f"Kit Video AI — Storyboard {tag} · halaman {page + 1}", font=fN, fill=(254, 214, 0))
    for j, k in enumerate(range(page * per, min(len(F), (page + 1) * per))):
        t, label, vo = F[k]
        x = PAD + (j % COLS) * (TW + PAD); y = 90 + (j // COLS) * (TH + CAP + PAD)
        im = Image.open(files[k]).convert("RGB").resize((TW, TH), Image.LANCZOS); sheet.paste(im, (x, y))
        d.rounded_rectangle((x + 12, y + 12, x + 76, y + 60), 12, fill=(254, 214, 0))
        d.text((x + 44, y + 36), str(k + 1), font=fN, fill=(5, 7, 10), anchor="mm")
        d.text((x, y + TH + 10), f"{t:.2f}s · {label}", font=fT, fill=(245, 247, 250))
        words, line, lines = f"VO: “{vo}”".split(), "", []
        for w in words:
            if d.textlength(line + " " + w, font=fV) > TW: lines.append(line); line = w
            else: line = (line + " " + w).strip()
        lines.append(line)
        for n, ln in enumerate(lines[:3]):
            d.text((x, y + TH + 44 + n * 28), ln, font=fV, fill=(190, 196, 205))
    sheet.save(out / f"kitvideoai_storyboard_{tag}_p{page + 1}.jpg", quality=88)
    print(out / f"kitvideoai_storyboard_{tag}_p{page + 1}.jpg")
