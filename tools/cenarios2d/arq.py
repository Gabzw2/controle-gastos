"""ARQUITETURA para a camada FUNDO (parede 768x448) e para o palco: paredes, janelas, arcos, pilares, vigas, tochas.

Paleta (c.pal) usada por padrao: pedra, pedra_claro, madeira, metal, ouro, luz, tecido.  Todas as funcoes aceitam cor explicita.
y da parede: topo 0 ... base 345 (o piso da camada chao cobre de y=300 para baixo).
"""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect, arc_band
from props import stone_wall
from kit import hexa
from mundo import YH


def _c(c, cor, chave, padrao):
    return hexa(cor) if cor is not None else (c.p(chave) or hexa(padrao))


# ------------------------------------------------------------------------------------------------ paredes
def parede_pedra(c, y0=0, y1=345, cor=None, bloco=13, seed=3, escurece_topo=0.6):
    stone_wall(c.L, y0, y1, base=_hex(_c(c, cor, "pedra", "#3b4066")), course=bloco, seed=seed)
    if escurece_topo:
        top = np.clip(1 - pix.YY / 70.0, 0, 1) ** 1.4
        c.L.rgb *= (1 - escurece_topo * top)[..., None]


def _hex(t):
    return "#%02x%02x%02x" % tuple(int(v) for v in t)


def parede_lisa(c, y0=0, y1=345, topo=None, base=None, seed=4, ruido=0.9, listras=0):
    """Reboco/painel liso com ruido e degrade (palacios, quartos, nuvens)."""
    m = rect(0, y0, pix.W - 1, y1)
    t = hexa(topo) if topo is not None else c.p("pedra_claro")
    b = hexa(base) if base is not None else c.p("pedra")
    c.L.paint_v(m, t, b, y0=y0, y1=y1)
    nz = noise(seed, 9, 3)
    c.L.shade_add(m, (0, 0, 0), np.clip((nz - 0.5) * 0.35 * ruido + 0.05, 0, 0.5)[..., None][..., 0])
    if listras:
        for x in range(0, pix.W, int(listras)):
            c.L.shade_add(rect(x, y0, x, y1), (0, 0, 0), 0.12)


