"""Props novos dos temas pato_* (agente cenas_patos).  Convencao do kit: f(c, x, yb, ...) com c = Ctx; cores em hex."""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rrect
from kit import GY, hexa
import ceus, arq, chaos
from props_base import claro, escuro, mesa, lanterna_papel
from props import rock
from mundo import YH


def rect(x0, y0, x1, y1):
    return pix.rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def P(c, m, cor, ld=(-0.4, -0.9), tones=4, grain=0.0, seed=0, spread=1.0):
    c.L.paint(m, hexa(cor), ld=ld, tones=tones, grain=grain, seed=abs(int(seed)), spread=spread)


def F(c, m, cor):
    c.L.fill(m, hexa(cor))


# ================================================================================================ NAUTICO
def mastro(c, x, y0, yb, w=10, cor="#5a3c28", ninho=False):
    P(c, poly([(x - w / 2, yb), (x - w / 2 + 1, y0), (x + w / 2 - 1, y0), (x + w / 2, yb)]), cor, ld=(-1, 0), tones=4, grain=0.3, seed=x)
    for yy in range(int(y0 + 16), int(yb) - 10, 64):
        F(c, rect(x - w / 2 - 1, yy, x + w / 2 + 1, yy + 2), "#2a2a30")
    if ninho:
        P(c, poly([(x - 14, y0 + 8), (x + 14, y0 + 8), (x + 10, y0 + 24), (x - 10, y0 + 24)]), cor, ld=(0, -1), tones=3, grain=0.3, seed=3)
        F(c, rect(x - 15, y0 + 6, x + 15, y0 + 9), "#3a2616")


def vela(c, x, y0, y1, w, cor="#e8dcc0", bojo=12, seed=0, verga="#4a3022", emblema=None):
    n = 28
    top = [(x - w / 2 + i * w / n, y0) for i in range(n + 1)]
    bot = [(x + w / 2 - i * w / n, y1 - bojo * math.sin(math.pi * i / n)) for i in range(n + 1)]
    bul = [(x + w / 2 + 4 * math.sin(math.pi * k / 6), y0 + (y1 - y0) * k / 6) for k in range(1, 6)]
    bul2 = [(x - w / 2 - 4 * math.sin(math.pi * k / 6), y0 + (y1 - y0) * (5 - k + 1) / 6) for k in range(1, 6)]
    m = poly(top + bul + bot + bul2)
    P(c, m, cor, ld=(-0.5, -0.4), tones=4, grain=0.35, seed=seed)
    for k in range(1, 5):
        yy = y0 + (y1 - y0) * k / 5
        c.L.shade_add(line([(x - w / 2, yy), (x + w / 2, yy + 3)], 1) & m, (60, 40, 30), 0.3)
    P(c, rect(x - w / 2 - 6, y0 - 3, x + w / 2 + 6, y0 + 2), verga, ld=(0, -1), tones=3)
    if emblema == "caveira":
        cx, cy = x, (y0 + y1) / 2 - 4
        F(c, ell(cx, cy, 13, 12), "#2a2630"); F(c, rect(cx - 6, cy + 8, cx + 6, cy + 17), "#2a2630")
        F(c, ell(cx - 5, cy - 1, 3, 3.5), cor); F(c, ell(cx + 5, cy - 1, 3, 3.5), cor); F(c, rect(cx - 1, cy + 4, cx + 1, cy + 6), cor)
        F(c, line([(cx - 20, cy + 22), (cx + 20, cy - 12)], 3), "#2a2630"); F(c, line([(cx - 20, cy - 12), (cx + 20, cy + 22)], 3), "#2a2630")
    elif emblema == "sol":
        cx, cy = x, (y0 + y1) / 2
        F(c, ell(cx, cy, 14, 14), "#e8a02a")
        for k in range(12):
            a = k * math.pi / 6
            F(c, line([(cx + math.cos(a) * 17, cy + math.sin(a) * 17), (cx + math.cos(a) * 24, cy + math.sin(a) * 24)], 2), "#e8a02a")
    elif emblema == "chama":
        cx, cy = x, (y0 + y1) / 2
        F(c, poly([(cx - 14, cy + 16), (cx - 10, cy - 4), (cx - 3, cy + 4), (cx, cy - 22), (cx + 6, cy), (cx + 13, cy - 8), (cx + 15, cy + 16)]), "#e0501c")
        F(c, poly([(cx - 7, cy + 16), (cx, cy - 4), (cx + 8, cy + 16)]), "#ffd060")


def cordas(c, pts, cor="#3a2a1c", w=1):
    F(c, line(pts, w), cor)


def leme(c, x, yb=GY, r=28, cor="#6a4428", ouro="#c89a3a"):
    cy = yb - 52
    P(c, poly([(x - 8, yb), (x - 5, yb - 50), (x + 5, yb - 50), (x + 8, yb)]), cor, ld=(-1, 0), tones=4, grain=0.3, seed=x)
    for k in range(8):
        a = k * math.pi / 4
        P(c, line([(x, cy), (x + math.cos(a) * (r + 9), cy + math.sin(a) * (r + 9))], 3), cor, ld=(-0.5, -0.5), tones=3)
        F(c, ell(x + math.cos(a) * (r + 9), cy + math.sin(a) * (r + 9), 3, 3), ouro)
    P(c, ell(x, cy, r, r) & ~ell(x, cy, r - 5, r - 5), cor, ld=(-0.5, -0.8), tones=4, grain=0.2, seed=2)
    P(c, ell(x, cy, 8, 8), ouro, ld=(-0.5, -0.8), tones=3)


def canhao(c, x, yb=GY, dir=1, cor="#2a2c36", madeira="#5a3c28", w=46):
    P(c, poly([(x - w * 0.45, yb - 6), (x + w * 0.45, yb - 6), (x + w * 0.4, yb - 17), (x - w * 0.4, yb - 17)]), madeira, ld=(0, -1), tones=3, grain=0.3, seed=x)
    bar = poly([(x - dir * w * 0.5, yb - 20), (x + dir * w * 0.55, yb - 27), (x + dir * w * 0.55, yb - 17), (x - dir * w * 0.5, yb - 13)])
    P(c, bar, cor, ld=(-0.2, -1), tones=4)
    P(c, ell(x + dir * w * 0.55, yb - 22, 4, 6), "#0a0a10", ld=(0, -1), tones=2)
    P(c, ell(x - dir * w * 0.5, yb - 16, 5, 5), cor, ld=(-0.4, -0.9), tones=3)
    for dx in (-0.25, 0.25):
        P(c, ell(x + dx * w, yb - 8, 8, 8), madeira, ld=(-0.4, -0.9), tones=3)
        F(c, ell(x + dx * w, yb - 8, 2, 2), "#1a1a20")


def balaustrada(c, x0, x1, y, h=26, cor="#5a3c28", passo=18, topo=None):
    P(c, rect(x0, y - h, x1, y - h + 5), topo or claro(hexa(cor), 1.2), ld=(0, -1), tones=3)
    P(c, rect(x0, y - 4, x1, y), escuro(hexa(cor), 0.8), ld=(0, -1), tones=3)
    for x in range(int(x0) + 4, int(x1), passo):
        P(c, rect(x, y - h + 5, x + 4, y - 4), cor, ld=(-1, 0), tones=3)


def casco_borda(c, y, cor="#4a2e1c", w=None, madeira2="#6a4428"):
    """Muro do navio (borda do convés) cobrindo de y a 345 com tabuas horizontais."""
    w = w or pix.W
    arq.parede_tabuas(c, y, 345, cor, larg=11, seed=5, horizontal=True)
    P(c, rect(0, y - 6, w, y + 3), madeira2, ld=(0, -1), tones=3, grain=0.2, seed=3)


def bandeira_pirata(c, x, y, w=44, h=28, fundo_="#1a1a22", cor="#e8e0d0", haste=60):
    F(c, rect(x - 1, y - 4, x + 1, y + haste), "#3a2616")
    pts = [(x + 1, y)] + [(x + 1 + w * i / 10, y + 3 * math.sin(i * 0.9)) for i in range(1, 11)] + \
          [(x + 1 + w * i / 10, y + h + 3 * math.sin(i * 0.9)) for i in range(10, 0, -1)] + [(x + 1, y + h)]
    P(c, poly(pts), fundo_, ld=(-0.3, -0.6), tones=3)
    cx, cy = x + w / 2, y + h / 2 + 1
    F(c, ell(cx, cy - 2, 6, 6), cor); F(c, rect(cx - 3, cy + 2, cx + 3, cy + 6), cor)
    F(c, ell(cx - 2, cy - 2, 1.5, 1.5), fundo_); F(c, ell(cx + 2, cy - 2, 1.5, 1.5), fundo_)
    F(c, line([(cx - 9, cy + 8), (cx + 9, cy - 8)], 1), cor); F(c, line([(cx - 9, cy - 8), (cx + 9, cy + 8)], 1), cor)


def mapa_parede(c, x, y, w=60, h=44, cor="#d8c490", linha="#7a3a1c"):
    P(c, rect(x, y, x + w, y + h), cor, ld=(-0.3, -0.8), tones=3, grain=0.4, seed=x)
    F(c, rect(x, y, x + w, y + 1), "#a88a52"); F(c, rect(x, y + h - 1, x + w, y + h), "#a88a52")
    F(c, ell(x + w * 0.35, y + h * 0.55, w * 0.18, h * 0.18), "#7aa05a"); F(c, ell(x + w * 0.7, y + h * 0.32, w * 0.12, h * 0.14), "#7aa05a")
    for k in range(8):
        F(c, rect(x + w * 0.15 + k * w * 0.08, y + h * 0.8 - (k % 3) * 3, x + w * 0.15 + k * w * 0.08 + 2, y + h * 0.8 - (k % 3) * 3 + 1), linha)
    F(c, line([(x + w * 0.66, y + h * 0.5), (x + w * 0.78, y + h * 0.66)], 1), "#c02a2a"); F(c, line([(x + w * 0.78, y + h * 0.5), (x + w * 0.66, y + h * 0.66)], 1), "#c02a2a")
    for dx in (3, w - 3):
        F(c, ell(x + dx, y + 2, 2, 2), "#3a2616")


def rede_dormir(c, x0, x1, y, sag=22, cor="#d8c8a0", corda="#6a4a2c"):
    n = 24
    pts_t = [(x0 + (x1 - x0) * i / n, y + sag * math.sin(math.pi * i / n)) for i in range(n + 1)]
    pts_b = [(x1 - (x1 - x0) * i / n, y + 8 + sag * 1.5 * math.sin(math.pi * (n - i) / n)) for i in range(n + 1)]
    m = poly(pts_t + pts_b)
    P(c, m, cor, ld=(0, -1), tones=3, grain=0.3, seed=x0)
    for i in range(0, n, 2):
        xx = pts_t[i][0]
        c.L.shade_add(line([pts_t[i], pts_b[n - i]], 1) & m, (60, 40, 20), 0.25)
    F(c, line([(x0 - 8, y - 14), (x0, y)], 2), corda); F(c, line([(x1 + 8, y - 14), (x1, y)], 2), corda)
    F(c, ell(x0 - 8, y - 14, 3, 3), "#2a2a30"); F(c, ell(x1 + 8, y - 14, 3, 3), "#2a2a30")


def mar(c, y0, y1, c1="#3a8ab8", c2="#1a5a88", seed=3, sol=None, espuma="#e8f8ff"):
    m = rect(0, y0, pix.W, y1)
    c.L.paint_v(m, hexa(c1), hexa(c2), y0=y0, y1=y1)
    rng = np.random.default_rng(seed)
    for _ in range(int(pix.W / 12)):
        x = rng.uniform(0, pix.W); y = rng.uniform(y0 + 2, y1)
        w = rng.uniform(8, 26) * (0.5 + (y - y0) / max(1, y1 - y0))
        F(c, line([(x, y), (x + w, y)], 1), espuma if rng.random() < 0.3 else claro(hexa(c1), 1.2))
    F(c, rect(0, y0, pix.W, y0), "#ffffff")
    if sol:
        sx, scol = sol
        c.L.glow(sx, y0 + 18, 60, hexa(scol), 0.5, ry=26)


def barco_silh(c, x, yb, w=120, h=70, cor="#20202e", velas=2, vela_cor=None):
    casco = poly([(x - w / 2, yb - 16), (x + w / 2, yb - 16), (x + w / 2 - 14, yb), (x - w / 2 + 14, yb)])
    F(c, casco, cor)
    F(c, poly([(x - w / 2, yb - 16), (x - w / 2 - 12, yb - 24), (x - w / 2 + 4, yb - 18)]), cor)
    vc = vela_cor or cor
    for i in range(velas):
        mx = x - w * 0.22 + i * w * 0.4
        F(c, rect(mx - 1, yb - h, mx + 1, yb - 14), cor)
        F(c, poly([(mx - w * 0.15, yb - h * 0.9), (mx + w * 0.15, yb - h * 0.9), (mx + w * 0.17, yb - h * 0.38), (mx - w * 0.17, yb - h * 0.38)]), vc)


def palmeira(c, x, yb, h=150, inc=0.25, tronco="#6a4a2c", folha="#2a7a3a", folha2="#4aa850", seed=0):
    rng = np.random.default_rng(seed or int(x))
    pts = [(x + inc * h * (t ** 1.6), yb - h * t) for t in np.linspace(0, 1, 14)]
    for i in range(len(pts) - 1):
        wd = 9 - 5 * (i / 13)
        P(c, line([pts[i], pts[i + 1]], max(3, int(wd))), tronco, ld=(-1, 0), tones=3, grain=0.2, seed=i)
        if i % 2 == 0:
            c.L.shade_add(line([(pts[i][0] - wd / 2, pts[i][1]), (pts[i][0] + wd / 2, pts[i][1])], 1), (20, 10, 0), 0.35)
    tx, ty = pts[-1]
    nf = 9
    for k in range(nf):
        a = -math.pi + (k + 0.5) * math.pi / nf + rng.uniform(-0.08, 0.08)
        Lf = rng.uniform(52, 76) * (h / 150) ** 0.4
        col = folha if k % 2 else folha2
        prev = None
        for t in np.linspace(0.05, 1.0, 12):
            px = tx + math.cos(a) * Lf * t
            py = ty + math.sin(a) * Lf * 0.55 * t - 14 * t + 46 * t * t
            if prev is not None:
                F(c, line([prev, (px, py)], 2), escuro(hexa(folha), 0.7))
                lf = 15 * (1 - 0.55 * t)
                for sg in (-1, 1):
                    F(c, line([(px, py), (px + sg * 2 + math.cos(a) * 3, py + lf * 0.9)], 2), col)
                    F(c, line([(px, py), (px + sg * lf * 0.5 + math.cos(a) * 4, py + lf * 0.7)], 1), claro(hexa(col), 1.2))
            prev = (px, py)
    for dx in (-5, 3, 8):
        F(c, ell(tx + dx, ty + 6, 4, 4), "#6a4a1c")


def bau_enterrado(c, x, yb, w=44, ouro=True):
    P(c, ell(x, yb + 2, w * 0.9, 9), "#d8c088", ld=(0, -1), tones=3, grain=0.4, seed=x)
    P(c, rrect(x - w / 2, yb - 22, x + w / 2, yb - 4, 3), "#6a4428", ld=(-0.3, -1), tones=3, grain=0.3, seed=x)
    P(c, poly([(x - w / 2, yb - 22), (x - w / 2 + 3, yb - 32), (x + w / 2 - 3, yb - 32), (x + w / 2, yb - 22)]), "#7a5232", ld=(0, -1), tones=3)
    F(c, rect(x - w / 2 + 6, yb - 32, x - w / 2 + 9, yb - 4), "#c89a3a"); F(c, rect(x + w / 2 - 9, yb - 32, x + w / 2 - 6, yb - 4), "#c89a3a")
    F(c, rect(x - 3, yb - 20, x + 3, yb - 14), "#e8c050")
    if ouro:
        for k in range(6):
            F(c, ell(x - 16 + k * 7, yb - 5 + (k % 2), 3, 2), "#ffd84a")
        c.L.glow(x, yb - 16, w * 1.2, hx("#ffd060"), 0.5)
        c.luz(x, yb - 16, w * 1.3, hx("#ffd060"), 0.45, "PULSO")
    P(c, ell(x + w * 0.7, yb + 1, 14, 6), "#c8aa70", ld=(0, -1), tones=3, grain=0.4, seed=7)
    F(c, line([(x + w * 0.9, yb - 4), (x + w * 0.9 + 10, yb - 34)], 2), "#5a3c28")
    P(c, poly([(x + w * 0.9 + 4, yb - 34), (x + w * 0.9 + 16, yb - 38), (x + w * 0.9 + 14, yb - 26), (x + w * 0.9 + 6, yb - 24)]), "#8a8a96", ld=(-0.3, -1), tones=3)


def ancora(c, x, yb, h=60, cor="#3a3c48"):
    F(c, rect(x - 2, yb - h, x + 2, yb - 6), cor); F(c, ell(x, yb - h + 2, 6, 6) & ~ell(x, yb - h + 2, 3, 3), cor)
    F(c, rect(x - 12, yb - h + 14, x + 12, yb - h + 17), cor)
    P(c, ell(x, yb - 12, 22, 20) & ~ell(x, yb - 12, 17, 15) & (pix.YY > yb - 14), cor, ld=(-0.3, -1), tones=3)
    F(c, poly([(x - 24, yb - 14), (x - 16, yb - 14), (x - 20, yb - 24)]), cor); F(c, poly([(x + 24, yb - 14), (x + 16, yb - 14), (x + 20, yb - 24)]), cor)


def janela_navio(c, cx, cy, r=26, vidro="#7ac8f0", cor="#c89a3a"):
    arq.janela(c, int(cx - r), int(cy - r), int(cy + r), w=int(2 * r), estilo="redonda", cor=cor, vidro=vidro, grade=True, peitoril=False)


# ================================================================================================ NOIR / URBANO
def tijolos(c, y0=0, y1=345, base="#6a3a30", seed=3, junta="#2a1a18", x0=0, x1=None):
    x1 = pix.W if x1 is None else x1
    rp = np.array(pix.ramp(hexa(base), 5), np.float32)
    ys = np.arange(int(y0), int(y1))
    for k, y in enumerate(ys[::8]):
        off = 0 if (k % 2 == 0) else 12
        xs = np.arange(int(x0) - off, int(x1), 24)
        for i, x in enumerate(xs):
            h = ((k * 131 + i * 71 + seed * 17) * 2654435761 % 1000) / 1000
            col = rp[1 + int(h * 3)] * (0.85 + 0.25 * ((i * 7 + k * 3) % 5) / 5)
            xa, xb = max(int(x0), x + 1), min(int(x1), x + 23)
            if xb > xa:
                c.L.rgb[y + 1:y + 8, xa:xb] = col; c.L.a[y + 1:y + 8, xa:xb] = 255; c.L.solid[y + 1:y + 8, xa:xb] = True
        jm = np.zeros((pix.H, pix.W), bool); jm[y, int(x0):int(x1)] = True
        c.L.rgb[jm] = hexa(junta); c.L.a[jm] = 255
    nz = noise(seed, 10, 3)
    m = rect(x0, y0, x1, y1)
    c.L.shade_add(m, (0, 0, 0), np.clip((nz - 0.45) * 0.5, 0, 0.4))


def poste_rua(c, x, yb, h=170, luz="#ffd890", forca=0.7, cor="#1e222c", braco=26):
    P(c, rect(x - 3, yb - h, x + 3, yb), cor, ld=(-1, 0), tones=3)
    P(c, rect(x - 7, yb - 10, x + 7, yb), cor, ld=(0, -1), tones=3)
    F(c, line([(x, yb - h + 2), (x + braco, yb - h - 4)], 3), cor)
    P(c, poly([(x + braco - 12, yb - h - 4), (x + braco + 12, yb - h - 4), (x + braco + 8, yb - h + 3), (x + braco - 8, yb - h + 3)]), cor, ld=(0, -1), tones=3)
    F(c, rect(x + braco - 8, yb - h + 3, x + braco + 8, yb - h + 5), luz)
    lx, ly = x + braco, yb - h + 6
    c.L.shaft([(lx - 6, ly), (lx + 6, ly), (lx + 46, yb), (lx - 46, yb)], hexa(luz), 0.16, soft=4)
    c.L.glow(lx, ly + 6, 40, hexa(luz), 0.6)
    c.luz(lx, ly + 4, 50, hexa(luz), forca, "PULSO")
    c.fonte(lx, ly + 10, hexa(luz), forca, 300, prof=60, tremor=0.25)


def neon_placa(c, x, y, w=70, h=34, cor="#ff3a5a", forma="barras", forca=0.55, fundo_="#14121c"):
    P(c, rrect(x, y, x + w, y + h, 3), fundo_, ld=(0, -1), tones=2)
    F(c, rect(x + 2, y + 2, x + w - 2, y + 3), "#2a2a36")
    cx, cy = x + w / 2, y + h / 2
    if forma == "barras":
        for k in range(5):
            xx = x + 8 + k * (w - 16) / 5
            F(c, rect(xx, cy - 8 + (k % 2) * 3, xx + 5, cy + 8 - (k % 2) * 3), cor)
    elif forma == "lupa":
        F(c, ell(cx - 4, cy - 2, 9, 9) & ~ell(cx - 4, cy - 2, 6, 6), cor); F(c, line([(cx + 3, cy + 5), (cx + 12, cy + 12)], 3), cor)
    elif forma == "copo":
        F(c, poly([(cx - 9, cy - 10), (cx + 9, cy - 10), (cx, cy + 4)]), cor); F(c, rect(cx - 1, cy + 3, cx + 1, cy + 11), cor); F(c, rect(cx - 6, cy + 11, cx + 6, cy + 12), cor)
    elif forma == "seta":
        F(c, poly([(x + 8, cy - 5), (cx + 8, cy - 5), (cx + 8, cy - 11), (x + w - 8, cy), (cx + 8, cy + 11), (cx + 8, cy + 5), (x + 8, cy + 5)]), cor)
    elif forma == "estrela":
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5; rr = 12 if k % 2 == 0 else 5
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        F(c, poly(pts), cor)
    elif forma == "cafe":
        F(c, rect(cx - 8, cy - 4, cx + 6, cy + 9), cor); F(c, ell(cx + 9, cy + 2, 5, 5) & ~ell(cx + 9, cy + 2, 3, 3), cor)
        for k in (-4, 1, 6):
            F(c, line([(cx + k - 2, cy - 7), (cx + k + 2, cy - 12)], 1), cor)
    c.L.glow(cx, cy, w * 0.9, hexa(cor), 0.7, ry=h * 1.0)
    c.luz(cx, cy, w * 1.1, hexa(cor), forca, "PULSO")
    c.fonte(cx, cy, hexa(cor), forca * 0.9, 260, prof=60, tremor=0.5)


def janela_persiana(c, x0, y0, x1, y1, luz="#ffd890", cor="#2a2a36", fenda=7, aberta=0.5, vidro_ceu=None):
    """Janela de escritorio: moldura + persiana entreaberta (listras de luz na parede nao sao pintadas)."""
    hole = rect(x0, y0, x1, y1)
    P(c, rect(x0 - 6, y0 - 6, x1 + 6, y1 + 6), cor, ld=(-0.4, -0.9), tones=3)
    c.L.paint_v(hole, hexa(luz), tuple(v * 0.55 for v in hexa(luz)), y0=y0, y1=y1)
    for yy in range(int(y0), int(y1), fenda):
        F(c, rect(x0, yy, x1, yy + int(fenda * (1 - aberta)) + 1), "#1a1a22")
        F(c, rect(x0, yy + int(fenda * (1 - aberta)) + 1, x1, yy + int(fenda * (1 - aberta)) + 1), "#3a3a48")
    F(c, rect((x0 + x1) // 2 - 1, y0, (x0 + x1) // 2 + 1, y1), cor)
    P(c, rect(x0 - 10, y1 + 6, x1 + 10, y1 + 12), claro(hexa(cor), 1.2), ld=(0, -1), tones=3)
    c.L.glow((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.8, hexa(luz), 0.35, ry=(y1 - y0) * 0.8)
    c.luz((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 1.2, hexa(luz), 0.35, "PULSO")
    c.fonte((x0 + x1) / 2, (y0 + y1) / 2, hexa(luz), 0.45, 300, prof=70, tremor=0.2)
    return hole


def arquivo(c, x, yb, w=42, h=84, cor="#5a6a70"):
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-0.5, -0.8), tones=4, grain=0.2, seed=x)
    n = 4
    for k in range(n):
        y0 = yb - h + 4 + k * (h - 8) / n
        F(c, rect(x - w / 2 + 3, y0, x + w / 2 - 3, y0 + (h - 8) / n - 3), escuro(hexa(cor), 0.7))
        F(c, rect(x - 6, y0 + 4, x + 6, y0 + 6), "#c8c8b0"); F(c, rect(x - 8, y0 + 10, x + 8, y0 + 12), "#2a2a30")
    F(c, rect(x - w / 2, yb - h, x + w / 2, yb - h + 1), claro(hexa(cor), 1.4))


def quadro_cortica(c, x0, y0, x1, y1, fios="#c02a2a", seed=3):
    P(c, rect(x0 - 4, y0 - 4, x1 + 4, y1 + 4), "#4a3022", ld=(0, -1), tones=3)
    P(c, rect(x0, y0, x1, y1), "#a87a48", ld=(-0.3, -0.9), tones=3, grain=0.6, seed=seed)
    rng = np.random.default_rng(seed)
    pts = []
    for _ in range(8):
        px = rng.uniform(x0 + 12, x1 - 22); py = rng.uniform(y0 + 10, y1 - 24)
        F(c, rect(px, py, px + 14, py + 18), "#e8e4d4"); F(c, rect(px + 2, py + 2, px + 12, py + 11), "#6a6a72" if rng.random() < 0.6 else "#a8a090")
        F(c, ell(px + 7, py + 1, 1.6, 1.6), "#c02a2a"); pts.append((px + 7, py + 1))
    for i in range(len(pts) - 1):
        F(c, line([pts[i], pts[i + 1]], 1), fios)


def telefone(c, x, y, cor="#2a2a30"):
    P(c, rrect(x - 12, y - 7, x + 12, y, 2), cor, ld=(0, -1), tones=3)
    P(c, rrect(x - 14, y - 11, x - 2, y - 8, 1), cor, ld=(0, -1), tones=3); P(c, rrect(x + 2, y - 11, x + 14, y - 8, 1), cor, ld=(0, -1), tones=3)
    F(c, ell(x, y - 4, 4, 2), "#8a8a94")


def abajur(c, x, y, h=30, cor="#2a5a3a", luz="#ffd070", forca=0.5):
    """Abajur de mesa (y = base)."""
    F(c, rect(x - 7, y - 3, x + 7, y), "#2a2a30"); F(c, rect(x - 1, y - h * 0.6, x + 1, y - 3), "#2a2a30")
    P(c, poly([(x - 13, y - h * 0.35), (x + 13, y - h * 0.35), (x + 8, y - h), (x - 8, y - h)]), cor, ld=(-0.2, -1), tones=3)
    F(c, rect(x - 13, y - h * 0.35, x + 13, y - h * 0.35), hexa(luz))
    c.L.glow(x, y - h * 0.4, 34, hexa(luz), 0.7, ry=28)
    c.luz(x, y - h * 0.5, 40, hexa(luz), forca, "PULSO")
    c.fonte(x, y - h * 0.5, hexa(luz), forca, 240, prof=30, tremor=0.2)


def escada_incendio(c, x, y0, y1, w=60, cor="#1e222a"):
    for yy in range(int(y0), int(y1), 40):
        P(c, rect(x, yy, x + w, yy + 4), cor, ld=(0, -1), tones=3)
        F(c, rect(x, yy - 20, x + w, yy - 19), cor)
        for xx in range(int(x), int(x + w), 8):
            F(c, rect(xx, yy - 20, xx, yy), cor)
        F(c, line([(x, yy + 4), (x + w, yy + 40)], 2), cor)
    F(c, rect(x, y0 - 20, x + 2, y1), cor); F(c, rect(x + w - 2, y0 - 20, x + w, y1), cor)


def lixeira(c, x, yb, w=24, h=32, cor="#4a525a", tampa=True):
    P(c, poly([(x - w / 2, yb - h), (x + w / 2, yb - h), (x + w / 2 - 2, yb), (x - w / 2 + 2, yb)]), cor, ld=(-0.8, -0.4), tones=4, grain=0.2, seed=x)
    for k in (-0.3, 0, 0.3):
        c.L.shade_add(line([(x + k * w, yb - h + 3), (x + k * w * 0.9, yb - 2)], 1), (0, 0, 0), 0.3)
    if tampa:
        P(c, rrect(x - w / 2 - 2, yb - h - 4, x + w / 2 + 2, yb - h, 2), claro(hexa(cor), 1.2), ld=(0, -1), tones=3)


def container(c, x, yb, w=130, h=70, cor="#2a5a4a"):
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-0.5, -0.8), tones=4, grain=0.3, seed=x)
    for xx in range(int(x - w / 2 + 6), int(x + w / 2), 10):
        c.L.shade_add(rect(xx, yb - h + 6, xx, yb - 4), (0, 0, 0), 0.3)
    F(c, rect(x - w / 2, yb - h, x + w / 2, yb - h + 3), claro(hexa(cor), 1.3)); F(c, rect(x - w / 2, yb - 4, x + w / 2, yb), escuro(hexa(cor), 0.5))
    F(c, rect(x - 18, yb - h * 0.55, x - 2, yb - h * 0.55 + 8), "#c8c0a8")


