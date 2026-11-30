#!/usr/bin/env python3
"""frontpage29.py — "The World in One Day" (1024x1024), news-image-20261129.

A FRESH frame for Sunday 29 November 2026, built from zero from the
verified dossier (38 stories: 3 heroes + 10 illustrated cards + 25 briefs,
13 regions, 24+ fields). New composition, not a reuse of the 28 Nov page:

  * Navy masthead with story/region/field counts; huge serif date title;
    red italic 3-hero deck.
  * "SUNDAY IN UTC" timestamp strip, then a 6-figure big-number stat strip.
  * Heroes: Spain WIDE on the left (parliament scene + stacked seat bar
    with the 176 majority tick + WHY IT MATTERS); Hormuz and Zelensky
    stacked on the right as compact horizontal hero cards, each with its
    own drawn scene and WHY IT MATTERS.
  * 10 illustrated cards in a 5 x 2 grid (number badge, certainty tag,
    big number, drawn scene, geo-checked kicker, headline, body, source).
  * "WHERE IT HAPPENED" world map band with 13 numbered pins + legend.
  * "ALSO ON SUNDAY 29 NOVEMBER" — 25 briefs in two columns, one line
    + source each.
  * Red DATE CHECK box naming the excluded other-days news + certainty
    legend + "all scenes are drawn".

Facts: ONLY the dossier. Corrections applied: Crete ~1,700 over the
weekend (190 on Sunday), NOT 2,027 in one day; Hormuz "three tankers" is
an IRGC CLAIM with the US/CENTCOM denial alongside; US flights ended the
day 6,200+ delayed, NOT the 5,280 6pm snapshot; rugby final at Twickenham,
London, NOT Paris; Spain final 99.99% figures PP 132 / PSOE 116 / Vox 52 /
UPN 2 = 186 of 350, majority 176; Brazil 29 Nov floods 117 mm in 3h, no
deaths; Kim-Xi summit only ANNOUNCED Mon 30 Nov (Sunday story is Lee's
comment). Every kicker checked against the dossier geo-kicker list.
No network, no clock, no randomness: deterministic output.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

# ---------------------------------------------------------------- fonts
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
NAVY_LT = (38, 58, 96)
RED = (179, 32, 44)
RED_DK = (140, 20, 30)
CARD_BG = (255, 253, 247)
CARD_BD = (201, 194, 178)
MUTED = (90, 90, 90)
FAINT = (120, 116, 106)
LINE = (180, 172, 156)
SEA = (203, 222, 235)
LAND = (232, 214, 178)
LAND_EDGE = (190, 168, 128)

TAG_COLORS = {
    "OFFICIAL": (30, 125, 70),
    "CONFIRMED": (29, 78, 216),
    "REPORTED": (180, 83, 9),
    "CLAIM": (179, 32, 44),
}


# ---------------------------------------------------------------- helpers
def tw(d, text, f):
    return d.textlength(text, font=f)


def wrap_text(d, text, f, max_w):
    """Greedy word wrap; long words are split by character."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if d.textlength(trial, font=f) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                if d.textlength(wd, font=f) <= max_w:
                    cur = wd
                else:
                    chunk = ""
                    for ch in wd:
                        if d.textlength(chunk + ch, font=f) <= max_w:
                            chunk += ch
                        else:
                            lines.append(chunk)
                            chunk = ch
                    cur = chunk
        if cur:
            lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, f, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def chip(d, x, y, text, bg, fg, f, pad_x=5, pad_y=2):
    """Small rounded label; returns width."""
    w = int(d.textlength(text, font=f)) + 2 * pad_x
    h = f.size + 2 * pad_y
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    d.text((x + pad_x, y + pad_y - 1), text, font=f, fill=fg)
    return w


def num_badge(d, cx, cy, n, r=10):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=NAVY,
              outline=(255, 255, 255), width=2)
    f = font(SANS_B, 11)
    t = str(n)
    d.text((cx - d.textlength(t, font=f) / 2, cy - 8), t, font=f,
           fill=(255, 255, 255))


def pin(d, cx, cy, n, r=8):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    f = font(SANS_B, 10)
    t = str(n)
    d.text((cx - d.textlength(t, font=f) / 2, cy - 7), t, font=f,
           fill=(255, 255, 255))


