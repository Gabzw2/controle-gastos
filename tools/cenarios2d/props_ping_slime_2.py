"""Rodada de capricho (pinguim_* / slime_*): helpers de DETALHE (parede, objetos pequenos de historia, pisos com desgaste,
molduras de primeiro plano, tapetes tematicos).  Convencao do kit: f(c, x, yb|y, ..., cor=None); cores via hexa()."""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import hexa, GY
from props_base import claro, escuro


def _h(c):
    return hexa(c)


def _rng(seed):
    return np.random.default_rng(abs(int(seed)) % (2 ** 31))


# ------------------------------------------------------------------------------------------------ objetos pequenos
def caneca(c, x, y, cor="#d8503a", vapor=False):
    L = c.L
    L.paint(rect(x - 4, y - 8, x + 4, y), _h(cor), ld=(-0.6, -0.5), tones=3)
    L.fill(line([(x + 5, y - 6), (x + 8, y - 5), (x + 8, y - 2), (x + 5, y - 2)], 1), escuro(_h(cor), 0.6))
    L.fill(rect(x - 3, y - 8, x + 3, y - 7), (60, 36, 24))


def papeis(c, x, y, n=3, cor="#efe6cc", seed=1):
    rng = _rng(seed)
    for i in range(n):
        dx = rng.uniform(-6, 6); dy = -i * 2
        L = c.L
        L.paint(rect(x + dx - 9, y + dy - 2, x + dx + 9, y + dy), claro(_h(cor), 1.0 - 0.04 * i), ld=(-0.2, -1), tones=2)
        L.fill(line([(x + dx - 6, y + dy - 1), (x + dx + 5, y + dy - 1)], 1), (150, 140, 120))


def vaso_planta(c, x, yb, h=40, vaso="#b0623a", folha="#3a9a4a", tipo="folhas", seed=1):
    L = c.L
    rng = _rng(seed)
    L.paint(poly([(x - h * 0.28, yb - h * 0.42), (x + h * 0.28, yb - h * 0.42), (x + h * 0.2, yb), (x - h * 0.2, yb)]), _h(vaso), ld=(-0.6, -0.6), tones=4, grain=0.2, seed=int(x))
    L.fill(rect(x - h * 0.3, yb - h * 0.46, x + h * 0.3, yb - h * 0.4), claro(_h(vaso), 1.15))
    f = _h(folha)
    if tipo == "folhas":
        for i in range(9):
            a = -math.pi / 2 + (i - 4) * 0.28 + rng.uniform(-0.08, 0.08)
            ln = h * rng.uniform(0.55, 0.95)
            tip = (x + math.cos(a) * ln, yb - h * 0.42 + math.sin(a) * ln)
            mid = (x + math.cos(a) * ln * 0.5 + (4 if i % 2 else -4), yb - h * 0.42 + math.sin(a) * ln * 0.5)
            L.paint(poly([(x - 2, yb - h * 0.42), mid, tip, (x + 2, yb - h * 0.42)]), claro(f, 0.85 + 0.05 * (i % 3)), ld=(-0.4, -0.8), tones=3)
    elif tipo == "cacto":
        L.paint(rrect(x - h * 0.14, yb - h * 0.95, x + h * 0.14, yb - h * 0.4, 6), f, ld=(-0.6, -0.4), tones=4)
        L.paint(rrect(x + h * 0.1, yb - h * 0.75, x + h * 0.32, yb - h * 0.62, 4), f, ld=(-0.6, -0.4), tones=3)
        L.paint(rrect(x + h * 0.22, yb - h * 0.85, x + h * 0.34, yb - h * 0.62, 4), f, ld=(-0.6, -0.4), tones=3)
        L.fill(ell(x, yb - h * 0.97, 3, 2), _h("#ff7ab0"))
    elif tipo == "flor":
        for i in range(3):
            fx = x + (i - 1) * h * 0.2
            L.fill(line([(fx, yb - h * 0.42), (fx + (i - 1) * 2, yb - h * 0.85)], 1), f)
            L.fill(ell(fx + (i - 1) * 2, yb - h * 0.88, 4, 4), _h("#ff8ab8" if i != 1 else "#ffe05a"))


def peixe_balde(c, x, yb, h=22, cor="#9a6a3a"):
    L = c.L
    L.paint(poly([(x - h * 0.5, yb - h), (x + h * 0.5, yb - h), (x + h * 0.4, yb), (x - h * 0.4, yb)]), _h(cor), ld=(-0.6, -0.6), tones=4, grain=0.2, seed=int(x))
    L.fill(rect(x - h * 0.52, yb - h - 1, x + h * 0.52, yb - h + 2), claro(_h(cor), 1.2))
    for k, col in enumerate(("#9ac0e0", "#e8a090")):
        px = x - 4 + k * 8
        L.paint(ell(px, yb - h - 3, 5, 3), _h(col), ld=(-0.5, -0.7), tones=3)
        L.fill(poly([(px + 4, yb - h - 3), (px + 8, yb - h - 6), (px + 8, yb - h)]), _h(col))


def pegadas(c, x0, x1, y, cor="#8aaed6", n=14, seed=1, tam=3.0):
    """Pegadas de pinguim (patas espalmadas) em zigue-zague na neve."""
    rng = _rng(seed)
    L = c.L
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1) + rng.uniform(-3, 3)
        yy = y + (5 if i % 2 else -5) + rng.uniform(-2, 2)
        L.shade_add(ell(x, yy, tam, tam * 0.55), _h(cor), 0.55)
        for dx in (-tam * 0.9, 0, tam * 0.9):
            L.shade_add(ell(x + dx, yy - tam * 0.7, 1.1, 1.1), _h(cor), 0.5)


def moedas_soltas(c, x0, x1, y, n=8, seed=1, cor="#e8b83a"):
    rng = _rng(seed)
    L = c.L
    for i in range(n):
        x = rng.uniform(x0, x1); yy = y + rng.uniform(-6, 8)
        L.paint(ell(x, yy, 4, 2), _h(cor), ld=(-0.5, -0.8), tones=3)
        L.fill(ell(x - 1, yy - 1, 1, 0.5), claro(_h(cor), 1.4))


def livro_solto(c, x, y, cor="#b04a3a", w=16, ang=0):
    L = c.L
    L.paint(rect(x - w / 2, y - 4, x + w / 2, y), _h(cor), ld=(-0.4, -0.9), tones=3)
    L.fill(rect(x - w / 2 + 1, y - 3, x + w / 2 - 1, y - 2), (240, 230, 200))


def ferramenta(c, x, y, tipo="chave", cor="#9aa4b4", h=26):
    """Ferramenta pendurada (chave inglesa, martelo, serra, pa) para pegboard/parede."""
    L = c.L
    cc = _h(cor)
    cab = (110, 76, 48)
    if tipo == "martelo":
        L.fill(rect(x - 1, y, x + 1, y + h), cab); L.paint(rect(x - 6, y - 4, x + 6, y + 2), cc, ld=(-0.5, -0.8), tones=3)
    elif tipo == "chave":
        L.fill(line([(x, y + h), (x, y + 4)], 3), cc); L.fill(ell(x, y + 2, 5, 5), cc); L.cut(rect(x - 2, y - 4, x + 2, y))
    elif tipo == "serra":
        L.fill(poly([(x - 8, y + 2), (x + 8, y + 2), (x - 6, y + h)]), cc); L.fill(rect(x - 9, y - 2, x - 5, y + 6), cab)
    elif tipo == "pa":
        L.fill(rect(x - 1, y, x + 1, y + h * 0.7), cab); L.paint(poly([(x - 5, y + h * 0.7), (x + 5, y + h * 0.7), (x, y + h)]), cc, ld=(-0.5, -0.8), tones=3)
    elif tipo == "alicate":
        L.fill(line([(x - 3, y + h), (x, y + 8), (x + 3, y + h)], 2), (180, 60, 50)); L.fill(ell(x, y + 6, 4, 5), cc)


