# Aladdin: Tactics of the Desert — Sprites

Generated pixel-art sprite sheets for the pygame game, per the sprite guide spec.

## Game assets

- `assets/sprites/*.png` — 40 single-row horizontal strips, 64×64 per frame,
  transparent background, all art facing RIGHT. Sheet width is exactly `64 × frames`,
  so the game can slice frames with `width // frames`.
- `assets/title_art.png` — 960×540 title screen art.

Feet baselines (lowest opaque row): hero 60, guard/mage/archer 56, brute ~54, boss 63.

Sheet families: hero (14), enemies — guard/archer/mage/brute/bat (15), boss (7),
pickups — gem/apple/heart/ember (4).

## Regenerating

```bash
python3 gen.py
```

Validates frame counts, sheet widths, feet baselines and transparency, then rewrites
everything under `assets/`. Edit `hero.py`, `enemies.py` or `boss_pickups_title.py`
to tweak poses/colors, and `dump.py <sheet> <frame>` to debug a frame as ASCII.
