"""Enemy sprite sheets: guard, mage, archer, brute, bat. All face RIGHT."""
import math
from pixelib import *

# Shared palettes
GUARD = dict(armor=(96,108,142,255), armor_dk=(76,86,112,255), legs=(42,48,76,255),
             belt=(215,175,65,255), helm=(138,148,178,255), helm_dk=(110,118,142,255),
             spear=(225,230,245,255), skin=(232,180,128,255))
ARCHER = dict(tunic=(164,118,58,255), tunic_dk=(131,94,46,255), hood=(186,138,62,255),
              hood_dk=(149,110,49,255), legs=(74,52,36,255), bow=(130,78,34,255),
              string=(230,225,210,255), skin=(232,180,128,255))
MAGE = dict(robe=(68,34,104,255), robe_dk=(54,27,83,255), robe_hi=(92,50,136,255),
            hat=(92,46,145,255), hat_dk=(73,36,116,255), staff=(158,106,52,255),
            orb=(140,90,225,255), skin=(232,180,128,255))
BRUTE = dict(armor=(124,46,46,255), armor_dk=(99,36,36,255), belt=(215,175,70,255),
             helm=(88,92,110,255), blade=(150,158,178,255), blade_dk=(120,126,142,255),
             legs=(46,38,44,255), skin=(226,176,126,255))


def limb(im, x0, y0, x1, y1, c, w=3):
    line(im, x0, y0, x1, y1, c, w=w)


def guard_base(o):
    """o: dy, lean, leg_f(dx,lift), leg_b, spear(angle or None), spear_y"""
    im = new_frame()
    dy = o.get('dy', 0)
    lean = o.get('lean', 0)
    lf = o.get('leg_f', (0, 0))
    lb = o.get('leg_b', (0, 0))
    spear = o.get('spear', {'angle': 0})
    glow = o.get('glow', 0)

    foot = 56
    hip_y = foot - 15 + dy

    # back leg
    limb(im, 31 + lean, hip_y, 31 + lb[0], foot - 2 - lb[1], darken(GUARD['legs'], 0.85))
    # torso
    rect(im, 26 + lean, foot - 34 + dy, 38 + lean, foot - 17 + dy, GUARD['armor'])
    rect(im, 26 + lean, foot - 34 + dy, 38 + lean, foot - 32 + dy, lighten(GUARD['armor'], 1.15))
    rect(im, 26 + lean, foot - 20 + dy, 38 + lean, foot - 19 + dy, GUARD['armor_dk'])
    rect(im, 25 + lean, foot - 18 + dy, 39 + lean, foot - 17 + dy, GUARD['belt'])
    # front leg
    limb(im, 34 + lean, hip_y, 34 + lf[0], foot - 2 - lf[1], GUARD['legs'])
    # boots
    for fx, l in ((31 + lb[0], lb[1]), (34 + lf[0], lf[1])):
        rect(im, fx - 2, foot - l - 2, fx + 2, foot - l, darken(GUARD['legs'], 0.8))
    # head + helmet
    rect(im, 29 + lean, foot - 43 + dy, 36 + lean, foot - 35 + dy, GUARD['skin'])
    P(im, 35 + lean, foot - 38 + dy, (30, 26, 24, 255))
    rect(im, 28 + lean, foot - 45 + dy, 37 + lean, foot - 39 + dy, GUARD['helm'])
    rect(im, 28 + lean, foot - 45 + dy, 37 + lean, foot - 44 + dy, lighten(GUARD['helm'], 1.15))
    rect(im, 36 + lean, foot - 41 + dy, 37 + lean, foot - 37 + dy, GUARD['helm'])
    rect(im, 28 + lean, foot - 40 + dy, 28 + lean, foot - 39 + dy, GUARD['helm_dk'])
    # arms
    limb(im, 36 + lean, foot - 32 + dy, 38 + lean, foot - 24 + dy, GUARD['armor_dk'])
    # spear in front hand: upright, raised diagonally, or thrust
    if spear:
        sx = 40 + lean
        if o.get('spear_thrust'):
            tx = o.get('thrust', 0)
            line(im, sx - 8 + tx, foot - 28 + dy, sx + 10 + tx, foot - 28 + dy, GUARD['spear'], w=2)
            disc(im, sx + 13 + tx, foot - 28 + dy, 2, GUARD['spear'])
            P(im, sx + 15 + tx, foot - 28 + dy, (255, 255, 255, 255))
            rect(im, sx + 2 + tx, foot - 30 + dy, sx + 6 + tx, foot - 26 + dy, GUARD['skin'])
        elif o.get('spear_raised'):
            tx, ty = sx + 11, foot - 48 + dy
            line(im, sx - 7, foot - 4 + dy, tx, ty, GUARD['spear'], w=2)
            vline(im, tx + 1, ty - 1, ty + 12, darken(GUARD['spear'], 0.85))
            disc(im, tx + 2, ty - 2, 2, GUARD['spear'])
            P(im, tx + 3, ty - 4, (255, 255, 255, 255))
            rect(im, sx - 2, foot - 30 + dy, sx + 3, foot - 28 + dy, GUARD['skin'])
        else:
            tip_y = foot - 48 + dy
            butt_y = foot - 2 + dy
            vline(im, sx, tip_y, butt_y, GUARD['spear'])
            vline(im, sx + 1, tip_y, butt_y, darken(GUARD['spear'], 0.85))
            disc(im, sx, tip_y - 3, 3, GUARD['spear'])
            P(im, sx, tip_y - 6, (255, 255, 255, 255))
            P(im, sx - 1, tip_y - 5, GUARD['spear'])
            P(im, sx + 1, tip_y - 5, GUARD['spear'])
            rect(im, sx - 2, foot - 28 + dy, sx + 3, foot - 26 + dy, GUARD['skin'])
        if glow:
            g = with_alpha((255, 80, 60), int(30 + 90 * glow))
            if o.get('spear_thrust'):
                disc(im, sx + 13 + o.get('thrust', 0), foot - 28 + dy, 5, g)
            elif o.get('spear_raised'):
                disc(im, sx + 13, foot - 50 + dy, 5, g)
            else:
                disc(im, sx, foot - 51 + dy, 5, g)
    return im