def pegboard(c, x0, y0, x1, y1, cor="#6a5a48", tools=("martelo", "chave", "serra", "pa", "alicate"), seed=1):
    L = c.L
    L.paint(rect(x0, y0, x1, y1), _h(cor), ld=(-0.2, -1), tones=3, grain=0.3, seed=seed)
    for xx in range(int(x0) + 6, int(x1) - 3, 10):
        for yy in range(int(y0) + 6, int(y1) - 3, 10):
            L.fill(rect(xx, yy, xx, yy), escuro(_h(cor), 0.5))
    L.fill(rect(x0 - 2, y0 - 2, x1 + 2, y0), escuro(_h(cor), 0.5)); L.fill(rect(x0 - 2, y1, x1 + 2, y1 + 2), escuro(_h(cor), 0.5))
    n = len(tools)
    for i, t in enumerate(tools):
        ferramenta(c, x0 + 10 + (x1 - x0 - 20) * (i + 0.5) / n, y0 + 10, t, h=int((y1 - y0) * 0.55))


def prateleira(c, x, y, w=90, itens=("#c04a3a", "#3a7ac0", "#e8c050", "#58a050"), madeira="#6a4a30", seed=1, tipo="mix"):
    """Tabua com mensolas e objetos pequenos (frascos, livros, vasos, caixas)."""
    L = c.L
    rng = _rng(seed)
    px = x + 4
    i = 0
    while px < x + w - 8:
        col = _h(itens[i % len(itens)])
        k = (i + int(rng.integers(0, 3))) % 3 if tipo == "mix" else {"livros": 0, "frascos": 1, "caixas": 2}.get(tipo, 0)
        if k == 0:
            hh = rng.uniform(14, 22); ww = rng.uniform(5, 8)
            L.paint(rect(px, y - hh, px + ww, y), col, ld=(-0.5, -0.8), tones=3)
            L.fill(rect(px + 1, y - hh + 3, px + ww - 1, y - hh + 4), claro(col, 1.3))
        elif k == 1:
            hh = rng.uniform(12, 18); ww = rng.uniform(7, 10)
            L.paint(ell(px + ww / 2, y - hh * 0.4, ww / 2, hh * 0.4), col, ld=(-0.5, -0.8), tones=3)
            L.fill(rect(px + ww / 2 - 1.5, y - hh, px + ww / 2 + 1.5, y - hh * 0.6), claro(col, 1.2))
            L.glow(px + ww / 2, y - hh * 0.4, 8, col, 0.12)
        else:
            hh = rng.uniform(9, 14); ww = rng.uniform(10, 14)
            L.paint(rect(px, y - hh, px + ww, y), col, ld=(-0.4, -0.9), tones=3)
            L.fill(rect(px + 1, y - hh + 2, px + ww - 1, y - hh + 2), claro(col, 1.3))
        px += ww + rng.uniform(2, 5); i += 1
    L.paint(rect(x, y, x + w, y + 4), _h(madeira), ld=(0, -1), tones=3, grain=0.2, seed=seed)
    for bx in (x + 6, x + w - 8):
        L.fill(poly([(bx, y + 4), (bx + 3, y + 4), (bx, y + 11)]), escuro(_h(madeira), 0.6))


