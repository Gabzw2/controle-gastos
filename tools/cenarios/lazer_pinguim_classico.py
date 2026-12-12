#!/usr/bin/env python3
"""Lazer do Pinguim clássico: BANQUISA POLAR.

Placa de gelo e neve com iglu, buraco de pesca (vara, boia que afunda e peixe que salta), buraco da foca (a foca
aparece e acena), boneco de neve de cachecol, pinheiros nevados, icebergs com arco e estalactites pingando, mar com
blocos de gelo boiando e cauda de baleia, montanhas, neve caindo em 3 camadas; céu por período (nuvens e sol com
raios de dia, sol baixo à tarde, lua, estrelas e AURORA ondulando à noite). Evento: pinguim deslizando de barriga,
filhote que sai atrás do iglu, foca, peixe fisgado, baleia.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pinguim_classico.py -o /tmp/cenarios/lazer_pinguim_classico.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _pinguim_comum import PAL_PG, asa, cristal, estrela4, neve, pico, pinguim_mini, pinheiro  # noqa: E402

PALETA = {
    "neve": tons("F2F8FF", 0.10, 0.24, 0.0),
    "rastro": tons("C3D6EC", 0.10, 0.20, 0.0),
    "gelo": tons("8ED3EE", 0.16, 0.32, 0.45),
    "gelo_esc": tons("4FA6D6", 0.18, 0.34, 0.30),
    "agua": tons("2E8FC4", 0.18, 0.36, 0.25),
    "montanha": tons("A9C4E2", 0.16, 0.30, 0.0),
    "rocha": tons("6E7F96", 0.18, 0.34, 0.15),
    "ceu_dia": plano("8CD3F5"), "ceu_dia2": plano("D2F0FF"),
    "ceu_tarde": plano("F2905A"), "ceu_tarde2": plano("FFD08A"),
    "ceu_noite": plano("121A44"), "ceu_noite2": plano("22377A"),
    "sol": plano("FFE07A"), "lua": plano("FFF6CF"), "nuvem": plano("FFFFFF"),
    "aurora1": plano("4BE3A0"), "aurora2": plano("8A72FF"), "aurora3": plano("5CE0E8"),
    "tronco_pg": tons("6B4630", 0.18, 0.34, 0.0),
    "verde_pg": tons("2F7A5A", 0.20, 0.38, 0.22),
    "madeira": tons("9A6440", 0.20, 0.36, 0.18),
    "vermelho": tons("D9443A", 0.18, 0.34, 0.25),
    "peixe": tons("5CA8E8", 0.18, 0.34, 0.35),
    "foca": tons("8C97AA", 0.18, 0.34, 0.25),
    "foca_b": tons("D3DAE6", 0.12, 0.26, 0.0),
    "amarelo_luz": plano("FFD25A"),
}
PALETA.update(PAL_PG)

ZF = -3.2  # borda da banquisa


def ceu(c):
    for per, (a, b) in (("dia", ("ceu_dia", "ceu_dia2")), ("tarde", ("ceu_tarde", "ceu_tarde2")),
                        ("noite", ("ceu_noite", "ceu_noite2"))):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 5.5, -10.0), (44, 18, 0.2), a), 0, luz=True)
        c.peca(g, c.caixa((0, 0.1, -9.9), (44, 3.2, 0.2), b), 0, luz=True)
        c.peca(g, c.caixa((0, 2.0, -9.9), (44, 1.0, 0.2), b), 0, luz=True)
    # sol do dia + raios girando
    g = c.grupo("sol_dia", pivo=(1.7, 3.3, -9.7), periodo="dia")
    c.peca(g, c.cilindro((1.7, 3.3, -9.7), 0.05, 0.62, "sol", eixo="z", segs=24), 0, luz=True)
    g = c.grupo("sol_raios", pivo=(1.7, 3.3, -9.65), pai="sol_dia")
    for k in range(12):
        a = 2 * math.pi * k / 12
        r0, r1 = 0.78, 1.15 if k % 2 == 0 else 1.0
        ob = c.poligonos([[(1.7 + r0 * math.cos(a - 0.09), 3.3 + r0 * math.sin(a - 0.09), -9.65),
                           (1.7 + r1 * math.cos(a), 3.3 + r1 * math.sin(a), -9.65),
                           (1.7 + r0 * math.cos(a + 0.09), 3.3 + r0 * math.sin(a + 0.09), -9.65)]], "sol")
        c.peca(g, ob, 0, luz=True)
    c.girar(g, "z", -1)
    # sol baixo da tarde
    g = c.grupo("sol_tarde", pivo=(-1.2, 1.15, -9.7), periodo="tarde")
    c.peca(g, c.cilindro((-1.2, 1.15, -9.7), 0.05, 1.0, "sol", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    # lua e estrelas
    g = c.grupo("lua_noite", pivo=(1.0, 3.5, -9.7), periodo="noite")
    c.peca(g, c.cilindro((1.0, 3.5, -9.7), 0.05, 0.55, "lua", eixo="z", segs=24), 0, luz=True)
    c.peca(g, c.cilindro((1.2, 3.62, -9.65), 0.05, 0.47, "ceu_noite", eixo="z", segs=24), 0, luz=True)
    import random
    rng = random.Random(3)
    for k in range(3):
        g = c.grupo(f"estrelas{k}", pivo=(0, 4.0, -9.6), periodo="noite")
        for _ in range(9):
            estrela4(c, g, rng.uniform(-7.5, 7.5), rng.uniform(1.6, 6.5), -9.6, rng.uniform(0.06, 0.13), "lua")
        c.oscilar(g, "esc", "xyz", 0.35, ciclos=[2, 3, 4][k], fase=k * 0.31)
    # aurora: cortinas de faixas verticais ondulando
    for k, (lin, x0, larg) in enumerate((("aurora1", -4.5, 5.0), ("aurora3", 0.5, 4.5), ("aurora2", -1.8, 4.0))):
        za = -9.5 + 0.1 * k
        g = c.grupo(f"aurora{k}", pivo=(x0 + larg / 2, 2.2, za), periodo="noite")
        ob_polis = []
        n = 22
        for i in range(n):
            xa = x0 + larg * i / n
            xb = x0 + larg * (i + 1) / n
            ya = 3.0 + 0.9 * math.sin(i * 0.55 + k) + 0.25 * k
            yb = 3.0 + 0.9 * math.sin((i + 1) * 0.55 + k) + 0.25 * k
            hh = 1.5 + 0.4 * math.sin(i * 0.9 + k * 2)
            ob_polis.append([(xa, ya - hh, za), (xb, yb - hh, za), (xb, yb + 0.5, za), (xa, ya + 0.5, za)])
        c.peca(g, c.poligonos(ob_polis, lin), 0, luz=True)
        c.oscilar(g, "pos", "x", 0.4, ciclos=1, fase=k * 0.3)
    # nuvens
    # nuvens (toon: à noite escurecem e viram nuvens azuladas)
    for k, (y, x0, esc) in enumerate(((3.4, -4.0, 1.0), (2.3, 1.5, 0.8), (4.1, 5.0, 1.2), (3.0, -7.0, 0.9))):
        g = c.grupo(f"nuvem{k}", pivo=(x0, y, -8.0))
        bolas = [c.esfera((x0 + dx * esc, y + dy * esc, -8.0), r * esc, "nuvem", segs=8, aneis=4, escala=(1.4, 0.9, 0.3))
                 for dx, dy, r in ((0, 0, 0.55), (0.6, -0.1, 0.42), (-0.6, -0.1, 0.40), (0.2, 0.28, 0.38))]
        c.peca(g, c.juntar_obs(bolas), 0)
        c.oscilar(g, "pos", "x", 1.2 + 0.3 * k, ciclos=1, fase=k * 0.3)


def terreno(c):
    c.grupo("chao")
    c.peca("chao", c.caixa((0, -0.25, -0.4), (44, 0.5, 5.6), "neve"), 0, plano=True)
    # mar
    c.peca("chao", c.caixa((0, -0.45, -6.4), (44, 0.3, 6.4), "agua"), 0, plano=True)
    # lábios de neve na borda
    for k in range(-10, 11):
        x = k * 0.85 + 0.15 * math.sin(k * 1.7)
        c.peca("chao", c.esfera((x, -0.02, ZF + 0.05 + 0.08 * math.sin(k * 2.3)), 0.30 + 0.07 * math.sin(k), "neve",
                                segs=8, aneis=4, escala=(1.0, 0.45, 0.8)), 0)
    # manchas de gelo e rastros
    for (x, z, rx, rz) in ((-0.2, -0.7, 0.9, 0.35), (2.2, 0.2, 0.8, 0.3), (-2.4, 0.5, 0.9, 0.3), (0.9, 1.5, 1.2, 0.35)):
        ob = c.cilindro((x, 0.0, z), 0.006, 1.0, "gelo", segs=24)
        c.mover(ob, escala=(rx, 1.0, rz), pivo=(x, 0, z))
        c.peca("chao", ob, 0, plano=True)
    for k in range(5):
        x = -1.9 + 0.75 * k
        z = 1.35 - 0.06 * k
        for dx in (-0.06, 0.06):
            ob = c.cilindro((x + dx + 0.1 * (k % 2), 0.0, z + 0.07 * (1 if dx > 0 else 0)), 0.004, 0.032, "rastro", segs=6)
            c.mover(ob, escala=(0.8, 1, 1.4), pivo=(x + dx, 0, z))
            c.peca("chao", ob, 0)
    # rachaduras no gelo
    for pts in (((-2.9, 1.5), (-2.6, 1.3), (-2.4, 1.4), (-2.1, 1.1)), ((2.0, 1.6), (2.3, 1.4), (2.6, 1.55), (2.9, 1.3), (3.2, 1.35)),
                ((-0.7, 1.9), (-0.4, 1.75), (-0.5, 1.5)), ((1.0, 1.9), (1.3, 1.8), (1.45, 1.55))):
        c.peca("chao", c.tinta([(x, 0.0, z) for x, z in pts], 0.014, normal=(0, 1, 0), linha="gelo_esc"), 0)
    # linhas de ondas na água
    for k in range(40):
        x = -9 + 0.55 * k + 0.2 * ((k * 7) % 3)
        z = -3.7 - 0.45 * ((k * 5) % 11)
        c.peca("chao", c.tinta([(x, -0.295, z), (x + 0.35, -0.295, z + 0.02)], 0.018, normal=(0, 1, 0), linha="gelo"), 0)
    # montanhas ao longe
    c.grupo("longe")
    for k, (x, h, r) in enumerate(((-7.8, 1.9, 1.8), (-5.2, 2.7, 2.2), (-2.6, 1.7, 1.6), (0.2, 2.3, 2.0), (3.0, 2.9, 2.4),
                                     (5.8, 1.8, 1.7), (7.8, 2.4, 2.0))):
        z = -8.0 - (k % 2) * 0.5
        c.peca("longe", c.cilindro((x, -0.3, z), h, r, "montanha", segs=5, r_topo=0.001), 0.012)
        c.peca("longe", c.cilindro((x, -0.3 + h * 0.62, z), h * 0.38, r * 0.38, "neve", segs=5, r_topo=0.001), 0)
    # pinheiros nevados espalhados
    for (x, z, h) in ((-3.4, -2.2, 1.1), (-4.2, -1.0, 1.0), (3.6, -2.3, 1.2), (2.9, -1.4, 0.7), (-1.9, -2.5, 0.65)):
        c.peca("longe", pinheiro(c, x, z, h, "verde_pg", "neve"), 0.010)


def iglu(c):
    x0, z0, R = 0.35, -3.0, 0.95
    c.grupo("iglu")
    c.peca("iglu", c.esfera((x0, 0, z0), R, "neve", segs=16, aneis=9, escala=(1.0, 0.88, 1.0)), 0.012)
    for h in (0.18, 0.40, 0.62):
        rr = R * math.sqrt(max(0.0, 1 - (h / (0.88 * R)) ** 2))
        c.peca("iglu", c.toro((x0, h, z0), rr * 1.003, 0.010, "gelo", segs=20, segs_tubo=3), 0)
    # túnel de entrada
    tz = z0 + 0.62
    tun = c.cilindro((x0, 0.0, tz), 1.05, 0.40, "neve", segs=16, eixo="z")
    c.mover(tun, escala=(1.0, 0.85, 1.0), pivo=(x0, 0, tz))
    c.peca("iglu", tun, 0.010)
    c.peca("iglu", c.cilindro((x0, 0.0, tz + 1.04), 0.015, 0.29, "preto", segs=16, eixo="z"), 0)
    c.peca("iglu", c.toro((x0, 0.0, tz + 1.05), 0.355, 0.026, "gelo", segs=16, segs_tubo=5, rot=(90, 0, 0)), 0)
    # estalactites na entrada
    for k, dx in enumerate((-0.25, -0.1, 0.06, 0.2)):
        yb = 0.30 * math.cos(math.asin(dx / 0.36)) * 0.85 + 0.015
        c.peca("iglu", pico(c, x0 + dx, yb, tz + 1.06, 0.10 + 0.04 * (k % 2), 0.018, "gelo"), 0.004)
    # luz quente interna (noite) e lampião
    g = c.grupo("iglu_luz", pivo=(x0, 0.15, tz + 1.03), periodo="noite")
    c.peca(g, c.cilindro((x0, 0.0, tz + 1.04), 0.012, 0.27, "amarelo_luz", segs=16, eixo="z"), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.03, ciclos=4)
    # fumaça/bandeira: cata-vento? bandeirinha no topo
    c.peca("iglu", c.cilindro((x0 + 0.38, 0.62, z0 - 0.2), 0.46, 0.01, "madeira", segs=5), 0.004)
    g = c.grupo("bandeira_iglu", pivo=(x0 + 0.38, 1.02, z0 - 0.2))

    def ond(s, t):
        return (x0 + 0.38 + s * 0.26, 1.08 - t * 0.14 + 0.012 * math.sin(s * 9), z0 - 0.2 + 0.03 * math.sin(s * 8))
    c.peca(g, c.solidify(c.folha(ond, 8, 1, "vermelho"), 0.006), 0.004)
    c.oscilar_multi(g, [("rot", "y", 12, 4, 0.0), ("rot", "z", 3, 2, 0.2)])


def buraco_foca(c):
    hx, hz = -1.05, -1.55
    c.grupo("buraco_foca")
    disco = c.cilindro((hx, 0.0, hz), 0.012, 0.42, "agua", segs=18)
    c.mover(disco, escala=(1.0, 1.0, 0.72), pivo=(hx, 0, hz))
    c.peca("buraco_foca", disco, 0)
    borda = c.toro((hx, 0.012, hz), 0.44, 0.055, "gelo", segs=18, segs_tubo=4)
    c.mover(borda, escala=(1.0, 1.0, 0.72), pivo=(hx, 0, hz))
    c.peca("buraco_foca", borda, 0.006)
    # foca (sobe do buraco)
    g = c.grupo("foca", pivo=(hx, 0, hz))
    by = 0.0
    corpo = c.esfera((hx, by + 0.02, hz), 0.22, "foca", segs=14, aneis=9, escala=(1.0, 1.7, 1.0))
    barr = c.esfera((hx, by + 0.02, hz + 0.07), 0.16, "foca_b", segs=10, aneis=7, escala=(1.0, 1.55, 0.7))
    c.peca(g, corpo, 0.010)
    c.peca(g, barr, 0.004)
    gcab = c.grupo("foca_cabeca", pivo=(hx, by + 0.42, hz + 0.02), pai="foca")
    c.peca(gcab, c.esfera((hx, by + 0.52, hz + 0.03), 0.15, "foca", segs=12, aneis=8), 0.010)
    c.peca(gcab, c.esfera((hx, by + 0.49, hz + 0.15), 0.065, "foca_b", segs=8, aneis=6, escala=(1.2, 0.8, 1.0)), 0.004)
    c.peca(gcab, c.esfera((hx, by + 0.515, hz + 0.205), 0.028, "preto", segs=7, aneis=5), 0)
    for dx in (-0.06, 0.06):
        c.peca(gcab, c.esfera((hx + dx, by + 0.56, hz + 0.145), 0.022, "preto", segs=7, aneis=5), 0)
        c.peca(gcab, c.esfera((hx + dx, by + 0.565, hz + 0.158), 0.008, "neve", segs=5, aneis=4), 0, luz=True)
    for dx in (-1, 1):  # bigodes
        for dy in (-0.012, 0.012):
            c.peca(gcab, c.tubo([(hx + dx * 0.04, by + 0.49 + dy, hz + 0.205), (hx + dx * 0.15, by + 0.49 + dy * 3.0, hz + 0.19)],
                                0.003, segs=4, linhas="preto"), 0)
    gnad = c.grupo("foca_nadadeira", pivo=(hx + 0.19, by + 0.2, hz + 0.05), pai="foca")
    c.peca(gnad, c.esfera((hx + 0.26, by + 0.12, hz + 0.06), 0.05, "foca", segs=8, aneis=5, escala=(1.4, 0.55, 0.5)), 0.006)
    c.peca("foca", c.esfera((hx - 0.20, by + 0.12, hz + 0.05), 0.05, "foca", segs=8, aneis=5, escala=(1.4, 0.55, 0.5)), 0.006)
    # sobe em 70..95, fica até 150, desce 150..175 (EVENTO 1: foca)
    c.chaves(g, "pos", "y", [(0, -0.75), (62, -0.75), (86, 0.0), (150, 0.0), (172, -0.75), (LOOP, -0.75)])
    c.chaves(gcab, "rot", "y", [(0, 0), (90, 0), (104, 24), (118, -24), (132, 0), (LOOP, 0)])
    c.chaves(gnad, "rot", "z", [(0, 0), (96, 0), (102, -40), (108, 0), (114, -40), (120, 0), (126, -40), (132, 0), (LOOP, 0)])
    # anel d'água
    g = c.grupo("anel_foca", pivo=(hx, 0.02, hz))
    ob = c.toro((hx, 0.02, hz), 0.30, 0.016, "nuvem", segs=24, segs_tubo=4)
    c.mover(ob, escala=(1.0, 1.0, 0.72), pivo=(hx, 0, hz))
    c.peca(g, ob, 0, luz=True)
    c.chaves(g, "esc", "xyz", [(0, 0.001), (64, 0.001), (66, 0.6), (92, 1.45), (94, 0.001), (LOOP, 0.001)])


def buraco_pesca(c):
    hx, hz = 1.15, -1.35
    c.grupo("buraco_pesca")
    disco = c.cilindro((hx, 0.0, hz), 0.012, 0.40, "agua", segs=18)
    c.mover(disco, escala=(1.0, 1.0, 0.72), pivo=(hx, 0, hz))
    c.peca("buraco_pesca", disco, 0)
    borda = c.toro((hx, 0.012, hz), 0.42, 0.055, "gelo", segs=18, segs_tubo=4)
    c.mover(borda, escala=(1.0, 1.0, 0.72), pivo=(hx, 0, hz))
    c.peca("buraco_pesca", borda, 0.006)
    # banquinho + balde
    sx, sz = 1.75, -1.25
    c.peca("buraco_pesca", c.cilindro((sx, 0.0, sz), 0.15, 0.10, "madeira", segs=10), 0.008)
    c.peca("buraco_pesca", c.cilindro((sx + 0.02, 0.15, sz), 0.02, 0.115, "tronco_pg", segs=10), 0.004)
    bx, bz = 0.62, -1.95
    c.peca("buraco_pesca", c.cilindro((bx, 0.0, bz), 0.18, 0.11, "vermelho", segs=12, r_topo=0.14), 0.008)
    c.peca("buraco_pesca", c.toro((bx, 0.18, bz), 0.14, 0.012, "preto", segs=14, segs_tubo=4), 0)
    for k in range(3):
        c.peca("buraco_pesca", c.esfera((bx + (k - 1) * 0.06, 0.17, bz), 0.045, "peixe", segs=8, aneis=5,
                                        escala=(1.5, 0.7, 0.7)), 0.004)
    # vara de pesca (inclinada, topo sobre o buraco)
    g = c.grupo("vara", pivo=(sx + 0.1, 0.18, sz - 0.1))
    topo = (hx + 0.12, 0.85, hz - 0.05)
    c.peca(g, c.tubo([(sx + 0.1, 0.18, sz - 0.1), ((sx + 0.1 + topo[0]) / 2, 0.55, (sz - 0.1 + topo[2]) / 2 + 0.02), topo],
                     [0.016, 0.012, 0.006], segs=6, linhas="tronco_pg"), 0.005)
    c.peca(g, c.cilindro((sx + 0.07, 0.24, sz - 0.1), 0.05, 0.03, "preto", eixo="z", segs=8), 0)
    c.chaves(g, "rot", "z", [(0, 0), (130, 0), (136, -6), (142, 4), (148, -5), (156, 0), (LOOP, 0)])
    # linha + boia
    g = c.grupo("boia", pivo=(topo[0], 0.0, topo[2] + 0.04))
    c.peca(g, c.tubo([(topo[0], 0.85, topo[2]), (topo[0] - 0.01, 0.35, topo[2] + 0.03), (topo[0], 0.07, topo[2] + 0.05)],
                     0.0025, segs=4, linhas="preto"), 0)
    c.peca(g, c.esfera((topo[0], 0.045, topo[2] + 0.05), 0.045, "vermelho", segs=10, aneis=6), 0.005)
    c.peca(g, c.esfera((topo[0], 0.075, topo[2] + 0.05), 0.030, "neve", segs=8, aneis=5), 0)
    c.oscilar(g, "pos", "y", 0.014, ciclos=6)
    # peixe que fisga (EVENTO 2): sai do buraco, faz arco e volta
    g = c.grupo("peixe_pula", pivo=(hx, 0.0, hz + 0.05))
    corpo = c.esfera((hx, 0.0, hz + 0.05), 0.09, "peixe", segs=10, aneis=6, escala=(1.7, 0.8, 0.7))
    cauda = c.poligonos([[(hx - 0.13, 0.0, hz + 0.05), (hx - 0.22, 0.07, hz + 0.05), (hx - 0.22, -0.07, hz + 0.05)]], "peixe")
    barr = c.esfera((hx + 0.01, -0.025, hz + 0.075), 0.065, "foca_b", segs=8, aneis=5, escala=(1.6, 0.5, 0.5))
    c.peca(g, corpo, 0.006)
    c.peca(g, cauda, 0.004)
    c.peca(g, barr, 0.0)
    c.peca(g, c.esfera((hx + 0.11, 0.02, hz + 0.1), 0.014, "preto", segs=6, aneis=4), 0)
    qs = list(range(160, 201, 4))
    ty = [(q, -0.4) for q in (0, 158)] + [(q, 0.95 * 4 * ((q - 160) / 40) * (1 - (q - 160) / 40) - 0.1) for q in qs] + \
         [(202, -0.4), (LOOP, -0.4)]
    tx = [(0, 0), (160, 0), (200, -0.55), (LOOP, -0.55)]
    # volta para x=0 escondido (abaixo do disco): troca em 204..206
    tx = [(0, 0), (160, 0), (200, -0.55), (204, -0.55), (206, 0), (LOOP, 0)]
    c.chaves_multi(g, {("pos", "y"): ty, ("pos", "x"): tx,
                       ("rot", "z"): [(0, 0), (160, 70), (180, 0), (200, -80), (204, -80), (206, 70), (LOOP, 70)]},
                   interp="LINEAR")
    # gotas do respingo
    for k in range(2):
        g = c.grupo(f"respingo{k}", pivo=(hx, 0.0, hz + 0.05))
        c.peca(g, c.esfera((hx + (k - 1) * 0.05, 0.02, hz + 0.05), 0.022, "agua", segs=6, aneis=4), 0.0, luz=False)
        dx = (k - 1) * 0.16
        c.chaves_multi(g, {("pos", "y"): [(0, -0.2), (160, -0.2), (164, 0.0), (172, 0.34 - 0.05 * k), (182, 0.0), (184, -0.2),
                                          (LOOP, -0.2)],
                           ("pos", "x"): [(0, 0), (160, 0), (184, dx), (LOOP, dx)]}, interp="LINEAR")


def boneco(c):
    bx, bz = -2.35, -0.95
    c.grupo("boneco")
    c.peca("boneco", c.esfera((bx, 0.17, bz), 0.27, "neve", segs=12, aneis=8), 0.012)
    c.peca("boneco", c.esfera((bx, 0.49, bz), 0.20, "neve", segs=10, aneis=7), 0.012)
    for dy in (0.44, 0.52, 0.34):
        c.peca("boneco", c.esfera((bx, dy - 0.04 + 0.0, bz + 0.19), 0.025, "preto", segs=6, aneis=4), 0)
    g = c.grupo("boneco_cabeca", pivo=(bx, 0.67, bz), pai="boneco")
    c.peca(g, c.esfera((bx, 0.78, bz), 0.155, "neve", segs=10, aneis=7), 0.012)
    c.peca(g, c.cilindro((bx, 0.78, bz + 0.13), 0.14, 0.026, "pg_bico", segs=8, r_topo=0.003, eixo="z"), 0.005)
    for dx in (-0.055, 0.055):
        c.peca(g, c.esfera((bx + dx, 0.82, bz + 0.135), 0.022, "preto", segs=7, aneis=5), 0)
    for k in range(5):
        a = math.radians(-60 - 15 * k + 7.5)
        c.peca(g, c.esfera((bx + 0.07 * math.cos(math.radians(200 + k * 35)), 0.745 - 0.018 * (k % 2 == 1 and 0) + 0.0,
                            bz + 0.13), 0.01, "preto", segs=5, aneis=3), 0) if False else None
    # chapéu de balde
    c.peca(g, c.cilindro((bx, 0.90, bz), 0.12, 0.10, "rocha", segs=12, r_topo=0.075), 0.008)
    c.peca(g, c.cilindro((bx, 0.89, bz), 0.015, 0.14, "rocha", segs=12), 0.006)
    # galhos
    for lado in (-1, 1):
        g2 = c.grupo(f"boneco_braco{lado}", pivo=(bx + lado * 0.17, 0.5, bz), pai="boneco")
        c.peca(g2, c.tubo([(bx + lado * 0.17, 0.5, bz), (bx + lado * 0.33, 0.6, bz + 0.02), (bx + lado * 0.45, 0.66, bz + 0.03)],
                          0.011, segs=5, linhas="tronco_pg"), 0.004)
        c.peca(g2, c.tubo([(bx + lado * 0.36, 0.62, bz + 0.02), (bx + lado * 0.43, 0.72, bz + 0.03)], 0.008, segs=4,
                          linhas="tronco_pg"), 0.003)
        c.oscilar(g2, "rot", "z", 6 * lado, ciclos=2, fase=0.2 if lado > 0 else 0.0)
    c.oscilar_multi("boneco_cabeca", [("rot", "z", 3, 1, 0.0), ("rot", "y", 5, 2, 0.1)])
    # cachecol
    g3 = c.grupo("cachecol", pivo=(bx + 0.12, 0.64, bz + 0.12), pai="boneco")
    c.peca("boneco", c.toro((bx, 0.655, bz), 0.15, 0.04, "vermelho", segs=16, segs_tubo=6), 0.006)

    def ond(s, t):
        return (bx + 0.13 + s * 0.08 + 0.12 * t, 0.63 - 0.30 * t + 0.02 * math.sin(t * 10), bz + 0.13 + 0.03 * math.sin(t * 8 + s * 3))
    c.peca(g3, c.solidify(c.folha(ond, 2, 8, "vermelho"), 0.012), 0.005)
    c.oscilar_multi(g3, [("rot", "z", 10, 3, 0.0), ("rot", "x", 5, 6, 0.3)])
    # botões de carvão corpo + pés
    for dx in (-0.2, 0.2):
        pass


def icebergs(c):
    # iceberg alto à direita, no mar
    pts = [(-1.0, 0), (-0.85, 0.45), (-0.5, 0.75), (-0.38, 1.25), (-0.05, 1.7), (0.28, 1.3), (0.5, 1.05), (0.72, 0.6),
           (1.0, 0.0)]
    c.grupo("icebergs")
    ob = c.extrudar(pts, 0.9, "gelo", plano="xy", origem=(3.3, -0.3, -5.0), linha_lado="gelo_esc")
    c.peca("icebergs", ob, 0.014, plano=True)
    capa = [(-0.38, 1.25), (-0.05, 1.7), (0.28, 1.3), (0.1, 1.2), (-0.1, 1.28), (-0.25, 1.15)]
    c.peca("icebergs", c.extrudar(capa, 0.92, "neve", plano="xy", origem=(3.3, -0.3, -5.0)), 0.008, plano=True)
    # outro menor à esquerda
    pts2 = [(-0.8, 0), (-0.6, 0.5), (-0.2, 0.9), (0.2, 0.55), (0.55, 0.7), (0.9, 0)]
    c.peca("icebergs", c.extrudar(pts2, 0.7, "gelo", plano="xy", origem=(-3.6, -0.3, -4.7), linha_lado="gelo_esc"), 0.012,
           plano=True)
    # arco de gelo com estalactites na banquisa (esquerda)
    ax, az = -3.05, -2.55
    c.peca("icebergs", c.cilindro((ax - 0.55, 0, az), 0.9, 0.28, "gelo", segs=8, r_topo=0.22), 0.010)
    c.peca("icebergs", c.cilindro((ax + 0.55, 0, az), 0.9, 0.28, "gelo", segs=8, r_topo=0.22), 0.010)
    c.peca("icebergs", c.esfera((ax, 0.98, az), 0.78, "gelo", segs=14, aneis=8, escala=(1.0, 0.38, 0.45)), 0.010)
    c.peca("icebergs", c.esfera((ax - 0.05, 1.12, az), 0.55, "neve", segs=12, aneis=6, escala=(1.0, 0.35, 0.5)), 0.006)
    for k, dx in enumerate((-0.45, -0.25, -0.05, 0.15, 0.35, 0.5)):
        c.peca("icebergs", pico(c, ax + dx, 0.93 - 0.02 * (k % 3), az + 0.12, 0.16 + 0.07 * ((k * 5) % 3), 0.032, "gelo"), 0.005)
    # gotas pingando de duas estalactites do arco
    for k, (dx, ini) in enumerate(((-0.25, 10), (0.15, 90), (0.5, 170))):
        g = c.grupo(f"gota{k}", pivo=(ax + dx, 0.93, az + 0.12))
        c.peca(g, c.esfera((ax + dx, 0.70, az + 0.12), 0.018, "gelo", segs=6, aneis=4, escala=(0.8, 1.3, 0.8)), 0.0)
        a, b = ini, ini + 18
        # cai de a até b e fica escondido sob o chão até recomeçar (um quadro de "salto" imperceptível)
        c.chaves(g, "pos", "y", [(0, -0.9), (max(a - 1, 1), -0.9), (a, 0.0), (b, -0.9), (LOOP, -0.9)], interp="LINEAR")
    # brilhos no gelo (estrelinhas piscando)
    for k, (x, y, z, ph) in enumerate(((3.1, 0.95, -4.35, 0), (-3.2, 0.5, -4.2, 2), (-3.0, 0.95, -2.4, 0))):
        g = c.grupo(f"brilho{k}", pivo=(x, y, z))
        estrela4(c, g, x, y, z, 0.12, "nuvem")
        c.chaves(g, "esc", "xyz", [(0, 0.001), (30 * (ph + 1), 0.001), (30 * (ph + 1) + 8, 1.0), (30 * (ph + 1) + 16, 0.001),
                                   (LOOP, 0.001)])


def mar(c):
    # blocos de gelo boiando
    for k, (x, z, r) in enumerate(((-1.5, -4.4, 0.42), (1.2, -5.2, 0.55), (-0.2, -6.2, 0.7), (4.0, -3.9, 0.38), (-4.8, -5.5, 0.6))):
        g = c.grupo(f"bloco{k}", pivo=(x, -0.3, z))
        ob = c.cilindro((x, -0.4, z), 0.15, r, "neve", segs=7)
        c.mover(ob, escala=(1.3, 1.0, 0.85), pivo=(x, 0, z))
        c.peca(g, ob, 0.010)
        c.peca(g, c.cilindro((x + 0.05, -0.25, z), 0.05, r * 0.6, "gelo", segs=7), 0.004)
        c.oscilar_multi(g, [("rot", "z", 2.5, 2, k * 0.15), ("rot", "x", 1.8, 1, k * 0.1)])
    # cauda de baleia (EVENTO 3)
    wx, wz = -0.9, -6.3
    g = c.grupo("baleia", pivo=(wx, -0.3, wz))
    haste = c.tubo([(wx, -0.9, wz), (wx, -0.2, wz), (wx, 0.25, wz)], [0.09, 0.07, 0.05], segs=8, linhas="rocha")
    c.peca(g, haste, 0.010)
    for lado in (-1, 1):
        c.peca(g, c.esfera((wx + lado * 0.2, 0.38, wz), 0.2, "rocha", segs=10, aneis=6, escala=(1.0, 0.35, 0.4)), 0.010)
    c.peca(g, c.esfera((wx, 0.3, wz), 0.08, "rocha", segs=8, aneis=5), 0.006)
    c.chaves_multi(g, {("pos", "y"): [(0, -1.2), (22, -1.2), (40, 0.1), (70, 0.12), (92, -1.2), (LOOP, -1.2)],
                       ("rot", "z"): [(0, 0), (22, -8), (40, 0), (55, 6), (70, 0), (92, 10), (LOOP, 0)]})
    g = c.grupo("anel_baleia", pivo=(wx, -0.29, wz))
    ob = c.toro((wx, -0.29, wz), 0.36, 0.02, "nuvem", segs=20, segs_tubo=4)
    c.mover(ob, escala=(1.0, 1.0, 0.7), pivo=(wx, 0, wz))
    c.peca(g, ob, 0, luz=True)
    c.chaves(g, "esc", "xyz", [(0, 0.001), (30, 0.001), (34, 0.5), (70, 1.6), (74, 0.001), (LOOP, 0.001)])


def bichos(c):
    # pinguim deslizando de barriga (EVENTO 4): cruza na frente do iglu
    z = -0.65
    obs = pinguim_mini(c, -5.5, z, 0.0, 1.2)
    ob = c.juntar_obs(obs)
    c.mover(ob, rot=(90, 90, 0), pivo=(-5.5, 0.17, z), desloc=(0, -0.03, 0))
    g = c.grupo("deslizante", pivo=(-5.5, 0.1, z))
    c.peca(g, ob, 0.008)
    rastro = c.tinta([(-5.5, 0.0, z), (-5.0, 0.0, z)], 0.02, normal=(0, 1, 0), linha="rastro")
    c.peca(g, c.esfera((-5.35, 0.02, z), 0.045, "neve", segs=6, aneis=4, escala=(1.8, 0.5, 1.0)), 0)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (30, 0), (108, 11), (109, 11), (111, 0), (LOOP, 0)],
                       ("pos", "y"): [(0, 0), (30, 0), (45, 0.02), (60, 0.0), (75, 0.02), (90, 0.0), (108, 0.0), (LOOP, 0)],
                       ("esc", "xyz"): [(0, 1), (108, 1), (109, 0.001), (111, 0.001), (112, 1), (LOOP, 1)]},
                   interp="LINEAR")
    # filhote sai de trás do iglu, dá a volta e acena (EVENTO 5)
    fx0, fz0 = 1.0, -4.1
    g = c.grupo("filhote", pivo=(fx0, 0, fz0))
    obs = pinguim_mini(c, fx0, fz0, 0.0, 0.85)
    c.peca(g, c.juntar_obs(obs), 0.008)
    gl = c.grupo("filhote_asa", pivo=(fx0 + 0.07, 0.17, fz0 + 0.03), pai="filhote")
    c.peca(gl, asa(c, fx0 + 0.09, 0.2, fz0 + 0.03, 0.85, 1), 0.004)
    c.peca("filhote", asa(c, fx0 - 0.09, 0.2, fz0 + 0.03, 0.85, -1), 0.004)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (130, 0), (160, 0.9), (200, 0.9), (230, 0.0), (LOOP, 0)],
                       ("pos", "z"): [(0, 0), (130, 0), (160, 2.2), (200, 2.2), (230, 0.0), (LOOP, 0)],
                       ("rot", "z"): [(q, 6 * (-1) ** (q // 6)) for q in range(130, 160, 6)] +
                                     [(q, 6 * (-1) ** (q // 6)) for q in range(200, 230, 6)] + [(0, 0), (LOOP, 0), (160, 0), (200, 0)]},
                   interp="BEZIER")
    c.chaves(gl, "rot", "z", [(0, 0), (162, 0), (168, -70), (174, -10), (180, -70), (186, -10), (192, -70), (198, 0), (LOOP, 0)])
    # pinguins ao longe pescando na borda (parados, balançando)
    for k, (x, z, s) in enumerate(((2.4, -2.6, 0.9), (2.75, -2.55, 0.7))):
        g = c.grupo(f"longe_pg{k}", pivo=(x, 0, z))
        c.peca(g, c.juntar_obs(pinguim_mini(c, x, z, 0.0, s)), 0.008)
        c.oscilar(g, "rot", "z", 4 + k, ciclos=2 + k % 2, fase=k * 0.27)


def pinheiros_anim(c):
    for k, (x, z, h) in enumerate(((-4.6, -1.7, 1.3), (4.9, -1.6, 1.3))):
        g = c.grupo(f"pinheiro_a{k}", pivo=(x, 0, z))
        c.peca(g, pinheiro(c, x, z, h, "verde_pg", "neve", camadas=4), 0.010)
        c.oscilar_multi(g, [("rot", "z", 1.4, 2, k * 0.3), ("rot", "x", 0.8, 3, 0.1)])
    # monte de neve com sombra de flocos que cai da árvore (placa de aviso)
    g = c.grupo("placa", pivo=(1.95, 0.0, -0.55))
    c.peca(g, c.cilindro((1.95, 0.0, -0.55), 0.6, 0.022, "madeira", segs=6), 0.005)
    c.peca(g, c.caixa((1.95, 0.55, -0.53), (0.42, 0.22, 0.03), "madeira", chanfro=0.01), 0.006)
    # peixe desenhado na placa
    c.peca(g, c.esfera((1.93, 0.55, -0.505), 0.06, "peixe", segs=8, aneis=5, escala=(1.4, 0.7, 0.2)), 0, luz=False)
    c.peca(g, c.poligonos([[(1.85, 0.55, -0.50), (1.80, 0.60, -0.50), (1.80, 0.50, -0.50)]], "peixe"), 0)
    c.oscilar(g, "rot", "z", 2.0, ciclos=2, fase=0.0)


def construir(c: Cena):
    ceu(c)
    terreno(c)
    iglu(c)
    buraco_foca(c)
    buraco_pesca(c)
    boneco(c)
    icebergs(c)
    mar(c)
    bichos(c)
    pinheiros_anim(c)
    neve(c, "neve_l1", -5.5, 5.5, -3.5, -2.0, 3.6, 60, 0.014, 1, periodo_q=120, deriva=0.2)
    neve(c, "neve_l2", -4.5, 4.5, -2.0, 0.4, 3.4, 50, 0.02, 2, periodo_q=80, deriva=0.15)
    neve(c, "neve_l3", -3.2, 3.2, 0.5, 2.4, 3.4, 30, 0.02, 3, periodo_q=60, deriva=0.1)
    # âncoras
    c.ancora("parede", (0.35, 1.95, -2.1), 0.55)
    c.ancora("teto", (0.0, 2.80, -2.2), 3.4)
    c.ancora("chao_e", (-1.7, 0.0, -0.6), 0.85)
    c.ancora("chao_d", (1.85, 0.0, 0.1), 0.85)
    c.ancora("mesa", (1.75, 0.17, -1.25), 0.45)
    c.ancora("porta", (0.35, 0.42, -1.97), 0.45)


def main():
    a = args_padrao("lazer_pinguim_classico")
    c = Cena("lazer_pinguim_classico", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
