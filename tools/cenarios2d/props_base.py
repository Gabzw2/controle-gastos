"""PROPS BASE do kit (palco = camada MEIO; muitos tambem servem no FUNDO).  Todos: f(c, x, yb, ..., cor=None) onde `x` e o centro,
`yb` a linha de apoio (padrao 372).  Cores vem da paleta c.pal quando nao informadas.  Props com luz registram
LuzCenario/FonteLuz sozinhos (ver Ctx.ilumina).  Props novos de um tema: crie tools/cenarios2d/props_<grupo>.py.
"""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect, arc_band
from props import book_rows, candle, candelabra, crystal, crystal_cluster, coins_pile, rock, banner, BOOK_COLS
from kit import hexa, GY


def K(c, cor, chave, padrao):
    return hexa(cor) if cor is not None else (c.p(chave) or hexa(padrao))


def claro(col, k=1.2):
    return tuple(min(255, v * k) for v in col)


def escuro(col, k=0.55):
    return tuple(v * k for v in col)


# ------------------------------------------------------------------------------------------------ luz / fogo
def braseiro(c, x, yb=GY, h=32, cor_luz=None, cor=None, forca=0.55, raio=34, bacia=11, fonte=True):
    """Braseiro de pe: haste + bacia; a chama viva e desenhada pelo app (luz tipo CHAMA)."""
    mt = K(c, cor, "metal", "#4a3220")
    lc = hexa(cor_luz) if cor_luz else (c.p("luz2") or hx("#ffa040"))
    c.L.paint(rect(x - 2, yb - h, x + 2, yb), mt, ld=(-1, 0), tones=3)
    c.L.paint(ell(x, yb + 1, 8, 3), claro(mt, 0.9), ld=(0, -1), tones=3)
    c.L.paint(ell(x, yb - h - 2, bacia, bacia * 0.38), claro(mt, 1.3), ld=(0, -1), tones=3)
    c.L.fill(ell(x, yb - h - 3, bacia - 3, 2), lc)
    c.L.glow(x, yb - h - 6, raio, lc, 0.55)
    c.luz(x, yb - h - 4, raio, lc, forca, "CHAMA")
    if fonte:
        c.fonte(x, yb - h - 4, lc, forca * 0.95, raio * 6.5, prof=20, tremor=0.8)


def fogueira(c, x, yb=GY, w=34, cor_luz=None, forca=0.7, raio=46):
    lc = hexa(cor_luz) if cor_luz else (c.p("luz2") or hx("#ffa040"))
    mad = c.p("madeira") or hx("#4a3220")
    for ang, off in ((-0.35, -8), (0.35, 8), (0.0, 0)):
        c.L.paint(line([(x + off - 14 * math.cos(ang), yb - 4 - 8 * math.sin(ang)), (x + off + 14 * math.cos(ang), yb - 4 + 8 * math.sin(ang))], 5), mad, ld=(0, -1), tones=3)
    for k in range(-2, 3):
        c.L.paint(ell(x + k * 9, yb + 2, 5, 3), hx("#6a6a74"), ld=(-0.4, -1), tones=3, grain=0.3, seed=k)
    c.L.glow(x, yb - 8, raio, lc, 0.7)
    c.luz(x, yb - 8, raio, lc, forca, "BRASA")
    c.fonte(x, yb - 8, lc, 0.9, raio * 7, prof=15, tremor=0.9)


def lanterna_papel(c, x, y, r=11, cor=None, fio=0, luz=True, forca=0.4):
    """Lanterna redonda pendurada (fio ate o topo se fio>0)."""
    lc = hexa(cor) if cor else (c.p("luz2") or hx("#ff7a40"))
    if fio:
        c.L.fill(rect(x, y - fio, x, y - r), (40, 30, 30))
    c.L.paint(ell(x, y, r * 0.82, r), lc, ld=(-0.5, -0.8), tones=4)
    for k in (-0.5, 0, 0.5):
        c.L.shade_add(line([(x + k * r * 0.7, y - r + 1), (x + k * r * 0.5, y + r - 1)], 1), (60, 10, 10), 0.35)
    c.L.fill(rect(x - 3, y - r - 2, x + 3, y - r), (50, 30, 20)); c.L.fill(rect(x - 3, y + r, x + 3, y + r + 2), (50, 30, 20))
    c.L.glow(x, y, r * 2.6, lc, 0.55)
    if luz:
        c.luz(x, y, r * 3.2, lc, forca, "PULSO")
        c.fonte(x, y, lc, forca * 0.8, r * 18, prof=40, tremor=0.3)


def lanterna_pedra(c, x, yb=GY, h=44, cor=None, luz_cor="#ffcf80", forca=0.45):
    """Lanterna de jardim (pe + caixa com luz + chapeu)."""
    st = K(c, cor, "pedra_claro", "#8a8a96")
    c.L.paint(rect(x - 3, yb - h * 0.55, x + 3, yb), st, ld=(-1, 0), tones=3)
    c.L.paint(rect(x - 9, yb - 3, x + 9, yb + 1), claro(st, 0.9), ld=(0, -1), tones=3)
    c.L.paint(rect(x - 9, yb - h * 0.7, x + 9, yb - h * 0.55), st, ld=(0, -1), tones=3)
    c.L.paint(rect(x - 7, yb - h * 0.95, x + 7, yb - h * 0.7), claro(st, 0.8), ld=(-1, 0), tones=3)
    c.L.fill(rect(x - 4, yb - h * 0.9, x + 4, yb - h * 0.75), hexa(luz_cor))
    c.L.paint(poly([(x - 13, yb - h * 0.95), (x, yb - h * 1.2), (x + 13, yb - h * 0.95)]), claro(st, 1.05), ld=(-0.4, -1), tones=3)
    c.L.glow(x, yb - h * 0.82, 30, hexa(luz_cor), 0.6)
    c.luz(x, yb - h * 0.82, 30, hexa(luz_cor), forca, "PULSO")
    c.fonte(x, yb - h * 0.82, hexa(luz_cor), forca * 0.8, 200, prof=30, tremor=0.2)


