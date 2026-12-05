"""Boss, pickup, and title-art sheets."""
import math, random
from pixelib import *

ROBE = (86, 22, 128, 255)
ROBE_DK = (66, 16, 100, 255)
ROBE_HI = (116, 44, 160, 255)
TRIM = (220, 175, 65, 255)
HAT = (154, 68, 214, 255)
HAT_DK = (122, 52, 172, 255)
ORB = (255, 205, 65, 255)
BSKIN = (226, 176, 126, 255)
FLAME = (255, 130, 35, 255)
FLAME_CORE = (255, 235, 130, 255)


def boss_base(o):
    im = new_frame()
    dy = o.get('dy', 0)
    lean = o.get('lean', 0)
    sway = o.get('sway', 0)
    hat_tilt = o.get('hat_tilt', 0)

    bottom = 63
    shoulder_y = bottom - 40 + dy
    # robe: broad trapezoid
    for y in range(shoulder_y, bottom + 1):
        t = (y - shoulder_y) / (bottom - shoulder_y)
        w = int(8 + 10 * t) + (sway if y > bottom - 8 else 0)
        c = ROBE
        if y < shoulder_y + 3:
            c = ROBE_HI
        elif (y - shoulder_y) % 11 == 10:
            c = ROBE_DK
        rect(im, 32 - w + lean, y, 32 + w + lean, y, c)
    # gold trim: collar + hem
    rect(im, 24 + lean, shoulder_y + 3, 40 + lean, shoulder_y + 4, TRIM)
    rect(im, 32 - 18 + sway + lean, bottom - 2, 32 + 18 - sway + lean, bottom, TRIM)
    rect(im, 32 - 18 + sway + lean, bottom + 0, 32 + 18 - sway + lean, bottom, ROBE_DK)
    # head
    rect(im, 27 + lean, shoulder_y - 10, 37 + lean, shoulder_y - 1, BSKIN)
    P(im, 34 + lean, shoulder_y - 6, (30, 26, 24, 255))
    P(im, 30 + lean, shoulder_y - 6, (30, 26, 24, 255))
    rect(im, 31 + lean, shoulder_y - 2, 34 + lean, shoulder_y - 1, darken(BSKIN, 0.85))
    # tall hat
    ht = max(2, shoulder_y - 22)
    for i, y in enumerate(range(ht, shoulder_y - 8)):
        w = 2 + int((y - ht) * 0.55)
        c = HAT if (y - ht) % 6 else HAT_DK
        rect(im, 32 - w + lean + hat_tilt, y, 32 + w + lean + hat_tilt, y, c)
    rect(im, 25 + lean + hat_tilt, shoulder_y - 9, 39 + lean + hat_tilt, shoulder_y - 8, HAT)
    rect(im, 25 + lean + hat_tilt, shoulder_y - 8, 39 + lean + hat_tilt, shoulder_y - 8, HAT_DK)
    # staff with gold orb
    sx = 44 + lean
    staff_top = shoulder_y - 12
    if o.get('staff_raised'):
        staff_top = shoulder_y - 14
        sx = 40 + lean
    if o.get('slam', 0):
        line(im, 40 + lean, shoulder_y - 4, 52 + lean, bottom - 2, (158, 106, 52, 255), w=3)
        disc(im, 40 + lean, shoulder_y - 6, 4, ORB)
    else:
        vline(im, sx, staff_top, bottom - 4, (158, 106, 52, 255))
        vline(im, sx + 1, staff_top, bottom - 4, (126, 84, 42, 255))
        disc(im, sx, staff_top - 4, 4, ORB)
        disc(im, sx - 1, staff_top - 5, 2, lighten(ORB, 1.25))
    # arms
    hand_y = shoulder_y + 2 + o.get('hand_dy', 0)
    line(im, 40 + lean, shoulder_y + 5, 43 + lean, hand_y, ROBE_DK, w=4)
    rect(im, 42 + lean, hand_y - 1, 45 + lean, hand_y + 2, BSKIN)
    line(im, 25 + lean, shoulder_y + 5, 23 + lean, hand_y + 3, ROBE_DK, w=4)
    # flame in hand (charge)
    flame = o.get('flame', 0)
    if flame > 0:
        r = 2 + int(flame * 6)
        disc(im, 44 + lean, hand_y - r, r, FLAME)
        disc(im, 44 + lean, hand_y - r, max(1, r - 3), FLAME_CORE)
    # fireball leaving hand
    fb = o.get('fireball', None)
    if fb is not None:
        disc(im, fb, hand_y - 2, 5, FLAME)
        disc(im, fb, hand_y - 2, 3, FLAME_CORE)
    # smoke (teleport)
    smoke = o.get('smoke', 0)
    if smoke > 0:
        rng = random.Random(7)
        body_box = (14, shoulder_y - 4, 50, bottom)
        px = im.load()
        thresh = 0.35 + 0.6 * smoke
        for y in range(body_box[1], body_box[3] + 1):
            for x in range(body_box[0], body_box[2] + 1):
                r, g, b, a = px[x, y]
                if a and rng.random() < thresh:
                    px[x, y] = with_alpha(ROBE_HI, max(40, int(a * (1 - smoke * 0.55))))
    return im


