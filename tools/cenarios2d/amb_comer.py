"""COMER: salao de banquete / taverna epica (madeira quente, lareira, tochas, mesa farta, caldeirao)."""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from pix import *  # noqa
from props import *  # noqa

YH = 198
PES = (160, 280)


def torch_static(L, x, y):
    L.paint(rect(x - 2, y, x + 2, y + 22), hx("#4a3220"), ld=(-1, 0), tones=3)
    L.paint(rect(x - 4, y - 6, x + 4, y + 2), hx("#2a2430"), ld=(-1, -0.3), tones=3)
    L.fill(poly([(x - 4, y - 6), (x, y - 20), (x + 4, y - 6)]), hx("#ff8a30"))
    L.fill(poly([(x - 2, y - 6), (x, y - 14), (x + 2, y - 6)]), hx("#ffd060"))
    L.glow(x, y - 10, 46, hx("#ff8a30"), 0.75)


def bg():
    rng = np.random.default_rng(41)
    L = Layer(opaque=True, bg=hx("#1c120e"))
    # parede de pedra quente (metade baixa) + madeira (alta)
    stone_wall(L, 70, YH, base="#5a4238", course=14, seed=7)
    # tabuas verticais no alto
    m = rect(0, 0, W - 1, 70)
    pl = ((XX // 12) % 2).astype(np.float32)
    rp = np.array(ramp(hx("#5a3a24"), 5), np.float32)
    idx = np.clip(np.floor(1.2 + pl * 0.9 + (noise(9, 6, 2) - 0.5) * 2.0 + (BAYER - 0.5) * 0.6), 0, 4).astype(int)
    img = rp[idx]; img[(XX % 12) < 1] = rp[0] * 0.6
    L.rgb[m] = img[m]; L.a[m] = 255
    # vigas
    for y in (18, 66):
        L.paint(rect(0, y, W, y + 8), hx("#3a2418"), ld=(0, -1), tones=4, grain=0.3, seed=y)
    for x in (30, 290):
        L.paint(rect(x - 6, 0, x + 6, YH), hx("#3a2418"), ld=(-1, 0), tones=4, grain=0.3, seed=x)
    # sombra do teto
    top = np.clip(1 - YY / 70.0, 0, 1) ** 1.2
    L.rgb *= (1 - 0.45 * top)[..., None]
    # lareira central
    fx0, fx1 = 108, 212
    L.paint(rect(fx0 - 10, 96, fx1 + 10, YH), hx("#6a5448"), ld=(-0.2, -1), tones=4, grain=0.3, seed=2)
    L.paint(rect(fx0 - 16, 88, fx1 + 16, 98), hx("#7a6458"), ld=(0, -1), tones=4)
    opening = rect(fx0, 118, fx1, YH) | ell(160, 118, 52, 24)
    L.paint_v(opening, hx("#ff9a30"), hx("#7a1e0c"))
    # chamas estaticas
    for k, (fx, fh) in enumerate(((128, 44), (146, 62), (166, 70), (186, 54), (200, 36))):
        L.fill(poly([(fx - 9, YH - 6), (fx - 2, YH - fh * 0.6), (fx + 1, YH - fh), (fx + 4, YH - fh * 0.6), (fx + 10, YH - 6)]) & opening, hx("#ffb040"))
        L.fill(poly([(fx - 5, YH - 6), (fx, YH - fh * 0.62), (fx + 5, YH - 6)]) & opening, hx("#ffe080"))
    # toras
    L.paint(rrect(120, YH - 12, 200, YH - 2, 4), hx("#4a2e1c"), ld=(0, -1), tones=3)
    L.glow(160, YH - 24, 100, hx("#ff7a20"), 0.55, ry=70)
    # tochas
    torch_static(L, 66, 128); torch_static(L, 254, 128)
    # estandartes
    banner(L, 76, 76, 20, 54, col="#7a1a1e")
    banner(L, 224, 76, 20, 54, col="#7a1a1e")
    # presuntos/ervas pendurados na viga
    for hx_ in (44, 52, 270, 280):
        L.fill(rect(hx_, 26, hx_, 34), hx("#1a1010"))
        L.paint(ell(hx_, 41, 5, 8), hx("#a8502e"), ld=(-0.6, -0.8), tones=4)
    # barris (direita) e estante de canecas (esquerda)
    for (bx, by) in ((296, 176), (278, 182)):
        L.paint(rrect(bx - 13, by - 22, bx + 13, by + 14, 6), hx("#6a4428"), ld=(-0.7, -0.4), tones=4, grain=0.2, seed=bx)
        for yy in (by - 14, by + 6):
            L.fill(rect(bx - 13, yy, bx + 13, yy + 1), hx("#2a2430"))
    L.paint(rect(8, 132, 44, 135), hx("#4a2e1c"), ld=(0, -1), tones=3)
    for i in range(4):
        x = 12 + i * 8
        L.paint(rrect(x, 120, x + 6, 132, 1), hx("#c89a3a"), ld=(-0.8, -0.3), tones=3)
    # rodape
    L.paint(rect(0, YH - 5, W, YH), hx("#3a2418"), ld=(0, -1), tones=3)
    # lustre de roda com velas
    L.fill(rect(160, 0, 160, 26), hx("#1a1010"))
    L.paint(ell(160, 28, 26, 5), hx("#4a3220"), ld=(0, -1), tones=3)
    for k in range(-3, 4):
        candle(L, 160 + k * 8, 28, h=5, w=2, r=20, k=0.5)
    return L


def chao():
    rng = np.random.default_rng(42)
    L = Layer()
    m = rect(0, YH, W, H)
    wx, wz = floor_coords(YH, scale=1.0)
    wx = wx + 0.5
    img = plank_floor_tex(wx, wz, "#9a6232", seed=3, plank=1.9)
    L.rgb[m] = img[m]; L.a[m] = 255; L.solid |= m
    dist = np.clip(1 - (YY - YH) / 60.0, 0, 1) ** 1.4
    L.rgb = L.rgb * (1 - dist[..., None] * 0.5) + np.array(hx("#2a1a12"), np.float32) * dist[..., None] * 0.5
    # tapete retangular em perspectiva
    cy = PES[1]
    t = np.clip((YY - 206) / (322 - 206), 0, 1)
    half = 30 + t * 74
    rug = (YY >= 206) & (np.abs(XX - 160) <= half)
    inner = (YY >= 206) & (np.abs(XX - 160) <= half - 6 - t * 4) & (YY >= 210)
    L.fill(rug & ~inner, hx("#c89a3a"))
    pat = ((np.floor((XX - 160) / (6 + t * 4)) + np.floor(YY / 6)) % 2) == 0
    base = np.array(hx("#8a1e2a"), np.float32)
    L.rgb[inner] = base
    L.rgb[inner & pat] = np.array(hx("#9a2632"), np.float32)
    L.a[rug] = 255
    L.solid |= rug
    L.rgb[rug] = L.rgb[rug] * 0.95
    # luz da lareira (gradiente quente)
    L.light += (np.exp(-(((XX - 160) / 150) ** 2 + ((YY - 230) / 80) ** 2) * 1.5) * 0.16)[..., None] * (np.array(hx("#ff8a30"), np.float32) / 255)
    # migalhas / ossos
    for _ in range(10):
        x = rng.uniform(10, 310); y = rng.uniform(220, 316)
        L.fill(ell(x, y, 2.2, 1.2), hx("#e8dcc0"))
    return L


def meio():
    rng = np.random.default_rng(43)
    L = Layer()
    # mesa de banquete (esquerda), em perspectiva
    tx0, tx1, ty0, ty1 = -6, 112, 216, 258
    top = poly([(tx0 + 10, ty0), (tx1 - 12, ty0), (tx1 + 6, ty1), (tx0 - 14, ty1)])
    L.paint(poly([(tx0 - 14, ty1), (tx1 + 6, ty1), (tx1 + 6, ty1 + 14), (tx0 - 14, ty1 + 14)]), hx("#4a2e1c"), ld=(-0.2, -1), tones=3)
    for lx in (tx0 - 4, tx1 - 8):
        L.paint(rect(lx, ty1 + 14, lx + 8, ty1 + 40), hx("#3a2418"), ld=(-1, 0), tones=3)
    L.paint(top, hx("#8a5a34"), ld=(-0.2, -1), tones=3, grain=0.25, seed=5)
    # toalha vermelha
    cloth = poly([(tx0 + 22, ty0 + 1), (tx1 - 24, ty0 + 1), (tx1 - 8, ty1 - 2), (tx0 - 2, ty1 - 2)])
    L.paint(cloth, hx("#a8283a"), ld=(-0.1, -1), tones=3)
    L.fill(poly([(tx0 - 2, ty1 - 2), (tx1 - 8, ty1 - 2), (tx1 - 8, ty1 + 4), (tx0 - 4, ty1 + 4)]), hx("#8a1e2e"))
    # assado grande
    L.paint(ell(52, 232, 22, 11), hx("#d8d0c0"), ld=(-0.4, -1), tones=3)  # travessa
    L.paint(ell(52, 228, 17, 9), hx("#b8602a"), ld=(-0.5, -1), tones=5, grain=0.4, seed=2)
    L.fill(ell(44, 225, 4, 2), hx("#e89a50"))
    L.fill(line([(64, 232), (76, 238)], 3), hx("#e8dcc0"))  # osso
    L.fill(ell(78, 239, 3), hx("#f0e6cc"))
    # paes
    L.paint(ell(16, 238, 9, 5), hx("#c8883a"), ld=(-0.5, -1), tones=4)
    L.paint(ell(28, 244, 8, 4), hx("#d89a48"), ld=(-0.5, -1), tones=4)
    # frutas
    for (x, y, c) in ((88, 232, "#d83a3a"), (95, 236, "#e8a030"), (84, 238, "#7ac040")):
        L.paint(ell(x, y, 4), hx(c), ld=(-0.6, -0.8), tones=4)
    # velas e canecas na mesa
    candle(L, 6, 230, h=8, w=3, r=26, k=0.5)
    for (x, y) in ((96, 224), (104, 232)):
        L.paint(rrect(x - 4, y - 9, x + 4, y, 2), hx("#c89a3a"), ld=(-0.8, -0.3), tones=4)
        L.fill(ell(x, y - 9, 4, 1.5), hx("#f0e0a0"))
        L.fill(line([(x + 4, y - 7), (x + 8, y - 5), (x + 4, y - 2)], 1), hx("#c89a3a"))
    L.glow(52, 226, 40, hx("#ffa850"), 0.3)
    # caldeirao (direita) sobre fogo
    cx, cy = 270, 262
    for k, ang in enumerate((-0.4, 0.0, 0.4)):
        L.paint(line([(cx - 16 + k * 16, cy + 10), (cx - 6 + k * 6 + ang * 8, cy + 2)], 3), hx("#5a3a22"), ld=(0, -1), tones=3)
    L.fill(poly([(cx - 16, cy + 8), (cx - 8, cy - 8), (cx, cy + 6), (cx + 8, cy - 10), (cx + 16, cy + 8)]), hx("#ff8a30"))
    L.fill(poly([(cx - 8, cy + 8), (cx, cy - 2), (cx + 8, cy + 8)]), hx("#ffe080"))
    L.paint(ell(cx, cy - 16, 27, 18), hx("#4a4658"), ld=(-0.6, -0.8), tones=5, spread=0.9)
    L.paint(ell(cx, cy - 33, 25, 6), hx("#4a4658"), ld=(-0.4, -1), tones=3)
    L.fill(ell(cx, cy - 33, 22, 4), hx("#7ac848"))
    for _ in range(8):
        L.fill(ell(cx + rng.uniform(-16, 16), cy - 33 + rng.uniform(-2, 2), 2, 1), hx("#b8f080"))
    L.fill(rect(cx - 27, cy - 20, cx - 23, cy - 16), hx("#34303c"))
    L.glow(cx, cy - 33, 46, hx("#90e060"), 0.3)
    L.glow(cx, cy + 4, 50, hx("#ff8a30"), 0.55)
    # canecas e barril ao lado
    for (x, y) in ((228, 270), (240, 274)):
        L.paint(rrect(x - 6, y - 12, x + 6, y, 3), hx("#a87a38"), ld=(-0.8, -0.3), tones=4)
        L.fill(ell(x, y - 12, 6, 2), hx("#f4e8b0"))
        L.fill(line([(x + 6, y - 9), (x + 11, y - 6), (x + 6, y - 2)], 2), hx("#a87a38"))
    outline(L, 0.32)
    return L


def frente():
    rng = np.random.default_rng(44)
    L = Layer()
    # ganchos com linguicas/presuntos no alto
    for (x, y, k) in ((20, 0, 1), (300, 0, 1)):
        L.fill(rect(x, 0, x + 1, 44), hx("#1a1010"))
        L.paint(ell(x, 70, 14, 26), hx("#a0502c"), ld=(-0.6, -0.8), tones=4)
    # borda de mesa embaixo (madeira) + canecas grandes
    L.paint(poly([(-10, 290), (110, 296), (130, 332), (-10, 332)]), hx("#5a3820"), ld=(-0.2, -1), tones=4, grain=0.3, seed=3)
    L.paint(rrect(2, 258, 38, 304, 8), hx("#c8982e"), ld=(-0.8, -0.3), tones=5)
    L.fill(ell(20, 258, 18, 5), hx("#f4e8b0"))
    L.paint(poly([(330, 296), (230, 304), (220, 332), (330, 332)]), hx("#5a3820"), ld=(0.2, -1), tones=4, grain=0.3, seed=4)
    L.paint(ell(296, 300, 24, 16), hx("#d8d0c0"), ld=(-0.4, -1), tones=3)
    L.paint(ell(296, 296, 18, 10), hx("#d8903a"), ld=(-0.5, -1), tones=4)
    for _ in range(18):
        x = rng.uniform(0, 320); y = rng.uniform(190, 320)
        L.glow(x, y, rng.uniform(3, 7), hx("#ffaa55"), rng.uniform(0.12, 0.3))
    return L


def post():
    return {
        "bg": dict(blur=lambda y: 0.5 + 1.5 * max(0, 1 - y / 130), bloom=0.8, vignette=0.4),
        "chao": dict(blur=lambda y: 0.0, bloom=0.7),
        "meio": dict(blur=lambda y: 0.0, bloom=0.8),
        "frente": dict(blur=lambda y: 3.4, bloom=0.7),
    }
