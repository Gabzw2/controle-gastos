"""LAZER: pico montanhoso / arena aberta ao por do sol (degrade laranja-magenta-indigo, rochas, estandartes)."""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage as ndi

from pix import *  # noqa
from props import *  # noqa

YH = 206
PES = (160, 280)
SUN = (170, 150)


def _ridge(seed, base, amp, scale, peaks=0):
    n = noise(seed, scale, 3)[0]  # 1D (linha) ja suavizada
    n = (n - n.mean()) / (n.std() + 1e-6)
    x = np.arange(W)
    r = base - amp * (0.5 + 0.5 * n)
    return r.astype(np.float32)


def _mountain(L, seed, base, amp, scale, top, bot, haze, rim=True):
    r = _ridge(seed, base, amp, scale)
    m = YY >= r[None, :].repeat(H, 0)
    m &= YY <= 230
    L.paint_v(m, top, bot, y0=int(r.min()), y1=int(base + 30))
    if rim:
        edge = m & (YY < r[None, :].repeat(H, 0) + 2)
        L.rgb[edge] = L.rgb[edge] * 0.4 + np.array(hx("#ffc080"), np.float32) * 0.6
    # nevoa atmosferica
    k = np.clip((YY - r[None, :]) / 60.0, 0, 1) * 0 + haze
    L.rgb[m] = L.rgb[m] * (1 - haze) + np.array(hx("#f0905a"), np.float32) * haze
    return m


def bg():
    rng = np.random.default_rng(21)
    L = Layer(opaque=True)
    stops = [(0, "#1c1a55"), (50, "#44287a"), (100, "#a43c7e"), (150, "#f0704e"), (190, "#ffb060"), (215, "#ffdc90")]
    t = YY
    col = np.zeros((H, W, 3), np.float32)
    for (y0, c0), (y1, c1) in zip(stops[:-1], stops[1:]):
        k = np.clip((t - y0) / (y1 - y0), 0, 1)
        k = np.clip(np.floor(k * 8 + (BAYER - 0.5) * 0.9 + 0.5) / 8, 0, 1)
        sel = (t >= y0) & (t < y1)
        c = np.array(hx(c0), np.float32) + (np.array(hx(c1), np.float32) - np.array(hx(c0), np.float32)) * k[..., None]
        col = np.where(sel[..., None], c, col)
    col = np.where((t >= stops[-1][0])[..., None], np.array(hx(stops[-1][1]), np.float32), col)
    L.rgb[:] = col
    # estrelas no alto
    for _ in range(40):
        sx = rng.integers(0, W); sy = rng.integers(0, 70)
        if rng.random() < (1 - sy / 70):
            L.fill(rect(sx, sy, sx, sy), hx("#ffe8ff"))
    # sol
    L.glow(SUN[0], SUN[1], 140, hx("#ff8a3a"), 0.38)
    L.glow(SUN[0], SUN[1], 60, hx("#ffd070"), 0.35)
    L.fill(ell(*SUN, 28), hx("#ffe6a0"))
    L.paint(ell(*SUN, 30), hx("#ffe9a0"), ld=(0, -1), tones=3, spread=0.5)
    # faixas escuras de nuvem cruzando o sol
    for (cy, cx, rw, rh) in ((SUN[1] + 6, 150, 60, 3), (SUN[1] - 12, 200, 44, 2)):
        L.fill(ell(cx, cy, rw, rh) & ell(*SUN, 30), hx("#f08a4a"))
    # nuvens em camadas
    for (cx, cy, rw, rh, c) in ((60, 70, 70, 9, "#c0507a"), (250, 90, 80, 10, "#d8607a"), (130, 112, 90, 8, "#f08a6a"), (280, 138, 70, 7, "#ffa070"), (40, 150, 80, 8, "#ff9068"), (220, 168, 90, 6, "#ffc27a")):
        m = ell(cx, cy, rw, rh) | ell(cx - rw * 0.4, cy - rh * 0.5, rw * 0.5, rh * 0.8) | ell(cx + rw * 0.3, cy - rh * 0.4, rw * 0.45, rh * 0.7)
        L.paint(m, hx(c), ld=(0.2, -1), tones=4, grain=0.2, seed=cx)
    # montanhas distantes -> proximas
    _mountain(L, 31, 196, 70, 36, hx("#b05a86"), hx("#d8708a"), 0.45)
    _mountain(L, 32, 205, 60, 28, hx("#7a3a7e"), hx("#a04a82"), 0.28)
    # picos pontudos centrais (silhueta dragao-garra)
    for (px, py, w) in ((56, 120, 54), (264, 108, 60), (210, 138, 38)):
        pk = poly([(px - w, 215), (px - w * 0.1, py + 18), (px + w * 0.05, py), (px + w * 0.2, py + 14), (px + w, 215)])
        L.paint(pk, hx("#5a2f6e"), ld=(0.9, -0.2), tones=4, grain=0.3, seed=px)
        snow = poly([(px - w * 0.18, py + 22), (px + w * 0.05, py), (px + w * 0.2, py + 14), (px + w * 0.05, py + 20), (px - w * 0.04, py + 30)])
        L.fill(snow & pk, hx("#ffc79a"))
        L.glow(px + 3, py + 6, 30, hx("#ff9a60"), 0.3)
    _mountain(L, 33, 214, 40, 22, hx("#42285e"), hx("#2e1f4e"), 0.15)
    # silhuetas de dragoes distantes
    for (bx, by, s) in ((60, 70, 1.0), (84, 82, 0.7), (270, 46, 0.8)):
        L.fill(poly([(bx - 8 * s, by), (bx, by - 3 * s), (bx + 8 * s, by), (bx, by - 1 * s)]), hx("#2a1840"))
    # raios de sol (faixas)
    L.shaft([(SUN[0] - 10, SUN[1]), (SUN[0] + 10, SUN[1]), (SUN[0] + 150, 320), (SUN[0] - 150, 320)], hx("#ffb060"), 0.10, soft=8)
    return L


