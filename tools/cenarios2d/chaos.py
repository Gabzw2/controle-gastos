"""PISOS (camada CHAO 1024x448, alfa) e decalques.  O piso comeca em YH=300 (horizonte do palco) e vai ate y=448;
os pes do mascote ficam em y=392.  Todas recebem o Ctx `c`.
"""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from mundo import YH, floor_tiles
from kit import hexa


def _edge(seed, amp=16, escala=18, y0=YH):
    return (y0 + (noise(seed, escala, 3)[0] - 0.5) * amp).astype(np.float32)


def _cortar(c, edge, rim=None, rim_k=1.0):
    E = edge[None, :].repeat(pix.H, 0)
    m = pix.YY >= E
    c.L.a[~m] = 0; c.L.solid &= m
    if rim:
        r = m & (pix.YY < E + 2)
        c.L.rgb[r] = c.L.rgb[r] * (1 - rim_k) + np.array(hexa(rim), np.float32) * rim_k
    return m


def lajes(c, base=None, tile=92, nrows=9, seed=4, haze=None, borda=None, hi=1.0, joint=0.62):
    """Piso de lajes (interiores).  haze: (cor, forca, profundidade)."""
    base = base or c.pal.get("piso", "#48528a")
    hz = haze if haze is not None else (c.pal.get("neblina", "#1c2142"), 0.55, 60)
    floor_tiles(c.L, YH, base if isinstance(base, str) else "#%02x%02x%02x" % tuple(int(v) for v in base), nrows=nrows, tile=tile, seed=seed,
                haze=hz, hi=hi, joint=joint)
    if borda is not None:
        _cortar(c, _edge(seed + 3), rim=borda)


def terreno(c, base=None, longe_=None, textura="grama", seed=6, amp=16, rim=None, tufos=None, haze=None, pontos=None, bias=0.0):
    """Terreno ao ar livre: ruido + degrade horizontal (longe->perto), borda irregular e luz de contorno.
    textura: grama | neve | terra | areia | rocha | musgo."""
    L = c.L
    base = hexa(base or c.pal.get("piso", "#6a8a3a"))
    longe_c = hexa(longe_ or tuple(v * 0.7 for v in base))
    edge = _edge(seed, amp)
    E = edge[None, :].repeat(pix.H, 0)
    m = pix.YY >= E
    t = np.clip((pix.YY - YH) / (448 - YH), 0, 1)
    rp = np.array(pix.ramp(tuple(base), 5), np.float32)
    nz = noise(seed + 1, 7, 3)
    tone = 1.2 + bias + (nz - 0.5) * 2.4 * (1.0 if bias <= 0 else 0.6) + (t - 0.4) * 0.7
    idx = np.clip(np.floor(tone + (pix.BAYER - 0.5) * 0.9), 0, 4).astype(int)
    img = rp[idx]
    far = np.array(longe_c, np.float32)
    k = np.clip(1 - t * 3.2, 0, 1)[..., None] * 0.6
    img = img * (1 - k) + far * k
    L.rgb[m] = img[m]; L.a[m] = 255; L.solid |= m
    rng = np.random.default_rng(seed)
    if textura == "grama":
        tc = hexa(tufos or tuple(min(255, v * 1.25) for v in base))
        for _ in range(520):
            x = rng.uniform(0, pix.W); y = rng.uniform(YH + 8, 446)
            h = 2 + 5 * (y - YH) / 148
            L.fill(line([(x, y), (x + rng.uniform(-1.5, 1.5), y - h)], 1), tc)
    elif textura == "neve":
        for _ in range(240):
            x = rng.uniform(0, pix.W); y = rng.uniform(YH + 6, 446)
            L.fill(rect(int(x), int(y), int(x) + int(rng.integers(1, 3)), int(y)), (255, 255, 255))
        for _ in range(26):
            x = rng.uniform(0, pix.W); y = rng.uniform(YH + 20, 440)
            L.fill(line([(x - 14, y), (x + 14, y + 1)], 1), tuple(v * 0.85 for v in base))
    elif textura == "rocha":
        for _ in range(60):
            x = rng.uniform(0, pix.W); y = rng.uniform(YH + 6, 440)
            pts = [(x, y)]
            for kk in range(4):
                x += rng.uniform(-8, 9); y += rng.uniform(0, 5); pts.append((x, y))
            L.fill(line(pts, 1), tuple(v * 0.35 for v in base))
    elif textura == "areia":
        for yy in range(YH + 10, 446, 9):
            pts = [(x, yy + 2 * np.sin(x / 30 + yy)) for x in range(0, pix.W + 30, 30)]
            L.shade_add(line(pts, 1), (255, 255, 255), 0.14)
    elif textura == "terra":
        for _ in range(300):
            x = rng.uniform(0, pix.W); y = rng.uniform(YH + 6, 446)
            L.fill(rect(int(x), int(y), int(x) + 1, int(y)), tuple(v * 0.55 for v in base))
    if pontos:
        pc = hexa(pontos[0])
        for _ in range(pontos[1]):
            x = rng.uniform(0, pix.W); y = rng.uniform(YH + 12, 446)
            L.fill(ell(x, y, 1.6, 1.2), pc)
    if haze is not None:
        col, strength, depth = haze
        d = np.clip(1 - (pix.YY - YH) / depth, 0, 1) ** 1.4
        kk = (d * strength)[..., None]
        L.rgb = np.where(m[..., None], L.rgb * (1 - kk) + np.array(hexa(col), np.float32) * kk, L.rgb)
    if rim:
        r = m & (pix.YY < E + 2)
        L.rgb[r] = np.array(hexa(rim), np.float32)
    return m


