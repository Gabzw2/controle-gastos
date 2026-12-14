"""Props novos dos temas pinguim_* e slime_* (cenas_ping_slime).  Convencao do kit: f(c, x, yb, ..., cor=None)."""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import hexa, GY
from props_base import claro, escuro, lareira


def _h(c):
    return hexa(c)


# ------------------------------------------------------------------------------------------------ gelo / polar
def iglu(c, x, yb=GY, r=70, cor="#dff0ff", porta=True, luz="#ffd890", seed=1):
    """Iglu visto de lado: cupula de blocos + tunel de entrada com luz quente."""
    L = c.L
    base = _h(cor)
    dome = ell(x, yb, r, r * 0.82) & rect(x - r - 2, yb - r, x + r + 2, yb)
    L.paint(dome, base, ld=(-0.5, -0.8), tones=4, grain=0.2, seed=seed)
    fy = yb
    row = 0
    while fy > yb - r * 0.8:
        L.shade_add(line([(x - r, fy), (x + r, fy)], 1) & dome, (60, 90, 140), 0.35)
        off = (row % 2) * 9
        for bx in range(int(x - r) + off, int(x + r), 18):
            L.shade_add(line([(bx, fy), (bx, fy - 10)], 1) & dome, (60, 90, 140), 0.3)
        fy -= 10; row += 1
    if porta:
        tun = ell(x + r * 0.62, yb, r * 0.42, r * 0.32) & rect(x - 4 * r, yb - r, x + 4 * r, yb)
        L.paint(tun, claro(base, 0.92), ld=(-0.5, -0.8), tones=4, grain=0.2, seed=seed + 2)
        d = ell(x + r * 0.62, yb, r * 0.24, r * 0.22) & rect(x - 4 * r, yb - r, x + 4 * r, yb)
        L.paint_v(d, _h(luz), escuro(_h(luz), 0.45), y0=int(yb - r * 0.25), y1=int(yb))
        c.ilumina(x + r * 0.62, yb - r * 0.1, r * 0.5, luz, 0.5, "PULSO", prof=25, tremor=0.3, glow=0.5)


def iceberg(c, x, y, w=200, h=110, cor="#cfe8ff", sombra="#6a98c8", seed=1, rim="#ffffff"):
    """Iceberg/ilha de gelo: topo facetado e base afunilada (serve flutuando no espaco)."""
    rng = np.random.default_rng(seed)
    L = c.L
    top = [(x - w / 2, y)]
    n = 7
    for i in range(1, n):
        u = i / n
        top.append((x - w / 2 + w * u, y - h * (0.35 + 0.65 * math.sin(math.pi * u) ** 1.2) * rng.uniform(0.75, 1.05)))
    top.append((x + w / 2, y))
    L.paint(poly(top), _h(cor), ld=(-0.7, -0.6), tones=5, grain=0.2, seed=seed)
    bot = [(x - w / 2, y), (x + w / 2, y)]
    for i in range(6, 0, -1):
        u = i / 7
        bot.append((x - w / 2 + w * u, y + h * 0.55 * (1 - abs(2 * u - 1)) ** 1.1 * rng.uniform(0.8, 1.1)))
    L.paint(poly(bot), _h(sombra), ld=(0.5, -0.8), tones=4, grain=0.3, seed=seed + 4)
    L.fill(line([(x - w / 2, y - 1), (x + w / 2, y - 1)], 2), _h(rim))


def buraco_gelo(c, x, y, rx=46, ry=9, agua="#1a4a7a", borda="#cfe8ff"):
    c.L.paint(ell(x, y, rx + 6, ry + 3), _h(borda), ld=(0, -1), tones=3)
    c.L.paint_v(ell(x, y, rx, ry), _h(agua), escuro(_h(agua), 0.5), y0=int(y - ry), y1=int(y + ry))
    c.L.fill(line([(x - rx * 0.5, y - 1), (x - rx * 0.1, y - 1)], 1), (180, 220, 250))


def peixe_gelo(c, x, y, w=16, cor="#7ab0d8", dir=1):
    c.L.paint(ell(x, y, w / 2, w / 4), _h(cor), ld=(0, -1), tones=3)
    c.L.fill(poly([(x - dir * w / 2, y), (x - dir * (w / 2 + 5), y - 4), (x - dir * (w / 2 + 5), y + 4)]), escuro(_h(cor), 0.8))
    c.L.fill(ell(x + dir * w * 0.28, y - 1, 1, 1), (10, 10, 20))


def escorregador_gelo(c, x0, x1, yb, h=70, cor="#bfe0f8"):
    pts = [(x0, yb - h), (x0 + 16, yb - h), (x1, yb - 2), (x1, yb), (x0 + 12, yb - h + 12)]
    c.L.paint(poly(pts), _h(cor), ld=(-0.4, -0.9), tones=4)
    c.L.paint(rect(x0, yb - h, x0 + 12, yb), escuro(_h(cor), 0.75), ld=(-1, 0), tones=3)
    c.L.paint(line([(x0 + 6, yb - h - 20), (x0 + 6, yb - h)], 3), (150, 120, 90), ld=(-1, 0), tones=3)


def peixe_espeto(c, x, yb, h=30):
    c.L.paint(rect(x - 1, yb - h, x + 1, yb), (110, 80, 50), ld=(-1, 0), tones=3)
    peixe_gelo(c, x, yb - h + 6, 18, "#d89a6a")


def tenda_polar(c, x, yb=GY, w=90, h=70, cor="#d86a3a"):
    L = c.L
    L.paint(poly([(x - w / 2, yb), (x, yb - h), (x + w / 2, yb)]), _h(cor), ld=(-0.6, -0.6), tones=4, grain=0.15, seed=int(x))
    L.paint(poly([(x - 8, yb), (x, yb - h * 0.55), (x + 8, yb)]), (30, 22, 24), ld=(0, -1), tones=2)
    L.fill(line([(x, yb - h), (x, yb - h - 12)], 2), (90, 70, 50))


# ------------------------------------------------------------------------------------------------ praia
def mar(c, y0=190, y1=345, cores=("#4ad8e8", "#1a8ac0", "#0a4a8a"), cristas="#ffffff", seed=3):
    """Faixa de oceano com ondas (para camada fundo)."""
    L = c.L
    L.paint_v(rect(0, y0, pix.W, y1), _h(cores[0]), _h(cores[-1]), y0=y0, y1=y1)
    rng = np.random.default_rng(seed)
    for yy in range(int(y0) + 6, int(y1), 9):
        k = (yy - y0) / (y1 - y0)
        for _ in range(int(7 + 10 * k)):
            x = rng.uniform(0, pix.W); w = rng.uniform(10, 30) * (0.5 + k)
            L.fill(line([(x, yy), (x + w * 0.5, yy - 1 - k), (x + w, yy)], 1), _h(cristas) if rng.random() < 0.5 else _h(cores[1]))


def onda_grande(c, x, yb, w=260, h=90, cor="#2ab0d8", espuma="#ffffff", seed=1):
    """Onda grande de surf (perfil curvando)."""
    L = c.L
    pts = [(x - w / 2, yb)]
    for i in range(0, 13):
        u = i / 12
        pts.append((x - w / 2 + w * u * 0.85, yb - h * (math.sin(u * math.pi * 0.55) ** 1.6)))
    for i in range(0, 7):
        u = i / 6
        pts.append((x - w / 2 + w * (0.85 + 0.12 * u), yb - h * (0.95 - 0.5 * u * u) + 8 * u))
    pts.append((x + w / 2, yb))
    m = poly(pts)
    L.paint(m, _h(cor), ld=(-0.3, -0.9), tones=5, grain=0.2, seed=seed)
    L.shade_add(m & ell(x + w * 0.22, yb - h * 0.55, w * 0.2, h * 0.28), (10, 40, 90), 0.4)
    L.fill(line(pts[10:20], 3), _h(espuma))
    L.glow(x + w * 0.2, yb - h * 0.6, 40, _h(espuma), 0.12)


def prancha(c, x, yb=GY, h=84, cor="#ff7a3a", cor2="#fff0a0", inc=0.18):
    L = c.L
    ang = inc
    top = (x + math.sin(ang) * h, yb - math.cos(ang) * h)
    m = line([(x, yb), top], 12) | ell(top[0], top[1], 6, 9) | ell(x, yb, 6, 4)
    L.paint(m, _h(cor), ld=(-0.8, -0.3), tones=4)
    L.fill(line([(x, yb - 2), (top[0], top[1] + 2)], 2) & m, _h(cor2))
    L.fill(line([(x + 0.4 * (top[0] - x), yb - 0.4 * h), (x + 0.4 * (top[0] - x) + 6, yb - 0.4 * h - 2)], 1), (40, 40, 60))


