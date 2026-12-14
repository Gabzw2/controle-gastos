"""Props e helpers novos dos temas gato_* / raposa / unicornio_* (grupo cenas_gato_uni).  Convencao: f(c, x, yb, ..., cor=None)."""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, noise, poly, rect, rrect
from pix import line as _line_pix


def line(pts, w=1):
    return _line_pix(pts, max(1, int(round(w))))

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


# ================================================================================================ RODADA DE CAPRICHO (cap_gato_uni)
import dataclasses

W_ = lambda: pix.W


def _rng(seed): return np.random.default_rng(abs(int(seed)) % (2 ** 31))


def mais(amb, longe=None, fundo=None, chao=None, meio=None, frente=None, vivos=(), emissores=(), luz=None, pre_meio=True):
    """Devolve um Amb com funcoes extras: longe/fundo/chao/frente rodam DEPOIS da original; meio roda ANTES (o outline final da original cobre tudo)."""
    def seq(f, g, antes=False):
        if g is None: return f
        if antes: return lambda c: (g(c), f(c))
        return lambda c: (f(c), g(c))
    return dataclasses.replace(amb, longe=seq(amb.longe, longe), fundo=seq(amb.fundo, fundo), chao=seq(amb.chao, chao),
                               meio=seq(amb.meio, meio, pre_meio), frente=seq(amb.frente, frente),
                               vivos=list(amb.vivos) + list(vivos), emissores=list(amb.emissores) + list(emissores),
                               luz=luz or amb.luz)


def luz_prop(c, x, y, r, cor, forca=0.45, tipo="PULSO", glow=0.5, prof=40, tremor=0.15, solar=False):
    """Luz completa: halo pintado + LuzCenario + FonteLuz."""
    if glow: c.L.glow(x, y, r * 0.8, hexa(cor), glow)
    c.luz(x, y, r, hexa(cor), forca, tipo)
    c.fonte(x, y, hexa(cor), min(1.0, forca * 1.05), r * 5.5, prof=prof, tremor=tremor, solar=solar)


def sol_ext(c, x=560, y=40, cor="#fff0c0", forca=0.6, raio=120, disco=0):
    """Fonte de luz do sol (exterior diurno): disco opcional + halo + FonteLuz solar."""
    if disco: c.L.fill(ell(x, y, disco, disco), hexa("#fffbe0"))
    c.L.glow(x, y, raio * 0.9, hexa(cor), 0.45)
    c.L.glow(x, y, raio * 0.35, hexa(cor), 0.8)
    c.luz(x, y, raio, hexa(cor), forca, "PULSO")
    c.fonte(x, y, hexa(cor), forca, 1400, prof=60, tremor=0.05, solar=True)


def lua_ext(c, x=560, y=40, cor="#cfe0ff", forca=0.45, raio=110):
    c.L.glow(x, y, raio * 0.8, hexa(cor), 0.35)
    c.luz(x, y, raio, hexa(cor), forca, "PULSO")
    c.fonte(x, y, hexa(cor), forca, 1300, prof=60, tremor=0.05, solar=True)


# ---------------------------------------------------------------------------------------------- chuva de verdade
def chuva_traco(c, x0=0, y0=0, x1=None, y1=380, n=220, cor="#a8bcd4", seed=1, comp=(10, 24), inc=0.22, alfa=150, camadas=2):
    """Traços de chuva inclinados (dois tamanhos/grossuras), mais finos e fracos longe, mais fortes perto."""
    r = _rng(seed); x1 = pix.W if x1 is None else x1
    col = hexa(cor)
    for i in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1); L = r.uniform(*comp)
        a = int(alfa * (0.55 + 0.45 * r.random()))
        w = 1 if i % 5 else 2
        c.L.fill(line([(x, y), (x - L * inc, y + L)], w), col, alpha=a)
        if i % 3 == 0:   # cabeca brilhante do traco
            c.L.fill(rect(x - L * inc - 1, y + L - 1, x - L * inc + 1, y + L + 1), claro(col, 1.25), alpha=min(255, a + 40))


def respingos(c, y0, y1, x0, x1, n=40, cor="#c8d8f0", seed=1):
    """Aneis de gota no chao molhado + gotas saltando."""
    r = _rng(seed); col = hexa(cor)
    for _ in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1); k = (y - y0) / max(1, y1 - y0)
        rx = 3 + 7 * k + r.uniform(0, 3)
        c.L.fill(ell(x, y, rx, rx * 0.28) & ~ell(x, y, rx - 1.3, max(0.3, rx * 0.28 - 0.8)), col, alpha=int(110 + 80 * k))
        if r.random() < 0.35:
            c.L.fill(rect(x - 1, y - 4 - 3 * k, x, y - 2), col, alpha=150)


def calha_pingo(c, x, y0, y1, cor="#9ab4d0"):
    """Fio d'agua escorrendo de beiral/calha."""
    for dx in (-1, 1):
        c.L.fill(line([(x + dx, y0), (x + dx, y1)], 1), hexa(cor), alpha=130)
    c.L.fill(ell(x, y1, 5, 1.5), hexa(cor), alpha=130)


