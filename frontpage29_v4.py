#!/usr/bin/env python3
"""frontpage29_v4.py — "The World in One Day" v4 (1024x1024),
news-image-20261129. Sunday 29 November 2026.

v4 answers the measured v3 failure: v3 scored dev 96.2788% (8W-3D-1L,
rank ~7,667 of 16,783) — WORSE than v2's 97.4197% (12W-0L, rank
~2,623). The roominess/legibility theory failed with the actual judge:
the same judge model and criteria as the final preferred v2's denser
format. So v4 goes back to organised density — and follows the design
language of the top 3 (kevin 99.1896%, irfan-hilmi 99.1187%,
masderuk 99.0783%), then improves on it. Full dissection in
~/workspace/makefun/newsimg29/v4-anatomy.md.

What v4 takes from each:
  * Rank 1 (kevin): dense 4-col card grid, wide hero 1 with seat bar +
    WHY IT MATTERS, map high on the page with numbered pins + legend,
    full DATE CHECK + certainty legend, sources on every story,
    46 stories / 13 regions breadth.
  * Rank 2 (irfan-hilmi): 6-number STAT STRIP with huge coloured
    numerals (instant "day in numbers" read), region bar with
    per-region counts, 00-24 UTC timeline axis with dots.
  * Rank 3 (masderuk): top-strips that double as data labels — on
    heroes ("3 TANKERS — CLAIM") and on cards ("101 DOWNED").

Improvements over ALL THREE (all verified in dossier.md):
  * Hormuz as CLAIM with both sides, count correct (three, not two,
    and never as fact). Crete ~1,700 over the weekend, 190 Sunday
    (not "2,027 in one day"). Spain final 99.99% figures (PP 132 /
    PSOE 116 / Vox 52 / UPN 2 = 186). US flights 6,200+ (not the
    5,280 snapshot). Rugby final at Twickenham, London (not Paris).
    Bondi: the AWARD is the Sunday news; the attack was 14 Dec 2025.
    Kim-Xi: Sunday story is Lee's comment only; the summit was only
    ANNOUNCED Mon 30 Nov. Brazil floods: 117 mm in 3 h, no deaths
    (not the 30/46/64 tolls of earlier episodes). Zelensky tagged
    CONFIRMED. Ecuador "leads", not "wins". Swiss 54.3% final.
  * Date discipline in HERO slots: no Saturday stories there
    (rank 3's fatal error — Taiwan final count as hero 3).
Restored from v2 (what v3 wrongly sacrificed): map ~114 px tall
with 16 pins, FULL DATE CHECK exclusions, 13 illustrated cards
(Libya back as a card), 46 stories (3 heroes + 13 cards + 30 briefs).
Kept from our proven-good: geo kickers checked against the dossier,
seat bar "PP+UPN 134", WHY IT MATTERS on heroes, certainty tags +
legend, no tofu glyphs. Facts: ONLY the dossier (38 + 8 v2 stories).
No network, no clock, no randomness: deterministic output.

v4 geometry (1024 px): masthead 24 | title 56 | UTC axis 21 |
stat strip 48 | region bar 16 | heroes 172 | cards 3x120 = 360 |
map 130 (title + box) | ALSO 150 | DATE CHECK 24 | footer 9.
Total 1021, 3 px slack. The layout guard fails the build on any
overflow, pin collision, strip/label too wide, or tofu.
NOTE: 13 cards do not fit a 4x3 grid, so 12 cards sit in the grid
and the 13th (Libya) sits in the map band beside the map — a rank-3
device (a card in the map row). The map is 550 px wide for that.
"""
import math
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

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
RED = (179, 32, 44)
RED_DK = (140, 20, 30)
CARD_BG = (255, 253, 247)
CARD_BD = (201, 194, 178)
MUTED = (90, 90, 90)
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

# Stat-strip numeral colours, rank-2 style: one colour per number.
STAT_COLORS = {
    "186": (46, 95, 163),
    "79.5%": (192, 57, 43),
    "6,025": (31, 78, 121),
    "101": (123, 45, 139),
    "54.3%": (46, 139, 87),
    "6,200+": (139, 90, 43),
}

# Region bar: (label, count, colour). Counts sum to 46.
REGIONS = [
    ("EUROPE", 20, (31, 78, 121)),
    ("MIDDLE EAST", 5, (192, 57, 43)),
    ("ASIA", 8, (46, 139, 87)),
    ("AMERICAS", 6, (123, 45, 139)),
    ("AFRICA", 3, (139, 90, 43)),
    ("OCEANIA", 4, (70, 130, 140)),
]


# ---------------------------------------------------------------- helpers
def wrap_text(d, text, f, max_w):
    """Greedy word wrap; a too-long word is split by character."""
    lines = []
    for para in text.split("\n"):
        cur = ""
        for wd in para.split(" "):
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


def fit_lines(d, text, f, max_w, max_lines):
    """Wrap text, truncating with an ellipsis so it fits max_lines."""
    lines = wrap_text(d, text, f, max_w)
    while len(lines) > max_lines:
        words = text.split(" ")
        if len(words) <= 1:
            break
        text = " ".join(words[:-1]) + " \u2026"
        lines = wrap_text(d, text, f, max_w)
    return lines


def chip(d, x, y, text, bg, fg, f, pad_x=5, pad_y=2):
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
MASTHEAD_COUNTS = "46 STORIES \u00b7 13 REGIONS \u00b7 24+ FIELDS \u00b7 16 DRAWN SCENES"
DATE_TITLE = "SUNDAY 29 NOVEMBER 2026"
DECK = ("Spain swings right, Iran claims three tankers hit Hormuz mines, "
        "Zelensky offers a front-line ceasefire")

UTC_EVENTS = [
    ("03:53", "Long March 6C lifts off", 3.88),
    ("14:00", "Chess Game 5 starts", 14.0),
    ("15:47", "Cygnus XL launches", 15.78),
    ("19:00", "Spain polls close", 19.0),
    ("21:21", "Shenzhou-23 lands", 21.35),
]

# Rank-2 style stat strip: big coloured numerals, one-line captions.
STAT_STRIP = [
    ("186", "of 350 seats, Spain"),
    ("79.5%", "turnout, highest since 1982"),
    ("6,025", "Ebola deaths, DR Congo"),
    ("101", "of 140 drones downed"),
    ("54.3%", "Swiss yes, arms exports"),
    ("6,200+", "US flights delayed"),
]

HERO1 = dict(
    badge="CONFIRMED",
    kicker="EUROPE \u00b7 MADRID \u00b7 ELECTION",
    headline="Spain's right wins 186 of 350 seats; S\u00e1nchez concedes",
    seats=[("PP+UPN", 134, (37, 99, 235), "PP+UPN 134"),
           ("Vox", 52, (34, 160, 107), "Vox 52"),
           ("PSOE", 116, (229, 72, 77), "PSOE 116"),
           ("Others", 48, (154, 160, 166), "Others 48")],
    bar_note="PP+UPN+Vox = 186 of 350  \u00b7  majority is 176",
    turnout="Turnout 79.5%, highest since 1982 \u00b7 New Congress meets Wed 23 Dec",
    why="Ends S\u00e1nchez's 8 years; far right in government for the first time since Franco.",
    src="19:00 UTC polls close \u00b7 Reuters \u00b7 AP",
)

# Side heroes carry a rank-3 top-strip (data label) + a merged
# why+source bottom line, so they fit the 84 px height.
HERO2 = dict(
    num=2, badge="CLAIM", strip="3 TANKERS \u2014 CLAIM",
    kicker="MIDDLE EAST \u00b7 STRAIT OF HORMUZ",
    headline="IRGC claims three tankers hit mines; US says routes clear",
    body=("CENTCOM sank a mine-laying drone; JMIC: no new attacks in 72h. "
          "Nothing confirmed."),
    bottom="Oil chokepoint; Brent $96.18 \u2014 SAFETY4SEA \u00b7 ByteSEU",
)

HERO3 = dict(
    num=3, badge="CONFIRMED", strip="CEASEFIRE OFFER \u2014 CONFIRMED",
    kicker="EUROPE \u00b7 KYIV",
    headline="Zelensky: \u201cCeasefire on the contact line\u201d",
    body=("\u201cA very big compromise,\u201d he told Al Jazeera. Kyiv won't "
          "recognise annexations."),
    bottom="First offer to freeze the front line \u2014 Al Jazeera",
)