def carro_velho(c, x, yb, w=140, cor="#6a2a2a", luz_far="#ffe8a0"):
    P(c, rrect(x - w / 2, yb - 36, x + w / 2, yb - 8, 8), cor, ld=(-0.2, -1), tones=4, grain=0.2, seed=x)
    P(c, poly([(x - w * 0.28, yb - 36), (x - w * 0.18, yb - 56), (x + w * 0.18, yb - 56), (x + w * 0.32, yb - 36)]), cor, ld=(-0.2, -1), tones=4)
    F(c, poly([(x - w * 0.24, yb - 38), (x - w * 0.16, yb - 53), (x - 2, yb - 53), (x - 2, yb - 38)]), "#3a4a5a")
    F(c, poly([(x + 3, yb - 38), (x + 3, yb - 53), (x + w * 0.16, yb - 53), (x + w * 0.27, yb - 38)]), "#3a4a5a")
    for dx in (-0.3, 0.3):
        P(c, ell(x + dx * w, yb - 8, 14, 14), "#14141a", ld=(-0.4, -0.9), tones=3); F(c, ell(x + dx * w, yb - 8, 6, 6), "#8a8a94")
    F(c, ell(x + w * 0.46, yb - 26, 4, 3), luz_far)
    F(c, rect(x - w / 2, yb - 12, x + w / 2, yb - 9), "#2a1a1a")


def balcao_diner(c, x0, x1, yb, cor="#c8c0b0", tampo="#3a3a46", faixa="#d03a4a"):
    P(c, rect(x0, yb - 38, x1, yb), cor, ld=(0, -1), tones=3, grain=0.2, seed=x0)
    F(c, rect(x0, yb - 20, x1, yb - 14), faixa)
    P(c, rect(x0 - 4, yb - 44, x1 + 4, yb - 36), tampo, ld=(0, -1), tones=3)
    F(c, rect(x0, yb - 44, x1, yb - 43), "#8a8a98")


def banqueta(c, x, yb, cor="#d03a4a"):
    F(c, rect(x - 1, yb - 22, x + 1, yb), "#8a8a98")
    P(c, ell(x, yb - 24, 9, 3.5), cor, ld=(0, -1), tones=3)
    F(c, line([(x - 8, yb), (x + 8, yb)], 2), "#8a8a98")


def tv_velha(c, x, yb, w=44, h=36, tela="#8ad0a0", luz=True):
    P(c, rect(x - w / 2 + 6, yb - 8, x + w / 2 - 6, yb), "#3a2a20", ld=(0, -1), tones=3)
    P(c, rrect(x - w / 2, yb - h - 8, x + w / 2, yb - 8, 4), "#4a3626", ld=(-0.4, -0.9), tones=3, grain=0.3, seed=x)
    c.L.paint_v(rrect(x - w / 2 + 4, yb - h - 4, x + w / 2 - 12, yb - 12, 4), hexa(tela), escuro(hexa(tela), 0.55), y0=int(yb - h - 4), y1=int(yb - 12))
    for k in range(3):
        F(c, ell(x + w / 2 - 6, yb - h + k * 9, 2, 2), "#c8c0a8")
    F(c, line([(x - 4, yb - h - 8), (x - 14, yb - h - 22)], 1), "#8a8a98"); F(c, line([(x + 4, yb - h - 8), (x + 14, yb - h - 22)], 1), "#8a8a98")
    if luz:
        c.L.glow(x - 4, yb - h * 0.6, w * 0.9, hexa(tela), 0.5)
        c.luz(x - 4, yb - h * 0.6, w * 1.2, hexa(tela), 0.4, "PULSO")
        c.fonte(x - 4, yb - h * 0.6, hexa(tela), 0.5, 220, prof=30, tremor=0.5)


def chuva_forte(c, n=420, ymax=345, cor="#a8c8e8", seed=4, x0=0, x1=None):
    rng = np.random.default_rng(seed)
    x1 = pix.W if x1 is None else x1
    for _ in range(n):
        x = rng.uniform(x0, x1); y = rng.uniform(0, ymax)
        F(c, line([(x, y), (x - 3, y + 11)], 1), cor)


def skyline(c, base, cor, seed=1, h=(40, 160), larg=(24, 60), janelas=None, n=18, x0=0, x1=None, antena=True):
    rng = np.random.default_rng(seed)
    x1 = pix.W if x1 is None else x1
    x = x0 - 10
    while x < x1:
        w = rng.uniform(*larg); hh = rng.uniform(*h)
        F(c, rect(x, base - hh, x + w, base + 20), cor)
        if antena and rng.random() < 0.25:
            F(c, rect(x + w / 2, base - hh - 14, x + w / 2 + 1, base - hh), cor)
        if janelas:
            for yy in range(int(base - hh + 8), int(base - 6), 12):
                for xx in range(int(x + 5), int(x + w - 5), 9):
                    if rng.random() < 0.22:
                        F(c, rect(xx, yy, xx + 3, yy + 4), janelas)
        x += w + rng.uniform(-4, 6)


# ================================================================================================ AVENTURA / ACAMPAMENTO
def rosa_ventos(c, cx, cy, rx=120, ry=30, cor="#e8d8a8", fundo_="#3a2a5a", ponta="#c83a3a"):
    P(c, ell(cx, cy, rx, ry), fundo_, ld=(0, -1), tones=3)
    F(c, ell(cx, cy, rx - 6, ry - 2) & ~ell(cx, cy, rx - 9, ry - 3), cor)
    for k in range(8):
        a = k * math.pi / 4
        L = 1.0 if k % 2 == 0 else 0.55
        pts = [(cx + math.cos(a - 0.2) * rx * 0.2, cy + math.sin(a - 0.2) * ry * 0.2), (cx + math.cos(a) * (rx - 10) * L, cy + math.sin(a) * (ry - 3) * L),
               (cx + math.cos(a + 0.2) * rx * 0.2, cy + math.sin(a + 0.2) * ry * 0.2)]
        F(c, poly(pts), ponta if k == 6 else cor)
    F(c, ell(cx, cy, 5, 2), "#ffd84a")


def tenda(c, x, yb, w=120, h=90, cor="#c8b07a", cor2="#a8884a", aberta=True, faixa="#b8402a"):
    P(c, poly([(x - w / 2, yb), (x, yb - h), (x + w / 2, yb)]), cor, ld=(-0.6, -0.6), tones=4, grain=0.3, seed=x)
    P(c, poly([(x, yb - h), (x + w / 2, yb), (x + w * 0.1, yb)]), cor2, ld=(0.4, -0.4), tones=3, grain=0.2, seed=x + 1)
    F(c, line([(x - w / 2, yb), (x, yb - h), (x + w / 2, yb)], 2), "#4a3622")
    F(c, rect(x - 1, yb - h - 8, x + 1, yb - h), "#4a3622")
    F(c, poly([(x + 1, yb - h - 8), (x + 16, yb - h - 4), (x + 1, yb - h)]), faixa)
    if aberta:
        F(c, poly([(x - w * 0.14, yb), (x, yb - h * 0.62), (x + w * 0.14, yb)]), "#1e1610")
        F(c, poly([(x - w * 0.14, yb), (x, yb - h * 0.62), (x - w * 0.02, yb - h * 0.62), (x - w * 0.22, yb)]), escuro(hexa(cor), 0.8))
    for dx in (-0.5, 0.5):
        F(c, line([(x + dx * w, yb), (x + dx * w * 1.18, yb + 4)], 1), "#3a2a1a")


def balao_ar(c, x, y, r=60, cores=("#d8402a", "#f0d050", "#2a7ad0"), cesta=True, seed=0):
    m = ell(x, y, r, r * 1.1) | poly([(x - r * 0.5, y + r * 0.9), (x + r * 0.5, y + r * 0.9), (x + r * 0.25, y + r * 1.4), (x - r * 0.25, y + r * 1.4)])
    ang = np.arctan2(pix.YY - y, pix.XX - x)
    base = hexa(cores[0])
    c.L.paint(m, base, ld=(-0.5, -0.6), tones=4, grain=0.2, seed=seed)
    nseg = 8
    for k in range(nseg):
        cor = hexa(cores[k % len(cores)])
        xa = x - r + k * 2 * r / nseg
        seg = m & (pix.XX >= xa) & (pix.XX < xa + 2 * r / nseg)
        c.L.paint(seg, cor, ld=(-0.5, -0.6), tones=4, grain=0.2, seed=seed + k)
    c.L.shade_add(m & (pix.XX > x + r * 0.35), (20, 10, 40), 0.3)
    if cesta:
        by = y + r * 1.4
        for dx in (-0.22, 0.22):
            F(c, line([(x + dx * r, by - 4), (x + dx * r * 1.8, by + r * 0.5)], 1), "#3a2616")
        P(c, rect(x - r * 0.28, by + r * 0.5, x + r * 0.28, by + r * 0.8), "#8a5a30", ld=(-0.3, -1), tones=3, grain=0.3, seed=x)
        F(c, rect(x - r * 0.28, by + r * 0.5, x + r * 0.28, by + r * 0.55), "#5a3a1c")


def lampiao(c, x, y, cor="#ffd890", fio=0, forca=0.45):
    if fio:
        F(c, rect(x, y - fio, x, y - 10), "#2a1a10")
    F(c, rect(x - 6, y - 12, x + 6, y - 9), "#3a3a42"); F(c, rect(x - 6, y + 9, x + 6, y + 12), "#3a3a42")
    F(c, rect(x - 5, y - 9, x + 5, y + 9), hexa(cor))
    F(c, line([(x - 5, y - 9), (x - 5, y + 9)], 1), "#3a3a42"); F(c, line([(x + 5, y - 9), (x + 5, y + 9)], 1), "#3a3a42")
    F(c, poly([(x - 6, y - 12), (x, y - 17), (x + 6, y - 12)]), "#3a3a42")
    c.L.glow(x, y, 34, hexa(cor), 0.65)
    c.luz(x, y, 44, hexa(cor), forca, "PULSO")
    c.fonte(x, y, hexa(cor), forca * 0.9, 260, prof=40, tremor=0.3)


def globo_terra(c, x, yb, r=16, cor="#3a7ac0", terra="#6aa050"):
    F(c, rect(x - 1, yb - 14, x + 1, yb - 2), "#3a2a1c"); P(c, ell(x, yb - 1, 9, 3), "#5a3c28", ld=(0, -1), tones=3)
    cy = yb - 14 - r
    P(c, ell(x, cy, r, r), cor, ld=(-0.5, -0.7), tones=4)
    F(c, ell(x - 5, cy - 3, 6, 4) & ell(x, cy, r - 1, r - 1), terra); F(c, ell(x + 6, cy + 5, 5, 4) & ell(x, cy, r - 1, r - 1), terra)
    F(c, ell(x, cy, r + 3, r + 3) & ~ell(x, cy, r + 1, r + 1) & rect(x - r - 4, cy - r - 4, x + 1, cy + r + 4), "#c89a3a")


def saco_dormir(c, x, yb, w=96, cor="#3a6a4a", fronha="#e8e0d0"):
    P(c, rrect(x - w / 2, yb - 16, x + w / 2, yb, 7), cor, ld=(-0.2, -1), tones=4, grain=0.2, seed=x)
    P(c, rrect(x - w / 2 - 2, yb - 22, x - w / 2 + 22, yb - 8, 5), fronha, ld=(-0.2, -1), tones=3)
    for k in range(1, 5):
        F(c, line([(x - w / 2 + 14 + k * (w - 20) / 5, yb - 14), (x - w / 2 + 12 + k * (w - 20) / 5, yb - 2)], 1), escuro(hexa(cor), 0.7))


def tripe_panela(c, x, yb, fogo="#ffb050", liquido="#c85a2a"):
    for dx in (-18, 0, 18):
        F(c, line([(x + dx * 0.2, yb - 52), (x + dx, yb)], 2), "#3a2a1c")
    F(c, line([(x, yb - 52), (x, yb - 38)], 1), "#2a2a30")
    P(c, ell(x, yb - 28, 13, 11) & (pix.YY >= yb - 30), "#2a2a32", ld=(-0.5, -0.7), tones=4)
    P(c, ell(x, yb - 31, 12, 3), hexa(liquido), ld=(0, -1), tones=3)
    for dx in (-8, 0, 8):
        P(c, line([(x + dx - 6, yb - 3), (x + dx + 6, yb - 7)], 4), "#4a3220", ld=(0, -1), tones=3)
    c.L.glow(x, yb - 8, 40, hexa(fogo), 0.7)
    c.luz(x, yb - 10, 52, hexa(fogo), 0.7, "BRASA")
    c.fonte(x, yb - 10, hexa(fogo), 0.9, 320, prof=15, tremor=0.9)


def toras_assento(c, x, yb, w=54, cor="#6a4a2c"):
    P(c, rrect(x - w / 2, yb - 20, x + w / 2, yb, 8), cor, ld=(-0.3, -1), tones=4, grain=0.4, seed=x)
    F(c, ell(x - w / 2 + 3, yb - 10, 4, 9), claro(hexa(cor), 1.4)); F(c, ell(x - w / 2 + 3, yb - 10, 2, 5), escuro(hexa(cor), 0.7))
    F(c, ell(x + w / 2 - 3, yb - 10, 4, 9), claro(hexa(cor), 1.3))


def coluna_ruina(c, x, yb, h=120, w=22, cor="#a89a78", quebrada=False, musgo="#5a8a4a"):
    hh = h * (0.6 if quebrada else 1.0)
    P(c, rect(x - w / 2, yb - hh, x + w / 2, yb), cor, ld=(-1, 0), tones=5, grain=0.4, seed=x, spread=1.3)
    for k in range(-w // 2 + 3, w // 2 - 1, 5):
        c.L.shade_add(rect(x + k, yb - hh + 8, x + k, yb - 8), (0, 0, 0), 0.16)
    P(c, rrect(x - w / 2 - 4, yb - 8, x + w / 2 + 4, yb + 2, 2), claro(hexa(cor), 1.1), ld=(0, -1), tones=3)
    if quebrada:
        pts = [(x - w / 2, yb - hh)] + [(x - w / 2 + i * w / 5, yb - hh - (6 if i % 2 else 0) - 5 * (i % 3)) for i in range(1, 6)]
        F(c, poly(pts + [(x + w / 2, yb - hh), (x - w / 2, yb - hh)]), cor)
    else:
        P(c, rrect(x - w / 2 - 4, yb - h, x + w / 2 + 4, yb - h + 10, 2), claro(hexa(cor), 1.1), ld=(0, -1), tones=3)
    F(c, ell(x - w * 0.2, yb - hh * 0.4, w * 0.35, 8), musgo); F(c, ell(x + w * 0.3, yb - 3, w * 0.5, 4), musgo)


def cacto(c, x, yb, h=60, cor="#3a8a4a"):
    P(c, rrect(x - 6, yb - h, x + 6, yb, 5), cor, ld=(-0.6, -0.5), tones=4, grain=0.2, seed=x)
    for sg, yy, hh in ((-1, 0.55, 0.3), (1, 0.4, 0.28)):
        F(c, rect(x + sg * 6 - (0 if sg > 0 else 10), yb - h * yy - 3, x + sg * 14 - (0 if sg > 0 else 4), yb - h * yy + 3), cor)
        P(c, rrect(x + sg * 14 - 5, yb - h * yy - h * hh, x + sg * 14 + 5, yb - h * yy + 3, 4), cor, ld=(-0.6, -0.5), tones=3)
    for k in range(6):
        F(c, rect(x - 4 + k * 2, yb - h * 0.8 + (k % 3) * 9, x - 4 + k * 2, yb - h * 0.8 + (k % 3) * 9), "#e8f0c0")


def caixote(c, x, yb, w=34, h=30, cor="#8a6238"):
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-0.4, -0.9), tones=4, grain=0.4, seed=x)
    F(c, rect(x - w / 2, yb - h, x + w / 2, yb - h + 2), claro(hexa(cor), 1.35)); F(c, rect(x - w / 2, yb - 2, x + w / 2, yb), escuro(hexa(cor), 0.5))
    F(c, line([(x - w / 2 + 2, yb - h + 3), (x + w / 2 - 2, yb - 3)], 2), escuro(hexa(cor), 0.6))
    F(c, line([(x - w / 2 + 2, yb - 3), (x + w / 2 - 2, yb - h + 3)], 1), escuro(hexa(cor), 0.6))
    F(c, rect(x - w / 2, yb - h, x - w / 2 + 2, yb), escuro(hexa(cor), 0.6)); F(c, rect(x + w / 2 - 2, yb - h, x + w / 2, yb), escuro(hexa(cor), 0.6))


def mesa_mapas(c, x, yb, w=190, h=40, tampo="#6a4a2c", mapa="#e8d8a8"):
    ty = mesa(c, x, yb, w=w, h=h, tampo=tampo, perna="#3a2616")
    P(c, poly([(x - w * 0.34, ty - 3), (x + w * 0.34, ty - 3), (x + w * 0.4, ty + 12), (x - w * 0.4, ty + 12)]), mapa, ld=(0, -1), tones=3, grain=0.3, seed=x)
    F(c, line([(x - w * 0.25, ty + 4), (x - w * 0.05, ty), (x + w * 0.1, ty + 7), (x + w * 0.28, ty + 2)], 1), "#8a3a1c")
    F(c, line([(x + w * 0.2, ty - 1), (x + w * 0.26, ty + 6)], 1), "#c02a2a"); F(c, line([(x + w * 0.26, ty - 1), (x + w * 0.2, ty + 6)], 1), "#c02a2a")
    return ty


# ================================================================================================ FOGO / VULCAO
def geiser(c, x, yb, h=40, cor="#5a4a48", luz="#ff7a30"):
    P(c, poly([(x - 18, yb), (x - 6, yb - h * 0.6), (x + 6, yb - h * 0.6), (x + 18, yb)]), cor, ld=(-0.5, -0.8), tones=4, grain=0.4, seed=x)
    F(c, ell(x, yb - h * 0.6, 7, 3), hexa(luz))
    c.L.glow(x, yb - h * 0.6, 34, hexa(luz), 0.7)
    c.luz(x, yb - h * 0.6, 40, hexa(luz), 0.6, "BRASA")
    c.fonte(x, yb - h * 0.6, hexa(luz), 0.7, 220, prof=20, tremor=0.8)


def estatua_pedra(c, x, yb, h=90, cor="#6a6a72"):
    P(c, rect(x - 14, yb - 14, x + 14, yb), cor, ld=(-0.5, -0.8), tones=4, grain=0.3, seed=x)
    P(c, poly([(x - 10, yb - 14), (x - 12, yb - h * 0.6), (x - 6, yb - h * 0.85), (x + 6, yb - h * 0.85), (x + 12, yb - h * 0.6), (x + 10, yb - 14)]), cor, ld=(-0.5, -0.8), tones=5, grain=0.3, seed=x + 3)
    P(c, ell(x, yb - h * 0.92, 8, 9), claro(hexa(cor), 1.05), ld=(-0.5, -0.8), tones=4)


def vulcao_fundo(c, x, yb, w=300, h=170, cor="#2a1a22", lava="#ff6a1c", seed=1):
    """Vulcao em silhueta com cratera brilhante e rios de lava (para camadas longe/fundo)."""
    m = poly([(x - w / 2, yb), (x - w * 0.09, yb - h), (x + w * 0.09, yb - h), (x + w / 2, yb)])
    c.L.paint(m, hexa(cor), ld=(0.5, -0.5), tones=4, grain=0.5, seed=seed)
    F(c, ell(x, yb - h, w * 0.09, 5), hexa(lava))
    c.L.glow(x, yb - h - 6, w * 0.42, hexa(lava), 0.8, ry=h * 0.5)
    rng = np.random.default_rng(seed)
    for k in range(3):
        px = x + rng.uniform(-w * 0.05, w * 0.05); pts = [(px, yb - h)]
        for j in range(6):
            pts.append((pts[-1][0] + rng.uniform(-10, 10) + (px - x) * 0.5, pts[-1][1] + h / 6))
        F(c, line(pts, 2), "#ffb050")


# ================================================================================================ LAGO / FAZENDA / CAMPO
def nenufar(c, x, y, r=18, cor="#2a8a6a", flor="#ff8ad0", luz=True):
    P(c, ell(x, y, r, r * 0.34), cor, ld=(-0.3, -1), tones=4, grain=0.2, seed=x)
    F(c, poly([(x, y), (x + r * 0.9, y - r * 0.1), (x + r * 0.9, y + r * 0.12)]), (0, 0, 0)) if False else None
    c.L.shade_add(ell(x, y, r, r * 0.34) & (pix.XX > x + r * 0.2) & (pix.YY > y - 1) & (pix.YY < y + 2), (255, 255, 255), 0.2)
    if flor:
        for k in (-1, 0, 1):
            F(c, poly([(x + k * 4, y - 3), (x + k * 6, y - 11 + abs(k) * 3), (x + k * 2 + 3, y - 2)]), flor)
        F(c, ell(x, y - 4, 2, 2), "#fff0a0")
        if luz:
            c.L.glow(x, y - 6, r * 1.1, hexa(flor), 0.55)
            c.luz(x, y - 6, r * 1.3, hexa(flor), 0.3, "PULSO")


def junco(c, x, yb, n=5, h=60, cor="#2a8a5a", ponta="#8a5a3a", seed=0):
    rng = np.random.default_rng(seed or int(x))
    for k in range(n):
        xx = x + (k - n / 2) * 6 + rng.uniform(-2, 2); hh = h * rng.uniform(0.6, 1.0); lean = rng.uniform(-6, 6)
        F(c, line([(xx, yb), (xx + lean, yb - hh)], 2), cor)
        if k % 2 == 0:
            F(c, rrect(xx + lean - 2, yb - hh - 8, xx + lean + 2, yb - hh + 6, 2), ponta)


def ninho(c, x, yb, w=170, h=40, palha="#c8a060", almofada="#ff9ad0", pena="#f8f0ff"):
    P(c, ell(x, yb - h * 0.45, w / 2, h * 0.6) & (pix.YY <= yb), palha, ld=(-0.3, -1), tones=4, grain=0.6, seed=x)
    rng = np.random.default_rng(int(x))
    for _ in range(int(w / 3)):
        a = rng.uniform(0, math.pi); px = x - w / 2 * math.cos(a) * rng.uniform(0.7, 1.0); py = yb - h * 0.45 - h * 0.6 * math.sin(a) * rng.uniform(0.2, 0.9)
        F(c, line([(px, py), (px + rng.uniform(-8, 8), py + rng.uniform(-2, 3))], 1), claro(hexa(palha), 1.25) if rng.random() < 0.5 else escuro(hexa(palha), 0.6))
    P(c, ell(x, yb - h * 0.75, w * 0.38, h * 0.3), almofada, ld=(-0.3, -1), tones=4, grain=0.2, seed=2)
    for k in range(-2, 3):
        F(c, ell(x + k * w * 0.12, yb - h * 0.86, 6, 3), pena)
    P(c, ell(x - w * 0.3, yb - h * 0.82, 14, 7), "#ffe8f8", ld=(-0.3, -1), tones=3)


def janela_domo(c, cx, y_base, w, h, cor="#7a8ab8", vidro=None):
    return arq.arco(c, cx, y_base, w, h, cor=cor, interior=vidro, espessura=10)


def celeiro_fachada(c, x, yb, w=260, h=170, cor="#a83a2a", tel="#4a3a34", porta="#e8dcc0"):
    P(c, rect(x - w / 2, yb - h * 0.62, x + w / 2, yb), cor, ld=(-0.3, -0.9), tones=4, grain=0.35, seed=x)
    for xx in range(int(x - w / 2) + 8, int(x + w / 2), 14):
        c.L.shade_add(rect(xx, yb - h * 0.6, xx, yb - 2), (0, 0, 0), 0.22)
    P(c, poly([(x - w / 2 - 8, yb - h * 0.6), (x - w * 0.34, yb - h * 0.9), (x, yb - h), (x + w * 0.34, yb - h * 0.9), (x + w / 2 + 8, yb - h * 0.6)]), tel, ld=(-0.2, -1), tones=4, grain=0.3, seed=x + 4)
    # empena
    P(c, poly([(x - w / 2 + 10, yb - h * 0.62), (x - w * 0.31, yb - h * 0.86), (x, yb - h * 0.95), (x + w * 0.31, yb - h * 0.86), (x + w / 2 - 10, yb - h * 0.62)]), cor, ld=(-0.3, -0.9), tones=4, grain=0.3, seed=x + 5)
    # portao em X
    pw = w * 0.34
    F(c, rect(x - pw / 2, yb - h * 0.5, x + pw / 2, yb), "#2a1c18")
    F(c, rect(x - pw / 2 - 3, yb - h * 0.52, x + pw / 2 + 3, yb - h * 0.5 + 3), porta)
    F(c, rect(x - pw / 2 - 3, yb - h * 0.52, x - pw / 2, yb), porta); F(c, rect(x + pw / 2, yb - h * 0.52, x + pw / 2 + 3, yb), porta)
    F(c, line([(x - pw / 2, yb - h * 0.5), (x, yb - 2)], 3), porta); F(c, line([(x, yb - h * 0.5), (x - pw / 2, yb - 2)], 3), porta)
    F(c, line([(x, yb - h * 0.5), (x + pw / 2, yb - 2)], 3), porta); F(c, line([(x + pw / 2, yb - h * 0.5), (x, yb - 2)], 3), porta)
    F(c, rect(x, yb - h * 0.5, x, yb), porta)
    F(c, ell(x, yb - h * 0.76, 10, 9), "#2a1c18"); F(c, ell(x, yb - h * 0.76, 8, 7), "#e0b868")


def silo(c, x, yb, w=46, h=140, cor="#a8a8b0"):
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-1, 0), tones=5, grain=0.2, seed=x, spread=1.4)
    P(c, ell(x, yb - h, w / 2, w * 0.4) & (pix.YY <= yb - h + 2), claro(hexa(cor), 0.8), ld=(-0.5, -0.8), tones=4)
    for yy in range(int(yb - h + 20), int(yb), 22):
        c.L.shade_add(rect(x - w / 2, yy, x + w / 2, yy), (0, 0, 0), 0.25)


def fardo_feno(c, x, yb, w=34, cor="#d8b858"):
    P(c, rrect(x - w / 2, yb - w * 0.7, x + w / 2, yb, 4), cor, ld=(-0.3, -1), tones=4, grain=0.7, seed=x)
    for k in (0.3, 0.7):
        F(c, rect(x - w / 2, yb - w * 0.7 * k - 1, x + w / 2, yb - w * 0.7 * k), "#6a4a2a")
    rng = np.random.default_rng(int(x))
    for _ in range(14):
        px = x + rng.uniform(-w / 2, w / 2); F(c, line([(px, yb - w * 0.7), (px + rng.uniform(-4, 4), yb - w * 0.7 - rng.uniform(2, 6))], 1), claro(hexa(cor), 1.2))