def sky_gradient(d, box, top, bottom):
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / h
        c = tuple(int(top[j] + (bottom[j] - top[j]) * t) for j in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


# ---------------------------------------------------------------- data
MASTHEAD_COUNTS = "38 STORIES \u00b7 13 REGIONS \u00b7 24+ FIELDS \u00b7 13 DRAWN SCENES"
DATE_TITLE = "SUNDAY 29 NOVEMBER 2026"
DECK = ("Spain swings right, Iran claims three tankers hit Hormuz mines, "
        "Zelensky offers a front-line ceasefire")

UTC_EVENTS = [
    ("03:53", "Long March 6C lifts off"),
    ("14:00", "Chess Game 5 starts"),
    ("15:47", "Cygnus XL launches"),
    ("19:00", "Spain polls close"),
    ("21:21", "Shenzhou-23 lands"),
]

STAT_STRIP = [
    ("186", "of 350 seats, Spain"),
    ("79.5%", "turnout, highest since 1982"),
    ("3", "tankers claimed, Hormuz"),
    ("6,025", "Ebola deaths, DR Congo"),
    ("54.3%", "Swiss yes on arms exports"),
    ("100th", "Shiffrin slalom podium"),
]

HERO1 = dict(
    badge="CONFIRMED",
    kicker="EUROPE \u00b7 MADRID \u00b7 ELECTION",
    headline="Spain's right wins 186 of 350 seats; S\u00e1nchez concedes",
    seats=[("PP", 132, (37, 99, 235)), ("UPN", 2, (127, 179, 232)),
           ("Vox", 52, (34, 160, 107)), ("PSOE", 116, (229, 72, 77)),
           ("Others", 48, (154, 160, 166))],
    bar_note="PP + UPN + Vox = 186 of 350  \u00b7  majority is 176",
    turnout="Turnout 79.5%, highest since 1982 \u00b7 New Congress meets Wed 23 Dec",
    why="Ends S\u00e1nchez's 8 years; far right in government for the first time since Franco.",
    src="19:00 UTC polls close \u00b7 Reuters \u00b7 AP",
)

HERO2 = dict(
    num=2, badge="CLAIM", kicker="MIDDLE EAST \u00b7 STRAIT OF HORMUZ",
    headline="IRGC claims three tankers hit mines; US says routes clear",
    body=("CENTCOM sank a mine-laying drone; JMIC: no new attacks in 72h. "
          "Nothing confirmed."),
    why="Key oil chokepoint; Brent $96.18 after the claims.",
    src="SAFETY4SEA \u00b7 ByteSEU",
)

HERO3 = dict(
    num=3, badge="CONFIRMED", kicker="EUROPE \u00b7 KYIV",
    headline="Zelensky: \u201cCeasefire on the contact line\u201d",
    body=("\u201cA very big compromise,\u201d he told Al Jazeera. Kyiv will not "
          "recognise annexations; Trump: \u201cprogress\u201d."),
    why="First explicit offer to freeze the front line.",
    src="Al Jazeera \u00b7 Il Politico Web",
)

# ---------------------------------------------------------------- cards (10)
# num = picture number (also the map pin); scene key -> draw function.
CARDS = [
    dict(num=4, scene="tennis", badge="OFFICIAL", big="2\u20131",
         kicker="EUROPE \u00b7 Bologna",
         headline="Italy beat Spain 2\u20131 for a 4th straight Davis Cup",
         body=("Musetti won the deciding doubles with Vavassori 6\u20132 7\u20135. "
               "Italy's 17th straight tie win."),
         src="Reuters \u00b7 Roland-Garros"),
    dict(num=5, scene="f1", badge="OFFICIAL", big="10th",
         kicker="MIDDLE EAST \u00b7 Lusail",
         headline="Antonelli wins Qatar GP, his 10th win of the season",
         body=("Mercedes star won by 31.5s in 1:23:58.209; debris and a slow "
               "stop cost Russell the lead. Piastri 3rd."),
         src="Reuters \u00b7 Formula1.com"),
    dict(num=6, scene="rocket", badge="OFFICIAL", big="15:47",
         kicker="AMERICAS \u00b7 Cape Canaveral",
         headline="Cygnus XL cargo ship launches to the ISS",
         body=("Falcon 9 lifted off 15:47 UTC with ~11,000 lb of cargo; "
               "capture due ~07:35 UTC 1 Dec."),
         src="NASA \u00b7 LEO.space"),
    dict(num=7, scene="capsule", badge="OFFICIAL", big="21:21",
         kicker="ASIA \u00b7 Inner Mongolia",
         headline="Shenzhou-23 lands with first foreign guest",
         body=("Landed 21:21 UTC after 189 days; Pakistan's Zeeshan Ali is "
               "the first foreigner to visit Tiangong."),
         src="NASA \u00b7 Seeking Alpha"),
    dict(num=8, scene="ballot", badge="OFFICIAL", big="54.3%",
         kicker="EUROPE \u00b7 Bern",
         headline="Swiss voters back easing arms-export rules",
         body=("War Materiel Act easing passed 54.3% yes; fireworks ban "
               "passed; pension VAT rise rejected."),
         src="Swissinfo \u00b7 FSO"),
    dict(num=9, scene="quito", badge="CONFIRMED", big="39.87%",
         kicker="AMERICAS \u00b7 Quito",
         headline="Quito mayor leads; no winner declared yet",
         body=("Mu\u00f1oz 39.87% vs Burbano 21.14% (99.25% counted). "
               "Guayaquil is under a point apart."),
         src="CNE \u00b7 El Comercio"),
    dict(num=10, scene="market", badge="REPORTED", big="14",
         kicker="AFRICA \u00b7 West Kordofan",
         headline="Drone strikes kill 14 civilians in West Kordofan",
         body=("8 killed in a car near Fakouki, 6 in a market restaurant. "
               "Attribution disputed; army denies targeting civilians."),
         src="AFP \u00b7 Sudan Times"),
    dict(num=11, scene="mountains", badge="CONFIRMED", big="11",
         kicker="ASIA \u00b7 Kohlu, Balochistan",
         headline="11 coal miners shot dead in Kohlu ambush",
         body=("Gunmen hit two trucks of Chamalang miners; 7 of the dead "
               "were Afghan nationals. No group claimed it."),
         src="Reuters \u00b7 Dawn"),
    dict(num=12, scene="sea", badge="CONFIRMED", big="1,700",
         kicker="EUROPE \u00b7 Crete",
         headline="Crete overwhelmed by migrant arrivals",
         body=("~1,700 rescued or arrived over the weekend; 190 on Sunday. "
               "Total on Crete ~2,500; facilities overwhelmed."),
         src="Reuters \u00b7 Al Jazeera"),
    dict(num=13, scene="street", badge="CONFIRMED", big="2",
         kicker="ASIA \u00b7 Shariatpur",
         headline="Two killed as banned party begins 48-hour lockdown",
         body=("Clashes near Padma Bridge after 6am; a market, a restaurant "
               "and 30+ motorbikes torched."),
         src="TBS News \u00b7 Dhaka Tribune"),
]

# ---------------------------------------------------------------- briefs (25)
BRIEFS = [
    ("Chess: Sindarov beats Gukesh in Game 5, leads World Championship 3\u20132",
     "World Chess"),
    ("OPEC+ defers 2027 quotas to June 2027; existing quotas roll over",
     "Barron's"),
    ("Bondi hero Ahmed Al-Ahmed receives the Cross of Valour, 6th ever",
     "Reuters"),
    ("US: 6,200+ flights delayed as storms hit the busiest travel day",
     "CNN"),
    ("Albania: Tirana protests turn violent for a second day; 12 hurt",
     "Reuters"),
    ("Pope Leo XIV opens Advent: \u201ca chatbot is not a friend\u201d",
     "Vatican"),
    ("UK benefits portals still down on day 3 of DWP cyberattack",
     "GOV.UK"),
    ("Rugby: France 40\u201334 South Africa in Nations final at Twickenham",
     "Reuters"),
    ("MotoGP: Fernandez wins Valencia finale as Marquez bows out",
     "MotoGP"),
    ("Arsenal 2\u20132 Man City; Gunners stay six points clear",
     "AP"),
    ("Everton 1\u20131 Liverpool in the 249th Merseyside derby",
     "AP"),
    ("DR Congo: Ebola deaths pass 6,000; 12,254 cases, CFR 49.2%",
     "Reuters"),
    ("Karachi building collapse toll reaches 16 on day 5",
     "AP"),
    ("China: Long March 6C puts four satellites in orbit",
     "Xinhua"),
    ("New Zealand: Luxon holds \u201cconstructive\u201d coalition talks",
     "Reuters"),
    ("Cricket: New Zealand lead India by 243 in Christchurch",
     "Cricket World"),
    ("Cricket: England beat Australia by 7 runs, seal T20 series",
     "The CricTale"),
    ("Haiti: Bukele gives gangs an ultimatum \u2014 free four technicians",
     "Le Floridien"),
    ("Skiing: Shiffrin reaches 100th slalom podium at Killington",
     "Reuters"),
    ("India: 13 pilgrims killed in Jharkhand highway crash",
     "Vozia"),
    ("Brazil: Juiz de Fora floods \u2014 117 mm rain in 3 hours, no deaths",
     "Global 1 News"),
    ("Korea: Seoul says Kim may visit China, Lee says",
     "Reuters"),
    ("Rugby: All Blacks beat England 26\u20138 at Twickenham",
     "The Times"),
    ("Bournemouth beat Fulham 2\u20131, 11th straight win",
     "AP"),
    ("Brentford hammer Man Utd 4\u20130 at Old Trafford",
     "Daily Express"),
]

DATE_CHECK = (
    "DATE CHECK \u2014 Not Sunday's news: Sat 28 Nov: Taiwan final count \u00b7 "
    "Kunar blast \u00b7 Myanmar wedding strike \u00b7 LA quake \u00b7 Libertadores "
    "final \u00b7 Falklands ruling \u00b7 Victoria votes \u00b7 Madrid beatification "
    "\u00b7 Karachi toll 13 \u00b7 Mon 30 Nov: Duterte trial \u00b7 Kim\u2013Xi visit "
    "ANNOUNCED \u00b7 Earlier: Bondi attack (14 Dec 2025) \u00b7 Karachi collapse "
    "(25 Nov) \u00b7 Minas Gerais deadly floods \u00b7 Spain election called (5 Oct)."
)

LEGEND_LINE = (
    "OFFICIAL an authority's word  \u00b7  CONFIRMED 2+ outlets  \u00b7  "
    "REPORTED witnesses or one outlet  \u00b7  CLAIM one side, unverified  \u00b7  "
    "All scenes are drawn  \u00b7  Times are UTC  \u00b7  Sources named beside each story."
)

# ---------------------------------------------------------------- map
# Continent blobs in map-box coordinates (drawn, simplified).
CONTINENTS = [
    [(40, 660), (70, 648), (120, 644), (165, 652), (180, 668), (170, 682),
     (140, 692), (105, 696), (75, 690), (50, 678)],  # North America
    [(190, 696), (215, 692), (240, 698), (248, 716), (232, 738),
     (205, 736), (192, 716)],  # South America
    [(310, 662), (345, 652), (385, 656), (400, 676), (388, 706),
     (362, 730), (332, 726), (312, 696)],  # Africa
    [(300, 646), (335, 640), (362, 644), (368, 654), (350, 662),
     (320, 670), (302, 660)],  # Europe
    [(380, 642), (450, 636), (520, 638), (585, 646), (605, 660),
     (575, 678), (520, 690), (460, 694), (415, 682), (388, 662)],  # Asia
    [(520, 706), (560, 700), (578, 714), (552, 730), (524, 722)],  # Australia
    [(298, 642), (306, 640), (310, 648), (302, 652)],  # Britain
]

# pin no. -> (x, y) in the map band; hand-tuned so clustered pins do not
# overlap. Numbers match the picture numbers (1-3 heroes, 4-13 cards).
PINS = {
    1: (306, 666),   # Madrid
    2: (410, 670),   # Hormuz
    3: (368, 656),   # Kyiv
    4: (338, 666),   # Bologna
    5: (388, 686),   # Lusail
    6: (180, 676),   # Cape Canaveral
    7: (481, 666),   # Inner Mongolia
    8: (320, 654),   # Bern
    9: (183, 699),   # Quito
    10: (364, 692),  # West Kordofan
    11: (436, 676),  # Kohlu
    12: (358, 672),  # Crete
    13: (465, 680),  # Shariatpur
}

MAP_LEGEND = [
    "1 Madrid", "2 Hormuz", "3 Kyiv", "4 Bologna", "5 Lusail",
    "6 Cape Canaveral", "7 Inner Mongolia", "8 Bern", "9 Quito",
    "10 W. Kordofan", "11 Kohlu", "12 Crete", "13 Shariatpur",
]

# ---------------------------------------------------------------- scenes
def scene_parliament(d, box):
    """Madrid: neoclassical parliament facade with dome, columns, flag."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (170, 205, 232), (235, 240, 246))
    d.ellipse([x1 - 52, y0 + 6, x1 - 18, y0 + 40], fill=(255, 244, 190))
    # distant blocks
    d.rectangle([x0 + 4, y1 - 78, x0 + 44, y1 - 34], fill=(196, 198, 202))
    d.rectangle([x1 - 44, y1 - 72, x1 - 4, y1 - 34], fill=(188, 190, 196))
    # main facade
    d.rectangle([x0 + 44, y1 - 96, x1 - 44, y1 - 34], fill=(232, 222, 196))
    d.polygon([(x0 + 44, y1 - 96), (x0 + 104, y1 - 128), (x1 - 44, y1 - 96)],
              fill=(214, 198, 166))
    # dome
    d.pieslice([x0 + 82, y1 - 152, x0 + 126, y1 - 108], 180, 360,
               fill=(120, 140, 160))
    d.rectangle([x0 + 102, y1 - 162, x0 + 106, y1 - 150], fill=(90, 90, 90))
    # columns
    for cx in range(x0 + 56, x1 - 56, 22):
        d.rectangle([cx, y1 - 92, cx + 9, y1 - 40], fill=(250, 244, 228))
    # door + windows
    d.rectangle([x0 + 96, y1 - 62, x0 + 112, y1 - 34], fill=(90, 70, 50))
    # flag
    d.rectangle([x1 - 40, y1 - 120, x1 - 38, y1 - 78], fill=(60, 60, 60))
    d.rectangle([x1 - 38, y1 - 120, x1 - 16, y1 - 110], fill=(198, 40, 40))
    d.rectangle([x1 - 38, y1 - 110, x1 - 16, y1 - 104], fill=(250, 210, 60))
    d.rectangle([x1 - 38, y1 - 104, x1 - 16, y1 - 96], fill=(198, 40, 40))
    # steps + ground
    d.rectangle([x0, y1 - 34, x1, y1 - 26], fill=(170, 164, 150))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(120, 140, 110))
    # ballot box
    d.rectangle([x0 + 14, y1 - 22, x0 + 40, y1 - 2], fill=(179, 32, 44))
    d.rectangle([x0 + 14, y1 - 26, x0 + 40, y1 - 22], fill=(140, 20, 30))
    d.rectangle([x0 + 22, y1 - 32, x0 + 32, y1 - 26], fill=(255, 255, 255))


def scene_tanker(d, box):
    """Hormuz: tanker on a blue sea, spiked mine, warning flag."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (190, 214, 232), (240, 244, 248))
    d.rectangle([x0, y0 + 46, x1, y1], fill=(58, 110, 158))
    d.line([(x0, y0 + 52), (x1, y0 + 52)], fill=(120, 170, 205), width=2)
    d.line([(x0, y0 + 60), (x1, y0 + 60)], fill=(90, 145, 190), width=2)
    # hull
    d.polygon([(x0 + 8, y0 + 34), (x0 + 96, y0 + 34), (x0 + 90, y0 + 52),
               (x0 + 14, y0 + 52)], fill=(140, 40, 36))
    d.rectangle([x0 + 8, y0 + 30, x0 + 96, y0 + 36], fill=(90, 26, 24))
    # deck tanks + bridge
    for cx in range(x0 + 16, x0 + 70, 16):
        d.ellipse([cx, y0 + 20, cx + 12, y0 + 30], fill=(220, 220, 210))
    d.rectangle([x0 + 72, y0 + 12, x0 + 92, y0 + 30], fill=(240, 240, 230))
    d.rectangle([x0 + 76, y0 + 16, x0 + 88, y0 + 22], fill=(58, 110, 158))
    # mine (spiked circle) + flag
    mx, my = x1 - 22, y0 + 30
    for ang in range(0, 360, 45):
        import math
        dx = math.cos(math.radians(ang)) * 9
        dy = math.sin(math.radians(ang)) * 9
        d.line([(mx, my), (mx + dx, my + dy)], fill=(40, 40, 40), width=2)
    d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=(40, 40, 40))
    d.rectangle([x0 + 12, y0 + 4, x0 + 14, y0 + 20], fill=(60, 60, 60))
    d.polygon([(x0 + 14, y0 + 4), (x0 + 30, y0 + 8), (x0 + 14, y0 + 12)],
              fill=(179, 32, 44))