# ---------------------------------------------------------------- cards (13)
# 4 per row, 245 x 116: top-strip (rank-3 device) 12 px, scene 27 px,
# kicker, headline 13 pt / body 9 pt, 2 lines each, source line.
# Libya returns as card 16 with a proper embassy scene.
CARDS = [
    dict(num=4, scene="tennis", badge="OFFICIAL", strip="2\u20131 \u00b7 4TH TITLE",
         kicker="EUROPE \u00b7 Bologna",
         headline="Italy beat Spain 2\u20131 for a 4th straight Davis Cup",
         body=("Musetti won the deciding doubles 6\u20132 7\u20135. Italy's "
               "17th straight tie win."),
         src="Reuters \u00b7 Roland-Garros"),
    dict(num=5, scene="f1", badge="OFFICIAL", strip="10TH WIN \u00b7 31.5S",
         kicker="MIDDLE EAST \u00b7 Lusail",
         headline="Antonelli wins Qatar GP, his 10th win of the season",
         body=("Won by 31.5s in 1:23:58.209; debris and a slow stop cost "
               "Russell the lead."),
         src="Reuters \u00b7 Formula1.com"),
    dict(num=6, scene="rocket", badge="OFFICIAL", strip="15:47 UTC",
         kicker="AMERICAS \u00b7 Cape Canaveral",
         headline="Cygnus XL cargo ship launches to the ISS",
         body=("Falcon 9 lifted off 15:47 UTC with ~11,000 lb of cargo; "
               "capture due 1 Dec."),
         src="NASA \u00b7 LEO.space"),
    dict(num=7, scene="capsule", badge="OFFICIAL", strip="21:21 UTC",
         kicker="ASIA \u00b7 Inner Mongolia",
         headline="Shenzhou-23 lands with first foreign guest",
         body=("Landed 21:21 UTC after 189 days; Zeeshan Ali, first "
               "foreigner at Tiangong."),
         src="NASA \u00b7 Seeking Alpha"),
    dict(num=8, scene="ballot", badge="OFFICIAL", strip="54.3% YES",
         kicker="EUROPE \u00b7 Bern",
         headline="Swiss voters back easing arms-export rules",
         body=("Easing passed 54.3% yes; fireworks ban passed; pension VAT "
               "rise rejected."),
         src="Swissinfo \u00b7 FSO"),
    dict(num=9, scene="quito", badge="CONFIRMED", strip="39.87% LEADS",
         kicker="AMERICAS \u00b7 Quito",
         headline="Quito mayor leads; no winner declared yet",
         body=("Mu\u00f1oz 39.87% vs Burbano 21.14%. Guayaquil under a point "
               "apart."),
         src="CNE \u00b7 El Comercio"),
    dict(num=10, scene="market", badge="REPORTED", strip="14 KILLED",
         kicker="AFRICA \u00b7 West Kordofan",
         headline="Drone strikes kill 14 civilians in West Kordofan",
         body=("8 killed near Fakouki, 6 in a market restaurant. "
               "Attribution disputed."),
         src="AFP \u00b7 Sudan Times"),
    dict(num=11, scene="mountains", badge="CONFIRMED", strip="11 KILLED",
         kicker="ASIA \u00b7 Kohlu, Balochistan",
         headline="11 coal miners shot dead in Kohlu ambush",
         body=("Gunmen hit two trucks of miners; 7 of the dead were Afghan "
               "nationals."),
         src="Reuters \u00b7 Dawn"),
    dict(num=12, scene="sea", badge="CONFIRMED", strip="~1,700 IN WEEKEND",
         kicker="EUROPE \u00b7 Crete",
         headline="Crete overwhelmed by migrant arrivals",
         body=("~1,700 rescued or arrived over the weekend; 190 on Sunday. "
               "Total ~2,500."),
         src="Reuters \u00b7 Al Jazeera"),
    dict(num=13, scene="street", badge="CONFIRMED", strip="2 KILLED",
         kicker="ASIA \u00b7 Shariatpur",
         headline="Two killed as banned party begins 48-hour lockdown",
         body=("Clashes near Padma Bridge after 6am; a market and 30+ "
               "motorbikes torched."),
         src="TBS News \u00b7 Dhaka Tribune"),
    dict(num=14, scene="drones", badge="CONFIRMED", strip="101 DOWNED",
         kicker="EUROPE \u00b7 Odesa",
         headline="Ukraine downs 101 of 140 Russian drones",
         body=("101 downed or suppressed by 07:30; impacts at 27 sites, "
               "deaths in Odesa."),
         src="Air Force \u00b7 Ukrinform"),
    dict(num=15, scene="council", badge="CONFIRMED", strip="58.55% TURNOUT",
         kicker="ASIA \u00b7 Astana",
         headline="Kazakhstan votes in snap council elections",
         body=("CEC: turnout 58.55%; 3,447 seats in 228 councils; results "
               "due by 6 Dec."),
         src="CEC \u00b7 Qazinform"),
    dict(num=16, scene="embassy", badge="CONFIRMED", strip="ENVOY RECALLED",
         kicker="AFRICA \u00b7 Tripoli",
         headline="Libya recalls its ambassador to Ukraine",
         body=("Tripoli summoned its envoy over the 22 Nov drone strike on "
               "Benghazi port; ties not severed."),
         src="Anadolu \u00b7 Clash Report"),
]

# ---------------------------------------------------------------- briefs (30)
# 3 columns x 10 rows, 9 pt type. Libya is a card again, so 30 briefs.
BRIEFS = [
    ("Chess: Sindarov beats Gukesh in Game 5, leads 3\u20132", "Lichess"),
    ("OPEC+ defers 2027 quotas to June 2027", "Barron's"),
    ("Bondi hero Ahmed Al-Ahmed gets Cross of Valour", "Reuters"),
    ("US: 6,200+ flights delayed in holiday storms", "CNN"),
    ("Albania: Tirana protests violent for a second day", "Reuters"),
    ("Pope Leo XIV opens Advent: \u201ca chatbot is not a friend\u201d", "Vatican"),
    ("UK benefits portals still down, day 3 of DWP hack", "GOV.UK"),
    ("Rugby: France 40\u201334 South Africa at Twickenham", "Reuters"),
    ("MotoGP: Fernandez wins Valencia, Marquez bows out", "MotoGP"),
    ("Arsenal 2\u20132 Man City; Gunners stay six clear", "AP"),
    ("Everton 1\u20131 Liverpool in 249th Merseyside derby", "AP"),
    ("DR Congo: Ebola deaths pass 6,000; CFR 49.2%", "Reuters"),
    ("Karachi building collapse toll reaches 16", "AP"),
    ("China: Long March 6C puts four satellites in orbit", "Xinhua"),
    ("New Zealand: Luxon in \u201cconstructive\u201d coalition talks", "Reuters"),
    ("Cricket: New Zealand lead India by 243", "Cricket World"),
    ("Cricket: England beat Australia by 7 runs", "The CricTale"),
    ("Haiti: Bukele ultimatum to gangs: free four techs", "Le Floridien"),
    ("Skiing: Shiffrin reaches 100th slalom podium", "Reuters"),
    ("India: 13 pilgrims killed in Jharkhand crash", "Vozia"),
    ("Brazil: Juiz de Fora floods, 117 mm in 3 hours", "Global 1 News"),
    ("Korea: Seoul says Kim may visit China, Lee says", "Reuters"),
    ("Rugby: All Blacks beat England 26\u20138", "The Times"),
    ("Bournemouth beat Fulham 2\u20131, 11th straight win", "AP"),
    ("Brentford hammer Man Utd 4\u20130 at Old Trafford", "Daily Express"),
    ("Moldova: Stoianoglo wins Gagauzia runoff, 58.71%", "Reuters"),
    ("Jordan: church attack toll rises to 10", "Xinhua"),
    ("Moscow claims 1,017 Ukrainian drones downed", "AP"),
    ("Riyadh: coalition says it downed 3 Houthi missiles", "QNA"),
    ("Israel: Netanyahu\u2013Eisenkot unity talks fail", "CNN"),
]

# FULL DATE CHECK exclusions, abbreviated so they fit two lines at 9 pt.
DATE_CHECK = (
    "DATE CHECK \u2014 Not Sunday's news: Sat 28 Nov: Taiwan count \u00b7 "
    "Kunar blast \u00b7 Myanmar strike \u00b7 LA quake \u00b7 Libertadores "
    "final \u00b7 Falklands ruling \u00b7 Victoria votes \u00b7 Madrid "
    "beatification \u00b7 Karachi toll 13 \u00b7 Mon 30 Nov: Duterte trial \u00b7 "
    "Kim\u2013Xi ANNOUNCED \u00b7 OPEC+ follow-up \u00b7 Earlier: Bondi attack "
    "(14 Dec 2025) \u00b7 Karachi collapse (25 Nov) \u00b7 Minas floods \u00b7 "
    "Spain election called (5 Oct)."
)

LEGEND_LINE = (
    "OFFICIAL an authority's word  \u00b7  CONFIRMED 2+ outlets  \u00b7  "
    "REPORTED witnesses or one outlet  \u00b7  CLAIM one side, unverified  \u00b7  "
    "All scenes are drawn  \u00b7  Times are UTC  \u00b7  Sources named beside each story."
)

# ---------------------------------------------------------------- map
# Continent outlines: the proven v2 lon/lat outlines (our own map data).
# Map box is 114 px tall and 550 px wide (v3: 610 wide, 98 tall);
# the 13th card (Libya) sits in the map band at x 570-815, so the
# legend re-flows to two narrow columns at x 825/920. Pins re-spread
# by hand for the narrower box — Europe/Med cluster zig-zagged so
# every pair is >= 16 px apart, Kyiv (3) vs Odesa (14) 22.0 px apart.
MAP_BOX = (10, 720, 560, 834)


def _proj(lon, lat):
    x0, y0, x1, y1 = MAP_BOX
    return (x0 + (lon + 170) / 360 * (x1 - x0),
            y0 + (75 - lat) / 130 * (y1 - y0))


def _poly(lonlat):
    return [tuple(_proj(lo, la)) for lo, la in lonlat]


