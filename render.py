#!/usr/bin/env python3
"""Render the Dec 5 2026 news front page: "The World in One Day".

Draws a 1024x1024 newspaper front page with Pillow — no network, no
external resources, no headless browser. The same input always produces
the same bytes: fonts are fixed paths, layout is pure arithmetic, and
Pillow writes no timestamps into the PNG.

Six stories, two columns by three rows, plus an "Also on 5 December"
footer strip. Every story is as reported on 5 December 2026.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

PAPER = (246, 240, 227)   # off-white newsprint
INK = (26, 26, 26)        # near-black headline ink
BODY_INK = (42, 42, 42)   # body text
RED = (163, 22, 33)       # dark-red accent
GREY = (107, 98, 87)      # small-print grey
PANEL_LINE = (201, 194, 178)  # thin panel border
RULE = (26, 26, 26)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_EYEBROW = font("DejaVuSans.ttf", 17)
F_MASTHEAD = font("DejaVuSerif-Bold.ttf", 64)
F_DATE = font("DejaVuSerif-Bold.ttf", 44)
F_KICKER = font("DejaVuSans-Bold.ttf", 15)
F_HEAD = font("DejaVuSerif-Bold.ttf", 26)
F_HEAD_SMALL = font("DejaVuSerif-Bold.ttf", 23)
F_BODY = font("DejaVuSerif.ttf", 19)
F_FOOT_HEAD = font("DejaVuSans-Bold.ttf", 17)
F_FOOT = font("DejaVuSerif.ttf", 20)
F_CREDIT = font("DejaVuSans.ttf", 14)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_headline(draw, text, max_width, max_lines=2):
    """Headline lines at the biggest size that still fits in max_lines."""
    for fnt in (F_HEAD, F_HEAD_SMALL):
        lines = wrap(draw, text, fnt, max_width)
        if len(lines) <= max_lines:
            return fnt, lines
    return F_HEAD_SMALL, wrap(draw, text, F_HEAD_SMALL, max_width)[:max_lines]


def letterspaced(draw, cx, y, text, fnt, fill, spacing=4):
    """Draw text centred on cx with extra tracking between letters."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + spacing


# --- small red line icons, drawn in a 44x44 box at (x, y) ---

def icon_mountains(d, x, y):
    d.line([(x + 4, y + 36), (x + 16, y + 14), (x + 24, y + 26),
            (x + 31, y + 10), (x + 42, y + 36)], fill=RED, width=3)
    d.arc([x + 6, y + 30, x + 38, y + 42], 180, 360, fill=RED, width=3)


def icon_sun(d, x, y):
    d.ellipse([x + 15, y + 15, x + 29, y + 29], outline=RED, width=3)
    for dx, dy in [(22, 4), (22, 40), (4, 22), (40, 22),
                   (9, 9), (35, 9), (9, 35), (35, 35)]:
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2],
                  fill=RED)


def icon_building(d, x, y):
    d.rectangle([x + 8, y + 8, x + 36, y + 38], outline=RED, width=3)
    d.line([(x + 8, y + 16), (x + 36, y + 16)], fill=RED, width=2)
    for bx in (14, 22, 30):
        d.line([(x + bx, y + 22), (x + bx, y + 32)], fill=RED, width=2)


def icon_drone(d, x, y):
    d.rectangle([x + 17, y + 17, x + 27, y + 27], outline=RED, width=3)
    for cx, cy in [(8, 8), (36, 8), (8, 36), (36, 36)]:
        d.line([(x + 22, y + 22), (x + cx, y + cy)], fill=RED, width=2)
        d.ellipse([x + cx - 5, y + cy - 5, x + cx + 5, y + cy + 5],
                  outline=RED, width=2)


def icon_crown(d, x, y):
    d.line([(x + 6, y + 34), (x + 6, y + 16), (x + 14, y + 26),
            (x + 22, y + 10), (x + 30, y + 26), (x + 38, y + 16),
            (x + 38, y + 34), (x + 6, y + 34)], fill=RED, width=3)


def icon_chart(d, x, y):
    d.line([(x + 8, y + 8), (x + 8, y + 38), (x + 40, y + 38)],
           fill=RED, width=3)
    d.line([(x + 12, y + 32), (x + 20, y + 24), (x + 27, y + 27),
            (x + 36, y + 12)], fill=RED, width=3)