def estante_cubos(c, x0, y0, x1, y1, cor="#6a4a30", linhas=3, cols=4, itens=("#c04a3a", "#3a7ac0", "#e8c050", "#58a050", "#a06ad0"), seed=1, fundo_="#2a1c14"):
    """Estante de nichos (cubbies) com objetinhos coloridos dentro."""
    L = c.L
    rng = _rng(seed)
    L.paint(rect(x0, y0, x1, y1), _h(cor), ld=(-0.3, -0.9), tones=4, grain=0.25, seed=seed)
    cw = (x1 - x0) / cols; ch = (y1 - y0) / linhas
    for r in range(linhas):
        for q in range(cols):
            ax = x0 + q * cw + 3; ay = y0 + r * ch + 3; bx = ax + cw - 6; by = ay + ch - 6
            L.paint(rect(ax, ay, bx, by), _h(fundo_), ld=(0.2, 1), tones=3)
            k = int(rng.integers(0, 4))
            col = _h(itens[int(rng.integers(0, len(itens)))])
            if k == 0:
                for j in range(int((bx - ax) // 6)):
                    hh = rng.uniform(0.45, 0.8) * (by - ay)
                    L.paint(rect(ax + 2 + j * 6, by - hh, ax + 6 + j * 6, by), _h(itens[(j + q + r) % len(itens)]), ld=(-0.5, -0.8), tones=3)
            elif k == 1:
                L.paint(ell((ax + bx) / 2, by - 8, 7, 8), col, ld=(-0.5, -0.8), tones=3)
            elif k == 2:
                L.paint(rect(ax + 4, by - 12, bx - 4, by), col, ld=(-0.4, -0.9), tones=3)
            # k==3 vazio
    L.fill(rect(x0 - 2, y0 - 3, x1 + 2, y0), claro(_h(cor), 1.2))


def quadro_arte(c, x, y, w=60, h=44, tipo="paisagem", moldura="#6a4a30", cores=("#8ac4ec", "#e8f4ff", "#6a8ab0"), seed=1):
    """Quadro emoldurado. tipo: paisagem | retrato | abstrato | estrelas | peixe | sol."""
    L = c.L
    rng = _rng(seed)
    mc = _h(moldura)
    L.paint(rect(x, y, x + w, y + h), mc, ld=(-0.4, -0.9), tones=4, grain=0.2, seed=seed)
    ix0, iy0, ix1, iy1 = x + 4, y + 4, x + w - 4, y + h - 4
    inner = rect(ix0, iy0, ix1, iy1)
    L.paint_v(inner, _h(cores[0]), _h(cores[1]), y0=iy0, y1=iy1)
    if tipo == "paisagem":
        L.fill(poly([(ix0, iy1), (ix0 + w * 0.3, iy0 + h * 0.3), (ix0 + w * 0.55, iy1)]) & inner, _h(cores[2]))
        L.fill(poly([(ix0 + w * 0.35, iy1), (ix0 + w * 0.65, iy0 + h * 0.2), (ix1, iy1)]) & inner, escuro(_h(cores[2]), 0.8))
        L.fill(ell(ix1 - 9, iy0 + 8, 4, 4) & inner, (255, 240, 180))
    elif tipo == "retrato":
        L.fill(ell((ix0 + ix1) / 2, (iy0 + iy1) / 2 - 2, (ix1 - ix0) * 0.28, (iy1 - iy0) * 0.34) & inner, _h(cores[2]))
        L.fill(ell((ix0 + ix1) / 2, iy1 + 2, (ix1 - ix0) * 0.4, (iy1 - iy0) * 0.28) & inner, escuro(_h(cores[2]), 0.7))
    elif tipo == "abstrato":
        for _ in range(5):
            bx = rng.uniform(ix0, ix1 - 8); by = rng.uniform(iy0, iy1 - 8)
            L.fill(rect(bx, by, bx + rng.uniform(6, 16), by + rng.uniform(6, 14)) & inner, _h(cores[int(rng.integers(0, len(cores)))]))
    elif tipo == "estrelas":
        for _ in range(9):
            L.fill(ell(rng.uniform(ix0, ix1), rng.uniform(iy0, iy1), 1, 1) & inner, (255, 250, 200))
        L.fill(ell(ix1 - 10, iy0 + 9, 5, 5) & inner, _h(cores[2]))
    elif tipo == "peixe":
        L.fill(ell((ix0 + ix1) / 2, (iy0 + iy1) / 2, (ix1 - ix0) * 0.3, (iy1 - iy0) * 0.22) & inner, _h(cores[2]))
        L.fill(poly([((ix0 + ix1) / 2 + (ix1 - ix0) * 0.28, (iy0 + iy1) / 2), ((ix0 + ix1) / 2 + (ix1 - ix0) * 0.42, iy0 + 6), ((ix0 + ix1) / 2 + (ix1 - ix0) * 0.42, iy1 - 6)]) & inner, _h(cores[2]))
    elif tipo == "sol":
        L.fill(ell((ix0 + ix1) / 2, iy1 - 4, (ix1 - ix0) * 0.3, (iy1 - iy0) * 0.45) & inner, (255, 210, 90))
        L.fill(rect(ix0, iy1 - 8, ix1, iy1) & inner, _h(cores[2]))


def relogio_parede(c, x, y, r=12, cor="#e8dcc0", aro="#6a4a30"):
    L = c.L
    L.paint(ell(x, y, r + 2, r + 2), _h(aro), ld=(-0.5, -0.8), tones=3)
    L.fill(ell(x, y, r, r), _h(cor))
    for k in range(12):
        a = k / 12 * 6.283
        L.fill(rect(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8, x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8), (60, 40, 30))
    L.fill(line([(x, y), (x, y - r * 0.6)], 1), (50, 30, 20)); L.fill(line([(x, y), (x + r * 0.45, y + r * 0.1)], 1), (50, 30, 20))


def bandeirola(c, x0, x1, y, caida=14, cores=("#e84a4a", "#ffd04a", "#4ac8ff", "#58d870", "#ff8ac8"), n=14, corda="#4a3a30"):
    L = c.L
    pts = [(x0 + (x1 - x0) * t, y + math.sin(t * math.pi) * caida) for t in np.linspace(0, 1, 40)]
    L.fill(line(pts, 1), _h(corda))
    for i in range(n):
        t = (i + 0.5) / n
        px = x0 + (x1 - x0) * t; py = y + math.sin(t * math.pi) * caida
        L.fill(poly([(px - 5, py), (px + 5, py), (px, py + 11)]), _h(cores[i % len(cores)]))


def luzinhas(c, x0, x1, y, caida=14, cores=("#ffd890", "#ffb870", "#fff0c0"), n=16, forca=0.14):
    """Fio de luzinhas (lampadas pequenas) com brilho assado + luz viva espacada."""
    L = c.L
    pts = [(x0 + (x1 - x0) * t, y + math.sin(t * math.pi) * caida) for t in np.linspace(0, 1, 40)]
    L.fill(line(pts, 1), (40, 34, 30))
    for i in range(n):
        t = (i + 0.5) / n
        px = x0 + (x1 - x0) * t; py = y + math.sin(t * math.pi) * caida + 3
        col = _h(cores[i % len(cores)])
        L.fill(ell(px, py, 2, 3), col); L.glow(px, py, 9, col, 0.5)
        if i % 5 == 2:
            c.luz(px, py, 34, col, forca, "PULSO")


def cabides(c, x, y, n=4, w=16, cores=("#c04a3a", "#3a7ac0", "#e8c050", "#58a050"), madeira="#6a4a30"):
    """Tabua com ganchos e casacos/gorros pendurados."""
    L = c.L
    L.paint(rect(x, y, x + n * w, y + 4), _h(madeira), ld=(0, -1), tones=3)
    for i in range(n):
        gx = x + w * (i + 0.5)
        L.fill(line([(gx, y + 4), (gx, y + 8)], 2), (190, 170, 120))
        col = _h(cores[i % len(cores)])
        if i % 2 == 0:
            L.paint(poly([(gx - 7, y + 8), (gx + 7, y + 8), (gx + 9, y + 38), (gx - 9, y + 38)]), col, ld=(-0.6, -0.6), tones=4, grain=0.2, seed=i)
            L.fill(rect(gx - 1, y + 10, gx, y + 36), claro(col, 1.3))
        else:
            L.paint(ell(gx, y + 14, 7, 7), col, ld=(-0.6, -0.6), tones=3)
            L.fill(ell(gx, y + 7, 2, 2), (250, 250, 250))


def corda_roupa(c, x0, x1, y, itens=("#e84a4a", "#3a7ac0", "#ffd04a"), caida=8):
    L = c.L
    pts = [(x0 + (x1 - x0) * t, y + math.sin(t * math.pi) * caida) for t in np.linspace(0, 1, 30)]
    L.fill(line(pts, 1), (60, 50, 40))
    n = len(itens) * 2
    for i in range(n):
        t = (i + 0.5) / n
        px = x0 + (x1 - x0) * t; py = y + math.sin(t * math.pi) * caida
        col = _h(itens[i % len(itens)])
        L.paint(poly([(px - 6, py), (px + 6, py), (px + 5, py + 16), (px - 5, py + 16)]), col, ld=(-0.5, -0.6), tones=3)
        L.fill(rect(px - 1, py - 2, px + 1, py + 1), (230, 220, 180))


def vara_cabo(c, x, y0, y1, cor="#3a3a44", w=2, sag=14, n=2, seed=1):
    """Cabos pendurados caindo do teto (frente/fundo)."""
    rng = _rng(seed)
    for i in range(n):
        dx = rng.uniform(-8, 8)
        c.L.fill(line([(x, y0), (x + dx * 0.4, (y0 + y1) / 2), (x + dx, y1)], w), _h(cor))


def tapete_listras(c, y0, y1, x0, x1, cores=("#c04a3a", "#e8d8b0", "#3a6aa0", "#e8d8b0"), larg=14, franja="#e8d8b0", seed=1):
    """Tapete de listras verticais (tecido artesanal) com franjas e bainha."""
    L = c.L
    n = len(cores)
    for i, x in enumerate(range(int(x0), int(x1), larg)):
        L.paint(rect(x, y0, min(x + larg - 1, x1), y1), _h(cores[i % n]), ld=(0, -1), tones=3, grain=0.35, seed=seed + i)
    L.fill(rect(x0, y0, x1, y0 + 1), escuro(_h(cores[0]), 0.5)); L.fill(rect(x0, y1 - 1, x1, y1), escuro(_h(cores[0]), 0.5))
    for x in range(int(x0), int(x1), 3):
        L.fill(rect(x, y0 - 3, x, y0 - 1), _h(franja)); L.fill(rect(x, y1 + 1, x, y1 + 3), _h(franja))


def tapete_trancado(c, cx, cy, rx, ry, cores=("#c04a3a", "#e8d8b0", "#3a6aa0"), aneis=5, seed=1):
    """Tapete oval trancado (aneis concentricos)."""
    L = c.L
    for i in range(aneis):
        k = 1 - i / aneis
        L.paint(ell(cx, cy, rx * k, ry * k), _h(cores[i % len(cores)]), ld=(0, -1), tones=3, grain=0.4, seed=seed + i)
    L.shade_add(ell(cx, cy, rx, ry) & ~ell(cx, cy, rx - 3, ry - 1), (20, 14, 10), 0.35)


def tapete_xadrez(c, y0, y1, x0, x1, cores=("#d8e0ec", "#3a6aa0"), q=14, franja=None, seed=1):
    L = c.L
    L.paint(rect(x0, y0, x1, y1), _h(cores[0]), ld=(0, -1), tones=3, grain=0.2, seed=seed)
    for j, yy in enumerate(range(int(y0), int(y1), q)):
        for i, xx in enumerate(range(int(x0), int(x1), q)):
            if (i + j) % 2:
                L.fill(rect(xx, yy, min(xx + q - 1, x1), min(yy + q - 1, y1)), _h(cores[1]))
    L.fill(rect(x0, y0, x1, y0), escuro(_h(cores[1]), 0.6)); L.fill(rect(x0, y1, x1, y1), escuro(_h(cores[1]), 0.6))
    if franja:
        for x in range(int(x0), int(x1), 3):
            L.fill(rect(x, y0 - 2, x, y0 - 1), _h(franja)); L.fill(rect(x, y1 + 1, x, y1 + 2), _h(franja))


def tapete_borda_tema(c, y0, y1, x0, x1, base, borda, motivo, cor_m, passo=36, seed=1, franja=None):
    """Tapete com motivo tematico (nao losango): motivo = 'flocos' | 'ondas' | 'estrelas' | 'moedas' | 'engrenagens' | 'gotas' | 'coroas' | 'raios' | 'doces' | 'folhas'."""
    L = c.L
    L.paint(rect(x0, y0, x1, y1), _h(base), ld=(0, -1), tones=3, grain=0.3, seed=seed)
    L.fill(rect(x0, y0, x1, y0 + 2), _h(borda)); L.fill(rect(x0, y1 - 2, x1, y1), _h(borda))
    L.fill(rect(x0, y0 + 5, x1, y0 + 5), _h(cor_m)); L.fill(rect(x0, y1 - 6, x1, y1 - 6), _h(cor_m))
    cy = (y0 + y1) / 2
    rng = _rng(seed)
    for k, x in enumerate(range(int(x0) + 18, int(x1) - 10, passo)):
        m = _h(cor_m)
        if motivo == "flocos":
            for a in range(3):
                th = a * math.pi / 3
                L.fill(line([(x - 9 * math.cos(th), cy - 9 * math.sin(th)), (x + 9 * math.cos(th), cy + 9 * math.sin(th))], 1), m)
            L.fill(ell(x, cy, 2, 2), m)
        elif motivo == "ondas":
            pts = [(x - 12 + t, cy + math.sin(t / 4 + k) * 4) for t in range(0, 25, 2)]
            L.fill(line(pts, 2), m)
        elif motivo == "estrelas":
            pts = []
            for a in range(10):
                r_ = 9 if a % 2 == 0 else 4
                th = -math.pi / 2 + a * math.pi / 5
                pts.append((x + math.cos(th) * r_, cy + math.sin(th) * r_))
            L.fill(poly(pts), m)
        elif motivo == "moedas":
            L.fill(ell(x, cy, 9, 9), m); L.fill(ell(x, cy, 6, 6), escuro(m, 0.75)); L.fill(rect(x - 1, cy - 3, x + 1, cy + 3), m)
        elif motivo == "engrenagens":
            L.fill(ell(x, cy, 8, 8), m)
            for a in range(8):
                th = a * math.pi / 4
                L.fill(rect(x + math.cos(th) * 9 - 2, cy + math.sin(th) * 9 - 2, x + math.cos(th) * 9 + 2, cy + math.sin(th) * 9 + 2), m)
            L.fill(ell(x, cy, 3, 3), _h(base))
        elif motivo == "gotas":
            L.fill(poly([(x, cy - 10), (x + 7, cy + 3), (x, cy + 9), (x - 7, cy + 3)]), m); L.fill(ell(x, cy + 3, 6, 6), m)
        elif motivo == "coroas":
            L.fill(poly([(x - 10, cy + 6), (x - 10, cy - 6), (x - 5, cy), (x, cy - 9), (x + 5, cy), (x + 10, cy - 6), (x + 10, cy + 6)]), m)
        elif motivo == "raios":
            L.fill(poly([(x + 2, cy - 11), (x - 6, cy + 1), (x - 1, cy + 1), (x - 3, cy + 11), (x + 6, cy - 2), (x + 1, cy - 2)]), m)
        elif motivo == "doces":
            L.fill(ell(x, cy, 7, 7), m); L.fill(poly([(x - 7, cy), (x - 13, cy - 5), (x - 13, cy + 5)]), m); L.fill(poly([(x + 7, cy), (x + 13, cy - 5), (x + 13, cy + 5)]), m)
        elif motivo == "folhas":
            L.fill(poly([(x - 9, cy + 4), (x, cy - 9), (x + 9, cy + 4), (x, cy + 8)]), m); L.fill(line([(x - 6, cy + 5), (x + 6, cy - 4)], 1), escuro(m, 0.6))
    if franja:
        for x in range(int(x0), int(x1), 4):
            L.fill(rect(x, y0 - 4, x, y0 - 1), _h(franja)); L.fill(rect(x, y1 + 1, x, y1 + 4), _h(franja))


# ------------------------------------------------------------------------------------------------ pisos com desgaste
def desgaste_piso(c, cor="#000000", n=50, y0=350, y1=444, seed=1, k=0.22, riscos=True, rachaduras=3, manchas=None):
    """Riscos, manchas e rachaduras sobre o piso ja pintado (camada chao)."""
    L = c.L
    rng = _rng(seed)
    cc = _h(cor)
    if riscos:
        for _ in range(n):
            x = rng.uniform(0, pix.W); yy = rng.uniform(y0, y1); w = rng.uniform(6, 26)
            L.shade_add(line([(x, yy), (x + w, yy + rng.uniform(-1.5, 1.5))], 1) & (pix.YY >= 345), cc, k)
    for _ in range(rachaduras):
        x = rng.uniform(40, pix.W - 40); yy = rng.uniform(y0 + 4, y1 - 4)
        pts = [(x, yy)]
        for j in range(5):
            x += rng.uniform(5, 16); yy += rng.uniform(-6, 6)
            pts.append((x, min(max(yy, y0), y1)))
        L.shade_add(line(pts, 1) & (pix.YY >= 345), cc, 0.55)
    if manchas:
        for _ in range(8):
            x = rng.uniform(0, pix.W); yy = rng.uniform(y0, y1)
            L.shade_add(ell(x, yy, rng.uniform(10, 30), rng.uniform(3, 7)) & (pix.YY >= 345), _h(manchas), 0.22)


def friso(c, y0, y1, cor="#6a4a30", ornamento="#e8c050", passo=24, tipo="quadrado"):
    """Friso decorativo horizontal na parede (faixa com padrao), p/ quebrar parede vazia."""
    L = c.L
    L.paint(rect(0, y0, pix.W, y1), _h(cor), ld=(0, -1), tones=3, grain=0.2, seed=y0)
    L.fill(rect(0, y0, pix.W, y0), claro(_h(cor), 1.3)); L.fill(rect(0, y1, pix.W, y1), escuro(_h(cor), 0.5))
    cy = (y0 + y1) / 2
    for x in range(int(passo / 2), pix.W, passo):
        if tipo == "quadrado":
            L.fill(rect(x - 3, cy - 3, x + 3, cy + 3), _h(ornamento))
        elif tipo == "onda":
            L.fill(line([(x - 8, cy + 3), (x - 4, cy - 3), (x, cy + 3), (x + 4, cy - 3), (x + 8, cy + 3)], 1), _h(ornamento))
        elif tipo == "ponto":
            L.fill(ell(x, cy, 2, 2), _h(ornamento))
        elif tipo == "dente":
            L.fill(poly([(x - 5, y0 + 2), (x + 5, y0 + 2), (x, y1 - 2)]), _h(ornamento))


def lambri(c, y0=240, y1=345, cor="#6a4a30", linha="#3a2616", larg=40):
    """Lambri (meia-parede de madeira) para dar corpo a parede vazia."""
    L = c.L
    L.paint(rect(0, y0, pix.W, y1), _h(cor), ld=(0, -1), tones=4, grain=0.3, seed=y0)
    for x in range(0, pix.W, larg):
        L.shade_add(rect(x, y0 + 4, x, y1), _h(linha), 0.4)
        L.paint(rect(x + 6, y0 + 8, x + larg - 6, y1 - 8) & ~rect(x + 9, y0 + 11, x + larg - 9, y1 - 11), claro(_h(cor), 1.12), ld=(-0.5, -0.8), tones=2)
    L.paint(rect(0, y0 - 5, pix.W, y0 + 1), claro(_h(cor), 1.2), ld=(0, -1), tones=3)


def sombra_parede(c, y0=0, y1=345, k=0.35, cor=(10, 14, 30)):
    """Escurece topo e cantos da parede (profundidade/vinheta de sala)."""
    top = np.clip(1 - pix.YY / 120.0, 0, 1) ** 1.5
    side = np.clip(np.maximum(1 - pix.XX / 120.0, 1 - (pix.W - pix.XX) / 120.0), 0, 1) ** 1.6
    kk = np.clip((top * 0.8 + side * 0.7) * k, 0, 0.7)
    m = rect(0, y0, pix.W - 1, y1)
    c.L.shade_add(m, cor, kk)


# ------------------------------------------------------------------------------------------------ primeiro plano (frente, 1280)
def moldura_gelo(c, seed=1, neve="#c8dcf0", sombra="#5a7aa8", gelo_pend=True):
    """Moldura de primeiro plano polar: montes de neve nas laterais, pingentes de gelo no topo e cristais."""
    rng = _rng(seed)
    L = c.L
    for sgn, x0 in ((1, -10), (-1, 1290)):
        pts = [(x0, 330), (x0 + sgn * 70, 344), (x0 + sgn * 130, 392), (x0 + sgn * 150, 448), (x0, 448)]
        L.paint(poly(pts), _h(neve), ld=(0.5 * sgn, -1), tones=4, grain=0.25, seed=seed + 3)
        L.shade_add(poly(pts), _h(sombra), 0.25)
    if gelo_pend:
        for x in sorted(rng.uniform(0, 1280, 9)):
            h = rng.uniform(22, 62)
            L.paint(poly([(x - 8, 0), (x - 1, h), (x + 7, 0)]), _h("#cfe8ff"), ld=(-0.6, -0.7), tones=4)
    for x in (30, 1240):
        L.paint(poly([(x - 14, 448), (x - 4, 340), (x + 6, 448)]), _h("#b8e0ff"), ld=(-0.6, -0.7), tones=4)
        L.paint(poly([(x + 4, 448), (x + 14, 362), (x + 22, 448)]), _h("#8ac8f0"), ld=(-0.6, -0.7), tones=4)


def cortina_frente(c, cor="#8a2a3a", borda="#e8c050", larg=120, seed=1, altura=448, franja_h=36):
    """Cortinas pesadas nas laterais (frente): pregas, bando dourado e franja."""
    L = c.L
    for sgn, x0 in ((1, 0), (-1, 1280)):
        edge = lambda t: x0 + sgn * (larg * (1 - 0.55 * t))          # afunila para baixo
        pts = [(x0, 0), (x0 + sgn * larg, 0), (x0 + sgn * larg * 0.72, 200), (x0 + sgn * larg * 0.5, altura), (x0, altura)]
        L.paint(poly(pts), _h(cor), ld=(0.6 * sgn, -0.3), tones=4, grain=0.2, seed=seed)
        for k in range(1, 6):
            xx = x0 + sgn * larg * k / 6
            L.shade_add(line([(xx, 0), (xx - sgn * 20 * (k / 6), altura)], 2) & poly(pts), (0, 0, 0), 0.3)
        L.paint(rect(min(x0, x0 + sgn * larg), 0, max(x0, x0 + sgn * larg), 12), _h(borda), ld=(0, -1), tones=3)
        for t in range(0, int(larg * 0.9), 6):
            L.fill(rect(min(x0 + sgn * (t + 3), x0 + sgn * (t + 4)), altura - 14, max(x0 + sgn * (t + 3), x0 + sgn * (t + 4)), altura), _h(borda))


def pilar_frente(c, cor="#5a4a3a", larg=70, seed=1, topo=None):
    """Colunas escuras nas laterais da frente (salas)."""
    L = c.L
    for sgn, x0 in ((1, 0), (-1, 1280)):
        xa, xb = (x0, x0 + larg) if sgn > 0 else (x0 - larg, x0)
        L.paint(rect(xa, 0, xb, 448), _h(cor), ld=(0.6 * sgn, 0), tones=4, grain=0.25, seed=seed)
        L.shade_add(rect(xa, 0, xb, 448), (0, 0, 10), 0.35)
        L.paint(rect(xa - 4 * sgn, 0, xb + 4 * sgn, 16), claro(_h(cor), 1.15), ld=(0, -1), tones=3)
        for y in range(40, 448, 56):
            L.shade_add(rect(xa, y, xb, y + 1), (0, 0, 0), 0.4)


def folhagem_frente_(c, seed=1, folha="#2a6a3a", folha2="#4aa050", altura=300):
    """Folhagem tropical/jardim nas laterais (frente) com folhas largas."""
    rng = _rng(seed)
    L = c.L
    for sgn, x0 in ((1, -10), (-1, 1290)):
        for i in range(9):
            ang = rng.uniform(-0.2, 1.1)
            ln = rng.uniform(80, 170)
            bx = x0; by = 448 - rng.uniform(0, 160)
            tx = bx + sgn * math.cos(ang) * ln; ty = by - math.sin(ang) * ln * 0.9
            mx = (bx + tx) / 2; my = (by + ty) / 2 - 14
            wd = rng.uniform(14, 24)
            L.paint(poly([(bx, by), (mx, my - wd), (tx, ty), (mx, my + wd)]), _h(folha if i % 2 else folha2), ld=(-0.4, -0.8), tones=4, grain=0.2, seed=seed + i)
            L.shade_add(line([(bx, by), (mx, my), (tx, ty)], 1), (0, 20, 0), 0.35)



# ------------------------------------------------------------------------------------------------ polar
def pinguinhos(c, x0, x1, yb, n=8, esc=1.0, seed=1, cor="#1a2230", barriga="#f4f4f8", bico="#ff9a30"):
    """Pequenos pinguins (colonia) em pe, de costas ou de lado."""
    rng = _rng(seed)
    L = c.L
    for i in range(n):
        x = rng.uniform(x0, x1); s = esc * rng.uniform(0.8, 1.15); y = yb + rng.uniform(-4, 4)
        L.paint(ell(x, y - 9 * s, 5 * s, 9 * s), _h(cor), ld=(-0.6, -0.6), tones=3)
        if i % 3:
            L.fill(ell(x + (1 if i % 2 else -1) * s, y - 8 * s, 3 * s, 6.5 * s), _h(barriga))
        L.fill(ell(x, y - 17 * s, 3.4 * s, 3.2 * s), _h(cor))
        L.fill(rect(x + 2 * s, y - 17 * s, x + 4.5 * s, y - 16 * s), _h(bico))
        L.fill(rect(x - 3 * s, y - 1, x + 3 * s, y), _h(bico))


def monte_neve(c, x, yb, w=80, h=26, cor="#dce9f6", sombra="#7a9cc8", seed=1):
    """Monticulo de neve (plano intermediario) com sombra azulada."""
    L = c.L
    m = ell(x, yb, w / 2, h) & rect(x - w, yb - h - 2, x + w, yb + 1)
    L.paint(m, _h(cor), ld=(-0.6, -0.8), tones=4, grain=0.2, seed=seed)
    L.shade_add(m & (pix.YY > yb - h * 0.35), _h(sombra), 0.3)


def esqui_par(c, x, yb, h=64, cor="#d04a3a"):
    L = c.L
    for dx in (-3, 3):
        L.paint(line([(x + dx - 1, yb), (x + dx + 5, yb - h)], 3), _h(cor), ld=(-0.6, -0.4), tones=3)
    L.fill(line([(x - 12, yb - h * 0.55), (x + 18, yb - h * 0.55 - 3)], 1), (60, 50, 50))


def bandeira_polar(c, x, yb, h=90, cor="#d83a3a", mastro="#8a6a40"):
    L = c.L
    L.fill(rect(x - 1, yb - h, x + 1, yb), _h(mastro))
    L.paint(poly([(x + 1, yb - h), (x + 34, yb - h + 6), (x + 28, yb - h + 15), (x + 34, yb - h + 24), (x + 1, yb - h + 22)]), _h(cor), ld=(-0.4, -0.8), tones=3)
    L.fill(ell(x + 14, yb - h + 12, 4, 4), (255, 245, 220))
    monte_neve(c, x, yb + 1, 26, 6)


def caixa_suprimentos(c, x, yb, w=40, h=28, cor="#7a5a3a", faixa="#d8b050", seed=1):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), _h(cor), ld=(-0.5, -0.8), tones=4, grain=0.25, seed=seed)
    L.fill(rect(x - w / 2, yb - h * 0.55, x + w / 2, yb - h * 0.5), escuro(_h(cor), 0.55))
    L.fill(line([(x - w / 2 + 2, yb - h + 2), (x + w / 2 - 2, yb - 2)], 1), escuro(_h(cor), 0.7))
    L.fill(rect(x - 1, yb - h, x + 1, yb), _h(faixa))
    monte_neve(c, x - 2, yb - h + 2, w * 0.7, 5)


