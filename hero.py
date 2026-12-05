"""Hero (Aladdin) sprite sheets. All art faces RIGHT. 64x64 frames, feet baseline row 59."""
import math
from pixelib import *

# Palette
SKIN = (232, 180, 128, 255)
VEST = (34, 136, 138, 255)
VEST_HI = (58, 172, 172, 255)
VEST_DK = darken(VEST, 0.7)
SASH = (238, 196, 82, 255)
SCARF = (232, 124, 36, 255)
SCARF_DK = darken(SCARF, 0.75)
CAP = (54, 194, 92, 255)
CAP_DK = darken(CAP, 0.75)
HAIR = (42, 28, 26, 255)
PANT_F = (242, 242, 238, 255)
PANT_B = (205, 205, 200, 255)
BOOT = (86, 74, 62, 255)
BLADE = (245, 248, 255, 255)
STEEL = (188, 198, 220, 255)
HILT = (240, 200, 80, 255)
PARRY_FLASH = (180, 240, 255, 255)
ARC3 = (120, 240, 255, 220)
GLOW = (238, 196, 82, 255)

SHOULDER_F = (35, 25)
SHOULDER_B = (28, 25)
HIP_F = (34, 44)
HIP_B = (30, 44)


def draw_hero(o):
    """o: pose dict. Returns 64x64 RGBA frame."""
    im = new_frame()
    dy = o.get('dy', 0)
    lean = o.get('lean', 0)
    leg_f = o.get('leg_f', (0, 0))
    leg_b = o.get('leg_b', (0, 0))
    hand_f = o.get('hand_f', (37, 36))
    hand_b = o.get('hand_b', (28, 37))
    sword = o.get('sword', {'angle': 60, 'ext': 14})
    scarf = o.get('scarf', 0.0)
    custom = o.get('custom')

    def T(p):  # torso-space transform
        return (p[0] + lean, p[1] + dy)

    if custom == 'flat':
        draw_flat(im)
        return finish(im, o)

    # ---- back arm ----
    arm(im, T(SHOULDER_B), (hand_b[0] + lean, hand_b[1] + dy), VEST_DK)

    # ---- back leg ----
    leg(im, HIP_B, (30 + leg_b[0], 59 - leg_b[1]), PANT_B)

    # ---- scarf (trails LEFT behind body) ----
    nx, ny = T((29, 23))
    for i in range(14):
        x = nx - i
        y = ny + math.sin(scarf + i * 0.5) * 2.4 + i * 0.12
        c = SCARF if i < 10 else SCARF_DK
        rect(im, x - 1, y - 1, x + 1, y + 1, c)

    # ---- torso / vest ----
    tx, ty = T((0, 0))
    vest_top = T((26, 23))
    rect(im, 26 + lean, 23 + dy, 37 + lean, 40 + dy, VEST)
    rect(im, 26 + lean, 23 + dy, 37 + lean, 25 + dy, VEST_HI)
    rect(im, 36 + lean, 23 + dy, 37 + lean, 30 + dy, VEST_HI)
    rect(im, 26 + lean, 38 + dy, 37 + lean, 40 + dy, VEST_DK)
    # gold sash
    rect(im, 25 + lean, 33 + dy, 38 + lean, 35 + dy, SASH)
    rect(im, 24 + lean, 35 + dy, 26 + lean, 44 + dy, SASH)
    rect(im, 24 + lean, 42 + dy, 26 + lean, 44 + dy, darken(SASH, 0.8))
    # neck
    rect(im, 31 + lean, 21 + dy, 34 + lean, 22 + dy, SKIN)

    # ---- head ----
    hx, hy = lean, dy
    rect(im, 29 + hx, 14 + hy, 36 + hx, 21 + hy, SKIN)
    rect(im, 29 + hx, 16 + hy, 31 + hx, 18 + hy, HAIR)   # hair back
    P(im, 35 + hx, 17 + hy, HAIR)                        # eye
    rect(im, 34 + hx, 21 + hy, 36 + hx, 21 + hy, darken(SKIN, 0.85))
    # green cap
    rect(im, 28 + hx, 11 + hy, 37 + hx, 15 + hy, CAP)
    rect(im, 28 + hx, 11 + hy, 37 + hx, 12 + hy, lighten(CAP, 1.2))
    rect(im, 37 + hx, 14 + hy, 38 + hx, 15 + hy, CAP)    # brim front
    rect(im, 28 + hx, 15 + hy, 37 + hx, 15 + hy, CAP_DK)

    # ---- front leg ----
    leg(im, HIP_F, (34 + leg_f[0], 59 - leg_f[1]), PANT_F)

    # ---- front arm ----
    arm(im, T(SHOULDER_F), (hand_f[0] + lean, hand_f[1] + dy), VEST)

    # ---- scimitar ----
    if sword:
        ghost = o.get('ghost')
        if ghost:
            draw_sword(im, hand_f[0] + lean, hand_f[1] + dy,
                       {'angle': ghost, 'ext': sword.get('ext', 14) - 2, 'ghost': True})
        draw_sword(im, hand_f[0] + lean, hand_f[1] + dy, sword)

    # ---- slash arc ----
    arc = o.get('arc')
    if arc:
        ring_arc(im, arc['cx'], arc['cy'], arc['r'], arc['a0'], arc['a1'], arc['c'], w=2)

    return finish(im, o)


