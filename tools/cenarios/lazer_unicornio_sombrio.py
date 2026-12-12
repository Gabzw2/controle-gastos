#!/usr/bin/env python3
"""Lazer do Unicórnio Sombrio: FLORESTA SOMBRIA ENCANTADA.

Portal em arco de pedra com cerca de ferro, árvores retorcidas com lanternas fantasma e vinhas, cogumelos roxos
brilhando, lua crescente gigante, névoa rasteira, corujas piscando, morcegos cruzando a lua, aranha descendo no fio,
caldeirão borbulhando, abóbora de lanterna, lápides com fantasminha; eventos: olhos no escuro, raio no céu e um
fantasma que atravessa a cena.

  /tmp/bvenv/bin/python tools/cenarios/lazer_unicornio_sombrio.py -o /tmp/cenarios/lazer_unicornio_sombrio.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _uni_comum import (brilho4, ciclo, ceus, crescente_pts, estrela_pts, estrelas_ceu, exportar_leve,  # noqa: E402
                        nuvem_plana, pulso)

PALETA = {
    "musgo": tons("5E8086", 0.20, 0.38, 0.12),
    "relva": tons("3F7E78", 0.22, 0.40, 0.18),
    "pedra": tons("9A96B8", 0.20, 0.36, 0.20),
    "arvore": tons("5A4468", 0.22, 0.40, 0.15),
    "longe": tons("3B3060", 0.15, 0.30, 0.0),
    "ferro": tons("39364E", 0.20, 0.36, 0.25),
    "fantasma": tons("F1ECFF", 0.14, 0.28, 0.0),
    "creme": tons("EBDDC6", 0.16, 0.30, 0.1),
    "laranja": tons("F08A32", 0.18, 0.34, 0.25),
    "nevoa": tons("B5A5E0", 0.10, 0.22, 0.12),
    "coruja": tons("8C6A52", 0.18, 0.34, 0.15),
    "madeira": tons("7A5640", 0.20, 0.36, 0.12),
    "roxo_luz": plano("C26BFF"), "verde_luz": plano("78FFB0"), "amarelo_luz": plano("FFD65A"),
    "rosa_luz": plano("FF7BD5"), "branco_luz": plano("F4EFFF"),
    "lua": plano("FFF1B8"), "halo": plano("7C62C8"),
    "ceu_dia": plano("7D8EB4"), "ceu_dia2": plano("B3BFD8"),
    "ceu_tarde": plano("6A3A86"), "ceu_tarde2": plano("E9825E"),
    "ceu_noite": plano("141040"), "ceu_noite2": plano("34276E"),
    "flash": plano("EAE2FF"),
    "poco": plano("2A2142"),
    "caldo": tons("2C2A3E", 0.2, 0.4, 0.3),
}


def tronco(c, g, pts, r0, r1, cor="arvore", segs=6, cont=0.012):
    n = len(pts)
    rs = [lerp(r0, r1, i / (n - 1)) for i in range(n)]
    c.peca(g, c.tubo(pts, rs, segs=segs, linhas=cor), cont)


def cogumelo(c, g, pos, r, cap="roxo_luz"):
    x, y, z = pos
    c.peca(g, c.cilindro((x, y, z), r * 1.5, r * 0.28, "creme", r_topo=r * 0.2, segs=6), 0.006)
    c.peca(g, c.esfera((x, y + r * 1.45, z), r, cap, segs=8, aneis=4, escala=(1, 0.62, 1)), 0.008, luz=True)
    for dx, dz in ((0.35, 0.78), (-0.4, 0.7)):
        c.peca(g, c.cilindro((x + dx * r, y + r * 1.72, z + dz * r), 0.01, r * 0.17, "branco_luz", eixo="z", segs=5), 0,
               luz=True)


def coruja(c, nome, pos, esc, fixo, fase=0.0):
    x, y, z = pos
    e = esc
    c.peca(fixo, c.esfera((x, y + 0.14 * e, z), 0.15 * e, "coruja", segs=8, aneis=6, escala=(1, 1.25, 0.95)), 0.007)
    c.peca(fixo, c.esfera((x, y + 0.11 * e, z + 0.1 * e), 0.1 * e, "creme", segs=7, aneis=5, escala=(0.9, 1.1, 0.4)), 0)
    g = c.grupo(nome, pivo=(x, y + 0.3 * e, z))
    c.peca(g, c.esfera((x, y + 0.33 * e, z), 0.14 * e, "coruja", segs=8, aneis=6, escala=(1.1, 0.9, 0.95)), 0.007)
    for s in (-1, 1):
        c.peca(g, c.extrudar([(0, 0), (0.05 * e, 0), (0.03 * e * s, 0.09 * e)] if s > 0 else
                             [(0, 0), (-0.03 * e, 0.09 * e), (-0.05 * e, 0)], 0.03 * e, "coruja",
                             origem=(x + s * 0.08 * e, y + 0.42 * e, z)), 0.005)
        c.peca(g, c.cilindro((x + s * 0.06 * e, y + 0.34 * e, z + 0.12 * e), 0.012, 0.055 * e, "creme", eixo="z", segs=8), 0.003)
    c.peca(g, c.extrudar([(0, 0.02 * e), (0.025 * e, -0.015 * e), (-0.025 * e, -0.015 * e)], 0.02 * e, "laranja",
                         origem=(x, y + 0.3 * e, z + 0.14 * e)), 0.003)
    go = c.grupo(nome + "_olhos", pivo=(x, y + 0.34 * e, z + 0.13 * e), pai=g)
    for s in (-1, 1):
        c.peca(go, c.cilindro((x + s * 0.06 * e, y + 0.34 * e, z + 0.128 * e), 0.012, 0.038 * e, "amarelo_luz", eixo="z",
                              segs=8), 0, luz=True)
        c.peca(go, c.cilindro((x + s * 0.06 * e, y + 0.34 * e, z + 0.138 * e), 0.006, 0.016 * e, "preto", eixo="z", segs=6),
               0, luz=True)
    a = int(30 + fase * 100)
    c.piscar(go, [(0, a), (a + 5, a + 100), (a + 105, LOOP)] if a + 105 < LOOP else [(0, a), (a + 5, LOOP)])
    c.chaves(g, "rot", "y", [(0, 0), (40, 0), (55, 38), (110, 38), (125, -22), (170, -22), (185, 0), (LOOP, 0)])


def lanterna(c, nome, topo, comp, fase, cor="verde_luz"):
    x, y, z = topo
    g = c.grupo(nome, pivo=topo)
    c.peca(g, c.tubo([(x, y, z), (x, y - comp, z)], 0.007, segs=3, linhas="ferro"), 0)
    yy = y - comp
    c.peca(g, c.cilindro((x, yy - 0.2, z), 0.2, 0.08, "ferro", segs=6, r_topo=0.07), 0.007)
    c.peca(g, c.cilindro((x, yy - 0.01, z), 0.04, 0.09, "ferro", r_topo=0.03, segs=6), 0.005)
    c.peca(g, c.esfera((x, yy - 0.1, z), 0.065, cor, segs=7, aneis=5, escala=(1, 1.3, 1)), 0, luz=True)
    c.peca(g, c.toro((x, yy - 0.215, z), 0.08, 0.01, "ferro", segs=8, segs_tubo=4), 0)
    c.oscilar_multi(g, [("rot", "z", 7, 2, fase), ("rot", "x", 3, 1, fase + 0.2)])
    gf = c.grupo(nome + "_chama", pivo=(x, yy - 0.1, z), pai=g)
    c.peca(gf, c.esfera((x, yy - 0.1, z), 0.09, cor, segs=6, aneis=4, escala=(1, 1.1, 1)), 0, luz=True)
    c.oscilar(gf, "esc", "xyz", 0.25, ciclos=6, fase=fase)


def construir(c: Cena):
    # ------------------------------------------------ céu, lua, estrelas, raio
    ceus(c, {"dia": ("ceu_dia", "ceu_dia2"), "tarde": ("ceu_tarde", "ceu_tarde2"), "noite": ("ceu_noite", "ceu_noite2")})
    estrelas_ceu(c, [(-2.0, 3.2), (-0.6, 3.7), (3.6, 3.4), (-4.2, 2.6), (4.8, 2.4), (0.4, 3.0), (-5.6, 3.5)],
                 ["branco_luz", "amarelo_luz", "rosa_luz"])
    mx, my, mz = 3.0, 3.2, -8.3
    g = c.grupo("lua_halo", pivo=(mx, my, mz - 0.06))
    c.peca(g, c.cilindro((mx, my, mz - 0.06), 0.04, 1.5, "halo", eixo="z", segs=24), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.07, ciclos=2)
    g = c.grupo("lua", pivo=(mx, my, mz))
    c.peca(g, c.extrudar(crescente_pts(1.05, 0.9, 0.5, 0.25), 0.05, "lua", origem=(mx, my, mz), rot=(0, 0, 25)), 0, luz=True)
    c.oscilar(g, "rot", "z", 2.5, ciclos=1)
    g = c.grupo("raio_flash", pivo=(0, 6, -8.7))
    c.peca(g, c.caixa((0, 5.5, -8.7), (70, 22, 0.1), "flash"), 0, luz=True)
    c.piscar(g, [(118, 121), (126, 131)])
    g = c.grupo("raio_corisco", pivo=(-3.2, 3.2, -8.5))
    pts = [(-3.0, 4.2), (-3.35, 3.5), (-3.1, 3.4), (-3.55, 2.4), (-3.05, 2.9), (-3.25, 3.0), (-2.9, 3.7)]
    c.peca(g, c.extrudar(pts, 0.04, "branco_luz", origem=(0, 0, -8.5)), 0, luz=True)
    c.piscar(g, [(118, 121), (126, 131)])

    # ------------------------------------------------ chão, caminho de pedras, grama
    f = c.grupo("fixo")
    c.peca(f, c.caixa((0, -0.2, -1.2), (13.5, 0.4, 7.4), "musgo"), 0, plano=True)
    for k, (x, z, w) in enumerate([(0.0, 1.2, 0.5), (0.15, 0.6, 0.45), (-0.1, -0.9, 0.5), (0.2, -1.5, 0.45), (0.0, -2.1, 0.5),
                                    (-0.1, -2.7, 0.45)]):
        c.peca(f, c.caixa((x, 0.015, z), (w * 1.5, 0.03, w), "pedra", chanfro=0.01), 0.005, plano=True)
    for k in range(14):
        x = -6 + k * 0.9 + (k * 37 % 5) * 0.08
        z = -3.8 - (k % 3) * 0.3
        c.peca(f, c.esfera((x, 0.0, z), 0.8, "longe", segs=8, aneis=4, escala=(1.4, 0.7, 1)), 0)
    # tufos de grama (zigue-zague plano)
    for k, (x, z) in enumerate([(-1.3, -0.2), (1.35, 0.1), (-2.0, 0.9), (2.2, 1.0), (-0.9, 1.5), (0.9, -1.6), (-3.1, 0.4),
                                (3.2, -0.3), (-2.4, -2.2), (2.5, -2.4)]):
        pts = [(-0.12, 0), (-0.09, 0.2), (-0.04, 0.08), (0.0, 0.3), (0.04, 0.08), (0.09, 0.22), (0.12, 0)]
        c.peca(f, c.extrudar(pts, 0.02, "relva", origem=(x, 0.0, z)), 0.004)
    # ------------------------------------------------ portal em arco de pedra + cerca de ferro
    gz = -3.2
    for s in (-1, 1):
        c.peca(f, c.cilindro((s * 0.85, 0, gz), 1.75, 0.24, "pedra", r_topo=0.2, segs=8), 0.01)
        c.peca(f, c.cilindro((s * 0.85, 1.75, gz), 0.08, 0.3, "pedra", segs=8), 0.008)
        c.peca(f, c.cilindro((s * 0.85, 1.83, gz), 0.2, 0.15, "pedra", r_topo=0.001, segs=6), 0.008)
        c.peca(f, c.cilindro((s * 0.85, 0, gz), 0.1, 0.3, "pedra", segs=8), 0.008)
    arco = [(0.85 * math.cos(math.radians(a)), 1.95 + 0.85 * math.sin(math.radians(a)) * (1.05 if a != 90 else 1.1), gz)
            for a in range(0, 181, 15)]
    c.peca(f, c.tubo(arco, 0.12, 0.2, segs=6, linhas="pedra"), 0.01)
    c.peca(f, c.caixa((0, 2.9, gz), (0.28, 0.2, 0.32), "pedra", chanfro=0.02), 0.008, plano=True)
    c.peca(f, c.esfera((0, 3.04, gz), 0.1, "pedra", segs=7, aneis=4), 0.006)
    for s in (-1, 1):
        barras = []
        for k in range(8):
            xx = s * (1.3 + k * 0.27)
            barras.append(c.caixa((xx, 0.62, gz), (0.05, 1.24, 0.05), "ferro"))
            barras.append(c.cilindro((xx, 1.24, gz), 0.14, 0.04, "ferro", r_topo=0.001, segs=4))
        barras.append(c.caixa((s * 2.4, 0.35, gz), (2.3, 0.05, 0.05), "ferro"))
        barras.append(c.caixa((s * 2.4, 1.0, gz), (2.3, 0.05, 0.05), "ferro"))
        c.peca(f, c.juntar_obs(barras), 0.006, plano=True)
        c.peca(f, c.caixa((s * 3.75, 0.7, gz), (0.28, 1.4, 0.28), "pedra", chanfro=0.02), 0.008, plano=True)
    # ------------------------------------------------ árvores retorcidas
    # esquerda (grande)
    tx, tz = -2.8, -1.7
    tronco(c, f, [(tx, 0, tz), (tx - 0.15, 0.7, tz), (tx + 0.3, 1.4, tz), (tx, 2.1, tz), (tx + 0.45, 2.8, tz)], 0.34, 0.1)
    tronco(c, f, [(tx + 0.28, 1.4, tz), (tx + 0.9, 1.75, tz), (tx + 1.5, 1.95, tz), (tx + 1.9, 2.55, tz)], 0.12, 0.04, segs=5)
    tronco(c, f, [(tx, 2.1, tz), (tx - 0.6, 2.5, tz), (tx - 1.0, 3.0, tz)], 0.1, 0.035, segs=5)
    tronco(c, f, [(tx + 1.0, 1.8, tz), (tx + 1.2, 1.2, tz + 0.05)], 0.05, 0.03, segs=4)
    for k, (dx, dy) in enumerate(((1.6, 2.05), (1.85, 2.45), (-0.8, 2.85))):  # galhos finos
        tronco(c, f, [(tx + dx, dy, tz), (tx + dx + 0.3, dy + 0.18, tz), (tx + dx + 0.45, dy + 0.1, tz)], 0.03, 0.01, segs=3,
               cont=0.005)
    c.peca(f, c.esfera((tx + 0.12, 0.8, tz + 0.3), 0.12, "poco", segs=7, aneis=5, escala=(0.8, 1.2, 0.3)), 0)  # buraco
    # direita
    ux, uz = 3.0, -2.0
    tronco(c, f, [(ux, 0, uz), (ux + 0.2, 0.8, uz), (ux - 0.15, 1.6, uz), (ux + 0.1, 2.4, uz), (ux - 0.3, 3.0, uz)], 0.36, 0.1)
    tronco(c, f, [(ux - 0.1, 1.6, uz), (ux - 0.8, 1.9, uz), (ux - 1.3, 1.85, uz)], 0.1, 0.045, segs=5)
    tronco(c, f, [(ux + 0.05, 2.3, uz), (ux + 0.8, 2.6, uz), (ux + 1.2, 3.1, uz)], 0.1, 0.035, segs=5)
    c.peca(f, c.esfera((ux - 0.2, 0.9, uz + 0.34), 0.2, "poco", segs=8, aneis=6, escala=(0.9, 1.25, 0.3)), 0)  # oco com olhos
    # árvores ao fundo (silhuetas)
    for k, (x, z, h) in enumerate(((-4.4, -4.2, 3.0), (-1.9, -5.0, 3.3), (1.5, -4.8, 3.1), (4.3, -4.4, 3.2), (-0.2, -6.2, 3.6))):
        tronco(c, f, [(x, 0, z), (x + 0.2, h * 0.35, z), (x - 0.15, h * 0.7, z), (x + 0.1, h, z)], 0.3, 0.07, "longe", segs=5, cont=0)
        tronco(c, f, [(x + 0.1, h * 0.5, z), (x + 0.7, h * 0.65, z), (x + 0.9, h * 0.9, z)], 0.07, 0.03, "longe", segs=4, cont=0)
        tronco(c, f, [(x - 0.1, h * 0.7, z), (x - 0.6, h * 0.85, z)], 0.05, 0.02, "longe", segs=4, cont=0)
    # ------------------------------------------------ lápides
    for k, (x, z, inc) in enumerate(((-1.5, -1.5, 8), (1.6, -1.9, -6), (-4.2, -0.8, 5))):
        pts = [(-0.17, 0), (0.17, 0), (0.17, 0.4)] + [(0.17 * math.cos(math.radians(a)), 0.4 + 0.17 * math.sin(math.radians(a)))
                                                       for a in range(30, 151, 30)] + [(-0.17, 0.4)]
        c.peca(f, c.extrudar(pts, 0.09, "pedra", origem=(x, 0.0, z), rot=(0, 0, inc)), 0.008)
        c.peca(f, c.extrudar(crescente_pts(0.07, 0.06, 0.03, 0.01, 12), 0.01, "ferro", origem=(x, 0.4, z + 0.05), rot=(0, 0, inc)),
               0)
    # ------------------------------------------------ cogumelos brilhantes + halos
    for k, (x, z) in enumerate(((-3.4, -0.5), (3.5, -0.8), (-1.5, 0.95), (1.5, 0.9))):
        n = 3 if k < 2 else 2
        for j in range(n):
            cogumelo(c, f, (x + 0.28 * j - 0.1, 0, z + 0.12 * (j % 2)), [0.2, 0.12, 0.15][j] * (1.2 if k < 2 else 0.8))
        g = c.grupo(f"cogu_halo{k}", pivo=(x, 0.01, z))
        c.peca(g, c.cilindro((x + 0.1, 0.008, z), 0.004, 0.55 if k < 2 else 0.35, "halo", segs=12), 0, luz=True)
        c.oscilar(g, "esc", "xyz", 0.12, ciclos=2 + k % 2, fase=k * 0.2)
    # abóbora
    px_, pz_ = -0.95, -0.95
    c.peca(f, c.esfera((px_, 0.17, pz_), 0.2, "laranja", segs=9, aneis=6, escala=(1.2, 0.85, 1.0)), 0.01)
    c.peca(f, c.cilindro((px_, 0.31, pz_), 0.08, 0.025, "relva", segs=5, r_topo=0.015), 0.004)
    g = c.grupo("abobora_rosto", pivo=(px_, 0.17, pz_ + 0.2))
    for s in (-1, 1):
        c.peca(g, c.extrudar([(-0.03, -0.025), (0.03, -0.025), (0, 0.035)], 0.01, "amarelo_luz",
                             origem=(px_ + s * 0.07, 0.21, pz_ + 0.2)), 0, luz=True)
    c.peca(g, c.extrudar([(-0.09, 0.0), (-0.05, -0.04), (0.05, -0.04), (0.09, 0.0), (0.04, -0.015), (-0.04, -0.015)], 0.01,
                         "amarelo_luz", origem=(px_, 0.1, pz_ + 0.2)), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.12, ciclos=8)
    # ------------------------------------------------ altar/mesa com vela e bola de cristal
    ax, az, ay = 1.95, -0.55, 0.32
    c.peca(f, c.cilindro((ax, 0, az), ay, 0.2, "pedra", r_topo=0.15, segs=8), 0.009)
    c.peca(f, c.cilindro((ax, ay, az), 0.04, 0.3, "pedra", segs=10), 0.009)
    c.peca(f, c.cilindro((ax - 0.12, ay + 0.04, az + 0.05), 0.1, 0.03, "creme", segs=6), 0.005)
    c.peca(f, c.cilindro((ax + 0.12, ay + 0.04, az - 0.02), 0.03, 0.07, "ferro", segs=6, r_topo=0.05), 0.004)
    g = c.grupo("cristal", pivo=(ax + 0.12, ay + 0.15, az - 0.02))
    c.peca(g, c.esfera((ax + 0.12, ay + 0.15, az - 0.02), 0.075, "roxo_luz", segs=8, aneis=6), 0.006, luz=True)
    c.peca(g, c.esfera((ax + 0.095, ay + 0.18, az + 0.03), 0.02, "branco_luz", segs=5, aneis=3), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.1, ciclos=3)
    g = c.grupo("vela_chama", pivo=(ax - 0.12, ay + 0.15, az + 0.05))
    c.peca(g, c.esfera((ax - 0.12, ay + 0.17, az + 0.05), 0.028, "amarelo_luz", segs=6, aneis=4, escala=(0.8, 1.6, 0.8)), 0, luz=True)
    c.oscilar_multi(g, [("esc", "y", 0.25, 7, 0.0), ("rot", "z", 8, 5, 0.3)])
    # ------------------------------------------------ caldeirão
    kx, kz = -2.05, -0.2
    c.peca(f, c.esfera((kx, 0.3, kz), 0.26, "caldo", segs=10, aneis=7, escala=(1, 0.85, 1)), 0.009)
    c.peca(f, c.toro((kx, 0.47, kz), 0.2, 0.035, "caldo", segs=10, segs_tubo=4), 0.005)
    for a in (30, 150, 270):
        c.peca(f, c.cilindro((kx + 0.2 * math.cos(math.radians(a)), 0.0, kz + 0.2 * math.sin(math.radians(a))), 0.1, 0.035,
                             "caldo", segs=5), 0.004)
    g = c.grupo("pocao", pivo=(kx, 0.46, kz))
    c.peca(g, c.cilindro((kx, 0.45, kz), 0.01, 0.2, "verde_luz", segs=10), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.04, ciclos=6)
    for k in range(3):
        g = c.grupo(f"bolha{k}", pivo=(kx - 0.07 + 0.07 * k, 0.5, kz))
        c.peca(g, c.esfera((kx - 0.07 + 0.07 * k, 0.5, kz + 0.02), 0.04, "verde_luz", segs=6, aneis=4), 0.004, luz=True)
        ciclo(c, g, 60, k * 20, lambda fa, k=k: {("pos", "y"): 0.55 * fa, ("pos", "x"): 0.06 * math.sin(fa * 9 + k),
                                                 ("esc", "xyz"): pulso(fa, 0.2) * (1.0 + 0.3 * (k % 2))}, passo=4)
    g = c.grupo("fogo_caldeirao", pivo=(kx, 0.06, kz + 0.05))
    c.peca(g, c.esfera((kx - 0.07, 0.1, kz + 0.1), 0.05, "amarelo_luz", segs=6, aneis=4, escala=(0.8, 1.6, 0.8)), 0, luz=True)
    c.peca(g, c.esfera((kx + 0.07, 0.09, kz + 0.1), 0.045, "rosa_luz", segs=6, aneis=4, escala=(0.8, 1.5, 0.8)), 0, luz=True)
    c.oscilar_multi(g, [("esc", "y", 0.3, 8, 0.0), ("esc", "x", 0.12, 5, 0.3)])

    # ------------------------------------------------ portal brilhando e runas giratórias
    g = c.grupo("portal_luz", pivo=(0, 1.2, gz - 0.15))
    for k, (cor, esc) in enumerate((("roxo_luz", 1.0), ("rosa_luz", 0.74), ("branco_luz", 0.46))):
        pts = [(0.78 * esc * math.cos(math.radians(a)), 1.95 * esc * 0.62 + 0.78 * esc * math.sin(math.radians(a)) - 0.55 * esc)
               for a in range(0, 181, 20)] + [(-0.78 * esc, -0.75 * esc), (0.78 * esc, -0.75 * esc)]
        c.peca(g, c.extrudar(pts, 0.02, cor, origem=(0, 1.0 + 0.72 * (1 - esc) * 0.0, gz - 0.15 + k * 0.01)), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.05, ciclos=4)
    g = c.grupo("portal_runas", pivo=(0, 1.55, gz - 0.1))
    for k in range(8):
        a = 2 * math.pi * k / 8
        x, y = 0.5 * math.cos(a), 1.55 + 0.5 * math.sin(a)
        c.peca(g, c.extrudar([(0, 0.07), (0.035, 0), (0, -0.07), (-0.035, 0)], 0.02, "amarelo_luz" if k % 2 else "verde_luz",
                             origem=(x, y, gz - 0.1), rot=(0, 0, math.degrees(a))), 0, luz=True)
    c.girar(g, "z", 1)
    for k in range(2):
        g = c.grupo(f"portal_brilho{k}", pivo=(0, 1.0, gz - 0.12))
        brilho4(c, g, (-0.2 + 0.4 * k, 1.0 + 0.5 * k, gz - 0.12), 0.1, "branco_luz")
        c.oscilar(g, "esc", "xyz", 0.7, ciclos=3 + k, fase=k * 0.4)

    # ------------------------------------------------ lanternas fantasma, vinhas, corujas, aranha
    lanterna(c, "lanterna0", (tx + 1.5, 1.95, tz + 0.05), 0.55, 0.0)
    lanterna(c, "lanterna1", (ux - 1.2, 1.85, uz + 0.05), 0.5, 0.35, "roxo_luz")
    lanterna(c, "lanterna2", (tx + 1.9, 2.55, tz), 0.35, 0.7, "verde_luz")
    g = c.grupo("vinhas", pivo=(tx - 0.8, 2.9, tz))
    for k, (dx, dy, l) in enumerate(((-0.8, 2.95, 0.7), (-0.6, 2.75, 0.5), (0.3, 2.55, 0.8), (1.2, 1.9, 0.6))):
        pts = [(tx + dx, dy, tz + 0.03), (tx + dx + 0.05, dy - l * 0.5, tz + 0.03), (tx + dx - 0.04, dy - l, tz + 0.03)]
        c.peca(g, c.tubo(pts, [0.018, 0.014, 0.004], segs=4, linhas="relva"), 0.004)
        c.peca(g, c.esfera(pts[1], 0.04, "relva", segs=5, aneis=3, escala=(1, 0.6, 0.4)), 0.003)
    c.oscilar(g, "rot", "z", 3.5, ciclos=2)
    g = c.grupo("vinhas_d", pivo=(ux, 3.0, uz))
    for k, (dx, dy, l) in enumerate(((0.9, 2.65, 0.7), (1.15, 2.95, 0.55), (-1.0, 1.85, 0.5))):
        pts = [(ux + dx, dy, uz + 0.03), (ux + dx + 0.04, dy - l * 0.5, uz + 0.03), (ux + dx - 0.03, dy - l, uz + 0.03)]
        c.peca(g, c.tubo(pts, [0.018, 0.014, 0.004], segs=4, linhas="relva"), 0.004)
    c.oscilar(g, "rot", "z", -3.5, ciclos=2, fase=0.3)
    coruja(c, "coruja0", (ux - 1.15, 1.88, uz), 1.15, f, 0.0)
    coruja(c, "coruja1", (tx - 0.95, 2.93, tz), 0.8, f, 0.55)
    # aranha descendo
    sx, sy = tx + 1.3, 1.95
    teia = [(sx - 0.5, sy + 0.05), (sx - 0.1, sy + 0.12), (sx + 0.0, sy + 0.55), (sx - 0.5, sy + 0.5)]
    g = c.grupo("fio_aranha", pivo=(sx + 0.35, 2.7, tz + 0.1))
    c.peca(g, c.tubo([(sx + 0.35, 2.7, tz + 0.1), (sx + 0.35, 1.7, tz + 0.1)], 0.004, segs=3, linhas="ferro"), 0)
    c.oscilar(g, "esc", "y", 0.3, ciclos=2)
    g = c.grupo("aranha", pivo=(sx + 0.35, 1.7, tz + 0.1))
    c.peca(g, c.esfera((sx + 0.35, 1.7, tz + 0.1), 0.05, "ferro", segs=7, aneis=5), 0.005)
    c.peca(g, c.esfera((sx + 0.35, 1.76, tz + 0.1), 0.03, "ferro", segs=6, aneis=4), 0.004)
    for s in (-1, 1):
        for j in range(3):
            c.peca(g, c.tubo([(sx + 0.35, 1.7, tz + 0.1), (sx + 0.35 + s * 0.09, 1.76 - j * 0.04, tz + 0.1),
                              (sx + 0.35 + s * 0.14, 1.62 - j * 0.05, tz + 0.1)], 0.005, segs=3, linhas="ferro"), 0)
    c.peca(g, c.esfera((sx + 0.34, 1.72, tz + 0.145), 0.015, "rosa_luz", segs=5, aneis=3), 0, luz=True)
    c.oscilar(g, "pos", "y", -0.3, ciclos=2)

    # ------------------------------------------------ névoa rasteira (flutua)
    for k, (y, z, e, dx) in enumerate(((0.05, -2.3, 2.4, 0.5), (0.0, -0.9, 1.7, -0.6), (0.05, -3.8, 3.0, 0.4), (0.0, 1.1, 1.3, 0.5))):
        g = c.grupo(f"nevoa{k}", pivo=(0, y, z))
        for j in range(3):
            nuvem_plana(c, g, (-5 + j * 4.8 + k * 0.8, y, z), e, "nevoa", cont=0, larg=1.4, prof=0.1,
                        bolas=((-0.5, 0.12), (0.0, 0.18), (0.5, 0.1)))
        c.oscilar(g, "pos", "x", dx, ciclos=1, fase=k * 0.25)
    # ------------------------------------------------ morcegos
    for k, (y0, z, esc, off) in enumerate(((2.6, -5.5, 1.3, 0), (2.2, -4.6, 1.0, 100), (3.0, -6.0, 1.6, 170))):
        g = c.grupo(f"morcego{k}", pivo=(-5.0, y0, z))
        x0 = -5.0
        c.peca(g, c.esfera((x0, y0, z), 0.07 * esc, "ferro", segs=6, aneis=4, escala=(0.8, 1.1, 0.8)), 0.006)
        asas = c.grupo(f"morcego{k}_asas", pivo=(x0, y0, z), pai=g)
        for s in (-1, 1):
            P = [(0, 0.0), (0.06, 0.07), (0.16, 0.09), (0.3, 0.05), (0.22, 0.01), (0.16, 0.035), (0.1, -0.03), (0.04, -0.01)]
            if s < 0:
                P = [(-px_, py_) for px_, py_ in P][::-1]
            P = [(px_ * esc, py_ * esc) for px_, py_ in P]
            c.peca(asas, c.extrudar(P, 0.012, "ferro", origem=(x0, y0, z)), 0.005)
        c.oscilar(asas, "esc", "y", 0.7, ciclos=12, fase=k * 0.2)
        ciclo(c, g, 240, off, lambda fa, y0=y0: {("pos", "x"): 10.0 * fa, ("pos", "y"): 0.4 * math.sin(fa * 6 * math.pi),
                                                 ("esc", "xyz"): pulso(fa, 0.05)}, passo=6)
    # ------------------------------------------------ olhos no escuro (evento)
    for k, (x, y, z, jan) in enumerate(((-3.55, 0.6, -0.55, [(40, 72), (77, 104)]), (-2.75, 0.8, -1.35, [(150, 186), (191, 226)]),
                                        (2.95, 0.9, -1.62, [(96, 130), (136, 162)]))):
        if k < 2:
            pass
        bx, by, bz = (x, 0.35, z - 0.05) if k == 0 else (x, y - 0.05, z - 0.1)
        if k == 0:
            f2 = f
            c.peca(f2, c.esfera((x, 0.4, z - 0.1), 0.5, "longe", segs=8, aneis=5, escala=(1.3, 0.9, 0.9)), 0.01)
        g = c.grupo(f"olhos{k}", pivo=(x, y, z + 0.34 if k == 0 else z + 0.0))
        zz = z + 0.3 if k == 0 else z
        for s in (-1, 1):
            c.peca(g, c.esfera((x + s * 0.12, y, zz), 0.05, "amarelo_luz" if k != 1 else "verde_luz", segs=6, aneis=4,
                               escala=(1, 1.2, 0.4)), 0, luz=True)
            c.peca(g, c.cilindro((x + s * 0.12, y, zz + 0.02), 0.01, 0.012, "preto", eixo="z", segs=4), 0, luz=True)
        c.piscar(g, jan)
    # ------------------------------------------------ fantasma que atravessa (evento) e o que paira
    def fantasma(nome, x, y, z, e, anim_cruz=False):
        g = c.grupo(nome, pivo=(x, y, z))
        c.peca(g, c.esfera((x, y + 0.3 * e, z), 0.2 * e, "fantasma", segs=9, aneis=6, escala=(1, 1.05, 0.8)), 0.01)
        c.peca(g, c.cilindro((x, y - 0.05 * e, z), 0.35 * e, 0.2 * e, "fantasma", segs=9, r_topo=0.19 * e), 0.01)
        for k in range(4):
            c.peca(g, c.esfera((x + (k - 1.5) * 0.13 * e, y - 0.05 * e, z), 0.07 * e, "fantasma", segs=5, aneis=3,
                               escala=(1, 1.3, 0.8)), 0.005)
        for s in (-1, 1):
            c.peca(g, c.esfera((x + s * 0.07 * e, y + 0.32 * e, z + 0.15 * e), 0.032 * e, "preto", segs=6, aneis=4,
                               escala=(0.8, 1.3, 0.4)), 0)
            c.peca(g, c.esfera((x + s * 0.13 * e, y + 0.24 * e, z + 0.14 * e), 0.03 * e, "rosa_luz", segs=5, aneis=3,
                               escala=(1, 0.6, 0.3)), 0, luz=True)
        c.peca(g, c.esfera((x, y + 0.22 * e, z + 0.16 * e), 0.025 * e, "preto", segs=6, aneis=4, escala=(1.3, 0.8, 0.4)), 0)
        for s in (-1, 1):
            c.peca(g, c.esfera((x + s * 0.2 * e, y + 0.1 * e, z + 0.04 * e), 0.06 * e, "fantasma", segs=5, aneis=3,
                               escala=(1, 1.3, 0.7)), 0.004)
        return g
    g = fantasma("fantasma_paira", -1.9, 0.75, -1.2, 0.9)
    c.oscilar_multi(g, [("pos", "y", 0.12, 2, 0.0), ("pos", "x", 0.1, 1, 0.0), ("rot", "z", 5, 2, 0.2)])
    g = fantasma("fantasma_cruza", -4.0, 1.0, -1.7, 1.0)
    trilha = {("pos", "x"): [(0, 0), (60, 0), (160, 8.2), (LOOP, 8.2)],
              ("pos", "y"): [(q, 0.2 * math.sin((q - 60) / 100 * 2 * math.pi * 2)) for q in range(0, LOOP + 1, 10)],
              ("vis", "xyz"): [(0, 0), (60, 1), (160, 0), (LOOP, 0)]}
    c.chaves_multi(g, trilha, interp="LINEAR")
    # ------------------------------------------------ folhas caindo, vaga-lumes roxos
    for k, (x, z, off, cor) in enumerate(((-1.2, -1.0, 0, "laranja"), (1.2, -0.6, 90, "roxo_luz"), (2.9, 0.3, 160, "laranja"))):
        g = c.grupo(f"folha{k}", pivo=(x, 2.7, z))
        pts = [(0, 0.07), (0.045, 0.01), (0.03, -0.05), (0, -0.08), (-0.03, -0.05), (-0.045, 0.01)]
        c.peca(g, c.extrudar(pts, 0.008, cor, origem=(x, 2.7, z)), 0.004, luz=(cor == "roxo_luz"))
        ciclo(c, g, 240, off, lambda fa, k=k: {("pos", "y"): -2.6 * fa, ("pos", "x"): 0.35 * math.sin(fa * 6 * math.pi + k),
                                               ("rot", "z"): 70 * math.sin(fa * 6 * math.pi + k),
                                               ("rot", "y"): 360 * fa, ("esc", "xyz"): pulso(fa, 0.05)}, passo=6)
    for k, (x, y, z) in enumerate(((-1.4, 1.1, 0.4), (1.5, 0.8, 0.2), (3.0, 1.6, -0.8), (-3.2, 1.3, -0.2))):
        g = c.grupo(f"vagalume{k}", pivo=(x, y, z))
        c.peca(g, c.esfera((x, y, z), 0.032, "roxo_luz" if k % 2 else "verde_luz", segs=5, aneis=4), 0, luz=True)
        c.peca(g, c.esfera((x, y, z), 0.06, "branco_luz", segs=5, aneis=3, escala=(1, 1, 0.2)), 0, luz=True)
        ciclo(c, g, 240, 0, lambda fa, k=k: {("pos", "x"): 0.45 * math.sin(2 * math.pi * fa + k), ("pos", "y"): 0.2 * math.sin(4 * math.pi * fa + k),
                                             ("pos", "z"): 0.3 * math.cos(2 * math.pi * fa + k),
                                             ("esc", "xyz"): 0.6 + 0.5 * abs(math.sin(6 * math.pi * fa + k))}, passo=8)

    # ------------------------------------------------ círculo mágico, velas flutuantes, cristais, corvo, teia
    # ------------------------------------------------ torre assombrada ao longe (janela piscando)
    for (x, h, w, ln) in ((-1.2, 3.4, 0.55, True), (1.1, 2.7, 0.45, False)):
        z = -6.6
        c.peca(f, c.caixa((x, h / 2, z), (w, h, w), "longe"), 0.0, plano=True)
        c.peca(f, c.cilindro((x, h, z), 1.0, w * 0.85, "longe", r_topo=0.001, segs=4), 0)
        if ln:
            gj = c.grupo("torre_janela", pivo=(x, h * 0.7, z + w / 2))
            c.peca(gj, c.caixa((x, h * 0.7, z + w / 2 + 0.01), (0.12, 0.2, 0.02), "amarelo_luz"), 0, luz=True)
            c.piscar(gj, [(0, 60), (66, 130), (136, LOOP)])
    for (x, z) in ((-0.45, -1.75), (-3.3, -1.5), (3.4, -1.4)):
        for j in range(2):
            cogumelo(c, f, (x + 0.2 * j, 0, z + 0.1 * j), 0.1 - 0.03 * j)
    g = c.grupo("circulo_magico", pivo=(0, 0.02, -1.55))
    c.peca(g, c.toro((0, 0.02, -1.55), 0.95, 0.018, "roxo_luz", segs=28, segs_tubo=4), 0, luz=True)
    c.peca(g, c.toro((0, 0.02, -1.55), 0.7, 0.012, "rosa_luz", segs=24, segs_tubo=4), 0, luz=True)
    c.peca(g, c.extrudar(estrela_pts(0.68, 0.27, 5), 0.01, "roxo_luz", plano="xz", origem=(0, 0.022, -1.55)), 0, luz=True)
    for k in range(8):
        a = 2 * math.pi * k / 8
        c.peca(g, c.extrudar([(0, 0.05), (0.025, 0), (0, -0.05), (-0.025, 0)], 0.01, "amarelo_luz", plano="xz",
                             origem=(0.82 * math.cos(a), 0.024, -1.55 + 0.82 * math.sin(a)), rot=(0, -math.degrees(a), 0)), 0, luz=True)
    c.girar(g, "y", 1)
    for k, (x, y, z) in enumerate(((-1.2, 1.5, -0.9), (1.25, 1.75, -1.1), (0.3, 2.05, -1.5))):
        g = c.grupo(f"vela_flutuante{k}", pivo=(x, y, z))
        c.peca(g, c.cilindro((x, y, z), 0.14, 0.03, "creme", segs=6), 0.005)
        c.peca(g, c.esfera((x, y + 0.18, z), 0.026, "amarelo_luz", segs=6, aneis=4, escala=(0.8, 1.6, 0.8)), 0, luz=True)
        c.oscilar_multi(g, [("pos", "y", 0.1, 2, k * 0.3), ("rot", "z", 5, 1, k * 0.2)])
    g = c.grupo("cristais", pivo=(3.05, 0.0, 0.8))
    for k, (dx, dz, h, r) in enumerate(((0, 0, 0.5, 0.1), (0.18, 0.06, 0.32, 0.07), (-0.16, 0.05, 0.38, 0.08))):
        c.peca(g, c.cilindro((3.05 + dx, 0, 0.8 + dz), h, r, "roxo_luz", r_topo=0.001, segs=5), 0.008, luz=True)
    c.oscilar(g, "esc", "xyz", 0.07, ciclos=3)
    cx_, cy_, cz_ = 2.45, 1.95, -1.99
    g = c.grupo("corvo", pivo=(cx_ - 0.0, cy_, cz_))
    c.peca(g, c.esfera((cx_, cy_ + 0.12, cz_), 0.11, "ferro", segs=7, aneis=5, escala=(1.2, 1.0, 0.9)), 0.007)
    c.peca(g, c.esfera((cx_ - 0.1, cy_ + 0.2, cz_ + 0.02), 0.065, "ferro", segs=6, aneis=4), 0.006)
    c.peca(g, c.extrudar([(0, 0.02), (-0.07, 0), (0, -0.02)], 0.02, "laranja", origem=(cx_ - 0.17, cy_ + 0.2, cz_ + 0.02)), 0.003)
    c.peca(g, c.extrudar([(0, 0.0), (0.16, -0.04), (0.14, 0.04)], 0.02, "ferro", origem=(cx_ + 0.1, cy_ + 0.1, cz_)), 0.004)
    c.peca(g, c.esfera((cx_ - 0.12, cy_ + 0.22, cz_ + 0.06), 0.014, "amarelo_luz", segs=5, aneis=3), 0, luz=True)
    c.chaves(g, "rot", "z", [(0, 0), (30, 0), (36, 9), (42, 0), (60, 0), (66, 9), (72, 0), (150, 0), (156, -7), (162, 0), (LOOP, 0)])
    # teia (tinta) entre os galhos
    wx, wy, wz = tx + 0.9, 1.78, tz + 0.12
    for k in range(5):
        a = math.radians(-5 - 40 * k)
        c.peca(f, c.tinta([(wx, wy, wz), (wx + 0.42 * math.cos(a), wy + 0.42 * math.sin(a) + 0.05, wz)], 0.006, linha="fantasma"), 0)
    for r_ in (0.14, 0.26, 0.38):
        c.peca(f, c.tinta([(wx + r_ * math.cos(math.radians(-5 - 40 * k)), wy + r_ * math.sin(math.radians(-5 - 40 * k)) + 0.01, wz)
                           for k in range(5)], 0.005, linha="fantasma"), 0)

    # ------------------------------------------------ âncoras
    c.ancora("parede", (1.75, 2.35, gz + 0.2), 0.55)
    c.ancora("teto", (0.0, 2.85, -2.2), 3.0)
    c.ancora("chao_e", (-1.6, 0.0, -1.0), 0.85)
    c.ancora("chao_d", (3.0, 0.0, 0.5), 0.85)
    c.ancora("mesa", (ax, ay + 0.04, az + 0.08), 0.4)
    c.ancora("porta", (0.0, 2.5, gz - 0.05), 0.45)


def main():
    a = args_padrao("lazer_unicornio_sombrio")
    c = Cena("lazer_unicornio_sombrio", PALETA)
    construir(c)
    exportar_leve(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
