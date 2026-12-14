"""Passada final de CAPRICHO: props novos + registro de reforcos por (tema, ambiente).  Ver aplicar_final()."""
from __future__ import annotations

import dataclasses
import math
import random

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
from props_base import *
from props_cao_coruja import *
from props_cao_coruja_2 import *
import props_cenas_gato_uni as _gu

_R = {}


def _rng(seed):
    return random.Random(int(abs(seed)) + 17)


def _m(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ------------------------------------------------------------------------------------------------ peles / tapetes
def pele_boa(c, x, y, w=60, h=80, cor="#8a5a38", cor2="#4a2e1c", seed=0, barra=True, belly="#e8d8b8"):
    """Pele pendurada numa barra: contorno de couro com patas, franja de pelo, ventre claro e veios (nada de manchas redondas)."""
    L = c.L; r = _rng(seed)
    hw = w / 2
    corpo = rrect(x - hw * 0.62, y + 6, x + hw * 0.62, y + h * 0.95, 8)
    patas = poly([(x - hw * 0.5, y + 6), (x - hw, y + 4), (x - hw * 1.02, y + h * 0.28), (x - hw * 0.7, y + h * 0.34), (x - hw * 0.6, y + h * 0.4)]) | \
            poly([(x + hw * 0.5, y + 6), (x + hw, y + 4), (x + hw * 1.02, y + h * 0.28), (x + hw * 0.7, y + h * 0.34), (x + hw * 0.6, y + h * 0.4)]) | \
            poly([(x - hw * 0.5, y + h * 0.7), (x - hw * 0.95, y + h * 0.78), (x - hw * 0.9, y + h * 1.02), (x - hw * 0.6, y + h * 0.95)]) | \
            poly([(x + hw * 0.5, y + h * 0.7), (x + hw * 0.95, y + h * 0.78), (x + hw * 0.9, y + h * 1.02), (x + hw * 0.6, y + h * 0.95)])
    cauda = ell(x, y + h * 1.0, hw * 0.16, h * 0.08)
    m = corpo | patas | cauda
    L.paint(m, hexa(cor), ld=(-0.4, -0.9), tones=4, grain=0.25, seed=abs(int(x)) + seed)
    L.paint(ell(x, y + h * 0.5, hw * 0.34, h * 0.36) & m, hexa(belly), ld=(-0.4, -0.9), tones=3, grain=0.35, seed=abs(int(y)) + 3)
    for i in range(int(w * h / 90)):
        px = x + r.uniform(-hw * 0.95, hw * 0.95); py = y + 6 + r.uniform(0, h * 0.95)
        L.fill(line([(px, py), (px + r.uniform(-1, 1), py + r.uniform(3, 6))], 1) & m, hexa(cor2), 120)
    for px in np.linspace(x - hw * 0.6, x + hw * 0.6, 9):
        L.fill(line([(px, y + h * 0.95), (px + r.uniform(-1, 1), y + h * 0.95 + r.uniform(2, 5))], 1), hexa(cor2), 200)
    if barra:
        L.paint(rrect(x - hw * 1.12, y, x + hw * 1.12, y + 5, 2), hx("#5a3a22"), ld=(0, -1), tones=3)
        L.fill(ell(x - hw * 1.14, y + 2, 3), hx("#3a2414")); L.fill(ell(x + hw * 1.14, y + 2, 3), hx("#3a2414"))
        L.fill(line([(x - hw * 0.4, y - 10), (x - hw * 0.4, y)], 1), hx("#2a2018")); L.fill(line([(x + hw * 0.4, y - 10), (x + hw * 0.4, y)], 1), hx("#2a2018"))


def pele_chao(c, x, y, rx=60, ry=12, cor="#e8e0d0", cor2="#b8a890", cabeca=True, seed=0):
    """Tapete de pele no chao (corpo, quatro patas, cabeca com orelhas e focinho)."""
    L = c.L; r = _rng(seed)
    m = ell(x, y, rx, ry)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m = m | ell(x + sx * rx * 0.72, y + sy * ry * 0.95, rx * 0.2, ry * 0.5)
    if cabeca:
        m = m | ell(x - rx * 1.12, y + ry * 0.1, rx * 0.26, ry * 0.8)
    L.paint(m, hexa(cor), ld=(0, -1), tones=4, grain=0.3, seed=abs(int(x)) + seed)
    for i in range(int(rx * 1.2)):
        px = x + r.uniform(-rx, rx); py = y + r.uniform(-ry, ry)
        if ((px - x) / rx) ** 2 + ((py - y) / ry) ** 2 < 0.9:
            L.fill(line([(px, py), (px + r.uniform(-3, 3), py + r.uniform(-1, 1))], 1), hexa(cor2), 130)
    if cabeca:
        hx0 = x - rx * 1.12
        L.fill(ell(hx0 - rx * 0.08, y + ry * 0.2, rx * 0.07, ry * 0.3), hx("#1a1a22"))
        L.fill(ell(hx0 + 2, y - ry * 0.35, 1.5), hx("#1a1a22")); L.fill(ell(hx0 + 9, y - ry * 0.35, 1.5), hx("#1a1a22"))
    L.shade_add(ell(x, y + ry * 0.7, rx * 1.05, ry * 0.5) & ~ell(x, y, rx * 0.9, ry * 0.8), hx("#000000"), 0.2)


def tapete_novo(c, y0, y1, x0, x1, estilo="persa", cor="#6a2a2a", cor2="#d8b050", cor3="#2a1a22", borda="#d8b050", passo=22, franja=None, seed=1, taper=10):
    """Tapete trabalhado (persa / xadrez / trama / ondas / moeda): trapezio em perspectiva, borda dupla, padrao proprio, franja e sombra."""
    L = c.L; r = _rng(seed)
    cy = (y0 + y1) / 2
    m = poly([(x0 + taper, y0), (x1 - taper, y0), (x1, y1), (x0, y1)])
    L.shade_add(poly([(x0 + 2, y1), (x1 + 2, y1), (x1 + 6, y1 + 5), (x0 - 2, y1 + 5)]), hx("#000000"), 0.35)
    L.paint(m, hexa(cor), ld=(0, -1), tones=3, grain=0.3, seed=seed + 5)
    # bordas
    for k, col in ((0, borda), (5, cor3), (7, cor2)):
        L.fill(poly([(x0 + taper + k, y0 + k * 0.6), (x1 - taper - k, y0 + k * 0.6), (x1 - k, y1 - k * 0.6), (x0 + k, y1 - k * 0.6)]) &
               ~poly([(x0 + taper + k + 1.4, y0 + k * 0.6 + 1.4), (x1 - taper - k - 1.4, y0 + k * 0.6 + 1.4), (x1 - k - 1.4, y1 - k * 0.6 - 1.4), (x0 + k + 1.4, y1 - k * 0.6 - 1.4)]), hexa(col))
    ix0, ix1, iy0, iy1 = x0 + taper + 12, x1 - taper - 12, y0 + 10, y1 - 9
    inner = rect(ix0, iy0, ix1, iy1)
    if estilo == "persa":
        for i, x in enumerate(np.arange(ix0 + passo / 2, ix1, passo)):
            d = poly([(x, cy - 7), (x + passo * 0.4, cy), (x, cy + 7), (x - passo * 0.4, cy)])
            L.fill(d, hexa(cor2 if i % 2 == 0 else cor3)); L.fill(ell(x, cy, 2), hexa(cor3 if i % 2 == 0 else cor2))
            L.fill(line([(x - passo * 0.5, iy0 + 2), (x, iy0 + 5), (x + passo * 0.5, iy0 + 2)], 1), hexa(cor2))
            L.fill(line([(x - passo * 0.5, iy1 - 2), (x, iy1 - 5), (x + passo * 0.5, iy1 - 2)], 1), hexa(cor2))
    elif estilo == "xadrez":
        t = max(6, passo // 2)
        for j, yy in enumerate(np.arange(iy0, iy1, t)):
            for i, xx in enumerate(np.arange(ix0, ix1, t)):
                if (i + j) % 2:
                    L.fill(rect(xx, yy, min(xx + t, ix1), min(yy + t, iy1)), hexa(cor2), 200)
    elif estilo == "trama":
        for i, xx in enumerate(np.arange(ix0, ix1, 7)):
            L.fill(rect(xx, iy0, xx + 3, iy1), hexa(cor2 if i % 3 else cor3), 150)
        for yy in np.arange(iy0, iy1, 4):
            L.fill(rect(ix0, yy, ix1, yy), hexa(cor3), 90)
        L.fill(rect(ix0, cy - 1, ix1, cy + 1), hexa(borda), 220)
    elif estilo == "ondas":
        for k in (-6, 0, 6):
            pts = [(xx, cy + k + 2.5 * math.sin(xx / 7.0 + k)) for xx in np.arange(ix0, ix1, 3)]
            L.fill(line(pts, 1), hexa(cor2), 210)
    elif estilo == "moeda":
        for i, xx in enumerate(np.arange(ix0 + passo / 2, ix1, passo)):
            L.fill(ell(xx, cy, 6.5), hexa(cor2)); L.fill(ell(xx, cy, 4.6), hexa(cor)); L.fill(ell(xx, cy, 2), hexa(cor2))
            L.fill(line([(xx - 3, iy0 + 3), (xx + 3, iy0 + 3)], 1), hexa(cor2), 160)
            L.fill(line([(xx - 3, iy1 - 3), (xx + 3, iy1 - 3)], 1), hexa(cor2), 160)
    # desgaste: pontos claros/escuros
    for i in range(int((x1 - x0) * 0.5)):
        px = r.uniform(ix0, ix1); py = r.uniform(iy0, iy1)
        L.fill(rect(px, py, px + 1, py), hx("#000000"), 40)
    if franja:
        for x in np.arange(x0 + 2, x1 - 1, 3):
            L.fill(line([(x, y1 + 1), (x + r.uniform(-.8, .8), y1 + 5)], 1), hexa(franja), 220)
            L.fill(line([(x + taper * (x1 - x) / max(1, x1 - x0) , y0 - 1), (x + taper * (x1 - x) / max(1, x1 - x0), y0 - 4)], 1), hexa(franja), 160)


def tapete_oval(c, x, y, rx=90, ry=16, cores=("#4a6a3a", "#e8d8b8", "#8a4a2a", "#3a5a4a"), seed=2, rim="#2a1a10"):
    """Tapete oval trancado (aneis de cores sobrias, desgaste e sombra) - substitui o tapete estourado."""
    L = c.L; r = _rng(seed)
    L.shade_add(ell(x + 3, y + 4, rx + 4, ry + 3), hx("#000000"), 0.35)
    n = len(cores)
    for i, col in enumerate(cores):
        k = 1 - i / (n + 0.3)
        L.paint(ell(x, y, rx * k, ry * k), hexa(col), ld=(0, -1), tones=3, grain=0.35, seed=seed + i)
    L.fill(ell(x, y, rx * 0.12, ry * 0.12), hexa(cores[0]))
    # fios radiais fininhos
    for a in np.linspace(0, 2 * math.pi, 26, endpoint=False):
        L.fill(line([(x + math.cos(a) * rx * 0.3, y + math.sin(a) * ry * 0.3), (x + math.cos(a) * rx * 0.95, y + math.sin(a) * ry * 0.95)], 1), hx("#000000"), 40)
    L.fill(ell(x, y, rx, ry) & ~ell(x, y, rx - 1.6, ry - 1.2), hexa(rim), 220)


# ------------------------------------------------------------------------------------------------ luz / ceu / vivos
def cordao_luzes(c, x0, x1, y, queda=16, n=9, cor="#ffe0a0", fio="#1c1c24", forca=0.3, raio=46, luz_cada=3, glow=0.35):
    """Fio de lampadas em catenaria; cada lampada tem halo, a cada `luz_cada` registra luz viva + FonteLuz."""
    L = c.L
    pts = []
    for i in range(n * 4 + 1):
        t = i / (n * 4); pts.append((x0 + (x1 - x0) * t, y + queda * 4 * t * (1 - t)))
    L.fill(line(pts, 1), hexa(fio))
    for i in range(n):
        t = (i + 0.5) / n; px = x0 + (x1 - x0) * t; py = y + queda * 4 * t * (1 - t) + 4
        L.fill(rect(px - 1, py - 4, px + 1, py - 1), hexa(fio)); L.fill(ell(px, py + 1.5, 2.4, 3), hexa(cor)); L.glow(px, py + 1.5, 10, hexa(cor), glow)
        if i % luz_cada == 0:
            c.luz(px, py, raio, hexa(cor), forca, "PULSO")
            if i % (luz_cada * 2) == 0:
                c.fonte(px, py, hexa(cor), forca * 0.9, raio * 4, prof=50, tremor=0.2)


def balao_ar(c, x, y, r=34, cores=("#e8503a", "#f4ecd8", "#e8b83a", "#3a8ad8"), cesta="#7a5230"):
    L = c.L
    fatias = len(cores)
    for i, col in enumerate(cores):
        a0 = -r + 2 * r * i / fatias; a1 = -r + 2 * r * (i + 1) / fatias
        m = ell(x, y, r, r * 1.15) & rect(x + a0, y - r * 1.3, x + a1, y + r * 1.3)
        L.paint(m, hexa(col), ld=(-0.5, -0.8), tones=3, grain=0.2)
    L.paint(poly([(x - r * 0.45, y + r * 0.95), (x + r * 0.45, y + r * 0.95), (x + r * 0.2, y + r * 1.3), (x - r * 0.2, y + r * 1.3)]), hexa(cores[0]), ld=(0, -1), tones=2)
    for sx in (-1, 1):
        L.fill(line([(x + sx * r * 0.2, y + r * 1.3), (x + sx * r * 0.14, y + r * 1.6)], 1), hx("#3a2a1c"))
    L.paint(rect(x - r * 0.2, y + r * 1.6, x + r * 0.2, y + r * 1.8), hexa(cesta), ld=(0, -1), tones=3)
    L.fill(line([(x - r * 0.15, y + r * 1.3), (x - r * 0.15, y + r * 1.6)], 1), hx("#3a2a1c"))


def bando(c, x, y, n=7, s=1.0, cor="#2a2a36", seed=1):
    """Bando de passaros em V (silhueta)."""
    L = c.L; r = _rng(seed)
    for i in range(n):
        k = (i + 1) // 2; side = 1 if i % 2 else -1
        px = x - side * k * 12 * s; py = y + k * 5 * s + r.uniform(-2, 2)
        L.fill(line([(px - 5 * s, py - 3 * s), (px, py), (px + 5 * s, py - 3 * s)], 1), hexa(cor))


def moinho(c, x, yb, h=90, cor="#e8dcc0", telhado="#8a3a2a", pas="#f4ecd8", seed=0):
    L = c.L
    L.paint(poly([(x - h * 0.2, yb), (x + h * 0.2, yb), (x + h * 0.12, yb - h), (x - h * 0.12, yb - h)]), hexa(cor), ld=(-0.5, -0.8), tones=4, grain=0.2)
    L.paint(poly([(x - h * 0.16, yb - h), (x + h * 0.16, yb - h), (x, yb - h * 1.2)]), hexa(telhado), ld=(-0.5, -0.8), tones=3)
    L.fill(rect(x - 3, yb - h * 0.3, x + 3, yb), hx("#4a2e1c"))
    cx, cy = x, yb - h * 0.9
    for a in (0.4, 0.4 + math.pi / 2, 0.4 + math.pi, 0.4 + 3 * math.pi / 2):
        ex, ey = cx + math.cos(a) * h * 0.55, cy + math.sin(a) * h * 0.55
        L.paint(poly([(cx, cy), (ex, ey), (ex - math.sin(a) * 6, ey + math.cos(a) * 6), (cx - math.sin(a) * 2, cy + math.cos(a) * 2)]), hexa(pas), ld=(-0.5, -0.8), tones=2)
    L.fill(ell(cx, cy, 3), hx("#3a2a1c"))


def hera(c, x, y0, y1, cor="#2a6a3a", cor2="#4a9a4a", seed=0, larg=10):
    L = c.L; r = _rng(seed)
    py = y0; px = x
    pts = []
    while py < y1:
        pts.append((px, py)); py += 5; px = x + math.sin(py / 11 + seed) * larg * 0.5
    L.fill(line(pts, 1), hx("#2a2018"))
    for (px, py) in pts[::1]:
        side = r.choice((-1, 1))
        L.fill(ell(px + side * 3, py, 3.2, 2.2), hexa(cor if r.random() < 0.6 else cor2))


def vaso_janela(c, x0, x1, y, flores=("#ff7aa8", "#ffe060", "#ffffff", "#c08aff"), caixa="#6a4228", seed=1):
    L = c.L; r = _rng(seed)
    L.paint(rect(x0, y, x1, y + 8), hexa(caixa), ld=(0, -1), tones=3)
    for x in np.arange(x0 + 2, x1 - 1, 4):
        L.fill(ell(x, y - 3, 3, 2.4), hx("#3a8a3a"))
        L.fill(ell(x + r.uniform(-1, 1), y - 6 - r.uniform(0, 3), 1.8), hexa(r.choice(flores)))


def placa_loja(c, x, y, w=52, h=30, cor="#c8503a", tipo="pao", fio="#3a2a1c", borda="#f4ecd8"):
    """Placa pendurada por correntes com icone (pao, xicara, estrela, moeda, osso)."""
    L = c.L
    for sx in (-1, 1):
        L.fill(line([(x + sx * w * 0.4, y - 14), (x + sx * w * 0.4, y)], 1), hexa(fio))
    L.paint(rrect(x - w / 2, y, x + w / 2, y + h, 4), hexa(cor), ld=(0, -1), tones=3)
    L.fill(rrect(x - w / 2 + 2, y + 2, x + w / 2 - 2, y + h - 2, 3) & ~rrect(x - w / 2 + 3.2, y + 3.2, x + w / 2 - 3.2, y + h - 3.2, 2), hexa(borda), 220)
    cx, cy = x, y + h / 2
    ic = hexa(borda)
    if tipo == "pao":
        L.fill(ell(cx, cy, 11, 6), hx("#d8a050")); L.fill(line([(cx - 5, cy - 3), (cx - 2, cy + 3)], 1), hx("#a8702a")); L.fill(line([(cx, cy - 4), (cx + 3, cy + 3)], 1), hx("#a8702a"))
    elif tipo == "xicara":
        L.fill(rect(cx - 6, cy - 3, cx + 4, cy + 5), ic); L.fill(ring := ell(cx + 6, cy, 3), ic); L.fill(ell(cx + 6, cy, 1.4), hexa(cor))
        L.fill(line([(cx - 3, cy - 8), (cx - 2, cy - 5)], 1), ic)
    elif tipo == "estrela":
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5; rr = 9 if i % 2 == 0 else 4
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        L.fill(poly(pts), hx("#ffe070"))
    elif tipo == "moeda":
        L.fill(ell(cx, cy, 8), hx("#e8c040")); L.fill(ell(cx, cy, 5.5), hexa(cor)); L.fill(ell(cx, cy, 2.4), hx("#e8c040"))
    elif tipo == "osso":
        L.fill(line([(cx - 8, cy), (cx + 8, cy)], 3), ic)
        for sx in (-9, 9):
            L.fill(ell(cx + sx, cy - 2, 3), ic); L.fill(ell(cx + sx, cy + 2, 3), ic)


def fachada_tijolo(c, x0, y0, x1, y1, cor="#a8503a", rejunte="#e8d8c0", seed=1, tom2="#8a3e2c"):
    """Parede de tijolos aparentes com variacao de tom e rejunte (para fachadas chapadas)."""
    L = c.L; r = _rng(seed)
    L.paint(rect(x0, y0, x1, y1), hexa(cor), ld=(0, -1), tones=3, grain=0.3, seed=seed)
    th = 7
    for j, yy in enumerate(np.arange(y0, y1, th)):
        off = 0 if j % 2 == 0 else 8
        L.fill(rect(x0, yy, x1, yy), hexa(rejunte), 150)
        for xx in np.arange(x0 + off, x1, 16):
            L.fill(rect(xx, yy, xx, yy + th), hexa(rejunte), 150)
            if r.random() < 0.18:
                L.fill(rect(xx + 1, yy + 1, xx + 15, yy + th - 1) & rect(x0, y0, x1, y1), hexa(tom2), 150)


def churrasqueira(c, x, yb=GY, w=44, h=34, cor="#3a3a44", brasa="#ff7a2a"):
    L = c.L
    L.paint(poly([(x - w / 2, yb - h * 0.6), (x + w / 2, yb - h * 0.6), (x + w * 0.36, yb - h * 0.2), (x - w * 0.36, yb - h * 0.2)]), hexa(cor), ld=(-.5, -.8), tones=3)
    L.fill(rect(x - w * 0.46, yb - h * 0.66, x + w * 0.46, yb - h * 0.6), hx("#8a8a98"))
    for sx in (-1, 1):
        L.fill(line([(x + sx * w * 0.3, yb - h * 0.2), (x + sx * w * 0.4, yb)], 2), hexa(cor))
    for i in range(7):
        L.fill(line([(x - w * 0.4 + i * w * 0.13, yb - h * 0.66), (x - w * 0.4 + i * w * 0.13, yb - h * 0.62)], 1), hx("#2a2a30"))
    L.fill(ell(x, yb - h * 0.6, w * 0.4, 3), hexa(brasa))
    for k in (-1, 0, 1):
        L.fill(rrect(x + k * 11 - 5, yb - h * 0.72, x + k * 11 + 5, yb - h * 0.64, 2), hx("#a8502a"))
    L.glow(x, yb - h * 0.6, 22, hexa(brasa), 0.4)
    c.luz(x, yb - h * 0.6, 56, hexa(brasa), 0.3, "BRASA")


def carrinho_mao(c, x, yb=GY, w=44, cor="#c8503a", carga="#6a4a2a"):
    L = c.L
    L.paint(poly([(x - w * 0.5, yb - 22), (x + w * 0.5, yb - 26), (x + w * 0.36, yb - 10), (x - w * 0.34, yb - 10)]), hexa(cor), ld=(-.5, -.8), tones=3)
    L.fill(ell(x - 2, yb - 25, w * 0.4, 3), hexa(carga))
    L.fill(ell(x + w * 0.35, yb - 6, 6), hx("#1a1a20")); L.fill(ell(x + w * 0.35, yb - 6, 2.4), hx("#8a8a98"))
    L.fill(line([(x - w * 0.34, yb - 14), (x - w * 0.6, yb - 4)], 2), hx("#5a3a22")); L.fill(line([(x - w * 0.5, yb - 8), (x - w * 0.42, yb)], 2), hx("#5a3a22"))


def colmeia(c, x, yb=GY, h=34, cor="#e8c060"):
    L = c.L
    for i in range(4):
        k = 1 - i * 0.07
        L.paint(rect(x - 12 * k, yb - h + i * (h / 4), x + 12 * k, yb - h + (i + 1) * (h / 4) - 1), hexa(cor if i % 2 == 0 else "#d8a840"), ld=(-.5, -.8), tones=3)
    L.paint(poly([(x - 14, yb - h), (x + 14, yb - h), (x, yb - h - 8)]), hx("#8a5a2a"), ld=(-.5, -.8), tones=3)
    L.fill(ell(x, yb - 10, 3, 3), hx("#2a1a10"))
    L.fill(rect(x - 14, yb - 3, x + 14, yb), hx("#5a3a22"))
    for dx, dy in ((18, -30), (22, -22), (-20, -26)):
        L.fill(ell(x + dx, yb + dy, 1.6, 1.2), hx("#f0c030"))


def pilha_ouro(c, x, yb=GY, w=40, h=26, cor="#f0c040", seed=1):
    """Monte de moedas com brilho (sem usar coins_pile)."""
    L = c.L; r = _rng(seed)
    L.paint(poly([(x - w / 2, yb), (x - w * 0.2, yb - h * 0.8), (x, yb - h), (x + w * 0.2, yb - h * 0.8), (x + w / 2, yb)]), hexa(cor), ld=(-.5, -.8), tones=4, grain=0.3, seed=seed)
    for i in range(int(w * 0.8)):
        px = x + r.uniform(-w * 0.4, w * 0.4); py = yb - r.uniform(2, h * 0.85)
        if abs(px - x) < (1 - (yb - py) / h) * w * 0.5:
            L.fill(ell(px, py, 2.2, 1.2), hx("#ffe880")); L.fill(rect(px - 2, py, px + 2, py), hx("#a8801a"))
    L.glow(x, yb - h, 16, hx("#ffe080"), 0.3)


def coluna_moedas(c, x, yb=GY, n=8, r=8, cor="#f0c040", seed=0):
    L = c.L; rr = _rng(seed)
    for i in range(n):
        dx = rr.uniform(-1, 1)
        L.paint(rect(x - r + dx, yb - (i + 1) * 3.4, x + r + dx, yb - i * 3.4), hexa(cor), ld=(-.5, -.8), tones=3)
        L.fill(rect(x - r + dx, yb - i * 3.4 - 1, x + r + dx, yb - i * 3.4), hx("#a8801a"), 200)
        L.fill(ell(x + dx, yb - (i + 1) * 3.4, r, 1.6), hx("#ffe880"))


def saco_moedas(c, x, yb=GY, h=28, cor="#8a7040", simbolo="#f0c040"):
    L = c.L
    L.paint(ell(x, yb - h * 0.42, h * 0.44, h * 0.42), hexa(cor), ld=(-.5, -.8), tones=4, grain=0.3)
    L.paint(poly([(x - 4, yb - h * 0.8), (x + 4, yb - h * 0.8), (x + 7, yb - h * 1.0), (x - 7, yb - h * 1.0)]), hexa(cor), ld=(-.5, -.8), tones=3)
    L.fill(line([(x - 5, yb - h * 0.82), (x + 5, yb - h * 0.82)], 1), hx("#3a2a14"))
    L.fill(ell(x, yb - h * 0.4, 5), hexa(simbolo)); L.fill(ell(x, yb - h * 0.4, 3), hexa(cor))


def fruteira_mesa(c, x, y, w=30):
    L = c.L
    L.paint(ell(x, y, w / 2, 4), hx("#8a5a2a"), ld=(0, -1), tones=3)
    for dx, col in ((-8, "#d03a3a"), (0, "#e8a030"), (8, "#7ab03a"), (-3, "#e8c040"), (4, "#d03a3a")):
        L.fill(ell(x + dx, y - 4 - abs(dx) * 0.1, 4), hexa(col))


def raquetes_neve(c, x, y, cor="#8a6a3a", rede="#3a2a1a"):
    L = c.L
    for sx in (-1, 1):
        px = x + sx * 8
        L.fill(ell(px, y + 16, 8, 16) & ~ell(px, y + 16, 6.4, 14.4), hexa(cor))
        for i in range(-12, 13, 4):
            L.fill(line([(px - 6, y + 16 + i), (px + 6, y + 16 + i)], 1), hexa(rede), 170)
        L.fill(line([(px, y + 0), (px, y + 32)], 1), hexa(rede), 170)
        L.fill(rect(px - 1.5, y + 31, px + 1.5, y + 38), hexa(cor))


def peixes_secos(c, x0, x1, y, n=6, cor="#a8b4c0", seed=1):
    L = c.L; r = _rng(seed)
    L.fill(line([(x0, y), (x1, y + 5)], 1), hx("#3a2a18"))
    for i in range(n):
        t = (i + 0.5) / n; px = x0 + (x1 - x0) * t; py = y + 5 * t
        L.fill(line([(px, py), (px, py + 4)], 1), hx("#3a2a18"))
        L.paint(ell(px, py + 11, 3.4, 8), hexa(cor), ld=(-.5, -.8), tones=3)
        L.fill(poly([(px, py + 18), (px - 3.5, py + 23), (px + 3.5, py + 23)]), hexa(cor))
        L.fill(ell(px, py + 7, 1, 1), hx("#1a1a22"))


def arpao_rack(c, x, yb=GY, h=100, cor="#5a3a22", aco="#aab4c4"):
    L = c.L
    L.fill(rect(x - 14, yb - h * 0.9, x - 11, yb), hexa(cor)); L.fill(rect(x + 11, yb - h * 0.9, x + 14, yb), hexa(cor))
    L.fill(rect(x - 14, yb - h * 0.62, x + 14, yb - h * 0.58), hexa(cor)); L.fill(rect(x - 14, yb - h * 0.3, x + 14, yb - h * 0.26), hexa(cor))
    for dx, ln in ((-4, 1.0), (0, 0.9), (4, 0.95)):
        L.fill(line([(x + dx, yb - h * 0.2), (x + dx, yb - h * ln - 14)], 1), hx("#6a4a2a"))
        L.fill(poly([(x + dx - 3, yb - h * ln - 10), (x + dx, yb - h * ln - 20), (x + dx + 3, yb - h * ln - 10)]), hexa(aco))


def lanterna_oleo(c, x, y, cor="#ffc070", forca=0.4, raio=90, fio=26):
    L = c.L
    L.fill(line([(x, y - fio), (x, y - 6)], 1), hx("#2a2018"))
    L.paint(rect(x - 4, y - 7, x + 4, y + 8), hx("#3a3028"), ld=(0, -1), tones=3)
    L.fill(rect(x - 2.4, y - 4, x + 2.4, y + 5), hexa(cor)); L.fill(ell(x, y - 8, 5, 2.4), hx("#4a4036"))
    c.ilumina(x, y, raio, cor, forca, "PULSO", prof=40, tremor=0.3, glow=0.45)


def ervas_secas(c, x, y, n=4, cor="#7a9a4a", cor2="#c8b060", seed=1):
    L = c.L; r = _rng(seed)
    L.fill(line([(x - 12, y), (x + 12 + n * 3, y)], 1), hx("#3a2a18"))
    for i in range(n):
        px = x - 8 + i * (20 + n * 2) / n
        L.fill(line([(px, y), (px + r.uniform(-1, 1), y + 6)], 1), hx("#3a2a18"))
        for k in range(5):
            L.fill(ell(px + r.uniform(-3, 3), y + 8 + k * 3.2, 2.2, 3.6), hexa(cor if (k + i) % 2 else cor2))


def prateleira_potes(c, x, y, w=90, seed=1, cores=("#c8503a", "#d8b050", "#6a9a4a", "#6a8ad8", "#e8e0d0")):
    L = c.L; r = _rng(seed)
    L.paint(rect(x, y, x + w, y + 4), hx("#5a3a22"), ld=(0, -1), tones=3)
    for sx in (x + 6, x + w - 8):
        L.fill(poly([(sx, y + 4), (sx + 4, y + 4), (sx, y + 12)]), hx("#3a2414"))
    px = x + 6
    while px < x + w - 10:
        hh = r.randint(9, 15); ww = r.randint(6, 9)
        col = r.choice(cores)
        L.paint(rrect(px, y - hh, px + ww, y, 2), hexa(col), ld=(-.5, -.8), tones=3)
        L.fill(rect(px + 1, y - hh - 2, px + ww - 1, y - hh), hx("#3a2a18"))
        px += ww + r.randint(2, 5)


def janela_gelo(c, x, y, w=90, h=70, vidro="#bfe8ff", luz="#9ad8ff"):
    L = c.L
    m = rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10)
    L.paint(rrect(x - w / 2 - 6, y - h / 2 - 6, x + w / 2 + 6, y + h / 2 + 6, 14), hx("#a8c0e0"), ld=(-.4, -.9), tones=4, grain=.3)
    L.paint(m, hexa(vidro), ld=(-.4, -.9), tones=3)
    L.fill(line([(x, y - h / 2), (x, y + h / 2)], 1), hx("#e8f4ff")); L.fill(line([(x - w / 2, y), (x + w / 2, y)], 1), hx("#e8f4ff"))
    L.glow(x, y, w * 0.7, hexa(luz), 0.25)
    for dx in (-0.3, 0.2, 0.35):
        L.fill(line([(x + dx * w, y - h / 2 + 3), (x + dx * w - 8, y - h / 2 + 12)], 1), hx("#ffffff"), 200)


def estante_madeira(c, x, y, w=70, h=90, seed=1, itens=("potes", "livros", "caneca")):
    L = c.L; r = _rng(seed)
    L.paint(rect(x, y, x + w, y + h), hx("#4a2e1c"), ld=(-.5, -.8), tones=3, grain=.3)
    for k in range(3):
        yy = y + 4 + k * (h - 8) / 3
        L.fill(rect(x + 2, yy + (h - 8) / 3 - 4, x + w - 2, yy + (h - 8) / 3 - 2), hx("#6a4a2c"))
        px = x + 5
        while px < x + w - 10:
            ww = r.randint(5, 9); hh = r.randint(8, 18)
            col = r.choice(("#c8503a", "#d8b050", "#6a9a4a", "#6a8ad8", "#e8e0d0", "#8a5a9a"))
            L.fill(rect(px, yy + (h - 8) / 3 - 4 - hh, px + ww, yy + (h - 8) / 3 - 4), hexa(col))
            px += ww + 1


def aplicar_final(AMB, tema):
    """Aplica o reforco registrado para (tema, amb) no dict AMBIENTES do tema (chamar no fim do arquivo do tema)."""
    for nome in list(AMB):
        d = _R.get((tema, nome))
        if not d:
            continue
        a = AMB[nome]
        def seq(f, g, antes=False):
            if g is None: return f
            if antes: return lambda c: (g(c), f(c))
            return lambda c: (f(c), g(c))
        AMB[nome] = dataclasses.replace(
            a, longe=seq(a.longe, d.get("longe")), fundo=seq(a.fundo, d.get("fundo")), chao=seq(a.chao, d.get("chao")),
            meio=seq(a.meio, d.get("meio"), True), frente=seq(a.frente, d.get("frente")),
            vivos=list(a.vivos) + list(d.get("vivos", ())), emissores=list(a.emissores) + list(d.get("emissores", ())))


def reg(tema, amb, **kw):
    _R[(tema, amb)] = kw


# ------------------------------------------------------------------------------------------------ praia / selva
def concha(c, x, yb, r=5, cor="#f0c8d0", cor2="#d8a0b0"):
    L = c.L
    pts = [(x - r, yb), (x - r * 0.8, yb - r * 0.9), (x, yb - r * 1.2), (x + r * 0.8, yb - r * 0.9), (x + r, yb)]
    L.paint(poly(pts), hexa(cor), ld=(-.5, -.8), tones=3)
    for dx in (-0.5, 0, 0.5):
        L.fill(line([(x, yb), (x + dx * r * 1.6, yb - r * 0.95)], 1), hexa(cor2), 200)


def estrela_mar(c, x, y, r=7, cor="#e8683a"):
    L = c.L
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.42
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.6))
    L.paint(poly(pts), hexa(cor), ld=(-.5, -.8), tones=3)
    L.fill(ell(x, y, 1.2, 0.8), hx("#ffe0a0"))


