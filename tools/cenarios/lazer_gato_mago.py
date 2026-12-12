#!/usr/bin/env python3
"""Lazer do GATO MAGO: o laboratório na torre do mago.

Janela em arco com céu por período (lua, estrelas, cometa), círculo mágico de runas girando no chão, caldeirão
borbulhando sobre a fogueira com fumaça colorida, livros que flutuam em órbita, livro aberto com páginas que viram,
bola de cristal com estrela girando, luneta, planetário (orrery) pendurado, velas flutuantes, prateleira de
poções que brilham, tapeçarias de estrelas, vassoura que varre sozinha (evento) e porta de arco com fechadura que brilha.

  /tmp/bvenv/bin/python tools/cenarios/lazer_gato_mago.py -o /tmp/cenarios/lazer_gato_mago.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _gato_comum import (queda, diamante, economizar, estante, estrela4, estrela_grande, estrelas_piscando,  # noqa: E402
                             exportar, fumaca, nuvem, pisca_intervalos, vaga_lume)

PALETA = {
    "pedra": tons("A39AC6", 0.14, 0.28, 0.12),
    "pedra_e": tons("756C9E", 0.16, 0.30, 0.0),
    "piso": tons("86635A", 0.16, 0.30, 0.12),
    "madeira": tons("94603A", 0.20, 0.36, 0.18),
    "ferro": tons("3E4352", 0.20, 0.36, 0.25),
    "ouro": tons("F4B93A", 0.18, 0.34, 0.35),
    "livro_a": tons("D2404F", 0.18, 0.34, 0.22),
    "livro_b": tons("3C86CC", 0.18, 0.34, 0.22),
    "livro_c": tons("45AC73", 0.18, 0.34, 0.22),
    "azul_mago": tons("3E56B0", 0.18, 0.34, 0.22),
    "verde_luz": plano("78FF92"),
    "roxo_luz": plano("C98CFF"),
    "ciano_luz": plano("72EAFF"),
    "chama": plano("FFB347"),
    "cera": tons("F6EBD2", 0.12, 0.24, 0.0),
    "perg": tons("EBDCAA", 0.14, 0.28, 0.0),
    "palha": tons("DDB45C", 0.18, 0.34, 0.20),
    "ceu_dia": plano("8CD3F5"),
    "ceu_tarde": plano("F59A5B"),
    "ceu_noite": plano("1B2160"),
    "nuvem": plano("FFFFFF"),
    "lua": plano("FFF6CF"),
    "luz_amarela": plano("FFE27A"),
    "branco": tons("FAF6EE", 0.10, 0.22, 0.0),
    "vermelho": tons("B03A5A", 0.18, 0.34, 0.22),
    "tapete": tons("6C3F94", 0.18, 0.34, 0.20),
}

ZP = -1.60


def poli_chao(c, pts, y, linha):
    P = [(x, y, z) for x, z in pts]
    (ax, _, az), (bx, _, bz), (cx_, _, cz) = P[0], P[1], P[2]
    if (bz - az) * (cx_ - ax) - (bx - ax) * (cz - az) < 0:
        P = P[::-1]
    return c.poligonos([P], linha)


def garrafa(c, g, x, y, z, h, r, luz_lin, forma=0, rolha=True):
    """Poção brilhante: corpo (esfera/cilindro) em material de luz + gargalo + rolha."""
    if forma == 0:
        corpo = c.esfera((x, y + r, z), r, luz_lin, segs=8, aneis=5)
    else:
        corpo = c.cilindro((x, y, z), h * 0.6, r * 0.8, luz_lin, segs=8)
    c.peca(g, corpo, 0.005, luz=True)
    yy = y + (2 * r if forma == 0 else h * 0.6)
    c.peca(g, c.cilindro((x, yy - 0.01, z), h * 0.25, r * 0.28, luz_lin, segs=6), 0.004, luz=True)
    if rolha:
        c.peca(g, c.cilindro((x, yy + h * 0.24, z), 0.035, r * 0.34, "madeira", segs=6), 0.003)


def vela(c, g, x, y, z, h=0.12, r=0.025):
    c.peca(g, c.cilindro((x, y, z), h, r, "cera", segs=8), 0.004)
    c.peca(g, c.tubo([(x, y + h, z), (x, y + h + 0.012, z)], 0.003, segs=3, linhas="preto"), 0)
    c.peca(g, c.cilindro((x, y + h + 0.01, z), 0.05, r * 0.7, "chama", r_topo=0.002, segs=6), 0, luz=True)


def construir(c: Cena):
    rng = random.Random(5)
    # =================================================== torre: piso, paredes de pedra
    c.grupo("torre")
    P = lambda ob, ct=0.0, **k: c.peca("torre", ob, ct, **k)  # noqa: E731
    P(c.caixa((0, -0.05, 0.3), (9.4, 0.1, 4.2), "piso"), plano=True)
    for k in range(9):         # lajes
        z = -1.4 + k * 0.45
        P(c.tinta([(-4.6, 0, z), (4.6, 0, z)], 0.012, normal=(0, 1, 0), linha="pedra_e"))
    for k in range(9):
        for i in range(-9, 9):
            if (i + k) % 2 == 0:
                x = i * 0.55 + (0.27 if k % 2 else 0)
                P(c.tinta([(x, 0, -1.4 + k * 0.45), (x, 0, -1.4 + (k + 1) * 0.45)], 0.012, normal=(0, 1, 0), linha="pedra_e"))
    P(c.caixa((0, 1.95, ZP - 0.05), (9.4, 3.9, 0.1), "pedra"), plano=True)
    for r in range(13):
        y = 0.24 + r * 0.24
        P(c.tinta([(-4.6, y, ZP + 0.004), (4.6, y, ZP + 0.004)], 0.012, linha="pedra_e", afasta=0.003))
        for i in range(-6, 6):
            x = i * 0.85 + (0.42 if r % 2 else 0)
            P(c.tinta([(x, y, ZP + 0.004), (x, y + 0.24, ZP + 0.004)], 0.012, linha="pedra_e", afasta=0.003))
    for x, s in ((-4.5, 1), (4.5, -1)):
        P(c.caixa((x - 0.05 * s, 1.95, 0.3), (0.1, 3.9, 3.8), "pedra_e"), plano=True)
    P(c.caixa((0, 0.06, ZP + 0.05), (9.4, 0.12, 0.10), "pedra_e"), 0.005, plano=True)
    # runas e estrelas gravadas na parede (ouro)
    for k, (x, y) in enumerate(((-2.2, 2.55), (-0.9, 2.62), (0.9, 2.62), (2.2, 2.55))):
        P(estrela4(c, x, y, ZP + 0.012, 0.07, "ouro"))

    # =================================================== janela em arco
    wx, wy0, wr, wzz = 0.0, 1.0, 0.68, ZP + 0.02
    arc = [(wx - wr, wy0), (wx + wr, wy0)] + [(wx + wr * math.cos(a), wy0 + 0.55 + wr * math.sin(a)) for a in
                                               [i * math.pi / 14 for i in range(15)]]
    for per, ceu_ in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        gg = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(gg, c.extrudar(arc, 0.02, ceu_, origem=(0, 0, wzz)), 0, luz=True)
    gs = c.grupo("sol_tarde", pivo=(0.2, 1.35, wzz + 0.02), periodo="tarde")
    c.peca(gs, c.cilindro((0.2, 1.35, wzz + 0.02), 0.005, 0.22, "luz_amarela", eixo="z", segs=20), 0, luz=True)
    c.oscilar(gs, "pos", "y", 0.05, ciclos=1)
    nuvem(c, "nuv_a", -0.2, 1.9, wzz + 0.03, 0.30, "nuvem", per="dia", deriva=0.25)
    nuvem(c, "nuv_b", 0.3, 1.45, wzz + 0.03, 0.22, "nuvem", per="dia", deriva=0.2, fase=0.4)
    nuvem(c, "nuv_c", -0.25, 1.6, wzz + 0.03, 0.22, "nuvem", per="tarde", deriva=0.2, fase=0.2)
    gl = c.grupo("lua", pivo=(0.2, 1.75, wzz + 0.02), periodo="noite")
    c.peca(gl, c.cilindro((0.2, 1.75, wzz + 0.02), 0.005, 0.20, "lua", eixo="z", segs=20), 0, luz=True)
    c.peca(gl, c.cilindro((0.28, 1.80, wzz + 0.028), 0.005, 0.17, "ceu_noite", eixo="z", segs=20), 0, luz=True)
    c.oscilar(gl, "pos", "y", 0.02, ciclos=1)
    estrelas_piscando(c, [(-0.4, 1.3), (-0.1, 1.55), (-0.45, 1.85), (0.35, 1.3), (0.45, 1.6), (-0.2, 2.05), (0.05, 2.2),
                          (-0.55, 1.1), (0.5, 1.15), (0.1, 1.2)], wzz + 0.025, "luz_amarela", ngrupos=3, s=0.02, prefixo="estr_jan")
    estrela_grande(c, "estr_j0", -0.3, 1.7, wzz + 0.025, 0.06, "lua", 2, 0.0)
    estrela_grande(c, "estr_j1", 0.42, 1.95, wzz + 0.025, 0.05, "lua", 1, 0.5)
    gc = c.grupo("cometa", pivo=(0.45, 2.1, wzz + 0.03), periodo="noite")
    c.peca(gc, c.extrudar([(0, 0), (-0.28, 0.025), (-0.28, -0.025)], 0.004, "ciano_luz", origem=(0.45, 2.1, wzz + 0.03), rot=(0, 0, 32)),
           0, luz=True)
    c.peca(gc, c.esfera((0.45, 2.1, wzz + 0.03), 0.03, "branco", segs=6, aneis=4), 0, luz=True)
    c.chaves_multi(gc, {("pos", "x"): [(0, 0.1), (100, 0.1), (130, -0.85), (LOOP, -0.85)],
                        ("pos", "y"): [(0, 0.1), (100, 0.1), (130, -0.75), (LOOP, -0.75)],
                        ("vis", "xyz"): [(0, 0), (100, 1), (126, 1), (128, 0), (LOOP, 0)]}, interp="LINEAR")
    # moldura do arco + vitrais de chumbo
    arcp = [(wx + (wr + 0.07) * math.cos(a), wy0 + 0.55 + (wr + 0.07) * math.sin(a), ZP + 0.05) for a in
            [i * math.pi / 14 for i in range(15)]]
    P(c.tubo(arcp, 0.075, 0.07, segs=4, linhas="pedra_e", tampa0=True, tampa1=True), 0.010)
    for sx_ in (-1, 1):
        P(c.caixa((sx_ * (wr + 0.07), wy0 + 0.275, ZP + 0.05), (0.14, 0.55, 0.14), "pedra_e"), 0.010, plano=True)
    P(c.caixa((0, wy0 - 0.07, ZP + 0.12), (2 * wr + 0.36, 0.08, 0.30), "pedra_e", chanfro=0.015), 0.010)
    P(c.tinta([(0, wy0, wzz + 0.012), (0, wy0 + 0.55 + wr, wzz + 0.012)], 0.025, linha="ferro"))
    P(c.tinta([(-wr, wy0 + 0.55, wzz + 0.012), (wr, wy0 + 0.55, wzz + 0.012)], 0.025, linha="ferro"))
    P(c.tinta([(-wr, wy0 + 0.25, wzz + 0.012), (wr, wy0 + 0.25, wzz + 0.012)], 0.02, linha="ferro"))
    for a in (0.5, 1.2, 1.9, 2.6):
        P(c.tinta([(0, wy0 + 0.55, wzz + 0.012), (wr * math.cos(a), wy0 + 0.55 + wr * math.sin(a), wzz + 0.012)], 0.02,
                  linha="ferro"))
    # tapeçarias de estrelas
    for k, (tx, nome) in enumerate(((-1.75, "tapecaria_e"), (1.75, "tapecaria_d"))):
        gt = c.grupo(nome, pivo=(tx, 2.62, ZP + 0.07))
        c.peca(gt, c.cilindro((tx - 0.36, 2.62, ZP + 0.075), 0.72, 0.016, "madeira", eixo="x", segs=6), 0.004)

        def pano(s, t, tx=tx):
            return (tx - 0.3 + 0.6 * s, 2.58 - 1.35 * t, ZP + 0.07 + 0.012 * math.sin(t * 6 + s * 3) * (0.2 + t))
        c.peca(gt, c.solidify(c.folha(pano, 3, 6, "azul_mago"), 0.012), 0.007)
        c.peca(gt, c.tinta([(tx - 0.3 + 0.6 * a, 2.58 - 1.35 * b, ZP + 0.092) for a, b in
                            ((0.15, 0.25), (0.35, 0.40), (0.55, 0.32), (0.75, 0.52), (0.5, 0.65))], 0.015, linha="ouro"), 0)
        for a, b in ((0.15, 0.25), (0.35, 0.40), (0.55, 0.32), (0.75, 0.52), (0.5, 0.65)):
            c.peca(gt, estrela4(c, tx - 0.3 + 0.6 * a, 2.58 - 1.35 * b, ZP + 0.094, 0.055, "ouro"), 0)
        c.peca(gt, c.cilindro((tx, 1.40, ZP + 0.094), 0.004, 0.09, "lua", eixo="z", segs=12), 0)
        for fx in (-0.25, 0.0, 0.25):
            c.peca(gt, c.esfera((tx + fx, 1.24, ZP + 0.08), 0.025, "ouro", segs=5, aneis=3), 0)
        c.oscilar_multi(gt, [("rot", "z", 2.0, 1, 0.0 + 0.5 * k), ("rot", "x", 1.5, 2, 0.2 * k)])

    # =================================================== círculo mágico no chão (runas girando)
    gr1 = c.grupo("circulo_externo", pivo=(0, 0.03, 0.1))
    ring = [(1.05 * math.cos(a), 0.034, 0.1 + 1.05 * math.sin(a)) for a in [i * math.pi / 18 for i in range(37)]]
    c.peca(gr1, c.tinta(ring, 0.03, normal=(0, 1, 0), afasta=0.0, linha="ciano_luz"), 0, luz=True)
    ring2 = [(0.92 * math.cos(a), 0.034, 0.1 + 0.92 * math.sin(a)) for a in [i * math.pi / 18 for i in range(37)]]
    c.peca(gr1, c.tinta(ring2, 0.012, normal=(0, 1, 0), afasta=0.0, linha="ciano_luz"), 0, luz=True)
    for k in range(12):
        a = 2 * math.pi * k / 12
        r0, r1 = 0.93, 1.04
        px_, pz_ = r0 * math.cos(a), r0 * math.sin(a) + 0.1
        c.peca(gr1, c.tinta([(px_, 0.034, pz_), (r1 * math.cos(a), 0.034, r1 * math.sin(a) + 0.1)], 0.02, normal=(0, 1, 0),
                            afasta=0.0, linha="ciano_luz"), 0, luz=True)
        if k % 2 == 0:
            m = 0.98
            c.peca(gr1, c.tinta([(m * math.cos(a + 0.12), 0.034, m * math.sin(a + 0.12) + 0.1),
                                 (m * math.cos(a + 0.2), 0.034, m * math.sin(a + 0.2) + 0.1)], 0.02, normal=(0, 1, 0), afasta=0.0,
                                linha="roxo_luz"), 0, luz=True)
    c.girar(gr1, "y", 1)
    gr2 = c.grupo("circulo_estrela", pivo=(0, 0.03, 0.1))
    est = [(0.8 * math.cos(math.radians(90 + 144 * k)), 0.036, 0.1 + 0.8 * math.sin(math.radians(90 + 144 * k))) for k in range(6)]
    c.peca(gr2, c.tinta(est, 0.018, normal=(0, 1, 0), afasta=0.0, linha="roxo_luz"), 0, luz=True)
    c.girar(gr2, "y", -1)

    # =================================================== caldeirão sobre a fogueira
    kx, kz = -1.50, -0.60
    P(c.cilindro((kx, 0.0, kz), 0.05, 0.40, "pedra_e", r_topo=0.38, segs=10), 0.009)
    for k in range(6):
        a = 2 * math.pi * k / 6
        P(c.esfera((kx + 0.30 * math.cos(a), 0.06, kz + 0.30 * math.sin(a)), 0.06, "pedra", segs=6, aneis=4), 0.004)
    lenha = [c.cilindro((kx - 0.15, 0.09, kz - 0.05), 0.34, 0.035, "madeira", segs=6, eixo=(1, 0.1, 0.6)),
             c.cilindro((kx - 0.1, 0.09, kz + 0.15), 0.34, 0.035, "madeira", segs=6, eixo=(1, 0.1, -0.7))]
    P(c.juntar_obs(lenha), 0.004)
    gf = c.grupo("fogueira", pivo=(kx, 0.09, kz))
    for k, (dx, h, rr) in enumerate(((0, 0.30, 0.10), (-0.10, 0.20, 0.07), (0.10, 0.22, 0.07))):
        c.peca(gf, c.cilindro((kx + dx, 0.09, kz + 0.02), h, rr, "chama", r_topo=0.005, segs=6), 0, luz=True)
    c.oscilar_multi(gf, [("esc", "y", 0.18, 5, 0.0), ("esc", "x", 0.08, 7, 0.3)])
    gf2 = c.grupo("fogueira_b", pivo=(kx, 0.09, kz))
    for dx, h in ((-0.04, 0.18), (0.06, 0.15)):
        c.peca(gf2, c.cilindro((kx + dx, 0.09, kz + 0.06), h, 0.05, "luz_amarela", r_topo=0.003, segs=5), 0, luz=True)
    c.oscilar_multi(gf2, [("esc", "y", 0.25, 6, 0.4)])
    for dx, dz_ in ((-0.22, -0.1), (0.22, -0.1), (0.0, 0.25)):
        P(c.cilindro((kx + dx, 0.0, kz + dz_ - 0.05), 0.20, 0.025, "ferro", r_topo=0.02, segs=5), 0.004)
    prof = [(0.22, 0.20), (0.30, 0.29), (0.31, 0.43), (0.27, 0.54), (0.30, 0.56)]
    pot = c.tubo([(kx, y, kz) for _, y in prof], [r for r, _ in prof], segs=12, linhas="ferro", tampa0=True, tampa1=False)
    P(pot, 0.011)
    P(c.toro((kx, 0.56, kz), 0.29, 0.022, "ferro", segs=12, segs_tubo=4), 0.005)
    c.peca("torre", c.cilindro((kx, 0.51, kz), 0.012, 0.27, "verde_luz", segs=12), 0, luz=True)
    for sg in (-1, 1):
        P(c.toro((kx + sg * 0.32, 0.46, kz), 0.05, 0.014, "ferro", segs=8, segs_tubo=3, rot=(90, 0, 0)), 0.004)
    gcol = c.grupo("colher_caldeirao", pivo=(kx, 0.5, kz))
    c.peca(gcol, c.cilindro((kx + 0.14, 0.44, kz + 0.02), 0.42, 0.013, "madeira", segs=5, eixo=(0.45, 1, 0.0)), 0.004)
    c.peca(gcol, c.esfera((kx + 0.12, 0.50, kz + 0.02), 0.03, "madeira", segs=5, aneis=3), 0.003)
    c.girar(gcol, "y", 2)
    fumaca(c, "bolha_cald", (kx - 0.05, 0.53, kz + 0.08), 0.0, 0.05, "verde_luz", n=3, deriva=0.12, luz=True, segs=6, contorno=0.003)
    fumaca(c, "fumaca_v", (kx, 0.58, kz), 0.95, 0.10, "verde_luz", n=3, deriva=0.12, luz=True, segs=6, subir_x=0.2)
    fumaca(c, "fumaca_r", (kx + 0.05, 0.58, kz), 0.8, 0.08, "roxo_luz", n=3, deriva=0.10, luz=True, segs=6, subir_x=-0.15)

    # tochas de parede ao lado da janela
    for sg, nome in ((-1, "tocha_e"), (1, "tocha_d")):
        tx_ = sg * 1.12
        P(c.caixa((tx_, 1.82, ZP + 0.06), (0.05, 0.22, 0.05), "ferro"), 0.004)
        P(c.cilindro((tx_, 1.88, ZP + 0.13), 0.10, 0.05, "ferro", r_topo=0.07, segs=6), 0.005)
        P(c.tubo([(tx_, 1.80, ZP + 0.04), (tx_, 1.84, ZP + 0.13)], 0.012, segs=4, linhas="ferro"), 0.003)
        gtc = c.grupo(nome, pivo=(tx_, 1.98, ZP + 0.13))
        c.peca(gtc, c.cilindro((tx_, 1.97, ZP + 0.13), 0.24, 0.07, "chama", r_topo=0.006, segs=6), 0, luz=True)
        c.peca(gtc, c.cilindro((tx_, 1.97, ZP + 0.14), 0.14, 0.04, "luz_amarela", r_topo=0.004, segs=5), 0, luz=True)
        c.oscilar_multi(gtc, [("esc", "y", 0.2, 6, 0.0 if sg < 0 else 0.4), ("rot", "z", 5, 3, 0.2)])
    # morcego atravessando a janela (noite)
    gm_ = c.grupo("morcego", pivo=(0.4, 1.8, wzz + 0.035), periodo="noite")
    mx0, my0, mz0 = 0.0, 1.8, wzz + 0.035
    c.peca(gm_, c.poligonos([[(mx0 - 0.17, my0 + 0.02, mz0), (mx0 - 0.08, my0 - 0.03, mz0), (mx0 - 0.03, my0 + 0.0, mz0),
                              (mx0, my0 - 0.03, mz0), (mx0 + 0.03, my0 + 0.0, mz0), (mx0 + 0.08, my0 - 0.03, mz0),
                              (mx0 + 0.17, my0 + 0.02, mz0), (mx0 + 0.09, my0 + 0.07, mz0), (mx0 + 0.03, my0 + 0.04, mz0),
                              (mx0 + 0.02, my0 + 0.08, mz0), (mx0 - 0.02, my0 + 0.08, mz0), (mx0 - 0.03, my0 + 0.04, mz0),
                              (mx0 - 0.09, my0 + 0.07, mz0)]], "preto"), 0)
    c.chaves_multi(gm_, {("pos", "x"): [(0, 0.8), (186, 0.8), (234, -0.95), (LOOP, -0.95)],
                         ("pos", "y"): [(q, 0.12 * math.sin(2 * math.pi * 2 * (q - 186) / 48)) for q in range(186, 236, 4)] +
                                       [(0, 0), (LOOP, 0)],
                         ("esc", "y"): [(q, 0.35 + 0.65 * (1 if (q // 3) % 2 == 0 else 0)) for q in range(0, LOOP + 1, 3)],
                         ("vis", "xyz"): [(0, 0), (186, 1), (234, 1), (235, 0), (LOOP, 0)]}, interp="LINEAR")
    queda(c, "faiscas_e", -1.35, -0.95, 0.1, 0.0, 2.4, 0.8, 2, 2, "ciano_luz", tam=0.022, seed=3, vezes=1, sway=0.05, sway_ciclos=3,
          luz=True, subindo=True)
    queda(c, "faiscas_d", 0.95, 1.35, 0.1, 0.0, 2.4, 0.8, 2, 2, "roxo_luz", tam=0.022, seed=4, vezes=1, sway=0.05, sway_ciclos=2,
          luz=True, subindo=True, fase=0.5)

    # =================================================== bola de cristal sobre a mesinha
    bx, bz = 1.55, -0.80
    P(c.cilindro((bx, 0.0, bz), 0.44, 0.22, "madeira", r_topo=0.14, segs=10), 0.009)
    P(c.cilindro((bx, 0.42, bz), 0.05, 0.28, "tapete", segs=14), 0.007)
    P(c.cilindro((bx, 0.47, bz), 0.03, 0.12, "ouro", r_topo=0.09, segs=10), 0.005)
    for k in range(3):
        a = 2 * math.pi * k / 3
        P(c.tubo([(bx + 0.11 * math.cos(a), 0.49, bz + 0.11 * math.sin(a)), (bx + 0.12 * math.cos(a), 0.60, bz + 0.12 * math.sin(a))],
                 0.012, segs=4, linhas="ouro"), 0.003)
    P(c.tinta([(bx + 0.26 * math.cos(a), 0.473, bz + 0.26 * math.sin(a)) for a in [i * math.pi / 5 for i in range(11)]], 0.01,
              normal=(0, 1, 0), linha="ouro"))
    c.peca("torre", c.esfera((bx, 0.66, bz), 0.17, "roxo_luz", segs=12, aneis=8), 0.007, luz=True)
    gcs = c.grupo("estrela_cristal", pivo=(bx, 0.66, bz))
    c.peca(gcs, c.extrudar([(0.13 * math.cos(math.pi / 4 * k) * (1 if k % 2 == 0 else 0.4),
                             0.13 * math.sin(math.pi / 4 * k) * (1 if k % 2 == 0 else 0.4)) for k in range(8)], 0.02, "branco",
                           origem=(bx, 0.66, bz + 0.04)), 0, luz=True)
    c.girar(gcs, "y", 2)
    gcs2 = c.grupo("brilho_cristal", pivo=(bx - 0.06, 0.72, bz + 0.14))
    c.peca(gcs2, estrela4(c, bx - 0.06, 0.72, bz + 0.15, 0.035, "branco"), 0, luz=True)
    c.oscilar(gcs2, "esc", "xyz", 0.6, ciclos=3)
    for k in range(3):
        vaga_lume(c, f"fagulha{k}", (bx + (k - 1) * 0.12, 0.92, bz), 0.07, "roxo_luz", per=None, ciclos=1, fase=k * 0.31, s=0.016)

    # =================================================== livros flutuando e livro aberto
    for k, (x, y, z, cor, fa) in enumerate(((1.25, 1.55, -0.55, "livro_a", 0.0), (2.0, 1.95, -0.9, "livro_b", 0.33),
                                            (2.55, 1.35, -0.5, "livro_c", 0.66))):
        gb_ = c.grupo(f"livro_voa{k}", pivo=(x, y, z))
        c.peca(gb_, c.caixa((x, y, z), (0.20, 0.06, 0.15), "perg", chanfro=0.008), 0.006)
        c.peca(gb_, c.caixa((x - 0.095, y, z), (0.022, 0.07, 0.16), cor), 0.005)
        c.peca(gb_, c.caixa((x, y + 0.033, z), (0.21, 0.012, 0.16), cor), 0.004)
        c.peca(gb_, c.caixa((x, y - 0.033, z), (0.21, 0.012, 0.16), cor), 0.004)
        c.peca(gb_, c.tinta([(x - 0.05, y + 0.04, z), (x + 0.05, y + 0.04, z)], 0.018, normal=(0, 1, 0), linha="ouro"), 0)
        c.oscilar_multi(gb_, [("pos", "y", 0.07, 1, fa), ("rot", "y", 40, 1, fa), ("rot", "z", 12, 2, fa + 0.2),
                              ("pos", "x", 0.05, 1, fa + 0.25)])
    lx, lz = 2.55, -1.05
    P(c.cilindro((lx, 0.0, lz), 0.55, 0.05, "madeira", segs=6), 0.006)
    P(c.cilindro((lx, 0.0, lz), 0.05, 0.16, "madeira", segs=8), 0.005)
    P(c.caixa((lx, 0.62, lz), (0.42, 0.04, 0.30), "madeira", chanfro=0.008), 0.006)
    P(c.caixa((lx, 0.665, lz), (0.36, 0.01, 0.26), "livro_a"), 0.004)
    P(c.caixa((lx - 0.085, 0.678, lz), (0.17, 0.012, 0.24), "perg"), 0.003)
    P(c.caixa((lx + 0.085, 0.678, lz), (0.17, 0.012, 0.24), "perg"), 0.003)
    for r in range(4):
        P(c.tinta([(lx - 0.15, 0.686, lz - 0.08 + r * 0.05), (lx - 0.03, 0.686, lz - 0.08 + r * 0.05)], 0.008, normal=(0, 1, 0)))
        P(c.tinta([(lx + 0.03, 0.686, lz - 0.08 + r * 0.05), (lx + 0.15, 0.686, lz - 0.08 + r * 0.05)], 0.008, normal=(0, 1, 0)))
    for k, (qa, qb) in enumerate(((40, 66), (150, 176))):
        gp = c.grupo(f"pagina{k}", pivo=(lx, 0.685, lz))
        c.peca(gp, c.caixa((lx + 0.085, 0.690, lz), (0.17, 0.006, 0.24), "perg"), 0.003)
        c.peca(gp, c.tinta([(lx + 0.03, 0.695, lz - 0.05), (lx + 0.15, 0.695, lz - 0.05)], 0.008, normal=(0, 1, 0)), 0)
        c.chaves(gp, "rot", "z", [(0, 0), (qa, 0), ((qa + qb) // 2, 100), (qb, 176), (qb + 40, 176), (qb + 50, 0), (LOOP, 0)])
    gru = c.grupo("runa_livro", pivo=(lx, 0.8, lz))
    c.peca(gru, estrela4(c, lx, 0.85, lz, 0.05, "ciano_luz"), 0, luz=True)
    c.chaves_multi(gru, {("pos", "y"): [(q, 0.15 * ((q % 120) / 120.0)) for q in range(0, LOOP + 1, 20)],
                         ("esc", "xyz"): [(q, max(0.05, math.sin(math.pi * ((q % 120) / 120.0)))) for q in range(0, LOOP + 1, 20)]},
                   interp="LINEAR")

    # =================================================== planetário pendurado + velas flutuando
    ox, oy, oz = 1.05, 2.05, -1.0
    go = c.grupo("orrery", pivo=(ox, oy, oz))
    c.peca(go, c.tubo([(ox, 2.7, oz), (ox, oy + 0.1, oz)], 0.006, segs=4, linhas="preto"), 0)
    c.peca(go, c.esfera((ox, oy, oz), 0.08, "ouro", segs=8, aneis=5), 0.005, luz=True)
    c.peca(go, c.toro((ox, oy, oz), 0.22, 0.006, "ouro", segs=18, segs_tubo=3), 0)
    c.peca(go, c.toro((ox, oy, oz), 0.38, 0.006, "ouro", segs=18, segs_tubo=3, rot=(12, 0, 0)), 0)
    c.oscilar(go, "rot", "z", 2.0, ciclos=1)
    for k, (rr, lin, rad, volt) in enumerate(((0.22, "livro_b", 0.045, 3), (0.38, "livro_a", 0.06, -2), (0.30, "livro_c", 0.035, 5))):
        gp_ = c.grupo(f"planeta{k}", pivo=(ox, oy, oz), pai="orrery")
        c.peca(gp_, c.esfera((ox + rr, oy, oz), rad, lin, segs=8, aneis=5), 0.005)
        if k == 1:
            c.peca(gp_, c.toro((ox + rr, oy, oz), rad * 1.6, 0.007, "ouro", segs=10, segs_tubo=3, rot=(20, 0, 15)), 0)
        c.girar(gp_, "y", volt)
    for k, (x, y, z) in enumerate(((-0.95, 2.35, -1.0), (0.45, 2.55, -1.15), (-2.65, 2.2, -1.1), (2.9, 2.3, -1.0), (0.0, 2.48, -1.2))):
        gv = c.grupo(f"vela_voa{k}", pivo=(x, y, z))
        vela(c, gv, x, y, z, 0.14, 0.03)
        c.oscilar_multi(gv, [("pos", "y", 0.06, 1, 0.17 * k), ("rot", "z", 4, 1, 0.1 * k), ("pos", "x", 0.03, 2, 0.3 * k)])

    # =================================================== prateleira de poções e mesa de alquimia (esquerda)
    sx_, sy_ = -3.1, 1.55
    P(c.caixa((sx_, sy_, ZP + 0.18), (1.5, 0.05, 0.30), "madeira", chanfro=0.008), 0.007, plano=True)
    P(c.caixa((sx_, sy_ + 0.75, ZP + 0.18), (1.5, 0.05, 0.30), "madeira", chanfro=0.008), 0.007, plano=True)
    for dx in (-0.6, 0.6):
        for yy in (sy_ - 0.12, sy_ + 0.63):
            P(c.caixa((sx_ + dx, yy, ZP + 0.07), (0.04, 0.2, 0.14), "madeira"), 0.004)
    gpoc = c.grupo("pocoes_brilho")
    cores_p = ["verde_luz", "roxo_luz", "ciano_luz", "chama", "roxo_luz", "verde_luz", "ciano_luz"]
    for i in range(7):
        garrafa(c, gpoc, sx_ - 0.60 + i * 0.2, sy_ + 0.025, ZP + 0.18, 0.2 if i % 2 else 0.17, 0.05 if i % 3 else 0.06, cores_p[i],
                forma=i % 2)
    for i in range(5):
        garrafa(c, gpoc, sx_ - 0.5 + i * 0.25, sy_ + 0.775, ZP + 0.18, 0.2, 0.055, cores_p[(i * 2 + 1) % 7], forma=(i + 1) % 2)
    c.oscilar(gpoc, "esc", "xyz", 0.012, ciclos=4)
    P(c.esfera((sx_ + 0.62, sy_ + 0.10, ZP + 0.2), 0.08, "branco", segs=8, aneis=5, escala=(1, 1.1, 1)), 0.005)   # caveira
    P(c.caixa((sx_ + 0.62, sy_ + 0.03, ZP + 0.2), (0.08, 0.05, 0.08), "branco"), 0.004)
    for dx in (-0.03, 0.03):
        P(c.esfera((sx_ + 0.62 + dx, sy_ + 0.11, ZP + 0.27), 0.018, "preto", segs=5, aneis=3), 0)
    gvx = c.grupo("velas_prateleira")
    for dx, h in ((0.30, 0.16), (0.40, 0.11)):
        vela(c, gvx, sx_ + dx - 1.05 + 1.05, sy_ + 0.80, ZP + 0.2, h, 0.03)
    gfl = c.grupo("chama_vela_p", pivo=(sx_ + 0.3, sy_ + 0.99, ZP + 0.2))
    c.peca(gfl, c.cilindro((sx_ + 0.3, sy_ + 0.985, ZP + 0.2), 0.04, 0.012, "luz_amarela", r_topo=0.002, segs=5), 0, luz=True)
    c.oscilar_multi(gfl, [("esc", "y", 0.3, 5, 0.0)])
    # mesa de alquimia
    ax, az = -2.30, -0.95
    P(c.caixa((ax, 0.46, az), (0.95, 0.05, 0.42), "madeira", chanfro=0.01), 0.008, plano=True)
    for dx in (-0.42, 0.42):
        for dz_ in (-0.16, 0.16):
            P(c.caixa((ax + dx, 0.22, az + dz_), (0.05, 0.44, 0.05), "madeira"), 0.005)
    P(c.esfera((ax - 0.25, 0.60, az), 0.10, "livro_b", segs=8, aneis=5), 0.005, luz=False)
    c.peca("torre", c.esfera((ax - 0.25, 0.595, az), 0.085, "verde_luz", segs=8, aneis=5), 0, luz=True)
    P(c.cilindro((ax - 0.25, 0.68, az), 0.12, 0.03, "livro_b", segs=6), 0.004)
    P(c.tubo([(ax - 0.25, 0.80, az), (ax - 0.1, 0.84, az), (ax + 0.05, 0.74, az)], 0.012, segs=5, linhas="ouro"), 0.004)
    c.peca("torre", c.esfera((ax + 0.10, 0.57, az), 0.07, "roxo_luz", segs=8, aneis=5), 0.005, luz=True)
    P(c.cilindro((ax + 0.10, 0.62, az), 0.08, 0.02, "madeira", segs=6), 0.003)
    c.peca("torre", c.cilindro((ax + 0.30, 0.485, az + 0.05), 0.12, 0.03, "ciano_luz", segs=6), 0.004, luz=True)
    fumaca(c, "bolha_alq", (ax - 0.25, 0.62, az), 0.12, 0.022, "verde_luz", n=2, deriva=0.01, luz=True, segs=5)
    gdp = c.grupo("gota_alq", pivo=(ax + 0.05, 0.74, az))
    c.peca(gdp, c.esfera((ax + 0.05, 0.72, az), 0.016, "verde_luz", segs=5, aneis=3), 0, luz=True)
    c.chaves_multi(gdp, {("pos", "y"): [(q, -0.22 * ((q % 60) / 60.0) ** 2) for q in range(0, LOOP + 1, 5)],
                         ("esc", "xyz"): [(q, 1.0 if (q % 60) < 56 else 0.02) for q in range(0, LOOP + 1, 5)]}, interp="LINEAR")

    # =================================================== luneta apontando para a janela
    tx0, tz0 = -0.55, -1.12
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        P(c.cilindro((tx0 + 0.28 * math.cos(a), 0.0, tz0 + 0.28 * math.sin(a)), 1.0, 0.016, "madeira", r_topo=0.012, segs=5,
                     eixo=(-0.28 * math.cos(a), 1.0, -0.28 * math.sin(a))), 0.004)
    gt = c.grupo("luneta", pivo=(tx0, 1.0, tz0))
    d = (0.28, 0.38, -0.62)
    c.peca(gt, c.cilindro((tx0, 1.0, tz0), 0.95, 0.055, "ouro", r_topo=0.04, segs=8, eixo=d), 0.007)
    c.peca(gt, c.cilindro((tx0 + d[0] * 0.8, 1.0 + d[1] * 0.8, tz0 + d[2] * 0.8), 0.15, 0.062, "livro_b", segs=8, eixo=d), 0.005)
    c.peca(gt, c.cilindro((tx0 - d[0] * 0.15, 1.0 - d[1] * 0.15, tz0 - d[2] * 0.15), 0.12, 0.03, "ferro", segs=6, eixo=d), 0.004)
    c.peca(gt, c.esfera((tx0, 1.0, tz0), 0.05, "ferro", segs=6, aneis=4), 0.004)
    c.oscilar_multi(gt, [("rot", "y", 5, 1, 0.0), ("rot", "x", 1.5, 2, 0.3)])

    # =================================================== vassoura que varre sozinha (evento)
    vx, vz = 2.55, 0.35
    gv = c.grupo("vassoura", pivo=(vx, 0.0, vz))
    c.peca(gv, c.cilindro((vx, 0.22, vz), 1.0, 0.016, "madeira", segs=5, eixo=(0.14, 1, 0.0)), 0.004)
    c.peca(gv, c.cilindro((vx, 0.0, vz), 0.30, 0.09, "palha", r_topo=0.012, segs=8), 0.005)
    c.peca(gv, c.toro((vx + 0.03, 0.30, vz), 0.03, 0.008, "ferro", segs=8, segs_tubo=3), 0)
    c.chaves_multi(gv, {("pos", "x"): [(0, 0), (120, 0), (132, -0.55), (150, -1.15), (170, -0.45), (190, -1.15), (210, -0.5), (226, -0.0),
                                       (LOOP, 0)],
                        ("rot", "z"): [(0, 0), (120, 0), (132, -22), (150, -14), (170, -24), (190, -14), (210, -22), (226, 0), (LOOP, 0)],
                        ("rot", "y"): [(0, 0), (120, 0), (132, 20), (210, 20), (226, 0), (LOOP, 0)]}, interp="BEZIER")
    gp_ = c.grupo("poeira_vassoura", pivo=(vx - 0.9, 0.05, vz))
    for k in range(5):
        c.peca(gp_, c.esfera((vx - 0.9 + (k - 2) * 0.14, 0.06 + 0.03 * (k % 2), vz + 0.04 * ((k * 3) % 3 - 1)), 0.045, "perg", segs=5,
                             aneis=3), 0)
    c.chaves_multi(gp_, {("esc", "xyz"): [(0, 0.02), (140, 0.02), (156, 1.0), (184, 1.2), (196, 1.0), (214, 0.02), (LOOP, 0.02)],
                         ("pos", "x"): [(0, 0), (140, 0), (214, 0.45), (LOOP, 0.45)]}, interp="LINEAR")

    # =================================================== porta em arco (direita) e estante grande (extrema esquerda)
    dx_ = 3.55
    portal = [(dx_ - 0.5, 0.0), (dx_ + 0.5, 0.0)] + [(dx_ + 0.5 * math.cos(a), 1.55 + 0.5 * math.sin(a)) for a in
                                                      [i * math.pi / 10 for i in range(11)]]
    P(c.extrudar(portal, 0.05, "madeira", origem=(0, 0, ZP + 0.04)), 0.010)
    for k in range(-2, 3):
        P(c.tinta([(dx_ + k * 0.19, 0.0, ZP + 0.07), (dx_ + k * 0.19, 1.6 + (0.18 if abs(k) < 2 else 0.0) - abs(k) * 0.12, ZP + 0.07)],
                  0.012))
    for yy in (0.5, 1.2):
        P(c.caixa((dx_, yy, ZP + 0.075), (0.94, 0.07, 0.015), "ferro"), 0.003)
    P(c.esfera((dx_ + 0.34, 0.85, ZP + 0.1), 0.04, "ouro", segs=6, aneis=4), 0.004)
    gk = c.grupo("fechadura", pivo=(dx_ + 0.34, 0.97, ZP + 0.08))
    c.peca(gk, c.cilindro((dx_ + 0.34, 0.97, ZP + 0.075), 0.01, 0.03, "ciano_luz", eixo="z", segs=8), 0, luz=True)
    c.peca(gk, c.caixa((dx_ + 0.34, 0.94, ZP + 0.085), (0.012, 0.04, 0.004), "ciano_luz"), 0, luz=True)
    c.oscilar(gk, "esc", "xyz", 0.25, ciclos=4)
    arcd = [(dx_ + 0.58 * math.cos(a), 1.55 + 0.58 * math.sin(a), ZP + 0.05) for a in [i * math.pi / 10 for i in range(11)]]
    P(c.tubo(arcd, 0.07, 0.06, segs=4, linhas="pedra_e"), 0.009)
    for sg in (-1, 1):
        P(c.caixa((dx_ + sg * 0.58, 0.78, ZP + 0.05), (0.14, 1.56, 0.12), "pedra_e"), 0.009, plano=True)
    gbk = c.grupo("estante")
    estante(c, gbk, -3.40, 1.0, ZP, ["livro_a", "livro_b", "livro_c", "azul_mago", "vermelho", "ouro"], madeira="madeira", fundo="pedra_e", y_prateleiras=(0.0, 0.5, 1.0))

    # =================================================== âncoras
    c.ancora("parede", (-1.0, 2.5, ZP + 0.07), 0.5)
    c.ancora("teto", (0.0, 2.78, ZP + 0.25), 3.3)
    c.ancora("chao_e", (-1.85, 0.0, 0.45), 0.8)
    c.ancora("chao_d", (1.85, 0.0, 0.5), 0.8)
    c.ancora("mesa", (bx + 0.0, 0.47, bz + 0.2), 0.4)
    c.ancora("porta", (dx_, 2.3, ZP + 0.09), 0.45)


def main():
    a = args_padrao("lazer_gato_mago")
    c = Cena("lazer_gato_mago", PALETA)
    economizar(c)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
