# -*- coding: utf-8 -*-
"""Generate Motorfest-style PNG icons for the parts planner."""

import math
import os

from PIL import Image, ImageDraw, ImageFont, ImageOps

S = 512
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "icons")
os.makedirs(OUT, exist_ok=True)

WHITE = (240, 246, 250, 255)
SOFT = (203, 216, 230, 255)
DARK = (13, 18, 26, 255)
BG_TOP = (21, 28, 39)
BG_BOT = (9, 12, 18)

FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_REG = "C:/Windows/Fonts/arial.ttf"


def hx(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shade(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3])


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def vgrad(size, top, bottom):
    img = Image.new("RGBA", (size, size))
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / (size - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,)
        d.line((0, y, size, y), fill=c)
    return img


def radial_glow(size, color, strength=0.34):
    g = Image.radial_gradient("L").resize((size, size), Image.LANCZOS)
    g = ImageOps.invert(g).point(lambda v: int(v * strength))
    layer = Image.new("RGBA", (size, size), color)
    layer.putalpha(g)
    return layer


def card(color):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    grad = vgrad(S, BG_TOP, BG_BOT)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((12, 12, S - 12, S - 12), radius=112, fill=255)
    img.paste(grad, (0, 0), mask)
    img = Image.alpha_composite(img, radial_glow(S, color, 0.36))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((12, 12, S - 12, S - 12), radius=112, outline=(48, 60, 80, 255), width=4)
    d.rounded_rectangle((30, 30, S - 30, S - 30), radius=94, outline=hx("#ffffff", 26), width=3)
    return img


def outline(d, pts, color, width):
    d.line(list(pts) + [pts[0]], fill=color, width=width, joint="curve")


# ---------------------------------------------------------------- set icons

def set_nitro(color):
    img = card(color)
    d = ImageDraw.Draw(img)
    c = hx("#2ee6c5")

    # vapour
    for x, y, w in ((232, 62, 3), (256, 48, 4), (280, 62, 3)):
        d.line((x, y, x + 4, y + 22), fill=hx("#ffffff", 120), width=w)

    # cork + neck
    d.rounded_rectangle((214, 86, 298, 122), radius=12, fill=WHITE)
    d.rounded_rectangle((232, 118, 280, 170), radius=10, fill=WHITE)

    pts = [
        (232, 166), (280, 166), (300, 220), (338, 306), (350, 352),
        (342, 392), (318, 416), (194, 416), (170, 392), (162, 352),
        (174, 306), (212, 220),
    ]

    # dark glass body, clipped liquid
    fm = Image.new("L", (S, S), 0)
    ImageDraw.Draw(fm).polygon(pts, fill=255)
    img.paste(Image.new("RGBA", (S, S), hx("#0b2427")), (0, 0), fm)

    lm = Image.new("L", (S, S), 0)
    lm.paste(fm.crop((0, 300, S, S)), (0, 300))
    img.paste(Image.new("RGBA", (S, S), c), (0, 0), lm)
    d = ImageDraw.Draw(img)

    # liquid surface
    d.line((186, 300, 328, 300), fill=hx("#c8fff5"), width=7)
    # highlight
    d.polygon([(206, 224), (228, 224), (198, 376), (184, 340)], fill=hx("#ffffff", 45))

    outline(d, pts, WHITE, 9)

    # bubbles
    for x, y, r in ((230, 356, 11), (266, 378, 8), (294, 346, 7)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=hx("#e9fffb", 210))

    return img


def set_score(color):
    img = card(color)
    d = ImageDraw.Draw(img)
    c = hx("#ffb020")

    # target ring
    d.ellipse((96, 96, 416, 416), outline=hx("#ffb020", 45), width=5)
    d.ellipse((126, 126, 386, 386), outline=hx("#ffb020", 28), width=3)

    cx, cy, R, r = 256, 246, 152, 66
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rad = R if i % 2 == 0 else r
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    d.polygon(pts, fill=c)
    outline(d, pts, WHITE, 9)

    # crack
    crack = [(256, 108), (239, 184), (272, 224), (246, 292), (266, 352), (247, 408)]
    d.line(crack, fill=hx("#4a2a00"), width=11, joint="curve")

    # sparks
    for x, y, dx, dy in ((150, 220, -26, -20), (362, 300, 26, 18), (190, 380, -20, 24)):
        d.line((x, y, x + dx, y + dy), fill=WHITE, width=7)

    return img