def finish(im, o):
    tint = o.get('tint')
    if tint:
        tint_px(im, tint[0], tint[1])
    alpha = o.get('alpha')
    if alpha:
        cyan = Image.new('RGBA', im.size, (0, 0, 0, 0))
        cyan.paste((110, 238, 255, 255), (0, 0), im.split()[3])
        out = new_frame()
        for dx2, dy2 in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            out.alpha_composite(cyan, (dx2, dy2))
        out.alpha_composite(im)
        set_alpha(out, alpha)
        return out
    return im


def arm(im, s, e, c):
    line(im, s[0], s[1], e[0], e[1], c, w=3)
    rect(im, e[0] - 1, e[1] - 1, e[0] + 1, e[1], SKIN)


def leg(im, hip, foot, c):
    kx = (hip[0] + foot[0]) / 2 + 2
    ky = (hip[1] + foot[1]) / 2
    line(im, hip[0], hip[1], kx, ky, c, w=3)
    line(im, kx, ky, foot[0], foot[1], c, w=3)
    rect(im, foot[0] - 1, foot[1] - 1, foot[0] + 1, foot[1] + 1, BOOT)


def draw_sword(im, hx, hy, s):
    a = math.radians(s['angle'])
    ext = s['ext']
    dx, dyu = math.cos(a), math.sin(a)
    ghost = s.get('ghost', False)
    edge = with_alpha(STEEL, 105) if ghost else STEEL
    col = with_alpha((244, 248, 255), 140) if ghost else BLADE
    b1 = ext * 0.55
    b2 = ext - b1
    a2 = a + math.radians(18 if not s.get('flip_curve') else -18)
    mx, my = hx + dx * b1, hy + dyu * b1
    ex, ey = mx + math.cos(a2) * b2, my + math.sin(a2) * b2
    if not ghost:
        line(im, hx - dx * 2, hy - dyu * 2, hx - dx * 6, hy - dyu * 6, HILT, w=2)
        P(im, hx - dx * 3 - dyu, hy - dyu * 3 + dx, HILT)
        P(im, hx - dx * 3 + dyu, hy - dyu * 3 - dx, HILT)
    line(im, hx, hy, mx, my, edge, w=3)
    line(im, mx, my, ex, ey, edge, w=3)
    line(im, hx, hy, mx, my, col, w=1)
    line(im, mx, my, ex, ey, col, w=1)
    P(im, ex, ey, col)
    if not ghost:
        flash = s.get('flash')
        if flash:
            line(im, hx, hy, mx, my, flash, w=1)
            line(im, mx, my, ex, ey, flash, w=1)
        glow = s.get('glow', 0)
        if glow > 0:
            g = with_alpha(GLOW, int(40 + 120 * glow))
            line(im, hx - dx, hy - dyu, ex + dx, ey + dyu, g, w=2)
            if glow > 0.45:
                disc(im, ex, ey, 2 + int(3 * glow), with_alpha(GLOW, int(80 + 130 * glow)))


