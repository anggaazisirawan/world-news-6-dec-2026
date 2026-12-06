"""Render entry.png: a one-page broadsheet summing up the world news of
Sunday 6 December 2026. Run locally with PIL (not needed by the entry):
    python3 render.py
Writes entry.png (1024x1024, PNG) next to this file.
The entry itself is main.py, which only copies entry.png to /output.
All facts below were checked against Dec 6 2026 news roundups (BBC/Reuters/
AP/Al Jazeera via Jist Feed, SimpleLife, Arab News, Saudi Gazette).
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (20, 32, 43)
NAVY = (16, 42, 67)
NAVY2 = (24, 58, 88)
GOLD = (201, 162, 39)
RED = (180, 35, 24)
TEAL = (14, 124, 123)
WHITE = (255, 255, 255)
GREY = (90, 98, 108)
CARD = (255, 255, 255)
LINE = (200, 192, 172)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, text, fnt, color, max_w, leading=None):
    lines = wrap(draw, text, fnt, max_w)
    lh = leading or int(fnt.size * 1.18)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += lh
    return y


def rounded_card(draw, box, fill, outline=LINE, radius=10):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)


# ---------------------------------------------------------------- icons
def icon_jet(d, cx, cy, r, bg):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    # sea waves
    for i, yy in enumerate((cy + 14, cy + 24)):
        d.arc([cx - r + 6, yy - 8, cx + r - 6, yy + 8], 0, 180, fill=WHITE, width=4)
    # jet silhouette, nose to the right, wings swept back
    d.polygon([(cx - 24, cy - 6), (cx + 6, cy - 10), (cx + 28, cy - 2),
               (cx + 6, cy + 2), (cx - 2, cy + 12), (cx - 10, cy + 2),
               (cx - 24, cy + 2)], fill=WHITE)


def icon_mine(d, cx, cy, r, bg):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    d.polygon([(cx - 30, cy + 22), (cx - 8, cy - 18), (cx + 6, cy + 6),
               (cx + 16, cy - 10), (cx + 30, cy + 22)], fill=WHITE)
    d.ellipse([cx + 14, cy - 26, cx + 26, cy - 14], fill=(255, 214, 90))


def icon_fire(d, cx, cy, r, bg):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    # tunnel arch
    d.pieslice([cx - 26, cy - 20, cx + 26, cy + 28], 180, 360, fill=(40, 40, 48))
    d.rectangle([cx - 26, cy + 2, cx + 26, cy + 26], fill=(40, 40, 48))
    # flame
    d.polygon([(cx, cy - 16), (cx + 10, cy + 2), (cx + 4, cy + 10),
               (cx - 4, cy + 10), (cx - 10, cy + 2)], fill=(255, 140, 0))
    d.polygon([(cx, cy - 6), (cx + 5, cy + 6), (cx - 5, cy + 6)], fill=(255, 220, 80))


def icon_gavel(d, cx, cy, r, bg):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    d.rounded_rectangle([cx - 24, cy - 14, cx + 24, cy - 2], radius=4, fill=WHITE)
    d.rectangle([cx - 3, cy - 2, cx + 3, cy + 20], fill=WHITE)
    d.rounded_rectangle([cx - 18, cy + 20, cx + 18, cy + 26], radius=3, fill=WHITE)


def icon_ballot(d, cx, cy, r, bg):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    d.rounded_rectangle([cx - 24, cy - 4, cx + 24, cy + 24], radius=4, fill=WHITE)
    d.rectangle([cx - 10, cy - 12, cx + 10, cy - 4], fill=WHITE)
    for mx, my, col in ((-14, -20, (220, 60, 50)), (0, -26, (60, 130, 220)),
                        (14, -20, (240, 200, 60))):
        d.ellipse([cx + mx - 7, cy + my - 7, cx + mx + 7, cy + my + 7], fill=col)


def icon_tent(d, cx, cy, r, bg):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg)
    d.polygon([(cx - 28, cy + 22), (cx, cy - 18), (cx + 28, cy + 22)], fill=WHITE)
    d.polygon([(cx - 8, cy + 22), (cx, cy + 2), (cx + 8, cy + 22)], fill=bg)
    for dx in (-18, 0, 18):
        d.line([cx + dx, cy - 26, cx + dx - 3, cy - 16], fill=WHITE, width=3)


def lead_scene(img, x, y, w, h):
    """Dusk Red Sea port: sea, cranes, missile trail and burst.
    Drawn on its own layer so nothing escapes the scene's rounded frame."""
    layer = Image.new("RGB", (w, h), (23, 52, 84))
    d = ImageDraw.Draw(layer)
    # sky stars
    for sx, sy in ((30, 22), (90, 14), (150, 30), (210, 12), (260, 26)):
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD)
    # missile trail: a parabola from lower left up to the burst
    bx, by = w - 78, 52
    pts = []
    for t in range(0, 101, 5):
        px = 10 + (bx - 10) * t / 100.0
        py = (h - 90) - ((h - 90) - by) * (t / 100.0) ** 0.7
        pts.append((px, py))
    d.line(pts, fill=(255, 200, 80), width=5, joint="curve")
    # burst at the end of the trail
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([bx, by, bx + 24 * math.cos(a), by + 24 * math.sin(a)],
               fill=(255, 190, 60), width=4)
    d.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=(255, 230, 140))
    # cranes
    for cx0 in (24, 110, 196):
        d.line([cx0, h - 70, cx0, h - 150], fill=(180, 195, 210), width=6)
        d.line([cx0, h - 150, cx0 + 70, h - 128], fill=(180, 195, 210), width=5)
        d.line([cx0 + 70, h - 128, cx0 + 70, h - 96], fill=(180, 195, 210), width=3)
    # sea
    d.rectangle([0, h - 70, w, h], fill=(14, 90, 120))
    for wy in (h - 52, h - 30, h - 12):
        for wx in range(12, w - 20, 44):
            d.arc([wx, wy - 6, wx + 28, wy + 6], 180, 360, fill=(160, 210, 230), width=3)
    # ship
    d.rectangle([30, h - 96, 150, h - 70], fill=(120, 40, 36))
    d.rectangle([60, h - 116, 120, h - 96], fill=(220, 220, 210))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], radius=12, fill=255)
    img.paste(layer, (x, y), mask)