def set_loot(color):
    img = card(color)
    d = ImageDraw.Draw(img)
    c = hx("#8bd450")

    # handle direction + T grip
    a, b = (338, 112), (188, 286)
    d.line((*a, *b), fill=c, width=24)
    ux, uy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(ux, uy)
    px, py = -uy / L * 52, ux / L * 52
    d.line((a[0] - px, a[1] - py, a[0] + px, a[1] + py), fill=WHITE, width=22)

    # collar
    d.line((206, 262, 234, 292), fill=WHITE, width=14)

    # blade
    blade = [(168, 292), (226, 268), (268, 344), (214, 398), (148, 360)]
    d.polygon(blade, fill=c)
    outline(d, blade, WHITE, 9)
    d.line((188, 320, 224, 352), fill=hx("#ffffff", 80), width=6)

    # dirt sparkles / loot
    for x, y, s in ((352, 300, 20), (388, 344, 12), (118, 210, 14), (312, 396, 9)):
        d.polygon([(x, y - s), (x + s * 0.42, y), (x, y + s), (x - s * 0.42, y)], fill=WHITE)

    return img


def magnet(d, color, text, size, y=250):
    c = hx(color)
    # U-shaped body: bottom arc + two legs
    d.arc((150, 176, 362, 388), start=0, end=180, fill=c, width=58)
    d.rounded_rectangle((121, 104, 179, 300), radius=29, fill=c)
    d.rounded_rectangle((333, 104, 391, 300), radius=29, fill=c)

    # poles
    d.rounded_rectangle((121, 104, 179, 172), radius=29, fill=WHITE)
    d.rounded_rectangle((333, 104, 391, 172), radius=29, fill=WHITE)

    # inner shadow line
    d.arc((178, 204, 334, 360), start=0, end=180, fill=hx("#000000", 55), width=6)

    f = font(FONT_BOLD, size)
    d.text((256, y), text, font=f, fill=WHITE, anchor="mm")


def set_bucks(color):
    img = card(color)
    d = ImageDraw.Draw(img)
    magnet(d, "#d4f24a", "$", 118, 246)
    return img


def set_xp(color):
    img = card(color)
    d = ImageDraw.Draw(img)
    magnet(d, "#b07cff", "XP", 78, 252)
    return img


def set_takedown(color):
    img = card(color)
    d = ImageDraw.Draw(img)
    c = hx("#ff5a5a")

    # impact burst behind the front of the car
    for ang in range(140, 401, 26):
        a = math.radians(ang)
        x1 = 112 + 66 * math.cos(a)
        y1 = 262 + 66 * math.sin(a)
        x2 = 112 + (112 if ang % 52 == 0 else 92) * math.cos(a)
        y2 = 262 + (112 if ang % 52 == 0 else 92) * math.sin(a)
        d.line((x1, y1, x2, y2), fill=hx("#ff5a5a", 150), width=9)

    # body
    d.rounded_rectangle((106, 236, 404, 326), radius=38, fill=c)
    # cabin
    cabin = [(188, 240), (250, 174), (330, 174), (372, 240)]
    d.polygon(cabin, fill=c)
    # windows
    d.polygon([(216, 230), (260, 188), (320, 188), (350, 230)], fill=hx("#141a24"))
    # outline accents
    d.line((112, 320, 398, 320), fill=hx("#ffffff", 80), width=4)

    # wheels
    for x in (156, 344):
        d.ellipse((x - 42, 288, x + 42, 372), fill=hx("#141a24"))
        d.ellipse((x - 42, 288, x + 42, 372), outline=WHITE, width=7)
        d.ellipse((x - 16, 314, x + 16, 346), fill=WHITE)

    return img


def set_treasure(color):
    img = card(color)
    d = ImageDraw.Draw(img)
    c = hx("#ffc857")
    dark = shade(c, 0.45)

    # lid + body
    d.rounded_rectangle((78, 170, 342, 282), radius=46, fill=c)
    d.rounded_rectangle((88, 252, 332, 414), radius=22, fill=c)

    # lid seam & straps
    d.line((88, 276, 332, 276), fill=dark, width=8)
    d.rectangle((138, 182, 168, 414), fill=dark)
    d.rectangle((252, 182, 282, 414), fill=dark)

    # lock
    d.rounded_rectangle((190, 252, 230, 306), radius=9, fill=WHITE)
    d.ellipse((203, 266, 217, 280), fill=dark)
    d.rectangle((206, 276, 214, 294), fill=dark)

    # magnifier
    d.ellipse((286, 86, 430, 230), outline=WHITE, width=15)
    d.line((402, 208, 458, 264), fill=WHITE, width=24)
    d.arc((310, 110, 402, 202), start=205, end=285, fill=hx("#ffffff", 130), width=6)

    return img


