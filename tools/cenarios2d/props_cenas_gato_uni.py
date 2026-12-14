"""Props e helpers novos dos temas gato_* / raposa / unicornio_* (grupo cenas_gato_uni).  Convencao: f(c, x, yb, ..., cor=None)."""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import GY, hexa
import ceus
from props_base import claro, escuro, lanterna_papel, lanterna_pedra, mesa, K


# ------------------------------------------------------------------------------------------------ ceus / silhuetas
def cidade_silh(c, base, cor, seed=1, h=(40, 120), w=(26, 60), janelas=None, telhado="ponta", x0=0, x1=None, n=None):
    """Fileira de casas/predios em silhueta (com telhado de duas aguas ou plano) e janelas acesas."""
    rng = np.random.default_rng(seed)
    x1 = pix.W if x1 is None else x1
    x = x0 - 10
    col = hexa(cor)
    while x < x1:
        ww = rng.uniform(*w); hh = rng.uniform(*h)
        c.L.fill(rect(x, base - hh, x + ww, base + 12), col)
        est = telhado if telhado != "misto" else ("ponta" if rng.random() < 0.6 else "plana")
        if est == "ponta":
            c.L.fill(poly([(x - 3, base - hh), (x + ww / 2, base - hh - ww * 0.42), (x + ww + 3, base - hh)]), col)
            if rng.random() < 0.4:
                c.L.fill(rect(x + ww * 0.7, base - hh - ww * 0.5, x + ww * 0.7 + 4, base - hh - 2), col)
        if janelas:
            for yy in range(int(base - hh + 10), int(base - 8), 17):
                for jx in range(int(x + 5), int(x + ww - 6), 12):
                    if rng.random() < 0.38:
                        c.L.fill(rect(jx, yy, jx + 3, yy + 5), hexa(janelas))
                        c.L.glow(jx + 1, yy + 2, 6, hexa(janelas), 0.22)
        x += ww + rng.uniform(-4, 6)


def telhados_curvos(c, base, cor, seed=1, n=8, x0=0, x1=None, esc=1.0, janelas=None):
    """Silhuetas de casas orientais: corpo + telhado de beiral curvo."""
    rng = np.random.default_rng(seed)
    x1 = pix.W if x1 is None else x1
    col = hexa(cor)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rng.uniform(0.1, 0.8)) / n
        w = rng.uniform(46, 90) * esc; h = rng.uniform(26, 52) * esc
        c.L.fill(rect(x, base - h, x + w, base + 10), col)
        rh = w * 0.38
        c.L.fill(poly([(x - 14, base - h + 3), (x + 4, base - h - 3), (x + w / 2, base - h - rh), (x + w - 4, base - h - 3), (x + w + 14, base - h + 3),
                       (x + w + 4, base - h + 8), (x - 4, base - h + 8)]), col)
        if janelas:
            for jx in range(int(x + 8), int(x + w - 8), 16):
                c.L.fill(rect(jx, base - h + 14, jx + 6, base - h + 24), hexa(janelas))
                c.L.glow(jx + 3, base - h + 19, 9, hexa(janelas), 0.25)


def pagode_silh(c, x, base, cor, andares=4, w=60, h_and=26, janela=None):
    col = hexa(cor)
    for k in range(andares):
        ww = w * (1 - 0.14 * k); yy = base - k * h_and
        c.L.fill(rect(x - ww * 0.36, yy - h_and, x + ww * 0.36, yy), col)
        c.L.fill(poly([(x - ww * 0.75, yy - h_and + 6), (x - ww * 0.4, yy - h_and - 4), (x + ww * 0.4, yy - h_and - 4), (x + ww * 0.75, yy - h_and + 6),
                       (x + ww * 0.5, yy - h_and + 2), (x - ww * 0.5, yy - h_and + 2)]), col)
        if janela:
            c.L.fill(rect(x - 3, yy - h_and + 10, x + 3, yy - 6), hexa(janela))
    c.L.fill(rect(x - 1, base - andares * h_and - 18, x + 1, base - andares * h_and), col)


def barcos_silh(c, base, cor, xs, esc=1.0, vela="#d8d0b8"):
    col = hexa(cor)
    for x in xs:
        c.L.fill(poly([(x - 34 * esc, base - 8 * esc), (x + 34 * esc, base - 8 * esc), (x + 24 * esc, base + 4 * esc), (x - 24 * esc, base + 4 * esc)]), col)
        c.L.fill(rect(x - 1, base - 70 * esc, x + 1, base - 8 * esc), col)
        c.L.fill(poly([(x + 3, base - 66 * esc), (x + 28 * esc, base - 18 * esc), (x + 3, base - 18 * esc)]), hexa(vela))
        c.L.fill(poly([(x - 3, base - 58 * esc), (x - 22 * esc, base - 20 * esc), (x - 3, base - 20 * esc)]), hexa(vela))


def lua(c, x, y, r, cor="#d8d4b8", halo=None, k=0.0, seed=3):
    """Lua (cor ja em tom medio: o bloom estoura cores claras)."""
    ceus.astro(c, x, y, r, cor, brilho=k, raio_brilho=2.6, seed=seed)
    if halo:
        c.L.glow(x, y, r * 2.6, hexa(halo), 0.16)


def arco_iris(c, cx, cy, r, larg=9, alfa=0.55, cores=("#ff5a6a", "#ff9a4a", "#ffe45a", "#6adf6a", "#5ac8ff", "#7a7aff", "#c07aff")):
    for i, col in enumerate(cores):
        rr = r - i * larg
        ring = ell(cx, cy, rr, rr) & ~ell(cx, cy, rr - larg + 1, rr - larg + 1) & (pix.YY <= cy)
        sel = ring
        c.L.rgb[sel] = c.L.rgb[sel] * (1 - alfa) + np.array(hexa(col), np.float32) * alfa
        c.L.light[sel] += np.array(hexa(col), np.float32) / 255.0 * 0.12
        c.L.a[sel] = np.maximum(c.L.a[sel], 255 if c.L.opaque else int(255 * alfa))


