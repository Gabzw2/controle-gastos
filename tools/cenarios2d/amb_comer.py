"""COMER (mundo 1024x448): salao de banquete amplo, mesa longa, lareira, caldeirao e tochas."""
from __future__ import annotations

import numpy as np

import pix
from pix import hx, rect, rrect, ell, poly, line, noise, arc_band
from props import stone_wall, candle
from mundo import YH, floor_tiles, vgrad

LAREIRA_X = 380   # centro da lareira no layer fundo


def longe():
    rng = np.random.default_rng(41)
    L = pix.Layer(opaque=True)
    vgrad(L, np.ones((pix.H, pix.W), bool), [(0, "#0a0610"), (200, "#1c0e14"), (340, "#3a1a14"), (448, "#2a1410")])
    # vigas do teto e nevoa quente ao fundo; luzes distantes
    for x in range(0, 512, 64):
        L.paint(rect(x, 0, x + 14, 448), hx("#26120e"), ld=(-1, 0), tones=3)
    for _ in range(40):
        L.glow(rng.uniform(0, 512), rng.uniform(200, 380), rng.uniform(10, 26), hx("#ff9a40"), rng.uniform(0.15, 0.4))
    L.glow(256, 330, 240, hx("#ff6a20"), 0.3, ry=100)
    return L


def fundo():
    rng = np.random.default_rng(42)
    L = pix.Layer()
    stone_wall(L, 0, 345, base="#4a2e24", course=15, seed=5)
    top = np.clip(1 - pix.YY / 80.0, 0, 1) ** 1.4
    L.rgb *= (1 - 0.55 * top)[..., None]
    # arcos para o fundo (aberturas)
    for cx in (120, 640):
        hole = rect(cx - 56, 120, cx + 56, 300) | ell(cx, 120, 56, 50)
        L.paint(rect(cx - 66, 110, cx + 66, 300) | ell(cx, 110, 66, 60), hx("#6a4a38"), ld=(-0.4, -0.9), tones=4, grain=0.3, seed=cx)
        L.cut(hole)
    # lareira gigante central
    fx = LAREIRA_X
    L.paint(rect(fx - 110, 90, fx + 110, 300), hx("#5a3a2c"), ld=(0, -1), tones=4, grain=0.3, seed=3)
    L.paint(rect(fx - 124, 78, fx + 124, 96), hx("#7a5240"), ld=(0, -1), tones=3)
    L.paint(rect(fx - 90, 150, fx + 90, 300), hx("#1a0c08"), ld=(0, -1), tones=3)       # boca
    L.paint(ell(fx, 150, 90, 40) & (pix.YY < 160), hx("#1a0c08"), ld=(0, -1), tones=3)
    L.paint(arc_band(fx, 150, 100, 90, 180, 360, 0.45), hx("#8a6a50"), ld=(0, -1), tones=3)
    for k in range(5):
        L.fill(rect(fx - 70 + k * 30, 268, fx - 50 + k * 30, 296), hx("#3a2418"))   # lenha
    L.glow(fx, 230, 150, hx("#ff6a18"), 0.7, ry=90)
    # estandartes e tapecarias
    for bx, c in ((60, "#8a1e2e"), (230, "#c89a3a"), (540, "#8a1e2e"), (720, "#c89a3a")):
        L.fill(rect(bx - 2, 40, bx + 26, 44), hx("#7a5a2a"))
        L.paint(poly([(bx, 44), (bx + 24, 44), (bx + 24, 140), (bx + 12, 124), (bx, 140)]), hx(c), ld=(-0.9, -0.2), tones=4)
        L.fill(ell(bx + 12, 80, 6, 9), hx("#e0b050" if c == "#8a1e2e" else "#8a1e2e"))
    # tochas na parede
    for tx in (30, 200, 560, 740):
        L.paint(rect(tx - 2, 190, tx + 2, 222), hx("#4a3220"), ld=(-1, 0), tones=3)
        L.paint(rect(tx - 7, 184, tx + 7, 192), hx("#c89a3a"), ld=(0, -1), tones=3)
        L.fill(poly([(tx, 160), (tx + 5, 176), (tx, 184), (tx - 5, 176)]), hx("#ffd070"))
        L.glow(tx, 176, 50, hx("#ff9c40"), 0.6)
    # prateleiras com canecas e barris
    for sx in (260,):
        L.paint(rect(sx, 190, sx + 110, 198), hx("#6a4a32"), ld=(0, -1), tones=3)
        for i in range(7):
            L.paint(rrect(sx + 6 + i * 15, 172, sx + 16 + i * 15, 190, 2), hx("#b08a50" if i % 2 else "#8a6a3a"), ld=(-0.6, -0.5), tones=3)
    # vigas do teto + lustres de roda
    for x in range(0, pix.W, 128):
        L.paint(rect(x, 0, x + 14, 24), hx("#2a1c1a"), ld=(-1, 0), tones=3)
    L.paint(rect(0, 0, pix.W, 8), hx("#1a0e0a"), ld=(0, -1), tones=3)
    for lx in (150, 520):
        L.fill(rect(lx, 8, lx, 36), hx("#1a1010"))
        L.paint(ell(lx, 38, 26, 5), hx("#4a3220"), ld=(0, -1), tones=3)
        for k in (-18, -9, 0, 9, 18):
            candle(L, lx + k, 38, h=5, w=2, r=20, k=0.16)
    L.paint(rect(0, 322, pix.W, 345), hx("#5a3a2c"), ld=(0, -1), tones=3)
    return L