# --------------------------------------------------------------- part icons

def part_canvas():
    return Image.new("L", (S, S), 0)


def part_finish(mask, filename, size=128):
    grad = vgrad(S, (255, 255, 255), (156, 176, 198))
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    img.paste(grad, (0, 0), mask)
    img = img.resize((size, size), Image.LANCZOS)
    img.save(os.path.join(OUT, filename))
    return img


def part_brakes():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.ellipse((54, 54, 458, 458), outline=255, width=30)
    d.ellipse((146, 146, 366, 366), outline=255, width=20)
    d.ellipse((222, 222, 290, 290), fill=255)
    for i in range(6):
        a = math.radians(i * 60 + 30)
        x, y = 256 + 118 * math.cos(a), 256 + 118 * math.sin(a)
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=0)
    # caliper
    d.arc((70, 70, 442, 442), start=300, end=360, fill=255, width=44)
    return part_finish(m, "part-brakes.png")


def part_gearbox():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    cx, cy = 256, 256
    # gear body
    d.ellipse((136, 136, 376, 376), fill=255)
    # teeth
    for i in range(8):
        a = i * 45
        ar = math.radians(a)
        ca, sa = math.cos(ar), math.sin(ar)
        # trapezoid from r=178 to r=228, angular half-width 16deg
        pts = []
        for rr, ad in ((174, -14), (174, 14), (226, 10), (226, -10)):
            ang = math.radians(a + ad)
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=255)
    # center hole
    d.ellipse((214, 214, 298, 298), fill=0)
    # shift lever
    d.line((330, 330, 410, 410), fill=255, width=20)
    d.ellipse((392, 392, 442, 442), fill=255)
    return part_finish(m, "part-gearbox.png")


def part_ecu():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((136, 136, 376, 376), radius=28, fill=255)
    d.rounded_rectangle((182, 182, 330, 330), radius=14, fill=0)
    d.rounded_rectangle((204, 204, 308, 308), radius=8, fill=255)
    # pins
    for i in range(5):
        off = 156 + i * 50
        d.rectangle((off, 92, off + 26, 138), fill=255)
        d.rectangle((off, 374, off + 26, 420), fill=255)
        d.rectangle((92, off, 138, off + 26), fill=255)
        d.rectangle((374, off, 420, off + 26), fill=255)
    # circuit trace
    d.line((308, 256, 380, 256, 380, 200), fill=255, width=10, joint="curve")
    return part_finish(m, "part-ecu.png")


def part_motor():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    # piston crown
    d.rounded_rectangle((156, 96, 356, 210), radius=26, fill=255)
    d.rectangle((156, 180, 356, 210), fill=255)
    # ring grooves
    for y in (132, 156):
        d.line((166, y, 346, y), fill=0, width=10)
    # skirt
    d.rounded_rectangle((176, 206, 336, 286), radius=18, fill=255)
    # wrist pin
    d.ellipse((222, 222, 290, 290), fill=0)
    d.ellipse((238, 238, 274, 274), fill=255)
    # conrod
    d.line((256, 286, 256, 384), fill=255, width=34)
    d.ellipse((206, 356, 306, 456), fill=255)
    d.ellipse((228, 378, 284, 434), fill=0)
    return part_finish(m, "part-motor.png")


def part_exhaust():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    # two pipes
    for y in (226, 306):
        d.rounded_rectangle((96, y, 356, y + 46), radius=22, fill=255)
        # flared tip
        d.polygon([(340, y - 8), (406, y - 20), (406, y + 66), (340, y + 54)], fill=255)
    # join
    d.rounded_rectangle((150, 210, 210, 360), radius=18, fill=255)
    # smoke
    for x, y, r in ((430, 214, 22), (454, 176, 15), (446, 260, 12)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=200)
    return part_finish(m, "part-exhaust.png")


def part_suspension():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    # top mount
    d.rounded_rectangle((150, 70, 362, 108), radius=16, fill=255)
    # bottom mount
    d.rounded_rectangle((150, 404, 362, 442), radius=16, fill=255)
    # spring
    pts = []
    for i in range(8):
        y = 112 + i * 37
        x = 180 if i % 2 == 0 else 332
        pts.append((x, y))
    d.line(pts, fill=255, width=22, joint="curve")
    # shock rod
    d.line((256, 108, 256, 404), fill=255, width=20)
    d.rounded_rectangle((230, 210, 282, 300), radius=18, fill=255)
    return part_finish(m, "part-suspension.png")


