"""CASA: santuario / covil aconchegante (rocha azul-petroleo, cristais ciano quentes, tesouro, braseiro, almofadas)."""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from pix import *  # noqa
from props import *  # noqa

YH = 200
PES = (160, 280)


def _cave(L, seed, y0, y1, base, light=(0.2, -1)):
    rng0 = np.random.default_rng(seed)
    rp = np.array(ramp(hx(base), 5), np.float32)
    # rocha facetada: celulas de Voronoi com tom proprio + luz vinda de cima/esquerda
    npts = 150
    px = rng0.uniform(0, W, npts); py = rng0.uniform(0, H, npts)
    seeds = np.ones((H, W), bool)
    seeds[py.astype(int).clip(0, H - 1), px.astype(int).clip(0, W - 1)] = False
    _, (iy, ix) = ndi.distance_transform_edt(seeds, return_indices=True)
    cid = iy * W + ix
    h = (np.sin(cid * 12.9898) * 43758.5453) % 1.0
    lit = 1.0 - (py_c := iy.astype(np.float32)) / H * 0.8 - (ix.astype(np.float32) / W) * 0.25
    t = h * 2.0 + lit * 1.3 + (noise(seed + 1, 4, 2) - 0.5) * 0.9 - 0.4
    idx = np.clip(np.floor(t + (BAYER - 0.5) * 0.7), 0, 4).astype(int)
    edge = (cid != np.roll(cid, 1, 0)) | (cid != np.roll(cid, 1, 1))
    m = rect(0, y0, W - 1, y1)
    img = rp[idx]
    img[edge] = rp[0] * 0.55
    L.rgb[m] = img[m]; L.a[m] = 255; L.solid |= m
    # fissuras
    rng = np.random.default_rng(seed)
    for _ in range(14):
        x = rng.uniform(0, 320); y = rng.uniform(y0, y1 - 20)
        pts = [(x, y)]
        for k in range(5):
            x += rng.uniform(-5, 5); y += rng.uniform(3, 9); pts.append((x, y))
        L.rgb[line(pts, 1) & m] = rp[0] * 0.6


def bg():
    rng = np.random.default_rng(31)
    L = Layer(opaque=True, bg=hx("#0e1a22"))
    _cave(L, 3, 0, YH, "#2a4048")
    top = np.clip(1 - YY / 100.0, 0, 1) ** 1.3
    L.rgb *= (1 - 0.6 * top)[..., None]
    # oculo no teto com luar
    cx, cy = 160, 40
    hole = ell(cx, cy, 34, 24)
    L.paint(ell(cx, cy, 40, 29), hx("#3a5860"), ld=(0, -1), tones=3)
    L.paint_v(hole, hx("#0a1a40"), hx("#2a5a8a"))
    for _ in range(26):
        sx = rng.integers(cx - 30, cx + 30); sy = rng.integers(cy - 20, cy + 20)
        if hole[sy, sx]:
            L.fill(rect(sx, sy, sx, sy), hx("#d8ecff"))
    L.fill(ell(cx - 8, cy - 4, 9), hx("#f4f8ff")); L.shade_add(ell(cx - 5, cy - 6, 7), hx("#a8c0e8"), 0.3)
    L.glow(cx, cy, 46, hx("#8ab8ff"), 0.5)
    L.shaft([(cx - 26, cy + 12), (cx + 26, cy + 12), (cx + 80, 250), (cx - 80, 250)], hx("#8fc0ff"), 0.16, soft=7)
    # estalactites
    for sx in (24, 58, 92, 232, 262, 296):
        h = rng.integers(26, 56); w = rng.integers(10, 18)
        L.paint(poly([(sx - w, 0), (sx + w, 0), (sx + 1, h)]), hx("#2c464e"), ld=(-0.6, -0.5), tones=4, grain=0.3, seed=sx)
    # cristais ciano embutidos
    crystal_cluster(L, 36, 190, 1.7, "#2fc8bc", glow=1.0, seed=1)
    crystal_cluster(L, 288, 188, 1.6, "#2cc0c8", glow=1.0, seed=2)
    crystal(L, 116, 110, 26, "#3cd8c4", glow=0.8, tilt=-0.3)
    crystal(L, 206, 104, 22, "#3cd8c4", glow=0.8, tilt=0.3)
    crystal(L, 224, 120, 14, "#68e4d8", glow=0.6, tilt=0.2)
    # tapecaria com sigilo de dragao (esquerda) e prateleira (direita)
    banner(L, 78, 56, 24, 70, col="#5a2250", trim="#e8b858")
    L.paint(rect(236, 112, 292, 116), hx("#5a3a28"), ld=(0, -1), tones=3)
    for i, c in enumerate(("#e05a5a", "#5ab0e0", "#a05ae0", "#5ae08a")):
        x = 242 + i * 12
        L.paint(rrect(x, 96, x + 8, 112, 3), hx(c), ld=(-0.6, -0.8), tones=4)
        L.fill(rect(x + 2, 94, x + 6, 96), hx("#c8a060"))
        L.glow(x + 4, 104, 10, hx(c), 0.25)
    # musgo/folhas no rodape
    L.paint(rect(0, YH - 6, W, YH), hx("#24383c"), ld=(0, -1), tones=3)
    return L