def chao():
    L = pix.Layer()
    # piso de tabuas largas horizontais em perspectiva
    floor_tiles(L, YH, "#7a4c2a", nrows=10, tile=150, seed=12, haze=("#2a1208", 0.5, 60))
    # tapete vermelho comprido
    y0, y1 = 340, 440
    L.paint(rect(24, y0, pix.W - 24, y1), hx("#8a1e2a"), ld=(0, -1), tones=3, grain=0.25, seed=3)
    L.fill(rect(24, y0, pix.W - 24, y0 + 2), hx("#e0b050")); L.fill(rect(24, y1 - 2, pix.W - 24, y1), hx("#e0b050"))
    for x in range(48, pix.W - 30, 48):
        cy = (y0 + y1) // 2
        L.fill(poly([(x, cy - 10), (x + 12, cy), (x, cy + 10), (x - 12, cy)]), hx("#e0b050"))
        L.fill(poly([(x, cy - 5), (x + 6, cy), (x, cy + 5), (x - 6, cy)]), hx("#5a0e18"))
    L.glow(LAREIRA_X, 380, 200, hx("#ff7a30"), 0.12, ry=30)
    return L


def meio():
    rng = np.random.default_rng(43)
    L = pix.Layer()
    # mesa longa de banquete (atras do dragao, base ~370), com toalha, pratos, velas, jarras
    mx0, mx1, my = 120, 760, 330
    L.paint(poly([(mx0, my + 8), (mx1, my + 8), (mx1 - 8, my + 40), (mx0 + 8, my + 40)]), hx("#7a2a2a"), ld=(0, -1), tones=3)
    L.paint(rect(mx0, my - 6, mx1, my + 10), hx("#c8b8a0"), ld=(0, -1), tones=4, grain=0.2, seed=2)
    for lx in range(mx0 + 14, mx1, 130):
        L.paint(rect(lx, my + 40, lx + 12, 374), hx("#4a2e22"), ld=(-1, 0), tones=3)
    for i, x in enumerate(range(mx0 + 24, mx1 - 20, 46)):
        L.paint(ell(x, my - 2, 14, 3), hx("#e8e0d0"), ld=(0, -1), tones=3)
        kind = i % 4
        if kind == 0:
            L.paint(ell(x, my - 7, 9, 5), hx("#c8863a"), ld=(-0.5, -1), tones=4)           # assado
        elif kind == 1:
            L.paint(rrect(x - 4, my - 16, x + 4, my - 3, 2), hx("#7a3a5a"), ld=(-0.6, -0.5), tones=3)   # jarra
        elif kind == 2:
            for k in range(3):
                L.fill(ell(x - 6 + k * 6, my - 6, 4), hx("#d03a3a"))                        # frutas
        else:
            candle(L, x, my - 3, h=10, w=3, r=26, k=0.45)
    # bancos
    for bx in range(mx0 + 20, mx1 - 80, 150):
        L.paint(rect(bx, 356, bx + 90, 362), hx("#5a3a28"), ld=(0, -1), tones=3)
        L.paint(rect(bx + 6, 362, bx + 12, 374), hx("#3e271c"), ld=(-1, 0), tones=3)
        L.paint(rect(bx + 78, 362, bx + 84, 374), hx("#3e271c"), ld=(-1, 0), tones=3)
    # caldeirao grande (direita) com chama embaixo
    cx, cy = 880, 346
    L.paint(ell(cx, cy, 44, 34), hx("#2a2a32"), ld=(-0.6, -0.8), tones=4)
    L.paint(rect(cx - 46, cy - 18, cx + 46, cy - 12), hx("#3a3a44"), ld=(0, -1), tones=3)
    L.fill(ell(cx, cy - 16, 40, 7), hx("#90e060")); L.fill(ell(cx - 8, cy - 18, 14, 3), hx("#c8ff90"))
    L.glow(cx, cy - 16, 70, hx("#90e060"), 0.55)
    for dx in (-30, 0, 30):
        L.fill(rect(cx + dx - 4, 366, cx + dx + 4, 374), hx("#4a3220"))
    # barris e caixas
    for bx in (30, 66, 990):
        L.paint(rrect(bx - 16, 336, bx + 16, 374, 8), hx("#6a4428"), ld=(-0.6, -0.4), tones=4)
        for yy in (344, 356, 368):
            L.fill(rect(bx - 16, yy, bx + 16, yy), hx("#3a3340"))
    # espeto/assador perto da lareira (a lareira em si esta no fundo)
    L.paint(rect(780, 346, 782, 374), hx("#3a3340"), ld=(-1, 0), tones=3)
    L.paint(rect(780, 346, 820, 349), hx("#3a3340"), ld=(0, -1), tones=3)
    L.paint(ell(804, 358, 12, 8), hx("#b8742a"), ld=(-0.5, -1), tones=4)
    pix.outline(L, 0.32)
    return L


