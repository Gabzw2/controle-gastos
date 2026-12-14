"""Props dos temas de DRAGAO (fogo, gelo, cosmico, tesouro, sombrio, classico, safira, celestial, bambu).  Mesma convencao do kit:
f(c, x, yb, ..., cor=None); registram luzes via c.luz/c.fonte.  Outros grupos de temas: criem props_<grupo>.py proprio.
"""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import hexa, GY
from props_base import K, claro, escuro, arvore
from props import coins_pile, crystal, rock


# ------------------------------------------------------------------------------------------------ FOGO / VULCAO
def vulcao(c, x, yb, w=260, h=180, cor="#2a1a22", lava="#ff6a1c", cratera=0.16, luz=(0.8, -0.3), brilho=0.9, seed=2, fumaca=None):
    """Vulcao em silhueta com cratera incandescente e veios de lava descendo."""
    rr = np.random.default_rng(seed)
    topw = w * cratera
    top = yb - h
    pts = [(x - w / 2, yb)]
    n = 28
    for i in range(1, n):
        u = i / n
        k = abs(2 * u - 1)
        q = max(0.0, (k - cratera * 2) / (1 - cratera * 2))
        pts.append((x - w / 2 + w * u, top + (yb - top) * q ** 0.85 + rr.uniform(-2.5, 2.5) * q))
    pts.append((x + w / 2, yb))
    m = poly(pts)
    c.L.paint(m, hexa(cor), ld=luz, tones=4, grain=0.5, seed=seed)
    cr = ell(x, top + 1, topw * 1.05, 4.5)
    c.L.paint_v(cr, (255, 230, 140), hexa(lava), y0=int(top - 3), y1=int(top + 8))
    c.L.glow(x, top, topw * 3.2, hexa(lava), brilho)
    for k in range(5):
        sx = x + rr.uniform(-topw * 0.8, topw * 0.8)
        pts2 = [(sx, top + 3)]
        yy = top + 3; xx = sx
        while yy < yb - 18:
            yy += rr.uniform(14, 26); xx += rr.uniform(-3, 3) + (xx - x) * 0.12
            pts2.append((xx, yy))
        sp = spline(pts2) if len(pts2) > 2 else pts2
        c.L.fill(line(sp, 4) & m, tuple(v * 0.45 for v in hexa(lava)))
        c.L.fill(line(sp, 3) & m, hexa(lava))
        c.L.fill(line(sp, 1) & m, (255, 214, 120))
        for (px, py) in sp[::6]:
            c.L.glow(px, py, 9, hexa(lava), 0.12)
    return m