def radio_antigo(c, x, y, w=26, h=16, cor="#5a4a3a", luz="#ffd070"):
    L = c.L
    L.paint(rrect(x - w / 2, y - h, x + w / 2, y, 2), _h(cor), ld=(-0.5, -0.8), tones=3)
    L.fill(ell(x - w * 0.22, y - h * 0.5, 4, 4), (30, 24, 20)); L.fill(ell(x + w * 0.2, y - h * 0.5, 3, 3), _h(luz))
    L.fill(line([(x + w * 0.3, y - h), (x + w * 0.45, y - h - 14)], 1), (160, 160, 170))
    L.glow(x + w * 0.2, y - h * 0.5, 9, _h(luz), 0.4)


def termometro_parede(c, x, y, h=44, nivel=0.35):
    L = c.L
    L.paint(rrect(x - 4, y, x + 4, y + h, 3), (230, 226, 210), ld=(-0.5, -0.8), tones=2)
    L.fill(rect(x - 1, y + h * (1 - nivel), x + 1, y + h - 4), (220, 50, 50)); L.fill(ell(x, y + h - 3, 3, 3), (220, 50, 50))
    for k in range(5):
        L.fill(rect(x + 4, y + 4 + k * (h - 12) / 4, x + 7, y + 4 + k * (h - 12) / 4), (90, 80, 70))


