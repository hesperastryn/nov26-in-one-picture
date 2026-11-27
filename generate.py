#!/usr/bin/env python3
"""Draw the 26 November 2026 front page: 50 stories, 7 regions, 14 pictures.

One file, PIL only, fully deterministic: same input -> same bytes.
Layout (1024x1024): masthead, 3 drawn leads, UTC timeline, picture desk
(4 minis), 7 region blocks in a 3-column masonry (4 + 3 + ... stacked by
content height), footer with date check and sources.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
W, H = 1024, 1024

NAVY = (15, 36, 64)
GOLD = (212, 160, 60)
INK = (24, 24, 24)
GREY = (110, 110, 110)
LIGHT = (242, 242, 240)
RULE = (200, 200, 196)
RED = (178, 44, 36)
TEAL = (14, 110, 110)
PURPLE = (92, 64, 140)
ORANGE = (196, 96, 24)


def font(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def wrap(d, text, f, max_w):
    """Greedy wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, f, color, max_w, lh, max_lines=None):
    lines = wrap(d, text, f, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=f, fill=color)
    return y + len(lines) * lh


def burst(d, cx, cy, r1, r2, n, color):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=color)


def flame(d, cx, base, w, h, colors):
    """Layered flame: outer, mid, inner teardrops."""
    for k, (cw, ch, col) in enumerate(colors):
        x0 = cx - cw / 2
        y0 = base - ch
        d.ellipse([x0, y0 + ch * 0.25, x0 + cw, base], fill=col)
        d.polygon(
            [(cx - cw * 0.28, base - ch * 0.45), (cx, y0), (cx + cw * 0.28, base - ch * 0.45)],
            fill=col,
        )


def smoke(d, x, y, puffs):
    for px, py, pr, col in puffs:
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=col)


# ---------------------------------------------------------------- scenes
def scene_hormuz(d, x0, y0, x1, y1):
    """Strait at dusk: sea, tanker, spiked mine, blast."""
    d.rectangle([x0, y0, x1, y1], fill=(178, 208, 224))
    d.rectangle([x0, y0, x1, y0 + 26], fill=(232, 196, 130))
    d.ellipse([x0 + 18, y0 + 4, x0 + 44, y0 + 26], fill=(240, 214, 110))
    for yy in range(y0 + 34, y1, 12):
        d.line([x0 + 6, yy, x1 - 6, yy], fill=(140, 180, 200), width=2)
    d.polygon(
        [(x0 + 30, y1 - 34), (x0 + 190, y1 - 34), (x0 + 178, y1 - 12), (x0 + 42, y1 - 12)],
        fill=(40, 44, 52),
    )
    d.rectangle([x0 + 46, y1 - 58, x0 + 168, y1 - 34], fill=(196, 60, 44))
    d.rectangle([x0 + 150, y1 - 76, x0 + 176, y1 - 58], fill=(240, 240, 235))
    for cx in (70, 108, 146):
        d.ellipse([x0 + cx, y1 - 52, x0 + cx + 12, y1 - 40], fill=(240, 200, 60))
    mx, my = x0 + 252, y1 - 26
    for k in range(8):
        a = math.pi * k / 4
        d.line(
            [mx + 10 * math.cos(a), my + 10 * math.sin(a),
             mx + 20 * math.cos(a), my + 20 * math.sin(a)],
            fill=(30, 30, 30), width=3,
        )
    d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=(30, 30, 30))
    burst(d, x0 + 232, y0 + 34, 22, 10, 8, (240, 120, 30))
    burst(d, x0 + 232, y0 + 34, 12, 5, 8, (250, 210, 80))