def guard_walk():
    fr = []
    poses = [((3, 0), (-3, 0), 0), ((1, 2), (-1, 0), -1), ((-3, 0), (3, 0), 0), ((-1, 0), (1, 2), -1)]
    for lf, lb, d in poses:
        fr.append(guard_base({'leg_f': lf, 'leg_b': lb, 'dy': d}))
    return fr


def guard_telegraph():
    fr = []
    for i, g in enumerate((0.4, 1.0)):
        fr.append(guard_base({'dy': 1, 'lean': -2, 'spear': True, 'spear_raised': True,
                              'leg_f': (-2, 0), 'leg_b': (2, 0), 'glow': g}))
    return fr


def guard_attack():
    fr = []
    fr.append(guard_base({'spear': True, 'spear_thrust': False, 'dy': 0}))
    fr.append(guard_base({'spear': True, 'spear_thrust': True, 'thrust': 2, 'lean': 2, 'leg_f': (4, 0), 'leg_b': (-4, 0)}))
    fr.append(guard_base({'spear': True, 'spear_thrust': True, 'thrust': 5, 'lean': 2, 'leg_f': (5, 0), 'leg_b': (-5, 0)}))
    return fr


# ------------------------------------------------------------------ archer
def archer_base(o):
    im = new_frame()
    dy = o.get('dy', 0)
    lean = o.get('lean', 0)
    lf = o.get('leg_f', (0, 0))
    lb = o.get('leg_b', (0, 0))
    draw_o = o.get('draw', 0.0)
    release = o.get('release', False)

    foot = 56
    hip_y = foot - 15 + dy
    # back leg
    limb(im, 31 + lean, hip_y, 31 + lb[0], foot - 2 - lb[1], darken(ARCHER['legs'], 0.85))
    # tunic
    rect(im, 27 + lean, foot - 34 + dy, 37 + lean, foot - 16 + dy, ARCHER['tunic'])
    rect(im, 27 + lean, foot - 34 + dy, 37 + lean, foot - 32 + dy, lighten(ARCHER['tunic'], 1.12))
    rect(im, 27 + lean, foot - 20 + dy, 37 + lean, foot - 16 + dy, ARCHER['tunic_dk'])
    # front leg
    limb(im, 34 + lean, hip_y, 34 + lf[0], foot - 2 - lf[1], ARCHER['legs'])
    for fx, l in ((31 + lb[0], lb[1]), (34 + lf[0], lf[1])):
        rect(im, fx - 2, foot - l - 2, fx + 2, foot - l, darken(ARCHER['legs'], 0.8))
    # head + hood (open at the front)
    rect(im, 30 + lean, foot - 42 + dy, 36 + lean, foot - 35 + dy, ARCHER['skin'])
    P(im, 35 + lean, foot - 39 + dy, (30, 26, 24, 255))
    rect(im, 28 + lean, foot - 44 + dy, 37 + lean, foot - 41 + dy, ARCHER['hood'])
    rect(im, 28 + lean, foot - 44 + dy, 37 + lean, foot - 43 + dy, lighten(ARCHER['hood'], 1.12))
    rect(im, 28 + lean, foot - 41 + dy, 31 + lean, foot - 35 + dy, ARCHER['hood'])
    rect(im, 36 + lean, foot - 41 + dy, 37 + lean, foot - 36 + dy, ARCHER['hood_dk'])
    P(im, 37 + lean, foot - 40 + dy, ARCHER['hood'])
    # back arm (holds bow forward)
    bow_x = 41 + lean
    hand_y = foot - 28 + dy
    # bow: vertical arc in front
    ring_arc(im, bow_x + 4, hand_y, 11, -72, 72, ARCHER['bow'], w=2)
    vline(im, bow_x + 4 - int(3 + 8 * draw_o), hand_y - 10, hand_y + 10, ARCHER['string'])
    if release:
        vline(im, bow_x + 4 - 3, hand_y - 10, hand_y + 10, ARCHER['string'])
    rect(im, bow_x + 2, hand_y - 1, bow_x + 5, hand_y + 1, ARCHER['skin'])
    # front arm pulls string
    pull_x = bow_x + 4 - int(3 + 8 * draw_o) - 2
    limb(im, 36 + lean, foot - 32 + dy, pull_x, hand_y, ARCHER['tunic_dk'])
    rect(im, pull_x - 1, hand_y - 1, pull_x + 1, hand_y + 1, ARCHER['skin'])
    if o.get('arrow') and not release:
        hline(im, pull_x, bow_x + 12, hand_y, (200, 180, 140, 255))
        P(im, bow_x + 13, hand_y, (220, 220, 230, 255))
    if release:
        hline(im, bow_x + 8, bow_x + 19, hand_y, (255, 250, 220, 200))
        P(im, bow_x + 20, hand_y, (255, 255, 255, 230))
    return im