def nicho_gelo(c, x, y, w=34, h=26, itens=("#ffb090", "#7ab0d8"), luz=None):
    """Nicho escavado na parede de gelo com objetinhos (e vela opcional)."""
    L = c.L
    hole = rect(x - w / 2, y - h * 0.55, x + w / 2, y) | ell(x, y - h * 0.55, w / 2, h * 0.45)
    L.paint(hole, _h("#7a9cc4"), ld=(0.3, 1), tones=3)
    L.shade_add(hole & (pix.YY < y - h * 0.4), (20, 40, 80), 0.35)
    L.fill(rect(x - w / 2 - 1, y, x + w / 2 + 1, y + 2), _h("#f0f8ff"))
    for k, col in enumerate(itens):
        L.paint(ell(x - w * 0.18 + k * w * 0.36, y - 5, 5, 4), _h(col), ld=(-0.5, -0.8), tones=3)
    if luz:
        L.fill(rect(x - 1, y - 12, x + 1, y - 7), (240, 230, 200)); L.fill(poly([(x, y - 17), (x + 2, y - 13), (x, y - 11), (x - 2, y - 13)]), _h(luz))
        c.ilumina(x, y - 13, 26, luz, 0.3, "CHAMA", prof=40, tremor=0.8, glow=0.5)


