"""LAZER (mundo 1024x448): pico/arena ampla ao por do sol, varios planos de montanhas e nuvens, ceu alto para voo."""
from __future__ import annotations

import numpy as np

import pix
from pix import hx, rect, ell, poly, line, noise, arc_band
from props import crystal, rock
from mundo import YH, floor_tiles, vgrad

SUN = (300, 292)     # no layer longe (fator .25)


def _ridge(seed, base, amp, scale, w=None):
    n = noise(seed, scale, 3)[0]
    n = (n - n.mean()) / (n.std() + 1e-6)
    return (base - amp * (0.5 + 0.5 * n)).astype(np.float32)


def _mount(L, seed, base, amp, scale, top, bot, haze, hazec="#f0905a", rim=True, y_end=448):
    r = _ridge(seed, base, amp, scale)
    m = (pix.YY >= r[None, :].repeat(pix.H, 0)) & (pix.YY <= y_end)
    L.paint_v(m, top, bot, y0=int(r.min()), y1=int(base + 60))
    if rim:
        edge = m & (pix.YY < r[None, :].repeat(pix.H, 0) + 2)
        L.rgb[edge] = L.rgb[edge] * 0.4 + np.array(hx("#ffc080"), np.float32) * 0.6
    L.rgb[m] = L.rgb[m] * (1 - haze) + np.array(hx(hazec), np.float32) * haze
    return m


def _cloud(L, cx, cy, rw, rh, c, seed):
    m = ell(cx, cy, rw, rh) | ell(cx - rw * 0.4, cy - rh * 0.5, rw * 0.5, rh * 0.8) | ell(cx + rw * 0.3, cy - rh * 0.4, rw * 0.45, rh * 0.7)
    L.paint(m, hx(c), ld=(0.2, -1), tones=4, grain=0.2, seed=seed)


def longe():
    rng = np.random.default_rng(21)
    L = pix.Layer(opaque=True)
    vgrad(L, np.ones((pix.H, pix.W), bool), [(0, "#120f40"), (80, "#2a1c66"), (170, "#6a2c86"), (240, "#b4407a"), (290, "#f0704e"), (330, "#ffb060"), (380, "#ffdc90"), (448, "#ffd890")])
    for _ in range(90):
        sx = int(rng.integers(0, pix.W)); sy = int(rng.integers(0, 150))
        if rng.random() < (1 - sy / 150):
            L.fill(rect(sx, sy, sx, sy), hx("#ffe8ff"))
    L.glow(SUN[0], SUN[1], 220, hx("#ff8a3a"), 0.4)
    L.glow(SUN[0], SUN[1], 90, hx("#ffd070"), 0.38)
    L.fill(ell(*SUN, 38), hx("#ffe6a0"))
    L.paint(ell(*SUN, 40), hx("#ffe9a0"), ld=(0, -1), tones=3, spread=0.5)
    for (cy, cx, rw, rh) in ((SUN[1] + 8, 280, 80, 4), (SUN[1] - 16, 340, 56, 3)):
        L.fill(ell(cx, cy, rw, rh) & ell(*SUN, 40), hx("#f08a4a"))
    for (cx, cy, rw, rh, c) in ((90, 90, 90, 10, "#8a3a8a"), (400, 130, 100, 11, "#c0507a"), (180, 200, 120, 10, "#d8607a"), (430, 250, 100, 9, "#f08a6a"), (60, 280, 100, 9, "#ff9068")):
        _cloud(L, cx, cy, rw, rh, c, cx)
    _mount(L, 31, 340, 60, 40, hx("#b05a86"), hx("#d8708a"), 0.5)
    _mount(L, 32, 372, 50, 30, hx("#8a3a82"), hx("#a04a82"), 0.35)
    L.shaft([(SUN[0] - 14, SUN[1]), (SUN[0] + 14, SUN[1]), (SUN[0] + 200, 448), (SUN[0] - 200, 448)], hx("#ffb060"), 0.10, soft=10)
    for (bx, by, s) in ((120, 150, 1.4), (150, 166, 1.0), (440, 100, 1.2)):
        L.fill(poly([(bx - 12 * s, by), (bx, by - 4 * s), (bx + 12 * s, by), (bx, by - 1 * s)]), hx("#2a1840"))
    return L