def palmeira(c, x, yb=GY, h=170, tronco="#8a6a40", folha="#2a8a4a", folha2="#58c068", inc=18, seed=1):
    L = c.L
    rng = np.random.default_rng(seed)
    tx = x + inc
    pts = [(x, yb), (x + inc * 0.35, yb - h * 0.5), (tx, yb - h)]
    L.paint(line(pts, 9), _h(tronco), ld=(-1, 0), tones=3, grain=0.2, seed=seed)
    for k in range(1, 9):
        t = k / 9
        px = x + inc * 0.35 * t * 2 if t < 0.5 else x + inc * 0.35 + (inc * 0.65) * (t - 0.5) * 2
        L.shade_add(line([(px - 5, yb - h * t), (px + 5, yb - h * t + 2)], 1), (30, 20, 10), 0.4)
    for k in range(8):
        a = math.pi * (0.1 + 0.8 * k / 7) + rng.uniform(-0.1, 0.1)
        ln = rng.uniform(46, 70)
        ex = tx + math.cos(a) * ln * (1 if k < 4 else 1) * (-1 if True else 1)
        ex = tx + math.cos(a + math.pi) * ln
        ey = yb - h - math.sin(a) * ln * 0.45 + ln * 0.35
        mid = ((tx + ex) / 2, min(yb - h - ln * 0.35, ey) - 8)
        L.paint(line([(tx, yb - h), mid, (ex, ey)], 6), _h(folha) if k % 2 else _h(folha2), ld=(0, -1), tones=3)
    L.paint(ell(tx - 4, yb - h + 6, 4, 4) | ell(tx + 4, yb - h + 8, 4, 4), (90, 60, 30), ld=(0, -1), tones=3)


def guarda_sol(c, x, yb=GY, h=96, cor="#ff5a4a", cor2="#fff4e0", w=70):
    L = c.L
    L.paint(rect(x - 1, yb - h, x + 1, yb), (200, 190, 170), ld=(-1, 0), tones=3)
    for i in range(6):
        x0 = x - w / 2 + i * w / 6
        L.paint(poly([(x0, yb - h + 14), (x0 + w / 6, yb - h + 14), (x, yb - h - 8)]) | poly([(x0, yb - h + 14), (x0 + w / 6, yb - h + 14), (x0 + w / 12, yb - h + 20)]),
                _h(cor) if i % 2 == 0 else _h(cor2), ld=(-0.3, -1), tones=3)


def quiosque(c, x, yb=GY, w=240, h=170, madeira="#8a5a30", telhado="#d8b050", balcao="#c89050", faixa="#ff5a4a"):
    """Quiosque de praia de palha: pilares, telhado de palha, balcao e placa."""
    L = c.L
    for px in (x - w / 2 + 8, x + w / 2 - 8):
        L.paint(rect(px - 5, yb - h + 20, px + 5, yb), _h(madeira), ld=(-1, 0), tones=3, grain=0.2, seed=int(px))
    L.paint(poly([(x - w / 2 - 14, yb - h + 34), (x, yb - h - 14), (x + w / 2 + 14, yb - h + 34)]), _h(telhado), ld=(-0.4, -1), tones=4, grain=0.5, seed=int(x))
    for k in range(-int(w / 2), int(w / 2), 10):
        L.shade_add(line([(x + k, yb - h + 30), (x + k * 0.3, yb - h - 8)], 1), (80, 50, 10), 0.3)
    L.paint(rect(x - w / 2 + 4, yb - h + 34, x + w / 2 - 4, yb - h + 48), _h(faixa), ld=(0, -1), tones=3)
    for k in range(int(x - w / 2 + 12), int(x + w / 2 - 8), 24):
        L.fill(rect(k, yb - h + 36, k + 11, yb - h + 46), (255, 244, 224))
    L.paint(rect(x - w / 2 + 16, yb - 50, x + w / 2 - 16, yb), _h(balcao), ld=(-0.2, -1), tones=3, grain=0.25, seed=int(x) + 1)
    L.paint(rect(x - w / 2 + 10, yb - 56, x + w / 2 - 10, yb - 48), claro(_h(balcao), 1.2), ld=(0, -1), tones=3)
    for k in range(int(x - w / 2 + 26), int(x + w / 2 - 20), 22):
        L.shade_add(line([(k, yb - 46), (k, yb - 2)], 1), (60, 30, 10), 0.3)
    for ix, col in ((x - 50, "#ff8a2a"), (x + 20, "#e8e030"), (x + 62, "#a0e050")):
        L.paint(rect(ix - 6, yb - 76, ix + 6, yb - 57), _h(col), ld=(-0.8, -0.3), tones=3)
        L.fill(line([(ix + 2, yb - 88), (ix + 2, yb - 76)], 1), (255, 255, 255))
    c.luz(x, yb - h + 56, 90, hx("#ffd890"), 0.3, "PULSO")


def cadeira_praia(c, x, yb=GY, cor="#3a90e0", cor2="#ffffff"):
    L = c.L
    for i in range(4):
        xx = x - 14 + i * 9
        L.paint(poly([(xx, yb - 24), (xx + 9, yb - 24), (xx + 14, yb - 4), (xx + 5, yb - 4)]), _h(cor) if i % 2 == 0 else _h(cor2), ld=(-0.4, -1), tones=3)
    L.paint(poly([(x - 14, yb - 24), (x - 6, yb - 52), (x + 2, yb - 52), (x - 4, yb - 24)]), _h(cor), ld=(-0.8, 0), tones=3)
    L.paint(line([(x - 14, yb - 4), (x - 18, yb)], 2), (150, 120, 90), ld=(-1, 0), tones=2)


def boia(c, x, y, r=14, cor="#ff4a3a"):
    c.L.paint(ell(x, y, r, r) & ~ell(x, y, r * 0.5, r * 0.5), _h(cor), ld=(-0.6, -0.8), tones=4)
    for k in range(4):
        a = k * math.pi / 2 + 0.7
        c.L.fill(ell(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.75, 3, 3), (255, 255, 255))


# ------------------------------------------------------------------------------------------------ laboratorio / escola
def bancada(c, x, yb=GY, w=200, h=48, tampo="#c8d0d8", corpo="#4a5a70"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h + 8, x + w / 2, yb), _h(corpo), ld=(-0.2, -1), tones=3, grain=0.2, seed=int(x))
    for k in range(int(x - w / 2 + 6), int(x + w / 2 - 20), 52):
        L.shade_add(rect(k, yb - h + 14, k + 46, yb - 6), (10, 20, 30), 0.25)
        L.fill(rect(k + 20, yb - h + 22, k + 26, yb - h + 24), (230, 230, 220))
    L.paint(rect(x - w / 2 - 5, yb - h, x + w / 2 + 5, yb - h + 9), _h(tampo), ld=(0, -1), tones=3)
    return yb - h


def frasco(c, x, y, h=16, cor="#7aff9a", forma="balao", luz=True):
    L = c.L
    if forma == "balao":
        L.paint(rect(x - 2, y - h, x + 2, y - h * 0.55), (200, 230, 240), ld=(-1, 0), tones=2)
        L.paint(ell(x, y - h * 0.28, h * 0.32, h * 0.28), _h(cor), ld=(-0.5, -0.8), tones=3)
    else:
        L.paint(rect(x - 3, y - h, x + 3, y), (210, 235, 245), ld=(-1, 0), tones=2)
        L.paint(rect(x - 2, y - h * 0.6, x + 2, y - 1), _h(cor), ld=(-1, 0), tones=3)
    L.glow(x, y - h * 0.3, h * 1.4, _h(cor), 0.35)
    if luz:
        c.luz(x, y - h * 0.3, h * 2.2, _h(cor), 0.18, "PULSO")


def microscopio(c, x, yb, h=40, cor="#3a4a5a"):
    L = c.L
    L.paint(ell(x, yb - 2, 12, 3), _h(cor), ld=(0, -1), tones=3)
    L.paint(line([(x - 8, yb - 4), (x - 6, yb - h * 0.6), (x + 2, yb - h * 0.9)], 4), _h(cor), ld=(-1, 0), tones=3)
    L.paint(line([(x + 2, yb - h * 0.9), (x + 10, yb - h * 0.4)], 5), claro(_h(cor), 1.4), ld=(-1, 0), tones=3)
    L.fill(rect(x + 5, yb - h * 0.3, x + 14, yb - h * 0.3 + 2), (220, 220, 230))


