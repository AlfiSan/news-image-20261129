#!/usr/bin/env python3
"""Render the news-image-20261129 entry: a one-page newspaper front page
summing up Sunday 29 November 2026 in six stories.

Drawn from scratch with Pillow primitives (rects, ellipses, polygons, lines)
and system fonts. No network, no downloaded assets, no randomness: running
this script twice writes byte-identical PNGs.

Layout (1024 x 1024):
  masthead with the date, a full-width lead card (Taiwan), a 2x2 grid of
  four more stories, then a one-line "also today" ticker and a sources line.
"""

import hashlib
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

# ---- palette ------------------------------------------------------------
NAVY = (15, 28, 46)        # page background
NAVY_CARD = (246, 241, 229)  # card paper
INK = (16, 30, 48)         # headline ink
BODY = (48, 58, 72)        # deck ink
GOLD = (217, 164, 65)      # masthead accent
MUTED = (143, 163, 184)    # quiet text on navy
CREAM = (238, 232, 214)    # masthead text

# ---- fonts --------------------------------------------------------------
def font(name, size):
    paths = {
        "serif_bold": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "sans": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "sans_bold": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    }
    return ImageFont.truetype(paths[name], size)


SERIF = lambda s: font("serif_bold", s)
SANS = lambda s: font("sans", s)
SANSB = lambda s: font("sans_bold", s)

# ---- text helpers -------------------------------------------------------
def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def spaced(draw, xy, text, fnt, fill, tracking=4):
    """Draw text with manual letter tracking; returns width used."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x - xy[0] - tracking


def centred(draw, cx, y, text, fnt, fill, tracking=0):
    """Draw one line centred on cx."""
    w = draw.textlength(text, font=fnt) + tracking * max(len(text) - 1, 0)
    if tracking:
        spaced(draw, (cx - w / 2, y), text, fnt, fill, tracking)
    else:
        draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


# ---- pictograms (all drawn with Pillow primitives) ----------------------
def atom_icon(draw, box, colour):
    """A ballot box topped by an atom: nucleus + three orbit ellipses."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    rx, ry = (x1 - x0) // 2 - 6, (y1 - y0) // 4
    for angle in (0, 60, 120):
        orb = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        od = ImageDraw.Draw(orb)
        od.ellipse([cx - x0 - rx, cy - y0 - ry, cx - x0 + rx, cy - y0 + ry],
                   outline=colour + (255,), width=5)
        orb = orb.rotate(angle, resample=Image.BICUBIC, center=(cx - x0, cy - y0))
        layer = Image.alpha_composite(layer, orb)
    ld = ImageDraw.Draw(layer)
    ld.ellipse([cx - x0 - 13, cy - y0 - 13, cx - x0 + 13, cy - y0 + 13],
               fill=colour + (255,))
    draw._image.paste(layer, (x0, y0), layer)


def ballot_icon(draw, box, colour):
    """A ballot box with a bold tick, on a small striped flag pole."""
    x0, y0, x1, y1 = box
    # flag: pole on the left, three horizontal stripes at the top
    draw.line([x0 + 12, y0 + 6, x0 + 12, y0 + 62], fill=colour, width=5)
    draw.rectangle([x0 + 14, y0 + 6, x0 + 78, y0 + 20], fill=(178, 52, 40))
    draw.rectangle([x0 + 14, y0 + 20, x0 + 78, y0 + 34], fill=(232, 190, 60))
    draw.rectangle([x0 + 14, y0 + 34, x0 + 78, y0 + 48], fill=(178, 52, 40))
    # box
    draw.rectangle([x0 + 26, y0 + 62, x0 + 108, y0 + 118], fill=colour)
    draw.rectangle([x0 + 20, y0 + 54, x0 + 114, y0 + 66], fill=colour)
    # white tick across the box
    draw.line([x0 + 38, y0 + 92, x0 + 58, y0 + 110, x0 + 96, y0 + 70],
              fill=(255, 255, 255), width=9, joint="curve")


