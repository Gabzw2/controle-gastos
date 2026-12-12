#!/usr/bin/env python3
"""Lazer do DRAGÃO DE FOGO: vulcão.

Vulcão com cratera fumegando (erupção com bombas de lava: evento), rio de lava com fluxos e bolhas, cachoeira de
lava, colunas de basalto, gêisers de fogo (eventos), esqueleto de uma criatura antiga com olhos que brilham, braseiro,
rubis pulsando, pedras flutuando sobre a lava, brasas subindo, cinzas caindo, fumaça, pterodátilo cruzando o céu.
Dia/tarde: céu fumacento avermelhado; noite: céu escuro com lua vermelha, lava e brasas ainda mais vivas.

  /tmp/bvenv/bin/python tools/cenarios/lazer_dragao_fogo.py -o /tmp/cenarios/lazer_dragao_fogo.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, plano, tons  # noqa: E402
from _dragao_lib import (blob, brilho, ciclo, cone, chama, cristal, descarregar, exportar, halo,  # noqa: E402
                         meia_esfera, montanha, parabola, particula, pb)

PALETA = {
    "basalto": tons("5A4A5E", 0.22, 0.40, 0.18),
    "basalto2": tons("352C3B", 0.20, 0.38, 0.15),
    "rocha": tons("8A6256", 0.20, 0.36, 0.22),
    "cinza": tons("8D8590", 0.20, 0.36, 0.20),
    "fumaca": tons("6B5F6C", 0.18, 0.34, 0.12),
    "crosta": tons("A63A22", 0.22, 0.40, 0.20),
    "lava": plano("FF5A14"),
    "lava2": plano("FFA02A"),
    "lava3": plano("FFE27A"),
    "horizonte": plano("E2501C"),
    "ceu_dia": plano("6A2A4C"),
    "ceu_tarde": plano("A8362A"),
    "ceu_noite": plano("180D24"),
    "sol": plano("FFC24A"),
    "lua": plano("FF9C7A"),
    "estrela": plano("FFE6D0"),
    "osso": tons("E6DAC0", 0.20, 0.36, 0.12),
    "rubi": tons("D42A58", 0.22, 0.40, 0.30),
    "rubi_luz": plano("FF5B86"),
    "enxofre": tons("D9C43A", 0.20, 0.36, 0.25),
    "aco": tons("7C7684", 0.22, 0.40, 0.35),
}

RIO_Z = -3.05   # centro do rio de lava
VULCAO = (0.9, -7.3)
CY = 3.35   # altura da cratera


def construir(c: Cena):
    rnd = random.Random(5)
    # ================================================= céu e astros
    for per, ln in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 4.0, -9.5), (44, 20, 0.2), ln), 0, luz=True)
    g = c.grupo("horizonte")  # brilho da lava no horizonte (os 3 períodos)
    c.peca(g, c.caixa((0, 0.35, -9.3), (44, 1.1, 0.1), "horizonte"), 0, luz=True)
    c.peca(g, c.caixa((0, 0.98, -9.3), (44, 0.16, 0.1), "lava2"), 0, luz=True)
    g = c.grupo("sol_dia", pivo=(-3.5, 3.3, -9.2), periodo="dia")
    c.peca(g, c.cilindro((-3.5, 3.3, -9.2), 0.05, 0.55, "sol", eixo="z", segs=24), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.05, ciclos=2)
    g = c.grupo("sol_tarde", pivo=(-2.0, 2.1, -9.2), periodo="tarde")
    c.peca(g, c.cilindro((-2.0, 2.1, -9.2), 0.05, 0.8, "lava2", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    g = c.grupo("lua", periodo="noite")
    c.peca(g, c.cilindro((-2.3, 3.2, -9.2), 0.05, 0.62, "lua", eixo="z", segs=24), 0, luz=True)
    for k, (dx, dy, r) in enumerate(((0.15, 0.1, 0.09), (-0.2, -0.15, 0.07), (0.1, -0.25, 0.05))):
        c.peca(g, c.cilindro((-2.3 + dx, 3.2 + dy, -9.15), 0.05, r, "ceu_noite", eixo="z", segs=10), 0, luz=True)
    for k, (x, y) in enumerate(((-3.8, 3.8), (-0.8, 3.7), (2.4, 3.9), (3.6, 2.9), (4.8, 3.6), (0.5, 2.9))):
        brilho(c, f"estrela{k}", x, y, -9.1, 0.10 + 0.03 * (k % 3), "estrela", [30 + k * 31, 150 + k * 17], periodo="noite", dur=9)
    # nuvens de fumaça no céu (sempre; escurecem à noite)
    for k, (x, y, s) in enumerate(((-3.0, 3.8, 1.1), (1.0, 4.1, 1.4), (4.0, 3.2, 1.0), (-0.5, 2.9, 0.8))):
        g = c.grupo(f"nuvem{k}", pivo=(x, y, -9.0))
        bol = [c.esfera((x + dx * s, y + dy * s, -9.0), r * s, "fumaca", segs=7, aneis=4, escala=(1.2, 0.7, 0.3))
               for dx, dy, r in ((0, 0, 0.55), (0.65, -0.05, 0.42), (-0.6, -0.05, 0.40), (0.2, 0.22, 0.40))]
        c.peca(g, c.juntar_obs(bol), 0)
        ciclo(c, g, T=240, off=k * 80, dx=2.8, modo="sino")
    # pterodátilo cruzando o céu (evento, só silhueta)
    g = c.grupo("pterodatilo", pivo=(-4.5, 2.4, -8.6))
    c.peca(g, c.poligonos([[(-4.8, 2.4, -8.6), (-4.5, 2.3, -8.6), (-4.2, 2.42, -8.6), (-4.5, 2.5, -8.6)],
                            [(-4.5, 2.3, -8.6), (-4.5, 2.5, -8.6), (-3.95, 2.55, -8.6)]], "basalto2"), 0, luz=True)
    c.peca(g, c.poligonos([[(-4.5, 2.5, -8.6), (-4.45, 2.78, -8.6), (-4.7, 2.95, -8.6), (-4.62, 2.5, -8.6)],
                            [(-4.5, 2.3, -8.6), (-4.62, 2.5, -8.6), (-4.35, 2.52, -8.6)]], "basalto2"), 0, luz=True)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (20, 0), (150, 10.0), (LOOP, 10.0)], ("pos", "y"): [(0, 0), (20, 0), (80, 0.5), (150, -0.2), (LOOP, -0.2)],
                       ("esc", "y"): [(q, 1 if (q // 6) % 2 == 0 else 0.45) for q in range(20, 151, 6)] + [(LOOP, 1)],
                       ("vis", "xyz"): [(0, 0), (20, 1), (150, 0), (LOOP, 0)]}, interp="LINEAR")

    # ================================================= montanhas distantes
    g = c.grupo("longe")
    for cx, z, lin, seed in ((-4.5, -7.8, "basalto2", 3), (4.8, -7.8, "basalto2", 8), (0.5, -8.2, "basalto2", 12)):
        c.peca(g, montanha(c, cx, -0.2, 9.5, 2.3, z, lin, picos=4, seed=seed), 0)
    # brilho de lava nas encostas distantes (frestas)
    for x0 in (-6.0, -3.2, 3.0, 5.6):
        c.peca(g, c.tinta([(x0, 0.5, -7.6), (x0 + 0.25, 0.8, -7.6), (x0 + 0.1, 1.2, -7.6), (x0 + 0.4, 1.6, -7.6)], 0.05, linha="lava", afasta=0.0), 0, luz=True)

    # ================================================= vulcão
    vx, vz = VULCAO
    g = c.grupo("vulcao")
    perfil = [(3.2, 0.0), (2.8, 0.58), (2.1, 1.4), (1.4, 2.3), (1.0, 2.95), (0.75, CY)]
    caminho = [(vx, y, vz) for _, y in perfil]
    c.peca(g, c.tubo(caminho, [r for r, _ in perfil], segs=14, linhas="basalto", tampa0=False, tampa1=False), 0.02)
    c.peca(g, c.cilindro((vx, CY - 0.04, vz), 0.01, 0.76, "lava2", segs=14), 0, luz=True)   # lava na cratera
    c.peca(g, c.cilindro((vx, CY - 0.025, vz), 0.01, 0.52, "lava3", segs=12), 0, luz=True)
    # rios de lava escorrendo pela encosta
    def raio_cone(y):
        for (r0, y0), (r1, y1) in zip(perfil, perfil[1:]):
            if y0 <= y <= y1:
                return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
        return perfil[-1][0]
    for k, (th0, dth) in enumerate(((-28, 7), (6, -9), (34, 6), (-52, 5))):
        pts = []
        for i in range(9):
            y = CY - 0.05 - i * 0.40
            if y < 0.1:
                break
            th = math.radians(th0 + dth * math.sin(i * 1.3 + k))
            r = raio_cone(y) + 0.015
            pts.append((vx + r * math.sin(th), y, vz + r * math.cos(th)))
        c.peca(g, c.tinta(pts, 0.11 - 0.012 * k, normal=(0.2 * math.sin(math.radians(th0)), 0.7, 0.9), afasta=0.0, linha="lava"), 0, luz=True)
    for xs in (-0.34, 0.2, 0.7):
        c.peca(g, blob(c, (vx + xs * 1.8, CY - 0.1, vz + 0.72), 0.12, "basalto2", seed=int(xs * 10) + 3, segs=5, aneis=3), 0.0)

    # fumaça e fogo da cratera
    for k in range(3):
        gg = c.grupo(f"pluma{k}", pivo=(vx, CY + 0.1, vz))
        bol = [c.esfera((vx + dx, CY + 0.1 + dy, vz + 0.05), r, "fumaca", segs=7, aneis=4) for dx, dy, r in ((0, 0, 0.55), (0.36, 0.12, 0.40), (-0.36, 0.08, 0.36))]
        c.peca(gg, c.juntar_obs(bol), 0.0)
        ciclo(c, gg, T=240, off=k * 80, dy=2.0, dx=-0.9 + 0.4 * k, modo="sino", onda=(0.12, 2))
    g = c.grupo("cratera_glow", pivo=(vx, CY, vz + 0.2))
    c.peca(g, c.esfera((vx, CY - 0.03, vz + 0.2), 0.62, "lava3", segs=10, aneis=5, escala=(1.0, 0.5, 0.4)), 0, luz=True)
    c.chaves_multi(g, {("esc", "xyz"): [(0, 0.5), (60, 0.55), (150, 0.55), (160, 1.35), (200, 1.0), (215, 0.55), (LOOP, 0.5)]}, interp="LINEAR")
    g = c.grupo("jorro", pivo=(vx, CY - 0.05, vz))   # fonte de lava na erupção (evento)
    for ln, k in (("lava", 1.0), ("lava2", 0.7), ("lava3", 0.4)):
        c.peca(g, c.tubo([(vx, CY - 0.05, vz), (vx, CY + 0.6 * k, vz), (vx, CY + 1.0, vz)], [0.34 * k, 0.26 * k, 0.04], segs=7, linhas=ln, tampa1=False), 0, luz=True)
    c.chaves_multi(g, {("esc", "y"): [(0, 0.01), (148, 0.01), (160, 1.0), (190, 0.8), (205, 0.01), (LOOP, 0.01)],
                       ("esc", "x"): [(0, 0.01), (148, 0.01), (160, 1.0), (190, 0.8), (205, 0.01), (LOOP, 0.01)]}, interp="LINEAR")
    # bombas de lava (erupção)
    alvos = [((-0.4, 0.12, -3.0), 3.6, 152, 196), ((2.6, 0.1, -3.1), 3.0, 158, 200), ((-1.3, 0.1, -2.9), 2.6, 166, 206), ((1.6, 0.1, -2.7), 3.2, 172, 214)]
    for k, ((tx, ty, tz), ap, q0, q1) in enumerate(alvos):
        g = c.grupo(f"bomba{k}", pivo=(vx, CY + 0.1, vz))
        c.peca(g, c.esfera((vx, CY + 0.1, vz), 0.15, "lava2", segs=7, aneis=4), 0, luz=True)
        c.peca(g, c.esfera((vx, CY + 0.1, vz), 0.08, "lava3", segs=6, aneis=3), 0, luz=True)
        px_, py_, pz_ = parabola((vx, CY + 0.1, vz), (tx, ty, tz), ap + 1.0, q0, q1)
        c.chaves_multi(g, {("pos", "x"): [(0, 0), (q0, 0)] + px_[1:] + [(LOOP, px_[-1][1])],
                           ("pos", "y"): [(0, 0), (q0, 0)] + py_[1:] + [(LOOP, py_[-1][1])],
                           ("pos", "z"): [(0, 0), (q0, 0)] + pz_[1:] + [(LOOP, pz_[-1][1])],
                           ("vis", "xyz"): [(0, 0), (q0, 1), (q1, 0), (LOOP, 0)]}, interp="LINEAR")

    # ================================================= penhascos de basalto (colunas hexagonais)
    g = c.grupo("colunas")
    for lado, x0, n in ((1, 1.9, 7), (-1, -2.0, 6)):
        for i in range(n):
            x = x0 * 1.0 + lado * i * 0.36
            if lado == 1 and abs(x - 2.25) < 0.2:
                continue   # vão da cachoeira de lava
            h = 0.7 + 1.5 * (0.5 + 0.5 * math.sin(i * 1.9 + lado)) * (1.0 - 0.07 * i)
            for z, hh in ((-4.95, h), (-4.5, h * 0.55)):
                pb(g, c.cilindro((x, 0, z + 0.04 * (i % 2)), hh, 0.2, "basalto", r_topo=0.19, segs=6, linha_topo="rocha"), 0.012)
    # cachoeira de lava
    c.peca(g, c.caixa((2.25, 1.0, -4.28), (0.30, 2.0, 0.06), "lava"), 0.0, luz=True)
    for k, (dx, T) in enumerate(((-0.07, 60), (0.06, 80))):
        gg = c.grupo(f"lavafall{k}", pivo=(2.25 + dx, 1.0, -4.23))
        c.peca(gg, c.caixa((2.25 + dx, 1.0, -4.23), (0.05, 0.55, 0.01), "lava3"), 0, luz=True)
        ciclo(c, gg, T=T, off=k * 20, dy=-1.55, modo="sino")
    gg = c.grupo("lavafall_espuma", pivo=(2.25, 0.08, -3.95))
    c.peca(gg, c.esfera((2.25, 0.08, -3.95), 0.22, "lava3", segs=8, aneis=4, escala=(1.2, 0.5, 0.8)), 0, luz=True)
    c.oscilar(gg, "esc", "xyz", 0.25, ciclos=4)

    # ================================================= rio de lava
    g = c.grupo("rio")
    c.peca(g, c.caixa((0, 0.0, RIO_Z), (20, 0.07, 1.9), "lava"), 0.0, luz=True)
    c.peca(g, c.caixa((0, 0.0, RIO_Z - 0.35), (20, 0.075, 0.5), "lava2"), 0.0, luz=True)
    for i in range(16):
        x = -7.0 + i * 0.95
        pb(g, blob(c, (x, 0.04, RIO_Z + 1.0), 0.30 + 0.07 * (i % 3), "basalto" if i % 3 else "basalto2", seed=i + 1,
                   esc=(1.4, 0.4, 0.8), segs=6, aneis=4), 0.012)
        pb(g, blob(c, (x + 0.4, 0.12, RIO_Z - 1.0), 0.34 + 0.06 * (i % 2), "basalto2", seed=i + 31, esc=(1.4, 0.7, 0.8), segs=6, aneis=4), 0.0)
    # pedras de apoio no rio
    for i, x in enumerate((-1.9, -1.0, -0.15, 0.7, 1.55)):
        pb(g, blob(c, (x, 0.1, RIO_Z + 0.02 * ((-1) ** i) + 0.1 * math.sin(i)), 0.22, "basalto", seed=60 + i, esc=(1.2, 0.8, 1.0), segs=6, aneis=4), 0.010)
    for k in range(5):   # fluxos claros deslizando
        gg = c.grupo(f"fluxo{k}", pivo=(-1.5 + 0.7 * k, 0.045, RIO_Z + 0.5 - 0.27 * k))
        z = RIO_Z + 0.5 - 0.27 * k
        c.peca(gg, c.caixa((-1.8 + 0.6 * k, 0.045, z), (0.65 - 0.06 * k, 0.012, 0.045), "lava3"), 0, luz=True)
        ciclo(c, gg, T=240 if k % 2 == 0 else 120, off=k * 30, dx=1.8 if k % 2 == 0 else -1.0, modo="sino")
    # bolhas estourando
    for k, (x, zz, q) in enumerate(((-2.3, 0.5, 30), (-0.55, -0.3, 85), (0.5, 0.4, 140), (1.3, -0.5, 200))):
        gg = c.grupo(f"bolha{k}", pivo=(x, 0.05, RIO_Z + zz))
        c.peca(gg, meia_esfera(c, (x, 0.05, RIO_Z + zz), 0.12, "lava3", esc=(1, 0.9, 1), segs=8, aneis=5), 0.0, luz=True)
        q0 = q
        c.chaves_multi(gg, {("esc", "xyz"): [(0, 0.01), (q0 - 20, 0.01), (q0, 1.0), (q0 + 3, 1.35), (q0 + 5, 0.01), (LOOP, 0.01)]}, interp="LINEAR")
    # pedras flutuando sobre a lava
    for k, (x, y, z, r) in enumerate(((-1.0, 1.0, -3.0, 0.20), (1.0, 1.55, -3.2, 0.25), (-2.5, 1.6, -3.4, 0.18))):
        gg = c.grupo(f"flutua{k}", pivo=(x, y, z))
        c.peca(gg, blob(c, (x, y, z), r, "basalto", seed=80 + k, esc=(1.2, 0.8, 1.0), segs=6, aneis=4), 0.010)
        c.peca(gg, c.esfera((x, y - r * 0.55, z), r * 0.55, "lava2", segs=6, aneis=3, escala=(1, 0.5, 1)), 0, luz=True)
        c.oscilar_multi(gg, [("pos", "y", 0.10, 1, k * 0.33), ("rot", "y", 12, 1, k * 0.2), ("rot", "z", 5, 2, k * 0.4)])

    # ================================================= chão de basalto + rachaduras brilhantes
    g = c.grupo("chao")
    c.peca(g, c.caixa((0, -0.1, 0.0), (22, 0.2, 5.6), "basalto2"), 0.0)
    c.peca(g, c.caixa((0, -0.1, -2.2), (22, 0.2, 0.6), "basalto"), 0.0)
    g = c.grupo("rachaduras")
    for k, pts in enumerate(([(-1.2, 0, -2.1), (-1.4, 0, -1.6), (-1.1, 0, -1.2), (-1.5, 0, -0.9), (-1.35, 0, -0.5)],
                             [(0.9, 0, -2.1), (0.7, 0, -1.7), (1.0, 0, -1.3), (0.8, 0, -0.9)],
                             [(2.3, 0, -2.1), (2.0, 0, -1.5), (2.4, 0, -1.0), (2.1, 0, -0.3), (2.3, 0, 0.2)],
                             [(-2.8, 0, -2.1), (-2.5, 0, -1.4), (-2.9, 0, -0.8), (-2.6, 0, 0.0)],
                             [(0.1, 0, -2.1), (0.25, 0, -1.8), (0.05, 0, -1.55)],
                             [(-1.4, 0, -1.6), (-1.9, 0, -1.4), (-2.2, 0, -1.55)])):
        c.peca(g, c.tinta(pts, 0.05 if k < 4 else 0.035, normal=(0, 1, 0), linha="lava"), 0, luz=True)
        c.peca(g, c.tinta(pts, 0.018, normal=(0, 1, 0), linha="lava3", afasta=0.007), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.03, ciclos=3)
    g = c.grupo("circulo")
    anel = [(1.1 * math.cos(a), 0.0, 0.05 + 0.72 * math.sin(a)) for a in [i * 2 * math.pi / 36 for i in range(37)]]
    c.peca(g, c.tinta(anel, 0.05, normal=(0, 1, 0), linha="lava"), 0, luz=True)
    anel2 = [(0.93 * math.cos(a), 0.0, 0.05 + 0.6 * math.sin(a)) for a in [i * 2 * math.pi / 36 for i in range(37)]]
    c.peca(g, c.tinta(anel2, 0.018, normal=(0, 1, 0), linha="lava3", afasta=0.007), 0, luz=True)
    for k in range(12):
        a = 2 * math.pi * k / 12 + 0.2
        c.peca(g, c.tinta([(1.22 * math.cos(a), 0, 0.05 + 0.82 * math.sin(a)), (1.34 * math.cos(a), 0, 0.05 + 0.92 * math.sin(a))], 0.035, normal=(0, 1, 0), linha="lava2"), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.025, ciclos=2)
    g = c.grupo("rachaduras2")
    for pts in ([(-3.4, 0, 0.9), (-2.6, 0, 0.6), (-2.0, 0, 0.8), (-1.4, 0, 0.5), (-1.25, 0, 0.1)],
                [(3.4, 0, 0.8), (2.6, 0, 0.5), (2.1, 0, 0.7), (1.5, 0, 0.3), (1.3, 0, -0.1)],
                [(-0.4, 0, 1.1), (-0.9, 0, 0.9), (-1.1, 0, 0.5)], [(0.6, 0, 1.1), (1.0, 0, 0.85), (1.15, 0, 0.4)]):
        c.peca(g, c.tinta(pts, 0.04, normal=(0, 1, 0), linha="lava"), 0, luz=True)
        c.peca(g, c.tinta(pts, 0.014, normal=(0, 1, 0), linha="lava3", afasta=0.007), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.03, ciclos=3, fase=0.4)
    # totem com crânio e bandeiras rasgadas
    tx, tz = -1.05, -1.85
    g = c.grupo("totem")
    c.peca(g, c.tubo([(tx, 0, tz), (tx, 0.9, tz), (tx + 0.02, 1.6, tz)], [0.07, 0.055, 0.045], segs=6, linhas="basalto2"), 0.008)
    sk = [c.esfera((tx, 1.68, tz), 0.11, "osso", segs=7, aneis=5, escala=(1, 0.9, 1)), c.caixa((tx, 1.63, tz + 0.1), (0.09, 0.07, 0.12), "osso", chanfro=0.02)]
    c.peca(g, c.juntar_obs(sk), 0.007)
    for sgn in (-1, 1):
        c.peca(g, cone(c, (tx + sgn * 0.08, 1.72, tz), 0.2, 0.03, "osso", segs=5, eixo=(sgn * 0.7, 0.7, 0)), 0.005)
        c.peca(g, c.esfera((tx + sgn * 0.05, 1.7, tz + 0.1), 0.025, "preto", segs=5, aneis=3), 0)
    c.peca(g, c.cilindro((tx - 0.25, 1.35, tz), 0.5, 0.012, "basalto2", eixo="x", segs=4), 0)
    for k, (dx, ln) in enumerate(((-0.2, "crosta"), (0.2, "lava"))):
        gg = c.grupo(f"bandeira{k}", pivo=(tx + dx, 1.45, tz))
        def ond(u, v, dx=dx):
            return (tx + dx + (u - 0.5) * 0.17, 1.45 - v * 0.55, tz + 0.02 * math.sin(v * 6 + u * 3))
        c.peca(gg, c.solidify(c.folha(ond, 3, 8, ln), 0.012), 0.005)
        c.oscilar_multi(gg, [("rot", "z", 9, 2, k * 0.3), ("rot", "x", 6, 3, k * 0.1)])
    # pedrinhas e espetos de obsidiana nas bordas
    g = c.grupo("pedras")
    for i, (x, z, r) in enumerate(((-2.7, 0.3, 0.16), (2.9, 0.1, 0.18), (-3.4, -0.9, 0.22), (3.5, -1.0, 0.2), (-2.2, 1.0, 0.12),
                                   (2.0, 0.9, 0.13), (-1.6, -1.8, 0.14), (1.7, -1.9, 0.14))):
        pb(g, blob(c, (x, 0.05, z), r, "basalto", seed=100 + i, esc=(1.2, 0.7, 1.0), segs=5, aneis=3), 0.008)
    pb(g, c.cilindro((0.55, 0, -1.3), 0.30, 0.28, "basalto", r_topo=0.26, segs=6, linha_topo="rocha"), 0.010)
    for i, (x, z, h) in enumerate(((-2.45, -0.15, 0.62), (-2.65, 0.1, 0.4), (2.7, -0.2, 0.7), (2.5, 0.05, 0.42), (3.2, -0.5, 0.5))):
        pb(g, cone(c, (x, 0, z), h, 0.11, "basalto2", segs=5), 0.010)
    for i in range(14):
        a = i * 0.9
        x = (-3.9 if i % 2 else 3.9) * (0.8 + 0.3 * ((i * 7) % 4) / 3) * (1 if i < 10 else 0.6)
        z = -0.6 + 1.9 * ((i * 5) % 7) / 6
        pb(g, blob(c, (x, 0.07, z), 0.12 + 0.06 * (i % 3), "basalto" if i % 2 else "basalto2", seed=200 + i, esc=(1.3, 0.7, 1), segs=5, aneis=3), 0.008)

    # ================================================= esqueleto de uma criatura antiga (esquerda)
    g = c.grupo("ossos")
    rx0, rz = -2.35, -1.05
    for i in range(6):
        x = rx0 + i * 0.2
        h = 0.78 - 0.06 * abs(i - 2.5)
        caminho = []
        for t in range(0, 7):
            a = math.pi * t / 6 * 0.95
            caminho.append((x, 0.02 + h * math.sin(a), rz + 0.36 * math.cos(a)))
        pb(g, c.tubo(caminho, [0.04, 0.035, 0.033, 0.03, 0.028, 0.026, 0.02], segs=4, linhas="osso", tampa0=True, tampa1=True), 0.007)
    c.peca(g, c.tubo([(rx0 - 0.2, 0.05, rz), (rx0 + 0.5, 0.07, rz), (rx0 + 1.2, 0.05, rz), (rx0 + 1.8, 0.02, rz - 0.15)],
                     [0.06, 0.06, 0.05, 0.03], segs=5, linhas="osso"), 0.008)
    for k in range(7):
        c.peca(g, c.esfera((rx0 - 0.15 + k * 0.32, 0.08, rz + 0.01), 0.07, "osso", segs=5, aneis=3), 0.006)
    # crânio
    sx, sy, sz = -1.3, 0.0, -0.3
    cr = [c.esfera((sx, sy + 0.2, sz), 0.20, "osso", segs=8, aneis=6, escala=(1.0, 0.85, 1.15)),
          c.caixa((sx, sy + 0.14, sz + 0.28), (0.20, 0.13, 0.30), "osso", chanfro=0.04),
          c.caixa((sx, sy + 0.05, sz + 0.26), (0.18, 0.06, 0.28), "osso", chanfro=0.02)]
    c.peca(g, c.juntar_obs(cr), 0.009)
    for sgn in (-1, 1):
        c.peca(g, cone(c, (sx + sgn * 0.12, sy + 0.34, sz - 0.08), 0.34, 0.05, "osso", segs=5, eixo=(sgn * 0.5, 0.7, -0.5)), 0.007)
        c.peca(g, c.esfera((sx + sgn * 0.13, sy + 0.24, sz + 0.12), 0.055, "preto", segs=6, aneis=4), 0)
        c.peca(g, c.esfera((sx + sgn * 0.045, sy + 0.17, sz + 0.43), 0.02, "preto", segs=5, aneis=3), 0)
    for k in range(6):
        c.peca(g, cone(c, (sx - 0.075 + k * 0.03, sy + 0.095, sz + 0.395 - 0.01 * abs(k - 2.5)), 0.045, 0.012, "osso", segs=4, eixo=(0, -1, 0)), 0)
    g = c.grupo("olhos_cranio", pivo=(sx, sy + 0.24, sz + 0.17))   # olhos que brilham
    for sgn in (-1, 1):
        c.peca(g, c.esfera((sx + sgn * 0.13, sy + 0.24, sz + 0.145), 0.032, "lava2", segs=6, aneis=4), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.25, ciclos=4)

    # ================================================= braseiro, rubis, enxofre (direita)
    bx, bz = 1.15, -0.85
    g = c.grupo("braseiro")
    c.peca(g, meia_esfera(c, (bx, 0.50, bz), 0.24, "aco", cima=False, esc=(1, 0.8, 1), segs=10, aneis=6), 0.010)
    c.peca(g, c.toro((bx, 0.50, bz), 0.24, 0.02, "basalto2", segs=14, segs_tubo=4), 0.0)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        c.peca(g, cone(c, (bx + 0.22 * math.sin(a), 0, bz + 0.22 * math.cos(a)), 0.50, 0.035, "basalto2", segs=4, r_topo=0.02,
                       eixo=(-0.2 * math.sin(a), 1, -0.2 * math.cos(a))), 0.006)
    c.peca(g, c.esfera((bx, 0.50, bz), 0.2, "lava2", segs=8, aneis=3, escala=(1, 0.35, 1)), 0, luz=True)
    chama(c, "chama_braseiro", (bx, 0.52, bz), 0.42, 0.17, ("lava", "lava2", "lava3"), ciclos=8)
    for k in range(3):
        particula(c, f"fagulha{k}", (bx - 0.05 + 0.05 * k, 0.8, bz), 0.025, "lava3", dy=1.0, dx=0.2 * (k - 1), off=k * 50, T=120 if k else 240,
                  onda=(0.06, 3), forma="estrela")
    rubis = [(1.85, -1.25, 0.62, 4, (0, 0, 8)), (2.05, -1.1, 0.42, 3, (0, 0, -15)), (1.7, -1.05, 0.34, 3, (-10, 0, 20)), (2.2, -1.4, 0.5, 4, (0, 0, 12))]
    for i, (x, z, h, w, rot) in enumerate(rubis):
        pass
    g = c.grupo("rubis", pivo=(1.95, 0.3, -1.2))
    for x, z, h, w, rot in rubis:
        c.peca(g, cristal(c, (x, 0, z), h, 0.08 + 0.01 * w, "rubi", rot=rot), 0.008)
    c.peca(g, blob(c, (1.95, 0.05, -1.2), 0.2, "basalto", seed=9, esc=(1.8, 0.5, 1.2), segs=6, aneis=3), 0.0)
    c.oscilar(g, "esc", "xyz", 0.025, ciclos=2)
    g = c.grupo("rubis_luz", pivo=(1.85, 0.4, -1.1))
    c.peca(g, cristal(c, (1.85, 0.0, -1.1 + 0.07), 0.3, 0.035, "rubi_luz", rot=(0, 0, 8)), 0, luz=True)
    c.peca(g, cristal(c, (2.05, 0.0, -1.0 + 0.07), 0.2, 0.03, "rubi_luz", rot=(0, 0, -15)), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.12, ciclos=3)
    brilho(c, "brilho_rubi0", 1.75, 0.75, -1.0, 0.09, "estrela", [40, 130, 205])
    brilho(c, "brilho_rubi1", 2.12, 0.55, -0.95, 0.07, "estrela", [85, 170])
    # cristais de enxofre
    g = c.grupo("enxofre")
    for i, (x, z, h) in enumerate(((-0.95, -1.7, 0.22), (-1.1, -1.6, 0.16), (-0.8, -1.55, 0.12), (0.55, -1.7, 0.16), (0.7, -1.62, 0.1))):
        pb(g, cristal(c, (x, 0, z), h, 0.04, "enxofre", rot=(0, 0, (-1) ** i * 12), segs=5), 0.006)
    descarregar(c)

    # ================================================= gêisers de fogo (eventos), fumaça de fendas, brasas e cinzas
    for nome, (x, z), esc_, (a, b, d) in (("gejser_a", (1.55, -1.7), 1.0, (90, 104, 140)), ("gejser_b", (-1.8, -1.85), 0.7, (10, 22, 46))):
        gg = c.grupo(f"{nome}_boca")
        c.peca(gg, c.toro((x, 0.03, z), 0.20 * esc_, 0.06, "basalto2", segs=10, segs_tubo=4), 0.0)
        c.peca(gg, c.cilindro((x, 0.01, z), 0.03, 0.17 * esc_, "lava2", segs=10), 0, luz=True)
        g = c.grupo(nome, pivo=(x, 0.03, z))
        for ln, k in (("lava", 1.0), ("lava2", 0.72), ("lava3", 0.42)):
            c.peca(g, c.tubo([(x, 0.03, z), (x, 0.6 * esc_ * k + 0.03, z), (x, 1.6 * esc_, z)], [0.17 * esc_ * k, 0.13 * esc_ * k, 0.01], segs=7,
                             linhas=ln, tampa1=False), 0, luz=True)
        c.chaves_multi(g, {("esc", "y"): [(0, 0.01), (a - 4, 0.01), (a + 6, 1.0), (b + 8, 0.9), (d, 0.01), (LOOP, 0.01)],
                           ("esc", "x"): [(0, 0.01), (a - 4, 0.01), (a + 6, 1.0), (b + 8, 0.7), (d, 0.01), (LOOP, 0.01)]}, interp="LINEAR")
        for k in range(3):
            gg = c.grupo(f"{nome}_fagulha{k}", pivo=(x, 0.5, z))
            c.peca(gg, c.esfera((x, 0.5, z), 0.035, "lava3", segs=5, aneis=3), 0, luz=True)
            px_, py_, pz_ = parabola((x, 0.5, z), (x + (k - 1) * 0.55, 0.05, z + 0.25 * (k - 1)), 0.9, a + 10 + k * 3, a + 36 + k * 3)
            c.chaves_multi(gg, {("pos", "x"): [(0, 0), (a + 10 + k * 3, 0)] + px_[1:] + [(LOOP, px_[-1][1])],
                                ("pos", "y"): [(0, 0), (a + 10 + k * 3, 0)] + py_[1:] + [(LOOP, py_[-1][1])],
                                ("pos", "z"): [(0, 0), (a + 10 + k * 3, 0)] + pz_[1:] + [(LOOP, pz_[-1][1])],
                                ("vis", "xyz"): [(0, 0), (a + 10 + k * 3, 1), (a + 36 + k * 3, 0), (LOOP, 0)]}, interp="LINEAR")
    for k, (x, z) in enumerate(((-3.0, -1.6), (3.0, -1.5))):
        gg = c.grupo(f"fenda{k}")
        c.peca(gg, c.toro((x, 0.03, z), 0.15, 0.05, "basalto2", segs=8, segs_tubo=4), 0.0)
        c.peca(gg, c.cilindro((x, 0.01, z), 0.03, 0.13, "lava2", segs=8), 0, luz=True)
        particula(c, f"fumo_fenda{k}", (x, 0.15, z), 0.16, "fumaca", dy=1.4, dx=0.3 * (1 if k else -1), off=k * 60, T=120, luz=False, onda=(0.08, 2))
    for k in range(8):
        x = -3.0 + k * 0.85
        particula(c, f"brasa{k}", (x, 0.15, -2.4 + 1.2 * ((k * 5) % 4) / 3), 0.03 + 0.008 * (k % 3), ["lava2", "lava3", "lava"][k % 3], dy=1.9 + 0.3 * (k % 3),
                  dx=0.5 * (1 if k % 2 else -1), off=(k * 30) % 240, T=240 if k % 2 else 120, onda=(0.14, 3), forma="esfera")
    for k in range(4):
        particula(c, f"cinza{k}", (-2.6 + 1.7 * k, 3.0, -1.3), 0.04, "cinza", dy=-3.1, dx=0.4, off=k * 60, T=240, onda=(0.2, 3), luz=False, forma="flor", gira=300)

    c.ancora("parede", (-2.0, 2.0, -4.2), 0.65)
    c.ancora("teto", (0.0, 2.85, -2.5), 4.2)
    c.ancora("chao_e", (-2.9, 0.0, 0.2), 0.8)
    c.ancora("chao_d", (2.8, 0.0, 0.3), 0.8)
    c.ancora("mesa", (0.55, 0.30, -1.3), 0.45)
    c.ancora("porta", (-0.5, 1.2, -4.3), 0.45)


def main():
    a = args_padrao("lazer_dragao_fogo")
    c = Cena("lazer_dragao_fogo", PALETA)
    construir(c)
    exportar(c, a.saida)


if __name__ == "__main__":
    main()
