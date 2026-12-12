#!/usr/bin/env python3
"""Lazer do Unicórnio Princesa: JARDIM DO CASTELO DE CONTO DE FADAS.

Castelo rosa com cúpulas douradas e janela-rosácea, arco de rosas, chafariz com jatos, lago com cisne e vitórias-régias,
roseiras, sebes, topiárias, lampiões que acendem à noite, bandeirinhas, mesa de chá, borboletas, pétalas caindo,
carruagem cruzando a estrada (evento), cisne deslizando, bandeiras ao vento.

  /tmp/bvenv/bin/python tools/cenarios/lazer_unicornio_princesa.py -o /tmp/cenarios/lazer_unicornio_princesa.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _uni_comum import (bandeirinhas, borboleta, brilho4, ceus, ciclo, coracao_pts, estrela, estrelas_ceu,  # noqa: E402
                        exportar_leve, flor, nuvem_plana, pulso)

PALETA = {
    "relva": tons("8FD07C", 0.16, 0.32, 0.12),
    "relva2": tons("A5DB8B", 0.16, 0.32, 0.12),
    "caminho": tons("F6E6CC", 0.12, 0.26, 0.0),
    "pedra": tons("E3D6C4", 0.16, 0.30, 0.15),
    "rosa_c": tons("F8B6D4", 0.14, 0.28, 0.2),
    "rosa_f": tons("F2639C", 0.16, 0.32, 0.25),
    "vermelho": tons("E23E62", 0.18, 0.34, 0.25),
    "amarelo": tons("FFE27A", 0.16, 0.30, 0.2),
    "verde": tons("5DB86A", 0.20, 0.38, 0.2),
    "verde_e": tons("3C8F58", 0.20, 0.38, 0.15),
    "branco": tons("FFFFFF", 0.12, 0.26, 0.0),
    "ouro": tons("F8C84A", 0.18, 0.34, 0.35),
    "lilas": tons("B79CF0", 0.18, 0.34, 0.25),
    "azul": tons("8DD3F2", 0.16, 0.30, 0.25),
    "agua": tons("66CDF5", 0.14, 0.28, 0.35),
    "madeira": tons("B5805A", 0.20, 0.36, 0.12),
    "laranja": tons("FFA54A", 0.16, 0.30, 0.2),
    "ceu_dia": plano("9ADCFF"), "ceu_dia2": plano("D8F2FF"),
    "ceu_tarde": plano("F6A9C8"), "ceu_tarde2": plano("FFD79A"),
    "ceu_noite": plano("1E2060"), "ceu_noite2": plano("4F3D94"),
    "sol": plano("FFE27A"), "lua": plano("FFF6D0"),
    "amarelo_luz": plano("FFE27A"), "branco_luz": plano("FFFFFF"), "rosa_luz": plano("FF9FD2"),
}

ZC = -4.4  # castelo
ZA = -2.3  # arco de rosas
ZR = -3.0  # estrada da carruagem


def castelo(c, f):
    def torre(x, h, r, roof, rh, dome=False):
        c.peca(f, c.cilindro((x, 0, ZC), h, r, "rosa_c", segs=8), 0.012)
        c.peca(f, c.cilindro((x, h, ZC), 0.07, r * 1.18, "ouro", segs=8), 0.008)
        c.peca(f, c.cilindro((x, h + 0.07, ZC), rh, r * 1.22, roof, r_topo=0.001, segs=8), 0.012)
        c.peca(f, c.esfera((x, h + 0.07 + rh, ZC), 0.06, "ouro", segs=6, aneis=4), 0.006)
        c.peca(f, c.caixa((x, h * 0.6, ZC + r * 0.95), (0.1, 0.24, 0.03), "azul"), 0.004)
        return x, h + 0.07 + rh
    # corpo principal
    c.peca(f, c.caixa((0, 0.7, ZC), (2.4, 1.4, 1.0), "rosa_c"), 0.012, plano=True)
    for k in range(4):
        c.peca(f, c.caixa((-0.9 + k * 0.6, 1.5, ZC + 0.4), (0.22, 0.18, 0.2), "rosa_c"), 0.006, plano=True)
    # janela rosácea
    rx, ry, rz = 0, 1.0, ZC + 0.52
    c.peca(f, c.cilindro((rx, ry, rz), 0.03, 0.36, "ouro", eixo="z", segs=16), 0.008)
    cores = ["rosa_f", "azul", "amarelo", "lilas", "verde", "rosa_f"]
    for k in range(6):
        a0, a1 = math.radians(60 * k), math.radians(60 * k + 60)
        c.peca(f, c.poligonos([[(rx, ry, rz + 0.032), (rx + 0.3 * math.cos(a0), ry + 0.3 * math.sin(a0), rz + 0.032),
                                (rx + 0.3 * math.cos(a1), ry + 0.3 * math.sin(a1), rz + 0.032)]], cores[k]), 0, luz=True)
    c.peca(f, c.tinta([(rx, ry, rz + 0.034), (rx + 0.3, ry, rz + 0.034)], 0.012, normal=(0, 0, 1), afasta=0.0, linha="ouro"), 0)
    # portão
    c.peca(f, c.caixa((0, 0.34, ZC + 0.51), (0.56, 0.68, 0.04), "madeira"), 0.006, plano=True)
    c.peca(f, c.cilindro((0, 0.68, ZC + 0.51), 0.04, 0.28, "madeira", eixo="z", segs=10), 0.006)
    c.peca(f, c.extrudar(coracao_pts(0.07), 0.02, "ouro", origem=(0, 0.45, ZC + 0.54)), 0.003)
    tops = [torre(-2.25, 1.5, 0.36, "lilas", 0.85), torre(-1.5, 2.0, 0.34, "rosa_f", 0.9),
            torre(1.5, 2.0, 0.34, "rosa_f", 0.9), torre(2.25, 1.5, 0.36, "lilas", 0.85),
            torre(0, 2.1, 0.42, "azul", 0.95)]
    # muralhas laterais
    for s in (-1, 1):
        c.peca(f, c.caixa((s * 1.9, 0.55, ZC + 0.05), (0.8, 1.1, 0.5), "rosa_c"), 0.01, plano=True)
    # luzes das janelas à noite
    gn = c.grupo("castelo_luzes", periodo="noite")
    for x, h, r in ((-2.25, 1.5, 0.36), (-1.5, 2.0, 0.34), (1.5, 2.0, 0.34), (2.25, 1.5, 0.36), (0, 2.1, 0.42)):
        c.peca(gn, c.caixa((x, h * 0.6, ZC + r * 0.97), (0.08, 0.2, 0.02), "amarelo_luz"), 0, luz=True)
    # bandeiras
    for k, (x, y) in enumerate((tops[1], tops[2], tops[4])):
        g = c.grupo(f"bandeira{k}", pivo=(x, y, ZC))
        c.peca(g, c.tubo([(x, y, ZC), (x, y + 0.45, ZC)], 0.012, segs=4, linhas="preto"), 0)
        c.peca(g, c.solidify(c.folha(lambda s_, t, x=x, y=y: (x + s_ * 0.42, y + 0.42 - t * 0.2 - s_ * 0.06 * t,
                                                               ZC + 0.05 * math.sin(s_ * 6)), 5, 2,
                                     ["rosa_f", "azul", "ouro"][k]), 0.012), 0.005)
        c.oscilar(g, "rot", "y", 22, ciclos=[4, 3, 5][k], fase=k * 0.2)


def jardim_fixo(c, f):
    c.peca(f, c.caixa((0, -0.2, -1.4), (13.5, 0.4, 8.2), "relva"), 0, plano=True)
    for k in range(6):  # listras de corte do gramado
        c.peca(f, c.tinta([(-5.4 + k * 2.2, 0, 2.0), (-5.4 + k * 2.2, 0, -3.8)], 0.9, normal=(0, 1, 0), afasta=0.003,
                          linha="relva2"), 0)
    # estrada da carruagem (ao fundo)
    c.peca(f, c.tinta([(-7.0, 0, ZR), (7.0, 0, ZR)], 0.7, normal=(0, 1, 0), afasta=0.005, linha="caminho"), 0)
    # caminho do castelo (curvo) com pedrinhas
    pts = [(0.25 * math.sin(t * 0.7), 0, 1.7 - t * 0.5) for t in range(0, 12)]
    c.peca(f, c.tinta(pts, 0.85, normal=(0, 1, 0), afasta=0.006, linha="caminho"), 0)
    for t, (x, _, z) in enumerate(pts):
        if t % 2 == 0:
            c.peca(f, c.tinta([(x - 0.3, 0, z), (x + 0.3, 0, z + 0.05)], 0.012, normal=(0, 1, 0), afasta=0.008, linha="pedra"), 0)
            c.peca(f, c.tinta([(x - 0.15, 0, z - 0.2), (x - 0.12, 0, z + 0.2)], 0.012, normal=(0, 1, 0), afasta=0.008, linha="pedra"), 0)
    # sebes ao longo do caminho (com ondinhas no topo)
    for s in (-1, 1):
        for k, (z, w) in enumerate(((-1.2, 1.3), (-1.9, 1.3))):
            x0 = s * (1.2 + 0.0)
        c.peca(f, c.caixa((s * 1.75, 0.22, -1.7), (1.4, 0.44, 0.38), "verde", chanfro=0.03), 0.012, plano=True)
        for k in range(3):
            c.peca(f, c.esfera((s * (1.3 + 0.42 * k), 0.46, -1.7), 0.2, "verde", segs=6, aneis=4), 0.006)
    # topiárias em vasos
    for s in (-1, 1):
        x = s * 1.05
        c.peca(f, c.cilindro((x, 0, -1.2), 0.18, 0.1, "lilas", r_topo=0.13, segs=8), 0.007)
        c.peca(f, c.cilindro((x, 0.18, -1.2), 0.2, 0.03, "madeira", segs=5), 0.004)
        for j, (y, r) in enumerate(((0.38, 0.17), (0.6, 0.13), (0.78, 0.09))):
            c.peca(f, c.esfera((x, y, -1.2), r, "verde_e", segs=7, aneis=4), 0.007)
        c.peca(f, c.esfera((x, 0.9, -1.2), 0.035, "rosa_f", segs=5, aneis=3), 0.004)
    # árvores redondas ao fundo
    for k, (x, z, e) in enumerate(((-3.9, -2.6, 1.0), (4.0, -2.7, 1.05), (-2.6, -3.7, 0.9), (2.7, -3.8, 0.95))):
        c.peca(f, c.cilindro((x, 0, z), 1.0 * e, 0.1, "madeira", r_topo=0.07, segs=6), 0.008)
        for dx, dy, r in ((0, 1.35, 0.55), (-0.38, 1.15, 0.38), (0.4, 1.2, 0.4)):
            c.peca(f, c.esfera((x + dx * e, dy * e, z), r * e, "verde" if k % 2 else "verde_e", segs=7, aneis=4), 0.009)
    # postes das bandeirinhas
    for s in (-1, 1):
        c.peca(f, c.cilindro((s * 3.2, 0, -1.9), 1.9, 0.045, "madeira", r_topo=0.035, segs=6), 0.006)
        c.peca(f, c.esfera((s * 3.2, 1.93, -1.9), 0.06, "ouro", segs=6, aneis=4), 0.005)


def arco_rosas(c, f):
    pts = [(0.85 * math.cos(math.radians(a)), 1.1 + 0.85 * math.sin(math.radians(a)), ZA) for a in range(0, 181, 15)]
    c.peca(f, c.tubo([(0.85, 0, ZA)] + pts + [(-0.85, 0, ZA)], 0.06, segs=5, linhas="verde_e"), 0.008)
    c.peca(f, c.tubo([(0.9, 0, ZA + 0.05), (0.9, 1.1, ZA + 0.05)], 0.02, segs=4, linhas="madeira"), 0.004)
    for k, (px_, py_, _) in enumerate(pts[1:-1]):
        flor(c, f, (px_, py_ + 0.02, ZA + 0.1), 0.085, ["rosa_f", "vermelho", "branco"][k % 3], "amarelo", n=5, cont=0)
    for s in (-1, 1):
        for j in range(3):
            flor(c, f, (s * 0.88, 0.25 + j * 0.3, ZA + 0.1), 0.075, ["rosa_f", "branco", "vermelho"][(j + (s > 0)) % 3], "amarelo", cont=0)
    # pingente de coração no topo
    g = c.grupo("coracao_arco", pivo=(0, 1.8, ZA + 0.1))
    c.peca(g, c.tubo([(0, 1.96, ZA + 0.1), (0, 1.8, ZA + 0.1)], 0.005, segs=3, linhas="ouro"), 0)
    c.peca(g, c.extrudar(coracao_pts(0.11), 0.03, "rosa_f", origem=(0, 1.68, ZA + 0.1)), 0.006)
    c.oscilar(g, "rot", "z", 8, ciclos=2)
    # bandeirinhas do arco aos postes
    for s, nome in ((-1, "e"), (1, "d")):
        g = c.grupo(f"bandeirinhas_{nome}", pivo=(s * 0.9, 1.9, -2.1))
        bandeirinhas(c, g, (s * 0.85, 1.9, -2.2), (s * 3.2, 1.9, -1.9), 9, ["rosa_f", "amarelo", "azul", "branco", "lilas"], queda=0.3,
                     tam=0.17)
        c.oscilar_multi(g, [("rot", "z", 1.5, 2, 0.1 * s), ("rot", "x", 2.5, 3, 0.4)])


def roseiras(c, f):
    for k, (x, z, r) in enumerate(((-2.1, -0.2, 0.42), (2.2, -0.1, 0.45), (-3.3, -1.0, 0.5), (3.4, -0.9, 0.5))):
        for dx, dy, rr in ((0, 0.28, 1.0), (-0.55, 0.2, 0.7), (0.55, 0.2, 0.7)):
            c.peca(f, c.esfera((x + dx * r, dy * r * 1.6, z), rr * r, "verde" if k % 2 else "verde_e", segs=7, aneis=4), 0.009)
        for j in range(4):
            a = math.radians(-60 + 40 * j)
            flor(c, f, (x + 0.8 * r * math.sin(a), r * (0.35 + 0.45 * math.cos(a)), z + 0.55 * r),
                 0.1 * (r / 0.4) ** 0.5, ["rosa_f", "vermelho", "branco", "amarelo"][(k + j) % 4], "ouro" if (k + j) % 4 != 3 else "rosa_f",
                 cont=0)
    for k, (x, z) in enumerate(((-2.7, 1.2), (2.75, 1.25))):
        c.peca(f, c.caixa((x, 0.05, z), (0.9, 0.1, 0.35), "madeira", chanfro=0.015), 0.006)
        for j in range(4):
            c.peca(f, c.cilindro((x - 0.3 + 0.2 * j, 0.1, z + 0.04), 0.12, 0.007, "verde", segs=3), 0)
            flor(c, f, (x - 0.3 + 0.2 * j, 0.27, z + 0.06), 0.065, ["amarelo", "rosa_f", "branco", "lilas"][(j + k) % 4],
                 "ouro" if (j + k) % 4 != 0 else "laranja", cont=0)
    # margaridas soltas no gramado
    for k, (x, z) in enumerate(((-1.3, 1.3), (1.2, 1.5), (-3.6, 0.2), (3.7, 0.4), (-0.7, -0.5), (0.9, 0.8))):
        c.peca(f, c.cilindro((x, 0, z), 0.13, 0.008, "verde", segs=3), 0)
        flor(c, f, (x, 0.16, z + 0.01), 0.07, ["branco", "amarelo", "rosa_c"][k % 3], "ouro" if k % 3 != 1 else "laranja", cont=0)


def chafariz(c, f):
    fx, fz = -2.2, -1.5
    c.peca(f, c.cilindro((fx, 0, fz), 0.24, 0.8, "pedra", segs=16), 0.012)
    c.peca(f, c.toro((fx, 0.24, fz), 0.8, 0.04, "pedra", segs=16, segs_tubo=5), 0.006)
    c.peca(f, c.cilindro((fx, 0.2, fz), 0.03, 0.76, "agua", segs=16), 0)
    c.peca(f, c.cilindro((fx, 0.2, fz), 0.5, 0.1, "pedra", r_topo=0.07, segs=8), 0.009)
    c.peca(f, c.cilindro((fx, 0.6, fz), 0.07, 0.38, "pedra", r_topo=0.22, segs=12), 0.009)
    c.peca(f, c.cilindro((fx, 0.66, fz), 0.02, 0.33, "agua", segs=12), 0)
    c.peca(f, c.cilindro((fx, 0.66, fz), 0.35, 0.05, "pedra", r_topo=0.035, segs=6), 0.006)
    c.peca(f, c.esfera((fx, 1.06, fz), 0.07, "ouro", segs=6, aneis=4), 0.006)
    # coluna de água e gotas dos jatos
    g = c.grupo("fonte_coluna", pivo=(fx, 1.0, fz))
    c.peca(g, c.cilindro((fx, 0.7, fz), 0.32, 0.03, "agua", r_topo=0.012, segs=6), 0.003)
    c.oscilar(g, "esc", "y", 0.12, ciclos=6)
    for k in range(4):
        g = c.grupo(f"fonte_gota{k}", pivo=(fx, 1.0, fz))
        c.peca(g, c.esfera((fx, 1.0, fz), 0.03, "agua", segs=5, aneis=3), 0.003)
        s = -1 if k % 2 else 1

        ciclo(c, g, 48, 12 * k, lambda fa, s=s: {("pos", "x"): s * 0.34 * fa, ("pos", "y"): 0.5 * 4 * fa * (1 - fa) * 0.9 - 0.15 * fa,
                                                  ("esc", "xyz"): pulso(fa, 0.08)}, passo=3)
    g = c.grupo("fonte_ondas", pivo=(fx, 0.23, fz))
    c.peca(g, c.toro((fx, 0.235, fz), 0.5, 0.012, "branco_luz", segs=18, segs_tubo=3), 0, luz=True)
    ciclo(c, g, 60, 0, lambda fa: {("esc", "xyz"): 0.4 + 0.6 * fa}, passo=6)
    for k in range(1):
        g = c.grupo(f"fonte_brilho{k}", pivo=(fx - 0.2 + 0.4 * k, 0.9, fz + 0.2))
        brilho4(c, g, (fx - 0.2 + 0.4 * k, 0.9 + 0.1 * k, fz + 0.2), 0.08, "branco_luz")
        c.oscilar(g, "esc", "xyz", 0.8, ciclos=4 + k, fase=k * 0.3)


def lago_e_cisne(c, f):
    lx, lz = 2.7, -1.3
    c.peca(f, c.cilindro((lx, 0, lz), 0.03, 0.95, "agua", segs=18), 0)
    ob = c.toro((lx, 0.03, lz), 0.95, 0.06, "pedra", segs=18, segs_tubo=5)
    c.peca(f, ob, 0.007)
    for k, (dx, dz) in enumerate(((-0.55, 0.2), (-0.2, -0.35), (0.6, -0.1), (0.2, 0.45))):
        c.peca(f, c.cilindro((lx + dx, 0.032, lz + dz), 0.012, 0.13, "verde", segs=8), 0.003)
    flor(c, f, (lx - 0.2, 0.12, lz - 0.3), 0.09, "rosa_f", "amarelo", n=6, cont=0)
    # cisne
    sx, sz = lx, lz
    g = c.grupo("cisne", pivo=(sx, 0.03, sz))
    c.peca(g, c.esfera((sx, 0.11, sz), 0.12, "branco", segs=8, aneis=5, escala=(1.5, 0.9, 0.9)), 0.008)
    c.peca(g, c.extrudar([(-0.12, 0), (0.12, 0.0), (0.24, 0.09), (-0.2, 0.1)], 0.05, "branco", origem=(sx - 0.07, 0.15, sz)), 0.004)
    c.peca(g, c.tubo([(sx + 0.13, 0.15, sz), (sx + 0.22, 0.28, sz), (sx + 0.2, 0.36, sz), (sx + 0.24, 0.42, sz)], [0.035, 0.028, 0.025, 0.028],
                     segs=5, linhas="branco"), 0.005)
    c.peca(g, c.esfera((sx + 0.27, 0.44, sz), 0.04, "branco", segs=6, aneis=4), 0.004)
    c.peca(g, c.extrudar([(0, 0.015), (0.06, 0), (0, -0.015)], 0.025, "laranja", origem=(sx + 0.32, 0.435, sz)), 0.003)
    c.peca(g, c.esfera((sx + 0.285, 0.455, sz + 0.03), 0.01, "preto", segs=4, aneis=3), 0)
    ciclo(c, g, 240, 0, lambda fa: {("pos", "x"): 0.5 * math.cos(2 * math.pi * fa), ("pos", "z"): 0.3 * math.sin(2 * math.pi * fa),
                                    ("rot", "y"): -(360 * fa + 90 - 90)}, passo=8)


def mesa_cha(c, f):
    mx, mz, my = -1.65, 0.75, 0.32
    c.peca(f, c.cilindro((mx, 0, mz), my, 0.04, "branco", r_topo=0.05, segs=8), 0.006)
    c.peca(f, c.cilindro((mx, 0, mz), 0.03, 0.14, "branco", segs=10), 0.005)
    c.peca(f, c.cilindro((mx, my, mz), 0.035, 0.3, "branco", segs=14), 0.009)
    c.peca(f, c.toro((mx, my + 0.035, mz), 0.3, 0.015, "ouro", segs=14, segs_tubo=4), 0.003)
    # bolo de 2 andares
    c.peca(f, c.cilindro((mx - 0.08, my + 0.035, mz), 0.07, 0.1, "rosa_c", segs=10), 0.006)
    c.peca(f, c.cilindro((mx - 0.08, my + 0.105, mz), 0.06, 0.065, "branco", segs=10), 0.005)
    c.peca(f, c.esfera((mx - 0.08, my + 0.18, mz), 0.025, "vermelho", segs=6, aneis=4), 0.003)
    # bule e xícara
    c.peca(f, c.esfera((mx + 0.12, my + 0.09, mz + 0.03), 0.06, "azul", segs=8, aneis=5, escala=(1, 0.9, 1)), 0.006)
    c.peca(f, c.esfera((mx + 0.12, my + 0.155, mz + 0.03), 0.015, "ouro", segs=5, aneis=3), 0.003)
    c.peca(f, c.tubo([(mx + 0.17, my + 0.08, mz + 0.03), (mx + 0.22, my + 0.11, mz + 0.03)], [0.012, 0.008], segs=4, linhas="azul"), 0.003)
    for s in (-1, 1):
        c.peca(f, c.cilindro((mx + 0.18 * s, 0.0, mz + 0.45), 0.2, 0.12, "branco", r_topo=0.1, segs=7), 0.006)
        c.peca(f, c.esfera((mx + 0.18 * s, 0.22, mz + 0.45), 0.1, "rosa_f", segs=7, aneis=4, escala=(1, 0.5, 1)), 0.005)
    c.ancora("mesa", (mx, my + 0.04, mz), 0.4)
    for k in range(1):
        g = c.grupo(f"vapor_cha{k}", pivo=(mx + 0.22, my + 0.15, mz + 0.03))
        c.peca(g, c.esfera((mx + 0.22, my + 0.15, mz + 0.03), 0.02, "branco_luz", segs=5, aneis=3), 0, luz=True)
        ciclo(c, g, 80, k * 40, lambda fa: {("pos", "y"): 0.25 * fa, ("pos", "x"): 0.03 * math.sin(fa * 12),
                                            ("esc", "xyz"): pulso(fa, 0.3) * 1.4}, passo=5)


def lampioes(c, f):
    for k, (x, z) in enumerate(((1.45, -1.2), (-0.95, -2.05), (4.1, -0.1))):
        c.peca(f, c.cilindro((x, 0, z), 0.14, 0.09, "ouro", r_topo=0.06, segs=6), 0.007)
        c.peca(f, c.cilindro((x, 0.14, z), 1.0, 0.035, "ouro", r_topo=0.025, segs=6), 0.006)
        c.peca(f, c.cilindro((x, 1.14, z), 0.05, 0.1, "ouro", segs=6, r_topo=0.12), 0.005)
        c.peca(f, c.cilindro((x, 1.19, z), 0.16, 0.1, "branco", segs=6, r_topo=0.09), 0.006)
        c.peca(f, c.cilindro((x, 1.35, z), 0.08, 0.13, "ouro", r_topo=0.001, segs=6), 0.006)
        c.peca(f, c.esfera((x, 1.37 + 0.08, z), 0.03, "ouro", segs=5, aneis=3), 0.003)
        g = c.grupo(f"lampiao_luz{k}", pivo=(x, 1.27, z), periodo="noite")
        c.peca(g, c.cilindro((x, 1.2, z), 0.14, 0.075, "amarelo_luz", segs=6, r_topo=0.07), 0, luz=True)
        c.peca(g, c.cilindro((x, 0.012, z), 0.004, 0.3, "amarelo_luz", segs=10), 0, luz=True)
        c.oscilar(g, "esc", "xyz", 0.05, ciclos=7 + k, fase=k * 0.3)
    # banco
    bx, bz = 1.75, -0.7
    c.peca(f, c.caixa((bx, 0.28, bz), (0.8, 0.05, 0.28), "branco", chanfro=0.015), 0.007)
    c.peca(f, c.caixa((bx, 0.5, bz - 0.12), (0.8, 0.26, 0.04), "branco", chanfro=0.015), 0.007)
    for s in (-1, 1):
        c.peca(f, c.caixa((bx + s * 0.34, 0.14, bz), (0.05, 0.28, 0.22), "ouro"), 0)


def carruagem(c):
    x0, z0 = -5.0, ZR
    K = 1.55
    g = c.grupo("carruagem", pivo=(x0, 0.0, z0))

    def pc(grp, ob, *a, **k):
        return c.peca(grp, c.mover(ob, escala=K, pivo=(x0, 0.0, z0)), *a, **k)
    pc(g, c.caixa((x0, 0.42, z0), (0.7, 0.34, 0.42), "rosa_f", chanfro=0.04), 0.01)
    pc(g, c.caixa((x0, 0.26, z0), (0.74, 0.05, 0.46), "ouro"), 0.006)
    pc(g, c.cilindro((x0, 0.58, z0), 0.17, 0.3, "rosa_c", r_topo=0.001, segs=8), 0.008)
    pc(g, c.esfera((x0, 0.78, z0), 0.04, "ouro", segs=5, aneis=3), 0.004)
    pc(g, c.caixa((x0, 0.45, z0 + 0.22), (0.26, 0.2, 0.02), "azul"), 0.004)
    pc(g, c.caixa((x0 - 0.45, 0.58, z0), (0.2, 0.05, 0.3), "ouro"), 0.004)
    pc(g, c.caixa((x0 - 0.2, 0.32, z0), (0.05, 0.05, 0.6), "ouro"), 0.003)
    pc(g, c.caixa((x0 + 0.2, 0.32, z0), (0.05, 0.05, 0.6), "ouro"), 0.003)
    # dois pôneis brancos puxando
    for j, dz in enumerate((-0.12, 0.12)):
        px_ = x0 + 0.85
        pc(g, c.esfera((px_, 0.34, z0 + dz), 0.14, "branco", segs=8, aneis=5, escala=(1.5, 0.9, 0.8)), 0.007)
        pc(g, c.tubo([(px_ + 0.14, 0.4, z0 + dz), (px_ + 0.24, 0.52, z0 + dz)], 0.045, segs=5, linhas="branco"), 0.005)
        pc(g, c.esfera((px_ + 0.29, 0.54, z0 + dz), 0.06, "branco", segs=6, aneis=4, escala=(1.4, 1, 0.9)), 0.005)
        pc(g, c.extrudar([(0, 0), (-0.08, 0.0), (-0.1, 0.1), (0.0, 0.12)], 0.02, "rosa_f", origem=(px_ + 0.2, 0.52, z0 + dz)), 0.003)
        for lx in (-0.1, 0.12):
            pc(g, c.tubo([(px_ + lx * 1.5, 0.26, z0 + dz), (px_ + lx * 1.5, 0.02, z0 + dz)], 0.022, segs=4, linhas="branco"), 0.004)
    pc(g, c.tubo([(x0 + 0.38, 0.34, z0 - 0.12), (x0 + 0.85, 0.36, z0 - 0.12)], 0.01, segs=3, linhas="ouro"), 0)
    pc(g, c.tubo([(x0 + 0.38, 0.34, z0 + 0.12), (x0 + 0.85, 0.36, z0 + 0.12)], 0.01, segs=3, linhas="ouro"), 0)
    T = {("pos", "x"): [(0, 0), (30, 0), (190, 10.4), (LOOP, 10.4)],
         ("pos", "y"): [(q, 0.02 * math.sin(q * 0.9)) for q in range(30, 191, 4)],
         ("vis", "xyz"): [(0, 0), (30, 1), (190, 0), (LOOP, 0)]}
    T[("pos", "y")] = [(0, 0)] + T[("pos", "y")] + [(LOOP, 0)]
    c.chaves_multi(g, T, interp="LINEAR")
    for nome, wx in (("roda_tras", x0 - 0.22), ("roda_frente", x0 + 0.22)):
        gr = c.grupo(nome, pivo=(x0 + (wx - x0) * K, 0.17 * K, z0), pai=g)
        for dz in (-0.26, 0.26):
            pc(gr, c.toro((wx, 0.17, z0 + dz), 0.14, 0.025, "ouro", segs=9, segs_tubo=4, rot=(90, 0, 0)), 0.006)
            for a in (0, 90):
                pc(gr, c.caixa((wx, 0.17, z0 + dz), (0.27, 0.014, 0.014), "ouro", rot=(0, 0, a)), 0)
        c.chaves(gr, "rot", "z", [(0, 0), (30, 0), (190, -2600), (LOOP, -2600)], interp="LINEAR")


def construir(c: Cena):
    ceus(c, {"dia": ("ceu_dia", "ceu_dia2"), "tarde": ("ceu_tarde", "ceu_tarde2"), "noite": ("ceu_noite", "ceu_noite2")})
    # astros
    g = c.grupo("sol", pivo=(-3.3, 3.3, -8.4), periodo="dia")
    c.peca(g, c.cilindro((-3.3, 3.3, -8.4), 0.05, 0.8, "sol", eixo="z", segs=24), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.05, ciclos=3)
    g = c.grupo("sol_raios", pivo=(-3.3, 3.3, -8.42), periodo="dia")
    for k in range(12):
        a = 2 * math.pi * k / 12
        c.peca(g, c.extrudar([(math.cos(a - 0.12) * 0.95, math.sin(a - 0.12) * 0.95), (math.cos(a) * 1.35, math.sin(a) * 1.35),
                              (math.cos(a + 0.12) * 0.95, math.sin(a + 0.12) * 0.95)], 0.03, "sol",
                             origem=(-3.3, 3.3, -8.42)), 0, luz=True)
    c.girar(g, "z", -1)
    g = c.grupo("sol_tarde", pivo=(3.2, 1.2, -8.4), periodo="tarde")
    c.peca(g, c.cilindro((3.2, 1.2, -8.4), 0.05, 1.3, "sol", eixo="z", segs=28), 0, luz=True)
    c.peca(g, c.cilindro((3.2, 1.2, -8.42), 0.05, 1.8, "rosa_luz", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.1, ciclos=1)
    g = c.grupo("lua", pivo=(3.0, 3.3, -8.4), periodo="noite")
    c.peca(g, c.cilindro((3.0, 3.3, -8.4), 0.05, 0.85, "lua", eixo="z", segs=28), 0, luz=True)
    c.peca(g, c.cilindro((3.35, 3.45, -8.36), 0.05, 0.72, "ceu_noite", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "rot", "z", 3, ciclos=1)
    estrelas_ceu(c, [(-2.5, 3.0), (-0.6, 3.6), (1.2, 3.2), (-4.6, 2.5), (5.0, 3.2), (-1.6, 2.4), (4.4, 2.2), (0.3, 4.0)],
                 ["branco_luz", "amarelo_luz", "rosa_luz"])
    for k, (x, y, z, e, dx) in enumerate(((-3.4, 2.7, -5.5, 1.3, 0.6), (3.3, 3.0, -6.0, 1.5, -0.5), (0.2, 3.4, -7.0, 1.7, 0.4))):
        g = c.grupo(f"nuvem{k}", pivo=(x, y, z))
        nuvem_plana(c, g, (x, y, z), e, "branco", cont=0.014, prof=0.4)
        c.oscilar_multi(g, [("pos", "x", dx, 1, k * 0.2), ("pos", "y", 0.05, 2, k * 0.1)])

    f = c.grupo("fixo")
    jardim_fixo(c, f)
    castelo(c, f)
    arco_rosas(c, f)
    roseiras(c, f)
    chafariz(c, f)
    lago_e_cisne(c, f)
    mesa_cha(c, f)
    lampioes(c, f)
    carruagem(c)

    # borboletas, pétalas, pássaros e brilhos
    for k, (pos, esc, a, b, rx, ry, rz, fase) in enumerate((((-1.4, 1.5, 0.4), 1.6, "rosa_f", "lilas", 0.5, 0.2, 0.2, 0.0),
                                                            ((1.6, 1.4, 0.2), 1.5, "amarelo", "laranja", 0.55, 0.25, 0.2, 0.4),
                                                            ((0.4, 2.1, -1.3), 1.3, "azul", "branco", 0.7, 0.2, 0.2, 0.7),
                                                            ((3.0, 1.0, 0.6), 1.4, "lilas", "rosa_c", 0.4, 0.2, 0.2, 0.2))):
        borboleta(c, f"borb{k}", pos, esc, a, b, rx=rx, ry=ry, rz=rz, fase=fase, bater=12 + 2 * (k % 3))
    for k, (x, z, off, cor) in enumerate(((-1.0, -0.3, 0, "rosa_f"), (0.8, -0.9, 60, "rosa_c"), (2.0, 0.3, 120, "rosa_f"),
                                          (-2.6, 0.1, 180, "branco"), (3.2, -0.5, 30, "rosa_c"))):
        g = c.grupo(f"petala{k}", pivo=(x, 2.6, z))
        pts = [(0, 0.05), (0.035, 0.0), (0, -0.05), (-0.035, 0.0)]
        c.peca(g, c.extrudar(pts, 0.006, cor, origem=(x, 2.6, z)), 0.003)
        ciclo(c, g, 240, off, lambda fa, k=k: {("pos", "y"): -2.55 * fa, ("pos", "x"): 0.4 * math.sin(fa * 5 * math.pi + k),
                                               ("rot", "z"): 80 * math.sin(fa * 5 * math.pi + k), ("rot", "y"): 400 * fa,
                                               ("esc", "xyz"): pulso(fa, 0.05)}, passo=6)
    for k, (x, y, z) in enumerate(((-1.0, 0.9, -0.4), (1.2, 1.1, -0.6), (3.5, 1.3, -0.3))):
        g = c.grupo(f"brilho_magico{k}", pivo=(x, y, z))
        brilho4(c, g, (x, y, z), 0.09, "amarelo_luz" if k % 2 else "branco_luz")
        c.oscilar_multi(g, [("esc", "xyz", 0.8, 3 + k % 2, k * 0.2), ("pos", "y", 0.08, 2, k * 0.3)])
    # pássaros cruzando o céu (dia e tarde)
    for per, k, (y, z, off, esc) in (("dia", 0, (2.5, -6.0, 0, 1.0)), ("dia", 1, (2.9, -6.5, 70, 0.8)), ("tarde", 2, (2.3, -6.0, 120, 1.1)),
                                     ("tarde", 3, (2.8, -6.4, 190, 0.9))):
        g = c.grupo(f"passaro{k}", pivo=(-6.0, y, z), periodo=per)
        c.peca(g, c.esfera((-6.0, y, z), 0.06 * esc, "branco", segs=6, aneis=4, escala=(1.4, 0.9, 0.9)), 0.005)
        c.peca(g, c.esfera((-5.93, y + 0.02, z), 0.035 * esc, "branco", segs=5, aneis=3), 0.004)
        c.peca(g, c.extrudar([(0, 0), (0.03, 0.0), (0.0, 0.02)], 0.01, "laranja", origem=(-5.89, y + 0.02, z)), 0)
        ga = c.grupo(f"passaro{k}_asas", pivo=(-6.0, y, z), pai=g)
        c.peca(ga, c.extrudar([(-0.02, 0), (-0.14 * esc, 0.07 * esc), (-0.3 * esc, 0.03 * esc), (-0.15 * esc, -0.01 * esc)], 0.01, "branco",
                              origem=(-6.0, y, z)), 0.004)
        c.peca(ga, c.extrudar([(0.02, 0), (0.15 * esc, -0.01 * esc), (0.3 * esc, 0.03 * esc), (0.14 * esc, 0.07 * esc)], 0.01, "branco",
                              origem=(-6.0, y, z)), 0.004)
        c.oscilar(ga, "esc", "y", 0.8, ciclos=10 + k, fase=k * 0.2)
        ciclo(c, g, 240, off, lambda fa, k=k: {("pos", "x"): 12.0 * fa, ("pos", "y"): 0.35 * math.sin(fa * 5 * math.pi + k),
                                               ("esc", "xyz"): pulso(fa, 0.04)}, passo=6)
    # âncoras
    c.ancora("parede", (-0.0, 2.55, ZA - 0.2), 0.5)
    c.ancora("teto", (0.0, 2.85, -2.0), 3.4)
    c.ancora("chao_e", (-1.35, 0.0, -0.45), 0.8)
    c.ancora("chao_d", (3.05, 0.0, 0.45), 0.85)
    c.ancora("porta", (0.0, 0.78, ZC + 0.58), 0.4)


def main():
    a = args_padrao("lazer_unicornio_princesa")
    c = Cena("lazer_unicornio_princesa", PALETA)
    construir(c)
    exportar_leve(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