def chao():
    rng = np.random.default_rng(22)
    L = Layer()
    # borda irregular do platô (rochas no horizonte)
    edge = (YH + (noise(5, 14, 3)[0] - 0.5) * 12).astype(np.float32)
    m = YY >= edge[None, :].repeat(H, 0)
    wx, wz = floor_coords(YH - 4, scale=1.0)
    wx = wx + 2.2
    rp = np.array(ramp(hx("#a8727a"), 5), np.float32)
    # lajes irregulares: grade deformada por ruido
    nzx = noise(6, 9, 2) * 1.2
    cx_, cz_ = np.floor((wx + nzx) / 3.0).astype(int), np.floor((wz + nzx * 0.6) / 3.0).astype(int)
    hsh = (np.sin(cx_ * 127.1 + cz_ * 311.7) * 43758.5453) % 1.0
    tone = hsh * 1.6 + 0.8 + (noise(7, 5, 2) - 0.5) * 1.6
    idx = np.clip(np.floor(tone + (BAYER - 0.5) * 0.8), 0, 4).astype(int)
    img = rp[idx]
    fx = ((wx + nzx) / 3.0) % 1.0; fz = ((wz + nzx * 0.6) / 3.0) % 1.0
    joint = (np.minimum(fx, 1 - fx) < 0.045) | (np.minimum(fz, 1 - fz) < 0.045)
    img[joint] = rp[0] * 0.6
    L.rgb[m] = img[m]; L.a[m] = 255; L.solid |= m
    # luz quente do poente: mais clara no fundo (contra-luz) e fria embaixo
    dist = np.clip(1 - (YY - YH) / 80.0, 0, 1)
    L.rgb = L.rgb * (1 - dist[..., None] * 0.5) + np.array(hx("#ff9a60"), np.float32) * dist[..., None] * 0.5
    # borda do platô com luz de contorno
    top = m & (YY < edge[None, :].repeat(H, 0) + 2)
    L.rgb[top] = np.array(hx("#ffd0a0"), np.float32)
    # anel da arena (circulo gravado) em perspectiva
    cy = PES[1] - 12
    for (rx, ry, w, col, k) in ((112, 28, 2, "#ffb050", 0.7), (98, 24, 1, "#ff6a3a", 0.5), (64, 15, 1, "#ffb050", 0.45)):
        ring = ell(160, cy, rx, ry) & ~ell(160, cy, rx - w, ry - max(1, w * ry / rx))
        L.fill(ring, hx(col))
        lt = ndi.gaussian_filter(ring.astype(np.float32), 3)
        L.light += (lt * k)[..., None] * (np.array(hx(col), np.float32) / 255)
    inner = ell(160, cy, 108, 27)
    L.rgb[inner] = L.rgb[inner] * 0.88 + np.array(hx("#ffb070"), np.float32) * 0.12
    # runas em marcas
    for i in range(12):
        a = i / 12 * 2 * np.pi
        px, py = 160 + np.cos(a) * 86, cy + np.sin(a) * 21
        L.fill(poly([(px, py - 3), (px + 2, py), (px, py + 2), (px - 2, py)]), hx("#ffd890"))
        L.glow(px, py, 9, hx("#ff9a40"), 0.3)
    # rachaduras
    for _ in range(9):
        x = rng.uniform(10, 310); y = rng.uniform(224, 316)
        pts = [(x, y)]
        for k in range(4):
            x += rng.uniform(-6, 7); y += rng.uniform(1, 5); pts.append((x, y))
        L.fill(line(pts, 1), hx("#3a2036"))
    return L


