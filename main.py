#!/usr/bin/env python3
"""Loaf No. 1 at 6:02 A.M.

A tiny flour-dusted kitchen robot stands on tiptoe on a wooden counter,
hoisting a hilariously lopsided sourdough loaf overhead like a trophy.
The loaf, sagging badly on one side, wears a red "No.1" rosette.
Drawn with PIL at 3x supersample, downscaled to 1024x1024.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 3  # supersample factor
W = 1024

INK = (74, 44, 32)        # warm dark brown outline
CREAM = (255, 243, 222)
TEAL = (38, 166, 154)
TEAL_DARK = (24, 118, 112)
TEAL_LIGHT = (110, 205, 192)
CORAL = (244, 114, 96)
CORAL_DARK = (214, 80, 64)
GOLD = (222, 152, 74)
WOOD = (168, 108, 66)
WOOD_DARK = (140, 86, 50)


def sc(v):
    return int(round(v * S))


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def smooth_closed(points, samples=14):
    """Catmull-Rom spline through points, closed loop."""
    out = []
    n = len(points)
    for i in range(n):
        p0, p1, p2, p3 = (points[(i - 1) % n], points[i],
                          points[(i + 1) % n], points[(i + 2) % n])
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    return out


def vgrad(w, h, top, bottom):
    base = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        base.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t)
                                     for i in range(3)))
    return base.resize((w, h))


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                 "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"):
        try:
            return ImageFont.truetype(path, sc(size))
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=sc(size))
    except TypeError:
        return ImageFont.load_default()


def thick_line(d, points, fill, width, outline=None, ow=0):
    if outline:
        d.line(pts(points), fill=outline, width=sc(width + 2 * ow), joint="curve")
        for x, y in (points[0], points[-1]):
            r = (width / 2 + ow)
            d.ellipse([sc(x - r), sc(y - r), sc(x + r), sc(y + r)], fill=outline)
    d.line(pts(points), fill=fill, width=sc(width), joint="curve")
    for x, y in (points[0], points[-1]):
        r = width / 2
        d.ellipse([sc(x - r), sc(y - r), sc(x + r), sc(y + r)], fill=fill)


def blob(d, points, fill, outline=INK, width=9):
    p = smooth_closed(points)
    d.polygon(pts(p), fill=fill)
    if outline:
        d.line(pts(p + [p[0]]), fill=outline, width=sc(width), joint="curve")


def ellipse(d, box, fill, outline=None, width=8):
    d.ellipse([sc(v) for v in box], fill=fill,
              outline=outline, width=sc(width) if outline else 1)


def rrect(d, box, radius, fill, outline=None, width=9):
    d.rounded_rectangle([sc(v) for v in box], radius=sc(radius), fill=fill,
                        outline=outline, width=sc(width) if outline else 1)


def draw_background(img, d):
    img.paste(vgrad(sc(W), sc(W), (255, 233, 199), (255, 214, 170)), (0, 0))
    # sun halo behind the hero
    ellipse(d, [212, 92, 812, 692], (255, 240, 205))
    ellipse(d, [262, 142, 762, 642], (255, 246, 220))
    # faint wall tiles
    for x in range(64, W, 128):
        d.line([sc(x), 0, sc(x), sc(866)], fill=(250, 222, 186), width=sc(4))
    for y in range(64, 866, 128):
        d.line([0, sc(y), sc(W), sc(y)], fill=(250, 222, 186), width=sc(4))
    # wall clock, 6:02
    cx, cy, r = 112, 112, 62
    ellipse(d, [cx - r, cy - r, cx + r, cy + r], (255, 251, 240), INK, 9)
    for k in range(12):
        a = math.radians(k * 30)
        x1, y1 = cx + 46 * math.sin(a), cy - 46 * math.cos(a)
        x2, y2 = cx + 54 * math.sin(a), cy - 54 * math.cos(a)
        d.line(pts([(x1, y1), (x2, y2)]), fill=INK, width=sc(5))
    # hour hand just past 6, minute hand on 2 minutes
    ha = math.radians(181)
    ma = math.radians(12)
    thick_line(d, [(cx, cy), (cx + 30 * math.sin(ha), cy - 30 * math.cos(ha))], INK, 10)
    thick_line(d, [(cx, cy), (cx + 44 * math.sin(ma), cy - 44 * math.cos(ma))], CORAL_DARK, 8)
    ellipse(d, [cx - 8, cy - 8, cx + 8, cy + 8], INK)


def draw_counter(d, rng):
    d.rectangle([0, sc(866), sc(W), sc(W)], fill=WOOD)
    d.rectangle([0, sc(866), sc(W), sc(884)], fill=(196, 134, 84))
    d.line([0, sc(866), sc(W), sc(866)], fill=INK, width=sc(9))
    for y in (928, 978):
        d.line([0, sc(y), sc(W), sc(y)], fill=WOOD_DARK, width=sc(5))
    for x in (210, 560, 860):
        d.line([sc(x), sc(884), sc(x - 30), sc(W)], fill=WOOD_DARK, width=sc(5))
    # flour spill + tiny footprints
    blob(d, [(96, 946), (150, 918), (238, 922), (282, 950), (236, 972),
             (140, 974), (100, 964)], (255, 250, 238), None)
    for fx, fy in ((330, 952), (372, 972), (640, 958), (684, 976)):
        ellipse(d, [fx, fy, fx + 26, fy + 12], (255, 244, 224))
    # giant spoon lying on the counter (tiny-robot scale cue)
    thick_line(d, [(742, 952), (936, 906)], (196, 205, 214), 26, INK, 5)
    ellipse(d, [700, 916, 792, 982], (214, 222, 230), INK, 8)
    ellipse(d, [722, 932, 770, 966], (188, 198, 208))


def draw_loaf():
    """The lopsided loaf on its own layer, rotated when pasted."""
    lw, lh = 920, 520
    layer = Image.new("RGBA", (sc(lw), sc(lh)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # tall bulge on the left, sad sagging droop on the right
    shape = [(96, 330), (72, 214), (140, 96), (286, 34), (430, 58),
             (540, 104), (676, 128), (800, 210), (862, 322), (818, 408),
             (700, 420), (572, 356), (452, 408), (330, 366), (212, 398), (150, 372)]
    smooth = smooth_closed(shape)
    mask = Image.new("L", layer.size, 0)
    ImageDraw.Draw(mask).polygon(pts(smooth), fill=255)
    crust = vgrad(layer.width, layer.height, (240, 183, 102), (196, 116, 52))
    layer.paste(crust, (0, 0), mask)
    d = ImageDraw.Draw(layer)
    # toasted darker belly
    shade = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([sc(40), sc(250), sc(900), sc(560)], fill=(170, 94, 40, 110))
    shade = shade.filter(ImageFilter.GaussianBlur(sc(36)))
    shade.putalpha(Image.composite(shade.getchannel("A"),
                                   Image.new("L", layer.size, 0), mask))
    layer.alpha_composite(shade)
    d = ImageDraw.Draw(layer)
    # flour dusting patches
    rng = random.Random(602)
    for _ in range(24):
        x = rng.uniform(120, 780)
        y = rng.uniform(60, 300) - abs(x - 380) * 0.08
        r = rng.uniform(6, 17)
        ellipse(d, [x - r, y - r * 0.55, x + r, y + r * 0.55],
                (255, 244, 220, rng.randint(45, 95)))
    # sourdough scoring slashes, opening pale with a shadow lip
    for sx, sy, ln, ang in ((222, 158, 150, -20), (408, 140, 165, -12),
                            (592, 176, 145, 4)):
        a = math.radians(ang)
        ex, ey = sx + ln * math.cos(a), sy + ln * math.sin(a)
        mx, my = (sx + ex) / 2, (sy + ey) / 2 - 26
        curve = [(sx + (ex - sx) * t / 20,
                  (1 - t / 20) ** 2 * sy + 2 * (t / 20) * (1 - t / 20) * my
                  + (t / 20) ** 2 * ey) for t in range(21)]
        thick_line(d, [(x, y + 10) for x, y in curve], (160, 86, 36), 23)
        thick_line(d, curve, (255, 238, 205), 23)
    d.line(pts(smooth + [smooth[0]]), fill=INK + (255,), width=sc(10), joint="curve")
    # red "No.1" rosette pinned to the drooping side
    rx, ry = 736, 330
    for dx, ang in ((-26, 24), (26, -24)):
        tail = [(rx + dx - 20, ry + 30), (rx + dx + 20, ry + 30),
                (rx + dx + (30 if dx > 0 else -30), ry + 118),
                (rx + dx, ry + 92), (rx + dx + (-30 if dx > 0 else 30), ry + 118)]
        d.polygon(pts(tail), fill=CORAL_DARK + (255,), outline=INK + (255,), width=sc(7))
    scallop = []
    for k in range(28):
        a = k / 28 * 2 * math.pi
        r = 70 if k % 2 == 0 else 59
        scallop.append((rx + r * math.cos(a), ry + r * math.sin(a)))
    d.polygon(pts(scallop), fill=CORAL + (255,), outline=INK + (255,), width=sc(7))
    ellipse(d, [rx - 52, ry - 52, rx + 52, ry + 52], (255, 248, 232), INK, 6)
    f = font(33)
    d.text((sc(rx), sc(ry - 2)), "No.1", font=f, fill=CORAL_DARK,
           anchor="mm", stroke_width=sc(1), stroke_fill=CORAL_DARK)
    return layer.rotate(-7, resample=Image.BICUBIC, expand=True)


def flour_puff(d, cx, cy, scale=1.0, alpha=235):
    for dx, dy, r in ((-34, 6, 26), (0, -14, 34), (36, 8, 24), (6, 14, 28)):
        ellipse(d, [cx + (dx - r) * scale, cy + (dy - r) * scale,
                    cx + (dx + r) * scale, cy + (dy + r) * scale],
                (255, 252, 244, alpha))


def draw_robot(img):
    layer = Image.new("RGBA", (sc(W), sc(W)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rng = random.Random(17)

    # arms reaching up, elbows out, straining under the loaf
    thick_line(d, [(428, 668), (330, 560), (338, 446)], TEAL, 44, INK, 6)
    thick_line(d, [(596, 668), (700, 566), (686, 452)], TEAL, 44, INK, 6)
    # legs: one flat, one on tiptoe
    thick_line(d, [(468, 806), (460, 862)], TEAL_DARK, 40, INK, 6)
    thick_line(d, [(556, 806), (574, 848)], TEAL_DARK, 40, INK, 6)
    blob(d, [(404, 862), (500, 858), (516, 884), (500, 902), (416, 902),
             (398, 884)], CORAL, INK, 8)                       # flat shoe
    blob(d, [(552, 842), (616, 830), (640, 872), (612, 900), (580, 884),
             (556, 868)], CORAL, INK, 8)                       # tiptoe shoe

    # body
    blob(d, [(420, 620), (604, 620), (636, 760), (612, 828), (412, 828),
             (388, 756)], TEAL, INK, 10)
    ellipse(d, [438, 648, 520, 720], TEAL_LIGHT)               # belly sheen
    # apron
    blob(d, [(448, 656), (576, 656), (600, 800), (574, 824), (450, 824),
             (424, 798)], (255, 250, 238), INK, 8)
    thick_line(d, [(448, 656), (512, 620), (576, 656)], (255, 250, 238), 16, INK, 4)
    rrect(d, [478, 748, 548, 806], 14, (255, 240, 214), INK, 6)  # pocket
    # flour handprint on the apron
    hx, hy = 486, 712
    ellipse(d, [hx - 17, hy - 14, hx + 17, hy + 22], (232, 226, 210))
    for dx, dy in ((-20, -30), (-7, -38), (7, -38), (20, -28)):
        thick_line(d, [(hx + dx * 0.6, hy - 8), (hx + dx, hy + dy)],
                   (232, 226, 210), 11)
    # neckerchief
    d.polygon(pts([(462, 618), (562, 618), (512, 678)]), fill=CORAL,
              outline=INK, width=sc(8))
    ellipse(d, [496, 606, 528, 638], CORAL_DARK, INK, 6)

    # ear knobs
    ellipse(d, [318, 516, 372, 584], CORAL, INK, 8)
    ellipse(d, [652, 516, 706, 584], CORAL, INK, 8)
    # head
    rrect(d, [352, 428, 672, 632], 96, TEAL, INK, 11)
    rrect(d, [386, 462, 638, 602], 72, (255, 248, 232), None)
    # eyes looking up at the loaf, brows raised with effort and pride
    for ex in (456, 568):
        ellipse(d, [ex - 42, 486, ex + 42, 566], (255, 255, 255), INK, 7)
        ellipse(d, [ex - 21, 490, ex + 21, 540], (52, 40, 36))
        ellipse(d, [ex - 8, 496, ex + 10, 516], (255, 255, 255))
        d.arc([sc(ex - 44), sc(452), sc(ex + 44), sc(508)], 195, 345,
              fill=INK, width=sc(11))
    # open proud smile + cheeks
    d.pieslice([sc(472), sc(528), sc(552), sc(600)], 8, 172, fill=(146, 62, 48),
               outline=INK, width=sc(7))
    d.pieslice([sc(492), sc(562), sc(534), sc(596)], 0, 180, fill=(244, 138, 120))
    ellipse(d, [404, 548, 462, 584], (250, 160, 138))
    ellipse(d, [562, 548, 620, 584], (250, 160, 138))
    # flour dust on one cheek and the head corner
    for _ in range(16):
        x, y = rng.uniform(398, 452), rng.uniform(520, 576)
        r = rng.uniform(3, 8)
        ellipse(d, [x - r, y - r, x + r, y + r], (255, 255, 250, 220))

    # chef hat, tilted, dusted with flour
    hat = Image.new("RGBA", (sc(340), sc(240)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    blob(hd, [(70, 150), (46, 84), (104, 34), (170, 52), (236, 30),
              (292, 82), (272, 152), (170, 172)], (255, 252, 244), INK, 9)
    rrect(hd, [78, 138, 264, 196], 20, (255, 244, 222), INK, 9)
    for _ in range(20):
        x, y = rng.uniform(80, 262), rng.uniform(48, 150)
        r = rng.uniform(3, 9)
        ellipse(hd, [x - r, y - r, x + r, y + r], (238, 230, 212, 230))
    hat = hat.resize((sc(252), sc(178)), Image.LANCZOS)
    hat = hat.rotate(24, resample=Image.BICUBIC, expand=True)
    layer.alpha_composite(hat, (sc(222), sc(298)))

    img.alpha_composite(layer)


def main():
    img = Image.new("RGBA", (sc(W), sc(W)), CREAM + (255,))
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(602)
    draw_background(img, d)
    d = ImageDraw.Draw(img, "RGBA")
    # soft ground shadow on the counter
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse(
        [sc(300), sc(852), sc(724), sc(922)], fill=(90, 50, 30, 90))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(sc(14))))
    d = ImageDraw.Draw(img, "RGBA")
    draw_counter(d, rng)
    draw_robot(img)
    d = ImageDraw.Draw(img, "RGBA")
    # strain marks + a sweat drop of effort
    for x, y, a in ((282, 512, -32), (742, 512, 32)):
        ar = math.radians(a)
        thick_line(d, [(x, y), (x + 44 * math.sin(ar), y - 44 * math.cos(ar))],
                   CORAL_DARK, 11)
    blob(d, [(752, 528), (774, 572), (752, 594), (730, 572)], (120, 200, 232), INK, 6)
    # the trophy loaf, pasted over the raised hands
    loaf = draw_loaf()
    loaf = loaf.resize((sc(884), int(loaf.height * sc(884) / loaf.width)),
                       Image.LANCZOS)
    img.alpha_composite(loaf, (sc(70), sc(-6)))
    d = ImageDraw.Draw(img, "RGBA")
    # hands gripping the crust in front, small flour puffs at the contact
    for hx, hy in ((338, 442), (686, 448)):
        flour_puff(d, hx + (52 if hx < 512 else -52), hy - 6, 0.62)
        ellipse(d, [hx - 33, hy - 29, hx + 33, hy + 33], (255, 248, 232), INK, 8)
        # fingers splay and curl over the crust, middle finger longest,
        # so the grip reads as holding weight instead of three pegs
        for dx, tip_dx, tip_dy in ((-19, -27, -38), (0, -2, -48), (19, 24, -40)):
            thick_line(d, [(hx + dx, hy - 14),
                           (hx + dx + tip_dx * 0.35, hy - 30),
                           (hx + tip_dx, hy + tip_dy)],
                       (255, 248, 232), 15, INK, 4)
            ellipse(d, [hx + tip_dx - 5, hy + tip_dy - 4,
                        hx + tip_dx + 5, hy + tip_dy + 6], (255, 255, 250))
    # flour shaken loose by the hoist drifts down from the loaf's belly,
    # denser and brighter near the crust, thinning as it falls
    for _ in range(46):
        t = rng.random()
        x = rng.uniform(250, 790) + rng.uniform(-14, 14) * t
        y = 372 + t * rng.uniform(120, 330)
        r = rng.uniform(2.0, 5.2) * (1.15 - 0.5 * t)
        ellipse(d, [x - r, y - r * 0.8, x + r, y + r * 0.8],
                (255, 252, 240, int(215 - 130 * t)))
    for _ in range(60):
        x, y = rng.uniform(120, 904), rng.uniform(120, 780)
        r = rng.uniform(2.5, 6)
        ellipse(d, [x - r, y - r, x + r, y + r], (255, 255, 250, rng.randint(90, 190)))

    out_img = img.convert("RGB").resize((W, W), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") and os.access("/output", os.W_OK) \
            else os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    out_img.save(path, "PNG", optimize=True)
    print(path, out_img.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