def quadro_negro(c, x0, y0, x1, y1, giz="#e8f0e8", fundo_="#1e3a32", moldura="#8a6a40", formulas=True, seed=1):
    L = c.L
    L.paint(rect(x0 - 5, y0 - 5, x1 + 5, y1 + 5), _h(moldura), ld=(-0.3, -1), tones=3)
    L.paint(rect(x0, y0, x1, y1), _h(fundo_), ld=(-0.3, -1), tones=3, grain=0.25, seed=seed)
    if formulas:
        rng = np.random.default_rng(seed)
        for k in range(4):
            yy = y0 + 14 + k * (y1 - y0 - 20) / 4
            xx = x0 + 10
            for _ in range(int(rng.integers(4, 9))):
                w = rng.uniform(5, 14)
                L.fill(line([(xx, yy), (xx + w, yy + rng.uniform(-3, 3))], 1), _h(giz))
                xx += w + 4
                if xx > x1 - 16:
                    break
        L.fill(ell((x0 + x1) / 2 + 30, y1 - 24, 14, 14) & ~ell((x0 + x1) / 2 + 30, y1 - 24, 13, 13), _h(giz))
    L.fill(rect(x0, y1 + 5, x1, y1 + 7), claro(_h(moldura), 0.8))


def foguete(c, x, yb=GY, h=96, cor="#e8eef6", cor2="#e84a3a"):
    L = c.L
    L.paint(rrect(x - 12, yb - h * 0.8, x + 12, yb - 8, 8), _h(cor), ld=(-0.8, -0.2), tones=4)
    L.paint(poly([(x - 12, yb - h * 0.62), (x, yb - h), (x + 12, yb - h * 0.62)]), _h(cor2), ld=(-0.8, -0.3), tones=3)
    L.paint(poly([(x - 12, yb - 22), (x - 24, yb), (x - 12, yb - 8)]), _h(cor2), ld=(-1, 0), tones=3)
    L.paint(poly([(x + 12, yb - 22), (x + 24, yb), (x + 12, yb - 8)]), escuro(_h(cor2), 0.8), ld=(-1, 0), tones=3)
    L.paint(ell(x, yb - h * 0.5, 6, 6), (90, 200, 240), ld=(-0.5, -0.8), tones=3)
    L.paint(rect(x - 8, yb - 8, x + 8, yb - 2), (70, 70, 80), ld=(0, -1), tones=2)


def periodica(c, x0, y0, x1, y1, seed=2):
    """Tabela de elementos (grade colorida) na parede."""
    L = c.L
    rng = np.random.default_rng(seed)
    L.paint(rect(x0 - 3, y0 - 3, x1 + 3, y1 + 3), (70, 54, 40), ld=(-0.3, -1), tones=3)
    L.fill(rect(x0, y0, x1, y1), (230, 226, 210))
    cols = ["#e8603a", "#e8c03a", "#5ac86a", "#4aa8e0", "#a06ae0", "#e87aa8"]
    nx = int((x1 - x0) / 9); ny = int((y1 - y0) / 9)
    for i in range(nx):
        for j in range(ny):
            if (j < 3 and 2 <= i < nx - 6) or rng.random() < 0.15:
                continue
            L.fill(rect(x0 + i * 9 + 1, y0 + j * 9 + 1, x0 + i * 9 + 8, y0 + j * 9 + 8), _h(cols[int(rng.integers(0, len(cols)))]))


def armario_escolar(c, x, yb, w=60, h=150, cor="#3a6ab0"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), _h(cor), ld=(-0.6, -0.3), tones=4)
    for k in range(3):
        yy = yb - h + 6 + k * (h - 12) / 3
        L.shade_add(rect(x - w / 2 + 4, yy, x + w / 2 - 4, yy + (h - 12) / 3 - 4), (10, 20, 50), 0.28)
        L.fill(rect(x + w / 2 - 12, yy + 14, x + w / 2 - 9, yy + 20), (200, 200, 210))
        for g in range(3):
            L.fill(rect(x - w / 2 + 10 + g * 6, yy + 6, x - w / 2 + 12 + g * 6, yy + 8), (20, 30, 60))


# ------------------------------------------------------------------------------------------------ natal
def arvore_natal(c, x, yb=GY, h=190, cor="#1f6a3a", luz_cores=("#ff4a4a", "#ffe04a", "#4ac8ff", "#ff8aff"), estrela="#ffe86a"):
    L = c.L
    L.paint(rect(x - 6, yb - 14, x + 6, yb), (90, 60, 40), ld=(-1, 0), tones=3)
    tiers = 5
    for i in range(tiers):
        t = i / tiers
        w = h * 0.36 * (1 - t * 0.78)
        yt = yb - 12 - h * (0.78 * (i + 1) / tiers)
        yb2 = yb - 12 - h * 0.78 * i / tiers + 6
        L.paint(poly([(x - w, yb2), (x, yt), (x + w, yb2)]), _h(cor), ld=(-0.5, -0.6), tones=4, grain=0.3, seed=i + 5)
        L.fill(line([(x - w + 4, yb2 - 3), (x + w - 4, yb2 - 3)], 2) & poly([(x - w, yb2), (x, yt), (x + w, yb2)]), (240, 250, 255))
    rng = np.random.default_rng(int(x))
    for k in range(18):
        t = rng.uniform(0.1, 0.9)
        w = h * 0.34 * (1 - t * 0.78) * 0.8
        px = x + rng.uniform(-w, w); py = yb - 14 - h * 0.78 * t + rng.uniform(-6, 6)
        col = _h(luz_cores[k % len(luz_cores)])
        L.fill(ell(px, py, 2, 2), col); L.glow(px, py, 7, col, 0.5)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = 10 if k % 2 == 0 else 4
        pts.append((x + math.cos(a) * rr, yb - 12 - h * 0.8 - 6 + math.sin(a) * rr))
    L.fill(poly(pts), _h(estrela)); L.glow(x, yb - h * 0.82, 28, _h(estrela), 0.8)
    c.ilumina(x, yb - h * 0.55, 60, "#ffd890", 0.35, "PULSO", prof=40, tremor=0.2)


def presente(c, x, yb, w=26, h=22, cor="#d83a3a", fita="#ffe070"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), _h(cor), ld=(-0.6, -0.5), tones=4)
    L.fill(rect(x - 2, yb - h, x + 2, yb), _h(fita)); L.fill(rect(x - w / 2, yb - h / 2 - 2, x + w / 2, yb - h / 2 + 2), _h(fita))
    L.fill(ell(x - 4, yb - h - 3, 4, 3), _h(fita)); L.fill(ell(x + 4, yb - h - 3, 4, 3), _h(fita))


def meia_natal(c, x, y, cor="#d83a3a", punho="#ffffff"):
    L = c.L
    L.paint(poly([(x - 7, y), (x + 7, y), (x + 7, y + 22), (x + 18, y + 30), (x + 14, y + 38), (x - 7, y + 28)]), _h(cor), ld=(-0.5, -0.8), tones=3)
    L.paint(rect(x - 9, y - 6, x + 9, y + 2), _h(punho), ld=(0, -1), tones=3)


def guirlanda(c, x0, x1, y, caida=18, cor="#2a8a4a", luz_cores=("#ff4a4a", "#ffe04a", "#4ac8ff"), n=12):
    L = c.L
    pts = [(x0 + (x1 - x0) * i / 30, y + caida * math.sin(math.pi * i / 30)) for i in range(31)]
    L.paint(line(pts, 5), _h(cor), ld=(0, -1), tones=3)
    for k in range(n):
        px, py = pts[int((k + 0.5) / n * 30)]
        col = _h(luz_cores[k % len(luz_cores)])
        L.fill(ell(px, py + 3, 2, 2), col); L.glow(px, py + 3, 8, col, 0.5)


def boneco_natal(c, x, yb, h=80):
    L = c.L
    L.paint(ell(x, yb - h * 0.2, h * 0.24, h * 0.2), (245, 250, 255), ld=(-0.5, -0.8), tones=4)
    L.paint(ell(x, yb - h * 0.55, h * 0.18, h * 0.16), (245, 250, 255), ld=(-0.5, -0.8), tones=4)
    L.paint(poly([(x - 9, yb - h * 0.68), (x + 9, yb - h * 0.68), (x, yb - h * 0.95)]), (200, 40, 50), ld=(-0.5, -0.8), tones=3)
    L.fill(poly([(x, yb - h * 0.55), (x + 10, yb - h * 0.52), (x, yb - h * 0.5)]), (240, 130, 40))


