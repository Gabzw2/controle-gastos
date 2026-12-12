#!/usr/bin/env python3
"""Lazer do Unicórnio Arco-íris: REINO DAS NUVENS.

Chão de nuvem com estrada de arco-íris, castelo de conto de fadas, arco-íris gigante com brilhos correndo, mar de
nuvens, sol sorridente, balões subindo, borboletas, cachoeira de arco-íris, árvores de algodão-doce, balanço de
coração, mesa de chá, pote de ouro (moedas pulam), fogos de artifício e estrela cadente (eventos).

  /tmp/bvenv/bin/python tools/cenarios/lazer_unicornio_classico.py -o /tmp/cenarios/lazer_unicornio_classico.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _uni_comum import (borboleta, brilho4, ciclo, coracao_pts, estrela, estrela_cadente, estrela_pts, exportar_leve,  # noqa: E402
                        flor, fogos, nuvem_plana, pulso)

ARCO = ["arco1", "arco2", "arco3", "arco4", "arco5", "arco6", "arco7"]
PALETA = {
    "nuvem": ("FFFFFF", "E6DDFA", "C4B4EC", "FFFFFF"),
    "chao": ("EFE3FF", "D7C3F1", "B79FE2", None),
    "arco1": tons("F4566B", 0.18, 0.34, 0.3), "arco2": tons("FF9A45", 0.18, 0.34, 0.3),
    "arco3": tons("FFD93F", 0.16, 0.32, 0.3), "arco4": tons("5ED47F", 0.18, 0.34, 0.3),
    "arco5": tons("4FB6F2", 0.18, 0.34, 0.3), "arco6": tons("6B6DEA", 0.18, 0.34, 0.3),
    "arco7": tons("B96BE8", 0.18, 0.34, 0.3),
    "rosa": tons("F8A3CE", 0.16, 0.30, 0.3),
    "roxo": tons("9B7BE0", 0.18, 0.34, 0.25),
    "menta": tons("A5EBD2", 0.16, 0.30, 0.2),
    "castelo": tons("F8C2E0", 0.14, 0.28, 0.0),
    "azul": tons("7FC4F5", 0.16, 0.30, 0.25),
    "ouro": tons("FFC93C", 0.18, 0.34, 0.35),
    "madeira": tons("A8704A", 0.18, 0.34, 0.15),
    "ceu_dia": plano("8CD5FF"), "ceu_dia2": plano("CDEFFF"),
    "ceu_tarde": plano("C98ADB"), "ceu_tarde2": plano("FFB27E"),
    "ceu_noite": plano("1F1B64"), "ceu_noite2": plano("5A3FA0"),
    "sol": plano("FFE27A"), "lua": plano("FFF6CF"),
    "branco_luz": plano("FFFFFF"), "amarelo_luz": plano("FFE066"), "rosa_luz": plano("FF8FD0"),
    "azul_luz": plano("7FE0FF"),
}

CX_R, R_ARCO, Z_ARCO, YC = 0.0, 4.25, -4.6, -1.0  # arco-íris
CZ = -2.9  # castelo


def ceu(c):
    for per in ("dia", "tarde", "noite"):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 11.0, -9.0), (70, 16, 0.1), f"ceu_{per}"), 0, luz=True)
        c.peca(g, c.caixa((0, -3.0, -8.95), (70, 11.4, 0.1), f"ceu_{per}2"), 0, luz=True)
        # faixa do horizonte em degraus suaves
        c.peca(g, c.caixa((0, 3.3, -8.97), (70, 1.6, 0.1), f"ceu_{per}2"), 0, luz=True)
    # sol sorridente (dia) com raios girando
    sx, sy, sz = -3.4, 3.1, -8.4
    g = c.grupo("sol_disco", pivo=(sx, sy, sz), periodo="dia")
    c.peca(g, c.cilindro((sx, sy, sz), 0.05, 0.85, "sol", eixo="z", segs=28), 0, luz=True)
    for s in (-1, 1):
        c.peca(g, c.esfera((sx + s * 0.28, sy + 0.12, sz + 0.06), 0.07, "preto", segs=8, aneis=5, escala=(0.7, 1.1, 0.3)), 0,
               luz=True)
    c.peca(g, c.tinta([(sx + 0.3 * math.cos(math.radians(a)), sy - 0.12 + 0.22 * math.sin(math.radians(a)), sz + 0.06)
                       for a in range(200, 341, 15)], 0.05, normal=(0, 0, 1), afasta=0.0, linha="preto"), 0, luz=True)
    for s in (-1, 1):
        c.peca(g, c.esfera((sx + s * 0.5, sy - 0.12, sz + 0.06), 0.1, "rosa_luz", segs=8, aneis=5, escala=(1, 0.6, 0.3)), 0,
               luz=True)
    c.oscilar(g, "esc", "xyz", 0.04, ciclos=4)
    g = c.grupo("sol_raios", pivo=(sx, sy, sz - 0.02), periodo="dia")
    for k in range(14):
        a = 2 * math.pi * k / 14
        pts = [(math.cos(a - 0.11) * 1.0, math.sin(a - 0.11) * 1.0), (math.cos(a) * 1.45, math.sin(a) * 1.45),
               (math.cos(a + 0.11) * 1.0, math.sin(a + 0.11) * 1.0)]
        c.peca(g, c.extrudar(pts, 0.03, "sol", origem=(sx, sy, sz - 0.02)), 0, luz=True)
    c.girar(g, "z", -1)
    # sol da tarde, grande e baixo
    g = c.grupo("sol_tarde", pivo=(3.0, 0.9, -8.4), periodo="tarde")
    c.peca(g, c.cilindro((3.0, 0.9, -8.4), 0.05, 1.5, "sol", eixo="z", segs=32), 0, luz=True)
    c.peca(g, c.cilindro((3.0, 0.9, -8.42), 0.05, 2.0, "rosa_luz", eixo="z", segs=32), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.12, ciclos=1)
    # lua crescente (noite) com halo pulsando
    lx, ly = 3.0, 3.3
    g = c.grupo("lua", pivo=(lx, ly, -8.4), periodo="noite")
    c.peca(g, c.cilindro((lx, ly, -8.4), 0.05, 0.9, "lua", eixo="z", segs=32), 0, luz=True)
    c.peca(g, c.cilindro((lx + 0.4, ly + 0.15, -8.36), 0.05, 0.8, "ceu_noite", eixo="z", segs=32), 0, luz=True)
    c.oscilar(g, "rot", "z", 4, ciclos=1)
    g = c.grupo("lua_halo", pivo=(lx, ly, -8.45), periodo="noite")
    c.peca(g, c.cilindro((lx, ly, -8.45), 0.04, 1.35, "ceu_noite2", eixo="z", segs=32), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.07, ciclos=2)
    # estrelinhas pequenas só à noite (piscando)
    pos_n = [(-2.2, 3.0), (-0.6, 3.7), (1.6, 3.7), (4.4, 2.2), (-5.6, 2.4), (5.6, 3.1), (-4.4, 3.3)]
    for k, (x, y) in enumerate(pos_n):
        g = c.grupo(f"ceu_estrela{k}", pivo=(x, y, -8.3), periodo="noite")
        brilho4(c, g, (x, y, -8.3), 0.12 + 0.05 * (k % 3), "branco_luz" if k % 2 else "amarelo_luz")
        c.oscilar(g, "esc", "xyz", 0.55, ciclos=[2, 3, 4, 2, 3, 5][k % 6], fase=k * 0.11)


def mar_de_nuvens(c):
    g = c.grupo("mar_nuvens")
    for k in range(6):
        x = -8.5 + k * 3.2 + (k % 3) * 0.3
        z = -5.0 - (k % 3) * 0.8
        nuvem_plana(c, g, (x, -1.0 - 0.15 * (k % 2), z), 2.2 + 0.4 * (k % 3), "nuvem", cont=0.02, larg=1.2, prof=0.4)
    for i, (y, z, dx) in enumerate(((0.15, -6.3, 0.5), (0.7, -7.5, -0.6))):
        g = c.grupo(f"nuvem_longe{i}", pivo=(0, y, z))
        for k in range(4):
            x = -7.5 + k * 4.4 + i * 1.7
            nuvem_plana(c, g, (x, y + 0.12 * (k % 2), z), 1.7 + 0.3 * (k % 3), "nuvem", cont=0.02, larg=1.2, prof=0.4)
        c.oscilar(g, "pos", "x", dx, ciclos=1, fase=i * 0.3)


def chao(c):
    g = c.grupo("chao")
    c.peca(g, c.caixa((0, -0.2, -1.0), (13.5, 0.4, 7.0), "chao"), 0, plano=True)
    # nuvens em pé na borda do fundo e nas laterais escondem o fim do chão
    for k in range(7):
        x = -7.5 + k * 2.5
        nuvem_plana(c, g, (x, -0.3, -4.5 - 0.2 * (k % 2)), 1.9 + 0.3 * (k % 3), "nuvem", cont=0.015, larg=1.3, prof=0.5)
    # estrada de arco-íris até o castelo (7 fitas)
    for i, cor in enumerate(ARCO):
        pts = []
        for t in range(0, 11):
            z = 1.6 - t * 0.55
            x = math.sin(t * 0.7) * 0.4 * (t / 10.0) + (i - 3) * 0.075 * (1 - 0.55 * t / 10)
            pts.append((x, 0.0, z))
        c.peca(g, c.tinta(pts, 0.072, normal=(0, 1, 0), afasta=0.006 + 0.0005 * i, linha=cor), 0)
    # estrelas deitadas no chão
    cores = ["rosa", "ouro", "azul", "menta", "roxo", "rosa"]
    pos = [(-1.7, 1.0), (1.5, 1.2), (-2.4, -1.4), (2.6, -0.2), (-1.1, -1.5), (1.0, -1.6)]
    for (x, z), cor in zip(pos, cores):
        ob = c.extrudar(estrela_pts(0.16), 0.02, cor, plano="xz", origem=(x, 0.01, z), rot=(0, (x * 37) % 60, 0))
        c.peca(g, ob, 0.005)
    # margaridas grandes no primeiro plano e brilhos no chão
    for k, (x, z, cor) in enumerate([(-1.45, 1.35, "rosa"), (1.5, 1.45, "nuvem"), (-2.6, 1.15, "ouro"), (2.7, 1.2, "rosa")]):
        c.peca(g, c.cilindro((x, 0, z), 0.2, 0.01, "menta", segs=3), 0)
        flor(c, g, (x, 0.22, z + 0.012), 0.11, cor, "ouro" if cor != "ouro" else "rosa")
    # margaridas
    for k, (x, z) in enumerate([(-3.0, -1.2), (-3.4, -0.3), (3.2, -1.3), (3.6, 0.2), (-1.5, -2.2), (1.7, -2.3)]):
        c.peca(g, c.cilindro((x, 0, z), 0.12, 0.007, "menta", segs=3), 0)
        flor(c, g, (x, 0.14, z + 0.01), 0.075, ["rosa", "nuvem", "ouro"][k % 3], "ouro" if k % 3 != 2 else "rosa")


def brilhos_chao(c):
    for k, (x, z) in enumerate([(-1.2, 0.5), (1.3, 0.6), (-2.0, -0.9), (2.2, -1.2), (-0.7, 1.4)]):
        g = c.grupo(f"brilho_chao{k}", pivo=(x, 0.18, z))
        brilho4(c, g, (x, 0.18, z), 0.065, "branco_luz" if k % 2 else "amarelo_luz")
        c.oscilar(g, "esc", "xyz", 0.9, ciclos=[2, 3, 4, 2][k % 4], fase=k * 0.17)


def vagalumes(c):
    for k, (x, y, z) in enumerate(((-1.5, 0.9, 0.2), (1.6, 1.1, 0.0), (-3.0, 1.0, -0.5))):
        g = c.grupo(f"vagalume{k}", pivo=(x, y, z), periodo="noite")
        c.peca(g, c.esfera((x, y, z), 0.035, "amarelo_luz", segs=6, aneis=4), 0, luz=True)
        c.peca(g, c.esfera((x, y, z), 0.06, "branco_luz", segs=6, aneis=4, escala=(1, 1, 0.2)), 0, luz=True)
        ciclo(c, g, 240, 0, lambda f, k=k: {("pos", "x"): 0.5 * math.sin(2 * math.pi * f + k), ("pos", "y"): 0.25 * math.sin(4 * math.pi * f + k),
                                           ("pos", "z"): 0.3 * math.cos(2 * math.pi * f + k), ("esc", "xyz"): 0.6 + 0.5 * abs(math.sin(6 * math.pi * f + k))}, passo=8)


def arco_iris(c):
    g = c.grupo("arco_iris")
    for k, cor in enumerate(ARCO):
        r = R_ARCO - k * 0.24
        pts = [(CX_R + r * math.cos(math.pi * i / 16), YC + r * math.sin(math.pi * i / 16), Z_ARCO) for i in range(17)]
        c.peca(g, c.tubo(pts, 0.12, 0.08, segs=5, linhas=cor), 0.008)
    for s in (-1, 1):
        nuvem_plana(c, g, (s * (R_ARCO - 0.6), -0.1, Z_ARCO + 0.15), 1.7, "nuvem", cont=0.014, prof=0.5)
    # brilhos que correm pelo arco-íris
    for k, off in enumerate((0, 80, 160)):
        rr = R_ARCO - 0.2 - 0.2 * k - 0.0
        g = c.grupo(f"brilho_arco{k}", pivo=(rr, YC, Z_ARCO + 0.12))
        brilho4(c, g, (rr, YC, Z_ARCO + 0.12), 0.16, "branco_luz")
        c.peca(g, c.cilindro((rr, YC, Z_ARCO + 0.1), 0.01, 0.045, "amarelo_luz", eixo="z", segs=8), 0, luz=True)

        def fn(f, rr=rr):
            a = math.pi * f
            return {("pos", "x"): rr * math.cos(a) - rr, ("pos", "y"): rr * math.sin(a),
                    ("esc", "xyz"): 0.4 + 0.9 * abs(math.sin(a * 6))}
        ciclo(c, g, 240, off, fn, passo=6)


def castelo(c):
    S = 1.0

    def P(x, y, z=0.0):
        return (x * S, y * S, CZ + z * S)
    g = c.grupo("castelo")
    for k, (dx, r) in enumerate(((-2.4, 0.7), (-1.3, 0.7), (-0.2, 0.8), (1.0, 0.7), (2.0, 0.75), (2.8, 0.55))):
        c.peca(g, c.esfera((dx, 0.0, CZ + 0.6), r, "nuvem", segs=8, aneis=5, escala=(1.2, 0.6, 0.9)), 0.012)

    def torre(x, h, r, topo, alt_topo):
        px, py, pz = P(x, 0)
        c.peca(g, c.cilindro((px, 0.2, pz), h * S, r * S, "castelo", segs=8), 0.012)
        c.peca(g, c.cilindro((px, 0.2 + h * S, pz), alt_topo * S, r * S * 1.25, topo, r_topo=0.001, segs=8), 0.012)
        c.peca(g, c.esfera((px, 0.2 + (h + alt_topo) * S, pz), 0.05 * S, "ouro", segs=6, aneis=4), 0.006)
        c.peca(g, c.caixa((px, 0.2 + h * 0.55 * S, pz + r * S * 0.96), (0.1 * S, 0.18 * S, 0.02), "preto"), 0)
        return px, 0.2 + (h + alt_topo) * S, pz

    # muralhas com ameias
    for x0, x1 in ((-1.5, -0.45), (0.45, 1.5)):
        xm = (x0 + x1) / 2
        px, py, pz = P(xm, 0)
        c.peca(g, c.caixa((px, 0.2 + 0.45 * S, pz), ((x1 - x0) * S, 0.9 * S, 0.35 * S), "castelo"), 0.012, plano=True)
        for k in range(3):
            c.peca(g, c.caixa((px - 0.34 * S + k * 0.34 * S, 0.2 + 1.0 * S, pz), (0.16 * S, 0.16 * S, 0.3 * S), "castelo"),
                   0.008, plano=True)
    # portaria com arco e coração
    px, py, pz = P(0, 0, 0.35)
    c.peca(g, c.caixa((px, 0.2 + 0.55 * S, pz), (1.0 * S, 1.1 * S, 0.5 * S), "castelo"), 0.012, plano=True)
    c.peca(g, c.caixa((px, 0.2 + 0.35 * S, pz + 0.26 * S), (0.48 * S, 0.7 * S, 0.03), "roxo"), 0.006, plano=True)
    c.peca(g, c.cilindro((px, 0.2 + 0.7 * S, pz + 0.26 * S), 0.03, 0.24 * S, "roxo", eixo="z", segs=12), 0.006)
    c.peca(g, c.extrudar(coracao_pts(0.1 * S), 0.02, "rosa", origem=(px, 0.2 + 0.88 * S, pz + 0.28 * S)), 0.004)
    c.peca(g, c.tinta([(px, 0.2, pz + 0.28 * S), (px, 0.2 + 0.7 * S, pz + 0.28 * S)], 0.012, normal=(0, 0, 1)), 0)
    topos = [torre(-1.75, 1.0, 0.3, "azul", 0.55), torre(1.75, 1.0, 0.3, "azul", 0.55),
             torre(-0.95, 1.35, 0.3, "roxo", 0.65), torre(0.95, 1.35, 0.3, "roxo", 0.65),
             torre(0, 1.65, 0.36, "rosa", 0.8)]
    gn = c.grupo("castelo_luzes", periodo="noite")
    for x, h, r in ((-1.75, 1.0, 0.3), (1.75, 1.0, 0.3), (-0.95, 1.35, 0.3), (0.95, 1.35, 0.3), (0, 1.65, 0.36)):
        px, py, pz = P(x, 0)
        c.peca(gn, c.caixa((px, 0.2 + h * 0.55 * S, pz + r * S * 0.97), (0.09 * S, 0.16 * S, 0.02), "amarelo_luz"), 0, luz=True)
    px, py, pz = P(0, 0, 0.35)
    c.peca(gn, c.caixa((px, 0.2 + 0.35 * S, pz + 0.28 * S), (0.1, 0.5 * S, 0.02), "amarelo_luz"), 0, luz=True)
    for k, (x, y, z) in enumerate((topos[2], topos[3], topos[4])):
        gb = c.grupo(f"bandeira{k}", pivo=(x, y, z))
        c.peca(gb, c.tubo([(x, y, z), (x, y + 0.4, z)], 0.012, segs=4, linhas="preto"), 0)
        cor = ["arco1", "arco5", "arco3"][k]
        c.peca(gb, c.solidify(c.folha(lambda s_, t, x=x, y=y, z=z: (x + s_ * 0.36, y + 0.38 - t * 0.18 - s_ * 0.05 * t,
                                                                   z + 0.04 * math.sin(s_ * 6)), 5, 2, cor), 0.012), 0.005)
        c.oscilar(gb, "rot", "y", 22, ciclos=[4, 3, 5][k], fase=k * 0.2)
    c.ancora("porta", (0.0, 0.2 + 0.88 * S, CZ + 0.35 * S + 0.3), 0.45)


def cachoeira(c):
    x0, zc = -3.9, -2.2
    g = c.grupo("cachoeira_base")
    for dx, dy, r in ((0, 0, 0.9), (0.8, -0.1, 0.62), (-0.8, -0.1, 0.62), (0.2, 0.4, 0.55)):
        c.peca(g, c.esfera((x0 + dx, 2.3 + dy, zc), r, "nuvem", segs=8, aneis=5, escala=(1.1, 0.8, 0.9)), 0.012)
    for k, cor in enumerate(ARCO):
        xx = x0 - 0.3 + k * 0.1
        c.peca(g, c.caixa((xx, 1.2, zc + 0.5), (0.1, 2.15, 0.06), cor), 0.004, plano=True)
    for dx, dy, r in ((0, 0, 0.55), (0.5, 0.0, 0.4), (-0.55, 0.0, 0.4)):
        c.peca(g, c.esfera((x0 + dx, 0.08 + dy * 0.5, zc + 0.5), r, "nuvem", segs=8, aneis=5, escala=(1.2, 0.5, 0.9)), 0.012)
    for k in range(3):
        g = c.grupo(f"cachoeira_gota{k}", pivo=(x0 - 0.3 + 0.2 * k * 1.5, 2.1, zc + 0.56))
        for j in range(3):
            xx = x0 - 0.3 + ((k * 3 + j) % 7) * 0.1
            c.peca(g, c.esfera((xx, 2.0 - j * 0.45, zc + 0.56), 0.05, ARCO[(k * 3 + j) % 7], segs=6, aneis=4), 0.004)
        ciclo(c, g, 80, k * 27, lambda f: {("pos", "y"): -2.0 * f, ("esc", "xyz"): pulso(f, 0.1)}, passo=5)
    for k in range(2):
        g = c.grupo(f"cachoeira_nevoa{k}", pivo=(x0 - 0.1 + k * 0.5, 0.3, zc + 0.75))
        c.peca(g, c.esfera((x0 - 0.1 + k * 0.5, 0.3, zc + 0.75), 0.22, "nuvem", segs=7, aneis=4), 0.008)
        ciclo(c, g, 120, k * 60, lambda f: {("pos", "y"): 0.5 * f, ("esc", "xyz"): pulso(f, 0.3) * 1.2}, passo=8)


def baloes(c):
    cores = ["arco1", "arco5", "arco3", "rosa", "arco7"]
    for k, (x, z, off) in enumerate(((-2.35, -1.5, 0), (2.5, -1.4, 60), (-1.05, -2.0, 120), (1.15, -2.1, 180),
                                     (3.6, -1.8, 30))):
        g = c.grupo(f"balao{k}", pivo=(x, 0.4, z))
        cor = cores[k]
        c.peca(g, c.esfera((x, 0.62, z), 0.2, cor, segs=10, aneis=6, escala=(1, 1.2, 1)), 0.01)
        c.peca(g, c.extrudar([(0, 0), (-0.035, -0.05), (0.035, -0.05)], 0.03, cor, origem=(x, 0.36, z)), 0.005)
        c.peca(g, c.tubo([(x, 0.34, z), (x + 0.03, 0.15, z), (x - 0.03, 0.0, z), (x, -0.1, z)], 0.005, segs=4,
                         linhas="preto"), 0)
        c.peca(g, c.esfera((x - 0.07, 0.72, z + 0.16), 0.04, "branco_luz", segs=6, aneis=4, escala=(0.6, 1.2, 0.4)), 0,
               luz=True)

        def fn(f, x=x):
            return {("pos", "y"): 3.6 * f, ("pos", "x"): 0.18 * math.sin(f * 2 * math.pi * 3),
                    ("esc", "xyz"): pulso(f, 0.06), ("rot", "z"): 6 * math.sin(f * 2 * math.pi * 3 + 1)}
        ciclo(c, g, 240, off, fn, passo=6)


def algodao_e_balanco(c):
    for k, (x, z, cor, cor2) in enumerate(((-2.9, -1.1, "rosa", "arco7"), (3.0, -1.2, "azul", "menta"))):
        g = c.grupo(f"algodao{k}", pivo=(x, 0.5, z))
        for j in range(3):
            c.peca(g, c.cilindro((x, 0.12 + j * 0.2, z), 0.1, 0.05, "arco1" if j % 2 == 0 else "nuvem", segs=6), 0.004)
        for dx, dy, dz, r, cc in ((0, 1.1, 0, 0.38, cor), (0.3, 0.95, 0.05, 0.27, cor2), (-0.3, 0.97, -0.05, 0.27, cor2),
                                  (0.05, 1.4, 0.0, 0.26, cor)):
            c.peca(g, c.esfera((x + dx, dy, z + dz), r, cc, segs=8, aneis=5), 0.01)
        c.oscilar(g, "rot", "z", 2.5, ciclos=2, fase=k * 0.4)
    bx, bz = -2.15, -0.1
    g = c.grupo("balanco_estrutura")
    for z in (bz - 0.4, bz + 0.4):
        for j in range(5):
            c.peca(g, c.cilindro((bx, j * 0.3, z), 0.3, 0.04, "arco1" if j % 2 == 0 else "nuvem", segs=6), 0.005)
        c.peca(g, c.esfera((bx, 1.52, z), 0.06, "ouro", segs=6, aneis=4), 0.005)
    for j in range(4):
        c.peca(g, c.cilindro((bx, 1.47, bz - 0.4 + j * 0.2), 0.2, 0.035, "arco1" if j % 2 == 0 else "nuvem", eixo="z",
                             segs=6), 0.005)
    g = c.grupo("balanco", pivo=(bx, 1.47, bz))
    for z in (bz - 0.17, bz + 0.17):
        c.peca(g, c.tubo([(bx, 1.47, z), (bx, 0.55, z)], 0.008, segs=3, linhas="preto"), 0)
    c.peca(g, c.extrudar(coracao_pts(0.19), 0.06, "rosa", plano="xz", origem=(bx, 0.5, bz)), 0.008)
    c.oscilar(g, "rot", "z", 16, ciclos=2)


def mesa_cha(c):
    mx, mz, my = 1.95, -0.55, 0.30
    g = c.grupo("mesa_cha")
    c.peca(g, c.cilindro((mx, 0, mz), my - 0.03, 0.05, "madeira", r_topo=0.07, segs=8), 0.007)
    c.peca(g, c.cilindro((mx, my - 0.03, mz), 0.04, 0.34, "rosa", segs=14), 0.01)
    for s_ in (-1, 1):
        c.peca(g, c.cilindro((mx + s_ * 0.55, 0, mz + 0.05), 0.17, 0.14, "azul" if s_ < 0 else "menta", segs=8, r_topo=0.12),
               0.008)
    tx, tz = mx - 0.08, mz
    ty = my + 0.01
    c.peca(g, c.esfera((tx, ty + 0.07, tz), 0.075, "roxo", segs=9, aneis=6, escala=(1, 0.85, 1)), 0.007)
    c.peca(g, c.esfera((tx, ty + 0.16, tz), 0.02, "ouro", segs=6, aneis=4), 0.003)
    c.peca(g, c.tubo([(tx + 0.06, ty + 0.06, tz), (tx + 0.11, ty + 0.1, tz), (tx + 0.13, ty + 0.13, tz)], [0.014, 0.012, 0.009],
                     segs=5, linhas="roxo"), 0.004)
    for k, (dx, dz, cor) in enumerate(((0.14, 0.1, "arco1"), (0.16, -0.08, "arco5"))):
        c.peca(g, c.cilindro((mx + dx, ty, mz + dz), 0.04, 0.04, "ouro", r_topo=0.03, segs=7), 0.004)
        c.peca(g, c.esfera((mx + dx, ty + 0.07, mz + dz), 0.045, "nuvem", segs=7, aneis=5, escala=(1, 0.8, 1)), 0.004)
        c.peca(g, c.esfera((mx + dx, ty + 0.115, mz + dz), 0.014, cor, segs=5, aneis=3), 0)
    for k in range(2):
        g2 = c.grupo(f"vapor_cha{k}", pivo=(tx + 0.13, ty + 0.15, tz))
        c.peca(g2, c.esfera((tx + 0.13, ty + 0.15, tz), 0.025, "branco_luz", segs=6, aneis=4), 0, luz=True)
        ciclo(c, g2, 80, k * 40, lambda f: {("pos", "y"): 0.28 * f, ("pos", "x"): 0.03 * math.sin(f * 12),
                                            ("esc", "xyz"): pulso(f, 0.3) * 1.4}, passo=5)
    c.ancora("mesa", (mx, my + 0.01, mz), 0.45)


def pote_de_ouro(c):
    px, pz = 2.75, -1.75
    g = c.grupo("pote")
    c.peca(g, c.esfera((px, 0.2, pz), 0.24, "preto", segs=10, aneis=6, escala=(1, 0.8, 1)), 0.008)
    c.peca(g, c.toro((px, 0.38, pz), 0.19, 0.04, "preto", segs=10, segs_tubo=5), 0.006)
    c.peca(g, c.cilindro((px, 0.36, pz), 0.04, 0.19, "ouro", segs=10), 0)
    for k in range(4):
        a = k * 1.6
        c.peca(g, c.esfera((px + 0.1 * math.cos(a) * (k % 3) / 2, 0.42 + 0.02 * (k % 3), pz + 0.09 * math.sin(a)), 0.055,
                           "ouro", segs=6, aneis=4, escala=(1, 0.4, 1)), 0.004)
    c.peca(g, c.extrudar(estrela_pts(0.07), 0.02, "ouro", origem=(px, 0.2, pz + 0.235)), 0)
    for k, q0 in enumerate((150, 160, 172)):
        gc = c.grupo(f"moeda{k}", pivo=(px - 0.06 + k * 0.06, 0.45, pz))
        c.peca(gc, c.cilindro((px - 0.06 + k * 0.06, 0.45, pz - 0.015), 0.03, 0.06, "ouro", eixo="z", segs=8), 0.005)
        c.peca(gc, c.cilindro((px - 0.06 + k * 0.06, 0.45, pz + 0.016), 0.004, 0.035, "amarelo_luz", eixo="z", segs=8), 0,
               luz=True)
        c.chaves_multi(gc, {("pos", "y"): [(0, -0.05), (q0, -0.05), (q0 + 10, 0.55), (q0 + 22, -0.05), (LOOP, -0.05)],
                            ("pos", "x"): [(0, 0), (q0, 0), (q0 + 22, (k - 1) * 0.25), (LOOP, (k - 1) * 0.25)],
                            ("rot", "y"): [(0, 0), (q0, 0), (q0 + 22, 540), (LOOP, 540)],
                            ("vis", "xyz"): [(0, 0), (q0, 1), (q0 + 22, 0), (LOOP, 0)]}, interp="LINEAR")
    for k in range(2):
        gs = c.grupo(f"pote_brilho{k}", pivo=(px - 0.1 + k * 0.2, 0.55, pz + 0.1))
        brilho4(c, gs, (px - 0.1 + k * 0.2, 0.55, pz + 0.1), 0.08, "branco_luz")
        c.oscilar(gs, "esc", "xyz", 0.8, ciclos=3 + k, fase=k * 0.3)


def borboletas_e_estrelas(c):
    defs = [("borb0", (-1.7, 1.45, 0.3), 1.6, "rosa", "arco7", 0.5, 0.22, 0.25, 0), ("borb1", (1.7, 1.75, 0.3), 1.5, "azul", "menta", 0.6, 0.2, 0.2, 0.4),
            ("borb2", (-1.0, 1.9, -1.0), 1.3, "arco3", "arco2", 0.45, 0.25, 0.15, 0.7), ("borb3", (3.3, 1.2, 0.1), 1.4, "arco7", "rosa", 0.4, 0.2, 0.2, 0.2)]
    for nome, pos, esc, a, b, rx, ry, rz, fase in defs:
        borboleta(c, nome, pos, esc, a, b, rx=rx, ry=ry, rz=rz, fase=fase, bater=12 + int(fase * 10) % 3 * 2)
    # estrelinhas coloridas do céu, pulsando
    cores = ["arco3", "rosa", "arco5", "arco7", "arco2", "menta", "arco3", "rosa"]
    pos = [(-2.8, 2.9, -2.0), (-0.9, 3.1, -2.5), (1.9, 3.0, -2.3), (3.0, 2.5, -2.0), (-3.9, 1.8, -2.5), (0.4, 3.45, -2.6),
           (4.2, 1.6, -2.6), (-1.7, 2.45, -2.4)]
    for k, ((x, y, z), cor) in enumerate(zip(pos, cores)):
        g = c.grupo(f"estrela{k}", pivo=(x, y, z))
        estrela(c, g, (x, y, z), 0.12 + 0.03 * (k % 3), cor, cont=0.008)
        c.oscilar_multi(g, [("esc", "xyz", 0.28, 2 + k % 3, k * 0.13), ("rot", "z", 12, 1, k * 0.2)])


def nuvens_fofas(c):
    pos = [(-2.9, 2.0, -3.3, 1.2), (3.0, 2.2, -3.4, 1.0), (-1.2, 3.2, -4.5, 1.1), (1.6, 3.5, -4.8, 1.3), (-4.4, 1.5, -3.5, 1.4),
           (4.6, 2.9, -4.0, 1.5)]
    for k, (x, y, z, e) in enumerate(pos):
        g = c.grupo(f"nuvem{k}", pivo=(x, y, z))
        nuvem_plana(c, g, (x, y, z), e * 1.2, "nuvem", cont=0.014, prof=0.4)
        c.oscilar_multi(g, [("pos", "x", 0.35 + 0.1 * (k % 3), 1, k * 0.17), ("pos", "y", 0.06, 2, k * 0.2)])


def construir(c: Cena):
    ceu(c)
    mar_de_nuvens(c)
    chao(c)
    arco_iris(c)
    brilhos_chao(c)
    vagalumes(c)
    castelo(c)
    cachoeira(c)
    nuvens_fofas(c)
    baloes(c)
    algodao_e_balanco(c)
    mesa_cha(c)
    pote_de_ouro(c)
    borboletas_e_estrelas(c)
    # eventos
    fogos(c, "fogos_a", (-2.0, 2.0, -4.0), 96, ["rosa_luz", "amarelo_luz", "azul_luz"], r=0.9, tam=0.12)
    fogos(c, "fogos_b", (2.1, 2.3, -4.0), 176, ["amarelo_luz", "rosa_luz", "branco_luz"], r=0.9, tam=0.12)
    estrela_cadente(c, "estrela_cadente", (3.8, 2.7, -4.8), -5.0, -1.2, 28, 26, "amarelo_luz", "rosa_luz", 1.6)
    # âncoras
    c.ancora("parede", (1.55, 2.35, -2.5), 0.55)
    c.ancora("teto", (0.0, 2.85, -1.8), 3.4)
    c.ancora("chao_e", (-1.5, 0.0, -0.9), 0.85)
    c.ancora("chao_d", (3.3, 0.0, 0.1), 0.85)


def main():
    a = args_padrao("lazer_unicornio_classico")
    c = Cena("lazer_unicornio_classico", PALETA)
    construir(c)
    exportar_leve(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
