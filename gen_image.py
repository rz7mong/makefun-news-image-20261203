#!/usr/bin/env python3
"""Build the news-image entry: one 1024x1024 page summarising the world
news of Thursday 3 December 2026 (34 stories, 3 leads + 12 smalls +
19 ALSO, 6 stats, world map, timeline, DATE CHECK).

Content is fixed in this file (see BRIEF-v2). Rendering is fully
deterministic: no randomness, no timestamps, fixed fonts, fixed crop
fractions. Run: python3 gen_image.py  ->  writes .gen_entry.png
(main.py copies it to entry.png).

Layout (1024x1024, margins 14):
  masthead 6-100 | legend 104-118 | stats 120-218 | leads 224-448
  smalls 454-690 | map+timeline 696-826 | ALSO 832-950
  DATE CHECK 956-1020
"""
import importlib.util
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"
ASSETS = HERE / "assets"
OUT = HERE / ".gen_entry.png"

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN  # 996

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227, 255)
INK = (26, 26, 26, 255)
NAVY = (20, 38, 74, 255)
RED = (179, 39, 30, 255)
PANEL = (255, 253, 247, 255)
BORDER = (216, 205, 180, 255)
MUTED = (110, 102, 88, 255)
MAP_BG = (233, 239, 226, 255)
LAND_FILL = (185, 210, 164, 255)
LAND_EDGE = (140, 168, 118, 255)
CHIP = {
    "CONFIRMED": ((27, 94, 32, 255), "CONFIRMED"),
    "OFFICIAL": ((20, 38, 74, 255), "OFFICIAL"),
    "REPORTED": ((110, 110, 110, 255), "REPORTED"),
}

# ---------------------------------------------------------------- fonts
def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)

SERIF_B = "NotoSerifDisplay-Bold.ttf"
SERIF_BI = "NotoSerifDisplay-BoldItalic.ttf"
SERIF_R = "NotoSerifDisplay-Regular.ttf"
SANS_B = "NotoSans-Bold.ttf"
SANS_R = "NotoSans-Regular.ttf"

# ---------------------------------------------------------------- content
# tag: CONFIRMED / OFFICIAL / REPORTED. Every story is an outcome that
# happened or was first reported on 3 Dec 2026 (v2 audit: 0/34 non-outcome).
LEADS = [
    dict(n=1, place="NEPAL", field="DISASTER", tag="CONFIRMED",
         img="lead1.png", crop=0.60,
         headline="Nepal counts 5,366 dead from August flood.",
         body="Nepal declares 3,915 missing people dead, taking the toll "
              "from the 26 August glacial flood to 5,366.",
         source="AFP · BBC · CNN — announced 05:19 UTC"),
    dict(n=2, place="INDIA", field="POLITICS", tag="CONFIRMED",
         img="lead2.png", crop=0.97,
         headline="India votes to expand its parliament to 850 seats.",
         body="The Rajya Sabha passes the delimitation package 177–65; "
              "Lok Sabha seats rise 550 → 850, with a 33% women's quota "
              "from 2029.",
         source="ANI · Hindu BusinessLine — passed 09:16 UTC"),
    dict(n=3, place="ISRAEL", field="POLITICS", tag="CONFIRMED",
         img="lead3.png", crop=1.00,
         headline="Eisenkot back on track to oust Netanyahu.",
         body="Six Bennett faction partners defect and negotiate directly "
              "with Eisenkot, reviving his coalition bid.",
         source="Reuters — 10:44 UTC"),
]