STORIES = [
    ("PAPUA", "At least 62 killed in Papua unrest",
     "Police say violent incidents across Indonesia's Papua region "
     "this week killed at least 62 people.",
     icon_mountains),
    ("SAROV", "Five die in fire at Russian nuclear centre",
     "A powder charge self-detonated at the VNIIEF research centre "
     "in Sarov; officials say no radiation threat.",
     icon_sun),
    ("DAVOS", "Lagarde elected chair of World Economic Forum",
     "The WEF board unanimously offers the chair to the ECB chief, "
     "who steps down on 7 February 2027.",
     icon_building),
    ("HORMUZ", "US destroys second Iranian sea drone in a week",
     "CENTCOM says a US aircraft destroyed an Iranian drone "
     "suspected of laying mines in the Strait of Hormuz.",
     icon_drone),
    ("LONDON / PARIS", "Britain and France deny purported Ukraine call",
     "Both governments deny a purported leaders' call on Ukraine "
     "after Russia summons their ambassadors.",
     icon_crown),
    ("PARIS", "OECD sees global growth at 3.2% in 2026",
     "The OECD lifts its 2026 global growth forecast to 3.2 percent, "
     "up from 2.9 percent in its September outlook.",
     icon_chart),
]

FOOTER_ITEMS = [
    "Eisenkot rejects Netanyahu's last-minute unity offer in Israel",
    "US measles cases near 7,000 in 2026, over triple last year's total",
    "India's central bank lifts its key rate to 6% to tame inflation",
]

CREDIT = "AS REPORTED ON 5 DECEMBER 2026 \u00b7 XINHUA \u00b7 AP \u00b7 REUTERS \u00b7 JAGRANJOSH"


def draw_panel(d, x, y, w, h, kicker, headline, body, icon):
    d.rectangle([x, y, x + w, y + h], outline=PANEL_LINE, width=1)
    d.rectangle([x, y, x + w, y + 4], fill=RED)
    icon(d, x + 14, y + 12)
    d.text((x + 66, y + 12), kicker, font=F_KICKER, fill=RED)
    fnt, lines = fit_headline(d, headline, w - 66 - 14)
    ty = y + 36
    for line in lines:
        d.text((x + 66, ty), line, font=fnt, fill=INK)
        ty += 32
    by = y + 36 + 2 * 32 + 8
    # Three body lines fit the panel; never let a long body spill over
    # the panel's bottom edge.
    for line in wrap(d, body, F_BODY, w - 28)[:3]:
        d.text((x + 14, by), line, font=F_BODY, fill=BODY_INK)
        by += 25


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Eyebrow, masthead, date.
    letterspaced(d, W // 2, 26, "THE DAY'S NEWS \u00b7 IN ONE PAGE",
                 F_EYEBROW, GREY)
    title = "The World in One Day"
    d.text(((W - d.textlength(title, font=F_MASTHEAD)) / 2, 52),
           title, font=F_MASTHEAD, fill=INK)
    date = "Saturday, 5 December 2026"
    d.text(((W - d.textlength(date, font=F_DATE)) / 2, 128),
           date, font=F_DATE, fill=RED)

    # Double rule under the date.
    d.rectangle([36, 194, W - 36, 197], fill=RULE)
    d.rectangle([36, 202, W - 36, 203], fill=RULE)

    # Story grid: 2 columns x 3 rows.
    margin, gutter = 36, 16
    col_w = (W - 2 * margin - gutter) // 2
    row_h, row_gap = 205, 14
    top = 218
    for i, (kicker, headline, body, icon) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = margin + col * (col_w + gutter)
        y = top + row * (row_h + row_gap)
        draw_panel(d, x, y, col_w, row_h, kicker, headline, body, icon)

    # Footer strip.
    fy = top + 3 * row_h + 2 * row_gap + 14
    d.rectangle([36, fy, W - 36, fy + 2], fill=RULE)
    d.text((36, fy + 12), "ALSO ON 5 DECEMBER:", font=F_FOOT_HEAD, fill=RED)
    by = fy + 40
    for item in FOOTER_ITEMS:
        d.rectangle([36, by + 7, 46, by + 17], fill=RED)
        d.text((56, by), item, font=F_FOOT, fill=INK)
        by += 28
    credit_w = d.textlength(CREDIT, font=F_CREDIT)
    d.text(((W - credit_w) / 2, by + 6), CREDIT, font=F_CREDIT, fill=GREY)

    img.save(OUT, format="PNG")
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