def spline(pts, n=10):
    """Catmull-Rom: suaviza uma polilinha (rios, trilhas, cabos)."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def rio_lava(c, pts, larg=10, cor="#ff6a1c", nucleo="#ffe08a", brilho=0.22, borda="#3a1210"):
    """Rio de lava: polilinha (suavizada) com borda de crosta escura, miolo incandescente e brilho."""
    pts = spline(pts) if len(pts) > 2 else pts
    c.L.fill(line(pts, int(larg + 4)), hexa(borda))
    c.L.fill(line(pts, int(larg)), hexa(cor))
    c.L.fill(line(pts, max(1, int(larg * 0.4))), hexa(nucleo))
    for (px, py) in pts[::3]:
        c.L.glow(px, py, larg * 2.4, hexa(cor), brilho * 1.6)
    rng = np.random.default_rng(len(pts) * 7)
    for _ in range(len(pts) * 2):
        i = int(rng.integers(0, len(pts) - 1))
        t = rng.random()
        px = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t; py = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t
        c.L.fill(rect(int(px) - 1, int(py), int(px) + 1, int(py)), (255, 240, 170))


def lava_poca(c, x, y, rx=40, ry=9, cor="#ff6a1c", nucleo="#ffe08a", crosta="#3a1210", forca=0.6, luz=True):
    m = ell(x, y, rx, ry)
    c.L.fill(ell(x, y, rx + 3, ry + 2), hexa(crosta))
    c.L.paint_v(m, hexa(nucleo), hexa(cor), y0=int(y - ry), y1=int(y + ry))
    rng = np.random.default_rng(int(x))
    for _ in range(int(rx / 5)):
        px = x + rng.uniform(-rx * 0.8, rx * 0.8); py = y + rng.uniform(-ry * 0.6, ry * 0.6)
        c.L.fill(line([(px - 4, py), (px + 4, py)], 1), (255, 244, 190))
    for k in range(3):
        px = x + rng.uniform(-rx * 0.6, rx * 0.6)
        c.L.fill(ell(px, y + rng.uniform(-2, 2), 3, 1.4), hexa(crosta))
    c.L.glow(x, y - 4, rx * 1.5, hexa(cor), 0.7, ry=ry * 3)
    if luz:
        c.luz(x, y - 6, rx * 1.3, hexa(cor), forca, "BRASA")
        c.fonte(x, y - 6, hexa(cor), forca * 0.9, rx * 7, prof=15, tremor=0.8)


def rack_armas(c, x, yb=GY, w=70, h=64, cor=None, aco="#9aa4b4"):
    mad = K(c, cor, "madeira", "#4a2c20")
    c.L.paint(rect(x - w / 2, yb - h, x - w / 2 + 5, yb), mad, ld=(-1, 0), tones=3)
    c.L.paint(rect(x + w / 2 - 5, yb - h, x + w / 2, yb), mad, ld=(-1, 0), tones=3)
    for yy in (yb - h + 8, yb - h * 0.5):
        c.L.paint(rect(x - w / 2, yy, x + w / 2, yy + 4), claro(mad, 1.15), ld=(0, -1), tones=3)
    ac = hexa(aco)
    for k, dx in enumerate((-22, -8, 6, 20)):
        tipo = k % 3
        top = yb - h + 2 - (6 if tipo == 1 else 0)
        c.L.fill(rect(x + dx - 1, top + 4, x + dx + 1, yb - 8), ac)
        if tipo == 0:
            c.L.fill(poly([(x + dx - 1, top + 4), (x + dx, top - 12), (x + dx + 1, top + 4)]), claro(ac, 1.2))
        elif tipo == 1:
            c.L.fill(poly([(x + dx - 7, top + 8), (x + dx, top - 2), (x + dx + 7, top + 10), (x + dx, top + 6)]), claro(ac, 1.15))
        else:
            c.L.fill(rect(x + dx - 5, top - 2, x + dx + 5, top + 8), ac)
        c.L.fill(rect(x + dx - 3, yb - 22, x + dx + 3, yb - 18), hexa("#6a4a2a"))


def corrente(c, x, y0, y1, cor="#3a3236", elo=7):
    for y in range(int(y0), int(y1), elo):
        c.L.fill(ell(x, y + elo / 2, 2.2 if (y // elo) % 2 == 0 else 1.2, elo / 2 + 0.5) & ~ell(x, y + elo / 2, 1.0, elo / 2 - 1), hexa(cor))


def gancho_carne(c, x, y, cor="#a03a2a"):
    c.L.fill(rect(x, y - 24, x, y), hexa("#3a3236"))
    c.L.paint(ell(x, y + 10, 8, 12), hexa(cor), ld=(-0.5, -0.8), tones=4, grain=0.4, seed=int(x))


def mesa_pedra(c, x, yb=GY, w=170, h=40, cor=None, topo=None):
    st = K(c, cor, "pedra", "#4a3a3a")
    tp = K(c, topo, "pedra_claro", "#6a4a46")
    c.L.paint(poly([(x - w / 2 + 14, yb - h + 8), (x + w / 2 - 14, yb - h + 8), (x + w / 2 - 22, yb), (x - w / 2 + 22, yb)]), st, ld=(-0.6, -0.7), tones=4, grain=0.5, seed=int(x))
    c.L.paint(poly([(x - w / 2 + 12, yb - h - 8), (x + w / 2 - 12, yb - h - 8), (x + w / 2, yb - h + 10), (x - w / 2, yb - h + 10)]), tp, ld=(-0.3, -1), tones=4, grain=0.35, seed=int(x) + 1)
    return yb - h - 3


def espeto_assado(c, x, yb=GY, w=70, carne="#a8501e", brasa="#ff6a1c", altura=40):
    """Espeto sobre cova de brasas: dois suportes em Y, barra com peca grande de carne e fogo embaixo."""
    mt = hexa("#3a3236")
    for dx in (-w / 2, w / 2):
        c.L.paint(rect(x + dx - 2, yb - altura, x + dx + 2, yb), mt, ld=(-1, 0), tones=3)
        c.L.fill(poly([(x + dx - 6, yb - altura - 6), (x + dx - 1, yb - altura), (x + dx + 1, yb - altura), (x + dx + 6, yb - altura - 6)]), mt)
    c.L.fill(rect(x - w / 2 - 8, yb - altura - 3, x + w / 2 + 8, yb - altura - 2), (150, 150, 160))
    pil = ell(x, yb - altura - 4, w * 0.36, 13)
    c.L.paint(pil, hexa(carne), ld=(-0.5, -0.9), tones=5, grain=0.45, seed=int(x))
    c.L.fill(line([(x - w * 0.25, yb - altura - 9), (x + w * 0.2, yb - altura - 9)], 1), (255, 190, 110))
    c.L.fill(line([(x - w * 0.3, yb - altura + 2), (x + w * 0.25, yb - altura + 2)], 1), escuro(hexa(carne), 0.5))
    # cova de brasas
    c.L.paint(ell(x, yb, w * 0.55, 6), hexa("#3a1a14"), ld=(0, -1), tones=3)
    c.L.paint_v(ell(x, yb - 1, w * 0.46, 4), (255, 214, 110), hexa(brasa), y0=int(yb - 5), y1=int(yb + 3))
    c.L.glow(x, yb - altura * 0.5, w * 0.9, hexa(brasa), 0.55)
    c.luz(x, yb - 6, w * 0.8, hexa(brasa), 0.7, "BRASA")
    c.fonte(x, yb - 6, hexa(brasa), 0.9, w * 7, prof=15, tremor=0.9)


def cranio_dragao(c, x, yb, w=60, cor="#d8c8a8"):
    m = poly([(x - w * 0.5, yb), (x - w * 0.35, yb - w * 0.34), (x + w * 0.1, yb - w * 0.46), (x + w * 0.5, yb - w * 0.3), (x + w * 0.46, yb - w * 0.08), (x + w * 0.1, yb)])
    c.L.paint(m, hexa(cor), ld=(-0.5, -0.8), tones=4, grain=0.3, seed=int(x))
    c.L.fill(ell(x - w * 0.12, yb - w * 0.24, w * 0.07, w * 0.08), (40, 24, 40))
    c.L.fill(poly([(x - w * 0.34, yb - w * 0.3), (x - w * 0.5, yb - w * 0.72), (x - w * 0.18, yb - w * 0.4)]), claro(hexa(cor), 1.05))
    for k in range(5):
        c.L.fill(rect(int(x + w * 0.2 + k * 4), int(yb - 5), int(x + w * 0.2 + k * 4), int(yb - 2)), (250, 240, 215))


def pilha_ossos(c, x, yb, n=6, cor="#d8c8a8", seed=1):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        px = x + rng.uniform(-14, 14); py = yb - rng.uniform(0, 6); a = rng.uniform(-0.5, 0.5); L = rng.uniform(10, 18)
        c.L.fill(line([(px - math.cos(a) * L / 2, py - math.sin(a) * L / 2), (px + math.cos(a) * L / 2, py + math.sin(a) * L / 2)], 2), hexa(cor))
        c.L.fill(ell(px + math.cos(a) * L / 2, py + math.sin(a) * L / 2, 2.4, 2.4), hexa(cor))


def escoria_rocha(c, x, yb, rw=24, rh=14, cor="#2a2024", brasa="#ff6a1c", seed=0):
    """Rocha vulcanica escura com rachadura incandescente."""
    m = rock(c.L, x, yb - rh * 0.7, rw, rh, "#%02x%02x%02x" % tuple(int(v) for v in hexa(cor)), seed or int(x))
    rng = np.random.default_rng(seed or int(x))
    pts = [(x - rw * 0.4, yb - rh * 0.6)]
    for k in range(3):
        pts.append((pts[-1][0] + rng.uniform(4, rw * 0.35), pts[-1][1] + rng.uniform(-rh * 0.3, rh * 0.3)))
    c.L.fill(line(pts, 1) & m, hexa(brasa))
    c.L.glow(x, yb - rh * 0.6, rw * 1.2, hexa(brasa), 0.14)
    return m


def espinho_obsidiana(c, x, yb, h=90, w=26, cor="#241824", brilho="#ff6a1c", seed=0):
    rng = np.random.default_rng(seed or int(x))
    m = poly([(x - w / 2, yb), (x - w * 0.3, yb - h * 0.55), (x - w * 0.06 + rng.uniform(-3, 3), yb - h), (x + w * 0.22, yb - h * 0.5), (x + w / 2, yb)])
    c.L.paint(m, hexa(cor), ld=(-0.7, -0.4), tones=5, grain=0.3, seed=int(x))
    c.L.fill(line([(x - w * 0.06, yb - h + 3), (x - w * 0.16, yb - h * 0.3)], 1), claro(hexa(cor), 2.6))
    c.L.glow(x, yb - 2, w * 1.5, hexa(brilho), 0.2, ry=h * 0.15)
    return m


# ------------------------------------------------------------------------------------------------ GELO
def pinheiro_nevado(c, x, yb=GY, h=150, folha="#2a5a4a", neve="#f4faff", largura=None, tiers=6, seed=0):
    rng = np.random.default_rng(seed or int(x))
    tr = hexa("#3a2a2a")
    c.L.paint(rect(x - h * 0.03, yb - h * 0.2, x + h * 0.03, yb), tr, ld=(-1, 0), tones=3)
    for k in range(tiers):
        yy = yb - h * (0.1 + 0.8 * k / tiers); ww = (largura or h * 0.3) * (1 - 0.82 * k / tiers)
        m = poly([(x - ww, yy), (x, yy - h * 0.24), (x + ww, yy)])
        c.L.paint(m, hexa(folha), ld=(-0.5, -0.7), tones=4, grain=0.4, seed=k + int(x))
        cap = poly([(x - ww * 0.9, yy - 1), (x - ww * 0.15, yy - h * 0.2), (x, yy - h * 0.24), (x + ww * 0.15, yy - h * 0.2), (x + ww * 0.9, yy - 1), (x + ww * 0.5, yy - h * 0.07), (x, yy - h * 0.045), (x - ww * 0.5, yy - h * 0.07)])
        c.L.paint(cap & m, hexa(neve), ld=(-0.4, -1), tones=3)


def boneco_neve(c, x, yb=GY, r=18, cachecol="#c03a3a"):
    for dy, rr in ((0, r), (-r * 1.5, r * 0.75), (-r * 2.55, r * 0.55)):
        c.L.paint(ell(x, yb + dy - rr * 0.8, rr, rr), (245, 250, 255), ld=(-0.5, -0.8), tones=4)
    c.L.fill(rect(x - r * 0.5, yb - r * 2.35, x + r * 0.5, yb - r * 2.2), hexa(cachecol))
    c.L.fill(rect(x - 3, yb - r * 3.2, x + 3, yb - r * 3.0), (30, 30, 40)); c.L.fill(rect(x - r * 0.4, yb - r * 3.0, x + r * 0.4, yb - r * 2.95), (30, 30, 40))
    c.L.fill(rect(int(x - 3), int(yb - r * 2.75), int(x - 2), int(yb - r * 2.7)), (20, 20, 30)); c.L.fill(rect(int(x + 2), int(yb - r * 2.75), int(x + 3), int(yb - r * 2.7)), (20, 20, 30))
    c.L.fill(poly([(x, yb - r * 2.65), (x + 8, yb - r * 2.55), (x, yb - r * 2.5)]), (255, 140, 40))
    for k in range(3):
        c.L.fill(ell(x, yb - r * (1.4 + 0.3 * k), 1.4, 1.4), (30, 30, 40))
    c.L.fill(line([(x - r * 0.7, yb - r * 1.7), (x - r * 1.6, yb - r * 2.3)], 1), hexa("#4a3020"))
    c.L.fill(line([(x + r * 0.7, yb - r * 1.7), (x + r * 1.6, yb - r * 2.2)], 1), hexa("#4a3020"))


def peixe(c, x, y, w=16, cor="#7ab0d8"):
    c.L.paint(ell(x, y, w * 0.5, w * 0.22), hexa(cor), ld=(-0.4, -1), tones=3)
    c.L.fill(poly([(x - w * 0.45, y), (x - w * 0.75, y - w * 0.22), (x - w * 0.75, y + w * 0.22)]), hexa(cor))
    c.L.fill(rect(int(x + w * 0.25), int(y - 1), int(x + w * 0.25), int(y - 1)), (20, 20, 30))


def candelabro_gelo(c, x, y_base, h=60, cor="#bfe8ff", chama="#7fe0ff"):
    c.L.paint(rect(x - 1, y_base - h, x + 1, y_base), hexa(cor), ld=(-1, 0), tones=3)
    c.L.paint(ell(x, y_base, 7, 3), hexa(cor), ld=(0, -1), tones=3)
    for t in (-1, 0, 1):
        ax = int(x + t * 9); ay = y_base - h + abs(t) * 4
        c.L.paint(line([(x, y_base - h + 6), (ax, ay)], 1), hexa(cor), ld=(-1, 0), tones=3)
        c.L.fill(poly([(ax, ay - 9), (ax + 2, ay - 4), (ax, ay), (ax - 2, ay - 4)]), hexa(chama))
        c.L.glow(ax, ay - 5, 22, hexa(chama), 0.5)
        c.luz(ax, ay - 5, 24, hexa(chama), 0.35, "CHAMA_COR")
    c.fonte(x, y_base - h, hexa(chama), 0.5, 220, prof=40, tremor=0.5)


def brasa_fria(c, x, yb=GY, h=34, cor="#6fd8ff", forca=0.6, raio=36):
    """Braseiro de fogo azul (chama colorida pelo app)."""
    mt = c.p("metal") or hx("#6a8ab0")
    c.L.paint(rect(x - 2, yb - h, x + 2, yb), mt, ld=(-1, 0), tones=3)
    c.L.paint(ell(x, yb + 1, 8, 3), claro(mt, 0.9), ld=(0, -1), tones=3)
    c.L.paint(ell(x, yb - h - 2, 11, 4), claro(mt, 1.3), ld=(0, -1), tones=3)
    c.L.fill(ell(x, yb - h - 3, 8, 2), hexa(cor))
    c.L.glow(x, yb - h - 6, raio, hexa(cor), 0.55)
    c.luz(x, yb - h - 4, raio, hexa(cor), forca, "CHAMA_COR")
    c.fonte(x, yb - h - 4, hexa(cor), forca * 0.95, raio * 6.5, prof=20, tremor=0.6)


def bloco_gelo(c, x, yb, w=50, h=40, cor="#9ad0f0", seed=0):
    rng = np.random.default_rng(seed or int(x))
    m = poly([(x - w / 2, yb), (x - w * 0.45, yb - h * 0.7), (x - w * 0.1, yb - h), (x + w * 0.3, yb - h * 0.85), (x + w / 2, yb - h * 0.3), (x + w * 0.45, yb)])
    c.L.paint(m, hexa(cor), ld=(-0.7, -0.6), tones=5, grain=0.3, seed=int(x))
    c.L.fill(line([(x - w * 0.25, yb - h * 0.8), (x - w * 0.2, yb - h * 0.2)], 1) & m, (255, 255, 255))
    c.L.glow(x, yb - h * 0.5, w, hexa(cor), 0.2)
    return m


def trono_gelo(c, x, yb=GY, h=110, w=54, cor="#7ab4e0"):
    st = hexa(cor)
    c.L.paint(poly([(x - w / 2, yb), (x - w / 2, yb - h * 0.9), (x - w * 0.3, yb - h), (x - w * 0.1, yb - h * 0.8), (x, yb - h * 1.12), (x + w * 0.1, yb - h * 0.8), (x + w * 0.3, yb - h), (x + w / 2, yb - h * 0.9), (x + w / 2, yb)]), st, ld=(-0.6, -0.6), tones=5, grain=0.2, seed=3)
    c.L.paint(rect(x - w * 0.36, yb - h * 0.42, x + w * 0.36, yb - h * 0.36), claro(st, 1.15), ld=(0, -1), tones=3)
    c.L.paint(rect(x - w * 0.33, yb - h * 0.36, x + w * 0.33, yb), escuro(st, 0.8), ld=(-1, 0), tones=3)
    c.L.paint(rect(x - w * 0.3, yb - h * 0.8, x + w * 0.3, yb - h * 0.42), hexa("#2a5aa0"), ld=(-0.3, -1), tones=3)
    c.L.glow(x, yb - h * 0.6, w * 1.4, hexa(cor), 0.3)


def cristais_gelo(c, x, yb, esc=1.0, seed=1, cor="#7fd8ff"):
    crystal_cluster_(c, x, yb, esc, cor, seed)


def crystal_cluster_(c, x, y, esc, cor, seed):
    from props import crystal_cluster
    crystal_cluster(c.L, x, y, esc, cor, glow=0.7, seed=seed)
    c.luz(x, y - 20 * esc, 40 * esc, hexa(cor), 0.4, "PULSO")
    c.fonte(x, y - 20 * esc, hexa(cor), 0.5, 220, prof=30, tremor=0.2)


# ------------------------------------------------------------------------------------------------ COSMICO
def constelacao(c, pts, cor="#cfe8ff", linhas=True, brilho=0.5, luz=True):
    """Estrelas ligadas por fios de luz (arte na parede/ceu)."""
    if linhas:
        for a, b in zip(pts[:-1], pts[1:]):
            c.L.fill(line([a, b], 1), tuple(v * 0.7 for v in hexa(cor)))
    for (x, y) in pts:
        c.L.fill(line([(x - 3, y), (x + 3, y)], 1), hexa(cor)); c.L.fill(line([(x, y - 3), (x, y + 3)], 1), hexa(cor))
        c.L.fill(rect(int(x), int(y), int(x), int(y)), (255, 255, 255))
        c.L.glow(x, y, 9, hexa(cor), brilho)


def astrolabio_parede(c, x, y, r=60, cor="#d8aa44", fundo_="#241c58", marcas=24):
    c.L.paint(ell(x, y, r + 6, r + 6), hexa(cor), ld=(-0.5, -0.8), tones=4)
    c.L.paint(ell(x, y, r, r), hexa(fundo_), ld=(-0.3, -0.8), tones=3)
    for k in range(marcas):
        a = k / marcas * 2 * math.pi
        L1 = r * (0.86 if k % 3 else 0.78)
        c.L.fill(line([(x + math.cos(a) * L1, y + math.sin(a) * L1), (x + math.cos(a) * r * 0.95, y + math.sin(a) * r * 0.95)], 1), hexa(cor))
    for rr in (r * 0.62, r * 0.36):
        c.L.fill(ell(x, y, rr, rr) & ~ell(x, y, rr - 1.4, rr - 1.4), hexa(cor))
    c.L.fill(line([(x - r * 0.8, y + r * 0.3), (x + r * 0.8, y - r * 0.3)], 2), hexa(cor))
    c.L.fill(ell(x, y, 5, 5), (255, 240, 180))
    c.L.glow(x, y, r * 1.5, (140, 120, 255), 0.35)


def planetario(c, x, yb=GY, r=44, sol="#ffd070", cores=("#7fe8ff", "#ff8a6a", "#a08aff"), ouro="#c89a3a"):
    """Modelo do sistema solar: haste, sol no centro e aneis de orbita com planetas."""
    cy = yb - r - 34
    c.L.paint(rect(x - 3, cy, x + 3, yb), hexa(ouro), ld=(-1, 0), tones=3)
    c.L.paint(ell(x, yb + 2, 20, 5), hexa(ouro), ld=(0, -1), tones=3)
    for k, col in enumerate(cores):
        rx = r * (0.4 + 0.3 * k); ry = rx * 0.34
        ring = ell(x, cy, rx, ry) & ~ell(x, cy, rx - 1.4, ry - 1)
        c.L.fill(ring, tuple(v * 0.8 for v in hexa(ouro)))
        a = 0.9 + k * 1.9
        px = x + math.cos(a) * rx; py = cy + math.sin(a) * ry
        c.L.paint(ell(px, py, 4 + k, 4 + k), hexa(col), ld=(-0.5, -0.7), tones=4)
        c.L.glow(px, py, 12, hexa(col), 0.3)
    c.L.paint(ell(x, cy, 9, 9), hexa(sol), ld=(-0.5, -0.7), tones=4)
    c.L.glow(x, cy, r * 1.7, hexa(sol), 0.6)
    c.ilumina(x, cy, r * 1.7, sol, 0.5, "PULSO", prof=30, tremor=0.3)


def fruta_luz(c, x, y, r=5, cor="#ff7ad0"):
    c.L.paint(ell(x, y - r, r, r), hexa(cor), ld=(-0.6, -0.8), tones=4)
    c.L.fill(rect(int(x - r * 0.5), int(y - r * 1.5), int(x - r * 0.5), int(y - r * 1.5)), (255, 255, 255))
    c.L.glow(x, y - r, r * 3.4, hexa(cor), 0.6)


def cristal_flutuante(c, x, y, h=36, cor="#a08aff", glow=0.9, seed=0):
    crystal(c.L, x, y + h * 0.5, h, cor, tilt=0.05, glow=glow)
    for k in range(4):
        ang = k * 1.7 + seed
        c.L.fill(ell(x + math.cos(ang) * h * 0.7, y + math.sin(ang) * h * 0.25, 1.6, 1.6), hexa(cor))
    c.luz(x, y, h * 1.6, hexa(cor), 0.4, "PULSO")
    c.fonte(x, y, hexa(cor), 0.5, 240, prof=30, tremor=0.25)


def plataforma_cosmica(c, x, yb, w=200, h=18, topo="#4a3a9a", borda="#a08aff"):
    c.L.paint(poly([(x - w / 2, yb - h), (x + w / 2, yb - h), (x + w / 2 - 14, yb + 4), (x - w / 2 + 14, yb + 4)]), hexa(topo), ld=(-0.2, -1), tones=4, grain=0.3, seed=int(x))
    c.L.fill(rect(x - w / 2, yb - h, x + w / 2, yb - h + 1), hexa(borda))
    c.L.glow(x, yb - h, w * 0.6, hexa(borda), 0.2, ry=10)


def obelisco(c, x, yb=GY, h=120, w=26, cor="#3a2a7a", runa="#7fe8ff"):
    m = poly([(x - w / 2, yb), (x - w * 0.38, yb - h * 0.9), (x, yb - h), (x + w * 0.38, yb - h * 0.9), (x + w / 2, yb)])
    c.L.paint(m, hexa(cor), ld=(-0.6, -0.5), tones=5, grain=0.25, seed=int(x))
    for k in range(5):
        yy = yb - h * (0.2 + 0.14 * k)
        c.L.fill(line([(x - 4, yy), (x + 4, yy)], 1) & m, hexa(runa)); c.L.fill(rect(int(x), int(yy - 4), int(x), int(yy)) & m, hexa(runa))
    c.L.glow(x, yb - h * 0.5, h * 0.5, hexa(runa), 0.3)
    c.luz(x, yb - h * 0.5, h * 0.55, hexa(runa), 0.35, "PULSO")
    c.fonte(x, yb - h * 0.5, hexa(runa), 0.45, 260, prof=30, tremor=0.2)


def arvore_cristal(c, x, yb=GY, h=130, tronco="#4a3a8a", cor="#a08aff"):
    arvore(c, x, yb, h, "cristal", tronco=tronco, folha=cor, folha2="#e8d8ff", largura=h * 0.45, brilho=cor)
    c.luz(x, yb - h * 0.75, h * 0.6, hexa(cor), 0.35, "PULSO")
    c.fonte(x, yb - h * 0.75, hexa(cor), 0.45, 300, prof=40, tremor=0.2)


def asteroide(c, x, y, rw=14, rh=10, cor="#5a4a7a", seed=0):
    rock(c.L, x, y, rw, rh, "#%02x%02x%02x" % tuple(int(v) for v in hexa(cor)), seed or int(x))


# ------------------------------------------------------------------------------------------------ TESOURO
def montanha_ouro(c, x, yb, w=260, h=110, seed=1, brilho=0.35, gemas=True):
    """Duna/montanha de moedas: perfil suave, milhares de moedas (pontos), joias e brilho."""
    rng = np.random.default_rng(seed)
    pts = [(x - w / 2, yb)]
    n = 14
    for i in range(1, n):
        u = i / n
        k = abs(2 * u - 1)
        pts.append((x - w / 2 + w * u, yb - h * (1 - k ** 1.4) * (0.92 + 0.12 * rng.random())))
    pts.append((x + w / 2, yb))
    m = poly(pts)
    c.L.paint(m, hx("#c8902a"), ld=(-0.5, -1), tones=5, grain=0.5, seed=seed)
    for _ in range(int(w * h * 0.03)):
        px = x + rng.uniform(-w * 0.48, w * 0.48); py = yb - rng.uniform(0, h)
        if 0 <= int(py) < pix.H and 0 <= int(px) < pix.W and m[int(py), int(px)]:
            col = (244, 207, 88) if rng.random() < 0.55 else ((184, 120, 32) if rng.random() < 0.6 else (255, 244, 170))
            c.L.fill(ell(px, py, 2.2, 1.5), col)
    if gemas:
        for col in ("#e03a5a", "#3ad0e0", "#7a5af0", "#4ae08a", "#e03a5a"):
            px = x + rng.uniform(-w * 0.35, w * 0.35); py = yb - rng.uniform(h * 0.08, h * 0.55)
            c.L.fill(poly([(px, py - 4), (px + 3, py), (px, py + 4), (px - 3, py)]), hexa(col)); c.L.glow(px, py, 9, hexa(col), 0.4)
    c.L.glow(x, yb - h * 0.55, w * 0.8, hx("#ffb040"), brilho)
    c.luz(x, yb - h * 0.5, w * 0.55, hx("#ffc050"), 0.4, "PULSO")
    c.fonte(x, yb - h * 0.5, hx("#ffc050"), 0.5, w * 1.8, prof=30, tremor=0.2)
    return m


def cofre_porta(c, x, yb, r=60, cor="#6a6a7a", ouro="#c89a3a"):
    """Porta redonda de cofre antigo na parede (aberta com luz de ouro dentro)."""
    cy = yb - r - 8
    c.L.paint(ell(x, cy, r + 12, r + 12), hexa(cor), ld=(-0.5, -0.8), tones=5, grain=0.2, seed=int(x))
    c.L.paint(ell(x, cy, r, r), escuro(hexa(cor), 0.6), ld=(-0.3, -0.8), tones=3)
    c.L.paint_v(ell(x, cy, r - 8, r - 8), (255, 214, 110), (150, 90, 30), y0=int(cy - r), y1=int(cy + r))
    for k in range(10):
        a = k / 10 * 2 * math.pi
        c.L.fill(ell(x + math.cos(a) * (r + 5), cy + math.sin(a) * (r + 5), 2.4, 2.4), hexa(ouro))
    c.L.fill(rect(x - r - 10, yb - 12, x + r + 10, yb), escuro(hexa(cor), 0.8))
    c.L.glow(x, cy, r * 1.6, hx("#ffb040"), 0.6)
    c.luz(x, cy, r * 1.3, hx("#ffb040"), 0.5, "PULSO")
    c.fonte(x, cy, hx("#ffc050"), 0.7, r * 6, prof=70, tremor=0.2)


def armadura(c, x, yb=GY, h=84, cor="#8a8a98", ouro="#c89a3a"):
    col = hexa(cor)
    c.L.paint(rect(x - 8, yb - h * 0.45, x + 8, yb), escuro(col, 0.8), ld=(-1, 0), tones=3)
    c.L.paint(poly([(x - 14, yb - h * 0.75), (x + 14, yb - h * 0.75), (x + 11, yb - h * 0.4), (x - 11, yb - h * 0.4)]), col, ld=(-0.6, -0.6), tones=4)
    c.L.paint(ell(x, yb - h * 0.88, 9, 10), claro(col, 1.1), ld=(-0.6, -0.7), tones=4)
    c.L.fill(rect(x - 6, yb - h * 0.9, x + 6, yb - h * 0.88), (20, 20, 30))
    c.L.fill(poly([(x, yb - h), (x + 3, yb - h * 0.95), (x - 3, yb - h * 0.95)]), hexa(ouro))
    c.L.fill(line([(x + 16, yb - h * 0.7), (x + 22, yb - 2)], 2), hexa(ouro))
    c.L.paint(rect(x - 10, yb - 4, x + 10, yb), hexa("#4a4a58"), ld=(0, -1), tones=3)


def abaco(c, x, yb, w=54, h=34, madeira="#6a4428"):
    mad = hexa(madeira)
    c.L.paint(rect(x - w / 2, yb - h, x + w / 2, yb - h + 3), mad, ld=(0, -1), tones=3)
    c.L.paint(rect(x - w / 2, yb - 3, x + w / 2, yb), mad, ld=(0, -1), tones=3)
    for dx in (-w / 2, w / 2 - 3):
        c.L.paint(rect(x + dx, yb - h, x + dx + 3, yb), mad, ld=(-1, 0), tones=3)
    for r in range(4):
        yy = yb - h + 6 + r * 7
        c.L.fill(line([(x - w / 2 + 3, yy), (x + w / 2 - 3, yy)], 1), (40, 30, 20))
        for k in range(5):
            bx = x - w / 2 + 6 + ((k * 7 + r * 3) % int(w - 14))
            c.L.fill(ell(bx, yy, 2.6, 2.6), hexa("#e0b050") if (k + r) % 2 else hexa("#c03a3a"))


def lingotes(c, x, yb, n=6, w=26):
    pos = [(0, 0), (1, 0), (2, 0), (0.5, 1), (1.5, 1), (1, 2)][:n]
    for (i, j) in pos:
        bx = x + (i - 1) * (w - 2); by = yb - j * 9
        c.L.paint(poly([(bx - w / 2, by), (bx + w / 2, by), (bx + w / 2 - 4, by - 9), (bx - w / 2 + 4, by - 9)]), hx("#e0a830"), ld=(-0.3, -1), tones=4)
        c.L.fill(line([(bx - w / 2 + 5, by - 8), (bx + w / 2 - 6, by - 8)], 1), (255, 240, 170))
    c.L.glow(x, yb - 10, w * 1.8, hx("#ffb040"), 0.25)


def cachoeira_moedas(c, x, y0, y1, w=30):
    m = rect(x - w // 2, y0, x + w // 2, y1)
    c.L.paint_v(m, (255, 214, 110), (190, 120, 30), y0=y0, y1=y1)
    rng = np.random.default_rng(int(x))
    for _ in range(int(w * (y1 - y0) / 30)):
        px = x + rng.uniform(-w / 2, w / 2); py = rng.uniform(y0, y1)
        c.L.fill(ell(px, py, 1.8, 2.6), (255, 244, 170) if rng.random() < 0.5 else (200, 130, 40))
    for k in range(10):
        c.L.fill(ell(x + rng.uniform(-w, w), y1 + rng.uniform(-3, 3), rng.uniform(3, 8), 2.4), (240, 190, 70))
    c.L.glow(x, (y0 + y1) / 2, w * 2.2, hx("#ffb040"), 0.35, ry=(y1 - y0) * 0.6)
    c.luz(x, (y0 + y1) / 2, w * 2.4, hx("#ffb040"), 0.4, "PULSO")
    c.fonte(x, (y0 + y1) / 2, hx("#ffc050"), 0.6, 320, prof=60, tremor=0.3)


# ------------------------------------------------------------------------------------------------ SOMBRIO
def arvore_morta(c, x, yb=GY, h=130, cor="#241a2e", seed=0):
    rng = np.random.default_rng(seed or int(x))
    col = hexa(cor)
    tw = max(5, h * 0.06)
    c.L.paint(poly([(x - tw * 1.3, yb), (x - tw / 2, yb - h * 0.5), (x + tw / 2, yb - h * 0.5), (x + tw * 1.3, yb)]), col, ld=(-1, -0.2), tones=4, grain=0.5, seed=int(x))

    def galho(px, py, ang, L, w, d):
        if d == 0 or L < 5:
            return
        ex = px + math.cos(ang) * L; ey = py + math.sin(ang) * L
        c.L.paint(line([(px, py), (ex, ey)], max(1, int(w))), col, ld=(-1, 0), tones=3)
        for s in (-1, 1):
            galho(ex, ey, ang + s * rng.uniform(0.35, 0.7), L * rng.uniform(0.58, 0.72), w * 0.65, d - 1)
    galho(x, yb - h * 0.45, -math.pi / 2 + rng.uniform(-0.25, 0.25), h * 0.32, tw * 0.7, 4)
    galho(x, yb - h * 0.3, -math.pi / 2 - 0.9, h * 0.22, tw * 0.5, 3)
    galho(x, yb - h * 0.35, -math.pi / 2 + 0.9, h * 0.22, tw * 0.5, 3)


def lapide(c, x, yb, w=22, h=34, cor="#6a6a7a", cruz=False, seed=0):
    col = hexa(cor)
    if cruz:
        c.L.paint(rect(x - 2, yb - h, x + 2, yb), col, ld=(-1, 0), tones=3)
        c.L.paint(rect(x - 9, yb - h * 0.72, x + 9, yb - h * 0.62), col, ld=(0, -1), tones=3)
        return
    c.L.paint(poly([(x - w / 2, yb), (x - w / 2, yb - h * 0.7), (x - w * 0.25, yb - h), (x + w * 0.25, yb - h), (x + w / 2, yb - h * 0.7), (x + w / 2, yb)]), col, ld=(-0.6, -0.7), tones=4, grain=0.4, seed=int(x))
    c.L.fill(line([(x - 4, yb - h * 0.7), (x + 4, yb - h * 0.7)], 1), escuro(col, 0.45))
    c.L.fill(line([(x, yb - h * 0.8), (x, yb - h * 0.45)], 1), escuro(col, 0.45))


def teia(c, x, y, r=34, canto=1, cor="#b8b0c8"):
    col = hexa(cor)
    for k in range(5):
        a = (k / 4) * (math.pi / 2)
        ex = x + canto * math.cos(a) * r; ey = y + math.sin(a) * r
        c.L.fill(line([(x, y), (ex, ey)], 1), tuple(v * 0.8 for v in col))
    for rr in (0.35, 0.65, 1.0):
        pts = [(x + canto * math.cos(k / 4 * math.pi / 2) * r * rr * 0.9, y + math.sin(k / 4 * math.pi / 2) * r * rr * 0.9) for k in range(5)]
        c.L.fill(line(pts, 1), tuple(v * 0.8 for v in col))


def vitral(c, x0, y0, y1, w=60, cores=("#4a1a6a", "#1e2e6a", "#6a1a3e", "#1a4a4e"), quebrado=True, luz="#b07aff"):
    """Vitral gotico (substitui a janela): vidro colorido em pedacos; opcional rachado (alguns furos)."""
    cx = x0 + w // 2
    hole = rect(x0, y0 + w // 2, x0 + w, y1 - 6) | ell(cx, y0 + w // 2, w // 2, w // 2)
    c.L.paint(rect(x0 - 8, y0 + w // 2, x0 + w + 8, y1) | ell(cx, y0 + w // 2, w // 2 + 8, w // 2 + 8), hexa("#3a3050"), ld=(-0.4, -0.9), tones=4, grain=0.3, seed=x0)
    rng = np.random.default_rng(x0)
    for yy in range(int(y0), int(y1 - 6), 14):
        for xx in range(int(x0), int(x0 + w), 14):
            col = cores[int(rng.integers(0, len(cores)))]
            cell = rect(xx, yy, xx + 13, yy + 13) & hole
            c.L.fill(cell, tuple(v * rng.uniform(0.55, 0.95) for v in hexa(col)))
    for xx in range(int(x0), int(x0 + w) + 1, 14):
        c.L.fill(rect(xx, y0, xx, y1) & hole, (24, 18, 36))
    for yy in range(int(y0), int(y1), 14):
        c.L.fill(rect(x0, yy, x0 + w, yy) & hole, (24, 18, 36))
    if quebrado:
        for _ in range(3):
            fx = int(rng.integers(x0 + 6, x0 + w - 14)); fy = int(rng.integers(y0 + w // 2, y1 - 30))
            c.L.cut(poly([(fx, fy), (fx + 12, fy + 3), (fx + 6, fy + 14)]) & hole)
    c.L.glow(cx, (y0 + y1) / 2, w * 1.3, hexa(luz), 0.3, ry=(y1 - y0) * 0.6)
    return hole


def sarcofago(c, x, yb=GY, w=90, h=34, cor="#5a5a6a"):
    col = hexa(cor)
    c.L.paint(poly([(x - w / 2, yb), (x - w / 2 + 4, yb - h), (x + w / 2 - 4, yb - h), (x + w / 2, yb)]), col, ld=(-0.4, -1), tones=4, grain=0.4, seed=int(x))
    c.L.paint(poly([(x - w / 2 - 3, yb - h), (x + w / 2 + 3, yb - h), (x + w / 2 - 2, yb - h - 8), (x - w / 2 + 2, yb - h - 8)]), claro(col, 1.15), ld=(0, -1), tones=3)
    c.L.fill(line([(x - w / 2 + 14, yb - h + 8), (x + w / 2 - 14, yb - h + 8)], 1), escuro(col, 0.5))


def lua_grande(c, x, y, r=60, cor="#a890d0", halo="#a06aff"):
    ceus_astro = None
    c.L.glow(x, y, r * 2.6, hexa(halo), 0.4)
    c.L.paint(ell(x, y, r), hexa(cor), ld=(-0.4, -0.7), tones=4, grain=0.3, seed=7)
    for (dx, dy, rr) in ((-0.3, -0.2, 0.18), (0.25, 0.15, 0.22), (0.0, 0.5, 0.12), (-0.35, 0.35, 0.1)):
        c.L.shade_add(ell(x + dx * r, y + dy * r, rr * r, rr * r) & ell(x, y, r), (60, 30, 100), 0.35)


# ------------------------------------------------------------------------------------------------ CLASSICO / FLORESTA
def tronco_gigante(c, x, yb=GY + 6, w=110, h=420, cor="#4a3322", musgo="#3a6a2a", seed=0):
    """Tronco colossal de frente (sobe alem do quadro), com raizes na base e musgo."""
    col = hexa(cor)
    rng = np.random.default_rng(seed or int(x))
    top = yb - h
    pts = [(x - w * 0.9, yb), (x - w * 0.55, yb - 26), (x - w / 2, yb - h * 0.2), (x - w * 0.45, top), (x + w * 0.45, top), (x + w / 2, yb - h * 0.2), (x + w * 0.55, yb - 26), (x + w * 0.9, yb)]
    c.L.paint(poly(pts), col, ld=(-0.9, -0.1), tones=5, grain=0.6, seed=int(x) + 1)
    for k in range(7):
        xx = x - w * 0.4 + k * w * 0.13 + rng.uniform(-3, 3)
        c.L.shade_add(line([(xx, top), (xx + rng.uniform(-6, 6), yb - 20)], 1), (0, 0, 0), 0.45)
    mg = hexa(musgo)
    for _ in range(14):
        yy = rng.uniform(yb - h * 0.5, yb - 14)
        xx = x - w / 2 + rng.uniform(0, 14) if rng.random() < 0.5 else x + w / 2 - rng.uniform(0, 14)
        c.L.fill(ell(xx, yy, rng.uniform(4, 11), rng.uniform(5, 16)), tuple(v * rng.uniform(0.8, 1.2) for v in mg))


def raiz(c, x, yb, w=70, h=26, cor="#4a3322", dir=1):
    col = hexa(cor)
    c.L.paint(poly([(x, yb), (x + dir * w * 0.3, yb - h), (x + dir * w * 0.7, yb - h * 0.4), (x + dir * w, yb)]), col, ld=(-0.6, -0.8), tones=4, grain=0.4, seed=int(x))


def folhagem_frente(c, rng, cor="#14301a", n=14):
    """Copas escuras nas bordas superiores (moldura de floresta)."""
    col = hexa(cor)
    for _ in range(n):
        x = rng.uniform(-20, 1300) if rng.random() < 0.5 else rng.choice([rng.uniform(-20, 140), rng.uniform(1140, 1300)])
        y = rng.uniform(-10, 40)
        c.L.paint(ell(x, y, rng.uniform(40, 90), rng.uniform(26, 50)), col, ld=(-0.3, -1), tones=3, grain=0.5, seed=abs(int(x)))


# ------------------------------------------------------------------------------------------------ SAFIRA / CELESTIAL
def arco_dourado(c, x, yb, w=120, h=200, cor="#d8b04a", interior="#5a86d8"):
    hole = rect(x - w / 2 + 12, yb - h + w / 2, x + w / 2 - 12, yb) | ell(x, yb - h + w / 2, w / 2 - 12, w / 2 - 12)
    out = rect(x - w / 2, yb - h + w / 2, x + w / 2, yb) | ell(x, yb - h + w / 2, w / 2, w / 2)
    c.L.paint(out, hexa(cor), ld=(-0.6, -0.8), tones=4, grain=0.3, seed=int(x))
    c.L.fill(hole, hexa(interior))
    c.L.glow(x, yb - h * 0.5, w * 0.8, hexa("#a8c8ff"), 0.15, ry=h * 0.5)
    return hole


def coluna_marmore(c, x, y0, y1, w=22, cor="#e8f0ff", ouro="#d8b04a"):
    col = hexa(cor)
    c.L.paint(rect(x - w / 2, y0, x + w / 2, y1), col, ld=(-1, 0), tones=4, grain=0.2, seed=int(x))
    for k in range(-int(w / 2) + 4, int(w / 2) - 2, 5):
        c.L.shade_add(line([(x + k, y0 + 8), (x + k, y1 - 8)], 1), (0, 0, 40), 0.18)
    for yy, hh in ((y0, 10), (y1 - 10, 10)):
        c.L.paint(rect(x - w / 2 - 4, yy, x + w / 2 + 4, yy + hh), hexa(ouro), ld=(0, -1), tones=3)