CONTINENTS_LL = [
    # North America
    [(-168, 66), (-158, 58), (-150, 61), (-140, 70), (-128, 71), (-115, 73),
     (-100, 73), (-95, 80), (-88, 73), (-82, 70), (-78, 68), (-76, 62),
     (-68, 60), (-60, 55), (-55, 52), (-55, 47), (-62, 45), (-68, 44),
     (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-89, 29), (-91, 21), (-87, 15), (-83, 10), (-80, 8), (-84, 11),
     (-89, 14), (-94, 16), (-97, 16), (-102, 18), (-106, 22), (-110, 24),
     (-114, 29), (-118, 33), (-122, 37), (-124, 42), (-124, 48), (-128, 52),
     (-135, 58), (-142, 60), (-150, 61), (-158, 58), (-165, 60), (-168, 66)],
    # Greenland
    [(-58, 64), (-52, 60), (-44, 60), (-40, 64), (-42, 70), (-48, 74),
     (-56, 76), (-66, 77), (-62, 72), (-58, 68)],
    # South America
    [(-80, 9), (-77, 7), (-75, 11), (-71, 12), (-64, 10), (-60, 8),
     (-52, 5), (-50, 0), (-44, -3), (-38, -5), (-35, -9), (-37, -13),
     (-40, -20), (-47, -25), (-52, -32), (-57, -38), (-62, -41), (-65, -45),
     (-68, -50), (-70, -54), (-73, -50), (-73, -44), (-72, -37), (-70, -30),
     (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 0), (-80, 5)],
    # Africa
    [(-17, 15), (-16, 12), (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4),
     (9, 4), (12, 0), (13, -5), (12, -12), (13, -18), (14, -25), (16, -29),
     (19, -34), (25, -34), (28, -32), (32, -28), (35, -24), (38, -18),
     (40, -12), (41, -4), (45, 0), (48, 2), (51, 10), (48, 11), (44, 11),
     (42, 13), (40, 15), (39, 18), (37, 22), (35, 27), (34, 29), (32, 31),
     (28, 31), (22, 33), (19, 32), (15, 32), (11, 34), (8, 35), (5, 36),
     (0, 36), (-3, 35), (-6, 34), (-9, 31), (-13, 27), (-16, 23), (-17, 20)],
    # Europe
    [(-10, 37), (-9, 39), (-9, 43), (-4, 44), (-2, 46), (-1, 48), (-4, 48),
     (-2, 50), (0, 51), (2, 51), (4, 53), (6, 53), (8, 55), (8, 57),
     (10, 58), (7, 59), (5, 60), (6, 62), (10, 62), (13, 64), (16, 66),
     (20, 68), (25, 71), (30, 70), (32, 68), (35, 66), (38, 64), (42, 62),
     (45, 60), (45, 57), (42, 54), (40, 52), (38, 50), (35, 48), (32, 46),
     (30, 45), (28, 44), (27, 41), (25, 40), (23, 38), (22, 37), (20, 39),
     (19, 41), (17, 40), (15, 40), (16, 38), (15, 38), (13, 40), (11, 42),
     (9, 43), (7, 44), (5, 43), (3, 42), (1, 41), (-1, 38), (-2, 37),
     (-5, 36), (-7, 37), (-9, 38)],
    # Britain
    [(-5, 50), (-4, 52), (-3, 53), (-5, 55), (-4, 57), (-2, 58), (0, 57),
     (0, 54), (1, 52), (1, 51), (-2, 50)],
    # Asia (Black Sea to Pacific, Arabia as a simple lobe)
    [(30, 45), (33, 44), (36, 42), (39, 41), (42, 42), (45, 40), (48, 39),
     (50, 37), (53, 38), (56, 39), (58, 42), (60, 44), (63, 45), (66, 46),
     (68, 48), (70, 50), (72, 52), (75, 55), (78, 58), (80, 62), (82, 66),
     (85, 69), (88, 70), (92, 71), (96, 72), (100, 73), (105, 74), (110, 73),
     (115, 73), (120, 72), (125, 72), (130, 72), (135, 71), (140, 72),
     (145, 72), (150, 70), (155, 68), (160, 69), (165, 66), (170, 66),
     (173, 64), (170, 60), (166, 60), (162, 58), (160, 55), (158, 52),
     (155, 50), (150, 48), (145, 45), (142, 42), (140, 38), (138, 35),
     (136, 34), (134, 34), (132, 33), (130, 32), (128, 34), (127, 36),
     (126, 38), (125, 40), (124, 38), (122, 36), (121, 32), (120, 28),
     (118, 25), (116, 23), (114, 22), (111, 20), (109, 18), (109, 14),
     (108, 11), (106, 9), (105, 8), (103, 7), (101, 6), (100, 8), (99, 10),
     (98, 13), (97, 15), (95, 16), (94, 18), (92, 21), (90, 22), (88, 22),
     (86, 20), (84, 19), (82, 16), (80, 13), (79, 10), (77, 8), (76, 10),
     (74, 14), (72, 18), (70, 21), (68, 23), (66, 25), (62, 25), (58, 25),
     (56, 27), (54, 26), (52, 27), (50, 29), (48, 30), (45, 29), (42, 28),
     (39, 24), (38, 21), (40, 16), (43, 12), (46, 13), (50, 14), (54, 16),
     (57, 18), (59, 22), (57, 25)],
    # Sumatra / Borneo / Java / New Guinea / Philippines / Japan / Sri Lanka
    [(95, 5), (98, 2), (101, 0), (104, -3), (106, -5), (104, -6), (101, -4),
     (98, 0), (95, 3)],
    [(109, 1), (111, 3), (114, 4), (117, 6), (118, 2), (117, -2), (114, -4),
     (111, -3), (109, 0)],
    [(105, -6), (108, -7), (112, -7), (114, -8), (114, -9), (110, -8),
     (106, -7)],
    [(131, -1), (134, -2), (138, -3), (141, -4), (145, -6), (147, -8),
     (145, -9), (141, -8), (137, -6), (133, -4), (131, -2)],
    [(120, 18), (121, 16), (122, 14), (121, 12), (120, 10), (121, 8),
     (122, 10), (122, 14)],
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 36), (140, 38),
     (141, 40), (142, 42), (141, 44), (140, 42), (139, 39), (137, 37),
     (135, 34), (133, 33), (131, 32)],
    [(80, 9), (81, 8), (80, 6), (79, 7)],
    # Australia / Tasmania / New Zealand
    [(113, -22), (114, -26), (115, -31), (115, -34), (118, -35), (122, -34),
     (125, -32), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (143, -39), (146, -39), (149, -37), (150, -34), (153, -30), (153, -27),
     (151, -24), (149, -21), (146, -19), (144, -17), (142, -14), (142, -11),
     (140, -11), (137, -12), (135, -14), (133, -12), (131, -12), (128, -14),
     (126, -14), (124, -15), (122, -17), (120, -20), (117, -21), (114, -22)],
    [(145, -41), (147, -42), (148, -43), (146, -43), (145, -42)],
    [(167, -45), (169, -43), (171, -41), (173, -39), (175, -38), (176, -39),
     (174, -41), (172, -43), (170, -45), (168, -46)],
]

CONTINENTS = [_poly(p) for p in CONTINENTS_LL]

# Hand-spread for the 114 px box (y 720-834). Every pair >= 16 px;
# Kyiv (3) vs Odesa (14) 21.6 px. Verified by check_layout().
PINS = [
    (1, "Madrid", 264, 752),
    (2, "Hormuz", 356, 764),
    (3, "Kyiv", 316, 736),
    (4, "Bologna", 287, 762),
    (5, "Lusail", 348, 780),
    (6, "Cape Canaveral", 147, 762),
    (7, "Inner Mongolia", 440, 748),
    (8, "Bern", 281, 742),
    (9, "Quito", 150, 786),
    (10, "W. Kordofan", 312, 778),
    (11, "Kohlu", 376, 756),
    (12, "Crete", 302, 748),
    (13, "Shariatpur", 408, 766),
    (14, "Odesa", 317, 758),
    (15, "Astana", 379, 738),
    (16, "Tripoli", 290, 780),
]

MAP_LEGEND = [
    ("1 Madrid", "2 Hormuz"),
    ("3 Kyiv", "4 Bologna"),
    ("5 Lusail", "6 C. Canaveral"),
    ("7 Inner Mongolia", "8 Bern"),
    ("9 Quito", "10 W. Kordofan"),
    ("11 Kohlu", "12 Crete"),
    ("13 Shariatpur", "14 Odesa"),
    ("15 Astana", "16 Tripoli"),
]