def cerca(c, x0, x1, yb, h=40, cor="#e8e0d0", passo=36):
    for x in range(int(x0), int(x1), passo):
        P(c, rect(x, yb - h, x + 6, yb), cor, ld=(-1, 0), tones=3, grain=0.2, seed=x)
        F(c, poly([(x, yb - h), (x + 3, yb - h - 5), (x + 6, yb - h)]), cor)
    for yy in (yb - h * 0.8, yb - h * 0.4):
        P(c, rect(x0, yy, x1, yy + 4), cor, ld=(0, -1), tones=3)


def moinho(c, x, yb, h=150, cor="#d8c8a8", telhado="#7a3a2a", pas="#e8e0d0", ang=0.3):
    P(c, poly([(x - h * 0.2, yb), (x - h * 0.13, yb - h), (x + h * 0.13, yb - h), (x + h * 0.2, yb)]), cor, ld=(-0.6, -0.5), tones=4, grain=0.3, seed=x)
    P(c, poly([(x - h * 0.17, yb - h), (x, yb - h * 1.18), (x + h * 0.17, yb - h)]), telhado, ld=(-0.4, -0.8), tones=4)
    F(c, rect(x - 7, yb - 20, x + 7, yb), "#4a3022"); F(c, rect(x - 5, yb - h * 0.55, x + 5, yb - h * 0.45), "#4a3a30")
    cy = yb - h * 0.92
    for k in range(4):
        a = ang + k * math.pi / 2
        ex, ey = x + math.cos(a) * h * 0.62, cy + math.sin(a) * h * 0.62
        F(c, line([(x, cy), (ex, ey)], 2), "#5a4030")
        F(c, poly([(x + math.cos(a) * h * 0.15 - math.sin(a) * 2, cy + math.sin(a) * h * 0.15 + math.cos(a) * 2), (ex - math.sin(a) * 2, ey + math.cos(a) * 2),
                   (ex + math.sin(a) * 10, ey - math.cos(a) * 10), (x + math.cos(a) * h * 0.15 + math.sin(a) * 10, cy + math.sin(a) * h * 0.15 - math.cos(a) * 10)]), pas)
    F(c, ell(x, cy, 4, 4), "#3a2a20")


def cabana(c, x, yb, w=120, h=80, parede="#6a4a2c", telhado="#3a2a22", luz=None, porta=True):
    P(c, rect(x - w / 2, yb - h * 0.62, x + w / 2, yb), parede, ld=(-0.4, -0.9), tones=4, grain=0.4, seed=x)
    for yy in range(int(yb - h * 0.62) + 6, int(yb), 8):
        c.L.shade_add(rect(x - w / 2, yy, x + w / 2, yy), (0, 0, 0), 0.25)
    P(c, poly([(x - w / 2 - 10, yb - h * 0.6), (x, yb - h), (x + w / 2 + 10, yb - h * 0.6)]), telhado, ld=(-0.3, -1), tones=4, grain=0.3, seed=x + 3)
    if porta:
        F(c, rect(x - w * 0.1, yb - h * 0.4, x + w * 0.1, yb), "#1e1410")
    if luz:
        F(c, rect(x + w * 0.2, yb - h * 0.45, x + w * 0.4, yb - h * 0.28), hexa(luz)); F(c, rect(x + w * 0.3 - 1, yb - h * 0.45, x + w * 0.3, yb - h * 0.28), "#1e1410")
        c.L.glow(x + w * 0.3, yb - h * 0.36, w * 0.5, hexa(luz), 0.5)
        c.luz(x + w * 0.3, yb - h * 0.36, w * 0.6, hexa(luz), 0.4, "PULSO")
        c.fonte(x + w * 0.3, yb - h * 0.36, hexa(luz), 0.45, 240, prof=50, tremor=0.2)


def barraca_camping(c, x, yb, w=110, h=70, cor="#8a5a2a", cor2="#6a3a1a"):
    tenda(c, x, yb, w, h, cor, cor2, True, "#d8402a")


def canoa(c, x, y, w=100, cor="#6a4a2c"):
    P(c, poly([(x - w / 2, y - 8), (x + w / 2, y - 8), (x + w * 0.38, y + 6), (x - w * 0.38, y + 6)]), cor, ld=(0, -1), tones=4, grain=0.3, seed=x)
    F(c, line([(x - w * 0.46, y - 8), (x + w * 0.46, y - 8)], 2), claro(hexa(cor), 1.4))
    F(c, line([(x - w * 0.2, y - 14), (x + w * 0.35, y + 12)], 2), "#4a3022")
    c.L.shade_add(ell(x, y + 8, w * 0.5, 3), (200, 220, 255), 0.2)


def pier(c, x0, x1, y, cor="#5a4030", prof=26):
    P(c, rect(x0, y, x1, y + 8), cor, ld=(0, -1), tones=4, grain=0.4, seed=x0)
    for xx in range(int(x0) + 6, int(x1), 30):
        F(c, rect(xx, y + 8, xx + 6, y + 8 + prof), escuro(hexa(cor), 0.6))
        F(c, rect(xx + 3, y, xx + 3, y + 8), escuro(hexa(cor), 0.5))
    F(c, rect(x0, y + 7, x1, y + 8), escuro(hexa(cor), 0.5))


def lenha_pilha(c, x, yb, w=60, h=34, cor="#7a5030"):
    for row in range(3):
        n = 5 - row
        for k in range(n):
            P(c, ell(x - (n - 1) * 6 + k * 12, yb - 6 - row * 10, 6, 6), cor, ld=(-0.4, -0.9), tones=3, grain=0.4, seed=k + row)
            F(c, ell(x - (n - 1) * 6 + k * 12 - 3, yb - 6 - row * 10, 2.4, 3.5), claro(hexa(cor), 1.4))


def machado_toco(c, x, yb, cor="#6a4a2c"):
    P(c, ell(x, yb - 8, 15, 7) | rect(x - 15, yb - 8, x + 15, yb), cor, ld=(-0.3, -1), tones=4, grain=0.4, seed=x)
    F(c, ell(x, yb - 8, 14, 5), claro(hexa(cor), 1.4)); F(c, ell(x, yb - 8, 7, 2.5), escuro(hexa(cor), 0.8))
    F(c, line([(x + 4, yb - 10), (x + 14, yb - 34)], 2), "#4a3220")
    F(c, poly([(x + 8, yb - 36), (x + 22, yb - 38), (x + 20, yb - 24), (x + 11, yb - 26)]), "#8a8a96")


def cortina(c, x0, x1, y0, y1, cor="#c83a3a", xadrez=None, laco="#f0e0b0", aberta=0.28):
    """Duas cortinas laterais amarradas (ao redor de uma janela entre x0 e x1)."""
    w = (x1 - x0) * aberta
    for (a, b) in ((x0 - 4, x0 + w), (x1 - w, x1 + 4)):
        m = rect(a, y0, b, y1)
        P(c, m, cor, ld=(-0.8, 0), tones=4, grain=0.15, seed=a)
        for xx in np.linspace(a, b, 6):
            c.L.shade_add(rect(xx, y0, xx, y1), (0, 0, 0), 0.18)
        if xadrez:
            for yy in range(int(y0), int(y1), 10):
                c.L.shade_add(rect(a, yy, b, yy + 2), hexa(xadrez), 0.22)
        F(c, ell((a + b) / 2, y0 + (y1 - y0) * 0.62, 5, 3), laco)
    P(c, rect(x0 - 12, y0 - 6, x1 + 12, y0), "#5a3c28", ld=(0, -1), tones=3)


def relogio_parede(c, x, y, r=16, cor="#6a4428", face="#f4ecd8"):
    P(c, ell(x, y, r, r), cor, ld=(-0.5, -0.8), tones=4)
    F(c, ell(x, y, r - 3, r - 3), face)
    for k in range(12):
        a = k * math.pi / 6
        F(c, line([(x + math.cos(a) * (r - 5), y + math.sin(a) * (r - 5)), (x + math.cos(a) * (r - 3), y + math.sin(a) * (r - 3))], 1), "#2a1a10")
    F(c, line([(x, y), (x + 1, y - r * 0.55)], 1), "#2a1a10"); F(c, line([(x, y), (x + r * 0.4, y + 2)], 1), "#2a1a10")


def cadeira_balanco(c, x, yb, cor="#7a5030", almofada="#c83a3a"):
    F(c, rect(x - 18, yb - 2, x + 18, yb), escuro(hexa(cor), 0.7))
    F(c, ell(x, yb + 1, 26, 3) & (pix.YY >= yb - 1), cor)
    P(c, rect(x - 14, yb - 22, x + 12, yb - 17), cor, ld=(0, -1), tones=3)
    P(c, rect(x - 14, yb - 46, x - 10, yb - 18), cor, ld=(-1, 0), tones=3)
    for k in range(3):
        F(c, rect(x - 14 + k * 3, yb - 46, x - 12 + k * 3, yb - 22), claro(hexa(cor), 1.2)) if False else None
    P(c, rrect(x - 13, yb - 44, x - 5, yb - 26, 3), almofada, ld=(-0.3, -1), tones=3)
    F(c, rect(x + 10, yb - 16, x + 13, yb - 4), cor); F(c, rect(x - 14, yb - 16, x - 11, yb - 4), cor)


def espantalho(c, x, yb, h=90):
    F(c, rect(x - 2, yb - h, x + 2, yb), "#5a3c28"); F(c, rect(x - 30, yb - h * 0.72, x + 30, yb - h * 0.72 + 3), "#5a3c28")
    P(c, poly([(x - 9, yb - h * 0.76), (x + 9, yb - h * 0.76), (x + 11, yb - h * 0.3), (x - 11, yb - h * 0.3)]), "#4a6aa8", ld=(-0.3, -0.9), tones=3, grain=0.3, seed=x)
    P(c, ell(x, yb - h * 0.9, 9, 9), "#e0c070", ld=(-0.3, -0.9), tones=3, grain=0.3, seed=x + 1)
    P(c, poly([(x - 14, yb - h * 0.95), (x + 14, yb - h * 0.95), (x + 6, yb - h * 1.15), (x - 6, yb - h * 1.15)]), "#6a4a2a", ld=(-0.3, -1), tones=3)
    for dx in (-5, 5):
        F(c, ell(x + dx, yb - h * 0.9, 1.5, 1.5), "#2a1a10")
    for dx, dy in ((-30, 0), (30, 0), (-18, 14), (18, 14)):
        F(c, line([(x + dx * 0.9, yb - h * 0.7), (x + dx, yb - h * 0.7 + dy + 8)], 1), "#d8b858")


def trigal(c, x0, x1, base, h=28, cor="#d8b048", seed=3):
    rng = np.random.default_rng(seed)
    for _ in range(int((x1 - x0) * 0.9)):
        x = rng.uniform(x0, x1); hh = h * rng.uniform(0.6, 1.0)
        F(c, line([(x, base), (x + rng.uniform(-2, 2), base - hh)], 1), cor if rng.random() < 0.7 else escuro(hexa(cor), 0.7))
        F(c, ell(x, base - hh, 1.5, 3), claro(hexa(cor), 1.2))


def ferramentas_parede(c, x, y, cor="#8a8a96", cabo="#6a4a2c"):
    F(c, line([(x, y), (x, y + 60)], 2), cabo)
    for dx in (-6, -2, 2, 6):
        F(c, line([(x + dx, y), (x + dx, y - 12)], 1), cor)
    F(c, rect(x - 7, y - 1, x + 7, y + 1), cor)
    F(c, line([(x + 22, y + 4), (x + 22, y + 64)], 2), cabo)
    P(c, poly([(x + 14, y + 4), (x + 30, y + 4), (x + 28, y - 10), (x + 16, y - 10)]), cor, ld=(-0.4, -0.8), tones=3)
    F(c, line([(x + 46, y + 58), (x + 46, y - 4)], 2), cabo)
    F(c, ell(x + 46, y - 8, 7, 4), cor)


# ================================================================================================ JAPONES
def piso_tatame(c, base="#c8b878", borda="#3a4a2a", seed=3, haze=None):
    """Piso de tatames (camada chao): esteiras retangulares com borda escura e junta, em perspectiva leve."""
    m = rect(0, YH, pix.W, pix.H)
    rp = np.array(pix.ramp(hexa(base), 5), np.float32)
    nrows = 6
    ys = [YH + (pix.H - YH) * (k / nrows) ** 1.4 for k in range(nrows + 1)]
    nz = noise(seed, 5, 2)
    for k in range(nrows):
        ya, yb = int(round(ys[k])), int(round(ys[k + 1]))
        if yb <= ya:
            continue
        tw = 150 * (0.55 + 0.9 * (k + 0.5) / nrows)
        off = (k * 0.5 * tw + seed * 31) % tw
        X = pix.XX[ya:yb]; Y = pix.YY[ya:yb]
        tid = np.floor((X + off) / tw).astype(int)
        fx = ((X + off) % tw) / tw
        fy = (Y - ya) / max(1, yb - ya)
        h = (np.sin(tid * 91.3 + k * 17.7 + seed) * 43758.5453) % 1.0
        tone = 2.0 + h * 0.25 + (nz[ya:yb] - 0.5) * 0.5 + (np.floor((Y - ya) / 2.0) % 2) * 0.1
        idx = np.clip(np.floor(tone + (pix.BAYER[ya:yb] - 0.5) * 0.6), 0, 4).astype(int)
        img = rp[idx]
        jn = (np.minimum(fx, 1 - fx) < 1.6 / tw) | (fy > 1 - 1.6 / max(1, yb - ya))
        img[jn] = np.array(hexa(borda), np.float32)
        c.L.rgb[ya:yb] = img; c.L.a[ya:yb] = 255; c.L.solid[ya:yb] = True
    if haze:
        col, k, dep = haze
        d = np.clip(1 - (pix.YY - YH) / dep, 0, 1) ** 1.4
        kk = (d * k)[..., None]
        c.L.rgb = np.where(m[..., None], c.L.rgb * (1 - kk) + np.array(hexa(col), np.float32) * kk, c.L.rgb)


def rack_katanas(c, x, yb, n=3, w=90, cor="#4a2c1c", aco="#c8d0dc"):
    P(c, rect(x - w / 2, yb - 10, x + w / 2, yb), cor, ld=(0, -1), tones=3)
    for k in range(n):
        yy = yb - 22 - k * 20
        P(c, rect(x - w * 0.4, yy, x + w * 0.4, yy + 4), cor, ld=(0, -1), tones=3)
        F(c, rect(x - w * 0.34, yy - 3, x + w * 0.24, yy - 1), "#1a1a22")
        F(c, rect(x + w * 0.24, yy - 4, x + w * 0.34, yy - 1), "#b8402a")
        F(c, rect(x - w * 0.34, yy - 4, x - w * 0.34 + 4, yy), "#c89a3a")
    F(c, rect(x - w * 0.42, yb - 22 - (n - 1) * 20 - 10, x - w * 0.42 + 4, yb), cor); F(c, rect(x + w * 0.38, yb - 22 - (n - 1) * 20 - 10, x + w * 0.38 + 4, yb), cor)
    F(c, line([(x - w * 0.3, yb - 14 - (n - 1) * 20), (x + w * 0.3, yb - 15 - (n - 1) * 20)], 1), hexa(aco))


def katana_kake(c, x, yb, cor="#2a1a10"):
    """Suporte de espada de mesa (duas pecas) com katana embainhada."""
    P(c, rect(x - 18, yb - 4, x + 18, yb), cor, ld=(0, -1), tones=3)
    P(c, poly([(x - 14, yb - 4), (x - 10, yb - 18), (x - 6, yb - 18), (x - 4, yb - 4)]), cor, ld=(-1, 0), tones=3)
    P(c, poly([(x + 14, yb - 4), (x + 10, yb - 26), (x + 6, yb - 26), (x + 4, yb - 4)]), cor, ld=(-1, 0), tones=3)
    F(c, line([(x - 24, yb - 20), (x + 26, yb - 28)], 3), "#14141c"); F(c, line([(x - 22, yb - 20), (x - 14, yb - 21)], 3), "#b8402a")
    F(c, ell(x - 14, yb - 21, 3, 5), "#c89a3a")


def boneco_treino(c, x, yb, h=90, cor="#8a6a40"):
    P(c, rect(x - 5, yb - h, x + 5, yb), cor, ld=(-1, 0), tones=4, grain=0.4, seed=x)
    for dy in (0.62, 0.5):
        F(c, line([(x - 22, yb - h * dy), (x + 8, yb - h * dy)], 4), cor)
    F(c, line([(x + 6, yb - h * 0.8), (x + 24, yb - h * 0.76)], 4), cor)
    P(c, rrect(x - 10, yb - h * 1.02, x + 10, yb - h * 0.9, 3), claro(hexa(cor), 1.1), ld=(-0.5, -0.8), tones=3)
    P(c, rect(x - 18, yb - 8, x + 18, yb), escuro(hexa(cor), 0.7), ld=(0, -1), tones=3)
    for k in range(3):
        F(c, rect(x - 5, yb - h * 0.9 + k * 12, x + 5, yb - h * 0.9 + k * 12 + 2), "#d8c8a0")


def alvo_treino(c, x, yb, r=22):
    F(c, line([(x - 14, yb), (x, yb - r * 1.6)], 3), "#5a3c28"); F(c, line([(x + 14, yb), (x, yb - r * 1.6)], 3), "#5a3c28")
    cy = yb - r * 1.9
    P(c, ell(x, cy, r, r), "#e8d8a8", ld=(-0.3, -0.9), tones=3)
    for rr, col in ((r * 0.78, "#2a2a30"), (r * 0.58, "#e8d8a8"), (r * 0.4, "#c83a3a"), (r * 0.18, "#e8d8a8")):
        F(c, ell(x, cy, rr, rr), col)
    F(c, line([(x + 3, cy - 2), (x + 20, cy - 14)], 1), "#5a3c28")


def futon(c, x, yb, w=150, cor="#e8e0d0", colcha="#3a5a8a"):
    P(c, rrect(x - w / 2, yb - 12, x + w / 2, yb, 5), cor, ld=(0, -1), tones=3, grain=0.2, seed=x)
    P(c, rrect(x - w / 2 + 28, yb - 17, x + w / 2 - 2, yb - 4, 5), colcha, ld=(-0.2, -1), tones=4, grain=0.2, seed=x + 2)
    for k in range(4):
        F(c, rect(x - w / 2 + 40 + k * 22, yb - 15, x - w / 2 + 42 + k * 22, yb - 6), claro(hexa(colcha), 1.3))
    P(c, rrect(x - w / 2 + 4, yb - 18, x - w / 2 + 28, yb - 8, 4), "#f4f0e8", ld=(0, -1), tones=3)


def mesa_baixa(c, x, yb, w=130, h=22, tampo="#6a4428", perna="#3a2616", toalha=None):
    for dx in (-w / 2 + 8, w / 2 - 14):
        P(c, rect(x + dx, yb - h, x + dx + 6, yb), perna, ld=(-1, 0), tones=3)
    P(c, poly([(x - w / 2 + 10, yb - h - 8), (x + w / 2 - 10, yb - h - 8), (x + w / 2, yb - h + 6), (x - w / 2, yb - h + 6)]), tampo, ld=(-0.3, -1), tones=4, grain=0.3, seed=x)
    P(c, rect(x - w / 2, yb - h + 6, x + w / 2, yb - h + 12), escuro(hexa(tampo), 0.7), ld=(0, -1), tones=3)
    if toalha:
        F(c, poly([(x - w * 0.3, yb - h - 7), (x + w * 0.3, yb - h - 7), (x + w * 0.4, yb - h + 5), (x - w * 0.4, yb - h + 5)]), toalha)
    return yb - h - 4


def almofada_zabuton(c, x, yb, w=40, cor="#a83a3a"):
    P(c, rrect(x - w / 2, yb - 9, x + w / 2, yb, 4), cor, ld=(-0.2, -1), tones=4, grain=0.2, seed=x)
    F(c, line([(x - w / 2 + 3, yb - 8), (x + w / 2 - 3, yb - 8)], 1), claro(hexa(cor), 1.3))


def andon(c, x, yb, h=44, luz="#ffcf80", forca=0.45):
    """Lanterna de papel de piso (quadro de madeira + papel que brilha)."""
    P(c, rect(x - 11, yb - h, x + 11, yb - 4), "#3a2616", ld=(-1, 0), tones=3)
    F(c, rect(x - 8, yb - h + 4, x + 8, yb - 8), hexa(luz))
    for dy in (14, 28):
        F(c, rect(x - 8, yb - h + dy, x + 8, yb - h + dy + 1), "#3a2616")
    F(c, rect(x - 13, yb - 5, x + 13, yb), "#3a2616"); F(c, rect(x - 13, yb - h - 3, x + 13, yb - h + 1), "#3a2616")
    c.L.glow(x, yb - h * 0.5, h * 1.2, hexa(luz), 0.6)
    c.luz(x, yb - h * 0.5, h * 1.3, hexa(luz), forca, "PULSO")
    c.fonte(x, yb - h * 0.5, hexa(luz), forca * 0.9, 260, prof=30, tremor=0.3)


def kakejiku(c, x, y, w=36, h=96, papel="#e8dcc0", moldura="#4a3022", tinta="#1a1a22", sel=None):
    F(c, rect(x - 2, y - 6, x + w + 2, y - 3), "#3a2616")
    P(c, rect(x - 3, y - 3, x + w + 3, y + h + 3), moldura, ld=(-0.4, -0.9), tones=3)
    P(c, rect(x, y, x + w, y + h), papel, ld=(0, -1), tones=3, grain=0.3, seed=x)
    rng = np.random.default_rng(int(x))
    pts = [(x + w * 0.5 + rng.uniform(-8, 8), y + 10)]
    for k in range(4):
        pts.append((x + w * 0.5 + rng.uniform(-10, 10), pts[-1][1] + h * 0.2))
    F(c, line(pts, 4), tinta)
    F(c, rect(x + w - 10, y + h - 14, x + w - 3, y + h - 7), sel or "#c83a3a")


def biombo(c, x, yb, w=150, h=100, cor="#e8dcc0", moldura="#3a2616", motivo="#4a7a4a"):
    n = 3
    for k in range(n):
        xa = x - w / 2 + k * w / n
        P(c, poly([(xa, yb - h + (k % 2) * 4), (xa + w / n, yb - h + ((k + 1) % 2) * 4), (xa + w / n, yb), (xa, yb)]), cor, ld=(0.2 * (-1) ** k, -0.8), tones=3, grain=0.2, seed=x + k)
        F(c, line([(xa + 6, yb - 12), (xa + w / n - 8, yb - h + 20)], 1), motivo)
        F(c, ell(xa + w / (2 * n), yb - h * 0.5, 8, 6), motivo)
        F(c, rect(xa, yb - h + (k % 2) * 4, xa + 2, yb), moldura)
    F(c, rect(x + w / 2 - 2, yb - h, x + w / 2, yb), moldura)


def glicinia_cacho(c, x, y, comp=60, cor="#a07ad8", cor2="#d8b8f8", seed=0):
    rng = np.random.default_rng(abs(int(seed or x)))
    F(c, line([(x, y), (x + rng.uniform(-2, 2), y + 6)], 1), "#4a3a2a")
    for k in range(int(comp / 3)):
        t = k / max(1, comp / 3)
        ww = (1 - t) * 7 + 1
        yy = y + 4 + k * 3
        for dx in (-1, 0, 1):
            F(c, ell(x + dx * ww * 0.5 + rng.uniform(-1.5, 1.5), yy, 1.8 + (1 - t) * 1.6, 2.2), cor if rng.random() < 0.65 else cor2)


def arvore_glicinia(c, x, yb, h=170, tronco="#3a2a2a", cor="#a07ad8", cor2="#d8b8f8", folha="#2a5a3a", seed=0, cachos=22, glow=0.0):
    rng = np.random.default_rng(abs(int(seed or x)))
    P(c, poly([(x - h * 0.05, yb), (x - h * 0.025, yb - h * 0.55), (x + h * 0.025, yb - h * 0.55), (x + h * 0.06, yb)]), tronco, ld=(-1, 0), tones=4, grain=0.5, seed=x)
    for sg in (-1, 1):
        F(c, line([(x, yb - h * 0.5), (x + sg * h * 0.32, yb - h * 0.72)], 5), tronco)
        F(c, line([(x + sg * h * 0.32, yb - h * 0.72), (x + sg * h * 0.5, yb - h * 0.68)], 3), tronco)
    P(c, ell(x, yb - h * 0.78, h * 0.5, h * 0.17), folha, ld=(-0.4, -0.9), tones=4, grain=0.5, seed=x)
    P(c, ell(x - h * 0.28, yb - h * 0.7, h * 0.26, h * 0.12), folha, ld=(-0.4, -0.9), tones=4, grain=0.5, seed=x + 1)
    P(c, ell(x + h * 0.28, yb - h * 0.7, h * 0.26, h * 0.12), folha, ld=(-0.4, -0.9), tones=4, grain=0.5, seed=x + 2)
    for k in range(cachos):
        px = x + rng.uniform(-h * 0.5, h * 0.5)
        py = yb - h * 0.7 + (rng.uniform(0, 1) * h * 0.1)
        glicinia_cacho(c, px, py, rng.uniform(h * 0.25, h * 0.5), cor, cor2, seed=k + int(x))
    if glow:
        c.L.glow(x, yb - h * 0.55, h * 0.6, hexa(cor), glow, ry=h * 0.35)


def telhado_beiral(c, x0, x1, y, h=30, cor="#3a4a5a", cumeeira="#2a3644", borda="#1a2230", curva=10):
    """Telhado japones visto de frente: trapezio com beiral curvado e linhas de telhas."""
    P(c, poly([(x0 - curva * 2, y + h), (x0 + 10, y), (x1 - 10, y), (x1 + curva * 2, y + h)]), cor, ld=(0, -1), tones=4, grain=0.3, seed=x0)
    for k in range(1, 5):
        yy = y + h * k / 5
        c.L.shade_add(line([(x0 - curva * 2 * k / 5 + 4, yy), (x1 + curva * 2 * k / 5 - 4, yy)], 1), (0, 0, 0), 0.25)
    P(c, rect(x0 + 6, y - 5, x1 - 6, y + 1), cumeeira, ld=(0, -1), tones=3)
    F(c, rect(x0 - curva * 2, y + h - 3, x1 + curva * 2, y + h + 1), hexa(borda))


def casa_vila(c, x, yb, w=110, h=100, parede="#c8b090", telhado="#3a4a5a", luz="#ffcf80", andares=2, seed=0):
    ah = (h - 30) / andares
    for k in range(andares):
        ww = w * (1 - 0.14 * k)
        ya = yb - (k + 1) * ah - 4 * k; yb2 = yb - k * ah - 4 * k
        P(c, rect(x - ww / 2, ya, x + ww / 2, yb2), parede, ld=(-0.4, -0.9), tones=4, grain=0.3, seed=x + k)
        F(c, rect(x - ww / 2, ya, x - ww / 2 + 3, yb2), "#4a3022"); F(c, rect(x + ww / 2 - 3, ya, x + ww / 2, yb2), "#4a3022")
        for j in range(2):
            jx = x - ww * 0.3 + j * ww * 0.45
            F(c, rect(jx, ya + ah * 0.25, jx + ww * 0.22, ya + ah * 0.75), hexa(luz))
            F(c, rect(jx + ww * 0.11 - 1, ya + ah * 0.25, jx + ww * 0.11, ya + ah * 0.75), "#4a3022")
            c.L.glow(jx + ww * 0.11, ya + ah * 0.5, ww * 0.3, hexa(luz), 0.3)
        telhado_beiral(c, x - ww / 2, x + ww / 2, ya - 8, 14, telhado, escuro(hexa(telhado), 0.8))