def draw_flat(im):
    # lying flat, head to the right (fell forward), feet row 59
    rect(im, 20, 53, 40, 58, VEST)
    rect(im, 20, 57, 40, 58, VEST_DK)
    rect(im, 26, 52, 38, 53, SASH)
    rect(im, 40, 52, 46, 57, SKIN)
    rect(im, 41, 50, 47, 52, CAP)
    P(im, 45, 54, HAIR)
    rect(im, 16, 54, 21, 58, PANT_F)
    rect(im, 14, 56, 17, 58, BOOT)
    line(im, 24, 50, 30, 46, SCARF, w=2)
    line(im, 30, 46, 34, 47, SCARF_DK, w=2)


# ---------------------------------------------------------------- animations
def idle():
    fr = []
    params = [(0, 0.0), (-1, 1.3), (-1, 2.6), (0, 3.9)]
    for dyv, ph in params:
        fr.append(draw_hero({'dy': dyv, 'scarf': ph,
                             'hand_f': (37, 36 + dyv), 'hand_b': (28, 37 + dyv),
                             'sword': {'angle': 62, 'ext': 14}}))
    return fr


def run():
    fr = []
    poses = [
        {'leg_f': (8, 0), 'leg_b': (-7, 0), 'lean': 3, 'dy': 0},
        {'leg_f': (3, 3), 'leg_b': (-1, 1), 'lean': 3, 'dy': -1},
        {'leg_f': (-4, 1), 'leg_b': (5, 0), 'lean': 3, 'dy': 0},
        {'leg_f': (-7, 0), 'leg_b': (8, 0), 'lean': 3, 'dy': 0},
        {'leg_f': (-1, 1), 'leg_b': (3, 3), 'lean': 3, 'dy': -1},
        {'leg_f': (5, 0), 'leg_b': (-4, 1), 'lean': 3, 'dy': 0},
    ]
    for i, p in enumerate(poses):
        swing = (8 if i in (0, 5) else -6) if i < 3 else (6 if i in (3, 2) else -7)
        fr.append(draw_hero({**p,
                             'hand_f': (36 + (4 if i % 3 == 0 else -3), 34),
                             'hand_b': (29 - (4 if i % 3 == 0 else -3), 35),
                             'scarf': 0.4 * i,
                             'sword': {'angle': 100 if i % 2 else 80, 'ext': 12}}))
    return fr


def jump():
    f0 = draw_hero({'dy': 5, 'lean': 2,
                    'leg_f': (-4, 2), 'leg_b': (3, 0),
                    'hand_f': (34, 40), 'hand_b': (25, 34),
                    'scarf': 1.0, 'sword': {'angle': 130, 'ext': 12}})
    f1 = draw_hero({'dy': -2, 'lean': 1,
                    'leg_f': (2, 10), 'leg_b': (-2, 8),
                    'hand_f': (39, 24), 'hand_b': (24, 26),
                    'scarf': 2.4, 'sword': {'angle': 30, 'ext': 12}})
    return [f0, f1]


def fall():
    f0 = draw_hero({'dy': 0, 'lean': -1,
                    'leg_f': (4, 0), 'leg_b': (-3, 1),
                    'hand_f': (40, 16), 'hand_b': (23, 18),
                    'scarf': -2.2, 'sword': {'angle': -40, 'ext': 12}})
    f1 = draw_hero({'dy': 1, 'lean': 0,
                    'leg_f': (3, 1), 'leg_b': (-4, 0),
                    'hand_f': (39, 15), 'hand_b': (24, 16),
                    'scarf': -1.4, 'sword': {'angle': -50, 'ext': 12}})
    return [f0, f1]