# ------------------------------------------------------------------------------------------------ espaco / metal
def engrenagem(c, x, y, r=24, cor="#8a94a4", dentes=10, furo=0.4, rot=0.0):
    L = c.L
    pts = []
    for i in range(dentes * 2):
        a = rot + i * math.pi / dentes
        rr = r if (i // 1) % 2 == 0 else r * 0.8
        for da in (-0.5, 0.5):
            aa = a + da * math.pi / dentes * 0.9
            pts.append((x + math.cos(aa) * rr, y + math.sin(aa) * rr))
    m = poly(pts) | ell(x, y, r * 0.84)
    m &= ~ell(x, y, r * furo)
    L.paint(m, _h(cor), ld=(-0.6, -0.8), tones=4, grain=0.15, seed=int(x + y))
    for k in range(4):
        a = rot + k * math.pi / 2
        L.shade_add(line([(x + math.cos(a) * r * furo, y + math.sin(a) * r * furo), (x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78)], 3) & m, (20, 20, 30), 0.35)


def painel_controle(c, x, yb, w=180, h=90, cor="#3a4658", luzes=("#58ff9a", "#ff5a4a", "#ffd04a", "#58d8ff"), tela="#58ff9a"):
    L = c.L
    L.paint(poly([(x - w / 2, yb), (x - w / 2 + 12, yb - h), (x + w / 2 - 12, yb - h), (x + w / 2, yb)]), _h(cor), ld=(-0.2, -1), tones=4, grain=0.2, seed=int(x))
    L.paint(rect(x - w / 2 + 14, yb - h + 8, x + w / 2 - 14, yb - h * 0.5), (14, 22, 30), ld=(0, -1), tones=2)
    rng = np.random.default_rng(int(x))
    px = [(x - w / 2 + 20 + i * 5, yb - h * 0.5 - 6 - float(rng.uniform(2, h * 0.3))) for i in range(int((w - 40) / 5))]
    L.fill(line(px, 1), _h(tela))
    L.glow(x, yb - h * 0.72, w * 0.5, _h(tela), 0.25, ry=h * 0.3)
    c.luz(x, yb - h * 0.72, w * 0.7, _h(tela), 0.25, "PULSO")
    for i in range(10):
        col = _h(luzes[i % len(luzes)])
        L.fill(ell(x - w / 2 + 26 + i * (w - 52) / 9, yb - h * 0.34, 2.4, 2.4), col); L.glow(x - w / 2 + 26 + i * (w - 52) / 9, yb - h * 0.34, 7, col, 0.5)
    for i in range(5):
        L.fill(rect(x - w / 2 + 30 + i * 28, yb - h * 0.2, x - w / 2 + 34 + i * 28, yb - h * 0.1), (200, 205, 215))


def monitor(c, x, y, w=36, h=26, tela="#58d8ff", seed=1):
    L = c.L
    L.paint(rrect(x - w / 2 - 2, y - h / 2 - 2, x + w / 2 + 2, y + h / 2 + 2, 2), (40, 46, 58), ld=(-0.3, -1), tones=3)
    L.fill(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), _h(tela))
    rng = np.random.default_rng(seed)
    for k in range(3):
        L.fill(line([(x - w / 2 + 3, y - h / 2 + 4 + k * 6), (x - w / 2 + 3 + rng.uniform(8, w - 8), y - h / 2 + 4 + k * 6)], 1), (255, 255, 255))
    L.glow(x, y, w * 1.2, _h(tela), 0.35)
    c.luz(x, y, w * 1.6, _h(tela), 0.18, "PULSO")
    L.fill(rect(x - 3, y + h / 2 + 2, x + 3, y + h / 2 + 7), (40, 46, 58))


def tubo_vidro(c, x, y0, y1, w=22, cor="#58ff9a", nivel=0.7):
    """Tubo vertical de vidro com liquido borbulhante (vivo em codigo, aqui so a arte)."""
    L = c.L
    L.paint(rect(x - w / 2 - 3, y1, x + w / 2 + 3, y1 + 6), (70, 76, 90), ld=(0, -1), tones=3)
    L.paint(rect(x - w / 2 - 3, y0 - 6, x + w / 2 + 3, y0), (70, 76, 90), ld=(0, -1), tones=3)
    L.fill(rect(x - w / 2, y0, x + w / 2, y1), (30, 50, 60))
    yl = y1 - (y1 - y0) * nivel
    L.paint_v(rect(x - w / 2, yl, x + w / 2, y1), _h(cor), escuro(_h(cor), 0.5), y0=int(yl), y1=int(y1))
    L.fill(rect(x - w / 2 + 2, y0 + 2, x - w / 2 + 4, y1 - 2), (230, 250, 255))
    L.glow(x, (yl + y1) / 2, w * 2.2, _h(cor), 0.4, ry=(y1 - yl))
    c.luz(x, (yl + y1) / 2, w * 3, _h(cor), 0.3, "PULSO")


def antena(c, x, yb, h=100, cor="#9aa4b4", luz="#ff5a4a"):
    L = c.L
    L.paint(line([(x, yb), (x, yb - h)], 3), _h(cor), ld=(-1, 0), tones=3)
    for k in range(1, 4):
        L.paint(line([(x - 12 + k * 3, yb - h * k / 4), (x + 12 - k * 3, yb - h * k / 4)], 2), _h(cor), ld=(0, -1), tones=3)
    L.fill(ell(x, yb - h - 3, 3, 3), _h(luz)); L.glow(x, yb - h - 3, 12, _h(luz), 0.8)
    c.luz(x, yb - h - 3, 30, _h(luz), 0.4, "PULSO")


def torre_raio(c, x, yb, h=190, cor="#4a5468", bobina="#9ad0ff", base_w=40):
    """Torre de tesla: tronco metalico com aneis e esfera brilhante."""
    L = c.L
    L.paint(poly([(x - base_w / 2, yb), (x - 6, yb - h * 0.75), (x + 6, yb - h * 0.75), (x + base_w / 2, yb)]), _h(cor), ld=(-0.7, -0.2), tones=4, grain=0.2, seed=int(x))
    for k in range(1, 6):
        yy = yb - h * 0.75 * k / 6
        w = base_w / 2 - (base_w / 2 - 6) * (k / 6)
        L.fill(line([(x - w - 3, yy), (x + w + 3, yy)], 2), claro(_h(cor), 1.4))
    L.paint(ell(x, yb - h * 0.82, 14, 5), claro(_h(cor), 1.3), ld=(0, -1), tones=3)
    L.paint(ell(x, yb - h * 0.92, 11, 11), _h(bobina), ld=(-0.5, -0.8), tones=4)
    L.fill(ell(x - 3, yb - h * 0.95, 3, 3), (255, 255, 255))
    L.glow(x, yb - h * 0.92, 48, _h(bobina), 0.7)
    c.ilumina(x, yb - h * 0.92, 60, bobina, 0.6, "PULSO", prof=40, tremor=0.8)


def raio_pintado(c, x, y0, y1, cor="#fff6a8", glow="#9ad0ff", seed=1, w=2, brilho=0.6):
    rng = np.random.default_rng(seed)
    pts = [(x, y0)]
    y = y0
    while y < y1:
        y += rng.uniform(10, 24)
        pts.append((x + rng.uniform(-14, 14) * (1 if len(pts) % 2 else -1), min(y, y1)))
    c.L.fill(line(pts, w + 2), _h(glow))
    c.L.fill(line(pts, w), _h(cor))
    for (px, py) in pts[::2]:
        c.L.glow(px, py, 14, _h(glow), brilho * 0.6)
    return pts


def nuvem_tempestade(c, cx, cy, rw=110, rh=36, cor="#3a3f5a", luz="#9ad0ff", seed=1):
    L = c.L
    rng = np.random.default_rng(seed)
    m = ell(cx, cy, rw, rh * 0.6)
    for _ in range(8):
        m |= ell(cx + rng.uniform(-rw * 0.8, rw * 0.8), cy - rng.uniform(0, rh * 0.6), rw * rng.uniform(0.2, 0.38), rh * rng.uniform(0.4, 0.8))
    L.paint(m, _h(cor), ld=(0.1, -1), tones=5, grain=0.35, seed=seed)
    L.shade_add(m & (pix.YY > cy), (10, 12, 24), 0.35)
    L.glow(cx, cy + rh * 0.3, rw * 0.7, _h(luz), 0.18, ry=rh * 0.6)


# ------------------------------------------------------------------------------------------------ gotico / real / tesouro
def caixao(c, x, yb=GY, w=90, h=36, cor="#3a1a2a", detalhe="#c8a050", tampa_aberta=False):
    L = c.L
    pts = [(x - w * 0.36, yb - h), (x + w * 0.36, yb - h), (x + w / 2, yb - h * 0.5), (x + w * 0.36, yb), (x - w * 0.36, yb), (x - w / 2, yb - h * 0.5)]
    L.paint(poly(pts), _h(cor), ld=(-0.4, -0.9), tones=4, grain=0.2, seed=int(x))
    L.fill(line([(x - w * 0.3, yb - h * 0.72), (x + w * 0.3, yb - h * 0.72)], 1), _h(detalhe))
    L.fill(line([(x, yb - h * 0.9), (x, yb - h * 0.2)], 1), _h(detalhe)); L.fill(line([(x - 8, yb - h * 0.62), (x + 8, yb - h * 0.62)], 1), _h(detalhe))


