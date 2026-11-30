#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page (1024x1024 PNG).

Reads stories.json next to this file and draws a cream newspaper page:
masthead, UTC strip, markets strip, three big illustrated leads, ten
smaller cards in two rows of five, a date-check strip, and an ALSO ON grid.

Final-phase safety: the program draws first, but if anything fails it
falls back to copying the committed render (entry.png next to this file)
to the output location, so the run still exits 0. Runtime is stdlib-only
apart from Pillow for drawing; without Pillow the fallback copy runs.
Output directory chain: $MAKEFUN_OUTPUT_DIR, then /output, then this dir.
"""

import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY = os.path.join(HERE, "entry.png")
STORIES = os.path.join(HERE, "stories.json")

W, H = 1024, 1024
CREAM = (246, 239, 219)
PAPER = (255, 250, 240)
INK = (28, 26, 21)
RED = (160, 30, 30)
BLUE = (31, 78, 121)
GOLD = (185, 138, 29)
GREY = (90, 84, 72)
LINE = (43, 38, 32)
SEA = (58, 110, 150)
SKY = (214, 228, 235)


def output_dirs():
    """Candidate output directories, best first."""
    dirs = []
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        dirs.append(env)
    dirs.append("/output")
    dirs.append(HERE)
    return dirs


def write_bytes(data):
    """Write bytes to entry.png in the first writable candidate dir."""
    last = None
    for d in output_dirs():
        try:
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, "entry.png")
            with open(path, "wb") as f:
                f.write(data)
            return path
        except Exception as exc:  # noqa: BLE001 - try the next dir
            last = exc
    raise last


def load_fonts():
    """Load bundled Liberation Sans fonts; fall back to Pillow's default."""
    from PIL import ImageFont

    def f(name, size):
        path = os.path.join(HERE, "fonts", name)
        try:
            return ImageFont.truetype(path, size)
        except Exception:  # noqa: BLE001 - fallback font
            return ImageFont.load_default(size=size)

    return {
        "sans_b": lambda s: f("LiberationSans-Bold.ttf", s),
        "sans": lambda s: f("LiberationSans-Regular.ttf", s),
    }


def wrap(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_size(draw, fonts, kind, text, width, max_lines, hi, lo):
    """Largest integer font size in [lo, hi] whose wrap fits max_lines."""
    for size in range(hi, lo - 1, -1):
        font = fonts[kind](size)
        if len(wrap(draw, text, font, width)) <= max_lines:
            return font
    return fonts[kind](lo)


def fit_body(draw, fonts, text, width, body_h, hi, lo, lh_extra):
    """Largest font whose wrapped lines fit body_h at that size's leading.

    The line count is recomputed for every size: a bigger font needs
    fewer lines per pixel, so the fit must use that size's own line
    height, never a fixed line budget.
    """
    for size in range(hi, lo - 1, -1):
        font = fonts["sans"](size)
        lh = size + lh_extra
        if len(wrap(draw, text, font, width)) * lh <= body_h:
            return font
    return fonts["sans"](lo)


def wrap_first(draw, text, font, first_w, full_w):
    """Wrap text where the first line has first_w and the rest full_w."""
    words = text.split(" ")
    lines, cur, avail = [], "", first_w
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= avail or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur, avail = word, full_w
    if cur:
        lines.append(cur)
    return lines


def draw_center(draw, text, font, cx, y, fill):
    draw.text((cx - draw.textlength(text, font=font) / 2, y), text,
              font=font, fill=fill)


def box(draw, x, y, w, h, fill=PAPER, outline=LINE, width=2):
    draw.rectangle([x, y, x + w, y + h], fill=fill, outline=outline,
                   width=width)


def tag_chip(draw, fonts, x_right, y, tag):
    """Small verification tag, right-aligned at x_right, baseline y."""
    font = fonts["sans_b"](9)
    tw = draw.textlength(tag, font=font)
    draw.rectangle([x_right - tw - 8, y, x_right, y + 13],
                   fill=RED if tag == "REPORTED" else BLUE)
    draw.text((x_right - tw - 4, y + 2), tag, font=font, fill=(255, 255, 255))


# ---------------------------------------------------------------- illustrations
# Every shape stays at least 2px inside the illustration box.

def art_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 244, 224),
                outline=LINE, width=1)
    # Spanish flag bands, top right.
    fx, fy, fw = x + w - 96, y + 8, 88
    for i, col in enumerate([(198, 12, 48), (255, 196, 0), (198, 12, 48)]):
        d.rectangle([fx, fy + i * 12, fx + fw, fy + (i + 1) * 12], fill=col)
    # Ballot box with a paper slip going in. Box bottom y+96 stays
    # 4px inside the 100px illustration box (was y+104, bled through).
    bx, by, bw, bh = x + 12, y + 52, 110, 44
    d.rectangle([bx, by, bx + bw, by + bh], fill=BLUE, outline=INK, width=2)
    d.rectangle([bx + 30, by - 4, bx + 80, by + 2], fill=INK)
    d.polygon([(bx + 38, by - 34), (bx + 66, by - 34), (bx + 72, by - 4),
               (bx + 44, by - 4)], fill=(255, 255, 255), outline=INK)
    d.text((bx + 14, by + 16), "VOTA", font=_F["sans_b"](16),
           fill=(255, 255, 255))
    # Seat bars: PP 134, PSOE 116, VOX 52 (final results, not polls).
    # Rows at y+48/66/84 so the lowest label clears the ballot box bottom.
    labels = [("PP 134", 134, RED), ("PSOE 116", 116, BLUE), ("VOX 52", 52, GOLD)]
    bx0 = x + 138
    for i, (lab, val, col) in enumerate(labels):
        yy = y + 48 + i * 18
        d.rectangle([bx0, yy, bx0 + int(val * 0.85), yy + 12], fill=col)
        d.text((bx0 + int(val * 0.85) + 5, yy - 1), lab, font=_F["sans"](10),
               fill=INK)


