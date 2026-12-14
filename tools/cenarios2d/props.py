"""Props reutilizaveis (livros, velas, cristais, pedras...) para os cenarios."""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import Layer, ell, hx, lerp, line, noise, poly, ramp, rect, rrect

BOOK_COLS = ["#7a2a3a", "#2c5a6e", "#8a6a2a", "#3a3a7a", "#2f6a4a", "#6a2f6a", "#a04a2a", "#4a4a5a", "#c0902a", "#244a7a"]


def book_rows(lay: Layer, x0, y0, x1, y1, rows, rng, shelf="#4a2e1c", light=(-0.4, -0.9), gap_prob=0.08):
    """Estante com fileiras de livros (cada livro: retangulo sombreado + faixa dourada)."""
    rh = (y1 - y0) / rows
    lay.paint(rect(x0, y0, x1, y1), hx("#1a1220"), ld=light, tones=3)
    for r in range(rows):
        ytop = y0 + r * rh
        ybot = ytop + rh - 3
        x = x0 + 2
        while x < x1 - 3:
            if rng.random() < gap_prob:
                x += int(rng.integers(3, 7)); continue
            bw = int(rng.integers(3, 7)); bh = int((rh - 6) * rng.uniform(0.62, 1.0))
            if x + bw > x1 - 2: break
            col = hx(BOOK_COLS[int(rng.integers(0, len(BOOK_COLS)))])
            m = rect(x, int(ybot - bh), x + bw - 1, int(ybot))
            lay.paint(m, col, ld=(-0.9, -0.2), tones=3)
            # faixa dourada / lombada
            if rng.random() < 0.6:
                yb = int(ybot - bh * rng.uniform(0.3, 0.7))
                lay.fill(rect(x, yb, x + bw - 1, yb), hx("#e0b050"))
            x += bw
        # tabua da prateleira
        lay.paint(rect(x0, int(ybot) + 1, x1, int(ybot) + 3), hx(shelf), ld=(0, -1), tones=3)
    # moldura
    lay.paint(rect(x0 - 3, y0 - 3, x0, y1 + 3), hx(shelf), ld=(-1, 0), tones=3)
    lay.paint(rect(x1, y0 - 3, x1 + 3, y1 + 3), hx(shelf), ld=(-1, 0), tones=3)
    lay.paint(rect(x0 - 3, y0 - 4, x1 + 3, y0 - 1), hx(shelf), ld=(0, -1), tones=3)