def archer_walk():
    fr = []
    poses = [((3, 0), (-3, 0), 0), ((1, 2), (-1, 0), -1), ((-3, 0), (3, 0), 0), ((-1, 0), (1, 2), -1)]
    for lf, lb, d in poses:
        fr.append(archer_base({'leg_f': lf, 'leg_b': lb, 'dy': d}))
    return fr


def archer_charge():
    fr = []
    for i in range(4):
        fr.append(archer_base({'draw': 0.25 + 0.25 * i, 'arrow': True, 'dy': 1, 'lean': -1}))
    return fr


def archer_fire():
    fr = []
    fr.append(archer_base({'draw': 0.0, 'release': True, 'lean': 1}))
    fr.append(archer_base({'draw': 0.0, 'release': True, 'lean': 1, 'leg_f': (2, 0)}))
    return fr


# ------------------------------------------------------------------ mage
def mage_base(o):
    im = new_frame()
    dy = o.get('dy', 0)
    lean = o.get('lean', 0)
    sway = o.get('sway', 0)
    orb = o.get('orb', MAGE['orb'])
    fire = o.get('fire', False)
    arms_up = o.get('arms_up', 0.0)

    foot = 56
    top = foot - 36 + dy
    # robe: trapezoid
    for i, y in enumerate(range(top, foot + 1)):
        w = 5 + int((y - top) * 0.22)
        rect(im, 32 - w + lean + sway * (y - top) // 30, y, 32 + w + lean - sway * (y - top) // 40, y,
             MAGE['robe'] if (y - top) % 9 else MAGE['robe_dk'])
    rect(im, 27 + lean, top, 37 + lean, top + 2, MAGE['robe_hi'])
    # hem shadow
    rect(im, 32 - 13 + sway, foot - 1, 32 + 13 - sway, foot, MAGE['robe_dk'])
    # head
    rect(im, 29 + lean, top - 8, 36 + lean, top - 1, MAGE['skin'])
    P(im, 35 + lean, top - 5, (30, 26, 24, 255))
    # hat: tall cone
    hat_top = top - 17
    for i, y in enumerate(range(hat_top, top - 6)):
        w = 1 + int((y - hat_top) * 0.45)
        rect(im, 32 - w + lean, y, 32 + w + lean, y, MAGE['hat'] if (y - hat_top) % 5 else MAGE['hat_dk'])
    rect(im, 27 + lean, top - 7, 38 + lean, top - 6, MAGE['hat'])
    rect(im, 27 + lean, top - 6, 38 + lean, top - 6, MAGE['hat_dk'])
    # staff in front hand
    sx = 40 + lean
    if not fire:
        vline(im, sx, top - 12, foot, MAGE['staff'])
        vline(im, sx + 1, top - 12, foot, darken(MAGE['staff'], 0.8))
        disc(im, sx, top - 15, 3, orb)
        disc(im, sx - 1, top - 16, 1, lighten(orb, 1.3))
    else:
        tx = o.get('thrust', 0)
        line(im, sx - 4 + tx, top - 6, sx + 11 + tx, top - 10, MAGE['staff'], w=2)
        disc(im, sx + 13 + tx, top - 10, 3, orb)
        disc(im, sx + 12 + tx, top - 11, 1, (255, 255, 230, 255))
    # arms
    if arms_up:
        limb(im, 36 + lean, top + 4, sx - 2, top - 8 - int(4 * arms_up), MAGE['robe_dk'])
        limb(im, 28 + lean, top + 4, 26 + lean, top - 6 - int(6 * arms_up), MAGE['robe_dk'])
    else:
        limb(im, 36 + lean, top + 4, sx - 2, top - 1, MAGE['robe_dk'])
        rect(im, sx - 3, top - 2, sx - 1, top, MAGE['skin'])
        limb(im, 28 + lean, top + 4, 26 + lean, top + 12, MAGE['robe_dk'])
    return im