def panel(d, x, y, w, h, accent, kicker, headline, body, icon_fn):
    rounded_card(d, [x, y, x + w, y + h], CARD)
    d.rectangle([x + 10, y, x + w - 10, y + 7], fill=accent)
    d.text((x + 16, y + 18), kicker, font=font(SANS_B, 17), fill=accent)
    icon_fn(d, x + w - 44, y + 52, 30, accent)
    yy = draw_text_block(d, x + 16, y + 46, headline, font(SERIF, 30),
                         INK, w - 110, leading=34)
    draw_text_block(d, x + 16, yy + 8, body, font(SANS, 20), (52, 60, 70),
                    w - 32, leading=25)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.rectangle([0, 0, W, 148], fill=NAVY)
    d.rectangle([0, 148, W, 152], fill=GOLD)
    d.text((W // 2, 16), "THE WORLD IN ONE DAY", font=font(SERIF, 58),
           fill=WHITE, anchor="ma")
    d.text((W // 2, 88), "SUNDAY  •  6 DECEMBER 2026", font=font(SANS_B, 30),
           fill=GOLD, anchor="ma")

    # ---- lead story
    lx, ly, lw, lh = 16, 168, 992, 268
    rounded_card(d, [lx, ly, lx + lw, ly + lh], CARD)
    d.rectangle([lx, ly + 12, lx + 10, ly + lh - 12], fill=RED)
    d.text((lx + 28, ly + 16), "MIDDLE EAST  •  RED SEA  —  LEAD STORY",
           font=font(SANS_B, 20), fill=RED)
    draw_text_block(d, lx + 28, ly + 48,
                    "Houthi missile hits Saudi Red Sea port",
                    font(SERIF, 47), INK, 620, leading=52)
    draw_text_block(d, lx + 28, ly + 162,
                    "Ballistic missile strikes the pier at Farasan Port — "
                    "no casualties. The Saudi-led coalition hits back in "
                    "Sanaa as leaders at the Doha Forum warn of a wider war.",
                    font(SANS, 23), (52, 60, 70), 620, leading=29)
    lead_scene(img, lx + 668, ly + 14, 308, 240)

    # ---- six stories, 3 x 2 grid
    stories = [
        ("STRAIT OF HORMUZ", "F-16 down off Oman",
         "US jet crashes near the Strait of Hormuz. Pilot rescued by an uncrewed drone boat.",
         (14, 90, 120), icon_jet),
        ("PAKISTAN", "Mine siege kills 8",
         "Militants storm the Reko Diq copper-gold camp in Balochistan; hostages freed.",
         (150, 90, 60), icon_mine),
        ("CHINA", "Tunnel fire kills 26",
         "Truck fire traps a bus in a Fujian tunnel. Smoke kills 26; driver arrested.",
         (200, 80, 20), icon_fire),
        ("UNITED STATES", "Fort Hood execution",
         "Army firing squad executes Nidal Hasan — the first US military execution in 65 years.",
         (90, 60, 110), icon_gavel),
        ("THE GAMBIA", "Barrow leads vote count",
         "Marble-ballot election: Barrow ahead as results come in on Sunday.",
         (20, 120, 90), icon_ballot),
        ("GAZA", "Floods swamp tent camps",
         "Winter storms flood 20,000 tents. A five-year-old boy drowns.",
         (10, 110, 140), icon_tent),
    ]
    gx, gy, gw, gh, gap = 16, 452, 324, 248, 10
    for i, (kick, head, body, accent, icon_fn) in enumerate(stories):
        x = gx + (i % 3) * (gw + gap)
        y = gy + (i // 3) * (gh + gap)
        panel(d, x, y, gw, gh, accent, kick, head, body, icon_fn)

    # ---- footer strip
    fy = 964
    d.rectangle([0, fy, W, H], fill=NAVY)
    d.text((W // 2, fy + 10),
           "ALSO TODAY:  US jobs fall by 6,000 in November  •  MI6: over 600,000 Russian troops killed in Ukraine",
           font=font(SANS_B, 19), fill=WHITE, anchor="ma")
    d.text((W // 2, fy + 36),
           "The day's world news — Sunday 6 December 2026",
           font=font(SANS, 16), fill=(170, 185, 200), anchor="ma")

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