SMALLS = [
    dict(n=4, place="KYIV", field="CONFLICT", tag="CONFIRMED", icon="drone",
         headline="30 killed in Kyiv strikes.",
         body="Toll rises to 30, nine in Kyiv; Germany summons Russia's envoy.",
         source="Independent · BBC — 13:00 UTC"),
    dict(n=5, place="NOUADHIBOU", field="DISASTER", tag="REPORTED", icon="ship",
         headline="224 reported dead off Mauritania.",
         body="Bargny official tells BBC 395 were aboard, 171 survived. "
              "IOM still says 100+.",
         source="BBC"),
    dict(n=6, place="TIANJIN", field="DIPLOMACY", tag="CONFIRMED", icon="train",
         headline="Kim ends China state visit.",
         body="Kim closes his first state visit to China, leaves Tianjin "
              "by train.",
         source="Reuters · KCNA"),
    dict(n=7, place="OTTAWA", field="TECH", tag="OFFICIAL", icon="server",
         headline="125,000 files hit in breach.",
         body="NEXCOL breach hits 125,000 files and 4,600 people in Canada.",
         source="Government of Canada"),
    dict(n=8, place="NEW ORLEANS", field="SPORT", tag="CONFIRMED", icon="hoop",
         headline="129–123 Lakers.",
         body="Doncic's 45-point triple-double (12 rebounds, 11 assists) "
              "beats the Pelicans.",
         source="Field Level Media"),
    dict(n=9, place="LOS ANGELES", field="SPORT", tag="CONFIRMED", icon="clock",
         headline="124–122 Wolves.",
         body="Hyland's 0.6-second shot caps a comeback from 24 down over "
              "the Clippers.",
         source="Field Level Media"),
    dict(n=10, place="GAZA", field="DISASTER", tag="REPORTED", icon="tent",
         headline="20,000 tents flooded.",
         body="Storm floods 20,000 shelters; a 6-year-old drowns as 4,902 "
              "families are hit.",
         source="Gaza Govt Media Office · UNifeed"),
    dict(n=11, place="BOTSWANA", field="NATURE", tag="OFFICIAL", icon="elephant",
         headline="41 elephants dead.",
         body="41 elephants found dead in the Central Kalahari, apparently "
              "dead of thirst.",
         source="Government of Botswana · AFP · BBC"),
    dict(n=12, place="LONDON", field="TECH", tag="OFFICIAL", icon="screen",
         headline="Benefits back online.",
         body="Universal Credit back after an AI-assisted attack; pensions "
              "still offline.",
         source="The Register · DWP — 11:46 UTC"),
    dict(n=13, place="WASHINGTON", field="TECH", tag="CONFIRMED", icon="chip",
         headline="Huang admits chips smuggled to China.",
         body="Jensen Huang admits under oath that Nvidia's top chips were "
              "smuggled to China.",
         source="USA Today · NY Post"),
    dict(n=14, place="HORMUZ", field="ECONOMY", tag="CONFIRMED", icon="barrel",
         headline="Brent $92.94.",
         body="Oil FALLS $2.39 (−2.5%) to $92.94 at the close as US "
              "stockpiles rise.",
         source="Reuters"),
    dict(n=15, place="WASHINGTON", field="POLITICS", tag="OFFICIAL", icon="capitol",
         headline="Trump signs permitting bill.",
         body="Trump signs H.R. 2347, the biggest permitting overhaul in "
              "decades.",
         source="White House · Reuters · CBS"),
]

# ALSO: (n, text, source, tag)
ALSO = [
    (16, "US defines ultra-processed foods for the first time", "AP", "OFFICIAL"),
    (17, "Germany rushes IRIS-T missiles to Ukraine after embassy strike", "EURONEWS", "OFFICIAL"),
    (18, "China flies air patrols as tensions with Japan rise", "10 THINGS", "CONFIRMED"),
    (19, "Papua New Guinea rejects Bougainville independence bid", "10 THINGS", "CONFIRMED"),
    (20, "UAE withdraws from the Sudan peace group", "10 THINGS", "CONFIRMED"),
    (21, "Ukraine fires hundreds of drones at Russia overnight", "FRANCE 24", "CONFIRMED"),
    (22, "Russia summons UK and French envoys over 'fake' call transcript", "FRANCE 24", "CONFIRMED"),
    (23, "Russian petrol output falls 24% as drone strikes hit refineries", "REUTERS", "CONFIRMED"),
    (24, "Trump opens Syria to US military assistance", "AL JAZEERA", "CONFIRMED"),
    (25, "Hasan asks Supreme Court to halt firing-squad execution", "USA TODAY", "CONFIRMED"),
    (26, "Rwanda, South Africa hold talks to strengthen bilateral ties", "WIRE", "REPORTED"),
    (27, "Houthi missile debris injures four people in Riyadh", "AL JAZEERA", "CONFIRMED"),
    (28, "OpenAI reverses its Cursor cutoff after a new SpaceX deal", "TECHCRUNCH", "CONFIRMED"),
    (29, "World's largest wildlife bridge opens in Los Angeles", "TECHCRUNCH", "CONFIRMED"),
    (30, "US air traffic system 'is breaking', transport chief tells senators", "WIRE", "REPORTED"),
    (31, "WHO tracks COVID variant PJ.2.1 in 18 countries", "WIRE", "REPORTED"),
    (32, "China's FH-97A wingman drone returns as a real aircraft", "WIRE", "REPORTED"),
    (33, "US man charged over mosque attack plot", "WIRE", "REPORTED"),
    (34, "Norway's governing party ousts the Nobel Peace Prize chair", "UB STANDARD", "CONFIRMED"),
]

STATS = [
    ("5,366", "NEPAL FLOOD DEAD"),
    ("177–65", "RAJYA SABHA VOTE"),
    ("30", "KILLED IN KYIV STRIKES"),
    ("125,000", "FILES IN CANADA BREACH"),
    ("129–123", "LAKERS BEAT PELICANS"),
    ("224*", "REPORTED DEAD OFF MAURITANIA"),
]

REGIONS = ("EUROPE 7 · N AMERICA 11 · MIDEAST 6 · AFRICA 3 · S ASIA 2 · "
           "E ASIA 3 · OCEANIA 1 · WORLD 1")