# ---------------------------------------------------------------------------------------------- arvores melhores
def cerejeira(c, x, yb, h=200, tronco="#5a3a34", flor=("#ffd0e0", "#ff9ec2", "#e86a9a"), seed=1, folhas_chao=True, luz_k=0.0):
    """Cerejeira de verdade: tronco torto e afunilado, galhos bifurcados e touceiras de flores com vazios (ceu entre os galhos), petalas caindo."""
    r = _rng(seed); tr = hexa(tronco); f0, f1, f2 = (hexa(f) for f in flor)
    def galho(p0, ang, comp, w, prof):
        x0, y0 = p0; pts = [p0]
        n = max(3, int(comp / 12)); a = ang
        for i in range(n):
            a += r.uniform(-0.28, 0.28)
            x0 += math.cos(a) * comp / n; y0 += math.sin(a) * comp / n
            pts.append((x0, y0))
        c.L.paint(line(pts, max(1.4, w)), tr, ld=(-0.8, -0.3), tones=3)
        return pts
    # tronco
    tw = h * 0.07
    tp = [(x - tw, yb), (x - tw * 0.6, yb - h * 0.25), (x - tw * 0.4 + r.uniform(-6, 6), yb - h * 0.5), (x + tw * 0.4, yb - h * 0.5), (x + tw * 0.65, yb - h * 0.25), (x + tw, yb)]
    c.L.paint(poly(tp + [(x - tw * 1.8, yb + 2), (x + tw * 1.8, yb + 2)]), tr, ld=(-0.8, -0.2), tones=4, grain=0.3, seed=abs(int(x)))
    c.L.fill(line([(x - tw * 0.5, yb - 6), (x - tw * 0.3, yb - h * 0.45)], 1), claro(tr, 0.6))
    pontas = []
    base = (x, yb - h * 0.48)
    for k, ang in enumerate((-2.5, -2.0, -1.57, -1.1, -0.65)):
        pts = galho(base, ang, h * r.uniform(0.34, 0.5), tw * 0.5, 0)
        pontas.append(pts[-1])
        for sub in (1, 2):
            if len(pts) > 2:
                pp = pts[min(len(pts) - 1, max(1, sub * len(pts) // 3))]
                pontas += galho(pp, ang + r.choice((-0.9, 0.9)), h * r.uniform(0.18, 0.3), tw * 0.28, 0)[-1:]
    # touceiras: varios blobs pequenos agrupados em torno das pontas (vazios entre eles)
    for (px, py) in pontas:
        for _ in range(7):
            bx = px + r.normal(0, h * 0.075); by = py + r.normal(0, h * 0.055); rr = r.uniform(h * 0.035, h * 0.065)
            c.L.fill(ell(bx + 1, by + 2, rr, rr * 0.82), f2)
            c.L.fill(ell(bx, by, rr, rr * 0.82), f1)
            c.L.fill(ell(bx - rr * 0.25, by - rr * 0.3, rr * 0.55, rr * 0.45), f0)
        for _ in range(4):
            qx = px + r.normal(0, h * .12); qy = py + r.normal(0, h * .08)
            c.L.fill(rect(qx, qy, qx + 1.5, qy + 1.5), claro(f0, 1.1))
    if folhas_chao:
        for _ in range(14):
            c.L.fill(ell(x + r.normal(0, h * 0.28), yb + r.uniform(-2, 6), 2.2, 1.0), f0)
    if luz_k:
        c.L.glow(x, yb - h * 0.7, h * 0.5, f1, luz_k)


def arvore_cristal_fina(c, x, yb, h=200, cor="#7ae8ff", cor2="#c8a0ff", tronco="#3a3a6a", seed=1, luz=True):
    """Arvore de cristal: tronco retorcido escuro e galhos que terminam em cachos de cristais facetados que brilham (sem copa-bolha)."""
    r = _rng(seed); tr = hexa(tronco); c1, c2 = hexa(cor), hexa(cor2)
    tw = h * 0.05
    c.L.paint(poly([(x - tw * 1.6, yb + 2), (x - tw, yb - h * 0.3), (x - tw * 0.6, yb - h * 0.55), (x + tw * 0.6, yb - h * 0.55), (x + tw, yb - h * 0.3), (x + tw * 1.6, yb + 2)]), tr, ld=(-0.8, -0.3), tones=4, grain=0.3, seed=abs(int(x)))
    base = (x, yb - h * 0.52); pontas = []
    for ang in (-2.6, -2.1, -1.57, -1.05, -0.55):
        x0, y0 = base; a = ang; pts = [base]
        L = h * r.uniform(0.3, 0.46)
        for i in range(4):
            a += r.uniform(-0.3, 0.3); x0 += math.cos(a) * L / 4; y0 += math.sin(a) * L / 4; pts.append((x0, y0))
        c.L.paint(line(pts, tw * 0.7), tr, ld=(-0.8, -0.3), tones=3)
        pontas.append(pts[-1]); pontas.append(pts[2])
    def shard(px, py, hh, ww, ang, col):
        tip = (px + math.sin(ang) * hh, py - math.cos(ang) * hh)
        l = (px - math.cos(ang) * ww, py - math.sin(ang) * ww); rgt = (px + math.cos(ang) * ww, py + math.sin(ang) * ww)
        mid = (px + math.sin(ang) * hh * 0.35, py - math.cos(ang) * hh * 0.35)
        c.L.fill(poly([l, tip, mid]), claro(col, 1.18)); c.L.fill(poly([rgt, tip, mid]), escuro(col, 0.72)); c.L.fill(poly([l, mid, rgt]), col)
    for (px, py) in pontas:
        for i in range(5):
            shard(px + r.normal(0, 5), py + r.normal(0, 4), h * r.uniform(0.1, 0.19), h * r.uniform(0.016, 0.03), r.uniform(-1.0, 1.0), c1 if r.random() < 0.65 else c2)
        c.L.glow(px, py - 8, h * 0.12, c1, 0.28)
    if luz:
        c.luz(x, yb - h * 0.7, h * 0.4, c1, 0.3, "PULSO")


# ---------------------------------------------------------------------------------------------- molduras de frente
def galho_frente(c, lado=1, cor="#2a1a22", flor=("#ffd0e0", "#ff9ec2"), seed=1, comp=330, x_ini=None, y_ini=-6, n_flor=16, folha=None):
    """Galho em primeiro plano entrando pela borda (lado 1=esq, -1=dir), na camada frente (1280). Fica fora do miolo."""
    r = _rng(seed); col = hexa(cor); W = pix.W
    x0 = (0 if lado == 1 else W) if x_ini is None else x_ini
    pts = [(x0 - lado * 10, y_ini)]; x, y = pts[0]; a = 0.55 if lado == 1 else math.pi - 0.55
    for i in range(7):
        a += r.uniform(-0.18, 0.28) * (1 if lado == 1 else -1)
        x += math.cos(a) * comp / 7; y += math.sin(a) * comp / 7 * 0.55; pts.append((x, y))
    c.L.paint(line(pts, 11), col, ld=(0, 1), tones=3)
    c.L.fill(line([(p[0] + 1, p[1] - 3) for p in pts], 2), claro(col, 1.5))
    sec = []
    for i in (2, 4, 5):
        px, py = pts[i]; aa = a + r.choice((-1, 1)) * 0.7 * lado
        qs = [(px, py)]
        for j in range(3):
            qs.append((qs[-1][0] + math.cos(aa) * 34 * lado, qs[-1][1] + abs(math.sin(aa)) * 26 + 8)); aa += 0.2
        c.L.paint(line(qs, 5), col, ld=(0, 1), tones=3); sec += qs
    for (px, py) in pts[2:] + sec:
        for _ in range(max(1, n_flor // 6)):
            bx, by = px + r.normal(0, 16), py + r.normal(0, 14)
            if folha:
                c.L.fill(ell(bx, by, 7, 3), hexa(folha))
            else:
                rr = r.uniform(5, 9)
                c.L.fill(ell(bx, by, rr, rr * 0.8), hexa(flor[1])); c.L.fill(ell(bx - 1, by - 1, rr * 0.6, rr * 0.5), hexa(flor[0]))


def cortina_frente(c, lado=1, cor="#6a1a2a", cor2="#c8a060", w=120, h=300, seed=1):
    """Cortina/reposteiro pendurado na borda (frente), com franja e laco."""
    W = pix.W; x0 = 0 if lado == 1 else W - w
    r = _rng(seed)
    poly_pts = [(x0, -4), (x0 + w, -4)] + [(x0 + w * (1 - 0.5 * (i / 6)) + (6 if i % 2 else -4) * lado * (1 if lado == 1 else -1), h * (i / 6) ) for i in range(1, 7)][::1]
    # corpo em faixas verticais pregueadas
    n = 6
    for i in range(n):
        xa = x0 + w * i / n; xb = x0 + w * (i + 1) / n
        sh = 1.0 + (0.25 if i % 2 == 0 else -0.2)
        bot = h * (0.55 + 0.45 * (1 - (i / n if lado == 1 else 1 - i / n)))
        c.L.paint(poly([(xa, -4), (xb, -4), (xb - 2, bot + 6 * (i % 2)), (xa + 2, bot - 4 * (i % 2))]), tuple(min(255, v * sh) for v in hexa(cor)), ld=(-0.8, 0), tones=3)
    c.L.fill(rect(x0, -4, x0 + w, 12), hexa(cor2))
    for i in range(0, w, 8): c.L.fill(rect(x0 + i, 12, x0 + i + 2, 18), hexa(cor2))
    c.L.fill(rect(x0 + (0 if lado == 1 else w - 22), h * 0.5, x0 + (22 if lado == 1 else w), h * 0.5 + 6), hexa(cor2))


def pilar_frente(c, x, cor="#1a1018", cor2="#c8a060", w=46, h=470, lado=1):
    c.L.paint(rect(x - w / 2, -4, x + w / 2, h), hexa(cor), ld=(-1, 0), tones=4)
    for yy in (30, h - 40):
        c.L.paint(rect(x - w / 2 - 6, yy, x + w / 2 + 6, yy + 14), hexa(cor2), ld=(0, -1), tones=3)
    c.L.fill(rect(x - w / 2 + 6, 60, x - w / 2 + 8, h - 60), claro(hexa(cor), 1.8))


def planta_frente(c, x, yb=470, h=130, cor="#1a3a22", cor2="#2a5a32", n=9, seed=1, brilho=None):
    """Folhagem larga em primeiro plano, canto inferior."""
    r = _rng(seed)
    for i in range(n):
        a = -math.pi / 2 + (i - n / 2) * 0.28 + r.uniform(-0.1, 0.1); L = h * r.uniform(0.6, 1.0)
        ex, ey = x + math.cos(a) * L, yb + math.sin(a) * L
        mx, my = x + math.cos(a) * L * 0.55, yb + math.sin(a) * L * 0.55
        nx, ny = -math.sin(a) * L * 0.16, math.cos(a) * L * 0.16
        c.L.paint(poly([(x, yb), (mx + nx, my + ny), (ex, ey), (mx - nx, my - ny)]), hexa(cor if i % 2 else cor2), ld=(-0.6, -0.6), tones=3)
        c.L.fill(line([(x, yb), (ex, ey)], 1), claro(hexa(cor2), 1.4))
    if brilho: c.L.glow(x, yb - h * 0.5, h * 0.6, hexa(brilho), 0.12)


def vinheta_frente(c, cor="#05040a", k=0.5, larg=140):
    """Escurecimento nas bordas (moldura suave) da camada frente."""
    W = pix.W
    for sgn, x in ((1, 0), (-1, W)):
        for i in range(0, larg, 6):
            a = int(255 * k * (1 - i / larg) ** 2)
            c.L.fill(rect(x + sgn * i - (0 if sgn == 1 else 6), 0, x + sgn * i + (6 if sgn == 1 else 0), 470), hexa(cor), alpha=a)


def poeira_luz(c, x, y, r=60, cor="#fff0c0", n=14, seed=1):
    rr = _rng(seed)
    for _ in range(n):
        c.L.glow(x + rr.normal(0, r * 0.5), y + rr.normal(0, r * 0.7), rr.uniform(2, 4), hexa(cor), rr.uniform(0.15, 0.4))


# ---------------------------------------------------------------------------------------------- decoracao de parede / detalhes
def prateleira(c, x, y, w=120, itens="xicaras", cor="#5a3a22", seed=1, tabua=True):
    """Prateleira com objetinhos pequenos em cima. itens: xicaras frascos livros vasos latas brinquedos pergaminhos velas bonecas."""
    r = _rng(seed); col = hexa(cor)
    if tabua:
        c.L.paint(rect(x, y, x + w, y + 5), col, ld=(0, -1), tones=3)
        for bx in (x + 8, x + w - 12): c.L.fill(poly([(bx, y + 5), (bx + 5, y + 5), (bx, y + 14)]), escuro(col, 0.7))
    cores = [hx(s) for s in ("#e8e0d0", "#c8503a", "#4a8ac0", "#e8b040", "#6aa050", "#a05ac0", "#e87a9a")]
    xx = x + 8
    while xx < x + w - 10:
        k = cores[int(r.integers(0, len(cores)))]; hh = r.uniform(9, 20); ww = r.uniform(6, 11)
        if itens == "xicaras":
            c.L.fill(rect(xx, y - 7, xx + 8, y), k); c.L.fill(rect(xx + 8, y - 6, xx + 10, y - 3), k)
        elif itens == "frascos":
            c.L.fill(rect(xx, y - hh, xx + ww, y), claro(k, 0.9) if r.random() < .5 else k); c.L.fill(rect(xx + 2, y - hh - 3, xx + ww - 2, y - hh), hx("#8a6a40")); c.L.fill(rect(xx + 1, y - hh + 3, xx + 2, y - 3), claro(k, 1.5))
        elif itens == "livros":
            c.L.fill(rect(xx, y - hh, xx + 5, y), k); xx -= 1
        elif itens == "vasos":
            c.L.fill(ell(xx + 5, y - 6, 6, 6), k); c.L.fill(rect(xx + 3, y - 12, xx + 7, y - 8), k); c.L.fill(ell(xx + 5, y - 15, 4, 4), hx("#4a8a3a"))
        elif itens == "latas":
            c.L.fill(rect(xx, y - 12, xx + 9, y), k); c.L.fill(rect(xx, y - 8, xx + 9, y - 6), hx("#f4ecd8"))
        elif itens == "brinquedos":
            c.L.fill(ell(xx + 5, y - 5, 5, 5), k); c.L.fill(rect(xx + 1, y - 12, xx + 9, y - 9), claro(k, 0.8))
        elif itens == "pergaminhos":
            c.L.fill(rect(xx, y - 5, xx + 18, y), hx("#e8dcb8")); c.L.fill(ell(xx + 18, y - 2.5, 2.5, 2.5), hx("#c8b080")); c.L.fill(rect(xx + 2, y - 9, xx + 14, y - 5), hx("#d8c898"))
        elif itens == "velas":
            c.L.fill(rect(xx, y - 14, xx + 4, y), hx("#f0e8d8")); c.L.fill(rect(xx + 1, y - 18, xx + 3, y - 14), hx("#ffcf60")); c.L.glow(xx + 2, y - 17, 10, hx("#ffcf60"), 0.3)
        else:
            c.L.fill(ell(xx + 4, y - 7, 4, 6), k)
        xx += ww + r.uniform(3, 9)


def quadro_pequeno(c, x, y, w=40, h=52, moldura="#6a4220", cor="#e8b050", tipo="paisagem"):
    c.L.paint(rect(x - 3, y - 3, x + w + 3, y + h + 3), hexa(moldura), ld=(-0.5, -0.8), tones=3)
    c.L.fill(rect(x, y, x + w, y + h), hexa(cor))
    k = hexa(cor)
    if tipo == "paisagem":
        c.L.fill(poly([(x, y + h), (x + w * 0.4, y + h * 0.4), (x + w * 0.7, y + h * 0.75), (x + w, y + h * 0.5), (x + w, y + h)]), escuro(k, 0.55))
        c.L.fill(ell(x + w * 0.75, y + h * 0.25, w * 0.1, w * 0.1), claro(k, 1.45))
    elif tipo == "retrato":
        c.L.fill(ell(x + w / 2, y + h * 0.42, w * 0.22, h * 0.22), escuro(k, 0.5)); c.L.fill(ell(x + w / 2, y + h * 1.0, w * 0.38, h * 0.3), escuro(k, 0.5))
    elif tipo == "peixe":
        c.L.fill(ell(x + w / 2, y + h / 2, w * 0.3, h * 0.16), escuro(k, 0.5)); c.L.fill(poly([(x + w * 0.8, y + h / 2), (x + w * 0.95, y + h * 0.35), (x + w * 0.95, y + h * 0.65)]), escuro(k, 0.5))
    elif tipo == "pata":
        for dx, dy in ((-0.2, 0.0), (0.0, -0.15), (0.2, 0.0)): c.L.fill(ell(x + w / 2 + dx * w, y + h * 0.4 + dy * h, w * 0.07, w * 0.09), escuro(k, 0.5))
        c.L.fill(ell(x + w / 2, y + h * 0.62, w * 0.17, w * 0.13), escuro(k, 0.5))
    elif tipo == "estrela":
        for i in range(5):
            c.L.fill(ell(x + w * (0.2 + 0.15 * i), y + h * (0.25 + 0.4 * ((i * 7) % 3) / 3), 1.6, 1.6), claro(k, 1.6))


def quadros_fila(c, lista):
    """lista: [(x,y,w,h,moldura,cor,tipo)]"""
    for it in lista: quadro_pequeno(c, *it)


def relogio_parede(c, x, y, r=16, cor="#e8dcc0", aro="#6a4220", ponteiros="#2a1a14"):
    c.L.paint(ell(x, y, r + 3, r + 3), hexa(aro), ld=(-0.5, -0.8), tones=3)
    c.L.fill(ell(x, y, r, r), hexa(cor))
    c.L.fill(line([(x, y), (x, y - r * 0.7)], 1), hexa(ponteiros)); c.L.fill(line([(x, y), (x + r * 0.5, y + r * 0.2)], 1), hexa(ponteiros))
    for a in range(12): c.L.fill(rect(x + math.sin(a * .5236) * r * .85, y - math.cos(a * .5236) * r * .85, x + math.sin(a * .5236) * r * .85 + 1, y - math.cos(a * .5236) * r * .85 + 1), hexa(ponteiros))


def planta_vaso(c, x, yb, h=60, folha="#4a8a3a", vaso="#a0603a", tipo="folhas"):
    c.L.paint(poly([(x - 9, yb - 16), (x + 9, yb - 16), (x + 6, yb), (x - 6, yb)]), hexa(vaso), ld=(-0.8, -0.3), tones=3)
    c.L.fill(rect(x - 10, yb - 18, x + 10, yb - 15), claro(hexa(vaso), 1.2))
    fl = hexa(folha)
    n = 7
    for i in range(n):
        a = -math.pi / 2 + (i - n / 2 + .5) * 0.38
        L = h * (0.7 + 0.3 * ((i * 5) % 3) / 3)
        ex, ey = x + math.cos(a) * L * 0.6, yb - 16 + math.sin(a) * L
        c.L.paint(ell((x + ex) / 2, (yb - 16 + ey) / 2, 5, L * 0.5), fl if i % 2 else claro(fl, 0.8), ld=(-0.5, -0.8), tones=3) if tipo == "folhas" else c.L.fill(line([(x, yb - 16), (ex, ey)], 2), fl)
    if tipo == "flor":
        for i in range(4): c.L.fill(ell(x + (i - 1.5) * 7, yb - 16 - h * (0.6 + 0.1 * (i % 2)), 4, 4), hx("#ff8aa8"))


def guirlanda(c, x0, x1, y, cores=("#ff5a6a", "#ffe45a", "#6adf6a", "#5ac8ff"), n=14, caida=14, luz=False, fio="#3a2a22", seed=1):
    """Fio com bandeirolas ou luzinhas pendurado em catenaria."""
    r = _rng(seed)
    pts = [(x0 + (x1 - x0) * i / 40, y + caida * math.sin(math.pi * i / 40)) for i in range(41)]
    c.L.fill(line(pts, 1), hexa(fio))
    for i in range(n):
        t = (i + 0.5) / n; px = x0 + (x1 - x0) * t; py = y + caida * math.sin(math.pi * t)
        k = hexa(cores[i % len(cores)])
        if luz:
            c.L.fill(ell(px, py + 3, 2.5, 3), k); c.L.glow(px, py + 3, 7, k, 0.35)
        else:
            c.L.fill(poly([(px - 4, py), (px + 4, py), (px, py + 9)]), k)


def pegadas_gato(c, x0, x1, y, n=10, cor="#3a2a22", alfa=90, seed=1):
    r = _rng(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1); yy = y + (8 if i % 2 else -2) + r.uniform(-2, 2)
        c.L.fill(ell(x, yy, 3.2, 2.5), hexa(cor), alpha=alfa)
        for dx in (-3.2, -1.1, 1.1, 3.2): c.L.fill(ell(x + dx, yy - 3.8 + abs(dx) * .3, 1.1, 1.3), hexa(cor), alpha=alfa)


def tapete_estilo(c, estilo, y0, y1, x0, x1, cor, cor2, borda=None, cor3=None, franjas=True):
    """Tapete/piso com a cara do tema (substitui o tapete de losangos). estilo: patas estrelas ondas tatame escamas xadrez flores runas moedas nuvens"""
    L = c.L; cy = (y0 + y1) / 2; k0, k2 = hexa(cor), hexa(cor2); b = hexa(borda or cor2)
    L.paint(rect(x0, y0, x1, y1), k0, ld=(0, -1), tones=3, grain=0.25, seed=9)
    L.fill(rect(x0, y0, x1, y0 + 2), b); L.fill(rect(x0, y1 - 2, x1, y1), b)
    L.fill(rect(x0, y0 + 5, x1, y0 + 5), k2); L.fill(rect(x0, y1 - 6, x1, y1 - 6), k2)
    h = y1 - y0
    if estilo == "patas":
        for i, x in enumerate(range(int(x0 + 24), int(x1 - 14), 54)):
            yy = cy + (7 if i % 2 else -7)
            L.fill(ell(x, yy + 2, 6, 4.5), k2)
            for dx in (-6, -2.2, 2.2, 6): L.fill(ell(x + dx, yy - 4 + abs(dx) * .25, 2, 2.4), k2)
    elif estilo == "estrelas":
        for i, x in enumerate(range(int(x0 + 22), int(x1 - 10), 46)):
            yy = cy + (5 if i % 2 else -5)
            pts = []
            for a in range(10):
                rr = 9 if a % 2 == 0 else 3.6; th = -math.pi / 2 + a * math.pi / 5
                pts.append((x + math.cos(th) * rr, yy + math.sin(th) * rr * 0.8))
            L.fill(poly(pts), k2)
            if cor3: L.glow(x, yy, 12, hexa(cor3), 0.14)
    elif estilo == "ondas":
        for row in (0.3, 0.55, 0.8):
            for x in range(int(x0 + 6), int(x1 - 6), 20):
                yy = y0 + h * row
                L.fill(ell(x + 10, yy, 10, 5) & ~ell(x + 10, yy + 2.4, 8, 4) & rect(x, yy - 6, x + 20, yy + 1), k2)
    elif estilo == "tatame":
        for x in range(int(x0), int(x1), 64):
            L.fill(rect(x, y0 + 2, x, y1 - 2), k2)
        L.fill(rect(x0, cy, x1, cy), k2)
        for x in range(int(x0 + 32), int(x1), 128): L.fill(rect(x - 3, y0 + 3, x + 3, y0 + 6), b)
    elif estilo == "escamas":
        for row in range(3):
            for x in range(int(x0 + (0 if row % 2 else 12)), int(x1), 24):
                yy = y0 + 8 + row * (h - 14) / 3
                L.fill(ell(x, yy + 10, 12, 10) & ~ell(x, yy + 10, 9.5, 7.5) & rect(x - 12, yy - 2, x + 12, yy + 10), k2)
    elif estilo == "xadrez":
        for i, x in enumerate(range(int(x0), int(x1), 22)):
            for j, y in enumerate(range(int(y0 + 6), int(y1 - 6), 14)):
                if (i + j) % 2 == 0: L.fill(rect(x, y, x + 22, y + 14) & rect(x0, y0 + 6, x1, y1 - 6), k2)
    elif estilo == "flores":
        for i, x in enumerate(range(int(x0 + 22), int(x1 - 10), 48)):
            yy = cy + (6 if i % 2 else -6)
            for a in range(5):
                th = a * 1.2566
                L.fill(ell(x + math.cos(th) * 5, yy + math.sin(th) * 4, 3.5, 3), k2)
            L.fill(ell(x, yy, 2.4, 2), hexa(cor3 or borda or cor2))
    elif estilo == "runas":
        for i, x in enumerate(range(int(x0 + 26), int(x1 - 14), 50)):
            yy = cy
            L.fill(ell(x, yy, 13, 10) & ~ell(x, yy, 11, 8), k2)
            L.fill(line([(x, yy - 6), (x, yy + 6)], 1), k2); L.fill(line([(x - 5, yy), (x + 5, yy - 3)], 1), k2)
            if cor3: L.glow(x, yy, 14, hexa(cor3), 0.14)
    elif estilo == "moedas":
        for i, x in enumerate(range(int(x0 + 22), int(x1 - 10), 40)):
            yy = cy + (6 if i % 2 else -6)
            L.fill(ell(x, yy, 7, 5), hexa(cor3 or "#e8c050")); L.fill(ell(x, yy, 4.5, 3) & ~ell(x, yy, 2.6, 1.6), k2)
    elif estilo == "nuvens":
        for i, x in enumerate(range(int(x0 + 24), int(x1 - 10), 56)):
            yy = cy + (5 if i % 2 else -5)
            for dx, rr in ((-8, 5), (0, 7), (8, 5)): L.fill(ell(x + dx, yy, rr, rr * 0.7), k2)
    if franjas:
        fr = hexa(borda or cor2)
        for x in range(int(x0), int(x1), 4):
            L.fill(rect(x, y0 - 4, x, y0 - 1), fr); L.fill(rect(x, y1 + 1, x, y1 + 4), fr)


def gotas_janela(c, x0, y0, x1, y1, n=20, cor="#b8d0e8", seed=1):
    """Gotas escorrendo no vidro da janela."""
    r = _rng(seed)
    for _ in range(n):
        x = r.uniform(x0 + 2, x1 - 2); y = r.uniform(y0 + 2, y1 - 20); L = r.uniform(6, 22)
        c.L.fill(line([(x, y), (x + r.uniform(-1, 1), y + L)], 1), hexa(cor), alpha=70)
        c.L.fill(ell(x, y + L, 1.1, 1.5), hexa(cor), alpha=110)


def estrela_brilho(c, x, y, r=4, cor="#ffffff"):
    col = hexa(cor)
    c.L.fill(line([(x - r, y), (x + r, y)], 1), col); c.L.fill(line([(x, y - r), (x, y + r)], 1), col)
    c.L.glow(x, y, r * 2, col, 0.25)


def raios_sol(c, x, y, n=9, comp=300, cor="#fff0c0", k=0.07, abre=1.0, base=1.15):
    """Feixes de luz saindo de um ponto (sol/janela), pintados como luz aditiva."""
    for i in range(n):
        a = base + (i - n / 2) * 0.1 * abre
        c.L.shaft([(x - 4, y), (x + 4, y), (x + math.cos(a) * comp + 26, y + math.sin(a) * comp), (x + math.cos(a) * comp - 26, y + math.sin(a) * comp)], hexa(cor), k)


# ---------------------------------------------------------------------------------------------- props urbanos / cenicos extras
def maquina_venda(c, x, yb, w=46, h=84, cor="#3a4a6a", luz="#7affd8", forca=0.4):
    c.L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(cor), ld=(-0.8, -0.3), tones=3)
    c.L.fill(rect(x - w / 2 + 5, yb - h + 8, x + w / 2 - 14, yb - 22), hexa(luz))
    r = _rng(int(x))
    for j in range(3):
        for i in range(3):
            c.L.fill(rect(x - w / 2 + 7 + i * 8, yb - h + 12 + j * 16, x - w / 2 + 12 + i * 8, yb - h + 20 + j * 16), hexa(("#ff6a6a", "#ffe45a", "#6aa0ff", "#e8e8e8")[int(r.integers(0, 4))]))
    c.L.fill(rect(x + w / 2 - 11, yb - h + 12, x + w / 2 - 5, yb - h + 40), hx("#1a1a22")); c.L.fill(rect(x - w / 2 + 6, yb - 16, x + w / 2 - 14, yb - 8), hx("#14141a"))
    luz_prop(c, x - 4, yb - h * 0.6, 50, luz, forca, glow=0.4)


def bicicleta(c, x, yb, cor="#3a6a8a", r=15):
    for dx in (-22, 22):
        c.L.fill(ell(x + dx, yb - r, r, r) & ~ell(x + dx, yb - r, r - 2, r - 2), hx("#14141a"))
        c.L.fill(line([(x + dx, yb - r - r + 3), (x + dx, yb - 3)], 1), hx("#8a8e9a"))
    k = hexa(cor)
    c.L.fill(line([(x - 22, yb - r), (x - 4, yb - r - 14), (x + 12, yb - r - 14), (x + 22, yb - r)], 2), k)
    c.L.fill(line([(x - 4, yb - r - 14), (x - 8, yb - r)], 2), k); c.L.fill(line([(x - 8, yb - r), (x + 12, yb - r - 14)], 2), k)
    c.L.fill(line([(x - 8, yb - r - 19), (x - 2, yb - r - 19)], 2), hx("#14141a")); c.L.fill(line([(x + 12, yb - r - 14), (x + 18, yb - r - 24)], 2), hx("#14141a"))
    c.L.fill(rect(x - 12, yb - r - 20, x - 2, yb - r - 17), hx("#1a1a22"))


def hidrante(c, x, yb, cor="#c03a3a"):
    k = hexa(cor)
    c.L.paint(rrect(x - 7, yb - 28, x + 7, yb, 3), k, ld=(-0.8, -0.3), tones=3)
    c.L.paint(ell(x, yb - 29, 8, 5), claro(k, 1.1), ld=(-0.5, -0.8), tones=3)
    c.L.fill(rect(x - 12, yb - 20, x + 12, yb - 15), claro(k, 0.85)); c.L.fill(rect(x - 9, yb - 4, x + 9, yb), escuro(k, 0.6))


def cabideiro(c, x, yb, h=110, cor="#3a2a22", casaco="#6a1a2a"):
    k = hexa(cor)
    c.L.fill(line([(x, yb - h), (x, yb)], 3), k); c.L.fill(ell(x, yb, 14, 3), k)
    for sgn in (-1, 1):
        c.L.fill(line([(x, yb - h + 6), (x + sgn * 14, yb - h - 2)], 2), k); c.L.fill(line([(x, yb - h + 22), (x + sgn * 12, yb - h + 16)], 2), k)
    c.L.paint(poly([(x + 3, yb - h + 8), (x + 22, yb - h + 8), (x + 26, yb - h + 52), (x + 5, yb - h + 52)]), hexa(casaco), ld=(-0.7, -0.4), tones=3)
    c.L.fill(ell(x - 14, yb - h - 3, 4, 3), hx("#c8a060"))


def guarda_chuva(c, x, yb, cor="#2a3a6a", aberto=False):
    k = hexa(cor)
    if aberto:
        c.L.fill(line([(x, yb), (x, yb - 40)], 1), hx("#2a2a30"))
        c.L.paint(poly([(x - 28, yb - 36), (x - 14, yb - 50), (x + 14, yb - 50), (x + 28, yb - 36), (x + 14, yb - 40), (x, yb - 36), (x - 14, yb - 40)]), k, ld=(-0.5, -0.8), tones=3)
    else:
        c.L.fill(line([(x, yb), (x + 2, yb - 40)], 3), k); c.L.fill(line([(x - 2, yb - 40), (x - 6, yb - 46)], 2), hx("#c8a060"))


def estande_guarda_chuva(c, x, yb, h=40, w=20, cor="#3a2a22"):
    c.L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(cor), ld=(-0.8, 0), tones=3)
    c.L.fill(rect(x - w / 2, yb - h, x + w / 2, yb - h + 3), hx("#8a8e9a"))
    for i, cc in enumerate(("#2a3a6a", "#6a1a2a", "#3a6a4a")): guarda_chuva(c, x - 5 + i * 5, yb - h + 2, cc)


def placa_seta(c, x, yb, h=100, cor="#2a2c34", txt="#e8e0c0", textos=2):
    k = hexa(cor)
    c.L.fill(rect(x - 2, yb - h, x + 2, yb), k)
    for i in range(textos):
        yy = yb - h + 10 + i * 20; d = 1 if i % 2 == 0 else -1
        c.L.paint(poly([(x - 30 * d * -1 if False else x - 28, yy), (x + 24, yy), (x + 34, yy + 8), (x + 24, yy + 16), (x - 28, yy + 16)]) if d == 1 else poly([(x + 28, yy), (x - 24, yy), (x - 34, yy + 8), (x - 24, yy + 16), (x + 28, yy + 16)]), k, ld=(0, -1), tones=3)
        c.L.fill(rect(x - 18, yy + 6, x + 16, yy + 8), hexa(txt))


def caixa_correio(c, x, yb, cor="#3a5a8a"):
    c.L.fill(rect(x - 2, yb - 30, x + 2, yb), hx("#2a2a30"))
    c.L.paint(rrect(x - 12, yb - 46, x + 12, yb - 28, 6), hexa(cor), ld=(-0.6, -0.7), tones=3)
    c.L.fill(rect(x - 6, yb - 38, x + 6, yb - 36), hx("#14141a"))


def sacos(c, x, yb, n=3, cor="#a08050", w=30, h=34):
    for i in range(n):
        xx = x + (i % 2) * 22 - 10; yy = yb - (i // 2) * (h - 6)
        c.L.paint(poly([(xx - w / 2, yy), (xx - w / 2 - 2, yy - h * 0.7), (xx - w / 4, yy - h), (xx + w / 4, yy - h), (xx + w / 2 + 2, yy - h * 0.7), (xx + w / 2, yy)]), hexa(cor), ld=(-0.7, -0.5), tones=3, grain=0.3, seed=i)
        c.L.fill(line([(xx - 7, yy - h + 4), (xx + 7, yy - h + 4)], 1), escuro(hexa(cor), 0.6))


def arranhador(c, x, yb, h=110, cor="#c8a070", tapete="#8a6a48", brinquedo="#e8506a"):
    k = hexa(cor)
    c.L.paint(rect(x - 22, yb - 6, x + 22, yb), hexa(tapete), ld=(0, -1), tones=3)
    c.L.paint(rect(x - 5, yb - h, x + 5, yb - 6), k, ld=(-1, 0), tones=3, grain=0.4, seed=3)
    for yy in range(int(yb - h + 6), int(yb - 8), 6): c.L.fill(rect(x - 5, yy, x + 5, yy), escuro(k, 0.6))
    c.L.paint(rect(x - 24, yb - h, x + 24, yb - h + 8), hexa(tapete), ld=(0, -1), tones=3)
    c.L.paint(rect(x - 20, yb - h * 0.55, x + 20, yb - h * 0.55 + 7), hexa(tapete), ld=(0, -1), tones=3)
    c.L.fill(line([(x + 16, yb - h * 0.55 + 7), (x + 16, yb - h * 0.55 + 30)], 1), hx("#e8dcc0")); c.L.fill(ell(x + 16, yb - h * 0.55 + 33, 4, 4), hexa(brinquedo))


def cama_gato(c, x, yb, w=56, cor="#c8503a", almofada="#f0d890"):
    c.L.paint(ell(x, yb - 6, w / 2, 11), hexa(cor), ld=(0, -1), tones=3)
    c.L.fill(ell(x, yb - 4, w / 2 - 7, 7), hexa(almofada)); c.L.fill(ell(x, yb - 8, w / 2 - 3, 3), claro(hexa(cor), 1.2))


def abajur_pe(c, x, yb, h=120, cor="#3a2a1a", sombra="#ffd890", forca=0.5):
    c.L.fill(line([(x, yb - h), (x, yb)], 2), hexa(cor)); c.L.fill(ell(x, yb, 10, 3), hexa(cor))
    c.L.paint(poly([(x - 18, yb - h), (x + 18, yb - h), (x + 11, yb - h - 24), (x - 11, yb - h - 24)]), hexa(sombra), ld=(0, -1), tones=3)
    luz_prop(c, x, yb - h - 12, 70, sombra, forca, "PULSO", glow=0.5, prof=30)


def casinha_passaro(c, x, yb, h=90, cor="#c88a50", telhado="#8a3a2a"):
    c.L.fill(rect(x - 2, yb - h, x + 2, yb), hx("#6a4a2a"))
    c.L.paint(rect(x - 14, yb - h - 24, x + 14, yb - h + 4), hexa(cor), ld=(-0.8, -0.3), tones=3)
    c.L.fill(ell(x, yb - h - 10, 4, 4), hx("#2a1a10"))
    c.L.paint(poly([(x - 19, yb - h - 22), (x, yb - h - 38), (x + 19, yb - h - 22)]), hexa(telhado), ld=(-0.4, -1), tones=3)
    c.L.fill(rect(x - 8, yb - h + 4, x + 8, yb - h + 6), hx("#6a4a2a"))


def varal(c, x0, x1, y, h=70, n=6, seed=1, cores=("#ff7a8a", "#6ab0ff", "#ffe070", "#9ad87a", "#f0f0f0")):
    r = _rng(seed)
    for xx in (x0, x1): c.L.fill(rect(xx - 2, y, xx + 2, y + h), hx("#6a4a2a"))
    pts = [(x0 + (x1 - x0) * i / 30, y + 5 * math.sin(math.pi * i / 30)) for i in range(31)]
    c.L.fill(line(pts, 1), hx("#e8e0d0"))
    for i in range(n):
        t = (i + 0.7) / (n + 0.4); px = x0 + (x1 - x0) * t; py = y + 5 * math.sin(math.pi * t)
        w = r.uniform(12, 20); hh = r.uniform(18, 30)
        c.L.paint(poly([(px - w / 2, py), (px + w / 2, py), (px + w / 2 + 1, py + hh), (px - w / 2 - 1, py + hh)]), hexa(cores[i % len(cores)]), ld=(-0.4, -0.8), tones=3)
        c.L.fill(rect(px - 1, py - 2, px + 1, py + 2), hx("#8a5a30"))


def girassol(c, x, yb, h=70, seed=1):
    c.L.fill(line([(x, yb), (x + 1, yb - h)], 2), hx("#3a7a2a"))
    c.L.fill(ell(x - 8, yb - h * 0.4, 8, 3), hx("#4a9a3a")); c.L.fill(ell(x + 8, yb - h * 0.55, 8, 3), hx("#4a9a3a"))
    for a in range(10):
        th = a * 0.628
        c.L.fill(ell(x + 1 + math.cos(th) * 8, yb - h + math.sin(th) * 8, 4.5, 2.6), hx("#ffd030"))
    c.L.fill(ell(x + 1, yb - h, 5, 5), hx("#5a3a1a"))


def horta(c, x0, x1, yb, cor="#6a4a2a", folha="#4aa03a", linhas=3):
    c.L.paint(poly([(x0, yb + 8), (x0 + 10, yb - 4), (x1 - 10, yb - 4), (x1, yb + 8)]), hexa(cor), ld=(0, -1), tones=3, grain=0.4, seed=4)
    for i in range(linhas):
        yy = yb - 1 + i * 3
        for x in range(int(x0 + 14 + i * 3), int(x1 - 12), 14):
            c.L.fill(poly([(x - 4, yy), (x, yy - 9 - i), (x + 4, yy)]), hexa(folha)); c.L.fill(line([(x, yy), (x, yy - 5)], 1), claro(hexa(folha), 1.4))


def regador(c, x, yb, cor="#4a8ac0"):
    c.L.paint(rrect(x - 10, yb - 16, x + 8, yb, 3), hexa(cor), ld=(-0.7, -0.5), tones=3)
    c.L.fill(line([(x + 8, yb - 10), (x + 18, yb - 20)], 2), hexa(cor)); c.L.fill(line([(x - 8, yb - 16), (x, yb - 24), (x + 6, yb - 16)], 1), hexa(cor))


# ---------------------------------------------------------------------------------------------- japones / dojo
def alvo_arco(c, x, y, r=26, cor="#e8dcc0", anel="#a02a2a", flechas=3):
    c.L.paint(ell(x, y, r + 4, r + 4), hx("#4a3220"), ld=(-0.5, -0.8), tones=3)
    c.L.fill(ell(x, y, r, r), hexa(cor)); c.L.fill(ell(x, y, r * 0.72, r * 0.72), hexa(anel)); c.L.fill(ell(x, y, r * 0.5, r * 0.5), hexa(cor)); c.L.fill(ell(x, y, r * 0.28, r * 0.28), hexa(anel))
    for i in range(flechas):
        a = i * 2.1 + 0.4; px = x + math.cos(a) * r * 0.45; py = y + math.sin(a) * r * 0.45
        c.L.fill(line([(px, py), (px - 12, py - 10)], 1), hx("#2a1a10")); c.L.fill(poly([(px - 12, py - 10), (px - 16, py - 12), (px - 14, py - 8)]), hx("#c03a3a"))


def taiko(c, x, yb, r=26, cor="#a02a2a", madeira="#4a2a14"):
    c.L.paint(poly([(x - r - 6, yb), (x - r, yb - r * 1.5), (x + r, yb - r * 1.5), (x + r + 6, yb)]), hexa(madeira), ld=(-0.8, -0.3), tones=3)
    c.L.paint(ell(x, yb - r * 0.75, r * 0.82, r * 0.82), hexa(cor), ld=(-0.5, -0.8), tones=3) if False else None
    c.L.paint(rect(x - r, yb - r * 1.6, x + r, yb - r * 0.2), hexa(madeira), ld=(-0.8, -0.3), tones=4, grain=0.2, seed=2)
    c.L.paint(ell(x, yb - r * 0.9, r * 0.9, r * 0.9), hx("#e8dcc0"), ld=(-0.5, -0.8), tones=3)
    c.L.fill(ell(x, yb - r * 0.9, r * 0.35, r * 0.35), hexa(cor))
    for dx in (-r, r): c.L.fill(rect(x + dx - 2, yb - r * 1.6, x + dx + 2, yb - r * 0.2), hx("#c8a850"))
    c.L.fill(line([(x + r + 6, yb - 4), (x + r + 22, yb - 36)], 2), hx("#c8a060"))


def zabuton(c, x, yb, w=34, cor="#a02a2a", borda="#e8c070"):
    c.L.paint(rrect(x - w / 2, yb - 8, x + w / 2, yb, 3), hexa(cor), ld=(0, -1), tones=3)
    c.L.fill(rect(x - w / 2 + 2, yb - 8, x + w / 2 - 2, yb - 7), hexa(borda)); c.L.fill(ell(x, yb - 4, 2, 1.4), hexa(borda))


def incensario(c, x, yb, cor="#6a5a3a", luz="#ff9a5a"):
    c.L.paint(poly([(x - 10, yb - 12), (x + 10, yb - 12), (x + 7, yb), (x - 7, yb)]), hexa(cor), ld=(-0.7, -0.5), tones=3)
    c.L.fill(ell(x, yb - 12, 10, 2.5), escuro(hexa(cor), 0.5))
    for dx in (-3, 0, 3): c.L.fill(line([(x + dx, yb - 12), (x + dx, yb - 24)], 1), hx("#8a4a2a")); c.L.fill(rect(x + dx, yb - 25, x + dx + 1, yb - 24), hexa(luz))
    c.luz(x, yb - 24, 16, hexa(luz), 0.2, "BRASA")


def sandalias(c, x, yb, cor="#6a4a2a"):
    for dx in (-8, 8):
        c.L.fill(rrect(x + dx - 6, yb - 4, x + dx + 6, yb, 2), hexa(cor)); c.L.fill(line([(x + dx - 4, yb - 4), (x + dx, yb - 9), (x + dx + 4, yb - 4)], 1), hx("#a02a2a"))


def andon(c, x, yb, h=60, cor="#3a2210", papel="#ffe0a0", forca=0.4):
    c.L.fill(rect(x - 11, yb - 2, x + 11, yb), hexa(cor))
    c.L.paint(rect(x - 10, yb - h, x + 10, yb - 2), hexa(papel), ld=(0, -1), tones=3)
    for yy in (yb - h, yb - h / 2, yb - 2): c.L.fill(rect(x - 11, yy, x + 11, yy + 2), hexa(cor))
    for xx in (x - 11, x + 11): c.L.fill(rect(xx - 1, yb - h, xx + 1, yb), hexa(cor))
    luz_prop(c, x, yb - h * 0.5, 55, papel, forca, "PULSO", glow=0.4)


def hokora(c, x, yb, w=56, cor="#7a5a3a", telhado="#2a2a3a", luz="#ffd890"):
    c.L.paint(rect(x - w / 2, yb - 34, x + w / 2, yb), hexa(cor), ld=(-0.7, -0.4), tones=3)
    c.L.fill(rect(x - w / 4, yb - 28, x + w / 4, yb - 6), hx("#14100a"))
    c.L.paint(poly([(x - w / 2 - 8, yb - 34), (x, yb - 56), (x + w / 2 + 8, yb - 34)]), hexa(telhado), ld=(-0.4, -1), tones=3)
    c.L.fill(ell(x, yb - 16, 3, 3), hexa(luz)); luz_prop(c, x, yb - 16, 30, luz, 0.25, "PULSO", glow=0.3)
    c.L.fill(line([(x - w / 4, yb - 36), (x + w / 4, yb - 36)], 2), hx("#e8e0c0")); c.L.fill(rect(x - 1, yb - 36, x + 1, yb - 28), hx("#e8e0c0"))


def furin(c, x, y, cor="#9ad8e8"):
    c.L.fill(line([(x, y - 14), (x, y - 6)], 1), hx("#8a8e9a")); c.L.fill(ell(x, y, 6, 6) & rect(x - 6, y - 6, x + 6, y + 1), hexa(cor)); c.L.fill(rect(x, y + 1, x + 1, y + 12), hx("#e8e0c0")); c.L.fill(rect(x - 3, y + 12, x + 4, y + 18), hx("#e87a9a"))


def katana_rack(c, x, y, w=70, cor="#2a1a10"):
    for i, yy in enumerate((y, y + 22)):
        c.L.fill(rect(x, yy, x + w, yy + 3), hexa(cor)); c.L.fill(rect(x + 4, yy + 3, x + 7, yy + 8), hexa(cor)); c.L.fill(rect(x + w - 7, yy + 3, x + w - 4, yy + 8), hexa(cor))
        c.L.fill(rect(x + 6, yy - 4, x + w - 6, yy - 1), hx("#1a1a22") if i else hx("#6a1a1a")); c.L.fill(rect(x + w - 6, yy - 4, x + w - 2, yy - 1), hx("#c8a850")); c.L.fill(rect(x + 6, yy - 5, x + 30, yy - 4), hx("#c8d0e0") if False else hx("#3a3a44"))


def dango(c, x, y, cor=("#ffb0c8", "#f4f0e0", "#a8d890")):
    c.L.fill(line([(x, y), (x, y - 26)], 1), hx("#c8a060"))
    for i, k in enumerate(cor): c.L.fill(ell(x, y - 6 - i * 7, 4, 3.5), hexa(k))


def garrafa_sake(c, x, yb, h=26, cor="#e8e0d0", rotulo="#a02a2a"):
    c.L.paint(poly([(x - 6, yb), (x - 6, yb - h * 0.6), (x - 2, yb - h * 0.75), (x - 2, yb - h), (x + 2, yb - h), (x + 2, yb - h * 0.75), (x + 6, yb - h * 0.6), (x + 6, yb)]), hexa(cor), ld=(-0.8, -0.3), tones=3)
    c.L.fill(rect(x - 6, yb - h * 0.5, x + 6, yb - h * 0.3), hexa(rotulo))


# ---------------------------------------------------------------------------------------------- magia
def velas_flutuantes(c, pts, cor="#ffd890", forca=0.25, h=14, luzes=True):
    """Velas pairando (x,y) com chama e halo; registra luz em ate 3 delas."""
    for i, (x, y) in enumerate(pts):
        c.L.fill(rect(x - 2, y, x + 2, y + h), hx("#f0e8d8")); c.L.fill(rect(x - 2, y, x + 2, y + 2), hx("#c8c0b0"))
        c.L.fill(ell(x, y - 5, 3, 5.5), hexa(cor)); c.L.fill(ell(x, y - 4, 1.5, 3), hx("#ffffff"))
        c.L.glow(x, y - 5, 18, hexa(cor), 0.55)
        c.L.fill(rect(x + 1, y + h + 1, x + 2, y + h + 3), hx("#e8dcc0"))
        if luzes and i % 3 == 1: c.luz(x, y - 4, 40, hexa(cor), forca, "CHAMA")


def livros_voando(c, pts, cores=("#6a2a9a", "#2a6a9a", "#9a2a5a", "#2a9a6a")):
    for i, (x, y) in enumerate(pts):
        a = (i % 3 - 1) * 0.35; k = hexa(cores[i % len(cores)])
        P = lambda dx, dy: (x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a))
        c.L.paint(poly([P(-10, -7), P(10, -7), P(10, 7), P(-10, 7)]), k, ld=(-0.5, -0.8), tones=3)
        c.L.fill(poly([P(-10, 5), P(10, 5), P(10, 7), P(-10, 7)]), hx("#f0e8d0")); c.L.fill(poly([P(-8, -3), P(8, -3), P(8, -1), P(-8, -1)]), hx("#e8c050"))
        c.L.glow(x, y, 14, hx("#c8a0ff"), 0.12)


def chapeu_mago(c, x, yb, cor="#4a1a7a", faixa="#e8c050"):
    c.L.paint(ell(x, yb - 4, 22, 5), hexa(cor), ld=(0, -1), tones=3)
    c.L.paint(poly([(x - 13, yb - 6), (x - 3, yb - 40), (x + 12, yb - 52), (x + 8, yb - 38), (x + 13, yb - 6)]), hexa(cor), ld=(-0.6, -0.4), tones=3)
    c.L.fill(rect(x - 13, yb - 12, x + 13, yb - 8), hexa(faixa)); c.L.fill(ell(x + 14, yb - 51, 3, 3), hexa(faixa))


def cajado(c, x, yb, h=120, cor="#4a3050", gema="#7affc8"):
    c.L.fill(line([(x, yb), (x - 3, yb - h)], 3), hexa(cor))
    c.L.fill(ell(x - 3, yb - h - 5, 6, 6) & ~ell(x - 3, yb - h - 5, 3.5, 3.5), hx("#e8c050")); c.L.fill(ell(x - 3, yb - h - 5, 3, 3), hexa(gema)); c.L.glow(x - 3, yb - h - 5, 14, hexa(gema), 0.4)
    c.luz(x - 3, yb - h - 5, 30, hexa(gema), 0.25, "PULSO")


def mapa_estelar(c, x, y, r=40, cor="#1a1050", linhas="#e8c050"):
    c.L.paint(ell(x, y, r + 4, r + 4), hx("#6a4a2a"), ld=(-0.5, -0.8), tones=3)
    c.L.fill(ell(x, y, r, r), hexa(cor)); c.L.fill(ell(x, y, r, r) & ~ell(x, y, r - 1.5, r - 1.5), hexa(linhas)); c.L.fill(ell(x, y, r * 0.55, r * 0.55) & ~ell(x, y, r * 0.55 - 1, r * 0.55 - 1), hexa(linhas))
    rr = _rng(int(x))
    pts = [(x + rr.uniform(-r * .8, r * .8), y + rr.uniform(-r * .8, r * .8)) for _ in range(6)]
    pts = [p for p in pts if (p[0] - x) ** 2 + (p[1] - y) ** 2 < (r - 4) ** 2]
    if len(pts) > 1: c.L.fill(line(pts, 1), hexa(linhas))
    for p in pts: c.L.fill(ell(p[0], p[1], 2, 2), hx("#ffffff"))


def bola_cristal(c, x, yb, r=12, cor="#c8a0ff"):
    c.L.paint(poly([(x - 9, yb), (x - 5, yb - 8), (x + 5, yb - 8), (x + 9, yb)]), hx("#6a4a2a"), ld=(-0.7, -0.4), tones=3)
    c.L.paint(ell(x, yb - 8 - r, r, r), hexa(cor), ld=(-0.5, -0.8), tones=4)
    c.L.fill(ell(x - r * 0.35, yb - 8 - r * 1.35, r * 0.25, r * 0.15), hx("#ffffff"))
    luz_prop(c, x, yb - 8 - r, 34, cor, 0.3, "PULSO", glow=0.5)


def cesto_vapor(c, x, yb, n=3, r=18, cor="#c8a060"):
    for i in range(n):
        y = yb - i * 11
        c.L.paint(rect(x - r, y - 11, x + r, y), hexa(cor), ld=(-0.8, -0.4), tones=3, grain=0.3, seed=i)
        c.L.fill(rect(x - r, y - 6, x + r, y - 5), escuro(hexa(cor), 0.6)); c.L.fill(rect(x - r, y - 1, x + r, y), escuro(hexa(cor), 0.6))
    c.L.paint(ell(x, yb - n * 11 - 1, r + 2, 4), claro(hexa(cor), 0.9), ld=(0, -1), tones=3)


def envelopes_pendentes(c, pts, cor="#d02a2a", ouro="#f0c850"):
    for (x, y) in pts:
        c.L.fill(line([(x, y - 18), (x, y)], 1), hexa(ouro))
        c.L.paint(rect(x - 6, y, x + 6, y + 18), hexa(cor), ld=(-0.5, -0.8), tones=3)
        c.L.fill(ell(x, y + 8, 3, 3), hexa(ouro)); c.L.fill(poly([(x - 6, y), (x + 6, y), (x, y + 6)]), escuro(hexa(cor), 0.7))


def tiras_papel(c, x0, x1, y, n=10, cor="#f0e8d0", marca="#a02a2a", seed=1):
    """Corda com tiras de papel da sorte penduradas."""
    r = _rng(seed)
    c.L.fill(line([(x0, y), (x1, y + 4)], 1), hx("#3a2a1a"))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n; yy = y + 4 * (i + 0.5) / n; hh = r.uniform(14, 26)
        c.L.fill(rect(x - 2, yy, x + 2, yy + hh), hexa(cor)); c.L.fill(rect(x - 1, yy + 3, x, yy + 3 + hh * 0.5), hexa(marca))


def bule_cha(c, x, y, cor="#3a6a4a"):
    c.L.paint(ell(x, y - 6, 9, 7), hexa(cor), ld=(-0.6, -0.6), tones=3); c.L.fill(rect(x - 4, y - 14, x + 4, y - 12), hexa(cor)); c.L.fill(ell(x, y - 15, 2, 2), hx("#c8a850"))
    c.L.fill(line([(x + 8, y - 6), (x + 14, y - 11)], 2), hexa(cor)); c.L.fill(line([(x - 9, y - 9), (x - 14, y - 6), (x - 9, y - 3)], 1), hexa(cor))


# ---------------------------------------------------------------------------------------------- nautico / pirata
def ancora(c, x, yb, h=56, cor="#4a4a54"):
    k = hexa(cor)
    c.L.fill(line([(x, yb - h), (x, yb - 8)], 4), k); c.L.fill(line([(x - 12, yb - h + 12), (x + 12, yb - h + 12)], 3), k)
    c.L.fill(ell(x, yb - h - 3, 5, 5) & ~ell(x, yb - h - 3, 2.5, 2.5), k)
    c.L.fill(ell(x, yb - 16, 22, 18) & ~ell(x, yb - 16, 17, 13) & rect(x - 24, yb - 16, x + 24, yb), k)
    c.L.fill(poly([(x - 26, yb - 14), (x - 18, yb - 14), (x - 22, yb - 22)]), k); c.L.fill(poly([(x + 26, yb - 14), (x + 18, yb - 14), (x + 22, yb - 22)]), k)


def corda_rolo(c, x, yb, r=16, cor="#c8a870"):
    c.L.paint(ell(x, yb - 6, r, 8), hexa(cor), ld=(-0.4, -0.8), tones=3, grain=0.4, seed=2)
    for i in range(3): c.L.fill(ell(x, yb - 6, r - 4 * i, 8 - 2.4 * i) & ~ell(x, yb - 6, r - 4 * i - 1.5, 8 - 2.4 * i - 0.8), escuro(hexa(cor), 0.6))


def balas_canhao(c, x, yb, n=6, cor="#2a2a32"):
    pos = [(0, 0), (9, 0), (18, 0), (4.5, -8), (13.5, -8), (9, -16)][:n]
    for dx, dy in pos:
        c.L.paint(ell(x + dx, yb - 4 + dy, 5, 5), hexa(cor), ld=(-0.6, -0.8), tones=3)


def caixote(c, x, yb, w=32, h=28, cor="#8a5a30"):
    c.L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(cor), ld=(-0.7, -0.5), tones=3, grain=0.3, seed=int(x))
    k = escuro(hexa(cor), 0.55)
    c.L.fill(rect(x - w / 2, yb - h, x + w / 2, yb - h + 2), k); c.L.fill(rect(x - w / 2, yb - 2, x + w / 2, yb), k)
    c.L.fill(line([(x - w / 2, yb - h), (x + w / 2, yb)], 1), k); c.L.fill(line([(x + w / 2, yb - h), (x - w / 2, yb)], 1), k)


def bandeira_pirata(c, x, y, w=60, h=40, cor="#14141a"):
    c.L.fill(poly([(x, y), (x + w, y + 3), (x + w - 8, y + h / 2), (x + w, y + h - 3), (x, y + h)]), hexa(cor))
    cx, cy = x + w * 0.42, y + h * 0.42
    c.L.fill(ell(cx, cy, 7, 7), hx("#f0ece0")); c.L.fill(rect(cx - 4, cy + 4, cx + 4, cy + 9), hx("#f0ece0"))
    c.L.fill(ell(cx - 2.5, cy - 1, 1.6, 1.8), hexa(cor)); c.L.fill(ell(cx + 2.5, cy - 1, 1.6, 1.8), hexa(cor))
    c.L.fill(line([(cx - 10, cy + 10), (cx + 10, cy + 16)], 2), hx("#f0ece0")); c.L.fill(line([(cx + 10, cy + 10), (cx - 10, cy + 16)], 2), hx("#f0ece0"))


def rede_pesca(c, x0, y0, x1, y1, cor="#8a7a58", passo=12):
    for x in range(int(x0), int(x1) + 1, passo): c.L.fill(line([(x, y0), (x + (y1 - y0) * 0.1, y1)], 1), hexa(cor), alpha=200)
    for y in range(int(y0), int(y1) + 1, passo): c.L.fill(line([(x0, y), (x1, y + 3)], 1), hexa(cor), alpha=200)
    for i in range(4): c.L.fill(ell(x0 + (x1 - x0) * (i + .5) / 4, y1 + 2, 3, 4), hx("#c8a060"))


def lampiao(c, x, y, cor="#ffcf70", forca=0.4, fio=30):
    c.L.fill(rect(x, y - fio, x, y - 8), hx("#3a2a20"))
    c.L.paint(rect(x - 5, y - 8, x + 5, y + 8), hx("#3a3a44"), ld=(-0.6, -0.5), tones=3)
    c.L.fill(rect(x - 3, y - 5, x + 3, y + 5), hexa(cor)); c.L.fill(poly([(x - 6, y - 8), (x, y - 14), (x + 6, y - 8)]), hx("#3a3a44"))
    luz_prop(c, x, y, 50, cor, forca, "CHAMA", glow=0.5, prof=30, tremor=0.3)


def garrafa_navio(c, x, yb, cor="#3a8a6a"):
    c.L.paint(poly([(x - 14, yb), (x - 14, yb - 12), (x - 6, yb - 17), (x + 14, yb - 17), (x + 14, yb)]), hexa(cor), ld=(-0.7, -0.5), tones=3)
    c.L.fill(rect(x + 14, yb - 14, x + 20, yb - 10), hexa(cor)); c.L.fill(rect(x + 20, yb - 15, x + 22, yb - 9), hx("#c8a060"))
    c.L.fill(poly([(x - 8, yb - 3), (x + 8, yb - 3), (x + 4, yb - 9), (x - 4, yb - 9)]), hx("#7a4a2a")); c.L.fill(rect(x - 1, yb - 14, x, yb - 9), hx("#6a4a2a")); c.L.fill(poly([(x, yb - 14), (x + 5, yb - 10), (x, yb - 9)]), hx("#f0ece0"))


def bussola(c, x, y, r=9, cor="#c8a850"):
    c.L.paint(ell(x, y, r, r), hexa(cor), ld=(-0.5, -0.8), tones=3); c.L.fill(ell(x, y, r - 2.5, r - 2.5), hx("#f0e8d0"))
    c.L.fill(poly([(x, y - r + 3), (x + 2, y), (x - 2, y)]), hx("#c02a2a")); c.L.fill(poly([(x, y + r - 3), (x + 2, y), (x - 2, y)]), hx("#2a2a30"))


def rede_dormir(c, x0, x1, y, cor="#d8c8a0", fio="#6a4a2a", queda=34):
    pts = [(x0 + (x1 - x0) * i / 24, y + queda * math.sin(math.pi * i / 24)) for i in range(25)]
    pol = [(px, py) for px, py in pts] + [(px, py - 8 + 3 * math.sin(math.pi * i / 24)) for i, (px, py) in enumerate(pts)][::-1]
    c.L.paint(poly(pol), hexa(cor), ld=(0, -1), tones=3)
    c.L.fill(line([(x0, y - 14), (x0, y + 2)], 2), hexa(fio)); c.L.fill(line([(x1, y - 14), (x1, y + 2)], 2), hexa(fio))
    c.L.fill(ell((x0 + x1) / 2 - 12, y + queda - 9, 9, 4), hx("#a82a2a"))


def gaivota_silh(c, x, y, s=1.0, cor="#f0ece0"):
    k = hexa(cor)
    c.L.fill(line([(x - 10 * s, y + 2 * s), (x - 5 * s, y - 3 * s), (x, y), (x + 5 * s, y - 3 * s), (x + 10 * s, y + 2 * s)], 1.6), k)


def higanbana(c, x, yb, h=40, cor="#e0202a", n=1):
    """Lirio-aranha vermelho: haste fina e flor em explosao de filamentos curvos."""
    for k in range(n):
        xx = x + k * 9 - (n - 1) * 4.5; hh = h * (0.8 + 0.2 * ((k * 3) % 2))
        c.L.fill(line([(xx, yb), (xx + 1, yb - hh)], 1), hx("#3a6a2a"))
        for a in range(9):
            th = -math.pi / 2 + (a - 4) * 0.42
            ex = xx + 1 + math.cos(th) * hh * 0.42; ey = yb - hh + math.sin(th) * hh * 0.42
            c.L.fill(line([(xx + 1, yb - hh), ((xx + 1 + ex) / 2 + math.cos(th) * 3, (yb - hh + ey) / 2 - 3), (ex, ey)], 1), hexa(cor))
            c.L.fill(rect(ex - 1, ey - 1, ex + 1, ey + 1), claro(hexa(cor), 1.3))
        c.L.glow(xx + 1, yb - hh, 10, hexa(cor), 0.18)


def corvo_prop(c, x, y, s=1.0, dir=1):
    col = (14, 10, 16)
    c.L.fill(ell(x, y, 8 * s, 4.5 * s), col); c.L.fill(ell(x + 8 * dir * s, y - 2 * s, 4 * s, 3.5 * s), col)
    c.L.fill(poly([(x + 11 * dir * s, y - 2 * s), (x + 17 * dir * s, y - 1 * s), (x + 11 * dir * s, y)]), (60, 50, 40))
    c.L.fill(poly([(x - 8 * dir * s, y), (x - 17 * dir * s, y + 4 * s), (x - 14 * dir * s, y - 1 * s)]), col)
    c.L.fill(ell(x + 9 * dir * s, y - 3 * s, 1, 1), (255, 80, 60))


def poco_pedra(c, x, yb, r=26, pedra="#5a4a50", telhado="#3a1a1a"):
    k = hexa(pedra)
    c.L.paint(ell(x, yb - 12, r, 9), claro(k, 0.8), ld=(0, -1), tones=3)
    c.L.paint(rect(x - r, yb - 12, x + r, yb), k, ld=(-0.8, -0.3), tones=4, grain=0.3, seed=3)
    c.L.fill(ell(x, yb - 12, r - 5, 6), hx("#0a0608"))
    for dx in (-r + 3, r - 3): c.L.fill(rect(x + dx - 2, yb - 50, x + dx + 2, yb - 12), hx("#3a2418"))
    c.L.paint(poly([(x - r - 8, yb - 48), (x, yb - 66), (x + r + 8, yb - 48)]), hexa(telhado), ld=(-0.4, -1), tones=3)
    c.L.fill(rect(x - 1, yb - 48, x, yb - 26), hx("#c8a070")); c.L.fill(rect(x - 4, yb - 26, x + 4, yb - 18), hx("#6a4a2a"))


def ofuda(c, x, y, w=12, h=34, cor="#e8dcb8", tinta="#a02a2a"):
    c.L.fill(rect(x - w / 2, y, x + w / 2, y + h), hexa(cor)); c.L.fill(rect(x - 1, y + 4, x + 1, y + h - 4), hexa(tinta)); c.L.fill(rect(x - 3, y + 10, x + 3, y + 12), hexa(tinta)); c.L.fill(rect(x - 3, y + 18, x + 3, y + 20), hexa(tinta))


def nobori(c, x, y, h=110, cor="#8a1a1a", simbolo="#e8dcb8"):
    c.L.fill(line([(x, y), (x, y + h + 8)], 2), hx("#2a1810")); c.L.fill(line([(x - 2, y), (x + 20, y)], 2), hx("#2a1810"))
    c.L.paint(rect(x + 1, y + 2, x + 19, y + h), hexa(cor), ld=(-0.6, -0.5), tones=3)
    c.L.fill(ell(x + 10, y + h * 0.3, 5, 5), hexa(simbolo)); c.L.fill(ell(x + 12, y + h * 0.3 - 1, 4, 4), hexa(cor))


# ---------------------------------------------------------------------------------------------- santuario
def ema_rack(c, x, yb, w=90, h=60, cor="#6a3a22"):
    for dx in (-w / 2, w / 2): c.L.paint(rect(x + dx - 3, yb - h, x + dx + 3, yb), hexa(cor), ld=(-1, 0), tones=3)
    c.L.paint(rect(x - w / 2 - 6, yb - h - 6, x + w / 2 + 6, yb - h + 2), hx("#2a1a14"), ld=(0, -1), tones=3)
    r = _rng(int(x))
    for i in range(int(w // 16)):
        for j in range(2):
            ex = x - w / 2 + 6 + i * 16; ey = yb - h + 6 + j * 22
            c.L.fill(line([(ex + 6, ey - 6), (ex + 6, ey)], 1), hx("#3a2a1a"))
            c.L.paint(poly([(ex, ey), (ex + 12, ey), (ex + 12, ey + 14), (ex + 6, ey + 18), (ex, ey + 14)]), hx("#c8a070"), ld=(-0.5, -0.8), tones=3)
            c.L.fill(ell(ex + 6, ey + 8, 2.2, 2.2), hexa(("#c02a2a", "#2a2a2a", "#3a6ac0")[int(r.integers(0, 3))]))


def mascara_raposa(c, x, y, s=1.0, cor="#f0ece0", marca="#c02a2a"):
    c.L.fill(poly([(x - 14 * s, y - 6 * s), (x - 10 * s, y - 20 * s), (x - 3 * s, y - 8 * s), (x + 3 * s, y - 8 * s), (x + 10 * s, y - 20 * s), (x + 14 * s, y - 6 * s), (x + 9 * s, y + 10 * s), (x, y + 16 * s), (x - 9 * s, y + 10 * s)]), hexa(cor))
    c.L.fill(poly([(x - 9 * s, y - 2 * s), (x - 3 * s, y), (x - 8 * s, y + 3 * s)]), hx("#14101c")); c.L.fill(poly([(x + 9 * s, y - 2 * s), (x + 3 * s, y), (x + 8 * s, y + 3 * s)]), hx("#14101c"))
    c.L.fill(line([(x - 10 * s, y - 14 * s), (x - 6 * s, y - 6 * s)], 1), hexa(marca)); c.L.fill(line([(x + 10 * s, y - 14 * s), (x + 6 * s, y - 6 * s)], 1), hexa(marca)); c.L.fill(ell(x, y + 10 * s, 2 * s, 1.5 * s), hx("#14101c"))


def shimenawa(c, x0, x1, y, caida=8, cor="#d8c890"):
    pts = [(x0 + (x1 - x0) * i / 30, y + caida * math.sin(math.pi * i / 30)) for i in range(31)]
    c.L.fill(line(pts, 3), hexa(cor))
    for i in range(1, 8):
        t = i / 8; px = x0 + (x1 - x0) * t; py = y + caida * math.sin(math.pi * t) + 2
        c.L.fill(poly([(px - 2, py), (px + 2, py), (px + 4, py + 7), (px, py + 11), (px - 4, py + 15), (px - 1, py + 4)]), hx("#f4f0e8"))


def chozuya(c, x, yb, w=70, cor="#7a7a88"):
    c.L.paint(rect(x - w / 2, yb - 20, x + w / 2, yb), hexa(cor), ld=(-0.7, -0.4), tones=3, grain=0.3, seed=2)
    c.L.fill(rect(x - w / 2 + 6, yb - 22, x + w / 2 - 6, yb - 17), hx("#6ad0ff"))
    c.L.fill(line([(x + w / 2 - 14, yb - 46), (x + w / 2 - 14, yb - 24)], 4), hx("#8aa050")); c.L.fill(line([(x + w / 2 - 14, yb - 24), (x + w / 2 - 14, yb - 22)], 1), hx("#6ad0ff"))
    c.L.fill(rect(x - 2, yb - 22, x + 2, yb - 17), hx("#bfefff"))


def nove_caudas_emblema(c, x, y, r=46, cor="#e8b850", fundo="#3a1a22"):
    """Emblema: nove caudas em leque saindo de um circulo."""
    c.L.paint(ell(x, y, r + 8, r + 8), hexa(fundo), ld=(-0.5, -0.8), tones=3)
    for i in range(9):
        a = math.pi * (1.05 + 0.9 * i / 8)
        pts = [(x + math.cos(a) * r * 0.15, y + r * 0.45 + math.sin(a) * r * 0.15)]
        for k in range(1, 6):
            t = k / 5; aa = a + 0.5 * math.sin(t * 2.2) * (1 if i % 2 else -1) * 0.5
            pts.append((x + math.cos(aa) * r * (0.15 + 0.8 * t), y + r * 0.45 + math.sin(aa) * r * (0.15 + 0.8 * t)))
        c.L.fill(line(pts, 5 - 0.4 * abs(i - 4) * 0.5), hexa(cor)); c.L.fill(ell(pts[-1][0], pts[-1][1], 3, 3), hx("#fff0c0"))
    c.L.fill(ell(x, y + r * 0.5, r * 0.22, r * 0.18), hexa(cor)); c.L.glow(x, y, r * 1.1, hx("#ffb060"), 0.2)


# ---------------------------------------------------------------------------------------------- cosmico
def cata_vento(c, x, yb, h=70, cor="#8a8ad0", seta="#ffd878"):
    c.L.fill(line([(x, yb), (x, yb - h)], 2), hexa(cor)); c.L.fill(line([(x - 14, yb - h * 0.7), (x + 14, yb - h * 0.7)], 1), hexa(cor))
    k = hexa(seta); y = yb - h - 4
    c.L.fill(ell(x, y, 10, 5), k); c.L.fill(poly([(x - 8, y - 1), (x - 16, y - 12), (x - 11, y - 1)]), k); c.L.fill(poly([(x - 2, y - 3), (x + 2, y - 11), (x + 5, y - 3)]), k)
    c.L.fill(poly([(x + 9, y - 1), (x + 14, y - 8), (x + 16, y)]), k); c.L.fill(line([(x - 10, y + 2), (x - 18, y + 7), (x - 15, y + 12)], 1), k)
    c.L.glow(x, y, 14, k, 0.2)


def mobile_planetas(c, x, y, cores=("#ff9ad8", "#9fe8ff", "#ffd878"), fio="#c8c0ff"):
    c.L.fill(line([(x, y - 30), (x, y)], 1), hexa(fio)); c.L.fill(line([(x - 36, y), (x + 36, y)], 1), hexa(fio))
    for i, dx in enumerate((-36, 0, 36)):
        yy = y + 14 + (i % 2) * 12; c.L.fill(line([(x + dx, y), (x + dx, yy)], 1), hexa(fio))
        r = (7, 5, 6)[i]; c.L.paint(ell(x + dx, yy + r, r, r), hexa(cores[i]), ld=(-0.5, -0.8), tones=4)
        if i == 0: c.L.fill(ell(x + dx, yy + r, r + 5, 2) & ~ell(x + dx, yy + r, r, 2), hexa(cores[2]))
        c.L.glow(x + dx, yy + r, r * 2, hexa(cores[i]), 0.2)


def clarabola(c, x, yb, w=60, h=26, luz="#cfc0ff", cor="#3a3a7a"):
    c.L.paint(poly([(x - w / 2, yb), (x - w / 2 + 8, yb - h), (x + w / 2 - 8, yb - h), (x + w / 2, yb)]), hexa(cor), ld=(-0.6, -0.8), tones=3)
    c.L.fill(poly([(x - w / 2 + 8, yb - 3), (x - w / 2 + 12, yb - h + 4), (x + w / 2 - 12, yb - h + 4), (x + w / 2 - 8, yb - 3)]), hexa(luz))
    luz_prop(c, x, yb - h / 2, 50, luz, 0.3, "PULSO", glow=0.4)


def jarro_estrelas(c, x, yb, h=24, cor="#ffd878"):
    c.L.paint(rrect(x - 8, yb - h, x + 8, yb, 3), hx("#9a9ad0"), ld=(-0.6, -0.6), tones=3)
    c.L.fill(rect(x - 6, yb - h + 6, x + 6, yb - 2), hexa(cor)); c.L.fill(rect(x - 6, yb - h - 3, x + 6, yb - h), hx("#6a4a2a"))
    for dx, dy in ((-3, 4), (2, 8), (-1, 14), (3, 16)): c.L.fill(rect(x + dx, yb - h + dy, x + dx + 1, yb - h + dy + 1), hx("#ffffff"))
    c.L.glow(x, yb - h / 2, 18, hexa(cor), 0.35); c.luz(x, yb - h / 2, 28, hexa(cor), 0.2, "PULSO")


# ---------------------------------------------------------------------------------------------- unicornio
def borboleta(c, x, y, s=1.0, cor="#ff9ad8", cor2="#fff0a0"):
    for sgn in (-1, 1):
        c.L.fill(ell(x + sgn * 5 * s, y - 3 * s, 5 * s, 4 * s), hexa(cor)); c.L.fill(ell(x + sgn * 4 * s, y + 3 * s, 3.5 * s, 3 * s), hexa(cor2))
    c.L.fill(rect(x - 0.5, y - 4 * s, x + 0.5, y + 4 * s), hx("#3a2a4a"))
    c.L.glow(x, y, 9 * s, hexa(cor), 0.15)


def ponte_arco_iris(c, x0, x1, yb, h=40, esp=5, cores=("#ff5a6a", "#ff9a4a", "#ffe45a", "#6adf6a", "#5ac8ff", "#7a7aff", "#c07aff")):
    for i, k in enumerate(cores):
        cx = (x0 + x1) / 2; rx = (x1 - x0) / 2 - i * esp; ry = h - i * esp * 0.8
        c.L.fill(ell(cx, yb, rx, ry) & ~ell(cx, yb, rx - esp, ry - esp * 0.8) & (pix.YY <= yb), hexa(k))


def balanco(c, x, y_topo, yb, larg=26, cor="#e8a8d0", corda="#c8a878"):
    for dx in (-larg / 2, larg / 2): c.L.fill(line([(x + dx, y_topo), (x + dx, yb - 14)], 1), hexa(corda))
    c.L.paint(rrect(x - larg / 2 - 3, yb - 14, x + larg / 2 + 3, yb - 9, 2), hexa(cor), ld=(0, -1), tones=3)


def tulipa_gigante(c, x, yb, h=90, cor="#ff7aa8", folha="#3a9a4a"):
    c.L.fill(line([(x, yb), (x + 1, yb - h)], 3), hexa(folha))
    c.L.fill(poly([(x, yb - 8), (x - 20, yb - 40), (x - 6, yb - 22)]), hexa(folha)); c.L.fill(poly([(x, yb - 14), (x + 22, yb - 46), (x + 6, yb - 24)]), hexa(folha))
    k = hexa(cor)
    c.L.paint(poly([(x - 12, yb - h + 14), (x - 14, yb - h - 6), (x - 6, yb - h + 2), (x, yb - h - 12), (x + 6, yb - h + 2), (x + 14, yb - h - 6), (x + 12, yb - h + 14), (x, yb - h + 20)]), k, ld=(-0.5, -0.8), tones=4)


def casa_cogumelo(c, x, yb, w=70, cor="#ff7aa8", pintas="#fff0f0", porta="#8a5a3a"):
    c.L.paint(rect(x - w * 0.25, yb - w * 0.5, x + w * 0.25, yb), hx("#f4ecd8"), ld=(-0.8, -0.3), tones=3)
    c.L.fill(rect(x - 5, yb - 22, x + 5, yb), hexa(porta)); c.L.fill(ell(x, yb - 22, 5, 5), hexa(porta)); c.L.fill(rect(x + w * 0.1, yb - 36, x + w * 0.2, yb - 28), hx("#bfe4f8"))
    c.L.paint(ell(x, yb - w * 0.5, w * 0.6, w * 0.38) & (pix.YY <= yb - w * 0.5 + 6), hexa(cor), ld=(-0.5, -0.9), tones=4)
    for dx, dy, r in ((-0.3, -0.22, 5), (0.1, -0.3, 6), (0.35, -0.15, 4), (-0.05, -0.1, 3.5)): c.L.fill(ell(x + dx * w, yb - w * 0.5 + dy * w, r, r * 0.8), hexa(pintas))


def cipos_pendentes(c, xs, y0=0, comp=(60, 140), cor="#1a2a22", flor=None, seed=1):
    r = _rng(seed)
    for x in xs:
        L = r.uniform(*comp); pts = [(x + 5 * math.sin(i * 0.9 + x), y0 + L * i / 8) for i in range(9)]
        c.L.fill(line(pts, 2), hexa(cor))
        for i in range(1, 9, 2): c.L.fill(ell(pts[i][0] + 4, pts[i][1], 4, 2), hexa(cor))
        if flor:
            c.L.fill(ell(pts[-1][0], pts[-1][1] + 3, 3.5, 3.5), hexa(flor)); c.L.glow(pts[-1][0], pts[-1][1] + 3, 12, hexa(flor), 0.35)


def teia_canto(c, x, y, r=60, dir=1, cor="#c8c0e0"):
    col = hexa(cor)
    for a in range(5):
        th = a * math.pi / 8
        c.L.fill(line([(x, y), (x + dir * math.cos(th) * r, y + math.sin(th) * r)], 1), col, alpha=120)
    for k in (0.35, 0.6, 0.85):
        pts = [(x + dir * math.cos(a * math.pi / 8) * r * k, y + math.sin(a * math.pi / 8) * r * k) for a in range(5)]
        c.L.fill(line(pts, 1), col, alpha=110)


# ---------------------------------------------------------------------------------------------- realeza
def coroa(c, x, y, w=20, cor="#f0c860", gema="#e84a8a"):
    k = hexa(cor)
    c.L.fill(poly([(x - w / 2, y), (x - w / 2, y - w * 0.5), (x - w / 4, y - w * 0.25), (x, y - w * 0.6), (x + w / 4, y - w * 0.25), (x + w / 2, y - w * 0.5), (x + w / 2, y)]), k)
    c.L.fill(rect(x - w / 2, y - 3, x + w / 2, y), claro(k, 1.2)); c.L.fill(ell(x, y - w * 0.15, 2, 2), hexa(gema))
    for dx in (-w / 2, 0, w / 2): c.L.fill(ell(x + dx, y - w * (0.5 if dx else 0.6), 1.6, 1.6), hx("#ffffff"))


def trono(c, x, yb, w=70, h=130, cor="#c8408a", ouro="#f0c860"):
    k = hexa(cor); g = hexa(ouro)
    c.L.paint(rect(x - w / 2, yb - 40, x + w / 2, yb), g, ld=(-0.6, -0.5), tones=3)
    c.L.paint(poly([(x - w / 2 + 4, yb - 40), (x - w / 2 + 4, yb - h + 20), (x, yb - h), (x + w / 2 - 4, yb - h + 20), (x + w / 2 - 4, yb - 40)]), k, ld=(-0.5, -0.8), tones=4)
    c.L.fill(poly([(x - w / 2 + 4, yb - h + 20), (x, yb - h), (x + w / 2 - 4, yb - h + 20), (x + w / 2 - 10, yb - h + 22), (x, yb - h + 8), (x - w / 2 + 10, yb - h + 22)]), g)
    c.L.paint(rrect(x - w / 2 + 8, yb - 54, x + w / 2 - 8, yb - 36, 6), claro(k, 1.15), ld=(0, -1), tones=3)
    for dx in (-w / 2 - 2, w / 2 + 2): c.L.paint(rect(x + dx - 4, yb - 62, x + dx + 4, yb - 36), g, ld=(-0.7, -0.3), tones=3)
    c.L.fill(ell(x, yb - h + 30, 6, 6), hx("#fff0f8")); c.L.glow(x, yb - h + 30, 12, hx("#fff0f8"), 0.3)


def vaso_flores(c, x, yb, h=44, vaso="#bfe4f8", flores=("#ff7ab0", "#fff0a0", "#f0e0ea", "#c08aff")):
    c.L.paint(poly([(x - 8, yb), (x - 11, yb - 20), (x + 11, yb - 20), (x + 8, yb)]), hexa(vaso), ld=(-0.7, -0.5), tones=3)
    r = _rng(int(x))
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.3; L = h * r.uniform(0.7, 1.0)
        ex, ey = x + math.cos(a) * L * 0.7, yb - 20 + math.sin(a) * L
        c.L.fill(line([(x, yb - 18), (ex, ey)], 1), hx("#3a9a4a")); c.L.fill(ell(ex, ey, 4, 4), hexa(flores[i % len(flores)])); c.L.fill(ell(ex, ey, 1.4, 1.4), hx("#fff0a0"))


def chifre_cristal(c, x, yb, h=90, cor="#cfc0ff", cor2="#ff9ad8", base="#4a4aa0"):
    """Chifre de unicornio espiralado, em cristal luminoso sobre pedestal (objeto-assinatura dos unicornios)."""
    c.L.paint(rect(x - 12, yb - 16, x + 12, yb), hexa(base), ld=(-0.7, -0.4), tones=3); c.L.paint(rect(x - 16, yb - 6, x + 16, yb), claro(hexa(base), 1.2), ld=(0, -1), tones=3)
    w0 = h * 0.12
    c.L.paint(poly([(x - w0, yb - 16), (x + w0, yb - 16), (x, yb - 16 - h)]), hexa(cor), ld=(-0.8, -0.2), tones=4)
    for i in range(1, 7):
        t = i / 7.5; wy = yb - 16 - h * t; ww = w0 * (1 - t)
        c.L.fill(line([(x - ww, wy + 3), (x + ww, wy - 3)], 1), hexa(cor2))
    c.L.glow(x, yb - 16 - h * 0.6, h * 0.5, hexa(cor), 0.4)
    c.luz(x, yb - 16 - h * 0.6, h * 0.7, hexa(cor), 0.3, "PULSO")