def boss_idle():
    return [boss_base({'sway': s, 'dy': d}) for s, d in ((0, 0), (1, -1), (0, 0), (-1, -1))]


def boss_charge():
    return [boss_base({'flame': f, 'hand_dy': -2 - int(2 * f / 3)}) for f in (0.15, 0.45, 0.75, 1.0)]


def boss_fire():
    return [boss_base({'flame': 1.0, 'fireball': 46, 'hand_dy': -4}),
            boss_base({'fireball': 57, 'hand_dy': -4})]


def boss_teleport():
    return [boss_base({}),
            boss_base({'smoke': 0.5, 'dy': 1}),
            boss_base({'smoke': 1.0, 'dy': 2})]


def boss_telegraph():
    return [boss_base({'staff_raised': True}),
            boss_base({'staff_raised': True, 'dy': 1, 'lean': -2})]


def boss_attack():
    return [boss_base({'staff_raised': True}),
            boss_base({'staff_raised': True, 'lean': 2, 'dy': 1}),
            boss_base({'slam': 1, 'lean': 3, 'dy': 2})]


def boss_stagger():
    return [boss_base({'lean': -4, 'hat_tilt': -2, 'dy': 1}),
            boss_base({'lean': -6, 'hat_tilt': -3, 'dy': 2})]


# ------------------------------------------------------------------ pickups
def gem_frames():
    fr = []
    for i in range(8):
        im = new_frame()
        pulse = (0, 1, 2, 1, 0, 1, 2, 1)[i]
        s = 12 + pulse
        cy, cx = 32, 32
        GEM = (110, 238, 255, 255)
        FACET = (225, 252, 255, 255)
        EDGE = (60, 170, 200, 255)
        for y in range(-s, s + 1):
            w = int((s - abs(y)) * 0.85)
            rect(im, cx - w, cy + y, cx + w, cy + y, GEM)
        rect(im, cx - int(s * 0.5), cy - int(s * 0.35), cx + int(s * 0.5), cy + int(s * 0.35), FACET)
        for y in (-s, s):
            w = int((s - abs(y)) * 0.85)
            rect(im, cx - w, cy + y, cx + w, cy + y, EDGE)
        P(im, cx - w, cy + s, EDGE)
        # moving white glint
        gt = i / 8.0
        gx = int(cx - s + 2 * s * gt)
        gy = int(cy - s * 0.4 + (0.8 * s) * abs(gt - 0.5) * 2 * 0.5)
        rect(im, gx - 1, gy - 2, gx + 1, gy, (255, 255, 255, 235))
        fr.append(im)
    return fr


def apple_frame():
    im = new_frame()
    disc(im, 32, 35, 12, (210, 38, 42, 255))
    disc(im, 28, 31, 4, (255, 110, 105, 255))
    rect(im, 31, 21, 33, 25, (110, 70, 40, 255))
    ellipse(im, 37, 22, 5, 2, (68, 152, 44, 255))
    return im


def heart_frame():
    im = new_frame()
    H = (228, 42, 64, 255)
    HL = (255, 140, 150, 255)
    disc(im, 26, 29, 8, H)
    disc(im, 38, 29, 8, H)
    for y in range(29, 48):
        w = max(0, int(15 - (y - 29) * 0.85))
        rect(im, 32 - w, y, 32 + w, y, H)
    rect(im, 32 - 15, 29, 32 + 15, 33, H)
    disc(im, 25, 27, 3, HL)
    return im


def ember_frame():
    im = new_frame()
    disc(im, 32, 32, 4, (255, 130, 35, 255))
    disc(im, 32, 32, 2, (255, 235, 130, 255))
    return im


ALL = {
    'boss_idle_sheet': boss_idle,
    'boss_charge_sheet': boss_charge,
    'boss_fire_sheet': boss_fire,
    'boss_teleport_sheet': boss_teleport,
    'boss_telegraph_sheet': boss_telegraph,
    'boss_attack_sheet': boss_attack,
    'boss_stagger_sheet': boss_stagger,
}