def canoa(c, x, yb=GY, w=90, cor="#8a5a2a", interior="#4a2e14", remo=True):
    L = c.L
    L.paint(poly([(x - w / 2, yb - 16), (x + w / 2, yb - 18), (x + w * 0.38, yb - 3), (x - w * 0.38, yb - 2)]), hexa(cor), ld=(-.4, -.9), tones=4, grain=.3)
    L.fill(ell(x, yb - 16, w * 0.46, 2.4), hexa(interior))
    for dx in (-0.2, 0.2):
        L.fill(rect(x + dx * w - 1, yb - 17, x + dx * w + 1, yb - 3), hx("#6a4a22"), 170)
    if remo:
        L.fill(line([(x + w * 0.1, yb - 20), (x + w * 0.52, yb + 4)], 2), hx("#6a4a22"))
        L.fill(ell(x + w * 0.54, yb + 5, 4, 2.4), hx("#6a4a22"))


def coco_cacho(c, x, y, n=3):
    L = c.L
    for i in range(n):
        L.paint(ell(x + (i - 1) * 4, y + (i % 2) * 3, 4), hx("#6a4a2a"), ld=(-.5, -.8), tones=3)


def tocha_bambu(c, x, yb=GY, h=60, cor_luz="#ff9a3a", forca=0.45, raio=70):
    L = c.L
    L.paint(rect(x - 2, yb - h, x + 2, yb), hx("#a88a4a"), ld=(-1, 0), tones=3)
    for k in range(1, 4):
        L.fill(rect(x - 2, yb - h + k * h / 4, x + 2, yb - h + k * h / 4 + 1), hx("#6a5a2a"))
    L.fill(ell(x, yb - h - 4, 4, 6), hx("#ffcf60")); L.fill(ell(x, yb - h - 3, 2, 3.5), hx("#fff4c0"))
    c.ilumina(x, yb - h - 4, raio, cor_luz, forca, "CHAMA", prof=40, tremor=0.7, glow=0.5)


