#!/usr/bin/env python3
"""Draw entry.png: the world news of Sunday 29 November 2026 as one front page.

The picture is a broadsheet-style poster drawn entirely with Pillow primitives
(no network, no external assets), so every run writes the same bytes. Layout:

  masthead   "THE WORLD IN ONE DAY" + the date in large serif capitals
  hero row   Spain's snap election (left) and the Gaza force decision (right)
  grid       earthquakes / Hormuz / Kim-Xi / Taiwan / astronaut / Duterte
  ticker     two more stories in a dark band along the bottom

Every story shown was reported on 29 November 2026; the labels keep to what
was reported, in a few words each, so the page reads at a glance.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = "entry.png"

PAPER = (245, 237, 216)
CARD = (255, 253, 246)
INK = (22, 34, 46)
SUB = (61, 72, 84)
RED = (179, 53, 44)
BLUE = (39, 86, 127)
NAVY = (24, 48, 84)
GOLD = (217, 164, 65)
GREEN = (62, 125, 78)
TEAL = (28, 110, 110)
INDIGO = (62, 62, 140)
WHITE = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(path, text, max_width, start):
    """Largest size <= start at which text fits max_width."""
    size = start
    while size > 8:
        f = font(path, size)
        if ImageDraw.Draw(Image.new("RGB", (8, 8))).textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return font(path, 8)


def spaced(draw, cx, y, text, f, fill, tracking=6):
    """Draw text centred at cx with letter tracking."""
    widths = [draw.textlength(ch, font=f) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=f, fill=fill)
        x += w + tracking
    return total


def wrap(draw, text, f, max_width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- icons
# Each icon draws inside the square centred (cx, cy) with half-size s.

def icon_ballot(d, cx, cy, s):
    # paper with Spain's red-gold-red flag sliding into a ballot box
    px0, py0, px1, py1 = cx - s * 0.52, cy - s * 1.02, cx + s * 0.52, cy - s * 0.05
    d.rectangle([px0, py0, px1, py1], fill=WHITE, outline=INK, width=3)
    stripe = (py1 - py0) / 4
    d.rectangle([px0 + 3, py0 + stripe, px1 - 3, py0 + 2 * stripe], fill=RED)
    d.rectangle([px0 + 3, py0 + 2 * stripe, px1 - 3, py0 + 3 * stripe], fill=GOLD)
    d.rectangle([px0 + 3, py0 + 3 * stripe, px1 - 3, py1 - 3], fill=RED)
    bx0, by0, bx1, by1 = cx - s * 0.85, cy - s * 0.12, cx + s * 0.85, cy + s * 0.95
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=8, fill=NAVY, outline=INK, width=3)
    d.rounded_rectangle([cx - s * 0.55, by0 + s * 0.14, cx + s * 0.55, by0 + s * 0.30],
                        radius=5, fill=PAPER)
    d.line([cx - s * 0.3, by0 + s * 0.62, cx - s * 0.08, by0 + s * 0.82], fill=GOLD, width=6)
    d.line([cx - s * 0.08, by0 + s * 0.82, cx + s * 0.36, by0 + s * 0.42], fill=GOLD, width=6)


def icon_dove(d, cx, cy, s):
    d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=(173, 205, 229))
    body = [(cx - s * 0.72, cy + s * 0.28), (cx - s * 0.30, cy - s * 0.30),
            (cx + s * 0.10, cy - s * 0.52), (cx + s * 0.52, cy - s * 0.34),
            (cx + s * 0.86, cy - s * 0.62), (cx + s * 0.66, cy - s * 0.10),
            (cx + s * 0.78, cy + s * 0.30), (cx + s * 0.30, cy + s * 0.52),
            (cx - s * 0.38, cy + s * 0.55)]
    d.polygon(body, fill=WHITE)
    wing = [(cx - s * 0.34, cy + s * 0.05), (cx - s * 0.02, cy - s * 0.72),
            (cx + s * 0.30, cy - s * 0.60), (cx + s * 0.22, cy + s * 0.05)]
    d.polygon(wing, fill=(226, 238, 247))
    d.ellipse([cx + s * 0.48, cy - s * 0.52, cx + s * 0.78, cy - s * 0.22], fill=WHITE)
    d.polygon([(cx + s * 0.76, cy - s * 0.40), (cx + s * 0.98, cy - s * 0.32),
               (cx + s * 0.76, cy - s * 0.26)], fill=GOLD)
    d.ellipse([cx + s * 0.60, cy - s * 0.42, cx + s * 0.68, cy - s * 0.34], fill=INK)
    d.line([cx + s * 0.90, cy - s * 0.30, cx + s * 0.55, cy + s * 0.02], fill=GREEN, width=4)
    for t in (0.25, 0.5, 0.75):
        lx, ly = cx + s * (0.90 - 0.35 * t), cy + s * (-0.30 + 0.32 * t)
        d.ellipse([lx - s * 0.10, ly - s * 0.07, lx + s * 0.10, ly + s * 0.07], fill=GREEN)


def icon_quake(d, cx, cy, s):
    base = cy + s * 0.78
    d.line([cx - s, base, cx + s, base], fill=INK, width=5)
    pts = [(cx - s, cy + s * 0.30), (cx - s * 0.55, cy + s * 0.30), (cx - s * 0.38, cy - s * 0.55),
           (cx - s * 0.16, cy + s * 0.05), (cx + s * 0.02, cy - s * 0.78), (cx + s * 0.20, cy + s * 0.05),
           (cx + s * 0.38, cy - s * 0.40), (cx + s * 0.55, cy + s * 0.30), (cx + s, cy + s * 0.30)]
    d.line(pts, fill=RED, width=7, joint="curve")
    for i, r in enumerate((0.30, 0.52, 0.74)):
        yy = base + s * 0.16 + i * s * 0.20
        d.arc([cx - s * r, yy - s * 0.16, cx + s * r, yy + s * 0.16], start=200, end=340, fill=BLUE, width=5)


def icon_ship(d, cx, cy, s):
    hull = [(cx - s * 0.92, cy + s * 0.05), (cx + s * 0.92, cy + s * 0.05),
            (cx + s * 0.66, cy + s * 0.52), (cx - s * 0.66, cy + s * 0.52)]
    d.polygon(hull, fill=NAVY)
    d.rectangle([cx - s * 0.45, cy - s * 0.28, cx + s * 0.30, cy + s * 0.05], fill=(120, 140, 160))
    d.rectangle([cx + s * 0.02, cy - s * 0.58, cx + s * 0.30, cy - s * 0.28], fill=(120, 140, 160))
    d.line([cx - s * 0.62, cy - s * 0.62, cx - s * 0.62, cy + s * 0.05], fill=INK, width=5)
    mx, my = cx + s * 0.68, cy + s * 0.30  # sea mine in the water beside the hull
    d.ellipse([mx - s * 0.17, my - s * 0.17, mx + s * 0.17, my + s * 0.17], fill=INK)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (-0.7, -0.7), (0.7, -0.7)):
        d.line([mx, my, mx + dx * s * 0.28, my + dy * s * 0.28], fill=INK, width=4)
    for i in range(2):
        yy = cy + s * (0.68 + i * 0.20)
        d.arc([cx - s * 0.95, yy - s * 0.12, cx - s * 0.35, yy + s * 0.12], start=180, end=360, fill=BLUE, width=4)
        d.arc([cx - s * 0.40, yy - s * 0.12, cx + s * 0.20, yy + s * 0.12], start=180, end=360, fill=BLUE, width=4)


def icon_flags(d, cx, cy, s):
    for off, main, mark in ((-0.45, RED, GOLD), (0.45, (240, 240, 240), RED)):
        px = cx + off * s
        d.line([px, cy - s * 0.95, px, cy + s * 0.95], fill=INK, width=5)
        wave = [(px, cy - s * 0.95), (px + s * 0.55, cy - s * 0.82), (px + s * 0.78, cy - s * 0.92),
                (px + s * 0.78, cy - s * 0.38), (px + s * 0.52, cy - s * 0.50), (px, cy - s * 0.40)]
        d.polygon(wave, fill=main, outline=INK)
        d.ellipse([px + s * 0.14, cy - s * 0.80, px + s * 0.30, cy - s * 0.64], fill=mark)


def icon_rocket(d, cx, cy, s):
    d.polygon([(cx, cy - s), (cx + s * 0.34, cy - s * 0.34), (cx - s * 0.34, cy - s * 0.34)], fill=RED)
    d.rectangle([cx - s * 0.34, cy - s * 0.34, cx + s * 0.34, cy + s * 0.48], fill=(228, 233, 238))
    d.ellipse([cx - s * 0.16, cy - s * 0.22, cx + s * 0.16, cy + s * 0.10], fill=BLUE)
    d.polygon([(cx - s * 0.34, cy + s * 0.10), (cx - s * 0.66, cy + s * 0.52), (cx - s * 0.34, cy + s * 0.52)], fill=RED)
    d.polygon([(cx + s * 0.34, cy + s * 0.10), (cx + s * 0.66, cy + s * 0.52), (cx + s * 0.34, cy + s * 0.52)], fill=RED)
    d.polygon([(cx - s * 0.14, cy + s * 0.52), (cx + s * 0.14, cy + s * 0.52), (cx, cy + s * 0.98)], fill=GOLD)
    for sx, sy in ((-0.85, -0.75), (0.85, -0.55), (-0.80, 0.05), (0.88, 0.18)):
        x, y, r = cx + sx * s, cy + sy * s, s * 0.07
        d.line([x - r, y, x + r, y], fill=GOLD, width=3)
        d.line([x, y - r, x, y + r], fill=GOLD, width=3)


def icon_vote(d, cx, cy, s):
    # a plain ballot paper with a big check, over a green island silhouette
    blob = [(cx - s * 0.95, cy + s * 0.30), (cx - s * 0.55, cy - s * 0.42),
            (cx - s * 0.05, cy - s * 0.72), (cx + s * 0.38, cy - s * 0.30),
            (cx + s * 0.30, cy + s * 0.28), (cx - s * 0.30, cy + s * 0.55)]
    d.polygon(blob, fill=GREEN)
    px0, py0, px1, py1 = cx - s * 0.10, cy - s * 0.05, cx + s * 0.92, cy + s * 0.92
    d.rectangle([px0, py0, px1, py1], fill=WHITE, outline=INK, width=3)
    d.line([px0 + s * 0.18, py0 + s * 0.48, px0 + s * 0.42, py0 + s * 0.72], fill=TEAL, width=7)
    d.line([px0 + s * 0.42, py0 + s * 0.72, px0 + s * 0.84, py0 + s * 0.22], fill=TEAL, width=7)


def icon_scales(d, cx, cy, s):
    d.line([cx, cy - s * 0.80, cx, cy + s * 0.62], fill=INK, width=6)
    d.line([cx - s * 0.85, cy - s * 0.62, cx + s * 0.85, cy - s * 0.62], fill=INK, width=6)
    d.ellipse([cx - s * 0.09, cy - s * 0.89, cx + s * 0.09, cy - s * 0.71], fill=GOLD)
    for side in (-1, 1):
        px = cx + side * s * 0.85
        d.line([px, cy - s * 0.62, px - s * 0.26, cy - s * 0.02], fill=INK, width=3)
        d.line([px, cy - s * 0.62, px + s * 0.26, cy - s * 0.02], fill=INK, width=3)
        d.pieslice([px - s * 0.30, cy - s * 0.14, px + s * 0.30, cy + s * 0.12], start=0, end=180, fill=GOLD)
    d.rectangle([cx - s * 0.42, cy + s * 0.62, cx + s * 0.42, cy + s * 0.80], fill=INK)


# ---------------------------------------------------------------- panels

def panel(d, box, accent, kicker, headline, sub, icon, hero=False, icon_s=None):
    """One story card: kicker band, icon, headline, sub — all fitted to the box.

    Hero cards put the icon at the left and the text beside it; grid cards put
    the icon in a short zone under the band and give the text the full width.
    Headline and sub shrink (within limits) until everything fits the box, so
    no word can spill past a border.
    """
    x0, y0, x1, y1 = box
    d.rectangle([x0, y0, x1, y1], fill=CARD, outline=INK, width=3)
    d.rectangle([x0, y0, x1, y0 + 34], fill=accent)
    d.text((x0 + 14, y0 + 8), kicker, font=font(SANS_B, 17), fill=WHITE)
    lines = headline.split("\n")
    if hero:
        icon_s = 58
        icon(d, x0 + icon_s + 26, (y0 + 34 + y1) // 2 + 8, icon_s)
        tx = x0 + 2 * icon_s + 48
        ty = y0 + 48
    else:
        if icon_s is None:
            icon_s = 34
        icon(d, (x0 + x1) // 2, y0 + 34 + icon_s + 8, icon_s)
        tx = x0 + 14
        ty = y0 + 42 + 2 * icon_s
    tw = x1 - tx - 14
    avail = y1 - ty - 10
    hsize = 37 if hero else 26
    while hsize > 16 and any(
            d.textlength(ln, font=font(SANS_B, hsize)) > tw for ln in lines):
        hsize -= 1
    hf = font(SANS_B, hsize)
    head_h = len(lines) * (hsize + 5)
    ssize = 19 if hero else 16
    while ssize > 11:
        sf = font(SANS, ssize)
        wrapped = wrap(d, sub, sf, tw)
        if head_h + len(wrapped) * (ssize + 4) <= avail:
            break
        ssize -= 1
    sf = font(SANS, ssize)
    wrapped = wrap(d, sub, sf, tw)
    max_sub = max(0, (avail - head_h) // (ssize + 4))
    wrapped = wrapped[:max_sub]  # hard guarantee: never draw past the border
    yy = ty
    for ln in lines:
        d.text((tx, yy), ln, font=hf, fill=INK)
        yy += hsize + 5
    for ln in wrapped:
        d.text((tx, yy + 2), ln, font=sf, fill=SUB)
        yy += ssize + 4


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # masthead
    spaced(d, W // 2, 26, "THE WORLD IN ONE DAY", font(SANS_B, 27), RED, tracking=10)
    date_f = fit_font(SERIF_B, "SUNDAY 29 NOVEMBER 2026", 940, 66)
    tw = d.textlength("SUNDAY 29 NOVEMBER 2026", font=date_f)
    d.text(((W - tw) / 2, 62), "SUNDAY 29 NOVEMBER 2026", font=date_f, fill=INK)
    d.rectangle([28, 148, W - 28, 154], fill=INK)
    d.rectangle([28, 159, W - 28, 162], fill=INK)

    # hero row
    panel(d, (28, 178, 628, 452), GOLD, "EUROPE · SNAP ELECTION",
          "SPAIN VOTES:\nSÁNCHEZ\nCONCEDES",
          "Right-wing bloc heads for a majority after eight years of Socialist rule; "
          "the campaign turned on housing costs and immigration.",
          icon_ballot, hero=True)
    panel(d, (644, 178, 996, 452), BLUE, "MIDDLE EAST · GAZA",
          "WORLD FORCE\nFOR GAZA\nAPPROVED",
          "Israel's cabinet approves an international stabilisation force to "
          "enter Gaza and disarm Hamas.",
          icon_dove, hero=True)

    # grid row 1
    y0, y1 = 468, 714
    panel(d, (28, y0, 340, y1), RED, "EARTHQUAKES",
          "TWO QUAKES\nIN ONE DAY",
          "M7.5 off Alaska's Aleutians sparks a tsunami alert; an M5.0 off Los "
          "Angeles brings 90+ aftershocks.", icon_quake)
    panel(d, (356, y0, 668, y1), NAVY, "STRAIT OF HORMUZ",
          "US SINKS IRAN\nMINE DRONE",
          "The US destroys an Iranian sea drone laying mines in the strait; "
          "Iran's rial sinks to a record low.", icon_ship)
    panel(d, (684, y0, 996, y1), RED, "ASIA · DIPLOMACY",
          "KIM JONG UN\nTO VISIT CHINA",
          "Beijing announces a state visit by North Korea's leader at the "
          "invitation of Xi Jinping.", icon_flags)

    # grid row 2
    y0, y1 = 730, 946
    panel(d, (28, y0, 340, y1), TEAL, "TAIWAN",
          "TAIWAN VOTES;\nBEIJING INSISTS",
          "Beijing demands reunification after DPP election gains.",
          icon_vote, icon_s=28)
    panel(d, (356, y0, 668, y1), INDIGO, "SPACE",
          "PAKISTAN'S FIRST\nASTRONAUT HOME",
          "Muhammad Zeeshan Ali returns from China's Tiangong station.",
          icon_rocket, icon_s=28)
    panel(d, (684, y0, 996, y1), (90, 74, 30), "THE HAGUE · ICC",
          "DUTERTE FACES\nICC TRIAL",
          "Ex-president tried for crimes against humanity in his drug war.",
          icon_scales, icon_s=28)

    # ticker
    d.rectangle([28, 962, W - 28, 1000], fill=INK)
    tick = "ALSO TODAY:  MILLIONS FLY HOME AFTER THANKSGIVING  ·  CONGRESS FACES A DEC 11 FUNDING DEADLINE"
    tf = fit_font(SANS_B, tick, 940, 21)
    tw = d.textlength(tick, font=tf)
    d.text(((W - tw) / 2, 971), tick, font=tf, fill=PAPER)

    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