def pickup_frames():
    return {
        'gem_sheet': gem_frames(),
        'apple_sheet': [apple_frame()],
        'heart_sheet': [heart_frame()],
        'ember_sheet': [ember_frame()],
    }


def title_art(path):
    random.seed(11)
    W, H = 960, 540
    im = Image.new('RGBA', (W, H))
    px = im.load()
    # dusk sky: orange horizon -> purple top
    top = (74, 32, 110)
    mid = (168, 74, 110)
    hor = (244, 150, 66)
    for y in range(H):
        t = y / H
        if t < 0.55:
            u = t / 0.55
            c = tuple(int(top[k] + (mid[k] - top[k]) * u) for k in range(3))
        else:
            u = (t - 0.55) / 0.45
            c = tuple(int(mid[k] + (hor[k] - mid[k]) * u) for k in range(3))
        for x in range(W):
            px[x, y] = c + (255,)
    # stars
    for _ in range(90):
        x, y = random.randint(0, W - 1), random.randint(0, 200)
        px[x, y] = (255, 240, 210, 255)
    # sun low
    disc(im, 760, 430, 46, (255, 210, 120, 255))
    disc(im, 760, 430, 36, (255, 235, 170, 255))
    # far dunes
    for y in range(440, H):
        t = (y - 440) / (H - 440)
        c = tuple(int(hor[k] * (1 - t) + (120, 60, 80)[k] * t) for k in range(3))
        for x in range(W):
            px[x, y] = c + (255,)
    # palace skyline silhouette
    SIL = (52, 26, 70, 255)
    SIL2 = (38, 18, 54, 255)

    def dome(cx, cy, r, base_y, c):
        disc(im, cx, cy, r, c)
        rect(im, cx - r, cy, cx + r, base_y, c)
        P(im, cx, cy - r - 4, c)
        rect(im, cx - 1, cy - r - 4, cx + 1, cy - r, c)

    def tower(cx, w, top, base_y, c):
        rect(im, cx - w // 2, top, cx + w // 2, base_y, c)
        dome(cx, top - 4, w // 2 + 2, top, c)

    base = 470
    dome(480, 350, 60, base, SIL)
    dome(390, 400, 30, base, SIL)
    dome(575, 405, 26, base, SIL)
    tower(300, 26, 330, base, SIL)
    tower(660, 26, 340, base, SIL)
    tower(430, 16, 380, base, SIL)
    tower(540, 16, 385, base, SIL)
    rect(im, 260, 440, 700, base, SIL)
    # walls
    rect(im, 180, 452, 800, base, SIL2)
    for x in range(180, 800, 40):
        rect(im, x, 442, x + 18, 452, SIL2)
    # sand ground
    GND = (196, 120, 82, 255)
    GND2 = (170, 100, 70, 255)
    rect(im, 0, base, W - 1, H - 1, GND)
    for _ in range(400):
        x, y = random.randint(0, W - 1), random.randint(base, H - 1)
        px[x, y] = GND2
    # rooftop in foreground-left with Aladdin silhouette
    ROOF = (30, 16, 40, 255)
    rect(im, 0, 470, 300, 486, ROOF)
    rect(im, 0, 486, 300, H, (22, 12, 30, 255))
    for x in range(0, 300, 34):
        rect(im, x, 458, x + 20, 470, ROOF)
    AL = (24, 13, 34, 255)
    RIM = (122, 58, 96, 255)
    # large standing figure, silhouette (simplified Aladdin: cap + sash)
    parts = [
        (138, 344, 174, 356),                    # cap
        (142, 354, 170, 380),                    # head
        (144, 380, 170, 424),                    # torso
        (142, 412, 172, 422),                    # sash
        (148, 424, 160, 470),                    # back leg
        (160, 424, 172, 470),                    # front leg
        (134, 388, 146, 432),                    # back arm
        (168, 384, 182, 402),                    # sword arm raised
    ]
    for x0, y0, x1, y1 in parts:
        rect(im, x0 + 3, y0, x1 + 3, y1, RIM)
    for x0, y0, x1, y1 in parts:
        rect(im, x0, y0, x1, y1, AL)
    # scarf blowing right
    line(im, 150, 368, 200, 352, AL, w=5)
    line(im, 200, 352, 240, 358, AL, w=3)
    # scimitar silhouette
    line(im, 180, 400, 216, 374, (226, 226, 238, 255), w=4)
    im.convert('RGB').save(path)
    return im