def luz_janela(c, x, y, cor="#fff0c8", raio=140, forca=0.45, solar=True):
    """Luz de janela/sol: LuzCenario viva + FonteLuz que tinge o mascote."""
    c.luz(x, y, raio, cor, forca * 0.6, "PULSO")
    c.fonte(x, y, cor, forca, raio * 4.5, prof=90, tremor=0.12, solar=solar)


def trilha_neve(c, y, x0, x1, larg=22, cor="#a8c4e0", seed=1):
    """Faixa de neve batida (trilha) com bordas, no chao."""
    L = c.L
    pts = [(x0 + (x1 - x0) * t, y + math.sin(t * 6 + seed) * 4) for t in np.linspace(0, 1, 30)]
    L.shade_add(line(pts, int(larg)) & (pix.YY >= 300), _h(cor), 0.35)
    L.shade_add(line(pts, int(larg * 0.4)) & (pix.YY >= 300), (255, 255, 255), 0.12)


# ------------------------------------------------------------------------------------------------ praia
def estrela_mar(c, x, y, r=6, cor="#ff7a5a"):
    pts = []
    for a in range(10):
        r_ = r if a % 2 == 0 else r * 0.45
        th = -math.pi / 2 + a * math.pi / 5
        pts.append((x + math.cos(th) * r_, y + math.sin(th) * r_ * 0.7))
    c.L.paint(poly(pts), _h(cor), ld=(-0.5, -0.8), tones=3)


def concha(c, x, y, r=5, cor="#f8d8d0"):
    L = c.L
    L.paint(ell(x, y, r, r * 0.8) & rect(x - r, y - r, x + r, y), _h(cor), ld=(-0.5, -0.8), tones=3)
    for k in (-0.5, 0, 0.5):
        L.shade_add(line([(x, y), (x + k * r, y - r * 0.8)], 1), (150, 100, 90), 0.4)


def castelo_areia(c, x, yb, w=64, cor="#e0c080"):
    L = c.L
    L.paint(rect(x - w / 2, yb - w * 0.3, x + w / 2, yb), _h(cor), ld=(-0.6, -0.7), tones=4, grain=0.3, seed=int(x))
    for dx in (-w / 2 + 6, w / 2 - 6):
        L.paint(rect(x + dx - 6, yb - w * 0.55, x + dx + 6, yb), claro(_h(cor), 1.05), ld=(-0.6, -0.7), tones=4)
        for k in (-4, 0, 4):
            L.fill(rect(x + dx + k - 1, yb - w * 0.62, x + dx + k + 1, yb - w * 0.55), _h(cor))
    L.paint(rect(x - 7, yb - w * 0.5, x + 7, yb - w * 0.3), claro(_h(cor), 1.08), ld=(-0.6, -0.7), tones=3)
    L.fill(rect(x - 2, yb - w * 0.4, x + 2, yb - w * 0.3), (110, 80, 50))
    L.fill(rect(x, yb - w * 0.75, x, yb - w * 0.5), (110, 80, 50)); L.fill(poly([(x, yb - w * 0.75), (x + 9, yb - w * 0.7), (x, yb - w * 0.65)]), (230, 60, 60))


def veleiro(c, x, y, w=60, cor="#ffffff", casco="#c04a3a"):
    L = c.L
    L.paint(poly([(x - w / 2, y), (x + w / 2, y), (x + w * 0.35, y + 7), (x - w * 0.35, y + 7)]), _h(casco), ld=(-0.5, -0.8), tones=3)
    L.fill(rect(x - 1, y - w * 0.9, x + 1, y), (90, 70, 50))
    L.paint(poly([(x + 2, y - w * 0.88), (x + w * 0.4, y - 3), (x + 2, y - 3)]), _h(cor), ld=(-0.5, -0.5), tones=3)
    L.paint(poly([(x - 2, y - w * 0.7), (x - w * 0.3, y - 3), (x - 2, y - 3)]), claro(_h(cor), 0.92), ld=(-0.5, -0.5), tones=3)


def pier(c, x0, x1, y, h=26, cor="#8a6a40"):
    L = c.L
    for x in range(int(x0) + 8, int(x1), 40):
        L.paint(rect(x - 3, y, x + 3, y + h), escuro(_h(cor), 0.7), ld=(-1, 0), tones=3)
    L.paint(rect(x0, y - 3, x1, y + 4), _h(cor), ld=(0, -1), tones=3, grain=0.25, seed=int(x0))
    for x in range(int(x0), int(x1), 14):
        L.fill(rect(x, y - 3, x, y + 4), escuro(_h(cor), 0.55))


def rede_volei(c, x, yb, w=120, h=70, cor="#f4f0e0"):
    L = c.L
    for dx in (-w / 2, w / 2):
        L.paint(rect(x + dx - 2, yb - h, x + dx + 2, yb), (130, 100, 70), ld=(-1, 0), tones=3)
    top = yb - h; bot = yb - h * 0.45
    L.fill(rect(x - w / 2, top, x + w / 2, top + 2), _h(cor))
    for xx in range(int(x - w / 2), int(x + w / 2), 6):
        L.fill(rect(xx, top, xx, bot), (200, 196, 184))
    for yy in range(int(top), int(bot), 6):
        L.fill(rect(x - w / 2, yy, x + w / 2, yy), (200, 196, 184))


def isopor(c, x, yb, w=40, h=26, cor="#e8484a"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), _h(cor), ld=(-0.5, -0.8), tones=4)
    L.paint(rect(x - w / 2 - 2, yb - h - 5, x + w / 2 + 2, yb - h), (240, 240, 244), ld=(0, -1), tones=3)
    L.fill(rect(x - 5, yb - h - 8, x + 5, yb - h - 5), (200, 200, 210))


def coco(c, x, yb, r=6):
    L = c.L
    L.paint(ell(x, yb - r, r, r), (110, 76, 46), ld=(-0.6, -0.7), tones=4)
    L.fill(line([(x + 1, yb - r * 1.9), (x + 4, yb - r * 2.8)], 1), (80, 200, 100))


# ------------------------------------------------------------------------------------------------ luzes de sala
def lampada_fluor(c, x, y, w=60, cor="#f4faff", forca=0.4, fio=0):
    """Luminaria tubular de teto (escola/laboratorio/refeitorio) com luz viva e fonte."""
    L = c.L
    if fio:
        L.fill(rect(x - w * 0.4, y - fio, x - w * 0.4, y), (60, 60, 70)); L.fill(rect(x + w * 0.4, y - fio, x + w * 0.4, y), (60, 60, 70))
    L.paint(rect(x - w / 2, y - 3, x + w / 2, y + 3), (200, 204, 212), ld=(0, -1), tones=3)
    L.fill(rect(x - w / 2 + 3, y + 1, x + w / 2 - 3, y + 3), _h(cor))
    L.glow(x, y + 4, w * 0.8, _h(cor), 0.35, ry=w * 0.3)
    c.luz(x, y + 4, w * 1.4, cor, forca, "PULSO")
    c.fonte(x, y + 4, cor, forca * 0.9, w * 7, prof=60, tremor=0.05)


