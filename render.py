#!/usr/bin/env python3
"""Render the Dec 5 front page to entry.png (1024x1024, deterministic).

Headless Chrome is unavailable in this environment, so the page is drawn
directly with Pillow using the same layout, colours, type sizes and copy as
render.html's design: masthead, six story panels, footer strip. Run twice and
the bytes are identical (no timestamps, no randomness).
    python3 render.py            # writes entry.png next to this file
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (246, 241, 231)
INK = (28, 26, 23)
RED = (158, 43, 37)
GREY = (107, 98, 87)
BODY = (51, 48, 43)
PANEL_BG = (255, 253, 246)
PANEL_BORDER = (217, 209, 189)
FAINT = (138, 129, 114)

F = "/usr/share/fonts/truetype/noto/"
sans = lambda s, b=False: ImageFont.truetype(F + ("NotoSans-Bold.ttf" if b else "NotoSans-Regular.ttf"), s)
serif = lambda s, b=False: ImageFont.truetype(F + ("NotoSerif-Bold.ttf" if b else "NotoSerif-Regular.ttf"), s)


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def center(draw, y, text, font, fill):
    draw.text((W / 2, y), text, font=font, fill=fill, anchor="ma")


PANELS = [
    ("peaks", "Papua", "At least 62 killed in Papua unrest",
     "Police say violent incidents across Indonesia\u2019s Papua region this week killed at least 62 people."),
    ("sun", "Sarov", "Five die in fire at Russian nuclear centre",
     "A powder charge self-detonated at the VNIIEF research centre in Sarov; officials say no radiation threat."),
    ("buildings", "Davos", "Lagarde elected chair of World Economic Forum",
     "The WEF board unanimously offers the chair to the ECB chief, who steps down on 7 February 2027."),
    ("satellite", "Hormuz", "US destroys second Iranian sea drone in a week",
     "CENTCOM says a US aircraft destroyed an Iranian drone suspected of laying mines in the Strait of Hormuz."),
    ("crown", "London / Paris", "Britain and France deny purported Ukraine call",
     "Both governments deny a purported leaders\u2019 call on Ukraine after Russia summons their ambassadors."),
    ("chart", "Paris", "OECD sees global growth at 3.2% in 2026",
     "The OECD lifts its 2026 growth forecast to 3.2 percent, up from 2.9 percent in its September outlook."),
]

FOOTER = [
    "Eisenkot rejects Netanyahu\u2019s last-minute unity offer in Israel",
    "US measles cases near 7,000 in 2026, over triple last year\u2019s total",
    "India\u2019s central bank lifts its key rate to 6% to tame inflation",
]


def icon(draw, kind, x, y):
    c, w = RED, 3
    if kind == "buildings":
        draw.line([(x + 4, y + 42), (x + 4, y + 16), (x + 12, y + 10), (x + 12, y + 42)], fill=c, width=w)
        draw.line([(x + 12, y + 42), (x + 12, y + 4), (x + 24, y + 10), (x + 24, y + 42)], fill=c, width=w)
        draw.line([(x + 24, y + 42), (x + 24, y + 22), (x + 38, y + 22), (x + 38, y + 42)], fill=c, width=w)
        draw.line([(x + 4, y + 42), (x + 42, y + 42)], fill=c, width=w)
    elif kind == "crown":
        draw.polygon([(x + 4, y + 36), (x + 8, y + 18), (x + 16, y + 28), (x + 23, y + 10),
                      (x + 30, y + 28), (x + 38, y + 18), (x + 42, y + 36)], outline=c, width=w)
        draw.line([(x + 4, y + 42), (x + 42, y + 42)], fill=c, width=w)
    elif kind == "satellite":
        draw.rectangle([x + 16, y + 16, x + 30, y + 30], outline=c, width=w)
        draw.line([(x + 16, y + 23), (x + 4, y + 23)], fill=c, width=w)
        draw.line([(x + 30, y + 23), (x + 42, y + 23)], fill=c, width=w)
        draw.line([(x + 23, y + 16), (x + 23, y + 4)], fill=c, width=w)
        draw.line([(x + 23, y + 30), (x + 23, y + 42)], fill=c, width=w)
        draw.line([(x + 4, y + 12), (x + 4, y + 34)], fill=c, width=w)
        draw.line([(x + 42, y + 12), (x + 42, y + 34)], fill=c, width=w)
    elif kind == "sun":
        draw.ellipse([x + 15, y + 15, x + 31, y + 31], outline=c, width=w)
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0), (-.7, -.7), (.7, .7), (.7, -.7), (-.7, .7)]:
            draw.line([(x + 23 + dx * 13, y + 23 + dy * 13), (x + 23 + dx * 19, y + 23 + dy * 19)], fill=c, width=w)
    elif kind == "peaks":
        draw.line([(x + 2, y + 34), (x + 12, y + 12), (x + 19, y + 24), (x + 24, y + 16),
                   (x + 32, y + 30), (x + 44, y + 34)], fill=c, width=w)
        draw.arc([x + 2, y + 36, x + 44, y + 48], 0, 180, fill=c, width=w)
    elif kind == "chart":
        draw.line([(x + 6, y + 4), (x + 6, y + 42), (x + 42, y + 42)], fill=c, width=w)
        draw.line([(x + 10, y + 30), (x + 18, y + 20), (x + 26, y + 26), (x + 38, y + 10)], fill=c, width=w)


def main():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # masthead
    center(d, 26, "T H E   D A Y \u2019 S   N E W S   \u00b7   I N   O N E   P A G E", sans(15, True), GREY)
    center(d, 48, "The World in One Day", serif(60, True), INK)
    center(d, 122, "Saturday, 5 December 2026", serif(40, True), RED)
    d.line([(36, 180), (988, 180)], fill=INK, width=4)
    d.line([(36, 187), (988, 187)], fill=INK, width=1)
    # grid
    gx, gy, gap, ph = 36, 203, 16, 192
    pw = (W - 2 * gx - gap) // 2
    for i, (kind, label, head, summ) in enumerate(PANELS):
        px = gx + (i % 2) * (pw + gap)
        py = gy + (i // 2) * (ph + gap)
        d.rectangle([px, py, px + pw, py + ph], fill=PANEL_BG, outline=PANEL_BORDER, width=1)
        d.rectangle([px, py, px + pw, py + 4], fill=RED)
        ix, iy = px + 16, py + 14
        icon(d, kind, ix, iy)
        tx = ix + 58
        d.text((tx, py + 13), label.upper(), font=sans(13, True), fill=RED)
        tw = px + pw - 16 - tx
        y = py + 36
        for line in wrap(d, head, serif(27, True), tw):
            d.text((tx, y), line, font=serif(27, True), fill=INK)
            y += 31
        y += 5
        for line in wrap(d, summ, sans(20), px + pw - 16 - (px + 16)):
            d.text((px + 16, y), line, font=sans(20), fill=BODY)
            y += 27
    fy = gy + 3 * ph + 2 * gap + 16
    d.line([(36, fy), (988, fy)], fill=INK, width=4)
    d.text((36, fy + 10), "ALSO ON 5 DECEMBER:", font=sans(15, True), fill=RED)
    y = fy + 36
    for item in FOOTER:
        d.rectangle([36, y + 7, 44, y + 15], fill=RED)
        d.text((52, y), item, font=sans(19), fill=INK)
        y += 28
    center(d, y + 8, "AS REPORTED ON 5 DECEMBER 2026  \u00b7  XINHUA  \u00b7  AP  \u00b7  REUTERS  \u00b7  JAGRANJOSH",
           sans(12), FAINT)
    out = "entry.png"
    im.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print(f"wrote {out}: {len(data)} bytes, {im.size[0]}x{im.size[1]}, sha256 {hashlib.sha256(data).hexdigest()[:16]}...")


if __name__ == "__main__":
    main()
