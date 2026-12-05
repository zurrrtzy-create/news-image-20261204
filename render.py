#!/usr/bin/env python3
"""Render the make.fun news-image entry for Friday 4 December 2026.

Revision toward the top leaderboard (rapid-raven, erlansyahm99, mals620):
date-as-title masthead, ticker, 3 heroes led by Kyiv mourning, 12 mid
cards with tiny data graphics, filled-landmass map + dark ALSO panel,
DATE CHECK and legend strip. 40 dated stories, all 4 Dec 2026.

Drawn with PIL + real fonts only (EB Garamond body, Playfair Display
titles). Every scene is flat vector-style geometry drawn with PIL shapes.
No bitmap/pixel fonts, no outlines on text.
"""
import os
import random
import zlib
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
DARKNAVY = (16, 26, 48)
RED = (176, 30, 40)
GOLD = (201, 162, 39)
GREY = (90, 86, 78)
LIGHT_LINE = (200, 192, 172)

REGION_COLORS = {
    "EUROPE": (31, 78, 121),
    "MID EAST": (122, 62, 20),
    "ASIA-PAC": (27, 94, 60),
    "AFRICA": (146, 94, 8),
    "AMERICAS": (94, 38, 94),
    "MARKETS": (60, 60, 60),
    "SPORT": (80, 80, 130),
}


def font(name, size, weight=400):
    path = os.path.join(FONTS, name)
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def PF(size, weight=700):
    return font("PlayfairDisplay.ttf", size, weight)


def EB(size, weight=400):
    return font("EBGaramond.ttf", size, weight)


def fit_text(draw, text, fname, size, max_w, weight=400, min_size=8):
    """Largest font size (down to min_size) at which text fits max_w."""
    s = size
    while s > min_size:
        f = font(fname, s, weight)
        if draw.textlength(text, font=f) <= max_w:
            return f
        s -= 1
    return font(fname, min_size, weight)