def abajur(c, x, yb, h=30, cor="#ffd890", base="#6a4a30", forca=0.4):
    L = c.L
    L.fill(rect(x - 1, yb - h * 0.6, x + 1, yb), _h(base)); L.paint(ell(x, yb - 1, 7, 2), _h(base), ld=(0, -1), tones=2)
    L.paint(poly([(x - 8, yb - h * 0.55), (x + 8, yb - h * 0.55), (x + 5, yb - h), (x - 5, yb - h)]), _h(cor), ld=(-0.4, -0.8), tones=3)
    c.ilumina(x, yb - h * 0.7, 40, cor, forca, "PULSO", prof=40, tremor=0.1, glow=0.6)


def barraca_feira(c, x, yb, w=110, h=100, cor="#e84a4a", cor2="#ffffff", mesa_cor="#c8a070"):
    """Barraquinha com toldo listrado (feira de ciencias, festa)."""
    L = c.L
    for dx in (-w / 2 + 4, w / 2 - 4):
        L.paint(rect(x + dx - 2, yb - h, x + dx + 2, yb), (120, 90, 60), ld=(-1, 0), tones=3)
    n = 8
    for i in range(n):
        x0 = x - w / 2 + w * i / n; x1 = x - w / 2 + w * (i + 1) / n
        L.paint(poly([(x0, yb - h), (x1, yb - h), (x1 + 2, yb - h + 22), (x0 - 2, yb - h + 22)]), _h(cor if i % 2 == 0 else cor2), ld=(0, -1), tones=3)
    L.paint(rect(x - w / 2, yb - 24, x + w / 2, yb - 18), _h(mesa_cor), ld=(0, -1), tones=3)
    L.paint(rect(x - w / 2 + 2, yb - 18, x + w / 2 - 2, yb), escuro(_h(mesa_cor), 0.75), ld=(0, -1), tones=3)