def piso_nuvem(c, base="#f4f0ff", sombra="#aab4e0", seed=3, rim="#ffffff", n=70):
    """Chao de nuvens: base lisa + bolhas de nuvem na borda superior e manchas."""
    L = c.L
    edge = _edge(seed, 12, 14)
    E = edge[None, :].repeat(pix.H, 0)
    m = pix.YY >= E
    L.paint_v(m, hexa(base), hexa(sombra), y0=YH, y1=448)
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x = rng.uniform(0, pix.W); y = rng.uniform(YH, 440)
        r = rng.uniform(8, 30)
        mm = ell(x, y, r * 1.6, r * 0.45) & m
        L.paint(mm, hexa(base), ld=(0.2, -1), tones=4, grain=0.2, seed=int(x))
    # borda fofa
    for x in range(-10, pix.W + 20, 22):
        y = float(edge[min(pix.W - 1, max(0, x))])
        r = rng.uniform(10, 18)
        L.paint(ell(x, y + 2, r * 1.4, r * 0.55), hexa(base), ld=(0.2, -1), tones=4, grain=0.2, seed=abs(int(x)))
    L.a[pix.YY < E - 14] = 0
    return m


def rocha_vulcanica(c, base="#2a2024", brasa="#ff6a1c", seed=5, rachaduras=22, amp=14, rim="#6a2a1a"):
    """Chao de rocha escura com rachaduras de lava incandescente (luz assada)."""
    m = terreno(c, base=base, longe_=tuple(v * 0.7 for v in hexa(base)), textura="rocha", seed=seed, amp=amp, rim=rim)
    rng = np.random.default_rng(seed + 2)
    for _ in range(rachaduras):
        x = rng.uniform(10, pix.W - 10); y = rng.uniform(YH + 14, 440)
        pts = [(x, y)]
        for k in range(int(rng.integers(3, 7))):
            x += rng.uniform(-18, 20); y += rng.uniform(-3, 7); pts.append((x, y))
        c.L.fill(line(pts, 2) & m, hexa(brasa))
        c.L.fill(line(pts, 1) & m, (255, 220, 120))
        for (px, py) in pts[::2]:
            c.L.glow(px, py, 9, hexa(brasa), 0.14)
    return m


def tabuas(c, base="#6a4428", seed=4, tile=300, nrows=9, haze=None):
    floor_tiles(c.L, YH, base if isinstance(base, str) else "#%02x%02x%02x" % tuple(int(v) for v in base), nrows=nrows, tile=tile, seed=seed, joint=0.5,
                haze=haze if haze is not None else (c.pal.get("neblina", "#201510"), 0.4, 60))