def part_tires():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.ellipse((54, 54, 458, 458), outline=255, width=74)
    # tread blocks
    for i in range(16):
        a = math.radians(i * 22.5)
        x1 = 256 + 186 * math.cos(a - 0.05)
        y1 = 256 + 186 * math.sin(a - 0.05)
        x2 = 256 + 232 * math.cos(a - 0.05)
        y2 = 256 + 232 * math.sin(a - 0.05)
        x3 = 256 + 232 * math.cos(a + 0.05)
        y3 = 256 + 232 * math.sin(a + 0.05)
        x4 = 256 + 186 * math.cos(a + 0.05)
        y4 = 256 + 186 * math.sin(a + 0.05)
        d.polygon([(x1, y1), (x2, y2), (x3, y3), (x4, y4)], fill=0)
    # rim
    d.ellipse((160, 160, 352, 352), outline=255, width=18)
    d.ellipse((232, 232, 280, 280), fill=255)
    for i in range(5):
        a = math.radians(i * 72 - 90)
        d.line((256, 256, 256 + 82 * math.cos(a), 256 + 82 * math.sin(a)), fill=255, width=16)
    return part_finish(m, "part-tires.png")


def part_propeller():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    for deg in (-90, 30, 150):
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)

        def p(r, off):
            return (256 + r * ca - off * sa, 256 + r * sa + off * ca)

        d.polygon([p(36, -16), p(118, -34), p(196, -10), p(196, 10), p(118, 34), p(36, 16)], fill=255)
    d.ellipse((214, 214, 298, 298), fill=255)
    d.ellipse((240, 240, 272, 272), fill=0)
    return part_finish(m, "part-propeller.png")


def part_rudder():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    fin = [(150, 80), (300, 60), (336, 120), (336, 360), (300, 420), (150, 400)]
    d.polygon(fin, fill=255)
    d.line((208, 84, 208, 396), fill=0, width=9)
    for y in (140, 250, 360):
        d.ellipse((186, y - 14, 214, y + 14), fill=255)
    d.rounded_rectangle((88, 220, 156, 292), radius=16, fill=255)
    d.line((120, 256, 208, 256), fill=255, width=14)
    return part_finish(m, "part-rudder.png")


def part_throttles():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((130, 356, 382, 424), radius=24, fill=255)
    d.line((210, 376, 182, 160), fill=255, width=18)
    d.line((302, 376, 330, 140), fill=255, width=18)
    d.ellipse((160, 130, 204, 174), fill=255)
    d.ellipse((308, 110, 352, 154), fill=255)
    d.rectangle((230, 374, 282, 392), fill=0)
    return part_finish(m, "part-throttles.png")


def part_fuselage():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    body = [(70, 256), (130, 200), (330, 196), (400, 230), (412, 256), (400, 282), (330, 316), (130, 312)]
    d.polygon(body, fill=255)
    d.polygon([(150, 238), (190, 214), (230, 214), (230, 238)], fill=0)
    d.polygon([(330, 200), (380, 140), (410, 140), (400, 200)], fill=255)
    d.line((120, 272, 360, 272), fill=0, width=6)
    return part_finish(m, "part-fuselage.png")


# ---------------------------------------------------------------- type icons

def type_car():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((56, 210, 456, 310), radius=42, fill=255)
    d.polygon([(150, 220), (220, 140), (330, 140), (390, 220)], fill=255)
    d.polygon([(180, 214), (232, 158), (320, 158), (360, 214)], fill=0)
    for x in (140, 340):
        d.ellipse((x - 52, 286, x + 52, 390), fill=255)
        d.ellipse((x - 24, 314, x + 24, 362), fill=0)
    return part_finish(m, "type-car.png", 96)


def type_bike():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.ellipse((64, 300, 184, 420), outline=255, width=18)
    d.ellipse((328, 300, 448, 420), outline=255, width=18)
    d.line((124, 360, 256, 296, 392, 360), fill=255, width=16, joint="curve")
    d.line((256, 296, 222, 214), fill=255, width=16)
    d.line((222, 214, 180, 196), fill=255, width=12)
    d.line((256, 296, 330, 250), fill=255, width=16)
    d.line((300, 250, 368, 250), fill=255, width=12)
    return part_finish(m, "type-bike.png", 96)