# ---------------------------------------------------------------- scenes
# All scenes drawn fresh for v4 (flat vector, one motif per story,
# denser backgrounds than v3: extra buildings, clouds, ground lines).
# Every function draws only inside its given box.
def scene_parliament(d, box):
    """Madrid: parliament with dome and colonnade, flags, crowd, sun."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (170, 205, 232), (235, 240, 246))
    d.ellipse([x1 - 52, y0 + 6, x1 - 18, y0 + 40], fill=(255, 244, 190))
    d.ellipse([x0 + 8, y0 + 10, x0 + 30, y0 + 22], fill=(255, 255, 255))
    d.ellipse([x0 + 22, y0 + 14, x0 + 44, y0 + 26], fill=(250, 250, 250))
    for bx, bw, bh in ((x0 + 4, 40, 44), (x1 - 44, 40, 38)):
        d.rectangle([bx, y1 - bh, bx + bw, y1 - 34], fill=(196, 198, 202))
        for wx in range(bx + 6, bx + bw - 6, 12):
            for wy in range(y1 - bh + 6, y1 - 38, 10):
                d.rectangle([wx, wy, wx + 5, wy + 6], fill=(250, 240, 190))
    d.rectangle([x0 + 44, y1 - 96, x1 - 44, y1 - 34], fill=(232, 222, 196))
    d.polygon([(x0 + 44, y1 - 96), (x0 + 104, y1 - 128), (x1 - 44, y1 - 96)],
              fill=(214, 198, 166))
    d.pieslice([x0 + 82, y1 - 152, x0 + 126, y1 - 108], 180, 360,
               fill=(120, 140, 160))
    d.rectangle([x0 + 102, y1 - 162, x0 + 106, y1 - 150], fill=(90, 90, 90))
    for cx in range(x0 + 56, x1 - 56, 22):
        d.rectangle([cx, y1 - 92, cx + 9, y1 - 40], fill=(250, 244, 228))
    d.rectangle([x0 + 96, y1 - 62, x0 + 112, y1 - 34], fill=(90, 70, 50))
    for wx in range(x0 + 56, x1 - 60, 22):
        d.rectangle([wx + 12, y1 - 88, wx + 17, y1 - 80], fill=(90, 110, 130))
    d.rectangle([x1 - 40, y1 - 120, x1 - 38, y1 - 78], fill=(60, 60, 60))
    d.rectangle([x1 - 38, y1 - 120, x1 - 16, y1 - 110], fill=(198, 40, 40))
    d.rectangle([x1 - 38, y1 - 110, x1 - 16, y1 - 104], fill=(250, 210, 60))
    d.rectangle([x1 - 38, y1 - 104, x1 - 16, y1 - 96], fill=(198, 40, 40))
    d.rectangle([x0 + 48, y1 - 116, x0 + 50, y1 - 78], fill=(60, 60, 60))
    d.rectangle([x0 + 50, y1 - 116, x0 + 70, y1 - 104], fill=(37, 99, 235))
    for sx in range(x0 + 54, x0 + 68, 4):
        d.ellipse([sx, y1 - 113, sx + 2, y1 - 111], fill=(250, 210, 60))
        d.ellipse([sx, y1 - 107, sx + 2, y1 - 105], fill=(250, 210, 60))
    d.rectangle([x0, y1 - 34, x1, y1 - 26], fill=(170, 164, 150))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(120, 140, 110))
    for cx in range(x0 + 50, x1 - 50, 18):
        d.ellipse([cx, y1 - 22, cx + 7, y1 - 15], fill=(50, 50, 55))
        d.rectangle([cx - 1, y1 - 15, cx + 8, y1 - 6], fill=(60, 60, 66))
    d.rectangle([x0 + 14, y1 - 22, x0 + 40, y1 - 2], fill=(179, 32, 44))
    d.rectangle([x0 + 14, y1 - 26, x0 + 40, y1 - 22], fill=(140, 20, 30))
    d.rectangle([x0 + 22, y1 - 32, x0 + 32, y1 - 26], fill=(255, 255, 255))


def scene_tanker(d, box):
    """Hormuz: red tanker with wake, grey tanker behind, spiked mine."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (190, 214, 232), (240, 244, 248))
    d.ellipse([x0 + 6, y0 + 4, x0 + 24, y0 + 12], fill=(255, 255, 255))
    d.polygon([(x0 + 4, y0 + 26), (x0 + 44, y0 + 26), (x0 + 40, y0 + 36),
               (x0 + 8, y0 + 36)], fill=(150, 155, 160))
    d.rectangle([x0 + 26, y0 + 18, x0 + 38, y0 + 26], fill=(140, 145, 150))
    d.rectangle([x0, y0 + 46, x1, y1], fill=(58, 110, 158))
    d.line([(x0, y0 + 52), (x1, y0 + 52)], fill=(120, 170, 205), width=2)
    d.line([(x0, y0 + 60), (x1, y0 + 60)], fill=(90, 145, 190), width=2)
    for wy, wl in ((y0 + 56, 30), (y0 + 63, 46)):
        d.line([(x0 + 2, wy), (x0 + 2 + wl, wy)], fill=(200, 225, 240),
               width=2)
    d.polygon([(x0 + 8, y0 + 34), (x0 + 96, y0 + 34), (x0 + 90, y0 + 52),
               (x0 + 14, y0 + 52)], fill=(140, 40, 36))
    d.rectangle([x0 + 8, y0 + 30, x0 + 96, y0 + 36], fill=(90, 26, 24))
    for cx in range(x0 + 16, x0 + 70, 16):
        d.ellipse([cx, y0 + 20, cx + 12, y0 + 30], fill=(220, 220, 210))
    d.rectangle([x0 + 72, y0 + 12, x0 + 92, y0 + 30], fill=(240, 240, 230))
    d.rectangle([x0 + 76, y0 + 16, x0 + 88, y0 + 22], fill=(58, 110, 158))
    for sx, sy, sr in ((x0 + 78, y0 + 6, 3), (x0 + 84, y0 + 2, 4)):
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(210, 210, 205))
    mx, my = x1 - 22, y0 + 30
    for ang in range(0, 360, 45):
        dx = math.cos(math.radians(ang)) * 9
        dy = math.sin(math.radians(ang)) * 9
        d.line([(mx, my), (mx + dx, my + dy)], fill=(40, 40, 40), width=2)
    d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=(40, 40, 40))
    d.rectangle([x0 + 12, y0 + 4, x0 + 14, y0 + 20], fill=(60, 60, 60))
    d.polygon([(x0 + 14, y0 + 4), (x0 + 30, y0 + 8), (x0 + 14, y0 + 12)],
              fill=(179, 32, 44))


def scene_kyiv(d, box):
    """Kyiv: skyline, three golden domes, TV tower, blue-yellow flag.

    Drawn for the 69 px side-hero box: every element is anchored to
    the bottom of the box with offsets <= 60 px, so nothing paints
    above the box into the hero strip (the v4 bug: y1-92 offsets).
    """
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (168, 198, 228), (238, 240, 246))
    d.ellipse([x1 - 40, y0 + 4, x1 - 14, y0 + 30], fill=(255, 244, 190))
    d.ellipse([x0 + 8, y0 + 6, x0 + 26, y0 + 14], fill=(255, 255, 255))
    d.rectangle([x0, y1 - 14, x1, y1], fill=(150, 170, 130))
    d.polygon([(x0 + 88, y1 - 14), (x0 + 92, y1 - 56), (x0 + 96, y1 - 14)],
              fill=(90, 95, 105))
    d.ellipse([x0 + 90, y1 - 60, x0 + 94, y1 - 56], fill=(179, 32, 44))
    d.rectangle([x0 + 6, y1 - 40, x0 + 26, y1 - 14], fill=(120, 130, 150))
    d.rectangle([x0 + 30, y1 - 48, x0 + 52, y1 - 14], fill=(100, 112, 135))
    d.rectangle([x0 + 56, y1 - 36, x0 + 76, y1 - 14], fill=(135, 145, 165))
    d.pieslice([x0 + 8, y1 - 52, x0 + 24, y1 - 40], 180, 360,
               fill=(220, 170, 40))
    d.pieslice([x0 + 32, y1 - 60, x0 + 50, y1 - 48], 180, 360,
               fill=(220, 170, 40))
    d.pieslice([x0 + 58, y1 - 48, x0 + 74, y1 - 36], 180, 360,
               fill=(220, 170, 40))
    for wx in (x0 + 10, x0 + 34, x0 + 60):
        for wy in (y1 - 34, y1 - 24):
            d.rectangle([wx, wy, wx + 5, wy + 6], fill=(240, 230, 150))
    d.rectangle([x0 + 80, y1 - 56, x0 + 82, y1 - 14], fill=(60, 60, 60))
    d.rectangle([x0 + 82, y1 - 56, x1 - 6, y1 - 48], fill=(37, 99, 235))
    d.rectangle([x0 + 82, y1 - 48, x1 - 6, y1 - 40], fill=(250, 210, 60))


def scene_tennis(d, box):
    """Bologna: clay court, net, ball, trophy, second racket."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (150, 190, 220), (230, 238, 244))
    d.rectangle([x0, y0 + 22, x1, y1], fill=(198, 128, 74))
    d.rectangle([x0 + 6, y0 + 26, x1 - 6, y1 - 4], outline=(255, 255, 255),
                width=2)
    d.line([(x0 + 6, (y0 + y1) // 2), (x1 - 6, (y0 + y1) // 2)],
           fill=(255, 255, 255), width=2)
    ny = y0 + 26
    d.line([(x0 + 30, ny), (x1 - 30, ny)], fill=(40, 40, 40), width=3)
    d.line([(x0 + 30, ny), (x0 + 30, ny + 7)], fill=(40, 40, 40), width=2)
    d.line([(x1 - 30, ny), (x1 - 30, ny + 7)], fill=(40, 40, 40), width=2)
    d.ellipse([x1 - 34, y0 + 6, x1 - 22, y0 + 18], fill=(200, 220, 60),
              outline=(120, 140, 40), width=1)
    tx = x0 + 10
    d.polygon([(tx, y0 + 6), (tx + 18, y0 + 6), (tx + 15, y0 + 18),
               (tx + 3, y0 + 18)], fill=(220, 170, 40))
    d.rectangle([tx + 6, y0 + 18, tx + 12, y0 + 22], fill=(200, 150, 30))
    d.rectangle([tx + 2, y0 + 22, tx + 16, y0 + 25], fill=(200, 150, 30))
    d.line([(x1 - 40, y1 - 8), (x1 - 20, y1 - 8)], fill=(60, 60, 60),
           width=2)


def scene_f1(d, box):
    """Lusail: race car on track, checkered flag, floodlight."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (140, 180, 215), (225, 235, 242))
    d.rectangle([x0, y0 + 24, x1, y1], fill=(90, 90, 96))
    d.line([(x0, y0 + 28), (x1, y0 + 28)], fill=(255, 255, 255), width=2)
    d.polygon([(x0 + 12, y0 + 20), (x0 + 30, y0 + 12), (x0 + 62, y0 + 12),
               (x0 + 84, y0 + 20)], fill=(179, 32, 44))
    d.rectangle([x0 + 8, y0 + 17, x0 + 92, y0 + 22], fill=(140, 20, 30))
    d.rectangle([x0 + 34, y0 + 6, x0 + 52, y0 + 12], fill=(40, 40, 50))
    for wx in (x0 + 20, x0 + 72):
        d.ellipse([wx, y0 + 19, wx + 14, y0 + 32], fill=(30, 30, 30))
        d.ellipse([wx + 4, y0 + 23, wx + 10, y0 + 29], fill=(180, 180, 180))
    fx = x1 - 22
    for i in range(3):
        for j in range(3):
            c = (30, 30, 30) if (i + j) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + i * 5, y0 + 3 + j * 5, fx + i * 5 + 5,
                         y0 + 8 + j * 5], fill=c)
    d.rectangle([fx, y0 + 3, fx + 2, y0 + 22], fill=(60, 60, 60))
    d.rectangle([x0 + 4, y0 + 4, x0 + 6, y0 + 14], fill=(60, 60, 60))
    d.ellipse([x0 + 2, y0 + 2, x0 + 8, y0 + 6], fill=(255, 240, 150))