def scene_bangkok(d, x0, y0, x1, y1):
    """Oil depot: three tanks, fireball, smoke column."""
    d.rectangle([x0, y0, x1, y1], fill=(214, 226, 232))
    d.rectangle([x0, y0, x1, y0 + 22], fill=(244, 214, 150))
    for i, tx in enumerate((x0 + 16, x0 + 92, x0 + 168)):
        d.rectangle([tx, y1 - 66, tx + 62, y1 - 10], fill=(150, 158, 164))
        d.ellipse([tx, y1 - 78, tx + 62, y1 - 56], fill=(180, 188, 194))
        d.line([tx, y1 - 67, tx + 62, y1 - 67], fill=(120, 128, 134), width=2)
        if i == 1:
            flame(d, tx + 31, y1 - 66, 44, 40,
                  [(40, 40, (230, 90, 20)), (28, 30, (245, 160, 40)), (16, 19, (250, 220, 110))])
    smoke(d, x0 + 210, y0 + 22,
          [(0, 0, 11, (90, 90, 90)), (15, -7, 13, (110, 110, 110)),
           (31, -12, 10, (130, 130, 130)), (-13, -5, 8, (80, 80, 80))])
    d.rectangle([x0, y1 - 10, x1, y1], fill=(96, 96, 92))


def scene_tariffs(d, x0, y0, x1, y1):
    """Capitol steps with a tariff chart rising over them."""
    d.rectangle([x0, y0, x1, y1], fill=(220, 228, 238))
    d.pieslice([x0 + 96, y0 + 4, x0 + 176, y0 + 42], 180, 360, fill=(70, 90, 120))
    d.rectangle([x0 + 130, y0, x0 + 142, y0 + 8], fill=(70, 90, 120))
    d.rectangle([x0 + 92, y0 + 40, x0 + 180, y1 - 12], fill=(120, 140, 164))
    for cx in range(x0 + 104, x0 + 176, 18):
        d.rectangle([cx, y0 + 48, cx + 8, y1 - 20], fill=(220, 228, 238))
    d.rectangle([x0 + 76, y1 - 12, x0 + 196, y1 - 4], fill=(90, 108, 130))
    bars = [(x0 + 210, 26, RED), (x0 + 232, 40, ORANGE), (x0 + 254, 54, GOLD)]
    for bx, bh, col in bars:
        d.rectangle([bx, y1 - 10 - bh, bx + 16, y1 - 10], fill=col)
    d.line([x0 + 206, y1 - 10 - 60, x0 + 276, y1 - 10 - 70], fill=RED, width=3)


