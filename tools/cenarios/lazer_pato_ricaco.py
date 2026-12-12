#!/usr/bin/env python3
"""Lazer do PATO RICAÇO (smoking, cartola e monóculo): a caixa-forte do milionário.

Porta de cofre redonda com a roda girando e o mostrador, piscina de moedas de ouro com moedas pulando, moeda que cai
do teto e espirra (evento), diamante gigante girando num pedestal com brilhos (eventos), chafariz de ouro com um pato
dourado, lustre de cristal balançando e cintilando, pilhas de notas, notas caindo do teto, quadros dourados (retrato de
pato de cartola), cofrinhos de parede com mostradores, janela gradeada com a cidade por período, piso de mármore.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pato_ricaco.py -o /tmp/cenarios/lazer_pato_ricaco.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, args_padrao, lerp, plano, tons  # noqa: E402
from _pato_comum import (CenaLeve, brilho_estrela, estrelas_piscando, exportar, ligado_menos, nuvem_deriva,  # noqa: E402
                              parede_furo, pisca_estrela, pulso, subir)

PALETA = {
    "parede": tons("73212F", 0.18, 0.34, 0.08),
    "listra": tons("8A3342", 0.16, 0.30, 0.0),
    "ouro": tons("F4C23C", 0.18, 0.34, 0.45),
    "ouro_esc": tons("B98A22", 0.2, 0.36, 0.3),
    "marmore_b": tons("EFE9DA", 0.12, 0.24, 0.0),
    "marmore_p": tons("34303F", 0.18, 0.34, 0.2),
    "aco": tons("B2BDCB", 0.2, 0.38, 0.45),
    "aco_esc": tons("626D7E", 0.2, 0.36, 0.3),
    "nota": tons("63BC70", 0.18, 0.34, 0.25),
    "nota2": tons("3F8F55", 0.18, 0.34, 0.2),
    "diamante": plano("7FE9FF"),
    "diamante_b": plano("DDFBFF"),
    "veludo": tons("A52C3E", 0.2, 0.36, 0.25),
    "madeira": tons("5E3727", 0.2, 0.36, 0.14),
    "azul": tons("2E4B8A", 0.18, 0.34, 0.2),
    "branco": tons("F5F1E6", 0.1, 0.2, 0.0),
    "amarelo": tons("FFD43A", 0.16, 0.3, 0.3),
    "ceu_dia": plano("8ED2F7"),
    "ceu_tarde": plano("F59C5C"),
    "ceu_noite": plano("141C4C"),
    "lua": plano("FFF6D2"),
    "luz": plano("FFE9A0"),
    "predio": tons("56607A", 0.15, 0.3, 0.0),
}

ZP = -1.6


def arco_ciclo(c, nome, p0, dx, alto, ciclo, off, linha, raio=0.04, luz=False, grupo_pai=None):
    """Gotinha/moeda que sobe e cai em arco, repetindo a cada `ciclo` quadros."""
    g = c.grupo(nome, pivo=p0, pai=grupo_pai)
    c.peca(g, c.esfera(p0, raio, linha, segs=6, aneis=4, escala=(1, 1, 1)), 0.0, luz=luz)
    tx, ty = [], []
    for q in range(0, LOOP + 1, 3):
        t = ((q + off) % ciclo) / float(ciclo)
        tx.append((q, dx * t))
        ty.append((q, alto * 4 * t * (1 - t)))
    c.chaves_multi(g, {("pos", "x"): tx, ("pos", "y"): ty}, interp="LINEAR")
    return g


def construir(c):
    rnd = random.Random(21)
    # ================================================== sala: parede, piso de mármore
    g = "sala"
    c.grupo(g)
    wx, wy, ww, wh = 3.25, 1.75, 0.8, 1.0
    parede_furo(c, g, -4.2, 4.2, 0.0, 3.9, ZP - 0.05, (wx, wy, ww, wh), "parede")
    c.peca(g, c.caixa((0, -0.05, 0.3), (8.8, 0.1, 3.8), "marmore_b"), 0, plano=True)
    quad = []
    for i in range(-9, 9):
        for j in range(-4, 4):
            if (i + j) % 2 == 0:
                x0, z0 = i * 0.5, j * 0.5 + 0.1
                quad.append([(x0, 0.002, z0 + 0.5), (x0 + 0.5, 0.002, z0 + 0.5), (x0 + 0.5, 0.002, z0), (x0, 0.002, z0)])
    c.peca(g, c.poligonos(quad, "marmore_p"), 0)
    # lambri de madeira e ornamentos dourados
    c.peca(g, c.caixa((0, 0.36, ZP + 0.015), (8.8, 0.72, 0.05), "madeira"), 0, plano=True)
    c.peca(g, c.caixa((0, 0.74, ZP + 0.04), (8.8, 0.06, 0.08), "ouro"), 0.007, plano=True)
    c.peca(g, c.caixa((0, 0.06, ZP + 0.04), (8.8, 0.12, 0.08), "ouro_esc"), 0.006, plano=True)
    for i in range(-8, 9):
        x = i * 0.55
        c.peca(g, c.tinta([(x, 0.16, ZP + 0.045), (x, 0.68, ZP + 0.045)], 0.012, linha="preto"), 0)
        c.peca(g, c.tinta([(x, 0.8, ZP + 0.002), (x, 3.0, ZP + 0.002)], 0.05, linha="listra"), 0)
    for i in range(-8, 9):
        x = i * 0.55 + 0.275
        for j in range(3):
            y = 1.0 + j * 0.62
            c.peca(g, c.tinta([(x - 0.06, y, ZP + 0.004), (x, y + 0.08, ZP + 0.004), (x + 0.06, y, ZP + 0.004), (x, y - 0.08, ZP + 0.004)],
                              0.012, linha="ouro", afasta=0.0, fechado=True), 0)
    # tapete vermelho
    c.peca(g, c.caixa((0.0, 0.012, 0.95), (2.0, 0.024, 2.6), "veludo"), 0.006, plano=True)
    c.peca(g, c.tinta([(-0.9, 0.027, -0.3), (0.9, 0.027, -0.3), (0.9, 0.027, 2.1), (-0.9, 0.027, 2.1)], 0.03, normal=(0, 1, 0), linha="ouro",
                      fechado=True, afasta=0.0), 0)

    # ================================================== janela gradeada com céu (3 períodos)
    zc = ZP - 0.12
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        gg = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(gg, c.caixa((wx, wy, zc - 0.05), (ww + 0.4, wh + 0.4, 0.04), ceu), 0, luz=True)
        for k, (dx, h, w) in enumerate([(-0.28, 0.45, 0.22), (-0.02, 0.62, 0.22), (0.26, 0.38, 0.22)]):
            c.peca(gg, c.caixa((wx + dx, wy - wh / 2 + h / 2, zc - 0.02), (w, h, 0.03), "predio"), 0, luz=True)
    c.peca("ceu_dia", c.cilindro((wx + 0.2, wy + 0.3, zc - 0.03), 0.01, 0.1, "amarelo", eixo="z", segs=12), 0, luz=True)
    c.peca("ceu_tarde", c.cilindro((wx - 0.1, wy - 0.1, zc - 0.03), 0.01, 0.13, "amarelo", eixo="z", segs=12), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((wx - 0.15, wy + 0.3, zc - 0.03), 0.01, 0.1, "lua", eixo="z", segs=12), 0, luz=True)
    for k, (dx, dy) in enumerate([(0.1, 0.35), (-0.25, 0.1), (0.3, 0.0), (-0.1, 0.42)]):
        pisca_estrela(c, f"jest{k}", (wx + dx, wy + dy, zc - 0.015), 0.03, "lua", ciclos=[2, 3, 1, 2][k], fase=k * 0.2, periodo="noite")
    nuvem_deriva(c, "nuvem_j", 0, wy + 0.3, zc - 0.03, 0.18, "luz", 0.3, largura=1.2, periodo="dia")
    gg = c.grupo("jan_acesas", periodo="noite")
    c.peca(gg, c.juntar_obs([c.caixa((wx + dx, wy - wh / 2 + 0.15 + k * 0.14, zc), (0.04, 0.05, 0.01), "luz")
                             for k, dx in enumerate((-0.28, -0.02, 0.26))]), 0, luz=True)
    c.piscar(gg, [(0, 100), (112, LOOP)])
    barras = [c.caixa((wx - 0.3 + k * 0.2, wy, ZP + 0.04), (0.035, wh + 0.1, 0.035), "ouro") for k in range(4)]
    barras += [c.caixa((wx, wy - wh / 2 - 0.04, ZP + 0.05), (ww + 0.2, 0.08, 0.1), "ouro_esc"),
               c.caixa((wx, wy + wh / 2 + 0.04, ZP + 0.05), (ww + 0.2, 0.08, 0.1), "ouro_esc"),
               c.caixa((wx - ww / 2 - 0.04, wy, ZP + 0.05), (0.08, wh, 0.1), "ouro_esc"),
               c.caixa((wx + ww / 2 + 0.04, wy, ZP + 0.05), (0.08, wh, 0.1), "ouro_esc")]
    c.peca(g, c.juntar_obs(barras), 0.007, plano=True)
    c.ancora("parede", (wx, 0.95, ZP + 0.08), 0.5) if False else None

    # ================================================== porta do cofre (centro)
    vx, vy, vr = 0.0, 1.4, 1.0
    c.peca(g, c.caixa((vx, vy, ZP + 0.05), (2.5, 2.5, 0.1), "aco_esc"), 0.012, plano=True)
    c.peca(g, c.cilindro((vx, vy, ZP + 0.1), 0.1, vr + 0.1, "aco_esc", eixo="z", segs=32), 0.012)
    c.peca(g, c.cilindro((vx, vy, ZP + 0.2), 0.08, vr, "aco", eixo="z", segs=32), 0.012)
    c.peca(g, c.toro((vx, vy, ZP + 0.3), vr * 0.82, 0.04, "aco_esc", segs=32, segs_tubo=4, rot=(90, 0, 0)), 0.006)
    c.peca(g, c.toro((vx, vy, ZP + 0.3), vr * 0.45, 0.03, "ouro", segs=24, segs_tubo=4, rot=(90, 0, 0)), 0.005)
    parafusos = [c.esfera((vx + math.cos(a) * vr * 0.92, vy + math.sin(a) * vr * 0.92, ZP + 0.3), 0.055, "aco_esc", segs=5, aneis=3)
                 for a in [2 * math.pi * k / 14 for k in range(14)]]
    c.peca(g, c.juntar_obs(parafusos), 0.004)
    for sg in (-1, 1):
        c.peca(g, c.caixa((vx + 1.12, vy + sg * 0.6, ZP + 0.22), (0.16, 0.28, 0.14), "aco_esc"), 0.008, plano=True)
    gg = c.grupo("roda_cofre", pivo=(vx, vy, ZP + 0.4))
    c.peca(gg, c.cilindro((vx, vy, ZP + 0.34), 0.12, 0.12, "ouro", eixo="z", segs=12), 0.007)
    raios = [c.caixa((vx + math.sin(math.radians(a)) * 0.2, vy + math.cos(math.radians(a)) * 0.2, ZP + 0.4), (0.07, 0.4, 0.05), "ouro_esc",
                     rot=(0, 0, -a)) for a in (0, 120, 240)]
    c.peca(gg, c.juntar_obs(raios), 0.006)
    c.peca(gg, c.juntar_obs([c.esfera((vx + math.sin(math.radians(a)) * 0.42, vy + math.cos(math.radians(a)) * 0.42, ZP + 0.4), 0.07, "ouro",
                                      segs=6, aneis=4) for a in (0, 120, 240)]), 0.006)
    c.girar(gg, "z", -1)
    # mostrador numérico
    c.peca(g, c.cilindro((vx - 0.62, vy + 0.4, ZP + 0.3), 0.04, 0.16, "aco_esc", eixo="z", segs=16), 0.007)
    for k in range(12):
        a = math.radians(k * 30)
        c.peca(g, c.tinta([(vx - 0.62 + 0.11 * math.sin(a), vy + 0.4 + 0.11 * math.cos(a), ZP + 0.345),
                           (vx - 0.62 + 0.14 * math.sin(a), vy + 0.4 + 0.14 * math.cos(a), ZP + 0.345)], 0.012, linha="branco", afasta=0.0), 0)
    gg = c.grupo("mostrador_agulha", pivo=(vx - 0.62, vy + 0.4, ZP + 0.35))
    c.peca(gg, c.caixa((vx - 0.62, vy + 0.4 + 0.05, ZP + 0.35), (0.02, 0.11, 0.01), "ouro"), 0)
    c.chaves(gg, "rot", "z", [(0, 0), (40, 90), (90, -120), (140, 200), (200, -60), (LOOP, 0)])
    c.ancora("porta", (vx, vy, ZP + 0.4), 0.45) if False else c.ancora("porta", (vx + 0.0, vy + 0.0, ZP + 0.45), 0.45)

    # ================================================== moedas (esquerda): montanha de ouro + pulos + queda (evento)
    px_, pz_ = -2.35, -0.75
    g = c.grupo("pilha")
    c.peca(g, c.cilindro((px_, 0.0, pz_), 0.75, 1.0, "ouro", r_topo=0.12, segs=10), 0.012)
    moedas = []
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.0, 0.85)
        h = 0.75 * (1 - rr / 1.0) + 0.04
        moedas.append(c.cilindro((px_ + rr * math.cos(a), h, pz_ + rr * math.sin(a)), 0.03, 0.09, "ouro_esc" if k % 3 == 0 else "ouro", segs=7,
                                 eixo=(rnd.uniform(-0.6, 0.6), 1, rnd.uniform(-0.6, 0.6))))
    c.peca(g, c.juntar_obs(moedas), 0.0)
    c.peca(g, c.juntar_obs([c.cilindro((px_ + rnd.uniform(-1.3, 1.3), 0.0, pz_ + rnd.uniform(0.5, 1.1)), 0.025, 0.08, "ouro", segs=7,
                                       eixo=(rnd.uniform(-0.5, 0.5), 1, rnd.uniform(-0.5, 0.5))) for _ in range(8)]), 0.0)
    for k, (ang, ciclo, alto) in enumerate(((0.3, 60, 0.35), (2.2, 80, 0.3), (4.0, 120, 0.4))):
        arco_ciclo(c, f"moeda_pula{k}", (px_ + 0.25 * math.cos(ang), 0.55, pz_ + 0.25 * math.sin(ang)), 0.0, alto, ciclo, k * 17, "ouro",
                   raio=0.05)
    for k, off in enumerate((130, 205)):
        brilho_estrela(c, f"pilha_brilho{k}", (px_ - 0.2 + 0.4 * k, 0.9, pz_ + 0.35), 0.16, "luz", off, dur=20, rot=90)
    # moeda caindo do teto e espirrando (evento)
    gg = c.grupo("moeda_queda", pivo=(px_ + 0.05, 0.8, pz_ + 0.25))
    c.peca(gg, c.cilindro((px_ + 0.05, 0.8, pz_ + 0.25), 0.03, 0.09, "ouro", segs=10, eixo=(0, 0, 1)), 0.005)
    c.chaves_multi(gg, {("pos", "y"): [(0, 1.8), (100, 1.8), (118, 0.0), (119, 1.8), (LOOP, 1.8)],
                        ("rot", "y"): [(0, 0), (100, 0), (118, 540), (LOOP, 540)],
                        ("vis", "xyz"): [(0, 0), (100, 1), (118, 1), (119, 0), (LOOP, 0)]}, interp="LINEAR")
    for j, (dx, dz) in enumerate(((0.35, 0.05), (-0.35, 0.1), (0.1, 0.4), (-0.1, -0.3))):
        gg = c.grupo(f"respingo{j}", pivo=(px_ + 0.05, 0.8, pz_ + 0.25))
        c.peca(gg, c.cilindro((px_ + 0.05, 0.8, pz_ + 0.25), 0.02, 0.05, "ouro", segs=6), 0.0)
        c.chaves_multi(gg, {("pos", "x"): [(0, 0), (118, 0), (134, dx), (LOOP, dx)], ("pos", "z"): [(0, 0), (118, 0), (134, dz), (LOOP, dz)],
                            ("pos", "y"): [(0, 0), (118, 0), (126, 0.45), (134, 0.0), (LOOP, 0.0)],
                            ("esc", "xyz"): [(0, 0.01), (118, 0.01), (119, 1), (134, 1), (135, 0.01), (LOOP, 0.01)]}, interp="LINEAR")
    # segunda queda no fim do loop
    gg = c.grupo("moeda_queda2", pivo=(px_ - 0.5, 0.7, pz_ + 0.5))
    c.peca(gg, c.cilindro((px_ - 0.5, 0.7, pz_ + 0.5), 0.03, 0.09, "ouro", segs=10, eixo=(0, 0, 1)), 0.005)
    c.chaves_multi(gg, {("pos", "y"): [(0, 2.0), (210, 2.0), (226, 0.0), (227, 2.0), (LOOP, 2.0)],
                        ("rot", "y"): [(0, 0), (210, 0), (226, 540), (LOOP, 540)],
                        ("vis", "xyz"): [(0, 0), (210, 1), (226, 1), (227, 0), (LOOP, 0)]}, interp="LINEAR")
    c.ancora("chao_e", (-2.9, 0.0, 0.7), 0.85)

    # ================================================== chafariz de ouro (direita) com pato dourado
    fx, fz = 2.45, -0.6
    g = c.grupo("chafariz")
    c.peca(g, c.cilindro((fx, 0.0, fz), 0.22, 0.6, "ouro_esc", r_topo=0.55, segs=14), 0.012)
    c.peca(g, c.toro((fx, 0.22, fz), 0.56, 0.04, "ouro", segs=14, segs_tubo=4), 0.006)
    c.peca(g, c.cilindro((fx, 0.2, fz), 0.55, 0.07, "ouro_esc", r_topo=0.05, segs=8), 0.008)
    c.peca(g, c.cilindro((fx, 0.65, fz), 0.1, 0.32, "ouro_esc", r_topo=0.32, segs=12), 0.008)
    c.peca(g, c.toro((fx, 0.75, fz), 0.32, 0.03, "ouro", segs=12, segs_tubo=4), 0.005)
    pato = [c.esfera((fx, 0.98, fz), 0.12, "ouro", segs=8, aneis=6, escala=(1.2, 0.9, 1)),
            c.esfera((fx + 0.1, 1.1, fz), 0.07, "ouro", segs=7, aneis=5),
            c.caixa((fx + 0.17, 1.09, fz), (0.07, 0.025, 0.05), "ouro_esc"),
            c.extrudar([(0, 0), (0.08, 0.07), (0.1, 0)], 0.02, "ouro", origem=(fx - 0.15, 1.0, fz))]
    c.peca(g, c.juntar_obs(pato), 0.008)
    for k in range(4):
        arco_ciclo(c, f"jato{k}", (fx + 0.0, 0.98 - 0.1, fz), 0.32 * (1 if k % 2 else -1), 0.22, 60, k * 15, "luz", raio=0.03, luz=True)
    for k in range(3):
        arco_ciclo(c, f"jato_z{k}", (fx, 0.72, fz), 0.0, 0.15, 48, k * 16, "luz", raio=0.025, luz=True)
    c.ancora("chao_d", (3.0, 0.0, 0.8), 0.85)

    # ================================================== diamante no pedestal
    dx_, dz_ = -1.2, -0.95
    g = c.grupo("pedestal")
    c.peca(g, c.cilindro((dx_, 0.0, dz_), 0.12, 0.28, "marmore_b", r_topo=0.28, segs=10), 0.01)
    c.peca(g, c.cilindro((dx_, 0.12, dz_), 0.48, 0.16, "marmore_b", r_topo=0.12, segs=10), 0.01)
    c.peca(g, c.cilindro((dx_, 0.6, dz_), 0.07, 0.24, "ouro", r_topo=0.22, segs=10), 0.008)
    gg = c.grupo("diamante", pivo=(dx_, 0.9, dz_))
    c.peca(gg, c.cilindro((dx_, 0.88, dz_), 0.14, 0.16, "diamante", r_topo=0.06, segs=6), 0.0, luz=True)
    c.peca(gg, c.cilindro((dx_, 0.74, dz_), 0.14, 0.0, "diamante", r_topo=0.16, segs=6) if False else
           c.cilindro((dx_, 0.7, dz_), 0.18, 0.0001 + 0.0, "diamante", r_topo=0.16, segs=6), 0.0, luz=True)
    c.peca(gg, c.cilindro((dx_, 0.7, dz_), 0.18, 0.16, "diamante_b", r_topo=0.0, segs=6) if False else
           c.extrudar([(0, 0)], 0.0, "diamante") if False else c.cilindro((dx_, 0.72, dz_), 0.16, 0.16, "diamante_b", r_topo=0.0, segs=6), 0.0, luz=True)
    c.peca(gg, c.cilindro((dx_, 0.88, dz_), 0.0, 0.0, "diamante", segs=3) if False else c.esfera((dx_, 0.88, dz_), 0.02, "diamante_b", segs=4, aneis=3), 0, luz=True)
    c.girar(gg, "y", 1)
    for k, (ddx, ddy, off) in enumerate(((-0.12, 0.2, 20), (0.15, 0.1, 90), (0.0, 0.3, 160))):
        brilho_estrela(c, f"diamante_brilho{k}", (dx_ + ddx, 0.9 + ddy, dz_ + 0.1), 0.14, "diamante_b", off, dur=20, rot=90)
    c.ancora("mesa", (dx_, 0.62, dz_), 0.4)

    # ================================================== lustre de cristal
    lx, ly, lz = -1.05, 2.3, -1.0
    gg = c.grupo("lustre", pivo=(lx, 2.9, lz))
    c.peca(gg, c.tubo([(lx, 2.9, lz), (lx, ly + 0.05, lz)], 0.012, segs=4, linhas="ouro"), 0.0)
    c.peca(gg, c.toro((lx, ly - 0.1, lz), 0.32, 0.025, "ouro", segs=16, segs_tubo=4), 0.005)
    c.peca(gg, c.toro((lx, ly - 0.3, lz), 0.2, 0.02, "ouro", segs=12, segs_tubo=4), 0.004)
    c.peca(gg, c.cilindro((lx, ly - 0.45, lz), 0.4, 0.04, "ouro", r_topo=0.01, segs=6), 0.004)
    cris = [c.cilindro((lx + 0.32 * math.cos(a), ly - 0.35, lz + 0.32 * math.sin(a)), 0.25, 0.035, "diamante_b", r_topo=0.0, segs=4,
                       eixo=(0, -1, 0)) for a in [2 * math.pi * k / 8 for k in range(8)]]
    c.peca(gg, c.juntar_obs(cris), 0.0, luz=True)
    c.peca(gg, c.juntar_obs([c.esfera((lx + 0.32 * math.cos(a), ly - 0.0, lz + 0.32 * math.sin(a)), 0.045, "luz", segs=5, aneis=3)
                             for a in [2 * math.pi * (k + 0.5) / 6 for k in range(6)]]), 0.0, luz=True)
    c.oscilar(gg, "rot", "z", 4, ciclos=1)
    for k, (ddx, off) in enumerate(((-0.3, 40), (0.3, 170))):
        brilho_estrela(c, f"lustre_brilho{k}", (lx + ddx, ly - 0.2, lz + 0.35), 0.12, "diamante_b", off, dur=20, rot=90)

    # ================================================== quadros, pilhas de notas, cofrinhos de parede
    g = "decor"
    c.grupo(g)
    for qx, qy, cor_fundo in ((-1.75, 1.8, "azul"), (1.75, 1.8, "listra")):
        c.peca(g, c.caixa((qx, qy, ZP + 0.04), (0.62, 0.78, 0.08), "ouro"), 0.01, plano=True)
        c.peca(g, c.caixa((qx, qy, ZP + 0.085), (0.5, 0.66, 0.01), cor_fundo), 0, plano=True)
    # retrato do pato de cartola (direita)
    qx, qy = 1.75, 1.8
    c.peca(g, c.esfera((qx, qy - 0.08, ZP + 0.1), 0.15, "branco", segs=8, aneis=6, escala=(1, 1.1, 0.2)), 0.004)
    c.peca(g, c.esfera((qx, qy - 0.3, ZP + 0.1), 0.2, "azul", segs=8, aneis=4, escala=(1.2, 0.6, 0.2)), 0.0)
    c.peca(g, c.caixa((qx + 0.1, qy - 0.12, ZP + 0.12), (0.12, 0.04, 0.02), "amarelo"), 0.003)
    c.peca(g, c.cilindro((qx, qy + 0.1, ZP + 0.1), 0.2, 0.1, "preto", segs=8, eixo="y"), 0.0)
    c.peca(g, c.cilindro((qx, qy + 0.08, ZP + 0.1), 0.03, 0.17, "preto", segs=8), 0.0)
    c.peca(g, c.esfera((qx - 0.05, qy - 0.05, ZP + 0.12), 0.012, "preto", segs=4, aneis=3), 0)
    c.peca(g, c.toro((qx + 0.05, qy - 0.04, ZP + 0.12), 0.035, 0.007, "ouro", segs=10, segs_tubo=3, rot=(90, 0, 0)), 0)
    # quadro de moedas (esquerda)
    qx = -1.75
    for k in range(3):
        c.peca(g, c.cilindro((qx - 0.1 + k * 0.1, qy - 0.1 + 0.12 * (k % 2) + 0.05, ZP + 0.1), 0.015, 0.075, "ouro", eixo="z", segs=10), 0.004)
    c.peca(g, c.tinta([(qx - 0.18, qy - 0.28, ZP + 0.1), (qx - 0.05, qy - 0.2, ZP + 0.1), (qx + 0.05, qy - 0.24, ZP + 0.1), (qx + 0.18, qy - 0.1, ZP + 0.1)],
                      0.025, linha="nota", afasta=0.0), 0)
    c.ancora("parede", (0.0, 2.62, ZP + 0.07), 0.5) if False else c.ancora("parede", (1.75, 2.45, ZP + 0.07), 0.45)
    # pilhas de notas
    for k, (x, z, n) in enumerate(((1.35, -0.7, 4), (1.7, -0.45, 3), (1.05, -0.95, 3))):
        stack = []
        for j in range(n):
            stack.append(c.caixa((x, 0.06 + j * 0.12, z), (0.28, 0.1, 0.17), "nota" if j % 2 else "nota2", rot=(0, 7 * j - 8, 0)))
        c.peca(g, c.juntar_obs(stack), 0.006, plano=True)
        c.peca(g, c.juntar_obs([c.caixa((x, 0.06 + j * 0.12, z), (0.06, 0.105, 0.175), "branco", rot=(0, 7 * j - 8, 0)) for j in range(n)]), 0.0)
    # cofrinhos de parede (esquerda do cofre)
    for r in range(3):
        for k in range(3):
            xx, yy = -3.35 + k * 0.38, 0.95 + r * 0.4
            c.peca(g, c.caixa((xx, yy, ZP + 0.04), (0.34, 0.36, 0.06), "aco"), 0.006, plano=True)
            c.peca(g, c.cilindro((xx, yy, ZP + 0.07), 0.02, 0.055, "aco_esc", eixo="z", segs=8), 0.003)
            c.peca(g, c.tinta([(xx + 0.08, yy + 0.1, ZP + 0.075), (xx + 0.08, yy - 0.1, ZP + 0.075)], 0.014, linha="ouro", afasta=0.0), 0)
    # notas caindo do teto (confete de dinheiro)
    for k, (x, z, off, ciclo) in enumerate(((0.9, -0.5, 0, 120), (-0.6, -0.7, 50, 80), (1.8, 0.2, 20, 120))):
        gg = c.grupo(f"nota_cai{k}", pivo=(x, 2.4, z))
        c.peca(gg, c.caixa((x, 2.4, z), (0.14, 0.006, 0.08), "nota"), 0.003)
        tx, ty, rr = [], [], []
        for q in range(0, LOOP + 1, 4):
            t = ((q + off) % ciclo) / float(ciclo)
            ty.append((q, -2.2 * t)); tx.append((q, 0.25 * math.sin(t * 2 * math.pi))); rr.append((q, 360 * t))
        c.chaves_multi(gg, {("pos", "y"): ty, ("pos", "x"): tx, ("rot", "y"): rr, ("rot", "z"): [(q, 25 * math.sin(math.radians(v * 2)))
                                                                                             for q, v in rr]}, interp="LINEAR")
    # cartola num pedestal pequeno (esquerda do tapete, frente)
    c.peca(g, c.cilindro((-1.55, 0.0, 0.9), 0.3, 0.1, "marmore_b", r_topo=0.07, segs=8), 0.008)
    c.peca(g, c.cilindro((-1.55, 0.3, 0.9), 0.02, 0.17, "preto", segs=10), 0.005)
    c.peca(g, c.cilindro((-1.55, 0.32, 0.9), 0.17, 0.1, "preto", segs=10), 0.006)
    c.peca(g, c.cilindro((-1.55, 0.34, 0.9), 0.02, 0.105, "ouro", segs=10), 0)
    c.ancora("teto", (0.0, 2.78, ZP + 0.3), 3.4)


def main():
    a = args_padrao("lazer_pato_ricaco")
    c = CenaLeve("lazer_pato_ricaco", PALETA)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
