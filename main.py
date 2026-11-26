#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE - Wednesday 25 November 2026.

Pure-stdlib renderer: draws a 1024x1024 newspaper front page summing up
Wednesday 25 November 2026 world news (47 dated stories, 10 regions,
2 pictured scenes, a UTC timeline strip and a count bar), rendered at
2x supersample (2048x2048) and box-downscaled to 1024x1024.

All text uses a hand-built 5x7 pixel font drawn in this file. All
pictures are flat coloured shapes drawn in code - no text inside any
illustration. No network, no third-party packages, deterministic:
two runs write byte-identical entry.png.

Usage:  MAKEFUN_OUTPUT_DIR=out python3 main.py
        (default output dir is /output)
"""
import os
import struct
import zlib

S = 2                      # supersample factor
W = 1024 * S
H = 1024 * S

# ---------------------------------------------------------------- font -----
# 5x7 pixel glyphs, "#" = on. Uppercase + digits + punctuation only;
# every string drawn is upper-cased by draw_text().
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "10010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}

# ------------------------------------------------------------- palette -----
PAPER = (250, 247, 238)
INK = (18, 18, 20)
RED = (190, 18, 40)
NAVY = (16, 48, 92)
SKY = (64, 140, 205)
SEA = (18, 92, 138)
SAND = (232, 197, 120)
GREY = (92, 92, 96)
LGREY = (214, 210, 200)
WHITE = (255, 255, 255)
ORANGE = (238, 120, 20)
GREEN = (22, 128, 66)
GOLD = (196, 148, 20)
TEAL = (0, 128, 128)
PURPLE = (96, 52, 148)
BROWN = (128, 78, 32)

# -------------------------------------------------------------- canvas -----
PX = bytearray(W * H * 3)


def rect(x, y, w, h, rgb):
    x0 = max(0, int(x)); y0 = max(0, int(y))
    x1 = min(W, int(x + w)); y1 = min(H, int(y + h))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(rgb) * (x1 - x0)
    for yy in range(y0, y1):
        off = (yy * W + x0) * 3
        PX[off:off + len(row)] = row


def disc(cx, cy, r, rgb):
    cx = int(cx); cy = int(cy); r = int(r)
    for yy in range(cy - r, cy + r + 1):
        if 0 <= yy < H:
            dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
            rect(cx - dx, yy, 2 * dx + 1, 1, rgb)


def tri(x, y, w, h, rgb, up=True):
    steps = int(h)
    for i in range(steps):
        t = i / max(1, steps - 1)
        ww = w * (t if up else 1 - t)
        rect(x + (w - ww) / 2, y + i, ww, 1, rgb)


def text_w(s, size):
    return len(s) * 6 * size - size


def draw_text(x, y, s, size, rgb, align="l", bold=False):
    s = s.upper()
    if align == "c":
        x = x - text_w(s, size) // 2
    elif align == "r":
        x = x - text_w(s, size)
    for ch in s:
        g = GLYPHS.get(ch, GLYPHS[" "])
        for r in range(7):
            rowbits = g[r]
            for c in range(5):
                if rowbits[c] == "1":
                    rect(x + c * size, y + r * size, size, size, rgb)
                    if bold:
                        rect(x + c * size + size // 2, y + r * size,
                             size, size, rgb)
        x += 6 * size
    return x


def wrap(s, size, maxw):
    words = s.split()
    lines = []
    cur = ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(t, size) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------- scenes ----
def scene_tanker(x, y, w, h):
    """Strait of Hormuz: tanker, mine blast, smoke."""
    rect(x, y, w, h, (120, 178, 224))                    # sky
    disc(x + w * 0.82, y + h * 0.16, h * 0.07, GOLD)     # sun
    rect(x, y + h * 0.55, w, h * 0.45, SEA)              # sea
    for i in range(6):                                   # wave lines
        rect(x + (i * 173) % int(w), y + h * (0.62 + 0.07 * (i % 3)),
             w * 0.10, 3, (90, 170, 210))
    hx, hy, hw = x + w * 0.16, y + h * 0.44, w * 0.52    # hull
    rect(hx, hy, hw, h * 0.11, (30, 30, 34))
    rect(hx, hy, hw, h * 0.025, RED)
    rect(hx + hw * 0.06, hy - h * 0.10, hw * 0.80, h * 0.10, (96, 60, 30))
    rect(hx + hw * 0.84, hy - h * 0.20, hw * 0.10, h * 0.20, (70, 74, 82))
    rect(hx + hw * 0.865, hy - h * 0.27, hw * 0.05, h * 0.07, INK)
    bx, by = x + w * 0.76, y + h * 0.52                   # blast
    disc(bx, by, h * 0.075, ORANGE)
    disc(bx, by, h * 0.045, (255, 205, 60))
    disc(bx, by - h * 0.10, h * 0.05, (120, 120, 124))   # smoke
    disc(bx + w * 0.03, by - h * 0.17, h * 0.065, (150, 150, 154))
    disc(x + w * 0.30, y + h * 0.60, h * 0.028, INK)     # mine
    disc(x + w * 0.55, y + h * 0.66, h * 0.028, INK)     # mine


def scene_rocket(x, y, w, h):
    """Shenzhou-24 launch: rocket, flame, gantry, stars."""
    rect(x, y, w, h, (14, 22, 54))                       # night sky
    for i in range(26):                                  # stars
        rect(x + (i * 197) % int(w), y + (i * 89) % int(h * 0.6),
             3, 3, WHITE)
    disc(x + w * 0.85, y + h * 0.14, h * 0.055, (226, 228, 235))  # moon
    gx = x + w * 0.60                                    # gantry
    rect(gx, y + h * 0.18, w * 0.035, h * 0.62, (110, 116, 128))
    rect(gx - w * 0.06, y + h * 0.30, w * 0.16, h * 0.02, (110, 116, 128))
    rect(gx - w * 0.06, y + h * 0.50, w * 0.16, h * 0.02, (110, 116, 128))
    rx, rw = x + w * 0.40, w * 0.13                      # rocket body
    rect(rx, y + h * 0.24, rw, h * 0.46, WHITE)
    tri(rx, y + h * 0.10, rw, h * 0.14, RED)             # nose
    rect(rx, y + h * 0.40, rw, h * 0.05, RED)            # band
    disc(rx + rw // 2, y + h * 0.55, rw * 0.22, SKY)     # window
    tri(rx - rw * 0.45, y + h * 0.58, rw * 0.45, h * 0.12, RED, up=False)
    tri(rx + rw, y + h * 0.58, rw * 0.45, h * 0.12, RED, up=False)
    tri(rx + rw * 0.15, y + h * 0.70, rw * 0.7, h * 0.16, ORANGE)  # flame
    tri(rx + rw * 0.30, y + h * 0.70, rw * 0.4, h * 0.11, (255, 205, 60))
    rect(x, y + h * 0.80, w, h * 0.20, (36, 40, 48))     # ground
    disc(x + w * 0.46, y + h * 0.86, w * 0.10, (170, 170, 175))  # smoke
    disc(x + w * 0.60, y + h * 0.89, w * 0.13, (150, 150, 156))


def scene_chart(x, y, w, h):
    """Falling market line."""
    rect(x, y, w, h, (24, 26, 34))
    pts = [(0.04, 0.22), (0.20, 0.30), (0.36, 0.26), (0.52, 0.48),
           (0.68, 0.44), (0.84, 0.66), (0.96, 0.78)]
    for i in range(len(pts) - 1):
        x0, y0 = x + pts[i][0] * w, y + pts[i][1] * h
        x1, y1 = x + pts[i + 1][0] * w, y + pts[i + 1][1] * h
        steps = 26
        for k in range(steps):
            t = k / steps
            disc(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), 3, RED)
    tri(x + w * 0.86, y + h * 0.70, w * 0.10, h * 0.16, RED, up=False)


# ---------------------------------------------------------------- data -----
# (headline, detail) per story; all from 25 Nov 2026 reporting.
REGIONS = [
    ("MIDDLE EAST", RED, [
        ("TWO TANKERS HIT NAVAL MINES IN STRAIT OF HORMUZ",
         "IRGC SAYS SHIPS USED UNAUTHORISED ROUTE; BOTH CAUGHT FIRE"),
        ("HOUTHIS CLAIM STRIKE ON SAUDI RAS TANURA REFINERY",
         "FIRES REPORTED AT SAUDI ARABIA'S BIGGEST OIL REFINERY"),
        ("STRIKE ON RIYADH SKYSCRAPER INJURES 11 PEOPLE",
         "SAUDI CIVIL DEFENCE BLAMES HOUTHI ATTACK ON CAPITAL"),
        ("ISRAELI STRIKE KILLS HAMAS SECURITY CHIEF IN GAZA",
         "MOHAMMAD ABUELOUF DIED WITH HIS WIFE AND TWO CHILDREN"),
        ("NINE KILLED IN GAZA STRIKES, MINISTER AMONG DEAD",
         "DEPUTY EDUCATION MINISTER KILLED, MEDICS SAY"),
        ("US TELLS ITS CITIZENS TO LEAVE IRAN AT ONCE",
         "EMBASSY WARNS TEHRAN AND ALLIES MAY TARGET US INTERESTS"),
    ]),
    ("BUSINESS + MARKETS", GREEN, [
        ("NVIDIA SLIDES 3.9 PERCENT AS AI DOUBTS RETURN",
         "CLOSES AT $149.30 ON HOT INFLATION AND TARIFF FEARS"),
        ("ASIA AI SELLOFF: KOSPI -5, NIKKEI -3 PERCENT",
         "SAMSUNG AND SK HYNIX EACH FALL OVER 9 PERCENT IN SEOUL"),
        ("US PCE INFLATION RUNS AT 3.8 PERCENT A YEAR",
         "OCTOBER PRICE INDEX KEEPS RATE-CUT HOPES IN CHECK"),
        ("EASYJET PROFIT FALLS 89 PERCENT ON FUEL COSTS",
         "244M POUND FUEL HIT SPEEDS RETIREMENT OF OLD JETS"),
        ("AMAZON BUYS DECART IN BID TO RIVAL NVIDIA",
         "DEAL BETS ON SOFTWARE TO CLOSE THE AI CHIP GAP"),
    ]),
    ("EUROPE", NAVY, [
        ("EU PARLIAMENT VOTES TO LOOSEN NATURE LAWS",
         "CENTRE-RIGHT SIDES WITH RIGHT WING 367-268 ON HABITATS"),
        ("BRUSSELS UNVEILS 50BN EURO QUANTUM TECH PUSH",
         "SOVEREIGN TECH FUND TO TAKE STAKES IN EUROPEAN FIRMS"),
        ("EUROZONE INFLATION RISES TO 4.0 PERCENT",
         "EUROSTAT DATA LANDS AS LEADERS GATHER ON BUDGET"),
        ("UK TELLS 100,000 VETERANS TO PREPARE FOR RECALL",
         "WARNING ISSUED AMID RISING TENSIONS WITH RUSSIA"),
        ("FAR-RIGHT LEADS POLLS BEFORE SPAIN SNAP ELECTION",
         "PARTIES TOP SURVEYS AHEAD OF SUNDAY'S VOTE"),
        ("COURT: EU MUST SET TIMELINE TO BAN CAGED FARMING",
         "JUDGES SAY COMMISSION MISSED ITS OWN 2023 DEADLINE"),
    ]),
    ("ASIA-PACIFIC", TEAL, [
        ("SHENZHOU-24 LIFTS OFF, FIRST PAKISTANI IN ORBIT",
         "CHINA CARRIES PAKISTAN'S FIRST ASTRONAUT INTO SPACE"),
        ("AUSTRALIA, SOLOMONS SIGN LANDMARK SECURITY TREATY",
         "PACT BARS ANY FOREIGN MILITARY BASE ON THE ISLANDS"),
        ("NORTH KOREA EXPELS SWISS ENVOY OVER SANCTIONS",
         "KIM SIGNALS NUCLEAR PROGRESS, PLANS LARGER ARSENAL"),
        ("UN COURT: MYANMAR COMMITTED ROHINGYA GENOCIDE",
         "WORLD COURT CONDEMNS MYANMAR OVER THE ATROCITIES"),
        ("KARACHI BUILDING COLLAPSE: 4 DEAD, 17 MISSING",
         "RESCUERS SEARCH RUBBLE OF FALLEN BLOCK IN PAKISTAN"),
        ("SOUTH KOREA EDUCATION MINISTER QUITS IN SCANDAL",
         "CHOI KYO-JIN RESIGNS OVER EXAM CHEATING AFFAIR"),
    ]),
    ("UKRAINE + RUSSIA", PURPLE, [
        ("UKRAINE SAYS ITS DRONES SANK RUSSIAN WARSHIP",
         "SHIP HIT IN LIBYAN PORT; FIVE JETS DAMAGED AT AIRBASE"),
        ("RUSSIAN STRIKES KILL TWO IN ODESA, HIT KYIV",
         "CHILD AMONG INJURED AS APARTMENT BLOCK BURNS"),
        ("KYIV, MOSCOW PREPARE LARGEST PRISONER SWAP",
         "FIRST STAGE POSSIBLE BY EARLY DECEMBER, BUDANOV SAYS"),
        ("ZELENSKY: UKRAINE NEEDS 115BN EUROS FOR 2027",
         "US PAUSES PATRIOT SUPPLIES AS EUROPE DEBATES AID"),
        ("LEAKED DATA: 490,334 RUSSIAN SOLDIERS DEAD",
         "BBC ANALYSIS OF LEAKED RUSSIAN GOVERNMENT FIGURES"),
    ]),
    ("AMERICAS", BROWN, [
        ("TRUMP UNVEILS NEW TARIFFS ON 14 PARTNERS",
         "15 PERCENT ON EU GOODS, UP TO 35 PERCENT ON VIETNAM"),
        ("US JURY CONVICTS HUAWEI OF STEALING SECRETS",
         "GUILTY OF CONSPIRACY AND BANK FRAUD, NOT RACKETEERING"),
        ("COLOMBIA FREES ALL HOSTAGES IN CARTAGENA SIEGE",
         "FORCES END SUPERMARKET STANDOFF, ONE GUNMAN KILLED"),
        ("ABREGO GARCIA LEAVES US FOR SPAIN AFTER 20 MONTHS",
         "DEPORTATION SYMBOL ENDS FIGHT WITH VOLUNTARY EXIT"),
        ("US PAUSES JOINT MILITARY OPERATIONS WITH ECUADOR",
         "WASHINGTON REVIEWS LETHAL ECUADORIAN OPERATION"),
        ("US JOBLESS CLAIMS FALL MORE THAN EXPECTED",
         "LABOUR MARKET HOLDS UP BEFORE THANKSGIVING"),
    ]),
]

BOTTOM = [
    ("AFRICA", ORANGE, [
        ("RSF DRONE STRIKES KILL 19 CIVILIANS IN SUDAN", ""),
        ("FIRE ON CAIRO ROAD KILLS AT LEAST 30 PEOPLE", ""),
        ("EU, MAURITANIA RENEW FISHING DEAL FOR 4 YEARS", ""),
    ]),
    ("TECH + SCIENCE", SKY, [
        ("AMAZON: AI-AGENT HACKERS HIT UNIVERSITY SERVER", ""),
        ("ANTHROPIC SHARES FALL BELOW LAUNCH PRICE", ""),
        ("ROCHE CANCER PILL WINS SECOND US APPROVAL", ""),
    ]),
    ("SPORT + CULTURE", GOLD, [
        ("COURT RESTORES AFRICA CUP TITLE TO SENEGAL", ""),
        ("AP JOURNALISTS IN GAZA WIN RORY PECK PRIZE", ""),
        ("STARS DEFEND DIRECTOR PANAHI, SENTENCED IN IRAN", ""),
    ]),
    ("CLIMATE + HEALTH", GREEN, [
        ("POPE LEO XIV FAULTS COP31 TALKS FAILURE", ""),
        ("WFP: WARS PUT FOOD AID FOR MILLIONS AT RISK", ""),
        ("UN: HIV PROGRESS AT RISK FROM FUNDING CUTS", ""),
        ("FIVE WOMEN KILLED EVERY HOUR BY PARTNERS, KIN", ""),
    ]),
]

TIMELINE = [
    (0.02, "SHENZHOU-24 UP"),
    (0.16, "KOSPI -5%"),
    (0.30, "EU NATURE VOTE"),
    (0.44, "HUAWEI GUILTY"),
    (0.56, "HORMUZ MINES"),
    (0.68, "KARACHI FALLS"),
    (0.80, "NVIDIA -3.9%"),
    (0.92, "CARTAGENA FREE"),
]

N_STORIES = sum(len(r[2]) for r in REGIONS) + sum(len(b[2]) for b in BOTTOM)
N_REGIONS = len(REGIONS) + len(BOTTOM)


# ---------------------------------------------------------------- draw -----
def section(x, y, w, name, color, stories, detail=True):
    rect(x, y, w, 40, color)
    draw_text(x + 12, y + 6, name, 4, WHITE, bold=True)
    draw_text(x + w - 12, y + 6, str(len(stories)), 4, WHITE,
              align="r", bold=True)
    y += 52
    for si, (head, det) in enumerate(stories):
        for ln in wrap(head, 4, w - 8):
            draw_text(x + 4, y, ln, 4, INK, bold=True)
            y += 30
        if detail and det and si == 0:
            for ln in wrap(det, 3, w - 8)[:1]:
                draw_text(x + 4, y, ln, 3, GREY)
                y += 25
        y += 6
    return y


def main():
    rect(0, 0, W, H, PAPER)
    # masthead
    draw_text(W // 2, 26, "THE WORLD IN ONE PAGE", 11, INK,
              align="c", bold=True)
    rect(24, 118, W - 48, 6, INK)
    draw_text(W // 2, 136, "WEDNESDAY 25 NOVEMBER 2026", 7, RED,
              align="c", bold=True)
    # count bar
    rect(0, 196, W, 48, INK)
    bar = "%d STORIES | %d REGIONS | 25 NOV 2026 | ALL TIMES UTC | DATE-CHECKED" % (
        N_STORIES, N_REGIONS)
    draw_text(W // 2, 208, bar, 4, WHITE, align="c", bold=True)
    # timeline strip
    ty = 306
    rect(24, ty + 16, W - 48, 4, NAVY)
    for hh in range(0, 25, 4):
        tx = 24 + (W - 48) * hh // 24
        rect(tx, ty + 8, 3, 20, NAVY)
        draw_text(tx, ty + 36, "%02d" % hh, 3, GREY, align="c")
    for i, (frac, label) in enumerate(TIMELINE):
        tx = 24 + int((W - 48) * frac)
        disc(tx, ty + 18, 7, RED)
        ly2 = ty - 56 if i % 2 else ty - 28
        half = text_w(label, 3) // 2
        lx = min(max(tx, 24 + half), W - 24 - half)
        draw_text(lx, ly2, label, 3, INK, align="c")
    # lead band: two pictured scenes
    ly, lh = 372, 280
    scene_tanker(24, ly, 968, lh)
    scene_rocket(1032, ly, 968, lh)
    rect(24, ly + lh, 968, 100, PAPER)
    for i, ln in enumerate(wrap(
            "TANKERS MINED IN HORMUZ AS GULF TENSIONS ERUPT", 5, 950)):
        draw_text(36, ly + lh + 6 + i * 40, ln, 5, INK, bold=True)
    draw_text(36, ly + lh + 82,
              "IRGC: TWO SHIPS HIT MINES ON UNAUTHORISED ROUTE", 3, GREY)
    rect(1032, ly + lh, 968, 100, PAPER)
    for i, ln in enumerate(wrap(
            "SHENZHOU-24 CARRIES FIRST PAKISTANI TO ORBIT", 5, 950)):
        draw_text(1044, ly + lh + 6 + i * 40, ln, 5, INK, bold=True)
    draw_text(1044, ly + lh + 82,
              "CHINA LAUNCHES CREW OF THREE ON HISTORIC FLIGHT", 3, GREY)
    # region grid: 3 columns, 2 sections each
    gy = 756
    cols = [(24, REGIONS[0], REGIONS[1]), (692, REGIONS[2], REGIONS[3]),
            (1360, REGIONS[4], REGIONS[5])]
    colw = 640
    bottom_y = gy
    for cx, sec_a, sec_b in cols:
        y1 = section(cx, gy, colw, sec_a[0], sec_a[1], sec_a[2])
        y2 = section(cx, y1 + 2, colw, sec_b[0], sec_b[1], sec_b[2])
        bottom_y = max(bottom_y, y2)
    # bottom band: 4 mini sections
    by = 1764
    rect(24, by - 14, W - 48, 4, INK)
    bw = 476
    for i, (name, color, stories) in enumerate(BOTTOM):
        bx = 24 + i * (bw + 16)
        rect(bx, by, bw, 36, color)
        draw_text(bx + 10, by + 5, name, 4, WHITE, bold=True)
        yy = by + 48
        for head, _det in stories:
            for ln in wrap(head, 3, bw - 6)[:2]:
                draw_text(bx + 2, yy, ln, 3, INK, bold=True)
                yy += 24
            yy += 6
    return downscale_png()


def downscale_png():
    # box downscale 2x2 then encode PNG
    ow, oh = W // S, H // S
    out = bytearray(ow * oh * 3)
    for yy in range(oh):
        for xx in range(ow):
            r = g = b = 0
            for dy in range(S):
                base = ((yy * S + dy) * W + xx * S) * 3
                for dx in range(S):
                    o = base + dx * 3
                    r += PX[o]; g += PX[o + 1]; b += PX[o + 2]
            n = S * S
            oo = (yy * ow + xx) * 3
            out[oo] = r // n; out[oo + 1] = g // n; out[oo + 2] = b // n
    raw = bytearray()
    stride = ow * 3
    for yy in range(oh):
        raw.append(0)
        raw += out[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", ow, oh, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


if __name__ == "__main__":
    data = main()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote", path, len(data), "bytes;",
          N_STORIES, "stories,", N_REGIONS, "regions")