def barraca_macarrao(c, x, yb, w=200, cor="#6a4428", noren="#c83a3a", vapor_luz="#ffcf80"):
    # balcao com cortina noren e telhado
    P(c, rect(x - w / 2, yb - 120, x - w / 2 + 6, yb), cor, ld=(-1, 0), tones=3); P(c, rect(x + w / 2 - 6, yb - 120, x + w / 2, yb), cor, ld=(-1, 0), tones=3)
    P(c, poly([(x - w / 2 - 12, yb - 108), (x - w / 2 + 6, yb - 128), (x + w / 2 - 6, yb - 128), (x + w / 2 + 12, yb - 108)]), "#3a2a22", ld=(0, -1), tones=3, grain=0.3, seed=x)
    for k in range(5):
        xa = x - w / 2 + 14 + k * (w - 28) / 5
        P(c, rect(xa, yb - 108, xa + (w - 28) / 5 - 3, yb - 66), noren, ld=(0, -1), tones=3)
        F(c, rect(xa + 8, yb - 96, xa + 12, yb - 80), "#f0e8d8")
    P(c, rect(x - w / 2, yb - 44, x + w / 2, yb - 36), "#8a5a30", ld=(0, -1), tones=3, grain=0.3, seed=2)
    P(c, rect(x - w / 2 + 4, yb - 36, x + w / 2 - 4, yb), "#4a2c1c", ld=(0, -1), tones=3)
    for dx in (-0.3, 0.1, 0.35):
        F(c, ell(x + dx * w, yb - 48, 10, 3), "#f0e8d8"); F(c, ell(x + dx * w, yb - 49, 8, 2), "#c8802a")
    lanterna_papel(c, x - w / 2 + 6, yb - 100, 10, "#ff6a40", fio=0, forca=0.5)
    lanterna_papel(c, x + w / 2 - 6, yb - 100, 10, "#ff6a40", fio=0, forca=0.5)


def quadro_missoes(c, x, y, w=150, h=100, cor="#6a4428"):
    P(c, rect(x - 4, y - 4, x + w + 4, y + h + 4), cor, ld=(-0.4, -0.9), tones=3)
    P(c, rect(x, y, x + w, y + h), "#a88858", ld=(-0.2, -0.9), tones=3, grain=0.5, seed=x)
    rng = np.random.default_rng(int(x))
    for r in range(3):
        for k in range(5):
            px = x + 8 + k * (w - 16) / 5; py = y + 8 + r * (h - 10) / 3
            F(c, rect(px, py, px + 16, py + 26), "#f0e8d0"); F(c, rect(px, py + 8, px + 16, py + 10), "#c83a3a" if rng.random() < 0.5 else "#2a2a30")
            F(c, rect(px + 3, py + 14, px + 13, py + 15), "#8a7a60"); F(c, rect(px + 3, py + 19, px + 11, py + 20), "#8a7a60")
            F(c, ell(px + 8, py + 1, 1.5, 1.5), "#2a2a30")


def pergaminhos_pilha(c, x, yb, n=4, cor="#f0e8d0"):
    for k in range(n):
        F(c, line([(x - 14, yb - 4 - k * 5), (x + 14, yb - 4 - k * 5)], 4), cor)
        F(c, ell(x - 14, yb - 4 - k * 5, 3, 3), "#c8a860"); F(c, ell(x + 14, yb - 4 - k * 5, 3, 3), "#c8a860")
        F(c, rect(x - 4, yb - 6 - k * 5, x - 2, yb - 2 - k * 5), "#c83a3a")


def lamparinas_cordao(c, x0, x1, y, n=8, sag=14, cor="#ff6a40", forca=0.35):
    pts = [(x0 + (x1 - x0) * i / 24, y + sag * math.sin(math.pi * i / 24)) for i in range(25)]
    F(c, line(pts, 1), "#1a1a22")
    for k in range(n):
        i = int((k + 0.5) / n * 24)
        px, py = pts[i]
        lanterna_papel(c, px, py + 9, 8, cor, fio=0, luz=(k % 4 == 0), forca=forca)


# ================================================================================================ NOIR extras
def piso_xadrez(c, c1="#d8d0c0", c2="#3a3a46", tile=64, seed=0, haze=None, brilho=0.0):
    """Piso xadrez em perspectiva leve (linhas horizontais; colunas escalonam)."""
    m = rect(0, YH, pix.W, pix.H)
    nrows = 7
    ys = [YH + (pix.H - YH) * (k / nrows) ** 1.5 for k in range(nrows + 1)]
    a = np.array(hexa(c1), np.float32); b = np.array(hexa(c2), np.float32)
    for k in range(nrows):
        ya, yb = int(round(ys[k])), int(round(ys[k + 1]))
        if yb <= ya:
            continue
        tw = tile * (0.5 + 0.95 * (k + 0.5) / nrows)
        off = (pix.W / 2) % tw
        X = pix.XX[ya:yb]
        tid = np.floor((X - off) / tw).astype(int)
        img = np.where(((tid + k) % 2 == 0)[..., None], a, b)
        fy = (pix.YY[ya:yb] - ya) / max(1, yb - ya)
        img = img * (1 - 0.08 * fy[..., None])
        c.L.rgb[ya:yb] = img; c.L.a[ya:yb] = 255; c.L.solid[ya:yb] = True
        c.L.rgb[yb - 1] *= 0.8
    if haze:
        col, kk, dep = haze
        d = np.clip(1 - (pix.YY - YH) / dep, 0, 1) ** 1.4
        k2 = (d * kk)[..., None]
        c.L.rgb = np.where(m[..., None], c.L.rgb * (1 - k2) + np.array(hexa(col), np.float32) * k2, c.L.rgb)


def cabide_chapeu(c, x, yb, h=110, cor="#3a2a1c"):
    F(c, rect(x - 2, yb - h, x + 2, yb), cor)
    P(c, ell(x, yb, 12, 4), cor, ld=(0, -1), tones=3)
    for sg in (-1, 1):
        F(c, line([(x, yb - h + 6), (x + sg * 12, yb - h - 2)], 2), cor)
    # chapeu fedora e casaco
    P(c, ell(x + 10, yb - h - 4, 11, 3), "#4a4a56", ld=(0, -1), tones=3)
    P(c, poly([(x + 3, yb - h - 5), (x + 7, yb - h - 14), (x + 14, yb - h - 14), (x + 18, yb - h - 5)]), "#3a3a46", ld=(-0.3, -1), tones=3)
    P(c, poly([(x - 14, yb - h + 4), (x - 4, yb - h + 2), (x - 2, yb - h * 0.35), (x - 22, yb - h * 0.3)]), "#5a4a3a", ld=(-0.5, -0.5), tones=4, grain=0.3, seed=x)


def poltrona(c, x, yb, w=64, cor="#6a2a2a", dir=1):
    P(c, rrect(x - w / 2, yb - 34, x + w / 2, yb - 8, 6), cor, ld=(-0.3, -1), tones=4, grain=0.25, seed=x)
    P(c, rrect(x - w / 2 - 6, yb - 32, x - w / 2 + 8, yb - 4, 5), claro(hexa(cor), 1.1), ld=(-0.5, -0.5), tones=3)
    P(c, rrect(x + w / 2 - 8, yb - 32, x + w / 2 + 6, yb - 4, 5), claro(hexa(cor), 1.1), ld=(-0.5, -0.5), tones=3)
    P(c, rrect(x - w / 2 + (-4 if dir > 0 else 4), yb - 62, x + w / 2 + (-14 if dir > 0 else 14), yb - 30, 7), cor, ld=(-0.3, -1), tones=4, grain=0.25, seed=x + 1)
    for dx in (-w / 2 + 2, w / 2 - 6):
        F(c, rect(x + dx, yb - 8, x + dx + 4, yb), "#2a1a10")


def vitrola(c, x, yb, cor="#4a2a1a"):
    P(c, rect(x - 22, yb - 34, x + 22, yb), cor, ld=(-0.4, -0.9), tones=4, grain=0.3, seed=x)
    P(c, ell(x, yb - 36, 18, 5), "#14141c", ld=(0, -1), tones=3)
    F(c, ell(x, yb - 36, 3, 1.5), "#c8a050"); F(c, line([(x + 14, yb - 44), (x + 3, yb - 37)], 1), "#aab4c4")
    P(c, poly([(x - 14, yb - 42), (x - 36, yb - 70), (x - 22, yb - 74), (x - 8, yb - 44)]), "#c8a050", ld=(-0.5, -0.8), tones=4)


def caixa_dagua(c, x, yb, w=70, h=80, cor="#5a4a3a"):
    for dx in (-w * 0.4, w * 0.4):
        F(c, rect(x + dx - 2, yb - h * 0.55, x + dx + 2, yb), "#2a2a32")
    F(c, line([(x - w * 0.4, yb - h * 0.5), (x + w * 0.4, yb - 4)], 1), "#2a2a32"); F(c, line([(x + w * 0.4, yb - h * 0.5), (x - w * 0.4, yb - 4)], 1), "#2a2a32")
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb - h * 0.5), cor, ld=(-0.8, -0.3), tones=5, grain=0.3, seed=x)
    for k in range(1, 4):
        F(c, rect(x - w / 2, yb - h * 0.5 - k * h * 0.12, x + w / 2, yb - h * 0.5 - k * h * 0.12 + 1), "#2a2218")
    P(c, poly([(x - w / 2 - 4, yb - h), (x, yb - h - w * 0.32), (x + w / 2 + 4, yb - h)]), escuro(hexa(cor), 0.7), ld=(-0.4, -0.9), tones=4)


def antena_tv(c, x, yb, h=90, cor="#2a2a32"):
    F(c, rect(x - 1, yb - h, x + 1, yb), cor)
    for k in range(4):
        yy = yb - h + k * 14
        F(c, line([(x - 18 + k * 2, yy), (x + 18 - k * 2, yy)], 1), cor)
    F(c, line([(x, yb - h), (x - 20, yb)], 1), cor); F(c, line([(x, yb - h), (x + 20, yb)], 1), cor)


def ventilacao(c, x, yb, w=60, h=40, cor="#6a6a72"):
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-0.6, -0.6), tones=4, grain=0.2, seed=x)
    F(c, ell(x, yb - h, w * 0.3, 5), claro(hexa(cor), 1.2))
    for k in range(5):
        F(c, rect(x - w / 2 + 6, yb - h * 0.8 + k * 6, x + w / 2 - 6, yb - h * 0.8 + k * 6 + 2), escuro(hexa(cor), 0.4))


def guarda_chuva(c, x, yb, cor="#2a2a3a"):
    F(c, line([(x, yb), (x - 6, yb - 52)], 2), "#4a3a2a")
    P(c, poly([(x - 6, yb - 52), (x - 26, yb - 34), (x - 20, yb - 36), (x - 12, yb - 38), (x - 6, yb - 36), (x + 4, yb - 38), (x + 12, yb - 34)]), cor, ld=(-0.4, -0.8), tones=3)


def pegadas_poca(c, cx, cy, rx, ry, luz="#ff4a5a", fundo_="#10141e"):
    """Poca de chuva que reflete uma luz colorida (usar na camada chao)."""
    chaos.poca(c, cx, cy, rx, ry, cor=fundo_, brilho=luz, seed=int(cx))


def vending(c, x, yb, w=46, h=88, cor="#c83a3a", luz="#bfe8c8"):
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-0.5, -0.8), tones=4, grain=0.2, seed=x)
    F(c, rect(x - w / 2 + 4, yb - h + 8, x + w / 2 - 12, yb - h * 0.32), "#14202a")
    for r in range(3):
        for k in range(3):
            F(c, rect(x - w / 2 + 6 + k * 9, yb - h + 12 + r * 17, x - w / 2 + 12 + k * 9, yb - h + 24 + r * 17), ["#d8d0a0", "#58a8d8", "#e8803a"][(r + k) % 3])
    c.L.glow(x - 4, yb - h * 0.62, w * 0.9, hexa(luz), 0.5, ry=h * 0.45)
    F(c, rect(x + w / 2 - 10, yb - h + 10, x + w / 2 - 4, yb - h + 40), "#2a2a32")
    F(c, rect(x - w / 2 + 6, yb - h * 0.22, x + w / 2 - 6, yb - h * 0.12), "#14141a")
    c.luz(x, yb - h * 0.6, w * 1.3, hexa(luz), 0.35, "PULSO")
    c.fonte(x, yb - h * 0.6, hexa(luz), 0.4, 240, prof=30, tremor=0.5)


def bomba_gas(c, x, yb, cor="#c83a3a"):
    P(c, rect(x - 14, yb - 64, x + 14, yb), cor, ld=(-0.5, -0.8), tones=4, grain=0.2, seed=x)
    F(c, rect(x - 10, yb - 58, x + 10, yb - 42), "#14202a"); F(c, rect(x - 8, yb - 54, x + 8, yb - 48), "#58e88a")
    F(c, rect(x - 16, yb - 68, x + 16, yb - 64), "#2a2a32"); F(c, rect(x - 17, yb - 4, x + 17, yb), "#2a2a32")
    F(c, line([(x + 14, yb - 36), (x + 26, yb - 30), (x + 26, yb - 10)], 2), "#14141a")


def porta_motel(c, x, y, yb=345, luz="#ffcf70", n=1, cor="#6a3a3a", aceso=True):
    P(c, rect(x - 16, y, x + 16, yb), cor, ld=(-0.5, -0.8), tones=4, grain=0.3, seed=x)
    F(c, rect(x - 11, y + 8, x + 11, y + 30), hexa(luz) if aceso else "#14202a")
    F(c, rect(x - 11, y + 8, x + 11, y + 10), "#2a2a32")
    for k in range(n):
        F(c, rect(x - 6 + k * 5, y + 38, x - 3 + k * 5, y + 46), "#e8e0d0")
    F(c, ell(x + 11, y + (yb - y) * 0.55, 2, 2), "#c8a050")
    if aceso:
        c.L.glow(x, y + 20, 40, hexa(luz), 0.35)


def motel_predio(c, x0, x1, yb, h=110, cor="#5a4a58", telhado="#2a2430"):
    P(c, rect(x0, yb - h, x1, yb), cor, ld=(-0.2, -0.9), tones=4, grain=0.35, seed=x0)
    P(c, rect(x0 - 6, yb - h - 8, x1 + 6, yb - h + 2), telhado, ld=(0, -1), tones=3)
    F(c, rect(x0, yb - 8, x1, yb - 6), "#2a2430")
    n = int((x1 - x0) / 80)
    for k in range(n):
        xx = x0 + 40 + k * 80
        porta_motel(c, xx, yb - h + 30, yb - 4, "#ffcf70" if k % 3 else "#c84a4a", k + 1, "#6a3a4a", aceso=(k % 4 != 2))
        F(c, rect(xx - 34, yb - h + 48, xx - 22, yb - h + 70), "#14202a")
    F(c, rect(x0, yb - h + 22, x1, yb - h + 24), "#2a2430")


def letreiro_poste(c, x, yb, h=170, w=84, hh=56, cor="#ff3a8a", cor2="#58e8ff", forca=0.6):
    F(c, rect(x - 3, yb - h, x + 3, yb), "#1a1a22"); F(c, rect(x - 9, yb - 6, x + 9, yb), "#1a1a22")
    neon_placa(c, x - w / 2, yb - h - hh * 0.6, w, hh, cor, "barras", forca)
    neon_placa(c, x - w / 2 + 4, yb - h + hh * 0.5, w - 8, 26, cor2, "seta", forca * 0.8)


def bar_neon_tubo(c, x0, y0, x1, y1, cor="#ff3a5a", w=2):
    F(c, line([(x0, y0), (x1, y1)], w), "#ffe8f0")
    c.L.glow((x0 + x1) / 2, (y0 + y1) / 2, max(abs(x1 - x0), abs(y1 - y0)) * 0.7 + 10, hexa(cor), 0.5, ry=18)


# ================================================================================================ ACAMPAMENTO NOTURNO
def nevoa(c, ys=(300, 340, 380), cor="#8ab0c0", k=0.22, passo=90, raio=110, ry=18, x1=None):
    x1 = pix.W if x1 is None else x1
    for i, y in enumerate(ys):
        for x in range(0, int(x1) + 1, passo):
            c.L.glow(x + 40 * i, y, raio, hexa(cor), k, ry=ry)


def cervo_cabeca(c, x, y, cor="#7a5a3a", madeira="#4a3022"):
    P(c, poly([(x - 14, y + 26), (x - 8, y), (x + 8, y), (x + 14, y + 26)]), madeira, ld=(-0.4, -0.9), tones=3)
    P(c, poly([(x - 9, y + 4), (x + 9, y + 4), (x + 6, y + 30), (x, y + 38), (x - 6, y + 30)]), cor, ld=(-0.4, -0.9), tones=4, grain=0.3, seed=x)
    F(c, ell(x - 3, y + 14, 1.4, 1.4), "#14100c"); F(c, ell(x + 3, y + 14, 1.4, 1.4), "#14100c"); F(c, ell(x, y + 36, 3, 2), "#14100c")
    for sg in (-1, 1):
        F(c, ell(x + sg * 9, y + 6, 4, 6), cor)
        pts = [(x + sg * 6, y + 2), (x + sg * 14, y - 12), (x + sg * 12, y - 28)]
        F(c, line(pts, 2), "#d8c8a0")
        F(c, line([(x + sg * 14, y - 12), (x + sg * 24, y - 18)], 2), "#d8c8a0"); F(c, line([(x + sg * 13, y - 20), (x + sg * 21, y - 28)], 1), "#d8c8a0")


def beliche(c, x, yb, w=150, cor="#6a4a2c", colcha1="#7a2a2a", colcha2="#2a4a6a"):
    for dx in (-w / 2, w / 2 - 8):
        P(c, rect(x + dx, yb - 118, x + dx + 8, yb), cor, ld=(-1, 0), tones=3, grain=0.3, seed=x)
    for y, col in ((yb - 38, colcha1), (yb - 92, colcha2)):
        P(c, rect(x - w / 2, y, x + w / 2, y + 8), cor, ld=(0, -1), tones=3)
        P(c, rrect(x - w / 2 + 8, y - 12, x + w / 2 - 8, y, 4), col, ld=(0, -1), tones=3, grain=0.2, seed=y)
        P(c, rrect(x - w / 2 + 6, y - 16, x - w / 2 + 30, y - 4, 4), "#d8d0c0", ld=(0, -1), tones=3)
    for k in range(5):
        F(c, rect(x + w / 2 - 6, yb - 90 + k * 12, x + w / 2 + 6, yb - 88 + k * 12), escuro(hexa(cor), 0.7))


def pele_urso(c, x, y, rx=70, ry=16, cor="#4a3222"):
    P(c, ell(x, y, rx, ry), cor, ld=(0, -1), tones=4, grain=0.6, seed=x)
    for dx in (-rx * 0.85, rx * 0.85):
        for dy in (-1, 1):
            F(c, ell(x + dx, y + dy * ry * 0.7, 9, 5), cor)
    F(c, ell(x + rx * 0.9, y, 10, 8), cor); F(c, ell(x + rx * 1.0, y, 3, 3), "#14100c")


def mesa_piquenique(c, x, yb, w=260, cor="#6a4a2c"):
    ty = yb - 40
    P(c, poly([(x - w / 2 + 10, ty - 4), (x + w / 2 - 10, ty - 4), (x + w / 2, ty + 12), (x - w / 2, ty + 12)]), cor, ld=(-0.3, -1), tones=4, grain=0.4, seed=x)
    P(c, rect(x - w / 2 + 6, ty + 12, x + w / 2 - 6, ty + 18), escuro(hexa(cor), 0.7), ld=(0, -1), tones=3)
    for dx in (-w * 0.36, w * 0.36):
        F(c, line([(x + dx, ty + 16), (x + dx - 14, yb)], 4), escuro(hexa(cor), 0.7)); F(c, line([(x + dx, ty + 16), (x + dx + 14, yb)], 4), escuro(hexa(cor), 0.7))
    for sg in (-1, 1):
        P(c, rect(x - w / 2 + 10, yb - 26 + (0 if sg < 0 else 0), x + w / 2 - 10, yb - 20), cor, ld=(0, -1), tones=3) if False else None
    return ty - 2


# ================================================================================================ LUXO
def tela_grafico(c, x, y, w=90, h=54, cor="#58e88a", seed=0, cima=True, fundo_="#0a1420"):
    P(c, rrect(x - 3, y - 3, x + w + 3, y + h + 3, 3), "#1a1a22", ld=(0, -1), tones=2)
    F(c, rect(x, y, x + w, y + h), fundo_)
    rng = np.random.default_rng(seed or int(x))
    for k in range(1, 4):
        F(c, rect(x, y + k * h / 4, x + w, y + k * h / 4), "#1e2e3e")
    v = h * 0.7
    n = int(w / 7)
    prev = None
    for i in range(n):
        v += rng.uniform(-6, 6) - (3 if cima else -3) * 0.4 * -1
        v = max(6, min(h - 6, v - (1.4 if cima else -1.4)))
        px = x + 4 + i * 7
        top = y + h - v - rng.uniform(2, 6); bot = y + h - v + rng.uniform(2, 6)
        col = cor if rng.random() < 0.6 else "#ff4a5a"
        F(c, line([(px + 1, top - 3), (px + 1, bot + 3)], 1), col); F(c, rect(px - 1, top, px + 3, bot), col)
        if prev:
            F(c, line([prev, (px + 1, y + h - v)], 1), "#ffe890")
        prev = (px + 1, y + h - v)
    c.L.glow(x + w / 2, y + h / 2, w * 0.8, hexa(cor), 0.35, ry=h)
    c.luz(x + w / 2, y + h / 2, w * 1.0, hexa(cor), 0.3, "PULSO") if w > 60 else None


def ticker(c, x0, x1, y, h=14, cor="#58e88a", seed=0):
    F(c, rect(x0, y, x1, y + h), "#0a1420"); F(c, rect(x0, y, x1, y + 1), "#2a2a36"); F(c, rect(x0, y + h, x1, y + h + 1), "#2a2a36")
    rng = np.random.default_rng(seed or int(x0))
    xx = x0 + 6
    while xx < x1 - 24:
        col = cor if rng.random() < 0.6 else "#ff4a5a"
        for k in range(int(rng.integers(3, 5))):
            F(c, rect(xx + k * 4, y + 4, xx + k * 4 + 2, y + 10), col)
        F(c, poly([(xx + 20, y + 10), (xx + 24, y + 4), (xx + 28, y + 10)]), col)
        xx += 40
    c.L.glow((x0 + x1) / 2, y + h / 2, (x1 - x0) * 0.4, hexa(cor), 0.25, ry=14)


def topiario(c, x, yb, h=64, forma="esfera", cor="#2a7a3a", vaso="#c8b8a0"):
    P(c, poly([(x - 14, yb), (x - 10, yb - 18), (x + 10, yb - 18), (x + 14, yb)]), vaso, ld=(-0.5, -0.8), tones=4, grain=0.2, seed=x)
    F(c, rect(x - 2, yb - 26, x + 2, yb - 18), "#4a3022")
    if forma == "esfera":
        P(c, ell(x, yb - 18 - h * 0.45, h * 0.42, h * 0.42), cor, ld=(-0.4, -0.8), tones=4, grain=0.5, seed=x)
    elif forma == "cone":
        P(c, poly([(x - h * 0.3, yb - 22), (x, yb - 22 - h), (x + h * 0.3, yb - 22)]), cor, ld=(-0.4, -0.8), tones=4, grain=0.5, seed=x)
    else:
        P(c, ell(x, yb - 22 - h * 0.2, h * 0.34, h * 0.22), cor, ld=(-0.4, -0.8), tones=4, grain=0.5, seed=x)
        P(c, ell(x, yb - 22 - h * 0.6, h * 0.22, h * 0.2), cor, ld=(-0.4, -0.8), tones=4, grain=0.5, seed=x + 1)
        P(c, ell(x, yb - 22 - h * 0.92, h * 0.12, h * 0.12), cor, ld=(-0.4, -0.8), tones=4, grain=0.5, seed=x + 2)


def portao_ferro(c, x0, x1, yb, h=110, cor="#1e1e26", ouro="#d8b04a"):
    n = int((x1 - x0) / 12)
    F(c, rect(x0, yb - h * 0.85, x1, yb - h * 0.85 + 3), cor); F(c, rect(x0, yb - 14, x1, yb - 11), cor)
    for k in range(n + 1):
        xx = x0 + k * 12
        F(c, rect(xx, yb - h, xx + 2, yb), cor)
        F(c, poly([(xx - 2, yb - h + 6), (xx + 1, yb - h - 4), (xx + 4, yb - h + 6)]), ouro)
    for xx in (x0 - 4, x1 - 2):
        P(c, rect(xx - 6, yb - h - 14, xx + 10, yb), "#8a8a96", ld=(-0.6, -0.5), tones=4, grain=0.3, seed=xx)
        F(c, ell(xx + 2, yb - h - 20, 9, 9), ouro)