def land():
    f0 = draw_hero({'dy': 9, 'lean': 2,
                    'leg_f': (5, 0), 'leg_b': (-5, 0),
                    'hand_f': (34, 42), 'hand_b': (26, 44),
                    'scarf': 0.8, 'sword': {'angle': 20, 'ext': 10}})
    f1 = draw_hero({'dy': 4, 'lean': 1,
                    'leg_f': (3, 0), 'leg_b': (-3, 0),
                    'hand_f': (35, 40), 'hand_b': (27, 40),
                    'scarf': 0.4, 'sword': {'angle': 45, 'ext': 11}})
    return [f0, f1]


def attack1():
    fr = []
    fr.append(draw_hero({'lean': -2, 'hand_f': (30, 30), 'hand_b': (29, 34),
                         'sword': {'angle': 195, 'ext': 14}}))
    fr.append(draw_hero({'lean': 3, 'hand_f': (40, 27), 'hand_b': (27, 33),
                         'sword': {'angle': -8, 'ext': 18}, 'ghost': 195}))
    fr.append(draw_hero({'lean': 3, 'hand_f': (41, 31), 'hand_b': (27, 33),
                         'sword': {'angle': 8, 'ext': 18}, 'ghost': -8}))
    fr.append(draw_hero({'lean': 1, 'hand_f': (40, 36), 'hand_b': (28, 35),
                         'sword': {'angle': 35, 'ext': 17}, 'ghost': 8}))
    fr.append(draw_hero({'lean': 0, 'hand_f': (38, 38), 'hand_b': (28, 36),
                         'sword': {'angle': 55, 'ext': 14}}))
    return fr


def attack2():
    fr = []
    fr.append(draw_hero({'lean': 1, 'hand_f': (40, 36), 'hand_b': (28, 35),
                         'sword': {'angle': 30, 'ext': 18}}))
    fr.append(draw_hero({'lean': 2, 'hand_f': (42, 25), 'hand_b': (27, 32),
                         'sword': {'angle': -25, 'ext': 18}, 'ghost': 30}))
    fr.append(draw_hero({'lean': 1, 'hand_f': (41, 20), 'hand_b': (27, 30),
                         'sword': {'angle': -45, 'ext': 20}, 'ghost': -25}))
    fr.append(draw_hero({'lean': 0, 'hand_f': (37, 22), 'hand_b': (28, 30),
                         'sword': {'angle': -60, 'ext': 16}, 'ghost': -45}))
    fr.append(draw_hero({'lean': 0, 'hand_f': (36, 26), 'hand_b': (28, 33),
                         'sword': {'angle': -30, 'ext': 14}}))
    return fr


def attack3():
    fr = []
    fr.append(draw_hero({'lean': -3, 'dy': 1, 'hand_f': (33, 17), 'hand_b': (29, 32),
                         'sword': {'angle': -100, 'ext': 14}}))
    fr.append(draw_hero({'lean': -1, 'dy': 2, 'hand_f': (37, 19), 'hand_b': (28, 33),
                         'sword': {'angle': -55, 'ext': 20}, 'ghost': -100}))
    fr.append(draw_hero({'lean': 4, 'dy': 1, 'leg_f': (6, 0), 'leg_b': (-5, 0),
                         'hand_f': (40, 28), 'hand_b': (26, 34),
                         'sword': {'angle': 12, 'ext': 18}, 'ghost': -55,
                         'arc': {'cx': 34, 'cy': 28, 'r': 22, 'a0': -60, 'a1': 10, 'c': ARC3}}))
    fr.append(draw_hero({'lean': 3, 'leg_f': (5, 0), 'leg_b': (-4, 0),
                         'hand_f': (40, 34), 'hand_b': (27, 34),
                         'sword': {'angle': 30, 'ext': 18}, 'ghost': 12,
                         'arc': {'cx': 34, 'cy': 28, 'r': 23, 'a0': 5, 'a1': 45, 'c': ARC3}}))
    fr.append(draw_hero({'lean': 1, 'hand_f': (40, 38), 'hand_b': (28, 35),
                         'sword': {'angle': 48, 'ext': 20},
                         'arc': {'cx': 34, 'cy': 28, 'r': 23, 'a0': 40, 'a1': 65, 'c': with_alpha(ARC3, 120)}}))
    fr.append(draw_hero({'lean': 0, 'hand_f': (38, 38), 'hand_b': (28, 36),
                         'sword': {'angle': 58, 'ext': 15}}))
    return fr


