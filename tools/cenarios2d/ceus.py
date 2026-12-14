"""CEUS e fundos distantes (camada longe 512x448 opaca; tambem usado na camada fundo para paisagens).

Todas as funcoes recebem o Ctx `c` e pintam em c.L.  Cores: '#rrggbb' ou tupla.  Ver KIT.md.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage as ndi

import pix
from pix import ell, hx, line, noise, poly, rect
from mundo import vgrad
from kit import hexa


def degrade(c, stops, ate=None):
    """Degrade vertical por paradas [(y, cor), ...] (dither) na camada toda (ou ate y=`ate`)."""
    m = np.ones((pix.H, pix.W), bool)
    if ate is not None:
        m[int(ate):] = False
    vgrad(c.L, m, [(y, col if isinstance(col, str) else "#%02x%02x%02x" % tuple(col)) for y, col in stops])


def estrelas(c, n=150, ymax=250, cores=("#cfe8ff", "#ffffff"), x0=0, x1=None, grandes=0, seed=3):
    rng = np.random.default_rng(seed)
    x1 = pix.W if x1 is None else x1
    for _ in range(n):
        sx = int(rng.integers(x0, x1)); sy = int(rng.integers(0, ymax))
        if rng.random() < 1.2 - sy / max(ymax, 1):
            c.L.fill(rect(sx, sy, sx, sy), hexa(cores[int(rng.integers(0, len(cores)))]))
    for _ in range(grandes):
        sx = int(rng.integers(x0 + 8, x1 - 8)); sy = int(rng.integers(8, ymax))
        col = hexa(cores[0])
        c.L.fill(line([(sx - 3, sy), (sx + 3, sy)], 1), col); c.L.fill(line([(sx, sy - 3), (sx, sy + 3)], 1), col)
        c.L.fill(rect(sx, sy, sx, sy), (255, 255, 255)); c.L.glow(sx, sy, 7, col, 0.5)


def nebulosa(c, cores, y0=0, y1=330, seed=1, escala=72, forca=0.55, limiar=0.46, brilho=0.0):
    """Nuvens de gas coloridas (ruido suave, posterizado com dither). Uma camada por cor."""
    L = c.L
    win = np.clip(1 - np.abs((pix.YY - (y0 + y1) / 2) / max(1.0, (y1 - y0) / 2)), 0, 1) ** 0.8
    for i, col in enumerate(cores):
        nz = noise(seed + i * 17, escala, 4)
        a = np.clip((nz - limiar) / 0.26, 0, 1) * win * forca
        q = np.clip(np.floor(a * 6 + (pix.BAYER - 0.5) * 0.8 + 0.5) / 6, 0, 1)
        L.rgb = L.rgb * (1 - q[..., None]) + np.array(hexa(col), np.float32) * q[..., None]
        if brilho:
            L.light += (q ** 2 * brilho)[..., None] * (np.array(hexa(col), np.float32) / 255.0)


def astro(c, x, y, r, cor, luz=(-0.6, -0.7), bandas=(), anel=None, brilho=0.4, raio_brilho=2.2, tones=4, listras=None, seed=0):
    """Planeta/lua/sol com sombreado.  bandas: lista de (dy_rel, esp_rel, cor, forca).  anel: (cor, rx_rel, ry_rel, espessura)."""
    L = c.L
    if brilho:
        L.glow(x, y, r * raio_brilho, hexa(cor), brilho)
    if anel:
        ac, rxr, ryr, esp = anel
        ring = ell(x, y, r * rxr, r * ryr) & ~ell(x, y, r * rxr - esp, r * ryr - esp * 0.6)
        back = ring & (pix.YY < y)
        L.paint(back, hexa(ac), ld=(0, -1), tones=3)
    m = ell(x, y, r)
    L.paint(m, hexa(cor), ld=luz, tones=tones, grain=0.35 if r > 14 else 0, seed=seed, spread=0.9)
    for dy, esp, bc, k in bandas:
        yy = y + dy * r
        L.shade_add(rect(int(x - r - 2), int(yy - esp * r / 2), int(x + r + 2), int(yy + esp * r / 2)) & m, hexa(bc), k)
    if anel:
        front = ring & (pix.YY >= y)
        L.paint(front, hexa(ac), ld=(0, -1), tones=3)
        L.shade_add(ring & (pix.YY >= y) & m, (0, 0, 0), 0.0)


def silhueta(c, base, amp, escala, topo, fundo_, haze=0.4, haze_cor="#ffffff", seed=1, rim=None, y_end=448, rim_k=0.6, rugoso=None):
    """Cordilheira/colinas: ruido 1D define o cume; pintada com degrade vertical + nevoeiro + luz de contorno opcional."""
    n = noise(seed, escala, 3)[0]
    n = (n - n.mean()) / (n.std() + 1e-6)
    r = (base - amp * (0.5 + 0.5 * n)).astype(np.float32)
    if rugoso:
        r = r + (np.random.default_rng(seed).random(pix.W) - 0.5) * rugoso
    R = r[None, :].repeat(pix.H, 0)
    m = (pix.YY >= R) & (pix.YY <= y_end)
    c.L.paint_v(m, hexa(topo), hexa(fundo_), y0=int(r.min()), y1=int(base + 60))
    if rim:
        edge = m & (pix.YY < R + 2)
        c.L.rgb[edge] = c.L.rgb[edge] * (1 - rim_k) + np.array(hexa(rim), np.float32) * rim_k
    if haze:
        c.L.rgb[m] = c.L.rgb[m] * (1 - haze) + np.array(hexa(haze_cor), np.float32) * haze
    return m


def pico(c, px, py, w, base_y, cor, neve=None, luz=(0.9, -0.2), seed=0, brilho=None, haze=0.0, haze_cor="#ffffff"):
    """Pico montanhoso individual (silhueta serrilhada, faces sombreadas, neve)."""
    rr = np.random.default_rng(seed or px)
    pts = [(px - w, base_y)]
    for i in range(1, 12):
        u = i / 12
        yy = base_y - (base_y - py) * (1 - abs(2 * u - 1)) ** 0.9
        pts.append((px - w + 2 * w * u + rr.uniform(-5, 5), yy + rr.uniform(-6, 6) * (1 - abs(2 * u - 1))))
    pts.append((px + w, base_y))
    pk = poly(pts)
    c.L.paint(pk, hexa(cor), ld=luz, tones=4, grain=0.5, seed=px)
    for k in range(7):
        ax = px - w * 0.6 + k * w * 0.2
        c.L.shade_add(line([(ax, py + 40 + k * 8), (ax + 18, base_y)], 2) & pk, (20, 14, 40), 0.45)
    if neve:
        sn = poly([(x, y) for (x, y) in pts if y < py + 24] + [(px + w * 0.05, py + 44), (px - w * 0.05, py + 40)])
        c.L.fill(sn & pk, hexa(neve))
    if brilho:
        c.L.glow(px + 3, py + 8, 38, hexa(brilho), 0.25)
    if haze:
        c.L.rgb[pk] = c.L.rgb[pk] * (1 - haze) + np.array(hexa(haze_cor), np.float32) * haze
    return pk


def nuvem(c, cx, cy, rw, rh, cor, seed=0, luz=(0.2, -1), tones=4, sombra=None):
    m = ell(cx, cy, rw, rh) | ell(cx - rw * 0.4, cy - rh * 0.5, rw * 0.5, rh * 0.8) | ell(cx + rw * 0.3, cy - rh * 0.4, rw * 0.45, rh * 0.7)
    c.L.paint(m, hexa(cor), ld=luz, tones=tones, grain=0.2, seed=seed)
    if sombra:
        c.L.shade_add(m & (pix.YY > cy + rh * 0.2), hexa(sombra), 0.25)
    return m


def nuvens(c, lista, seed=0):
    """lista de (cx, cy, rw, rh, cor)."""
    for i, (cx, cy, rw, rh, col) in enumerate(lista):
        nuvem(c, cx, cy, rw, rh, col, seed + i)


def torres(c, lista, base_y, cor, telhado=None, janelas=None, topo_haze=None):
    """Silhuetas de torres/castelos: lista de (x, largura, altura[, estilo]) estilo: 'ponta' | 'plana' | 'cupula' | 'ameia'."""
    for it in lista:
        x, w, h = it[:3]; est = it[3] if len(it) > 3 else "ponta"
        c.L.fill(rect(x, base_y - h, x + w, base_y + 10), hexa(cor))
        t = hexa(telhado or cor)
        if est == "ponta":
            c.L.fill(poly([(x - 4, base_y - h), (x + w / 2, base_y - h - w * 0.9), (x + w + 4, base_y - h)]), t)
        elif est == "cupula":
            c.L.fill(ell(x + w / 2, base_y - h, w * 0.6, w * 0.55) & (pix.YY <= base_y - h + 2), t)
            c.L.fill(rect(x + w // 2, base_y - h - w * 0.8, x + w // 2, base_y - h - w * 0.4), t)
        elif est == "ameia":
            for k in range(0, int(w), 8):
                c.L.fill(rect(x + k, base_y - h - 6, x + k + 4, base_y - h), hexa(cor))
        if janelas:
            rng = np.random.default_rng(x)
            for yy in range(int(base_y - h + 14), int(base_y - 6), 22):
                if rng.random() < 0.45:
                    jx = x + int(rng.integers(4, max(5, int(w) - 6)))
                    c.L.fill(rect(jx, yy, jx + 2, yy + 4), hexa(janelas))
                    c.L.glow(jx + 1, yy + 2, 7, hexa(janelas), 0.35)


def aurora(c, y0, y1, cores, seed=2, forca=0.5, onda=26, x0=0, x1=None):
    """Cortinas de aurora (luz aditiva): faixas sinuosas com degrade vertical."""
    x1 = pix.W if x1 is None else x1
    X = pix.XX; Y = pix.YY
    for i, col in enumerate(cores):
        ph = seed * 1.7 + i * 2.1
        cen = y0 + (y1 - y0) * (0.35 + 0.15 * i) + onda * np.sin(X / (70 + 25 * i) + ph) + 12 * np.sin(X / 23 + ph * 2)
        alt = (y1 - y0) * (0.45 + 0.1 * np.sin(X / 90 + ph))
        d = (Y - cen) / alt
        a = np.where(d < 0, np.exp(-(d * 2.2) ** 2 * 6), np.exp(-d * 3.2)) * np.clip(1 - np.abs(d), 0, 1)
        strip = 0.8 + 0.2 * np.sin(X * 0.21 + ph * 3 + 3 * np.sin(X / 37.0))
        a = a * strip * forca * ((X >= x0) & (X < x1))
        c.L.light += (a[..., None] * (np.array(hexa(col), np.float32) / 255.0))


def ilhas(c, lista, cor="#5a3a62", topo="#8aa050", luz=(0.7, -0.6), cascata=None):
    """Ilhas flutuantes: lista de (x, y, largura)."""
    for (ix, iy, iw) in lista:
        isl = poly([(ix - iw, iy), (ix + iw, iy), (ix + iw * 0.5, iy + iw * 0.6), (ix, iy + iw * 0.9), (ix - iw * 0.5, iy + iw * 0.5)])
        c.L.paint(isl, hexa(cor), ld=luz, tones=4, grain=0.4, seed=int(ix))
        c.L.fill(rect(ix - iw, iy - 3, ix + iw, iy), hexa(topo))
        if cascata:
            c.L.fill(rect(ix, iy, ix + 1, iy + iw * 1.3), hexa(cascata))


def arvores_silh(c, base_y, cor, n=30, h=(40, 90), larg=(18, 34), tipo="copa", seed=5, x0=0, x1=None, topo=None):
    """Fileira de arvores em silhueta (copa redonda, pinheiro ou bambu)."""
    rng = np.random.default_rng(seed)
    x1 = pix.W if x1 is None else x1
    col = hexa(cor)
    for i in range(n):
        x = rng.uniform(x0, x1); hh = rng.uniform(*h); w = rng.uniform(*larg)
        if tipo == "copa":
            c.L.fill(rect(x - 2, base_y - hh * 0.5, x + 2, base_y + 6), col)
            c.L.fill(ell(x, base_y - hh * 0.65, w * 0.6, hh * 0.38), col)
            c.L.fill(ell(x - w * 0.3, base_y - hh * 0.5, w * 0.4, hh * 0.28), col)
            c.L.fill(ell(x + w * 0.3, base_y - hh * 0.5, w * 0.4, hh * 0.28), col)
        elif tipo == "pinheiro":
            for k in range(4):
                yy = base_y - hh * (0.15 + 0.22 * k)
                ww = w * (1 - 0.2 * k)
                c.L.fill(poly([(x - ww * 0.6, yy), (x, yy - hh * 0.3), (x + ww * 0.6, yy)]), col)
            c.L.fill(rect(x - 1, base_y - hh * 0.2, x + 1, base_y + 6), col)
        elif tipo == "bambu":
            c.L.fill(rect(x - 2, base_y - hh, x + 1, base_y + 6), col)
            for k in range(1, 6):
                yy = base_y - hh * k / 6
                c.L.fill(rect(x - 3, yy, x + 2, yy), tuple(v * 0.6 for v in col))
            for k in range(3):
                yy = base_y - hh * (0.55 + 0.15 * k)
                c.L.fill(poly([(x, yy), (x + w * 0.5, yy - 4), (x + w * 0.5, yy - 1)]), col)
                c.L.fill(poly([(x, yy), (x - w * 0.5, yy - 4), (x - w * 0.5, yy - 1)]), col)
        if topo:
            pass


def chuva_pontos(c, n, ymax, cor, seed=4):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x = rng.uniform(0, pix.W); y = rng.uniform(0, ymax)
        c.L.fill(line([(x, y), (x - 2, y + 7)], 1), hexa(cor))