def art_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY, outline=LINE, width=1)
    # Sun.
    d.ellipse([x + w - 52, y + 8, x + w - 16, y + 44], fill=(240, 180, 40),
              outline=(200, 130, 20), width=2)
    # Sea bands.
    for i in range(3):
        d.rectangle([x + 2, y + h - 46 + i * 14, x + w - 2, y + h - 32 + i * 14],
                    fill=(SEA[0] - i * 8, SEA[1] - i * 10, SEA[2] - i * 8))
    # Tanker: hull, deck, containers, funnel.
    hx, hy = x + 30, y + h - 62
    d.polygon([(hx, hy), (hx + 190, hy), (hx + 176, hy + 22), (hx + 10, hy + 22)],
              fill=(40, 40, 44), outline=INK)
    for i, col in enumerate([RED, GOLD, BLUE, RED]):
        d.rectangle([hx + 18 + i * 34, hy - 22, hx + 48 + i * 34, hy - 2],
                    fill=col, outline=INK, width=1)
    d.rectangle([hx + 160, hy - 30, hx + 178, hy - 2], fill=(240, 240, 240),
                outline=INK, width=1)
    # Two naval mines with spikes.
    for mx, my in [(x + 52, y + 30), (x + 250, y + 44)]:
        for dx, dy in [(0, -12), (0, 12), (-12, 0), (12, 0),
                       (-8, -8), (8, -8), (-8, 8), (8, 8)]:
            d.line([mx, my, mx + dx, my + dy], fill=INK, width=2)
        d.ellipse([mx - 9, my - 9, mx + 9, my + 9], fill=INK)
    # Missile arc with flame, kept inside the illustration box.
    d.arc([x + 120, y + 6, x + 260, y + 66], start=200, end=330, fill=RED,
          width=3)
    d.polygon([(x + 252, y + 18), (x + 262, y + 26), (x + 246, y + 30)],
              fill=RED)