def school_icon(draw, box, colour):
    """A schoolhouse with a small blast star above its roof."""
    x0, y0, x1, y1 = box
    # blast star
    cx, cy = (x0 + x1) // 2, y0 + 16
    pts = []
    for i in range(16):
        r = 20 if i % 2 == 0 else 8
        a = math.pi * i / 8 - math.pi / 2
        pts.append((cx + r * 0.9 * math.cos(a),
                    cy + r * math.sin(a)))
    draw.polygon(pts, fill=(232, 160, 40))
    # roof + walls + door
    draw.polygon([(x0 + 8, y0 + 62), (x0 + 62, y0 + 34), (x0 + 116, y0 + 62)],
                 fill=colour)
    draw.rectangle([x0 + 16, y0 + 62, x0 + 108, y0 + 118], fill=colour)
    draw.rectangle([x0 + 50, y0 + 84, x0 + 74, y0 + 118], fill=(246, 241, 229))


def quake_icon(draw, box, colour):
    """A seismograph zig-zag over cracked ground."""
    x0, y0, x1, y1 = box
    pts = [(x0 + 6, y0 + 52), (x0 + 26, y0 + 52), (x0 + 34, y0 + 30),
           (x0 + 44, y0 + 74), (x0 + 54, y0 + 40), (x0 + 62, y0 + 62),
           (x0 + 72, y0 + 52), (x0 + 96, y0 + 52), (x0 + 118, y0 + 52)]
    draw.line(pts, fill=colour, width=6, joint="curve")
    # ground crack
    draw.line([(x0 + 20, y1 - 6), (x0 + 44, y1 - 26), (x0 + 60, y1 - 10),
               (x0 + 84, y1 - 28), (x0 + 104, y1 - 8)],
              fill=(178, 52, 40), width=5, joint="curve")


