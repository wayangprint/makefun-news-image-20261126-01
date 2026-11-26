#!/usr/bin/env python3
"""Compose the final 1024x1024 front-page image for news-image-20261126.

Masthead with the date, the generated photo in the middle, and five short
story rows below. Text is drawn with PIL (crisp vector fonts) so every label
stays legible. Output is a JPEG (kept under 1 MiB) written to entry.png,
which the rules allow: the file is told apart by its first bytes.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(
    HERE,
    "media-generation-entry-source-0-85296982-19ae-44a0-b6ee-eb022c84de04.png",
)
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
NAVY = (12, 27, 42)
AMBER = (245, 166, 35)
PAPER = (247, 243, 236)
INK = (16, 32, 48)
GREY = (74, 84, 96)
LINE = (214, 206, 192)


def font(bold: bool, size: int) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    path = os.path.join("/usr/share/fonts/truetype/dejavu", name)
    return ImageFont.truetype(path, size)


def fit_text(draw, text, fnt, max_w):
    """Shrink the font until the text fits max_w (never below 60% size)."""
    size = fnt.size
    while draw.textlength(text, font=fnt) > max_w and size > int(fnt.size * 0.6):
        size -= 1
        fnt = ImageFont.truetype(fnt.path, size)
    return fnt


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


STORIES = [
    (
        "OIL SHOCK IN THE GULF",
        "Houthis claim a strike on Saudi Arabia's Ras Tanura refinery; "
        "tankers hit mines in the Strait of Hormuz.",
    ),
    (
        "MUMBAI REMEMBERS 26/11",
        "India marks 18 years since the 2008 Mumbai terror attacks.",
    ),
    (
        "GAZA TRUCE UNDER STRAIN",
        "Israel kills a senior Hamas security chief in Gaza as the "
        "ceasefire frays.",
    ),
    (
        "UKRAINE HITS RUSSIAN REFINERIES",
        "Kyiv strikes oil plants; Moscow's own figures put its war "
        "dead near 500,000.",
    ),
    (
        "PAKISTAN'S FIRST ASTRONAUT",
        "Muhammad Zeeshan Ali joins China's Shenzhou-24 mission to "
        "the Tiangong station.",
    ),
]

canvas = Image.new("RGB", (W, H), PAPER)
draw = ImageDraw.Draw(canvas)

# --- Masthead ---------------------------------------------------------------
draw.rectangle([0, 0, W, 112], fill=NAVY)
title_f = font(True, 52)
title = "THE WORLD IN ONE PICTURE"
tw = draw.textlength(title, font=title_f)
draw.text(((W - tw) / 2, 12), title, font=title_f, fill=(255, 255, 255))
date_f = font(True, 30)
date = "THURSDAY, 26 NOVEMBER 2026"
dw = draw.textlength(date, font=date_f)
draw.text(((W - dw) / 2, 68), date, font=date_f, fill=AMBER)

# Source-relative crop: the top 60% of the photo holds the smoke plume, the
# refinery and the skyline (the lead story's visuals); the tanker and the
# lower water are outside this band. Crop that band, then scale to the
# 1024x508 photo area (same aspect ratio, no distortion).
photo = Image.open(SRC).convert("RGB")
pw, ph = photo.size
box = (int(pw * 0.097), 0, int(pw * 0.903), int(ph * 0.60))
photo = photo.crop(box).resize((W, 508), Image.LANCZOS)
canvas.paste(photo, (0, 112))

# --- Story rows ---------------------------------------------------------------
y = 620
head_f = font(True, 26)
sub_f = font(False, 21)
for i, (head, sub) in enumerate(STORIES, start=1):
    # number chip
    draw.rounded_rectangle([28, y + 8, 72, y + 52], radius=8, fill=AMBER)
    num_f = font(True, 26)
    num = str(i)
    nw = draw.textlength(num, font=num_f)
    draw.text((50 - nw / 2, y + 14), num, font=num_f, fill=(255, 255, 255))
    # headline
    hf = fit_text(draw, head, head_f, 900)
    draw.text((92, y + 4), head, font=hf, fill=INK)
    # sub-line, wrapped to at most 2 lines
    lines = wrap(draw, sub, sub_f, 900)[:2]
    sy = y + 36
    for line in lines:
        draw.text((92, sy), line, font=sub_f, fill=GREY)
        sy += 24
    y += 80
    if i < len(STORIES):
        draw.line([28, y - 6, W - 28, y - 6], fill=LINE, width=2)

canvas.save(OUT, format="JPEG", quality=88, optimize=True)
print("wrote", OUT, os.path.getsize(OUT), "bytes")
