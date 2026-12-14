"""TRABALHO: sala de estrategia / biblioteca arcana draconica (azul-indigo frio + velas quentes + runas ciano)."""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from pix import *  # noqa
from props import *  # noqa

YH = 196  # horizonte (base da parede)
PES = (160, 280)


def bg():
    rng = np.random.default_rng(11)
    L = Layer(opaque=True, bg=hx("#10152e"))
    # parede
    stone_wall(L, 0, YH, base="#2c3158", course=13, seed=3)
    # sombra superior (teto escuro)
    top = np.clip(1 - YY / 90.0, 0, 1) ** 1.4
    L.rgb *= (1 - 0.55 * top)[..., None]
    # janela gotica central (noite com lua)
    cx = 160
    arch = poly([(cx - 52, 150), (cx - 52, 62)]) | rect(cx - 52, 62, cx + 52, 150)
    arch = rect(cx - 52, 60, cx + 52, 160) | ell(cx, 60, 52, 44)
    frame = rect(cx - 60, 56, cx + 60, 160) | ell(cx, 56, 60, 52)
    L.paint(frame, hx("#454b78"), ld=(-0.4, -0.9), tones=4, grain=0.3, seed=5)
    L.paint_v(arch, hx("#0e1f4a"), hx("#2c6a9a"))
    # estrelas e lua
    for _ in range(46):
        sx = rng.integers(cx - 48, cx + 48); sy = rng.integers(20, 150)
        if arch[sy, sx]:
            L.fill(rect(sx, sy, sx, sy), hx("#cfe8ff") if rng.random() < .7 else hx("#ffffff"))
    L.fill(ell(cx + 18, 78, 13), hx("#e8f0ff")); L.shade_add(ell(cx + 22, 76, 11), hx("#a0b8e0"), 0.35)
    L.glow(cx + 18, 78, 40, hx("#9fc4ff"), 0.55)
    # silhueta de dragao voando na janela
    d = [(cx - 30, 108), (cx - 14, 100), (cx - 6, 92), (cx + 6, 98), (cx + 10, 108), (cx + 4, 104), (cx - 6, 110)]
    L.fill(poly([(cx - 34, 112), (cx - 18, 104), (cx - 8, 96), (cx, 104), (cx + 6, 98), (cx + 12, 108), (cx + 24, 106), (cx + 10, 114), (cx - 6, 112), (cx - 22, 116)]) & arch, hx("#0a1228"))
    # vidro: divisorias de chumbo
    for yy in range(70, 160, 22):
        L.fill(rect(cx - 52, yy, cx + 52, yy) & arch, hx("#1a2448"))
    for xx in (cx - 26, cx, cx + 26):
        L.fill(rect(xx, 30, xx, 160) & arch, hx("#1a2448"))
    # luz da janela (facho frio)
    L.shaft([(cx - 40, 100), (cx + 40, 100), (cx + 90, 230), (cx - 90, 230)], hx("#8fb8ff"), 0.20, soft=6)
    # estantes em nichos arqueados
    for (x0, x1) in ((10, 88), (232, 310)):
        niche = rect(x0 - 5, 70, x1 + 5, 190) | ell((x0 + x1) // 2, 70, (x1 - x0) // 2 + 5, 30)
        L.paint(niche, hx("#171428"), ld=(0, -1), tones=3)
        book_rows(L, x0, 82, x1, 188, 5, rng)
        # arco superior com cabecas de livro
        L.paint(arc_band((x0 + x1) // 2, 74, (x1 - x0) // 2 + 6, (x1 - x0) // 2 + 1, 180, 360, 0.62), hx("#454b78"), ld=(-0.3, -1), tones=3)
    # estandartes entre janela e estantes
    banner(L, 98, 30, 22, 66)
    banner(L, 200, 30, 22, 66)
    # mapa-tapecaria grande atras (centro-baixo, discreto)
    # arandelas de parede
    for sx in (96, 224):
        L.fill(rect(sx - 1, 118, sx + 1, 126), hx("#c89a3a"))
        L.fill(rect(sx - 3, 116, sx + 3, 118), hx("#c89a3a"))
        L.fill(poly([(sx, 104), (sx + 3, 112), (sx, 116), (sx - 3, 112)]), hx("#ffd070"))
        L.fill(rect(sx, 108, sx, 112), hx("#fff3c0"))
        L.glow(sx, 110, 38, hx("#ff9c40"), 0.65)
    # cristais embutidos na base da janela
    for dx, h in ((-30, 22), (-18, 32), (24, 28), (36, 20)):
        crystal(L, cx + dx, 160, h, "#4fe0ff", glow=0.5, tilt=dx / 200)
    # rodape
    L.paint(rect(0, YH - 6, W, YH), hx("#3a3f6a"), ld=(0, -1), tones=3)
    # candelabros pendurados no teto (cordas + luz)
    for lx in (50, 270):
        L.fill(rect(lx, 0, lx, 22), hx("#1a1830"))
        L.paint(ell(lx, 24, 10, 3), hx("#c89a3a"), ld=(0, -1), tones=3)
        for k in (-7, 0, 7):
            candle(L, lx + k, 24, h=5, w=2, r=26, k=0.7)
    return L


def chao():
    rng = np.random.default_rng(12)
    L = Layer()
    m = rect(0, YH, W, H)
    wx, wz = floor_coords(YH, scale=1.0)
    wx = wx + 1.6
    # lajes de pedra azulada em perspectiva
    rp = np.array(ramp(hx("#48528a"), 5), np.float32)
    cx_, cz_ = np.floor(wx / 3.2).astype(int), np.floor(wz / 3.2).astype(int)
    hsh = (np.sin(cx_ * 127.1 + cz_ * 311.7) * 43758.5453) % 1.0
    nz = noise(4, 6, 3)
    tone = hsh * 1.4 + 0.9 + (nz - 0.5) * 1.4
    idx = np.clip(np.floor(tone + (BAYER - 0.5) * 0.8), 0, 3).astype(int)
    img = rp[idx]
    fx = (wx / 3.2) % 1.0; fz = (wz / 3.2) % 1.0
    joint = (np.minimum(fx, 1 - fx) < 0.035) | (np.minimum(fz, 1 - fz) < 0.035)
    bev = (fx < 0.09) | (fz < 0.09)
    img[bev & ~joint] = rp[np.minimum(idx + 1, 4)][bev & ~joint]
    img[joint] = rp[0] * 0.65
    L.rgb[m] = img[m]; L.a[m] = 255; L.solid |= m
    # nevoa de distancia (esmaece para a cor da parede)
    dist = np.clip(1 - (YY - YH) / 70.0, 0, 1) ** 1.5
    L.rgb = L.rgb * (1 - dist[..., None] * 0.55) + np.array(hx("#1c2142"), np.float32) * dist[..., None] * 0.55
    # circulo magico em perspectiva (palco do dragao)
    cy = PES[1] - 12
    for (rx, ry, w, col, k) in ((108, 27, 2, "#3ad8f0", 0.85), (96, 24, 1, "#e8b84a", 0.7), (70, 17, 1, "#3ad8f0", 0.6), (46, 11, 1, "#e8b84a", 0.5)):
        ring = ell(160, cy, rx, ry) & ~ell(160, cy, rx - w, ry - max(1, w * ry / rx))
        L.fill(ring, hx(col))
        lt = ndi.gaussian_filter(ring.astype(np.float32), 3)
        L.light += (lt * k * 1.2)[..., None] * (np.array(hx(col), np.float32) / 255)
    # interior do circulo: piso levemente mais claro e frio
    inner = ell(160, cy, 106, 26)
    L.rgb[inner] = L.rgb[inner] * 0.9 + np.array(hx("#2a4a80"), np.float32) * 0.10
    # runas ao redor do anel
    for i in range(16):
        a = i / 16 * 2 * np.pi
        px, py = 160 + np.cos(a) * 84, cy + np.sin(a) * 21
        L.fill(rect(int(px) - 1, int(py) - 2, int(px) + 1, int(py) + 1) & ~rect(int(px), int(py) - 1, int(px), int(py)), hx("#9ff0ff"))
        L.glow(px, py, 8, hx("#3ad8f0"), 0.35)
    # estrela de 6 pontas leve no centro
    # tapete lateral escuro (corredor) esmaecido
    return L


def meio():
    rng = np.random.default_rng(13)
    L = Layer()
    # --- mesa de estrategia (direita)
    tx, ty = 268, 232
    top = poly([(tx - 44, ty - 6), (tx + 44, ty - 6), (tx + 54, ty + 10), (tx - 54, ty + 10)])
    L.paint(poly([(tx - 52, ty + 10), (tx + 52, ty + 10), (tx + 48, ty + 24), (tx - 48, ty + 24)]), hx("#4a2e22"), ld=(-0.2, -1), tones=3)
    for lx in (tx - 44, tx + 40):
        L.paint(rect(lx, ty + 24, lx + 6, ty + 46), hx("#3e271c"), ld=(-1, 0), tones=3)
    L.paint(top, hx("#6a4a30"), ld=(-0.3, -1), tones=3, grain=0.3, seed=8)
    # mapa pergaminho
    mp = poly([(tx - 40, ty - 4), (tx + 38, ty - 4), (tx + 46, ty + 7), (tx - 46, ty + 7)])
    L.paint(mp, hx("#d8c08a"), ld=(-0.2, -1), tones=3, grain=0.25, seed=9)
    for k in range(6):
        L.fill(line([(tx - 36 + k * 3, ty - 1 + (k % 3)), (tx - 20 + k * 11, ty + 4 - (k % 2))], 1), hx("#8a6a3a"))
    L.fill(ell(tx - 12, ty + 1, 5, 2), hx("#6a8a5a")); L.fill(ell(tx + 18, ty + 2, 6, 2), hx("#7a9a6a"))
    # miniaturas / bandeirinhas
    for fx_, c in ((tx - 24, "#d03a4a"), (tx + 8, "#3a8ae0"), (tx + 30, "#e0b050")):
        L.fill(rect(fx_, ty - 14, fx_, ty), hx("#2a2018"))
        L.fill(poly([(fx_ + 1, ty - 14), (fx_ + 8, ty - 11), (fx_ + 1, ty - 8)]), hx(c))
    # esfera hologram + runas
    L.paint(ell(tx, ty - 14, 8), hx("#58d8ff"), ld=(-0.6, -0.8), tones=4)
    L.fill(ell(tx - 3, ty - 17, 2), hx("#e8fbff"))
    L.glow(tx, ty - 14, 34, hx("#4ad0ff"), 0.9)
    L.fill(poly([(tx - 5, ty - 5), (tx + 5, ty - 5), (tx + 3, ty), (tx - 3, ty)]), hx("#c89a3a"))
    # --- atril com livro aberto (esquerda)
    lx = 50
    L.paint(poly([(lx - 6, 246), (lx + 6, 246), (lx + 3, 200), (lx - 3, 200)]), hx("#5a3a28"), ld=(-1, 0), tones=3)
    L.paint(ell(lx, 250, 14, 4), hx("#4a2e22"), ld=(0, -1), tones=3)
    L.paint(poly([(lx - 22, 200), (lx + 22, 200), (lx + 16, 188), (lx - 16, 188)]), hx("#7a5236"), ld=(-0.3, -1), tones=3)
    # paginas abertas (luminosas)
    L.paint(poly([(lx - 20, 198), (lx - 1, 196), (lx - 1, 184), (lx - 17, 186)]), hx("#f0e6c4"), ld=(-0.5, -1), tones=3)
    L.paint(poly([(lx + 1, 196), (lx + 20, 198), (lx + 17, 186), (lx + 1, 184)]), hx("#f6edcf"), ld=(0.5, -1), tones=3)
    for k in range(4):
        L.fill(rect(lx - 16, 188 + k * 2, lx - 5, 188 + k * 2), hx("#9a8a6a"))
        L.fill(rect(lx + 5, 188 + k * 2, lx + 15, 188 + k * 2), hx("#9a8a6a"))
    L.glow(lx, 182, 44, hx("#7fe8ff"), 0.7)
    # --- pilha de pergaminhos/livros no chao esquerda
    for i, (bx, by, bw, c) in enumerate(((86, 262, 22, "#7a2a3a"), (88, 257, 18, "#2c5a6e"), (90, 252, 20, "#8a6a2a"))):
        L.paint(rrect(bx, by, bx + bw, by + 4, 1), hx(c), ld=(-0.3, -1), tones=3)
        L.fill(rect(bx + 2, by + 3, bx + bw - 2, by + 3), hx("#e8e0c0"))
    # --- cristal em pedestal (centro-direita, atras do dragao ficaria; deixa na lateral)
    L.paint(rect(224, 238, 236, 262), hx("#3a3f6a"), ld=(-1, 0), tones=3)
    L.paint(rect(221, 236, 239, 240), hx("#4a5080"), ld=(0, -1), tones=3)
    crystal(L, 230, 236, 24, "#4fe0ff", glow=1.0)
    # --- candelabros altos nas bordas
    candelabra(L, 14, 272, h=70, arms=3)
    # --- runas flutuantes estaticas (apenas brilho base; particulas no codigo)
    outline(L, 0.35)
    return L


def frente():
    rng = np.random.default_rng(14)
    L = Layer()
    # cortinas de veludo nos cantos superiores
    for sgn, x0 in ((1, 0), (-1, 320)):
        pts = [(x0, 0), (x0 + sgn * 46, 0), (x0 + sgn * 34, 30), (x0 + sgn * 22, 62), (x0 + sgn * 10, 92), (x0, 104)]
        m = poly(pts)
        L.paint(m, hx("#6a1a34"), ld=(-0.4 * sgn, -0.6), tones=4, grain=0.4, seed=sgn + 5)
        # dobras verticais
        for k in range(1, 7):
            xx = x0 + sgn * k * 10
            L.shade_add(line([(xx, 0), (xx - sgn * 6, 100)], 2) & m, hx("#2a0818"), 0.45)
        L.fill(ell(x0 + sgn * 14, 56, 4, 6) & m, hx("#e0b050"))
    # pilha de livros desfocada no canto inferior esquerdo
    for i, (bx, by, bw, c) in enumerate(((-6, 312, 76, "#7a2a3a"), (0, 300, 66, "#2f6a4a"), (-4, 289, 60, "#8a6a2a"), (4, 279, 46, "#3a3a7a"))):
        L.paint(rrect(bx, by, bx + bw, by + 12, 3), hx(c), ld=(-0.3, -1), tones=4)
        L.fill(rect(bx + 4, by + 10, bx + bw - 4, by + 11), hx("#e8e0c0"))
    # rolo de pergaminho + tinteiro no canto inferior direito
    L.paint(rrect(250, 296, 330, 322, 10), hx("#d8c08a"), ld=(-0.5, -1), tones=4)
    L.paint(ell(252, 309, 8, 13), hx("#c0a46a"), ld=(-0.8, -0.5), tones=3)
    L.paint(rrect(296, 262, 316, 290, 4), hx("#202a50"), ld=(-0.6, -0.8), tones=4)
    L.fill(line([(310, 262), (322, 238)], 2), hx("#e8e0c0"))
    # bokeh quente
    for _ in range(16):
        x = rng.uniform(0, 320); y = rng.uniform(200, 320)
        r = rng.uniform(3, 7)
        L.glow(x, y, r * 1.4, hx("#ffb86a"), rng.uniform(0.12, 0.3))
    return L


def post():
    """Parametros de pos-processamento por camada."""
    return {
        "bg": dict(blur=lambda y: 0.5 + 1.6 * max(0, 1 - y / 120), bloom=0.9, vignette=0.35),
        "chao": dict(blur=lambda y: 1.2 * max(0, 1 - (y - 196) / 40), bloom=0.9, vignette=0.0),
        "meio": dict(blur=lambda y: 0.0, bloom=0.8, vignette=0.0),
        "frente": dict(blur=lambda y: 3.4, bloom=0.7, vignette=0.0),
    }