def rede_frutas(c, x, y, n=3):
    L = c.L
    L.fill(line([(x - 10, y - 12), (x, y), (x + 10, y - 12)], 1), hx("#8a7a4a"))
    for i in range(n):
        L.fill(ell(x + (i - 1) * 4, y + 3 + (i % 2) * 2, 4), hexa(("#e8a030", "#d8503a", "#7ab03a")[i % 3]))


def barraca_praia(c, x, yb=GY, w=120, h=96, cor="#d8503a", cor2="#f4ecd8", poste="#7a5a34"):
    """Barraca de palha/toldo listrado com balcao, para ambientes de praia."""
    L = c.L
    for dx in (-0.45, 0.45):
        L.fill(rect(x + dx * w - 2, yb - h, x + dx * w + 2, yb), hexa(poste))
    n = 8
    for i in range(n):
        x0 = x - w / 2 + i * w / n
        L.paint(poly([(x0, yb - h * 0.82), (x0 + w / n, yb - h * 0.82), (x0 + w / n * 0.5 + (x - (x0 + w / n * 0.5)) * 0.25, yb - h * 1.1)]), hexa(cor if i % 2 == 0 else cor2), ld=(-.5, -.8), tones=3)
        L.fill(ell(x0 + w / n / 2, yb - h * 0.82, w / n / 2, 2.4), hexa(cor if i % 2 == 0 else cor2))
    L.paint(rect(x - w * 0.42, yb - 30, x + w * 0.42, yb), hx("#8a5a2a"), ld=(-.5, -.8), tones=3, grain=.3)
    L.paint(rect(x - w * 0.46, yb - 33, x + w * 0.46, yb - 29), hx("#c89a58"), ld=(0, -1), tones=3)
    for dx, col in ((-12, "#e8503a"), (0, "#f0c030"), (12, "#58b858")):
        L.fill(ell(x + dx, yb - 38, 4, 5), hexa(col)); L.fill(line([(x + dx, yb - 42), (x + dx + 2, yb - 47)], 1), hx("#3a8a3a"))