def fundo():
    rng = np.random.default_rng(22)
    L = pix.Layer()
    # nuvens medias (bancos)
    for (cx, cy, rw, rh, c) in ((60, 60, 110, 9, "#9a4a8e"), (330, 110, 130, 11, "#d8607a"), (600, 70, 110, 9, "#b0507e"), (700, 190, 120, 10, "#f08a6a"),
                                (140, 220, 120, 10, "#ff9068"), (470, 240, 100, 8, "#ffa070")):
        _cloud(L, cx, cy, rw, rh, c, cx + 3)
    # cordilheiras e picos grandes de tras para frente
    _mount(L, 41, 300, 70, 46, hx("#7a3a7e"), hx("#a04a82"), 0.30, y_end=360)
    for (px, py, w) in ((90, 130, 90), (330, 100, 110), (600, 140, 100), (730, 120, 80)):
        pts = [(px - w, 345)]
        rr = np.random.default_rng(px)
        for i in range(1, 12):
            u = i / 12
            yy = 345 - (345 - py) * (1 - abs(2 * u - 1)) ** 0.9
            pts.append((px - w + 2 * w * u + rr.uniform(-5, 5), yy + rr.uniform(-6, 6) * (1 - abs(2 * u - 1))))
        pts.append((px + w, 345))
        pk = poly(pts)
        L.paint(pk, hx("#5a2f6e"), ld=(0.9, -0.2), tones=4, grain=0.5, seed=px)
        for k in range(7):
            ax = px - w * 0.6 + k * w * 0.2
            L.shade_add(line([(ax, py + 40 + k * 8), (ax + 18, 345)], 2) & pk, hx("#2a1840"), 0.5)
        sn = poly([(x, y) for (x, y) in pts if y < py + 24] + [(px + w * 0.05, py + 44), (px - w * 0.05, py + 40)])
        L.fill(sn & pk, hx("#d89080"))
        L.glow(px + 3, py + 8, 38, hx("#ff9a60"), 0.25)
    _mount(L, 42, 318, 40, 26, hx("#42285e"), hx("#2e1f4e"), 0.18, y_end=360)
    # ilhas flutuantes distantes (voo)
    for (ix, iy, iw) in ((200, 60, 40), (520, 40, 30)):
        isl = poly([(ix - iw, iy), (ix + iw, iy), (ix + iw * 0.5, iy + iw * 0.6), (ix, iy + iw * 0.9), (ix - iw * 0.5, iy + iw * 0.5)])
        L.paint(isl, hx("#5a3a62"), ld=(0.7, -0.6), tones=4, grain=0.4, seed=ix)
        L.fill(rect(ix - iw, iy - 3, ix + iw, iy), hx("#8aa050"))
    return L


