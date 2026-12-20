#!/usr/bin/env python3
"""Draws Lumen's K-pop / neon Seoul backgrounds (original art, 1280x720) into res/drawable-nodpi.

Usage: python3 tools/make-neon-backgrounds.py [output_dir]
Needs Pillow and a Korean font (Noto Sans CJK, Bold .ttc, KR face).
Everything is drawn here: no photo, no logo, no real artist.
"""
import math
import pathlib
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'res' / 'drawable-nodpi'
FONT_FILE = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
KR = 1  # face index of "Noto Sans CJK KR" in the .ttc

PINK, HOT, VIOLET, CYAN, GOLD = (255, 79, 163), (255, 46, 136), (178, 102, 255), (80, 220, 255), (255, 210, 120)


def font(size):
    return ImageFont.truetype(FONT_FILE, size, index=KR)


def gradient(top, bottom, h=H):
    im = Image.new('RGB', (W, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    return im


def glow(base, draw_fn, radius=14, strength=2):
    """Draws a shape twice: blurred (the glow), then sharp on top."""
    layer = Image.new('RGBA', base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    halo = layer.filter(ImageFilter.GaussianBlur(radius))
    for _ in range(strength):
        base.alpha_composite(halo)
    base.alpha_composite(layer)


def stars(im, rnd, n=140, top=0.45):
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rnd.randrange(W), int(rnd.random() ** 1.6 * H * top)
        a = rnd.randrange(90, 230)
        r = rnd.choice([0, 0, 1])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 255, a))


def skyline(im, rnd, base_y, hmin, hmax, color, window_cols, lit=0.35, wmin=40, wmax=110):
    d = ImageDraw.Draw(im)
    x = -20
    while x < W:
        bw = rnd.randrange(wmin, wmax)
        bh = rnd.randrange(hmin, hmax)
        top = base_y - bh
        d.rectangle([x, top, x + bw, base_y], fill=color)
        if rnd.random() < 0.25:  # antenna
            d.line([(x + bw // 2, top), (x + bw // 2, top - rnd.randrange(10, 30))], fill=color, width=2)
        for wy in range(top + 8, base_y - 6, 12):
            for wx in range(x + 6, x + bw - 6, 10):
                if rnd.random() < lit:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=rnd.choice(window_cols))
        x += bw + rnd.randrange(0, 8)


def tower(im, cx, base_y):
    """A slender broadcast tower on a hill, lit pink at the top (no real landmark's exact shape)."""
    d = ImageDraw.Draw(im)
    d.ellipse([cx - 260, base_y - 70, cx + 260, base_y + 120], fill=(24, 10, 40, 255))
    d.polygon([(cx - 9, base_y - 30), (cx + 9, base_y - 30), (cx + 4, base_y - 230), (cx - 4, base_y - 230)],
              fill=(30, 14, 50, 255))
    glow(im, lambda g: (g.rounded_rectangle([cx - 26, base_y - 262, cx + 26, base_y - 232], 8, fill=PINK + (255,)),
                        g.line([(cx, base_y - 262), (cx, base_y - 330)], fill=PINK + (255,), width=4)), 18)


def sign(im, text, xy, size, color, vertical=False, box=True):
    f = font(size)

    def draw(g):
        x, y = xy
        if vertical:
            for ch in text:
                g.text((x, y), ch, font=f, fill=color + (255,))
                y += int(size * 1.1)
        else:
            g.text((x, y), text, font=f, fill=color + (255,))
        if box:
            if vertical:
                g.rounded_rectangle([x - 10, xy[1] - 10, x + size + 10, y + 4], 10, outline=color + (255,), width=3)
            else:
                l, t, r, b = g.textbbox(xy, text, font=f)
                g.rounded_rectangle([l - 14, t - 12, r + 14, b + 12], 12, outline=color + (255,), width=3)
    glow(im, draw, 12, 2)


def reflect(im, y0):
    """Mirror everything above y0 into water below it, darkened and rippled."""
    top = im.crop((0, y0 - (H - y0), W, y0)).transpose(Image.FLIP_TOP_BOTTOM)
    ripple = Image.new('RGBA', top.size)
    for y in range(top.height):
        shift = int(math.sin(y * 0.45) * 4)
        ripple.paste(top.crop((0, y, W, y + 1)), (shift, y))
    ripple = ripple.filter(ImageFilter.GaussianBlur(2))
    dark = Image.new('RGBA', top.size, (10, 4, 24, 150))
    ripple.alpha_composite(dark)
    im.paste(ripple, (0, y0))


def save(im, name):
    OUT.mkdir(parents=True, exist_ok=True)
    im.convert('RGB').save(OUT / name, 'JPEG', quality=86, optimize=True)
    print('wrote', OUT / name)


def seoul_night():
    rnd = random.Random(1)
    im = gradient((26, 6, 54), (122, 28, 110)).convert('RGBA')
    stars(im, rnd)
    tower(im, 930, 470)
    skyline(im, rnd, 540, 80, 230, (40, 16, 70, 255), [PINK + (255,), VIOLET + (255,), GOLD + (220,)], 0.3)
    skyline(im, rnd, 560, 40, 150, (20, 8, 38, 255), [CYAN + (255,), PINK + (255,), GOLD + (255,)], 0.4)
    sign(im, '서울', (650, 340), 54, PINK)
    sign(im, '별빛', (380, 400), 34, CYAN)
    reflect(im, 560)
    save(im, 'bg_seoul_night.jpg')
    return im


def han_bridge():
    rnd = random.Random(2)
    im = gradient((14, 8, 46), (70, 20, 96)).convert('RGBA')
    stars(im, rnd, 100)
    skyline(im, rnd, 430, 60, 200, (34, 16, 62, 255), [VIOLET + (255,), GOLD + (230,), PINK + (255,)], 0.35)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 430, W, 470], fill=(18, 8, 34, 255))           # bridge deck
    for px in range(60, W, 160):
        d.rectangle([px, 470, px + 22, 520], fill=(18, 8, 34, 255))  # piers
    rainbow = [(255, 80, 120), (255, 160, 80), (255, 230, 110), (110, 230, 160), (90, 190, 255), (180, 110, 255), PINK]

    def fountain(g):
        for i, px in enumerate(range(20, W, 46)):
            c = rainbow[i % len(rainbow)]
            for k in range(7):
                x0 = px + k * 3
                g.arc([x0 - 30, 470, x0 + 34, 610], 200, 340, fill=c + (200,), width=2)
        g.line([(0, 452), (W, 452)], fill=PINK + (255,), width=3)
    glow(im, fountain, 10, 2)
    sign(im, '한강', (1060, 250), 46, CYAN)
    reflect(im, 520)
    save(im, 'bg_han_bridge.jpg')


def neon_alley():
    rnd = random.Random(3)
    im = gradient((18, 6, 36), (52, 12, 60)).convert('RGBA')
    d = ImageDraw.Draw(im)
    # walls converging to a vanishing point
    vx, vy = 640, 360
    d.polygon([(0, 0), (vx - 120, vy - 140), (vx - 120, vy + 120), (0, H)], fill=(30, 10, 46, 255))
    d.polygon([(W, 0), (vx + 120, vy - 140), (vx + 120, vy + 120), (W, H)], fill=(30, 10, 46, 255))
    d.polygon([(0, H), (vx - 120, vy + 120), (vx + 120, vy + 120), (W, H)], fill=(22, 8, 34, 255))
    d.rectangle([vx - 120, vy - 140, vx + 120, vy + 120], fill=(70, 30, 110, 255))
    sign(im, '카페', (70, 300), 40, PINK, vertical=True)
    sign(im, '치킨', (210, 340), 34, GOLD, vertical=True)
    sign(im, '노래방', (1150, 60), 40, CYAN, vertical=True)
    sign(im, '떡볶이', (1010, 170), 32, VIOLET, vertical=True)
    sign(im, '분식', (vx - 60, vy - 110), 36, HOT)
    # wet ground: soft coloured streaks
    streaks = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(streaks)
    for x, c in ((110, PINK), (240, GOLD), (1180, CYAN), (1040, VIOLET), (640, HOT)):
        sd.rectangle([x - 18, 560, x + 18, H], fill=c + (70,))
    im.alpha_composite(streaks.filter(ImageFilter.GaussianBlur(16)))
    for _ in range(40):  # string lights
        x = rnd.randrange(260, 1020)
        y = int(40 + abs(x - 640) * 0.12) + rnd.randrange(-4, 4)
        glow(im, lambda g, x=x, y=y: g.ellipse([x - 3, y - 3, x + 3, y + 3], fill=GOLD + (255,)), 5, 1)
    save(im, 'bg_neon_alley.jpg')


def lightsticks():
    rnd = random.Random(4)
    im = gradient((10, 4, 30), (60, 10, 80)).convert('RGBA')
    beams = Image.new('RGBA', im.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(beams)
    for sx, c in ((240, PINK), (520, VIOLET), (760, CYAN), (1040, HOT)):
        bd.polygon([(sx, 0), (sx - 160, 520), (sx + 160, 520)], fill=c + (55,))
    im.alpha_composite(beams.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(im)
    d.rectangle([180, 360, 1100, 420], fill=(40, 14, 66, 255))  # stage
    glow(im, lambda g: g.line([(180, 360), (1100, 360)], fill=PINK + (255,), width=4), 12, 2)
    sign(im, '화이팅!', (470, 170), 72, PINK, box=False)
    # crowd: rows of heads with a raised glowing stick each
    for row, (y, size, n) in enumerate(((560, 22, 30), (620, 28, 24), (690, 36, 18))):
        for i in range(n):
            x = int((i + rnd.random() * 0.6) * W / n)
            c = rnd.choice([PINK, VIOLET, CYAN, HOT])
            sx, sy = x + rnd.randrange(-6, 6), y - size * 2 - rnd.randrange(0, 20)
            glow(im, lambda g, sx=sx, sy=sy, c=c: g.ellipse([sx - size // 4, sy - size // 4, sx + size // 4, sy + size // 4],
                                                           fill=c + (255,)), 8, 1)
            d = ImageDraw.Draw(im)
            d.line([(sx, sy + size // 4), (x, y - size // 2)], fill=(20, 8, 30, 255), width=3)
            d.ellipse([x - size // 2, y - size // 2, x + size // 2, y + size // 2], fill=(12, 4, 22, 255))
            d.rectangle([x - size // 2 - 4, y, x + size // 2 + 4, H], fill=(12, 4, 22, 255))
    save(im, 'bg_lightsticks.jpg')


def blossom_night():
    rnd = random.Random(5)
    im = gradient((20, 8, 48), (90, 30, 100)).convert('RGBA')
    stars(im, rnd, 120)
    glow(im, lambda g: g.ellipse([980, 70, 1080, 170], fill=(255, 236, 250, 255)), 30, 2)  # moon
    skyline(im, rnd, 560, 30, 120, (36, 14, 60, 255), [PINK + (255,), GOLD + (230,)], 0.3)
    blossoms = Image.new('RGBA', im.size, (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(blossoms)
    d = ImageDraw.Draw(im)
    for cx, cy, span in ((150, 380, 200), (1120, 300, 230), (680, 150, 200)):
        d.line([(cx, H), (cx + 10, cy + 60)], fill=(30, 10, 30, 255), width=16)
        for _ in range(420):
            a = rnd.random() * math.tau
            r = span * math.sqrt(rnd.random())
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.6
            s = rnd.randrange(3, 8)
            col = rnd.choice([(255, 182, 213), (255, 150, 200), (255, 214, 232), PINK])
            bdraw.ellipse([x - s, y - s, x + s, y + s], fill=col + (rnd.randrange(150, 255),))
    halo = blossoms.filter(ImageFilter.GaussianBlur(10))
    im.alpha_composite(halo)
    im.alpha_composite(blossoms)
    for x in range(120, W, 150):  # lantern string
        y = 420 + int(math.sin(x / 130) * 16)
        glow(im, lambda g, x=x, y=y: g.rounded_rectangle([x - 12, y - 16, x + 12, y + 16], 8, fill=(255, 90, 140, 255)), 10, 2)
    sign(im, '벚꽃', (90, 470), 40, PINK)
    save(im, 'bg_blossom_night.jpg')


def saranghae():
    rnd = random.Random(6)
    im = gradient((24, 6, 50), (100, 20, 90)).convert('RGBA')
    stars(im, rnd, 160, 0.8)
    # perspective grid floor
    floor = Image.new('RGBA', im.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(floor)
    hz = 470
    for i in range(-20, 21):
        fd.line([(640 + i * 40, hz), (640 + i * 260, H)], fill=VIOLET + (160,), width=2)
    y, step = hz, 8
    while y < H:
        fd.line([(0, y), (W, y)], fill=VIOLET + (160,), width=2)
        y += step
        step = int(step * 1.35) + 1
    im.alpha_composite(floor)
    glow(im, lambda g: g.line([(0, hz), (W, hz)], fill=PINK + (255,), width=3), 14, 2)

    def heart(g):
        pts = []
        for k in range(200):
            t = k / 200 * math.tau
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((640 + x * 9, 250 - y * 9))
        g.line(pts + [pts[0]], fill=HOT + (255,), width=6)
    glow(im, heart, 16, 2)
    sign(im, '사랑해', (530, 380), 58, CYAN, box=False)
    save(im, 'bg_saranghae.jpg')


if __name__ == '__main__':
    first = seoul_night()
    # The default background (shown before any choice) is the same Seoul night.
    first.convert('RGB').save(OUT / 'forest.jpg', 'JPEG', quality=86, optimize=True)
    han_bridge()
    neon_alley()
    lightsticks()
    blossom_night()
    saranghae()