def parede_tabuas(c, y0=0, y1=345, cor=None, larg=14, seed=6, horizontal=False):
    base = np.array(pix.ramp(_c(c, cor, "madeira", "#5a3c2c"), 5), np.float32)
    m = rect(0, y0, pix.W - 1, y1)
    idx_f = ((pix.YY if horizontal else pix.XX) // larg).astype(int)
    h = (np.sin(idx_f * 91.7 + seed) * 43758.5453) % 1.0
    nz = noise(seed, 6, 2)
    tone = h * 1.5 + 0.9 + (nz - 0.5) * 1.2
    ii = np.clip(np.floor(tone + (pix.BAYER - 0.5) * 0.7), 0, 4).astype(int)
    img = base[ii]
    gap = ((pix.YY if horizontal else pix.XX) % larg) < 1
    img[gap] = base[0] * 0.6
    c.L.rgb[m] = img[m]; c.L.a[m] = 255; c.L.solid |= m


def parede_rocha(c, y0=0, y1=345, cor=None, seed=7, estratos=14, brilho=None):
    """Parede de caverna: massa de rocha com estratos e rachaduras."""
    m = rect(0, y0, pix.W - 1, y1)
    base = _c(c, cor, "pedra", "#4a3a50")
    c.L.paint_v(m, tuple(min(255, v * 1.15) for v in base), tuple(v * 0.7 for v in base), y0=y0, y1=y1)
    nz = noise(seed, 14, 4)
    c.L.shade_add(m, (0, 0, 0), np.clip((nz - 0.5) * 0.9 + 0.1, 0, 0.6))
    rng = np.random.default_rng(seed)
    for k in range(estratos):
        yy = y0 + (y1 - y0) * (k + rng.random()) / estratos
        pts = [(x, yy + 7 * np.sin(x / 50 + k) + rng.uniform(-3, 3)) for x in range(0, pix.W + 20, 20)]
        c.L.shade_add(line(pts, 1), (0, 0, 0), 0.35)
        c.L.shade_add(line([(x, y + 2) for x, y in pts], 1), (255, 255, 255), 0.08)
    if brilho:
        for _ in range(int((y1 - y0) * pix.W / 9000)):
            x = rng.uniform(0, pix.W); y = rng.uniform(y0, y1)
            c.L.fill(rect(int(x), int(y), int(x) + 1, int(y)), hexa(brilho))


def parede_bambu(c, y0=0, y1=345, cor="#6a8a3a", fundo_="#2a3a22", seed=3, larg=11):
    """Cortina de colmos de bambu verticais (com nos) sobre fundo escuro."""
    c.L.paint(rect(0, y0, pix.W - 1, y1), hexa(fundo_), ld=(0, -1), tones=3)
    rng = np.random.default_rng(seed)
    x = 0
    while x < pix.W:
        w = int(rng.integers(larg - 3, larg + 3))
        t = hexa(cor)
        t = tuple(np.clip(np.array(t) * rng.uniform(0.82, 1.1), 0, 255))
        c.L.paint(rect(x, y0, x + w, y1), t, ld=(-1, 0), tones=4, spread=1.3)
        for yy in range(y0 + int(rng.integers(10, 40)), y1, int(rng.integers(44, 70))):
            c.L.fill(rect(x - 1, yy, x + w + 1, yy + 1), tuple(v * 0.55 for v in t))
        x += w + int(rng.integers(0, 3))


def parede_shoji(c, x0, y0, x1, y1, quadro="#3a2a22", papel="#f2e8d0", cel=26, luz_interna=None):
    """Painel de papel de arroz com grade de madeira (tela deslizante)."""
    c.L.paint(rect(x0, y0, x1, y1), hexa(papel), ld=(0, -1), tones=3)
    for x in range(x0, x1 + 1, cel):
        c.L.fill(rect(x, y0, x + 1, y1), hexa(quadro))
    for y in range(y0, y1 + 1, cel):
        c.L.fill(rect(x0, y, x1, y + 1), hexa(quadro))
    c.L.fill(rect(x0, y0, x1, y0 + 2), hexa(quadro)); c.L.fill(rect(x0, y1 - 1, x1, y1), hexa(quadro))
    if luz_interna:
        c.L.glow((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.6, hexa(luz_interna), 0.35, ry=(y1 - y0) * 0.7)


# ------------------------------------------------------------------------------------------------ aberturas
def janela(c, x0, y0, y1, w=64, estilo="gotica", cor=None, vidro=None, grade=True, peitoril=True):
    """Janela alta: fura a camada (alfa 0) para ver o ceu da camada longe. estilo: gotica | arco | retangular | redonda.
    Devolve a mascara do furo."""
    cx = x0 + w // 2
    fr = _c(c, cor, "pedra_claro", "#454b78")
    if estilo in ("gotica", "arco"):
        frame = rect(x0 - 8, y0 + w // 2, x0 + w + 8, y1) | ell(cx, y0 + w // 2, w // 2 + 8, w // 2 + 8)
        hole = rect(x0, y0 + w // 2, x0 + w, y1 - 6) | ell(cx, y0 + w // 2, w // 2, w // 2)
    elif estilo == "redonda":
        r = w // 2
        frame = ell(cx, (y0 + y1) // 2, r + 8, r + 8); hole = ell(cx, (y0 + y1) // 2, r, r)
    else:
        frame = rect(x0 - 8, y0 - 8, x0 + w + 8, y1); hole = rect(x0, y0, x0 + w, y1 - 6)
    c.L.paint(frame, fr, ld=(-0.4, -0.9), tones=4, grain=0.3, seed=x0)
    c.L.cut(hole)
    if vidro is not None:
        c.L.fill(hole, hexa(vidro))
    if grade:
        gc = tuple(v * 0.35 for v in fr)
        for yy in range(y0 + 46, y1 - 6, 36):
            c.L.fill(rect(x0, yy, x0 + w, yy + 1) & hole, gc)
        c.L.fill(rect(cx - 1, y0, cx, y1) & hole, gc)
    if peitoril:
        c.L.paint(rect(x0 - 12, y1 - 6, x0 + w + 12, y1 + 2), tuple(min(255, v * 1.15) for v in fr), ld=(0, -1), tones=3)
    return hole


def arco(c, cx, y_base, w, h, cor=None, interior=None, espessura=14):
    """Portal em arco (fura a parede; `interior` preenche com cor/escuro para dar profundidade)."""
    fr = _c(c, cor, "pedra_claro", "#454b78")
    r = w // 2
    top = y_base - h
    frame = rect(cx - r - espessura, top + r, cx + r + espessura, y_base) | ell(cx, top + r, r + espessura, r + espessura)
    hole = rect(cx - r, top + r, cx + r, y_base) | ell(cx, top + r, r, r)
    c.L.paint(frame, fr, ld=(-0.4, -0.9), tones=4, grain=0.3, seed=cx)
    if interior is None:
        c.L.cut(hole)
    else:
        c.L.paint_v(hole, hexa(interior), tuple(v * 0.5 for v in hexa(interior)), y0=top, y1=y_base)
    c.L.fill(ell(cx, top - 2, 5, 5) & ~hole & (pix.YY < top + 6), tuple(min(255, v * 1.3) for v in fr))
    return hole


def pilastra(c, x, y0, y1, w=14, cor=None, capitel=True, base=True):
    fr = _c(c, cor, "pedra_claro", "#3a3f6a")
    c.L.paint(rect(x, y0, x + w, y1), fr, ld=(-1, 0), tones=4, grain=0.2, seed=x)
    cap = tuple(min(255, v * 1.12) for v in fr)
    if capitel:
        c.L.paint(rect(x - 3, y0, x + w + 3, y0 + 12), cap, ld=(0, -1), tones=3)
    if base:
        c.L.paint(rect(x - 3, y1 - 15, x + w + 3, y1), cap, ld=(0, -1), tones=3)


def pilar(c, x, y0, y1, w=18, cor=None, estria=True, ornato=None):
    """Coluna cilindrica (palco): fuste sombreado com estrias, capitel e base."""
    fr = _c(c, cor, "pedra_claro", "#8a8aa0")
    c.L.paint(rect(x - w // 2, y0, x + w // 2, y1), fr, ld=(-1, 0), tones=5, grain=0.15, seed=x, spread=1.4)
    if estria:
        for k in range(-w // 2 + 3, w // 2 - 1, 5):
            c.L.shade_add(rect(x + k, y0 + 10, x + k, y1 - 12), (0, 0, 0), 0.18)
    cap = tuple(min(255, v * 1.12) for v in fr)
    c.L.paint(rrect(x - w // 2 - 4, y0, x + w // 2 + 4, y0 + 10, 2), cap, ld=(0, -1), tones=4)
    c.L.paint(rrect(x - w // 2 - 5, y1 - 12, x + w // 2 + 5, y1 + 2, 2), cap, ld=(0, -1), tones=4)
    if ornato:
        c.L.fill(rect(x - w // 2, y0 + 12, x + w // 2, y0 + 13), hexa(ornato))
        c.L.fill(rect(x - w // 2, y1 - 14, x + w // 2, y1 - 13), hexa(ornato))


def viga_teto(c, y=0, h=20, cor=None, passo=96, larg=10, topo_h=6):
    fr = _c(c, cor, "madeira", "#2a1c1a")
    for x in range(0, pix.W, passo):
        c.L.paint(rect(x, 0, x + larg, h), fr, ld=(-1, 0), tones=3)
    c.L.paint(rect(0, 0, pix.W, topo_h), tuple(v * 0.6 for v in fr), ld=(0, -1), tones=3)


def rodape(c, y0=322, y1=345, cor=None):
    c.L.paint(rect(0, y0, pix.W, y1), _c(c, cor, "pedra_claro", "#3a3f6a"), ld=(0, -1), tones=3)


def tocha_parede(c, x, y, cor_luz=None, forca=0.55, raio=40, ouro=None, plano_luz=True, glow=0.6):
    """Arandela de parede com chama assada + luz viva + fonte."""
    lc = hexa(cor_luz) if cor_luz else (c.p("luz2") or hx("#ff9c40"))
    g = hexa(ouro) if ouro else (c.p("ouro") or hx("#c89a3a"))
    c.L.fill(rect(x - 1, y + 8, x + 1, y + 16), g); c.L.fill(rect(x - 3, y + 6, x + 3, y + 8), g)
    c.L.fill(poly([(x, y - 6), (x + 3, y + 2), (x, y + 6), (x - 3, y + 2)]), tuple(min(255, v * 1.1) for v in lc))
    c.L.fill(rect(x, y - 2, x, y + 2), (255, 245, 200))
    c.L.glow(x, y, raio, lc, glow)
    if plano_luz:
        c.luz(x, y, raio * 0.9, lc, forca, "CHAMA")
        c.fonte(x, y, lc, forca * 0.85, raio * 6.5, prof=70, tremor=0.75)


def teto_escuro(c, h=70, k=0.6):
    top = np.clip(1 - pix.YY / h, 0, 1) ** 1.4
    c.L.rgb *= (1 - k * top)[..., None]


def varanda(c, y, cor=None, balaustre="#5a3c2c", h=26):
    """Mezanino/varanda corrida com balaustrada."""
    fr = _c(c, cor, "madeira", "#4a3226")
    c.L.paint(rect(0, y, pix.W, y + 14), fr, ld=(0, -1), tones=4, grain=0.3, seed=2)
    c.L.paint(rect(0, y + 14, pix.W, y + 20), tuple(v * 0.55 for v in fr), ld=(0, -1), tones=3)
    c.L.paint(rect(0, y - h, pix.W, y - h + 4), tuple(min(255, v * 1.25) for v in fr), ld=(0, -1), tones=3)
    for x in range(6, pix.W, 18):
        c.L.paint(rect(x, y - h + 4, x + 4, y - 1), hexa(balaustre), ld=(-1, 0), tones=3)