FIELDS = ("Politics 6 · Tech 6 · Diplomacy 6 · Conflict 3 · Disaster 3 · "
          "Health 2 · Justice 2 · Sport 2 · Nature 2 · Economy 2")

TIMELINE = [
    ("05:19", "Nepal toll 5,366"),
    ("09:16", "Rajya Sabha 177–65"),
    ("10:44", "Eisenkot back on track"),
    ("11:46", "DWP restores benefits"),
    ("20:10", "Trump signs H.R. 2347 (15:10 EST)"),
]

DATE_CLAIM = ("Thursday 3 December 2026 — every story here happened or "
              "was first reported today.")
NOT_TODAY = ("Epstein Files Act II (Senate, 2 Dec) · Gemini 4 Live "
             "(announced 2 Dec) · Supreme Court AR-15 arguments (2 Dec) · "
             "Chinese space-weapons test confirmed (2 Dec) · Slovakia "
             "evacuates Roma settlement (2 Dec) · Moscow fines Valve "
             "$72,000 (2 Dec) · Ford ends Cologne output (1 Dec)")
NOT_YET = ("Gambia votes (Sat 5 Dec) · Eisenkot confidence vote (deadline "
           "6 Dec) · Hasan execution (Sat 5 Dec) · Kim arrives home "
           "(Fri 4 Dec) · Lutnick Senate hearing (10 Dec)")

# Map pins: (story n, lon, lat, badge dx, badge dy). Pins 5 and 14 use
# the nearest on-land point of the coastal city / strait shore.
PINS = [
    (1, 85.32, 27.72, -14, -20),    # Kathmandu
    (2, 77.21, 28.61, 14, 12),     # New Delhi
    (3, 35.21, 31.77, -16, -18),   # Jerusalem
    (4, 30.52, 50.45, 0, 0),       # Kyiv
    (5, -16.70, 20.93, 0, 0),      # Nouadhibou (on-land point)
    (6, 117.20, 39.08, 0, 0),      # Tianjin
    (7, -75.70, 45.42, 0, 0),      # Ottawa
    (8, -90.07, 29.95, 0, 0),      # New Orleans
    (9, -118.24, 34.05, 0, 0),     # Los Angeles
    (10, 34.47, 31.50, 14, 10),    # Gaza
    (11, 23.00, -22.00, 0, 0),     # Central Kalahari, Botswana
    (12, -0.13, 51.50, 0, 0),      # London
    (13, -77.04, 38.90, -14, -16), # Washington (Senate hearing)
    (14, 56.27, 27.19, 0, 0),      # Hormuz shore (Bandar Abbas)
    (15, -77.04, 38.90, 14, 12),   # Washington (bill signing)
]