def scene_rocket(d, box):
    """Cape Canaveral: rocket lifting off, flame, stars, pad tower."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (30, 50, 90), (90, 120, 170))
    for sx, sy in ((x0 + 10, y0 + 6), (x0 + 34, y0 + 3), (x1 - 12, y0 + 8),
                   (x1 - 30, y0 + 3)):
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(255, 255, 255))
    d.rectangle([x0 + 8, y0 + 8, x0 + 12, y0 + 26], fill=(120, 120, 115))
    d.line([(x0 + 12, y0 + 12), (x0 + 20, y0 + 12)], fill=(120, 120, 115),
           width=2)
    cx = (x0 + x1) // 2
    d.polygon([(cx - 8, y0 + 28), (cx + 8, y0 + 28), (cx, y1 - 5)],
              fill=(255, 160, 40))
    d.polygon([(cx - 4, y0 + 28), (cx + 4, y0 + 28), (cx, y1 - 10)],
              fill=(255, 220, 90))
    d.rectangle([cx - 8, y0 + 5, cx + 8, y0 + 28], fill=(240, 240, 235))
    d.polygon([(cx - 8, y0 + 5), (cx, y0 - 2), (cx + 8, y0 + 5)],
              fill=(179, 32, 44))
    d.rectangle([cx - 8, y0 + 15, cx + 8, y0 + 20], fill=(37, 99, 235))
    d.polygon([(cx - 8, y0 + 28), (cx - 16, y0 + 33), (cx - 8, y0 + 33)],
              fill=(179, 32, 44))
    d.polygon([(cx + 8, y0 + 28), (cx + 16, y0 + 33), (cx + 8, y0 + 33)],
              fill=(179, 32, 44))
    d.rectangle([x0, y1 - 5, x1, y1], fill=(120, 120, 110))


def scene_capsule(d, box):
    """Inner Mongolia: capsule under a red-white parachute, desert."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (150, 190, 225), (240, 242, 246))
    d.ellipse([x0 + 6, y0 + 4, x0 + 22, y0 + 10], fill=(255, 255, 255))
    cx = (x0 + x1) // 2
    d.pieslice([cx - 30, y0, cx + 30, y0 + 16], 180, 360,
               fill=(179, 32, 44))
    d.pieslice([cx - 18, y0, cx + 18, y0 + 16], 180, 360,
               fill=(255, 255, 255))
    d.line([(cx - 30, y0 + 14), (cx - 7, y0 + 24)], fill=(80, 80, 80), width=1)
    d.line([(cx + 30, y0 + 14), (cx + 7, y0 + 24)], fill=(80, 80, 80), width=1)
    d.line([(cx, y0 + 14), (cx, y0 + 24)], fill=(80, 80, 80), width=1)
    d.rectangle([cx - 9, y0 + 24, cx + 9, y1 - 8], fill=(200, 200, 195))
    d.pieslice([cx - 9, y0 + 19, cx + 9, y0 + 29], 180, 360,
               fill=(120, 120, 115))
    d.rectangle([cx - 5, y0 + 29, cx + 5, y0 + 32], fill=(37, 99, 235))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(214, 178, 120))
    d.ellipse([x0 + 8, y1 - 7, x0 + 28, y1 - 2], fill=(190, 150, 95))
    d.ellipse([x1 - 24, y1 - 6, x1 - 8, y1 - 2], fill=(190, 150, 95))


def scene_ballot(d, box):
    """Bern: ballot box with a checked paper slip, Swiss cross flag."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (200, 215, 230), (245, 246, 248))
    d.rectangle([x0 + 6, y0 + 3, x0 + 18, y0 + 15], fill=(179, 32, 44))
    d.rectangle([x0 + 10, y0 + 5, x0 + 14, y0 + 13], fill=(255, 255, 255))
    d.rectangle([x0 + 8, y0 + 7, x0 + 16, y0 + 11], fill=(255, 255, 255))
    cx = (x0 + x1) // 2
    d.rectangle([cx - 4, y0 + 3, cx + 14, y0 + 17], fill=(255, 255, 255),
                outline=(120, 120, 120))
    d.line([(cx, y0 + 10), (cx + 4, y0 + 14), (cx + 11, y0 + 5)],
           fill=(30, 125, 70), width=2)
    d.rectangle([cx - 26, y0 + 17, cx + 26, y1 - 5], fill=(179, 32, 44))
    d.rectangle([cx - 26, y0 + 17, cx + 26, y0 + 23], fill=(140, 20, 30))
    d.rectangle([cx - 8, y0 + 19, cx + 8, y0 + 21], fill=(40, 40, 40))
    d.rectangle([cx - 12, y0 + 28, cx + 12, y0 + 34], fill=(255, 255, 255))
    d.rectangle([cx - 3, y0 + 25, cx + 3, y0 + 32], fill=(255, 255, 255))
    d.rectangle([x0, y1 - 5, x1, y1], fill=(150, 150, 145))

def scene_quito(d, box):
    """Quito: Andean city, snowy peaks, church dome, red rooftops."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (165, 200, 230), (238, 242, 246))
    d.polygon([(x0, y1 - 18), (x0 + 30, y0 + 12), (x0 + 62, y1 - 18)],
              fill=(140, 160, 150))
    d.polygon([(x0 + 44, y1 - 18), (x0 + 78, y0, ), (x1, y1 - 18)],
              fill=(120, 145, 135))
    d.polygon([(x0 + 22, y0 + 12), (x0 + 30, y0 + 4), (x0 + 38, y0 + 12)],
              fill=(255, 255, 255))
    d.polygon([(x0 + 70, y0 + 6), (x0 + 78, y0), (x0 + 86, y0 + 6)],
              fill=(255, 255, 255))
    d.rectangle([x0 + 6, y1 - 26, x0 + 26, y1 - 12], fill=(200, 170, 130))
    d.rectangle([x0 + 30, y1 - 32, x0 + 52, y1 - 12], fill=(180, 150, 115))
    d.rectangle([x0 + 56, y1 - 24, x0 + 76, y1 - 12], fill=(210, 185, 145))
    d.pieslice([x0 + 34, y1 - 44, x0 + 48, y1 - 32], 180, 360,
               fill=(90, 120, 150))
    d.rectangle([x0, y1 - 12, x1, y1], fill=(110, 130, 100))
    for wx in (x0 + 10, x0 + 34, x0 + 60):
        d.rectangle([wx, y1 - 22, wx + 5, y1 - 16], fill=(255, 240, 170))


def scene_market(d, box):
    """West Kordofan: market stalls with striped awnings, sun."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (240, 210, 150), (250, 235, 200))
    d.ellipse([x1 - 30, y0 + 3, x1 - 10, y0 + 21], fill=(255, 220, 120))
    for i, c in enumerate(((179, 32, 44), (255, 255, 255)) * 3):
        d.rectangle([x0 + 6 + i * 8, y0 + 12, x0 + 14 + i * 8, y0 + 19],
                    fill=c)
    d.line([(x0 + 6, y0 + 19), (x0 + 54, y0 + 19)], fill=(90, 60, 40),
           width=2)
    d.rectangle([x0 + 10, y0 + 23, x0 + 50, y1 - 6], fill=(150, 110, 70))
    for i, c in enumerate(((37, 99, 235), (255, 255, 255)) * 3):
        d.rectangle([x0 + 56 + i * 8, y0 + 15, x0 + 64 + i * 8, y0 + 22],
                    fill=c)
    d.line([(x0 + 56, y0 + 22), (x1 - 4, y0 + 22)], fill=(90, 60, 40),
           width=2)
    d.rectangle([x0 + 60, y0 + 26, x1 - 8, y1 - 6], fill=(170, 130, 80))
    d.rectangle([x0, y1 - 6, x1, y1], fill=(200, 170, 120))
    d.ellipse([x0 + 18, y1 - 4, x0 + 30, y1 - 1], fill=(120, 90, 50))
    d.ellipse([x0 + 66, y1 - 4, x0 + 78, y1 - 1], fill=(120, 90, 50))


def scene_mountains(d, box):
    """Kohlu: mountains, road, blue truck, snow caps."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (170, 200, 228), (238, 242, 246))
    d.polygon([(x0, y1 - 14), (x0 + 28, y0 + 8), (x0 + 58, y1 - 14)],
              fill=(150, 140, 120))
    d.polygon([(x0 + 40, y1 - 14), (x0 + 72, y0 + 6), (x1, y1 - 14)],
              fill=(120, 112, 95))
    d.polygon([(x0 + 20, y0 + 8), (x0 + 28, y0 + 1), (x0 + 36, y0 + 8)],
              fill=(255, 255, 255))
    d.polygon([(x0 + 64, y0 + 6), (x0 + 72, y0), (x0 + 80, y0 + 6)],
              fill=(255, 255, 255))
    d.rectangle([x0, y1 - 14, x1, y1], fill=(110, 105, 95))
    d.rectangle([x0 + 14, y1 - 26, x0 + 52, y1 - 15], fill=(37, 99, 235))
    d.rectangle([x0 + 52, y1 - 24, x0 + 64, y1 - 15], fill=(220, 170, 40))
    d.ellipse([x0 + 20, y1 - 15, x0 + 28, y1 - 8], fill=(30, 30, 30))
    d.ellipse([x0 + 52, y1 - 15, x0 + 60, y1 - 8], fill=(30, 30, 30))
    d.line([(x0 + 66, y1 - 12), (x1 - 6, y1 - 12)], fill=(200, 200, 200),
           width=2)