def neon_tira(c, x0, y0, x1, y1, cor="#58f0ff", forca=0.3, n_luz=3, esp=2):
    """Tira de neon/LED com brilho assado e algumas luzes vivas ao longo."""
    L = c.L
    L.fill(line([(x0, y0), (x1, y1)], esp), _h(cor))
    for k in range(int(max(abs(x1 - x0), abs(y1 - y0)) // 24) + 1):
        t = k * 24 / max(1, max(abs(x1 - x0), abs(y1 - y0)))
        L.glow(x0 + (x1 - x0) * min(t, 1), y0 + (y1 - y0) * min(t, 1), 16, _h(cor), 0.35)
    for i in range(n_luz):
        t = (i + 0.5) / n_luz
        c.luz(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 50, cor, forca, "PULSO")
    c.fonte((x0 + x1) / 2, (y0 + y1) / 2, cor, forca * 0.8, 260, prof=50, tremor=0.15)


def ventilacao(c, x, y, w=40, h=26, cor="#5a6482"):
    L = c.L
    L.paint(rect(x, y, x + w, y + h), _h(cor), ld=(-0.4, -0.9), tones=3)
    for yy in range(int(y) + 4, int(y + h) - 2, 4):
        L.fill(rect(x + 3, yy, x + w - 3, yy + 1), escuro(_h(cor), 0.35))


# ------------------------------------------------------------------------------------------------ caverna / natureza
def musgo_manchas(c, y0=0, y1=345, cor="#3a9a6a", n=14, seed=1, k=0.55):
    """Manchas de musgo/liquen sobre parede de rocha: quebram a monotonia da cor."""
    rng = _rng(seed)
    L = c.L
    for _ in range(n):
        x = rng.uniform(0, pix.W); y = rng.uniform(y0 + 20, y1 - 10); w = rng.uniform(24, 70); h = rng.uniform(10, 26)
        m = ell(x, y, w, h) & (pix.YY < y1) & (L.a > 128)
        L.shade_add(m, _h(cor), k * 0.7)
        for j in range(int(w // 6)):
            xx = x - w * 0.8 + j * 6 + rng.uniform(-2, 2)
            L.shade_add(line([(xx, y + h * 0.3), (xx + rng.uniform(-2, 2), y + h * 0.3 + rng.uniform(6, 20))], 1) & (L.a > 128), _h(cor), k)


def raizes_pendentes(c, x0, x1, n=8, cor="#2a6a4a", comp=(40, 110), seed=1, folhas="#58c880"):
    rng = _rng(seed)
    L = c.L
    for _ in range(n):
        x = rng.uniform(x0, x1); h = rng.uniform(*comp)
        pts = [(x, -2), (x + rng.uniform(-6, 6), h * 0.5), (x + rng.uniform(-10, 10), h)]
        L.fill(line(pts, 2), _h(cor))
        for j in range(4):
            yy = h * (0.3 + 0.2 * j); xx = pts[1][0] + (pts[2][0] - pts[1][0]) * (j / 4)
            L.fill(ell(xx + (3 if j % 2 else -3), yy, 3, 2), _h(folhas))


def samambaia(c, x, yb, h=40, cor="#3a9a5a", seed=1):
    rng = _rng(seed)
    L = c.L
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.35 + rng.uniform(-0.05, 0.05)
        ln = h * rng.uniform(0.7, 1.0)
        tip = (x + math.cos(a) * ln, yb + math.sin(a) * ln)
        mid = (x + math.cos(a) * ln * 0.55 + (i - 3) * 2, yb + math.sin(a) * ln * 0.55 + 3)
        L.fill(line([(x, yb), mid, tip], 1), escuro(_h(cor), 0.7))
        for t in np.linspace(0.25, 0.95, 6):
            px = x + (tip[0] - x) * t + (i - 3) * 1.2 * (1 - t); py = yb + (tip[1] - yb) * t
            L.fill(poly([(px, py), (px + 4, py + 2), (px, py + 3)]), claro(_h(cor), 0.9 + 0.1 * t))
            L.fill(poly([(px, py), (px - 4, py + 2), (px, py + 3)]), claro(_h(cor), 0.85 + 0.1 * t))


def passarela_madeira(c, x0, x1, y, h=24, cor="#6a4a30"):
    pier(c, x0, x1, y, h, cor)


def lanterna_ambar(c, x, y, r=9, fio=0, cor="#ffb860"):
    """Lanterna quente (contraste com ambientes frios)."""
    from props_base import lanterna_papel
    lanterna_papel(c, x, y, r, cor, fio, True, 0.45)


# ------------------------------------------------------------------------------------------------ jardim
def regador(c, x, yb, w=30, cor="#58a8d8"):
    L = c.L
    L.paint(rrect(x - w * 0.3, yb - w * 0.6, x + w * 0.3, yb, 3), _h(cor), ld=(-0.5, -0.8), tones=3)
    L.fill(line([(x + w * 0.3, yb - w * 0.2), (x + w * 0.6, yb - w * 0.55)], 2), escuro(_h(cor), 0.8))
    L.fill(line([(x - w * 0.25, yb - w * 0.6), (x, yb - w * 0.85), (x + w * 0.25, yb - w * 0.6)], 1), escuro(_h(cor), 0.7))


def carrinho_mao(c, x, yb, w=46, cor="#4a8a5a", terra="#5a3a22"):
    L = c.L
    L.paint(poly([(x - w / 2, yb - w * 0.55), (x + w / 2, yb - w * 0.55), (x + w * 0.35, yb - w * 0.2), (x - w * 0.3, yb - w * 0.2)]), _h(cor), ld=(-0.5, -0.8), tones=3)
    L.paint(ell(x, yb - w * 0.55, w * 0.46, 4), _h(terra), ld=(0, -1), tones=3, grain=0.4, seed=int(x))
    L.fill(line([(x + w * 0.3, yb - w * 0.3), (x + w * 0.8, yb - w * 0.5)], 2), (110, 76, 48))
    L.fill(ell(x - w * 0.35, yb - 6, 6, 6), (40, 40, 44)); L.fill(ell(x - w * 0.35, yb - 6, 2, 2), (150, 150, 160))


def sapo(c, x, yb, w=16, cor="#58b858"):
    L = c.L
    L.paint(ell(x, yb - w * 0.35, w * 0.5, w * 0.35), _h(cor), ld=(-0.5, -0.8), tones=3)
    for dx in (-w * 0.25, w * 0.25):
        L.fill(ell(x + dx, yb - w * 0.7, 3, 3), _h(cor)); L.fill(ell(x + dx, yb - w * 0.72, 1.2, 1.2), (10, 10, 10))
    L.fill(ell(x, yb - w * 0.2, w * 0.25, w * 0.12), claro(_h(cor), 1.3))


def tronco_caido(c, x, yb, w=120, h=26, cor="#5a3a22", musgo="#3a9a4a"):
    L = c.L
    L.paint(rrect(x - w / 2, yb - h, x + w / 2, yb, int(h / 2)), _h(cor), ld=(-0.3, -0.9), tones=4, grain=0.35, seed=int(x))
    L.paint(ell(x - w / 2 + 3, yb - h / 2, 6, h / 2), claro(_h(cor), 1.3), ld=(-0.5, -0.5), tones=3)
    L.shade_add(rrect(x - w * 0.3, yb - h, x + w * 0.2, yb - h * 0.7, 4), _h(musgo), 0.6)
    L.fill(ell(x + w * 0.1, yb - h - 1, 5, 3), _h(musgo))


def placa_madeira(c, x, yb, h=40, w=34, cor="#8a6a3a", simbolo="#f0e4c0"):
    L = c.L
    L.fill(rect(x - 1, yb - h, x + 1, yb), (90, 64, 40))
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb - h + 16), _h(cor), ld=(-0.4, -0.9), tones=3, grain=0.2, seed=int(x))
    L.fill(ell(x, yb - h + 8, 4, 4), _h(simbolo))


def borboleta(c, x, y, cor="#ff9ad0", r=4):
    L = c.L
    L.fill(ell(x - r * 0.8, y, r, r * 0.8), _h(cor)); L.fill(ell(x + r * 0.8, y, r, r * 0.8), _h(cor)); L.fill(rect(x, y - 2, x, y + 2), (40, 30, 30))


def vidro_vagalumes(c, x, yb, h=22, cor="#e8ff90"):
    """Pote com vagalumes: luz pequena e quente/verde."""
    L = c.L
    L.paint(rrect(x - h * 0.3, yb - h, x + h * 0.3, yb, 3), (200, 230, 220), ld=(-0.5, -0.8), tones=2)
    L.fill(rect(x - h * 0.3, yb - h - 2, x + h * 0.3, yb - h), (110, 76, 48))
    for k in range(3):
        L.fill(ell(x - 3 + k * 3, yb - h * 0.6 + (k % 2) * 4, 1.5, 1.5), _h(cor))
    c.ilumina(x, yb - h * 0.55, 30, cor, 0.3, "PULSO", prof=30, tremor=0.5, glow=0.7)


# ------------------------------------------------------------------------------------------------ oficina / industrial
def faixa_perigo(c, x0, x1, y0, y1, cor1="#f0c040", cor2="#22262e", passo=14):
    L = c.L
    L.fill(rect(x0, y0, x1, y1), _h(cor2))
    for x in range(int(x0) - 20, int(x1), passo * 2):
        L.fill(poly([(x, y1), (x + passo, y1), (x + passo + (y1 - y0), y0), (x + (y1 - y0), y0)]) & rect(x0, y0, x1, y1), _h(cor1))


def caixa_ferramentas(c, x, yb, w=46, h=34, cor="#c0392a"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), _h(cor), ld=(-0.5, -0.8), tones=4)
    for k in range(1, 3):
        L.fill(rect(x - w / 2 + 2, yb - h * k / 3, x + w / 2 - 2, yb - h * k / 3), escuro(_h(cor), 0.5))
        L.fill(rect(x - 5, yb - h * k / 3 + 4, x + 5, yb - h * k / 3 + 6), (200, 200, 210))
    L.fill(rect(x - w / 2, yb - h - 3, x + w / 2, yb - h), (190, 190, 200))
    for dx in (-w / 2 + 3, w / 2 - 3):
        L.fill(ell(x + dx, yb + 1, 3, 3), (30, 30, 34))


def lampada_industrial(c, x, y, fio=60, cor="#ffd890", forca=0.45, casco="#3a404e"):
    L = c.L
    L.fill(rect(x, y - fio, x, y - 8), (50, 50, 56))
    L.paint(poly([(x - 14, y), (x + 14, y), (x + 6, y - 10), (x - 6, y - 10)]), _h(casco), ld=(-0.4, -0.9), tones=3)
    L.fill(ell(x, y + 1, 4, 3), _h(cor))
    L.glow(x, y + 3, 30, _h(cor), 0.55, ry=24)
    c.luz(x, y + 3, 70, cor, forca, "PULSO")
    c.fonte(x, y + 3, cor, forca * 0.9, 330, prof=60, tremor=0.15)


def bins_pecas(c, x0, y0, x1, y1, cols=5, rows=3, cores=("#d8a040", "#58b8e0", "#e8603a", "#8a94a8"), seed=1):
    """Parede de caixas/gavetas de pecas coloridas."""
    L = c.L
    rng = _rng(seed)
    cw = (x1 - x0) / cols; ch = (y1 - y0) / rows
    for r in range(rows):
        for q in range(cols):
            col = _h(cores[int(rng.integers(0, len(cores)))])
            ax = x0 + q * cw + 2; ay = y0 + r * ch + 2
            L.paint(rect(ax, ay, ax + cw - 4, ay + ch - 4), col, ld=(-0.4, -0.9), tones=3)
            L.fill(rect(ax + cw * 0.3, ay + ch * 0.55, ax + cw * 0.7, ay + ch * 0.62), (230, 230, 220))
    L.fill(rect(x0 - 2, y0 - 2, x1 + 2, y0), (60, 64, 74))


def tela_dados(c, x, y, w=60, h=40, cor="#58ff9a", seed=1):
    """Monitor de parede com grafico de linhas (luz propria)."""
    L = c.L
    rng = _rng(seed)
    L.paint(rect(x, y, x + w, y + h), (30, 34, 44), ld=(-0.3, -0.9), tones=3)
    L.fill(rect(x + 3, y + 3, x + w - 3, y + h - 3), (10, 20, 22))
    pts = [(x + 5 + i * (w - 10) / 8, y + h * 0.5 + rng.uniform(-h * 0.25, h * 0.25)) for i in range(9)]
    L.fill(line(pts, 1), _h(cor))
    for yy in range(int(y) + 8, int(y + h) - 4, 8):
        L.fill(rect(x + 4, yy, x + w - 4, yy), (30, 60, 50))
    L.glow(x + w / 2, y + h / 2, w * 0.8, _h(cor), 0.28, ry=h * 0.9)
    c.luz(x + w / 2, y + h / 2, w * 1.5, cor, 0.25, "PULSO")


def espelho_vazio(c, x, y, w=44, h=70, moldura="#c8a050"):
    """Espelho de moldura dourada que nao reflete nada (vampiro): vidro escuro com brilho fraco."""
    L = c.L
    L.paint(ell(x, y, w / 2 + 6, h / 2 + 6), _h(moldura), ld=(-0.5, -0.8), tones=4)
    L.paint_v(ell(x, y, w / 2, h / 2), (46, 34, 56), (20, 12, 28), y0=int(y - h / 2), y1=int(y + h / 2))
    L.fill(line([(x - w * 0.2, y - h * 0.3), (x - w * 0.05, y - h * 0.1)], 1), (110, 90, 130))


def morcegos_teto(c, x0, x1, y, n=5, seed=1):
    from props_cenas_ping_slime import morcego
    rng = _rng(seed)
    for _ in range(n):
        morcego(c, rng.uniform(x0, x1), y + rng.uniform(0, 18), rng.uniform(9, 14), "#0a020e")


def rosa_vaso(c, x, yb, h=30, cor="#c01a2a"):
    L = c.L
    L.paint(poly([(x - 6, yb - h * 0.45), (x + 6, yb - h * 0.45), (x + 4, yb), (x - 4, yb)]), (200, 190, 210), ld=(-0.5, -0.8), tones=3)
    for i, dx in enumerate((-4, 0, 4)):
        L.fill(line([(x + dx * 0.5, yb - h * 0.45), (x + dx, yb - h * 0.9)], 1), (40, 90, 50))
        L.fill(ell(x + dx, yb - h * 0.95, 3.5, 3.5), _h(cor)); L.fill(ell(x + dx, yb - h * 0.95, 1.5, 1.5), escuro(_h(cor), 0.6))