def estrelas_cadentes(c, n, ymax, cor="#ffffff", seed=5):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x = rng.uniform(40, pix.W); y = rng.uniform(10, ymax); L = rng.uniform(14, 34)
        c.L.fill(line([(x, y), (x - L, y + L * 0.4)], 1), hexa(cor))
        c.L.glow(x, y, 5, hexa(cor), 0.4)


# ------------------------------------------------------------------------------------------------ ao ar livre
def poste(c, x, yb=GY, h=120, cor="#2a2a34", luz="#ffd890", forca=0.6, raio=70):
    col = hexa(cor)
    c.L.paint(rect(x - 2, yb - h, x + 2, yb), col, ld=(-1, 0), tones=3)
    c.L.paint(rect(x - 6, yb - 6, x + 6, yb), claro(col, 1.2), ld=(0, -1), tones=3)
    c.L.paint(rrect(x - 8, yb - h - 14, x + 8, yb - h, 2), claro(col, 1.1), ld=(-0.5, -0.8), tones=3)
    c.L.fill(rect(x - 5, yb - h - 12, x + 5, yb - h - 3), hexa(luz))
    c.L.paint(poly([(x - 11, yb - h - 14), (x, yb - h - 24), (x + 11, yb - h - 14)]), col, ld=(-0.3, -1), tones=3)
    c.L.glow(x, yb - h - 8, raio * 0.8, hexa(luz), 0.55)
    c.luz(x, yb - h - 8, raio, hexa(luz), forca, "PULSO")
    c.fonte(x, yb - h - 8, hexa(luz), forca * 0.9, raio * 5.5, prof=40, tremor=0.2)


def cerca(c, x0, x1, yb=GY, h=34, cor="#c8a878", passo=14):
    col = hexa(cor)
    c.L.paint(rect(x0, yb - h * 0.72, x1, yb - h * 0.6), col, ld=(0, -1), tones=3)
    c.L.paint(rect(x0, yb - h * 0.32, x1, yb - h * 0.2), col, ld=(0, -1), tones=3)
    for x in range(int(x0), int(x1), passo):
        c.L.paint(poly([(x, yb), (x, yb - h + 4), (x + 3, yb - h), (x + 6, yb - h + 4), (x + 6, yb)]), col, ld=(-1, 0), tones=3, grain=0.2, seed=x)


def chamine(c, x, yb, w=22, h=46, cor="#7a5a4a"):
    c.L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(cor), ld=(-0.8, -0.3), tones=4, grain=0.3, seed=int(x))
    c.L.paint(rect(x - w / 2 - 3, yb - h - 5, x + w / 2 + 3, yb - h), claro(hexa(cor), 1.2), ld=(0, -1), tones=3)
    for yy in range(int(yb - h + 8), int(yb), 9):
        c.L.fill(rect(x - w / 2, yy, x + w / 2, yy), escuro(hexa(cor), 0.6))


