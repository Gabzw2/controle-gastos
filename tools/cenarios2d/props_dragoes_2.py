"""Props da RODADA DE CAPRICHO dos temas de DRAGAO (agente cap_dragoes_visual).  Mesma convencao do kit: f(c, x, yb, ..., cor=None).
Tudo aqui ENRIQUECE (nunca remove): decoracao de parede (quadros, prateleiras, frisos, escudos, tapecarias), objetos pequenos de
historia (canecas, velas, papeis, ferramentas, pocoes), tapetes/pisos com motivo do tema (no lugar dos losangos genericos),
desgaste de paredes/pisos e molduras de primeiro plano.  `mais(base, *extras)` encadeia extras depois de uma camada existente.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage as ndi

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import hexa, GY
from props_base import claro, escuro
import chaos
from mundo import YH


def P(c, m, cor, ld=(-0.5, -0.8), tones=3, grain=0.0, seed=0):
    c.L.paint(m, hexa(cor), ld=ld, tones=tones, grain=grain, seed=abs(int(seed)))


def F(c, m, cor):
    c.L.fill(m, hexa(cor))


def _mix(a, b, t):
    a, b = hexa(a), hexa(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def mais(base, *extras, outline=False):
    """Camada = base + extras (cada extra recebe c).  outline=True: contorno SO nos props novos (camada meio)."""
    def f(c):
        base(c)
        antes = (c.L.a > 128).copy()
        for e in extras:
            e(c)
        if outline:
            _contorno_novo(c, antes)
    f.__name__ = getattr(base, "__name__", "camada") + "_x"
    return f


def _contorno_novo(c, antes, forca=0.3):
    L = c.L
    solid = L.a > 128
    ring = ndi.binary_dilation(solid, structure=ndi.generate_binary_structure(2, 1)) & ~solid
    ring &= ~antes
    pm = L.rgb * solid[..., None]
    w = ndi.uniform_filter(solid.astype(np.float32), 3) + 1e-4
    avg = np.stack([ndi.uniform_filter(pm[..., k], 3) for k in range(3)], -1) / w[..., None]
    dark = avg * forca + np.array([6, 6, 14], np.float32) * 0.5
    L.rgb[ring] = dark[ring]
    L.a[ring] = 255


# ================================================================================================ MOTIVOS (pequenos glifos)
def motivo(c, kind, x, y, s=10, a="#e0c070", b="#3a2a5a"):
    """Glifo decorativo centrado em (x,y), tamanho ~s (meia largura)."""
    L = c.L; A, B = hexa(a), hexa(b)
    if kind == "estrela":
        pts = []
        for k in range(8):
            ang = -math.pi / 2 + k * math.pi / 4; r = s if k % 2 == 0 else s * 0.35
            pts.append((x + math.cos(ang) * r, y + math.sin(ang) * r))
        L.fill(poly(pts), A)
    elif kind == "escama":
        for k in (-1, 0, 1):
            L.fill(ell(x + k * s * 0.9, y, s * 0.9, s * 0.8) & ~ell(x + k * s * 0.9, y + 2, s * 0.6, s * 0.5), A)
    elif kind == "onda":
        pts = [(x + t, y + math.sin(t / s * 3.1) * s * 0.45) for t in range(int(-s * 1.4), int(s * 1.4) + 1, 2)]
        L.fill(line(pts, 2), A)
    elif kind == "folha":
        L.fill(poly([(x - s, y), (x, y - s * 0.55), (x + s, y), (x, y + s * 0.55)]), A)
        L.fill(line([(x - s, y), (x + s, y)], 1), B)
    elif kind == "chama":
        L.fill(poly([(x, y - s), (x + s * 0.6, y + s * 0.2), (x + s * 0.3, y + s * 0.8), (x - s * 0.3, y + s * 0.8), (x - s * 0.6, y + s * 0.2)]), A)
        L.fill(poly([(x, y - s * 0.2), (x + s * 0.25, y + s * 0.4), (x - s * 0.25, y + s * 0.4)]), B)
    elif kind == "floco":
        for k in range(3):
            ang = k * math.pi / 3
            L.fill(line([(x - math.cos(ang) * s, y - math.sin(ang) * s), (x + math.cos(ang) * s, y + math.sin(ang) * s)], 1), A)
        L.fill(ell(x, y, 2), A)
    elif kind == "moeda":
        L.fill(ell(x, y, s * 0.8), A); L.fill(ell(x, y, s * 0.5), B); L.fill(rect(x - 1, y - s * 0.3, x, y + s * 0.3), A)
    elif kind == "nuvem":
        L.fill(ell(x - s * 0.5, y + 1, s * 0.5), A); L.fill(ell(x, y - 1, s * 0.6), A); L.fill(ell(x + s * 0.55, y + 1, s * 0.45), A)
        L.fill(rect(x - s * 0.9, y + 1, x + s, y + s * 0.4), A)
    elif kind == "bambu":
        L.fill(rect(x - 1, y - s, x + 1, y + s), A); L.fill(rect(x - 2, y - 1, x + 2, y), B)
        L.fill(poly([(x + 1, y - s * 0.4), (x + s * 0.9, y - s * 0.8), (x + 2, y - s * 0.2)]), A)
    elif kind == "runa":
        L.fill(rect(x - s * 0.6, y - s, x - s * 0.6 + 1, y + s), A); L.fill(line([(x - s * 0.6, y - s * 0.2), (x + s * 0.6, y - s)], 1), A)
        L.fill(line([(x - s * 0.6, y + s * 0.1), (x + s * 0.6, y + s)], 1), A)
    elif kind == "lua":
        L.fill(ell(x, y, s * 0.8), A); L.fill(ell(x + s * 0.35, y - s * 0.1, s * 0.7), B)
    elif kind == "sol":
        L.fill(ell(x, y, s * 0.45), A)
        for k in range(8):
            ang = k * math.pi / 4
            L.fill(line([(x + math.cos(ang) * s * 0.6, y + math.sin(ang) * s * 0.6), (x + math.cos(ang) * s, y + math.sin(ang) * s)], 1), A)
    elif kind == "greca":
        L.fill(rect(x - s, y - s * 0.5, x + s, y + s * 0.5), A); L.fill(rect(x - s + 2, y - s * 0.5 + 2, x + s - 2, y + s * 0.5 - 2), B)
        L.fill(rect(x - s * 0.4, y - s * 0.1, x + s * 0.4, y + s * 0.1), A)
    elif kind == "asa":
        L.fill(poly([(x - s, y + s * 0.4), (x - s * 0.2, y - s * 0.7), (x + s * 0.3, y - s * 0.2), (x + s, y - s * 0.6), (x + s * 0.4, y + s * 0.5)]), A)
    elif kind == "gema":
        L.fill(poly([(x, y - s * 0.8), (x + s * 0.7, y), (x, y + s * 0.8), (x - s * 0.7, y)]), A)
        L.fill(poly([(x, y - s * 0.4), (x + s * 0.3, y), (x, y + s * 0.4), (x - s * 0.3, y)]), B)
    else:  # losango discreto
        L.fill(poly([(x, y - s * 0.7), (x + s * 0.7, y), (x, y + s * 0.7), (x - s * 0.7, y)]), A)


def friso(c, y0, y1, kind="greca", a="#e0c070", b="#2a2a4a", fundo="#1a1a30", x0=0, x1=None, passo=34, borda=None, lum_max=150):
    """Faixa decorativa horizontal (friso) com motivo repetido: da identidade a paredes grandes.  Nao cobre janelas/aberturas
    claras (so desenha onde o pixel existente tem luminosidade < lum_max)."""
    x1 = pix.W if x1 is None else x1
    L = c.L
    snap = (L.rgb.copy(), L.a.copy(), L.solid.copy())
    ok = (L.a > 128) & (L.rgb.mean(axis=2) < lum_max) if lum_max else None
    _friso(c, y0, y1, kind, a, b, fundo, x0, x1, passo, borda)
    if ok is not None:
        band = np.zeros_like(ok); band[int(y0) - 1:int(y1) + 2, int(x0):int(x1)] = True
        bad = band & ~ok
        L.rgb[bad] = snap[0][bad]; L.a[bad] = snap[1][bad]; L.solid[bad] = snap[2][bad]


def _friso(c, y0, y1, kind, a, b, fundo, x0, x1, passo, borda):
    P(c, rect(x0, y0, x1, y1), fundo, ld=(0, -1), tones=3)
    bd = borda or a
    F(c, rect(x0, y0, x1, y0 + 1), bd); F(c, rect(x0, y1 - 1, x1, y1), bd)
    cy = (y0 + y1) / 2; s = max(3, (y1 - y0) * 0.34)
    for x in range(int(x0 + passo / 2), int(x1), passo):
        motivo(c, kind, x, cy, s, a, b)


# ================================================================================================ DECORACAO DE PAREDE
def quadro(c, x, y, w=50, h=36, moldura="#7a5a2e", tela="#1a1a3a", kind="montanha", cor="#e0c070"):
    L = c.L
    P(c, rect(x, y, x + w, y + h), moldura, ld=(-0.6, -0.8), tones=3)
    ix0, iy0, ix1, iy1 = x + 4, y + 4, x + w - 4, y + h - 4
    F(c, rect(ix0, iy0, ix1, iy1), tela)
    cx, cy = (ix0 + ix1) / 2, (iy0 + iy1) / 2; ac = hexa(cor)
    if kind == "montanha":
        L.fill(poly([(ix0, iy1), (cx - 6, iy0 + 5), (cx + 3, iy1 - 8), (cx + 12, iy0 + 9), (ix1, iy1)]), _mix(tela, cor, 0.35))
        L.fill(ell(ix1 - 9, iy0 + 8, 4), ac)
    elif kind == "lua":
        motivo(c, "lua", cx, cy, min(w, h) * 0.3, cor, tela)
    elif kind == "estrela":
        motivo(c, "estrela", cx, cy, min(w, h) * 0.3, cor, tela)
        for k in range(5):
            L.fill(rect(ix0 + 3 + k * (w - 14) / 5, iy0 + 3 + (k * 7) % (h - 14), ix0 + 4 + k * (w - 14) / 5, iy0 + 4 + (k * 7) % (h - 14)), ac)
    elif kind == "dragao":
        u = min(w, h) * 0.34
        L.fill(poly([(cx - 0.1 * u, cy + 0.1 * u), (cx - 0.9 * u, cy - 0.9 * u), (cx - 0.4 * u, cy - 0.6 * u), (cx - 0.05 * u, cy - 1.0 * u),
                     (cx + 0.2 * u, cy - 0.5 * u), (cx + 0.55 * u, cy - 0.8 * u), (cx + 0.4 * u, cy + 0.1 * u)]), ac)
        L.fill(ell(cx, cy + 0.3 * u, 0.7 * u, 0.28 * u), ac); L.fill(ell(cx + 0.8 * u, cy + 0.05 * u, 0.24 * u, 0.16 * u), ac)
        L.fill(line([(cx + 0.5 * u, cy + 0.25 * u), (cx + 0.75 * u, cy + 0.05 * u)], 2), ac)
        L.fill(line([(cx - 0.6 * u, cy + 0.4 * u), (cx - 1.1 * u, cy + 0.8 * u)], 2), ac)
        L.fill(rect(cx + 0.85 * u, cy, cx + 0.9 * u, cy + 1), hexa(tela))
    elif kind == "onda":
        for k in range(3):
            pts = [(ix0 + t, cy - 6 + k * 6 + math.sin((t + k * 6) / 5) * 2) for t in range(0, ix1 - ix0, 2)]
            L.fill(line(pts, 1), ac)
    elif kind == "flor":
        for k in range(5):
            ang = k * 2 * math.pi / 5
            L.fill(ell(cx + math.cos(ang) * 5, cy + math.sin(ang) * 5, 3), ac)
        L.fill(ell(cx, cy, 2), hexa("#ffffff"))
    elif kind == "moeda":
        motivo(c, "moeda", cx, cy, min(w, h) * 0.38, cor, tela)
    elif kind == "chama":
        motivo(c, "chama", cx, cy, min(w, h) * 0.32, cor, tela)
    L.shade_add(poly([(ix0, iy0), (ix0 + 9, iy0), (ix0, iy0 + 9)]), (255, 255, 255), 0.12)


def prateleira(c, x, y, w=90, madeira="#5a3c28", itens=("livros", "frasco", "caneca", "vaso"), seed=0, luz=None):
    """Prateleira (tabua + suportes) com objetos em cima. y = linha da tabua."""
    P(c, rect(x, y, x + w, y + 4), madeira, ld=(0, -1), tones=3)
    for xx in (x + 6, x + w - 8):
        P(c, poly([(xx, y + 4), (xx + 3, y + 4), (xx, y + 12)]), madeira, ld=(-1, 0), tones=2)
    n = len(itens)
    for i, it in enumerate(itens):
        item(c, it, x + w * (i + 0.5) / n, y, seed + i, luz=luz)


def item(c, kind, x, yb, seed=0, cor=None, luz=None):
    """Objeto pequeno de historia apoiado em yb (centro x)."""
    L = c.L; rng = np.random.default_rng(seed + 11)
    if kind == "livros":
        yy = yb
        for k in range(int(rng.integers(2, 4))):
            hh = int(rng.integers(4, 7)); ww = int(rng.integers(14, 22))
            col = ["#7a2a2a", "#2a4a7a", "#2a6a4a", "#6a4a2a", "#5a2a6a"][int(rng.integers(0, 5))]
            P(c, rrect(x - ww / 2, yy - hh, x + ww / 2, yy, 1), cor or col, ld=(-0.3, -1), tones=3)
            F(c, rect(x - ww / 2 + 2, yy - 2, x + ww / 2 - 2, yy - 2), "#e8e0c0")
            yy -= hh
    elif kind == "frasco":
        col = cor or ["#4ad0ff", "#ff6aa0", "#8aff6a", "#c080ff"][int(rng.integers(0, 4))]
        P(c, ell(x, yb - 5, 5, 5), col, ld=(-0.5, -0.8), tones=3); F(c, rect(x - 2, yb - 13, x + 2, yb - 9), "#cfd8e8"); F(c, rect(x - 3, yb - 14, x + 3, yb - 13), "#8a5a3a")
        L.glow(x, yb - 6, 9, hexa(col), 0.25)
    elif kind == "caneca":
        P(c, rect(x - 4, yb - 7, x + 4, yb), cor or "#9a6a3a", ld=(-0.7, -0.5), tones=3)
        F(c, line([(x + 4, yb - 6), (x + 7, yb - 5), (x + 7, yb - 2), (x + 4, yb - 2)], 1), cor or "#9a6a3a")
        F(c, rect(x - 3, yb - 7, x + 3, yb - 6), "#3a2418")
    elif kind == "vaso":
        P(c, poly([(x - 4, yb), (x + 4, yb), (x + 6, yb - 8), (x - 6, yb - 8)]), cor or "#a05a3a", ld=(-0.7, -0.5), tones=3)
        F(c, rect(x - 7, yb - 10, x + 7, yb - 8), cor or "#a05a3a")
        for k in range(4):
            F(c, line([(x, yb - 10), (x + (k - 1.5) * 4, yb - 18 - (k % 2) * 3)], 1), "#4a8a3a"); F(c, ell(x + (k - 1.5) * 4, yb - 18 - (k % 2) * 3, 2), "#5aa04a")
    elif kind == "cranio":
        P(c, ell(x, yb - 6, 6, 5.5), cor or "#d8c8a8", ld=(-0.5, -0.8), tones=3); F(c, rect(x - 3, yb - 3, x + 3, yb), cor or "#d8c8a8")
        F(c, ell(x - 2.5, yb - 6, 1.6), "#1a1214"); F(c, ell(x + 2.5, yb - 6, 1.6), "#1a1214")
    elif kind == "vela":
        P(c, rect(x - 2, yb - 9, x + 2, yb), cor or "#efe6d0", ld=(-0.7, -0.2), tones=3)
        F(c, poly([(x, yb - 15), (x + 2, yb - 11), (x, yb - 9), (x - 2, yb - 11)]), "#ffcf70")
        L.glow(x, yb - 12, 16, hexa("#ffb050"), 0.5)
        c.luz(x, yb - 12, 22, hexa("#ffb050"), 0.28, "CHAMA")
    elif kind == "moedas":
        for k in range(int(rng.integers(3, 6))):
            F(c, ell(x + (k % 2) * 3, yb - 1 - k * 2, 6, 1.8), "#e0b050"); F(c, rect(x - 5 + (k % 2) * 3, yb - 1 - k * 2, x + 5 + (k % 2) * 3, yb - 1 - k * 2), "#a87a2a")
    elif kind == "planta":
        item(c, "vaso", x, yb, seed, cor)
    elif kind == "ampulheta":
        P(c, rect(x - 5, yb - 14, x + 5, yb - 12), "#8a6a3a", tones=2); P(c, rect(x - 5, yb - 2, x + 5, yb), "#8a6a3a", tones=2)
        F(c, poly([(x - 4, yb - 12), (x + 4, yb - 12), (x, yb - 7)]), "#cfe0ff"); F(c, poly([(x, yb - 7), (x + 4, yb - 2), (x - 4, yb - 2)]), "#cfe0ff")
        F(c, poly([(x - 3, yb - 3), (x + 3, yb - 3), (x, yb - 6)]), "#e0c070")
    elif kind == "pena":
        F(c, line([(x - 8, yb), (x + 10, yb - 14)], 1), "#f0ead8"); F(c, line([(x + 10, yb - 14), (x + 14, yb - 20)], 1), "#cfc8b8")
        P(c, rect(x + 6, yb - 7, x + 14, yb), "#2a2a3a", tones=2)
    elif kind == "bola":
        col = cor or "#7fe8ff"
        P(c, ell(x, yb - 7, 6), col, ld=(-0.5, -0.8), tones=4); L.glow(x, yb - 7, 14, hexa(col), 0.5)
        c.luz(x, yb - 7, 24, hexa(col), 0.3, "PULSO")
    elif kind == "garrafa":
        col = cor or "#2a6a3a"
        P(c, rect(x - 3, yb - 10, x + 3, yb), col, ld=(-0.7, -0.3), tones=3); F(c, rect(x - 1, yb - 15, x + 1, yb - 10), col); F(c, rect(x - 1, yb - 16, x + 1, yb - 15), "#8a5a3a")
    elif kind == "pergaminho":
        P(c, rrect(x - 7, yb - 4, x + 7, yb, 2), "#e8dcb8", ld=(-0.3, -1), tones=3); F(c, rect(x - 5, yb - 3, x + 5, yb - 3), "#a08a60")


def escudo_armas(c, x, y, cor="#7a1e2e", aco="#aab4c4", ouro="#e0b050", kind="losango"):
    """Escudo com duas espadas cruzadas atras."""
    L = c.L
    for sgn in (-1, 1):
        L.fill(line([(x - sgn * 26, y - 24), (x + sgn * 26, y + 30)], 3), hexa(aco))
        L.fill(line([(x - sgn * 26, y - 24), (x + sgn * 24, y + 28)], 1), (240, 244, 255))
        L.fill(line([(x + sgn * 20 - 6, y + 22), (x + sgn * 20 + 6, y + 22)], 2), hexa(ouro))
    P(c, poly([(x - 16, y - 18), (x + 16, y - 18), (x + 16, y + 4), (x, y + 24), (x - 16, y + 4)]), cor, ld=(-0.8, -0.5), tones=4)
    F(c, line([(x - 16, y - 18), (x + 16, y - 18), (x + 16, y + 4), (x, y + 24), (x - 16, y + 4), (x - 16, y - 18)], 1), hexa(ouro))
    motivo(c, kind, x, y - 2, 8, ouro, cor)


def tapecaria(c, x, y, w=60, h=80, cor="#2a2a6a", trim="#e0c070", kind="estrela"):
    """Tapecaria larga pendurada (varao + franjas + motivo central)."""
    P(c, rect(x - 3, y - 4, x + w + 3, y), "#5a3c28", ld=(0, -1), tones=3)
    P(c, rect(x, y, x + w, y + h), cor, ld=(-0.4, -0.2), tones=3, grain=0.3, seed=x)
    F(c, rect(x + 3, y + 3, x + w - 3, y + 4), trim); F(c, rect(x + 3, y + h - 5, x + w - 3, y + h - 4), trim)
    F(c, rect(x + 3, y + 3, x + 4, y + h - 4), trim); F(c, rect(x + w - 4, y + 3, x + w - 3, y + h - 4), trim)
    motivo(c, kind, x + w / 2, y + h * 0.42, min(w, h) * 0.26, trim, cor)
    for xx in range(int(x), int(x + w), 4):
        F(c, rect(xx, y + h, xx, y + h + 4), trim)


def mapa_parede(c, x, y, w=56, h=40, papel="#d8c89a", tinta="#6a4a2a"):
    P(c, rect(x, y, x + w, y + h), papel, ld=(-0.4, -0.6), tones=3, grain=0.4, seed=x)
    rng = np.random.default_rng(int(x) + 3)
    pts = [(x + 5 + i * (w - 10) / 6, y + 8 + float(rng.uniform(0, h - 16))) for i in range(7)]
    F(c, line(pts, 1), tinta)
    for p in pts[::2]:
        F(c, rect(p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1), "#a02a2a")
    F(c, line([(x + 5, y + h - 8), (x + w - 5, y + h - 8)], 1), tinta)
    F(c, rect(x - 2, y - 2, x + w + 2, y), "#5a3c28"); F(c, rect(x - 2, y + h, x + w + 2, y + h + 2), "#5a3c28")


def relogio_parede(c, x, y, r=14, cor="#c89a3a", face="#efe6d0"):
    P(c, ell(x, y, r), cor, ld=(-0.6, -0.8), tones=4); F(c, ell(x, y, r - 3), face)
    for k in range(12):
        a = k * math.pi / 6
        F(c, line([(x + math.cos(a) * (r - 5), y + math.sin(a) * (r - 5)), (x + math.cos(a) * (r - 3.5), y + math.sin(a) * (r - 3.5))], 1), "#3a2a1a")
    F(c, line([(x, y), (x + 2, y - r * 0.55)], 1), "#2a1a10"); F(c, line([(x, y), (x + r * 0.4, y + 3)], 1), "#2a1a10")


def trofeu_chifres(c, x, y, cor="#d8c8a8", base="#5a3c28"):
    P(c, poly([(x - 10, y), (x + 10, y), (x + 8, y + 12), (x, y + 17), (x - 8, y + 12)]), base, ld=(-0.6, -0.4), tones=3)
    for sgn in (-1, 1):
        F(c, line([(x + sgn * 6, y + 2), (x + sgn * 22, y - 8), (x + sgn * 28, y - 22)], 3), hexa(cor))


def manchar(c, y0, y1, cor="#000000", k=0.3, seed=1, escala=14, limiar=0.58, x0=0, x1=None, lum_max=None):
    """Manchas de umidade/fuligem/desgaste: escurece (ou tinge) so onde ja ha pixel (lum_max: so em pixels mais escuros que isso,
    para nao sujar janelas/vidros claros)."""
    x1 = pix.W if x1 is None else x1
    n = noise(abs(int(seed)) + 40, escala, 3)
    f = np.clip((n - limiar) * 4.0, 0, 1) * k
    m = rect(x0, y0, x1, y1) & (c.L.a > 128)
    if lum_max is not None:
        m &= (c.L.rgb.mean(axis=2) < lum_max)
    c.L.shade_add(m, hexa(cor), f.astype(np.float32))


def rachaduras(c, n=8, y0=40, y1=330, cor="#1a1018", seed=1, x0=0, x1=None, lum_max=130):
    x1 = pix.W if x1 is None else x1
    rng = np.random.default_rng(seed)
    ok = (c.L.a > 128) & (c.L.rgb.mean(axis=2) < lum_max)
    for _ in range(n):
        x = float(rng.uniform(x0, x1)); y = float(rng.uniform(y0, y1)); pts = [(x, y)]
        for _k in range(int(rng.integers(4, 8))):
            x += float(rng.uniform(-7, 7)); y += float(rng.uniform(4, 12)); pts.append((x, y))
        c.L.fill(line(pts, 1) & ok, hexa(cor))


def pontos_luz(c, n, y0, y1, cor="#ffe8a0", k=0.25, seed=2, rmin=3, rmax=7):
    """Brilhos pequenos assados (poeira/centelhas) espalhados pela camada."""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        c.L.glow(float(rng.uniform(0, pix.W)), float(rng.uniform(y0, y1)), float(rng.uniform(rmin, rmax)), hexa(cor), float(rng.uniform(k * 0.5, k)))


# ================================================================================================ PISO / TAPETE
def tapete_tema(c, kind="estrela", y0=338, y1=440, x0=30, x1=None, cor="#2a2c6a", borda="#c89a3a", faixa="#7a5aa0", motivo_a="#e0c070", motivo_b=None,
                passo=52, franjas="#c8b88a", brilho=None, losango=None, gasto=True, **_ignorados):
    """Tapete/passadeira com a cara do tema (substitui a faixa de losangos generica): motivo repetido, barra dupla, desgaste."""
    x1 = pix.W - 30 if x1 is None else x1
    chaos.tapete(c, y0=y0, y1=y1, x0=x0, x1=x1, cor=cor, borda=borda, faixa=faixa, losango=None, franjas=franjas, brilho=None)
    cy = (y0 + y1) / 2; mb = motivo_b or cor
    F(c, rect(x0, cy - 13, x1, cy - 13), borda); F(c, rect(x0, cy + 13, x1, cy + 13), borda)
    for x in range(int(x0 + passo / 2), int(x1 - 10), passo):
        motivo(c, kind, x, cy, 9, motivo_a, mb)
        if brilho:
            c.L.glow(x, cy, 12, hexa(brilho), 0.10)
    for x in range(int(x0 + passo), int(x1 - 10), passo):
        motivo(c, "losango", x - passo / 2, y0 + 12, 3, faixa, cor); motivo(c, "losango", x - passo / 2, y1 - 12, 3, faixa, cor)
    if gasto:
        manchar(c, y0, y1, "#000000", 0.35, seed=int(x0) + 5, escala=10, limiar=0.55, x0=x0, x1=x1)
        manchar(c, y0, y1, "#ffffff", 0.12, seed=int(x0) + 9, escala=7, limiar=0.66, x0=x0, x1=x1)


def desgaste_piso(c, cor="#000000", k=0.3, seed=1, y0=None, pedrinhas="#6a6a7a", n_pedras=14, rach="#14101a", n_rach=10):
    """Textura de desgaste no chao: manchas, rachaduras finas e pedrinhas soltas (fora da faixa central y<392 nao importa)."""
    y0 = YH + 4 if y0 is None else y0
    manchar(c, y0, 448, cor, k, seed=seed, escala=18, limiar=0.55)
    rachaduras(c, n_rach, y0 + 6, 440, rach, seed=seed + 3)
    rng = np.random.default_rng(seed + 8)
    for _ in range(n_pedras):
        x = float(rng.uniform(10, pix.W - 10)); y = float(rng.uniform(y0 + 10, 440)); rx = float(rng.uniform(2.5, 6))
        P(c, ell(x, y, rx, rx * 0.55), pedrinhas, ld=(-0.4, -1), tones=3, seed=int(x))


# ================================================================================================ OBJETOS DE HISTORIA (meio)
def caneca(c, x, yb, cor="#9a6a3a"):
    item(c, "caneca", x, yb, cor=cor)


def vela_mesa(c, x, yb, cor="#efe6d0"):
    item(c, "vela", x, yb, cor=cor)


def papeis(c, x, yb, n=3, cor="#e8dcb8", seed=0):
    rng = np.random.default_rng(seed)
    for k in range(n):
        dx = float(rng.uniform(-8, 8))
        F(c, poly([(x + dx - 9, yb - k * 1.5), (x + dx + 8, yb - k * 1.5 - 1), (x + dx + 9, yb - k * 1.5 - 3), (x + dx - 8, yb - k * 1.5 - 2)]), cor)
        F(c, line([(x + dx - 5, yb - k * 1.5 - 1.5), (x + dx + 5, yb - k * 1.5 - 2)], 1), "#8a7a5a")


def vaso_planta(c, x, yb, h=26, cor="#a05a3a", folha="#4a8a3a", folha2="#6ab04a", flor=None):
    P(c, poly([(x - h * 0.22, yb), (x + h * 0.22, yb), (x + h * 0.3, yb - h * 0.42), (x - h * 0.3, yb - h * 0.42)]), cor, ld=(-0.7, -0.4), tones=3)
    F(c, rect(x - h * 0.34, yb - h * 0.5, x + h * 0.34, yb - h * 0.42), cor)
    rng = np.random.default_rng(int(x))
    for k in range(7):
        ang = -math.pi / 2 + (k - 3) * 0.32
        ex, ey = x + math.cos(ang) * h * 0.7, yb - h * 0.5 + math.sin(ang) * h * 0.7
        F(c, line([(x, yb - h * 0.5), (ex, ey)], 1), hexa(folha))
        P(c, ell(ex, ey, 4, 2.2), folha2 if k % 2 else folha, ld=(-0.4, -0.8), tones=3)
    if flor:
        for k in range(3):
            fx, fy = x + (k - 1) * 6, yb - h * 0.9 - (k % 2) * 4
            F(c, ell(fx, fy, 2.5), flor); F(c, ell(fx, fy, 1), "#ffffff")


def caixote(c, x, yb, w=34, h=24, cor="#6a4a2a", conteudo=None):
    P(c, rect(x - w / 2, yb - h, x + w / 2, yb), cor, ld=(-0.6, -0.6), tones=3, grain=0.3, seed=int(x))
    for k in (0.33, 0.66):
        F(c, rect(x - w / 2, yb - h * k, x + w / 2, yb - h * k), escuro(hexa(cor), 0.55))
    F(c, line([(x - w / 2, yb - h), (x + w / 2, yb)], 1), escuro(hexa(cor), 0.6))
    if conteudo:
        for k in range(3):
            P(c, ell(x - w / 3 + k * w / 3, yb - h - 1, 4, 3), conteudo[k % len(conteudo)], ld=(-0.4, -0.8), tones=3)


def saco(c, x, yb, w=24, h=26, cor="#b8a070", amarra="#6a4a2a"):
    P(c, poly([(x - w / 2, yb), (x + w / 2, yb), (x + w / 2 - 2, yb - h * 0.6), (x + 5, yb - h), (x - 5, yb - h), (x - w / 2 + 2, yb - h * 0.6)]), cor, ld=(-0.6, -0.5), tones=3, grain=0.3, seed=int(x))
    F(c, rect(x - 5, yb - h + 4, x + 5, yb - h + 5), amarra)


def ferramenta(c, x, yb, kind="martelo", cabo="#6a4a2a", aco="#9aa4b4"):
    """Ferramenta encostada/no chao: martelo, pa, picareta."""
    if kind == "martelo":
        F(c, line([(x, yb), (x + 8, yb - 22)], 2), hexa(cabo)); P(c, rect(x + 1, yb - 28, x + 15, yb - 20), aco, ld=(-0.6, -0.8), tones=3)
    elif kind == "pa":
        F(c, line([(x, yb), (x + 6, yb - 30)], 2), hexa(cabo)); P(c, poly([(x - 6, yb - 2), (x + 4, yb - 2), (x + 2, yb - 12), (x - 4, yb - 12)]), aco, tones=3)
    elif kind == "picareta":
        F(c, line([(x, yb), (x + 6, yb - 28)], 2), hexa(cabo)); F(c, line([(x - 8, yb - 24), (x + 6, yb - 30), (x + 16, yb - 24)], 2), hexa(aco))
    elif kind == "espada":
        F(c, line([(x, yb), (x + 4, yb - 34)], 2), hexa(aco)); F(c, line([(x - 5, yb - 8), (x + 8, yb - 8)], 2), "#c89a3a")


def balde(c, x, yb, w=18, h=16, cor="#7a5a3a", agua=None):
    P(c, poly([(x - w / 2, yb - h), (x + w / 2, yb - h), (x + w / 2 - 2, yb), (x - w / 2 + 2, yb)]), cor, ld=(-0.7, -0.4), tones=3)
    F(c, rect(x - w / 2, yb - h * 0.6, x + w / 2, yb - h * 0.6), escuro(hexa(cor), 0.5))
    if agua:
        F(c, ell(x, yb - h, w / 2 - 1, 2), agua)


def pocao(c, x, yb, cor="#7fe8ff", h=14):
    item(c, "frasco", x, yb, cor=cor)


def moedas_soltas(c, x, yb, n=6, seed=0):
    rng = np.random.default_rng(seed)
    for k in range(n):
        xx = x + float(rng.uniform(-16, 16)); yy = yb + float(rng.uniform(-2, 4))
        F(c, ell(xx, yy, 3.2, 1.6), "#e0b050"); F(c, ell(xx, yy - 0.5, 1.8, 0.8), "#fff0a0")


def pedras_soltas(c, x, yb, n=3, cor="#6a6a7a", seed=0):
    rng = np.random.default_rng(seed)
    for k in range(n):
        rx = float(rng.uniform(4, 9))
        P(c, ell(x + float(rng.uniform(-14, 14)), yb - 3, rx, rx * 0.6), cor, ld=(-0.5, -0.9), tones=3, seed=seed + k)


def capim(c, x, yb, n=7, cor="#4a8a3a", h=12, seed=0):
    rng = np.random.default_rng(seed)
    for k in range(n):
        xx = x + float(rng.uniform(-10, 10)); hh = h * float(rng.uniform(0.6, 1.2)); tip = float(rng.uniform(-4, 4))
        F(c, line([(xx, yb), (xx + tip, yb - hh)], 1), hexa(cor))


def flores_chao(c, x, yb, cores=("#ff7aa0", "#ffe060", "#ffffff"), n=5, seed=0):
    rng = np.random.default_rng(seed)
    for k in range(n):
        xx = x + float(rng.uniform(-14, 14)); hh = float(rng.uniform(6, 12))
        F(c, line([(xx, yb), (xx, yb - hh)], 1), (60, 130, 60)); F(c, ell(xx, yb - hh, 2.2), cores[k % len(cores)])


def tapete_redondo(c, x, y, rx=40, ry=9, cor="#7a2a3a", borda="#e0b050"):
    P(c, ell(x, y, rx, ry), cor, ld=(0, -1), tones=3, grain=0.2, seed=int(x))
    F(c, ell(x, y, rx, ry) & ~ell(x, y, rx - 2, ry - 1), hexa(borda)); F(c, ell(x, y, rx * 0.55, ry * 0.5) & ~ell(x, y, rx * 0.55 - 1, ry * 0.5 - 1), hexa(borda))


def cesta(c, x, yb, w=24, h=16, cor="#a07a3a", conteudo=None):
    P(c, poly([(x - w / 2, yb - h), (x + w / 2, yb - h), (x + w / 2 - 3, yb), (x - w / 2 + 3, yb)]), cor, ld=(-0.6, -0.5), tones=3, grain=0.4, seed=int(x))
    for k in range(1, 4):
        F(c, line([(x - w / 2 + k * w / 4, yb - h), (x - w / 2 + k * w / 4 + 1, yb)], 1), escuro(hexa(cor), 0.6))
    if conteudo:
        for k in range(3):
            P(c, ell(x - w / 3 + k * w / 3, yb - h - 1, 4, 3), conteudo[k % len(conteudo)], ld=(-0.4, -0.8), tones=3)


def tocha_chao(c, x, yb, h=40, cor_luz="#ff9a3a", haste="#4a3828", forca=0.5):
    P(c, rect(x - 2, yb - h, x + 2, yb), haste, ld=(-0.8, 0), tones=3)
    P(c, poly([(x - 5, yb - h), (x + 5, yb - h), (x + 3, yb - h + 6), (x - 3, yb - h + 6)]), "#6a5a4a", tones=2)
    F(c, poly([(x, yb - h - 12), (x + 4, yb - h - 3), (x, yb - h + 1), (x - 4, yb - h - 3)]), hexa(cor_luz)); F(c, poly([(x, yb - h - 7), (x + 2, yb - h - 2), (x - 2, yb - h - 2)]), "#fff0b0")
    c.L.glow(x, yb - h - 4, 28, hexa(cor_luz), 0.55)
    c.luz(x, yb - h - 4, 34, hexa(cor_luz), forca, "CHAMA"); c.fonte(x, yb - h - 4, hexa(cor_luz), forca * 0.8, 200, prof=40, tremor=0.6)


# ================================================================================================ MOLDURA DE PRIMEIRO PLANO (camada frente, 1280 de largura)
def moldura_frente(c, kind, seed=1, cor="#10101e", cor2="#2a2a44", extra="#e0c070"):
    """Moldura escura/borrada nas BORDAS (x<330 ou x>950) e no topo, sem cobrir a faixa central: cortina, galhos, cristais, pilares,
    estalactites, bambu, gelo, chamas, folhas, nuvens, estrelas."""
    L = c.L; W = pix.W; rng = np.random.default_rng(seed)
    A, B = hexa(cor), hexa(cor2)
    if kind == "cortina":
        for sgn, x0 in ((1, 0), (-1, W)):
            wd = 120
            for i in range(0, wd, 6):
                xx = x0 + sgn * i
                col = _mix(cor, cor2, 0.5 + 0.5 * math.sin(i / 9.0))
                L.fill(rect(min(xx, xx + sgn * 5), 0, max(xx, xx + sgn * 5), 440 - i * 1.0), col)
            L.fill(rect(min(x0, x0 + sgn * wd), 0, max(x0, x0 + sgn * wd), 24), hexa(extra))
            L.fill(rect(min(x0, x0 + sgn * wd), 24, max(x0, x0 + sgn * wd), 27), escuro(hexa(extra), 0.5))
    elif kind in ("galhos", "folhas"):
        for sgn, x0 in ((1, -10), (-1, W + 10)):
            for b in range(3):
                y = 10 + b * 40; pts = [(x0, y)]
                for k in range(1, 6):
                    pts.append((x0 + sgn * k * 55, y + 25 * math.sin(k + b) + k * 14))
                L.fill(line(pts, max(2, 8 - b * 2)), A)
                for p in pts[1:]:
                    for _ in range(3):
                        L.fill(ell(p[0] + float(rng.uniform(-14, 14)), p[1] + float(rng.uniform(-10, 14)), float(rng.uniform(8, 16)), float(rng.uniform(5, 9))), B if rng.random() < 0.5 else A)
    elif kind == "cristais":
        for sgn, x0 in ((1, 10), (-1, W - 10)):
            for k in range(5):
                bx = x0 + sgn * (k * 38 + float(rng.uniform(0, 14))); h = float(rng.uniform(70, 170)) * (1 - k * 0.14)
                L.fill(poly([(bx - 16, 448), (bx - 8, 448 - h * 0.7), (bx, 448 - h), (bx + 10, 448 - h * 0.6), (bx + 18, 448)]), _mix(cor, cor2, 0.4 + 0.12 * k))
                L.fill(poly([(bx, 448 - h), (bx + 10, 448 - h * 0.6), (bx + 18, 448), (bx + 4, 448)]), hexa(cor))
            for k in range(3):
                bx = x0 + sgn * (k * 60 + 20); h = float(rng.uniform(40, 90))
                L.fill(poly([(bx - 10, 0), (bx, h), (bx + 10, 0)]), B)
    elif kind == "pilares":
        for x0 in (-6, W - 56):
            P(c, rect(x0, 0, x0 + 62, 448), cor, ld=(-1, 0), tones=3)
            for yy in (0, 420):
                P(c, rect(x0 - 8, yy, x0 + 70, yy + 28), cor2, ld=(0, -1), tones=3)
            for k in range(x0 + 10, x0 + 56, 11):
                L.shade_add(line([(k, 30), (k, 410)], 1), (0, 0, 0), 0.3)
    elif kind == "estalactites":
        for sgn, x0 in ((1, 0), (-1, W)):
            for k in range(9):
                bx = x0 + sgn * (k * 36 + float(rng.uniform(-6, 10))); h = float(rng.uniform(40, 120)) * (1 - k * 0.08)
                L.fill(poly([(bx - 14, 0), (bx + float(rng.uniform(-3, 3)), h), (bx + 14, 0)]), _mix(cor, cor2, float(rng.random())))
        for sgn, x0 in ((1, 0), (-1, W)):
            for k in range(4):
                bx = x0 + sgn * (k * 52 + 14); h = float(rng.uniform(30, 80))
                L.fill(poly([(bx - 18, 448), (bx, 448 - h), (bx + 18, 448)]), A)
    elif kind == "bambu":
        for sgn, x0 in ((1, 10), (-1, W - 10)):
            for k in range(4):
                bx = x0 + sgn * (k * 34 + float(rng.uniform(0, 10)))
                L.fill(rect(bx - 6, 0, bx + 6, 448), _mix(cor, cor2, 0.3 + 0.2 * k))
                for yy in range(20 + k * 17, 440, 84):
                    L.fill(rect(bx - 8, yy, bx + 8, yy + 3), A)
                    L.fill(poly([(bx, yy), (bx + sgn * 40, yy - 10), (bx + sgn * 8, yy + 6)]), B)
    elif kind == "gelo":
        for sgn, x0 in ((1, 0), (-1, W)):
            for k in range(10):
                bx = x0 + sgn * (k * 30 + float(rng.uniform(0, 10))); h = float(rng.uniform(30, 100)) * (1 - k * 0.07)
                L.fill(poly([(bx - 7, 0), (bx, h), (bx + 7, 0)]), _mix(cor, cor2, float(rng.random())))
            L.fill(ell(x0 + sgn * 20, 448, 140, 40), B)
    elif kind == "chamas":
        for sgn, x0 in ((1, 0), (-1, W)):
            for k in range(7):
                bx = x0 + sgn * (30 + k * 38); h = float(rng.uniform(40, 120)) * (1 - k * 0.1)
                L.fill(poly([(bx - 20, 448), (bx - 8, 448 - h * 0.6), (bx, 448 - h), (bx + 9, 448 - h * 0.55), (bx + 20, 448)]), _mix(cor, cor2, float(rng.random())))
            L.glow(x0 + sgn * 120, 440, 120, hexa(extra), 0.25, ry=60)
    elif kind == "nuvens":
        for sgn, x0 in ((1, 0), (-1, W)):
            for k in range(6):
                L.fill(ell(x0 + sgn * (k * 50 + 20), 448 - float(rng.uniform(0, 30)), float(rng.uniform(50, 90)), float(rng.uniform(22, 40))), _mix(cor, cor2, float(rng.random())))
    elif kind == "estrelas":
        for _ in range(26):
            x = float(rng.uniform(0, 300)) if rng.random() < 0.5 else float(rng.uniform(W - 300, W))
            L.glow(x, float(rng.uniform(10, 430)), float(rng.uniform(3, 8)), hexa(extra), float(rng.uniform(0.2, 0.5)))
        for sgn, x0 in ((1, 0), (-1, W)):
            L.fill(ell(x0, 448, 150, 60), A); L.fill(ell(x0 + sgn * 90, 460, 120, 40), B)
    # sombra suave nas bordas (vinheta fisica)
    for sgn, x0 in ((1, 0), (-1, W)):
        L.glow(x0, 224, 160, (0, 0, 0), 0.0)


# ================================================================================================ PEQUENOS ELEMENTOS DE LUZ
def janela_luz(c, x, y, r, cor, forca=0.45, solar=True):
    """Luz de janela/abertura (assada + FonteLuz) numa posicao ja desenhada."""
    c.L.glow(x, y, r * 0.9, hexa(cor), 0.35)
    c.luz(x, y, r, hexa(cor), forca, "PULSO")
    c.fonte(x, y, hexa(cor), min(1.0, forca * 1.1), r * 5.0, prof=50, tremor=0.15, solar=solar)