def chao():
    rng = np.random.default_rng(32)
    L = Layer()
    m = rect(0, YH, W, H)
    wx, wz = floor_coords(YH, scale=1.0)
    wx = wx + 1.3
    n = noise(8, 8, 3)
    rp = np.array(ramp(hx("#38565a"), 5), np.float32)
    cx_, cz_ = np.floor(wx / 3.4).astype(int), np.floor(wz / 3.4).astype(int)
    hsh = (np.sin(cx_ * 127.1 + cz_ * 311.7) * 43758.5453) % 1.0
    tone = hsh * 1.3 + 0.9 + (n - 0.5) * 1.8
    idx = np.clip(np.floor(tone + (BAYER - 0.5) * 0.8), 0, 3).astype(int)
    img = rp[idx]
    fx = (wx / 3.4) % 1.0; fz = (wz / 3.4) % 1.0
    joint = (np.minimum(fx, 1 - fx) < 0.04) | (np.minimum(fz, 1 - fz) < 0.04)
    img[joint] = rp[0] * 0.6
    L.rgb[m] = img[m]; L.a[m] = 255; L.solid |= m
    dist = np.clip(1 - (YY - YH) / 60.0, 0, 1) ** 1.4
    L.rgb = L.rgb * (1 - dist[..., None] * 0.5) + np.array(hx("#1a2c34"), np.float32) * dist[..., None] * 0.5
    # ninho: tapete/pelego redondo
    cy = PES[1] - 10
    nest = ell(160, cy, 112, 29)
    L.paint(nest, hx("#8a2c4a"), ld=(0, -1), tones=4, grain=0.6, seed=4, spread=0.6)
    inner = ell(160, cy, 96, 24)
    L.paint(inner, hx("#a43a58"), ld=(0, -1), tones=4, grain=0.7, seed=5, spread=0.5)
    ring = ell(160, cy, 100, 25) & ~ell(160, cy, 96, 24)
    L.fill(ring, hx("#e0b050"))
    # franjas
    for i in range(48):
        a = i / 48 * 2 * np.pi
        px, py = 160 + np.cos(a) * 112, cy + np.sin(a) * 29
        L.fill(line([(px, py), (px + np.cos(a) * 3, py + np.sin(a) * 3)], 1), hx("#d8a060"))
    # padrao em losango no tapete
    for i in range(10):
        a = i / 10 * 2 * np.pi
        px, py = 160 + np.cos(a) * 74, cy + np.sin(a) * 18
        L.fill(poly([(px, py - 3), (px + 4, py), (px, py + 3), (px - 4, py)]), hx("#e8b860"))
    L.glow(160, cy, 130, hx("#ff9a50"), 0.18, ry=36)
    # moedas espalhadas
    for _ in range(40):
        x = rng.uniform(8, 312); y = rng.uniform(215, 316)
        if nest[int(y), int(x)] and rng.random() < 0.7:
            continue
        L.fill(ell(x, y, 1.8, 1.0), hx("#f0c850"))
        L.fill(rect(int(x), int(y) - 1, int(x), int(y) - 1), hx("#fff0a0"))
    return L