def morcego(c, x, y, w=22, cor="#120a18"):
    L = c.L
    L.fill(poly([(x, y), (x - w * 0.5, y - w * 0.3), (x - w, y - w * 0.1), (x - w * 0.7, y + w * 0.15), (x - w * 0.4, y + w * 0.05), (x - w * 0.2, y + w * 0.3), (x, y + w * 0.1),
                 (x + w * 0.2, y + w * 0.3), (x + w * 0.4, y + w * 0.05), (x + w * 0.7, y + w * 0.15), (x + w, y - w * 0.1), (x + w * 0.5, y - w * 0.3)]), _h(cor))
    L.fill(poly([(x - 3, y - 2), (x - 2, y - w * 0.35), (x, y - 2)]), _h(cor)); L.fill(poly([(x, y - 2), (x + 2, y - w * 0.35), (x + 3, y - 2)]), _h(cor))


def grade(c, x0, x1, y0, y1, cor="#6a6e7a", passo=14, w=3):
    L = c.L
    for x in range(int(x0), int(x1) + 1, passo):
        L.paint(rect(x, y0, x + w, y1), _h(cor), ld=(-1, 0), tones=3)
    L.paint(rect(x0, y0, x1 + w, y0 + 5), claro(_h(cor), 1.2), ld=(0, -1), tones=3)
    L.paint(rect(x0, y1 - 5, x1 + w, y1), claro(_h(cor), 1.2), ld=(0, -1), tones=3)


def cofres_parede(c, x0, y0, x1, y1, cor="#8a90a0", cols=8, rows=5, seed=1):
    """Parede de cofrinhos numerados (boxes de banco)."""
    L = c.L
    rng = np.random.default_rng(seed)
    cw = (x1 - x0) / cols; ch = (y1 - y0) / rows
    for i in range(cols):
        for j in range(rows):
            xa = x0 + i * cw + 1; ya = y0 + j * ch + 1
            L.paint(rect(xa, ya, xa + cw - 3, ya + ch - 3), _h(cor), ld=(-0.4, -0.8), tones=4, grain=0.15, seed=i * 9 + j)
            L.fill(ell(xa + cw * 0.5 - 1, ya + ch * 0.5 - 1, 2, 2), (230, 200, 90))
            L.fill(rect(xa + 3, ya + 3, xa + 9, ya + 5), (30, 30, 40))
            if rng.random() < 0.12:
                L.fill(rect(xa + cw * 0.3, ya + ch * 0.6, xa + cw * 0.7, ya + ch * 0.8), (200, 60, 50))


def pilha_moedas(c, x, yb, n=6, r=11, cor="#e8b83a", seed=1):
    L = c.L
    rng = np.random.default_rng(seed)
    for i in range(n):
        xx = x + rng.uniform(-2, 2)
        yy = yb - i * 4
        L.paint(ell(xx, yy, r, r * 0.38), _h(cor), ld=(-0.3, -1), tones=3)
        L.fill(line([(xx - r, yy), (xx + r, yy)], 1) & rect(xx - r, yy, xx + r, yy + 2), escuro(_h(cor), 0.65))
    L.fill(ell(x - r * 0.3, yb - (n - 1) * 4 - 1, 2, 1), (255, 250, 200))
    L.glow(x, yb - n * 2, r * 2, _h(cor), 0.25)


def saco_dinheiro(c, x, yb, h=40, cor="#c8a870", simbolo="#3a6a2a"):
    L = c.L
    L.paint(ell(x, yb - h * 0.38, h * 0.42, h * 0.4) | poly([(x - 6, yb - h * 0.7), (x + 6, yb - h * 0.7), (x + 10, yb - h * 0.9), (x - 10, yb - h * 0.9)]), _h(cor), ld=(-0.5, -0.8), tones=4, grain=0.2, seed=int(x))
    L.fill(line([(x - 7, yb - h * 0.72), (x + 7, yb - h * 0.72)], 2), (110, 70, 30))
    L.fill(line([(x - 3, yb - h * 0.42), (x + 3, yb - h * 0.32), (x - 3, yb - h * 0.22), (x + 3, yb - h * 0.12)], 1), _h(simbolo))


def trono_rei(c, x, yb=GY, h=150, w=70, cor="#a02a3a", ouro="#e8b83a"):
    L = c.L
    L.paint(rect(x - w / 2 - 6, yb - 18, x + w / 2 + 6, yb), _h(ouro), ld=(-0.3, -1), tones=3)
    L.paint(poly([(x - w / 2, yb - 18), (x - w / 2 + 4, yb - h), (x - 10, yb - h - 18), (x, yb - h - 8), (x + 10, yb - h - 18), (x + w / 2 - 4, yb - h), (x + w / 2, yb - 18)]), _h(cor), ld=(-0.4, -0.9), tones=4, grain=0.2, seed=int(x))
    L.paint(rect(x - w / 2 + 6, yb - 44, x + w / 2 - 6, yb - 18), claro(_h(cor), 1.15), ld=(0, -1), tones=3)
    for dx in (-w / 2 - 4, w / 2 + 4):
        L.paint(rect(x + dx - 4, yb - 52, x + dx + 4, yb - 18), _h(ouro), ld=(-1, 0), tones=3)
    for k in (-1, 0, 1):
        L.fill(ell(x + k * 14, yb - h * 0.62, 3, 3), (90, 220, 240))
    pts = [(x - 12, yb - h - 18), (x - 12, yb - h - 28), (x - 5, yb - h - 20), (x, yb - h - 32), (x + 5, yb - h - 20), (x + 12, yb - h - 28), (x + 12, yb - h - 18)]
    L.paint(poly(pts), _h(ouro), ld=(-0.4, -0.9), tones=3)


def coroa(c, x, y, w=30, cor="#f0c040", gema="#e84a5a"):
    L = c.L
    L.paint(poly([(x - w / 2, y), (x - w / 2, y - w * 0.5), (x - w / 4, y - w * 0.28), (x, y - w * 0.6), (x + w / 4, y - w * 0.28), (x + w / 2, y - w * 0.5), (x + w / 2, y)]), _h(cor), ld=(-0.4, -0.9), tones=4)
    L.fill(ell(x, y - w * 0.18, 2.5, 2.5), _h(gema))
    L.glow(x, y - w * 0.3, w, _h(cor), 0.25)


def globo_terra(c, x, yb, r=22, cor="#3a7ac0", terra="#58a050", haste="#8a6a40"):
    L = c.L
    L.paint(rect(x - 2, yb - r - 14, x + 2, yb), _h(haste), ld=(-1, 0), tones=3)
    L.paint(ell(x, yb, 12, 3), _h(haste), ld=(0, -1), tones=3)
    cy = yb - r - 20
    L.paint(ell(x, cy, r, r), _h(cor), ld=(-0.6, -0.8), tones=4)
    m = ell(x - 6, cy - 4, r * 0.4, r * 0.3) | ell(x + 8, cy + 6, r * 0.3, r * 0.35)
    L.paint(m & ell(x, cy, r, r), _h(terra), ld=(-0.6, -0.8), tones=3)
    L.fill(ell(x, cy, r + 2, r + 2) & ~ell(x, cy, r, r) & rect(x - r - 3, cy - 1, x + r + 3, cy + 1), _h(haste))


# ------------------------------------------------------------------------------------------------ natureza slime
def vitoria_regia(c, x, y, r=26, cor="#3a9a4a", flor="#ff8ac8"):
    c.L.paint(ell(x, y, r, r * 0.3), _h(cor), ld=(-0.3, -1), tones=4, grain=0.2, seed=int(x))
    c.L.fill(line([(x, y), (x + r * 0.9, y - 2)], 1), escuro(_h(cor), 0.5))
    if flor:
        for k in (-1, 0, 1):
            c.L.fill(poly([(x + k * 5, y - 2), (x + k * 3 - 3, y - 12), (x + k * 3 + 3, y - 12)]), _h(flor))
        c.L.glow(x, y - 8, 12, _h(flor), 0.3)


def cogumelo_gigante(c, x, yb, h=120, cor="#d83a5a", pintas="#fff0f0", haste="#f0e4c8", brilho=None):
    L = c.L
    L.paint(poly([(x - h * 0.1, yb), (x - h * 0.07, yb - h * 0.6), (x + h * 0.07, yb - h * 0.6), (x + h * 0.1, yb)]), _h(haste), ld=(-1, 0), tones=3, grain=0.2, seed=int(x))
    cap = ell(x, yb - h * 0.6, h * 0.42, h * 0.3) & rect(x - h, yb - h * 0.6 - h, x + h, yb - h * 0.6 + 3)
    L.paint(cap, _h(cor), ld=(-0.5, -0.8), tones=4, grain=0.15, seed=int(x) + 3)
    rng = np.random.default_rng(int(x))
    for _ in range(6):
        px = x + rng.uniform(-h * 0.3, h * 0.3); py = yb - h * 0.6 - rng.uniform(4, h * 0.22)
        L.fill(ell(px, py, h * 0.045, h * 0.03) & cap, _h(pintas))
    L.paint(ell(x, yb - h * 0.6 + 4, h * 0.34, h * 0.05), escuro(_h(haste), 0.7), ld=(0, -1), tones=3)
    if brilho:
        L.glow(x, yb - h * 0.6, h * 0.6, _h(brilho), 0.45)
        c.luz(x, yb - h * 0.6, h * 0.8, _h(brilho), 0.3, "PULSO")