def telhado_frente(c, x0, x1, ybeira, h=44, cor="#5a4a6a", cor2=None, telha=True):
    """Beiral de telhado visto de lado (chao inclinado de telhas) - para meio/chao em cenas de telhado."""
    col = hexa(cor)
    c.L.paint(poly([(x0, ybeira), (x1, ybeira), (x1, ybeira + h), (x0, ybeira + h)]), col, ld=(0, -1), tones=4, grain=0.2, seed=int(x0))
    if telha:
        for r in range(0, int(h), 8):
            for x in range(int(x0) + (r // 8 % 2) * 7, int(x1), 14):
                c.L.fill(ell(x, ybeira + r + 4, 7, 4) & ~ell(x, ybeira + r + 1, 7, 4), escuro(col, 0.6))


def moita_flor(c, x, yb, w=44, h=26, cor="#3a8a3a", flor="#ff7aa8", seed=0):
    rng = np.random.default_rng(seed or int(x))
    col = hexa(cor)
    m = ell(x, yb - h * 0.5, w / 2, h / 2) | ell(x - w * 0.25, yb - h * 0.45, w * 0.3, h * 0.45) | ell(x + w * 0.25, yb - h * 0.45, w * 0.3, h * 0.45)
    c.L.paint(m, col, ld=(-0.5, -0.8), tones=4, grain=0.3, seed=int(x))
    for _ in range(int(w / 5)):
        fx = x + rng.uniform(-w * 0.4, w * 0.4); fy = yb - rng.uniform(h * 0.25, h * 0.85)
        c.L.fill(ell(fx, fy, 2, 2), hexa(flor)); c.L.fill(rect(fx, fy, fx, fy), (255, 250, 200))


def flor_alta(c, x, yb, h=60, cor="#ff7aa8", miolo="#ffe45a", folha="#3a8a3a"):
    c.L.fill(rect(x - 1, yb - h, x, yb), hexa(folha))
    c.L.fill(poly([(x, yb - h * 0.35), (x + 12, yb - h * 0.5), (x + 3, yb - h * 0.25)]), hexa(folha))
    for k in range(6):
        a = k * math.pi / 3
        c.L.fill(ell(x + math.cos(a) * 7, yb - h + math.sin(a) * 7, 4.5, 4.5), hexa(cor))
    c.L.fill(ell(x, yb - h, 4, 4), hexa(miolo))


def cogumelo_luz(c, x, yb, h=40, cor="#a05aff", brilho="#d8a0ff", luz=True):
    """Cogumelo grande luminoso (chapeu com pintas)."""
    col = hexa(cor)
    c.L.paint(rect(x - h * 0.1, yb - h * 0.55, x + h * 0.1, yb), (232, 220, 210), ld=(-1, 0), tones=3)
    cap = ell(x, yb - h * 0.55, h * 0.5, h * 0.38) & (pix.YY <= yb - h * 0.5 + h * 0.12)
    c.L.paint(cap, col, ld=(-0.5, -0.9), tones=4, grain=0.2, seed=int(x))
    for dx, dy in ((-0.25, -0.62), (0.1, -0.72), (0.3, -0.58)):
        c.L.fill(ell(x + dx * h, yb + dy * h, 2.6, 2.2), hexa(brilho))
    c.L.glow(x, yb - h * 0.5, h * 0.9, hexa(brilho), 0.5)
    if luz:
        c.luz(x, yb - h * 0.5, h * 1.1, hexa(brilho), 0.3, "PULSO")


def cesta(c, x, yb, w=34, h=22, cor="#b08848"):
    col = hexa(cor)
    c.L.paint(poly([(x - w / 2, yb - h), (x + w / 2, yb - h), (x + w / 2 - 4, yb), (x - w / 2 + 4, yb)]), col, ld=(-0.5, -0.5), tones=4, grain=0.4, seed=int(x))
    for k in range(1, 4):
        c.L.fill(rect(x - w / 2 + 2, yb - h + k * h / 4, x + w / 2 - 2, yb - h + k * h / 4), escuro(col, 0.6))
    c.L.fill(line([(x - w / 2, yb - h), (x - 4, yb - h - 14), (x + 4, yb - h - 14), (x + w / 2, yb - h)], 2), claro(col, 1.2))


def toalha_chao(c, x, yb, w=200, h=22, cor="#e8506a", cor2="#fff0f0", passo=16):
    col = hexa(cor)
    m = poly([(x - w / 2 + 14, yb - h), (x + w / 2 - 14, yb - h), (x + w / 2, yb), (x - w / 2, yb)])
    c.L.paint(m, col, ld=(0, -1), tones=3)
    for i in range(int(-w / 2), int(w / 2), passo):
        for j in range(0, int(h), passo // 2):
            if ((i // passo) + (j // (passo // 2))) % 2 == 0:
                c.L.fill(rect(x + i, yb - h + j, x + i + passo // 2, yb - h + j + passo // 2 - 1) & m, hexa(cor2))


# ------------------------------------------------------------------------------------------------ interiores
def janela_quadro(c, x0, y0, x1, y1, ceu=None, moldura="#5a4030", cortina=None, cruz=True, luz=None, forca=0.4):
    """Janela retangular que FURA a camada (ve o longe); moldura e cruz de madeira, cortinas laterais opcionais."""
    fr = hexa(moldura)
    c.L.paint(rect(x0 - 7, y0 - 7, x1 + 7, y1 + 7), fr, ld=(-0.4, -0.9), tones=4, grain=0.25, seed=int(x0))
    hole = rect(x0, y0, x1, y1)
    c.L.cut(hole)
    if ceu is not None:
        c.L.fill(hole, hexa(ceu))
    if cruz:
        c.L.fill(rect((x0 + x1) // 2 - 1, y0, (x0 + x1) // 2 + 1, y1), fr)
        c.L.fill(rect(x0, (y0 + y1) // 2 - 1, x1, (y0 + y1) // 2 + 1), fr)
    c.L.paint(rect(x0 - 11, y1 + 7, x1 + 11, y1 + 12), claro(fr, 1.2), ld=(0, -1), tones=3)
    if cortina:
        cc = hexa(cortina)
        for sx0, sx1 in ((x0 - 7, x0 + (x1 - x0) * 0.22), (x1 - (x1 - x0) * 0.22, x1 + 7)):
            c.L.paint(poly([(sx0, y0 - 10), (sx1, y0 - 10), (sx1 - 3, y1 + 6), (sx0 + 3, y1 + 6)]), cc, ld=(-0.8, 0), tones=4)
    if luz:
        cx = (x0 + x1) / 2
        c.L.glow(cx, (y0 + y1) / 2, (x1 - x0) * 0.8, hexa(luz), 0.12, ry=(y1 - y0) * 0.9)
        c.fonte(cx, (y0 + y1) / 2, hexa(luz), forca, 380, prof=60, tremor=0.05, solar=True)
        c.luz(cx, (y0 + y1) / 2, (x1 - x0) * 1.0, hexa(luz), forca * 0.6, "PULSO")
    return hole


def sofa(c, x, yb, w=130, cor="#a05a3a", almofada="#e8c070"):
    col = hexa(cor)
    c.L.paint(rrect(x - w / 2, yb - 46, x + w / 2, yb - 14, 8), escuro(col, 0.85), ld=(0, -1), tones=3)
    c.L.paint(rrect(x - w / 2 - 8, yb - 30, x - w / 2 + 12, yb - 4, 6), claro(col, 1.05), ld=(-0.8, -0.5), tones=3)
    c.L.paint(rrect(x + w / 2 - 12, yb - 30, x + w / 2 + 8, yb - 4, 6), claro(col, 1.05), ld=(-0.8, -0.5), tones=3)
    c.L.paint(rrect(x - w / 2 + 8, yb - 26, x + w / 2 - 8, yb - 4, 5), col, ld=(-0.3, -1), tones=4, grain=0.2, seed=int(x))
    c.L.paint(rrect(x - w * 0.34, yb - 36, x - w * 0.34 + 20, yb - 18, 4), hexa(almofada), ld=(-0.5, -0.8), tones=3)
    for dx in (-w / 2 + 2, w / 2 - 6):
        c.L.fill(rect(x + dx, yb - 4, x + dx + 3, yb), (50, 30, 20))


def estante(c, x, yb, w=96, h=150, cor="#5a3c22", seed=1, itens=None):
    """Estante com prateleiras e itens coloridos (livros/frascos)."""
    rng = np.random.default_rng(seed)
    col = hexa(cor)
    c.L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), col, ld=(-1, 0), tones=3, grain=0.25, seed=seed)
    rows = max(2, int(h / 38))
    for r in range(rows):
        y1 = yb - h + 6 + r * (h - 10) / rows; y2 = y1 + (h - 10) / rows - 4
        c.L.fill(rect(x - w / 2 + 4, y1, x + w / 2 - 4, y2), escuro(col, 0.45))
        xx = x - w / 2 + 6
        while xx < x + w / 2 - 8:
            bw = rng.integers(4, 9); bh = rng.uniform(0.5, 0.95) * (y2 - y1)
            cc = itens[int(rng.integers(0, len(itens)))] if itens else ["#8a3a3a", "#3a5a8a", "#c8a84a", "#3a7a5a", "#7a4a8a"][int(rng.integers(0, 5))]
            c.L.paint(rect(xx, y2 - bh, xx + bw, y2), hexa(cc), ld=(-1, 0), tones=3)
            xx += bw + 1
        c.L.fill(rect(x - w / 2 + 4, y2, x + w / 2 - 4, y2 + 3), claro(col, 1.2))


def tapete_redondo(c, x, y, rx, ry, cor="#c8503a", cor2="#f0d890"):
    c.L.paint(ell(x, y, rx, ry), hexa(cor), ld=(0, -1), tones=3, grain=0.2, seed=3)
    c.L.fill(ell(x, y, rx * 0.78, ry * 0.78) & ~ell(x, y, rx * 0.7, ry * 0.7), hexa(cor2))
    c.L.fill(ell(x, y, rx * 0.35, ry * 0.35), hexa(cor2))
    c.L.fill(ell(x, y, rx * 0.25, ry * 0.25), hexa(cor))


def novelo(c, x, yb, r=9, cor="#ff6a8a"):
    c.L.paint(ell(x, yb - r, r, r), hexa(cor), ld=(-0.5, -0.8), tones=4)
    for k in (-0.5, 0, 0.5):
        c.L.shade_add(line([(x - r + 2, yb - r + k * r), (x + r - 2, yb - r + k * r * 0.5 + 3)], 1), (0, 0, 0), 0.25)
    c.L.fill(line([(x + r - 2, yb - 4), (x + r + 14, yb - 1), (x + r + 24, yb - 3)], 1), hexa(cor))


def tigela_gato(c, x, yb, w=22, cor="#4a8ad0", comida="#c8803a"):
    c.L.paint(poly([(x - w / 2, yb - 9), (x + w / 2, yb - 9), (x + w / 2 - 4, yb), (x - w / 2 + 4, yb)]), hexa(cor), ld=(-0.5, -0.8), tones=3)
    c.L.fill(ell(x, yb - 9, w / 2 - 1, 2.6), hexa(comida))
    c.L.fill(rect(x - 3, yb - 6, x + 3, yb - 4), (240, 240, 240))


def balcao(c, x, yb, w=200, h=54, tampo="#6a4a30", frente="#8a5a38", ornato="#d8b858"):
    """Balcao frontal (loja/cafeteria/taverna)."""
    c.L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(frente), ld=(0, -1), tones=4, grain=0.3, seed=int(x))
    for xx in range(int(x - w / 2) + 12, int(x + w / 2) - 8, 34):
        c.L.fill(rect(xx, yb - h + 8, xx + 22, yb - 8) & ~rect(xx + 2, yb - h + 10, xx + 20, yb - 10), escuro(hexa(frente), 0.55))
    c.L.paint(rect(x - w / 2 - 6, yb - h - 8, x + w / 2 + 6, yb - h + 2), hexa(tampo), ld=(0, -1), tones=4, grain=0.2, seed=2)
    c.L.fill(rect(x - w / 2, yb - h + 3, x + w / 2, yb - h + 4), hexa(ornato))
    return yb - h - 8


def lanterna_vermelha(c, x, y, r=12, cor="#e03a2a", fio=40, borla="#e8c050", luz=True):
    col = hexa(cor)
    if fio:
        c.L.fill(rect(x, y - fio, x, y - r), (40, 30, 30))
    c.L.paint(ell(x, y, r, r * 0.85), col, ld=(-0.5, -0.8), tones=4)
    for k in (-0.6, -0.2, 0.2, 0.6):
        c.L.shade_add(line([(x + k * r, y - r * 0.8), (x + k * r * 0.4, y + r * 0.8)], 1), (70, 10, 10), 0.3)
    c.L.fill(rect(x - r * 0.45, y - r * 0.85 - 3, x + r * 0.45, y - r * 0.85), hexa(borla))
    c.L.fill(rect(x - r * 0.45, y + r * 0.85, x + r * 0.45, y + r * 0.85 + 3), hexa(borla))
    c.L.fill(line([(x, y + r * 0.85 + 3), (x, y + r * 0.85 + 13)], 1), hexa(borla))
    c.L.glow(x, y, r * 2.8, col, 0.55)
    if luz:
        c.luz(x, y, r * 3.2, hexa("#ff9a5a"), 0.4, "PULSO")
        c.fonte(x, y, hexa("#ff9a5a"), 0.35, r * 18, prof=40, tremor=0.3)


def gato_dourado(c, x, yb, h=44, cor="#e8c050", luz=True):
    """Estatueta de gato da sorte (corpo sentado, pata acenando) - genérica."""
    col = hexa(cor)
    c.L.paint(ell(x, yb - h * 0.3, h * 0.28, h * 0.3), col, ld=(-0.5, -0.8), tones=4)
    c.L.paint(ell(x, yb - h * 0.72, h * 0.25, h * 0.22), col, ld=(-0.5, -0.8), tones=4)
    c.L.fill(poly([(x - h * 0.22, yb - h * 0.84), (x - h * 0.16, yb - h * 1.0), (x - h * 0.06, yb - h * 0.9)]), col)
    c.L.fill(poly([(x + h * 0.22, yb - h * 0.84), (x + h * 0.16, yb - h * 1.0), (x + h * 0.06, yb - h * 0.9)]), col)
    c.L.fill(ell(x + h * 0.3, yb - h * 0.62, h * 0.07, h * 0.18), claro(col, 1.1))
    c.L.fill(rect(x - h * 0.1, yb - h * 0.74, x - h * 0.06, yb - h * 0.72), (60, 30, 10)); c.L.fill(rect(x + h * 0.06, yb - h * 0.74, x + h * 0.1, yb - h * 0.72), (60, 30, 10))
    c.L.fill(ell(x, yb - h * 0.45, h * 0.07, h * 0.07), (200, 60, 50))
    c.L.glow(x, yb - h * 0.5, h * 0.9, col, 0.4)
    if luz:
        c.luz(x, yb - h * 0.5, h * 1.0, col, 0.25, "PULSO")


def moedas_pilha(c, x, yb, n=6, cor="#e8c050"):
    col = hexa(cor)
    for i in range(n):
        c.L.paint(ell(x + (i % 2) * 2, yb - 3 - i * 4, 9, 3.2), col, ld=(-0.3, -1), tones=3)
        c.L.fill(ell(x + (i % 2) * 2, yb - 3 - i * 4, 3, 1.2), escuro(col, 0.6))
    c.L.glow(x, yb - n * 3, 20, col, 0.3)


def boneco_treino(c, x, yb, h=88, cor="#b08848"):
    col = hexa(cor)
    c.L.paint(rect(x - 6, yb - h, x + 6, yb), col, ld=(-1, 0), tones=4, grain=0.4, seed=int(x))
    c.L.paint(rect(x - 22, yb - h * 0.75, x + 22, yb - h * 0.68), claro(col, 1.1), ld=(0, -1), tones=3)
    c.L.paint(rect(x - 16, yb - h * 0.5, x + 16, yb - h * 0.43), claro(col, 1.1), ld=(0, -1), tones=3)
    c.L.paint(rect(x - 14, yb - 8, x + 14, yb), escuro(col, 0.8), ld=(0, -1), tones=3)
    c.L.fill(rect(x - 6, yb - h * 0.9, x + 6, yb - h * 0.86), (200, 40, 40))


def kakemono(c, x, y, w=36, h=110, cor="#e8e0c0", fita="#7a1a1a", simbolo="#2a2a2a"):
    c.L.paint(rect(x - w / 2, y, x + w / 2, y + h), hexa(cor), ld=(0, -1), tones=3)
    c.L.fill(rect(x - w / 2 - 3, y - 3, x + w / 2 + 3, y + 1), hexa(fita)); c.L.fill(rect(x - w / 2 - 3, y + h, x + w / 2 + 3, y + h + 3), hexa(fita))
    c.L.fill(ell(x, y + h * 0.35, w * 0.28, w * 0.28), hexa(simbolo))
    c.L.fill(line([(x, y + h * 0.55), (x + 3, y + h * 0.72), (x - 2, y + h * 0.85)], 2), hexa(simbolo))


def futon(c, x, yb, w=150, cor="#4a6aa0", travesseiro="#f0e8d0"):
    col = hexa(cor)
    c.L.paint(rrect(x - w / 2, yb - 16, x + w / 2, yb, 5), col, ld=(-0.2, -1), tones=4, grain=0.2, seed=int(x))
    c.L.paint(rrect(x - w / 2 + 4, yb - 20, x - w / 2 + 38, yb - 10, 4), hexa(travesseiro), ld=(-0.3, -1), tones=3)
    c.L.fill(line([(x - 10, yb - 12), (x + w / 2 - 6, yb - 12)], 1), claro(col, 1.3))


def biombo(c, x, yb, w=150, h=110, cor="#e8dcc0", moldura="#6a4a30", motivo="#7a9a6a"):
    n = 3; pw = w / n
    for k in range(n):
        x0 = x - w / 2 + k * pw
        y_top = yb - h + (6 if k % 2 else 0)
        c.L.paint(rect(x0, y_top, x0 + pw - 2, yb), hexa(cor), ld=(-0.3, -0.8), tones=3)
        c.L.fill(rect(x0, y_top, x0 + pw - 2, y_top + 3), hexa(moldura)); c.L.fill(rect(x0, yb - 3, x0 + pw - 2, yb), hexa(moldura))
        c.L.fill(rect(x0, y_top, x0 + 2, yb), hexa(moldura))
        c.L.fill(ell(x0 + pw / 2, yb - h * 0.45, pw * 0.3, pw * 0.3), hexa(motivo))
        c.L.fill(line([(x0 + pw * 0.2, yb - 6), (x0 + pw * 0.5, yb - h * 0.4)], 1), hexa(moldura))


def lousa(c, x, y, w=220, h=110, cor="#1e3a30", moldura="#7a5a38", giz="#e8f0e8"):
    c.L.paint(rect(x - w / 2 - 6, y - 6, x + w / 2 + 6, y + h + 6), hexa(moldura), ld=(-0.4, -0.9), tones=4)
    c.L.paint(rect(x - w / 2, y, x + w / 2, y + h), hexa(cor), ld=(0, -1), tones=3, grain=0.2, seed=3)
    rng = np.random.default_rng(int(x) + 5)
    for r in range(4):
        pts = [(x - w / 2 + 12, y + 18 + r * 22)]
        for k in range(1, int(w / 22)):
            pts.append((x - w / 2 + 12 + k * 20 + rng.uniform(-3, 3), y + 18 + r * 22 + rng.uniform(-4, 4)))
        c.L.fill(line(pts, 1), hexa(giz))
    c.L.fill(ell(x + w * 0.25, y + h * 0.7, 18, 18) & ~ell(x + w * 0.25, y + h * 0.7, 16, 16), hexa(giz))


def carteira(c, x, yb, w=60, cor="#8a6a40", dir=1):
    col = hexa(cor)
    c.L.paint(poly([(x - w / 2, yb - 30), (x + w / 2, yb - 30), (x + w / 2 - 4, yb - 22), (x - w / 2 + 4, yb - 22)]), claro(col, 1.15), ld=(0, -1), tones=3)
    for dx in (-w / 2 + 6, w / 2 - 9):
        c.L.paint(rect(x + dx, yb - 22, x + dx + 3, yb), escuro(col, 0.7), ld=(-1, 0), tones=3)
    c.L.paint(rect(x - 12, yb - 14, x + 12, yb - 10), escuro(col, 0.85), ld=(0, -1), tones=3)


def maquina_cafe(c, x, yb, w=46, h=54, cor="#6a6a74", luz="#ffb060"):
    col = hexa(cor)
    c.L.paint(rrect(x - w / 2, yb - h, x + w / 2, yb, 4), col, ld=(-0.6, -0.6), tones=4)
    c.L.fill(rect(x - w / 2 + 5, yb - h + 8, x + w / 2 - 5, yb - h + 22), hexa(luz))
    c.L.glow(x, yb - h + 14, 30, hexa(luz), 0.35)
    c.L.fill(rect(x - 4, yb - h + 26, x + 4, yb - 12), escuro(col, 0.5))
    c.L.fill(rect(x - 12, yb - 14, x + 12, yb - 8), (230, 230, 230))


def xicara(c, x, y, w=10, cor="#f0e8e0", vapor=True):
    c.L.paint(poly([(x - w / 2, y - 7), (x + w / 2, y - 7), (x + w / 2 - 2, y), (x - w / 2 + 2, y)]), hexa(cor), ld=(-0.5, -0.8), tones=3)
    c.L.fill(ell(x, y - 7, w / 2 - 1, 1.6), (80, 40, 20))
    c.L.fill(line([(x + w / 2, y - 6), (x + w / 2 + 3, y - 4), (x + w / 2, y - 2)], 1), hexa(cor))


def altar(c, x, yb, w=110, h=60, cor="#6a4a30", ouro="#d8b858", luz="#ffb860"):
    col = hexa(cor)
    c.L.paint(rect(x - w / 2, yb - h * 0.5, x + w / 2, yb), col, ld=(0, -1), tones=4, grain=0.3, seed=int(x))
    c.L.paint(rect(x - w / 2 - 6, yb - h * 0.62, x + w / 2 + 6, yb - h * 0.5), claro(col, 1.2), ld=(0, -1), tones=3)
    c.L.fill(rect(x - w / 2, yb - h * 0.3, x + w / 2, yb - h * 0.28), hexa(ouro))
    for dx in (-w * 0.28, w * 0.28):
        c.L.fill(rect(x + dx - 2, yb - h * 0.62 - 14, x + dx + 2, yb - h * 0.62), (240, 230, 210))
        c.L.fill(ell(x + dx, yb - h * 0.62 - 17, 2.5, 4), hexa(luz))
        c.L.glow(x + dx, yb - h * 0.62 - 16, 26, hexa(luz), 0.5)
        c.luz(x + dx, yb - h * 0.62 - 16, 30, hexa(luz), 0.35, "CHAMA")
    c.L.fill(ell(x, yb - h * 0.62 - 6, 7, 7), hexa(ouro))


def espelho_ou_quadro(c, x, y, w=60, h=80, moldura="#c8a850", dentro="#3a5a8a"):
    c.L.paint(rect(x - w / 2 - 4, y - 4, x + w / 2 + 4, y + h + 4), hexa(moldura), ld=(-0.4, -0.9), tones=4)
    c.L.paint(rect(x - w / 2, y, x + w / 2, y + h), hexa(dentro), ld=(-0.5, -0.8), tones=3)


# ------------------------------------------------------------------------------------------------ nautico
def leme(c, x, yb, r=34, cor="#7a5030", metal="#c8a850"):
    col = hexa(cor); cy = yb - r - 24
    c.L.paint(rect(x - 5, cy, x + 5, yb), col, ld=(-1, 0), tones=3)
    ring = ell(x, cy, r, r) & ~ell(x, cy, r - 5, r - 5)
    c.L.paint(ring, col, ld=(-0.5, -0.8), tones=3)
    for k in range(8):
        a = k * math.pi / 4
        c.L.fill(line([(x, cy), (x + math.cos(a) * (r + 7), cy + math.sin(a) * (r + 7))], 2), col)
        c.L.fill(ell(x + math.cos(a) * (r + 8), cy + math.sin(a) * (r + 8), 2.5, 2.5), hexa(metal))
    c.L.fill(ell(x, cy, 5, 5), hexa(metal))


def mastro(c, x, y0, yb, w=14, cor="#6a4428", vela=None, vela_w=120, vela_h=150, cordas=True):
    col = hexa(cor)
    if vela:
        vm = poly([(x - vela_w / 2, y0 + 30), (x + vela_w / 2, y0 + 30), (x + vela_w / 2 - 8, y0 + 30 + vela_h), (x - vela_w / 2 + 8, y0 + 30 + vela_h)])
        c.L.paint(vm, hexa(vela), ld=(-0.4, -0.8), tones=4, grain=0.2, seed=int(x))
        for k in range(1, 4):
            c.L.shade_add(line([(x - vela_w / 2 + 6, y0 + 30 + k * vela_h / 4), (x + vela_w / 2 - 6, y0 + 30 + k * vela_h / 4 + 3)], 1), (0, 0, 0), 0.18)
    c.L.paint(rect(x - w / 2, y0, x + w / 2, yb), col, ld=(-1, 0), tones=4, grain=0.3, seed=int(x))
    c.L.paint(rect(x - vela_w / 2 - 8, y0 + 26, x + vela_w / 2 + 8, y0 + 32), claro(col, 1.1), ld=(0, -1), tones=3)
    if cordas:
        for sgn in (-1, 1):
            c.L.fill(line([(x, y0 + 8), (x + sgn * 110, yb - 6)], 1), (50, 34, 24))


def canhao(c, x, yb, dir=1, cor="#3a3a44", roda="#6a4428"):
    col = hexa(cor)
    c.L.paint(poly([(x - 26 * dir, yb - 34), (x + 24 * dir, yb - 40), (x + 24 * dir, yb - 26), (x - 26 * dir, yb - 22)]), col, ld=(0, -1), tones=4)
    c.L.paint(ell(x + 24 * dir, yb - 33, 3, 7), claro(col, 1.2), ld=(-0.5, -0.5), tones=3)
    c.L.paint(rect(x - 20, yb - 24, x + 20, yb - 14), hexa(roda), ld=(0, -1), tones=3)
    c.L.paint(ell(x - 14, yb - 10, 11, 11), hexa(roda), ld=(-0.5, -0.8), tones=3); c.L.fill(ell(x - 14, yb - 10, 3, 3), (30, 20, 14))
    c.L.paint(ell(x + 14, yb - 10, 11, 11), hexa(roda), ld=(-0.5, -0.8), tones=3); c.L.fill(ell(x + 14, yb - 10, 3, 3), (30, 20, 14))


def mapa_parede(c, x, y, w=90, h=64, cor="#d8c498", tinta="#7a3a1a"):
    c.L.paint(rect(x - w / 2, y, x + w / 2, y + h), hexa(cor), ld=(-0.3, -0.8), tones=4, grain=0.4, seed=int(x))
    rng = np.random.default_rng(int(x))
    pts = [(x - w * 0.4, y + h * 0.7)]
    for k in range(6):
        pts.append((pts[-1][0] + w * 0.13, pts[-1][1] + rng.uniform(-h * 0.2, h * 0.14)))
    c.L.fill(line(pts, 1), hexa(tinta))
    c.L.fill(ell(pts[-1][0], pts[-1][1], 3, 3), (200, 30, 30))
    c.L.fill(line([(x - w * 0.3, y + h * 0.2), (x - w * 0.1, y + h * 0.3), (x, y + h * 0.2)], 1), hexa(tinta))
    for dx in (-w / 2, w / 2):
        c.L.fill(rect(x + dx - 2, y - 3, x + dx + 2, y + h + 3), (90, 60, 34))


def cais(c, y, x0, x1, cor="#6a4a30", estacas=True, alt=24):
    """Tabuado do cais (camada chao/meio): faixa de tabuas (alt px de altura) com estacas; deixa o resto da camada transparente."""
    col = hexa(cor)
    c.L.paint(rect(x0, y, x1, y + alt), col, ld=(0, -1), tones=4, grain=0.35, seed=7)
    for x in range(int(x0), int(x1), 26):
        c.L.fill(rect(x, y, x, y + alt), escuro(col, 0.5))
    for yy in range(int(y) + 18, int(y + alt), 18):
        c.L.fill(rect(x0, yy, x1, yy), escuro(col, 0.6))
    c.L.fill(rect(x0, y, x1, y + 1), claro(col, 1.3))
    if estacas:
        for x in range(int(x0) + 10, int(x1), 120):
            c.L.paint(rect(x, y - 22, x + 8, y + 6), claro(col, 0.85), ld=(-1, 0), tones=3)


def agua(c, y0, y1, topo="#4a9ac0", fundo_="#1a4a70", brilho="#bfe8ff", seed=2, x0=0, x1=None):
    x1 = pix.W if x1 is None else x1
    m = rect(x0, y0, x1, y1)
    c.L.paint_v(m, hexa(topo), hexa(fundo_), y0=int(y0), y1=int(y1))
    rng = np.random.default_rng(seed)
    for _ in range(int((x1 - x0) / 7)):
        x = rng.uniform(x0, x1); y = rng.uniform(y0 + 3, y1 - 3)
        c.L.fill(line([(x - 6, y), (x + 6, y)], 1) & m, hexa(brilho))


def luz_sol(c, x=300, y=40, cor="#fff0c0", forca=0.55, raio=900):
    """Fonte de luz solar (so metadados): tinge o mascote em cenas diurnas ao ar livre."""
    c.fonte(x, y, hexa(cor), forca, raio, prof=80, tremor=0.03, solar=True)
    c.luz(x, y, 160, hexa(cor), forca * 0.3, "PULSO")


def frasco(c, x, yb, h=22, cor="#7a4aff", brilho=True):
    col = hexa(cor)
    c.L.paint(ell(x, yb - h * 0.32, h * 0.32, h * 0.32), col, ld=(-0.5, -0.8), tones=4)
    c.L.paint(rect(x - h * 0.1, yb - h * 0.9, x + h * 0.1, yb - h * 0.5), col, ld=(-1, 0), tones=3)
    c.L.fill(rect(x - h * 0.13, yb - h, x + h * 0.13, yb - h * 0.9), (150, 100, 60))
    if brilho:
        c.L.glow(x, yb - h * 0.35, h * 0.9, col, 0.35)


def prateleira_frascos(c, x, y, w=120, n=2, seed=1, cores=("#7a4aff", "#3aff8a", "#ff5a8a", "#4ac8ff", "#ffc83a"), cor="#4a3220"):
    rng = np.random.default_rng(seed)
    for r in range(n):
        yy = y + r * 40
        c.L.paint(rect(x - w / 2, yy, x + w / 2, yy + 5), hexa(cor), ld=(0, -1), tones=3)
        xx = x - w / 2 + 10
        while xx < x + w / 2 - 8:
            frasco(c, xx, yy, rng.uniform(16, 28), cores[int(rng.integers(0, len(cores)))], brilho=bool(rng.random() < 0.5))
            xx += rng.uniform(14, 22)


def vassoura_rack(c, x, yb, h=100, cor="#6a4a30"):
    col = hexa(cor)
    c.L.fill(line([(x - 14, yb), (x + 6, yb - h)], 3), col)
    c.L.fill(poly([(x - 20, yb + 2), (x - 8, yb - 2), (x - 6, yb - 30), (x - 26, yb - 16)]), (200, 170, 70))


def ameias(c, x0, x1, y, h=26, cor="#3a3f6a", passo=44, w=26):
    col = hexa(cor)
    c.L.paint(rect(x0, y, x1, y + 14), col, ld=(0, -1), tones=3)
    for x in range(int(x0), int(x1), passo):
        c.L.paint(rect(x, y - h, x + w, y), col, ld=(-1, 0), tones=3, grain=0.2, seed=x)


def tenda_listrada(c, x, y, w, h, cor="#e8e0c0", cor2="#a02a2a", n=8, ondas=True):
    pw = w / n
    for k in range(n):
        co = cor if k % 2 == 0 else cor2
        c.L.paint(poly([(x + k * pw, y), (x + (k + 1) * pw, y), (x + (k + 1) * pw - 1, y + h), (x + k * pw + 1, y + h)]), hexa(co), ld=(-0.2, -1), tones=3)
        if ondas:
            c.L.fill(ell(x + k * pw + pw / 2, y + h, pw / 2, 5) & (pix.YY >= y + h - 1), hexa(co))


def estatua_raposa(c, x, yb, h=60, cor="#9a9aa8", fita="#c02a2a", luz=None, dir=1):
    """Estatua de raposa sentada de pedra (guardia de santuario), com fita vermelha."""
    col = hexa(cor)
    c.L.paint(rect(x - h * 0.3, yb - 8, x + h * 0.3, yb), escuro(col, 0.8), ld=(0, -1), tones=3)
    c.L.paint(poly([(x - h * 0.22, yb - 8), (x + h * 0.22, yb - 8), (x + h * 0.14, yb - h * 0.62), (x - h * 0.14, yb - h * 0.62)]), col, ld=(-0.6, -0.5), tones=4, grain=0.3, seed=int(x))
    c.L.paint(ell(x, yb - h * 0.72, h * 0.2, h * 0.17), col, ld=(-0.6, -0.6), tones=4)
    c.L.fill(poly([(x - h * 0.17, yb - h * 0.8), (x - h * 0.1, yb - h * 1.0), (x - h * 0.02, yb - h * 0.84)]), col)
    c.L.fill(poly([(x + h * 0.17, yb - h * 0.8), (x + h * 0.1, yb - h * 1.0), (x + h * 0.02, yb - h * 0.84)]), col)
    c.L.fill(poly([(x + h * 0.14 * dir, yb - h * 0.7), (x + h * 0.3 * dir, yb - h * 0.66), (x + h * 0.14 * dir, yb - h * 0.62)]), claro(col, 1.1))
    c.L.fill(rect(x - h * 0.18, yb - h * 0.6, x + h * 0.18, yb - h * 0.55), hexa(fita))
    c.L.fill(poly([(x - h * 0.3 * dir, yb - 8), (x - h * 0.42 * dir, yb - h * 0.3), (x - h * 0.2 * dir, yb - h * 0.45)]), escuro(col, 0.85))
    if luz:
        c.L.glow(x, yb - h * 0.72, h * 0.8, hexa(luz), 0.3)
        c.luz(x, yb - h * 0.72, h * 0.9, hexa(luz), 0.25, "PULSO")


def torii_fila(c, x_ini, x_fim, yb, n, h, cor="#b02a2a", topo="#20202a", w_ini=None, esc_fim=0.55):
    """Fila de torii em perspectiva (do maior para o menor), para a camada fundo."""
    w0 = w_ini or h * 1.1
    for i in range(n):
        t = i / max(1, n - 1)
        s = 1 - (1 - esc_fim) * t
        x = x_ini + (x_fim - x_ini) * t
        hh = h * s; ww = w0 * s
        pw = max(5, 12 * s)
        c.L.paint(rect(x - ww / 2, yb - hh, x - ww / 2 + pw, yb), hexa(cor), ld=(-1, 0), tones=3)
        c.L.paint(rect(x + ww / 2 - pw, yb - hh, x + ww / 2, yb), hexa(cor), ld=(-1, 0), tones=3)
        c.L.paint(rect(x - ww / 2 - pw, yb - hh - 2, x + ww / 2 + pw, yb - hh + pw * 0.7), hexa(topo), ld=(0, -1), tones=3)
        c.L.paint(rect(x - ww / 2, yb - hh + pw * 1.6, x + ww / 2, yb - hh + pw * 2.3), hexa(cor), ld=(0, -1), tones=3)


def chama_azul(c, x, y, r=10, cor="#6ad0ff"):
    """Fogo-fatuo (so arte estatica + luz); a chama viva vem do CenarioVivo."""
    col = hexa(cor)
    c.L.fill(poly([(x - r * 0.5, y), (x, y - r * 1.8), (x + r * 0.5, y)]) | ell(x, y, r * 0.5, r * 0.5), claro(col, 1.0))
    c.L.glow(x, y - r * 0.5, r * 3, col, 0.5)
    c.luz(x, y - r * 0.5, r * 3.5, col, 0.4, "CHAMA_COR")
    c.fonte(x, y - r * 0.5, col, 0.4, r * 18, prof=40, tremor=0.6)


def neon(c, x, y, w, h, cor="#ff3a8a", forma="rect"):
    col = hexa(cor)
    if forma == "rect":
        m = rect(x, y, x + w, y + h) & ~rect(x + 3, y + 3, x + w - 3, y + h - 3)
    else:
        m = ell(x, y, w, h) & ~ell(x, y, w - 3, h - 3)
    c.L.fill(m, claro(col, 1.2)); c.L.glow(x + (w / 2 if forma == "rect" else 0), y + (h / 2 if forma == "rect" else 0), max(w, h) * 1.2, col, 0.35)
    c.luz(x + (w / 2 if forma == "rect" else 0), y + (h / 2 if forma == "rect" else 0), max(w, h) * 1.3, col, 0.3, "PULSO")


def chuva_fundo(c, n=140, cor="#8ab0d0", seed=3, x1=None):
    rng = np.random.default_rng(seed)
    x1 = pix.W if x1 is None else x1
    for _ in range(n):
        x = rng.uniform(0, x1); y = rng.uniform(0, 380); L = rng.uniform(6, 14)
        c.L.fill(line([(x, y), (x - L * 0.2, y + L)], 1), hexa(cor), alpha=140)


def vitrine(c, x0, y0, x1, y1, luz="#ffd890", moldura="#2a2a34"):
    c.L.paint(rect(x0 - 5, y0 - 5, x1 + 5, y1 + 5), hexa(moldura), ld=(-0.4, -0.9), tones=3)
    c.L.fill(rect(x0, y0, x1, y1), hexa(luz))
    c.L.paint_v(rect(x0, y0, x1, y1), hexa(luz), tuple(v * 0.55 for v in hexa(luz)), y0=y0, y1=y1)
    c.L.glow((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.8, hexa(luz), 0.3, ry=(y1 - y0))
    c.luz((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.9, hexa(luz), 0.3, "PULSO")
    c.fonte((x0 + x1) / 2, (y0 + y1) / 2, hexa(luz), 0.3, 340, prof=50, tremor=0.1)