def abobora(c, x, yb, r=9, cor="#e8803a", cara=True, luz="#ffd060"):
    L = c.L
    L.paint(ell(x, yb - r * 0.8, r, r * 0.82), hexa(cor), ld=(-.5, -.8), tones=4, grain=.2)
    for dx in (-0.5, 0, 0.5):
        L.fill(line([(x + dx * r, yb - r * 1.5), (x + dx * r * 1.1, yb - r * 0.1)], 1), hexa(escuro(hx(cor)) if False else "#a85a1a"), 140)
    L.fill(rect(x - 1, yb - r * 1.75, x + 2, yb - r * 1.4), hx("#3a5a1a"))
    if cara:
        L.fill(poly([(x - r * 0.5, yb - r * 1.1), (x - r * 0.2, yb - r * 1.1), (x - r * 0.35, yb - r * 0.8)]), hexa(luz))
        L.fill(poly([(x + r * 0.5, yb - r * 1.1), (x + r * 0.2, yb - r * 1.1), (x + r * 0.35, yb - r * 0.8)]), hexa(luz))
        L.fill(rect(x - r * 0.45, yb - r * 0.55, x + r * 0.45, yb - r * 0.4), hexa(luz))
        L.glow(x, yb - r * 0.8, r * 2.2, hexa(luz), 0.35)
        c.luz(x, yb - r * 0.8, r * 7, hexa(luz), 0.25, "BRASA")