def meio():
    rng = np.random.default_rng(23)
    L = Layer()
    # penhasco esquerdo (massa rochosa) com estandarte alto
    left = poly([(0, 120), (20, 124), (44, 150), (66, 184), (82, 222), (96, 248), (84, 262), (0, 262)])
    L.paint(left, hx("#6a4a62"), ld=(0.8, -0.5), tones=5, grain=0.5, seed=3)
    for k in range(5):
        x = 6 + k * 16; y = 140 + k * 20
        L.shade_add(line([(x, y), (x + 14, y + 20)], 1) & left, hx("#2a1a38"), 0.6)
    # rocha direita
    right = poly([(320, 112), (298, 118), (276, 146), (258, 184), (246, 224), (236, 250), (246, 262), (320, 262)])
    L.paint(right, hx("#6a4a62"), ld=(-0.5, -0.8), tones=5, grain=0.5, seed=4)
    for k in range(5):
        x = 314 - k * 16; y = 134 + k * 20
        L.shade_add(line([(x, y), (x - 14, y + 20)], 1) & right, hx("#2a1a38"), 0.6)
    # estandartes em mastros
    for (px, py, hh, col, fl) in ((24, 126, 70, "#a81e34", 1), (296, 118, 70, "#a81e34", -1)):
        L.paint(rect(px - 1, py - 18, px + 1, py + hh), hx("#4a3220"), ld=(-1, 0), tones=3)
        L.fill(ell(px, py - 19, 3), hx("#e0b050"))
        # galhardete ondulado
        pts = [(px, py - 12), (px + fl * 26, py - 8), (px + fl * 36, py - 2), (px + fl * 26, py + 4), (px + fl * 34, py + 14), (px, py + 18)]
        pen = poly(pts)
        L.paint(pen, hx(col), ld=(-0.2 * fl, -1), tones=4)
        L.fill(rect(px + (1 if fl > 0 else -9) * 1, py - 2, px + (9 if fl > 0 else -1), py - 1), hx("#e0b050"))
        L.fill(poly([(px + fl * 12, py - 7), (px + fl * 20, py), (px + fl * 12, py + 8), (px + fl * 8, py)]), hx("#f0c860"))
        L.glow(px + fl * 20, py, 22, hx("#ff6a30"), 0.22)
    # cristais ambar nas rochas
    crystal(L, 62, 202, 26, "#ffb040", glow=0.9, tilt=0.15)
    crystal(L, 74, 208, 16, "#ff7a30", glow=0.6, tilt=0.2)
    crystal(L, 262, 198, 22, "#ffb040", glow=0.8, tilt=-0.2)
    # arco de pedra em ruina ao fundo direita (acima do chao)
    # tufos de grama nas bordas
    for (gx, gy) in ((100, 264), (216, 262), (28, 270), (292, 268)):
        for k in range(9):
            a = rng.uniform(-0.7, 0.7); h = rng.uniform(8, 16)
            L.fill(line([(gx + k * 2 - 8, gy), (gx + k * 2 - 8 + a * h, gy - h)], 1), hx("#d8c86a" if rng.random() < .5 else "#8aa050"))
    # caveira de dragao (relicario) perto do pe esquerdo
    sk = poly([(104, 270), (110, 256), (126, 250), (140, 256), (136, 268), (122, 272)])
    L.paint(sk, hx("#d8c8a8"), ld=(-0.5, -0.8), tones=4)
    L.fill(poly([(116, 258), (122, 256), (122, 262), (116, 263)]), hx("#2a1830"))
    L.fill(poly([(106, 262), (112, 249), (114, 258)]), hx("#e8dcc0"))  # chifre
    # rochas soltas
    rock(L, 188, 274, 11, 6, "#7a5a70", 5)
    rock(L, 270, 276, 15, 8, "#7a5a70", 6)
    outline(L, 0.3)
    return L


