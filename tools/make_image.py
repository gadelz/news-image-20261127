#!/usr/bin/env python3
"""Generate a single world-news poster for Friday 27 November 2026.

Draws everything from scratch with PIL (no images downloaded from the web).
Output: assets/entry.png (1024x1024, PNG, well under 1 MiB).
Deterministic: no timestamps, no randomness, no file paths leak into pixels.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG_TOP = (12, 18, 31)       # deep ink navy
BG_BOTTOM = (8, 12, 21)
INK = (243, 246, 251)       # off-white text
MUTED = (152, 163, 181)     # secondary gray
AMBER = (255, 179, 0)       # signal accent
RULE = (43, 55, 77)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, txt, f):
    return draw.textlength(txt, font=f)


def wrap(draw, txt, f, max_w):
    words = txt.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rrect(draw, box, r, fill):
    draw.rounded_rectangle(box, radius=r, fill=fill)


# ---- palette for category chips (muted but distinct on dark) ----
CAT_COLOR = {
    "MIDDLE EAST": (240, 160, 48),
    "ECONOMY": (91, 155, 213),
    "EUROPE": (224, 86, 86),
    "AFRICA": (53, 176, 176),
    "CLIMATE": (87, 184, 122),
    "ASIA-PACIFIC": (169, 123, 214),
}

STORIES = [
    ("MIDDLE EAST", "Israel says it can strike Iran without U.S. help; drone attack in Kuwait kills two Italians"),
    ("ECONOMY", "Trump's tariffs on 14 economies rejected by China, Japan and EU; trade bloc talks in Vietnam"),
    ("EUROPE", "EU budget summit deadlock: Merz demands cuts; Meloni says \"light-years away\""),
    ("EUROPE", "Trump urges Putin to end aggression across Europe; North Korea halts arms to Russia"),
    ("AFRICA", "DRC Ebola outbreak tops 12,000 cases, 5,900 deaths - fastest on record, in eight provinces"),
    ("CLIMATE", "Thanksgiving storm: 800,000 without power on U.S. East Coast; 2,200 flights delayed"),
    ("ASIA-PACIFIC", "New Zealand's Luxon short of majority; centrist Opportunity Party holds balance"),
    ("AFRICA", "Kenyan cult leader Paul Mackenzie guilty of manslaughter over 123 deaths"),
]


def build():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    # subtle vertical gradient background
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)

    M = 60  # side margin
    content_w = W - 2 * M

    f_small = font(SANS, 25)
    f_small_b = font(SANS_BOLD, 25)
    f_date = font(SANS_BOLD, 150)
    f_date_sub = font(SANS_BOLD, 50)
    f_day = font(SANS_BOLD, 29)
    f_num = font(SANS_BOLD, 31)
    f_chip = font(SANS_BOLD, 16)
    f_lab = font(SANS_BOLD, 24)
    f_foot = font(SANS, 21)

    # ---- top accent bar ----
    d.rectangle([(0, 0), (W, 10)], fill=AMBER)

    # ---- masthead ----
    d.text((M, 44), "WORLD NEWS", font=f_small_b, fill=AMBER)
    # giant day number, with the month/year and weekday beside it
    d.text((M, 72), "27", font=f_date, fill=INK)
    tx = M + 276
    d.text((tx, 100), "NOVEMBER 2026", font=f_date_sub, fill=INK)
    d.text((tx, 168), "FRIDAY", font=f_day, fill=MUTED)
    y = 246
    d.line([(M, y), (M + content_w, y)], fill=RULE, width=3)
    y += 40

    # ---- stories ----
    row_h = 82
    start = y
    # fixed chip width so numbers, chips and headlines all sit in clean columns
    f_chip = font(SANS_BOLD, 16)
    chip_w = int(max(text_w(d, cat, f_chip) for cat, _ in STORIES) + 24)
    for i, (cat, label) in enumerate(STORIES):
        top = start + i * row_h
        # number
        d.text((M, top), f"{i+1:02d}", font=f_num, fill=AMBER)
        num_w = text_w(d, f"{i+1:02d}", f_num)
        # category chip (fixed width, text left-aligned inside)
        cx = M + num_w + 30
        chip = CAT_COLOR[cat]
        rrect(d, (cx, top + 3, cx + chip_w, top + 36), 9, chip)
        d.text((cx + 12, top + 5), cat, font=f_chip, fill=(255, 255, 255))
        # label (wraps to 2 lines), all starting at the same x
        lab_x = cx + chip_w + 20
        lab_w = M + content_w - lab_x
        lines = wrap(d, label, f_lab, lab_w)
        ty = top + 1
        for ln in lines:
            d.text((lab_x, ty), ln, font=f_lab, fill=INK)
            ty += 34

    # ---- footer ----
    foot_y = start + len(STORIES) * row_h + 20
    d.line([(M, foot_y), (M + content_w, foot_y)], fill=RULE, width=2)
    d.text((M, foot_y + 14),
           "THE DAY'S WORLD NEWS IN ONE IMAGE  \u00b7  27 NOVEMBER 2026",
           font=f_foot, fill=MUTED)

    return img


def main():
    img = build()
    os.makedirs("assets", exist_ok=True)
    out = "assets/entry.png"
    img.save(out, format="PNG", optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