def aid_icon(draw, box, colour):
    """A red disc with a white cross: medical aid."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    draw.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=colour)
    draw.rectangle([cx - 13, cy - 36, cx + 13, cy + 36], fill=(255, 255, 255))
    draw.rectangle([cx - 36, cy - 13, cx + 36, cy + 13], fill=(255, 255, 255))


# ---- stories (verified 29 Nov 2026) ------------------------------------
LEAD = {
    "kicker": "TAIWAN  ·  ENERGY & POLITICS",
    "colour": (176, 58, 46),
    "headline": "TAIWAN VOTES NUCLEAR BACK",
    "deck": "Voters back nuclear power 62% to 38%, ending the "
            "\u201cnuclear-free homeland\u201d policy. The KMT also "
            "takes 11 of 22 mayor and county races.",
    "icon": atom_icon,
}

STORIES = [
    {
        "kicker": "SPAIN  ·  POLITICS",
        "colour": (178, 52, 40),
        "headline": "SPAIN VOTES TODAY",
        "deck": "38.7 million voters pick 350 seats in a snap "
                "general election. Polls put the conservative "
                "People\u2019s Party ahead.",
        "icon": ballot_icon,
    },
    {
        "kicker": "AFGHANISTAN  ·  DISASTER",
        "colour": (186, 110, 20),
        "headline": "BLAST AT SCHOOL KILLS 10",
        "deck": "An explosion at a mining depot beside a school "
                "in Kunar kills 10 and wounds 110 \u2014 most of "
                "them children.",
        "icon": school_icon,
    },
    {
        "kicker": "CALIFORNIA  ·  NATURE",
        "colour": (32, 110, 150),
        "headline": "LA SHAKEN BY 5.0 QUAKE",
        "deck": "The strongest shaking in 12 years rattles Los "
                "Angeles. No major damage; dozens of "
                "aftershocks follow.",
        "icon": quake_icon,
    },
    {
        "kicker": "GAZA  ·  MIDDLE EAST",
        "colour": (120, 40, 90),
        "headline": "FUNERALS FOR SLAIN AID STAFF",
        "deck": "Funerals in Gaza City for two MSF watchmen "
                "killed outside a clinic. MSF staff killed in "
                "Gaza now number 17.",
        "icon": aid_icon,
    },
]

TICKER = ("ALSO TODAY:  Spain into the Davis Cup final  ·  "
          "Witnesses say Myanmar strikes killed about 60")
FOOTER = ("ALL EVENTS REPORTED ON SUNDAY 29 NOVEMBER 2026  ·  "
          "SOURCES: TAIWAN CEC · REUTERS · AP · USGS · MSF")

# ---- page ---------------------------------------------------------------
def rounded_card(draw, box, fill, radius=10):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def story_card(draw, box, story, headline_size=29, deck_size=19):
    x0, y0, x1, y1 = box
    rounded_card(draw, box, NAVY_CARD)
    draw.rectangle([x0, y0, x1, y0 + 7], fill=story["colour"])
    pad = 24
    tx = x0 + pad
    draw.text((tx, y0 + 20), story["kicker"], font=SANSB(17),
              fill=story["colour"])
    # shrink the headline until it fits the card (never below 21px)
    size = headline_size
    while (size > 21 and
           draw.textlength(story["headline"], font=SANSB(size)) >
           (x1 - x0) - 2 * pad):
        size -= 1
    draw.text((tx, y0 + 46), story["headline"], font=SANSB(size), fill=INK)
    lines = wrap(draw, story["deck"], SANS(deck_size), (x1 - x0) - 2 * pad - 110)
    y = y0 + 46 + size + 16
    for line in lines:
        draw.text((tx, y), line, font=SANS(deck_size), fill=BODY)
        y += deck_size + 7
    story["icon"](draw, (x1 - 128, y1 - 128, x1 - 12, y1 - 12),
                  story["colour"])


def main():
    img = Image.new("RGB", (1024, 1024), NAVY)
    d = ImageDraw.Draw(img)

    # masthead
    centred(d, 512, 22, "SUNDAY 29 NOVEMBER 2026", SERIF(50), CREAM)
    d.rectangle([30, 96, 994, 100], fill=GOLD)
    centred(d, 512, 112, "THE WORLD IN ONE IMAGE", SANSB(27), GOLD, tracking=5)
    centred(d, 512, 148, "SIX STORIES FROM AROUND THE WORLD",
            SANS(18), MUTED, tracking=3)

    # lead card: Taiwan
    lead = (30, 182, 994, 404)
    rounded_card(d, lead, NAVY_CARD)
    d.rectangle([30, 182, 994, 189], fill=LEAD["colour"])
    d.text((58, 204), LEAD["kicker"], font=SANSB(20), fill=LEAD["colour"])
    d.text((58, 232), LEAD["headline"], font=SANSB(44), fill=INK)
    lines = wrap(d, LEAD["deck"], SANS(22), 600)
    y = 292
    for line in lines:
        d.text((58, y), line, font=SANS(22), fill=BODY)
        y += 30
    LEAD["icon"](d, (800, 216, 968, 384), LEAD["colour"])

    # 2x2 grid
    gx, gy = 30, 424
    cw, ch, gap = 472, 226, 20
    for i, story in enumerate(STORIES):
        x0 = gx + (i % 2) * (cw + gap)
        y0 = gy + (i // 2) * (ch + gap)
        story_card(d, (x0, y0, x0 + cw, y0 + ch), story)

    # ticker + footer
    d.text((30, 918), TICKER, font=SANSB(19), fill=CREAM)
    d.rectangle([30, 956, 994, 958], fill=(60, 76, 96))
    centred(d, 512, 972, FOOTER, SANS(15), MUTED)

    img.save(OUT, format="PNG")
    data = open(OUT, "rb").read()
    print(f"wrote {OUT}: {len(data)} bytes, "
          f"sha256 {hashlib.sha256(data).hexdigest()[:16]}")


if __name__ == "__main__":
    main()