def junco(c, x, yb, h=60, cor="#3a7a3a", n=5, seed=1):
    rng = np.random.default_rng(seed)
    for k in range(n):
        xx = x + (k - n / 2) * 4
        hh = h * rng.uniform(0.6, 1.0)
        c.L.paint(line([(xx, yb), (xx + rng.uniform(-5, 5), yb - hh)], 2), _h(cor), ld=(-1, 0), tones=3)
    c.L.paint(ell(x + 2, yb - h * 0.75, 3, 8), (140, 90, 50), ld=(-1, 0), tones=3)


def gota_cristal(c, x, yb, h=60, cor="#58d8ff", seed=1):
    """Cristal azul de caverna (feixe de prismas)."""
    rng = np.random.default_rng(seed)
    for k in range(4):
        w = rng.uniform(6, 12); hh = h * rng.uniform(0.5, 1.0); xx = x + (k - 1.5) * w * 0.9
        c.L.paint(poly([(xx - w / 2, yb), (xx - w / 2 + 1, yb - hh * 0.8), (xx, yb - hh), (xx + w / 2 - 1, yb - hh * 0.8), (xx + w / 2, yb)]), _h(cor), ld=(-0.7, -0.5), tones=4)
    c.L.glow(x, yb - h * 0.5, h * 0.9, _h(cor), 0.35)
    c.luz(x, yb - h * 0.5, h * 1.3, _h(cor), 0.2, "PULSO")
    c.fonte(x, yb - h * 0.5, _h(cor), 0.3, h * 5, prof=40, tremor=0.2)


# ------------------------------------------------------------------------------------------------ doces
LIGA = ("#ff5a8a", "#ffe04a", "#58d8ff", "#8aff7a", "#c07aff", "#ff9a3a")


def pirulito(c, x, yb, h=100, r=18, cores=("#ff5a8a", "#fff4f8")):
    L = c.L
    L.paint(rect(x - 2, yb - h, x + 2, yb), (240, 236, 230), ld=(-1, 0), tones=3)
    cy = yb - h
    L.paint(ell(x, cy, r, r), _h(cores[1]), ld=(-0.5, -0.8), tones=3)
    for k in range(3):
        a0 = k * 2 * math.pi / 3
        pts = [(x, cy)] + [(x + math.cos(a0 + t * math.pi / 3) * r, cy + math.sin(a0 + t * math.pi / 3) * r) for t in np.linspace(0, 1, 7)]
        L.fill(poly(pts) & ell(x, cy, r - 1, r - 1), _h(cores[0]))
    L.fill(ell(x - r * 0.4, cy - r * 0.4, 2, 2), (255, 255, 255))


def cupcake(c, x, yb, w=34, massa="#e8a868", cobertura="#ff8ac0", cereja="#e82a4a"):
    L = c.L
    L.paint(poly([(x - w / 2, yb - w * 0.5), (x + w / 2, yb - w * 0.5), (x + w * 0.36, yb), (x - w * 0.36, yb)]), _h(massa), ld=(-0.5, -0.5), tones=3)
    for k in range(-2, 3):
        L.shade_add(line([(x + k * w * 0.18, yb - w * 0.5), (x + k * w * 0.14, yb)], 1), (80, 40, 20), 0.3)
    L.paint(ell(x, yb - w * 0.55, w * 0.58, w * 0.22) | ell(x, yb - w * 0.8, w * 0.42, w * 0.2) | ell(x, yb - w * 1.0, w * 0.26, w * 0.16), _h(cobertura), ld=(-0.4, -0.9), tones=4)
    L.fill(ell(x, yb - w * 1.18, 3, 3), _h(cereja)); L.fill(ell(x - 1, yb - w * 1.2, 1, 1), (255, 255, 255))


def bolo(c, x, yb, w=70, camadas=3, cores=("#ff8ac0", "#fff0f4", "#9a5a3a"), vela=True):
    L = c.L
    hh = w * 0.22
    for i in range(camadas):
        ww = w * (1 - i * 0.22)
        y1 = yb - i * hh
        L.paint(rect(x - ww / 2, y1 - hh, x + ww / 2, y1), _h(cores[i % len(cores)]), ld=(-0.6, -0.4), tones=4, grain=0.1, seed=i)
        L.paint(ell(x, y1 - hh, ww / 2, hh * 0.28), claro(_h(cores[i % len(cores)]), 1.1), ld=(0, -1), tones=3)
        for k in range(int(-ww / 2 + 5), int(ww / 2 - 4), 11):
            L.fill(ell(x + k, y1 - hh * 0.4, 3, 3), _h(LIGA[(k + i) % len(LIGA)]))
    ytop = yb - camadas * hh
    if vela:
        L.fill(rect(x - 1, ytop - 16, x + 1, ytop - 4), (255, 240, 240)); L.fill(ell(x, ytop - 19, 2, 3), (255, 190, 60))
        L.glow(x, ytop - 19, 14, hx("#ffc060"), 0.6)
        c.luz(x, ytop - 19, 24, hx("#ffc060"), 0.3, "CHAMA")


def algodao_doce(c, x, yb, h=80, cor="#ff9ad8", cor2="#a0e0ff"):
    L = c.L
    L.paint(rect(x - 2, yb - h * 0.5, x + 2, yb), (240, 230, 210), ld=(-1, 0), tones=3)
    cy = yb - h * 0.72
    rng = np.random.default_rng(int(x))
    m = ell(x, cy, h * 0.26, h * 0.26)
    for _ in range(7):
        m |= ell(x + rng.uniform(-h * 0.2, h * 0.2), cy + rng.uniform(-h * 0.2, h * 0.2), h * 0.12, h * 0.12)
    L.paint(m, _h(cor), ld=(-0.4, -0.9), tones=5, grain=0.5, seed=int(x))
    L.shade_add(m & (pix.XX > x + h * 0.1), _h(cor2), 0.3)


def rosquinha(c, x, y, r=16, massa="#d8a060", cob="#ff7ac0", granulado=True):
    L = c.L
    L.paint(ell(x, y, r, r * 0.8) & ~ell(x, y, r * 0.32, r * 0.26), _h(massa), ld=(-0.4, -0.9), tones=4)
    L.paint(ell(x, y - 1, r * 0.92, r * 0.7) & ~ell(x, y - 1, r * 0.36, r * 0.3), _h(cob), ld=(-0.4, -0.9), tones=4)
    if granulado:
        rng = np.random.default_rng(int(x))
        for _ in range(9):
            a = rng.uniform(0, 6.28); rr = rng.uniform(0.5, 0.85) * r
            L.fill(line([(x + math.cos(a) * rr, y - 1 + math.sin(a) * rr * 0.7), (x + math.cos(a) * rr + 2, y - 1 + math.sin(a) * rr * 0.7)], 1), _h(LIGA[int(rng.integers(0, 6))]))


def sorvete(c, x, yb, h=50, bolas=("#ff9ac8", "#fff0c0", "#8ae0c8"), casquinha="#d8a050"):
    L = c.L
    L.paint(poly([(x - 10, yb - h * 0.55), (x + 10, yb - h * 0.55), (x, yb)]), _h(casquinha), ld=(-0.5, -0.7), tones=3)
    for k in range(-1, 2):
        L.shade_add(line([(x + k * 6, yb - h * 0.55), (x, yb)], 1), (100, 60, 20), 0.3)
    for i, col in enumerate(bolas):
        L.paint(ell(x, yb - h * 0.62 - i * 11, 12 - i, 9), _h(col), ld=(-0.5, -0.8), tones=4)


def casa_biscoito(c, x, yb, w=130, h=100, parede="#c08a4a", telhado="#f4f0ec", gl="#ff5a8a"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h * 0.55, x + w / 2, yb), _h(parede), ld=(-0.4, -0.6), tones=4, grain=0.3, seed=int(x))
    L.paint(poly([(x - w / 2 - 10, yb - h * 0.52), (x, yb - h), (x + w / 2 + 10, yb - h * 0.52)]), _h(telhado), ld=(-0.4, -1), tones=4)
    for k in range(-int(w / 2), int(w / 2), 16):
        L.fill(ell(x + k + 4, yb - h * 0.52, 5, 6), _h(telhado))
    L.paint(rect(x - 12, yb - 40, x + 12, yb), (110, 60, 30), ld=(-0.4, -1), tones=3)
    L.fill(ell(x + 6, yb - 20, 2, 2), (250, 220, 80))
    for dx in (-44, 44):
        L.paint(rect(x + dx - 11, yb - 52, x + dx + 11, yb - 28), (255, 230, 140), ld=(-0.3, -1), tones=3)
        L.glow(x + dx, yb - 40, 24, hx("#ffd070"), 0.45)
        L.fill(line([(x + dx - 11, yb - 40), (x + dx + 11, yb - 40)], 1), _h(gl)); L.fill(line([(x + dx, yb - 52), (x + dx, yb - 28)], 1), _h(gl))
    for k, col in zip(range(-3, 4), LIGA * 2):
        L.fill(ell(x + k * 16, yb - h * 0.52 - 12 + abs(k), 3, 3), _h(col))
    c.luz(x, yb - 36, 70, hx("#ffd070"), 0.3, "PULSO")