def scene_sea(d, box):
    """Crete: sea, two rescue boats, lifebuoy, gulls."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (175, 210, 232), (240, 244, 248))
    d.ellipse([x0 + 40, y0 + 4, x0 + 54, y0 + 10], fill=(255, 255, 255))
    d.rectangle([x0, y0 + 19, x1, y1], fill=(58, 130, 180))
    for wy in (y0 + 24, y0 + 31):
        d.line([(x0 + 4, wy), (x1 - 4, wy)], fill=(150, 200, 230), width=2)
    for bx, by, s in ((x0 + 10, y0 + 22, 1.0), (x0 + 52, y0 + 27, 0.8)):
        w = int(26 * s)
        d.polygon([(bx, by), (bx + w, by), (bx + w - 5, by + 7),
                   (bx + 5, by + 7)], fill=(200, 90, 50))
        d.rectangle([bx + w // 2 - 1, by - 8, bx + w // 2 + 1, by],
                    fill=(60, 60, 60))
        d.polygon([(bx + w // 2 + 1, by - 8), (bx + w // 2 + 10, by - 2),
                   (bx + w // 2 + 1, by - 2)], fill=(255, 255, 255))
    d.ellipse([x1 - 26, y1 - 18, x1 - 8, y1 - 2], fill=(255, 255, 255),
              outline=(179, 32, 44), width=3)
    d.ellipse([x1 - 20, y1 - 12, x1 - 14, y1 - 6], fill=(58, 130, 180))
    d.arc([x0 + 70, y0 + 2, x0 + 82, y0 + 10], 180, 360, fill=(60, 60, 60),
          width=1)


def scene_street(d, box):
    """Shariatpur: street with barricade and banners, buildings."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (220, 200, 170), (245, 238, 225))
    d.rectangle([x0, y0 + 26, x1, y1], fill=(140, 135, 125))
    d.line([(x0 + 6, y0 + 33), (x1 - 6, y0 + 33)], fill=(255, 255, 255),
           width=2)
    d.rectangle([x0 + 4, y0 + 6, x0 + 30, y0 + 26], fill=(180, 160, 130))
    d.rectangle([x0 + 66, y0 + 3, x0 + 94, y0 + 26], fill=(160, 140, 115))
    d.rectangle([x0 + 30, y0 + 22, x0 + 66, y0 + 30], fill=(200, 60, 40))
    d.line([(x0 + 30, y0 + 26), (x0 + 66, y0 + 26)], fill=(255, 255, 255),
           width=2)
    d.rectangle([x0 + 34, y0 + 30, x0 + 38, y0 + 32], fill=(90, 80, 70))
    d.rectangle([x0 + 58, y0 + 30, x0 + 62, y0 + 32], fill=(90, 80, 70))
    d.rectangle([x0 + 6, y0 + 10, x0 + 28, y0 + 17], fill=(37, 99, 235))
    d.line([(x0 + 8, y0 + 13), (x0 + 26, y0 + 13)], fill=(255, 255, 255),
           width=2)
    for wx in (x0 + 8, x0 + 70):
        d.rectangle([wx, y0 + 8, wx + 4, y0 + 14], fill=(255, 240, 170))


