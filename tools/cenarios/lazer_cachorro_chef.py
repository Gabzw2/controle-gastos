#!/usr/bin/env python3
"""Lazer do Cão Chef: cozinha de restaurante. Fogão com panelas (tampa que pula, vapor, chamas), frigideira com panqueca
que vira (evento), forno com luz, coifa, bancada de inox com faca picando (evento) e batedeira, lousa de MENU,
utensílios e panelas pendurados balançando, pendentes, comandas e sino de pedidos, porta vai-e-vem (evento),
temperos, geladeira, janela com céu por período.

  /tmp/bvenv/bin/python tools/cenarios/lazer_cachorro_chef.py -o /tmp/cenarios/lazer_cachorro_chef.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _cachorro_comum import (anim_f, chama, fumaca, janela_t, piscante, poli_chao, retangulo, smooth,  # noqa: E402
                                   texto)

PALETA = {
    "ceu_d": plano("8CD3F5"), "ceu_t": plano("F59A5B"), "ceu_n": plano("1E2A5A"),
    "sol": plano("FFE07A"), "lua": plano("FFF6CF"), "nuvem": plano("FFFFFF"),
    "azulejo": tons("F2F5F0", 0.10, 0.20, 0.0), "mostarda": tons("EBB84A", 0.14, 0.28, 0.15),
    "piso_c": tons("EFEAE0", 0.10, 0.22, 0.0), "piso_e": tons("454B58", 0.18, 0.34, 0.15),
    "inox": tons("B8C4D0", 0.20, 0.38, 0.35), "madeira": tons("A06A42", 0.20, 0.36, 0.18),
    "vermelho": tons("D9443A", 0.18, 0.34, 0.22), "amarelo": tons("F5C730", 0.16, 0.30, 0.22),
    "verde": tons("4FA35A", 0.20, 0.38, 0.22), "laranja": tons("F08A30", 0.16, 0.30, 0.22),
    "branco": tons("F7F4EC", 0.10, 0.22, 0.0), "grafite": tons("3E4452", 0.20, 0.35, 0.18),
    "cobre": tons("C97B3C", 0.20, 0.36, 0.38), "lousa": tons("2E4A3E", 0.18, 0.34, 0.12),
    "vidro": tons("A9DDF0", 0.12, 0.24, 0.3), "telha": tons("C65A32", 0.18, 0.34, 0.20),
    "panq": tons("E8B25A", 0.18, 0.34, 0.25),
    "fogo1": plano("FF8A2A"), "fogo2": plano("FFD25A"), "luz": plano("FFE08A"), "vapor": plano("FFFFFF"),
}

ZP = -1.60


def construir(c: Cena):
    # ============================================================ sala: piso xadrez, parede de azulejo
    g = c.grupo("sala")
    c.peca(g, c.caixa((0, -0.05, 0.3), (9.6, 0.1, 3.8), "piso_c"), 0, plano=True)
    quad = []
    for i in range(-9, 9):
        for j in range(-3, 4):
            if (i + j) % 2 == 0:
                x0, z0 = i * 0.5, j * 0.5 + 0.25
                quad.append([(x0, 0.003, z0), (x0, 0.003, z0 + 0.5), (x0 + 0.5, 0.003, z0 + 0.5), (x0 + 0.5, 0.003, z0)])
    c.peca(g, poli_chao(c, quad, "piso_e"), 0)
    c.peca(g, c.caixa((0, 2.2, ZP - 0.05), (9.4, 4.4, 0.1), "mostarda"), 0, plano=True)
    c.peca(g, c.caixa((0, 0.75, ZP + 0.01), (9.4, 1.5, 0.06), "azulejo"), 0, plano=True)
    for i in range(-19, 20):
        c.peca(g, c.tinta([(i * 0.25, 0.0, ZP + 0.045), (i * 0.25, 1.5, ZP + 0.045)], 0.008, linha="inox"), 0)
    for y in (0.25, 0.5, 0.75, 1.0, 1.25):
        c.peca(g, c.tinta([(-4.6, y, ZP + 0.045), (4.6, y, ZP + 0.045)], 0.008, linha="inox"), 0)
    c.peca(g, c.caixa((0, 1.52, ZP + 0.05), (9.4, 0.06, 0.08), "vermelho"), 0.006)
    c.peca(g, c.caixa((0, 0.05, ZP + 0.05), (9.4, 0.10, 0.06), "grafite"), 0.006)

    # ============================================================ janela com céu por período
    jx, jy, jw, jh = -2.55, 1.95, 1.05, 0.85
    zj = ZP + 0.02
    for per, ceu, lin in (("dia", "ceu_d", None), ("tarde", "ceu_t", None), ("noite", "ceu_n", None)):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((jx, jy, zj), (jw, jh, 0.02), ceu), 0, luz=True)
    for dx, w, h in ((-0.32, 0.26, 0.2), (0.0, 0.3, 0.28), (0.3, 0.24, 0.16)):
        c.peca("sala", c.caixa((jx + dx, jy - jh / 2 + h / 2 + 0.02, zj + 0.03), (w, h, 0.01), "telha"), 0, plano=True)
        c.peca("sala", c.extrudar([(-w / 2, 0), (w / 2, 0), (0, 0.1)], 0.01, "grafite", origem=(jx + dx, jy - jh / 2 + h + 0.02, zj + 0.03)), 0)
    c.peca("ceu_dia", c.cilindro((jx + 0.3, jy + 0.22, zj + 0.012), 0.005, 0.10, "sol", eixo="z", segs=14), 0, luz=True)
    c.peca("ceu_tarde", c.cilindro((jx + 0.0, jy - 0.05, zj + 0.012), 0.005, 0.18, "sol", eixo="z", segs=16), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((jx - 0.25, jy + 0.22, zj + 0.012), 0.005, 0.09, "lua", eixo="z", segs=14), 0, luz=True)
    for k, (x, y) in enumerate(((0.0, 0.28), (0.25, 0.15), (-0.05, 0.12))):
        piscante(c, "ceu_noite", (jx + x, jy + y, zj + 0.02), 0.025, "lua", ciclos=[1, 2, 3][k], fase=k * 0.2, nome=f"estrela{k}", amp=0.5)
    g = c.grupo("nuvem_j", pivo=(jx, jy + 0.2, zj + 0.03), pai="ceu_dia")
    c.peca(g, c.juntar_obs([c.esfera((jx + dx, jy + 0.2 + dy, zj + 0.03), r, "nuvem", segs=8, aneis=4, escala=(1, 0.8, 0.15))
                            for dx, dy, r in ((0, 0, 0.08), (0.09, -0.01, 0.06), (-0.08, -0.01, 0.055))]), 0, luz=True)
    lim = jw / 2 - 0.1
    anim_f(c, g, lambda q: {"px": lerp(-lim, lim, q / LOOP), "s": max(0.001, min(1.0, 5 * min(q / LOOP, 1 - q / LOOP)))}, passo=4)
    gl = c.grupo("janela_luzes", periodo="noite")
    for dx, dy in ((-0.32, 0.12), (0.0, 0.15), (0.3, 0.1)):
        c.peca(gl, retangulo(c, jx + dx, jy - jh / 2 + dy, zj + 0.045, 0.05, 0.06, "luz"), 0, luz=True)
    mold = []
    t = 0.07
    for (cx, cy, w, h) in ((jx, jy + jh / 2 + t / 2, jw + 2 * t, t), (jx, jy - jh / 2 - t / 2, jw + 2 * t, t),
                           (jx - jw / 2 - t / 2, jy, t, jh), (jx + jw / 2 + t / 2, jy, t, jh), (jx, jy, 0.035, jh), (jx, jy, jw, 0.035)):
        mold.append(c.caixa((cx, cy, ZP + 0.05), (w, h, 0.07), "branco"))
    c.peca("sala", c.juntar_obs(mold), 0.010, plano=True)
    c.peca("sala", c.caixa((jx, jy - jh / 2 - 0.09, ZP + 0.12), (jw + 0.25, 0.05, 0.22), "branco"), 0.009)
    c.peca("sala", c.cilindro((jx + 0.3, jy - jh / 2 - 0.065, ZP + 0.12), 0.10, 0.05, "telha", r_topo=0.065, segs=8), 0.006)
    g = c.grupo("manjericao", pivo=(jx + 0.3, jy - jh / 2 + 0.04, ZP + 0.12))
    for k in range(5):
        a = 2 * math.pi * k / 5
        c.peca(g, c.esfera((jx + 0.3 + 0.04 * math.cos(a), jy - jh / 2 + 0.1 + 0.02 * (k % 2), ZP + 0.12 + 0.04 * math.sin(a)), 0.045,
                           "verde", segs=6, aneis=4, escala=(1, 0.7, 1)), 0.004)
    c.oscilar_multi(g, [("rot", "z", 3, 1, 0.0), ("rot", "x", 2, 2, 0.3)])

    # ============================================================ fogão, coifa e panelas
    sx, sz, sh = 1.25, -1.15, 0.65
    g = c.grupo("fogao")
    c.peca(g, c.caixa((sx, sh / 2 - 0.01, sz), (1.8, sh - 0.02, 0.72), "inox", chanfro=0.015), 0.012, plano=True)
    c.peca(g, c.caixa((sx, sh + 0.01, sz), (1.84, 0.04, 0.76), "grafite", chanfro=0.01), 0.008, plano=True)
    c.peca(g, c.caixa((sx, 0.06, sz + 0.36), (1.8, 0.1, 0.02), "grafite"), 0.004)
    c.peca(g, c.caixa((sx - 0.35, 0.26, sz + 0.372), (0.9, 0.34, 0.012), "grafite"), 0.006)   # porta do forno
    c.peca(g, retangulo(c, sx - 0.35, 0.27, sz + 0.382, 0.7, 0.2, "grafite"), 0)
    c.peca(g, c.cilindro((sx - 0.80, 0.42, sz + 0.395), 0.8, 0.014, "inox", eixo="x", segs=6), 0.004)
    for i in range(5):
        c.peca(g, c.cilindro((sx - 0.75 + i * 0.3, 0.55, sz + 0.37), 0.03, 0.03, "grafite", eixo="z", segs=8), 0.003)
        c.peca(g, c.tinta([(sx - 0.75 + i * 0.3, 0.55, sz + 0.405), (sx - 0.75 + i * 0.3 + 0.01, 0.57, sz + 0.405)], 0.008, linha="vermelho"), 0)
    # gaveta/forno2 à direita
    c.peca(g, c.caixa((sx + 0.6, 0.30, sz + 0.372), (0.5, 0.40, 0.012), "inox"), 0.006)
    c.peca(g, c.cilindro((sx + 0.40, 0.45, sz + 0.395), 0.4, 0.014, "grafite", eixo="x", segs=6), 0.004)
    # bocas
    bocas = [(sx - 0.5, sz - 0.12), (sx + 0.5, sz - 0.12), (sx - 0.5, sz + 0.16), (sx + 0.5, sz + 0.16)]
    for bx, bz in bocas:
        c.peca(g, c.toro((bx, sh + 0.035, bz), 0.09, 0.012, "grafite", segs=10, segs_tubo=4), 0.003)
        for a in (0, 90, 180, 270):
            c.peca(g, c.caixa((bx, sh + 0.045, bz), (0.24, 0.012, 0.012), "grafite", rot=(0, a + 45, 0)), 0)
    # coifa + duto
    c.peca(g, c.extrudar([(-0.95, 0), (0.95, 0), (0.55, 0.32), (-0.55, 0.32)], 0.7, "inox", plano="xy", origem=(sx, 1.62, sz - 0.1)),
           0.012, plano=True)
    c.peca(g, c.caixa((sx, 2.17, sz - 0.2), (0.5, 0.9, 0.4), "inox", chanfro=0.01), 0.010, plano=True)
    c.peca(g, c.caixa((sx, 1.605, sz - 0.1), (1.7, 0.02, 0.66), "luz"), 0, luz=True)
    c.peca(g, c.tinta([(sx - 0.75, 1.80, sz + 0.26), (sx + 0.75, 1.80, sz + 0.26)], 0.01, linha="inox"), 0)
    # panela grande (cobre) com tampa que pula
    px, pz = sx - 0.5, sz - 0.12
    c.peca(g, c.cilindro((px, sh + 0.05, pz), 0.20, 0.17, "cobre", r_topo=0.18, segs=12), 0.010)
    for s_ in (-1, 1):
        c.peca(g, c.cilindro((px + s_ * 0.19, sh + 0.19, pz), 0.05, 0.02, "grafite", eixo=(s_, 0, 0), segs=5), 0.004)
    gt = c.grupo("tampa", pivo=(px, sh + 0.25, pz))
    c.peca(gt, c.cilindro((px, sh + 0.25, pz), 0.025, 0.19, "inox", r_topo=0.16, segs=12), 0.007)
    c.peca(gt, c.esfera((px, sh + 0.30, pz), 0.03, "grafite", segs=6, aneis=4), 0.004)

    def f_tampa(q):
        d = 0.0
        r = 0.0
        for t0 in (28, 150):
            if t0 <= q < t0 + 14:
                u = janela_t(q, t0, t0 + 14)
                d = 0.09 * math.sin(math.pi * u) ** 0.8
                r = 12 * math.sin(2 * math.pi * u * 2)
        if q % 12 < 3:
            r += 1.5
        return {"py": d, "rz": r}
    anim_f(c, gt, f_tampa, passo=1)
    # frigideira com panqueca que vira
    fx, fz = sx + 0.5, sz - 0.12
    gf = c.grupo("frigideira", pivo=(fx - 0.18, sh + 0.06, fz))
    c.peca(gf, c.cilindro((fx, sh + 0.05, fz), 0.05, 0.17, "grafite", r_topo=0.20, segs=14), 0.009)
    c.peca(gf, c.cilindro((fx, sh + 0.095, fz), 0.006, 0.16, "panq", segs=14), 0)
    c.peca(gf, c.tubo([(fx + 0.17, sh + 0.08, fz), (fx + 0.50, sh + 0.12, fz + 0.08)], 0.016, segs=6, linhas="madeira"), 0.006)

    def f_fri(q):
        r = 0.0
        for t0 in (84, 204):
            if t0 - 10 <= q < t0:
                r = -6 * smooth(janela_t(q, t0 - 10, t0))
            elif t0 <= q < t0 + 6:
                r = lerp(-6, 14, janela_t(q, t0, t0 + 6))
            elif t0 + 6 <= q < t0 + 28:
                r = 14 * (1 - smooth(janela_t(q, t0 + 6, t0 + 28)))
        return {"rz": r}
    anim_f(c, gf, f_fri, passo=1)
    gp = c.grupo("panqueca", pivo=(fx, sh + 0.11, fz))
    c.peca(gp, c.cilindro((fx, sh + 0.105, fz), 0.022, 0.14, "panq", segs=12), 0.005)
    c.peca(gp, c.cilindro((fx, sh + 0.127, fz), 0.004, 0.115, "amarelo", segs=12), 0)

    def f_panq(q):
        for t0 in (84, 204):
            if t0 <= q < t0 + 26:
                u = janela_t(q, t0, t0 + 26)
                return {"py": 0.62 * math.sin(math.pi * u), "rx": 540 * u, "pz": 0.0, "px": -0.05 * math.sin(math.pi * u)}
        return {"py": 0, "rx": 0, "pz": 0, "px": 0}
    anim_f(c, gp, f_panq, passo=1)
    # chaleira (apita) e caçarola com colher mexendo
    kx, kz = sx + 0.5, sz + 0.16
    c.peca(g, c.cilindro((kx, sh + 0.05, kz), 0.14, 0.10, "vermelho", r_topo=0.07, segs=10), 0.009)
    c.peca(g, c.cilindro((kx, sh + 0.19, kz), 0.05, 0.035, "grafite", segs=6), 0.004)
    c.peca(g, c.toro((kx, sh + 0.18, kz), 0.08, 0.012, "grafite", segs=10, segs_tubo=4, rot=(0, 0, 0)) if False else
           c.tubo([(kx - 0.08, sh + 0.17, kz), (kx, sh + 0.28, kz), (kx + 0.08, sh + 0.17, kz)], 0.01, segs=4, linhas="grafite"), 0.004)
    c.peca(g, c.cilindro((kx - 0.10, sh + 0.12, kz), 0.07, 0.02, "vermelho", eixo=(-1, 0.5, 0), r_topo=0.012, segs=5), 0.004)
    cx_, cz_ = sx - 0.5, sz + 0.16
    c.peca(g, c.cilindro((cx_, sh + 0.05, cz_), 0.11, 0.095, "inox", segs=12), 0.009)
    c.peca(g, c.cilindro((cx_ - 0.10, sh + 0.10, cz_), 0.1, 0.012, "grafite", eixo=(-1, 0.2, 0), segs=5), 0.004)
    c.peca(g, c.cilindro((cx_, sh + 0.158, cz_), 0.006, 0.085, "vermelho", segs=12), 0)
    gc = c.grupo("colher", pivo=(cx_, sh + 0.16, cz_))
    c.peca(gc, c.tubo([(cx_ + 0.03, sh + 0.14, cz_), (cx_ + 0.06, sh + 0.28, cz_ + 0.04)], 0.008, segs=4, linhas="madeira"), 0.004)
    c.peca(gc, c.esfera((cx_ + 0.03, sh + 0.14, cz_), 0.025, "madeira", segs=6, aneis=4, escala=(1, 0.4, 1)), 0.003)
    c.girar(gc, "y", 3)
    # chamas e vapor
    chama(c, "chama_f", (fx, sh + 0.045, fz + 0.15), 0.035, 0.07, "fogo1", "fogo2", ciclos=6, fase=0.0)
    chama(c, "chama_c", (cx_, sh + 0.045, cz_ + 0.12), 0.03, 0.06, "fogo1", "fogo2", ciclos=6, fase=0.4)
    fumaca(c, "vapor_pa", (px, sh + 0.32, pz), "vapor", n=2, alt=0.42, raio=0.05, luz=True)
    fumaca(c, "vapor_ch", (kx - 0.02, sh + 0.30, kz), "vapor", n=2, alt=0.36, raio=0.035, luz=True, deriva=0.03)
    gpuf = c.grupo("puff_tampa", pivo=(px, sh + 0.34, pz))
    c.peca(gpuf, c.esfera((px, sh + 0.34, pz), 0.08, "vapor", segs=7, aneis=4), 0, luz=True)
    anim_f(c, gpuf, lambda q: {"py": 0.3 * janela_t(q, 28 if q < 100 else 150, (28 if q < 100 else 150) + 22),
                               "s": max(0.001, math.sin(math.pi * janela_t(q, 28 if q < 100 else 150, (28 if q < 100 else 150) + 22)) * 1.5)
                               if (28 <= q < 50 or 150 <= q < 172) else 0.001}, passo=2)
    # luz do forno (pulsa) + timer
    gfo = c.grupo("forno_luz", pivo=(sx - 0.35, 0.27, sz + 0.39))
    c.peca(gfo, retangulo(c, sx - 0.35, 0.27, sz + 0.388, 0.62, 0.15, "luz"), 0, luz=True)
    c.peca(gfo, c.tinta([(sx - 0.55, 0.27, sz + 0.39), (sx - 0.15, 0.27, sz + 0.39)], 0.012, linha="cobre"), 0, luz=True)
    c.oscilar(gfo, "esc", "xyz", 0.03, ciclos=4)

    # ============================================================ bancada de inox: faca picando, batedeira
    bx0, bz0, bh = -1.45, -1.12, 0.63
    g = c.grupo("bancada")
    c.peca(g, c.caixa((bx0, bh - 0.03, bz0), (1.7, 0.05, 0.7), "inox", chanfro=0.01), 0.011, plano=True)
    for dx in (-0.8, 0.8):
        c.peca(g, c.caixa((bx0 + dx, (bh - 0.06) / 2, bz0 + 0.3), (0.05, bh - 0.06, 0.05), "inox"), 0.006)
        c.peca(g, c.caixa((bx0 + dx, (bh - 0.06) / 2, bz0 - 0.3), (0.05, bh - 0.06, 0.05), "inox"), 0.006)
    c.peca(g, c.caixa((bx0, 0.14, bz0), (1.66, 0.03, 0.66), "inox"), 0.006)
    for k, (dx, lin) in enumerate(((-0.5, "cobre"), (-0.1, "inox"), (0.4, "vermelho"))):   # panelas na prateleira de baixo
        c.peca(g, c.cilindro((bx0 + dx, 0.155, bz0), 0.16 - 0.02 * k, 0.15 - 0.02 * k, lin, segs=10), 0.007)
    # tábua de corte, legumes
    c.peca(g, c.caixa((bx0 - 0.15, bh, bz0 + 0.05), (0.50, 0.035, 0.30), "madeira", chanfro=0.008), 0.007)
    for k, (dx, lin) in enumerate(((-0.30, "vermelho"), (-0.22, "vermelho"), (-0.05, "laranja"))):
        pass
    c.peca(g, c.esfera((bx0 - 0.32, bh + 0.065, bz0 + 0.05), 0.05, "vermelho", segs=7, aneis=5), 0.005)
    c.peca(g, c.esfera((bx0 - 0.24, bh + 0.055, bz0 + 0.12), 0.045, "vermelho", segs=7, aneis=5), 0.005)
    c.peca(g, c.cilindro((bx0 - 0.30, bh + 0.02, bz0 - 0.03), 0.17, 0.025, "laranja", r_topo=0.004, eixo="x", segs=6), 0.004)
    for k in range(4):   # rodelas já cortadas
        c.peca(g, c.cilindro((bx0 + 0.0 + k * 0.03, bh + 0.02, bz0 + 0.06 + 0.01 * k), 0.012, 0.038, "laranja", segs=7), 0.002)
    c.peca(g, c.esfera((bx0 - 0.1, bh + 0.065, bz0 - 0.03), 0.055, "verde", segs=7, aneis=5), 0.005)
    gk = c.grupo("faca", pivo=(bx0 + 0.15, bh + 0.04, bz0 + 0.05))
    c.peca(gk, c.caixa((bx0 + 0.15, bh + 0.135, bz0 + 0.05), (0.20, 0.10, 0.008), "inox", rot=(0, 0, -6)), 0.004)
    c.peca(gk, c.caixa((bx0 + 0.30, bh + 0.17, bz0 + 0.05), (0.10, 0.025, 0.024), "madeira"), 0.004)

    def f_faca(q):
        if 36 <= q < 76:
            u = (q - 36) / 10.0
            d = abs(math.sin(math.pi * u))
            return {"py": -0.09 * (1 - d) + 0.0, "rz": 14 * d, "px": -0.012 * u}
        return {"py": 0.0, "rz": 0.0, "px": 0.0}
    def f_faca2(q):
        if 26 <= q < 36:
            return {"py": 0.12 * smooth(janela_t(q, 26, 36)), "rz": 0.0}
        if 36 <= q < 76:
            d = abs(math.sin(math.pi * (q - 36) / 10.0))
            return {"py": 0.12 * (1 - d), "rz": 8 * d}
        if 76 <= q < 86:
            return {"py": 0.12 * (1 - smooth(janela_t(q, 76, 86))), "rz": 0.0}
        return {"py": 0.0, "rz": 0.0}
    anim_f(c, gk, f_faca2, passo=1)
    # batedeira (batedor gira)
    mx, mz = bx0 + 0.58, bz0 - 0.02
    c.peca(g, c.cilindro((mx, bh, mz), 0.04, 0.13, "vermelho", segs=10), 0.007)
    c.peca(g, c.caixa((mx - 0.02, bh + 0.22, mz - 0.07), (0.12, 0.38, 0.10), "vermelho", chanfro=0.02), 0.008)
    c.peca(g, c.caixa((mx + 0.05, bh + 0.38, mz - 0.01), (0.30, 0.10, 0.12), "vermelho", chanfro=0.025), 0.008)
    c.peca(g, c.cilindro((mx + 0.06, bh + 0.045, mz + 0.0), 0.12, 0.09, "branco", r_topo=0.115, segs=10), 0.008)
    gw = c.grupo("batedor", pivo=(mx + 0.06, bh + 0.33, mz))
    c.peca(gw, c.cilindro((mx + 0.06, bh + 0.12, mz), 0.21, 0.008, "inox", segs=5), 0.003)
    for k in range(3):
        a = k * math.pi / 3
        c.peca(gw, c.toro((mx + 0.06, bh + 0.15, mz), 0.04, 0.006, "inox", segs=10, segs_tubo=4, rot=(90, math.degrees(a), 0)), 0.002)
    c.girar(gw, "y", 24)

    # ============================================================ geladeira, estante de temperos, porta vai-e-vem
    gx = -3.5
    g = c.grupo("geladeira")
    c.peca(g, c.caixa((gx, 0.95, -1.2), (0.95, 1.9, 0.62), "inox", chanfro=0.02), 0.012, plano=True)
    c.peca(g, c.tinta([(gx - 0.47, 1.28, -0.885), (gx + 0.47, 1.28, -0.885)], 0.012, linha="grafite"), 0)
    c.peca(g, c.cilindro((gx + 0.38, 1.35, -0.88), 0.45, 0.018, "grafite", segs=5), 0.005)
    c.peca(g, c.cilindro((gx + 0.38, 0.55, -0.88), 0.4, 0.018, "grafite", segs=5), 0.005)
    for k, (dx, dy, lin, rt) in enumerate(((-0.2, 1.6, "amarelo", 5), (0.0, 1.5, "vermelho", -4), (-0.15, 1.45, "branco", 3),
                                            (-0.25, 0.8, "verde", -6))):
        c.peca(g, c.caixa((gx + dx, dy, -0.88), (0.14, 0.12, 0.006), lin, rot=(0, 0, rt)), 0.002)
    ex, ey = 2.95, 1.95
    g = c.grupo("estante")
    c.peca(g, c.caixa((ex, ey, ZP + 0.14), (1.0, 0.04, 0.26), "madeira", chanfro=0.008), 0.008)
    c.peca(g, c.caixa((ex, ey - 0.50, ZP + 0.14), (1.0, 0.04, 0.26), "madeira", chanfro=0.008), 0.008)
    for k in range(6):
        lin = ["vermelho", "amarelo", "verde", "laranja", "branco", "vermelho"][k]
        c.peca(g, c.cilindro((ex - 0.42 + k * 0.16, ey + 0.02, ZP + 0.14), 0.15, 0.055, "vidro", segs=7), 0.005)
        c.peca(g, c.cilindro((ex - 0.42 + k * 0.16, ey + 0.02, ZP + 0.14), 0.09, 0.05, lin, segs=7), 0)
        c.peca(g, c.cilindro((ex - 0.42 + k * 0.16, ey + 0.17, ZP + 0.14), 0.03, 0.058, "grafite", segs=7), 0.004)
    for k in range(4):
        c.peca(g, c.cilindro((ex - 0.35 + k * 0.2, ey - 0.48, ZP + 0.14), 0.14, 0.07, ["vermelho", "inox", "cobre", "branco"][k], r_topo=0.06,
                             segs=8), 0.006)
    ga = c.grupo("alho_trancado", pivo=(ex + 0.55, ey - 0.0, ZP + 0.18))
    c.peca(ga, c.tubo([(ex + 0.55, ey, ZP + 0.18), (ex + 0.55, ey - 0.35, ZP + 0.18)], 0.01, segs=4, linhas="verde"), 0.003)
    for k in range(5):
        c.peca(ga, c.esfera((ex + 0.55 + 0.03 * ((-1) ** k), ey - 0.07 - k * 0.065, ZP + 0.18), 0.04, "branco", segs=6, aneis=4), 0.004)
    c.oscilar(ga, "rot", "z", 4, ciclos=2)
    # porta vai-e-vem
    dpx = 3.75
    c.peca("sala", c.caixa((dpx, 1.0, ZP + 0.03), (1.0, 2.0, 0.04), "grafite"), 0.008, plano=True)
    gd = c.grupo("porta_vaivem", pivo=(dpx - 0.45, 1.0, ZP + 0.07))
    c.peca(gd, c.caixa((dpx, 0.98, ZP + 0.07), (0.88, 1.8, 0.05), "inox", chanfro=0.01), 0.010, plano=True)
    c.peca(gd, c.cilindro((dpx, 1.4, ZP + 0.10), 0.01, 0.18, "vidro", eixo="z", segs=14), 0.008)
    c.peca(gd, c.toro((dpx, 1.4, ZP + 0.105), 0.18, 0.015, "grafite", segs=14, segs_tubo=4, rot=(90, 0, 0)), 0.004)
    c.peca(gd, c.caixa((dpx, 0.35, ZP + 0.10), (0.7, 0.28, 0.01), "grafite"), 0.004)
    anim_f(c, gd, lambda q: {"ry": -(26 * math.sin(math.pi * janela_t(q, 110, 150)) ** 1.0 * (1 if q < 160 else 0)
                                  + 18 * math.sin(math.pi * janela_t(q, 185, 215)) ** 1.0 * (1 if q >= 185 else 0))
                             * math.cos(2 * math.pi * (q - 110) / 18.0) * 0.9}, passo=1)

    # ============================================================ lousa de MENU, utensílios, panelas penduradas
    lx, ly = -0.40, 1.98
    g = c.grupo("lousa")
    c.peca(g, c.caixa((lx, ly, ZP + 0.04), (1.1, 0.72, 0.05), "madeira", chanfro=0.012), 0.010, plano=True)
    c.peca(g, c.caixa((lx, ly, ZP + 0.068), (0.98, 0.60, 0.01), "lousa"), 0, plano=True)
    texto(c, g, "MENU", (lx, ly + 0.17, ZP + 0.08), 0.14, "branco", traco=0.02)
    for k in range(3):
        yy = ly - 0.0 - k * 0.11
        c.peca(g, c.tinta([(lx - 0.38, yy, ZP + 0.08), (lx + 0.12 + 0.08 * (k % 2), yy, ZP + 0.08)], 0.012, linha="branco"), 0)
        c.peca(g, c.tinta([(lx + 0.27, yy, ZP + 0.08), (lx + 0.40, yy, ZP + 0.08)], 0.012, linha="amarelo"), 0)
    ch_ = [(lx + 0.34 + 0.05 * math.cos(a), ly + 0.2 + 0.035 * math.sin(a), ZP + 0.08) for a in [i * 2 * math.pi / 10 for i in range(10)]]
    c.peca(g, c.tinta(ch_, 0.01, linha="branco", fechado=True), 0)
    rx_, ry_ = -1.45, 1.68
    c.peca("sala", c.tubo([(rx_ - 0.5, ry_, ZP + 0.1), (rx_ + 0.5, ry_, ZP + 0.1)], 0.012, segs=5, linhas="inox"), 0.005)
    for k, (dx, kind) in enumerate(((-0.4, "concha"), (-0.15, "espatula"), (0.12, "batedor"), (0.38, "concha"))):
        gu = c.grupo(f"utensilio{k}", pivo=(rx_ + dx, ry_, ZP + 0.1))
        x = rx_ + dx
        c.peca(gu, c.tubo([(x, ry_, ZP + 0.1), (x, ry_ - 0.24, ZP + 0.1)], 0.010, segs=5, linhas="madeira"), 0.005)
        if kind == "concha":
            c.peca(gu, c.esfera((x, ry_ - 0.28, ZP + 0.1), 0.05, "inox", segs=7, aneis=5, escala=(1, 0.8, 0.5)), 0.005)
        elif kind == "espatula":
            c.peca(gu, c.caixa((x, ry_ - 0.30, ZP + 0.1), (0.08, 0.13, 0.012), "inox"), 0.005)
        else:
            c.peca(gu, c.toro((x, ry_ - 0.32, ZP + 0.1), 0.04, 0.005, "inox", segs=10, segs_tubo=4, rot=(0, 0, 90)), 0.002)
            c.peca(gu, c.toro((x, ry_ - 0.32, ZP + 0.1), 0.04, 0.005, "inox", segs=10, segs_tubo=4, rot=(90, 0, 0)), 0.002)
        c.oscilar(gu, "rot", "z", 4 + k, ciclos=1 + k % 2, fase=k * 0.2)
    # panelas penduradas (cobre) no varão
    c.peca("sala", c.tubo([(-1.95, 2.36, ZP + 0.2), (-1.0, 2.36, ZP + 0.2)], 0.014, segs=5, linhas="inox"), 0.005)
    for k, dx in enumerate((-1.75, -1.35)):
        gpn = c.grupo(f"panela_pend{k}", pivo=(dx, 2.36, ZP + 0.2))
        c.peca(gpn, c.tubo([(dx, 2.36, ZP + 0.2), (dx, 2.22, ZP + 0.2)], 0.008, segs=4, linhas="grafite"), 0.003)
        c.peca(gpn, c.cilindro((dx, 2.02, ZP + 0.2), 0.13, 0.11, "cobre", r_topo=0.125, segs=10), 0.007)
        c.oscilar(gpn, "rot", "z", 4, ciclos=1, fase=k * 0.4)
    # linguiças penduradas
    gs = c.grupo("linguicas", pivo=(2.95, 2.45, ZP + 0.12))
    c.peca(gs, c.tubo([(2.75, 2.45, ZP + 0.12), (3.15, 2.45, ZP + 0.12)], 0.01, segs=4, linhas="grafite"), 0.003)
    for k in range(4):
        x = 2.8 + k * 0.1
        c.peca(gs, c.tubo([(x, 2.45, ZP + 0.12), (x, 2.30 - 0.02 * (k % 2), ZP + 0.12)], 0.035, segs=6, linhas="telha"), 0.005)
    c.oscilar(gs, "rot", "z", 3, ciclos=2)
    # pendentes
    for k, px_ in enumerate((-0.95, 0.5)):
        pass
    for k, (px_, pz_) in enumerate(((-0.95, -0.95), (0.55, -0.55))):
        gp_ = c.grupo(f"pendente{k}", pivo=(px_, 3.2, pz_))
        c.peca(gp_, c.cilindro((px_, 2.25, pz_), 1.0, 0.008, "grafite", segs=4), 0)
        cup = c.cilindro((px_, 2.05, pz_), 0.20, 0.20, "vermelho", r_topo=0.04, segs=14, tampa=False)
        c.peca(gp_, c.solidify(cup, 0.012), 0.010)
        c.peca(gp_, c.esfera((px_, 2.06, pz_), 0.06, "luz", segs=8, aneis=5), 0, luz=True)
        c.oscilar(gp_, "rot", "z", 2.5, ciclos=2, fase=k * 0.3)

    # ============================================================ janela de pedidos: comandas, sino, relógio-timer
    ox, oy = 2.45, 1.75
    c.peca("sala", c.tubo([(ox - 0.45, oy, ZP + 0.12), (ox + 0.45, oy, ZP + 0.12)], 0.014, segs=5, linhas="inox"), 0.005)
    for k, dx in enumerate((-0.30, -0.06, 0.18, 0.38)):
        gcm = c.grupo(f"comanda{k}", pivo=(ox + dx, oy, ZP + 0.12))
        c.peca(gcm, c.caixa((ox + dx, oy - 0.14, ZP + 0.125), (0.14, 0.26 - 0.03 * (k % 2), 0.006), "branco"), 0.004)
        for r in range(3):
            c.peca(gcm, c.tinta([(ox + dx - 0.05, oy - 0.07 - r * 0.05, ZP + 0.13), (ox + dx + 0.05 - 0.02 * r, oy - 0.07 - r * 0.05, ZP + 0.13)],
                                0.008, linha="grafite" if r else "vermelho"), 0)
        c.oscilar(gcm, "rot", "z", 6, ciclos=1 + k % 2, fase=k * 0.15)
    gb = c.grupo("sino_pedido", pivo=(ox + 0.0, 0.65, ZP + 0.35))
    c.peca("sala", c.caixa((ox, 0.5, ZP + 0.3), (0.5, 0.05, 0.3), "madeira"), 0.007)
    c.peca(gb, c.esfera((ox, 0.58, ZP + 0.3), 0.06, "cobre", segs=8, aneis=4, escala=(1, 0.65, 1)), 0.005)
    c.peca(gb, c.cilindro((ox, 0.62, ZP + 0.3), 0.025, 0.01, "grafite", segs=4), 0)
    anim_f(c, gb, lambda q: {"py": 0.025 * abs(math.sin(math.pi * janela_t(q, 170, 182) * 4)) if 170 <= q < 182 else 0.0,
                             "rz": 6 * math.sin(math.pi * janela_t(q, 170, 182) * 8) if 170 <= q < 182 else 0.0}, passo=1)
    rx, ry, rz = 2.45, 2.85, ZP + 0.06
    c.peca("sala", c.cilindro((rx, 2.30, rz - 0.04), 0.06, 0.26, "vermelho", eixo="z", segs=20), 0.012)
    c.peca("sala", c.cilindro((rx, 2.30, rz + 0.02), 0.01, 0.22, "branco", eixo="z", segs=20), 0)
    for h in range(12):
        a = math.radians(h * 30)
        c.peca("sala", c.tinta([(rx + 0.17 * math.sin(a), 2.30 + 0.17 * math.cos(a), rz + 0.03),
                                (rx + 0.2 * math.sin(a), 2.30 + 0.2 * math.cos(a), rz + 0.03)], 0.012), 0)
    for nome, comp, larg, voltas in (("ponteiro_min", 0.16, 0.016, -4), ("ponteiro_seg", 0.18, 0.007, -10)):
        gh = c.grupo(nome, pivo=(rx, 2.30, rz + 0.05))
        c.peca(gh, c.caixa((rx, 2.30 + comp / 2 - 0.02, rz + 0.05), (larg, comp, 0.008), "vermelho" if "seg" in nome else "grafite"), 0)
        c.girar(gh, "z", voltas)
    c.peca("sala", c.cilindro((rx, 2.30, rz + 0.07), 0.012, 0.02, "ouro" if False else "amarelo", eixo="z", segs=8), 0)

    # ============================================================ chão: caixote de legumes, saco de farinha, panelão
    for (x, z, lin) in ((-2.2, 0.75, "madeira"),):
        c.peca("sala", c.caixa((x, 0.14, z), (0.5, 0.28, 0.36), lin, chanfro=0.01), 0.009, plano=True)
        for k, (dx, dz, cl) in enumerate(((-0.14, -0.06, "vermelho"), (0.0, 0.07, "laranja"), (0.14, -0.04, "verde"), (-0.05, 0.0, "amarelo"))):
            c.peca("sala", c.esfera((x + dx, 0.31, z + dz), 0.075, cl, segs=7, aneis=5), 0.006)
    c.peca("sala", c.cilindro((2.9, 0.0, 0.55), 0.38, 0.22, "inox", segs=14), 0.011)
    c.peca("sala", c.cilindro((2.9, 0.38, 0.55), 0.03, 0.235, "grafite", segs=14), 0.006)
    fumaca(c, "vapor_panelao", (2.9, 0.46, 0.55), "vapor", n=2, alt=0.4, raio=0.06, luz=True)

    # ============================================================ âncoras
    c.ancora("parede", (-2.55, 2.75, ZP + 0.06), 0.5)
    c.ancora("teto", (0.0, 2.8, ZP + 0.25), 3.4)
    c.ancora("chao_e", (-2.0, 0.0, 0.95), 0.85)
    c.ancora("chao_d", (2.4, 0.0, 0.95), 0.85)
    c.ancora("mesa", (bx0 + 0.15, bh + 0.02, bz0 - 0.2), 0.4)
    c.ancora("porta", (dpx, 1.4, ZP + 0.12), 0.45)


def main():
    a = args_padrao("lazer_cachorro_chef")
    c = Cena("lazer_cachorro_chef", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
