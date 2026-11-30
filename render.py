#!/usr/bin/env python3
"""Draw the 29 November 2026 world-news one-page image.

Fresh implementation: every glyph is drawn with Pillow from the story data
below. No network, no randomness, no timestamps, so repeated runs produce
byte-identical PNG output.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 229)
INK = (25, 25, 25)
MUTED = (107, 100, 85)
RED = (179, 32, 44)
NAVY = (30, 50, 80)
CARD_BG = (255, 253, 246)
CARD_EDGE = (216, 208, 189)
WHITE = (255, 255, 255)
ORANGE = (255, 138, 92)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/TTF",
    "/usr/share/fonts",
]


def find_font(bold=False, serif=False):
    names = []
    if serif:
        names = ["DejaVuSerif-Bold.ttf", "DejaVuSerif.ttf"] if bold else ["DejaVuSerif.ttf", "DejaVuSerif-Bold.ttf"]
    elif bold:
        names = ["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"]
    else:
        names = ["DejaVuSans.ttf", "DejaVuSans-Bold.ttf"]
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return p
    return None


_SERIF_B = find_font(bold=True, serif=True)
_SANS = find_font(bold=False, serif=False)
_SANS_B = find_font(bold=True, serif=False)


def font(path, size):
    if path:
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def serif_b(size):
    return font(_SERIF_B, size)


def sans(size):
    return font(_SANS, size)


def sans_b(size):
    return font(_SANS_B, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def fit_text(draw, text, size, max_w, max_lines, bold_serif=True):
    """Shrink the font until the wrapped text fits max_lines lines."""
    while size > 10:
        fnt = serif_b(size) if bold_serif else sans_b(size)
        lines = wrap(draw, text, fnt, max_w)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= 1
    fnt = serif_b(size) if bold_serif else sans_b(size)
    return fnt, wrap(draw, text, fnt, max_w)


def draw_burst(dr, cx, cy, r_out, r_in, points, fill):
    import math

    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    dr.polygon(pts, fill=fill)


def draw_icon(dr, kind, x, y, s, color):
    """Small geometric pictogram inside a s x s box at (x, y)."""
    if kind == "ballot":
        dr.rectangle([x + 8, y + 16, x + s - 8, y + s - 6], outline=color, width=3)
        dr.line([x + 14, y + 12, x + s - 14, y + 12], fill=color, width=3)
        dr.line([x + 14, y + 24, x + 24, y + 34, x + s - 14, y + 14], fill=color, width=3)
    elif kind == "flag":
        dr.rectangle([x + 8, y + 10, x + s - 8, y + 24], fill=(21, 87, 160))
        dr.rectangle([x + 8, y + 24, x + s - 8, y + 38], fill=(255, 213, 0))
        dr.line([x + 8, y + 10, x + 8, y + s - 6], fill=color, width=3)
    elif kind == "drone":
        cx, cy = x + s // 2, y + s // 2
        dr.ellipse([cx - 8, cy - 6, cx + 8, cy + 6], fill=color)
        for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            ex, ey = cx + dx * 16, cy + dy * 12
            dr.line([cx, cy, ex, ey], fill=color, width=2)
            dr.ellipse([ex - 7, ey - 3, ex + 7, ey + 3], fill=color)
    elif kind == "scales":
        cx = x + s // 2
        dr.line([cx, y + 8, cx, y + s - 10], fill=color, width=3)
        dr.line([x + 8, y + 12, x + s - 8, y + 12], fill=color, width=3)
        for px in (x + 10, x + s - 26):
            dr.polygon([(px, y + 12), (px + 16, y + 12), (px + 8, y + 30)], outline=color, width=2)
        dr.rectangle([cx - 8, y + s - 10, cx + 8, y + s - 6], fill=color)
    elif kind == "burst":
        draw_burst(dr, x + s // 2, y + s // 2, 20, 9, 10, color)
        draw_burst(dr, x + s // 2, y + s // 2, 11, 5, 10, (255, 176, 32))
    elif kind == "note":
        dr.ellipse([x + 10, y + s - 18, x + 24, y + s - 6], fill=color)
        dr.line([x + 23, y + s - 12, x + 23, y + 10], fill=color, width=3)
        dr.line([x + 23, y + 10, x + s - 10, y + 16], fill=color, width=3)
        dr.line([x + s - 10, y + 16, x + s - 10, y + s - 14], fill=color, width=3)
        dr.ellipse([x + s - 22, y + s - 24, x + s - 8, y + s - 12], fill=color)
    elif kind == "boat":
        dr.polygon([(x + 8, y + 30), (x + s - 8, y + 30), (x + s - 16, y + s - 8), (x + 16, y + s - 8)], fill=color)
        dr.line([x + s // 2, y + 8, x + s // 2, y + 30], fill=color, width=3)
        dr.polygon([(x + s // 2 + 3, y + 10), (x + s // 2 + 3, y + 28), (x + s - 12, y + 28)], fill=color)
    elif kind == "satellite":
        cx, cy = x + s // 2, y + s // 2
        dr.rectangle([cx - 7, cy - 7, cx + 7, cy + 7], fill=color)
        dr.line([cx - 7, cy, x + 6, cy - 8], fill=color, width=3)
        dr.line([cx + 7, cy, x + s - 6, cy + 8], fill=color, width=3)
        dr.rectangle([x + 2, cy - 14, x + 12, cy - 2], outline=color, width=2)
        dr.rectangle([x + s - 12, cy + 2, x + s - 2, cy + 14], outline=color, width=2)
        dr.line([cx, cy - 7, cx + 4, cy - 16], fill=color, width=2)
    elif kind == "chart":
        dr.line([x + 8, y + s - 10, x + s - 8, y + s - 10], fill=color, width=2)
        dr.line([x + 8, y + s - 10, x + 8, y + 8], fill=color, width=2)
        dr.line([x + 12, y + 34, x + 24, y + 26, x + 34, y + 28, x + s - 10, y + 12], fill=color, width=3)
        dr.polygon([(x + s - 10, y + 12), (x + s - 18, y + 12), (x + s - 10, y + 20)], fill=color)


def draw_headline_art(dr, x, y, w, h):
    """Port scene: sky, sea, cargo ship, crane, blast burst."""
    dr.rectangle([x, y, x + w, y + h], fill=(158, 200, 232))
    dr.rectangle([x, y + h - 34, x + w, y + h], fill=(38, 84, 130))
    # crane silhouette
    dr.line([x + 18, y + 18, x + 18, y + h - 34], fill=(60, 60, 60), width=4)
    dr.line([x + 18, y + 18, x + 92, y + 34], fill=(60, 60, 60), width=4)
    dr.line([x + 92, y + 34, x + 92, y + 52], fill=(60, 60, 60), width=3)
    dr.rectangle([x + 84, y + 52, x + 100, y + 62], fill=(60, 60, 60))
    # cargo ship
    sx, sy = x + 108, y + h - 62
    dr.polygon([(sx, sy + 12), (sx + 150, sy + 12), (sx + 138, sy + 28), (sx + 12, sy + 28)], fill=(125, 60, 48))
    for i, c in enumerate([(21, 94, 158), (194, 65, 12), (46, 125, 50)]):
        dr.rectangle([sx + 14 + i * 44, sy - 6, sx + 52 + i * 44, sy + 12], fill=c)
    dr.rectangle([sx + 14, sy - 6, sx + 146, sy + 12], outline=(25, 25, 25), width=1)
    # blast burst top right
    draw_burst(dr, x + w - 52, y + 40, 34, 16, 10, (255, 176, 32))
    draw_burst(dr, x + w - 52, y + 40, 21, 10, 10, (255, 110, 40))
    # clouds
    for cx, cy, r in [(x + 40, y + 18, 10), (x + 58, y + 12, 12), (x + 76, y + 18, 9)]:
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 240, 235))


HEADLINE = {
    "kicker": "RED SEA  •  HOUTHI STRIKES",
    "title": "HOUTHIS CLAIM STRIKES ON JEDDAH PORT AS PAKISTAN SENDS TROOPS",
    "deck": (
        "Yemen's Houthis say they hit Jeddah port and two gas plants in "
        "retaliation for a Saudi strike on Yemen's Ras Isa port. Pakistan "
        "announces troops to Saudi Arabia under the Mecca defence pact."
    ),
    "caption": "Jeddah port, Saudi Arabia: Houthis claim strikes",
}

CARDS = [
    {
        "accent": (21, 94, 158), "kicker": "SPAIN", "icon": "ballot",
        "headline": "Spain swings right as Sánchez concedes",
        "body": "The People's Party wins 134 seats and Vox 52; Sánchez concedes after eight years.",
    },
    {
        "accent": (15, 118, 110), "kicker": "ISRAEL", "icon": "flag",
        "headline": "Netanyahu offers to rotate PM role",
        "body": "Netanyahu offers a unity government led by rival Gadi Eisenkot, who would take the premiership first.",
    },
    {
        "accent": (156, 43, 43), "kicker": "UKRAINE", "icon": "drone",
        "headline": "Russia launches fresh overnight drone attack",
        "body": "Kyiv says air defences downed 101 of 140 drones in the overnight attack.",
    },
    {
        "accent": (194, 65, 12), "kicker": "BANK", "icon": "chart",
        "headline": "Biggest US bank failure since 2024",
        "body": "Regulators seize United Fidelity Bank ($5.9bn); First Citizens takes over. FDIC cost: $1.83bn.",
    },
    {
        "accent": (138, 90, 29), "kicker": "MYANMAR", "icon": "burst",
        "headline": "Myanmar jets hit wedding and school",
        "body": "Airstrikes on rebel-held areas reportedly kill nearly 50, including at a wedding; 90+ wounded.",
    },
    {
        "accent": (109, 40, 217), "kicker": "MUSIC", "icon": "note",
        "headline": "Beach Boys co-founder Mike Love dies at 85",
        "body": "Love, who co-wrote 'California Girls' and 'Surfin' USA', dies on Saturday aged 85.",
    },
    {
        "accent": (30, 58, 95), "kicker": "MIGRATION", "icon": "boat",
        "headline": "Crete faces 'most difficult' migrant wave",
        "body": "Greece's coastguard rescues 1,700 people in days, 1,000 of them in a dozen operations off Crete.",
    },
    {
        "accent": (46, 125, 50), "kicker": "IRAN", "icon": "satellite",
        "headline": "Iran 'used Starlink' in attacks on US",
        "body": "The Washington Post reports Iran used Musk's Starlink in attacks on US forces; SpaceX rejects the report.",
    },
]

BRIEFS = (
    "Magnitude 6.2 quake strikes Russia's Kamchatka  •  "
    "Amazon workers strike in 20 countries  •  "
    "Taiwan votes to scrap its 'nuclear-free homeland' policy  •  "
    "US forces down six drones over a UK airbase  •  "
    "Eight nations urge Palestinian elections in early 2027"
)


def draw_card(dr, x, y, w, h, card):
    dr.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_EDGE, width=1)
    dr.rectangle([x, y, x + w, y + 4], fill=card["accent"])
    kf = sans_b(14)
    dr.text((x + 12, y + 12), card["kicker"], font=kf, fill=card["accent"])
    icon_x, icon_y, icon_s = x + w - 60, y + 34, 48
    draw_icon(dr, card["icon"], icon_x, icon_y, icon_s, card["accent"])
    hf, lines = fit_text(dr, card["headline"], 21, w - 24 - 62, 2)
    ty = y + 34
    for line in lines:
        dr.text((x + 12, ty), line, font=hf, fill=INK)
        ty += hf.size + 3
    bf = sans(14)
    body_lines = wrap(dr, card["body"], bf, w - 24 - 62)
    room = (y + h - 4 - (ty + 4)) // 18
    body_lines = body_lines[:max(room, 1)]
    by = ty + 4
    for line in body_lines:
        dr.text((x + 12, by), line, font=bf, fill=(51, 51, 51))
        by += 18


def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)
    mx = 36
    cw = W - 2 * mx

    # Masthead
    mf = serif_b(54)
    dr.text((mx, 22), "THE WORLD IN ONE DAY", font=mf, fill=INK)
    dr.line([mx, 96, mx + cw, 96], fill=INK, width=2)
    df = sans_b(21)
    dr.text((mx, 106), "SUNDAY  •  29 NOVEMBER 2026", font=df, fill=RED)
    rf = sans_b(15)
    tag = "ONE DAY  •  ONE PAGE"
    dr.text((mx + cw - dr.textlength(tag, font=rf), 110), tag, font=rf, fill=MUTED)
    dr.line([mx, 134, mx + cw, 134], fill=INK, width=3)
    dr.line([mx, 139, mx + cw, 139], fill=INK, width=1)

    # Headline block
    hx, hy, hw, hh = mx, 150, cw, 196
    dr.rectangle([hx, hy, hx + hw, hy + hh], fill=NAVY)
    kf = sans_b(17)
    dr.text((hx + 18, hy + 14), HEADLINE["kicker"], font=kf, fill=ORANGE)
    art_x, art_y, art_w, art_h = hx + hw - 318, hy + 16, 300, 128
    draw_headline_art(dr, art_x, art_y, art_w, art_h)
    cf = sans(12)
    dr.text((art_x, art_y + art_h + 6), HEADLINE["caption"], font=cf, fill=(190, 200, 215))
    hf, lines = fit_text(dr, HEADLINE["title"], 40, hw - 360, 2)
    ty = hy + 40
    for line in lines:
        dr.text((hx + 18, ty), line, font=hf, fill=WHITE)
        ty += hf.size + 4
    df2 = sans(17)
    deck_lines = wrap(dr, HEADLINE["deck"], df2, hw - 360)[:3]
    dy = ty + 6
    for line in deck_lines:
        dr.text((hx + 18, dy), line, font=df2, fill=(225, 230, 238))
        dy += 22

    # Card grid: 2 columns x 4 rows
    gx, gy = mx, 358
    col_w, row_h, gap_x, gap_y = 470, 128, 12, 10
    for i, card in enumerate(CARDS):
        cx = gx + (i % 2) * (col_w + gap_x)
        cy = gy + (i // 2) * (row_h + gap_y)
        draw_card(dr, cx, cy, col_w, row_h, card)

    # Briefs strip
    by0 = gy + 4 * row_h + 3 * gap_y + 12
    dr.line([mx, by0, mx + cw, by0], fill=INK, width=2)
    bf = sans_b(16)
    label = "ALSO:  "
    lw = dr.textlength(label, font=bf)
    tf = sans(16)
    blines = wrap(dr, BRIEFS, tf, cw - lw)
    ty = by0 + 10
    dr.text((mx, ty), label, font=bf, fill=INK)
    for j, line in enumerate(blines):
        dr.text((mx + (lw if j == 0 else 0), ty), line, font=tf, fill=INK)
        ty += 21

    # Footer
    fy = H - 30
    dr.line([mx, fy - 8, mx + cw, fy - 8], fill=MUTED, width=1)
    ff = sans(12)
    dr.text(
        (mx, fy),
        "Reported 29 Nov 2026  •  Sources: Reuters, AP, AFP, Al Jazeera, SCMP, CNN  •  Claims labelled as reported.",
        font=ff,
        fill=MUTED,
    )

    img.save(out_path, format="PNG", optimize=True)


def main(argv):
    out_path = argv[1] if len(argv) > 1 else "entry.png"
    render(out_path)


if __name__ == "__main__":
    main(sys.argv)
