import math, os, random, zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

FRAME = 64
ROOT = Path("cyber_ronin_sprites")
SPR_DIR = ROOT / "assets" / "sprites"
SPR_DIR.mkdir(parents=True, exist_ok=True)


def new_frame():
    return Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))


def darken(c, f=0.65):
    return (max(0, int(c[0] * f)), max(0, int(c[1] * f)), max(0, int(c[2] * f)), c[3] if len(c) > 3 else 255)


def lighten(c, f=1.3):
    return (min(255, int(c[0] * f)), min(255, int(c[1] * f)), min(255, int(c[2] * f)), c[3] if len(c) > 3 else 255)


def with_alpha(c, a):
    return (c[0], c[1], c[2], a)


def tint_px(im, color, alpha):
    px = im.load()
    a = alpha / 255.0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            if al:
                px[x, y] = (int(r + (color[0] - r) * a), int(g + (color[1] - g) * a), int(b + (color[2] - b) * a), al)


def set_alpha(im, alpha):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            if al:
                px[x, y] = (r, g, b, alpha)


def P(im, x, y, c):
    x, y = int(x), int(y)
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), c)


def rect(im, x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            P(im, x, y, c)


def hline(im, x0, x1, y, c):
    rect(im, x0, y, x1, y, c)


def vline(im, x, y0, y1, c):
    rect(im, x, y0, x, y1, c)


def line(im, x0, y0, x1, y1, c, w=1):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    x, y = x0, y0
    while True:
        if w <= 1:
            P(im, x, y, c)
        else:
            r = w // 2
            rect(im, x - r, y - r, x - r + w - 1, y - r + w - 1, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def disc(im, cx, cy, r, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.5:
                P(im, x, y, c)


def ellipse(im, cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.02:
                P(im, x, y, c)


def ring_arc(im, cx, cy, r, a0, a1, c, w=1):
    steps = max(8, int(abs(a1 - a0) * r / 3))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if w <= 1:
            P(im, x, y, c)
        else:
            rect(im, int(x) - w // 2, int(y) - w // 2, int(x) - w // 2 + w - 1, int(y) - w // 2 + w - 1, c)


# ==================== RONIN (HERO - 14 SHEETS) ====================
R_SKIN = (224, 178, 142, 255)
R_ARMOR = (38, 42, 56, 255)
R_ARMOR_HI = (64, 72, 92, 255)
R_ARMOR_DK = (24, 26, 36, 255)
R_BELT = (218, 48, 68, 255)
R_SCARF = (232, 46, 72, 255)
R_SCARF_DK = (165, 28, 48, 255)
R_HAT = (212, 174, 92, 255)
R_HAT_HI = (242, 212, 132, 255)
R_HAT_DK = (156, 122, 58, 255)
R_VISOR = (0, 232, 255, 255)
R_PANT_F = (52, 58, 76, 255)
R_PANT_B = (36, 40, 54, 255)
R_BOOT = (28, 30, 38, 255)
R_BLADE = (235, 250, 255, 255)
R_EDGE = (0, 220, 255, 255)
R_HILT = (220, 52, 72, 255)
R_ARC1 = (255, 75, 105, 215)
R_ARC3 = (0, 238, 255, 225)


def draw_ronin(o):
    im = new_frame()
    dy, lean = o.get("dy", 0), o.get("lean", 0)
    leg_f, leg_b = o.get("leg_f", (0, 0)), o.get("leg_b", (0, 0))
    hand_f, hand_b = o.get("hand_f", (37, 36)), o.get("hand_b", (28, 37))
    sword = o.get("sword", {"angle": 58, "ext": 16})
    scarf = o.get("scarf", 0.0)

    if o.get("custom") == "flat":
        rect(im, 20, 54, 40, 59, R_ARMOR)
        rect(im, 20, 58, 40, 59, R_ARMOR_DK)
        rect(im, 26, 53, 38, 54, R_BELT)
        rect(im, 40, 53, 46, 58, R_SKIN)
        rect(im, 41, 51, 48, 53, R_HAT)
        P(im, 45, 55, R_VISOR)
        rect(im, 16, 55, 21, 59, R_PANT_F)
        rect(im, 14, 57, 17, 60, R_BOOT)
        line(im, 24, 51, 30, 47, R_SCARF, w=2)
        return finish_ronin(im, o)

    # Back arm & leg
    line(im, 28 + lean, 25 + dy, hand_b[0] + lean, hand_b[1] + dy, R_ARMOR_DK, w=3)
    rect(im, hand_b[0] + lean - 1, hand_b[1] + dy - 1, hand_b[0] + lean + 1, hand_b[1] + dy, R_SKIN)
    fx_b, fy_b = 30 + leg_b[0], 59 - leg_b[1]
    line(im, 30, 44, (30 + fx_b) / 2 + 2, (44 + fy_b) / 2, R_PANT_B, w=3)
    line(im, (30 + fx_b) / 2 + 2, (44 + fy_b) / 2, fx_b, fy_b, R_PANT_B, w=3)
    rect(im, fx_b - 1, fy_b - 1, fx_b + 1, fy_b, R_BOOT)

    # Scarf
    for i in range(15):
        x = 28 + lean - i
        y = 23 + dy + math.sin(scarf + i * 0.45) * 2.5 + i * 0.15
        rect(im, x - 1, y - 1, x + 1, y + 1, R_SCARF if i < 11 else R_SCARF_DK)

    # Torso & obi belt
    rect(im, 26 + lean, 23 + dy, 37 + lean, 41 + dy, R_ARMOR)
    rect(im, 26 + lean, 23 + dy, 37 + lean, 25 + dy, R_ARMOR_HI)
    rect(im, 33 + lean, 22 + dy, 39 + lean, 27 + dy, R_ARMOR_HI)
    rect(im, 25 + lean, 34 + dy, 38 + lean, 36 + dy, R_BELT)
    rect(im, 24 + lean, 36 + dy, 26 + lean, 45 + dy, R_BELT)

    # Head & kasa hat
    rect(im, 29 + lean, 21 + dy, 36 + lean, 23 + dy, R_SCARF)
    rect(im, 29 + lean, 15 + dy, 36 + lean, 21 + dy, R_SKIN)
    rect(im, 30 + lean, 18 + dy, 36 + lean, 21 + dy, R_ARMOR_DK)
    rect(im, 34 + lean, 16 + dy, 36 + lean, 17 + dy, R_VISOR)
    hline(im, 24 + lean, 41 + lean, 15 + dy, R_HAT_DK)
    hline(im, 25 + lean, 40 + lean, 14 + dy, R_HAT)
    hline(im, 27 + lean, 38 + lean, 13 + dy, R_HAT)
    hline(im, 29 + lean, 36 + lean, 12 + dy, R_HAT_HI)
    hline(im, 31 + lean, 34 + lean, 11 + dy, R_HAT_HI)

    # Front leg & arm
    fx_f, fy_f = 34 + leg_f[0], 59 - leg_f[1]
    line(im, 34, 44, (34 + fx_f) / 2 + 2, (44 + fy_f) / 2, R_PANT_F, w=3)
    line(im, (34 + fx_f) / 2 + 2, (44 + fy_f) / 2, fx_f, fy_f, R_PANT_F, w=3)
    rect(im, fx_f - 1, fy_f - 1, fx_f + 1, fy_f, R_BOOT)

    hx, hy = hand_f[0] + lean, hand_f[1] + dy
    line(im, 35 + lean, 25 + dy, hx, hy, R_ARMOR, w=3)
    rect(im, hx - 1, hy - 1, hx + 1, hy, R_SKIN)

    # Katana
    if sword:
        a = math.radians(sword["angle"])
        ext = sword["ext"] + 2
        dx, dyu = math.cos(a), math.sin(a)
        line(im, hx - dx * 2, hy - dyu * 2, hx - dx * 7, hy - dyu * 7, R_HILT, w=2)
        b1 = ext * 0.72
        a2 = a + math.radians(-10)
        mx, my = hx + dx * b1, hy + dyu * b1
        ex, ey = mx + math.cos(a2) * (ext - b1), my + math.sin(a2) * (ext - b1)
        line(im, hx, hy, mx, my, R_BLADE, w=2)
        line(im, mx, my, ex, ey, R_BLADE, w=1)
        line(im, hx, hy, mx, my, R_EDGE, w=1)
        if sword.get("flash"):
            line(im, hx, hy, ex, ey, sword["flash"], w=2)
        if sword.get("glow", 0) > 0:
            line(im, hx - 2, hy - 2, ex + 2 * dx, ey + 2 * dyu, with_alpha(R_VISOR, int(40 + 130 * sword["glow"])), w=2)

    if o.get("arc"):
        arc = o["arc"]
        ring_arc(im, arc["cx"], arc["cy"], arc["r"], arc["a0"], arc["a1"], arc["c"], w=2)

    return finish_ronin(im, o)


def finish_ronin(im, o):
    if o.get("tint"):
        tint_px(im, o["tint"][0], o["tint"][1])
    if o.get("alpha"):
        cyan = Image.new("RGBA", im.size, (0, 0, 0, 0))
        cyan.paste(R_VISOR, (0, 0), im.split()[3])
        out = new_frame()
        for dx2, dy2 in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            out.alpha_composite(cyan, (dx2, dy2))
        out.alpha_composite(im)
        set_alpha(out, o["alpha"])
        return out
    return im


def ronin_roll():
    fr = []
    for i in range(5):
        im = new_frame()
        cx, cy, r, rot = 32, 41, 17, math.radians(i * 72)
        px = im.load()
        for y in range(cy - r - 2, cy + r + 3):
            for x in range(cx - r - 2, cx + r + 3):
                d = math.hypot(x - cx, y - cy)
                if d <= r:
                    seg = int(((math.atan2(y - cy, x - cx) + rot) % (2 * math.pi)) / (2 * math.pi / 8)) % 8
                    px[x, y] = R_ARMOR_DK if d > r - 1.6 else (R_BELT if seg in (1, 5) else (R_VISOR if seg == 4 else R_ARMOR))
        fr.append(im)
    return fr


# ==================== ENEMIES (15 SHEETS) ====================
def trooper_base(o):
    im = new_frame()
    dy, lean = o.get("dy", 0), o.get("lean", 0)
    lf, lb = o.get("leg_f", (0, 0)), o.get("leg_b", (0, 0))
    foot = 56
    line(im, 31 + lean, foot - 15 + dy, 31 + lb[0], foot - 2 - lb[1], (28, 32, 44, 255), w=3)
    rect(im, 26 + lean, foot - 34 + dy, 38 + lean, foot - 17 + dy, (64, 76, 98, 255))
    rect(im, 25 + lean, foot - 18 + dy, 39 + lean, foot - 17 + dy, (235, 65, 55, 255))
    line(im, 34 + lean, foot - 15 + dy, 34 + lf[0], foot - 2 - lf[1], (36, 42, 56, 255), w=3)
    rect(im, 28 + lean, foot - 45 + dy, 37 + lean, foot - 35 + dy, (48, 56, 74, 255))
    rect(im, 33 + lean, foot - 41 + dy, 37 + lean, foot - 39 + dy, (255, 65, 55, 255))
    sx = 40 + lean
    if o.get("thrust"):
        tx = o["thrust"]
        line(im, sx - 6 + tx, foot - 28 + dy, sx + 15 + tx, foot - 28 + dy, (140, 150, 170, 255), w=2)
        line(im, sx + 15 + tx, foot - 28 + dy, sx + 22 + tx, foot - 28 + dy, (0, 230, 255, 255), w=3)
    else:
        tip_y = foot - 52 + dy + o.get("spear_dy", 0)
        vline(im, sx, tip_y, foot - 2 + dy, (140, 150, 170, 255))
        rect(im, sx - 1, tip_y - 6, sx + 1, tip_y, (0, 230, 255, 255))
    return im


def sniper_base(o):
    im = new_frame()
    dy, lean = o.get("dy", 0), o.get("lean", 0)
    lf, lb = o.get("leg_f", (0, 0)), o.get("leg_b", (0, 0))
    foot = 56
    line(im, 31 + lean, foot - 15 + dy, 31 + lb[0], foot - 2 - lb[1], (28, 34, 38, 255), w=3)
    rect(im, 27 + lean, foot - 34 + dy, 37 + lean, foot - 16 + dy, (48, 86, 72, 255))
    line(im, 34 + lean, foot - 15 + dy, 34 + lf[0], foot - 2 - lf[1], (34, 42, 46, 255), w=3)
    rect(im, 28 + lean, foot - 44 + dy, 37 + lean, foot - 35 + dy, (38, 68, 58, 255))
    rect(im, 33 + lean, foot - 40 + dy, 37 + lean, foot - 38 + dy, (50, 255, 130, 255))
    rx, hy = 34 + lean - int(o.get("draw", 0) * 3), foot - 28 + dy
    rect(im, rx - 4, hy - 1, rx + 14, hy + 2, (72, 78, 92, 255))
    hline(im, rx + 14, rx + 21, hy, (110, 120, 140, 255))
    if o.get("draw", 0) > 0:
        hline(im, rx + 22, min(63, rx + 36), hy, (50, 255, 130, 180))
    if o.get("release"):
        hline(im, rx + 21, 63, hy, (180, 255, 200, 240))
    return im


def hacker_base(o):
    im = new_frame()
    dy, lean, sway = o.get("dy", 0), o.get("lean", 0), o.get("sway", 0)
    foot = 56
    top = foot - 36 + dy
    for y in range(top, foot + 1):
        w = 5 + int((y - top) * 0.22)
        rect(im, 32 - w + lean + sway, y, 32 + w + lean - sway, y, (34, 48, 82, 255))
    rect(im, 28 + lean, top - 10, 37 + lean, top - 1, (28, 40, 70, 255))
    rect(im, 32 + lean, top - 7, 37 + lean, top - 5, (180, 95, 255, 255))
    sx = 40 + lean + o.get("thrust", 0)
    vline(im, sx, top - 12, foot, (95, 105, 125, 255))
    disc(im, sx, top - 16, 3, o.get("orb", (185, 85, 255, 255)))
    return im


def mech_base(o):
    im = new_frame()
    dy, lean = o.get("dy", 0), o.get("lean", 0)
    lf, lb = o.get("leg_f", (0, 0)), o.get("leg_b", (0, 0))
    foot = 54
    line(im, 29 + lean, foot - 16 + dy, 28 + lb[0], foot - 2 - lb[1], (42, 46, 56, 255), w=5)
    line(im, 36 + lean, foot - 16 + dy, 36 + lf[0], foot - 2 - lf[1], (34, 38, 46, 255), w=5)
    rect(im, 22 + lean, foot - 38 + dy, 42 + lean, foot - 18 + dy, (188, 126, 38, 255))
    rect(im, 21 + lean, foot - 19 + dy, 43 + lean, foot - 17 + dy, (42, 46, 56, 255))
    rect(im, 27 + lean, foot - 47 + dy, 38 + lean, foot - 39 + dy, (54, 60, 72, 255))
    rect(im, 33 + lean, foot - 44 + dy, 38 + lean, foot - 42 + dy, (255, 195, 45, 255))
    hx = 42 + lean
    hy = foot - 50 + dy if o.get("raise") else (foot - 14 + dy if o.get("smash") else foot - 26 + dy)
    rect(im, hx + 4, hy - 6, hx + 16, hy + 2, (210, 220, 235, 255))
    return im


def drone_base(wing=0.0, dive=False):
    im = new_frame()
    cx, cy = 31, 21
    ellipse(im, cx, cy, 8, 6, (56, 64, 78, 255))
    rect(im, cx + 3, cy - 1, cx + 7, cy + 1, (255, 65, 65, 255))
    if dive:
        line(im, cx - 5, cy - 4, cx - 18, cy - 12, (0, 225, 255, 220), w=2)
    else:
        dyw = int(wing * 2)
        for sgn in (-1, 1):
            hline(im, cx + sgn * 14 - 8, cx + sgn * 14 + 8, cy - 7 + dyw, (0, 225, 255, 220))
    return im


# ==================== SHOGUN BOSS (7 SHEETS) ====================
def shogun_base(o):
    im = new_frame()
    dy, lean, sway = o.get("dy", 0), o.get("lean", 0), o.get("sway", 0)
    bottom = 63
    sy = bottom - 40 + dy
    for y in range(sy, bottom + 1):
        w = int(8 + 10 * ((y - sy) / (bottom - sy))) + (sway if y > bottom - 8 else 0)
        rect(im, 32 - w + lean, y, 32 + w + lean, y, (142, 24, 38, 255) if (y - sy) % 10 else (96, 16, 26, 255))
    rect(im, 24 + lean, sy + 3, 40 + lean, sy + 4, (235, 190, 65, 255))
    rect(im, 27 + lean, sy - 10, 37 + lean, sy - 1, (44, 48, 60, 255))
    rect(im, 30 + lean, sy - 6, 36 + lean, sy - 4, (0, 235, 255, 255))
    # Crescent cyber-horns
    line(im, 27 + lean, sy - 9, 22 + lean, sy - 18, (235, 190, 65, 255), w=2)
    line(im, 37 + lean, sy - 9, 42 + lean, sy - 18, (235, 190, 65, 255), w=2)
    sx = 44 + lean
    vline(im, sx, sy - 16, bottom - 3, (120, 130, 150, 255))
    rect(im, sx - 1, sy - 24, sx + 2, sy - 15, (0, 235, 255, 255))
    if o.get("flame"):
        disc(im, 46 + lean, sy, int(3 + o["flame"] * 5), (0, 235, 255, 255))
    if o.get("fb"):
        disc(im, o["fb"], sy, 5, (0, 235, 255, 255))
    if o.get("smoke"):
        set_alpha(im, int(255 * (1 - 0.6 * o["smoke"])))
    return im


# ==================== PICKUPS (4 SHEETS) ====================
def chip_frames():
    fr = []
    for i in range(8):
        im = new_frame()
        s = 10 + (0, 1, 2, 1, 0, 1, 2, 1)[i]
        rect(im, 32 - s, 32 - s, 32 + s, 32 + s, (0, 210, 245, 255))
        rect(im, 32 - s + 3, 32 - s + 3, 32 + s - 3, 32 + s - 3, (30, 45, 65, 255))
        rect(im, 30, 30, 34, 34, (220, 255, 255, 255))
        fr.append(im)
    return fr


def battery_frame():
    im = new_frame()
    rect(im, 25, 23, 39, 44, (45, 215, 110, 255))
    rect(im, 29, 19, 35, 23, (235, 195, 65, 255))
    rect(im, 28, 27, 36, 40, (170, 255, 200, 255))
    return [im]


def medkit_frame():
    im = new_frame()
    rect(im, 21, 23, 43, 43, (235, 240, 248, 255))
    rect(im, 30, 26, 34, 40, (225, 45, 65, 255))
    rect(im, 25, 31, 39, 35, (225, 45, 65, 255))
    return [im]


def spark_frame():
    im = new_frame()
    disc(im, 32, 32, 4, (0, 225, 255, 255))
    disc(im, 32, 32, 2, (230, 255, 255, 255))
    return [im]


# ==================== ASSEMBLE ALL 40 SHEETS ====================
WALK_POSES = [((3, 0), (-3, 0), 0), ((1, 2), (-1, 0), -1), ((-3, 0), (3, 0), 0), ((-1, 0), (1, 2), -1)]

SHEETS = {
    # Hero (14)
    "ronin_idle_sheet": [draw_ronin({"dy": d, "scarf": p}) for d, p in ((0, 0.0), (-1, 1.3), (-1, 2.6), (0, 3.9))],
    "ronin_run_sheet": [draw_ronin({"lean": 4, "dy": i % 2 - 1, "leg_f": (6 if i < 3 else -5, 0), "leg_b": (-5 if i < 3 else 6, 0), "scarf": 0.4 * i}) for i in range(6)],
    "ronin_jump_sheet": [draw_ronin({"dy": 5, "lean": 2}), draw_ronin({"dy": -2, "lean": 1, "leg_f": (2, 10), "leg_b": (-2, 8)})],
    "ronin_fall_sheet": [draw_ronin({"dy": 0, "lean": -1}), draw_ronin({"dy": 1, "lean": 0})],
    "ronin_land_sheet": [draw_ronin({"dy": 9, "lean": 2}), draw_ronin({"dy": 4, "lean": 1})],
    "ronin_attack1_sheet": [draw_ronin({"lean": l, "sword": {"angle": a, "ext": 20}, "arc": {"cx": 34, "cy": 28, "r": 21, "a0": -30, "a1": 30, "c": R_ARC1} if ar else None}) for l, a, ar in ((-2, 195, 0), (3, -8, 1), (3, 8, 1), (1, 35, 1), (0, 55, 0))],
    "ronin_attack2_sheet": [draw_ronin({"lean": l, "sword": {"angle": a, "ext": 20}, "arc": {"cx": 34, "cy": 28, "r": 21, "a0": 30, "a1": -45, "c": R_ARC1} if ar else None}) for l, a, ar in ((1, 30, 0), (2, -25, 1), (1, -45, 1), (0, -60, 1), (0, -30, 0))],
    "ronin_attack3_sheet": [draw_ronin({"lean": l, "sword": {"angle": a, "ext": 26}, "arc": {"cx": 34, "cy": 28, "r": 24, "a0": -50, "a1": 45, "c": R_ARC3} if ar else None}) for l, a, ar in ((-3, -115, 0), (-1, -60, 0), (4, 12, 1), (3, 30, 1), (1, 48, 1), (0, 58, 0))],
    "ronin_charge_sheet": [draw_ronin({"dy": 3, "lean": -2, "sword": {"angle": 200, "ext": 17, "glow": i / 5.0}}) for i in range(6)],
    "ronin_parry_sheet": [draw_ronin({"sword": {"angle": -88, "ext": 18, "flash": (255, 240, 140, 255) if i > 0 else None}}) for i in range(3)],
    "ronin_roll_sheet": ronin_roll(),
    "ronin_hurt_sheet": [draw_ronin({"lean": l, "dy": 1, "tint": ((235, 50, 75), 85)}) for l in (-4, -6, -3)],
    "ronin_death_sheet": [draw_ronin({"lean": -5, "dy": 2}), draw_ronin({"lean": -8, "dy": 8}), draw_ronin({"lean": -6, "dy": 15}), draw_ronin({"custom": "flat"}), draw_ronin({"custom": "flat", "tint": ((235, 50, 75), 95)})],
    "ronin_stealth_sheet": [draw_ronin({"dy": 8, "lean": 3, "scarf": 0.6 * i, "sword": {"angle": 40, "ext": 9}, "alpha": 128}) for i in range(3)],
    # Enemies (15)
    "trooper_walk_sheet": [trooper_base({"leg_f": lf, "leg_b": lb, "dy": d}) for lf, lb, d in WALK_POSES],
    "trooper_telegraph_sheet": [trooper_base({"dy": 1, "lean": -2, "spear_dy": -6 - 2 * i}) for i in range(2)],
    "trooper_attack_sheet": [trooper_base({}), trooper_base({"thrust": 8, "lean": 3}), trooper_base({"thrust": 12, "lean": 3})],
    "sniper_walk_sheet": [sniper_base({"leg_f": lf, "leg_b": lb, "dy": d}) for lf, lb, d in WALK_POSES],
    "sniper_charge_sheet": [sniper_base({"draw": 0.25 + 0.25 * i, "dy": 1, "lean": -1}) for i in range(4)],
    "sniper_fire_sheet": [sniper_base({"release": True, "lean": -2}), sniper_base({"release": True, "lean": -1})],
    "hacker_walk_sheet": [hacker_base({"dy": d, "sway": 1 if i in (0, 3) else -1}) for i, d in enumerate((0, -1, 0, -1))],
    "hacker_charge_sheet": [hacker_base({"dy": 1, "orb": (0, 240, 255, 255)}) for _ in range(4)],
    "hacker_fire_sheet": [hacker_base({"thrust": 3, "orb": (0, 240, 255, 255)}), hacker_base({"thrust": 9, "orb": (0, 240, 255, 255)})],
    "mech_walk_sheet": [mech_base({"leg_f": lf, "leg_b": lb, "dy": d}) for lf, lb, d in WALK_POSES],
    "mech_telegraph_sheet": [mech_base({"raise": True, "dy": 1}), mech_base({"raise": True, "dy": 1})],
    "mech_attack_sheet": [mech_base({"raise": True}), mech_base({"smash": True, "lean": 3}), mech_base({"smash": True, "lean": 4})],
    "mech_stagger_sheet": [mech_base({"lean": 2, "dy": 2}), mech_base({"lean": 3, "dy": 3})],
    "drone_hover_sheet": [drone_base(w) for w in (-1.0, -0.3, 1.0, -0.3)],
    "drone_dive_sheet": [drone_base(dive=True), drone_base(dive=True)],
    # Boss (7)
    "shogun_idle_sheet": [shogun_base({"sway": s, "dy": d}) for s, d in ((0, 0), (1, -1), (0, 0), (-1, -1))],
    "shogun_charge_sheet": [shogun_base({"flame": f}) for f in (0.2, 0.5, 0.8, 1.0)],
    "shogun_fire_sheet": [shogun_base({"fb": 52}), shogun_base({"fb": 60})],
    "shogun_teleport_sheet": [shogun_base({}), shogun_base({"smoke": 0.5}), shogun_base({"smoke": 0.9})],
    "shogun_telegraph_sheet": [shogun_base({"dy": -1}), shogun_base({"dy": 1, "lean": -2})],
    "shogun_attack_sheet": [shogun_base({}), shogun_base({"lean": 2}), shogun_base({"lean": 4, "dy": 2})],
    "shogun_stagger_sheet": [shogun_base({"lean": -4, "dy": 1}), shogun_base({"lean": -6, "dy": 2})],
    # Pickups (4)
    "chip_sheet": chip_frames(),
    "battery_sheet": battery_frame(),
    "medkit_sheet": medkit_frame(),
    "spark_sheet": spark_frame(),
}

for name, frames in SHEETS.items():
    sheet = Image.new("RGBA", (FRAME * len(frames), FRAME), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * FRAME, 0))
    sheet.save(SPR_DIR / f"{name}.png")

# Generate 960x540 Cyber-Tokyo Title Art
W, H = 960, 540
title = Image.new("RGBA", (W, H), (14, 16, 28, 255))
td = ImageDraw.Draw(title)
for y in range(H):
    t = y / H
    td.line([(0, y), (W, y)], fill=(int(14 + 45 * t), int(16 + 20 * t), int(32 + 65 * t), 255))
td.ellipse((710, 80, 830, 200), fill=(235, 45, 75, 255))  # Crimson cyber-moon
random.seed(42)
for bx in range(0, W, 55):
    bh = random.randint(140, 320)
    td.rectangle((bx, H - bh, bx + 48, H), fill=(22, 26, 42, 255))
    for wy in range(H - bh + 15, H - 20, 18):
        if random.random() > 0.4:
            td.rectangle((bx + 10, wy, bx + 18, wy + 6), fill=(0, 225, 255, 220))
title.convert("RGB").save(ROOT / "assets" / "title_art.png")

# Zip output
with zipfile.ZipFile("cyber_ronin_sprites.zip", "w", zipfile.ZIP_DEFLATED) as zf:
    for p in sorted(ROOT.rglob("*")):
        if p.is_file():
            zf.write(p, p.relative_to(ROOT.parent))

print(f"Created cyber_ronin_sprites.zip with {len(SHEETS)} sprite sheets + title_art.png!")