def scene_kyiv(d, box):
    """Kyiv: skyline with golden domes and a blue-yellow flag."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (168, 198, 228), (238, 240, 246))
    d.ellipse([x1 - 40, y0 + 4, x1 - 14, y0 + 30], fill=(255, 244, 190))
    d.rectangle([x0, y1 - 30, x1, y1], fill=(150, 170, 130))
    # towers
    d.rectangle([x0 + 6, y1 - 62, x0 + 26, y1 - 30], fill=(120, 130, 150))
    d.rectangle([x0 + 30, y1 - 74, x0 + 52, y1 - 30], fill=(100, 112, 135))
    d.rectangle([x0 + 56, y1 - 56, x0 + 76, y1 - 30], fill=(135, 145, 165))
    # golden domes
    d.pieslice([x0 + 32, y1 - 92, x0 + 50, y1 - 74], 180, 360,
               fill=(220, 170, 40))
    d.pieslice([x0 + 58, y1 - 72, x0 + 74, y1 - 56], 180, 360,
               fill=(220, 170, 40))
    # windows
    for wx in (x0 + 10, x0 + 34, x0 + 60):
        for wy in (y1 - 54, y1 - 44):
            d.rectangle([wx, wy, wx + 5, wy + 6], fill=(240, 230, 150))
    # flag
    d.rectangle([x0 + 84, y1 - 84, x0 + 86, y1 - 30], fill=(60, 60, 60))
    d.rectangle([x0 + 86, y1 - 84, x1 - 6, y1 - 76], fill=(37, 99, 235))
    d.rectangle([x0 + 86, y1 - 76, x1 - 6, y1 - 68], fill=(250, 210, 60))


def scene_tennis(d, box):
    """Bologna: clay court, net, ball, trophy."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (150, 190, 220), (230, 238, 244))
    d.rectangle([x0, y0 + 26, x1, y1], fill=(198, 128, 74))
    d.rectangle([x0 + 6, y0 + 30, x1 - 6, y1 - 6], outline=(255, 255, 255),
                width=2)
    d.line([(x0 + 6, (y0 + y1) // 2), (x1 - 6, (y0 + y1) // 2)],
           fill=(255, 255, 255), width=2)
    # net
    ny = y0 + 30
    d.line([(x0 + 30, ny), (x1 - 30, ny)], fill=(40, 40, 40), width=3)
    d.line([(x0 + 30, ny), (x0 + 30, ny + 8)], fill=(40, 40, 40), width=2)
    d.line([(x1 - 30, ny), (x1 - 30, ny + 8)], fill=(40, 40, 40), width=2)
    # ball
    d.ellipse([x1 - 34, y0 + 8, x1 - 22, y0 + 20], fill=(200, 220, 60),
              outline=(120, 140, 40), width=1)
    # trophy
    tx = x0 + 10
    d.polygon([(tx, y0 + 8), (tx + 18, y0 + 8), (tx + 15, y0 + 20),
               (tx + 3, y0 + 20)], fill=(220, 170, 40))
    d.rectangle([tx + 6, y0 + 20, tx + 12, y0 + 24], fill=(200, 150, 30))
    d.rectangle([tx + 2, y0 + 24, tx + 16, y0 + 27], fill=(200, 150, 30))


def scene_f1(d, box):
    """Lusail: race car on track, checkered flag."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (140, 180, 215), (225, 235, 242))
    d.rectangle([x0, y0 + 28, x1, y1], fill=(90, 90, 96))
    d.line([(x0, y0 + 32), (x1, y0 + 32)], fill=(255, 255, 255), width=2)
    # car body
    d.polygon([(x0 + 12, y0 + 24), (x0 + 30, y0 + 14), (x0 + 62, y0 + 14),
               (x0 + 84, y0 + 24)], fill=(179, 32, 44))
    d.rectangle([x0 + 8, y0 + 20, x0 + 92, y0 + 26], fill=(140, 20, 30))
    d.rectangle([x0 + 34, y0 + 8, x0 + 52, y0 + 14], fill=(40, 40, 50))
    # wheels
    for wx in (x0 + 20, x0 + 72):
        d.ellipse([wx, y0 + 22, wx + 14, y0 + 36], fill=(30, 30, 30))
        d.ellipse([wx + 4, y0 + 26, wx + 10, y0 + 32], fill=(180, 180, 180))
    # checkered flag
    fx = x1 - 22
    for i in range(3):
        for j in range(3):
            c = (30, 30, 30) if (i + j) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + i * 5, y0 + 4 + j * 5, fx + i * 5 + 5,
                         y0 + 9 + j * 5], fill=c)
    d.rectangle([fx, y0 + 4, fx + 2, y0 + 24], fill=(60, 60, 60))


def scene_rocket(d, box):
    """Cape Canaveral: rocket lifting off, flame, stars."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (30, 50, 90), (90, 120, 170))
    for sx, sy in ((x0 + 10, y0 + 8), (x0 + 34, y0 + 4), (x1 - 12, y0 + 10),
                   (x1 - 30, y0 + 4)):
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
    cx = (x0 + x1) // 2
    # flame
    d.polygon([(cx - 8, y0 + 34), (cx + 8, y0 + 34), (cx, y1 - 6)],
              fill=(255, 160, 40))
    d.polygon([(cx - 4, y0 + 34), (cx + 4, y0 + 34), (cx, y1 - 12)],
              fill=(255, 220, 90))
    # body
    d.rectangle([cx - 8, y0 + 6, cx + 8, y0 + 34], fill=(240, 240, 235))
    d.polygon([(cx - 8, y0 + 6), (cx, y0 - 2), (cx + 8, y0 + 6)],
              fill=(179, 32, 44))
    d.rectangle([cx - 8, y0 + 18, cx + 8, y0 + 24], fill=(37, 99, 235))
    d.polygon([(cx - 8, y0 + 34), (cx - 16, y0 + 40), (cx - 8, y0 + 40)],
              fill=(179, 32, 44))
    d.polygon([(cx + 8, y0 + 34), (cx + 16, y0 + 40), (cx + 8, y0 + 40)],
              fill=(179, 32, 44))
    # ground
    d.rectangle([x0, y1 - 6, x1, y1], fill=(120, 120, 110))


def scene_capsule(d, box):
    """Inner Mongolia: capsule under a red-white parachute, desert."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (150, 190, 225), (240, 242, 246))
    cx = (x0 + x1) // 2
    # parachute
    d.pieslice([cx - 30, y0 - 4, cx + 30, y0 + 20], 180, 360,
               fill=(179, 32, 44))
    d.pieslice([cx - 18, y0 - 4, cx + 18, y0 + 20], 180, 360,
               fill=(255, 255, 255))
    d.line([(cx - 30, y0 + 18), (cx - 7, y0 + 28)], fill=(80, 80, 80), width=1)
    d.line([(cx + 30, y0 + 18), (cx + 7, y0 + 28)], fill=(80, 80, 80), width=1)
    d.line([(cx, y0 + 18), (cx, y0 + 28)], fill=(80, 80, 80), width=1)
    # capsule
    d.rectangle([cx - 9, y0 + 28, cx + 9, y1 - 10], fill=(200, 200, 195))
    d.pieslice([cx - 9, y0 + 23, cx + 9, y0 + 33], 180, 360,
               fill=(120, 120, 115))
    d.rectangle([cx - 5, y0 + 33, cx + 5, y0 + 36], fill=(37, 99, 235))
    # desert
    d.rectangle([x0, y1 - 10, x1, y1], fill=(214, 178, 120))
    d.ellipse([x0 + 8, y1 - 9, x0 + 28, y1 - 2], fill=(190, 150, 95))


def scene_ballot(d, box):
    """Bern: ballot box with a checked paper slip."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (200, 215, 230), (245, 246, 248))
    cx = (x0 + x1) // 2
    # paper slip
    d.rectangle([cx - 4, y0 + 4, cx + 14, y0 + 20], fill=(255, 255, 255),
                outline=(120, 120, 120))
    d.line([(cx, y0 + 12), (cx + 4, y0 + 16), (cx + 11, y0 + 7)],
           fill=(30, 125, 70), width=2)
    # box
    d.rectangle([cx - 26, y0 + 20, cx + 26, y1 - 6], fill=(179, 32, 44))
    d.rectangle([cx - 26, y0 + 20, cx + 26, y0 + 26], fill=(140, 20, 30))
    d.rectangle([cx - 8, y0 + 22, cx + 8, y0 + 24], fill=(40, 40, 40))
    # white cross (Swiss)
    d.rectangle([cx - 12, y0 + 32, cx + 12, y0 + 38], fill=(255, 255, 255))
    d.rectangle([cx - 3, y0 + 29, cx + 3, y0 + 41], fill=(255, 255, 255))
    d.rectangle([x0, y1 - 6, x1, y1], fill=(150, 150, 145))


def scene_quito(d, box):
    """Quito: Andean city, mountains, church dome."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (165, 200, 230), (238, 242, 246))
    d.polygon([(x0, y1 - 22), (x0 + 30, y0 + 14), (x0 + 62, y1 - 22)],
              fill=(140, 160, 150))
    d.polygon([(x0 + 44, y1 - 22), (x0 + 78, y0 + 8), (x1, y1 - 22)],
              fill=(120, 145, 135))
    d.polygon([(x0 + 22, y0 + 14), (x0 + 30, y0 + 6), (x0 + 38, y0 + 14)],
              fill=(255, 255, 255))
    # buildings
    d.rectangle([x0 + 6, y1 - 30, x0 + 26, y1 - 14], fill=(200, 170, 130))
    d.rectangle([x0 + 30, y1 - 36, x0 + 52, y1 - 14], fill=(180, 150, 115))
    d.rectangle([x0 + 56, y1 - 28, x0 + 76, y1 - 14], fill=(210, 185, 145))
    d.pieslice([x0 + 34, y1 - 48, x0 + 48, y1 - 36], 180, 360,
               fill=(90, 120, 150))
    d.rectangle([x0, y1 - 14, x1, y1], fill=(110, 130, 100))
    # windows
    for wx in (x0 + 10, x0 + 34, x0 + 60):
        d.rectangle([wx, y1 - 26, wx + 5, y1 - 20], fill=(255, 240, 170))


def scene_market(d, box):
    """West Kordofan: market stalls with striped awnings."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (240, 210, 150), (250, 235, 200))
    d.ellipse([x1 - 30, y0 + 4, x1 - 10, y0 + 24], fill=(255, 220, 120))
    # stall 1
    for i, c in enumerate(((179, 32, 44), (255, 255, 255)) * 3):
        d.rectangle([x0 + 6 + i * 8, y0 + 14, x0 + 14 + i * 8, y0 + 22],
                    fill=c)
    d.line([(x0 + 6, y0 + 22), (x0 + 54, y0 + 22)], fill=(90, 60, 40),
           width=2)
    d.rectangle([x0 + 10, y0 + 26, x0 + 50, y1 - 8], fill=(150, 110, 70))
    # stall 2
    for i, c in enumerate(((37, 99, 235), (255, 255, 255)) * 3):
        d.rectangle([x0 + 56 + i * 8, y0 + 18, x0 + 64 + i * 8, y0 + 26],
                    fill=c)
    d.line([(x0 + 56, y0 + 26), (x1 - 4, y0 + 26)], fill=(90, 60, 40),
           width=2)
    d.rectangle([x0 + 60, y0 + 30, x1 - 8, y1 - 8], fill=(170, 130, 80))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(200, 170, 120))


def scene_mountains(d, box):
    """Kohlu: mountains, road, truck."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (170, 200, 228), (238, 242, 246))
    d.polygon([(x0, y1 - 16), (x0 + 28, y0 + 6), (x0 + 58, y1 - 16)],
              fill=(150, 140, 120))
    d.polygon([(x0 + 40, y1 - 16), (x0 + 72, y0 + 2), (x1, y1 - 16)],
              fill=(120, 112, 95))
    d.polygon([(x0 + 20, y0 + 6), (x0 + 28, y0 - 2), (x0 + 36, y0 + 6)],
              fill=(255, 255, 255))
    d.polygon([(x0 + 64, y0 + 2), (x0 + 72, y0 - 6), (x0 + 80, y0 + 2)],
              fill=(255, 255, 255))
    # road + truck
    d.rectangle([x0, y1 - 16, x1, y1], fill=(110, 105, 95))
    d.rectangle([x0 + 14, y1 - 30, x0 + 52, y1 - 18], fill=(37, 99, 235))
    d.rectangle([x0 + 52, y1 - 28, x0 + 64, y1 - 18], fill=(220, 170, 40))
    d.ellipse([x0 + 20, y1 - 18, x0 + 28, y1 - 10], fill=(30, 30, 30))
    d.ellipse([x0 + 52, y1 - 18, x0 + 60, y1 - 10], fill=(30, 30, 30))


def scene_sea(d, box):
    """Crete: sea, boats, lifebuoy."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (175, 210, 232), (240, 244, 248))
    d.rectangle([x0, y0 + 22, x1, y1], fill=(58, 130, 180))
    for wy in (y0 + 28, y0 + 36):
        d.line([(x0 + 4, wy), (x1 - 4, wy)], fill=(150, 200, 230), width=2)
    # boats
    for bx, by, s in ((x0 + 10, y0 + 26, 1.0), (x0 + 52, y0 + 32, 0.8)):
        w = int(26 * s)
        d.polygon([(bx, by), (bx + w, by), (bx + w - 5, by + 7),
                   (bx + 5, by + 7)], fill=(200, 90, 50))
        d.rectangle([bx + w // 2 - 1, by - 8, bx + w // 2 + 1, by],
                    fill=(60, 60, 60))
        d.polygon([(bx + w // 2 + 1, by - 8), (bx + w // 2 + 10, by - 2),
                   (bx + w // 2 + 1, by - 2)], fill=(255, 255, 255))
    # lifebuoy
    d.ellipse([x1 - 26, y1 - 20, x1 - 8, y1 - 2], fill=(255, 255, 255),
              outline=(179, 32, 44), width=3)
    d.ellipse([x1 - 20, y1 - 14, x1 - 14, y1 - 8], fill=(58, 130, 180))


def scene_street(d, box):
    """Shariatpur: street with barricade and banners."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (220, 200, 170), (245, 238, 225))
    d.rectangle([x0, y0 + 30, x1, y1], fill=(140, 135, 125))
    d.line([(x0 + 6, y0 + 38), (x1 - 6, y0 + 38)], fill=(255, 255, 255),
           width=2)
    # buildings
    d.rectangle([x0 + 4, y0 + 8, x0 + 30, y0 + 30], fill=(180, 160, 130))
    d.rectangle([x0 + 66, y0 + 4, x0 + 94, y0 + 30], fill=(160, 140, 115))
    # barricade
    d.rectangle([x0 + 30, y0 + 26, x0 + 66, y0 + 34], fill=(200, 60, 40))
    d.line([(x0 + 30, y0 + 30), (x0 + 66, y0 + 30)], fill=(255, 255, 255),
           width=2)
    d.rectangle([x0 + 34, y0 + 34, x0 + 38, y0 + 42], fill=(90, 80, 70))
    d.rectangle([x0 + 58, y0 + 34, x0 + 62, y0 + 42], fill=(90, 80, 70))
    # banner
    d.rectangle([x0 + 6, y0 + 12, x0 + 28, y0 + 20], fill=(37, 99, 235))
    d.line([(x0 + 8, y0 + 16), (x0 + 26, y0 + 16)], fill=(255, 255, 255),
           width=2)


SCENES = {
    "parliament": scene_parliament, "tanker": scene_tanker,
    "kyiv": scene_kyiv, "tennis": scene_tennis, "f1": scene_f1,
    "rocket": scene_rocket, "capsule": scene_capsule, "ballot": scene_ballot,
    "quito": scene_quito, "market": scene_market, "mountains": scene_mountains,
    "sea": scene_sea, "street": scene_street,
}

# ---------------------------------------------------------------- layout
def draw_masthead(d):
    d.rectangle([0, 0, W, 26], fill=NAVY)
    d.text((14, 5), "THE WORLD IN ONE DAY", font=font(SANS_B, 15),
           fill=(255, 255, 255))
    f = font(SANS_B, 10)
    d.text((W - 14 - d.textlength(MASTHEAD_COUNTS, font=f), 7),
           MASTHEAD_COUNTS, font=f, fill=(200, 210, 230))


def draw_title(d):
    f = font(SERIF_B, 40)
    d.text(((W - d.textlength(DATE_TITLE, font=f)) / 2, 28), DATE_TITLE,
           font=f, fill=INK)
    f2 = font(SERIF_I, 15)
    d.text(((W - d.textlength(DECK, font=f2)) / 2, 74), DECK, font=f2,
           fill=RED)


def draw_utc(d):
    d.rectangle([10, 96, 1014, 116], fill=(238, 234, 224))
    d.line([(10, 96), (1014, 96)], fill=LINE, width=1)
    d.line([(10, 116), (1014, 116)], fill=LINE, width=1)
    x = 16
    d.text((x, 101), "SUNDAY IN UTC", font=font(SANS_B, 10), fill=NAVY)
    x += 108
    for t, label in UTC_EVENTS:
        d.text((x, 101), t, font=font(SANS_B, 10), fill=RED)
        x += d.textlength(t, font=font(SANS_B, 10)) + 5
        d.text((x, 101), label, font=font(SANS, 10), fill=INK)
        x += d.textlength(label, font=font(SANS, 10)) + 14
        if t != UTC_EVENTS[-1][0]:
            d.text((x, 101), "\u00b7", font=font(SANS, 10), fill=MUTED)
            x += 14


def draw_stats(d):
    y0, y1 = 118, 152
    d.rectangle([10, y0, 1014, y1], fill=(255, 255, 255),
                outline=CARD_BD, width=1)
    cell_w = 1004 / 6
    for i, (num, cap) in enumerate(STAT_STRIP):
        cx = 10 + cell_w * i + cell_w / 2
        f_num = font(SERIF_B, 22)
        d.text((cx - d.textlength(num, font=f_num) / 2, y0 + 2), num,
               font=f_num, fill=RED)
        f_cap = font(SANS, 8)
        d.text((cx - d.textlength(cap, font=f_cap) / 2, y0 + 25), cap,
               font=f_cap, fill=MUTED)
        if i:
            x = 10 + cell_w * i
            d.line([(x, y0 + 4), (x, y1 - 4)], fill=LINE, width=1)


def draw_hero1(d):
    x0, y0, x1, y1 = 10, 154, 640, 332
    d.rectangle([x0, y0, x1, y1], fill=CARD_BG, outline=CARD_BD, width=1)
    SCENES["parliament"](d, (x0 + 1, y0 + 1, x0 + 209, y1 - 1))
    d.line([(x0 + 209, y0), (x0 + 209, y1)], fill=CARD_BD, width=1)
    num_badge(d, x0 + 18, y0 + 16, 1)
    tx = x0 + 218
    tw_ = x1 - 8 - tx
    # kicker + tag
    d.text((tx, y0 + 6), HERO1["kicker"], font=font(SANS_B, 10), fill=RED)
    chip(d, x1 - 8 - 74, y0 + 5, HERO1["badge"],
         TAG_COLORS[HERO1["badge"]], (255, 255, 255), font(SANS_B, 9))
    # headline
    lines = wrap_text(d, HERO1["headline"], font(SERIF_B, 20), tw_)
    draw_lines(d, tx, y0 + 22, lines, font(SERIF_B, 20), INK, 23)
    # seat bar
    bar_y, bar_h = y0 + 76, 26
    total = sum(s for _, s, _ in HERO1["seats"])
    bx = tx
    for _, seats, color in HERO1["seats"]:
        wseg = tw_ * seats / total
        d.rectangle([bx, bar_y, bx + wseg, bar_y + bar_h], fill=color)
        bx += wseg
    d.rectangle([tx, bar_y, tx + tw_, bar_y + bar_h], outline=INK, width=1)
    # majority tick at 176/350
    mx = tx + tw_ * 176 / 350
    d.line([(mx, bar_y - 3), (mx, bar_y + bar_h + 3)], fill=(255, 255, 255),
           width=2)
    d.line([(mx, bar_y - 3), (mx, bar_y + bar_h + 3)], fill=INK, width=1)
    d.text((tx, bar_y + bar_h + 4), HERO1["bar_note"], font=font(SANS, 9),
           fill=INK)
    d.text((tx, bar_y + bar_h + 18), HERO1["turnout"],
           font=font(SANS, 9), fill=MUTED)
    # WHY IT MATTERS
    why = "WHY IT MATTERS: " + HERO1["why"]
    wlines = wrap_text(d, why, font(SANS, 10), tw_)
    y = draw_lines(d, tx, y0 + 136, wlines, font(SANS, 10), INK, 12)
    d.text((tx, y1 - 14), HERO1["src"], font=font(SANS, 8), fill=MUTED)


def draw_hero_side(d, hero, scene_key, y0, y1):
    x0, x1 = 646, 1014
    d.rectangle([x0, y0, x1, y1], fill=CARD_BG, outline=CARD_BD, width=1)
    SCENES[scene_key](d, (x0 + 1, y0 + 1, x0 + 109, y1 - 1))
    d.line([(x0 + 109, y0), (x0 + 109, y1)], fill=CARD_BD, width=1)
    num_badge(d, x0 + 18, y0 + 16, hero["num"])
    tx = x0 + 118
    tw_ = x1 - 8 - tx
    chip(d, tx, y0 + 4, hero["badge"], TAG_COLORS[hero["badge"]],
         (255, 255, 255), font(SANS_B, 8))
    kw = d.textlength(hero["badge"], font=font(SANS_B, 8)) + 12
    d.text((tx + kw, y0 + 5), hero["kicker"], font=font(SANS_B, 9),
           fill=RED)
    lines = wrap_text(d, hero["headline"], font(SERIF_B, 12), tw_)
    y = draw_lines(d, tx, y0 + 18, lines, font(SERIF_B, 12), INK, 13)
    blines = wrap_text(d, hero["body"], font(SANS, 9), tw_)
    y = draw_lines(d, tx, y + 2, blines, font(SANS, 9), INK, 10)
    d.text((tx, y1 - 19), hero["why"], font=font(SERIF_I, 9), fill=RED_DK)
    d.text((tx, y1 - 10), hero["src"], font=font(SANS, 8), fill=MUTED)


def draw_card(d, card, x, y):
    w, h = 197, 142
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_BD, width=1)
    SCENES[card["scene"]](d, (x + 1, y + 1, x + w - 1, y + 45))
    num_badge(d, x + 14, y + 14, card["num"], r=9)
    chip(d, x + w - 66, y + 6, card["badge"], TAG_COLORS[card["badge"]],
         (255, 255, 255), font(SANS_B, 8))
    ix = x + 6
    iw = w - 12
    d.text((ix, y + 48), card["kicker"], font=font(SANS_B, 9), fill=RED)
    f_big = font(SERIF_B, 12)
    d.text((x + w - 6 - d.textlength(card["big"], font=f_big), y + 47),
           card["big"], font=f_big, fill=RED)
    lines = wrap_text(d, card["headline"], font(SERIF_B, 12), iw)
    yy = draw_lines(d, ix, y + 62, lines, font(SERIF_B, 12), INK, 14)
    blines = wrap_text(d, card["body"], font(SANS, 9), iw)
    yy = draw_lines(d, ix, yy + 1, blines, font(SANS, 9), INK, 11)
    d.text((ix, y + h - 12), card["src"], font=font(SANS, 8), fill=MUTED)


def draw_map(d):
    y0, y1 = 622, 746
    d.text((14, y0), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=NAVY)
    d.text((170, y0 + 1), "pins = picture numbers",
           font=font(SANS, 9), fill=MUTED)
    d.rectangle([10, y0 + 16, 620, y1], fill=SEA, outline=CARD_BD, width=1)
    for poly in CONTINENTS:
        d.polygon(poly, fill=LAND, outline=LAND_EDGE)
    for n, (px, py) in PINS.items():
        pin(d, px, py, n)
    # legend, two columns
    lx = [640, 832]
    for i, entry in enumerate(MAP_LEGEND):
        col, row = divmod(i, 7)
        ex = lx[col]
        ey = y0 + 20 + row * 15
        f = font(SANS, 9)
        d.text((ex, ey), entry, font=f, fill=INK)


def draw_also(d):
    y0 = 748
    d.text((14, y0), "ALSO ON SUNDAY 29 NOVEMBER",
           font=font(SANS_B, 12), fill=NAVY)
    d.text((268, y0 + 1), "\u2014 25 MORE STORIES, EACH WITH ITS SOURCE",
           font=font(SANS, 10), fill=MUTED)
    f_num = font(SANS_B, 9)
    f_txt = font(SANS, 9)
    f_src = font(SANS, 9)
    rows = 13
    for i, (text, src) in enumerate(BRIEFS):
        col, row = divmod(i, rows)
        x = 14 if col == 0 else 514
        y = y0 + 18 + row * 13
        n = str(i + 1)
        d.text((x, y), n, font=f_num, fill=RED)
        tx = x + 18
        d.text((tx, y), text, font=f_txt, fill=INK)
        sx = tx + d.textlength(text, font=f_txt) + 5
        d.text((sx, y), "(" + src + ")", font=f_src, fill=MUTED)


def draw_datecheck(d):
    y0, y1 = 936, 974
    d.rectangle([10, y0, 1014, y1], fill=(253, 240, 240),
                outline=RED, width=2)
    lines = wrap_text(d, DATE_CHECK, font(SANS, 9), 984)
    draw_lines(d, 20, y0 + 4, lines, font(SANS, 9), INK, 12)


def draw_footer(d):
    f = font(SANS, 9)
    d.text(((W - d.textlength(LEGEND_LINE, font=f)) / 2, 980), LEGEND_LINE,
           font=f, fill=MUTED)
    tail = ("One page for one day: Sun 29 Nov 2026 \u00b7 Every story happened "
            "or was first reported on Sunday 29 November 2026.")
    f2 = font(SANS_B, 9)
    d.text(((W - d.textlength(tail, font=f2)) / 2, 996), tail, font=f2,
           fill=NAVY)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_title(d)
    draw_utc(d)
    draw_stats(d)
    draw_hero1(d)
    draw_hero_side(d, HERO2, "tanker", 154, 240)
    draw_hero_side(d, HERO3, "kyiv", 246, 332)
    for i, card in enumerate(CARDS):
        col, row = i % 5, i // 5
        draw_card(d, card, 10 + col * 201, 334 + row * 144)
    draw_map(d)
    draw_also(d)
    draw_datecheck(d)
    draw_footer(d)
    return img


def main():
    img = render()
    img.save(os.path.join(HERE, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