def frente():
    rng = np.random.default_rng(44)
    L = pix.Layer()
    # vigas do teto e linguas de guirlanda/ panos nos cantos superiores
    for sgn, x0 in ((1, 0), (-1, 1280)):
        pts = [(x0, 0), (x0 + sgn * 70, 0), (x0 + sgn * 52, 44), (x0 + sgn * 30, 100), (x0, 120)]
        m = poly(pts)
        L.paint(m, hx("#8a1e2e"), ld=(-0.4 * sgn, -0.6), tones=4, grain=0.4, seed=sgn + 5)
        for k in range(1, 7):
            xx = x0 + sgn * k * 10
            L.shade_add(line([(xx, 0), (xx - sgn * 6, 110)], 2) & m, hx("#3a0810"), 0.45)
    # cestos de frutas e canecas desfocados
    for (bx, by) in ((20, 436), (1210, 440)):
        L.paint(rrect(bx - 8, by - 4, bx + 90, by + 30, 10), hx("#8a6a3a"), ld=(-0.5, -1), tones=4)
        for k in range(6):
            L.fill(ell(bx + 8 + k * 14, by - 8 + (k % 2) * 3, 8), hx(("#d03a3a", "#e0a030", "#7aa040")[k % 3]))
    for (bx, by) in ((1100, 440), (180, 444)):
        L.paint(rrect(bx, by - 40, bx + 28, by, 5), hx("#b08a50"), ld=(-0.6, -0.5), tones=4)
        L.paint(ell(bx + 14, by - 40, 14, 4), hx("#f0e0b0"), ld=(0, -1), tones=3)
    for _ in range(34):
        x = rng.uniform(0, 1280); y = rng.uniform(230, 440)
        L.glow(x, y, rng.uniform(3, 8), hx("#ffb86a"), rng.uniform(0.1, 0.26))
    return L


def post():
    return {
        "longe": dict(blur=lambda y: 1.8, bloom=1.0, vignette=0.2),
        "fundo": dict(blur=lambda y: 0.6, bloom=1.0),
        "chao": dict(blur=lambda y: 1.0 * max(0, 1 - (y - YH) / 40), bloom=0.9),
        "meio": dict(blur=lambda y: 0.0, bloom=0.9),
        "frente": dict(blur=lambda y: 3.4, bloom=0.8),
    }