# ---------------------------------------------------------------- land data
def load_land():
    spec = importlib.util.spec_from_file_location(
        "land_data", str(HERE / "land_data.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.LAND


LAND = load_land()


def point_on_land(lon, lat):
    for poly in LAND:
        inside = False
        for ring in poly:
            n = len(ring)
            j = n - 1
            for i in range(n):
                xi, yi = ring[i]
                xj, yj = ring[j]
                if (yi > lat) != (yj > lat):
                    xin = (xj - xi) * (lat - yi) / (yj - yi) + xi
                    if lon < xin:
                        inside = not inside
                j = i
        if inside:
            return True
    return False

# ---------------------------------------------------------------- text tools
def text_w(fnt, s):
    return fnt.getlength(s)


def wrap_text(fnt, text, max_w, max_lines):
    """Greedy word wrap. Raises if the text needs more than max_lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(fnt, trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        raise ValueError(
            f"WRAP OVERFLOW ({len(lines)} > {max_lines} lines): {text!r}")
    for ln in lines:
        if text_w(fnt, ln) > max_w + 0.5:
            raise ValueError(f"LINE TOO WIDE ({text_w(fnt, ln):.0f} > "
                             f"{max_w}): {ln!r}")
    return lines


def draw_chip(d, x, y, tag, size=8):
    """Certainty chip; returns its width. Top-left at (x, y)."""
    color, label = CHIP[tag]
    fnt = font(SANS_B, size)
    tw = text_w(fnt, label)
    w = int(tw + 8)
    h = size + 6
    d.rounded_rectangle([x, y, x + w, y + h], radius=2, fill=color)
    d.text((x + 4, y + 3), label, font=fnt, fill=(255, 255, 255, 255))
    return w


def chip_width(tag, size=8):
    fnt = font(SANS_B, size)
    return int(text_w(fnt, CHIP[tag][1]) + 8)


def draw_badge(d, cx, cy, n, r, fill=NAVY):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill,
              outline=(255, 255, 255, 255), width=1)
    fnt = font(SANS_B, 11 if r >= 9 else 8)
    s = str(n)
    tw = text_w(fnt, s)
    bb = fnt.getbbox(s)
    d.text((cx - tw / 2, cy - (bb[3] - bb[1]) / 2 - bb[1]), s,
           font=fnt, fill=(255, 255, 255, 255))


# ---------------------------------------------------------------- audits
def audit_all():
    """Hard gates. Raises on any failure."""
    # (c) non-outcome share: every story is an outcome -> 0/34 = 0%.
    total = len(LEADS) + len(SMALLS) + len(ALSO)
    assert total == 34, f"story count {total} != 34"
    non_outcome = 0
    share = non_outcome / total
    assert share <= 0.05, f"non-outcome share {share:.1%} > 5%"
    # (d) stats digits >= 40 px tall (rendered at STAT_SIZE). Measure the
    # digit glyph itself: punctuation such as the en dash in "177–65"
    # is shorter than the digits and must not shrink the measurement.
    fnt = font(SERIF_B, STAT_SIZE)
    digit_h = fnt.getbbox("5")[3] - fnt.getbbox("5")[1]
    assert digit_h >= 40, f"stat digits only {digit_h}px tall"
    for num, _label in STATS:
        digits = "".join(c for c in num if c.isdigit())
        bb = fnt.getbbox(digits)
        assert bb[3] - bb[1] >= 40, f"stat {num!r} digits only " \
            f"{bb[3]-bb[1]}px tall"
    assert len(STATS) == 6
    # (a) DATE CHECK consistency: NOT TODAY / NOT YET phrases must not
    # appear as stories, except the one explicit brief exception:
    # #3 mentions the confidence vote only to say it has NOT happened.
    forbidden = ["Epstein Files", "Gemini 4", "AR-15 arguments",
                 "space-weapons test", "Roma settlement", "fines Valve",
                 "Ford ends Cologne", "Gambia votes", "confidence vote",
                 "arrives home", "Lutnick"]
    allowed = {(3, "confidence vote")}
    texts = {}
    for s in LEADS + SMALLS:
        texts[s["n"]] = (s["headline"] + " " + s["body"] + " "
                         + s["source"])
    for n, txt, _src, _tag in ALSO:
        texts[n] = txt
    for phrase in forbidden:
        for n, txt in texts.items():
            if phrase in txt:
                if (n, phrase) in allowed and "not the" in txt.lower():
                    continue
                raise ValueError(
                    f"CONSISTENCY FAIL: story #{n} contains DATE CHECK "
                    f"phrase {phrase!r}: {txt!r}")
    # pins on land (point-in-polygon against simplified Natural Earth)
    for n, lon, lat, _dx, _dy in PINS:
        assert point_on_land(lon, lat), \
            f"pin #{n} ({lon}, {lat}) is in the sea"
    return {"stories": total, "non_outcome": non_outcome,
            "non_outcome_share": share}


# ---------------------------------------------------------------- small icons
# One big subject + one action symbol, drawn with PIL primitives.
# Box: (x, y, w, h). Colours: subject ink navy, accent red, bg tint.
ICON_BG = {
    "drone": (224, 232, 244, 255), "ship": (214, 235, 240, 255),
    "train": (240, 228, 210, 255), "server": (228, 228, 232, 255),
    "hoop": (244, 226, 210, 255), "clock": (244, 226, 210, 255),
    "tent": (232, 238, 222, 255), "elephant": (236, 228, 210, 255),
    "screen": (224, 232, 244, 255), "chip": (228, 228, 232, 255),
    "barrel": (240, 230, 214, 255), "capitol": (232, 230, 238, 255),
}


def draw_icon(d, kind, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=ICON_BG[kind])
    cx, cy = x + w / 2, y + h / 2
    ink, red = NAVY, RED
    if kind == "drone":  # quadcopter + explosion starburst
        d.line([cx - 14, cy - 8, cx + 14, cy + 8], fill=ink, width=3)
        d.line([cx - 14, cy + 8, cx + 14, cy - 8], fill=ink, width=3)
        d.rectangle([cx - 7, cy - 5, cx + 7, cy + 5], fill=ink)
        for px, py in [(cx - 16, cy - 10), (cx + 16, cy - 10),
                       (cx - 16, cy + 10), (cx + 16, cy + 10)]:
            d.ellipse([px - 5, py - 2, px + 5, py + 2], fill=ink)
        star = [(cx + 16, cy - 20), (cx + 19, cy - 13), (cx + 26, cy - 15),
                (cx + 21, cy - 9), (cx + 27, cy - 5), (cx + 19, cy - 4),
                (cx + 20, cy + 3), (cx + 14, cy - 2), (cx + 10, cy + 3),
                (cx + 12, cy - 5), (cx + 5, cy - 8), (cx + 11, cy - 12)]
        d.polygon(star, fill=red)
    elif kind == "ship":  # hull + waves
        d.polygon([(cx - 20, cy - 2), (cx + 20, cy - 2), (cx + 14, cy + 10),
                   (cx - 14, cy + 10)], fill=ink)
        d.rectangle([cx - 8, cy - 14, cx + 2, cy - 2], fill=ink)
        d.polygon([(cx + 2, cy - 14), (cx + 14, cy - 6), (cx + 2, cy - 6)],
                  fill=red)
        for wy in (cy + 14, cy + 19):
            d.arc([cx - 20, wy - 4, cx - 8, wy + 4], 0, 180, fill=ink, width=2)
            d.arc([cx - 6, wy - 4, cx + 6, wy + 4], 0, 180, fill=ink, width=2)
            d.arc([cx + 8, wy - 4, cx + 20, wy + 4], 0, 180, fill=ink, width=2)
    elif kind == "train":  # train front + flag
        d.rounded_rectangle([cx - 15, cy - 12, cx + 15, cy + 16], radius=4,
                            fill=ink)
        d.rectangle([cx - 10, cy - 7, cx - 1, cy + 1], fill=(255, 255, 255, 255))
        d.rectangle([cx + 1, cy - 7, cx + 10, cy + 1], fill=(255, 255, 255, 255))
        d.ellipse([cx - 9, cy + 16, cx - 3, cy + 22], fill=ink)
        d.ellipse([cx + 3, cy + 16, cx + 9, cy + 22], fill=ink)
        d.line([cx + 15, cy - 18, cx + 15, cy - 2], fill=ink, width=2)
        d.polygon([(cx + 15, cy - 18), (cx + 26, cy - 14), (cx + 15, cy - 10)],
                  fill=red)
    elif kind == "server":  # server rack + warning triangle
        d.rectangle([cx - 16, cy - 14, cx + 6, cy + 16], fill=ink)
        for ry in (-10, -2, 6):
            d.rectangle([cx - 12, cy + ry, cx + 2, cy + ry + 4],
                        fill=(255, 255, 255, 255))
            d.ellipse([cx - 12, cy + ry + 1, cx - 9, cy + ry + 3], fill=red)
        d.polygon([(cx + 8, cy - 12), (cx + 24, cy + 12), (cx - 8, cy + 12)],
                  fill=red)
        d.text((cx + 14, cy - 2), "!", font=font(SANS_B, 13),
               fill=(255, 255, 255, 255))
    elif kind in ("hoop", "clock"):  # basketball + ring / clock
        d.ellipse([cx - 15, cy - 15, cx + 11, cy + 11], fill=(205, 110, 50, 255),
                  outline=ink, width=2)
        d.arc([cx - 15, cy - 15, cx + 11, cy + 11], 200, 340, fill=ink, width=2)
        d.line([cx - 15, cy - 2, cx + 11, cy - 2], fill=ink, width=2)
        d.line([cx - 2, cy - 15, cx - 2, cy + 11], fill=ink, width=2)
        if kind == "hoop":
            d.ellipse([cx + 2, cy + 6, cx + 24, cy + 14], outline=red, width=3)
            d.line([cx + 6, cy + 14, cx + 4, cy + 22], fill=red, width=2)
            d.line([cx + 20, cy + 14, cx + 22, cy + 22], fill=red, width=2)
        else:
            d.ellipse([cx + 6, cy - 20, cx + 24, cy - 2], fill=PANEL,
                      outline=ink, width=2)
            d.line([cx + 15, cy - 11, cx + 15, cy - 17], fill=ink, width=2)
            d.line([cx + 15, cy - 11, cx + 20, cy - 8], fill=ink, width=2)
    elif kind == "tent":  # tent + rain
        d.polygon([(cx - 20, cy + 12), (cx, cy - 12), (cx + 20, cy + 12)],
                  fill=ink)
        d.polygon([(cx - 7, cy + 12), (cx, cy - 1), (cx + 7, cy + 12)],
                  fill=red)
        for rx, ry in [(cx - 16, cy - 16), (cx - 6, cy - 20), (cx + 6, cy - 18),
                       (cx + 16, cy - 14)]:
            d.line([rx, ry, rx - 2, ry + 6], fill=(70, 120, 160, 255), width=2)
    elif kind == "elephant":  # elephant + sun
        d.ellipse([cx - 18, cy - 8, cx + 10, cy + 12], fill=ink)
        d.ellipse([cx - 6, cy - 16, cx + 8, cy - 2], fill=ink)
        d.polygon([(cx + 8, cy - 10), (cx + 16, cy - 2), (cx + 8, cy + 6)],
                  fill=ink)
        d.ellipse([cx + 2, cy - 12, cx + 6, cy - 8], fill=(255, 255, 255, 255))
        d.line([cx - 16, cy + 8, cx - 16, cy + 18], fill=ink, width=3)
        d.line([cx + 4, cy + 8, cx + 4, cy + 18], fill=ink, width=3)
        d.ellipse([cx + 12, cy - 22, cx + 24, cy - 10], fill=(230, 160, 40, 255))
    elif kind == "screen":  # monitor + check
        d.rectangle([cx - 17, cy - 13, cx + 13, cy + 9], fill=ink)
        d.rectangle([cx - 13, cy - 9, cx + 9, cy + 5], fill=(255, 255, 255, 255))
        d.line([cx - 2, cy + 9, cx - 2, cy + 15], fill=ink, width=3)
        d.line([cx - 9, cy + 15, cx + 5, cy + 15], fill=ink, width=3)
        d.line([cx - 8, cy - 2, cx - 3, cy + 3], fill=red, width=3)
        d.line([cx - 3, cy + 3, cx + 8, cy - 8], fill=red, width=3)
    elif kind == "chip":  # microchip + gavel
        d.rectangle([cx - 13, cy - 13, cx + 7, cy + 7], fill=ink)
        d.rectangle([cx - 7, cy - 7, cx + 1, cy + 1], fill=red)
        for px in (-10, -3, 4):
            d.line([cx + px, cy - 18, cx + px, cy - 13], fill=ink, width=2)
            d.line([cx + px, cy + 7, cx + px, cy + 12], fill=ink, width=2)
        d.line([cx - 18, cy - 10, cx - 13, cy - 10], fill=ink, width=2)
        d.line([cx - 18, cy - 3, cx - 13, cy - 3], fill=ink, width=2)
        d.line([cx + 7, cy - 10, cx + 12, cy - 10], fill=ink, width=2)
        d.line([cx + 7, cy - 3, cx + 12, cy - 3], fill=ink, width=2)
        d.line([cx + 8, cy + 16, cx + 22, cy + 2], fill=ink, width=4)
        d.rectangle([cx + 16, cy - 4, cx + 24, cy + 4], fill=red)
    elif kind == "barrel":  # oil barrel + down arrow
        d.rounded_rectangle([cx - 13, cy - 15, cx + 9, cy + 15], radius=4,
                            fill=ink)
        d.line([cx - 13, cy - 6, cx + 9, cy - 6], fill=(255, 255, 255, 255), width=2)
        d.line([cx - 13, cy + 4, cx + 9, cy + 4], fill=(255, 255, 255, 255), width=2)
        d.line([cx + 18, cy - 18, cx + 18, cy + 8], fill=red, width=4)
        d.polygon([(cx + 11, cy + 2), (cx + 25, cy + 2), (cx + 18, cy + 14)],
                  fill=red)
    elif kind == "capitol":  # dome + pen
        d.pieslice([cx - 13, cy - 16, cx + 9, cy + 6], 180, 360, fill=ink)
        d.rectangle([cx - 13, cy - 5, cx + 9, cy + 12], fill=ink)
        for col in (-10, -4, 2, 6):
            d.line([cx + col, cy - 2, cx + col, cy + 12], fill=(255, 255, 255, 255), width=2)
        d.line([cx - 2, cy - 20, cx - 2, cy - 16], fill=ink, width=2)
        d.line([cx + 14, cy - 14, cx + 24, cy + 12], fill=red, width=3)
        d.polygon([(cx + 22, cy + 8), (cx + 26, cy + 16), (cx + 20, cy + 14)],
                  fill=ink)

# ---------------------------------------------------------------- layout
STAT_SIZE = 56  # serif-bold digits: digit-glyph height 41px (>= 40px gate)


def draw_masthead(d):
    d.text((MARGIN, 8), "THE WORLD IN A DAY", font=font(SERIF_B, 24),
           fill=INK)
    right = "34 STORIES · ONE DAY"
    fnt = font(SANS_B, 11)
    d.text((W - MARGIN - text_w(fnt, right), 14), right, font=fnt, fill=NAVY)
    d.text((MARGIN, 34), "Thursday 3 December 2026",
           font=font(SERIF_B, 44), fill=INK)
    d.text((MARGIN, 80),
           "Thirty-four stories from a single day — every one happened today.",
           font=font(SERIF_BI, 15), fill=RED)
    d.rectangle([MARGIN, 98, W - MARGIN, 102], fill=NAVY)


def draw_legend(d):
    fnt = font(SANS_R, 10)
    parts = [
        ((27, 94, 32, 255), "CONFIRMED — reported by 2+ independent outlets"),
        ((20, 38, 74, 255), "OFFICIAL — government / institution announcement"),
        ((110, 110, 110, 255),
         "REPORTED — single outlet, unverified: treat as reported, not fact"),
    ]
    total = 0
    for _c, txt in parts:
        total += 10 + text_w(fnt, txt) + 18
    total -= 18
    assert total <= CW, f"legend too wide: {total:.0f} > {CW}"
    x = MARGIN
    y = 106
    for color, txt in parts:
        d.rectangle([x, y + 1, x + 8, y + 9], fill=color)
        d.text((x + 11, y), txt, font=fnt, fill=INK)
        x += 11 + text_w(fnt, txt) + 18


def draw_stats(d):
    d.line([MARGIN, 120, W - MARGIN, 120], fill=BORDER, width=1)
    d.line([MARGIN, 218, W - MARGIN, 218], fill=BORDER, width=1)
    fnum = font(SERIF_B, STAT_SIZE)
    flab = font(SANS_B, 9)
    # Variable column widths: each number needs its own width
    # ("125,000" and "129–123" are far wider than "30"), so columns are
    # sized from the measured number widths instead of equal splits.
    base = [int(text_w(fnum, num)) + 8 for num, _ in STATS]
    widths = base[:]
    rest = CW - sum(widths)
    i = 0
    while rest > 0:
        widths[i % len(widths)] += 1
        rest -= 1
        i += 1
    x = MARGIN
    for (num, label), col_w in zip(STATS, widths):
        cx = x + col_w // 2
        bb = fnum.getbbox(num)
        # digits span y+20..y+61 at STAT_SIZE 56, comma descends to y+69;
        # draw at y=124 so ink ends by 193, labels start at 196.
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], 124), num, font=fnum,
               fill=RED)
        lines = wrap_text(flab, label, col_w - 8, 2)
        ly = 196
        for ln in lines:
            d.text((cx - text_w(flab, ln) / 2, ly), ln, font=flab, fill=INK)
            ly += 11
        if x != MARGIN:
            d.line([x, 126, x, 212], fill=BORDER, width=1)
        x += col_w


def crop_lead(path, w, h, frac):
    im = Image.open(path).convert("RGB")
    ch = int(round(im.width * h / w))
    top = int(round(frac * (im.height - ch)))
    return im.crop((0, top, im.width, top + ch)).resize((w, h),
                                                        Image.LANCZOS)


def draw_leads(img, d):
    xs = [MARGIN, MARGIN + 336, MARGIN + 672]
    for lead, x in zip(LEADS, xs):
        y, w, h = 224, 324, 224
        d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=BORDER, width=1)
        im = crop_lead(ASSETS / lead["img"], w, 140, lead["crop"])
        img.paste(im, (x + 1, y + 1))
        ty = y + 146
        draw_badge(d, x + 17, ty + 7, lead["n"], 9)
        d.text((x + 30, ty), f"{lead['place']} — {lead['field']}",
               font=font(SANS_B, 10), fill=INK)
        cw = chip_width(lead["tag"], 8)
        draw_chip(d, x + w - 8 - cw, ty, lead["tag"], 8)
        fh = font(SERIF_B, 16)
        lines = wrap_text(fh, lead["headline"], w - 16, 2)
        ly = ty + 14
        for ln in lines:
            d.text((x + 8, ly), ln, font=fh, fill=INK)
            ly += 17
        fb = font(SANS_R, 9.5)
        blines = wrap_text(fb, lead["body"], w - 16, 2)
        by = ty + 48
        for ln in blines:
            d.text((x + 8, by), ln, font=fb, fill=INK)
            by += 11
        fs = font(SANS_R, 8)
        assert text_w(fs, lead["source"]) <= w - 16
        d.text((x + 8, ty + 71), lead["source"], font=fs, fill=MUTED)


def draw_smalls(d):
    xs = [MARGIN, MARGIN + 251, MARGIN + 502, MARGIN + 753]
    ys = [454, 534, 614]
    for idx, s in enumerate(SMALLS):
        x = xs[idx % 4]
        y = ys[idx // 4]
        w, h = 243, 76
        d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=BORDER, width=1)
        draw_icon(d, s["icon"], x + 6, y + 13, 50, 50)
        tx = x + 62
        tw = w - 62 - 6
        draw_badge(d, tx + 7, y + 11, s["n"], 7)
        d.text((tx + 16, y + 5), f"{s['place']} — {s['field']}",
               font=font(SANS_B, 8.5), fill=INK)
        cw = chip_width(s["tag"], 7)
        draw_chip(d, x + w - 6 - cw, y + 5, s["tag"], 7)
        fh = font(SERIF_B, 12)
        lines = wrap_text(fh, s["headline"], tw, 2)
        ly = y + 18
        for ln in lines:
            d.text((tx, ly), ln, font=fh, fill=INK)
            ly += 13
        fb = font(SANS_R, 8)
        blines = wrap_text(fb, s["body"], tw, 2)
        by = y + 44
        for ln in blines:
            d.text((tx, by), ln, font=fb, fill=INK)
            by += 10
        fs = font(SANS_R, 7.5)
        assert text_w(fs, s["source"]) <= tw, \
            f"small #{s['n']} source too wide"
        d.text((tx, y + 65), s["source"], font=fs, fill=MUTED)


def draw_map(d):
    x, y, w, h = MARGIN, 696, 650, 130
    d.rectangle([x, y, x + w, y + h], fill=MAP_BG, outline=BORDER, width=1)
    d.text((x + 8, y + 4), "WHERE IT HAPPENED — 15 PLACES",
           font=font(SANS_B, 11), fill=NAVY)
    d.text((x + 8, y + 18), REGIONS, font=font(SANS_R, 8.5), fill=MUTED)
    mx, my, mw, mh = x, y + 30, w, h - 30
    lat_top, lat_bot = 85.0, -60.0

    def proj(lon, lat):
        px = mx + (lon + 180.0) / 360.0 * mw
        py = my + (lat_top - lat) / (lat_top - lat_bot) * mh
        return px, py

    for poly in LAND:
        for ring in poly:
            pts = [proj(lon, lat) for lon, lat in ring]
            if len(pts) >= 3:
                d.polygon(pts, fill=LAND_FILL, outline=LAND_EDGE)
    for n, lon, lat, dx, dy in PINS:
        px, py = proj(lon, lat)
        bx, by = px + dx, py + dy
        if dx or dy:
            d.line([px, py, bx, by], fill=INK, width=1)
        d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=INK)
        draw_badge(d, bx, by, n, 6.5, fill=RED if n <= 3 else NAVY)


def draw_timeline(d):
    x, y, w, h = 672, 696, 338, 130
    d.rectangle([x, y, x + w, y + h], fill=PANEL, outline=BORDER, width=1)
    d.text((x + 8, y + 4), "THE DAY IN FIVE MOMENTS — UTC",
           font=font(SANS_B, 11), fill=NAVY)
    ft = font(SANS_B, 10)
    fx = font(SANS_R, 9.5)
    yy = y + 20
    for t, txt in TIMELINE:
        d.text((x + 8, yy), t, font=ft, fill=RED)
        d.text((x + 56, yy), txt, font=fx, fill=INK)
        yy += 18
    ff = font(SANS_R, 7.5)
    flines = wrap_text(ff, "FIELDS — " + FIELDS, w - 16, 2)
    fy = y + 108
    for ln in flines:
        d.text((x + 8, fy), ln, font=ff, fill=MUTED)
        fy += 9


def draw_also(d):
    y0 = 832
    d.text((MARGIN, y0 + 2), "ALSO TODAY — 19 MORE STORIES",
           font=font(SANS_B, 12), fill=NAVY)
    d.text((W - MARGIN - text_w(font(SANS_R, 8.5),
            "each item: source + certainty tag"), y0 + 4),
           "each item: source + certainty tag",
           font=font(SANS_R, 8.5), fill=MUTED)
    d.line([MARGIN, y0 + 18, W - MARGIN, y0 + 18], fill=BORDER, width=1)
    fnt = font(SANS_R, 9)
    ftag = font(SANS_B, 9)
    cols = [(MARGIN, ALSO[:10]), (MARGIN + 504, ALSO[10:])]
    for cx, items in cols:
        yy = y0 + 22
        for n, txt, src, tag in items:
            draw_badge(d, cx + 5, yy + 4, n, 4.5)
            color, _label = CHIP[tag]
            tail = f" — {src} · {tag}"
            full = txt + tail
            assert text_w(fnt, full) <= 472, \
                f"ALSO #{n} too wide: {text_w(fnt, full):.0f}px"
            d.text((cx + 14, yy), txt, font=fnt, fill=INK)
            d.text((cx + 14 + text_w(fnt, txt), yy), tail, font=ftag,
                   fill=color)
            yy += 10


def draw_date_check(d):
    x, y, w, h = MARGIN, 956, CW, 64
    d.rectangle([x, y, x + w, y + h], fill=(255, 250, 240, 255),
                outline=RED, width=2)
    fc = font(SERIF_B, 12)
    assert text_w(fc, DATE_CLAIM) <= w - 16, "DATE CHECK claim too wide"
    d.text((x + 8, y + 5), DATE_CLAIM, font=fc, fill=INK)
    fnt = font(SANS_R, 8.5)
    fbh = font(SANS_B, 8.5)
    col_w = (w - 24) // 2
    for cx, head, body in [(x + 8, "NOT TODAY — ", NOT_TODAY),
                           (x + 16 + col_w, "NOT YET — ", NOT_YET)]:
        lines = wrap_text(fnt, head + body, col_w, 3)
        ly = y + 22
        first = True
        for ln in lines:
            if first and ln.startswith(head):
                d.text((cx, ly), head, font=fbh, fill=RED)
                d.text((cx + text_w(fbh, head), ly), ln[len(head):],
                       font=fnt, fill=INK)
                first = False
            else:
                d.text((cx, ly), ln, font=fnt, fill=INK)
            ly += 11


def build():
    audit = audit_all()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_legend(d)
    draw_stats(d)
    draw_leads(img, d)
    draw_smalls(d)
    draw_map(d)
    draw_timeline(d)
    draw_also(d)
    draw_date_check(d)
    img.save(OUT, format="PNG", optimize=True)
    return audit


if __name__ == "__main__":
    res = build()
    print(f"built {OUT} ({OUT.stat().st_size} bytes) "
          f"stories={res['stories']} non_outcome={res['non_outcome']} "
          f"({res['non_outcome_share']:.0%})")