# ------------------------------------------------------------------------------------------------ decalques
def tapete(c, y0=338, y1=440, x0=30, x1=None, cor="#2a2c6a", borda="#c89a3a", faixa="#7a5aa0", losango=("#c89a3a", "#3a3a8a"), passo=44, franjas="#c8b88a", brilho=None):
    x1 = pix.W - 30 if x1 is None else x1
    L = c.L
    L.paint(rect(x0, y0, x1, y1), hexa(cor), ld=(0, -1), tones=3, grain=0.25, seed=9)
    L.fill(rect(x0, y0, x1, y0 + 2), hexa(borda)); L.fill(rect(x0, y1 - 2, x1, y1), hexa(borda))
    L.fill(rect(x0, y0 + 6, x1, y0 + 6), hexa(faixa)); L.fill(rect(x0, y1 - 7, x1, y1 - 7), hexa(faixa))
    cy = (y0 + y1) // 2
    if losango:
        for x in range(x0 + 20, x1 - 10, passo):
            L.fill(poly([(x, cy - 12), (x + 14, cy), (x, cy + 12), (x - 14, cy)]), hexa(losango[0]))
            L.fill(poly([(x, cy - 6), (x + 7, cy), (x, cy + 6), (x - 7, cy)]), hexa(losango[1]))
            if brilho:
                L.glow(x, cy, 14, hexa(brilho), 0.12)
    if franjas:
        for x in range(x0, x1, 4):
            L.fill(rect(x, y0 - 4, x, y0 - 1), hexa(franjas)); L.fill(rect(x, y1 + 1, x, y1 + 4), hexa(franjas))


def aneis_runicos(c, centros, cor="#3ad8f0", cor2="#e8b84a", rx=64, ry=14, y=393, pontos="#9ff0ff", luz=0.08):
    for cx in centros:
        for (rr, rv, w, col, k) in ((rx, ry, 2, cor, 0.6), (rx * 0.78, ry * 0.8, 1, cor2, 0.5)):
            ring = ell(cx, y, rr, rv) & ~ell(cx, y, rr - w, rv - 1)
            c.L.fill(ring, hexa(col)); c.L.glow(cx, y, rr, hexa(col), luz * k, ry=rv * 1.4)
        for i in range(10):
            a = i / 10 * 2 * np.pi
            px, py = cx + np.cos(a) * rx * 0.89, y + np.sin(a) * ry * 0.89
            c.L.fill(rect(int(px) - 1, int(py) - 1, int(px) + 1, int(py) + 1), hexa(pontos))


def poca(c, cx, cy, rx, ry, cor="#2a6aa0", brilho="#bfe8ff", seed=0):
    """Poca/lago raso no piso (elipse com reflexo e ondas)."""
    m = ell(cx, cy, rx, ry)
    c.L.paint_v(m, hexa(brilho), hexa(cor), y0=int(cy - ry), y1=int(cy + ry))
    rng = np.random.default_rng(seed)
    for _ in range(int(rx / 6)):
        x = cx + rng.uniform(-rx * 0.8, rx * 0.8); y = cy + rng.uniform(-ry * 0.7, ry * 0.7)
        c.L.fill(line([(x - 5, y), (x + 5, y)], 1) & m, (255, 255, 255))
    c.L.glow(cx, cy, rx, hexa(brilho), 0.08, ry=ry * 1.3)
    ring = ell(cx, cy, rx + 2, ry + 1) & ~m
    c.L.fill(ring, tuple(v * 0.4 for v in hexa(cor)))


def pedras_caminho(c, y=392, x0=40, x1=984, passo=64, cor="#8a8a96", seed=1):
    rng = np.random.default_rng(seed)
    for x in np.arange(x0, x1, passo):
        rx = rng.uniform(16, 24); ry = rng.uniform(5, 8)
        m = ell(x + rng.uniform(-6, 6), y + rng.uniform(-8, 12), rx, ry)
        c.L.paint(m, hexa(cor), ld=(-0.3, -1), tones=3, grain=0.4, seed=int(x))