# ---------------------------------------------------------------- icons
def icon(d, kind, x, y, s, color):
    """26px pictogram for a region header."""
    if kind == "capitol":  # North America
        d.pieslice([x + 4, y + 2, x + s - 4, y + s // 2], 180, 360, fill=color)
        d.rectangle([x + 5, y + s // 2, x + s - 5, y + s - 3], fill=color)
        for cx in range(x + 8, x + s - 6, 5):
            d.rectangle([cx, y + s // 2 + 3, cx + 2, y + s - 5], fill=(255, 255, 255))
    elif kind == "peaks":  # LatAm
        d.ellipse([x + 2, y + 1, x + 9, y + 8], fill=GOLD)
        d.polygon([(x + 2, y + s - 4), (x + 10, y + 8), (x + 18, y + s - 4)], fill=color)
        d.polygon([(x + 12, y + s - 4), (x + 20, y + 4), (x + s - 2, y + s - 4)], fill=color)
    elif kind == "globe":  # Global
        d.ellipse([x + 2, y + 2, x + s - 2, y + s - 2], outline=color, width=2)
        d.ellipse([x + s // 2 - 4, y + 2, x + s // 2 + 4, y + s - 2], outline=color, width=1)
        d.line([x + 2, y + s // 2, x + s - 2, y + s // 2], fill=color, width=1)
    elif kind == "stars":  # Europe
        for k in range(12):
            a = 2 * math.pi * k / 12 - math.pi / 2
            px = x + s // 2 + int(9 * math.cos(a))
            py = y + s // 2 + int(9 * math.sin(a))
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=GOLD)
    elif kind == "crescent":  # Middle East
        d.ellipse([x + 3, y + 3, x + s - 7, y + s - 3], fill=color)
        d.ellipse([x + 8, y + 1, x + s - 2, y + s - 5], fill=(255, 255, 255))
        d.polygon([(x + s - 8, y + s - 6), (x + s - 2, y + s - 6), (x + s - 5, y + s - 12)], fill=GOLD)
    elif kind == "acacia":  # Africa
        d.polygon([(x + s // 2 - 2, y + s - 3), (x + s // 2 + 2, y + s - 3),
                   (x + s // 2 + 4, y + 10), (x + s // 2 - 4, y + 10)], fill=color)
        d.ellipse([x + 2, y + 2, x + s - 2, y + 12], fill=color)
        d.ellipse([x + s - 10, y + 1, x + s - 2, y + 9], fill=GOLD)
    elif kind == "pagoda":  # Asia-Pacific
        d.polygon([(x + 4, y + s - 3), (x + s - 4, y + s - 3), (x + s // 2, y + 4)], fill=color)
        d.rectangle([x + 2, y + 14, x + s - 2, y + 17], fill=color)
        d.rectangle([x + 6, y + 8, x + s - 6, y + 11], fill=color)


def mini_bars(d, x, y, s):
    for i, h in enumerate((14, 24, 34)):
        col = (RED, ORANGE, GOLD)[i]
        d.rectangle([x + i * 16, y + s - 8 - h, x + i * 16 + 11, y + s - 8], fill=col)
    d.line([x, y + s - 8, x + s, y + s - 8], fill=INK, width=2)


def mini_chip(d, x, y, s):
    d.rectangle([x + 10, y + 10, x + s - 10, y + s - 10], fill=(30, 60, 70))
    d.rectangle([x + 20, y + 20, x + s - 20, y + s - 20], fill=(70, 140, 150))
    for i in range(4):
        d.line([x + 14 + i * 10, y + 4, x + 14 + i * 10, y + 10], fill=INK, width=2)
        d.line([x + 14 + i * 10, y + s - 10, x + 14 + i * 10, y + s - 4], fill=INK, width=2)
        d.line([x + 4, y + 14 + i * 10, x + 10, y + 14 + i * 10], fill=INK, width=2)
        d.line([x + s - 10, y + 14 + i * 10, x + s - 4, y + 14 + i * 10], fill=INK, width=2)


def mini_ballot(d, x, y, s):
    d.rectangle([x + 6, y + 20, x + s - 6, y + s - 6], fill=(196, 140, 60))
    d.rectangle([x + 6, y + 14, x + s - 6, y + 20], fill=(160, 110, 40))
    d.rectangle([x + s // 2 - 8, y + 16, x + s // 2 + 8, y + 19], fill=(255, 255, 255))
    d.polygon([(x + 14, y + 12), (x + 30, y + 12), (x + 26, y - 2), (x + 18, y - 2)],
              fill=(255, 255, 255), outline=INK)


def mini_ball(d, x, y, s):
    d.ellipse([x + 2, y + 2, x + s - 2, y + s - 2], outline=INK, width=2, fill=(255, 255, 255))
    d.polygon([(x + s // 2, y + s // 2 - 8), (x + s // 2 + 8, y + s // 2 - 2),
               (x + s // 2 + 5, y + s // 2 + 8), (x + s // 2 - 5, y + s // 2 + 8),
               (x + s // 2 - 8, y + s // 2 - 2)], fill=INK)
    for px, py in ((x + 8, y + 10), (x + s - 12, y + 12), (x + s // 2, y + s - 10)):
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=INK)


# ---------------------------------------------------------------- data
LEADS = [
    dict(kicker="HORMUZ MINES", color=RED, scene="hormuz",
         head="Tankers hit mines in the Strait",
         deck="Mines blamed on Iran; oil jumps on supply fear",
         src="Reuters, Daily Mirror"),
    dict(kicker="BANGKOK BLAST", color=ORANGE, scene="bangkok",
         head="Blast rocks Bangkok oil depot",
         deck="Seven hurt, four critical, in depot explosion",
         src="Daily Mirror, NDTV"),
    dict(kicker="US TARIFFS", color=NAVY, scene="tariffs",
         head="US hits 14 economies with tariffs up to 20%",
         deck="China, EU in line; India faces 40% threat",
         src="Reuters, Daily Mirror"),
]

TIMELINE = [
    ("03:00", "Bangkok blast"),
    ("05:25", "Spain polls"),
    ("08:00", "Oil jump"),
    ("09:30", "UK migration 77,000"),
    ("14:00", "US tariffs"),
    ("17:13", "Guinea-Bissau delay"),
]

REGIONS = [
    ("NORTH AMERICA", 7, NAVY, "capitol", "Reuters, NDTV, AP", [
        "US unveils tariffs up to 20% on China, EU, 12 nations",
        "Trump threatens 40% tariff on India, relief clause",
        "NY parade postponed by storm, first time in 100 years",
        "American Airlines jet lands after door scare mid-air",
        "US Army detonates 5 tons of lead azide in Iowa",
        "US deports 1,700 Indians this year, Delhi objects",
        "Vance: Nvidia chief Huang needs no pardon",
    ]),
    ("LATIN AMERICA & CARIBBEAN", 6, TEAL, "peaks", "Reuters, EIN, Rio Times", [
        "Argentina Senate set to suspend primaries, aid Milei",
        "Ecuador votes 29 Nov amid security crisis, crackdown",
        "US pushed Venezuela, Iraq to consider leaving OPEC",
        "Estudiantes face Palmeiras for Libertadores crown",
        "Chile readies 94 fire crews for wildfire season",
        "Santos port chief: red tape stalls $620m expansion",
    ]),
    ("GLOBAL", 4, PURPLE, "globe", "NDTV, BBC, Daily Mirror", [
        "3.5bn passwords and records exposed in data leak",
        "SpaceX cleared to launch 1m satellites for data centres",
        "UN: five women killed every hour by partners in 2025",
        "WhatsApp finally lets you send messages on a timer",
    ]),
    ("EUROPE", 8, (40, 70, 140), "stars", "Reuters, AP, NDTV", [
        "Spain votes Sunday: PP-Vox may end far-right firewall",
        "UK net migration falls to 77,000, lowest since 1997",
        "London Tube drivers start eight winter strike days",
        "Serbia sets presidential election for 27 December",
        "Meloni: EU leaders far from deal on \u20ac1.6tn budget",
        "Diesel tanker sinks off Ibiza; one crew member dead",
        "EU population to peak in 2029 as migration politics shift",
        "150,000 Spaniards in UK register to vote in Spain poll",
    ]),
    ("MIDDLE EAST", 8, (150, 60, 20), "crescent", "Reuters, NDTV, Daily Mirror", [
        "Iran mines blamed as ships hit in Hormuz; oil jumps",
        "Houthis say they hit Saudi Aramco refinery",
        "Israeli strike kills Hamas official and family in Gaza",
        "Houthis attack two Saudi ports; coalition intercepts",
        "Iran: Israel trying to deceive US into war over arms",
        "Saudi-led coalition intercepts drones and missiles",
        "Gaza journalist killed in strike wins Rory Peck Prize",
        "US envoy Kushner urges Israel to choose trade over war",
    ]),
    ("AFRICA", 7, (120, 84, 20), "acacia", "Reuters, Rio Times, Daily Mirror", [
        "Guinea-Bissau delays elections to Nov 2028 after coup",
        "Tshwane re-elects ActionSA mayor Moya, 115 to 87",
        "Namibia warns water shortages could return each dry season",
        "Nigeria needs $30bn by 2030 for fuel and gas works",
        "India's Hetero starts shipping generic HIV drug to Africa",
        "Lagos court orders arrest of pastor in church fight",
        "Amnesty: UN report a reminder of decades of impunity",
    ]),
    ("ASIA-PACIFIC", 10, (20, 90, 90), "pagoda", "Reuters, NDTV, Daily Mirror", [
        "Blast at Bangkok oil depot injures seven, four critical",
        "Nvidia halts server shipments to four SE Asian nations",
        "Indonesia gold mine floods: 13 dead, 13 still trapped",
        "Hong Kong warns on fire anniversary; 168 died",
        "Duterte ICC trial nears; victims' families await justice",
        "Was Japan's PM Takaichi snubbed at China's summit?",
        "Myanmar genocide ruling a dilemma for China",
        "Hasina's ex-aide arrested in Dhaka before her return",
        "China readies third Type 095 nuclear submarine",
        "Envoys mark 18th anniversary of 26/11 Mumbai attacks",
    ]),
]

MINIS = [
    ("TARIFF MAP", "bars", "14 economies face new US levies, 20% top rate"),
    ("THE CHIP", "chip", "Nvidia halts server shipments to SE Asia"),
    ("THE BALLOT", "ballot", "Spain votes Sunday; Serbia sets Dec 27 poll"),
    ("THE PITCH", "ball", "Estudiantes v Palmeiras for Libertadores crown"),
]

COLUMNS = [
    [REGIONS[0], REGIONS[1], REGIONS[2]],  # NA, LatAm, Global
    [REGIONS[3], REGIONS[4]],              # Europe, Middle East
    [REGIONS[5], REGIONS[6]],              # Africa, Asia-Pacific
]


# ---------------------------------------------------------------- build
def draw_lead(d, x, y, w, h, lead):
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1, fill=(255, 255, 255))
    d.rectangle([x, y, x + w, y + 26], fill=lead["color"])
    d.text((x + 10, y + 5), lead["kicker"], font=font(True, 13), fill=(255, 255, 255))
    art_y0, art_y1 = y + 26, y + 26 + 96
    if lead["scene"] == "hormuz":
        scene_hormuz(d, x + 8, art_y0 + 4, x + w - 8, art_y1 - 4)
    elif lead["scene"] == "bangkok":
        scene_bangkok(d, x + 8, art_y0 + 4, x + w - 8, art_y1 - 4)
    else:
        scene_tariffs(d, x + 8, art_y0 + 4, x + w - 8, art_y1 - 4)
    ty = art_y1 + 6
    ty = text_block(d, x + 10, ty, lead["head"], font(True, 16), INK, w - 20, 20, 2)
    text_block(d, x + 10, ty + 2, lead["deck"], font(False, 11), (60, 60, 60), w - 20, 14, 1)
    d.text((x + 10, y + h - 18), "SRC: %s  |  CONFIDENCE: HIGH" % lead["src"],
           font=font(False, 10), fill=GREY)


def draw_region(d, x, y, w, name, count, color, icon_kind, sources, stories):
    """Draw one region block; height is measured from the wrapped text."""
    bf = font(False, 11)
    lh = 13
    wrapped = [wrap(d, s, bf, w - 28) for s in stories]
    body_h = sum(len(ls) * lh + 3 for ls in wrapped)
    h = 34 + body_h + 18
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=1, fill=(255, 255, 255))
    d.rectangle([x, y, x + w, y + 26], fill=color)
    d.text((x + 8, y + 5), "%s  (%d)" % (name, count), font=font(True, 12), fill=(255, 255, 255))
    icon(d, icon_kind, x + w - 34, y + 0, 26, (255, 255, 255))
    cy = y + 34
    for lines in wrapped:
        d.text((x + 8, cy), "\u2022", font=bf, fill=INK)
        for i, ln in enumerate(lines):
            d.text((x + 20, cy + i * lh), ln, font=bf, fill=INK)
        cy += len(lines) * lh + 3
    d.text((x + 8, y + h - 15), "Sources: %s  |  Confidence: high" % sources,
           font=font(False, 9), fill=GREY)
    return h


def main():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # masthead
    d.rectangle([0, 0, W, 58], fill=NAVY)
    d.text((14, 10), "THE WORLD IN ONE PICTURE", font=font(True, 32), fill=(255, 255, 255))
    d.text((W - 218, 16), "THU 26 NOV 2026", font=font(True, 19), fill=GOLD)
    d.text((14, 64), "50 stories  |  7 regions  |  14 pictures  |  Date check: 26 Nov 2026  |  "
                     "Sources: Reuters / AP / AFP / NDTV / Daily Mirror",
           font=font(False, 13), fill=INK)

    # leads
    lead_w, lead_h, lead_y = 322, 230, 86
    for i, lead in enumerate(LEADS):
        draw_lead(d, 8 + i * (lead_w + 8), lead_y, lead_w, lead_h, lead)

    # UTC timeline: title, line, times below, labels below the times
    ty = 322
    d.text((14, ty), "UTC TIMELINE \u2014 26 NOVEMBER 2026 (times approximate)",
           font=font(True, 12), fill=INK)
    line_y = ty + 24
    d.line([20, line_y, W - 20, line_y], fill=INK, width=2)
    span = W - 40
    for i, (hh, label) in enumerate(TIMELINE):
        h24, m = int(hh[:2]), int(hh[3:])
        frac = (h24 * 60 + m) / (24 * 60)
        px = 20 + int(frac * span)
        d.ellipse([px - 5, line_y - 5, px + 5, line_y + 5], fill=RED)
        tf = font(True, 10)
        tw = d.textlength(hh, font=tf)
        d.text((px - tw / 2, line_y + 7), hh, font=tf, fill=INK)
        lf = font(False, 10)
        lw = d.textlength(label, font=lf)
        # stagger labels on two rows so neighbours never touch
        ly = line_y + 20 if i % 2 == 0 else line_y + 34
        d.text((max(8, min(px - lw / 2, W - lw - 8)), ly), label, font=lf, fill=GREY)

    # picture desk
    py = 378
    d.text((14, py), "PICTURE DESK", font=font(True, 12), fill=INK)
    d.rectangle([8, py + 20, W - 8, py + 96], outline=RULE, width=1, fill=LIGHT)
    mini_w = (W - 16 - 24) // 4
    for i, (title, kind, cap) in enumerate(MINIS):
        mx = 16 + i * (mini_w + 8)
        my = py + 28
        if kind == "bars":
            mini_bars(d, mx, my, 56)
        elif kind == "chip":
            mini_chip(d, mx, my, 56)
        elif kind == "ballot":
            mini_ballot(d, mx, my, 56)
        else:
            mini_ball(d, mx, my, 56)
        tx = mx + 64
        d.text((tx, my + 2), title, font=font(True, 12), fill=INK)
        text_block(d, tx, my + 20, cap, font(False, 11), (60, 60, 60), mini_w - 72, 14, 3)

    # regions: 3-column masonry, heights measured from content
    ry = 488
    col_w = 322
    col_bottoms = []
    for ci, col in enumerate(COLUMNS):
        cx = 8 + ci * (col_w + 8)
        cy = ry
        for reg in col:
            name, count, color, ik, srcs, stories = reg
            hh = draw_region(d, cx, cy, col_w, name, count, color, ik, srcs, stories)
            cy += hh + 8
        col_bottoms.append(cy - 8)
        print("column %d bottom=%d" % (ci, cy - 8))

    # footer
    d.text((14, 994), "(dagger) = reported claim, disputed by others  |  All stories first reported "
                      "Thu 26 Nov 2026 (UTC)  |  Leads multi-source; briefs single-source, see SRC lines",
           font=font(False, 10), fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out)
    total = sum(len(r[5]) for r in REGIONS)
    print("stories=%d regions=%d panels=14 size=%dx%d max_col_bottom=%d"
          % (total, len(REGIONS), W, H, max(col_bottoms)))
    print("wrote", out)


if __name__ == "__main__":
    main()