def candle(lay: Layer, x, y, h=10, w=3, col="#e9dcc0", glow=True, k=0.9, r=22):
    """Vela com chama estatica (a chama animada vem do codigo do app)."""
    lay.paint(rect(x - w // 2, y - h, x + w // 2, y), hx(col), ld=(-1, -0.2), tones=3)
    fl = poly([(x, y - h - 6), (x + 2, y - h - 2), (x, y - h), (x - 2, y - h - 2)])
    lay.fill(fl, hx("#ffd070"))
    lay.fill(poly([(x, y - h - 4), (x + 1, y - h - 2), (x, y - h - 1), (x - 1, y - h - 2)]), hx("#fff6d0"))
    if glow:
        lay.glow(x, y - h - 3, r, hx("#ffa850"), k)


def candelabra(lay: Layer, x, y_base, h=60, arms=3, gold="#c89a3a"):
    lay.paint(rect(x - 1, y_base - h, x + 1, y_base), hx(gold), ld=(-1, 0), tones=3)
    lay.paint(ell(x, y_base, 7, 3), hx(gold), ld=(-0.5, -1), tones=3)
    for i in range(arms):
        t = (i - (arms - 1) / 2)
        ax = int(x + t * 9)
        ay = y_base - h + abs(int(t * 4))
        lay.paint(line([(x, y_base - h + 6), (ax, ay)], 1), hx(gold), ld=(-1, 0), tones=3)
        candle(lay, ax, ay, h=6, w=3, r=26)


def crystal(lay: Layer, x, y, h, col="#4fe6e6", w=None, glow=0.9, tilt=0.0, r=None, facets=True):
    """Cristal facetado (hexagono alongado) com base em (x,y)."""
    w = w or max(5, int(h * 0.33))
    tx = x + tilt * h
    pts = [(x - w / 2, y), (x - w * 0.55 + tilt * h * 0.4, y - h * 0.62), (tx, y - h), (x + w * 0.55 + tilt * h * 0.4, y - h * 0.62), (x + w / 2, y)]
    base = hx(col)
    lay.paint(poly(pts), base, ld=(-0.8, -0.5), tones=4)
    if facets:
        left = poly([(x - w / 2, y), (x - w * 0.55 + tilt * h * 0.4, y - h * 0.62), (tx, y - h), (tx - 1, y - h * 0.3)])
        lay.shade_add(left, (255, 255, 255), 0.16)
        right = poly([(tx, y - h), (x + w * 0.55 + tilt * h * 0.4, y - h * 0.62), (x + w / 2, y), (tx + 2, y - h * 0.35)])
        lay.shade_add(right, (10, 30, 70), 0.30)
        lay.fill(line([(tx, y - h + 1), (tx - 1, y - h * 0.3)], 1), lerp(base, (255, 255, 255), 0.75))
    if glow:
        lay.glow(x + tilt * h * 0.5, y - h * 0.5, r or h * 1.2, base, glow * 0.5)


def crystal_cluster(lay: Layer, x, y, scale=1.0, col="#4fe6e6", glow=0.9, seed=0):
    rng = np.random.default_rng(seed)
    specs = [(-9, 0, 24, -0.25), (0, 2, 36, 0.0), (9, 0, 28, 0.22), (-4, 3, 16, -0.1), (14, 2, 14, 0.3)]
    for dx, dy, hh, tl in specs:
        crystal(lay, x + dx * scale, y + dy * scale, hh * scale, col, tilt=tl, glow=glow * 0.6, r=hh * scale * 1.4)


def coins_pile(lay: Layer, x, y, rw, rh, seed=0):
    """Pilha de ouro/gemas (monte elipsoidal com moedas e brilhos)."""
    rng = np.random.default_rng(seed)
    m = ell(x, y, rw, rh) & (pix.YY <= y + rh * 0.4)
    m2 = poly([(x - rw, y + rh * 0.3), (x - rw * 0.5, y - rh * 0.8), (x, y - rh), (x + rw * 0.55, y - rh * 0.7), (x + rw, y + rh * 0.3)]) | m
    lay.paint(m2, hx("#c8902a"), ld=(-0.5, -1), tones=4, grain=0.35, seed=seed)
    # moedas
    for _ in range(int(rw * rh * 0.05)):
        px = x + rng.uniform(-rw * 0.85, rw * 0.85)
        py = y + rng.uniform(-rh * 0.9, rh * 0.25)
        if not m2[int(py), int(px)]:
            continue
        lay.fill(ell(px, py, 2.4, 1.6), hx("#f4cf58" if rng.random() < 0.6 else "#b87820"))
        lay.fill(rect(int(px) - 1, int(py), int(px), int(py)), hx("#fff0a0"))
    # gemas
    for col in ("#e03a5a", "#3ad0e0", "#7a5af0", "#4ae08a"):
        px = x + rng.uniform(-rw * 0.6, rw * 0.6); py = y + rng.uniform(-rh * 0.8, 0)
        lay.fill(poly([(px, py - 3), (px + 3, py), (px, py + 3), (px - 3, py)]), hx(col))
        lay.fill(rect(int(px), int(py) - 1, int(px), int(py) - 1), (255, 255, 255))
        lay.glow(px, py, 8, hx(col), 0.3)
    lay.glow(x, y - rh * 0.5, rw * 1.1, hx("#ffb040"), 0.14)


def rock(lay: Layer, cx, cy, rw, rh, col="#6a5a66", seed=0, light=(-0.6, -0.8)):
    rng = np.random.default_rng(seed)
    n = 9
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        k = rng.uniform(0.78, 1.05)
        pts.append((cx + math.cos(a) * rw * k, cy + math.sin(a) * rh * k))
    m = poly(pts)
    lay.paint(m, hx(col), ld=light, tones=4, grain=0.5, seed=seed)
    return m


def banner(lay: Layer, x, y, w, h, col="#8a1e2e", trim="#e0b050"):
    """Estandarte pendurado (ponta em V) com emblema de dragao estilizado."""
    m = poly([(x, y), (x + w, y), (x + w, y + h), (x + w / 2, y + h - w * 0.35), (x, y + h)])
    lay.paint(m, hx(col), ld=(-0.9, -0.2), tones=4)
    lay.fill(rect(x - 2, y - 3, x + w + 2, y), hx("#7a5a2a"))
    lay.fill(rect(x + 2, y + 3, x + w - 3, y + 4), hx(trim))
    cx = x + w / 2; cy = y + h * 0.42
    # emblema: cabeca de dragao (chifres + focinho)
    em = poly([(cx - w * .28, cy - w * .30), (cx - w * .12, cy - w * .08), (cx, cy - w * .12), (cx + w * .12, cy - w * .08), (cx + w * .28, cy - w * .30),
               (cx + w * .22, cy + w * .02), (cx + w * .10, cy + w * .26), (cx, cy + w * .34), (cx - w * .10, cy + w * .26), (cx - w * .22, cy + w * .02)])
    lay.fill(em, hx(trim))
    lay.fill(rect(int(cx - w * .12), int(cy - 1), int(cx - w * .05), int(cy)), hx(col))
    lay.fill(rect(int(cx + w * .05), int(cy - 1), int(cx + w * .12), int(cy)), hx(col))
    return m


def stone_wall(lay: Layer, y0, y1, base="#3b4066", course=13, seed=0, x0=0, x1=None, joint=0.55):
    """Parede de blocos de pedra com juntas escalonadas."""
    x1 = pix.W if x1 is None else x1
    rng = np.random.default_rng(seed)
    nz = noise(seed, 9, 3)
    m = rect(x0, y0, x1 - 1, y1)
    cols = ramp(hx(base), 5)
    rp = np.array(cols, np.float32)
    row = ((pix.YY - y0) // course).astype(int)
    off = (row * 17 + (row * row) * 5) % 41
    bw = 26
    colidx = ((pix.XX + off) // bw).astype(int)
    fx = (pix.XX + off) % bw
    fy = (pix.YY - y0) % course
    mortar = (fy < 1) | (fx < 1)
    tone = (nz * 2.2 + (np.sin(row * 12.9 + colidx * 78.2) * 0.5 + 0.5) * 1.1).astype(np.float32)
    idx = np.clip(np.floor(tone + 0.25 + (pix.BAYER - 0.5) * 0.8), 1, 3).astype(int)
    img = rp[idx]
    # bisel: lado superior/esquerdo de cada bloco mais claro
    bevel = ((fy == 1) | (fx == 1)) & ~mortar
    img[bevel] = rp[np.minimum(idx[bevel] + 1, 4)]
    img[mortar] = rp[0] * 0.7
    lay.rgb[m] = img[m]; lay.a[m] = 255; lay.solid |= m


def plank_floor_tex(wx, wz, base="#6a4428", seed=0, plank=1.0):
    """Cor RGB (H,W,3) de piso de tabuas, dado coords de mundo."""
    rp = np.array(ramp(hx(base), 5), np.float32)
    row = np.floor(wx / plank).astype(int)
    fz = wz % 3.0
    seg = np.floor(wz / 3.0 + (row * 0.37)).astype(int)
    h = (np.sin(row * 91.7 + seg * 13.3) * 43758.5453) % 1.0
    nz = noise(seed, 5, 2)
    tone = h * 1.6 + 1.0 + (nz - 0.5) * 1.4
    idx = np.clip(np.floor(tone + (pix.BAYER - 0.5) * 0.7), 0, 4).astype(int)
    img = rp[idx]
    gap = (np.abs((wx / plank) - np.round(wx / plank)) < 0.03 * 1.0)
    img[gap] = rp[0] * 0.55
    return img