def vidro_doces(c, x, yb, w=120, h=70, itens=("#ff7ab0", "#ffe05a", "#8ae0d0", "#c08aff"), cor="#f0e0d8"):
    """Vitrine de doces: balcao com tampo de vidro e bandejas."""
    L = c.L
    L.paint(rect(x - w / 2, yb - h * 0.42, x + w / 2, yb), _h(cor), ld=(-0.3, -1), tones=3)
    L.fill(rect(x - w / 2, yb - h, x + w / 2, yb - h * 0.42), (190, 225, 240))
    L.shade_add(rect(x - w / 2, yb - h, x + w / 2, yb - h * 0.42), (255, 255, 255), 0.15)
    for k in range(3):
        yy = yb - h * 0.45 - k * h * 0.17
        L.fill(rect(x - w / 2 + 2, yy, x + w / 2 - 2, yy + 2), (240, 240, 250))
        for i in range(int(w / 16)):
            L.fill(ell(x - w / 2 + 9 + i * 16, yy - 5, 5, 5), _h(itens[(i + k) % len(itens)]))
    L.fill(rect(x - w / 2, yb - h, x - w / 2 + 3, yb - h * 0.42), (150, 120, 100)); L.fill(rect(x + w / 2 - 3, yb - h, x + w / 2, yb - h * 0.42), (150, 120, 100))
    L.fill(rect(x - w / 2, yb - h, x + w / 2, yb - h + 3), (150, 120, 100))


# ------------------------------------------------------------------------------------------------ pisos suaves (camada chao)
def chao_liso(c, topo, base, seed=1, amp=10, rim=None, ruido=0.12, brilho=None, linhas=None, pontos=None, y0=300):
    """Chao exterior de degrade suave (neve, areia, cobertura) com borda irregular, pouco ruido e detalhes opcionais.
    linhas=(cor, n): ondulacoes horizontais; pontos=(cor, n): brilhos/confete; brilho: cor de brilho nas faixas claras."""
    import mundo
    L = c.L
    edge = (y0 + (noise(seed, 18, 3)[0] - 0.5) * amp).astype(np.float32)
    E = edge[None, :].repeat(pix.H, 0)
    m = pix.YY >= E
    L.paint_v(m, _h(topo), _h(base), y0=y0, y1=448)
    nz = noise(seed + 5, 9, 3)
    L.shade_add(m, (255, 255, 255), np.clip((nz - 0.5) * ruido * 2, 0, 1))
    L.shade_add(m, (0, 0, 20), np.clip((0.5 - nz) * ruido * 2, 0, 1))
    rng = np.random.default_rng(seed)
    if linhas:
        for _ in range(linhas[1]):
            x = rng.uniform(0, pix.W); yy = rng.uniform(y0 + 14, 444); w = rng.uniform(20, 70)
            L.shade_add(line([(x, yy), (x + w * 0.5, yy + rng.uniform(-1.5, 1.5)), (x + w, yy)], 1) & m, _h(linhas[0]), 0.35)
    if pontos:
        for _ in range(pontos[1]):
            x = rng.uniform(0, pix.W); yy = rng.uniform(y0 + 10, 446)
            L.fill(rect(int(x), int(yy), int(x) + 1, int(yy)) & m, _h(pontos[0]))
    if rim:
        r = m & (pix.YY < E + 2)
        L.rgb[r] = np.array(_h(rim), np.float32)
    if brilho:
        L.glow(512, y0 + 60, 380, _h(brilho), 0.12, ry=40)
    return m


# ------------------------------------------------------------------------------------------------ casas / construcoes simples
def casinha(c, x, yb, w=90, h=70, parede="#a05a3a", telhado="#f4f8ff", luz="#ffd070", porta="#5a3020", neve=True, chamine=True):
    """Casinha de vila (fundo ou meio): parede, telhado com neve, janela acesa, porta e chamine."""
    L = c.L
    L.paint(rect(x - w / 2, yb - h * 0.62, x + w / 2, yb), _h(parede), ld=(-0.5, -0.5), tones=4, grain=0.25, seed=int(x))
    if chamine:
        L.paint(rect(x + w * 0.2, yb - h * 1.12, x + w * 0.34, yb - h * 0.7), claro(_h(parede), 0.8), ld=(-1, 0), tones=3)
    L.paint(poly([(x - w / 2 - 8, yb - h * 0.58), (x, yb - h), (x + w / 2 + 8, yb - h * 0.58)]), escuro(_h(telhado), 0.5) if not neve else _h(telhado), ld=(-0.4, -1), tones=4)
    L.paint(rect(x - w * 0.12, yb - h * 0.4, x + w * 0.12, yb), _h(porta), ld=(-0.4, -1), tones=3)
    for dx in (-w * 0.3, w * 0.3):
        L.paint(rect(x + dx - 8, yb - h * 0.5, x + dx + 8, yb - h * 0.25), _h(luz), ld=(-0.3, -1), tones=3)
        L.fill(line([(x + dx, yb - h * 0.5), (x + dx, yb - h * 0.25)], 1), escuro(_h(parede), 0.6))
        L.glow(x + dx, yb - h * 0.38, 26, _h(luz), 0.5)
    c.luz(x, yb - h * 0.38, w * 0.9, _h(luz), 0.25, "PULSO")


def treno(c, x, yb, w=110, cor="#c03a3a", ouro="#e8c050"):
    L = c.L
    L.paint(poly([(x - w / 2, yb - 26), (x + w / 2, yb - 26), (x + w / 2 + 10, yb - 44), (x + w / 2 + 6, yb - 24), (x + w / 2 - 6, yb - 6), (x - w / 2 + 6, yb - 6)]), _h(cor), ld=(-0.4, -0.9), tones=4)
    L.fill(line([(x - w / 2 - 6, yb - 2), (x + w / 2 + 12, yb - 2), (x + w / 2 + 14, yb - 14)], 2), _h(ouro))
    for dx in (-30, 30):
        L.fill(line([(x + dx, yb - 6), (x + dx, yb - 2)], 2), _h(ouro))
    for k, col in enumerate(("#3a8a4a", "#e8c050", "#4a8ad8")):
        presente(c, x - 30 + k * 28, yb - 26, 22, 22 - k * 2, col, "#ffffff")


def lareira_natal(c, x, yb=345, w=170, h=140, **kw):
    """Lareira de tijolos com manto vermelho."""
    lareira(c, x, yb, w=w, h=h, cor_luz="#ff8030", pedra="#a05a3a", tipo="BRASA", **kw)
    c.L.paint(rect(x - w / 2 - 10, yb - h - 14, x + w / 2 + 10, yb - h - 4), _h("#6a3a22"), ld=(0, -1), tones=3)