def frente():
    rng = np.random.default_rng(24)
    L = Layer()
    # rochas grandes e desfocadas nos cantos
    L.paint(poly([(-10, 250), (30, 244), (66, 262), (84, 300), (90, 330), (-10, 330)]), hx("#4a2e46"), ld=(0.7, -0.7), tones=4, grain=0.4, seed=7)
    L.paint(poly([(330, 262), (290, 258), (258, 276), (246, 304), (244, 330), (330, 330)]), hx("#4a2e46"), ld=(-0.7, -0.7), tones=4, grain=0.4, seed=8)
    # capim a contra-luz
    for k in range(60):
        gx = rng.uniform(-10, 330); gy = 322
        if 90 < gx < 230:
            continue
        h = rng.uniform(24, 58); a = rng.uniform(-0.45, 0.45)
        L.fill(line([(gx, gy), (gx + a * h * 0.6, gy - h * 0.6), (gx + a * h * 1.2, gy - h)], 2), hx("#c8a84a" if rng.random() < .5 else "#7a9040"))
    # fiapos de luz / poeira dourada (bokeh)
    for _ in range(22):
        x = rng.uniform(0, 320); y = rng.uniform(40, 320)
        L.glow(x, y, rng.uniform(3, 7), hx("#ffc070"), rng.uniform(0.15, 0.35))
    # galhos de topo (silhueta) no canto superior
    L.fill(line([(-5, 12), (40, 22), (80, 14), (110, 30)], 3), hx("#2a1a30"))
    L.fill(line([(325, 8), (290, 20), (262, 12), (236, 28)], 3), hx("#2a1a30"))
    return L


def post():
    return {
        "bg": dict(blur=lambda y: 0.5 + 1.3 * max(0, 1 - y / 140), bloom=1.0, vignette=0.2),
        "chao": dict(blur=lambda y: 0.0, bloom=0.8),
        "meio": dict(blur=lambda y: 0.0, bloom=0.9),
        "frente": dict(blur=lambda y: 3.2, bloom=0.8),
    }