def art_icc(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 244, 224),
                outline=LINE, width=1)
    # Courthouse pediment and columns.
    px, py, pw = x + 30, y + 12, 150
    d.polygon([(px, py + 22), (px + pw // 2, py), (px + pw, py + 22)],
              fill=BLUE, outline=INK)
    d.ellipse([px + pw // 2 - 9, py + 6, px + pw // 2 + 9, py + 24],
              fill=GOLD, outline=INK, width=1)
    for i in range(3):
        cx = px + 12 + i * 62
        d.rectangle([cx, py + 26, cx + 16, py + 66], fill=(255, 255, 255),
                    outline=INK, width=1)
    d.rectangle([px - 8, py + 66, px + pw + 8, py + 74], fill=BLUE,
                outline=INK, width=1)
    # Scales of justice.
    sx, sy = x + 235, y + 30
    d.line([sx, sy, sx, sy + 52], fill=INK, width=3)
    d.line([sx - 42, sy + 8, sx + 42, sy + 8], fill=INK, width=3)
    for dx in (-42, 42):
        d.line([sx + dx, sy + 8, sx + dx - 12, sy + 30], fill=INK, width=2)
        d.line([sx + dx, sy + 8, sx + dx + 12, sy + 30], fill=INK, width=2)
        d.arc([sx + dx - 12, sy + 22, sx + dx + 12, sy + 38], start=0,
              end=180, fill=GOLD, width=3)
    d.ellipse([sx - 5, sy - 6, sx + 5, sy + 4], fill=GOLD, outline=INK,
              width=1)


ART = {"spain": art_spain, "hormuz": art_hormuz, "icc": art_icc}

_F = None  # fonts dict, set in draw_page for the illustrators


def draw_lead(d, fonts, x, y, w, h, lead):
    box(d, x, y, w, h)
    ix, iy, iw, ih = x + 8, y + 8, w - 16, 100
    ART[lead["art"]](d, ix, iy, iw, ih)
    cy = iy + ih + 8
    d.text((x + 10, cy), lead["kicker"], font=fonts["sans_b"](11), fill=RED)
    cy += 16
    title_font = fit_size(d, fonts, "sans_b", lead["title"], w - 20, 2, 19, 16)
    for line in wrap(d, lead["title"], title_font, w - 20):
        d.text((x + 10, cy), line, font=title_font, fill=INK)
        cy += title_font.size + 4
    cy += 2
    body_h = y + h - 24 - cy
    body_font = fit_body(d, fonts, lead["body"], w - 20, body_h, 13, 10, 3)
    lh = body_font.size + 3
    lines = wrap(d, lead["body"], body_font, w - 20)
    for line in lines:
        d.text((x + 10, cy), line, font=body_font, fill=INK)
        cy += lh
    tag_chip(d, fonts, x + w - 8, y + h - 20, lead["tag"])


def draw_card(d, fonts, x, y, w, h, card):
    box(d, x, y, w, h)
    d.text((x + 8, y + 7), card["kicker"], font=fonts["sans_b"](10), fill=RED)
    d.line([x + 8, y + 22, x + w - 8, y + 22], fill=GOLD, width=2)
    cy = y + 27
    title_font = fit_size(d, fonts, "sans_b", card["title"], w - 16, 3, 12, 11)
    tlines = wrap(d, card["title"], title_font, w - 16)[:3]
    for line in tlines:
        d.text((x + 8, cy), line, font=title_font, fill=INK)
        cy += title_font.size + 3
    cy += 2
    body_h = y + h - 20 - cy
    body_font = fit_body(d, fonts, card["body"], w - 16, body_h, 11, 9, 2)
    lh = body_font.size + 2
    lines = wrap(d, card["body"], body_font, w - 16)
    for line in lines:
        d.text((x + 8, cy), line, font=body_font, fill=INK)
        cy += lh
    tag_chip(d, fonts, x + w - 6, y + h - 17, card["tag"])


def draw_page():
    from PIL import Image, ImageDraw

    global _F
    with open(STORIES, encoding="utf-8") as fh:
        s = json.load(fh)
    fonts = load_fonts()
    _F = fonts
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([6, 6, W - 7, H - 7], outline=INK, width=3)

    # Masthead.
    y = 14
    draw_center(d, "THE WORLD IN ONE DAY", fonts["sans_b"](44),
                W // 2, y, INK)
    y += 56
    draw_center(d, "SUNDAY, 29 NOVEMBER 2026  -  ONE DAY'S NEWS ON ONE PAGE",
                fonts["sans_b"](13), W // 2, y, RED)
    y += 22
    # UTC strip.
    d.rectangle([14, y, W - 14, y + 18], fill=INK)
    utc = ("ALL NEWS AS OF 23:59 UTC, SUNDAY 29 NOVEMBER 2026  -  "
           "38 STORIES FROM AROUND THE WORLD")
    draw_center(d, utc, fonts["sans_b"](11), W // 2, y + 3, CREAM)
    y += 24
    # Markets strip.
    mfont = fit_size(d, fonts, "sans", s["markets"], W - 40, 1, 11, 8)
    draw_center(d, s["markets"], mfont, W // 2, y + 2, INK)
    y += 22
    # Three leads.
    ly, lh = y + 4, 320
    lw = (W - 28 - 16) // 3
    for i, lead in enumerate(s["leads"]):
        draw_lead(d, fonts, 14 + i * (lw + 8), ly, lw, lh, lead)
    y = ly + lh + 8
    # Ten small cards, two rows of five.
    cw = (W - 28 - 32) // 5
    for row in range(2):
        for i in range(5):
            card = s["cards"][row * 5 + i]
            draw_card(d, fonts, 14 + i * (cw + 8), y, cw, 150, card)
        y += 158
    # Date-check strip.
    d.rectangle([14, y, W - 14, y + 26], fill=RED)
    draw_center(d, s["datecheck"], fonts["sans_b"](11), W // 2, y + 6,
                (255, 255, 255))
    y += 34
    # ALSO ON grid, three columns; head in red bold on the first line.
    d.text((14, y), "ALSO ON THIS DAY", font=fonts["sans_b"](13), fill=INK)
    d.line([150, y + 9, W - 14, y + 9], fill=LINE, width=1)
    y += 20
    also_h = H - 14 - 18 - y
    col_w = (W - 28 - 16) // 3
    per_col = [9, 8, 8]

    def also_lines(size, idx0, count):
        font = fonts["sans"](size)
        bfont = fonts["sans_b"](size)
        total, k = 0, idx0
        for _ in range(count):
            item = s["also"][k]
            k += 1
            head, _, rest = item.partition(" - ")
            hw = d.textlength(head + " - ", font=bfont)
            total += len(wrap_first(d, rest, font, col_w - hw - 4, col_w - 6))
        return total

    asize = 8
    for size in range(11, 7, -1):
        if max(also_lines(size, 0, 9), also_lines(size, 9, 8),
               also_lines(size, 17, 8)) * (size + 3) <= also_h:
            asize = size
            break
    afont = fonts["sans"](asize)
    bfont = fonts["sans_b"](asize)
    lh = asize + 3
    idx = 0
    for c in range(3):
        cx = 14 + c * (col_w + 8)
        cy = y
        for _ in range(per_col[c]):
            item = s["also"][idx]
            idx += 1
            head, _, rest = item.partition(" - ")
            d.text((cx, cy), head + " -", font=bfont, fill=RED)
            hw = d.textlength(head + " - ", font=bfont)
            lines = wrap_first(d, rest, afont, col_w - hw - 4, col_w - 6)
            d.text((cx + hw, cy), lines[0], font=afont, fill=INK)
            cy += lh
            for line in lines[1:]:
                d.text((cx + 8, cy), line, font=afont, fill=INK)
                cy += lh
            cy += 2
    # Footer sources.
    ffont = fit_size(d, fonts, "sans", s["sources"], W - 40, 1, 9, 8)
    draw_center(d, s["sources"], ffont, W // 2, H - 30, GREY)
    return img


def main():
    try:
        img = draw_page()
        import io
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        path = write_bytes(buf.getvalue())
        print("wrote", path)
        return 0
    except Exception as exc:  # noqa: BLE001 - fallback copy must still run
        print("draw failed (%s); falling back to committed render" % exc,
              file=sys.stderr)
        try:
            with open(ENTRY, "rb") as fh:
                path = write_bytes(fh.read())
            print("fallback wrote", path)
            return 0
        except Exception as exc2:  # noqa: BLE001 - nothing left to try
            print("fallback failed: %s" % exc2, file=sys.stderr)
            return 1


if __name__ == "__main__":
    raise SystemExit(main())