# ------------------------------------------------------------------------------------------------ moveis
def mesa(c, x, yb=GY, w=150, h=38, tampo=None, perna=None, toalha=None, borda=0):
    """Mesa de frente (tampo em perspectiva leve).  Devolve o y da superficie (para pratos)."""
    top = yb - h
    tp = K(c, tampo, "madeira", "#6a4a30")
    pn = K(c, perna, "madeira", "#3e271c")
    hw = w / 2
    for lx in (x - hw + 10, x + hw - 18):
        c.L.paint(rect(int(lx), top + 14, int(lx) + 8, yb), pn, ld=(-1, 0), tones=3)
    c.L.paint(poly([(x - hw + 6, top + 12), (x + hw - 6, top + 12), (x + hw - 12, top + 26), (x - hw + 12, top + 26)]), escuro(tp, 0.7), ld=(-0.2, -1), tones=3)
    c.L.paint(poly([(x - hw + 14, top - 6), (x + hw - 14, top - 6), (x + hw, top + 14), (x - hw, top + 14)]), tp, ld=(-0.3, -1), tones=3, grain=0.3, seed=int(x))
    if toalha is not None:
        tc = hexa(toalha)
        c.L.paint(poly([(x - hw + 22, top - 4), (x + hw - 22, top - 4), (x + hw - 6, top + 12), (x - hw + 6, top + 12)]), tc, ld=(-0.2, -1), tones=3)
        c.L.paint(poly([(x - hw + 6, top + 12), (x + hw - 6, top + 12), (x + hw - 10, top + 26), (x - hw + 10, top + 26)]), escuro(tc, 0.8), ld=(-0.2, -1), tones=3)
        for k in range(-int(hw) + 14, int(hw) - 10, 14):
            c.L.fill(rect(int(x + k), top + 16, int(x + k) + 3, top + 24), claro(tc, 1.25))
    return top + 4


def cadeira(c, x, yb=GY, dir=1, cor=None, alto=44):
    mad = K(c, cor, "madeira", "#5a3c2c")
    c.L.paint(rect(x - 9, yb - 20, x + 9, yb - 15), mad, ld=(0, -1), tones=3)
    for dx in (-8, 6):
        c.L.paint(rect(x + dx, yb - 15, x + dx + 3, yb), escuro(mad, 0.8), ld=(-1, 0), tones=3)
    bx = x - 9 * dir if dir > 0 else x + 6
    c.L.paint(rect(int(bx), yb - alto, int(bx) + 3, yb - 20), mad, ld=(-1, 0), tones=3)
    c.L.paint(rect(int(bx) - 1, yb - alto - 2, int(bx) + 5, yb - alto + 4), claro(mad, 1.2), ld=(0, -1), tones=3)