def gato_preto(c, x, yb, s=1.0, olhos="#d8ff60"):
    L = c.L
    L.paint(ell(x, yb - 8 * s, 8 * s, 8 * s), hx("#14121c"), ld=(-.5, -.8), tones=3)
    L.paint(ell(x + 6 * s, yb - 15 * s, 5 * s, 4.5 * s), hx("#14121c"), ld=(-.5, -.8), tones=3)
    L.fill(poly([(x + 3 * s, yb - 18 * s), (x + 4 * s, yb - 24 * s), (x + 7 * s, yb - 19 * s)]), hx("#14121c"))
    L.fill(poly([(x + 8 * s, yb - 19 * s), (x + 10 * s, yb - 24 * s), (x + 11 * s, yb - 17 * s)]), hx("#14121c"))
    L.fill(line([(x - 7 * s, yb - 4 * s), (x - 15 * s, yb - 12 * s), (x - 13 * s, yb - 20 * s)], 2), hx("#14121c"))
    L.fill(ell(x + 5 * s, yb - 15.5 * s, 1.2 * s, 1.6 * s), hexa(olhos)); L.fill(ell(x + 8.5 * s, yb - 15.5 * s, 1.2 * s, 1.6 * s), hexa(olhos))
    L.glow(x + 7 * s, yb - 15 * s, 8 * s, hexa(olhos), 0.35)


def lapide_cruz(c, x, yb, h=36, cor="#5a5a70"):
    L = c.L
    L.paint(rect(x - 3, yb - h, x + 3, yb), hexa(cor), ld=(-.5, -.8), tones=3, grain=.3)
    L.paint(rect(x - 10, yb - h * 0.72, x + 10, yb - h * 0.6), hexa(cor), ld=(-.5, -.8), tones=3)
    L.shade_add(ell(x, yb, 12, 3), hx("#000000"), 0.3)


def poco_luz(c, x, yb, r=22, pedra="#5a5a68", luz="#7fe8ff"):
    L = c.L
    L.paint(ell(x, yb - 8, r, 8), hexa(pedra), ld=(-.5, -.8), tones=4, grain=.3)
    L.paint(rect(x - r, yb - 20, x + r, yb - 7), hexa(pedra), ld=(-.5, -.8), tones=4, grain=.3)
    L.fill(ell(x, yb - 20, r - 2, 6), hexa(luz)); L.glow(x, yb - 20, r * 1.4, hexa(luz), 0.5)
    c.ilumina(x, yb - 22, 80, luz, 0.3, "PULSO", prof=30, tremor=0.3)
