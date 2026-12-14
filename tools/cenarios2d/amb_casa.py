"""CASA (mundo 1024x448): covil/santuario amplo com cristais ciano, tesouros, almofadas e braseiro."""
from __future__ import annotations

import numpy as np

import pix
from pix import hx, rect, rrect, ell, poly, line, noise
from props import stone_wall, crystal, crystal_cluster, coins_pile, rock, candle
from mundo import YH, floor_tiles, vgrad


def _cave_wall(L, y1, seed, base="#16303a", top="#0a1218"):
    m = np.zeros((pix.H, pix.W), bool); m[:y1] = True
    vgrad(L, m, [(0, top), (120, "#10222c"), (300, base), (448, base)])
    stone_wall(L, 0, y1, base=base, course=17, seed=seed)
    L.rgb[:y1] *= 0.8
    nz = noise(seed, 12, 3)
    for i, c in enumerate(("#0c1a22", "#1c3c46", "#254a54")):
        k = (nz > 0.5 + 0.08 * (i - 1)) & m & ((pix.BAYER > 0.5) | (i == 0))
        L.rgb[k] = L.rgb[k] * 0.75 + np.array(hx(c), np.float32) * 0.25


def longe():
    rng = np.random.default_rng(31)
    L = pix.Layer(opaque=True)
    vgrad(L, np.ones((pix.H, pix.W), bool), [(0, "#03060c"), (160, "#07141e"), (300, "#0f3238"), (448, "#08201f")])
    for _ in range(60):
        sx = int(rng.integers(0, pix.W)); sy = int(rng.integers(0, 260))
        L.fill(rect(sx, sy, sx, sy), hx("#7ff0e0"))
    # cavernas distantes: cristais gigantes em silhueta + brilho
    for x in range(10, 512, 52):
        h = int(rng.integers(60, 190)); w = int(rng.integers(14, 30))
        crystal(L, x + int(rng.integers(-8, 8)), 360, h, "#48f0e0", w=w, glow=0.8, tilt=rng.uniform(-0.2, 0.2), facets=False)
    L.glow(256, 330, 260, hx("#28d8c8"), 0.14, ry=100)
    return L


def fundo():
    rng = np.random.default_rng(32)
    L = pix.Layer()
    _cave_wall(L, 350, 3)
    # aberturas para a caverna distante (janelas de rocha)
    for (cx, cy, rx, ry) in ((120, 130, 70, 90), (400, 90, 60, 70), (660, 140, 76, 100)):
        hole = ell(cx, cy, rx, ry) | rect(cx - rx, cy, cx + rx, cy + ry - 10)
        ring = ell(cx, cy, rx + 10, ry + 10) | rect(cx - rx - 10, cy, cx + rx + 10, cy + ry + 6)
        L.paint(ring, hx("#254a54"), ld=(-0.4, -0.9), tones=4, grain=0.5, seed=cx)
        L.cut(hole)
    # estalactites no teto
    for x in range(0, pix.W, 38):
        h = int(rng.integers(20, 90)); w = int(rng.integers(10, 22))
        L.paint(poly([(x - w, 0), (x + w, 0), (x + rng.uniform(-4, 4), h)]), hx("#1c3c46"), ld=(-0.6, -0.5), tones=4, grain=0.4, seed=x)
    # cristais grandes embutidos na parede
    for (cx, cy, s) in ((60, 318, 2.8), (250, 322, 2.2), (540, 316, 3.0), (735, 322, 2.5)):
        crystal_cluster(L, cx, cy, scale=s, col="#3ce0d0", glow=0.9, seed=cx)
    # estandartes em ganchos
    for bx in (210, 470):
        L.fill(rect(bx - 2, 30, bx + 22, 34), hx("#7a5a2a"))
        L.paint(poly([(bx, 34), (bx + 20, 34), (bx + 20, 110), (bx + 10, 98), (bx, 110)]), hx("#6a1a34"), ld=(-0.9, -0.2), tones=4)
        L.fill(ell(bx + 10, 62, 5, 7), hx("#e0b050"))
    # abertura de luar (teto)
    L.paint(rect(0, 322, pix.W, 350), hx("#1c3c46"), ld=(0, -1), tones=3)
    return L


