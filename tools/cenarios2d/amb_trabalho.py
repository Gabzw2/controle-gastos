"""TRABALHO (mundo 1024x448): biblioteca arcana / sala de estrategia ampla em dois niveis (estantes, janelas altas,
mesa de mapa, mezanino com escada). Azul-indigo frio + velas quentes + runas ciano.
Layout (x em px de CAMADA; fundo e escala 0.6 do mundo): ver LUZ/FONTES em MascotEnvironment.kt (mesmos numeros)."""
from __future__ import annotations

import numpy as np

import pix
from pix import hx, rect, rrect, ell, poly, line, noise, arc_band
from props import book_rows, candle, candelabra, crystal, banner, stone_wall
from mundo import YH, floor_tiles, vgrad

P = 192          # periodo das baias no fundo
BALC = 142       # y do mezanino no fundo


def longe():
    rng = np.random.default_rng(5)
    L = pix.Layer(opaque=True)
    vgrad(L, np.ones((pix.H, pix.W), bool), [(0, "#070b22"), (140, "#10204e"), (260, "#2a4a86"), (330, "#3a5a98"), (448, "#1a2548")])
    for _ in range(150):
        sx = int(rng.integers(0, pix.W)); sy = int(rng.integers(0, 250))
        L.fill(rect(sx, sy, sx, sy), hx("#cfe8ff") if rng.random() < .7 else hx("#ffffff"))
    L.glow(330, 120, 90, hx("#8fb8ff"), 0.6)
    L.fill(ell(330, 120, 26), hx("#e8f0ff")); L.shade_add(ell(337, 116, 22), hx("#a0b8e0"), 0.3)
    # torres e arcos distantes (silhuetas nevoentas)
    for (x, w, h) in ((20, 50, 150), (90, 34, 210), (150, 60, 120), (400, 46, 180), (460, 40, 140), (250, 80, 90)):
        L.fill(rect(x, 330 - h, x + w, 340), hx("#1a2a5a"))
        L.fill(poly([(x - 4, 330 - h), (x + w / 2, 330 - h - w * 0.9), (x + w + 4, 330 - h)]), hx("#16224e"))
    # silhueta de dragao distante
    L.fill(poly([(180, 90), (200, 84), (214, 76), (226, 86), (236, 82), (250, 94), (232, 92), (216, 98), (198, 96)]), hx("#0a1228"))
    L.glow(260, 330, 160, hx("#4a78c0"), 0.25, ry=60)
    return L