def chao():
    rng = np.random.default_rng(23)
    L = pix.Layer()
    edge = (YH + (noise(5, 18, 3)[0] - 0.5) * 16).astype(np.float32)
    top = int(edge.min())
    floor_tiles(L, YH, "#a8727a", nrows=9, tile=96, seed=6, haze=("#ff9a60", 0.5, 70))
    m = pix.YY >= edge[None, :].repeat(pix.H, 0)
    L.a[~m] = 0; L.solid &= m
    rimm = m & (pix.YY < edge[None, :].repeat(pix.H, 0) + 2)
    L.rgb[rimm] = np.array(hx("#ffd0a0"), np.float32)
    # trilha de pedra clara e marcas
    for cx in (200, 512, 830):
        for (rx, ry, w, col, k) in ((92, 20, 2, "#ffb050", 0.7), (72, 15, 1, "#ff6a3a", 0.5)):
            ring = ell(cx, 392, rx, ry) & ~ell(cx, 392, rx - w, ry - 1)
            L.fill(ring, hx(col)); L.glow(cx, 392, rx, hx(col), 0.07 * k, ry=ry * 1.4)
        for i in range(10):
            a = i / 10 * 2 * np.pi
            px, py = cx + np.cos(a) * 82, 392 + np.sin(a) * 17
            L.fill(poly([(px, py - 3), (px + 2, py), (px, py + 2), (px - 2, py)]), hx("#ffd890"))
    for _ in range(26):
        x = rng.uniform(20, 1000); y = rng.uniform(320, 440)
        pts = [(x, y)]
        for k in range(4):
            x += rng.uniform(-8, 9); y += rng.uniform(1, 5); pts.append((x, y))
        L.fill(line(pts, 1), hx("#3a2036"))
    return L


def meio():
    rng = np.random.default_rng(24)
    L = pix.Layer()
    # penhasco esquerdo e direito (massas altas ate o topo da tela)
    left = poly([(0, 40), (30, 50), (64, 100), (100, 160), (130, 230), (150, 300), (160, 372), (0, 372)])
    L.paint(left, hx("#6a4a62"), ld=(0.8, -0.5), tones=5, grain=0.5, seed=3)
    for k in range(10):
        x = 8 + k * 14; y = 80 + k * 28
        L.shade_add(line([(x, y), (x + 22, y + 30)], 1) & left, hx("#2a1a38"), 0.6)
    right = poly([(1024, 20), (990, 36), (950, 90), (920, 150), (900, 220), (884, 300), (876, 372), (1024, 372)])
    L.paint(right, hx("#6a4a62"), ld=(-0.5, -0.8), tones=5, grain=0.5, seed=4)
    for k in range(10):
        x = 1016 - k * 14; y = 70 + k * 28
        L.shade_add(line([(x, y), (x - 22, y + 30)], 1) & right, hx("#2a1a38"), 0.6)
    # mastros de estandarte (galhardete e desenhado em codigo)
    for (px, py, hh) in ((70, 70, 120), (954, 52, 120), (512, 286, 86)):
        L.paint(rect(px - 1, py - 18, px + 1, py + hh), hx("#4a3220"), ld=(-1, 0), tones=3)
        L.fill(ell(px, py - 19, 3), hx("#e0b050"))
    # ruina: arco de pedra (um pilar inteiro, o outro quebrado, arco com vao)
    L.paint(rect(318, 230, 344, 372), hx("#8a6a70"), ld=(-0.7, -0.4), tones=4, grain=0.4, seed=330)
    L.paint(rect(416, 270, 442, 372), hx("#8a6a70"), ld=(-0.7, -0.4), tones=4, grain=0.4, seed=430)
    L.paint(poly([(416, 270), (424, 258), (434, 266), (442, 262), (442, 272)]), hx("#8a6a70"), ld=(0, -1), tones=3)
    arc = arc_band(380, 232, 62, 36, 180, 292, 0.8)
    L.paint(arc, hx("#9a7a80"), ld=(-0.4, -1), tones=4, grain=0.4, seed=7)
    L.paint(rect(312, 226, 350, 236), hx("#a08088"), ld=(0, -1), tones=3)
    L.paint(rect(418, 200, 440, 206), hx("#a08088"), ld=(0, -1), tones=3) if False else None
    # cristais ambar
    crystal(L, 190, 372, 46, "#ffb040", glow=0.9, tilt=0.15); crystal(L, 212, 372, 28, "#ff7a30", glow=0.6, tilt=0.2)
    crystal(L, 820, 372, 40, "#ffb040", glow=0.8, tilt=-0.2); crystal(L, 796, 372, 24, "#ff7a30", glow=0.6, tilt=-0.2)
    # monolito com runa
    L.paint(poly([(640, 372), (648, 270), (668, 258), (688, 272), (696, 372)]), hx("#7a5a70"), ld=(-0.6, -0.5), tones=5, grain=0.5, seed=8)
    L.fill(line([(668, 290), (668, 340)], 2), hx("#ffc860")); L.fill(line([(656, 312), (680, 312)], 2), hx("#ffc860"))
    L.glow(668, 315, 40, hx("#ff9a40"), 0.5)
    # braseiros
    for bx in (560, 740):
        L.paint(rect(bx - 2, 340, bx + 2, 372), hx("#4a3220"), ld=(-1, 0), tones=3)
        L.paint(ell(bx, 338, 11, 4), hx("#6a4a32"), ld=(0, -1), tones=3)
    # caveira de dragao
    sk = poly([(262, 372), (272, 354), (298, 346), (322, 354), (316, 370), (292, 374)])
    L.paint(sk, hx("#d8c8a8"), ld=(-0.5, -0.8), tones=4)
    L.fill(poly([(284, 356), (292, 354), (292, 362), (284, 363)]), hx("#2a1830"))
    L.fill(poly([(266, 362), (276, 340), (280, 356)]), hx("#e8dcc0"))
    # grama e rochas
    for (gx, gy) in ((120, 372), (470, 372), (600, 372), (880, 372), (40, 372), (980, 372)):
        for k in range(12):
            a = rng.uniform(-0.7, 0.7); h = rng.uniform(10, 20)
            L.fill(line([(gx + k * 2 - 12, gy), (gx + k * 2 - 12 + a * h, gy - h)], 1), hx("#d8c86a" if rng.random() < .5 else "#8aa050"))
    rock(L, 520, 376, 16, 8, "#7a5a70", 5); rock(L, 700, 378, 20, 10, "#7a5a70", 6); rock(L, 900, 376, 14, 7, "#7a5a70", 7)
    pix.outline(L, 0.3)
    return L


