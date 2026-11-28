#!/usr/bin/env python3
"""Render the Melody in Frame entry image (entry.png, 1024x1024).

The picture is a carefully framed presentation of a SYMPHONY "Your Melody"
section: the entrant's eight notes on a treble staff, each note named in
plain text under the staff so the melody is legible at a glance, and the
Melody No (Prelude Pass number) set large beneath it. Everything is drawn
deterministically with PIL -- no randomness, no network.

The melody and the Pass number live in the two constants below; swap them
for the notes/number shown on your own Your Melody section and re-run:

    python3 render.py            # writes ./entry.png
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# --- The melody being presented -------------------------------------------
# Eight notes, written as (name, diatonic step above the staff's bottom line).
# Treble staff, bottom line = E4 (step 0), top line = F5 (step 8).
MELODY = [
    ("C5", 5),
    ("E5", 7),
    ("G5", 9),
    ("A5", 10),
    ("G5", 9),
    ("E5", 7),
    ("D5", 6),
    ("C5", 5),
]
MELODY_NO = "77"  # Prelude Pass number shown on the card

# --- Canvas / palette ------------------------------------------------------
W = H = 1024
INK = (28, 26, 34)          # near-black plum ink
GOLD = (176, 141, 42)       # antique gold
GOLD_DARK = (138, 109, 30)
IVORY = (248, 243, 230)     # sheet-music card
BG_TOP = (13, 16, 28)       # deep ink navy
BG_BOT = (30, 36, 58)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def centered(draw, cx, y, text, fnt, fill, tracking=0):
    """Draw text centered on cx; tracking adds letter-spacing in px."""
    if tracking:
        widths = [draw.textlength(ch, font=fnt) for ch in text]
        total = sum(widths) + tracking * (len(text) - 1)
        x = cx - total / 2
        for ch, w in zip(text, widths):
            draw.text((x, y), ch, font=fnt, fill=fill)
            x += w + tracking
    else:
        w = draw.textlength(text, font=fnt)
        draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def note_head(size=(30, 22), angle=-18):
    """A filled, slightly tilted note head on its own transparent layer."""
    layer = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([32 - size[0] / 2, 32 - size[1] / 2, 32 + size[0] / 2, 32 + size[1] / 2],
              fill=INK + (255,))
    return layer.rotate(angle, resample=Image.BICUBIC, expand=False)


def main():
    img = Image.new("RGB", (W, H), BG_TOP)
    px = img.load()
    for y in range(H):
        c = lerp(BG_TOP, BG_BOT, y / (H - 1))
        for x in range(W):
            px[x, y] = c

    # Soft glow behind the card
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W // 2 - 460, H // 2 - 430, W // 2 + 460, H // 2 + 430], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    warm = Image.new("RGB", (W, H), (66, 58, 40))
    img = Image.composite(warm, img, glow)

    draw = ImageDraw.Draw(img, "RGBA")

    # --- Card --------------------------------------------------------------
    card = [86, 96, W - 86, H - 96]
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([card[0] + 10, card[1] + 16, card[2] + 10, card[3] + 16],
                         radius=26, fill=(0, 0, 0, 130))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB"), (0, 0))
    draw = ImageDraw.Draw(img, "RGBA")
    draw.rounded_rectangle(card, radius=26, fill=IVORY)
    draw.rounded_rectangle(card, radius=26, outline=GOLD, width=3)
    inset = [card[0] + 16, card[1] + 16, card[2] - 16, card[3] - 16]
    draw.rounded_rectangle(inset, radius=18, outline=GOLD, width=1)

    cx = W // 2

    # --- Header ------------------------------------------------------------
    centered(draw, cx, 168, "SYMPHONY", font(SANS_B, 34), GOLD_DARK, tracking=10)
    centered(draw, cx, 214, "Rhapsody No. 1  ·  Prelude", font(SERIF, 25), (96, 88, 70))

    # Divider with a centre diamond
    dy = 268
    draw.line([cx - 210, dy, cx - 22, dy], fill=GOLD, width=2)
    draw.line([cx + 22, dy, cx + 210, dy], fill=GOLD, width=2)
    draw.polygon([(cx, dy - 8), (cx + 9, dy), (cx, dy + 8), (cx - 9, dy)], fill=GOLD)

    # --- Title -------------------------------------------------------------
    centered(draw, cx, 292, "Your Melody", font(SERIF_B, 66), INK)

    # --- Staff + eight notes ----------------------------------------------
    staff_left, staff_right = 196, W - 196
    line_gap = 17                      # px between staff lines
    bottom_y = 520                     # y of the bottom staff line (E4)
    top_y = bottom_y - 4 * line_gap    # y of the top staff line (F5)
    half = line_gap / 2                # one diatonic step

    for i in range(5):
        y = bottom_y - i * line_gap
        draw.line([staff_left, y, staff_right, y], fill=(70, 66, 60), width=2)

    n = len(MELODY)
    xs = [staff_left + 58 + i * (staff_right - staff_left - 116) / (n - 1) for i in range(n)]
    head = note_head()
    stem_len = 62

    # Bar line between the two measures of four, and a final double bar
    mid_x = (xs[3] + xs[4]) / 2
    draw.line([mid_x, top_y, mid_x, bottom_y], fill=(70, 66, 60), width=2)
    draw.line([staff_right - 10, top_y, staff_right - 10, bottom_y], fill=(70, 66, 60), width=2)
    draw.line([staff_right - 3, top_y, staff_right - 3, bottom_y], fill=(70, 66, 60), width=5)

    for (name, step), x in zip(MELODY, xs):
        y = bottom_y - step * half
        # Ledger lines for notes above the staff (step >= 10 sits on one)
        s = 10
        while s <= step:
            ly = bottom_y - s * half
            draw.line([x - 24, ly, x + 24, ly], fill=(70, 66, 60), width=2)
            s += 2
        # Stem: down for notes above the middle line (step > 4), else up
        if step > 4:
            draw.line([x - 13, y, x - 13, y + stem_len], fill=INK, width=3)
        else:
            draw.line([x + 13, y, x + 13, y - stem_len], fill=INK, width=3)
        img.paste(head, (int(x - 32), int(y - 32)), head)
        draw = ImageDraw.Draw(img, "RGBA")

    # Note names, spelled out under the staff for instant legibility
    label_y = bottom_y + 34
    for (name, _), x in zip(MELODY, xs):
        centered(draw, x, label_y, name, font(SANS_B, 27), INK)
    centered(draw, cx, label_y + 46, "eight notes  ·  C major", font(SERIF, 22), (110, 100, 80))

    # --- Melody No ---------------------------------------------------------
    centered(draw, cx, 676, "MELODY No", font(SANS_B, 26), GOLD_DARK, tracking=8)
    centered(draw, cx, 706, MELODY_NO, font(SERIF_B, 96), INK)
    centered(draw, cx, 820, "Prelude Pass number", font(SERIF, 24), (96, 88, 70))

    # --- Footer ------------------------------------------------------------
    fy = 856
    draw.line([cx - 150, fy, cx + 150, fy], fill=GOLD, width=1)
    centered(draw, cx, fy + 16, "Season 1  ·  Rhapsody No. 1", font(SANS, 20), (110, 100, 80), tracking=3)

    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes, {img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
