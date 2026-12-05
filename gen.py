"""Generate all sprite sheets into assets/sprites/ and validate."""
import os
from PIL import Image
import pixelib
import hero
import enemies
import boss_pickups_title as bpt

OUT = os.path.join(os.path.dirname(__file__), 'assets', 'sprites')
os.makedirs(OUT, exist_ok=True)

# name -> (frames_expected, feet_row_expected or None, width_note)
SPEC = {
    'hero_idle_sheet': (4, 60), 'hero_run_sheet': (6, 60),
    'hero_jump_sheet': (2, None), 'hero_fall_sheet': (2, None),
    'hero_land_sheet': (2, 60), 'hero_attack1_sheet': (5, 60),
    'hero_attack2_sheet': (5, 60), 'hero_attack3_sheet': (6, 60),
    'hero_charge_sheet': (6, 60), 'hero_parry_sheet': (3, 60),
    'hero_roll_sheet': (5, None), 'hero_hurt_sheet': (3, 60),
    'hero_death_sheet': (5, None), 'hero_stealth_sheet': (3, 60),
    'guard_walk_sheet': (4, 56), 'guard_telegraph_sheet': (2, 56),
    'guard_attack_sheet': (3, 56),
    'bat_hover_sheet': (4, None), 'bat_dive_sheet': (2, None),
    'mage_walk_sheet': (4, 56), 'mage_charge_sheet': (4, 56),
    'mage_fire_sheet': (2, 56),
    'archer_walk_sheet': (4, 56), 'archer_charge_sheet': (4, 56),
    'archer_fire_sheet': (2, 56),
    'brute_walk_sheet': (4, 54), 'brute_telegraph_sheet': (2, 54),
    'brute_attack_sheet': (3, 54), 'brute_stagger_sheet': (2, 54),
    'boss_idle_sheet': (4, 63), 'boss_charge_sheet': (4, 63),
    'boss_fire_sheet': (2, 63), 'boss_teleport_sheet': (3, 63),
    'boss_telegraph_sheet': (2, 63), 'boss_attack_sheet': (3, 63),
    'boss_stagger_sheet': (2, 63),
    'gem_sheet': (8, None), 'apple_sheet': (1, None),
    'heart_sheet': (1, None), 'ember_sheet': (1, None),
}

fails = []
pk_names = set(bpt.pickup_frames().keys())
for name, (nframes, feet) in SPEC.items():
    if name in pk_names:
        continue
    if name in hero.ALL:
        frames = hero.ALL[name]()
    elif name in enemies.ALL:
        frames = enemies.ALL[name]()
    else:
        frames = bpt.ALL[name]()
    if len(frames) != nframes:
        fails.append(f'{name}: {len(frames)} frames, expected {nframes}')
        continue
    path = os.path.join(OUT, name + '.png')
    sheet = pixelib.save_sheet(frames, path)
    w, h = sheet.size
    if h != 64 or w != 64 * nframes:
        fails.append(f'{name}: size {w}x{h}')
    # feet baseline check: lowest opaque row of first frame
    if feet is not None:
        px = frames[0].load()
        lowest = max((y for y in range(64) for x in range(64) if px[x, y][3] > 40), default=-1)
        if abs(lowest - feet) > 1:
            fails.append(f'{name}: feet row {lowest}, expected ~{feet}')
    # transparency check
    px = sheet.load()
    if all(px[x, y][3] == 0 for y in range(0, 64, 7) for x in range(0, sheet.width, 13)):
        fails.append(f'{name}: sheet may be empty')
    # frame-edge clipping check (boss may touch bottom row 63 = its baseline)
    for i, f in enumerate(frames):
        px = f.load()
        clipped = False
        for y in range(64):
            for x in range(64):
                if px[x, y][3] > 40 and (y == 0 or x == 0 or x == 63 or (y == 63 and feet != 63)):
                    fails.append(f'{name} frame {i}: art clipped at frame edge ({x},{y})')
                    clipped = True
                    break
            if clipped:
                break

pk = bpt.pickup_frames()
for name, frames in pk.items():
    path = os.path.join(OUT, name + '.png')
    pixelib.save_sheet(frames, path)

bpt.title_art(os.path.join(os.path.dirname(__file__), 'assets', 'title_art.png'))

files = sorted(os.listdir(OUT))
print(f'{len(files)} files written to assets/sprites/')
if fails:
    print('FAILURES:')
    for f in fails:
        print(' -', f)
else:
    print('All frame counts, sheet widths, and feet baselines OK.')
