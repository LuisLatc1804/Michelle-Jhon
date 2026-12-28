#!/usr/bin/env python3
"""Genera 6 ilustraciones cálidas de ejemplo en assets/fotos/ (800x1000).
Son marcadores de posición: reemplázalas por tus fotos reales con los mismos nombres.
Uso: python3 tools/make_fotos.py
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'fotos')
W, H = 800, 1000
S = 2  # supersampling

CREMA = (244, 231, 214)
PAPEL = (251, 245, 236)
TERRA = (194, 96, 63)
TERRA_OSC = (169, 75, 46)
ARCILA = (219, 144, 104)
ARENA = (231, 205, 176)
CACAO = (74, 46, 34)
OLIVO = (140, 138, 95)
ROSA = (217, 167, 154)

SERIF = '/usr/share/fonts/liberation-serif-fonts/LiberationSerif-Italic.ttf'
SANS = '/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf'


def canvas(color):
    return Image.new('RGB', (W * S, H * S), color)


def hexa(c, a=255):
    return (c[0], c[1], c[2], a)


def overlay(base, layer):
    return Image.alpha_composite(base.convert('RGBA'), layer.convert('RGBA'))


def grain(img, amount=9, seed=1):
    rng = np.random.default_rng(seed)
    arr = np.asarray(img).astype(np.int16)
    noise = rng.normal(0, amount, arr.shape[:2])[..., None]
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def soft_vignette(img, color=(90, 50, 30), strength=40):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w * 0.72)) ** 2 + ((yy - h / 2) / (h * 0.72)) ** 2)
    a = np.clip((d - 0.55) / 0.7, 0, 1) ** 1.6 * strength
    arr = np.asarray(img).astype(np.float32)
    if arr.shape[2] == 4:
        img = img.convert('RGB')
        arr = np.asarray(img).astype(np.float32)
    tint = np.array(color, dtype=np.float32)
    arr = arr * (1 - a[..., None] / 255) + tint * (a[..., None] / 255)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def label(img, num, color=CACAO):
    """Pequeño número de serie en la esquina, como una lámina impresa."""
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype(SERIF, 26 * S)
    except OSError:
        f = ImageFont.load_default()
    txt = f'{num:02d}'
    w = d.textlength(txt, font=f)
    d.text((W * S - 42 * S - w, H * S - 52 * S), txt, font=f, fill=hexa(color, 170))
    # linea fina
    d.line([(W * S - 96 * S, H * S - 56 * S), (W * S - 70 * S, H * S - 56 * S)],
           fill=hexa(color, 110), width=S)
    return img


def star(d, cx, cy, r, color, alpha=255, rot=0):
    pts = []
    for i in range(8):
        ang = rot + i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    d.polygon(pts, fill=hexa(color, alpha))


def circle(d, cx, cy, r, color, alpha=255):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hexa(color, alpha))


def hill(d, base_y, amp, freq, phase, color, alpha=255, bottom=None):
    bottom = bottom or H * S
    pts = [(0, bottom)]
    for x in range(0, W * S + 20, 20):
        y = base_y + math.sin(x / (W * S) * math.pi * freq + phase) * amp \
            + math.sin(x / (W * S) * math.pi * freq * 2.3 + phase * 1.7) * amp * 0.28
        pts.append((x, y))
    pts.append((W * S, bottom))
    d.polygon(pts, fill=hexa(color, alpha))


# ---------------------------------------------------------------- 01 Amanecer
def foto_01():
    img = canvas(PAPEL)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # sol grande
    cx, cy, r = W * S * 0.5, H * S * 0.40, 150 * S
    circle(d, cx, cy, r + 26 * S, ARENA, 120)
    circle(d, cx, cy, r, TERRA)
    # halo
    for i in range(16):
        ang = i * math.pi / 8
        x1, y1 = cx + math.cos(ang) * (r + 34 * S), cy + math.sin(ang) * (r + 34 * S)
        x2, y2 = cx + math.cos(ang) * (r + 52 * S), cy + math.sin(ang) * (r + 52 * S)
        d.line([(x1, y1), (x2, y2)], fill=hexa(TERRA, 130), width=4 * S)
    # colinas
    hill(d, H * S * 0.66, 46 * S, 1.6, 0.4, ARCILA)
    hill(d, H * S * 0.74, 38 * S, 2.1, 2.1, TERRA)
    hill(d, H * S * 0.84, 26 * S, 1.3, 4.0, TERRA_OSC)
    # pajaritos
    for bx, by, bs in [(0.70, 0.24, 15), (0.77, 0.20, 10)]:
        x, y, s = bx * W * S, by * H * S, bs * S
        d.arc([x - s * 2, y - s, x, y + s], 200, 340, fill=hexa(CACAO, 170), width=3 * S)
        d.arc([x, y - s, x + s * 2, y + s], 200, 340, fill=hexa(CACAO, 170), width=3 * S)
    img = overlay(img, layer)
    return label(img, 1)


# ---------------------------------------------------------------- 02 Arco
def foto_02():
    img = canvas(TERRA)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # textura suave
    for i in range(5):
        circle(d, W * S * (0.15 + 0.2 * i), H * S * 0.12, 260 * S, TERRA_OSC, 20)
    # arco ventana
    ax0, ax1 = W * S * 0.20, W * S * 0.80
    top = H * S * 0.16
    bot = H * S * 0.86
    r = (ax1 - ax0) / 2
    d.rectangle([ax0, top + r, ax1, bot], fill=hexa(PAPEL))
    d.ellipse([ax0, top, ax1, top + 2 * r], fill=hexa(PAPEL))
    # recorte interior: sol y colinas dentro del arco
    inner = Image.new('RGBA', img.size, (0, 0, 0, 0))
    di = ImageDraw.Draw(inner)
    circle(di, W * S * 0.54, H * S * 0.40, 92 * S, ARCILA)
    circle(di, W * S * 0.54, H * S * 0.40, 66 * S, TERRA)
    # colinas dentro del marco
    pts = [(ax0, bot)]
    for x in range(int(ax0), int(ax1) + 10, 10):
        y = H * S * 0.70 + math.sin((x - ax0) / (ax1 - ax0) * math.pi * 1.7 + 0.4) * 34 * S
        pts.append((x, y))
    pts.append((ax1, bot))
    di.polygon(pts, fill=hexa(OLIVO))
    pts2 = [(ax0, bot)]
    for x in range(int(ax0), int(ax1) + 10, 10):
        y = H * S * 0.79 + math.sin((x - ax0) / (ax1 - ax0) * math.pi * 1.3 + 2.2) * 28 * S
        pts2.append((x, y))
    pts2.append((ax1, bot))
    di.polygon(pts2, fill=hexa(TERRA_OSC))
    # máscara del hueco interior del arco (marco de 22 px)
    m = 22 * S
    mask = Image.new('L', img.size, 0)
    dm = ImageDraw.Draw(mask)
    dm.rectangle([ax0 + m, top + r, ax1 - m, bot - m], fill=255)
    dm.ellipse([ax0 + m, top + m, ax1 - m, top + 2 * r - m], fill=255)
    interior = Image.new('RGBA', img.size, (0, 0, 0, 0))
    interior.paste(inner, (0, 0), mask)
    masked = interior
    # ramita fuera del arco
    d.line([(W * S * 0.12, H * S * 0.80), (W * S * 0.17, H * S * 0.60)], fill=hexa(CACAO, 200), width=4 * S)
    for t in (0.25, 0.5, 0.75):
        lx = W * S * (0.12 + 0.05 * t) + (16 if t != 0.5 else -16) * S
        ly = H * S * (0.80 - 0.20 * t)
        d.ellipse([lx - 18 * S, ly - 9 * S, lx + 18 * S, ly + 9 * S], fill=hexa(OLIVO, 230))
    img = overlay(img, layer)
    img = overlay(img, masked)
    # marco fino
    d2 = ImageDraw.Draw(img)
    d2.rectangle([38 * S, 38 * S, W * S - 38 * S, H * S - 38 * S], outline=hexa(PAPEL, 110), width=2 * S)
    return label(img, 2, PAPEL)


# ---------------------------------------------------------------- 03 Ramo
def foto_03():
    img = canvas(CREMA)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # círculo de fondo
    circle(d, W * S * 0.5, H * S * 0.46, 290 * S, ARENA, 160)
    circle(d, W * S * 0.5, H * S * 0.46, 250 * S, PAPEL, 255)
    # tallos
    rng = random.Random(7)
    base_x, base_y = W * S * 0.5, H * S * 0.88
    for ang_deg, length, curve in [(-24, 0.62, 0.10), (-10, 0.72, 0.04), (4, 0.78, -0.02),
                                   (16, 0.68, -0.09), (27, 0.56, -0.14)]:
        ang = math.radians(ang_deg - 90)
        ex = base_x + math.cos(ang) * H * S * length
        ey = base_y + math.sin(ang) * H * S * length
        mx = (base_x + ex) / 2 + curve * W * S
        my = (base_y + ey) / 2
        pts = []
        for t in np.linspace(0, 1, 40):
            x = (1 - t) ** 2 * base_x + 2 * (1 - t) * t * mx + t ** 2 * ex
            y = (1 - t) ** 2 * base_y + 2 * (1 - t) * t * my + t ** 2 * ey
            pts.append((x, y))
        d.line(pts, fill=hexa(CACAO, 220), width=5 * S, joint='curve')
        # hojas
        for t in (0.3, 0.5, 0.66):
            i = int(t * 39)
            hx, hy = pts[i]
            side = 1 if (i % 2 == 0) else -1
            leaf = Image.new('RGBA', img.size, (0, 0, 0, 0))
            dl = ImageDraw.Draw(leaf)
            dl.ellipse([-38 * S, -14 * S, 38 * S, 14 * S], fill=hexa(OLIVO, 235))
            leaf = leaf.rotate(-ang_deg * 0.6 + side * 38, center=(0, 0), translate=(hx, hy))
            layer = overlay(layer, leaf)
            d = ImageDraw.Draw(layer)
        # flor
        for k in range(7):
            fa = k * 2 * math.pi / 7
            fx, fy = ex + math.cos(fa) * 26 * S, ey + math.sin(fa) * 26 * S
            circle(d, fx, fy, 24 * S, ROSA if ang_deg % 2 else ARCILA, 245)
        circle(d, ex, ey, 22 * S, TERRA)
        circle(d, ex, ey, 9 * S, CACAO, 200)
        d = ImageDraw.Draw(layer)
    img = overlay(img, layer)
    return label(img, 3)


# ---------------------------------------------------------------- 04 Olas
def foto_04():
    img = canvas(ARENA)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # sol
    circle(d, W * S * 0.70, H * S * 0.24, 104 * S, TERRA)
    circle(d, W * S * 0.58, H * S * 0.30, 14 * S, TERRA, 160)
    circle(d, W * S * 0.80, H * S * 0.15, 8 * S, TERRA, 160)
    # olas
    hill(d, H * S * 0.50, 34 * S, 1.2, 1.0, ARCILA)
    hill(d, H * S * 0.60, 40 * S, 1.6, 3.4, TERRA)
    hill(d, H * S * 0.72, 44 * S, 1.1, 0.2, TERRA_OSC)
    hill(d, H * S * 0.82, 30 * S, 1.9, 2.6, CACAO)
    # espuma
    for i, (fx, fy, r) in enumerate([(0.22, 0.565, 5), (0.30, 0.552, 3), (0.62, 0.70, 4), (0.72, 0.708, 3)]):
        circle(d, W * S * fx, H * S * fy, r * S, PAPEL, 190)
    img = overlay(img, layer)
    return label(img, 4)


# ---------------------------------------------------------------- 05 Corazón
def foto_05():
    img = canvas(PAPEL)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    circle(d, W * S * 0.5, H * S * 0.46, 300 * S, ARENA, 170)
    # corazón paramétrico
    cx, cy, scale = W * S * 0.5, H * S * 0.42, 20.5 * S
    pts = []
    for t in np.linspace(0, 2 * math.pi, 240):
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * scale, cy + y * scale))
    # sombra
    sh = [(x + 16 * S, y + 22 * S) for x, y in pts]
    d.polygon(sh, fill=hexa(CACAO, 36))
    d.polygon(pts, fill=hexa(TERRA))
    # estrellitas
    for sx, sy, sr in [(0.22, 0.20, 16), (0.80, 0.26, 12), (0.76, 0.70, 14), (0.20, 0.66, 10)]:
        star(d, W * S * sx, H * S * sy, sr * S, TERRA_OSC, 220, rot=0.3)
    img = overlay(img, layer)
    return label(img, 5)


# ---------------------------------------------------------------- 06 Noche cálida
def foto_06():
    img = canvas(CACAO)
    layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # estrellas
    rng = random.Random(11)
    for _ in range(46):
        sx, sy = rng.random() * W * S, rng.random() * H * S * 0.62
        sr = rng.choice([2, 3, 4, 6]) * S
        circle(d, sx, sy, sr, CREMA, rng.randint(90, 210))
    for sx, sy, sr in [(0.20, 0.16, 14), (0.72, 0.12, 11), (0.85, 0.34, 9), (0.34, 0.34, 8)]:
        star(d, W * S * sx, H * S * sy, sr * S, ARENA, 230, rot=0.2)
    # luna
    moon = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dm = ImageDraw.Draw(moon)
    mx, my, mr = W * S * 0.62, H * S * 0.30, 120 * S
    circle(dm, mx, my, mr, ARENA)
    cut = Image.new('RGBA', img.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(cut)
    circle(dc, mx + 54 * S, my - 30 * S, mr * 0.92, CACAO)
    moon = Image.composite(Image.new('RGBA', img.size, (0, 0, 0, 0)), moon, cut.split()[3])
    # colinas
    hill(d, H * S * 0.70, 42 * S, 1.4, 0.6, TERRA_OSC)
    hill(d, H * S * 0.80, 34 * S, 1.9, 2.6, TERRA)
    hill(d, H * S * 0.90, 22 * S, 1.2, 4.2, ARCILA)
    img = overlay(img, layer)
    img = overlay(img, moon)
    return label(img, 6, CREMA)


FOTOS = [foto_01, foto_02, foto_03, foto_04, foto_05, foto_06]


def main():
    os.makedirs(OUT, exist_ok=True)
    for i, fn in enumerate(FOTOS, 1):
        img = fn()
        img = img.resize((W, H), Image.LANCZOS)
        img = grain(img, amount=5.5, seed=i)
        img = soft_vignette(img, strength=30)
        path = os.path.join(OUT, f'foto{i}.jpg')
        img.save(path, 'JPEG', quality=84, optimize=True, progressive=True)
        print(f'foto{i}.jpg -> {os.path.getsize(path)/1024:.0f} KB')


if __name__ == '__main__':
    main()