def mage_walk():
    fr = []
    for i, d in enumerate((0, -1, 0, -1)):
        fr.append(mage_base({'dy': d, 'sway': (1 if i in (0, 3) else -1)}))
    return fr


def mage_charge():
    fr = []
    for i in range(4):
        t = i / 3.0
        orb = tuple(int(MAGE['orb'][k] + ((255, 210, 75)[k] - MAGE['orb'][k]) * t) for k in range(3)) + (255,)
        fr.append(mage_base({'arms_up': 0.5 + 0.5 * t, 'orb': orb, 'dy': 1}))
    return fr


def mage_fire():
    fr = []
    fr.append(mage_base({'fire': True, 'thrust': 1, 'orb': (255, 210, 75, 255)}))
    fr.append(mage_base({'fire': True, 'thrust': 5, 'orb': (255, 210, 75, 255)}))
    return fr


# ------------------------------------------------------------------ brute
def brute_base(o):
    im = new_frame()
    dy = o.get('dy', 0)
    lean = o.get('lean', 0)
    lf = o.get('leg_f', (0, 0))
    lb = o.get('leg_b', (0, 0))
    raise_w = o.get('raise', 0.0)   # 0 = carried low, 1 = overhead
    smash = o.get('smash', 0.0)     # 0..1 downward swing
    stagger = o.get('stagger', False)

    foot = 54
    hip_y = foot - 16 + dy
    # legs (thick)
    limb(im, 29 + lean, hip_y, 28 + lb[0], foot - 2 - lb[1], BRUTE['legs'], w=5)
    limb(im, 36 + lean, hip_y, 36 + lf[0], foot - 2 - lf[1], darken(BRUTE['legs'], 0.85), w=5)
    for fx, l in ((28 + lb[0], lb[1]), (36 + lf[0], lf[1])):
        rect(im, fx - 3, foot - l - 2, fx + 3, foot - l, (30, 25, 28, 255))
    # torso: wide
    rect(im, 22 + lean, foot - 38 + dy, 42 + lean, foot - 18 + dy, BRUTE['armor'])
    rect(im, 22 + lean, foot - 38 + dy, 42 + lean, foot - 35 + dy, lighten(BRUTE['armor'], 1.12))
    rect(im, 22 + lean, foot - 21 + dy, 42 + lean, foot - 19 + dy, BRUTE['armor_dk'])
    rect(im, 21 + lean, foot - 19 + dy, 43 + lean, foot - 17 + dy, BRUTE['belt'])
    # head + helmet
    rect(im, 28 + lean, foot - 46 + dy, 37 + lean, foot - 39 + dy, BRUTE['skin'])
    P(im, 35 + lean, foot - 41 + dy, (30, 26, 24, 255))
    rect(im, 27 + lean, foot - 48 + dy, 38 + lean, foot - 42 + dy, BRUTE['helm'])
    rect(im, 27 + lean, foot - 48 + dy, 38 + lean, foot - 47 + dy, lighten(BRUTE['helm'], 1.15))
    rect(im, 37 + lean, foot - 44 + dy, 38 + lean, foot - 40 + dy, BRUTE['helm'])
    # arms + big blade
    hy = foot - 26 + dy
    hx = 44 + lean
    if raise_w > 0:
        hx = 40 + lean
        hy = foot - 34 + dy + int((1 - raise_w) * 6)
    if stagger:
        hx = 42 + lean
        hy = foot - 12 + dy
    if smash > 0:
        hx = 42 + lean
        hy = foot - 50 + dy + int(smash * 34)
    limb(im, 40 + lean, foot - 36 + dy, hx, hy, BRUTE['armor_dk'], w=4)
    rect(im, hx - 2, hy - 2, hx + 2, hy + 2, BRUTE['skin'])
    # blade carried low / raised / smashing
    bx = hx + 4
    if raise_w > 0 and smash == 0:
        line(im, hx, hy, hx + 2, hy - 12, BRUTE['blade'], w=2)
        rect(im, hx - 1, hy - 2, hx + 5, hy, BRUTE['blade_dk'])
        rect(im, hx, hy - 20, hx + 4, hy - 12, BRUTE['blade'])
        rect(im, hx + 4, hy - 20, hx + 4, hy - 12, BRUTE['blade_dk'])
    elif smash > 0:
        line(im, hx, hy, hx + 10, hy + 6, BRUTE['blade'], w=2)
        rect(im, hx + 10, hy + 4, hx + 14, hy + 16, BRUTE['blade'])
        rect(im, hx + 14, hy + 4, hx + 15, hy + 16, BRUTE['blade_dk'])
    elif stagger:
        line(im, hx, hy, hx + 12, hy + 2, BRUTE['blade'], w=2)
        rect(im, hx + 12, hy, hx + 17, hy + 6, BRUTE['blade_dk'])
    else:
        line(im, hx, hy, hx + 8, hy + 5, BRUTE['blade'], w=2)
        rect(im, hx + 8, hy + 3, hx + 17, hy + 7, BRUTE['blade'])
        rect(im, hx + 8, hy + 7, hx + 17, hy + 8, BRUTE['blade_dk'])
    if o.get('glow', 0):
        g = with_alpha((255, 70, 50), int(40 + 80 * o['glow']))
        if raise_w > 0:
            disc(im, hx + 2, hy - 14, 4, g)
        else:
            disc(im, hx + 13, hy + 5, 5, g)
    return im


