"""Tiny pixel-art library for 64x64 sprite sheet generation."""
import math
from PIL import Image, ImageDraw

FRAME = 64


def new_frame():
    return Image.new('RGBA', (FRAME, FRAME), (0, 0, 0, 0))


def darken(c, f=0.65):
    return (max(0, int(c[0] * f)), max(0, int(c[1] * f)), max(0, int(c[2] * f)), c[3] if len(c) > 3 else 255)


def lighten(c, f=1.3):
    return (min(255, int(c[0] * f)), min(255, int(c[1] * f)), min(255, int(c[2] * f)), c[3] if len(c) > 3 else 255)


def with_alpha(c, a):
    return (c[0], c[1], c[2], a)


def tint_px(im, color, alpha):
    """Blend whole image toward color by alpha (0-255), preserving transparency."""
    px = im.load()
    a = alpha / 255.0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            if al == 0:
                continue
            px[x, y] = (int(r + (color[0] - r) * a),
                        int(g + (color[1] - g) * a),
                        int(b + (color[2] - b) * a), al)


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
    """Inclusive-corner rectangle."""
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            P(im, x, y, c)


def hline(im, x0, x1, y, c):
    rect(im, x0, y, x1, y, c)


def vline(im, x, y0, y1, c):
    rect(im, x, y0, x, y1, c)


def line(im, x0, y0, x1, y1, c, w=1):
    """Bresenham line with optional thickness (thickness perpendicular-ish by square stamp)."""
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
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
            v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if v <= 1.02:
                P(im, x, y, c)


def ring_arc(im, cx, cy, r, a0, a1, c, w=1):
    """Arc from angle a0 to a1 degrees (0 = +x/forward, CCW positive in math coords,
    but y grows downward so positive angles sweep downward on screen)."""
    steps = max(8, int(abs(a1 - a0) * r / 3))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        x = cx + r * math.cos(a)
        y = cy + r * math.sin(a)
        if w <= 1:
            P(im, x, y, c)
        else:
            rect(im, int(x) - w // 2, int(y) - w // 2, int(x) - w // 2 + w - 1, int(y) - w // 2 + w - 1, c)


def blob(im, cx, cy, rx, ry, c):
    ellipse(im, cx, cy, rx, ry, c)


def shift(im, dx, dy):
    out = new_frame()
    px, po = im.load(), out.load()
    for y in range(im.height):
        for x in range(im.width):
            nx, ny = x + dx, y + dy
            if 0 <= nx < im.width and 0 <= ny < im.height:
                po[nx, ny] = px[x, y]
    return out


def save_sheet(frames, path):
    n = len(frames)
    sheet = Image.new('RGBA', (FRAME * n, FRAME), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * FRAME, 0))
    sheet.save(path)
    return sheet
