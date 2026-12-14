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