def charge():
    fr = []
    poses = [
        {'dy': 2, 'lean': -1, 'hand_f': (31, 30), 'hand_b': (30, 34), 'angle': 215, 'ext': 13},
        {'dy': 3, 'lean': -2, 'hand_f': (30, 30), 'hand_b': (30, 34), 'angle': 208, 'ext': 15},
        {'dy': 4, 'lean': -2, 'hand_f': (29, 29), 'hand_b': (31, 35), 'angle': 200, 'ext': 17},
        {'dy': 5, 'lean': -3, 'hand_f': (29, 28), 'hand_b': (31, 35), 'angle': 193, 'ext': 19},
        {'dy': 5, 'lean': -3, 'hand_f': (28, 28), 'hand_b': (32, 35), 'angle': 187, 'ext': 21},
        {'dy': 6, 'lean': -4, 'hand_f': (32, 27), 'hand_b': (32, 36), 'angle': 181, 'ext': 20},
    ]
    for i, p in enumerate(poses):
        g = i / 5.0
        fr.append(draw_hero({'dy': p['dy'], 'lean': p['lean'],
                             'leg_f': (2, 0), 'leg_b': (-2, 0),
                             'hand_f': p['hand_f'], 'hand_b': p['hand_b'],
                             'scarf': 0.5 * i,
                             'sword': {'angle': p['angle'], 'ext': p['ext'], 'glow': g}}))
    return fr


def parry():
    fr = []
    fr.append(draw_hero({'hand_f': (36, 20), 'hand_b': (28, 32),
                         'sword': {'angle': -85, 'ext': 16}}))
    fr.append(draw_hero({'hand_f': (36, 19), 'hand_b': (28, 32),
                         'sword': {'angle': -88, 'ext': 17, 'flash': PARRY_FLASH}}))
    fr.append(draw_hero({'hand_f': (36, 19), 'hand_b': (28, 32),
                         'sword': {'angle': -88, 'ext': 17, 'flash': with_alpha(PARRY_FLASH, 150)}}))
    return fr


def roll():
    fr = []
    for i in range(5):
        fr.append(draw_ball(i * 2 * math.pi / 5))
    return fr


def draw_ball(rot):
    im = new_frame()
    cx, cy, r = 32, 41, 16
    disc(im, cx, cy, r, VEST)
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if d > r - 2 and d <= r:
                P(im, x, y, VEST_DK)
    # tucked limbs crossing the ball (rotating with the roll)
    t = rot + math.pi / 2
    kx1, ky1 = cx + 10 * math.cos(t), cy + 10 * math.sin(t)
    kx2, ky2 = cx - 10 * math.cos(t), cy - 10 * math.sin(t)
    line(im, kx1, ky1, kx2, ky2, SASH, w=4)
    # cap on the rim
    hx = cx + (r - 5) * math.cos(rot)
    hy = cy + (r - 5) * math.sin(rot)
    disc(im, hx, hy, 5, CAP)
    disc(im, hx, hy, 2, lighten(CAP, 1.2))
    # boots on the opposite rim
    fx = cx + (r - 4) * math.cos(rot + math.pi)
    fy = cy + (r - 4) * math.sin(rot + math.pi)
    rect(im, fx - 2, fy - 2, fx + 2, fy + 2, BOOT)
    # face patch
    sx = cx + (r - 6) * math.cos(rot + 2.3)
    sy = cy + (r - 6) * math.sin(rot + 2.3)
    disc(im, sx, sy, 4, SKIN)
    P(im, sx + 1, sy, HAIR)
    # scarf tail streaming behind
    tx = cx + (r + 3) * math.cos(rot + math.pi)
    ty = cy + (r + 3) * math.sin(rot + math.pi)
    line(im, cx + (r - 2) * math.cos(rot + math.pi), cy + (r - 2) * math.sin(rot + math.pi),
         tx, ty, SCARF, w=3)
    return im