def scene_drones(d, box):
    """Odesa: night sky, drone silhouettes, AA bursts, searchlights."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (18, 36, 78), (58, 88, 138))
    for sx, sy in ((x0 + 8, y0 + 5), (x0 + 30, y0 + 3), (x1 - 12, y0 + 6),
                   (x1 - 34, y0 + 3), (x0 + 55, y0 + 8)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    d.polygon([(x0 + 14, y1), (x0 + 22, y1), (x0 + 34, y0 + 8)],
              fill=(240, 220, 140))
    d.polygon([(x1 - 30, y1), (x1 - 22, y1), (x1 - 44, y0 + 6)],
              fill=(240, 220, 140))
    for bx, by in ((x0 + 40, y0 + 9), (x1 - 30, y0 + 12)):
        for ang in range(0, 360, 45):
            dx = math.cos(math.radians(ang)) * 7
            dy = math.sin(math.radians(ang)) * 7
            d.line([(bx, by), (bx + dx, by + dy)], fill=(255, 210, 80),
                   width=2)
        d.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=(255, 230, 120))
    for dx, dy, s in ((x0 + 22, y0 + 14, 1.0), (x0 + 58, y0 + 8, 0.8),
                      (x1 - 52, y0 + 18, 0.9)):
        w = int(14 * s)
        d.ellipse([dx, dy, dx + w, dy + 4], fill=(20, 20, 25))
        for rx in (dx - 2, dx + w - 2):
            d.line([(rx, dy + 2), (rx + 4, dy + 2)], fill=(150, 150, 150),
                   width=1)
    d.rectangle([x0, y1 - 7, x1, y1], fill=(25, 30, 45))
    d.rectangle([x0 + 8, y1 - 13, x0 + 26, y1 - 7], fill=(35, 42, 60))
    d.rectangle([x0 + 62, y1 - 15, x0 + 84, y1 - 7], fill=(35, 42, 60))


def scene_council(d, box):
    """Astana: council hall, teal dome, Kazakh flag, ballot box.

    Redrawn for the 32 px card box: the dome and finial sit inside
    the box (the earlier version's y1-46 dome painted 14 px above it).
    """
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (170, 215, 215), (240, 246, 244))
    cx = (x0 + x1) // 2
    d.rectangle([x0 + 10, y1 - 14, x1 - 10, y1 - 4], fill=(245, 242, 232))
    d.polygon([(x0 + 10, y1 - 14), (cx, y1 - 22), (x1 - 10, y1 - 14)],
              fill=(200, 190, 165))
    d.pieslice([cx - 11, y1 - 29, cx + 11, y1 - 21], 180, 360,
               fill=(0, 128, 128))
    d.rectangle([cx - 1, y1 - 32, cx + 1, y1 - 29], fill=(200, 160, 40))
    for wx in range(x0 + 16, x1 - 16, 14):
        d.rectangle([wx, y1 - 11, wx + 6, y1 - 6], fill=(90, 130, 140))
    d.rectangle([x1 - 24, y0 + 4, x1 - 22, y0 + 20], fill=(60, 60, 60))
    d.rectangle([x1 - 22, y0 + 4, x1 - 6, y0 + 14], fill=(120, 200, 220))
    d.ellipse([x1 - 18, y0 + 6, x1 - 10, y0 + 12], fill=(220, 170, 40))
    d.rectangle([x0 + 8, y1 - 10, x0 + 30, y1 - 2], fill=(0, 128, 128))
    d.rectangle([x0 + 8, y1 - 12, x0 + 30, y1 - 10], fill=(0, 96, 96))
    d.line([(x0 + 13, y1 - 7), (x0 + 17, y1 - 3), (x0 + 25, y1 - 9)],
           fill=(220, 170, 40), width=2)
    d.rectangle([x0, y1 - 4, x1, y1], fill=(150, 150, 145))


def scene_embassy(d, box):
    """Tripoli: embassy with columns and pediment, Libyan flag,
    a recalled ambassador walking away with a suitcase."""
    x0, y0, x1, y1 = box
    sky_gradient(d, box, (175, 205, 230), (240, 242, 246))
    d.ellipse([x0 + 6, y0 + 4, x0 + 22, y0 + 10], fill=(255, 255, 255))
    # Libyan flag on a pole at the left of the building.
    d.rectangle([x0 + 8, y0 + 6, x0 + 10, y0 + 26], fill=(60, 60, 60))
    d.rectangle([x0 + 10, y0 + 6, x0 + 30, y0 + 11], fill=(179, 32, 44))
    d.rectangle([x0 + 10, y0 + 11, x0 + 30, y0 + 16], fill=(30, 30, 30))
    d.rectangle([x0 + 10, y0 + 16, x0 + 30, y0 + 21], fill=(30, 125, 70))
    d.ellipse([x0 + 17, y0 + 12, x0 + 23, y0 + 16], fill=(255, 255, 255))
    # Embassy building: pediment, columns, door.
    bx0, bx1 = x0 + 34, x1 - 6
    d.rectangle([bx0, y1 - 22, bx1, y1 - 6], fill=(235, 228, 205))
    d.polygon([(bx0, y1 - 22), ((bx0 + bx1) // 2, y1 - 32),
               (bx1, y1 - 22)], fill=(205, 190, 160))
    for cx in range(bx0 + 6, bx1 - 6, 14):
        d.rectangle([cx, y1 - 20, cx + 5, y1 - 6], fill=(250, 244, 228))
    d.rectangle([(bx0 + bx1) // 2 - 4, y1 - 14, (bx0 + bx1) // 2 + 4,
                 y1 - 6], fill=(90, 70, 50))
    # Ambassador walking away (right, small figure + suitcase).
    fx = x1 - 16
    d.ellipse([fx - 3, y1 - 16, fx + 3, y1 - 10], fill=(50, 50, 55))
    d.rectangle([fx - 3, y1 - 10, fx + 3, y1 - 3], fill=(70, 70, 80))
    d.rectangle([fx - 6, y1 - 3, fx - 2, y1], fill=(50, 50, 55))
    d.rectangle([fx + 2, y1 - 3, fx + 6, y1], fill=(50, 50, 55))
    d.rectangle([fx + 5, y1 - 8, fx + 12, y1 - 2], fill=(120, 90, 40))
    d.rectangle([x0, y1 - 6, x1, y1], fill=(150, 150, 145))


SCENES = {
    "parliament": scene_parliament, "tanker": scene_tanker,
    "kyiv": scene_kyiv, "tennis": scene_tennis, "f1": scene_f1,
    "rocket": scene_rocket, "capsule": scene_capsule, "ballot": scene_ballot,
    "quito": scene_quito, "market": scene_market, "mountains": scene_mountains,
    "sea": scene_sea, "street": scene_street, "drones": scene_drones,
    "council": scene_council, "embassy": scene_embassy,
}

# ---------------------------------------------------------------- layout
# v4 geometry (1024 px): masthead 24 | title 56 | UTC axis 21 |
# stat strip 48 | region bar 16 | heroes 172 | cards 3x120 = 360 |
# map 130 (title + box) | ALSO 150 | DATE CHECK 24 | footer 9.
# Total 1021, 3 px slack.
def draw_masthead(d):
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((14, 4), "THE WORLD IN ONE DAY", font=font(SANS_B, 15),
           fill=(255, 255, 255))
    f = font(SANS_B, 10)
    d.text((W - 14 - d.textlength(MASTHEAD_COUNTS, font=f), 6),
           MASTHEAD_COUNTS, font=f, fill=(200, 210, 230))


def draw_title(d):
    f = font(SERIF_B, 38)
    d.text(((W - d.textlength(DATE_TITLE, font=f)) / 2, 24), DATE_TITLE,
           font=f, fill=INK)
    f2 = font(SERIF_I, 15)
    d.text(((W - d.textlength(DECK, font=f2)) / 2, 62), DECK, font=f2,
           fill=RED)


def draw_utc(d):
    # Rank-2 device: the 5 timed events plus a thin 00-24 axis with
    # red dots at each event's hour, under the text row.
    d.rectangle([10, 80, 1014, 101], fill=(238, 234, 224))
    d.line([(10, 80), (1014, 80)], fill=LINE, width=1)
    d.line([(10, 101), (1014, 101)], fill=LINE, width=1)
    x = 16
    d.text((x, 83), "SUNDAY IN UTC", font=font(SANS_B, 10), fill=NAVY)
    x += 108
    for t, label, _h in UTC_EVENTS:
        d.text((x, 83), t, font=font(SANS_B, 10), fill=RED)
        x += d.textlength(t, font=font(SANS_B, 10)) + 5
        d.text((x, 83), label, font=font(SANS, 10), fill=INK)
        x += d.textlength(label, font=font(SANS, 10)) + 14
        if t != UTC_EVENTS[-1][0]:
            d.text((x, 83), "\u00b7", font=font(SANS, 10), fill=MUTED)
            x += 14
    d.line([(118, 98), (1014, 98)], fill=LINE, width=1)
    for _t, _l, h in UTC_EVENTS:
        cx = 118 + (h / 24.0) * (1014 - 118)
        d.ellipse([cx - 3, 95, cx + 3, 101], fill=RED,
                  outline=(255, 255, 255), width=1)


def draw_stats(d):
    # Rank-2 device: six huge coloured numerals, one-line captions.
    y0, y1 = 103, 150
    d.rectangle([10, y0, 1014, y1], fill=(255, 255, 255),
                outline=CARD_BD, width=1)
    cell_w = 1004 / 6
    for i, (num, cap) in enumerate(STAT_STRIP):
        cx = 10 + cell_w * i + cell_w / 2
        f_num = font(SERIF_B, 22)
        d.text((cx - d.textlength(num, font=f_num) / 2, y0 + 2), num,
               font=f_num, fill=STAT_COLORS[num])
        f_cap = font(SANS, 8)
        d.text((cx - d.textlength(cap, font=f_cap) / 2, y0 + 33), cap,
               font=f_cap, fill=MUTED)
        if i:
            x = 10 + cell_w * i
            d.line([(x, y0 + 4), (x, y1 - 4)], fill=LINE, width=1)


def draw_region(d):
    # Rank-2 device: breadth visible at a glance. Segment widths are
    # proportional to story counts; the six counts sum to 46.
    y0, y1 = 152, 168
    total = sum(c for _, c, _ in REGIONS)
    x = 10
    f = font(SANS_B, 8)
    for name, count, color in REGIONS:
        wseg = 1004 * count / total
        d.rectangle([x, y0, x + wseg, y1], fill=color)
        label = "%s %d" % (name, count)
        d.text((x + (wseg - d.textlength(label, font=f)) / 2, y0 + 4),
               label, font=f, fill=(255, 255, 255))
        x += wseg


def draw_hero1(d):
    x0, y0, x1, y1 = 10, 170, 640, 342
    d.rectangle([x0, y0, x1, y1], fill=CARD_BG, outline=CARD_BD, width=1)
    SCENES["parliament"](d, (x0 + 1, y0 + 1, x0 + 209, y1 - 1))
    d.line([(x0 + 209, y0), (x0 + 209, y1)], fill=CARD_BD, width=1)
    num_badge(d, x0 + 18, y0 + 16, 1)
    tx = x0 + 218
    tw_ = x1 - 8 - tx
    d.text((tx, y0 + 6), HERO1["kicker"], font=font(SANS_B, 10), fill=RED)
    chip(d, x1 - 8 - 74, y0 + 5, HERO1["badge"],
         TAG_COLORS[HERO1["badge"]], (255, 255, 255), font(SANS_B, 9))
    lines = fit_lines(d, HERO1["headline"], font(SERIF_B, 20), tw_, 2)
    draw_lines(d, tx, y0 + 22, lines, font(SERIF_B, 20), INK, 23)
    bar_y, bar_h = y0 + 72, 26
    total = sum(s for _, s, _, _ in HERO1["seats"])
    bx = tx
    f_lab = font(SANS_B, 8)
    for _, seats, color, label in HERO1["seats"]:
        wseg = tw_ * seats / total
        d.rectangle([bx, bar_y, bx + wseg, bar_y + bar_h], fill=color)
        lw = d.textlength(label, font=f_lab)
        if wseg > lw + 6:
            d.text((bx + (wseg - lw) / 2, bar_y + 9), label, font=f_lab,
                   fill=(255, 255, 255))
        bx += wseg
    d.rectangle([tx, bar_y, tx + tw_, bar_y + bar_h], outline=INK, width=1)
    mx = tx + tw_ * 176 / 350
    d.line([(mx, bar_y - 3), (mx, bar_y + bar_h + 3)], fill=(255, 255, 255),
           width=2)
    d.line([(mx, bar_y - 3), (mx, bar_y + bar_h + 3)], fill=INK, width=1)
    d.text((tx, bar_y + bar_h + 4), HERO1["bar_note"], font=font(SANS, 9),
           fill=INK)
    d.text((tx, bar_y + bar_h + 17), HERO1["turnout"],
           font=font(SANS, 9), fill=MUTED)
    why = "WHY IT MATTERS: " + HERO1["why"]
    wlines = fit_lines(d, why, font(SANS, 10), tw_, 2)
    draw_lines(d, tx, y0 + 128, wlines, font(SANS, 10), INK, 12)
    d.text((tx, y1 - 14), HERO1["src"], font=font(SANS, 8), fill=MUTED)


def draw_hero_side(d, hero, scene_key, y0, y1):
    # Rank-3 device: a navy top-strip that doubles as a data label
    # (data + geo), with the certainty chip at its right end.
    x0, x1 = 646, 1014
    d.rectangle([x0, y0, x1, y1], fill=CARD_BG, outline=CARD_BD, width=1)
    d.rectangle([x0, y0, x1, y0 + 12], fill=NAVY)
    d.text((x0 + 8, y0 + 2), hero["strip"], font=font(SANS_B, 9),
           fill=(255, 255, 255))
    chip(d, x1 - 8 - 62, y0 + 1, hero["badge"], TAG_COLORS[hero["badge"]],
         (255, 255, 255), font(SANS_B, 8), pad_x=4, pad_y=1)
    SCENES[scene_key](d, (x0 + 1, y0 + 14, x0 + 109, y1 - 1))
    d.line([(x0 + 109, y0 + 13), (x0 + 109, y1)], fill=CARD_BD, width=1)
    num_badge(d, x0 + 18, y0 + 30, hero["num"], r=9)
    tx = x0 + 118
    tw_ = x1 - 8 - tx
    lines = fit_lines(d, hero["headline"], font(SERIF_B, 12), tw_, 2)
    draw_lines(d, tx, y0 + 17, lines, font(SERIF_B, 12), INK, 12)
    blines = fit_lines(d, hero["body"], font(SANS, 9), tw_, 2)
    draw_lines(d, tx, y0 + 45, blines, font(SANS, 9), INK, 9)
    d.text((tx, y0 + 67), hero["bottom"], font=font(SERIF_I, 8),
           fill=RED_DK)


def draw_card(d, card, x, y):
    """4-per-row card: 245 x 116. Top-strip (rank-3 device) 12 px,
    scene 27 px, kicker, headline 13 pt, body 9 pt, source line."""
    w, h = 245, 116
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=CARD_BD, width=1)
    d.rectangle([x, y, x + w, y + 12], fill=NAVY)
    d.text((x + 6, y + 2), card["strip"], font=font(SANS_B, 9),
           fill=(255, 255, 255))
    chip(d, x + w - 8 - 62, y + 1, card["badge"],
         TAG_COLORS[card["badge"]], (255, 255, 255), font(SANS_B, 8),
         pad_x=4, pad_y=1)
    SCENES[card["scene"]](d, (x + 1, y + 13, x + w - 1, y + 45))
    num_badge(d, x + 13, y + 29, card["num"], r=8)
    ix = x + 6
    iw = w - 12
    d.text((ix, y + 48), card["kicker"], font=font(SANS_B, 9), fill=RED)
    lines = fit_lines(d, card["headline"], font(SERIF_B, 13), iw, 2)
    draw_lines(d, ix, y + 60, lines, font(SERIF_B, 13), INK, 13)
    blines = fit_lines(d, card["body"], font(SANS, 9), iw, 2)
    draw_lines(d, ix, y + 87, blines, font(SANS, 9), INK, 10)
    d.text((ix, y + 107), card["src"], font=font(SANS, 8), fill=MUTED)


def draw_map(d):
    d.text((14, 706), "WHERE IT HAPPENED", font=font(SANS_B, 11), fill=NAVY)
    d.text((170, 707), "pins = picture numbers",
           font=font(SANS, 9), fill=MUTED)
    x0, my0, x1, my1 = MAP_BOX
    d.rectangle([x0, my0, x1, my1], fill=SEA, outline=CARD_BD, width=1)
    for poly in CONTINENTS:
        d.polygon(poly, fill=LAND, outline=LAND_EDGE)
    for n, name, px, py in PINS:
        pin(d, px, py, n)
    for i, (left, right) in enumerate(MAP_LEGEND):
        y = 724 + i * 13
        d.text((825, y), left, font=font(SANS, 8.5), fill=INK)
        d.text((920, y), right, font=font(SANS, 8.5), fill=INK)


def draw_also(d):
    y0 = 838
    d.text((14, y0), "ALSO ON SUNDAY 29 NOVEMBER",
           font=font(SANS_B, 12), fill=NAVY)
    d.text((268, y0 + 1), "\u2014 30 MORE STORIES, EACH WITH ITS SOURCE",
           font=font(SANS, 10), fill=MUTED)
    f_num = font(SANS_B, 9)
    f_txt = font(SANS, 9)
    f_src = font(SANS, 9)
    xs = [14, 348, 682]
    for i, (text, src) in enumerate(BRIEFS):
        col, row = divmod(i, 10)
        x = xs[col]
        y = 854 + row * 13
        n = str(i + 1)
        d.text((x, y), n, font=f_num, fill=RED)
        tx = x + 18
        d.text((tx, y), text, font=f_txt, fill=INK)
        sx = tx + d.textlength(text, font=f_txt) + 5
        d.text((sx, y), "(" + src + ")", font=f_src, fill=MUTED)


def draw_datecheck(d):
    y0, y1 = 988, 1012
    d.rectangle([10, y0, 1014, y1], fill=(253, 240, 240),
                outline=RED, width=2)
    lines = wrap_text(d, DATE_CHECK, font(SANS, 9), 984)
    draw_lines(d, 20, y0 + 2, lines, font(SANS, 9), INK, 10.5)


def draw_footer(d):
    f = font(SANS, 8)
    d.text(((W - d.textlength(LEGEND_LINE, font=f)) / 2, 1013), LEGEND_LINE,
           font=f, fill=MUTED)


def check_layout(d):
    """Fail loudly on any text that would overflow its slot."""
    bad = []
    # ALSO lines must fit their 3 columns (next column starts 334 px on).
    f_txt, f_src = font(SANS, 9), font(SANS, 9)
    for i, (text, src) in enumerate(BRIEFS):
        w = (18 + d.textlength(text, font=f_txt) + 5
             + d.textlength("(" + src + ")", font=f_src))
        if w > 316:
            bad.append("brief %d too wide: %.0f px" % (i + 1, w))
    # Card strips (text + chip) must fit the 245 px card.
    f_strip, f_chip = font(SANS_B, 9), font(SANS_B, 8)
    for card in CARDS:
        sw = (6 + d.textlength(card["strip"], font=f_strip) + 8
              + d.textlength(card["badge"], font=f_chip) + 8 + 8)
        if sw > 245:
            bad.append("card %d strip too wide: %.0f px" % (card["num"], sw))
        if len(wrap_text(d, card["headline"], font(SERIF_B, 13), 233)) > 2:
            bad.append("card %d headline > 2 lines" % card["num"])
        if len(wrap_text(d, card["body"], font(SANS, 9), 233)) > 2:
            bad.append("card %d body > 2 lines" % card["num"])
    # Hero strips (text + chip) must fit the 368 px side hero.
    for hero in (HERO2, HERO3):
        sw = (8 + d.textlength(hero["strip"], font=f_strip) + 8
              + d.textlength(hero["badge"], font=f_chip) + 8 + 8)
        if sw > 368:
            bad.append("hero %d strip too wide: %.0f px" % (hero["num"], sw))
        if len(wrap_text(d, hero["headline"], font(SERIF_B, 12), 242)) > 2:
            bad.append("hero %d headline > 2 lines" % hero["num"])
        if len(wrap_text(d, hero["body"], font(SANS, 9), 242)) > 2:
            bad.append("hero %d body > 2 lines" % hero["num"])
        if d.textlength(hero["bottom"], font=font(SERIF_I, 8)) > 242:
            bad.append("hero %d bottom too wide" % hero["num"])
    # Hero 1 headline/why must fit in 2 lines each.
    if len(wrap_text(d, HERO1["headline"], font(SERIF_B, 20), 404)) > 2:
        bad.append("hero 1 headline > 2 lines")
    why = "WHY IT MATTERS: " + HERO1["why"]
    if len(wrap_text(d, why, font(SANS, 10), 404)) > 2:
        bad.append("hero 1 why > 2 lines")
    # Stat strip: numerals and captions must fit their cells.
    cell_w = 1004 / 6
    for num, cap in STAT_STRIP:
        if d.textlength(num, font=font(SERIF_B, 22)) > cell_w - 4:
            bad.append("stat numeral %s too wide" % num)
        if d.textlength(cap, font=font(SANS, 8)) > cell_w - 4:
            bad.append("stat caption %s too wide" % cap)
    # Region bar: labels must fit their segments.
    total = sum(c for _, c, _ in REGIONS)
    for name, count, _c in REGIONS:
        wseg = 1004 * count / total
        if d.textlength("%s %d" % (name, count), font=font(SANS_B, 8)) \
                > wseg - 4:
            bad.append("region %s label too wide for %.0f px" % (name, wseg))
    # DATE CHECK must fit in 2 lines at 9 pt.
    if len(wrap_text(d, DATE_CHECK, font(SANS, 9), 984)) > 2:
        bad.append("DATE CHECK > 2 lines")
    # Pins: every pair >= 16 px; Kyiv (3) vs Odesa (14) >= 20 px.
    by_num = {n: (px, py) for n, _, px, py in PINS}
    items = sorted(by_num.items())
    for a in range(len(items)):
        for b in range(a + 1, len(items)):
            (na, (xa, ya)), (nb, (xb, yb)) = items[a], items[b]
            dist = math.hypot(xa - xb, ya - yb)
            if dist < 16:
                bad.append("pins %d-%d only %.1f px apart" % (na, nb, dist))
    d34 = math.hypot(by_num[3][0] - by_num[14][0],
                     by_num[3][1] - by_num[14][1])
    if d34 < 20:
        bad.append("pins 3-14 only %.1f px apart" % d34)
    # Tofu: every non-ASCII char in the data must be in the known-covered
    # set (verified in v1-v3 across all 5 fonts used here).
    covered = set("\u00e1\u00ed\u00f1\u00fc\u2014\u00b7\u201c\u201d\u2026\u2013")
    all_text = [MASTHEAD_COUNTS, DATE_TITLE, DECK, DATE_CHECK, LEGEND_LINE,
                HERO1["headline"], HERO1["bar_note"], HERO1["turnout"],
                HERO1["why"], HERO1["src"]]
    all_text += [t for _t, t, _h in UTC_EVENTS]
    all_text += [n for n, _c in STAT_STRIP]
    for hero in (HERO2, HERO3):
        all_text += [hero["strip"], hero["kicker"], hero["headline"],
                     hero["body"], hero["bottom"]]
    for card in CARDS:
        all_text += [card["strip"], card["kicker"], card["headline"],
                     card["body"], card["src"]]
    for text, src in BRIEFS:
        all_text += [text, src]
    for s in all_text:
        for ch in s:
            if ord(ch) > 127 and ch not in covered:
                bad.append("uncovered char %r in %r" % (ch, s[:40]))
                break
    # Vertical budget: footer must end by 1024.
    bottom = 1013 + 10
    if bottom > 1024:
        bad.append("bottom budget %.0f px overflows 1024" % bottom)
    if bad:
        raise ValueError("LAYOUT CHECK FAILED: " + "; ".join(bad))
    print("LAYOUT CHECK OK: 30 briefs fit 3 cols, 13 cards fit 2+2 lines, "
          "DATE CHECK 2 lines, pins 3-14 %.1f px apart, bottom %.0f/1024"
          % (d34, bottom))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    check_layout(d)
    draw_masthead(d)
    draw_title(d)
    draw_utc(d)
    draw_stats(d)
    draw_region(d)
    draw_hero1(d)
    draw_hero_side(d, HERO2, "tanker", 170, 254)
    draw_hero_side(d, HERO3, "kyiv", 258, 342)
    # 12 cards in the 4x3 grid; the 13th card (Libya) sits in the map
    # band beside the map (rank-3 device: a card in the map row) —
    # 13 cards do not fit a 4x3 grid, and a 4th card row is over budget.
    for i, card in enumerate(CARDS[:12]):
        col, row = i % 4, i // 4
        draw_card(d, card, 10 + col * 253, 346 + row * 120)
    draw_card(d, CARDS[12], 570, 718)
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