def banco(c, x, yb=GY, w=70, cor=None):
    mad = K(c, cor, "madeira", "#5a3c2c")
    c.L.paint(rect(x - w // 2, yb - 22, x + w // 2, yb - 16), claro(mad, 1.1), ld=(0, -1), tones=3)
    for dx in (-w // 2 + 5, w // 2 - 9):
        c.L.paint(rect(x + dx, yb - 16, x + dx + 4, yb), escuro(mad, 0.8), ld=(-1, 0), tones=3)


def bau(c, x, yb=GY, w=36, h=24, cor=None, metal=None, ouro=False, aberto=False, luz=None):
    mad = K(c, cor, "madeira", "#5a3a28"); mt = K(c, metal, "ouro", "#c89a3a")
    c.L.paint(rrect(x - w // 2, yb - h * 0.55, x + w // 2, yb, 2), mad, ld=(-0.3, -1), tones=3, grain=0.3, seed=int(x))
    if aberto:
        c.L.paint(poly([(x - w // 2, yb - h * 0.55), (x - w // 2 + 4, yb - h * 1.15), (x + w // 2 - 4, yb - h * 1.15), (x + w // 2, yb - h * 0.55)]), escuro(mad, 0.7), ld=(0, -1), tones=3)
        c.L.paint(ell(x, yb - h * 0.6, w * 0.4, 5), hx("#f4cf58"), ld=(-0.3, -1), tones=3)
        for i in range(5):
            c.L.fill(rect(int(x - w * 0.3 + i * w * 0.15), int(yb - h * 0.75), int(x - w * 0.3 + i * w * 0.15) + 2, int(yb - h * 0.75)), (255, 245, 170))
        c.L.glow(x, yb - h * 0.7, w * 0.9, hx("#ffd060"), 0.5)
        if luz is not False:
            c.luz(x, yb - h * 0.7, w * 0.9, hx("#ffd060"), 0.4, "PULSO")
    else:
        c.L.paint(poly([(x - w // 2, yb - h * 0.55), (x - w // 2 + 3, yb - h), (x + w // 2 - 3, yb - h), (x + w // 2, yb - h * 0.55)]), claro(mad, 1.1), ld=(-0.3, -1), tones=3)
    c.L.fill(rect(x - w // 2, yb - h * 0.58, x + w // 2, yb - h * 0.5), mt)
    c.L.fill(rect(x - 2, yb - h * 0.62, x + 2, yb - h * 0.38), claro(mt, 1.2))
    for dx in (-w // 2 + 3, w // 2 - 4):
        c.L.fill(rect(int(x + dx), int(yb - h), int(x + dx) + 1, int(yb)), mt)


def barril(c, x, yb=GY, w=26, h=34, cor=None, aro=None):
    mad = K(c, cor, "madeira", "#6a4428"); mt = K(c, aro, "metal", "#3a2a22")
    m = ell(x, yb - h / 2, w / 2, h / 2) | rect(x - w // 2 + 1, yb - h * 0.8, x + w // 2 - 1, yb - h * 0.2)
    c.L.paint(m, mad, ld=(-0.8, -0.3), tones=4, grain=0.3, seed=int(x))
    for fy in (0.25, 0.75):
        c.L.fill(rect(x - w // 2, int(yb - h * fy), x + w // 2, int(yb - h * fy) + 1), mt)
    c.L.paint(ell(x, yb - h + 1, w / 2 - 1, 3), claro(mad, 1.15), ld=(0, -1), tones=3)


def cama(c, x, yb=GY, w=130, estrutura=None, colcha=None, travesseiro="#f0e6d0", altura=34, dossel=False):
    mad = K(c, estrutura, "madeira", "#4a2e22"); tc = K(c, colcha, "tecido", "#8a1e3a")
    c.L.paint(rect(x - w // 2, yb - 16, x + w // 2, yb), mad, ld=(0, -1), tones=3, grain=0.3, seed=3)
    c.L.paint(rect(x - w // 2 - 3, yb - altura - 10, x - w // 2 + 6, yb), claro(mad, 1.1), ld=(-1, 0), tones=3)
    c.L.paint(rect(x + w // 2 - 6, yb - altura + 4, x + w // 2 + 3, yb), claro(mad, 1.1), ld=(-1, 0), tones=3)
    c.L.paint(rrect(x - w // 2 + 4, yb - altura + 2, x + w // 2 - 2, yb - 12, 5), tc, ld=(-0.3, -1), tones=4, grain=0.25, seed=int(x))
    c.L.paint(ell(x - w // 2 + 22, yb - altura + 2, 15, 6), hexa(travesseiro), ld=(-0.3, -1), tones=3)
    c.L.fill(line([(x - 8, yb - altura + 6), (x + 36, yb - altura + 6)], 1), claro(tc, 1.3))
    if dossel:
        for dx in (-w // 2, w // 2):
            c.L.fill(rect(int(x + dx - 1), int(yb - altura - 60), int(x + dx + 1), int(yb - altura)), mad)
        c.L.paint(poly([(x - w // 2 - 4, yb - altura - 60), (x + w // 2 + 4, yb - altura - 60), (x + w // 2 - 6, yb - altura - 44), (x - w // 2 + 6, yb - altura - 44)]), tc, ld=(0, -1), tones=3)


def prato(c, x, y, w=14, comida="#c8803a", cor="#e8dcc0"):
    c.L.paint(ell(x, y, w / 2, 2.4), hexa(cor), ld=(-0.3, -1), tones=3)
    c.L.paint(ell(x, y - 2, w / 3, 2.6), hexa(comida), ld=(-0.4, -1), tones=3, grain=0.3, seed=int(x))
    c.L.fill(rect(int(x) - 1, int(y) - 4, int(x), int(y) - 4), claro(hexa(comida), 1.4))


def calice(c, x, y, cor="#c89a3a", vinho="#8a1e3a"):
    c.L.fill(rect(int(x) - 1, int(y) - 8, int(x) + 1, int(y)), hexa(cor))
    c.L.fill(rect(int(x) - 3, int(y), int(x) + 3, int(y) + 1), hexa(cor))
    c.L.paint(poly([(x - 4, y - 15), (x + 4, y - 15), (x + 3, y - 8), (x - 3, y - 8)]), hexa(cor), ld=(-0.6, -0.8), tones=3)
    c.L.fill(rect(int(x) - 3, int(y) - 14, int(x) + 3, int(y) - 13), hexa(vinho))


def jarra(c, x, y, h=16, cor="#6a8aa0", liquido=None):
    c.L.paint(ell(x, y - h * 0.4, h * 0.35, h * 0.45), hexa(cor), ld=(-0.6, -0.7), tones=4)
    c.L.paint(rect(int(x - h * 0.14), int(y - h * 0.95), int(x + h * 0.14), int(y - h * 0.65)), hexa(cor), ld=(-1, 0), tones=3)
    c.L.fill(line([(x + h * 0.3, y - h * 0.7), (x + h * 0.52, y - h * 0.45), (x + h * 0.3, y - h * 0.2)], 1), hexa(cor))


def fruta(c, x, y, r=4, cor="#d03a4a", folha="#4a8a3a"):
    c.L.paint(ell(x, y - r, r, r), hexa(cor), ld=(-0.6, -0.8), tones=4)
    c.L.fill(rect(int(x - 1), int(y - r * 2 - 1), int(x), int(y - r * 2)), hexa(folha))
    c.L.fill(rect(int(x - r * 0.5), int(y - r * 1.5), int(x - r * 0.5), int(y - r * 1.5)), (255, 255, 255))


def assado(c, x, y, w=30, cor="#a85a2a", osso=True):
    """Peca grande de carne assada (pernil) com osso."""
    c.L.paint(ell(x, y - 8, w * 0.5, 9), hexa(cor), ld=(-0.5, -0.8), tones=5, grain=0.4, seed=int(x))
    c.L.fill(line([(x - w * 0.3, y - 12), (x + w * 0.2, y - 12)], 1), claro(hexa(cor), 1.3))
    if osso:
        c.L.fill(line([(x + w * 0.45, y - 9), (x + w * 0.78, y - 12)], 2), (240, 230, 210))
        c.L.fill(ell(x + w * 0.8, y - 12, 2.4, 2.4), (240, 230, 210))
    c.L.glow(x, y - 10, w * 0.7, hx("#ff9a50"), 0.18)


def pao(c, x, y, w=12, cor="#c8903a"):
    c.L.paint(ell(x, y - 4, w * 0.5, 4.5), hexa(cor), ld=(-0.4, -1), tones=4, grain=0.3, seed=int(x))
    c.L.fill(line([(x - w * 0.2, y - 6), (x - w * 0.05, y - 3)], 1), claro(hexa(cor), 1.3))


def tigela(c, x, y, w=14, cor="#5a8aa0", conteudo="#e8d8a0"):
    c.L.paint(poly([(x - w / 2, y - 6), (x + w / 2, y - 6), (x + w / 2 - 3, y), (x - w / 2 + 3, y)]), hexa(cor), ld=(-0.5, -1), tones=3)
    c.L.paint(ell(x, y - 6, w / 2, 2), hexa(conteudo), ld=(-0.3, -1), tones=3, grain=0.3, seed=int(x))


# ------------------------------------------------------------------------------------------------ objetos de trabalho
def pergaminho(c, x, y, w=22, cor="#e8dcb8"):
    c.L.paint(rrect(x - w / 2, y - 3, x + w / 2, y, 1), hexa(cor), ld=(-0.3, -1), tones=3)
    c.L.fill(rect(int(x - w / 2 + 2), int(y - 2), int(x + w / 2 - 3), int(y - 2)), (120, 90, 60))


def pilha_livros(c, x, yb, n=4, w=30, seed=1):
    rng = np.random.default_rng(seed)
    y = yb
    for i in range(n):
        h = int(rng.integers(5, 9)); ww = w - int(rng.integers(0, 8))
        col = hexa(BOOK_COLS[int(rng.integers(0, len(BOOK_COLS)))])
        c.L.paint(rrect(x - ww / 2 + int(rng.integers(-2, 3)), y - h, x + ww / 2, y, 1), col, ld=(-0.3, -1), tones=3)
        c.L.fill(rect(int(x - ww / 2 + 3), int(y - 2), int(x + ww / 2 - 3), int(y - 2)), (232, 224, 192))
        y -= h
    return y


def livro_aberto(c, x, y, w=44, cor="#f0e6c4", luz=None, forca=0.5):
    c.L.paint(poly([(x - w / 2, y), (x, y - 3), (x + w / 2, y), (x + w / 2 - 3, y - 12), (x, y - 15), (x - w / 2 + 3, y - 12)]), hexa(cor), ld=(-0.3, -1), tones=3)
    c.L.fill(line([(x, y - 3), (x, y - 15)], 1), (140, 110, 80))
    for k in range(3):
        c.L.fill(line([(x - w * 0.4, y - 5 - k * 3), (x - 4, y - 6 - k * 3)], 1), (150, 120, 90))
        c.L.fill(line([(x + 4, y - 6 - k * 3), (x + w * 0.4, y - 5 - k * 3)], 1), (150, 120, 90))
    if luz:
        c.L.glow(x, y - 10, w, hexa(luz), 0.6); c.luz(x, y - 10, w, hexa(luz), forca, "PULSO"); c.fonte(x, y - 10, hexa(luz), forca * 0.8, 220, prof=30, tremor=0.3)


def orbe(c, x, y, r=10, cor="#58d8ff", pedestal=None, forca=0.7, luz=True, yb=None):
    """Orbe luminoso (opcional pedestal ate yb)."""
    if pedestal is not None and yb is not None:
        p = K(c, pedestal, "pedra_claro", "#3a3f6a")
        c.L.paint(rect(x - 6, y + r, x + 6, yb), p, ld=(-1, 0), tones=3)
        c.L.paint(rect(x - 12, yb - 5, x + 12, yb), claro(p, 1.15), ld=(0, -1), tones=3)
        c.L.paint(rect(x - 10, y + r - 2, x + 10, y + r + 4), claro(p, 1.15), ld=(0, -1), tones=3)
    c.L.paint(ell(x, y, r), hexa(cor), ld=(-0.6, -0.8), tones=4)
    c.L.fill(ell(x - r * 0.3, y - r * 0.35, max(1.5, r * 0.22)), (235, 250, 255))
    c.L.glow(x, y, r * 4.2, hexa(cor), 0.9)
    if luz:
        c.ilumina(x, y, r * 4.4, cor, forca, "PULSO", prof=30, tremor=0.3)


def esfera_armilar(c, x, yb=GY, r=24, aneis="#d8aa44", nucleo="#58d8ff", haste="#c89a3a"):
    c.L.paint(rect(x - 3, yb - r - 8, x + 3, yb), hexa(haste), ld=(-1, 0), tones=3)
    c.L.paint(ell(x, yb + 2, 14, 4), claro(hexa(haste), 0.85), ld=(0, -1), tones=3)
    cy = yb - r - 26
    for (rx, ry) in ((r, r), (r, r * 0.38), (r * 0.38, r)):
        ring = ell(x, cy, rx, ry) & ~ell(x, cy, rx - 2, ry - 2)
        c.L.paint(ring, hexa(aneis), ld=(-0.6, -0.8), tones=3)
    c.L.paint(ell(x, cy, 7), hexa(nucleo), ld=(-0.6, -0.8), tones=4)
    c.L.fill(ell(x - 2, cy - 3, 2), (232, 251, 255))
    c.L.glow(x, cy, r * 2, hexa(nucleo), 0.7)
    c.ilumina(x, cy, r * 2, nucleo, 0.55, "PULSO", prof=30, tremor=0.3)


def telescopio(c, x, yb=GY, ang=-48, comp=70, cor=None, ouro=None):
    mt = K(c, cor, "metal", "#4a5a7a"); gd = K(c, ouro, "ouro", "#c89a3a")
    a = math.radians(ang)
    px, py = x, yb - 40
    ex, ey = px + math.cos(a) * comp, py + math.sin(a) * comp
    c.L.paint(poly([(x - 14, yb), (x, py), (x + 14, yb)]), escuro(gd, 0.7), ld=(-0.5, -1), tones=3)
    c.L.paint(line([(px, py), (ex, ey)], 9), mt, ld=(-0.5, -0.8), tones=4)
    c.L.fill(line([(px + math.cos(a) * comp * 0.45, py + math.sin(a) * comp * 0.45), (px + math.cos(a) * comp * 0.5, py + math.sin(a) * comp * 0.5)], 11), gd)
    c.L.fill(ell(ex, ey, 5, 5), hx("#9fe8ff")); c.L.glow(ex, ey, 14, hx("#9fe8ff"), 0.5)


def balanca(c, x, yb=GY, w=60, cor=None, ouro=None):
    mt = K(c, cor, "metal", "#6a5a3a"); gd = K(c, ouro, "ouro", "#e0b050")
    c.L.paint(rect(x - 2, yb - 56, x + 2, yb), mt, ld=(-1, 0), tones=3)
    c.L.paint(ell(x, yb, 12, 3), claro(mt, 0.9), ld=(0, -1), tones=3)
    c.L.fill(line([(x - w / 2, yb - 52), (x + w / 2, yb - 46)], 2), gd)
    for sx, sy in ((x - w / 2, yb - 52), (x + w / 2, yb - 46)):
        c.L.fill(line([(sx, sy), (sx - 10, sy + 20)], 1), gd); c.L.fill(line([(sx, sy), (sx + 10, sy + 20)], 1), gd)
        c.L.paint(ell(sx, sy + 21, 11, 3), gd, ld=(-0.4, -1), tones=3)
    coins_pile(c.L, x - w / 2, yb - 33, 8, 4, seed=3)


def estandarte(c, x, y, w=22, h=76, cor=None, trim=None, emblema="losango", haste=True):
    col = K(c, cor, "tecido", "#8a1e2e"); tr = K(c, trim, "ouro", "#e0b050")
    m = poly([(x, y), (x + w, y), (x + w, y + h), (x + w / 2, y + h - w * 0.35), (x, y + h)])
    c.L.paint(m, col, ld=(-0.9, -0.2), tones=4)
    if haste:
        c.L.fill(rect(x - 2, y - 3, x + w + 2, y), (122, 90, 42))
    c.L.fill(rect(x + 2, y + 3, x + w - 3, y + 4), tr)
    cx = x + w / 2; cy = y + h * 0.42
    if emblema == "losango":
        c.L.fill(poly([(cx, cy - 9), (cx + 7, cy), (cx, cy + 9), (cx - 7, cy)]), tr)
        c.L.fill(poly([(cx, cy - 4), (cx + 3, cy), (cx, cy + 4), (cx - 3, cy)]), col)
    elif emblema == "lua":
        c.L.fill(ell(cx, cy, 7), tr); c.L.fill(ell(cx + 3, cy - 1, 6), col)
    elif emblema == "sol":
        c.L.fill(ell(cx, cy, 5), tr)
        for k in range(8):
            a = k * math.pi / 4
            c.L.fill(line([(cx + math.cos(a) * 7, cy + math.sin(a) * 7), (cx + math.cos(a) * 10, cy + math.sin(a) * 10)], 1), tr)
    elif emblema == "estrela":
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5; rr = 9 if k % 2 == 0 else 4
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        c.L.fill(poly(pts), tr)
    elif emblema == "moeda":
        c.L.fill(ell(cx, cy, 8), tr); c.L.fill(ell(cx, cy, 5), col); c.L.fill(rect(int(cx) - 1, int(cy) - 3, int(cx), int(cy) + 3), tr)


# ------------------------------------------------------------------------------------------------ natureza
def arvore(c, x, yb=GY, h=140, tipo="copa", tronco=None, folha=None, folha2=None, largura=None, seed=0, brilho=None):
    """tipo: copa (folhosa) | pinheiro | salgueiro | cerejeira | cristal (copa brilhante)."""
    rng = np.random.default_rng(seed or int(x))
    tr = K(c, tronco, "madeira", "#4a3220"); fl = K(c, folha, "folha", "#3a7a3a"); f2 = K(c, folha2, "folha2", None) if (folha2 or c.p("folha2")) else claro(fl, 1.2)
    tw = max(6, h * 0.08)
    if tipo == "pinheiro":
        c.L.paint(rect(x - tw / 2, yb - h * 0.25, x + tw / 2, yb), tr, ld=(-1, 0), tones=3)
        for k in range(5):
            yy = yb - h * (0.15 + 0.17 * k); ww = (largura or h * 0.28) * (1 - 0.17 * k)
            m = poly([(x - ww, yy), (x, yy - h * 0.26), (x + ww, yy)])
            c.L.paint(m, fl, ld=(-0.5, -0.7), tones=4, grain=0.4, seed=k + int(x))
        return
    # tronco com raizes e galhos
    c.L.paint(poly([(x - tw * 1.2, yb), (x - tw / 2, yb - h * 0.45), (x + tw / 2, yb - h * 0.45), (x + tw * 1.2, yb)]), tr, ld=(-1, -0.2), tones=4, grain=0.5, seed=int(x))
    for sgn in (-1, 1):
        c.L.paint(line([(x, yb - h * 0.4), (x + sgn * h * 0.22, yb - h * 0.68)], max(3, int(tw * 0.5))), tr, ld=(-1, 0), tones=3)
    if tipo in ("copa", "cerejeira", "cristal"):
        cw = largura or h * 0.5
        for (dx, dy, rx, ry) in ((0, 0.78, 1.0, 0.34), (-0.55, 0.64, 0.7, 0.26), (0.55, 0.66, 0.7, 0.26), (0.0, 0.95, 0.65, 0.24)):
            m = ell(x + dx * cw, yb - h * dy, rx * cw, ry * h)
            c.L.paint(m, fl, ld=(-0.4, -0.9), tones=4, grain=0.55, seed=int(x + dx * 10))
        for _ in range(int(cw * 0.5)):
            px = x + rng.uniform(-cw, cw); py = yb - h * rng.uniform(0.55, 1.0)
            if abs(px - x) < cw * (1 - ((py - (yb - h * 0.78)) / (h * 0.36)) ** 2) ** 0.5 if abs(py - (yb - h * 0.78)) < h * 0.34 else False:
                c.L.fill(ell(px, py, 2, 1.4), f2)
        if brilho:
            c.L.glow(x, yb - h * 0.78, cw * 1.3, hexa(brilho), 0.4)
    elif tipo == "salgueiro":
        cw = largura or h * 0.5
        c.L.paint(ell(x, yb - h * 0.8, cw, h * 0.2), fl, ld=(-0.4, -0.9), tones=4, grain=0.5, seed=int(x))
        for k in range(int(cw * 0.45)):
            px = x - cw + k * 4.2; l = rng.uniform(h * 0.25, h * 0.55)
            c.L.fill(line([(px, yb - h * 0.78), (px + rng.uniform(-2, 2), yb - h * 0.78 + l)], 1), fl if k % 2 else f2)


def moita(c, x, yb=GY, w=40, h=24, cor=None, cor2=None, flores=None, seed=0):
    fl = K(c, cor, "folha", "#3a7a3a")
    m = ell(x, yb - h * 0.45, w / 2, h * 0.55) | ell(x - w * 0.25, yb - h * 0.35, w * 0.3, h * 0.45) | ell(x + w * 0.25, yb - h * 0.35, w * 0.3, h * 0.45)
    c.L.paint(m & (pix.YY <= yb + 2), fl, ld=(-0.4, -0.9), tones=4, grain=0.5, seed=seed or int(x))
    if flores:
        rng = np.random.default_rng(seed or int(x))
        for _ in range(int(w / 5)):
            px = x + rng.uniform(-w * 0.4, w * 0.4); py = yb - h * rng.uniform(0.2, 0.9)
            c.L.fill(ell(px, py, 1.6, 1.6), hexa(flores))


def cogumelo(c, x, yb=GY, h=26, cor="#c03a5a", pintas="#ffe8f0", haste="#e8dcc0", brilho=None):
    c.L.paint(rect(x - h * 0.12, yb - h * 0.55, x + h * 0.12, yb), hexa(haste), ld=(-1, 0), tones=3)
    m = ell(x, yb - h * 0.6, h * 0.5, h * 0.36) & (pix.YY <= yb - h * 0.5)
    c.L.paint(m, hexa(cor), ld=(-0.5, -1), tones=4)
    for dx, dy in ((-0.2, 0.7), (0.15, 0.78), (0.3, 0.62), (-0.35, 0.58)):
        c.L.fill(ell(x + dx * h, yb - dy * h, 1.8, 1.4), hexa(pintas))
    if brilho:
        c.L.glow(x, yb - h * 0.6, h * 1.2, hexa(brilho), 0.45)
        c.luz(x, yb - h * 0.6, h * 1.4, hexa(brilho), 0.3, "PULSO")


def bambu(c, x, yb=GY, h=200, cor="#6a8a3a", espessura=6, folhas=True, seed=0):
    rng = np.random.default_rng(seed or int(x))
    col = hexa(cor)
    c.L.paint(rect(x - espessura / 2, yb - h, x + espessura / 2, yb), col, ld=(-1, 0), tones=4, spread=1.4)
    for k in range(1, int(h / 38)):
        yy = yb - k * 38 + rng.integers(-3, 4)
        c.L.fill(rect(int(x - espessura / 2 - 1), int(yy), int(x + espessura / 2 + 1), int(yy) + 1), escuro(col, 0.5))
    if folhas:
        for k in range(int(h / 55) + 1):
            yy = yb - h * rng.uniform(0.45, 1.0)
            for sgn in (-1, 1):
                L = rng.uniform(14, 26)
                c.L.fill(poly([(x, yy), (x + sgn * L, yy - rng.uniform(2, 8)), (x + sgn * L * 0.9, yy - rng.uniform(0, 3))]), claro(col, 1.15))


def pedestal(c, x, yb, h=40, w=26, cor=None):
    p = K(c, cor, "pedra_claro", "#3a3f6a")
    c.L.paint(rect(x - w // 2 + 3, yb - h, x + w // 2 - 3, yb), p, ld=(-1, 0), tones=3)
    c.L.paint(rect(x - w // 2 - 2, yb - 6, x + w // 2 + 2, yb), claro(p, 1.15), ld=(0, -1), tones=3)
    c.L.paint(rect(x - w // 2 - 2, yb - h - 4, x + w // 2 + 2, yb - h + 2), claro(p, 1.15), ld=(0, -1), tones=3)
    return yb - h - 4


def estalagmite(c, x, yb, h=40, w=16, cor=None, seed=0, ponta_luz=None):
    p = K(c, cor, "pedra", "#5a4a60")
    c.L.paint(poly([(x - w / 2, yb), (x - w * 0.18, yb - h * 0.6), (x, yb - h), (x + w * 0.2, yb - h * 0.6), (x + w / 2, yb)]), p, ld=(-0.7, -0.5), tones=4, grain=0.5, seed=seed or int(x))


def estalactite(c, x, y0, h=40, w=16, cor=None, seed=0):
    p = K(c, cor, "pedra", "#5a4a60")
    c.L.paint(poly([(x - w / 2, y0), (x - w * 0.2, y0 + h * 0.6), (x, y0 + h), (x + w * 0.2, y0 + h * 0.6), (x + w / 2, y0)]), p, ld=(-0.7, -0.5), tones=4, grain=0.5, seed=seed or int(x))


def cachoeira(c, x, y0, y1, w=22, cor="#bfe8ff", espuma=True, cor2="#4a9ad0"):
    """Cortina de agua caindo (listras claras) com espuma na base (so arte; o brilho vivo vem de emissores)."""
    m = rect(x - w // 2, y0, x + w // 2, y1)
    c.L.paint_v(m, hexa(cor2), hexa(cor), y0=y0, y1=y1)
    rng = np.random.default_rng(int(x))
    for k in range(int(w / 3)):
        xx = x - w // 2 + 2 + k * 3
        c.L.fill(line([(xx, y0 + rng.integers(0, 30)), (xx, y1 - rng.integers(0, 20))], 1), (255, 255, 255))
    if espuma:
        for k in range(8):
            c.L.fill(ell(x + rng.uniform(-w * 0.7, w * 0.7), y1 + rng.uniform(-2, 3), rng.uniform(4, 9), 3), (240, 250, 255))
        c.L.glow(x, y1, w * 1.5, hexa(cor), 0.25)


def fonte_agua(c, x, yb=GY, r=34, pedra=None, agua="#7fd0ff"):
    st = K(c, pedra, "pedra_claro", "#9a9aa8")
    c.L.paint(ell(x, yb - 6, r, r * 0.3), st, ld=(-0.3, -1), tones=4, grain=0.3, seed=int(x))
    c.L.paint(ell(x, yb - 9, r - 4, r * 0.24), hexa(agua), ld=(0, -1), tones=3)
    c.L.paint(rect(x - 4, yb - 44, x + 4, yb - 8), st, ld=(-1, 0), tones=3)
    c.L.paint(ell(x, yb - 46, 14, 4), st, ld=(0, -1), tones=3)
    c.L.paint(ell(x, yb - 47, 11, 2.6), hexa(agua), ld=(0, -1), tones=3)
    c.L.fill(line([(x, yb - 50), (x - 10, yb - 24), (x - 18, yb - 12)], 1), (220, 245, 255))
    c.L.fill(line([(x, yb - 50), (x + 10, yb - 24), (x + 18, yb - 12)], 1), (220, 245, 255))
    c.L.glow(x, yb - 20, r, hexa(agua), 0.18)


# ------------------------------------------------------------------------------------------------ oficio / fogo
def bigorna(c, x, yb=GY, w=40, cor=None):
    mt = K(c, cor, "metal", "#4a4a58")
    c.L.paint(rect(x - 9, yb - 14, x + 9, yb), claro(mt, 0.8), ld=(-1, 0), tones=3)
    c.L.paint(poly([(x - w / 2, yb - 26), (x + w / 2 - 6, yb - 26), (x + w / 2 + 8, yb - 22), (x + w / 2 - 6, yb - 18), (x + 9, yb - 14), (x - 9, yb - 14), (x - w / 2 + 6, yb - 18)]), mt, ld=(-0.4, -1), tones=4)
    c.L.fill(line([(x - w / 2 + 2, yb - 26), (x + w / 2 - 8, yb - 26)], 1), claro(mt, 1.6))


def forja(c, x, yb=GY, w=90, h=80, pedra=None, brasa="#ff6a1c", chamine=True):
    """Forja de pedra com boca incandescente, chamine e fole."""
    st = K(c, pedra, "pedra", "#4a3a3a"); bc = hexa(brasa)
    c.L.paint(rect(x - w // 2, yb - h, x + w // 2, yb), st, ld=(-0.4, -0.9), tones=4, grain=0.45, seed=int(x))
    if chamine:
        c.L.paint(rect(x - w // 4, yb - h - 56, x + w // 4, yb - h), escuro(st, 0.85), ld=(-0.5, -0.5), tones=3, grain=0.4, seed=5)
    mouth = rect(x - w // 3, yb - h * 0.62, x + w // 3, yb - h * 0.12) | ell(x, yb - h * 0.62, w // 3, 12)
    c.L.paint_v(mouth, (255, 220, 120), tuple(v * 0.9 for v in bc), y0=int(yb - h * 0.75), y1=int(yb - h * 0.1))
    c.L.fill(rect(x - w // 3, yb - h * 0.14, x + w // 3, yb - h * 0.1), (255, 160, 60))
    c.L.glow(x, yb - h * 0.4, w * 1.0, bc, 0.9)
    c.L.paint(rect(x - w // 2 - 4, yb - h * 0.08, x + w // 2 + 4, yb), claro(st, 1.1), ld=(0, -1), tones=3)
    c.luz(x, yb - h * 0.4, w * 0.9, bc, 0.75, "BRASA")
    c.fonte(x, yb - h * 0.4, bc, 0.95, w * 6.5, prof=40, tremor=0.9)


def caldeirao(c, x, yb=GY, r=26, cor=None, liquido="#7ad040", fogo=True, forca=0.55):
    mt = K(c, cor, "metal", "#2a2a32")
    if fogo:
        c.L.glow(x, yb - 2, r * 1.4, hx("#ff7a30"), 0.6)
        for ang, off in ((-0.3, -9), (0.3, 9)):
            c.L.paint(line([(x + off - 10, yb - 3), (x + off + 10, yb + 2)], 4), (74, 50, 32), ld=(0, -1), tones=3)
        c.luz(x, yb - 6, r * 1.4, hx("#ff8a30"), 0.5, "BRASA")
    c.L.paint(ell(x, yb - r * 0.75, r, r * 0.8) & (pix.YY <= yb - 6), mt, ld=(-0.6, -0.7), tones=4)
    c.L.paint(ell(x, yb - r * 1.2, r * 0.85, 4), hexa(liquido), ld=(0, -1), tones=3)
    c.L.fill(rect(x - r, yb - r * 1.25, x - r + 4, yb - r * 1.1), mt); c.L.fill(rect(x + r - 4, yb - r * 1.25, x + r, yb - r * 1.1), mt)
    c.L.glow(x, yb - r * 1.3, r * 1.5, hexa(liquido), 0.45)
    c.luz(x, yb - r * 1.3, r * 1.9, hexa(liquido), forca, "PULSO")
    c.fonte(x, yb - r * 1.3, hexa(liquido), forca * 0.8, 220, prof=15, tremor=0.3)


# ------------------------------------------------------------------------------------------------ oriental
def torii(c, x, yb=GY, w=140, h=130, cor="#b02a2a", topo="#20202a", pilar_w=12):
    col = hexa(cor); tp = hexa(topo)
    for dx in (-w / 2 + pilar_w, w / 2 - pilar_w):
        c.L.paint(rect(x + dx - pilar_w / 2, yb - h, x + dx + pilar_w / 2, yb), col, ld=(-1, 0), tones=4)
        c.L.paint(rect(x + dx - pilar_w / 2 - 3, yb - 8, x + dx + pilar_w / 2 + 3, yb), tp, ld=(0, -1), tones=3)
    c.L.paint(poly([(x - w / 2 - 14, yb - h - 6), (x + w / 2 + 14, yb - h - 6), (x + w / 2 + 4, yb - h + 8), (x - w / 2 - 4, yb - h + 8)]), tp, ld=(0, -1), tones=3)
    c.L.paint(poly([(x - w / 2 - 6, yb - h + 8), (x + w / 2 + 6, yb - h + 8), (x + w / 2 + 6, yb - h + 20), (x - w / 2 - 6, yb - h + 20)]), col, ld=(0, -1), tones=4)
    c.L.paint(rect(x - w / 2 + 4, yb - h + 32, x + w / 2 - 4, yb - h + 42), col, ld=(0, -1), tones=3)
    c.L.fill(rect(x - 6, yb - h + 20, x + 6, yb - h + 32), tp)


def pagode(c, x, yb, w=90, andares=3, cor="#8a3a3a", telhado="#2a2a3a", detalhe="#e0c070", h_and=36, luz_jan="#ffcf80", seed=0):
    """Torre/pagode em andares com beirais curvos (cenario longe/fundo ou palco)."""
    col = hexa(cor); tl = hexa(telhado)
    y = yb
    for i in range(andares):
        ww = w * (1 - 0.18 * i); hh = h_and
        c.L.paint(rect(x - ww / 2 + 4, y - hh, x + ww / 2 - 4, y), col, ld=(-0.6, -0.4), tones=4, grain=0.2, seed=i + int(x))
        for k in range(3):
            jx = x - ww / 2 + 10 + k * (ww - 20) / 2.2
            c.L.fill(rect(int(jx), int(y - hh * 0.7), int(jx) + 5, int(y - hh * 0.3)), hexa(luz_jan))
            c.L.glow(jx + 2, y - hh * 0.5, 9, hexa(luz_jan), 0.25)
        roof = poly([(x - ww / 2 - 14, y - hh + 6), (x - ww / 2 + 6, y - hh - 2), (x + ww / 2 - 6, y - hh - 2), (x + ww / 2 + 14, y - hh + 6), (x + ww / 2 + 2, y - hh - 10), (x - ww / 2 - 2, y - hh - 10)])
        c.L.paint(roof, tl, ld=(-0.3, -1), tones=4)
        c.L.fill(line([(x - ww / 2 - 14, y - hh + 6), (x + ww / 2 + 14, y - hh + 6)], 1), hexa(detalhe))
        y -= hh + 8
    c.L.fill(rect(x - 1, y - 18, x + 1, y + 6), hexa(detalhe))
    c.L.fill(ell(x, y - 20, 3, 4), hexa(detalhe))


def ponte_arco(c, x0, x1, yb, h=22, cor="#8a3a3a", corrimao=True, tabua="#5a3c2c"):
    cx = (x0 + x1) / 2; w = (x1 - x0) / 2
    deck = poly([(x0, yb)] + [(cx + (i / 14 - 0.5) * 2 * w, yb - h * (1 - ((i / 14 - 0.5) * 2) ** 2)) for i in range(15)] + [(x1, yb), (x1, yb + 6)] + [(cx + (0.5 - i / 14) * 2 * w, yb + 6 - h * (1 - ((0.5 - i / 14) * 2) ** 2)) for i in range(15)] + [(x0, yb + 6)])
    c.L.paint(deck, hexa(tabua), ld=(0, -1), tones=3, grain=0.3, seed=3)
    if corrimao:
        for i in range(0, 15, 2):
            px = cx + (i / 14 - 0.5) * 2 * w; py = yb - h * (1 - ((i / 14 - 0.5) * 2) ** 2)
            c.L.paint(rect(px - 1, py - 14, px + 1, py), hexa(cor), ld=(-1, 0), tones=3)
        pts = [(cx + (i / 14 - 0.5) * 2 * w, yb - 14 - h * (1 - ((i / 14 - 0.5) * 2) ** 2)) for i in range(15)]
        c.L.fill(line(pts, 2), hexa(cor))


def carpa_koi(c, x, y, cor="#ff7a3a", dir=1):
    c.L.fill(ell(x, y, 8, 3), hexa(cor))
    c.L.fill(poly([(x - 8 * dir, y), (x - 13 * dir, y - 3), (x - 13 * dir, y + 3)]), hexa(cor))


def sino_templo(c, x, y, r=14, cor="#c89a3a"):
    c.L.paint(poly([(x - r * 0.6, y - r), (x + r * 0.6, y - r), (x + r, y + r * 0.2), (x - r, y + r * 0.2)]), hexa(cor), ld=(-0.6, -0.7), tones=4)
    c.L.fill(rect(x - r * 0.1, y - r - 8, x + r * 0.1, y - r), hexa(cor))
    c.L.fill(ell(x, y + r * 0.5, 3, 3), hexa(cor))


# ------------------------------------------------------------------------------------------------ celeste / cosmico
def nuvem_prop(c, x, y, rw=60, cor="#ffffff", sombra="#b8c0e8", rh=None):
    rh = rh or rw * 0.3
    m = ell(x, y, rw, rh * 0.6) | ell(x - rw * 0.4, y - rh * 0.3, rw * 0.5, rh * 0.8) | ell(x + rw * 0.2, y - rh * 0.5, rw * 0.5, rh) | ell(x + rw * 0.6, y - rh * 0.1, rw * 0.35, rh * 0.6)
    c.L.paint(m, hexa(cor), ld=(0.2, -1), tones=5, grain=0.2, seed=int(x))
    c.L.shade_add(m & (pix.YY > y), hexa(sombra), 0.35)


def estrela_chao(c, x, y, r=4, cor="#fff2a0", glow=0.7):
    pts = []
    for k in range(8):
        a = -math.pi / 2 + k * math.pi / 4; rr = r if k % 2 == 0 else r * 0.35
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    c.L.fill(poly(pts), hexa(cor)); c.L.glow(x, y, r * 4, hexa(cor), glow)


def cometa(c, x, y, comp=60, cor="#9fe8ff", ang=-0.5):
    for k in range(18):
        t = k / 18
        px = x - math.cos(ang) * comp * t; py = y - math.sin(ang) * comp * t
        c.L.glow(px, py, 6 * (1 - t) + 1.5, hexa(cor), 0.5 * (1 - t))
    c.L.fill(ell(x, y, 3, 3), (255, 255, 255)); c.L.glow(x, y, 10, hexa(cor), 0.8)


def anel_estelar(c, x, y, rx, ry, cor="#8a6aff", espessura=2, brilho=0.3, arco=None):
    ring = ell(x, y, rx, ry) & ~ell(x, y, rx - espessura, ry - espessura * 0.6)
    if arco == "frente":
        ring &= (pix.YY >= y)
    elif arco == "tras":
        ring &= (pix.YY < y)
    c.L.fill(ring, hexa(cor)); c.L.glow(x, y, rx, hexa(cor), brilho, ry=ry * 1.5)


def telhado_pedra_flutuante(c, x, y, w=120, h=40, topo="#6aa050", cor=None, raizes=True, seed=0):
    """Ilha/rocha flutuante com topo de grama (plataforma, no palco ou no fundo)."""
    st = K(c, cor, "pedra", "#5a4a68")
    rng = np.random.default_rng(seed or int(x))
    pts = [(x - w / 2, y)]
    for i in range(1, 9):
        u = i / 9
        pts.append((x - w / 2 + w * u, y + h * (1 - abs(2 * u - 1)) ** 1.1 * rng.uniform(0.8, 1.15)))
    pts.append((x + w / 2, y))
    c.L.paint(poly(pts), st, ld=(0.7, -0.6), tones=4, grain=0.5, seed=int(x))
    c.L.fill(rect(x - w / 2, y - 4, x + w / 2, y), hexa(topo))
    if raizes:
        for k in range(4):
            rx = x - w * 0.3 + k * w * 0.2
            c.L.fill(line([(rx, y + 10), (rx + rng.uniform(-3, 3), y + h * 0.9 + rng.uniform(0, 14))], 1), escuro(st, 0.6))


# ------------------------------------------------------------------------------------------------ lareira / lustre
def lareira(c, x, yb, w=170, h=150, cor_luz="#ff8030", pedra=None, tipo="BRASA", forca=0.9, boca=0.62, prof=85):
    """Lareira de pedra na parede (fundo): moldura, boca escura, chama assada, luz viva (tipo: BRASA | CHAMA | CHAMA_COR)."""
    st = K(c, pedra, "pedra_claro", "#6a6a78"); lc = hexa(cor_luz)
    top = yb - h
    c.L.paint(rect(x - w / 2, top, x + w / 2, yb), st, ld=(-0.4, -0.9), tones=4, grain=0.35, seed=int(x))
    c.L.paint(rect(x - w / 2 - 8, top - 8, x + w / 2 + 8, top + 6), claro(st, 1.15), ld=(0, -1), tones=3)
    bw = w * boca / 2
    mouth = rect(x - bw, top + h * 0.32, x + bw, yb) | ell(x, top + h * 0.32, bw, h * 0.14)
    c.L.paint_v(mouth, escuro(lc, 0.35), escuro(lc, 0.12), y0=int(top), y1=int(yb))
    n = 9
    for i in range(n):
        fx = x - bw + 6 + (2 * bw - 12) * i / (n - 1)
        fh = h * (0.28 + 0.12 * ((i * 7) % 3) / 2)
        c.L.fill(poly([(fx - 7, yb - 4), (fx, yb - fh), (fx + 7, yb - 4)]) & mouth, lc)
        c.L.fill(poly([(fx - 3, yb - 4), (fx, yb - fh * 0.62), (fx + 3, yb - 4)]) & mouth, claro(lc, 1.5))
    c.L.fill(rect(x - bw + 4, yb - 9, x + bw - 4, yb - 3) & mouth, claro(lc, 1.2))
    for i in range(4):
        c.L.paint(line([(x - bw + 14 + i * 24, yb - 6), (x - bw + 34 + i * 24, yb - 12)], 4), hexa("#3a2418"), ld=(0, -1), tones=3)
    c.L.glow(x, yb - h * 0.22, w * 0.8, lc, 0.28, ry=h * 0.5)
    c.luz(x, yb - h * 0.34, w * 0.95, lc, forca * 0.6, tipo)
    c.fonte(x, yb - h * 0.34, lc, forca, w * 3.2, prof=prof, tremor=1.0)


def lustre(c, x, y, r=34, cor="#c89a3a", chama="#ffd070", n=5, corrente_alt=0, luz_tipo="CHAMA", forca=0.3):
    if corrente_alt:
        c.L.fill(rect(int(x), int(y - corrente_alt), int(x), int(y)), (40, 36, 50))
    c.L.paint(ell(x, y, r, 6), hexa(cor), ld=(0, -1), tones=3)
    for k in range(n):
        px = x - r + 2 * r * (k + 0.5) / n
        c.L.fill(rect(int(px) - 1, int(y - 10), int(px) + 1, int(y - 3)), (240, 234, 220))
        c.L.fill(poly([(px, y - 17), (px + 2, y - 12), (px, y - 9), (px - 2, y - 12)]), hexa(chama))
        c.L.glow(px, y - 13, 16, hexa(chama), 0.5)
        if luz_tipo:
            c.luz(px, y - 13, 20, hexa(chama), forca, luz_tipo)


def candelabro(c, x, yb=GY, h=60, arms=3, ouro=None, forca=0.35):
    """Candelabro de piso/mesa (props.candelabra) + luzes de vela vivas."""
    candelabra(c.L, x, yb, h, arms, "#%02x%02x%02x" % tuple(int(v) for v in K(c, ouro, "ouro", "#c89a3a")))
    for i in range(arms):
        t = (i - (arms - 1) / 2)
        c.luz(int(x + t * 9), yb - h + abs(int(t * 4)) - 8, 26, hx("#ffa850"), forca, "CHAMA")
    c.fonte(x, yb - h, hx("#ffa850"), 0.45, 220, prof=40, tremor=0.7)