def meio():
    rng = np.random.default_rng(33)
    L = Layer()
    # pilha de tesouro (esquerda)
    coins_pile(L, 52, 254, 50, 40, seed=2)
    # bau aberto
    L.paint(rrect(86, 244, 120, 268, 3), hx("#7a4a2a"), ld=(-0.4, -1), tones=4)
    L.paint(poly([(86, 246), (120, 246), (116, 232), (90, 232)]), hx("#8a5a32"), ld=(-0.3, -1), tones=4)
    L.fill(rect(86, 254, 120, 256), hx("#c89a3a"))
    L.fill(rect(100, 252, 106, 260), hx("#e0b050"))
    coins_pile(L, 103, 245, 15, 9, seed=3)
    L.glow(103, 242, 24, hx("#ffc050"), 0.25)
    # calice e espada
    L.paint(poly([(30, 236), (42, 236), (40, 246), (32, 246)]), hx("#d8a840"), ld=(-0.7, -0.5), tones=4)
    L.fill(rect(35, 246, 37, 252), hx("#b88830"))
    L.fill(line([(60, 216), (72, 190)], 2), hx("#c8d0e0"))
    L.fill(rect(56, 216, 66, 218), hx("#c89a3a"))
    # almofadas (direita)
    def cushion(cx, cy, rw, rh, col, trim="#e8b858"):
        L.paint(ell(cx, cy, rw, rh), hx(col), ld=(-0.5, -1), tones=5, spread=0.9)
        L.fill(line([(cx - rw + 3, cy), (cx + rw - 3, cy)], 1) & ell(cx, cy, rw, rh), hx(trim))
        L.fill(ell(cx, cy - rh + 2, 2.5, 1.5), hx(trim))
        for sx in (-1, 1):
            L.fill(poly([(cx + sx * rw, cy - 1), (cx + sx * (rw + 4), cy + 3), (cx + sx * (rw + 1), cy + 3)]), hx(trim))
    cushion(196, 276, 26, 12, "#7a2a6a")
    cushion(244, 272, 20, 10, "#2a6a7a")
    cushion(200, 262, 14, 7, "#a0384a")
    # braseiro (direita)
    bx, by = 284, 262
    for sx in (-12, 0, 12):
        L.fill(line([(bx + sx * 0.5, by - 16), (bx + sx, by + 8)], 2), hx("#2a2430"))
    L.paint(poly([(bx - 20, by - 18), (bx + 20, by - 18), (bx + 13, by - 2), (bx - 13, by - 2)]), hx("#3a3440"), ld=(-0.6, -1), tones=4)
    L.paint(ell(bx, by - 18, 20, 5), hx("#4a4250"), ld=(-0.6, -1), tones=3)
    L.fill(ell(bx, by - 18, 16, 3.5), hx("#ff6a20"))
    for _ in range(18):
        x = bx + rng.uniform(-14, 14); y = by - 18 + rng.uniform(-2, 2)
        L.fill(rect(int(x), int(y), int(x) + 1, int(y)), hx("#ffd060" if rng.random() < .5 else "#ff9a30"))
    L.fill(poly([(bx - 4, by - 20), (bx, by - 32), (bx + 4, by - 20)]), hx("#ff9a30"))
    L.fill(poly([(bx - 2, by - 20), (bx, by - 27), (bx + 2, by - 20)]), hx("#ffe080"))
    L.glow(bx, by - 22, 54, hx("#ff8a30"), 0.6)
    # cristais lateral
    crystal_cluster(L, 14, 262, 1.0, "#2fc8bc", glow=0.9, seed=5)
    outline(L, 0.32)
    return L


def frente():
    rng = np.random.default_rng(34)
    L = Layer()
    # estalactites grandes desfocadas nos cantos superiores
    L.paint(poly([(-10, -5), (56, -5), (34, 50), (14, 86), (-10, 56)]), hx("#1a2c34"), ld=(0.3, -0.4), tones=4, grain=0.3, seed=1)
    L.paint(poly([(330, -5), (264, -5), (286, 44), (304, 80), (330, 50)]), hx("#1a2c34"), ld=(-0.3, -0.4), tones=4, grain=0.3, seed=2)
    # cristais grandes desfocados embaixo
    crystal(L, 22, 332, 70, "#2fc8bc", glow=1.0, tilt=0.15)
    crystal(L, 54, 336, 44, "#58e0d0", glow=0.8, tilt=-0.1)
    crystal(L, 300, 336, 62, "#2cc0c8", glow=1.0, tilt=-0.15)
    # almofada borrada
    L.paint(ell(318, 330, 40, 22), hx("#7a2a6a"), ld=(-0.5, -1), tones=4)
    # pontos de luz quente
    for _ in range(14):
        x = rng.uniform(0, 320); y = rng.uniform(180, 320)
        L.glow(x, y, rng.uniform(3, 7), hx("#ffa050"), rng.uniform(0.12, 0.3))
    return L


def post():
    return {
        "bg": dict(blur=lambda y: 0.6 + 1.6 * max(0, 1 - y / 130), bloom=0.55, vignette=0.4),
        "chao": dict(blur=lambda y: 1.0 * max(0, 1 - (y - 200) / 36), bloom=0.9),
        "meio": dict(blur=lambda y: 0.0, bloom=0.5),
        "frente": dict(blur=lambda y: 3.6, bloom=0.5),
    }