def parede_painel(c, y0=0, y1=345, cor="#4a5468", cor2="#3a4258", w=96, seed=1, rebites="#8a94a8", listra=None):
    """Parede de paineis metalicos aparafusados (estacao, oficina)."""
    L = c.L
    pw = pix.W
    for i, x in enumerate(range(0, pw, w)):
        col = _h(cor) if (i % 2 == 0) else _h(cor2)
        L.paint(rect(x, y0, x + w - 2, y1), col, ld=(-0.3, -0.9), tones=4, grain=0.18, seed=seed + i)
        L.fill(rect(x + w - 2, y0, x + w - 1, y1), escuro(col, 0.45))
        for yy in (y0 + 8, y1 - 10, (y0 + y1) // 2):
            for xx in (x + 6, x + w - 9):
                L.fill(ell(xx, yy, 1.6, 1.6), _h(rebites))
    for yy in range(int(y0) + 70, int(y1), 90):
        L.shade_add(line([(0, yy), (pw, yy)], 2), (0, 0, 10), 0.35)
    if listra:
        L.fill(rect(0, y1 - 40, pw, y1 - 32), _h(listra))
        for xx in range(0, pw, 28):
            L.fill(poly([(xx, y1 - 40), (xx + 12, y1 - 40), (xx + 6, y1 - 32), (xx - 6, y1 - 32)]), (20, 20, 24))


def sol_fonte(c, x=620, y=-40, cor="#fff0c0", forca=0.55, raio=1200):
    """Fonte de luz solar (so metadados): tinge o mascote em cenas diurnas ao ar livre."""
    c.fonte(x, y, _h(cor), forca, raio, prof=80, tremor=0.03, solar=True)


# ------------------------------------------------------------------------------------------------ metal / oficina
def canos(c, pts, w=10, cor="#7a6a5a", junta="#a89a80", vapor=False):
    """Cano (polilinha) com juntas; vapor: registra so a luz tenue."""
    L = c.L
    L.paint(line(pts, w), _h(cor), ld=(-0.5, -1), tones=4, grain=0.15, seed=int(pts[0][0]))
    for (x, y) in pts[1:-1]:
        L.paint(ell(x, y, w * 0.8, w * 0.8), _h(junta), ld=(-0.5, -0.8), tones=3)
    for k, (x, y) in enumerate(pts[:-1]):
        x2, y2 = pts[k + 1]
        for t in (0.25, 0.75):
            xx = x + (x2 - x) * t; yy = y + (y2 - y) * t
            L.fill(ell(xx, yy, w * 0.62, w * 0.62) & ~ell(xx, yy, w * 0.45, w * 0.45), _h(junta))


def sucata(c, x, yb, w=140, h=70, cor="#6a6a74", cor2="#8a5a3a", seed=1):
    """Monte de sucata: poligonos de chapa, pneu e cano."""
    L = c.L
    rng = np.random.default_rng(seed)
    base = poly([(x - w / 2, yb), (x - w * 0.3, yb - h * 0.6), (x - w * 0.1, yb - h), (x + w * 0.15, yb - h * 0.8), (x + w * 0.35, yb - h * 0.45), (x + w / 2, yb)])
    L.paint(base, _h(cor), ld=(-0.5, -0.8), tones=4, grain=0.5, seed=seed)
    for _ in range(7):
        px = x + rng.uniform(-w * 0.35, w * 0.35); py = yb - rng.uniform(4, h * 0.8)
        ww = rng.uniform(10, 24)
        L.paint(poly([(px, py), (px + ww, py - rng.uniform(2, 8)), (px + ww * 0.8, py + rng.uniform(8, 14)), (px - 4, py + 10)]) & base,
                _h(cor2) if rng.random() < 0.4 else claro(_h(cor), 1.2), ld=(-0.5, -0.8), tones=3)
    pr = x + w * 0.22
    L.paint(ell(pr, yb - 12, 12, 12) & ~ell(pr, yb - 12, 5, 5), (30, 30, 34), ld=(-0.6, -0.8), tones=3)


def guindaste(c, x, yb, h=200, braco=150, cor="#c8982a", cabo="#2a2a30"):
    L = c.L
    L.paint(poly([(x - 14, yb), (x - 6, yb - h), (x + 6, yb - h), (x + 14, yb)]), _h(cor), ld=(-0.8, -0.2), tones=4)
    for k in range(1, 6):
        yy = yb - h * k / 6
        L.fill(line([(x - 10 + k, yy), (x + 10 - k, yy + 14)], 1), escuro(_h(cor), 0.5))
    L.paint(line([(x - 10, yb - h + 6), (x + braco, yb - h - 12)], 7), _h(cor), ld=(0, -1), tones=3)
    L.fill(line([(x + braco, yb - h - 12), (x + braco, yb - h * 0.3)], 1), _h(cabo))
    L.paint(poly([(x + braco - 8, yb - h * 0.3), (x + braco + 8, yb - h * 0.3), (x + braco + 4, yb - h * 0.3 + 14), (x + braco - 4, yb - h * 0.3 + 14)]), (90, 90, 100), ld=(0, -1), tones=3)
    L.fill(ell(x - 4, yb - h - 2, 4, 4), (255, 90, 60)); L.glow(x - 4, yb - h - 2, 14, (255, 90, 60), 0.6)


def prensa(c, x, yb, w=90, h=120, cor="#5a6272", luz="#ff8a3a"):
    L = c.L
    L.paint(rect(x - w / 2, yb - 14, x + w / 2, yb), _h(cor), ld=(0, -1), tones=3)
    for dx in (-w / 2 + 8, w / 2 - 8):
        L.paint(rect(x + dx - 6, yb - h, x + dx + 6, yb - 14), _h(cor), ld=(-1, 0), tones=3)
    L.paint(rect(x - w / 2, yb - h - 8, x + w / 2, yb - h + 18), claro(_h(cor), 1.2), ld=(0, -1), tones=3)
    L.paint(rect(x - 8, yb - h + 18, x + 8, yb - 50), (150, 156, 168), ld=(-1, 0), tones=3)
    L.paint(rect(x - 24, yb - 50, x + 24, yb - 38), escuro(_h(cor), 0.8), ld=(0, -1), tones=3)
    L.fill(ell(x + w / 2 - 14, yb - h + 6, 3, 3), _h(luz)); L.glow(x + w / 2 - 14, yb - h + 6, 14, _h(luz), 0.6)
    c.luz(x + w / 2 - 14, yb - h + 6, 30, _h(luz), 0.25, "PULSO")


def balcao_bar(c, x, yb, w=260, h=60, madeira="#6a4a30", tampo="#8a6a48", metal="#8a8a98"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), _h(madeira), ld=(-0.2, -1), tones=4, grain=0.3, seed=int(x))
    for k in range(int(x - w / 2 + 14), int(x + w / 2 - 10), 34):
        L.shade_add(rect(k, yb - h + 8, k + 26, yb - 8), (20, 10, 0), 0.28)
    L.paint(rect(x - w / 2 - 6, yb - h - 8, x + w / 2 + 6, yb - h + 2), _h(tampo), ld=(0, -1), tones=3)
    L.fill(line([(x - w / 2, yb - 8), (x + w / 2, yb - 8)], 3), _h(metal))


def porquinho(c, x, yb, w=70, cor="#ff9ab8", ouro="#e8b83a"):
    """Cofrinho de porquinho."""
    L = c.L
    h = w * 0.62
    L.paint(ell(x, yb - h * 0.55, w * 0.5, h * 0.5), _h(cor), ld=(-0.5, -0.8), tones=4)
    for dx in (-w * 0.28, w * 0.2):
        L.paint(rect(x + dx - 4, yb - h * 0.2, x + dx + 5, yb), escuro(_h(cor), 0.85), ld=(-1, 0), tones=3)
    L.paint(ell(x + w * 0.5, yb - h * 0.55, w * 0.12, h * 0.16), claro(_h(cor), 1.1), ld=(-0.5, -0.8), tones=3)
    L.fill(ell(x + w * 0.48, yb - h * 0.55, 1.2, 1.5), (120, 40, 70)); L.fill(ell(x + w * 0.54, yb - h * 0.55, 1.2, 1.5), (120, 40, 70))
    L.paint(poly([(x + w * 0.25, yb - h * 0.95), (x + w * 0.35, yb - h * 1.15), (x + w * 0.38, yb - h * 0.9)]), escuro(_h(cor), 0.85), ld=(-0.5, -0.8), tones=3)
    L.fill(ell(x + w * 0.3, yb - h * 0.68, 2, 2), (30, 20, 30))
    L.fill(rect(x - w * 0.12, yb - h * 1.04, x + w * 0.1, yb - h * 1.0), (60, 20, 40))       # fenda de moeda
    L.fill(line([(x - w * 0.5, yb - h * 0.6), (x - w * 0.62, yb - h * 0.72)], 2), escuro(_h(cor), 0.8))
    L.paint(ell(x - w * 0.02, yb - h * 1.3, w * 0.1, w * 0.1), _h(ouro), ld=(-0.5, -0.8), tones=3)


def notas(c, x, yb, w=34, h=20, cor="#5ab060"):
    """Maco de cedulas."""
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), _h(cor), ld=(-0.4, -1), tones=3)
    L.fill(rect(x - w / 2, yb - h * 0.55, x + w / 2, yb - h * 0.45), (230, 230, 200))
    L.fill(ell(x, yb - h * 0.5, 3, 3), (230, 240, 200))


def caixa_registradora(c, x, yb, w=46, h=34, cor="#8a6a48"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h * 0.6, x + w / 2, yb), _h(cor), ld=(-0.4, -1), tones=3)
    L.paint(poly([(x - w * 0.4, yb - h * 0.6), (x + w * 0.4, yb - h * 0.6), (x + w * 0.3, yb - h), (x - w * 0.3, yb - h)]), claro(_h(cor), 1.2), ld=(0, -1), tones=3)
    L.fill(rect(x - 10, yb - h * 0.92, x + 10, yb - h * 0.72), (150, 230, 160))
    L.glow(x, yb - h * 0.82, 14, (150, 230, 160), 0.4)
    for k in range(3):
        L.fill(rect(x - 12 + k * 9, yb - h * 0.45, x - 8 + k * 9, yb - h * 0.35), (230, 200, 90))