def wrap(draw, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def chip(draw, x, y, label, bg, fg=(255, 255, 255), size=11):
    f = EB(size, 700)
    tw = draw.textlength(label, font=f)
    pad = 6
    draw.rounded_rectangle([x, y, x + tw + pad * 2, y + size + 8],
                           radius=3, fill=bg)
    draw.text((x + pad, y + 3), label, font=f, fill=fg)
    return tw + pad * 2


def star_burst(draw, cx, cy, r_out, r_in, n, fill):
    import math
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def hatch(draw, x0, y0, x1, y1, step=6, fill=(0, 0, 0)):
    """Diagonal 45-degree hatching clipped to a rectangle."""
    c = x0 + y0
    while c <= x1 + y1:
        pts = []
        for (px, py) in [(x0, c - x0), (x1, c - x1), (c - y0, y0), (c - y1, y1)]:
            if x0 <= px <= x1 and y0 <= py <= y1:
                pts.append((px, py))
        pts = sorted(set(pts))
        if len(pts) >= 2:
            draw.line([pts[0], pts[-1]], fill=fill, width=1)
        c += step


def ornament(draw, cx, y, color=RED):
    """Small diamond-and-dot divider centred at (cx, y)."""
    draw.line([cx - 46, y, cx - 12, y], fill=color, width=1)
    draw.line([cx + 12, y, cx + 46, y], fill=color, width=1)
    draw.polygon([(cx, y - 5), (cx + 5, y), (cx, y + 5), (cx - 5, y)], fill=color)
    for dx in (-56, 56):
        draw.ellipse([cx + dx - 2, y - 2, cx + dx + 2, y + 2], fill=color)


def apply_grain(img, alpha=0.05):
    """Subtle paper grain over the whole page (print texture)."""
    noise = Image.effect_noise((W, H), 26).convert("RGB")
    return Image.blend(img, noise, alpha)


def rng(seed):
    """Deterministic jitter source for hand-drawn irregularity.

    Every scene gets its own fixed seed, so the render is identical on
    every run (main.py output must stay byte-identical). Nothing here is
    random at render time in the uncontrolled sense — the wobble is
    baked in, like a draughtsman's uneven hand.
    """
    return random.Random(seed)


def draw_deck_dropcap(draw, text, x, y, max_w):
    """Hero deck with a Playfair drop cap; returns y below the deck."""
    f_body = EB(12, 400)
    f_cap = PF(30, 800)
    cap = text[0]
    rest = text[1:]
    cap_w = draw.textlength(cap, font=f_cap)
    words = rest.split()
    lines, cur, line_no = [], "", 0
    for w_ in words:
        trial = (cur + " " + w_).strip()
        lim = max_w - cap_w - 6 if line_no < 2 else max_w
        if draw.textlength(trial, font=f_body) <= lim:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
            line_no += 1
    if cur:
        lines.append(cur)
    draw.text((x, y - 2), cap, font=f_cap, fill=INK)
    ly = y
    for i, ln in enumerate(lines[:3]):
        ox = x + cap_w + 6 if i < 2 else x
        draw.text((ox, ly), ln, font=f_body, fill=(60, 58, 52))
        ly += 13
    return ly


# ---------------------------------------------------------------- scenes
def scene_papua(draw, x, y, w, h):
    """Wamena highlands: jagged mountains, a burning dormitory, smoke."""
    r = rng(41)
    draw.rectangle([x, y, x + w, y + h], fill=(122, 30, 30))
    # sun: slightly off-round, with a softer inner disc
    draw.ellipse([x + w - 54, y + 9, x + w - 7, y + 55], fill=(232, 164, 60))
    draw.ellipse([x + w - 48, y + 14, x + w - 12, y + 50], fill=(238, 178, 80))
    # jagged ridges: uneven peaks and slopes, no two alike
    def ridge(top, peaks, fill):
        pts = [(x - 2, y + h)]
        px = x
        for dx, dy in peaks:
            px += dx
            pts.append((px, top - dy))
        pts.append((x + w + 2, y + h))
        draw.polygon(pts, fill=fill)
    ridge(y + 66, [(46, 22), (58, 48), (44, 26), (62, 58), (52, 34), (58, 44)],
          (96, 44, 44))
    ridge(y + 78, [(58, 30), (48, 56), (66, 38), (54, 62), (60, 44), (34, 30)],
          (74, 34, 34))
    ridge(y + 88, [(52, 18), (64, 40), (48, 22), (58, 36), (56, 26), (42, 20)],
          (110, 52, 52))
    hatch(draw, x + 150, y + 46, x + 250, y + h - 34, step=7, fill=(70, 30, 30))
    draw.rectangle([x, y + h - 34, x + w, y + h], fill=(52, 74, 40))
    bx, by, bw, bh = x + 24, y + h - 58, 120, 44
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(236, 222, 190))
    draw.rectangle([bx, by - 10, bx + bw, by], fill=(60, 40, 36))
    # windows: irregular widths, gaps, some dark, some lit
    wx = bx + 10
    while wx < bx + bw - 14:
        ww = r.choice([10, 12, 14, 16])
        lit = r.random() < 0.7
        draw.rectangle([wx, by + 10, wx + ww, by + 26],
                       fill=(40, 60, 90) if lit else (70, 62, 52))
        wx += ww + r.choice([8, 10, 12, 14])
    # flames: uneven heights and widths
    for fx in (bx + 16, bx + 50, bx + 86):
        fh = r.choice([18, 20, 22, 26])
        fw = r.choice([18, 20, 22])
        draw.polygon([(fx, by - 8), (fx + fw // 2, by - 8 - fh),
                      (fx + fw, by - 8)], fill=(240, 120, 30))
        draw.polygon([(fx + 4, by - 8), (fx + fw // 2, by - 8 - fh + 14),
                      (fx + fw - 4, by - 8)], fill=(250, 200, 60))
    # smoke: uneven puffs drifting up-left, kept inside the scene
    for sx, sy, sr in [(bx + 58, y + 24, 9), (bx + 80, y + 14, 12),
                       (bx + 62, y + 8, 8), (bx + 92, y + 5, 6)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(210, 205, 195))
    # birds: varied wing spans
    for bx_, by_ in [(x + 200, y + 26), (x + 228, y + 18), (x + 258, y + 30)]:
        s = r.choice([5, 6, 7])
        draw.arc([bx_ - s, by_ - 4, bx_ + s, by_ + 4], start=200, end=340,
                 fill=(40, 20, 20), width=2)
    # grass tufts: blades leaning at varied angles and lengths
    for gx in (x + 8, x + 150, x + 300):
        for k in range(3):
            lean = r.uniform(-3, 3)
            ln = r.choice([5, 6, 8])
            draw.line([(gx + k * 4, y + h - 34),
                       (gx + k * 4 + lean, y + h - 34 - ln)],
                      fill=(30, 50, 28), width=1)
    # extra dormitory windows: small, uneven
    for wx in (bx + 12, bx + 40, bx + 68, bx + 96):
        ww = r.choice([8, 10, 12])
        draw.rectangle([wx, by + 30, wx + ww, by + 38], fill=(60, 50, 44))
    # people: varied heights, widths, gaps
    px = x + 190
    while px < x + 296:
        ph = r.choice([20, 22, 24, 26, 28])
        pw = r.choice([7, 8, 9])
        draw.ellipse([px, y + h - 52, px + pw, y + h - 44], fill=(30, 30, 30))
        draw.rectangle([px + 1, y + h - 44, px + pw - 1, y + h - 28 - (24 - ph)],
                       fill=(30, 30, 30))
        px += pw + r.choice([14, 18, 22, 26])


def scene_sarov(draw, x, y, w, h):
    """Sarov nuclear lab at dusk: uneven industrial blocks, blast burst, fence."""
    r = rng(77)
    draw.rectangle([x, y, x + w, y + h], fill=(43, 58, 85))
    # moon: slightly off-round
    draw.ellipse([x + 17, y + 12, x + 59, y + 53], fill=(220, 214, 196))
    draw.ellipse([x + 22, y + 16, x + 54, y + 48], fill=(228, 222, 204))
    # blocks with slightly uneven rooflines and heights
    draw.rectangle([x + 16, y + h - 66, x + 96, y + h - 22], fill=(70, 84, 110))
    draw.rectangle([x + 104, y + h - 88, x + 176, y + h - 22], fill=(88, 102, 128))
    draw.rectangle([x + 184, y + h - 56, x + 250, y + h - 22], fill=(70, 84, 110))
    draw.polygon([(x + 16, y + h - 66), (x + 56, y + h - 70), (x + 96, y + h - 66)],
                 fill=(70, 84, 110))
    # lit windows: irregular grid, some dark, varied widths
    for bx in (x + 28, x + 58, x + 118, x + 144, x + 198, x + 224):
        ww = r.choice([10, 12, 14])
        lit = r.random() < 0.8
        draw.rectangle([bx, y + h - 52, bx + ww, y + h - 36],
                       fill=(250, 210, 90) if lit else (52, 64, 88))
    draw.rectangle([x + 262, y + h - 108, x + 276, y + h - 22], fill=(60, 72, 96))
    draw.rectangle([x + 258, y + h - 114, x + 280, y + h - 108], fill=(90, 100, 122))
    # blast burst: slightly irregular star (uneven spike lengths)
    import math
    bx_, by_ = x + w - 62, y + 52
    pts = []
    for i in range(20):
        rr = (44 if i % 2 == 0 else 18) * r.uniform(0.85, 1.1)
        a = math.pi * i / 10 - math.pi / 2
        pts.append((bx_ + rr * math.cos(a), by_ + rr * math.sin(a)))
    draw.polygon(pts, fill=(250, 190, 40))
    star_burst(draw, bx_, by_, 26, 10, 10, (250, 240, 180))
    # dusk stars: varied sizes, a couple faint
    for sx, sy in [(x + 20, y + 8), (x + 120, y + 6), (x + 210, y + 10),
                   (x + 260, y + 6), (x + 90, y + 18), (x + 190, y + 30)]:
        sr = r.choice([1, 1, 2])
        col = (230, 230, 210) if r.random() < 0.8 else (160, 160, 150)
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=col)
    # extra lit windows on the tall block: uneven rows
    for wy in (y + h - 78, y + h - 62, y + h - 46):
        for bx in (x + 120, x + 145):
            if r.random() < 0.85:
                draw.rectangle([bx, wy, bx + 12, wy + 8], fill=(250, 210, 90))
    # stack puffs: uneven, drifting
    for sx, sy, sr in [(x + 269, y + h - 126, 5), (x + 276, y + h - 138, 6),
                       (x + 264, y + h - 150, 4), (x + 280, y + h - 148, 3)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(200, 195, 185))
    # fence: posts at uneven spacing and heights
    fx = x + 8
    while fx < x + w - 4:
        ph = r.choice([14, 16, 18])
        draw.line([fx, y + h - 22, fx, y + h - 6 - (18 - ph)],
                  fill=(180, 180, 170), width=2)
        fx += r.choice([15, 17, 19, 21])
    draw.line([x + 8, y + h - 14, x + w - 8, y + h - 14], fill=(180, 180, 170), width=2)


def scene_hormuz(draw, x, y, w, h):
    """Strait of Hormuz: teal sea, falling jet, parachute, patrol ship."""
    r = rng(113)
    draw.rectangle([x, y, x + w, y + h], fill=(14, 90, 107))
    # sun: slightly off-round with a softer inner disc
    draw.ellipse([x + w - 58, y + 7, x + w - 10, y + 53], fill=(245, 222, 160))
    draw.ellipse([x + w - 52, y + 12, x + w - 16, y + 48], fill=(250, 230, 175))
    # distant headland: uneven silhouette
    draw.rectangle([x + 14, y + 34, x + 96, y + 52], fill=(24, 60, 74))
    draw.polygon([(x + 14, y + 34), (x + 66, y + 22), (x + 80, y + 34)],
                 fill=(24, 60, 74))
    px, py = x + 150, y + 34
    draw.pieslice([px - 34, py - 26, px + 34, py + 26], start=180, end=360,
                  fill=(232, 90, 60))
    # canopy seams: slightly uneven
    draw.line([px - 30, py + 2, px, py + 30], fill=(240, 240, 230), width=2)
    draw.line([px + 30, py + 2, px, py + 30], fill=(240, 240, 230), width=2)
    draw.line([px - 12, py - 6, px - 4, py + 30], fill=(240, 240, 230), width=1)
    draw.ellipse([px - 5, py + 30, px + 5, py + 40], fill=(30, 30, 30))
    jx, jy = x + 196, y + 92
    draw.polygon([(jx, jy - 32), (jx + 18, jy + 8), (jx + 5, jy + 13),
                  (jx - 10, jy + 3)], fill=(200, 205, 210))
    draw.polygon([(jx - 5, jy - 10), (jx - 38, jy - 3), (jx - 32, jy + 10)],
                 fill=(170, 176, 182))
    draw.polygon([(jx - 3, jy + 3), (jx - 28, jy + 22), (jx - 18, jy + 25)],
                 fill=(170, 176, 182))
    # smoke trail: uneven puffs, drifting apart
    for sx, sy, sr in [(jx - 42, jy - 18, 7), (jx - 62, jy - 32, 9),
                       (jx - 84, jy - 48, 11), (jx - 104, jy - 58, 6)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(215, 212, 200))
    # waves: uneven arcs — varied widths, heights, gaps; some broken
    for wy in (y + h - 26, y + h - 14):
        wx = x - 6
        while wx < x + w:
            aw = r.choice([26, 30, 34, 38, 44])
            ah = r.choice([6, 8, 10])
            if r.random() < 0.85:
                draw.arc([wx, wy - ah, wx + aw, wy + ah + 2], start=180, end=360,
                         fill=(190, 225, 230), width=3)
            wx += aw + r.choice([0, 2, 4, 8])
    draw.polygon([(x + 24, y + h - 30), (x + 110, y + h - 30), (x + 96, y + h - 12),
                  (x + 38, y + h - 12)], fill=(150, 158, 162))
    draw.rectangle([x + 52, y + h - 46, x + 76, y + h - 30], fill=(170, 178, 182))
    # distant coastline, gulls, second boat, sun glitter on the water
    draw.polygon([(x, y + h - 40), (x + 60, y + h - 52), (x + 130, y + h - 40),
                  (x + 130, y + h - 34), (x, y + h - 34)], fill=(10, 60, 72))
    for gx, gy in [(x + 120, y + 16), (x + 210, y + 22), (x + 260, y + 14)]:
        s = r.choice([5, 6, 7])
        draw.arc([gx - s, gy - 4, gx + s, gy + 4], start=200, end=340,
                 fill=(230, 235, 225), width=2)
    draw.polygon([(x + 230, y + h - 22), (x + 272, y + h - 22), (x + 264, y + h - 12),
                  (x + 238, y + h - 12)], fill=(120, 128, 132))
    draw.rectangle([x + 244, y + h - 32, x + 256, y + h - 22], fill=(140, 148, 152))
    # sun glitter: dashes of varied length and spacing
    rx = x + w - 62
    while rx < x + w - 8:
        ln = r.choice([4, 6, 9, 12])
        draw.line([(rx, y + 56), (rx + ln, y + 56)], fill=(250, 230, 170), width=2)
        rx += ln + r.choice([4, 7, 11])


def scene_kyiv(draw, x, y, w, h):
    """Kyiv day of mourning: navy night sky, half-mast blue-yellow flag,
    candle row, dark city silhouette."""
    r = rng(29)
    draw.rectangle([x, y, x + w, y + h], fill=(16, 28, 54))
    # stars: varied sizes, a couple faint
    for sx, sy in [(x + 30, y + 14), (x + 90, y + 26), (x + 250, y + 12),
                   (x + 300, y + 30), (x + 160, y + 10), (x + 210, y + 22),
                   (x + 130, y + 40), (x + 60, y + 44)]:
        sr = r.choice([1, 1, 1.5, 2])
        col = (240, 240, 220) if r.random() < 0.8 else (170, 175, 190)
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=col)
    # city silhouette: uneven rooftops, one dome, one spire
    draw.rectangle([x + 210, y + h - 52, x + 262, y + h - 18], fill=(30, 44, 72))
    draw.rectangle([x + 268, y + h - 66, x + 312, y + h - 18], fill=(26, 40, 66))
    draw.polygon([(x + 210, y + h - 52), (x + 236, y + h - 60),
                  (x + 262, y + h - 52)], fill=(30, 44, 72))
    draw.pieslice([x + 280, y + h - 78, x + 300, y + h - 64], start=180, end=360,
                  fill=(26, 40, 66))
    draw.rectangle([x + 176, y + h - 44, x + 206, y + h - 18], fill=(34, 48, 76))
    draw.polygon([(x + 176, y + h - 44), (x + 191, y + h - 52),
                  (x + 206, y + h - 44)], fill=(34, 48, 76))
    # windows: varied widths, some dark
    for wx, wy in [(x + 222, y + h - 44), (x + 240, y + h - 44),
                   (x + 280, y + h - 44), (x + 296, y + h - 44),
                   (x + 184, y + h - 38), (x + 196, y + h - 38)]:
        ww = r.choice([6, 8, 9])
        lit = r.random() < 0.8
        draw.rectangle([wx, wy, wx + ww, wy + 12],
                       fill=(250, 210, 90) if lit else (22, 34, 56))
    # flag pole, flag at half-mast (blue over yellow), wavy fly edge
    fx = x + 52
    draw.rectangle([fx, y + 14, fx + 4, y + h - 18], fill=(180, 170, 150))
    draw.ellipse([fx - 2, y + 8, fx + 10, y + 20], fill=GOLD)
    fw, fh = 118, 44
    draw.rectangle([fx + 4, y + 34, fx + 4 + fw, y + 34 + fh // 2], fill=(0, 91, 187))
    draw.rectangle([fx + 4, y + 34 + fh // 2, fx + 4 + fw, y + 34 + fh],
                   fill=(255, 213, 0))
    # flag fold seams: uneven, hand-placed
    for sx_ in (fx + 4 + fw // 3, fx + 4 + 2 * fw // 3):
        draw.line([sx_, y + 34, sx_ + r.uniform(-2, 2), y + 34 + fh],
                  fill=(0, 70, 150), width=1)
    # crescent moon + candles of uneven height/spacing + snow specks
    draw.ellipse([x + w - 46, y + 10, x + w - 18, y + 38], fill=(235, 230, 205))
    draw.ellipse([x + w - 40, y + 14, x + w - 24, y + 34], fill=(16, 28, 54))
    cx = x + 180
    while cx < x + w - 14:
        ch_ = r.choice([22, 26, 30, 34])
        cw_ = r.choice([7, 8, 9])
        draw.rectangle([cx, y + h - ch_, cx + cw_, y + h - 12], fill=(236, 222, 190))
        fh_ = r.choice([8, 10, 12])
        draw.polygon([(cx + 1, y + h - ch_), (cx + cw_ // 2, y + h - ch_ - fh_),
                      (cx + cw_ - 1, y + h - ch_)], fill=(250, 190, 60))
        cx += cw_ + r.choice([14, 18, 22, 26])
    for sx, sy in [(x + 40, y + 60), (x + 120, y + 44), (x + 200, y + 70),
                   (x + 280, y + 50), (x + 90, y + 66), (x + 240, y + 62)]:
        sr = r.choice([1, 1.5])
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(220, 225, 235))


# ---------------------------------------------------------------- mini charts
def mini_chart(draw, x, y, w, h, kind):
    """Tiny data graphic inside a mid-card scene strip."""
    # one jitter source per card (stable seed from kind + position, so the
    # render is identical every run): hand-drawn unevenness, not template
    r = rng(zlib.crc32(f"{kind}|{x}|{y}".encode()))
    if kind == "line":  # KOSPI falling line + Nasdaq second series
        for gy in (y + 6, y + h // 2, y + h - 6):
            draw.line([(x + 6, gy), (x + w - 6, gy)], fill=(90, 110, 150), width=1)
        for gx in range(6):
            tx = x + 8 + gx * (w - 16) / 5
            draw.line([(tx, y + h - 4), (tx, y + h - 1)], fill=(200, 200, 200), width=1)
        pts = [(x + 8 + i * (w - 16) / 5,
                y + 6 + (v + r.uniform(-0.03, 0.03)) * (h - 12))
               for i, v in enumerate([0.10, 0.25, 0.20, 0.55, 0.75, 0.95])]
        draw.line(pts, fill=(250, 120, 90), width=3)
        for px, py in pts:
            s = r.choice([2, 2, 3])
            draw.ellipse([px - s, py - s, px + s, py + s], fill=(255, 255, 255))
        pts2 = [(x + 8 + i * (w - 16) / 5,
                 y + 6 + (v + r.uniform(-0.03, 0.03)) * (h - 12))
                for i, v in enumerate([0.05, 0.15, 0.30, 0.40, 0.55, 0.70])]
        draw.line(pts2, fill=(150, 200, 240), width=2)
        draw.text((x + 8, y + 2), "-5.0%", font=EB(9, 700), fill=(250, 120, 90))
        draw.text((x + w - 30, y + 2), "-2.4%", font=EB(9, 700), fill=(150, 200, 240))
    elif kind == "bars":  # jobs bars with prior-month ghost bars + labels
        vals = [0.55, 0.62, 0.58, 0.70, 0.30]
        prev = [0.60, 0.58, 0.64, 0.55, 0.62]
        bw = (w - 16) / 5
        draw.line([(x + 6, y + h - 4), (x + w - 6, y + h - 4)], fill=(200, 200, 200), width=1)
        for i, (v, p) in enumerate(zip(vals, prev)):
            bx = x + 8 + i * bw
            bh = v * (h - 14)
            ph = p * (h - 14)
            inset = r.choice([1, 2, 3])
            draw.rectangle([bx + inset, y + h - 4 - ph, bx + bw - inset, y + h - 4],
                           fill=(110, 120, 135))
            draw.rectangle([bx + inset + 2, y + h - 4 - bh, bx + bw - inset - 2, y + h - 4],
                           fill=(250, 120, 90) if i == 4 else (120, 200, 150))
        draw.text((x + w - 30, y + 1), "-6k", font=EB(9, 700), fill=(250, 120, 90))
    elif kind == "step":  # RBI rate step up with gridlines + ticks
        for gy in (y + 6, y + h // 2, y + h - 6):
            draw.line([(x + 6, gy), (x + w - 6, gy)], fill=(60, 110, 90), width=1)
        draw.line([(x + 8, y + h - 12), (x + w // 2, y + h - 12),
                   (x + w // 2, y + 8), (x + w - 8, y + 8)],
                  fill=(255, 220, 90), width=3)
        draw.text((x + 10, y + h - 11), "5.50", font=EB(9, 700), fill=(255, 255, 255))
        draw.text((x + w - 34, y + 2), "6.00", font=EB(9, 700), fill=(255, 220, 90))
        draw.text((x + 8, y + 2), "repo %", font=EB(8, 400), fill=(200, 220, 200))
    elif kind == "plume":  # Shiveluch ash plume + falling ash specks
        draw.polygon([(x + w // 2 - 14, y + h - 4), (x + w // 2 + 14, y + h - 4),
                      (x + w // 2 + 4, y + 6), (x + w // 2 - 4, y + 6)],
                     fill=(210, 205, 195))
        for cx, cy, r_ in [(x + w // 2 - 8, y + 8, 7), (x + w // 2 + 6, y + 6, 8),
                           (x + w // 2, y + 4, 6)]:
            rr = r_ + r.uniform(-1, 1)
            draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(225, 220, 210))
        for ax_, ay_ in [(x + 12, y + 12), (x + w - 14, y + 10),
                         (x + 20, y + h - 10), (x + w - 22, y + h - 12),
                         (x + w // 2 - 30, y + 16), (x + w // 2 + 34, y + 20)]:
            s = r.choice([1, 1, 2])
            draw.ellipse([ax_ - s, ay_ - s, ax_ + s, ay_ + s], fill=(210, 205, 195))
    elif kind == "burst":  # Sarov blast + debris dots (sized to the strip)
        ro = h // 2 - 3
        star_burst(draw, x + w // 2, y + h // 2, ro, max(4, ro // 2), 8, (250, 190, 40))
        star_burst(draw, x + w // 2, y + h // 2, max(6, ro - 4), 3, 8, (250, 240, 180))
        for dx_, dy_ in [(-20, -8), (20, -10), (-14, 10), (16, 12), (-26, 2), (24, 4)]:
            s = r.choice([1, 1, 2])
            draw.ellipse([x + w // 2 + dx_ - s, y + h // 2 + dy_ - s,
                          x + w // 2 + dx_ + s, y + h // 2 + dy_ + s],
                         fill=(250, 200, 90))
    elif kind == "waves":  # Tunisia boat + mast, flag, life ring
        draw.polygon([(x + w // 2 - 26, y + h - 14), (x + w // 2 + 26, y + h - 14),
                      (x + w // 2 + 18, y + h - 6), (x + w // 2 - 18, y + h - 6)],
                     fill=(200, 205, 210))
        draw.line([(x + w // 2, y + h - 26), (x + w // 2, y + h - 14)],
                  fill=(230, 225, 210), width=2)
        draw.polygon([(x + w // 2, y + h - 26), (x + w // 2 + 10, y + h - 22),
                      (x + w // 2, y + h - 18)], fill=(250, 120, 60))
        draw.ellipse([x + w // 2 - 14, y + h - 20, x + w // 2 - 6, y + h - 12],
                     outline=(250, 120, 60), width=2)
        # wave arcs: uneven widths and gaps, some broken
        for wy in (y + h - 8, y + 6):
            wx = x + 4
            while wx < x + w - 4:
                aw = r.choice([16, 20, 22, 26])
                if r.random() < 0.85:
                    draw.arc([wx, wy - 5, wx + aw, wy + 7], start=180, end=360,
                             fill=(190, 225, 230), width=2)
                wx += aw + r.choice([0, 2, 5])
    elif kind == "columns":  # courthouse + steps + pediment hatch
        for i in range(4):
            cx = x + 14 + i * ((w - 28) // 3) + r.uniform(-1.5, 1.5)
            cw_ = r.choice([7, 8, 9])
            top = y + 10 + r.uniform(-1, 1)
            draw.rectangle([cx, top, cx + cw_, y + h - 8], fill=(236, 222, 190))
        draw.rectangle([x + 8, y + 6, x + w - 8, y + 10], fill=(236, 222, 190))
        draw.rectangle([x + 8, y + h - 8, x + w - 8, y + h - 4], fill=(236, 222, 190))
        draw.rectangle([x + 6, y + h - 4, x + w - 6, y + h - 2], fill=(220, 206, 174))
        hatch(draw, x + 8, y + 6, x + w - 8, y + 10, step=5, fill=(200, 186, 154))
    elif kind == "sun":  # Sydney heat + horizon + heat shimmer
        cx, cy = x + w // 2, y + h // 2
        draw.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(250, 190, 60))
        for i in range(8):
            import math
            a = math.pi * i / 4 + r.uniform(-0.09, 0.09)
            r1 = 11 + r.uniform(-1, 1)
            r2 = 13 + r.uniform(-1, 1)
            draw.line([(cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                       (cx + r2 * math.cos(a), cy + r2 * math.sin(a))],
                      fill=(250, 190, 60), width=2)
        draw.line([(x + 4, y + h - 8), (x + w - 4, y + h - 8)], fill=(180, 120, 40), width=2)
        hx = x + 10
        while hx < x + w - 10:
            ln = r.choice([4, 6, 8])
            draw.line([(hx, y + h - 14), (hx + ln, y + h - 14)], fill=(250, 200, 120), width=1)
            hx += ln + r.choice([8, 12, 16])
    elif kind == "building":  # senate building + dome + steps
        draw.rectangle([x + w // 2 - 30, y + 12, x + w // 2 + 30, y + h - 6],
                       fill=(200, 190, 170))
        draw.polygon([(x + w // 2 - 36, y + 12), (x + w // 2 + 36, y + 12),
                      (x + w // 2, y + 2)], fill=(220, 210, 190))
        for i in range(4):
            cx = x + w // 2 - 24 + i * 14 + r.uniform(-1, 1)
            cw_ = r.choice([7, 8, 9])
            draw.rectangle([cx, y + 18, cx + cw_, y + h - 10], fill=(60, 60, 70))
        draw.pieslice([x + w // 2 - 12, y + 2, x + w // 2 + 12, y + 14],
                      start=180, end=360, fill=(220, 210, 190))
        draw.rectangle([x + w // 2 - 34, y + h - 6, x + w // 2 + 34, y + h - 2],
                       fill=(180, 170, 150))
    elif kind == "flags":  # Mercosur flags + bunting
        for i, col in enumerate([(0, 120, 180), (0, 150, 80), (220, 60, 50)]):
            fx = x + 16 + i * 34
            ph = r.choice([8, 10, 12])
            draw.rectangle([fx, y + ph, fx + 3, y + h - 6], fill=(200, 190, 170))
            fw_ = r.choice([20, 22, 25])
            draw.rectangle([fx + 3, y + 10, fx + 3 + fw_, y + 24], fill=col)
        for i in range(5):
            bx_ = x + 12 + i * ((w - 24) // 4)
            draw.polygon([(bx_, y + 4), (bx_ + 6, y + 4), (bx_ + 3, y + 12)],
                         fill=(250, 200, 90) if i % 2 else (200, 60, 50))
    elif kind == "crowd":  # protest crowd + placards
        for i in range(7):
            cx = x + 14 + i * ((w - 28) // 6)
            hr = r.choice([3, 4, 5])
            bh = r.choice([11, 13, 15])
            draw.ellipse([cx - hr, y + h - 6 - bh - 6, cx + hr, y + h - 6 - bh + 2],
                         fill=(240, 230, 210))
            draw.rectangle([cx - 5, y + h - 6 - bh + 2, cx + 5, y + h - 4],
                           fill=(240, 230, 210))
        for i in (1, 3, 5):
            cx = x + 14 + i * ((w - 28) // 6)
            pw_ = r.choice([5, 6, 7])
            ph_ = r.choice([20, 22, 24])
            draw.rectangle([cx - pw_, y + h - ph_, cx + pw_, y + h - ph_ + 8],
                           fill=(250, 240, 220))
            draw.line([(cx, y + h - ph_ + 8), (cx, y + h - 20)], fill=(120, 110, 100), width=1)
    elif kind == "drone":  # Yoon drone + signal arcs + shadow
        cx, cy = x + w // 2, y + h // 2
        draw.ellipse([cx - 14, cy - 5, cx + 14, cy + 5], fill=(200, 205, 210))
        for dx in (-18, 18):
            rl = r.choice([7, 8, 9])
            draw.line([(cx + dx - rl, cy - 8), (cx + dx + rl, cy - 8)],
                      fill=(200, 205, 210), width=2)
            draw.ellipse([cx + dx - 3, cy - 11, cx + dx + 3, cy - 5], fill=(170, 176, 182))
        for rr in (7, 11):
            draw.arc([cx - rr, cy - rr - 3, cx + rr, cy + rr - 3], start=200, end=340,
                     fill=(200, 205, 210), width=1)
        draw.ellipse([cx - 10, cy + 12, cx + 10, cy + 16], fill=(150, 155, 160))


def mini_scene(draw, x, y, w, h, kind, bg):
    draw.rectangle([x, y, x + w, y + h], fill=bg)
    mini_chart(draw, x + 6, y + 2, w - 12, h - 4, kind)


# ---------------------------------------------------------------- map
CONTINENTS = [
    [(40, 70), (150, 40), (260, 50), (320, 80), (290, 105), (240, 120),
     (210, 155), (170, 140), (120, 120), (60, 100)],
    [(250, 165), (310, 160), (350, 190), (320, 230), (280, 260), (250, 215)],
    [(480, 55), (560, 45), (600, 70), (570, 95), (510, 100), (470, 78)],
    [(480, 128), (570, 120), (630, 148), (600, 198), (540, 222), (500, 185),
     (470, 152)],
    [(600, 50), (760, 35), (900, 50), (960, 88), (900, 130), (800, 138),
     (720, 115), (640, 92)],
    [(800, 148), (860, 143), (870, 162), (810, 166)],
    [(800, 198), (900, 193), (920, 217), (860, 230), (800, 221)],
]


def draw_map_filled(draw, x, y, w, h, pins):
    """Filled-landmass world map with graticule, coastline detail,
    labelled seas, small islands and bold red numbered pins."""
    sx, sy = w / 1000.0, h / 300.0
    for gx in range(100, 1000, 100):
        draw.line([(x + gx * sx, y), (x + gx * sx, y + h)], fill=(215, 208, 190), width=1)
    for gy in range(60, 300, 60):
        draw.line([(x, y + gy * sy), (x + w, y + gy * sy)], fill=(215, 208, 190), width=1)
    for poly in CONTINENTS:
        pts = [(x + px * sx, y + py * sy) for px, py in poly]
        draw.polygon(pts, fill=(233, 221, 192), outline=(196, 182, 148))
    # small islands: UK, Iceland, Japan, Madagascar, New Zealand
    for ipoly in [[(470, 58), (478, 54), (482, 62), (474, 66)],
                  [(540, 30), (548, 28), (550, 34), (542, 36)],
                  [(860, 70), (872, 62), (880, 74), (868, 82)],
                  [(585, 190), (592, 186), (594, 198), (586, 202)],
                  [(930, 210), (940, 206), (944, 216), (934, 220)]]:
        pts = [(x + px * sx, y + py * sy) for px, py in ipoly]
        draw.polygon(pts, fill=(233, 221, 192), outline=(196, 182, 148))
    f_sea = EB(8, 700)
    for label, lx, ly in [("ATLANTIC", 330, 120), ("PACIFIC", 130, 210),
                          ("INDIAN OCEAN", 640, 200), ("ARABIAN SEA", 690, 130)]:
        draw.text((x + lx * sx, y + ly * sy), label, font=f_sea, fill=(150, 160, 165))
    for (mx, my, num) in pins:
        cx, cy = x + mx * sx, y + my * sy
        r = 10
        draw.ellipse([cx - r - 1, cy - r, cx + r + 1, cy + r + 2], fill=(120, 20, 26))
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                     outline=(255, 255, 255), width=2)
        f = EB(10, 700)
        tw = draw.textlength(str(num), font=f)
        draw.text((cx - tw / 2, cy - 6), str(num), font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- data
# Heroes: (kicker, headline 2 lines, deck, source, trust, scene)
HEROES = [
    ("KYIV MOURNS 13", "Kyiv mourns its dead,\nflags at half-mast",
     "City honours 13 killed in the 2\u20133 Dec strikes; flags lowered. "
     "Missiles hit again Friday \u2014 2 killed, 8 hurt.",
     "Fri 4 Dec \u00b7 Kyiv city admin \u00b7 Reuters", "OFFICIAL", scene_kyiv),
    ("F-16 DOWN NEAR HORMUZ", "US jet down; pilot\nrescued in \u201cgreat shape\u201d",
     "Pentagon suspects an Iranian shootdown \u2014 cause NOT confirmed. "
     "US also destroyed a second IRGC mine drone.",
     "Fri 4 Dec \u00b7 Pentagon \u00b7 AP", "CLAIM", scene_hormuz),
    ("PAPUA UNREST", "62 dead, 69 hurt,\n11,111 displaced",
     "Police blame riots after a dormitory arson and false reports "
     "18 Papuan students were killed.",
     "Fri 4 Dec \u00b7 Police \u00b7 Reuters", "CONFIRMED", scene_papua),
]

STATS = [
    ("62", "PAPUA DEAD"),
    ("13", "MOURNED IN KYIV"),
    ("-5.0%", "SEOUL'S KOSPI"),
    ("-6,000", "US JOBS NOV"),
    ("6.00%", "INDIA REPO RATE"),
    ("30\u219223", "YOON TERM"),
    ("10 km", "SHIVELUCH ASH"),
]

# Mid cards 4-15: (num, kicker, headline, deck, source, trust, chart, bg)
MID_CARDS = [
    (4, "MARKETS", "KOSPI \u22125.0% in AI rout",
     "Seoul leads Asia lower; Nasdaq \u22122.4%, Nvidia \u22127.8%",
     "Korea JoongAng Daily \u00b7 AP", "CONFIRMED", "line", (30, 50, 80)),
    (5, "MARKETS", "RBI lifts repo rate to 6.00%",
     "Surprise +50bp from 5.50%; inflation 6.1% in Oct",
     "RBI \u00b7 WSJ", "OFFICIAL", "step", (20, 60, 50)),
    (6, "EUROPE", "Sarov blast, 5 killed",
     "Powder charge self-detonates at nuclear lab; radiation normal",
     "Reuters", "REPORTED", "burst", (43, 58, 85)),
    (7, "AFRICA", "Tunisia boat, 23 dead",
     "Migrant boat sinks off Chebba; 14 rescued, incl. 4 children dead",
     "Reuters \u00b7 AFP", "CONFIRMED", "waves", (14, 90, 107)),
    (8, "AMERICAS", "Bolton gets 6 months",
     "Ex-NSA chief sentenced over classified info; $2.25M fine",
     "WSJ \u00b7 CNN", "CONFIRMED", "columns", (60, 60, 80)),
    (9, "ASIA-PAC", "Yoon term cut 30\u219223 years",
     "Appeals court shortens ex-president's drone-operation sentence",
     "Reuters", "OFFICIAL", "drone", (27, 94, 60)),
    (10, "ASIA-PAC", "Shiveluch erupts, 10 km ash",
     "Kamchatka volcano sends ash skyward; aviation code red",
     "KVERT \u00b7 Tokyo VAAC", "CONFIRMED", "plume", (70, 50, 40)),
    (11, "EUROPE", "Italy 24-hour general strike",
     "Trains and flights disrupted nationwide",
     "Reuters", "CONFIRMED", "crowd", (31, 78, 121)),
    (12, "ASIA-PAC", "Sydney swelters at 41.7\u00b0C",
     "First major heatwave of summer bakes the city",
     "BoM", "CONFIRMED", "sun", (150, 90, 20)),
    (13, "ASIA-PAC", "Duterte testifies at trial",
     "Philippine VP faces Senate impeachment hearing",
     "Reuters", "CONFIRMED", "building", (90, 60, 90)),
    (14, "AMERICAS", "Milei takes Mercosur helm",
     "Lula warns a \u2018red line\u2019 is being crossed in Montevideo",
     "AP", "CONFIRMED", "flags", (20, 80, 60)),
    (15, "MID EAST", "Hezbollah \u2018day of rage\u2019",
     "Protests across Lebanon; 13 arrested, 5 soldiers wounded",
     "Reuters", "CONFIRMED", "crowd", (122, 62, 20)),
]

# ALSO 16-40: (region, text, trust, source)
ALSO = [
    ("EUROPE", "Fake Macron\u2013Burnham call forgery", "REPORTED", "Reuters"),
    ("EUROPE", "Kyiv evening missiles, 2 killed 8 hurt", "CONFIRMED", "Kyiv city admin"),
    ("EUROPE", "Ukraine: 37 settlements freed, 875 km\u00b2", "CLAIM", "Kyiv"),
    ("EUROPE", "UN: 91 nations demand return of deported Ukrainian children", "OFFICIAL", "UN"),
    ("EUROPE", "Satellites show Russia expanding 5 sites near Finland", "REPORTED", "Reuters"),
    ("EUROPE", "Germany first in Europe to deploy Arrow", "OFFICIAL", "Berlin"),
    ("EUROPE", "France returns remains of 6 people shown in 1892 \u2018human zoo\u2019", "OFFICIAL", "Paris"),
    ("MID EAST", "Gaza force could enter in 30\u201360 days", "REPORTED", "Reuters"),
    ("MID EAST", "Beirut roads blocked, 5 soldiers wounded", "CONFIRMED", "Lebanese army"),
    ("MID EAST", "Eisenkot building Israeli government without Netanyahu", "REPORTED", "Haaretz"),
    ("MID EAST", "Iran hosts summit seeking relief from US blockade", "REPORTED", "Reuters"),
    ("MID EAST", "Baghdad al-Sadr prayer fills square", "CONFIRMED", "Reuters"),
    ("ASIA-PAC", "India offers Tejas jets to Philippines", "REPORTED", "Reuters"),
    ("ASIA-PAC", "Abby Choi ex-husband convicted", "OFFICIAL", "Hong Kong court"),
    ("ASIA-PAC", "PNG votes 81\u201325 against Bougainville vote", "OFFICIAL", "Port Moresby"),
    ("ASIA-PAC", "Myanmar march against ICJ Rohingya ruling", "REPORTED", "Reuters"),
    ("AFRICA", "Gambia votes Saturday, 1,146,474 voters", "OFFICIAL", "Banjul"),
    ("AFRICA", "Eritrea questions UAE's Sudan role", "REPORTED", "Reuters"),
    ("AFRICA", "Senegal asks TikTok to remove boat-crossing posts", "REPORTED", "Dakar"),
    ("AMERICAS", "US sheds 6,000 jobs, jobless 4.0%", "OFFICIAL", "BLS"),
    ("AMERICAS", "Trump defends Nvidia chief Huang", "REPORTED", "AP"),
    ("AMERICAS", "Gonz\u00e1lez returns to Venezuela", "CONFIRMED", "Reuters"),
    ("AMERICAS", "Canadian pilot drops leaflets over Havana", "REPORTED", "Reuters"),
    ("SPORT", "Chess: Sindarov leads 5\u00bd\u20133\u00bd", "CONFIRMED", "ChessBase"),
    ("AFRICA", "Madagascar warrant for ex-president Rajoelina", "CONFIRMED", "Reuters"),
]

DATE_CHECK = [
    ("Kyiv strikes themselves (2\u20133 Dec; only Friday's mourning is shown)", "2\u20133 DEC"),
    ("Hormuz tanker mine strikes", "3 DEC"),
    ("Nepal: 3,915 flood missing declared dead", "2 DEC"),
    ("Joshua Wong sentenced to 10 years", "3 DEC"),
    ("Migrant boat wreck off Mauritania, 100+ feared dead", "3 DEC"),
    ("Fire in Chinese traffic tunnel kills 26", "5 DEC"),
    ("Gambia election voting day", "5 DEC"),
    ("German Embassy damaged in Kyiv strike", "2 DEC"),
    ("Kim Jong Un China visit announced", "30 NOV"),
    ("India\u2019s 850-seat bill; \u201cNovember past 2\u00b0C\u201d", "3 DEC"),
]

# ---------------------------------------------------------------- main
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead: the date is the title ----
    d.rectangle([0, 0, W, 96], fill=NAVY)
    f_kick = EB(12, 700)
    kick = "ONE DAY  \u00b7  ONE PAGE  \u00b7  THE WORLD'S NEWS OF"
    tw = d.textlength(kick, font=f_kick)
    d.text(((W - tw) / 2, 8), kick, font=f_kick, fill=GOLD)
    f_title = PF(40, 800)
    title = "Friday 4 December 2026"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 28), title, font=f_title, fill=(250, 246, 236))
    f_side = EB(12, 700)
    d.text((16, 12), "EST. 2026", font=f_side, fill=(180, 180, 170))
    d.text((16, 68), "No. 338", font=f_side, fill=(180, 180, 170))
    right1 = "40 STORIES  \u00b7  6 CONTINENTS"
    right2 = "ALL DATED 4 DEC  \u00b7  TIMES UTC"
    tw = d.textlength(right1, font=f_side)
    d.text((W - 16 - tw, 30), right1, font=f_side, fill=GOLD)
    tw = d.textlength(right2, font=f_side)
    d.text((W - 16 - tw, 50), right2, font=f_side, fill=(180, 180, 170))

    # ---- ticker strip ----
    d.rectangle([0, 96, W, 118], fill=RED)
    ticker = ("US F-16 downed over Hormuz  \u2022  Kyiv mourns 13  \u2022  "
              "Papua toll hits 62  \u2022  AI-stock rout  \u2022  "
              "US jobs \u22126,000  \u2022  Yoon term cut")
    f_tick = fit_text(d, ticker, "EBGaramond.ttf", 13, W - 80, 700)
    tw = d.textlength(ticker, font=f_tick)
    d.text(((W - tw) / 2, 100), ticker, font=f_tick, fill=(255, 255, 255))

    # double hairline rule under the ticker (print detail)
    d.line([0, 120, W, 120], fill=GOLD, width=1)
    d.line([0, 122, W, 122], fill=NAVY, width=1)

    # ---- heroes (Kyiv -> F-16 -> Papua) ----
    hy, hh = 124, 228
    hw = 326
    xs = [12, 12 + hw + 9, 12 + 2 * (hw + 9)]
    for (x, (kicker, head, sub, source, trust, scene)) in zip(xs, HEROES):
        d.rectangle([x, hy, x + hw, hy + hh], fill=(255, 255, 255),
                    outline=LIGHT_LINE, width=1)
        scene(d, x + 1, hy + 1, hw - 2, 96)
        chip(d, x + 10, hy + 10, trust,
             RED if trust == "CLAIM" else NAVY)
        f_k = EB(13, 700)
        d.text((x + 12, hy + 104), kicker, font=f_k, fill=RED)
        f_h = PF(22, 800)
        ly = hy + 122
        for line in head.split("\n"):
            d.text((x + 12, ly), line, font=f_h, fill=INK)
            ly += 23
        ly = draw_deck_dropcap(d, sub, x + 12, ly + 2, hw - 24)
        f_src = EB(10, 700)
        d.text((x + 12, hy + hh - 12), source, font=f_src, fill=GREY)

    # ---- stat band: red label block + 7 cells ----
    sy, sh = 360, 48
    d.rectangle([12, sy, W - 12, sy + sh], fill=NAVY)
    d.rectangle([12, sy, 150, sy + sh], fill=RED)
    f_lab = EB(12, 700)
    for i, lt in enumerate(["FRIDAY IN", "NUMBERS"]):
        tw = d.textlength(lt, font=f_lab)
        d.text((12 + (138 - tw) / 2, sy + 8 + i * 16), lt, font=f_lab,
               fill=(255, 255, 255))
    cells_x0, cells_x1 = 150, W - 12
    cw = (cells_x1 - cells_x0) / 7
    for i, (num, label) in enumerate(STATS):
        cx = cells_x0 + i * cw
        if i:
            d.line([cx, sy + 8, cx, sy + sh - 8], fill=(90, 100, 130), width=1)
        f_n = PF(21, 800)
        tw = d.textlength(num, font=f_n)
        d.text((cx + (cw - tw) / 2, sy + 3), num, font=f_n, fill=(255, 255, 255))
        f_l = EB(9, 700)
        tw = d.textlength(label, font=f_l)
        d.text((cx + (cw - tw) / 2, sy + 32), label, font=f_l, fill=GOLD)

    # ornament divider between the stat band and the mid cards
    ornament(d, W // 2, 412)

    # ---- mid cards 4-15: 3 rows x 4 cols, data graphic in each scene ----
    cw2, ch2, gap = 244, 112, 8
    for idx, (num, kicker, head, deck, source, trust, kind, bg) in enumerate(MID_CARDS):
        row, col = divmod(idx, 4)
        x = 12 + col * (cw2 + gap)
        y = 416 + row * (ch2 + 8)
        d.rectangle([x, y, x + cw2, y + ch2], fill=(255, 255, 255),
                    outline=LIGHT_LINE, width=1)
        mini_scene(d, x + 1, y + 1, cw2 - 2, 32, kind, bg)
        f_num = EB(12, 700)
        d.rectangle([x + 6, y + 38, x + 26, y + 54], fill=NAVY)
        tw = d.textlength(str(num), font=f_num)
        d.text((x + 6 + (20 - tw) / 2, y + 39), str(num), font=f_num,
               fill=(255, 255, 255))
        f_k = EB(10, 700)
        d.text((x + 30, y + 40), kicker, font=f_k, fill=RED)
        f_h = fit_text(d, head, "PlayfairDisplay.ttf", 14, cw2 - 16, 800)
        d.text((x + 8, y + 56), head, font=f_h, fill=INK)
        # deck wraps to at most 2 lines at a fixed readable size, so the
        # source line below it always has clean separation
        f_deck = EB(10, 400)
        for di, dline in enumerate(wrap(d, deck, f_deck, cw2 - 16)[:2]):
            d.text((x + 8, y + 75 + di * 12), dline, font=f_deck,
                   fill=(60, 58, 52))
        f_src = EB(9, 700)
        tcol = RED if trust == "CLAIM" else NAVY
        d.text((x + 8, y + 100), source, font=f_src, fill=GREY)
        tw = d.textlength(trust, font=f_src)
        d.text((x + cw2 - 8 - tw, y + 100), trust, font=f_src, fill=tcol)

    # ---- map + ALSO panel ----
    my = 780
    d.text((12, my), "WHERE IT HAPPENED", font=EB(13, 700), fill=INK)
    pins = [
        (545, 62, 1),    # Kyiv
        (656, 113, 2),   # Hormuz
        (883, 182, 3),   # Papua
        (838, 92, 4),    # Seoul
        (742, 118, 5),   # Delhi
        (620, 50, 6),    # Sarov
        (495, 100, 7),   # Tunisia
        (185, 88, 8),    # Washington
        (930, 55, 10),   # Kamchatka
        (520, 85, 11),   # Rome
        (919, 251, 12),  # Sydney
        (845, 140, 13),  # Manila
        (285, 225, 14),  # Montevideo
        (600, 100, 15),  # Beirut
    ]
    draw_map_filled(d, 12, my + 20, 380, 100, pins)
    f_cap = EB(10, 400)
    cap = ("Pins: 1 Kyiv \u00b7 2 Hormuz \u00b7 3 Papua \u00b7 4 Seoul \u00b7 5 Delhi \u00b7 "
           "6 Sarov \u00b7 7 Tunisia \u00b7 8 Washington \u00b7 10 Kamchatka \u00b7 "
           "11 Rome \u00b7 12 Sydney \u00b7 13 Manila \u00b7 14 Montevideo \u00b7 15 Beirut")
    lines = wrap(d, cap, f_cap, 380)
    ly = my + 122
    for line in lines[:2]:
        d.text((12, ly), line, font=f_cap, fill=GREY)
        ly += 11
    # ALSO dark panel
    ax0, ay0, ax1, ay1 = 404, my, W - 12, 930
    d.rectangle([ax0, ay0, ax1, ay1], fill=DARKNAVY)
    d.text((ax0 + 10, ay0 + 4), "ALSO ON FRIDAY 4 DECEMBER",
           font=EB(13, 700), fill=GOLD)
    f_a = EB(9, 400)
    f_an = EB(9, 700)
    col_w = (ax1 - ax0 - 20) // 2
    half = 13
    for i, (region, text, trust, source) in enumerate(ALSO):
        col = i // half
        row = i % half
        x = ax0 + 10 + col * col_w
        y = ay0 + 18 + row * 10
        num = str(16 + i)
        d.text((x, y), num, font=f_an, fill=GOLD)
        tx = x + 20
        line = text + " \u2014 " + source
        f_line = fit_text(d, line, "EBGaramond.ttf", 9, col_w - 24, 400)
        d.text((tx, y), line, font=f_line, fill=(240, 238, 230))

    # ---- date check box ----
    dy = 934
    d.rectangle([12, dy, W - 12, 1000], outline=RED, width=2)
    d.rectangle([12, dy, W - 12, dy + 16], fill=RED)
    f_dc = EB(11, 700)
    d.text((22, dy + 2), "DATE CHECK \u2014 NOT TODAY, NOT IN THIS PAPER",
           font=f_dc, fill=(255, 255, 255))
    f_item = EB(8, 400)
    f_d = EB(8, 700)
    for i, (label, when) in enumerate(DATE_CHECK):
        col = i // 5
        row = i % 5
        x = 22 + col * 500
        y = dy + 18 + row * 9
        d.text((x, y), "\u2022  " + label, font=f_item, fill=INK)
        tw = d.textlength(when, font=f_d)
        d.text((x + 478 - tw, y), when, font=f_d, fill=RED)

    # ---- legend footer ----
    legend = ("OFFICIAL authority's own word  \u00b7  CONFIRMED 2+ outlets  "
              "\u00b7  REPORTED one source's account  \u00b7  CLAIM one side, "
              "unverified  \u2014  Drawings are illustrations, not photos "
              "\u00b7  sources as labelled")
    f_leg = fit_text(d, legend, "EBGaramond.ttf", 10, W - 24, 400)
    tw = d.textlength(legend, font=f_leg)
    d.text(((W - tw) / 2, 1003), legend, font=f_leg, fill=GREY)

    # print finish: double frame + paper grain
    d.rectangle([4, 4, W - 5, H - 5], outline=(120, 110, 90), width=1)
    d.rectangle([7, 7, W - 8, H - 8], outline=(180, 172, 150), width=1)
    img = apply_grain(img)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