def type_boat():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.polygon([(50, 300), (420, 300), (470, 350), (110, 392)], fill=255)
    d.polygon([(170, 300), (230, 230), (330, 230), (390, 300)], fill=255)
    d.polygon([(200, 296), (245, 246), (315, 246), (360, 296)], fill=0)
    d.line((50, 430, 130, 404), fill=255, width=10)
    d.line((30, 460, 110, 434), fill=255, width=8)
    return part_finish(m, "type-boat.png", 96)


def type_plane():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((230, 60, 282, 452), radius=26, fill=255)
    d.polygon([(230, 236), (62, 300), (62, 332), (230, 300)], fill=255)
    d.polygon([(282, 236), (450, 300), (450, 332), (282, 300)], fill=255)
    d.polygon([(230, 382), (168, 422), (168, 444), (230, 424)], fill=255)
    d.polygon([(282, 382), (344, 422), (344, 444), (282, 424)], fill=255)
    d.ellipse((244, 112, 268, 152), fill=0)
    return part_finish(m, "type-plane.png", 96)


def type_helicopter():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((150, 210, 400, 300), radius=42, fill=255)
    d.polygon([(330, 220), (392, 234), (392, 266), (330, 282)], fill=0)
    d.line((160, 255, 66, 255), fill=255, width=14)
    d.polygon([(66, 255), (34, 206), (58, 252), (58, 278)], fill=255)
    d.rectangle((250, 158, 262, 214), fill=255)
    d.line((70, 158, 442, 158), fill=255, width=10)
    d.line((200, 300, 182, 362), fill=255, width=9)
    d.line((340, 300, 358, 362), fill=255, width=9)
    d.line((150, 362, 390, 362), fill=255, width=9)
    return part_finish(m, "type-helicopter.png", 96)


def type_jet():
    m = part_canvas()
    d = ImageDraw.Draw(m)
    d.polygon([
        (256, 44), (286, 180), (456, 320), (456, 348), (286, 300),
        (286, 400), (330, 444), (330, 466), (256, 446), (182, 466),
        (182, 444), (226, 400), (226, 300), (56, 348), (56, 320), (226, 180),
    ], fill=255)
    d.ellipse((240, 100, 272, 150), fill=0)
    return part_finish(m, "type-jet.png", 96)


# ------------------------------------------------------------------- build

SET_ICONS = [
    ("set-nitro.png", set_nitro("#2ee6c5")),
    ("set-score.png", set_score("#ffb020")),
    ("set-loot.png", set_loot("#8bd450")),
    ("set-bucks.png", set_bucks("#d4f24a")),
    ("set-xp.png", set_xp("#b07cff")),
    ("set-takedown.png", set_takedown("#ff5a5a")),
    ("set-treasure.png", set_treasure("#ffc857")),
]

PART_ICONS = [
    ("part-brakes.png", part_brakes()),
    ("part-gearbox.png", part_gearbox()),
    ("part-ecu.png", part_ecu()),
    ("part-motor.png", part_motor()),
    ("part-exhaust.png", part_exhaust()),
    ("part-suspension.png", part_suspension()),
    ("part-tires.png", part_tires()),
    ("part-propeller.png", part_propeller()),
    ("part-rudder.png", part_rudder()),
    ("part-throttles.png", part_throttles()),
    ("part-fuselage.png", part_fuselage()),
]

TYPE_ICONS = [
    ("type-car.png", type_car()),
    ("type-bike.png", type_bike()),
    ("type-boat.png", type_boat()),
    ("type-plane.png", type_plane()),
    ("type-helicopter.png", type_helicopter()),
    ("type-jet.png", type_jet()),
]


def main():
    made = []
    for name, img in SET_ICONS:
        out = img.resize((160, 160), Image.LANCZOS)
        out.save(os.path.join(OUT, name))
        made.append((name, out))
    for name, img in PART_ICONS + TYPE_ICONS:
        made.append((name, img))

    # contact sheet
    cols, cell_w, cell_h = 4, 220, 250
    rows = math.ceil(len(made) / cols)
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (8, 11, 16, 255))
    d = ImageDraw.Draw(sheet)
    f = font(FONT_REG, 17)
    for i, (name, img) in enumerate(made):
        x = (i % cols) * cell_w
        y = (i // cols) * cell_h
        icon = img.resize((150, 150), Image.LANCZOS) if img.width >= 150 else img
        sheet.alpha_composite(icon, (x + (cell_w - icon.width) // 2, y + 26))
        d.text((x + cell_w // 2, y + 206), name, font=f, fill=(190, 204, 220, 255), anchor="mm")
    sheet.convert("RGB").save(os.path.join(OUT, "_preview.png"))
    print("icons:", len(made), "->", OUT)


if __name__ == "__main__":
    main()