def hurt():
    fr = []
    fr.append(draw_hero({'lean': -5, 'dy': 0,
                         'hand_f': (35, 18), 'hand_b': (22, 26),
                         'leg_f': (-4, 0), 'leg_b': (3, 1),
                         'scarf': 1.2,
                         'sword': {'angle': 150, 'ext': 11},
                         'tint': ((210, 60, 60), 90)}))
    fr.append(draw_hero({'lean': -8, 'dy': 3,
                         'hand_f': (30, 16), 'hand_b': (21, 30),
                         'leg_f': (-6, 1), 'leg_b': (4, 0),
                         'scarf': 2.6,
                         'sword': {'angle': 125, 'ext': 10},
                         'tint': ((210, 60, 60), 130)}))
    fr.append(draw_hero({'lean': -2, 'dy': 1,
                         'hand_f': (36, 30), 'hand_b': (26, 34),
                         'leg_f': (2, 0), 'leg_b': (-3, 0),
                         'scarf': 0.6,
                         'sword': {'angle': 85, 'ext': 12},
                         'tint': ((210, 60, 60), 60)}))
    return fr


def death():
    fr = []
    fr.append(draw_hero({'lean': -5, 'dy': 1, 'hand_f': (31, 16), 'hand_b': (23, 20),
                         'leg_f': (-3, 0), 'leg_b': (2, 0),
                         'scarf': 1.0, 'sword': {'angle': 120, 'ext': 12},
                         'tint': ((210, 60, 60), 50)}))
    fr.append(draw_hero({'lean': -8, 'dy': 5, 'hand_f': (30, 18), 'hand_b': (24, 24),
                         'leg_f': (-5, 2), 'leg_b': (3, 0),
                         'scarf': 1.8, 'sword': {'angle': 125, 'ext': 12},
                         'tint': ((210, 60, 60), 70)}))
    fr.append(draw_hero({'lean': -6, 'dy': 15, 'leg_f': (-7, 0), 'leg_b': (-3, 0),
                         'hand_f': (32, 30), 'hand_b': (25, 32),
                         'scarf': 2.2, 'sword': {'angle': 140, 'ext': 10},
                         'tint': ((210, 60, 60), 80)}))
    fr.append(draw_hero({'custom': 'flat', 'tint': ((210, 60, 60), 80)}))
    fr.append(draw_hero({'custom': 'flat', 'tint': ((210, 60, 60), 90)}))
    return fr


def stealth():
    fr = []
    legs = (((5, 0), (-5, 0)), ((7, 0), (-6, 1)), ((5, 0), (-5, 0)))
    for i, (lf, lb) in enumerate(legs):
        fr.append(draw_hero({'dy': 12, 'lean': 4,
                             'leg_f': lf, 'leg_b': lb,
                             'hand_f': (37, 40), 'hand_b': (26, 42),
                             'scarf': 0.6 * i,
                             'sword': {'angle': 25, 'ext': 8},
                             'alpha': 128}))
    return fr


ALL = {
    'hero_idle_sheet': idle,
    'hero_run_sheet': run,
    'hero_jump_sheet': jump,
    'hero_fall_sheet': fall,
    'hero_land_sheet': land,
    'hero_attack1_sheet': attack1,
    'hero_attack2_sheet': attack2,
    'hero_attack3_sheet': attack3,
    'hero_charge_sheet': charge,
    'hero_parry_sheet': parry,
    'hero_roll_sheet': roll,
    'hero_hurt_sheet': hurt,
    'hero_death_sheet': death,
    'hero_stealth_sheet': stealth,
}