def _window(L, x0, y0, y1, w=64):
    """Janela gotica alta com aba de pedra e vidro de chumbo; deixa o furo (alfa 0) para ver o ceu da camada longe."""
    cx = x0 + w // 2
    frame = rect(x0 - 8, y0 + w // 2, x0 + w + 8, y1) | ell(cx, y0 + w // 2, w // 2 + 8, w // 2 + 8)
    L.paint(frame, hx("#454b78"), ld=(-0.4, -0.9), tones=4, grain=0.3, seed=x0)
    hole = rect(x0, y0 + w // 2, x0 + w, y1 - 6) | ell(cx, y0 + w // 2, w // 2, w // 2)
    L.cut(hole)
    # travessas e chumbo
    for yy in range(y0 + 46, y1 - 6, 36):
        L.fill(rect(x0, yy, x0 + w, yy + 1) & hole, hx("#1a2448"))
    L.fill(rect(cx - 1, y0, cx, y1) & hole, hx("#1a2448"))
    L.fill(rect(x0 + w // 4, y0, x0 + w // 4, y1) & hole, hx("#1a2448"))
    L.fill(rect(x0 + 3 * w // 4, y0, x0 + 3 * w // 4, y1) & hole, hx("#1a2448"))
    # peitoril
    L.paint(rect(x0 - 12, y1 - 6, x0 + w + 12, y1 + 2), hx("#565d8a"), ld=(0, -1), tones=3)
    for dx, h in ((8, 20), (22, 30), (w - 24, 26), (w - 10, 18)):
        crystal(L, x0 + dx, y1 - 6, h, "#4fe0ff", glow=0.45, tilt=(dx - w / 2) / 220)
    return hole


def fundo():
    rng = np.random.default_rng(11)
    L = pix.Layer()
    stone_wall(L, 0, 345, base="#2c3158", course=13, seed=3)
    top = np.clip(1 - pix.YY / 70.0, 0, 1) ** 1.4
    L.rgb *= (1 - 0.6 * top)[..., None]
    holes = []
    for k in range(4):
        x0 = k * P
        # janelas altas (2 niveis)
        holes.append(_window(L, x0 + 120, 40, 290))
        # pilastras
        for px in (x0 + 100, x0 + 184):
            L.paint(rect(px, 0, px + 14, 345), hx("#3a3f6a"), ld=(-1, 0), tones=4, grain=0.2, seed=px)
            L.paint(rect(px - 3, 0, px + 17, 12), hx("#4a5080"), ld=(0, -1), tones=3)
            L.paint(rect(px - 3, 330, px + 17, 345), hx("#4a5080"), ld=(0, -1), tones=3)
        # estantes: nivel superior e inferior
        book_rows(L, x0 + 10, 44, x0 + 92, 132, 3, rng)
        book_rows(L, x0 + 10, 158, x0 + 92, 300, 5, rng)
        # estandarte sobre a pilastra
        banner(L, x0 + 98, 22, 20, 74)
        # arandela
        sx = x0 + 107
        L.fill(rect(sx - 1, 196, sx + 1, 204), hx("#c89a3a")); L.fill(rect(sx - 3, 194, sx + 3, 196), hx("#c89a3a"))
        L.fill(poly([(sx, 182), (sx + 3, 190), (sx, 194), (sx - 3, 190)]), hx("#ffd070")); L.fill(rect(sx, 186, sx, 190), hx("#fff3c0"))
        L.glow(sx, 188, 40, hx("#ff9c40"), 0.6)
    # mezanino: viga, balaustrada, suportes
    L.paint(rect(0, BALC, pix.W, BALC + 14), hx("#4a3226"), ld=(0, -1), tones=4, grain=0.3, seed=2)
    L.paint(rect(0, BALC + 14, pix.W, BALC + 20), hx("#2a1c1a"), ld=(0, -1), tones=3)
    L.paint(rect(0, BALC - 26, pix.W, BALC - 22), hx("#6a4a32"), ld=(0, -1), tones=3)
    for x in range(6, pix.W, 18):
        L.paint(rect(x, BALC - 22, x + 4, BALC - 1), hx("#5a3c2c"), ld=(-1, 0), tones=3)
    for x in range(0, pix.W, 96):
        L.paint(poly([(x + 4, BALC + 20), (x + 20, BALC + 20), (x + 4, BALC + 44)]), hx("#3a261e"), ld=(-1, 0), tones=3)
    # rodape
    L.paint(rect(0, 322, pix.W, 345), hx("#3a3f6a"), ld=(0, -1), tones=3)
    # vigas do teto + lustres
    for x in range(0, pix.W, 96):
        L.paint(rect(x, 0, x + 10, 20), hx("#2a1c1a"), ld=(-1, 0), tones=3)
    L.paint(rect(0, 0, pix.W, 6), hx("#1a1220"), ld=(0, -1), tones=3)
    for lx in (96, 480):
        L.fill(rect(lx, 6, lx, 34), hx("#1a1830"))
        L.paint(ell(lx, 36, 22, 5), hx("#c89a3a"), ld=(0, -1), tones=3)
        for k in (-16, -8, 0, 8, 16):
            candle(L, lx + k, 36, h=5, w=2, r=22, k=0.16)
    L.light += 0  # luz assada ja somada nos props
    return L


def chao():
    L = pix.Layer()
    floor_tiles(L, YH, "#48528a", nrows=9, tile=92, seed=4, haze=("#1c2142", 0.55, 60))
    # tapete longo (corredor): azul-indigo com bordado dourado
    y0, y1 = 338, 440
    car = rect(30, y0, pix.W - 30, y1)
    L.paint(car, hx("#2a2c6a"), ld=(0, -1), tones=3, grain=0.25, seed=9)
    L.fill(rect(30, y0, pix.W - 30, y0 + 2), hx("#c89a3a")); L.fill(rect(30, y1 - 2, pix.W - 30, y1), hx("#c89a3a"))
    L.fill(rect(30, y0 + 6, pix.W - 30, y0 + 6), hx("#7a5aa0")); L.fill(rect(30, y1 - 7, pix.W - 30, y1 - 7), hx("#7a5aa0"))
    for x in range(50, pix.W - 40, 44):
        L.fill(poly([(x, (y0 + y1) // 2 - 12), (x + 14, (y0 + y1) // 2), (x, (y0 + y1) // 2 + 12), (x - 14, (y0 + y1) // 2)]), hx("#c89a3a"))
        L.fill(poly([(x, (y0 + y1) // 2 - 6), (x + 7, (y0 + y1) // 2), (x, (y0 + y1) // 2 + 6), (x - 7, (y0 + y1) // 2)]), hx("#3a3a8a"))
        L.glow(x, (y0 + y1) // 2, 14, hx("#3ad8f0"), 0.12)
    # franjas
    for x in range(30, pix.W - 30, 4):
        L.fill(rect(x, y0 - 4, x, y0 - 1), hx("#c8b88a")); L.fill(rect(x, y1 + 1, x, y1 + 4), hx("#c8b88a"))
    # placas runicas (decoracao no piso, aneis de luz)
    for cx in (210, 512, 814):
        for (rx, ry, w, col, k) in ((64, 14, 2, "#3ad8f0", 0.6), (50, 11, 1, "#e8b84a", 0.5)):
            ring = ell(cx, 393, rx, ry) & ~ell(cx, 393, rx - w, ry - 1)
            L.fill(ring, hx(col)); L.glow(cx, 393, rx, hx(col), 0.08 * k, ry=ry * 1.4)
        for i in range(10):
            a = i / 10 * 2 * np.pi
            px, py = cx + np.cos(a) * 57, 393 + np.sin(a) * 12.5
            L.fill(rect(int(px) - 1, int(py) - 1, int(px) + 1, int(py) + 1), hx("#9ff0ff"))
    return L


def meio():
    rng = np.random.default_rng(13)
    L = pix.Layer()
    # --- mezanino do lado direito (plataforma + colunas + balaustrada + estantes)
    px0, px1, py = 690, 1024, 168
    for cx in (720, 850, 984):
        L.paint(rect(cx - 9, py + 16, cx + 9, 372), hx("#3a3f6a"), ld=(-1, 0), tones=4, grain=0.2, seed=cx)
        L.paint(rect(cx - 13, 360, cx + 13, 374), hx("#4a5080"), ld=(0, -1), tones=3)
        L.paint(rect(cx - 13, py + 12, cx + 13, py + 22), hx("#4a5080"), ld=(0, -1), tones=3)
    L.paint(rect(px0, py, px1, py + 16), hx("#4a3226"), ld=(0, -1), tones=4, grain=0.3, seed=4)
    L.paint(rect(px0, py + 16, px1, py + 24), hx("#2a1c1a"), ld=(0, -1), tones=3)
    for x in range(px0 + 10, px1, 14):
        L.paint(rect(x, py - 28, x + 4, py - 1), hx("#5a3c2c"), ld=(-1, 0), tones=3)
    L.paint(rect(px0, py - 32, px1, py - 28), hx("#6a4a32"), ld=(0, -1), tones=3)
    # estantes baixas na plataforma + livros empilhados + candelabro
    L.paint(rect(px0 + 40, py - 70, px0 + 150, py - 1), hx("#171428"), ld=(0, -1), tones=3)
    book_rows(L, px0 + 44, py - 66, px0 + 146, py - 4, 3, rng)
    for (bx, by, bw, c) in ((px0 + 200, py - 1, 30, "#7a2a3a"), (px0 + 203, py - 8, 24, "#2c5a6e"), (px0 + 206, py - 15, 26, "#8a6a2a")):
        L.paint(rrect(bx, by - 7, bx + bw, by, 1), hx(c), ld=(-0.3, -1), tones=3)
    candelabra(L, px0 + 270, py, h=64, arms=3)
    # escada (degraus) subindo da esquerda ate a plataforma
    sx0, sy0, sx1, sy1 = 540, 372, 690, py + 16
    n = 21
    for i in range(n):
        xa = sx0 + (sx1 - sx0) * i / n; xb = sx0 + (sx1 - sx0) * (i + 1) / n
        yt = sy0 - (sy0 - sy1) * (i + 1) / n
        L.paint(rect(int(xa), int(yt), int(xb) + 1, 374), hx("#5a3c2c"), ld=(0, -1), tones=3, grain=0.2, seed=i)
        L.fill(rect(int(xa), int(yt), int(xb) + 1, int(yt)), hx("#a07a50"))
    L.paint(poly([(sx0, 374), (sx1, sy1), (sx1, 374)]), hx("#2a1c1a"), ld=(-0.5, -1), tones=3)
    # corrimao da escada
    rail = line([(sx0 + 6, sy0 - 40), (sx1, sy1 - 40)], 3)
    L.paint(rail, hx("#6a4a32"), ld=(0, -1), tones=3)
    for i in range(0, n + 1, 3):
        xa = sx0 + (sx1 - sx0) * i / n + 6; yt = sy0 - (sy0 - sy1) * i / n
        L.paint(rect(int(xa), int(yt - 40 + (sy0 - sy1) / n * 0), int(xa) + 2, int(yt)), hx("#5a3c2c"), ld=(-1, 0), tones=3)
    # --- candelabro alto (esquerda)
    candelabra(L, 46, 372, h=100, arms=3)
    # --- atril com livro aberto
    lx = 190
    L.paint(poly([(lx - 6, 372), (lx + 6, 372), (lx + 3, 320), (lx - 3, 320)]), hx("#5a3a28"), ld=(-1, 0), tones=3)
    L.paint(ell(lx, 374, 16, 4), hx("#4a2e22"), ld=(0, -1), tones=3)
    L.paint(poly([(lx - 24, 320), (lx + 24, 320), (lx + 17, 306), (lx - 17, 306)]), hx("#7a5236"), ld=(-0.3, -1), tones=3)
    L.paint(poly([(lx - 22, 318), (lx - 1, 316), (lx - 1, 302), (lx - 19, 304)]), hx("#f0e6c4"), ld=(-0.5, -1), tones=3)
    L.paint(poly([(lx + 1, 316), (lx + 22, 318), (lx + 19, 304), (lx + 1, 302)]), hx("#f6edcf"), ld=(0.5, -1), tones=3)
    L.glow(lx, 300, 48, hx("#7fe8ff"), 0.7)
    # --- esfera armilar
    ax = 340
    L.paint(rect(ax - 3, 340, ax + 3, 372), hx("#c89a3a"), ld=(-1, 0), tones=3)
    L.paint(ell(ax, 374, 14, 4), hx("#a07a2a"), ld=(0, -1), tones=3)
    for (rx, ry, tilt) in ((24, 24, 0), (24, 9, 0), (9, 24, 0)):
        ring = ell(ax, 316, rx, ry) & ~ell(ax, 316, rx - 2, ry - 2)
        L.paint(ring, hx("#d8aa44"), ld=(-0.6, -0.8), tones=3)
    L.paint(ell(ax, 316, 7), hx("#58d8ff"), ld=(-0.6, -0.8), tones=4); L.fill(ell(ax - 2, 313, 2), hx("#e8fbff"))
    L.glow(ax, 316, 46, hx("#4ad0ff"), 0.7)
    # --- mesa de estrategia
    tx, ty = 450, 336
    L.paint(poly([(tx - 76, ty + 12), (tx + 76, ty + 12), (tx + 70, ty + 30), (tx - 70, ty + 30)]), hx("#4a2e22"), ld=(-0.2, -1), tones=3)
    for lx2 in (tx - 66, tx + 58):
        L.paint(rect(lx2, ty + 30, lx2 + 8, 374), hx("#3e271c"), ld=(-1, 0), tones=3)
    L.paint(poly([(tx - 64, ty - 6), (tx + 64, ty - 6), (tx + 78, ty + 14), (tx - 78, ty + 14)]), hx("#6a4a30"), ld=(-0.3, -1), tones=3, grain=0.3, seed=8)
    mp = poly([(tx - 58, ty - 3), (tx + 56, ty - 3), (tx + 68, ty + 10), (tx - 68, ty + 10)])
    L.paint(mp, hx("#d8c08a"), ld=(-0.2, -1), tones=3, grain=0.25, seed=9)
    for k in range(10):
        L.fill(line([(tx - 54 + k * 3, ty + (k % 3)), (tx - 30 + k * 11, ty + 6 - (k % 2))], 1), hx("#8a6a3a"))
    L.fill(ell(tx - 20, ty + 3, 8, 2), hx("#6a8a5a")); L.fill(ell(tx + 24, ty + 4, 9, 2), hx("#7a9a6a"))
    for fx_, c in ((tx - 40, "#d03a4a"), (tx + 6, "#3a8ae0"), (tx + 44, "#e0b050")):
        L.fill(rect(fx_, ty - 16, fx_, ty + 2), hx("#2a2018"))
        L.fill(poly([(fx_ + 1, ty - 16), (fx_ + 9, ty - 13), (fx_ + 1, ty - 10)]), hx(c))
    L.paint(ell(tx, ty - 12, 10), hx("#58d8ff"), ld=(-0.6, -0.8), tones=4); L.fill(ell(tx - 3, ty - 15, 2), hx("#e8fbff"))
    L.fill(poly([(tx - 6, ty - 4), (tx + 6, ty - 4), (tx + 4, ty + 1), (tx - 4, ty + 1)]), hx("#c89a3a"))
    L.glow(tx, ty - 12, 44, hx("#4ad0ff"), 0.9)
    # --- cristal em pedestal
    L.paint(rect(612, 330, 628, 372), hx("#3a3f6a"), ld=(-1, 0), tones=3)
    L.paint(rect(606, 326, 634, 332), hx("#4a5080"), ld=(0, -1), tones=3)
    crystal(L, 620, 326, 36, "#4fe0ff", glow=1.0)
    # --- pilhas de livros / pergaminhos no chao
    for i, (bx, by, bw, c) in enumerate(((120, 372, 30, "#7a2a3a"), (122, 366, 24, "#2c5a6e"), (124, 360, 26, "#8a6a2a"), (400, 372, 26, "#3a3a7a"), (402, 366, 22, "#6a2f6a"))):
        L.paint(rrect(bx, by - 5, bx + bw, by, 1), hx(c), ld=(-0.3, -1), tones=3)
        L.fill(rect(bx + 2, by - 1, bx + bw - 2, by - 1), hx("#e8e0c0"))
    # carrinho de livros
    L.paint(rrect(266, 346, 306, 366, 2), hx("#5a3c2c"), ld=(-0.3, -1), tones=3)
    for k, c in enumerate(("#7a2a3a", "#2f6a4a", "#8a6a2a", "#3a3a7a", "#a04a2a")):
        L.paint(rect(270 + k * 7, 332, 274 + k * 7, 346), hx(c), ld=(-0.9, -0.2), tones=3)
    L.fill(ell(272, 372, 4), hx("#2a1c1a")); L.fill(ell(300, 372, 4), hx("#2a1c1a"))
    pix.outline(L, 0.35)
    return L


def frente():
    rng = np.random.default_rng(14)
    L = pix.Layer()
    # cortinas de veludo nos cantos superiores
    for sgn, x0 in ((1, 0), (-1, 1280)):
        pts = [(x0, 0), (x0 + sgn * 78, 0), (x0 + sgn * 60, 40), (x0 + sgn * 40, 90), (x0 + sgn * 18, 140), (x0, 160)]
        m = poly(pts)
        L.paint(m, hx("#6a1a34"), ld=(-0.4 * sgn, -0.6), tones=4, grain=0.4, seed=sgn + 5)
        for k in range(1, 8):
            xx = x0 + sgn * k * 10
            L.shade_add(line([(xx, 0), (xx - sgn * 8, 150)], 2) & m, hx("#2a0818"), 0.45)
        L.fill(ell(x0 + sgn * 22, 84, 6, 9) & m, hx("#e0b050"))
    # correntes de lustres desfocados + silhueta
    for lx in (330, 800):
        L.fill(rect(lx, 0, lx + 1, 70), hx("#1a1830"))
        L.paint(ell(lx, 74, 40, 8), hx("#2a2030"), ld=(0, -1), tones=3)
        for k in (-28, -14, 0, 14, 28):
            L.glow(lx + k, 66, 16, hx("#ffb86a"), 0.5)
    # pilhas de livros desfocadas nos cantos inferiores
    for i, (bx, by, bw, c) in enumerate(((-10, 446, 130, "#7a2a3a"), (0, 428, 112, "#2f6a4a"), (-6, 411, 100, "#8a6a2a"), (6, 396, 76, "#3a3a7a"))):
        L.paint(rrect(bx, by, bx + bw, by + 20, 4), hx(c), ld=(-0.3, -1), tones=4)
        L.fill(rect(bx + 6, by + 17, bx + bw - 6, by + 18), hx("#e8e0c0"))
    L.paint(rrect(1120, 410, 1290, 454, 14), hx("#d8c08a"), ld=(-0.5, -1), tones=4)
    L.paint(ell(1124, 432, 12, 22), hx("#c0a46a"), ld=(-0.8, -0.5), tones=3)
    L.paint(rrect(1200, 360, 1232, 410, 5), hx("#202a50"), ld=(-0.6, -0.8), tones=4)
    L.fill(line([(1222, 360), (1244, 318)], 2), hx("#e8e0c0"))
    for _ in range(22):
        x = rng.uniform(0, 1280); y = rng.uniform(250, 440)
        r = rng.uniform(3, 8)
        L.glow(x, y, r * 1.4, hx("#ffb86a"), rng.uniform(0.10, 0.26))
    return L


def post():
    return {
        "longe": dict(blur=lambda y: 1.6, bloom=0.9, vignette=0.2),
        "fundo": dict(blur=lambda y: 0.5, bloom=0.9, vignette=0.0),
        "chao": dict(blur=lambda y: 1.0 * max(0, 1 - (y - YH) / 40), bloom=0.9, vignette=0.0),
        "meio": dict(blur=lambda y: 0.0, bloom=0.8, vignette=0.0),
        "frente": dict(blur=lambda y: 3.4, bloom=0.7, vignette=0.0),
    }