def chao():
    rng = np.random.default_rng(33)
    L = pix.Layer()
    floor_tiles(L, YH, "#38565a", nrows=9, tile=100, seed=9, haze=("#14323a", 0.55, 60))
    # tapete persa grande: vinho com bordado
    y0, y1 = 336, 436
    for (x0, x1) in ((40, 360), (400, 640), (700, 984)):
        L.paint(rect(x0, y0, x1, y1), hx("#6a1a34"), ld=(0, -1), tones=3, grain=0.3, seed=x0)
        L.fill(rect(x0, y0, x1, y0 + 2), hx("#e0b050")); L.fill(rect(x0, y1 - 2, x1, y1), hx("#e0b050"))
        L.fill(rect(x0 + 8, y0 + 8, x1 - 8, y0 + 8), hx("#c8863a")); L.fill(rect(x0 + 8, y1 - 9, x1 - 8, y1 - 9), hx("#c8863a"))
        for x in range(x0 + 24, x1 - 12, 36):
            cy = (y0 + y1) // 2
            L.fill(poly([(x, cy - 12), (x + 12, cy), (x, cy + 12), (x - 12, cy)]), hx("#e0b050"))
            L.fill(poly([(x, cy - 6), (x + 6, cy), (x, cy + 6), (x - 6, cy)]), hx("#3a0e22"))
        for x in range(x0, x1, 4):
            L.fill(rect(x, y0 - 3, x, y0 - 1), hx("#d8c28a")); L.fill(rect(x, y1 + 1, x, y1 + 3), hx("#d8c28a"))
    # poças de brilho ciano
    for cx in (200, 520, 840):
        L.glow(cx, 392, 90, hx("#28d8c8"), 0.10, ry=18)
    return L