def mansao_fundo(c, x, yb, w=340, h=190, cor="#d8c8a8", telhado="#4a4a5a", luz="#ffd890"):
    P(c, rect(x - w / 2, yb - h * 0.7, x + w / 2, yb), cor, ld=(-0.3, -0.9), tones=4, grain=0.3, seed=x)
    P(c, poly([(x - w / 2 - 10, yb - h * 0.7), (x - w * 0.3, yb - h * 0.92), (x + w * 0.3, yb - h * 0.92), (x + w / 2 + 10, yb - h * 0.7)]), telhado, ld=(-0.3, -1), tones=4, grain=0.3, seed=x + 1)
    # frontao + colunas
    P(c, poly([(x - w * 0.2, yb - h * 0.7), (x, yb - h), (x + w * 0.2, yb - h * 0.7)]), claro(hexa(cor), 1.05), ld=(-0.3, -1), tones=3)
    for k in range(-2, 3):
        P(c, rect(x + k * w * 0.075 - 4, yb - h * 0.7, x + k * w * 0.075 + 4, yb), claro(hexa(cor), 1.1), ld=(-1, 0), tones=4)
    for r in range(2):
        for k in range(-3, 4):
            if abs(k) < 2 and r == 1:
                continue
            jx = x + k * w * 0.12 + (w * 0.06 if abs(k) >= 2 else 0) * (1 if k > 0 else -1)
            if abs(k) < 2:
                continue
            F(c, rect(jx - 7, yb - h * 0.62 + r * h * 0.26, jx + 7, yb - h * 0.62 + r * h * 0.26 + 26), hexa(luz))
            F(c, rect(jx - 1, yb - h * 0.62 + r * h * 0.26, jx, yb - h * 0.62 + r * h * 0.26 + 26), "#4a3a2a")
            c.L.glow(jx, yb - h * 0.62 + r * h * 0.26 + 13, 28, hexa(luz), 0.3)
    F(c, rect(x - w * 0.06, yb - h * 0.34, x + w * 0.06, yb), "#3a2a20")
    for sx in range(-3, 4):
        F(c, rect(x - 30 + sx * 10, yb - 4 - abs(sx) // 3, x - 22 + sx * 10, yb), claro(hexa(cor), 1.15)) if False else None


def quadro_moldura(c, x0, y0, x1, y1, cena="paisagem", ouro="#d8b04a"):
    P(c, rect(x0 - 6, y0 - 6, x1 + 6, y1 + 6), ouro, ld=(-0.5, -0.8), tones=4, grain=0.2, seed=x0)
    F(c, rect(x0 - 2, y0 - 2, x1 + 2, y1 + 2), escuro(hexa(ouro), 0.6))
    if cena == "paisagem":
        c.L.paint_v(rect(x0, y0, x1, y1), hx("#7aa8d8"), hx("#d8d098"), y0=int(y0), y1=int(y1))
        F(c, poly([(x0, y1), (x0 + (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.5), (x0 + (x1 - x0) * 0.6, y1)]), "#4a6a4a")
        F(c, poly([(x0 + (x1 - x0) * 0.4, y1), (x0 + (x1 - x0) * 0.75, y0 + (y1 - y0) * 0.4), (x1, y1)]), "#5a7a5a")
        F(c, ell(x0 + (x1 - x0) * 0.78, y0 + (y1 - y0) * 0.22, 5, 5), "#f8e8a0")
    elif cena == "retrato":
        F(c, rect(x0, y0, x1, y1), "#3a2a22")
        cx = (x0 + x1) / 2
        F(c, ell(cx, y0 + (y1 - y0) * 0.38, (x1 - x0) * 0.2, (y1 - y0) * 0.2), "#e0c070")
        F(c, poly([(cx - (x1 - x0) * 0.32, y1), (cx - (x1 - x0) * 0.2, y0 + (y1 - y0) * 0.6), (cx + (x1 - x0) * 0.2, y0 + (y1 - y0) * 0.6), (cx + (x1 - x0) * 0.32, y1)]), "#1e2a5a")
        F(c, rect(cx - 6, y0 + (y1 - y0) * 0.6, cx + 6, y0 + (y1 - y0) * 0.68), "#c83a3a")
    else:
        F(c, rect(x0, y0, x1, y1), "#6a2a3a")
        for k in range(4):
            F(c, ell(x0 + (x1 - x0) * (0.2 + 0.2 * k), y0 + (y1 - y0) * (0.3 + 0.15 * (k % 2)), 8, 12), ["#e8c040", "#2a5a9a", "#e8e0d0", "#58a878"][k])


def cadeira_alta(c, x, yb, cor="#6a2a2a", madeira="#3a2216", dir=1):
    for dx in (-9, 6):
        F(c, rect(x + dx, yb - 22, x + dx + 3, yb), madeira)
    P(c, rrect(x - 11, yb - 28, x + 11, yb - 20, 3), cor, ld=(0, -1), tones=3)
    bx = x - 11 if dir > 0 else x + 5
    P(c, rrect(bx, yb - 70, bx + 7, yb - 26, 3), cor, ld=(-1, 0), tones=3)
    P(c, rect(bx - 1, yb - 72, bx + 8, yb - 68), madeira, ld=(0, -1), tones=3)


def limusine(c, x, yb, w=230, cor="#14141c"):
    P(c, rrect(x - w / 2, yb - 34, x + w / 2, yb - 8, 8), cor, ld=(-0.2, -1), tones=4, grain=0.15, seed=x)
    P(c, poly([(x - w * 0.3, yb - 34), (x - w * 0.22, yb - 52), (x + w * 0.24, yb - 52), (x + w * 0.34, yb - 34)]), cor, ld=(-0.2, -1), tones=4)
    for k in range(4):
        F(c, rect(x - w * 0.27 + k * w * 0.15, yb - 50, x - w * 0.15 + k * w * 0.15, yb - 36), "#3a4a5a")
    for dx in (-0.32, 0.32):
        P(c, ell(x + dx * w, yb - 8, 13, 13), "#0a0a10", ld=(-0.4, -0.9), tones=3); F(c, ell(x + dx * w, yb - 8, 6, 6), "#c8c8d0")
    F(c, ell(x + w * 0.46, yb - 24, 4, 3), "#ffe8a0"); F(c, rect(x - w / 2, yb - 12, x + w / 2, yb - 10), "#c8a050")


# ================================================================================================ CAPRICHO (rodada 2)
def _rng(seed):
    return np.random.default_rng(abs(int(seed)) % (2 ** 31))


def lambril(c, y0=262, y1=345, cor="#5a3a22", tipo="painel", topo=None, seed=1, passo=64):
    """Barra de parede (lambri/azulejo/ripado) entre y0 e y1 com guarda-po no topo e rodape escuro."""
    w = pix.W
    P(c, rect(0, y0, w, y1), cor, ld=(0, -1), tones=3, grain=0.35, seed=seed)
    if tipo == "painel":
        for x in range(0, w, passo):
            F(c, rect(x, y0 + 6, x + 1, y1 - 8), escuro(hexa(cor), 0.55))
            P(c, rect(x + 6, y0 + 12, x + passo - 6, y1 - 14), claro(hexa(cor), 1.06), ld=(-0.4, -0.8), tones=3, grain=0.25, seed=x + seed)
            F(c, rect(x + 6, y1 - 14, x + passo - 6, y1 - 13), escuro(hexa(cor), 0.5))
    elif tipo == "ripado":
        for x in range(0, w, 7):
            F(c, rect(x, y0 + 4, x, y1 - 6), escuro(hexa(cor), 0.6))
            F(c, rect(x + 1, y0 + 4, x + 1, y1 - 6), claro(hexa(cor), 1.12))
    elif tipo == "azulejo":
        for x in range(0, w, 16):
            F(c, rect(x, y0, x, y1), escuro(hexa(cor), 0.78))
        for y in range(int(y0), int(y1), 16):
            F(c, rect(0, y, w, y), escuro(hexa(cor), 0.78))
        r = _rng(seed)
        for _ in range(26):
            x = int(r.integers(0, w // 16)) * 16; y = y0 + int(r.integers(0, max(1, (y1 - y0) // 16))) * 16
            F(c, rect(x + 3, y + 3, x + 12, y + 12), claro(hexa(cor), 1.2))
    elif tipo == "tijolo":
        for y in range(int(y0), int(y1), 10):
            F(c, rect(0, y, w, y), escuro(hexa(cor), 0.6))
            for x in range(((y // 10) % 2) * 12, w, 24):
                F(c, rect(x, y, x, y + 10), escuro(hexa(cor), 0.6))
    P(c, rect(0, y0 - 5, w, y0 + 1), topo or claro(hexa(cor), 1.35), ld=(0, -1), tones=3)
    P(c, rect(0, y1 - 9, w, y1), escuro(hexa(cor), 0.6), ld=(0, -1), tones=3)
    F(c, rect(0, y1 - 9, w, y1 - 9), claro(hexa(cor), 1.2))


def friso_topo(c, y=0, h=16, cor="#3a2616", cor2="#c89a3a", dentes=True):
    """Moldura de teto com dentilhao e fio de cor."""
    P(c, rect(0, y, pix.W, y + h), cor, ld=(0, -1), tones=3, grain=0.2, seed=3)
    F(c, rect(0, y + h - 3, pix.W, y + h - 2), cor2)
    if dentes:
        for x in range(0, pix.W, 12):
            F(c, rect(x + 2, y + 3, x + 7, y + h - 6), claro(hexa(cor), 1.25))


def friso_parede(c, y, cor="#c89a3a", cor2="#3a2616", tipo="greca", w=None):
    """Faixa ornamental horizontal (greca / ondas / dentes / folhas)."""
    w = w or pix.W
    F(c, rect(0, y - 3, w, y + 7), cor2)
    F(c, rect(0, y - 3, w, y - 3), cor)
    F(c, rect(0, y + 7, w, y + 7), cor)
    for x in range(4, w, 14):
        if tipo == "greca":
            F(c, line([(x, y + 4), (x, y), (x + 8, y), (x + 8, y + 4), (x + 4, y + 4), (x + 4, y + 2)], 1), cor)
        elif tipo == "ondas":
            F(c, ell(x, y + 2 + (x // 14 % 2), 5, 2), cor)
        elif tipo == "dentes":
            F(c, poly([(x, y - 1), (x + 6, y - 1), (x + 3, y + 5)]), cor)
        else:
            F(c, ell(x, y + 2, 4, 2), cor); F(c, rect(x - 6, y + 2, x + 6, y + 2), cor)


def luz_janela(c, x, y, r=90, cor="#ffe8b0", forca=0.5, solar=False, prof=60, tremor=0.15):
    """Luz viva de uma janela/lua/sol visivel + fonte para tingir o mascote."""
    c.luz(x, y, r, hexa(cor), forca, "PULSO")
    c.fonte(x, y, hexa(cor), min(1.0, forca * 1.1), r * 4.5, prof=prof, tremor=tremor, solar=solar)


def poeira_feixe(c, pts, cor="#fff0c0", k=0.2):
    """Raio de luz (feixe) assado; pts = poligono do feixe."""
    c.L.shaft(pts, hexa(cor), k, 3)


# ---- objetos miudos de historia ------------------------------------------------------------
def miudeza(c, kind, x, yb, cor=None, s=1.0):
    """Objeto pequeno apoiado em yb: caneca livro pilha_livros vaso garrafa frasco pote vela relogio caixa trofeu planta cranio
    moeda papel chave lupa cachimbo xicara bule ovo penas martelo cartas dado."""
    k = kind
    if k == "caneca" or k == "xicara":
        co = cor or "#e8e0d0"
        P(c, rrect(x - 4 * s, yb - 7 * s, x + 4 * s, yb, 1), co, ld=(-0.5, -0.8), tones=3)
        F(c, line([(x + 4 * s, yb - 5 * s), (x + 7 * s, yb - 4 * s), (x + 4 * s, yb - 2 * s)], 1), co)
        F(c, rect(x - 3 * s, yb - 7 * s, x + 3 * s, yb - 6 * s), "#4a2a1a")
    elif k == "livro" or k == "pilha_livros":
        n = 3 if k == "pilha_livros" else 1
        cs = [cor or "#a83a3a", "#3a5a8a", "#4a7a4a", "#c8a040"]
        for i in range(n):
            wv = (12 - i * 2) * s
            P(c, rect(x - wv / 2, yb - (i + 1) * 4 * s, x + wv / 2, yb - i * 4 * s), cs[i % 4], ld=(0, -1), tones=3)
            F(c, rect(x - wv / 2 + 1, yb - (i + 1) * 4 * s + 1, x + wv / 2 - 1, yb - (i + 1) * 4 * s + 1), "#f0e8d0")
    elif k == "vaso":
        co = cor or "#8a5a3a"
        P(c, poly([(x - 6 * s, yb - 14 * s), (x + 6 * s, yb - 14 * s), (x + 8 * s, yb - 6 * s), (x + 4 * s, yb), (x - 4 * s, yb), (x - 8 * s, yb - 6 * s)]), co, ld=(-0.5, -0.8), tones=4)
        F(c, rect(x - 7 * s, yb - 16 * s, x + 7 * s, yb - 14 * s), claro(hexa(co), 1.2))
    elif k == "garrafa":
        co = cor or "#3a7a4a"
        P(c, rrect(x - 3 * s, yb - 12 * s, x + 3 * s, yb, 1), co, ld=(-0.6, -0.5), tones=3)
        F(c, rect(x - 1 * s, yb - 18 * s, x + 1 * s, yb - 12 * s), co); F(c, rect(x - 1 * s, yb - 19 * s, x + 1 * s, yb - 18 * s), "#c8a050")
        F(c, rect(x - 2 * s, yb - 8 * s, x + 2 * s, yb - 4 * s), "#e8e0c0")
    elif k == "frasco":
        co = cor or "#58e8a8"
        P(c, ell(x, yb - 5 * s, 5 * s, 5 * s), co, ld=(-0.5, -0.8), tones=3)
        F(c, rect(x - 2 * s, yb - 13 * s, x + 2 * s, yb - 8 * s), "#d8e8e8"); F(c, rect(x - 3 * s, yb - 14 * s, x + 3 * s, yb - 13 * s), "#8a5a3a")
    elif k == "pote":
        co = cor or "#c8a060"
        P(c, rrect(x - 6 * s, yb - 8 * s, x + 6 * s, yb, 2), co, ld=(-0.5, -0.8), tones=3)
        F(c, rect(x - 7 * s, yb - 10 * s, x + 7 * s, yb - 8 * s), claro(hexa(co), 1.25))
    elif k == "vela":
        F(c, rect(x - 2 * s, yb - 9 * s, x + 2 * s, yb), cor or "#f0e8d0")
        F(c, ell(x, yb - 11 * s, 1.5 * s, 2.5 * s), "#ffd060")
        c.L.glow(x, yb - 11 * s, 12 * s, hx("#ffcf70"), 0.5)
        c.luz(x, yb - 11 * s, 22 * s, hx("#ffcf70"), 0.25, "CHAMA")
    elif k == "relogio":
        P(c, rrect(x - 6 * s, yb - 12 * s, x + 6 * s, yb, 2), cor or "#6a4428", ld=(-0.5, -0.8), tones=3)
        F(c, ell(x, yb - 6 * s, 4 * s, 4 * s), "#f4ecd8"); F(c, line([(x, yb - 6 * s), (x, yb - 9 * s)], 1), "#2a1a10"); F(c, line([(x, yb - 6 * s), (x + 2 * s, yb - 5 * s)], 1), "#2a1a10")
    elif k == "caixa":
        co = cor or "#8a6038"
        P(c, rect(x - 8 * s, yb - 9 * s, x + 8 * s, yb), co, ld=(-0.5, -0.8), tones=3, grain=0.3, seed=x)
        F(c, rect(x - 8 * s, yb - 5 * s, x + 8 * s, yb - 5 * s), escuro(hexa(co), 0.6)); F(c, rect(x - 2 * s, yb - 6 * s, x + 2 * s, yb - 4 * s), "#c8a040")
    elif k == "trofeu":
        co = cor or "#e0b840"
        P(c, poly([(x - 5 * s, yb - 14 * s), (x + 5 * s, yb - 14 * s), (x + 3 * s, yb - 7 * s), (x - 3 * s, yb - 7 * s)]), co, ld=(-0.5, -0.8), tones=3)
        F(c, rect(x - 1 * s, yb - 7 * s, x + 1 * s, yb - 3 * s), co); F(c, rect(x - 5 * s, yb - 3 * s, x + 5 * s, yb), "#4a3022")
        F(c, line([(x - 5 * s, yb - 13 * s), (x - 8 * s, yb - 10 * s), (x - 4 * s, yb - 8 * s)], 1), co); F(c, line([(x + 5 * s, yb - 13 * s), (x + 8 * s, yb - 10 * s), (x + 4 * s, yb - 8 * s)], 1), co)
    elif k == "planta":
        F(c, rrect(x - 5 * s, yb - 7 * s, x + 5 * s, yb, 1), cor or "#a8602a")
        for dx, dy in ((-5, 10), (-2, 14), (2, 13), (5, 9)):
            F(c, line([(x, yb - 7 * s), (x + dx * s, yb - (7 + dy) * s)], 1), "#3a8a3a")
            F(c, ell(x + dx * s, yb - (7 + dy) * s, 2.5 * s, 3 * s), "#5ab85a")
    elif k == "cranio":
        F(c, ell(x, yb - 6 * s, 6 * s, 5 * s), cor or "#e8e0d0"); F(c, rect(x - 3 * s, yb - 3 * s, x + 3 * s, yb), cor or "#e8e0d0")
        F(c, ell(x - 2.5 * s, yb - 6 * s, 1.6 * s, 1.8 * s), "#1a1a22"); F(c, ell(x + 2.5 * s, yb - 6 * s, 1.6 * s, 1.8 * s), "#1a1a22")
    elif k == "moeda":
        for i, dx in enumerate((-4, 0, 4)):
            F(c, ell(x + dx * s, yb - 1.5 * s - (i % 2) * 2 * s, 3 * s, 1.6 * s), cor or "#e8c040")
    elif k == "papel":
        F(c, poly([(x - 8 * s, yb), (x + 8 * s, yb), (x + 6 * s, yb - 3 * s), (x - 6 * s, yb - 3 * s)]), cor or "#efe6cf")
        F(c, rect(x - 4 * s, yb - 2 * s, x + 3 * s, yb - 2 * s), "#7a7a80")
    elif k == "chave":
        F(c, ell(x - 4 * s, yb - 2 * s, 2.5 * s, 2.5 * s), cor or "#d8b040"); F(c, line([(x - 2 * s, yb - 2 * s), (x + 7 * s, yb - 2 * s)], 1), cor or "#d8b040"); F(c, rect(x + 5 * s, yb - 2 * s, x + 6 * s, yb), cor or "#d8b040")
    elif k == "lupa":
        F(c, ell(x, yb - 8 * s, 5 * s, 5 * s) & ~ell(x, yb - 8 * s, 3.5 * s, 3.5 * s), "#8a6a30"); F(c, ell(x, yb - 8 * s, 3.5 * s, 3.5 * s), "#bfe0f0")
        F(c, line([(x + 3 * s, yb - 5 * s), (x + 9 * s, yb)], 2), "#4a2a1a")
    elif k == "cachimbo":
        F(c, line([(x - 7 * s, yb - 3 * s), (x + 3 * s, yb - 3 * s)], 1), "#4a2a1a"); F(c, rrect(x + 2 * s, yb - 8 * s, x + 7 * s, yb - 2 * s, 1), "#6a3a1a")
    elif k == "bule":
        co = cor or "#4a6a8a"
        P(c, ell(x, yb - 5 * s, 7 * s, 5 * s), co, ld=(-0.5, -0.8), tones=3); F(c, rect(x - 2 * s, yb - 11 * s, x + 2 * s, yb - 9 * s), co)
        F(c, line([(x + 6 * s, yb - 6 * s), (x + 11 * s, yb - 9 * s)], 2), co)
    elif k == "ovo":
        F(c, ell(x, yb - 4 * s, 3 * s, 4 * s), cor or "#f0e8d0"); F(c, ell(x + 6 * s, yb - 3 * s, 3 * s, 3.5 * s), cor or "#e8d8b0")
    elif k == "penas":
        F(c, line([(x - 3 * s, yb), (x - 3 * s, yb - 12 * s)], 1), "#e8e0d0"); F(c, poly([(x - 3 * s, yb - 12 * s), (x + 3 * s, yb - 8 * s), (x - 1 * s, yb - 4 * s)]), cor or "#e8e0d0")
    elif k == "martelo":
        F(c, line([(x, yb), (x, yb - 12 * s)], 2), "#6a4a2c"); F(c, rect(x - 5 * s, yb - 15 * s, x + 5 * s, yb - 11 * s), "#8a8a96")
    elif k == "cartas":
        F(c, rect(x - 7 * s, yb - 2 * s, x + 2 * s, yb), "#f0e8d0"); F(c, poly([(x - 3 * s, yb - 2 * s), (x + 6 * s, yb - 3 * s), (x + 7 * s, yb - 1 * s), (x - 2 * s, yb)]), "#e8dcc0"); F(c, ell(x + 3 * s, yb - 2 * s, 1.5 * s, 1.5 * s), "#c83a3a")
    elif k == "dado":
        F(c, rect(x - 3 * s, yb - 6 * s, x + 3 * s, yb), "#f0e8d0"); F(c, ell(x, yb - 3 * s, 1, 1), "#1a1a22")


def prateleira(c, x, y, w=90, itens=("livro", "vaso", "caneca"), cor="#5a3a22", seed=0, sombra=True):
    """Prateleira de parede com objetos pequenos distribuidos."""
    P(c, rect(x, y, x + w, y + 4), cor, ld=(0, -1), tones=3, grain=0.2, seed=x)
    F(c, rect(x, y + 4, x + w, y + 5), escuro(hexa(cor), 0.5))
    for bx in (x + 6, x + w - 10):
        F(c, poly([(bx, y + 4), (bx + 4, y + 4), (bx, y + 12)]), escuro(hexa(cor), 0.8))
    n = len(itens)
    for i, it in enumerate(itens):
        miudeza(c, it, x + (i + 0.5) * w / n, y, None)


def quadro_grupo(c, x, y, cenas=("paisagem", "retrato", "abstrato"), cor="#d8b04a", esc=1.0):
    """Tres a quatro quadros penduraveis em arranjo de galeria."""
    layouts = [(0, 0, 38, 30), (46, 6, 30, 38), (14, 40, 28, 22), (50, 50, 24, 18)]
    for (dx, dy, ww, hh), cena in zip(layouts, cenas):
        quadro_moldura(c, x + dx * esc, y + dy * esc, x + (dx + ww) * esc, y + (dy + hh) * esc, cena, cor)


def planta_vaso(c, x, yb, h=60, tipo="samambaia", vaso="#a8602a", folha="#3a8a3a", folha2="#5ab85a"):
    """Planta de interior em vaso (samambaia/palmeira/cacto/bonsai/girassol)."""
    P(c, poly([(x - 11, yb - 20), (x + 11, yb - 20), (x + 8, yb), (x - 8, yb)]), vaso, ld=(-0.5, -0.8), tones=4, grain=0.2, seed=x)
    F(c, rect(x - 12, yb - 23, x + 12, yb - 19), claro(hexa(vaso), 1.2))
    base = yb - 22
    r = _rng(x)
    if tipo == "samambaia":
        for k in range(9):
            a = -2.6 + k * 0.33
            ex = x + math.cos(a) * h * 0.55; ey = base + math.sin(a) * h * 0.75
            F(c, line([(x, base), ((x + ex) / 2, (base + ey) / 2 - 6), (ex, ey)], 2), folha)
            for t in np.linspace(0.3, 0.95, 6):
                px = x + (ex - x) * t; py = base + (ey - base) * t - 6 * math.sin(t * math.pi)
                F(c, ell(px, py, 3, 1.6), folha2 if k % 2 else folha)
    elif tipo == "palmeira":
        F(c, line([(x, base), (x + 2, base - h * 0.7)], 3), "#6a4a2a")
        for k in range(7):
            a = -2.9 + k * 0.45
            ex = x + 2 + math.cos(a) * h * 0.45; ey = base - h * 0.7 + math.sin(a) * h * 0.3 + 6
            P(c, poly([(x + 2, base - h * 0.72), ((x + 2 + ex) / 2, (base - h * 0.78 + ey) / 2 - 6), (ex, ey), ((x + 2 + ex) / 2, (base - h * 0.78 + ey) / 2 + 2)]), folha if k % 2 else folha2, ld=(-0.3, -0.8), tones=3)
    elif tipo == "cacto":
        P(c, rrect(x - 5, base - h * 0.8, x + 5, base, 4), folha, ld=(-0.7, -0.4), tones=4)
        P(c, rrect(x - 14, base - h * 0.5, x - 8, base - h * 0.2, 3), folha, ld=(-0.7, -0.4), tones=3); F(c, rect(x - 14, base - h * 0.25, x - 4, base - h * 0.2), folha)
        P(c, rrect(x + 8, base - h * 0.62, x + 14, base - h * 0.3, 3), folha, ld=(-0.7, -0.4), tones=3); F(c, rect(x + 4, base - h * 0.35, x + 14, base - h * 0.3), folha)
        F(c, ell(x, base - h * 0.8, 2, 2), "#e86a9a")
    elif tipo == "bonsai":
        F(c, line([(x, base), (x - 3, base - h * 0.4), (x + 5, base - h * 0.6)], 3), "#4a3022")
        for dx, dy, rx in ((-12, 0.5, 14), (10, 0.68, 13), (-2, 0.85, 12)):
            P(c, ell(x + dx, base - h * dy, rx, 8), folha, ld=(-0.4, -0.9), tones=4, grain=0.4, seed=x + dx)
    elif tipo == "girassol":
        for dx in (-9, 0, 9):
            F(c, line([(x + dx * 0.4, base), (x + dx, base - h * 0.8)], 2), "#3a7a2a")
            for k in range(8):
                a = k * math.pi / 4
                F(c, ell(x + dx + math.cos(a) * 6, base - h * 0.8 + math.sin(a) * 6, 3, 2), "#f0c030")
            F(c, ell(x + dx, base - h * 0.8, 4, 4), "#6a3a1a")


def tapete_tema(c, y0, y1, x0, x1, tipo="persa", cor="#7a1e2a", cor2="#e0b840", cor3="#2a1018", franjas=None):
    """Tapete/esteira com motivo do tema (substitui a faixa de losangos): persa oval trancado xadrez listras ondas pele folhas."""
    L = c.L
    cy = (y0 + y1) / 2
    r = _rng(x0 + y0)
    if tipo == "oval":
        for k, co in enumerate((cor3, cor, cor2, cor, cor2, cor)):
            sh = k * 0.11
            P(c, ell((x0 + x1) / 2, cy, (x1 - x0) / 2 * (1 - sh), (y1 - y0) / 2 * (1 - sh)), co, ld=(0, -1), tones=3, grain=0.3, seed=k + x0)
        for x in range(int(x0 + 20), int(x1 - 20), 9):
            F(c, line([(x, cy - 2), (x + 4, cy + 2)], 1), cor3)
        return
    P(c, rect(x0, y0, x1, y1), cor, ld=(0, -1), tones=3, grain=0.3, seed=x0)
    F(c, rect(x0, y0, x1, y0 + 2), cor2); F(c, rect(x0, y1 - 2, x1, y1), cor2)
    F(c, rect(x0 + 5, y0 + 5, x1 - 5, y0 + 6), cor3); F(c, rect(x0 + 5, y1 - 6, x1 - 5, y1 - 5), cor3)
    F(c, rect(x0, y0, x0 + 2, y1), cor2); F(c, rect(x1 - 2, y0, x1, y1), cor2)
    if tipo == "persa":
        mx = (x0 + x1) / 2
        F(c, ell(mx, cy, (x1 - x0) * 0.2, (y1 - y0) * 0.36), cor3)
        F(c, ell(mx, cy, (x1 - x0) * 0.17, (y1 - y0) * 0.3), cor2)
        F(c, ell(mx, cy, (x1 - x0) * 0.13, (y1 - y0) * 0.22), cor)
        F(c, poly([(mx, cy - (y1 - y0) * 0.2), (mx + 12, cy), (mx, cy + (y1 - y0) * 0.2), (mx - 12, cy)]), cor2)
        for sx in (-1, 1):
            for xx in range(int(x0 + 16), int((x1 - x0) * 0.28 + x0), 18):
                xp = xx if sx < 0 else x1 - (xx - x0)
                F(c, ell(xp, cy, 3, 3), cor2); F(c, ell(xp, cy - 14, 2, 2), cor3); F(c, ell(xp, cy + 14, 2, 2), cor3)
        for xx in range(int(x0 + 10), int(x1 - 10), 20):
            F(c, ell(xx, y0 + 12, 2, 2), cor2); F(c, ell(xx, y1 - 12, 2, 2), cor2)
    elif tipo == "xadrez":
        for xx in range(int(x0 + 6), int(x1 - 6), 14):
            F(c, rect(xx, y0 + 7, xx + 4, y1 - 7), escuro(hexa(cor), 0.75))
        for yy in range(int(y0 + 10), int(y1 - 8), 14):
            F(c, rect(x0 + 6, yy, x1 - 6, yy + 3), claro(hexa(cor), 1.25))
        F(c, rect(x0 + 6, cy - 1, x1 - 6, cy + 1), cor2)
    elif tipo == "listras":
        for k, yy in enumerate(np.linspace(y0 + 8, y1 - 8, 5)):
            F(c, rect(x0 + 4, yy, x1 - 4, yy + 3), cor2 if k % 2 == 0 else cor3)
    elif tipo == "ondas":
        for k in range(3):
            pts = [(x, cy + (k - 1) * 12 + 4 * math.sin(x / 14 + k)) for x in range(int(x0 + 6), int(x1 - 6), 4)]
            F(c, line(pts, 2), cor2 if k != 1 else cor3)
    elif tipo == "pele":
        F(c, ell((x0 + x1) / 2, cy, (x1 - x0) * 0.46, (y1 - y0) * 0.42), claro(hexa(cor), 0.9))
        for _ in range(16):
            F(c, ell(r.uniform(x0 + 20, x1 - 20), r.uniform(y0 + 10, y1 - 10), r.uniform(4, 9), r.uniform(2, 5)), cor3)
    elif tipo == "folhas":
        for _ in range(26):
            px, py = r.uniform(x0 + 10, x1 - 10), r.uniform(y0 + 8, y1 - 8)
            F(c, ell(px, py, 5, 2.5), cor2 if r.random() < 0.5 else cor3)
            F(c, line([(px - 5, py), (px + 5, py)], 1), cor3)
    elif tipo == "mapa":
        F(c, rect(x0 + 8, y0 + 8, x1 - 8, y1 - 8), claro(hexa(cor), 1.1))
        pts = [(x0 + 30, cy)] + [(x, cy + r.uniform(-8, 8)) for x in range(int(x0 + 50), int(x1 - 30), 24)]
        F(c, line(pts, 1), cor3)
        for p in pts[1::2]:
            F(c, ell(p[0], p[1], 2, 2), cor2)
    if franjas:
        for x in range(int(x0), int(x1), 4):
            F(c, rect(x, y0 - 4, x, y0 - 1), hexa(franjas)); F(c, rect(x, y1 + 1, x, y1 + 4), hexa(franjas))


def desgaste_piso(c, cor_sujo="#10080a", k=0.28, seed=1, y0=None, rodape=None):
    """Manchas de uso, riscos e pregos no piso (aplicar no fim da camada chao) + sombra no pe da parede."""
    y0 = y0 or YH
    r = _rng(seed)
    nz = noise(seed + 33, 14, 3)
    m = rect(0, y0, pix.W, pix.H)
    kk = np.clip((nz - 0.52) * 3.2, 0, 1) * k
    c.L.shade_add(m, hexa(cor_sujo), kk)
    for _ in range(46):
        x = r.uniform(0, pix.W); y = r.uniform(y0 + 6, 440); ln = r.uniform(6, 26)
        c.L.shade_add(line([(x, y), (x + ln, y + r.uniform(-1.5, 1.5))], 1) & m, hexa(cor_sujo), 0.4)
    for _ in range(40):
        x = r.uniform(0, pix.W); y = r.uniform(y0 + 10, 440)
        c.L.fill(rect(x, y, x + 1, y + 1) & m, hexa("#d8c8a0"))
    top = np.clip(1 - (pix.YY - y0) / 14, 0, 1) * 0.45
    c.L.shade_add(m, hexa(cor_sujo), top)


def chao_detalhes(c, tipo="grama", seed=1, y0=None, cor=None, n=1.0, cor2=None):
    """Pontinhos de vida no terreno (camada chao): flores/tufos, conchas/areia, pedrinhas, rachaduras de asfalto, folhas secas."""
    y0 = (y0 or YH) + 8
    r = _rng(seed)
    m = rect(0, y0, pix.W, pix.H)
    if tipo == "grama":
        cs = [hexa(cor or "#f8e860"), hexa(cor2 or "#f8f8f8"), hx("#e87a9a"), hx("#a88af0")]
        for _ in range(int(70 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 444)
            F(c, line([(x, y), (x, y - 4)], 1), "#2a6a2a"); F(c, ell(x, y - 5, 1.6, 1.6), cs[int(r.integers(0, 4))])
        for _ in range(int(90 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 446)
            F(c, line([(x, y), (x - 1, y - 4), (x + 2, y - 6)], 1), "#3a8a3a")
    elif tipo == "areia":
        for _ in range(int(40 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 444)
            c.L.shade_add(line([(x, y), (x + r.uniform(10, 30), y + r.uniform(-1, 1))], 1), (150, 110, 60), 0.3)
        for _ in range(int(30 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 444)
            F(c, ell(x, y, 2.4, 1.6), r.choice(["#f0d8d0", "#e8b8a8", "#f4ecd8"])); 
        for _ in range(int(22 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 444)
            F(c, ell(x, y, r.uniform(2, 4), 1.6), "#9a8a70")
    elif tipo == "terra":
        for _ in range(int(60 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 444)
            F(c, ell(x, y, r.uniform(1.5, 4), 1.3), r.choice(["#6a5238", "#8a7050", "#4a3a2a"]))
        for _ in range(int(14 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 440)
            F(c, line([(x, y), (x + r.uniform(-8, 8), y - 4), (x + r.uniform(-10, 10), y - 6)], 1), "#6a7a3a")
    elif tipo == "asfalto":
        for _ in range(int(14 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 440)
            pts = [(x, y)]
            for _k in range(5):
                pts.append((pts[-1][0] + r.uniform(-8, 12), pts[-1][1] + r.uniform(-3, 5)))
            c.L.shade_add(line(pts, 1), (0, 0, 0), 0.7)
        for _ in range(int(30 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 444)
            F(c, ell(x, y, r.uniform(2, 3), 1.3), r.choice(["#5a5a66", "#3a3a44", "#7a7a86"]))
    elif tipo == "folhas":
        cs = [hexa(cor or "#c8602a"), hexa(cor2 or "#e0a030"), hx("#8a3a1a")]
        for _ in range(int(60 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 444)
            F(c, ell(x, y, 3, 1.5), cs[int(r.integers(0, 3))])
    elif tipo == "neve":
        for _ in range(int(50 * n)):
            x = r.uniform(0, pix.W); y = r.uniform(y0, 444)
            F(c, ell(x, y, r.uniform(2, 5), 1.4), "#f0f4ff")


def sombra_chao(c, itens, k=0.45):
    """Sombras elipticas sob objetos ((x, yb, largura)...), na camada chao."""
    for x, yb, w in itens:
        c.L.shade_add(ell(x, yb + 1, w * 0.6, max(2, w * 0.09)) & rect(0, YH, pix.W, pix.H), (0, 0, 0), k)


# ---- molduras de frente ---------------------------------------------------------------------
def frente_cortina(c, cor="#8a1e2a", cor2="#c89a3a", w=120):
    """Cortinas laterais com franzido (so nas bordas)."""
    W = pix.W
    for lado in (0, 1):
        pts_o = []
        for k in range(0, 21):
            yy = k * 17
            wid = w * (1 - 0.55 * (k / 20) ** 1.6) + 6 * math.sin(k * 1.3)
            pts_o.append(wid)
        poly_pts = [(0, 0)] + [(pts_o[k], k * 17) for k in range(21)] + [(0, 340)]
        if lado:
            poly_pts = [(W - x, y) for x, y in poly_pts]
        P(c, poly(poly_pts), cor, ld=(-0.8, 0) if not lado else (0.8, 0), tones=4, grain=0.1, seed=lado)
        for fx in np.linspace(8, w * 0.8, 6):
            xx = fx if not lado else W - fx
            c.L.shade_add(rect(xx, 0, xx, 330), (0, 0, 0), 0.22)
        F(c, rect(0, 0, W, 8), escuro(hexa(cor), 0.5))
        gx = 40 if not lado else W - 40
        F(c, ell(gx, 250, 7, 5), hexa(cor2)); F(c, line([(gx, 250), (gx + (6 if not lado else -6), 330)], 3), hexa(cor2))


def frente_folhas(c, cor="#1e4a2a", cor2="#2e6a3a", seed=1, alto=True, baixo=True, lados=True):
    """Folhagem escura e borrada nos cantos (nao cobre o centro)."""
    r = _rng(seed)
    W = pix.W
    spots = []
    if alto:
        spots += [(r.uniform(0, 180), r.uniform(0, 40)) for _ in range(8)] + [(r.uniform(W - 180, W), r.uniform(0, 40)) for _ in range(8)]
    if lados:
        spots += [(r.uniform(0, 70), r.uniform(60, 330)) for _ in range(7)] + [(r.uniform(W - 70, W), r.uniform(60, 330)) for _ in range(7)]
    if baixo:
        spots += [(r.uniform(0, 200), r.uniform(425, 460)) for _ in range(6)] + [(r.uniform(W - 200, W), r.uniform(425, 460)) for _ in range(6)]
    for x, y in spots:
        P(c, ell(x, y, r.uniform(26, 52), r.uniform(14, 26)), cor if r.random() < 0.6 else cor2, ld=(0, -1), tones=3, grain=0.4, seed=int(x))


def frente_pilares(c, cor="#2a1a10", w=24, topo=True):
    for x in (w, pix.W - w):
        P(c, rect(x - w / 2, 0, x + w / 2, 448), cor, ld=(-1, 0), tones=3, grain=0.3, seed=int(x))
    if topo:
        P(c, rect(0, 0, pix.W, 12), escuro(hexa(cor), 0.7), ld=(0, -1), tones=3)


def frente_galhos(c, cor="#241810", seed=1, folha="#3a2a1a", n=3):
    """Galhos que entram pelos cantos superiores."""
    r = _rng(seed)
    W = pix.W
    for lado in (0, 1):
        for k in range(n):
            x0 = 0 if not lado else W
            y0 = r.uniform(0, 80)
            sg = 1 if not lado else -1
            pts = [(x0, y0)]
            for _ in range(5):
                pts.append((pts[-1][0] + sg * r.uniform(24, 46), pts[-1][1] + r.uniform(-6, 18)))
            F(c, line(pts, int(7 - k * 2)), hexa(cor))
            for p in pts[2:]:
                P(c, ell(p[0], p[1] + 6, 14, 8), folha, ld=(0, -1), tones=3, grain=0.3, seed=int(p[0]))


def frente_particulas_luz(c, n=18, cor="#ffe8b0", seed=1, ymin=30, ymax=440, k=(0.1, 0.22)):
    r = _rng(seed)
    for _ in range(n):
        c.L.glow(r.uniform(0, pix.W), r.uniform(ymin, ymax), r.uniform(3, 6), hexa(cor), r.uniform(*k))


def canto_teia(c, x, y, lado=1, tam=40, cor="#c8c8d0"):
    for k in range(5):
        a = k * math.pi / 8
        F(c, line([(x, y), (x + lado * math.sin(a) * tam, y + math.cos(a) * tam)], 1), hexa(cor))
    for rr in (0.3, 0.55, 0.8):
        pts = [(x + lado * math.sin(k * math.pi / 8) * tam * rr, y + math.cos(k * math.pi / 8) * tam * rr) for k in range(5)]
        F(c, line(pts, 1), hexa(cor))


def janela_vidraca(c, x0, y0, x1, y1, moldura="#3a2616", div=2, peitoril="#4a3022"):
    """Janela com caixilho (sem furar): use depois de pintar a vista na camada de tras via cut; aqui so moldura e divisorias."""
    for yy in (y0, y1):
        F(c, rect(x0 - 4, yy - 2, x1 + 4, yy + 2), moldura)
    for xx in (x0, x1):
        F(c, rect(xx - 2, y0, xx + 2, y1), moldura)
    for k in range(1, div + 1):
        F(c, rect(x0 + (x1 - x0) * k / (div + 1) - 1, y0, x0 + (x1 - x0) * k / (div + 1) + 1, y1), moldura)
    F(c, rect(x0, (y0 + y1) / 2 - 1, x1, (y0 + y1) / 2 + 1), moldura)
    P(c, rect(x0 - 8, y1 + 1, x1 + 8, y1 + 6), peitoril, ld=(0, -1), tones=3)


# ================================================================================================ ESPADACHIM (capricho)
def piso_tatame2(c, base="#b8b878", borda="#1e2a1c", seed=3, haze=None, luz_x=None):
    """Tatame de verdade: palha trançada em linhas finas, faixa de pano escuro nas bordas longas, juntas em T e leve brilho."""
    rp = np.array(pix.ramp(hexa(base), 5), np.float32)
    nrows = 4
    ys = [YH + (pix.H - YH) * (k / nrows) ** 1.35 for k in range(nrows + 1)]
    nz = noise(seed, 4, 2)
    nz2 = noise(seed + 5, 3, 2)
    for k in range(nrows):
        ya, yb = int(round(ys[k])), int(round(ys[k + 1]))
        if yb <= ya:
            continue
        hh = yb - ya
        tw = max(200.0, hh * 6.5)
        off = ((k % 2) * tw * 0.5 + seed * 17) % tw
        X = pix.XX[ya:yb]; Y = pix.YY[ya:yb]
        tid = np.floor((X + off) / tw).astype(int)
        fx = ((X + off) % tw) / tw
        fy = (Y - ya) / max(1, hh)
        hv = (np.sin(tid * 91.3 + k * 17.7 + seed) * 43758.5453) % 1.0
        weave = (np.floor((Y - ya) / 1.0) % 2) * 0.55 + (np.floor((X + tid * 7) / 5.0) % 2) * 0.06 + (np.floor((Y - ya + tid * 3) / 4.0) % 3 == 0) * 0.25
        tone = 2.1 + hv * 0.45 + (nz[ya:yb] - 0.5) * 0.7 + weave - fy * 0.2
        idx = np.clip(np.floor(tone + (pix.BAYER[ya:yb] - 0.5) * 0.7), 0, 4).astype(int)
        img = rp[idx]
        edge_h = max(1.5, hh * 0.05)
        band = ((Y - ya) < edge_h) | ((Y - ya) > hh - edge_h)
        bcol = np.array(hexa(borda), np.float32)
        img[band] = bcol * (0.9 + 0.2 * nz2[ya:yb][band][:, None])
        thin = ((Y - ya) < edge_h + 1) & ((Y - ya) >= edge_h)
        img[thin] = img[thin] * 0.7 + np.array(hexa(base), np.float32) * 0.5
        jn = (np.minimum(fx, 1 - fx) < 0.9 / tw)
        img[jn] = bcol * 1.2
        c.L.rgb[ya:yb] = img; c.L.a[ya:yb] = 255; c.L.solid[ya:yb] = True
    if haze:
        col, kk, dep = haze
        d = np.clip(1 - (pix.YY - YH) / dep, 0, 1) ** 1.4
        k3 = (d * kk)[..., None]
        m = rect(0, YH, pix.W, pix.H)
        c.L.rgb = np.where(m[..., None], c.L.rgb * (1 - k3) + np.array(hexa(col), np.float32) * k3, c.L.rgb)


def taiko(c, x, yb, r=26, cor="#7a3a22", pele="#e8d8b0", aro="#c83a3a"):
    for dx in (-r * 0.8, r * 0.8):
        F(c, poly([(x + dx - 3, yb), (x + dx * 0.9, yb - r * 0.9), (x + dx * 0.9 + 4, yb - r * 0.9), (x + dx + 5, yb)]), "#2a1a10")
    P(c, ell(x, yb - r * 1.15, r * 0.9, r), cor, ld=(-0.6, -0.5), tones=4, grain=0.3, seed=x)
    P(c, ell(x - r * 0.35, yb - r * 1.15, r * 0.45, r * 0.9), pele, ld=(-0.4, -0.8), tones=3, grain=0.3, seed=x + 1)
    F(c, ell(x - r * 0.35, yb - r * 1.15, r * 0.14, r * 0.28), aro)
    for k in range(6):
        F(c, ell(x + r * 0.15 + (k % 2) * 4, yb - r * 1.9 + k * r * 0.28, 1.3, 1.3), "#c8a040")
    F(c, line([(x + r * 0.7, yb - r * 0.4), (x + r * 1.1, yb - r * 1.2)], 2), "#d8c8a0"); F(c, line([(x + r * 0.5, yb - r * 0.4), (x + r * 0.9, yb - r * 1.15)], 2), "#d8c8a0")


def barril_bokken(c, x, yb, h=44, n=6, cor="#6a4a2a"):
    P(c, poly([(x - 14, yb), (x - 12, yb - h * 0.55), (x + 12, yb - h * 0.55), (x + 14, yb)]), "#5a3a22", ld=(-0.7, -0.4), tones=4, grain=0.3, seed=x)
    for k in range(n):
        a = -0.45 + k * 0.18
        F(c, line([(x + k * 4 - 10, yb - h * 0.5), (x + k * 4 - 10 + math.sin(a) * h * 0.6, yb - h * 0.5 - math.cos(a) * h * 0.75)], 3), claro(hexa(cor), 1.0 + 0.08 * (k % 3)))
    F(c, rect(x - 13, yb - h * 0.3, x + 13, yb - h * 0.3 + 2), "#2a1a10")


def enso(c, x, y, r=42, cor="#1a1a22", papel=None):
    """Circulo de tinta (ensō) pintado em parede."""
    if papel:
        F(c, ell(x, y, r * 1.35, r * 1.35), papel)
    pts = [(x + math.cos(a) * r, y + math.sin(a) * r * 0.98) for a in np.linspace(0.5, 6.1, 40)]
    F(c, line(pts, 5), hexa(cor))
    F(c, line(pts[:12], 3), hexa(cor))
    F(c, rect(x + r * 0.9, y - r * 1.2, x + r * 0.9 + 7, y - r * 1.2 + 9), "#c83a3a")


def bokken_parede(c, x, y, n=2, cor="#b88a50"):
    for k in range(n):
        yy = y + k * 22
        P(c, rect(x - 4, yy + 4, x + 70, yy + 8), "#3a2616", ld=(0, -1), tones=3)
        F(c, line([(x + 2, yy + 1), (x + 64, yy - 3)], 4), hexa(cor)); F(c, line([(x + 2, yy + 1), (x + 64, yy - 3)], 1), claro(hexa(cor), 1.3))
        F(c, rect(x - 2, yy - 2, x + 14, yy + 3), "#2a1a10"); F(c, ell(x + 15, yy, 3, 4), "#c89a3a")


def hibachi(c, x, yb, cor="#3a2a22", chaleira=True):
    P(c, rrect(x - 17, yb - 18, x + 17, yb, 3), cor, ld=(-0.5, -0.8), tones=4, grain=0.3, seed=x)
    F(c, ell(x, yb - 18, 15, 4), "#1a1010"); F(c, ell(x, yb - 17, 11, 2.5), "#ff7a2a")
    c.L.glow(x, yb - 18, 26, hx("#ff8a3a"), 0.6, ry=14)
    c.luz(x, yb - 16, 36, hx("#ff8a3a"), 0.4, "BRASA")
    c.fonte(x, yb - 16, hx("#ff8a3a"), 0.4, 200, prof=26, tremor=0.5)
    if chaleira:
        P(c, ell(x, yb - 27, 11, 9), "#2a2a32", ld=(-0.6, -0.8), tones=3); F(c, rect(x - 3, yb - 38, x + 3, yb - 34), "#2a2a32")
        F(c, line([(x + 9, yb - 28), (x + 17, yb - 34)], 2), "#2a2a32"); F(c, line([(x - 10, yb - 32), (x, yb - 42), (x + 10, yb - 32)], 1), "#6a6a72")


def sudare(c, x0, x1, y0, y1, cor="#b89a58", fita="#8a2a2a", descida=1.0):
    """Persiana de bambu enrolada ate y0+..: ripas verticais."""
    for x in range(int(x0), int(x1), 3):
        F(c, rect(x, y0, x + 1, y0 + (y1 - y0) * descida), cor if (x // 3) % 2 else escuro(hexa(cor), 0.85))
    F(c, rect(x0, y0, x1, y0 + 5), fita); F(c, rect(x0, y0 + (y1 - y0) * descida - 2, x1, y0 + (y1 - y0) * descida), escuro(hexa(cor), 0.6))
    F(c, rect(x0 + (x1 - x0) * 0.33, y0, x0 + (x1 - x0) * 0.33 + 1, y0 + (y1 - y0) * descida), fita)
    F(c, rect(x0 + (x1 - x0) * 0.66, y0, x0 + (x1 - x0) * 0.66 + 1, y0 + (y1 - y0) * descida), fita)


def noren(c, x, y, w=70, h=40, cor="#2a3a6a", cor2="#e8e0d0"):
    F(c, rect(x - 2, y - 4, x + w + 2, y), "#3a2616")
    n = 3
    for k in range(n):
        xa = x + k * w / n
        P(c, rect(xa + 1, y, xa + w / n - 1, y + h), cor, ld=(0, -1), tones=3, grain=0.2, seed=int(xa))
        F(c, rect(xa + w / n * 0.35, y + h * 0.25, xa + w / n * 0.65, y + h * 0.7), cor2)
        F(c, rect(xa + w / n * 0.45, y + h * 0.35, xa + w / n * 0.55, y + h * 0.6), cor)


def tokonoma(c, x, y0, y1, w=110, cor="#3a2616", fundo_="#c8b080"):
    """Nicho japones com pergaminho e ikebana."""
    P(c, rect(x - 6, y0 - 6, x + w + 6, y1), cor, ld=(0, -1), tones=3, grain=0.2, seed=x)
    P(c, rect(x, y0, x + w, y1 - 14), fundo_, ld=(0, -1), tones=3, grain=0.4, seed=x + 3)
    P(c, rect(x - 4, y1 - 14, x + w + 4, y1 - 8), "#6a4428", ld=(0, -1), tones=3)
    kakejiku(c, x + 14, y0 + 8, 30, 66)
    # ikebana
    F(c, rrect(x + w * 0.62, y1 - 30, x + w * 0.62 + 16, y1 - 14, 3), "#3a5a8a")
    for dx, dy in ((8, 36), (4, 28), (14, 30), (9, 22)):
        F(c, line([(x + w * 0.62 + 8, y1 - 30), (x + w * 0.62 + dy * 0.0 + dx, y1 - 30 - dy)], 1), "#4a7a3a")
    F(c, ell(x + w * 0.62 + 4, y1 - 56, 4, 4), "#e86a9a"); F(c, ell(x + w * 0.62 + 14, y1 - 52, 3, 3), "#f0c0d0")


def fusuma(c, x0, y0, x1, y1, cor="#e8dcc0", moldura="#3a2616", motivo="pinheiro", cor2="#4a7a4a"):
    """Porta de correr de papel pintado."""
    P(c, rect(x0, y0, x1, y1), cor, ld=(0, -1), tones=3, grain=0.25, seed=x0)
    for xx in (x0, (x0 + x1) / 2, x1):
        F(c, rect(xx - 2, y0, xx + 1, y1), moldura)
    for yy in (y0, y1):
        F(c, rect(x0 - 2, yy - 2, x1 + 2, yy + 2), moldura)
    cx = (x0 + x1) / 2
    if motivo == "pinheiro":
        F(c, line([(x0 + 20, y1 - 6), (x0 + 24, y0 + 40), (x0 + 40, y0 + 22)], 3), "#3a2a1a")
        for dx, dy in ((30, 24), (44, 18), (22, 44), (36, 40)):
            F(c, ell(x0 + dx, y0 + dy, 11, 4), cor2)
        F(c, ell(x1 - 30, y0 + 26, 9, 9), "#d8b0a0")
    else:
        F(c, line([(x0 + 10, y1 - 20), (cx, y0 + 40), (x1 - 10, y1 - 30)], 2), cor2)
        F(c, ell(cx + 20, y0 + 30, 6, 6), "#c83a3a")


def poco_pedra(c, x, yb, r=26, cor="#8a8a7a"):
    P(c, ell(x, yb - 4, r, r * 0.38), cor, ld=(0, -1), tones=4, grain=0.3, seed=x)
    P(c, rect(x - r, yb - 26, x + r, yb - 4), cor, ld=(-0.7, -0.3), tones=4, grain=0.35, seed=x + 2)
    F(c, ell(x, yb - 26, r, r * 0.34), "#1a2a3a"); F(c, ell(x, yb - 26, r - 5, r * 0.26), "#3a6a8a")
    for dx in (-r, r):
        F(c, rect(x + dx - 2, yb - 56, x + dx + 2, yb - 26), "#4a3022")
    P(c, poly([(x - r - 8, yb - 54), (x, yb - 70), (x + r + 8, yb - 54), (x + r, yb - 50), (x - r, yb - 50)]), "#3a4a5a", ld=(0, -1), tones=3)
    F(c, line([(x, yb - 62), (x, yb - 38)], 1), "#c8b080"); P(c, rect(x - 5, yb - 40, x + 5, yb - 32), "#6a4a2a", ld=(-0.5, -0.8), tones=3)


def corda_ringue(c, x0, x1, y, cor="#c8a050", postes=True):
    """Ringue de treino: elipse de corda no chao com estacas."""
    cx = (x0 + x1) / 2
    F(c, ell(cx, y, (x1 - x0) / 2, 11) & ~ell(cx, y, (x1 - x0) / 2 - 3, 8), hexa(cor))
    c.L.shade_add(ell(cx, y, (x1 - x0) / 2 - 3, 8), (60, 40, 20), 0.12)
    if postes:
        for k in range(6):
            a = k * math.pi / 3 + 0.3
            px = cx + math.cos(a) * (x1 - x0) / 2; py = y + math.sin(a) * 11
            F(c, rect(px - 1, py - 8, px + 1, py), "#4a3022"); F(c, ell(px, py - 8, 2, 2), "#c83a3a")


def dango_espeto(c, x, yb, n=3):
    for k, co in enumerate(("#f0b0c0", "#f4f0e8", "#a8d890")[:n]):
        F(c, ell(x, yb - 8 - k * 6, 3.4, 3.4), co)
    F(c, line([(x, yb - 4), (x, yb - 8 - n * 6)], 1), "#6a4a2a")


def sake_conjunto(c, x, yb):
    P(c, poly([(x - 5, yb), (x - 4, yb - 12), (x + 4, yb - 12), (x + 5, yb)]), "#e8e0d0", ld=(-0.5, -0.8), tones=3)
    F(c, rect(x - 1, yb - 16, x + 1, yb - 12), "#e8e0d0")
    for dx in (12, 20):
        F(c, rrect(x + dx - 3, yb - 4, x + dx + 3, yb, 1), "#d8d0c0")


# ================================================================================================ AVENTUREIRO (capricho)
def mapa_grande(c, x, y, w=200, h=120, papel="#d8c490", seed=1):
    """Mapa-mundi de parede: continentes, rota tracejada, X vermelho, rosa dos ventos e alfinetes."""
    r = _rng(seed)
    P(c, rect(x - 4, y - 4, x + w + 4, y + h + 4), "#4a3022", ld=(0, -1), tones=3)
    P(c, rect(x, y, x + w, y + h), papel, ld=(-0.3, -0.8), tones=3, grain=0.5, seed=seed)
    F(c, rect(x, y + h * 0.55, x + w, y + h), "#a8c0b0")
    for _ in range(6):
        F(c, ell(x + r.uniform(0.1, 0.9) * w, y + r.uniform(0.1, 0.9) * h, r.uniform(0.08, 0.17) * w, r.uniform(0.1, 0.2) * h), "#7aa05a")
    for _ in range(4):
        F(c, ell(x + r.uniform(0.1, 0.9) * w, y + r.uniform(0.2, 0.8) * h, r.uniform(0.04, 0.08) * w, r.uniform(0.05, 0.1) * h), "#9a8a5a")
    pts = [(x + w * 0.15, y + h * 0.7)]
    for _ in range(6):
        pts.append((pts[-1][0] + w * r.uniform(0.07, 0.13), pts[-1][1] + h * r.uniform(-0.18, 0.1)))
    for a, b in zip(pts[:-1], pts[1:]):
        for t in np.linspace(0, 1, 5)[:-1]:
            F(c, rect(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[0] + (b[0] - a[0]) * t + 2, a[1] + (b[1] - a[1]) * t + 1), "#8a2a1a")
    ex, ey = pts[-1]
    F(c, line([(ex - 5, ey - 5), (ex + 5, ey + 5)], 2), "#c02a2a"); F(c, line([(ex - 5, ey + 5), (ex + 5, ey - 5)], 2), "#c02a2a")
    rx, ry = x + w * 0.84, y + h * 0.2
    F(c, poly([(rx, ry - 12), (rx + 3, ry), (rx, ry + 12), (rx - 3, ry)]), "#3a2616"); F(c, poly([(rx - 12, ry), (rx, ry - 3), (rx + 12, ry), (rx, ry + 3)]), "#3a2616")
    for (px, py, co) in ((pts[2][0], pts[2][1], "#e04a3a"), (pts[4][0], pts[4][1], "#3a7ad0")):
        F(c, ell(px, py - 3, 2.5, 2.5), co); F(c, rect(px, py - 1, px, py + 3), "#2a2a30")
    for dx in (3, w - 3):
        F(c, ell(x + dx, y + 3, 2, 2), "#3a2616")


def rolo_mapas(c, x, yb, n=6, h=50):
    P(c, rect(x - 17, yb - 18, x + 17, yb), "#5a3a22", ld=(-0.5, -0.8), tones=4, grain=0.3, seed=x)
    for k in range(n):
        dx = -12 + k * 4.8
        F(c, line([(x + dx, yb - 16), (x + dx * 0.9 + (k % 3 - 1) * 2, yb - h + (k % 3) * 6)], 4), ["#e8d8a8", "#d8c490", "#efe4c0"][k % 3])
        F(c, rect(x + dx - 2, yb - h + (k % 3) * 6, x + dx + 2, yb - h + (k % 3) * 6 + 2), "#c02a2a")


def idolo_dourado(c, x, yb, h=40, luz="#ffd870"):
    P(c, rect(x - 14, yb - 14, x + 14, yb), "#8a7a5a", ld=(-0.5, -0.8), tones=4, grain=0.4, seed=x)
    F(c, rect(x - 14, yb - 14, x + 14, yb - 13), "#c8b88a")
    P(c, poly([(x - 9, yb - 14), (x - 7, yb - h), (x + 7, yb - h), (x + 9, yb - 14)]), "#e0b030", ld=(-0.5, -0.8), tones=5)
    P(c, ell(x, yb - h - 6, 9, 9), "#e8c040", ld=(-0.5, -0.8), tones=5)
    F(c, ell(x - 3, yb - h - 7, 1.8, 2), "#3a2a10"); F(c, ell(x + 3, yb - h - 7, 1.8, 2), "#3a2a10"); F(c, rect(x - 3, yb - h - 2, x + 3, yb - h - 1), "#3a2a10")
    F(c, line([(x - 8, yb - h + 8), (x - 16, yb - h + 18)], 3), "#e0b030"); F(c, line([(x + 8, yb - h + 8), (x + 16, yb - h + 18)], 3), "#e0b030")
    c.L.glow(x, yb - h * 0.6, 40, hexa(luz), 0.55)
    c.luz(x, yb - h * 0.6, 46, hexa(luz), 0.35, "PULSO")
    c.fonte(x, yb - h * 0.6, hexa(luz), 0.35, 220, prof=40, tremor=0.2)


def cantil(c, x, y, cor="#6a7a4a"):
    F(c, line([(x, y - 12), (x, y - 4)], 1), "#3a2a1a")
    P(c, ell(x, y + 6, 8, 10), cor, ld=(-0.5, -0.8), tones=4, grain=0.2, seed=x)
    P(c, ell(x, y + 6, 8, 10) & rect(x - 9, y + 2, x + 9, y + 11), "#8a6a3a", ld=(-0.5, -0.8), tones=3)
    F(c, rect(x - 2, y - 6, x + 2, y - 3), "#c8a040")


def chapeu_gancho(c, x, y, cor="#8a5a2a"):
    F(c, rect(x - 2, y - 4, x + 2, y), "#3a3a42")
    P(c, ell(x + 2, y + 14, 22, 5), cor, ld=(0, -1), tones=3, grain=0.3, seed=x)
    P(c, poly([(x - 10, y + 14), (x - 8, y + 4), (x + 12, y + 4), (x + 14, y + 14)]), cor, ld=(-0.4, -0.8), tones=4, grain=0.3, seed=x + 1)
    F(c, rect(x - 9, y + 10, x + 13, y + 13), "#3a2616")
    F(c, line([(x + 14, y + 4), (x + 18, y + 12), (x + 14, y + 22), (x + 20, y + 30)], 2), "#6a4a2a")


def varal(c, x0, x1, y, itens=("camisa", "meia", "bandeira", "meia", "camisa"), sag=10, corda="#c8b890"):
    pts = [(x, y + sag * math.sin((x - x0) / (x1 - x0) * math.pi)) for x in range(int(x0), int(x1) + 1, 6)]
    F(c, line(pts, 2), hexa(corda))
    n = len(itens)
    for i, it in enumerate(itens):
        px = x0 + (i + 0.5) * (x1 - x0) / n
        py = y + sag * math.sin((px - x0) / (x1 - x0) * math.pi)
        if it == "camisa":
            P(c, poly([(px - 9, py), (px + 9, py), (px + 14, py + 8), (px + 8, py + 10), (px + 8, py + 26), (px - 8, py + 26), (px - 8, py + 10), (px - 14, py + 8)]), "#d8d0b8", ld=(-0.3, -0.8), tones=3)
        elif it == "meia":
            P(c, poly([(px - 3, py), (px + 3, py), (px + 3, py + 12), (px + 8, py + 17), (px + 3, py + 19), (px - 3, py + 14)]), "#c85a3a", ld=(-0.3, -0.8), tones=3)
        else:
            P(c, poly([(px - 8, py), (px + 8, py), (px + 8, py + 18), (px, py + 13), (px - 8, py + 18)]), "#3a7ab0", ld=(-0.3, -0.8), tones=3)
        F(c, rect(px - 1, py - 1, px + 1, py + 2), "#6a4a2a")


def arco_ruina(c, x, yb, w=110, h=150, cor="#a89a78", musgo="#5a8a4a"):
    for dx in (-w / 2, w / 2):
        P(c, rect(x + dx - 11, yb - h * 0.8, x + dx + 11, yb), cor, ld=(-1, 0), tones=5, grain=0.4, seed=int(x + dx), spread=1.3)
        P(c, rrect(x + dx - 15, yb - 8, x + dx + 15, yb + 2, 2), claro(hexa(cor), 1.1), ld=(0, -1), tones=3)
    m = ell(x, yb - h * 0.8, w / 2 + 11, h * 0.2) & rect(x - w / 2 - 11, yb - h, x + w / 2 + 11, yb - h * 0.8)
    m2 = ell(x, yb - h * 0.8, w / 2 - 11, h * 0.2 - 10) & rect(x - w / 2 - 11, yb - h, x + w / 2 + 11, yb - h * 0.8)
    P(c, m & ~m2, cor, ld=(-0.4, -0.9), tones=5, grain=0.4, seed=int(x))
    F(c, rect(x - 8, yb - h - 2, x + 8, yb - h + 6), claro(hexa(cor), 1.2))
    for k in range(10):
        F(c, ell(x - w / 2 + k * w / 9, yb - h * 0.8 - 14 * math.sin(k / 9 * math.pi) + 6, 6, 4), musgo)
    trepadeira(c, x - w / 2 + 4, yb - h * 0.82, yb - h * 0.2, musgo)


def trepadeira(c, x, y0, y1, cor="#3a8a3a", seed=1):
    r = _rng(int(x) + seed)
    pts = [(x + 3 * math.sin(k / 3), y0 + (y1 - y0) * k / 14) for k in range(15)]
    F(c, line(pts, 1), "#2a5a2a")
    for p in pts[1:]:
        if r.random() < 0.8:
            F(c, ell(p[0] + r.uniform(-4, 4), p[1], 3.5, 2.2), cor)


def cairn(c, x, yb, n=4, cor="#8a8678"):
    for k in range(n):
        w = 16 - k * 3
        P(c, ell(x + (k % 2 - 0.5) * 2, yb - 4 - k * 6, w, 4.5), cor, ld=(-0.4, -0.9), tones=4, grain=0.3, seed=x + k)


def placa_direcao(c, x, yb, h=60, n=3, cor="#8a5a2a"):
    F(c, rect(x - 2, yb - h, x + 2, yb), "#4a3022")
    for k in range(n):
        yy = yb - h + 4 + k * 13
        d = 1 if k % 2 == 0 else -1
        P(c, poly([(x - d * 20, yy), (x + d * 16, yy), (x + d * 24, yy + 5), (x + d * 16, yy + 10), (x - d * 20, yy + 10)]), cor, ld=(-0.3, -0.9), tones=3, grain=0.4, seed=x + k)
        F(c, rect(x - d * 14, yy + 4, x + d * 8, yy + 5), escuro(hexa(cor), 0.5))


def secador_peixe(c, x, yb, w=70, h=44):
    for dx in (-w / 2, w / 2):
        F(c, line([(x + dx, yb), (x + dx * 0.9, yb - h)], 2), "#4a3022")
    F(c, line([(x - w / 2, yb - h), (x + w / 2, yb - h)], 2), "#6a4a2a")
    for k in range(4):
        px = x - w / 2 + 12 + k * (w - 24) / 3
        F(c, line([(px, yb - h), (px, yb - h + 6)], 1), "#6a4a2a")
        P(c, ell(px, yb - h + 15, 3.5, 9), "#9aaab8", ld=(-0.4, -0.8), tones=3)
        F(c, poly([(px, yb - h + 23), (px - 3, yb - h + 28), (px + 3, yb - h + 28)]), "#7a8a98")


def fossil_costela(c, x, yb, n=5, cor="#e8e0c8"):
    F(c, line([(x - 26, yb - 2), (x + 26, yb - 4)], 3), hexa(cor))
    for k in range(n):
        px = x - 22 + k * 11
        pts = [(px, yb - 3), (px - 2 + k % 2, yb - 16 - (2 - abs(k - n / 2)) * 3), (px + 8, yb - 22 - (2 - abs(k - n / 2)) * 4), (px + 12, yb - 14)]
        F(c, line(pts, 2), hexa(cor))


def aba_tenda(c, x0, x1, y, h=14, cores=("#b8402a", "#e8dcc0")):
    """Barra festonada de tenda (valance) no topo da parede."""
    n = int((x1 - x0) / 24)
    for k in range(n):
        xa = x0 + k * 24
        P(c, poly([(xa, y), (xa + 24, y), (xa + 24, y + h * 0.6), (xa + 12, y + h), (xa, y + h * 0.6)]), cores[k % 2], ld=(0, -1), tones=3, grain=0.2, seed=k)


# ================================================================================================ NOIR (capricho)
def lampada_pendente(c, x, y, fio=40, cor="#ffd070", forca=0.6, cone=True, abajur="#2a3a2a", raio=70):
    """Lampada de teto com cone de luz que desce ate o chao (y = ponto do bulbo)."""
    F(c, rect(x, y - fio, x, y - 8), "#1a1a22")
    P(c, poly([(x - 14, y - 2), (x - 5, y - 12), (x + 5, y - 12), (x + 14, y - 2)]), abajur, ld=(-0.3, -0.9), tones=3)
    F(c, ell(x, y, 4, 3), hexa(cor))
    if cone:
        c.L.shaft([(x - 4, y), (x + 4, y), (x + 70, y + 190), (x - 70, y + 190)], hexa(cor), 0.16, 4)
    c.L.glow(x, y + 2, 34, hexa(cor), 0.7)
    c.luz(x, y, raio, hexa(cor), forca, "PULSO")
    c.fonte(x, y, hexa(cor), min(1.0, forca), raio * 4.0, prof=60, tremor=0.25)


def luz_persiana(c, x0, y0, x1, y1, cor="#ffc060", k=0.2, passo=9, esp=4):
    """Listras de luz/sombra projetadas por persiana sobre uma regiao."""
    for yy in range(int(y0), int(y1), passo):
        c.L.shade_add(rect(x0, yy, x1, yy + esp), hexa(cor), k)


def sofa(c, x, yb, w=120, cor="#6a2a2a", dir=1):
    P(c, rrect(x - w / 2, yb - 42, x + w / 2, yb - 14, 6), cor, ld=(-0.3, -0.9), tones=4, grain=0.2, seed=x)
    P(c, rrect(x - w / 2 - 6, yb - 30, x - w / 2 + 8, yb, 4), escuro(hexa(cor), 0.85), ld=(-0.5, -0.8), tones=3)
    P(c, rrect(x + w / 2 - 8, yb - 30, x + w / 2 + 6, yb, 4), escuro(hexa(cor), 0.85), ld=(-0.5, -0.8), tones=3)
    P(c, rrect(x - w / 2 + 4, yb - 24, x + w / 2 - 4, yb - 4, 4), claro(hexa(cor), 1.08), ld=(-0.3, -0.9), tones=4, grain=0.2, seed=x + 3)
    F(c, rect(x, yb - 22, x, yb - 6), escuro(hexa(cor), 0.6))
    for dx in (-w / 2, w / 2):
        F(c, rect(x + dx - 2, yb - 2, x + dx + 2, yb + 3), "#1a1010")


def maquina_escrever(c, x, yb, cor="#2a2a32"):
    P(c, rrect(x - 11, yb - 9, x + 11, yb, 2), cor, ld=(-0.3, -0.9), tones=3)
    P(c, poly([(x - 9, yb - 9), (x - 7, yb - 14), (x + 7, yb - 14), (x + 9, yb - 9)]), cor, ld=(-0.3, -0.9), tones=3)
    F(c, rect(x - 7, yb - 7, x + 7, yb - 5), "#8a8a96")
    F(c, rect(x - 7, yb - 22, x + 7, yb - 14), "#efe6cf")
    F(c, rect(x - 10, yb - 16, x + 10, yb - 14), cor)


def estante_arquivos(c, x, yb, w=70, h=110, cor="#3a2a20", seed=1):
    """Estante com pastas e caixas de processos."""
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-0.6, -0.5), tones=4, grain=0.3, seed=x)
    r = _rng(seed)
    n = int(h // 24)
    for k in range(n):
        y0 = yb - h + 6 + k * (h - 8) / n
        yy = y0 + (h - 8) / n - 4
        F(c, rect(x - w / 2 + 3, y0 + 2, x + w / 2 - 3, yy), "#14100c")
        px = x - w / 2 + 5
        while px < x + w / 2 - 8:
            ww = r.uniform(4, 8); hh = r.uniform(10, (h - 8) / n - 10)
            F(c, rect(px, yy - hh, px + ww, yy), [hx("#c8b080"), hx("#a08a58"), hx("#6a7a5a"), hx("#8a3a2a"), hx("#d8d0b0")][int(r.integers(0, 5))])
            px += ww + 1
        F(c, rect(x - w / 2 + 3, yy, x + w / 2 - 3, yy + 1), claro(hexa(cor), 1.4))


def cartaz_procurado(c, x, y, w=34, h=46):
    F(c, rect(x - 1, y - 1, x + w + 1, y + h + 1), "#5a4a30")
    P(c, rect(x, y, x + w, y + h), "#d8c490", ld=(-0.3, -0.8), tones=3, grain=0.5, seed=x)
    F(c, rect(x + 5, y + 5, x + w - 5, y + 9), "#3a2a1a")
    F(c, rect(x + 6, y + 13, x + w - 6, y + 31), "#9a8a60"); F(c, ell(x + w / 2, y + 22, 6, 7), "#4a3a2a")
    F(c, rect(x + 6, y + 35, x + w - 6, y + 37), "#3a2a1a"); F(c, rect(x + 9, y + 39, x + w - 9, y + 40), "#3a2a1a")


def jukebox(c, x, yb, h=84, cor="#c83a4a"):
    P(c, poly([(x - 22, yb), (x - 22, yb - h * 0.7), (x - 14, yb - h), (x + 14, yb - h), (x + 22, yb - h * 0.7), (x + 22, yb)]), cor, ld=(-0.4, -0.9), tones=4, grain=0.15, seed=x)
    P(c, ell(x, yb - h * 0.72, 14, 18) & rect(x - 14, yb - h * 0.95, x + 14, yb - h * 0.45), "#ffd870", ld=(0, -1), tones=3)
    for k in range(5):
        F(c, rect(x - 13 + k * 5.5, yb - h * 0.9, x - 10 + k * 5.5, yb - h * 0.5), ["#ff4a5a", "#58e8ff", "#ffd860", "#8af058", "#ff7ad8"][k])
    F(c, rect(x - 18, yb - h * 0.33, x + 18, yb - h * 0.29), "#e8e0d0"); F(c, rect(x - 18, yb - h * 0.2, x + 18, yb - h * 0.16), "#e8e0d0")
    c.L.glow(x, yb - h * 0.6, 40, hx("#ffd870"), 0.5)
    c.luz(x, yb - h * 0.6, 48, hx("#ffa850"), 0.35, "PULSO")
    c.fonte(x, yb - h * 0.6, hx("#ffa850"), 0.35, 200, prof=30, tremor=0.3)


def chamine_fumaca(c, x, yb, h=90, w=28, cor="#4a3a34"):
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-0.7, -0.4), tones=4, grain=0.4, seed=x)
    for y in range(int(yb - h + 6), int(yb), 9):
        F(c, rect(x - w / 2, y, x + w / 2, y), escuro(hexa(cor), 0.6))
    P(c, rect(x - w / 2 - 3, yb - h - 5, x + w / 2 + 3, yb - h), claro(hexa(cor), 1.2), ld=(0, -1), tones=3)


def holofote(c, x, yb, cor="#ffe8a0", dir=-1, h=40):
    """Holofote em tripe com feixe para o ceu (feixe assado + luz)."""
    F(c, line([(x - 10, yb), (x, yb - h * 0.5)], 2), "#2a2a32"); F(c, line([(x + 10, yb), (x, yb - h * 0.5)], 2), "#2a2a32")
    P(c, rrect(x - 9, yb - h * 0.5 - 14, x + 9, yb - h * 0.5 + 6, 3), "#3a3a46", ld=(-0.4, -0.8), tones=3)
    F(c, ell(x + dir * 2, yb - h * 0.5 - 4, 6, 8), hexa(cor))
    c.L.shaft([(x - 4, yb - h * 0.6), (x + 4, yb - h * 0.6), (x + dir * 120 + 40, 0), (x + dir * 120 - 50, 0)], hexa(cor), 0.2, 4)
    c.L.glow(x, yb - h * 0.55, 30, hexa(cor), 0.6)
    c.luz(x, yb - h * 0.55, 50, hexa(cor), 0.4, "PULSO")
    c.fonte(x, yb - h * 0.55, hexa(cor), 0.4, 240, prof=50, tremor=0.2)


def fita_crime(c, x0, y0, x1, y1, w=5):
    F(c, line([(x0, y0), (x1, y1)], w), "#e8c030")
    n = int(abs(x1 - x0) / 10)
    for k in range(n):
        xa = x0 + (x1 - x0) * k / n; ya = y0 + (y1 - y0) * k / n
        F(c, line([(xa, ya - w / 2), (xa + 4, ya + w / 2)], 2), "#1a1a22")


def geladeira(c, x, yb, w=48, h=100, cor="#d8d8d0"):
    P(c, rrect(x - w / 2, yb - h, x + w / 2, yb, 3), cor, ld=(-0.5, -0.8), tones=4, grain=0.1, seed=x)
    F(c, rect(x - w / 2 + 2, yb - h * 0.62, x + w / 2 - 2, yb - h * 0.62), "#7a7a80")
    F(c, rect(x + w / 2 - 8, yb - h * 0.9, x + w / 2 - 6, yb - h * 0.7), "#7a7a80"); F(c, rect(x + w / 2 - 8, yb - h * 0.55, x + w / 2 - 6, yb - h * 0.3), "#7a7a80")
    F(c, rect(x - w / 2 + 6, yb - h * 0.45, x - w / 2 + 12, yb - h * 0.4), "#c83a3a")


def radio_antigo(c, x, yb, w=24, cor="#6a4428"):
    P(c, rrect(x - w / 2, yb - 16, x + w / 2, yb, 3), cor, ld=(-0.4, -0.9), tones=4, grain=0.2, seed=x)
    F(c, ell(x - w * 0.18, yb - 8, 5, 5), "#d8c890"); F(c, rect(x + 2, yb - 12, x + 9, yb - 4), "#4a3a22")
    F(c, line([(x + w * 0.5, yb - 16), (x + w * 0.8, yb - 34)], 1), "#8a8a96")


def mala(c, x, yb, w=34, h=24, cor="#6a4428"):
    P(c, rrect(x - w / 2, yb - h, x + w / 2, yb, 3), cor, ld=(-0.4, -0.9), tones=4, grain=0.3, seed=x)
    F(c, rect(x - w / 2, yb - h * 0.55, x + w / 2, yb - h * 0.55), escuro(hexa(cor), 0.5)); F(c, rect(x - 3, yb - h * 0.65, x + 3, yb - h * 0.45), "#c8a040")
    F(c, line([(x - 5, yb - h), (x - 5, yb - h - 4), (x + 5, yb - h - 4), (x + 5, yb - h)], 1), "#2a1a10")


def neon_aberto(c, x, y, cor="#ff4a5a", w=52, h=20, forca=0.5):
    P(c, rrect(x, y, x + w, y + h, 3), "#14141c", ld=(0, -1), tones=3)
    for k in range(5):
        F(c, rect(x + 5 + k * 9, y + 5, x + 9 + k * 9, y + h - 5), hexa(cor))
    F(c, rect(x + 3, y + 3, x + w - 3, y + 3), hexa(cor)); F(c, rect(x + 3, y + h - 3, x + w - 3, y + h - 3), hexa(cor))
    c.L.glow(x + w / 2, y + h / 2, w * 0.7, hexa(cor), 0.5, ry=h)
    c.luz(x + w / 2, y + h / 2, w * 1.2, hexa(cor), forca, "PULSO")
    c.fonte(x + w / 2, y + h / 2, hexa(cor), forca, 260, prof=60, tremor=0.5)


def lousa_cardapio(c, x, y, w=70, h=50):
    P(c, rect(x - 3, y - 3, x + w + 3, y + h + 3), "#5a4030", ld=(0, -1), tones=3)
    F(c, rect(x, y, x + w, y + h), "#1e2a26")
    for k in range(5):
        F(c, rect(x + 6, y + 8 + k * 8, x + w * (0.5 + 0.08 * (k % 3)), y + 9 + k * 8), "#e8e8e0")
        F(c, rect(x + w - 14, y + 8 + k * 8, x + w - 6, y + 9 + k * 8), "#e8e8e0")


def fumaca_bueiro(c, x, yb):
    F(c, ell(x, yb, 16, 4), "#14141a"); F(c, ell(x, yb, 12, 2.5), "#2a2a32")
    for k in range(-3, 4):
        F(c, rect(x + k * 3, yb - 2, x + k * 3, yb + 2), "#0a0a10")


def lata_lixo_fogo(c, x, yb, h=34, w=22, fogo="#ff8a30"):
    P(c, poly([(x - w / 2, yb), (x - w / 2 - 1, yb - h), (x + w / 2 + 1, yb - h), (x + w / 2, yb)]), "#3a3a44", ld=(-0.7, -0.4), tones=4, grain=0.3, seed=x)
    F(c, rect(x - w / 2 - 2, yb - h, x + w / 2 + 2, yb - h + 2), "#5a5a66")
    F(c, poly([(x - 7, yb - h), (x - 4, yb - h - 12), (x, yb - h - 5), (x + 3, yb - h - 16), (x + 7, yb - h)]), hexa(fogo))
    F(c, poly([(x - 3, yb - h), (x, yb - h - 8), (x + 3, yb - h)]), "#ffe070")
    c.L.glow(x, yb - h - 4, 40, hexa(fogo), 0.7)
    c.luz(x, yb - h - 4, 54, hexa(fogo), 0.6, "CHAMA")
    c.fonte(x, yb - h - 4, hexa(fogo), 0.6, 320, prof=20, tremor=0.8)


def cano_vertical(c, x, y0, y1, w=6, cor="#4a4a56", juntas=True):
    P(c, rect(x - w / 2, y0, x + w / 2, y1), cor, ld=(-1, 0), tones=4, grain=0.2, seed=x)
    if juntas:
        for y in range(int(y0 + 20), int(y1), 60):
            F(c, rect(x - w / 2 - 2, y, x + w / 2 + 2, y + 4), claro(hexa(cor), 1.2))
    for y in (y0 + 3, y1 - 3):
        F(c, rect(x - w / 2 - 2, y - 2, x + w / 2 + 2, y + 2), escuro(hexa(cor), 0.7))


def arame_farpado(c, x0, x1, y, cor="#6a6a76"):
    pts = [(x, y + 3 * math.sin(x / 9)) for x in range(int(x0), int(x1), 3)]
    F(c, line(pts, 1), hexa(cor))
    for x in range(int(x0) + 6, int(x1), 14):
        F(c, line([(x - 2, y - 3), (x + 2, y + 3)], 1), hexa(cor)); F(c, line([(x + 2, y - 3), (x - 2, y + 3)], 1), hexa(cor))


def grafite(c, x, y, cor="#58e88a", tipo="espiral", s=1.0):
    if tipo == "espiral":
        pts = [(x + math.cos(a) * a * 2.2 * s, y + math.sin(a) * a * 2.2 * s) for a in np.linspace(0, 11, 50)]
        F(c, line(pts, 2), hexa(cor))
    elif tipo == "olho":
        F(c, ell(x, y, 18 * s, 9 * s), hexa(cor)); F(c, ell(x, y, 12 * s, 6 * s), "#14101a"); F(c, ell(x, y, 5 * s, 5 * s), hexa(cor))
        F(c, line([(x - 22 * s, y), (x - 30 * s, y + 4 * s)], 1), hexa(cor))
    elif tipo == "setas":
        for k in range(3):
            F(c, line([(x + k * 14 * s, y + 10 * s), (x + 7 * s + k * 14 * s, y - 6 * s), (x + 14 * s + k * 14 * s, y + 10 * s)], 2), hexa(cor))
    else:
        F(c, line([(x, y), (x + 30 * s, y - 6 * s), (x + 60 * s, y + 4 * s)], 3), hexa(cor))
        F(c, ell(x + 30 * s, y + 14 * s, 3 * s, 7 * s), hexa(cor))


def cabine_telefone(c, x, yb, h=96, cor="#2a4a6a"):
    P(c, rect(x - 17, yb - h, x + 17, yb), cor, ld=(-0.6, -0.5), tones=4, grain=0.2, seed=x)
    F(c, rect(x - 13, yb - h + 10, x + 13, yb - h * 0.35), "#bfe0f0")
    for k in range(3):
        F(c, rect(x - 13, yb - h + 10 + k * 18, x + 13, yb - h + 11 + k * 18), cor)
    F(c, rect(x - 17, yb - h, x + 17, yb - h + 6), claro(hexa(cor), 1.3))
    c.L.glow(x, yb - h * 0.6, 34, hx("#bfe0f0"), 0.4)
    c.luz(x, yb - h * 0.6, 44, hx("#bfe0f0"), 0.25, "PULSO")
    c.fonte(x, yb - h * 0.6, hx("#bfe0f0"), 0.25, 200, prof=30, tremor=0.2)


def pilha_pneus(c, x, yb, n=4, r=15):
    for k in range(n):
        P(c, ell(x + (k % 2) * 2, yb - 5 - k * 8, r, 6), "#1a1a22", ld=(-0.3, -0.9), tones=3)
        F(c, ell(x + (k % 2) * 2, yb - 5 - k * 8, r * 0.55, 3), "#3a3a46")
    F(c, rect(x - r, yb - 5 - (n - 1) * 8, x - r + 1, yb - 4), "#0a0a10")


def prateleira_oleo(c, x, yb, w=76, h=70):
    for k in range(3):
        yy = yb - h * (k + 1) / 3
        F(c, rect(x - w / 2, yy, x + w / 2, yy + 3), "#6a6a76")
        for j in range(5):
            F(c, rect(x - w / 2 + 6 + j * 14, yy - 11, x - w / 2 + 16 + j * 14, yy), ["#c83a3a", "#e0b030", "#2a6a9a", "#e8e0d0", "#2a7a4a"][(j + k) % 5])
            F(c, rect(x - w / 2 + 9 + j * 14, yy - 14, x - w / 2 + 13 + j * 14, yy - 11), "#2a2a32")
    for dx in (-w / 2, w / 2 - 2):
        F(c, rect(x + dx, yb - h - 4, x + dx + 2, yb), "#4a4a56")


def vara_pesca(c, x, yb, h=80, dir=1, cor="#6a4a2a"):
    F(c, line([(x, yb), (x + dir * h * 0.4, yb - h)], 2), hexa(cor))
    F(c, line([(x + dir * h * 0.4, yb - h), (x + dir * h * 0.7, yb - h * 0.7), (x + dir * h * 0.72, yb - h * 0.3)], 1), "#c8d0d8")
    F(c, ell(x + dir * h * 0.72, yb - h * 0.28, 2, 3), "#c83a3a")
    F(c, ell(x + dir * 6, yb - 14, 5, 5), "#3a3a46")


def remo_par(c, x, yb, h=90, cor="#8a6a3a"):
    for dx, dd in ((-5, -1), (5, 1)):
        F(c, line([(x + dx, yb), (x + dx + dd * 8, yb - h)], 2), hexa(cor))
        P(c, ell(x + dx + dd * 9, yb - h - 8, 5, 12), cor, ld=(-0.5, -0.8), tones=3)


def cooler(c, x, yb, w=40, h=28, cor="#2a6aa8"):
    P(c, rrect(x - w / 2, yb - h, x + w / 2, yb, 3), cor, ld=(-0.4, -0.9), tones=4, grain=0.1, seed=x)
    P(c, rect(x - w / 2 - 1, yb - h, x + w / 2 + 1, yb - h + 6), "#e8e8e0", ld=(0, -1), tones=3)
    F(c, rect(x - 6, yb - h - 3, x + 6, yb - h), "#e8e8e0")


def rede_pesca(c, x0, x1, y, h=44):
    for k in range(int((x1 - x0) / 8)):
        xa = x0 + k * 8
        F(c, line([(xa, y), (xa + 4, y + h)], 1), "#8a8a6a")
    for yy in range(int(y), int(y + h), 8):
        pts = [(x, yy + 2 * math.sin(x / 5)) for x in range(int(x0), int(x1), 4)]
        F(c, line(pts, 1), "#8a8a6a")
    F(c, rect(x0, y - 2, x1, y + 1), "#4a3a28")


def luar_piso(c, pts, cor=(170, 200, 255), k=0.2):
    c.L.shade_add(poly(pts), cor, k)


# ================================================================================================ RICACO (capricho)
def saco_dinheiro(c, x, yb, r=16, cor="#c8b890", marca="#2a7a3a"):
    P(c, poly([(x - r * 0.45, yb - r * 1.5), (x + r * 0.45, yb - r * 1.5), (x + r, yb - r * 0.3), (x + r * 0.7, yb), (x - r * 0.7, yb), (x - r, yb - r * 0.3)]), cor, ld=(-0.5, -0.8), tones=4, grain=0.3, seed=x)
    F(c, rect(x - r * 0.5, yb - r * 1.55, x + r * 0.5, yb - r * 1.4), "#6a4a2a")
    F(c, rect(x - 3, yb - r * 0.95, x + 3, yb - r * 0.55), hexa(marca)); F(c, rect(x - 1, yb - r * 1.0, x + 1, yb - r * 0.5), hexa(marca))


def pilha_notas(c, x, yb, n=4, w=22):
    for k in range(n):
        P(c, rect(x - w / 2, yb - 5 * (k + 1), x + w / 2, yb - 5 * k), "#5ab870", ld=(0, -1), tones=3)
        F(c, rect(x - w / 2, yb - 5 * (k + 1) + 1, x + w / 2, yb - 5 * (k + 1) + 1), "#8ad898")
        F(c, rect(x - 3, yb - 5 * (k + 1), x + 3, yb - 5 * k), "#d8c880")


def piano_cauda(c, x, yb, w=130, cor="#14141c"):
    P(c, poly([(x - w / 2, yb - 40), (x + w / 2, yb - 40), (x + w / 2, yb - 34), (x - w / 2, yb - 34)]), cor, ld=(0, -1), tones=3)
    P(c, poly([(x - w / 2 + 6, yb - 40), (x + w / 2 - 4, yb - 56), (x + w / 2 - 4, yb - 40)]), cor, ld=(-0.4, -0.9), tones=4)
    F(c, rect(x - w / 2 + 4, yb - 34, x + w / 2 - 4, yb - 30), "#f0ece0")
    for k in range(int(w - 10) // 4):
        F(c, rect(x - w / 2 + 6 + k * 4, yb - 34, x - w / 2 + 6 + k * 4, yb - 30), "#14141c")
    for dx in (-w / 2 + 8, w / 2 - 10):
        P(c, rect(x + dx, yb - 34, x + dx + 5, yb), cor, ld=(-1, 0), tones=3)
    P(c, rrect(x - 16, yb - 22, x + 16, yb - 14, 2), "#6a2a3a", ld=(0, -1), tones=3)
    for dx in (-12, 12):
        F(c, rect(x + dx - 1, yb - 14, x + dx + 1, yb), cor)


def bar_garrafas(c, x, yb, w=110, h=100, cor="#3a1e14"):
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-0.5, -0.8), tones=4, grain=0.3, seed=x)
    F(c, rect(x - w / 2 + 5, yb - h + 8, x + w / 2 - 5, yb - h * 0.45), "#14100c")
    for k in range(2):
        yy = yb - h + 8 + k * (h * 0.55 - 8) / 2 + (h * 0.55 - 8) / 2 - 3
        F(c, rect(x - w / 2 + 5, yy, x + w / 2 - 5, yy + 2), "#c8a030")
        for j in range(6):
            co = ["#8a1e3a", "#e0b840", "#2a7a5a", "#c86a2a", "#6a3a8a", "#d8d0c0"][(j + k) % 6]
            F(c, rect(x - w / 2 + 9 + j * 16, yy - 14, x - w / 2 + 16 + j * 16, yy), co)
            F(c, rect(x - w / 2 + 11 + j * 16, yy - 20, x - w / 2 + 14 + j * 16, yy - 14), co)
    F(c, rect(x - w / 2 + 5, yb - h * 0.42, x + w / 2 - 5, yb - h * 0.4), "#c8a030")
    c.L.glow(x, yb - h * 0.7, w * 0.6, hx("#ffd890"), 0.3)


def estatua_pato_ouro(c, x, yb, h=56, cor="#e0b030"):
    P(c, rect(x - 16, yb - 14, x + 16, yb), "#d8d0c0", ld=(-0.4, -0.9), tones=4, grain=0.3, seed=x)
    P(c, ell(x, yb - 14 - h * 0.28, h * 0.28, h * 0.3), cor, ld=(-0.5, -0.8), tones=5)
    P(c, ell(x + h * 0.08, yb - 14 - h * 0.7, h * 0.15, h * 0.16), cor, ld=(-0.5, -0.8), tones=5)
    P(c, poly([(x + h * 0.2, yb - 14 - h * 0.68), (x + h * 0.38, yb - 14 - h * 0.64), (x + h * 0.2, yb - 14 - h * 0.6)]), "#c87a20", ld=(0, -1), tones=3)
    F(c, line([(x + h * 0.02, yb - 14 - h * 0.55), (x + h * 0.06, yb - 14 - h * 0.62)], 4), cor)
    c.L.glow(x, yb - 14 - h * 0.5, 34, hx("#ffd870"), 0.4)


def cabine_cofre_parede(c, x, y, w=60, h=60):
    P(c, rect(x, y, x + w, y + h), "#7a7a88", ld=(-0.5, -0.8), tones=4, grain=0.2, seed=x)
    F(c, rect(x + 5, y + 5, x + w - 5, y + h - 5), "#5a5a68")
    F(c, ell(x + w / 2, y + h / 2, 14, 14), "#a8a8b4"); F(c, ell(x + w / 2, y + h / 2, 10, 10), "#6a6a78")
    for k in range(8):
        a = k * math.pi / 4
        F(c, line([(x + w / 2, y + h / 2), (x + w / 2 + math.cos(a) * 8, y + h / 2 + math.sin(a) * 8)], 1), "#d8d8e0")
    F(c, ell(x + w / 2, y + h / 2, 3, 3), "#e0b840")


# ================================================================================================ COSMICO (capricho)
def holograma(c, x, y, w=70, h=46, cor="#7fe8ff", tipo="orbita", seed=0):
    """Painel holografico transparente com orbitas/graficos."""
    F(c, rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), escuro(hexa(cor), 0.25))
    for k in range(5):
        c.L.shade_add(rect(x - w / 2, y - h / 2 + k * h / 5, x + w / 2, y - h / 2 + k * h / 5), hexa(cor), 0.35)
    F(c, rect(x - w / 2 - 1, y - h / 2 - 1, x + w / 2 + 1, y - h / 2), hexa(cor)); F(c, rect(x - w / 2 - 1, y + h / 2, x + w / 2 + 1, y + h / 2 + 1), hexa(cor))
    if tipo == "orbita":
        for rr in (0.18, 0.3, 0.42):
            F(c, ell(x, y, w * rr, h * rr * 1.1) & ~ell(x, y, w * rr - 1.2, h * rr * 1.1 - 1.2), hexa(cor))
        F(c, ell(x, y, 4, 4), "#ffd878")
        F(c, ell(x + w * 0.3, y, 2.5, 2.5), "#ff9ad8")
    else:
        r = _rng(seed)
        pts = [(x - w * 0.4 + k * w * 0.8 / 8, y + h * 0.3 - r.uniform(0, h * 0.5)) for k in range(9)]
        F(c, line(pts, 2), hexa(cor))
        for p in pts:
            F(c, ell(p[0], p[1], 1.5, 1.5), "#ffffff")
    c.L.glow(x, y, w * 0.8, hexa(cor), 0.35, ry=h * 0.8)
    c.luz(x, y, w * 1.2, hexa(cor), 0.3, "PULSO")
    c.fonte(x, y, hexa(cor), 0.3, 220, prof=40, tremor=0.15)


def console_nav(c, x, yb, w=110, h=40, cor="#3a5a98"):
    P(c, poly([(x - w / 2, yb), (x - w / 2 + 6, yb - h), (x + w / 2 - 6, yb - h), (x + w / 2, yb)]), cor, ld=(-0.3, -0.9), tones=4, grain=0.2, seed=x)
    P(c, poly([(x - w / 2 + 6, yb - h), (x - w / 2 + 14, yb - h - 12), (x + w / 2 - 14, yb - h - 12), (x + w / 2 - 6, yb - h)]), claro(hexa(cor), 1.2), ld=(0, -1), tones=3)
    for k in range(7):
        co = ["#ff7ad0", "#7fe8ff", "#ffd878", "#8af058"][k % 4]
        F(c, ell(x - w * 0.36 + k * w * 0.12, yb - h - 5, 2, 2), co)
    F(c, rect(x - w * 0.3, yb - h * 0.8, x + w * 0.3, yb - h * 0.3), "#0e1a48")
    F(c, line([(x - w * 0.28, yb - h * 0.4), (x - w * 0.1, yb - h * 0.65), (x + w * 0.05, yb - h * 0.5), (x + w * 0.26, yb - h * 0.7)], 1), "#7fe8ff")
    c.L.glow(x, yb - h * 0.6, w * 0.6, hx("#7fe8ff"), 0.3, ry=h * 0.6)
    c.luz(x, yb - h * 0.6, w * 0.8, hx("#7fe8ff"), 0.25, "PULSO")


def escotilha(c, x, y, r=34, cor="#8ab0d8"):
    """Vigia redonda com aro (fura a camada: mostra o espaco atras)."""
    anel = ell(x, y, r + 7, r + 7) & ~ell(x, y, r, r)
    P(c, anel, cor, ld=(-0.5, -0.8), tones=5)
    c.L.cut(ell(x, y, r, r))
    for k in range(8):
        a = k * math.pi / 4
        F(c, ell(x + math.cos(a) * (r + 3.5), y + math.sin(a) * (r + 3.5), 1.6, 1.6), "#e8f0ff")


def nave_mini(c, x, yb, w=60, cor="#bfe8ff", chama="#ff9ad8"):
    P(c, ell(x, yb - 14, w / 2, 11), cor, ld=(-0.4, -0.9), tones=5)
    P(c, ell(x + w * 0.1, yb - 20, w * 0.2, 9), "#7fe8ff", ld=(-0.4, -0.9), tones=4)
    P(c, poly([(x - w * 0.4, yb - 8), (x - w * 0.55, yb - 2), (x - w * 0.3, yb - 6)]), "#8a8ad8", ld=(0, -1), tones=3)
    for dx in (-0.25, 0.05, 0.3):
        F(c, ell(x + dx * w, yb - 14, 2.5, 2.5), "#ffd878")
    F(c, poly([(x - w * 0.5, yb - 14), (x - w * 0.8, yb - 18), (x - w * 0.8, yb - 10)]), hexa(chama))
    c.L.glow(x - w * 0.6, yb - 14, 22, hexa(chama), 0.5)
    c.luz(x - w * 0.6, yb - 14, 30, hexa(chama), 0.3, "PULSO")


def peixe_estelar(c, x, y, s=1.0, cor="#7fe8ff"):
    F(c, ell(x, y, 8 * s, 4 * s), hexa(cor)); F(c, poly([(x + 6 * s, y), (x + 13 * s, y - 5 * s), (x + 13 * s, y + 5 * s)]), hexa(cor))
    F(c, ell(x - 4 * s, y - 1 * s, 1 * s, 1 * s), "#0a1a48")
    c.L.glow(x, y, 16 * s, hexa(cor), 0.4)


def anel_luz(c, x, y, r=28, cor="#ff9ad8", k=0.5):
    F(c, ell(x, y, r, r * 0.35) & ~ell(x, y, r - 3, r * 0.35 - 2), hexa(cor))
    c.L.glow(x, y, r * 1.2, hexa(cor), k, ry=r * 0.5)
    c.luz(x, y, r * 1.5, hexa(cor), 0.3, "PULSO")
    c.fonte(x, y, hexa(cor), 0.3, 220, prof=40, tremor=0.1)


def bandeira_lua(c, x, yb, h=60, cor="#ff7ad0"):
    F(c, rect(x - 1, yb - h, x + 1, yb), "#cfe0ff")
    P(c, poly([(x + 1, yb - h), (x + 26, yb - h + 4), (x + 24, yb - h + 16), (x + 1, yb - h + 14)]), cor, ld=(-0.3, -0.9), tones=3)
    F(c, ell(x + 12, yb - h + 9, 4, 4), "#ffd878")
    P(c, ell(x, yb, 7, 3), "#8a9ac0", ld=(0, -1), tones=3)


# ================================================================================================ FAZENDA (capricho)
def galinha(c, x, yb, dir=1, cor="#f4f0e8", crista="#d03a3a"):
    P(c, ell(x, yb - 10, 10, 8), cor, ld=(-0.5, -0.8), tones=4)
    P(c, poly([(x - dir * 8, yb - 12), (x - dir * 16, yb - 20), (x - dir * 10, yb - 8)]), escuro(hexa(cor), 0.9), ld=(0, -1), tones=3)
    P(c, ell(x + dir * 8, yb - 18, 5, 5), cor, ld=(-0.5, -0.8), tones=3)
    F(c, ell(x + dir * 8, yb - 24, 2, 2.5), hexa(crista)); F(c, poly([(x + dir * 12, yb - 18), (x + dir * 17, yb - 17), (x + dir * 12, yb - 15)]), "#e8a030")
    F(c, ell(x + dir * 9, yb - 19, 0.9, 0.9), "#1a1a22")
    F(c, line([(x - 2, yb - 3), (x - 2, yb)], 1), "#e8a030"); F(c, line([(x + 3, yb - 3), (x + 3, yb)], 1), "#e8a030")


def patinho(c, x, y, s=1.0, cor="#f8e050"):
    F(c, ell(x, y, 6 * s, 4 * s), hexa(cor)); F(c, ell(x + 5 * s, y - 4 * s, 3.5 * s, 3.5 * s), hexa(cor))
    F(c, poly([(x + 8 * s, y - 4 * s), (x + 12 * s, y - 3 * s), (x + 8 * s, y - 2 * s)]), "#e8802a"); F(c, ell(x + 6 * s, y - 5 * s, 0.8, 0.8), "#1a1a22")
    F(c, line([(x - 12 * s, y + 4 * s), (x + 12 * s, y + 4 * s)], 1), "#d8f4ff")


def carrinho_mao(c, x, yb, cor="#c83a3a", carga="#d8b048"):
    P(c, poly([(x - 18, yb - 22), (x + 16, yb - 22), (x + 10, yb - 8), (x - 12, yb - 8)]), cor, ld=(-0.4, -0.9), tones=4)
    F(c, ell(x - 4, yb - 24, 14, 5), hexa(carga))
    F(c, line([(x + 14, yb - 20), (x + 34, yb - 12)], 2), "#6a4a2a"); F(c, line([(x - 16, yb - 18), (x - 30, yb - 6)], 2), "#6a4a2a")
    F(c, ell(x - 12, yb - 5, 6, 6) & ~ell(x - 12, yb - 5, 3, 3), "#2a2a30")
    F(c, line([(x - 12, yb - 5), (x - 8, yb - 8)], 1), "#2a2a30")


def cata_vento(c, x, yb, h=70, cor="#6a6a76"):
    F(c, line([(x, yb), (x, yb - h)], 2), hexa(cor))
    F(c, poly([(x - 14, yb - h), (x + 12, yb - h - 3), (x + 12, yb - h + 3)]), "#c83a3a"); F(c, poly([(x + 12, yb - h - 6), (x + 22, yb - h), (x + 12, yb - h + 6)]), "#c83a3a")
    F(c, line([(x - 12, yb - h - 12), (x + 12, yb - h + 12)], 1), hexa(cor)); F(c, line([(x + 12, yb - h - 12), (x - 12, yb - h + 12)], 1), hexa(cor))
    F(c, line([(x, yb - h - 14), (x, yb - h + 14)], 1), hexa(cor))


def colmeia(c, x, yb, cor="#e8c050"):
    for k in range(3):
        P(c, rect(x - 11 + k, yb - 8 - k * 9, x + 11 - k, yb - k * 9 - 1), cor, ld=(-0.4, -0.9), tones=3)
        F(c, rect(x - 11 + k, yb - 8 - k * 9, x + 11 - k, yb - 8 - k * 9), "#8a6a20")
    F(c, rect(x - 3, yb - 6, x + 3, yb - 2), "#2a1a10")
    for dx, dy in ((20, 20), (-18, 28), (14, 34)):
        F(c, ell(x + dx, yb - dy, 1.5, 1.2), "#2a2a2a")


# ================================================================================================ PIRATA / AVENTURA MAR (capricho)
def pilha_moedas(c, x, yb, w=50, h=22, cor="#e8c040"):
    P(c, poly([(x - w / 2, yb), (x - w * 0.3, yb - h * 0.6), (x - w * 0.1, yb - h), (x + w * 0.15, yb - h * 0.8), (x + w * 0.36, yb - h * 0.5), (x + w / 2, yb)]), cor, ld=(-0.4, -0.9), tones=5, grain=0.5, seed=x)
    r = _rng(x)
    for _ in range(int(w * 0.5)):
        px = x + r.uniform(-w * 0.4, w * 0.4); py = yb - r.uniform(2, h * 0.8)
        F(c, ell(px, py, 2, 1.1), claro(hexa(cor), 1.3))
    for dx, co in ((-w * 0.2, "#d83a5a"), (w * 0.12, "#3aa8e8"), (w * 0.3, "#58d878")):
        F(c, poly([(x + dx, yb - h * 0.6), (x + dx + 3, yb - h * 0.6 - 4), (x + dx + 6, yb - h * 0.6)]), co)
    c.L.glow(x, yb - h * 0.6, w * 0.7, hexa(cor), 0.35, ry=h)


def corda_rolo(c, x, yb, r=14, cor="#c8b078"):
    for k in range(4):
        F(c, ell(x, yb - 4 - k * 3, r - k, 4) & ~ell(x, yb - 4 - k * 3, r - k - 2, 2.6), hexa(cor) if k % 2 == 0 else escuro(hexa(cor), 0.8))
    F(c, ell(x, yb - 14, r - 4, 3), escuro(hexa(cor), 0.7))
    F(c, line([(x + r - 4, yb - 12), (x + r + 12, yb - 4)], 2), hexa(cor))


def papagaio(c, x, y, cor="#d83a3a", cor2="#3a8ad8", dir=1):
    F(c, line([(x - 12, y + 16), (x + 12, y + 16)], 2), "#6a4a2a")
    P(c, ell(x, y + 4, 6, 11), cor, ld=(-0.5, -0.8), tones=4)
    P(c, poly([(x - 2, y + 12), (x - 5, y + 28), (x + 2, y + 26), (x + 3, y + 12)]), cor2, ld=(-0.3, -0.9), tones=3)
    P(c, ell(x + dir * 2, y - 8, 5, 5), cor, ld=(-0.5, -0.8), tones=3)
    F(c, poly([(x + dir * 6, y - 9), (x + dir * 11, y - 6), (x + dir * 6, y - 4)]), "#f0e8c0"); F(c, ell(x + dir * 3, y - 9, 1, 1), "#1a1a22")
    F(c, poly([(x - dir * 4, y), (x - dir * 10, y + 8), (x - dir * 3, y + 10)]), cor2)


def balas_pilha(c, x, yb, n=3):
    k = 0
    for row in range(n):
        for j in range(n - row):
            P(c, ell(x + (j - (n - row - 1) / 2) * 11, yb - 5 - row * 9, 5.5, 5.5), "#2a2c36", ld=(-0.5, -0.8), tones=4)
            k += 1


def espadas_cruzadas(c, x, y, w=50, cor="#c8d0dc"):
    for sg in (-1, 1):
        F(c, line([(x - sg * w / 2, y - w * 0.4), (x + sg * w / 2, y + w * 0.4)], 3), hexa(cor))
        F(c, line([(x - sg * w / 2, y - w * 0.4), (x + sg * w / 2, y + w * 0.4)], 1), "#ffffff")
        F(c, ell(x + sg * w / 2, y + w * 0.4, 4, 4), "#c89a3a"); F(c, line([(x + sg * w * 0.38, y + w * 0.28), (x + sg * w * 0.38 + 8, y + w * 0.28 - sg * 8)], 2), "#c89a3a")
    P(c, ell(x, y, 6, 6), "#6a4a2a", ld=(-0.5, -0.8), tones=3)


def garrafa_mensagem(c, x, y, cor="#7ad8b0"):
    P(c, ell(x, y, 9, 4), cor, ld=(-0.5, -0.8), tones=3)
    F(c, rect(x + 7, y - 2, x + 13, y + 2), cor); F(c, rect(x + 13, y - 3, x + 15, y + 3), "#8a5a2a")
    F(c, rect(x - 5, y - 2, x + 4, y + 2), "#efe6cf")


def lanterna_cranio(c, x, y, cor="#ffcf80"):
    F(c, ell(x, y, 9, 9), "#e8e0d0"); F(c, rect(x - 5, y + 5, x + 5, y + 12), "#e8e0d0")
    F(c, ell(x - 3.5, y - 1, 2.6, 3), hexa(cor)); F(c, ell(x + 3.5, y - 1, 2.6, 3), hexa(cor))
    c.L.glow(x, y, 30, hexa(cor), 0.5)
    c.luz(x, y, 40, hexa(cor), 0.3, "CHAMA")
    c.fonte(x, y, hexa(cor), 0.3, 200, prof=30, tremor=0.6)


# ================================================================================================ CHAPEU DE PALHA (capricho)
def chapeu_palha_prop(c, x, y, r=18, fita="#d83a3a"):
    P(c, ell(x, y + 3, r, r * 0.28), "#e8c868", ld=(0, -1), tones=4, grain=0.4, seed=x)
    P(c, poly([(x - r * 0.5, y + 2), (x - r * 0.42, y - r * 0.55), (x + r * 0.42, y - r * 0.55), (x + r * 0.5, y + 2)]), "#f0d078", ld=(-0.4, -0.9), tones=4, grain=0.4, seed=x + 1)
    F(c, rect(x - r * 0.5, y - r * 0.15, x + r * 0.5, y + r * 0.1), hexa(fita))
    for k in range(5):
        F(c, line([(x - r * 0.9 + k * r * 0.45, y + 3), (x - r * 0.8 + k * r * 0.45, y + 4)], 1), "#b8984a")


def carranca(c, x, y, r=22, cor="#e8b848"):
    P(c, ell(x, y, r, r * 0.95), cor, ld=(-0.4, -0.9), tones=5)
    for k in range(12):
        a = k * math.pi / 6
        P(c, ell(x + math.cos(a) * r, y + math.sin(a) * r, 5, 5), "#c8902a", ld=(-0.4, -0.9), tones=3)
    F(c, ell(x - r * 0.3, y - r * 0.1, 2.2, 2.6), "#2a1a10"); F(c, ell(x + r * 0.3, y - r * 0.1, 2.2, 2.6), "#2a1a10")
    F(c, line([(x - r * 0.35, y + r * 0.3), (x, y + r * 0.45), (x + r * 0.35, y + r * 0.3)], 2), "#2a1a10")
    F(c, poly([(x - 3, y + 1), (x + 3, y + 1), (x, y + 6)]), "#8a5a1a")


def espeto_carne(c, x, yb, h=44):
    F(c, line([(x, yb), (x, yb - h)], 2), "#6a4a2a")
    for dy in (0.55, 0.75):
        P(c, ell(x, yb - h * dy, 8, 7), "#a8522a", ld=(-0.5, -0.8), tones=4)
        F(c, ell(x - 2, yb - h * dy - 2, 3, 2), "#d08040")
    F(c, rect(x - 3, yb - h * 0.35, x + 3, yb - h * 0.3), "#e8e0d0"); F(c, ell(x, yb - h * 0.32, 5, 3), "#e8e0d0")


def laranjeira(c, x, yb, h=90):
    P(c, rect(x - 4, yb - h * 0.5, x + 4, yb), "#5a3a22", ld=(-1, 0), tones=3, grain=0.3, seed=x)
    P(c, ell(x, yb - h * 0.75, h * 0.38, h * 0.3), "#2a8a3a", ld=(-0.4, -0.9), tones=4, grain=0.4, seed=x)
    r = _rng(x)
    for _ in range(9):
        F(c, ell(x + r.uniform(-h * 0.3, h * 0.3), yb - h * 0.75 + r.uniform(-h * 0.2, h * 0.2), 4, 4), "#f08a1a")


def rede_frutas(c, x, y, fios=26, cor="#c8b078"):
    F(c, line([(x, y - fios), (x, y - 6)], 1), "#6a4a2a")
    P(c, ell(x, y + 4, 12, 12), cor, ld=(-0.3, -0.9), tones=3, grain=0.3, seed=x)
    for k, (dx, dy, co) in enumerate(((-4, 1, "#f08a1a"), (4, 2, "#e8402a"), (0, 8, "#f0d030"), (-6, 8, "#f08a1a"), (6, 8, "#68c040"))):
        F(c, ell(x + dx, y + dy, 4, 4), co)
    for a in np.linspace(0.2, 2.9, 6):
        F(c, line([(x + math.cos(a) * 12, y + 4 + math.sin(a) * 12), (x + math.cos(a + 0.5) * 12, y + 4 + math.sin(a + 0.5) * 12)], 1), "#6a5a38")


# ================================================================================================ PUNHO DE FOGO (capricho)
def punho_emblema(c, x, y, r=34, cor="#e8a030", fogo="#ff6a1c"):
    """Emblema de punho cerrado envolto em chamas (original), aceso."""
    P(c, ell(x, y + 4, r * 0.62, r * 0.55), cor, ld=(-0.5, -0.8), tones=5)
    for k in range(4):
        P(c, rrect(x - r * 0.55 + k * r * 0.28, y - r * 0.34, x - r * 0.35 + k * r * 0.28, y + r * 0.1, 3), cor, ld=(-0.5, -0.8), tones=4)
    P(c, rrect(x - r * 0.72, y + r * 0.0, x - r * 0.5, y + r * 0.34, 4), cor, ld=(-0.5, -0.8), tones=4)
    P(c, rect(x - r * 0.4, y + r * 0.45, x + r * 0.4, y + r * 0.8), escuro(hexa(cor), 0.75), ld=(-0.5, -0.8), tones=4)
    for k, dx in enumerate((-0.45, -0.15, 0.2, 0.5)):
        h = r * (0.55 + 0.25 * (k % 2))
        F(c, poly([(x + dx * r - 6, y - r * 0.4), (x + dx * r, y - r * 0.4 - h), (x + dx * r + 6, y - r * 0.4)]), hexa(fogo))
        F(c, poly([(x + dx * r - 3, y - r * 0.4), (x + dx * r, y - r * 0.4 - h * 0.55), (x + dx * r + 3, y - r * 0.4)]), "#ffd060")
    c.L.glow(x, y - r * 0.4, r * 1.4, hexa(fogo), 0.55, ry=r)
    c.luz(x, y - r * 0.3, r * 1.8, hexa(fogo), 0.5, "CHAMA")
    c.fonte(x, y - r * 0.3, hexa(fogo), 0.5, 320, prof=50, tremor=0.8)


def saco_pancada(c, x, y0, yb, w=22, cor="#8a3a22"):
    F(c, line([(x, y0), (x, y0 + 16)], 2), "#3a3a44")
    P(c, rrect(x - w / 2, y0 + 14, x + w / 2, yb, 8), cor, ld=(-0.6, -0.5), tones=4, grain=0.3, seed=x)
    for yy in (y0 + 24, yb - 18):
        F(c, rect(x - w / 2, yy, x + w / 2, yy + 3), "#2a1210")
    F(c, poly([(x - 5, yb - 30), (x, yb - 44), (x + 5, yb - 30)]), "#ff8a30")
    F(c, rect(x - w / 2 + 2, y0 + 30, x - w / 2 + 4, yb - 20), claro(hexa(cor), 1.35))


def haltere_pedra(c, x, yb, w=46):
    F(c, rect(x - w / 2, yb - 5, x + w / 2, yb - 3), "#2a2a32")
    P(c, ell(x - w / 2, yb - 4, 9, 11), "#4a3a3c", ld=(-0.5, -0.8), tones=4, grain=0.4, seed=x)
    P(c, ell(x + w / 2, yb - 4, 9, 11), "#4a3a3c", ld=(-0.5, -0.8), tones=4, grain=0.4, seed=x + 1)
    F(c, line([(x - w / 2 - 3, yb - 8), (x - w / 2 + 3, yb - 3)], 1), "#ff7a30")


def tocha_navio(c, x, y, h=30, cor="#ff9a40"):
    F(c, line([(x, y), (x, y + h)], 3), "#2a1a10")
    P(c, poly([(x - 5, y + 4), (x + 5, y + 4), (x + 3, y - 4), (x - 3, y - 4)]), "#3a3a44", ld=(-0.5, -0.8), tones=3)
    F(c, poly([(x - 5, y - 4), (x - 2, y - 16), (x + 1, y - 8), (x + 4, y - 20), (x + 6, y - 4)]), hexa(cor))
    F(c, poly([(x - 2, y - 4), (x + 1, y - 12), (x + 3, y - 4)]), "#ffe070")
    c.L.glow(x, y - 8, 40, hexa(cor), 0.7)
    c.luz(x, y - 8, 56, hexa(cor), 0.6, "CHAMA")
    c.fonte(x, y - 8, hexa(cor), 0.6, 320, prof=50, tremor=0.8)