def brute_walk():
    fr = []
    poses = [((3, 0), (-3, 0), 0), ((1, 2), (-1, 0), -1), ((-3, 0), (3, 0), 0), ((-1, 0), (1, 2), -1)]
    for lf, lb, d in poses:
        fr.append(brute_base({'leg_f': lf, 'leg_b': lb, 'dy': d}))
    return fr


def brute_telegraph():
    return [brute_base({'raise': 1.0, 'glow': 0.3, 'dy': 1}),
            brute_base({'raise': 1.0, 'glow': 1.0, 'dy': 1})]


def brute_attack():
    return [brute_base({'raise': 1.0, 'smash': 0, 'dy': 1}),
            brute_base({'smash': 0.45, 'lean': 3}),
            brute_base({'smash': 1.0, 'lean': 4, 'leg_f': (4, 0), 'leg_b': (-4, 0)})]


def brute_stagger():
    return [brute_base({'stagger': True, 'lean': 2, 'dy': 2}),
            brute_base({'stagger': True, 'lean': 3, 'dy': 3})]


# ------------------------------------------------------------------ bat
def bat_base(o):
    im = new_frame()
    wing = o.get('wing', 0.0)      # -1 up .. +1 down
    dive = o.get('dive', False)
    cx, cy = 31, 21
    body = (68, 34, 92, 255)
    wingc = (116, 68, 150, 255)
    wingc_dk = (92, 52, 122, 255)

    if dive:
        # wings swept back, body angled down
        ellipse(im, cx, cy, 7, 6, body)
        line(im, cx - 4, cy - 4, cx - 20, cy - 14, wingc, w=3)
        line(im, cx - 4, cy - 2, cx - 18, cy - 8, wingc_dk, w=2)
        line(im, cx + 4, cy + 4, cx + 14, cy + 14, wingc, w=3)
        P(im, cx + 3, cy - 1, (255, 75, 75, 255))
        P(im, cx + 5, cy + 1, (255, 75, 75, 255))
        return im

    dyw = int(wing * 5)
    # wings: membranes from body out to tips
    for sgn in (-1, 1):
        tipx = cx + sgn * 25
        tipy = cy - 2 + dyw
        line(im, cx + sgn * 4, cy - 2, tipx, tipy, wingc, w=3)
        line(im, cx + sgn * 4, cy + 2, cx + sgn * 18, cy + 3 + dyw // 2, wingc_dk, w=2)
        for i in range(1, 22):
            t = i / 22.0
            mx = cx + sgn * (4 + i)
            ytop = (cy - 2) + dyw * t
            ybot = (cy + 3 + dyw // 2) + (2 - 4 * t) + 3 * (1 - t)
            vline(im, mx, ytop, ybot, wingc)
    ellipse(im, cx, cy, 7, 6, body)
    ellipse(im, cx - 1, cy - 2, 5, 3, lighten(body, 1.2))
    P(im, cx + 4, cy - 1, (255, 75, 75, 255))
    P(im, cx + 6, cy - 1, (255, 75, 75, 255))
    # ears
    P(im, cx - 3, cy - 7, body)
    P(im, cx + 1, cy - 7, body)
    return im


def bat_hover():
    return [bat_base({'wing': w}) for w in (-1.0, -0.3, 1.0, -0.3)]


def bat_dive():
    return [bat_base({'dive': True}), bat_base({'dive': True})]


ALL = {
    'guard_walk_sheet': guard_walk,
    'guard_telegraph_sheet': guard_telegraph,
    'guard_attack_sheet': guard_attack,
    'archer_walk_sheet': archer_walk,
    'archer_charge_sheet': archer_charge,
    'archer_fire_sheet': archer_fire,
    'mage_walk_sheet': mage_walk,
    'mage_charge_sheet': mage_charge,
    'mage_fire_sheet': mage_fire,
    'brute_walk_sheet': brute_walk,
    'brute_telegraph_sheet': brute_telegraph,
    'brute_attack_sheet': brute_attack,
    'brute_stagger_sheet': brute_stagger,
    'bat_hover_sheet': bat_hover,
    'bat_dive_sheet': bat_dive,
}
