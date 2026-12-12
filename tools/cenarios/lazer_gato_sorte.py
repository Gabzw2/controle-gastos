#!/usr/bin/env python3
"""Lazer do GATO DA SORTE: a loja/templo da sorte (vermelho e dourado, estilo oriental de brinquedo).

Portal redondo (lua) com céu por período (pipa e nuvens de dia, lanternas flutuantes à tarde, lua, estrelas e
fogos de artifício à noite), lanternas vermelhas e tiras de moedas da sorte balançando, sininhos de vento, envelopes
vermelhos pendurados, balcão com gato de porcelana acenando (desenho próprio), ábaco com contas deslizando, tubo de
varetas da sorte que chacoalha e solta uma vareta, bambu da sorte, incensário com fumaça, laranjeira de kumquat,
chuva de moedas (evento), gatos guardiões de pedra.

  /tmp/bvenv/bin/python tools/cenarios/lazer_gato_sorte.py -o /tmp/cenarios/lazer_gato_sorte.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _gato_comum import (diamante, economizar, estrela4, estrela_grande, estrelas_piscando, exportar,  # noqa: E402
                             fumaca, nuvem, pisca_intervalos, queda, vaga_lume)

PALETA = {
    "vermelho": tons("D2382E", 0.18, 0.34, 0.20),
    "vermelho_e": tons("8E2326", 0.18, 0.34, 0.10),
    "ouro": tons("F6BE3C", 0.18, 0.34, 0.38),
    "jade": tons("3FAE92", 0.18, 0.34, 0.25),
    "jade_e": tons("23705F", 0.18, 0.34, 0.10),
    "madeira": tons("5A2F25", 0.20, 0.36, 0.15),
    "piso": tons("7A4A38", 0.18, 0.32, 0.12),
    "tapete": tons("9C2A3C", 0.18, 0.34, 0.15),
    "branco": tons("FBF6EE", 0.10, 0.22, 0.0),
    "laranja": tons("F5A03B", 0.16, 0.30, 0.25),
    "rosa": tons("F6A8BC", 0.14, 0.28, 0.22),
    "cinza": tons("A9AAB8", 0.18, 0.34, 0.25),
    "bambu": tons("72C463", 0.18, 0.34, 0.25),
    "bronze": tons("B8793A", 0.20, 0.36, 0.30),
    "papel": tons("EDDDB0", 0.14, 0.28, 0.0),
    "ceu_dia": plano("8CD3F5"),
    "ceu_tarde": plano("F59A5B"),
    "ceu_noite": plano("141B4A"),
    "nuvem": plano("FFFFFF"),
    "lua": plano("FFF6CF"),
    "luz_amarela": plano("FFE27A"),
    "fogo_a": plano("FF5A5A"),
    "fogo_c": plano("6AD8FF"),
    "fogo_d": plano("FF8AD8"),
}

ZP = -1.60
GX, GY, GR = 0.0, 1.55, 0.92   # portal redondo


def poli_chao(c, pts, y, linha):
    P = [(x, y, z) for x, z in pts]
    (ax, _, az), (bx, _, bz), (cx_, _, cz) = P[0], P[1], P[2]
    if (bz - az) * (cx_ - ax) - (bx - ax) * (cz - az) < 0:
        P = P[::-1]
    return c.poligonos([P], linha)


def disco(c, g, cx, cy, z, r, linha, segs=24):
    pts = [(cx + r * math.cos(2 * math.pi * k / segs), cy + r * math.sin(2 * math.pi * k / segs), z) for k in range(segs)]
    c.peca(g, c.poligonos([pts], linha), 0, luz=True)


def colina(c, g, cx, cy, z, r, base, amp, fase, linha, luz=False):
    """Faixa de colina recortada no círculo (portal): região entre o arco inferior e a curva da colina."""
    n = 18
    xs = [-r + 2 * r * i / n for i in range(n + 1)]
    polis = []
    ant = None
    for x in xs:
        xx = max(-r * 0.999, min(r * 0.999, x))
        inf = cy - math.sqrt(r * r - xx * xx)
        sup = min(cy + math.sqrt(r * r - xx * xx), max(inf + 0.01, cy + base + amp * math.sin(x * 2.1 + fase)
                                                       + 0.5 * amp * math.sin(x * 4.3 + fase * 2)))
        if ant is not None:
            polis.append([(ant[0], ant[1], z), (xx, inf, z), (xx, sup, z), (ant[0], ant[2], z)])
        ant = (xx, inf, sup)
    c.peca(g, c.poligonos(polis, linha), 0, luz=luz)


def moeda(c, g, x, y, z, r=0.05, esp=0.012, contorno=0.004):
    c.peca(g, c.cilindro((x, y, z - esp / 2), esp, r, "ouro", segs=7, eixo="z"), contorno)
    c.peca(g, c.tinta([(x - r * 0.25, y, z + esp / 2)] + [(x + r * 0.25, y, z + esp / 2)], r * 0.5, linha="vermelho_e", afasta=0.001), 0)


def lanterna(c, nome, x, y, z, esc=1.0, fase=0.0, cord=0.35):
    topo = y + 0.17 * esc + cord
    g = c.grupo(nome, pivo=(x, topo, z))
    r = 0.11 * esc
    c.peca(g, c.esfera((x, y, z), r, "vermelho", segs=10, aneis=6, escala=(1.0, 0.85, 1.0)), 0.007, luz=True)
    for dy in (-0.10, 0.10):
        c.peca(g, c.cilindro((x, y + dy * esc - 0.02 * esc, z), 0.04 * esc, r * 0.52, "ouro", segs=7), 0.003)
    c.peca(g, c.toro((x, y, z), r * 0.99, 0.006, "ouro", segs=12, segs_tubo=3), 0, luz=True)
    c.peca(g, c.tubo([(x, y + 0.10 * esc, z), (x, topo, z)], 0.004, segs=4, linhas="ouro"), 0)
    c.peca(g, c.tubo([(x, y - 0.10 * esc, z), (x, y - 0.24 * esc, z)], 0.006, segs=4, linhas="vermelho_e"), 0)
    c.peca(g, c.cilindro((x, y - 0.32 * esc, z), 0.11 * esc, 0.022 * esc, "vermelho_e", r_topo=0.045 * esc, segs=8), 0.003)
    c.oscilar_multi(g, [("rot", "z", 5.0, 1, fase), ("rot", "x", 3.0, 2, fase + 0.3)])
    return g


def gato_sentado(c, g, cx, cy, cz, s, corpo, mancha=None, bib=True):
    c.peca(g, c.esfera((cx, cy + 0.11 * s, cz), 0.115 * s, corpo, segs=10, aneis=6, escala=(1.0, 1.15, 0.9)), 0.006)
    c.peca(g, c.esfera((cx, cy + 0.27 * s, cz + 0.01 * s), 0.10 * s, corpo, segs=10, aneis=6, escala=(1.15, 1.0, 0.95)), 0.006)
    for sg in (-1, 1):
        c.peca(g, c.extrudar([(0, 0), (0.04 * s * sg, 0.075 * s), (0.08 * s * sg, 0.0)], 0.03 * s, corpo,
                             origem=(cx + 0.02 * s * sg - (0.0 if sg > 0 else 0.0), cy + 0.325 * s, cz)), 0.004)
        c.peca(g, c.esfera((cx + 0.045 * s * sg, cy + 0.255 * s, cz + 0.09 * s), 0.012 * s, "preto", segs=5, aneis=3), 0)
        c.peca(g, c.esfera((cx + 0.09 * s * sg, cy + 0.03 * s, cz + 0.09 * s), 0.035 * s, corpo, segs=6, aneis=4,
                           escala=(1, 0.7, 1.2)), 0.004)
    c.peca(g, c.poligonos([[(cx - 0.015 * s, cy + 0.245 * s, cz + 0.1 * s), (cx + 0.015 * s, cy + 0.245 * s, cz + 0.1 * s),
                            (cx, cy + 0.23 * s, cz + 0.1 * s)]], "rosa"), 0)
    for sg in (-1, 1):
        for dy in (0.0, -0.025):
            c.peca(g, c.tinta([(cx + 0.06 * sg * s, cy + (0.235 + dy) * s, cz + 0.098 * s),
                               (cx + 0.14 * sg * s, cy + (0.235 + dy * 1.8 + 0.01) * s, cz + 0.085 * s)], 0.004 * s), 0)
    if mancha:
        c.peca(g, c.esfera((cx + 0.055 * s, cy + 0.31 * s, cz + 0.045 * s), 0.055 * s, mancha, segs=7, aneis=4, escala=(1, 0.9, 0.5)), 0.003)
    if bib:
        c.peca(g, c.toro((cx, cy + 0.185 * s, cz + 0.005 * s), 0.085 * s, 0.017 * s, "vermelho", segs=10, segs_tubo=3), 0.003)
        c.peca(g, c.esfera((cx, cy + 0.165 * s, cz + 0.085 * s), 0.02 * s, "ouro", segs=6, aneis=4), 0.003)
    c.peca(g, c.tubo([(cx + 0.09 * s, cy + 0.04 * s, cz - 0.03 * s), (cx + 0.17 * s, cy + 0.04 * s, cz - 0.06 * s),
                      (cx + 0.19 * s, cy + 0.13 * s, cz - 0.05 * s)], 0.022 * s, segs=5, linhas=corpo), 0.004)


def construir(c: Cena):
    rng = random.Random(9)
    # =================================================== sala: piso, parede vermelha com moldura dourada
    c.grupo("loja")
    P = lambda ob, ct=0.0, **k: c.peca("loja", ob, ct, **k)  # noqa: E731
    P(c.caixa((0, -0.05, 0.3), (9.4, 0.1, 4.2), "piso"), plano=True)
    for i in range(-15, 16):
        P(c.tinta([(i * 0.3, 0, ZP), (i * 0.3, 0, 2.1)], 0.010, normal=(0, 1, 0)))
    for k, z in enumerate([-1.2, -0.5, 0.2, 0.9, 1.6]):
        for i in range(-15, 15):
            if (i + k) % 3 == 0:
                P(c.tinta([(i * 0.3 + (0.15 if k % 2 else 0), 0, z), (i * 0.3 + 0.3 + (0.15 if k % 2 else 0), 0, z)], 0.008,
                          normal=(0, 1, 0)))
    P(c.caixa((0, 1.95, ZP - 0.05), (9.4, 3.9, 0.1), "vermelho"), plano=True)
    P(c.caixa((0, 0.37, ZP + 0.012), (9.4, 0.74, 0.05), "madeira"), plano=True)
    P(c.caixa((0, 0.76, ZP + 0.03), (9.4, 0.05, 0.07), "ouro"), 0.005)
    for i in range(-9, 10):    # painéis dourados na parte baixa
        x = i * 0.5 + 0.25
        P(c.tinta([(x - 0.18, 0.14, ZP + 0.04), (x + 0.18, 0.14, ZP + 0.04), (x + 0.18, 0.64, ZP + 0.04), (x - 0.18, 0.64, ZP + 0.04)],
                  0.010, fechado=True, linha="ouro"))
        P(diamante(c, x, 0.39, ZP + 0.043, 0.05, "ouro"))
    for x, s in ((-4.5, 1), (4.5, -1)):
        P(c.caixa((x - 0.05 * s, 1.95, 0.3), (0.1, 3.9, 3.8), "vermelho_e"), plano=True)
    # treliça dourada em quadrados na parede (fundo, por trás de tudo)
    for i in range(-8, 9):
        for j in range(0, 4):
            x, y = i * 0.55, 0.95 + j * 0.5
            if abs(x) < GR + 0.2 and y > GY - GR - 0.2 and y < GY + GR + 0.2:
                continue
            P(c.tinta([(x - 0.17, y, ZP + 0.006), (x, y + 0.17, ZP + 0.006), (x + 0.17, y, ZP + 0.006), (x, y - 0.17, ZP + 0.006)],
                      0.014, fechado=True, linha="vermelho_e"))
            P(diamante(c, x, y, ZP + 0.008, 0.035, "ouro"))
    # tapete oval com moedas
    tap = c.cilindro((0, 0.0, 0.05), 0.022, 1.35, "tapete", segs=44)
    c.mover(tap, escala=(1.0, 1.0, 0.6), pivo=(0, 0, 0.05))
    P(tap, 0.008)
    for rr in (1.22, 1.10):
        pts = [(rr * math.cos(a), 0.027, 0.05 + 0.6 * rr * math.sin(a)) for a in [i * math.pi / 22 for i in range(45)]]
        P(c.tinta(pts, 0.018, normal=(0, 1, 0), linha="ouro"))
    for sx in (-1, 1):   # moedas desenhadas no tapete
        mx, mz = sx * 1.0, 0.36
        P(c.cilindro((mx, 0.026, mz), 0.004, 0.09, "ouro", segs=12))
        P(c.caixa((mx, 0.03, mz), (0.05, 0.004, 0.05), "tapete"))

    # =================================================== beiral de telhas e viga com lanternas
    P(c.caixa((0, 2.62, ZP + 0.12), (10.0, 0.24, 0.30), "vermelho_e", chanfro=0.01), 0.010, plano=True)
    P(c.caixa((0, 2.80, ZP + 0.10), (10.2, 0.14, 0.9), "jade_e", chanfro=0.015), 0.010, plano=True)
    for i in range(-16, 17):
        P(c.tinta([(i * 0.31, 2.73, ZP + 0.57), (i * 0.31, 2.87, ZP + 0.57)], 0.014, normal=(0, 0, 1)))
        P(diamante(c, i * 0.31, 2.72, ZP + 0.575, 0.05, "ouro"))
    for x in (-2.1, 2.1):
        for dx in (-0.45, 0.45):
            P(c.caixa((x + dx, 1.3, ZP + 0.12), (0.18, 2.6, 0.18), "vermelho_e", chanfro=0.01), 0.008, plano=True)
        P(c.caixa((x, 2.45, ZP + 0.12), (1.1, 0.07, 0.12), "ouro"), 0.004)
    lanterna(c, "lant_e", -1.25, 1.95, ZP + 0.30, 1.1, 0.0)
    lanterna(c, "lant_d", 1.25, 1.95, ZP + 0.30, 1.1, 0.5)
    lanterna(c, "lant_e2", -2.35, 2.0, ZP + 0.30, 1.25, 0.25)
    lanterna(c, "lant_d2", 2.35, 2.0, ZP + 0.30, 1.25, 0.75)
    lanterna(c, "lant_e3", -3.3, 2.05, ZP + 0.30, 1.0, 0.1)
    lanterna(c, "lant_d3", 3.3, 2.05, ZP + 0.30, 1.0, 0.6)

    # =================================================== portal redondo com céu por período
    zj = ZP + 0.02
    for per, ceu_ in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        gg = c.grupo(f"ceu_{per}", periodo=per)
        disco(c, gg, GX, GY, zj, GR, ceu_)
    colina(c, "ceu_dia", GX, GY, zj + 0.012, GR, -0.55, 0.20, 0.5, "jade")
    colina(c, "ceu_tarde", GX, GY, zj + 0.012, GR, -0.55, 0.20, 0.5, "jade_e")
    colina(c, "ceu_noite", GX, GY, zj + 0.012, GR, -0.55, 0.20, 0.5, "jade_e")
    colina(c, "ceu_dia", GX, GY, zj + 0.020, GR, -0.75, 0.12, 2.0, "jade_e")
    colina(c, "ceu_tarde", GX, GY, zj + 0.020, GR, -0.75, 0.12, 2.0, "madeira")
    colina(c, "ceu_noite", GX, GY, zj + 0.020, GR, -0.75, 0.12, 2.0, "madeira")
    nuvem(c, "nuv_a", -0.35, GY + 0.45, zj + 0.03, 0.30, "nuvem", per="dia", deriva=0.25)
    nuvem(c, "nuv_b", 0.35, GY + 0.1, zj + 0.03, 0.22, "nuvem", per="dia", deriva=0.22, fase=0.4)
    nuvem(c, "nuv_c", 0.2, GY + 0.45, zj + 0.03, 0.22, "nuvem", per="tarde", deriva=0.2, fase=0.2)
    gs = c.grupo("sol_tarde", pivo=(-0.2, GY - 0.12, zj + 0.025), periodo="tarde")
    c.peca(gs, c.cilindro((-0.2, GY - 0.12, zj + 0.025), 0.005, 0.2, "luz_amarela", eixo="z", segs=20), 0, luz=True)
    c.oscilar(gs, "pos", "y", 0.04, ciclos=1)
    gl = c.grupo("lua", pivo=(0.3, GY + 0.45, zj + 0.025), periodo="noite")
    c.peca(gl, c.cilindro((0.3, GY + 0.45, zj + 0.025), 0.005, 0.17, "lua", eixo="z", segs=20), 0, luz=True)
    c.peca(gl, c.cilindro((0.37, GY + 0.49, zj + 0.032), 0.005, 0.14, "ceu_noite", eixo="z", segs=20), 0, luz=True)
    c.oscilar(gl, "pos", "y", 0.02, ciclos=1)
    estrelas_piscando(c, [(-0.5, GY + 0.5), (-0.2, GY + 0.65), (0.0, GY + 0.35), (-0.65, GY + 0.2), (0.55, GY + 0.1),
                          (-0.35, GY + 0.05), (0.1, GY + 0.7), (0.62, GY + 0.45), (-0.1, GY + 0.15)], zj + 0.03, "luz_amarela",
                      ngrupos=3, s=0.02, prefixo="estr_p")
    estrela_grande(c, "estr_g0", -0.55, GY + 0.62, zj + 0.03, 0.06, "lua", 2, 0.0)
    # pipa (dia)
    gp = c.grupo("pipa", pivo=(-0.4, GY + 0.1, zj + 0.03), periodo="dia")
    px_, py_ = -0.4, GY + 0.1
    c.peca(gp, c.poligonos([[(px_, py_ - 0.09, zj + 0.03), (px_ + 0.07, py_, zj + 0.03), (px_, py_ + 0.09, zj + 0.03),
                             (px_ - 0.07, py_, zj + 0.03)]], "vermelho"), 0)
    c.peca(gp, c.tinta([(px_, py_ - 0.09, zj + 0.034), (px_, py_ + 0.09, zj + 0.034)], 0.008, linha="ouro", afasta=0.0), 0)
    c.peca(gp, c.tinta([(px_ - 0.07, py_, zj + 0.034), (px_ + 0.07, py_, zj + 0.034)], 0.008, linha="ouro", afasta=0.0), 0)
    c.peca(gp, c.tinta([(px_, py_ - 0.09, zj + 0.03), (px_ + 0.04, py_ - 0.2, zj + 0.03), (px_ - 0.03, py_ - 0.3, zj + 0.03),
                        (px_ + 0.04, py_ - 0.4, zj + 0.03)], 0.01, linha="vermelho", afasta=0.0), 0)
    c.oscilar_multi(gp, [("pos", "x", 0.45, 1, 0.0), ("pos", "y", 0.06, 2, 0.2), ("rot", "z", 8, 2, 0.1)])
    # lanternas flutuantes (tarde)
    for k, (x, y0) in enumerate(((-0.45, GY - 0.55), (0.1, GY - 0.65), (0.5, GY - 0.5))):
        gfl = c.grupo(f"lant_ceu{k}", pivo=(x, y0, zj + 0.03), periodo="tarde")
        c.peca(gfl, c.cilindro((x, y0, zj + 0.03), 0.07, 0.035, "luz_amarela", r_topo=0.045, segs=6), 0, luz=True)
        tr = {("pos", "y"): [], ("esc", "xyz"): [], ("pos", "x"): []}
        for q in range(0, LOOP + 1, 10):
            f = ((q + k * 80) % LOOP) / LOOP
            tr[("pos", "y")].append((q, 0.9 * f)); tr[("pos", "x")].append((q, 0.06 * math.sin(2 * math.pi * 2 * f)))
            tr[("esc", "xyz")].append((q, max(0.03, min(1.0, 4 * f) * min(1.0, 4 * (1 - f)) * 1.0)))
        c.chaves_multi(gfl, tr, interp="LINEAR")
    # fogos de artifício (noite): 3 explosões com subida
    cores = ("fogo_a", "luz_amarela", "fogo_c", "fogo_d")
    for k, (bx_, by_, q0, cor, cor2) in enumerate(((-0.35, GY + 0.30, 24, "fogo_a", "luz_amarela"), (0.35, GY + 0.45, 104, "fogo_c", "fogo_d"),
                                                    (0.0, GY + 0.1, 184, "luz_amarela", "fogo_a"))):
        gsb = c.grupo(f"fogo_sobe{k}", pivo=(bx_, by_ - 0.5, zj + 0.04), periodo="noite")
        c.peca(gsb, c.extrudar([(0, 0), (0.012, -0.1), (-0.012, -0.1)], 0.004, "luz_amarela", origem=(bx_, by_ - 0.5, zj + 0.04)), 0, luz=True)
        c.chaves_multi(gsb, {("pos", "y"): [(0, 0), (q0 - 10, 0), (q0, 0.5), (LOOP, 0.5)],
                             ("vis", "xyz"): [(0, 0), (q0 - 10, 1), (q0, 0), (LOOP, 0)]}, interp="LINEAR")
        gb_ = c.grupo(f"fogo{k}", pivo=(bx_, by_, zj + 0.04), periodo="noite")
        pts = []
        for j in range(14):
            a = 2 * math.pi * j / 14
            pts.append(diamante(c, bx_ + 0.20 * math.cos(a), by_ + 0.20 * math.sin(a), zj + 0.04, 0.018, cor if j % 2 else cor2, 0.03))
        for j in range(7):
            a = 2 * math.pi * j / 7 + 0.2
            pts.append(diamante(c, bx_ + 0.10 * math.cos(a), by_ + 0.10 * math.sin(a), zj + 0.04, 0.014, cor2, 0.014))
        c.peca(gb_, c.juntar_obs(pts), 0, luz=True)
        c.chaves_multi(gb_, {("esc", "xyz"): [(0, 0.001), (q0 - 1, 0.001), (q0, 0.1), (q0 + 8, 1.0), (q0 + 24, 1.25), (q0 + 34, 0.001),
                                              (LOOP, 0.001)]}, interp="LINEAR")
    # moldura do portal
    P(c.toro((GX, GY, ZP + 0.05), GR + 0.06, 0.07, "jade", segs=36, segs_tubo=5, rot=(90, 0, 0)), 0.010)
    P(c.toro((GX, GY, ZP + 0.09), GR + 0.13, 0.025, "ouro", segs=36, segs_tubo=4, rot=(90, 0, 0)), 0.005)
    for k in range(12):
        a = 2 * math.pi * k / 12
        P(c.esfera((GX + (GR + 0.06) * math.cos(a), GY + (GR + 0.06) * math.sin(a), ZP + 0.11), 0.03, "ouro", segs=5, aneis=3), 0)
    P(c.caixa((GX, GY - GR - 0.17, ZP + 0.13), (1.3, 0.10, 0.35), "madeira", chanfro=0.015), 0.009)    # soleira
    for sg in (-1, 1):
        P(c.caixa((sg * 0.75, GY - GR - 0.07, ZP + 0.10), (0.30, 0.12, 0.2), "jade_e", chanfro=0.01), 0.007)
    P(c.cilindro((GX, GY + GR + 0.17, ZP + 0.07), 0.025, 0.17, "ouro", eixo="z", segs=12), 0.006)
    P(c.cilindro((GX, GY + GR + 0.17, ZP + 0.095), 0.01, 0.12, "vermelho", eixo="z", segs=12), 0)
    P(c.tinta([(GX - 0.045, GY + GR + 0.17, ZP + 0.108), (GX, GY + GR + 0.215, ZP + 0.108), (GX + 0.045, GY + GR + 0.17, ZP + 0.108),
               (GX, GY + GR + 0.125, ZP + 0.108)], 0.014, fechado=True, linha="ouro", afasta=0.0))

    # =================================================== tiras de moedas, sininhos e envelopes
    for k, (x, n, fa) in enumerate(((-0.62, 5, 0.0), (-0.36, 4, 0.2), (0.36, 4, 0.55), (0.62, 5, 0.75))):
        gm = c.grupo(f"moedas_fio{k}", pivo=(x, 2.52, ZP + 0.30))
        c.peca(gm, c.tubo([(x, 2.52, ZP + 0.30), (x, 2.52 - 0.17 * n - 0.1, ZP + 0.30)], 0.004, segs=4, linhas="vermelho"), 0)
        for j in range(n):
            moeda(c, gm, x, 2.42 - 0.17 * j, ZP + 0.30, 0.055, 0.012)
        c.peca(gm, c.esfera((x, 2.52 - 0.17 * n - 0.1, ZP + 0.30), 0.03, "vermelho", segs=6, aneis=4), 0.003)
        c.oscilar_multi(gm, [("rot", "z", 4.0, 1, fa), ("rot", "x", 2.0, 2, fa)])
    for k, (x, nome) in enumerate(((-1.78, "sino_e"), (1.78, "sino_d"))):
        gc = c.grupo(nome, pivo=(x, 2.55, ZP + 0.30))
        c.peca(gc, c.cilindro((x, 2.38, ZP + 0.30), 0.04, 0.12, "ouro", r_topo=0.02, segs=8), 0.004)
        c.peca(gc, c.tubo([(x, 2.55, ZP + 0.30), (x, 2.42, ZP + 0.30)], 0.004, segs=4, linhas="preto"), 0)
        for j, dx in enumerate((-0.085, -0.04, 0.0, 0.04, 0.085)):
            h = 0.30 + 0.07 * (2 - abs(j - 2))
            c.peca(gc, c.cilindro((x + dx, 2.38 - h, ZP + 0.30), h, 0.013, "bronze" if j % 2 else "ouro", segs=5), 0.003)
            c.peca(gc, c.tubo([(x + dx, 2.38, ZP + 0.30), (x + dx * 0.0, 2.35, ZP + 0.30)], 0.002, segs=3, linhas="preto"), 0)
        c.peca(gc, c.esfera((x, 2.38 - 0.28, ZP + 0.30), 0.025, "vermelho", segs=5, aneis=3), 0.003)
        c.peca(gc, c.poligonos([[(x - 0.05, 2.38 - 0.42, ZP + 0.30), (x - 0.03, 2.38 - 0.58, ZP + 0.30), (x + 0.03, 2.38 - 0.58, ZP + 0.30),
                             (x + 0.05, 2.38 - 0.42, ZP + 0.30)]], "vermelho"), 0.003)
        c.oscilar_multi(gc, [("rot", "z", 6.0, 3, 0.0 + 0.3 * k), ("rot", "x", 3.0, 2, 0.2)])
    ge = c.grupo("envelopes", pivo=(2.95, 2.5, ZP + 0.30))
    for j, (dx, h) in enumerate(((-0.3, 0.35), (-0.1, 0.55), (0.1, 0.30), (0.3, 0.48), (0.5, 0.26))):
        x = 2.95 + dx
        c.peca(ge, c.tubo([(x, 2.52, ZP + 0.30), (x, 2.52 - h, ZP + 0.30)], 0.004, segs=4, linhas="ouro"), 0)
        c.peca(ge, c.caixa((x, 2.52 - h - 0.11, ZP + 0.30), (0.11, 0.2, 0.012), "vermelho", chanfro=0.004), 0.005)
        c.peca(ge, c.cilindro((x, 2.52 - h - 0.09, ZP + 0.31), 0.004, 0.03, "ouro", eixo="z", segs=8), 0)
        c.peca(ge, c.tinta([(x - 0.05, 2.52 - h - 0.02, ZP + 0.31), (x, 2.52 - h - 0.09, ZP + 0.31), (x + 0.05, 2.52 - h - 0.02, ZP + 0.31)],
                           0.006, linha="ouro", afasta=0.0), 0)
    c.oscilar_multi(ge, [("rot", "z", 4.0, 1, 0.3), ("rot", "x", 2.0, 2, 0.0)])

    # =================================================== balcão da loja com gato de porcelana acenando
    bx, bz = -1.95, -0.95
    P(c.caixa((bx, 0.35, bz), (1.5, 0.70, 0.52), "vermelho", chanfro=0.015), 0.010, plano=True)
    P(c.caixa((bx, 0.725, bz), (1.62, 0.05, 0.62), "madeira", chanfro=0.012), 0.009, plano=True)
    P(c.caixa((bx, 0.04, bz + 0.02), (1.56, 0.08, 0.56), "vermelho_e"), 0.006, plano=True)
    for i in range(3):
        xx = bx - 0.48 + i * 0.48
        P(c.tinta([(xx - 0.19, 0.12, bz + 0.262), (xx + 0.19, 0.12, bz + 0.262), (xx + 0.19, 0.60, bz + 0.262), (xx - 0.19, 0.60, bz + 0.262)],
                  0.012, fechado=True, linha="ouro"))
        P(c.cilindro((xx, 0.36, bz + 0.262), 0.006, 0.065, "ouro", eixo="z", segs=10))
        P(c.cilindro((xx, 0.36, bz + 0.268), 0.004, 0.035, "vermelho", eixo="z", segs=8))
    # gato de porcelana
    cxs, cys, czs = bx - 0.40, 0.75, bz
    P(c.cilindro((cxs, 0.75, czs), 0.03, 0.17, "ouro", segs=12), 0.005)
    P(c.cilindro((cxs, 0.78, czs), 0.025, 0.15, "vermelho", segs=12), 0.005)
    gpo = c.grupo("gato_porcelana")
    gato_sentado(c, gpo, cxs, 0.805, czs, 1.25, "branco", "laranja")
    c.peca(gpo, c.esfera((cxs - 0.10, 0.99, czs - 0.08), 0.045, "preto", segs=6, aneis=4, escala=(1, 0.8, 0.5)), 0.003)
    c.peca(gpo, c.cilindro((cxs + 0.145, 0.97, czs + 0.12), 0.012, 0.062, "ouro", eixo="z", segs=12), 0.004)
    c.peca(gpo, c.caixa((cxs + 0.145, 0.97, czs + 0.134), (0.035, 0.035, 0.004), "vermelho_e"), 0)
    c.oscilar(gpo, "pos", "y", 0.008, ciclos=2)
    gac = c.grupo("braco_acena", pivo=(cxs - 0.125, 0.99, czs + 0.05))
    s_ = 1.25
    c.peca(gac, c.tubo([(cxs - 0.125, 0.99, czs + 0.05), (cxs - 0.19, 1.10, czs + 0.07), (cxs - 0.21, 1.22, czs + 0.09)],
                       [0.034, 0.032, 0.03], segs=6, linhas="branco"), 0.005)
    c.peca(gac, c.esfera((cxs - 0.215, 1.245, czs + 0.095), 0.048, "branco", segs=8, aneis=5), 0.005)
    c.peca(gac, c.esfera((cxs - 0.20, 1.255, czs + 0.14), 0.022, "rosa", segs=5, aneis=3, escala=(1, 1, 0.5)), 0)
    c.oscilar(gac, "rot", "z", 20, ciclos=5, fase=0.0)
    # ábaco com contas deslizando
    ax_, ay_, az_ = bx + 0.30, 0.75, bz + 0.12
    quadro = [c.caixa((ax_, ay_ + 0.01, az_), (0.34, 0.02, 0.05), "madeira"), c.caixa((ax_, ay_ + 0.17, az_), (0.34, 0.02, 0.05), "madeira"),
              c.caixa((ax_ - 0.16, ay_ + 0.09, az_), (0.02, 0.18, 0.05), "madeira"), c.caixa((ax_ + 0.16, ay_ + 0.09, az_), (0.02, 0.18, 0.05), "madeira"),
              c.caixa((ax_, ay_ + 0.12, az_), (0.32, 0.012, 0.045), "madeira")]
    P(c.juntar_obs(quadro), 0.005, plano=True)
    for k in range(5):
        P(c.caixa((ax_ - 0.11 + k * 0.055, ay_ + 0.09, az_), (0.006, 0.16, 0.006), "preto"))
    gab = c.grupo("abaco_contas", pivo=(ax_, ay_ + 0.09, az_))
    for k in range(5):
        for j, yy in enumerate((0.03, 0.058)):
            c.peca(gab, c.esfera((ax_ - 0.11 + k * 0.055, ay_ + yy + (0.0 if j == 0 else 0.0), az_ + 0.02), 0.021, "rosa" if k % 2 else "vermelho",
                                 segs=5, aneis=3, escala=(1, 0.65, 0.9)), 0.0)
    c.chaves_multi(gab, {("pos", "x"): [(q, 0.015 * math.sin(2 * math.pi * 3 * q / LOOP)) for q in range(0, LOOP + 1, 8)]}, interp="LINEAR")
    gaq = c.grupo("abaco_contas_b", pivo=(ax_, ay_ + 0.09, az_))
    for k in range(5):
        c.peca(gaq, c.esfera((ax_ - 0.11 + k * 0.055, ay_ + 0.145, az_ + 0.02), 0.021, "ouro", segs=5, aneis=3, escala=(1, 0.65, 0.9)), 0.0)
    c.chaves_multi(gaq, {("pos", "x"): [(q, -0.012 * math.sin(2 * math.pi * 3 * q / LOOP + 1)) for q in range(0, LOOP + 1, 8)]}, interp="LINEAR")
    # tubo das varetas da sorte
    tx_, tz_ = bx + 0.62, bz + 0.05
    gtb = c.grupo("tubo_sorte", pivo=(tx_, 0.75, tz_))
    c.peca(gtb, c.cilindro((tx_, 0.75, tz_), 0.16, 0.055, "vermelho", r_topo=0.06, segs=10), 0.006)
    c.peca(gtb, c.toro((tx_, 0.80, tz_), 0.058, 0.008, "ouro", segs=10, segs_tubo=3), 0)
    c.peca(gtb, c.toro((tx_, 0.86, tz_), 0.060, 0.008, "ouro", segs=10, segs_tubo=3), 0)
    for k in range(5):
        c.peca(gtb, c.caixa((tx_ - 0.03 + k * 0.015, 0.95 + 0.02 * (k % 3), tz_ + (k % 2) * 0.01), (0.008, 0.16, 0.006), "bambu"), 0)
    c.chaves(gtb, "rot", "z", [(0, 0), (100, 0), (104, 9), (108, -9), (112, 9), (116, -9), (120, 7), (124, -7), (128, 4), (132, 0), (LOOP, 0)],
             interp="LINEAR")
    gva = c.grupo("vareta_sorte", pivo=(tx_, 0.95, tz_), pai="tubo_sorte")
    c.peca(gva, c.caixa((tx_ + 0.04, 1.02, tz_ + 0.02), (0.01, 0.18, 0.006), "papel"), 0.002)
    c.peca(gva, c.caixa((tx_ + 0.04, 1.11, tz_ + 0.02), (0.014, 0.03, 0.007), "vermelho"), 0)
    c.chaves(gva, "pos", "y", [(0, 0), (112, 0), (124, 0.12), (150, 0.12), (160, 0.0), (LOOP, 0)], interp="LINEAR")
    # bambu da sorte
    vx_, vz_ = bx - 0.05, bz + 0.19
    gbb = c.grupo("bambu_sorte", pivo=(vx_, 0.78, vz_))
    c.peca(gbb, c.cilindro((vx_, 0.75, vz_), 0.12, 0.05, "jade", r_topo=0.045, segs=10), 0.005)
    for k, (dx, h) in enumerate(((-0.02, 0.28), (0.01, 0.38), (0.035, 0.22))):
        c.peca(gbb, c.cilindro((vx_ + dx, 0.85, vz_), h, 0.012, "bambu", segs=5), 0.003)
        c.peca(gbb, c.poligonos([[(vx_ + dx, 0.85 + h, vz_), (vx_ + dx - 0.07, 0.85 + h - 0.04, vz_), (vx_ + dx, 0.85 + h + 0.07, vz_)],
                                 [(vx_ + dx, 0.85 + h, vz_), (vx_ + dx + 0.07, 0.85 + h - 0.03, vz_), (vx_ + dx, 0.85 + h + 0.05, vz_)]], "bambu"), 0)
    c.peca(gbb, c.toro((vx_ + 0.01, 1.0, vz_), 0.022, 0.006, "vermelho", segs=8, segs_tubo=3), 0)
    c.oscilar_multi(gbb, [("rot", "z", 3.0, 1, 0.0), ("rot", "x", 2.0, 2, 0.3)])
    # lingotes de ouro e moedas em pilha
    for k, (dx, dz_) in enumerate(((0.42, 0.20), (0.50, 0.12), (0.47, 0.26))):
        lg = c.extrudar([(-0.045, 0.0), (0.045, 0.0), (0.06, 0.035), (-0.06, 0.035)], 0.06, "ouro", plano="xy",
                        origem=(bx + dx - 0.2, 0.75, bz + dz_ - 0.25 + 0.0))
        P(lg, 0.004)
    for j in range(4):
        P(c.cilindro((bx + 0.18, 0.75 + j * 0.014, bz + 0.22), 0.014, 0.04, "ouro", segs=8), 0.002)

    # =================================================== mesinha do incensário e laranjeira (direita)
    ix, iz = 1.85, -0.95
    P(c.caixa((ix, 0.42, iz), (0.9, 0.05, 0.45), "madeira", chanfro=0.012), 0.009, plano=True)
    for dx in (-0.38, 0.38):
        for dz_ in (-0.17, 0.17):
            P(c.caixa((ix + dx, 0.2, iz + dz_), (0.06, 0.40, 0.06), "vermelho_e"), 0.005)
    P(c.cilindro((ix, 0.445, iz), 0.12, 0.10, "bronze", r_topo=0.13, segs=10), 0.007)
    for dx in (-0.05, 0.0, 0.05):
        P(c.cilindro((ix + dx, 0.56, iz), 0.13, 0.008, "vermelho", segs=4, eixo=(dx * 2, 1, 0)), 0.002)
    for dx in (-0.05, 0.0, 0.05):
        c.peca("loja", c.esfera((ix + dx * 1.6, 0.69, iz), 0.008, "fogo_a", segs=4, aneis=3), 0, luz=True)
    for dx in (-0.32, 0.32):
        P(c.cilindro((ix + dx, 0.445, iz), 0.07, 0.055, "branco", r_topo=0.04, segs=8), 0.005)
    fumaca(c, "incenso", (ix, 0.7, iz), 0.55, 0.035, "nuvem", n=3, deriva=0.05, segs=6, contorno=0.0, subir_x=0.05)
    kx, kz = 2.85, -0.55
    P(c.cilindro((kx, 0.0, kz), 0.26, 0.20, "vermelho", r_topo=0.24, segs=12), 0.009)
    P(c.toro((kx, 0.26, kz), 0.24, 0.02, "ouro", segs=12, segs_tubo=4), 0.004)
    P(c.cilindro((kx, 0.26, kz), 0.01, 0.22, "madeira", segs=12), 0)
    P(c.tubo([(kx, 0.26, kz), (kx, 0.7, kz)], [0.025, 0.02], segs=5, linhas="madeira"), 0.005)
    gk = c.grupo("laranjeira", pivo=(kx, 0.5, kz))
    for (dx, dy, dz_, r) in ((0, 0.95, 0, 0.30), (-0.2, 0.78, 0.05, 0.22), (0.2, 0.80, -0.04, 0.22), (0.0, 1.18, 0.0, 0.20)):
        c.peca(gk, c.esfera((kx + dx, dy, kz + dz_), r, "jade", segs=8, aneis=5), 0.007)
    for (dx, dy, dz_) in ((-0.12, 0.88, 0.26), (0.14, 1.0, 0.22), (0.0, 0.76, 0.2), (-0.25, 0.98, 0.12), (0.22, 0.82, 0.18), (0.05, 1.15, 0.17)):
        c.peca(gk, c.esfera((kx + dx, dy, kz + dz_), 0.045, "laranja", segs=5, aneis=3), 0.003)
    c.peca(gk, c.tubo([(kx + 0.12, 1.0, kz + 0.25), (kx + 0.25, 0.9, kz + 0.2)], 0.003, segs=3, linhas="ouro"), 0)
    c.oscilar_multi(gk, [("rot", "z", 1.5, 1, 0.0), ("rot", "x", 1.0, 2, 0.3)])

    # =================================================== gatos guardiões de pedra
    for sg, nome in ((-1, "esq"), (1, "dir")):
        gx = sg * 1.38
        P(c.caixa((gx, 0.16, -1.30), (0.44, 0.32, 0.36), "cinza", chanfro=0.02), 0.010, plano=True)
        P(c.caixa((gx, 0.34, -1.30), (0.50, 0.04, 0.42), "jade_e", chanfro=0.01), 0.007, plano=True)
        gg = f"guardiao_{nome}"
        c.grupo(gg)
        gato_sentado(c, gg, gx, 0.36, -1.30, 1.45, "cinza", None, bib=True)
        c.peca(gg, c.cilindro((gx + sg * 0.18, 0.55, -1.2), 0.012, 0.055, "ouro", eixo="z", segs=10), 0.004)

    # =================================================== chuva de moedas (evento) + vaga-lumes dourados
    for k, (x0, q0) in enumerate(((2.35, 30), (2.55, 150))):
        gcm = c.grupo(f"chuva_moedas{k}", pivo=(x0, 0.0, 0.5))
        for j, (dx, dy, dz_) in enumerate(((0.0, 1.0, 0.0), (0.28, 1.4, 0.1), (-0.25, 1.25, -0.08), (0.12, 1.7, 0.05), (-0.1, 1.05, 0.15), (0.35, 1.55, -0.1))):
            moeda(c, gcm, x0 + dx, dy, 0.5 + dz_, 0.06, 0.012)
        c.chaves_multi(gcm, {("pos", "y"): [(0, 0), (q0, 0.0), (q0 + 40, -1.0), (LOOP, -1.0)],
                             ("rot", "y"): [(0, 0), (q0, 0), (q0 + 40, 720), (LOOP, 720)],
                             ("vis", "xyz"): [(0, 0), (q0, 1), (q0 + 39, 1), (q0 + 40, 0), (LOOP, 0)]}, interp="LINEAR")
    for k in range(5):
        vaga_lume(c, f"brilho{k}", (rng.uniform(-2.8, 2.8), rng.uniform(0.9, 2.0), rng.uniform(-1.2, -0.4)), 0.1, "luz_amarela", per=None,
                  ciclos=1, fase=k * 0.2, s=0.016)

    # =================================================== âncoras
    c.ancora("parede", (-3.1, 1.6, ZP + 0.07), 0.5)
    c.ancora("teto", (0.0, 2.52, ZP + 0.30), 3.5)
    c.ancora("chao_e", (-1.7, 0.0, 0.45), 0.8)
    c.ancora("chao_d", (1.7, 0.0, 0.55), 0.8)
    c.ancora("mesa", (ix, 0.445, iz + 0.12), 0.4)
    c.ancora("porta", (GX, GY + GR + 0.45, ZP + 0.12), 0.45)


def main():
    a = args_padrao("lazer_gato_sorte")
    c = Cena("lazer_gato_sorte", PALETA)
    economizar(c)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
