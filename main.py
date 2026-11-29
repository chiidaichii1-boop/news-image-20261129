"""news-image-20261129: draw a newspaper front page summing up the world
news of Sunday 29 November 2026 and write it to /output/entry.png.

Pure standard library only (zlib, struct, os). No clock reads, no
randomness, no network: two runs write byte-identical PNGs.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (247, 243, 232)
INK = (26, 26, 26)
NAVY = (31, 58, 95)
RED = (176, 42, 48)
GOLD = (198, 158, 62)
GREY = (110, 108, 100)
LIGHT = (233, 228, 214)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font
# Hand-drawn 5x7 bitmap glyphs. "#" is a filled pixel.
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", "     ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    "-": ("     ", "     ", "     ", " ####", "     ", "     ", "     "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    "(": ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ")": ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    "/": ("    #", "   # ", "   # ", "  #  ", " #   ", " #   ", "#    "),
    "%": ("##  #", "## # ", "   # ", "  #  ", " #   ", "#  ##", "#  ##"),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "+": ("     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "),
    "*": ("     ", " # # ", "  #  ", "#####", "  #  ", " # # ", "     "),
}


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def rect_outline(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d2 <= r * r:
                    self.set(xx, yy, c)


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "#":
                    cv.fill_rect(cx + col_i * scale, y + row_i * scale,
                                 scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color)


def wrap(s, max_chars):
    words = s.split()
    lines = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_chars, leading):
    for line in wrap(s, max_chars):
        draw_text(cv, x, y, line, scale, color)
        y += 7 * scale + leading
    return y


# ---------------------------------------------------------------- png
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- icons
def draw_ship(cv, cx, cy, c):
    # hull
    cv.line(cx - 22, cy + 6, cx + 22, cy + 6, c)
    cv.line(cx - 22, cy + 6, cx - 14, cy + 16, c)
    cv.line(cx - 14, cy + 16, cx + 14, cy + 16, c)
    cv.line(cx + 14, cy + 16, cx + 22, cy + 6, c)
    cv.line(cx - 6, cy + 6, cx - 6, cy - 14, c)
    cv.line(cx - 6, cy - 14, cx + 12, cy - 6, c)
    cv.line(cx - 6, cy - 6, cx + 12, cy - 6, c)
    cv.line(cx - 26, cy + 22, cx - 14, cy + 22, c)
    cv.line(cx - 6, cy + 22, cx + 6, cy + 22, c)
    cv.line(cx + 14, cy + 22, cx + 26, cy + 22, c)


def draw_ballot(cv, cx, cy, c, s=1):
    cv.rect_outline(cx - 20 * s, cy - 8 * s, 40 * s, 26 * s, c, 2)
    cv.hline(cx - 20 * s, cy - 8 * s, 40 * s, c, 3)
    cv.line(cx - 8 * s, cy - 8 * s, cx - 8 * s, cy - 18 * s, c)
    cv.line(cx - 8 * s, cy - 18 * s, cx + 8 * s, cy - 18 * s, c)
    cv.line(cx + 8 * s, cy - 18 * s, cx + 8 * s, cy - 8 * s, c)
    cv.line(cx - 10 * s, cy + 5 * s, cx - 3 * s, cy + 12 * s, c)
    cv.line(cx - 3 * s, cy + 12 * s, cx + 12 * s, cy - 4 * s, c)


def draw_burst(cv, cx, cy, c):
    for dx, dy in ((0, -20), (14, -14), (20, 0), (14, 14),
                   (0, 20), (-14, 14), (-20, 0), (-14, -14)):
        cv.line(cx, cy, cx + dx, cy + dy, c)
    cv.disc(cx, cy, 5, c)


def draw_drone(cv, cx, cy, c):
    cv.fill_rect(cx - 8, cy - 5, 16, 10, c)
    for dx, dy in ((-18, -12), (18, -12), (-18, 12), (18, 12)):
        cv.line(cx, cy, cx + dx, cy + dy, c)
        cv.ring(cx + dx, cy + dy, 6, c, 2)
    cv.disc(cx, cy, 3, PAPER)


def draw_plane(cv, cx, cy, c):
    cv.line(cx - 24, cy + 10, cx + 24, cy - 8, c)
    cv.line(cx + 24, cy - 8, cx + 10, cy + 12, c)
    cv.line(cx + 10, cy + 12, cx - 24, cy + 10, c)
    cv.line(cx - 2, cy + 2, cx - 14, cy + 18, c)
    cv.line(cx - 14, cy + 18, cx - 6, cy + 4, c)


def draw_balloon(cv, cx, cy, c):
    cv.disc(cx, cy - 6, 14, c)
    cv.line(cx, cy + 8, cx, cy + 20, c)
    cv.rect_outline(cx - 6, cy + 20, 12, 8, c, 2)


ICONS = {
    "ship": draw_ship,
    "ballot": draw_ballot,
    "burst": draw_burst,
    "drone": draw_drone,
    "plane": draw_plane,
    "balloon": draw_balloon,
}

# ---------------------------------------------------------------- stories
LEAD_HEADLINE = ("KMT WINS TAIWAN LOCAL ELECTIONS",
                 "NUCLEAR VOTE PASSES WITH 62% YES")
LEAD_BODY = ("The opposition Kuomintang took 11 of 22 mayor and county "
             "posts against 10 for the ruling DPP. Voters also backed "
             "restarting nuclear power: 7.4 million yes to 4.6 million no.")

PANELS = [
    ("STRAIT OF HORMUZ", RED, "ship",
     "TANKERS HIT BY MINES AS GULF TENSIONS RISE",
     "Two tankers exploded and caught fire after hitting mines near "
     "Khasab. Iran vowed to keep the strait sealed as the US seized "
     "another ship."),
    ("SPAIN", NAVY, "ballot",
     "SPAIN VOTES IN SNAP GENERAL ELECTION",
     "38.7 million voters choose 350 Congress seats today. Polls "
     "favour the conservative People's Party in the race for a "
     "majority."),
    ("AFGHANISTAN", RED, "burst",
     "BLAST NEAR SCHOOL KILLS 10, WOUNDS 110",
     "An explosion at a mining-explosives depot beside a school in "
     "Asadabad, Kunar. Most of the hurt are children."),
    ("UKRAINE", NAVY, "drone",
     "DRONE STRIKES KILL CIVILIANS IN UKRAINE",
     "Russian drones killed at least ten civilians, seven in Nizhyn. "
     "Kyiv says its sea drones sank the Russian corvette Merkury."),
    ("MYANMAR", RED, "plane",
     "AIRSTRIKES KILL ABOUT 60, WEDDING HIT",
     "Witnesses say three days of strikes killed about 60 people, "
     "21 of them at a wedding venue in Moe Bye."),
    ("UNITED STATES", GOLD, "balloon",
     "100TH MACY'S PARADE MARCHES AT LAST",
     "Delayed a day by a Thanksgiving storm, the centenary parade "
     "stepped off in New York: 2.5 miles, 100 balloons."),
]

# ---------------------------------------------------------------- layout
def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    cv.rect_outline(8, 8, WIDTH - 16, HEIGHT - 16, INK, 3)

    # masthead
    cv.fill_rect(14, 14, WIDTH - 28, 132, NAVY)
    draw_text_centered(cv, WIDTH // 2, 34, "THE WORLD TODAY", 6, WHITE)
    cv.fill_rect(WIDTH // 2 - 180, 108, 360, 3, GOLD)
    draw_text_centered(cv, WIDTH // 2, 120, "SUNDAY, 29 NOVEMBER 2026",
                       2, GOLD)

    # lead story
    y = 168
    draw_text(cv, 28, y, "LEAD STORY  -  TAIWAN", 2, RED)
    y += 34
    for line in LEAD_HEADLINE:
        draw_text(cv, 28, y, line, 3, INK)
        y += 7 * 3 + 6
    y += 4
    draw_para(cv, 28, y, LEAD_BODY, 2, INK, 50, 4)
    draw_ballot(cv, 887, 245, NAVY, 2)
    cv.rect_outline(812, 190, 150, 110, NAVY, 2)
    draw_text_centered(cv, 887, 308, "TAIPEI", 1, NAVY)

    # divider
    cv.hline(28, 336, WIDTH - 56, INK, 2)

    # story grid: 2 columns x 3 rows
    px, py = 28, 352
    pw, ph = 470, 198
    gx, gy = 16, 14
    for i, (kicker, accent, icon, headline, body) in enumerate(PANELS):
        x = px + (i % 2) * (pw + gx)
        yy = py + (i // 2) * (ph + gy)
        cv.rect_outline(x, yy, pw, ph, INK, 2)
        cv.fill_rect(x, yy, pw, 6, accent)
        draw_text(cv, x + 16, yy + 18, kicker, 1, accent)
        hy = yy + 40
        for line in wrap(headline, 34):
            draw_text(cv, x + 16, hy, line, 2, INK)
            hy += 7 * 2 + 4
        draw_para(cv, x + 16, hy + 6, body, 1, INK, 68, 3)
        ICONS[icon](cv, x + pw - 44, yy + ph - 40, accent)

    # footer
    draw_text_centered(cv, WIDTH // 2, 982,
                       "SUMMARY OF NEWS REPORTED ON SUNDAY 29 NOVEMBER 2026",
                       1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    _in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    write_png(cv, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