def frente():
    rng = np.random.default_rng(25)
    L = pix.Layer()
    L.paint(poly([(-10, 330), (50, 322), (110, 346), (140, 392), (150, 448), (-10, 448)]), hx("#4a2e46"), ld=(0.7, -0.7), tones=4, grain=0.4, seed=7)
    L.paint(poly([(1290, 350), (1220, 344), (1170, 366), (1148, 404), (1144, 448), (1290, 448)]), hx("#4a2e46"), ld=(-0.7, -0.7), tones=4, grain=0.4, seed=8)
    for k in range(120):
        gx = rng.uniform(-10, 1290); gy = 448
        if 180 < gx < 1100 and rng.random() < 0.8:
            continue
        h = rng.uniform(30, 80); a = rng.uniform(-0.45, 0.45)
        L.fill(line([(gx, gy), (gx + a * h * 0.6, gy - h * 0.6), (gx + a * h * 1.2, gy - h)], 2), hx("#c8a84a" if rng.random() < .5 else "#7a9040"))
    for _ in range(36):
        x = rng.uniform(0, 1280); y = rng.uniform(40, 440)
        L.glow(x, y, rng.uniform(3, 8), hx("#ffc070"), rng.uniform(0.12, 0.3))
    L.fill(line([(-5, 16), (60, 34), (120, 22), (170, 48)], 4), hx("#2a1a30"))
    L.fill(line([(1285, 10), (1230, 30), (1190, 18), (1150, 44)], 4), hx("#2a1a30"))
    return L


def post():
    return {
        "longe": dict(blur=lambda y: 1.4, bloom=1.0, vignette=0.15),
        "fundo": dict(blur=lambda y: 0.8, bloom=1.0),
        "chao": dict(blur=lambda y: 0.0, bloom=0.8),
        "meio": dict(blur=lambda y: 0.0, bloom=0.9),
        "frente": dict(blur=lambda y: 3.2, bloom=0.8),
    }