def meio():
    rng = np.random.default_rng(34)
    L = pix.Layer()
    # pilhas de tesouro (varias)
    coins_pile(L, 90, 366, 70, 34, seed=1)
    coins_pile(L, 300, 372, 40, 18, seed=2)
    coins_pile(L, 820, 366, 56, 26, seed=3)
    # baus abertos
    for (bx, by, s) in ((190, 372, 1.0), (910, 372, 1.0)):
        L.paint(rrect(bx - 26, by - 26, bx + 26, by, 3), hx("#6a4428"), ld=(-0.3, -1), tones=4)
        L.paint(rrect(bx - 26, by - 44, bx + 26, by - 28, 6), hx("#7a5232"), ld=(-0.3, -1), tones=4)
        L.fill(rect(bx - 26, by - 18, bx + 26, by - 16), hx("#c89a3a")); L.fill(rect(bx - 3, by - 24, bx + 3, by - 12), hx("#e0b050"))
        L.fill(ell(bx, by - 28, 22, 5), hx("#f4cf58")); L.glow(bx, by - 30, 40, hx("#ffd878"), 0.5)
    # cristais grandes
    crystal_cluster(L, 400, 372, scale=2.0, col="#3ce0d0", glow=1.0, seed=7)
    crystal_cluster(L, 975, 372, scale=2.4, col="#3ce0d0", glow=1.0, seed=8)
    crystal_cluster(L, 30, 372, scale=2.2, col="#3ce0d0", glow=1.0, seed=9)
    # braseiro de ferro (direita-centro)
    bx = 700
    L.paint(poly([(bx - 22, 340), (bx + 22, 340), (bx + 14, 360), (bx - 14, 360)]), hx("#3a3340"), ld=(-0.5, -1), tones=4)
    for lx in (bx - 16, bx + 12):
        L.paint(poly([(lx, 360), (lx + 5, 360), (lx + 2, 374)]), hx("#2a2430"), ld=(-1, 0), tones=3)
    L.fill(ell(bx, 340, 22, 5), hx("#ff7a30")); L.fill(ell(bx, 339, 15, 3), hx("#ffc050"))
    L.glow(bx, 332, 70, hx("#ff8a30"), 0.6)
    # almofadas
    for (cx, cy, c) in ((250, 380, "#8a2a4a"), (275, 384, "#2a6a8a"), (560, 382, "#c8863a"), (586, 386, "#6a2f6a")):
        L.paint(rrect(cx - 24, cy - 12, cx + 24, cy + 6, 8), hx(c), ld=(-0.4, -1), tones=4, grain=0.2, seed=cx)
        L.fill(rect(cx - 20, cy - 3, cx + 20, cy - 3), hx("#e0b050"))
        L.fill(ell(cx - 24, cy - 3, 3, 3), hx("#e0b050")); L.fill(ell(cx + 24, cy - 3, 3, 3), hx("#e0b050"))
    # tripe com vela + livros
    L.paint(rect(468, 340, 470, 372), hx("#6a4428"), ld=(-1, 0), tones=3)
    L.paint(ell(469, 340, 12, 3), hx("#c89a3a"), ld=(0, -1), tones=3)
    candle(L, 469, 340, h=8, w=4, r=36, k=0.5)
    # poção/frascos numa prateleira de pedra
    L.paint(rect(600, 322, 680, 330), hx("#4a6a6a"), ld=(0, -1), tones=3)
    for i, c in enumerate(("#e03a5a", "#3ad0e0", "#7a5af0", "#4ae08a", "#e0b050")):
        L.paint(rrect(606 + i * 14, 306, 614 + i * 14, 322, 3), hx(c), ld=(-0.5, -0.8), tones=3)
        L.glow(610 + i * 14, 314, 10, hx(c), 0.3)
    rock(L, 150, 380, 22, 10, "#3a5a60", 3); rock(L, 640, 382, 26, 11, "#3a5a60", 4); rock(L, 880, 380, 18, 8, "#3a5a60", 5)
    pix.outline(L, 0.3)
    return L


def frente():
    rng = np.random.default_rng(35)
    L = pix.Layer()
    # estalagmites e rochas desfocadas nos cantos + cristais
    L.paint(poly([(-10, 330), (50, 322), (96, 350), (120, 400), (130, 448), (-10, 448)]), hx("#10242c"), ld=(0.7, -0.7), tones=4, grain=0.4, seed=7)
    L.paint(poly([(1290, 340), (1230, 330), (1190, 356), (1170, 400), (1166, 448), (1290, 448)]), hx("#10242c"), ld=(-0.7, -0.7), tones=4, grain=0.4, seed=8)
    crystal(L, 1218, 448, 120, "#3ce0d0", glow=1.0, tilt=-0.1); crystal(L, 1250, 448, 80, "#3ce0d0", glow=0.8, tilt=0.1)
    crystal(L, 50, 448, 100, "#3ce0d0", glow=0.9, tilt=0.12)
    for x in (130, 560, 940):
        h = int(rng.integers(40, 80)); w = int(rng.integers(10, 18))
        L.paint(poly([(x - w, 0), (x + w, 0), (x, h)]), hx("#10242c"), ld=(-0.6, -0.5), tones=4)
    for _ in range(32):
        x = rng.uniform(0, 1280); y = rng.uniform(40, 440)
        L.glow(x, y, rng.uniform(3, 8), hx("#7ff8e0"), rng.uniform(0.1, 0.26))
    return L


def post():
    return {
        "longe": dict(blur=lambda y: 1.8, bloom=1.0, vignette=0.15),
        "fundo": dict(blur=lambda y: 0.6, bloom=1.0),
        "chao": dict(blur=lambda y: 1.0 * max(0, 1 - (y - YH) / 40), bloom=0.9),
        "meio": dict(blur=lambda y: 0.0, bloom=0.9),
        "frente": dict(blur=lambda y: 3.4, bloom=0.8),
    }
