#!/usr/bin/env python3
"""Lazer do Dragão Negro: FORTALEZA DE OBSIDIANA NA TEMPESTADE.

Muralha negra com detalhes dourados e portão de brasão de dragão (as folhas se abrem sozinhas, evento), torres com
janelas vermelhas piscando, céu de tempestade com nuvens andando, dois relâmpagos em momentos diferentes (eventos,
com brasão e olhos reagindo), um dragão-silhueta que cruza o céu (evento), chuva em duas camadas, poças com
ondulações, braseiros de fogo com brasas, tochas na muralha, estandartes negros com brasão, correntes com lanternas
balançando, corvo que vira a cabeça, olhos vermelhos no escuro, bandeiras nas torres, cristais de obsidiana,
cerca de lanças, estante de armas, mesa de guerra.

  /tmp/bvenv/bin/python tools/cenarios/lazer_dragao_negro.py -o /tmp/cenarios/lazer_dragao_negro.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
import _dragao_comum as dc  # noqa: E402

PALETA = {
    "obsid": tons("4E4A6A", 0.26, 0.46, 0.38),
    "obsid_esc": tons("2F2C45", 0.26, 0.46, 0.30),
    "ouro": tons("F0B232", 0.20, 0.38, 0.38),
    "vermelho": tons("B8282C", 0.20, 0.38, 0.25),
    "tapete": tons("8E1E28", 0.20, 0.38, 0.15),
    "madeira": tons("8A5A38", 0.22, 0.40, 0.18),
    "ferro": tons("4A4D5C", 0.20, 0.38, 0.35),
    "piso": tons("4C4A66", 0.18, 0.34, 0.25),
    "piso2": tons("3C3A54", 0.18, 0.34, 0.20),
    "poca": tons("27365A", 0.18, 0.34, 0.35),
    "corvo": tons("1B1A24", 0.20, 0.36, 0.30),
    "bandeira": tons("1C1A24", 0.20, 0.38, 0.20),
    "monte": tons("232842", 0.18, 0.32, 0.0),
    "castelo_d": tons("2A2F4C", 0.18, 0.32, 0.0),
    "nuvem_t": tons("2B3248", 0.18, 0.32, 0.12),
    "nuvem_t2": tons("424B67", 0.18, 0.32, 0.12),
    "ceu_dia": plano("5C6884"),
    "ceu_tarde": plano("8E3E40"),
    "ceu_noite": plano("0B0E1E"),
    "chama_ext": plano("FF6A1F"),
    "chama_int": plano("FFD36A"),
    "chuva_luz": plano("A9BEDD"),
    "raio_luz": plano("F2F0FF"),
    "raio_az": plano("9ED0FF"),
    "olho_luz": plano("FF2A2A"),
    "janela_luz": plano("FF5A32"),
    "vao_luz": plano("6E1018"),
}

ZW = -2.35   # face frontal da muralha


def construir(c: Cena):
    rnd = random.Random(33)
    c.grupo("fundo")
    c.grupo("chao_g")
    # ------------------------------------------------ céu, montanhas, castelos distantes
    dc.ceus(c, {"dia": "ceu_dia", "tarde": "ceu_tarde", "noite": "ceu_noite"})
    dc.estrelas(c, "estrela", "noite", 3, "raio_luz", -3.5, 3.5, 3.0, 4.2, -7.3, seed=9, tam=0.04)
    mont = [[(x - 2.2, 0.0, -6.9), (x + 2.2, 0.0, -6.9), (x + 0.3, h, -6.9), (x - 0.8, h * 0.75, -6.9)]
            for x, h in ((-6.5, 1.5), (-3.6, 2.1), (-1.2, 1.3), (1.8, 1.8), (4.2, 2.3), (6.8, 1.5), (9.0, 2.0))]
    c.peca("fundo", c.poligonos(mont, "monte"), 0, plano=True)
    cst = []
    for x, h, w in ((-4.6, 2.0, 0.5), (-3.8, 1.5, 0.4), (4.0, 2.2, 0.5), (4.9, 1.6, 0.4), (-0.4, 2.5, 0.6), (0.5, 2.0, 0.5)):
        cst.append(c.caixa((x, h / 2, -6.0), (w, h, w), "castelo_d"))
        cst.append(c.cilindro((x, h, -6.0), 0.8, w * 0.7, "castelo_d", r_topo=0.0, segs=4))
    cst.append(c.caixa((0.0, 0.8, -6.0), (2.6, 1.6, 0.5), "castelo_d"))
    c.peca("fundo", c.juntar_obs(cst), 0, plano=True)
    gj = c.grupo("castelo_janelas", periodo="noite")
    for x, y in ((-0.4, 1.8), (0.5, 1.5), (-4.6, 1.3), (4.0, 1.5), (4.9, 1.0), (0.0, 1.1), (-0.8, 1.1), (0.8, 1.1)):
        c.peca(gj, c.caixa((x, y, -5.74), (0.08, 0.16, 0.02), "janela_luz"), 0, luz=True)

    # nuvens de tempestade (andam devagar)
    for k, (x, y, e, lin) in enumerate(((-2.8, 3.3, 1.8, "nuvem_t"), (1.6, 3.7, 2.2, "nuvem_t2"), (4.2, 3.1, 1.6, "nuvem_t"), (-5.0, 3.6, 1.7, "nuvem_t2"), (0.2, 2.9, 1.3, "nuvem_t"))):
        g = c.grupo(f"nuvem{k}", pivo=(x, y, -6.5))
        bolas = [c.esfera((x + dx * e, y + dy * e, -6.5 - 0.05 * k), r * e, lin, segs=8, aneis=5, escala=(1, 0.55, 0.2))
                 for dx, dy, r in ((0, 0, 0.42), (0.45, 0.04, 0.34), (-0.45, 0.02, 0.34), (0.15, 0.14, 0.34))]
        c.peca(g, c.juntar_obs(bolas), 0, plano=True)
        c.oscilar(g, "pos", "x", 0.9 + 0.3 * k, ciclos=1, fase=k * 0.27)

    # relâmpagos (dois eventos em momentos diferentes) + clarão do céu
    def raio(nome, x, quadros):
        g = c.grupo(nome)
        c.peca(g, c.caixa((0, 3.0, -6.8), (30, 6.2, 0.02), "raio_az"), 0, luz=True)
        pts = [(x, 4.3), (x - 0.35, 3.5), (x + 0.1, 3.2), (x - 0.5, 2.3), (x - 0.05, 2.0), (x - 0.75, 0.9)]
        lado = []
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            lado.append([(x0 - 0.07, y0, -6.78), (x0 + 0.07, y0, -6.78), (x1 + 0.03, y1, -6.78), (x1 - 0.03, y1, -6.78)])
        c.peca(g, c.poligonos(lado, "raio_luz"), 0, luz=True)
        c.piscar(g, quadros)
    raio("raio_a", -1.9, [(58, 60), (63, 66)])
    raio("raio_b", 2.3, [(168, 170), (173, 176), (180, 181)])

    # dragão-silhueta cruzando o céu (evento) com asas batendo
    dx0, dy0, dz = 0.0, 0.0, -6.6
    g = c.grupo("dragao_voa", pivo=(dx0, dy0, dz))
    c.peca(g, c.esfera((0, 3.4, dz), 0.30, "corvo", segs=8, aneis=5, escala=(1.6, 0.6, 0.6)), 0)
    c.peca(g, c.tubo([(0.4, 3.4, dz), (0.7, 3.35, dz), (1.0, 3.45, dz), (1.3, 3.4, dz)], [0.12, 0.08, 0.05, 0.01], segs=5,
                     linhas="corvo"), 0)
    c.peca(g, c.cilindro((-0.38, 3.45, dz), 0.30, 0.09, "corvo", r_topo=0.03, segs=5, eixo=(-1, 0.4, 0)), 0)
    c.peca(g, c.extrudar([(-0.55, 3.55), (-0.62, 3.7), (-0.7, 3.56)], 0.02, "corvo"), 0)
    ga = c.grupo("dragao_voa_asas", pivo=(0, 3.45, dz), pai="dragao_voa")
    for s in (-1, 1):
        c.peca(ga, c.extrudar([(0.05 * s, 3.45), (0.8 * s, 3.95), (1.5 * s, 3.6), (1.1 * s, 3.45), (0.9 * s, 3.55), (0.6 * s, 3.4),
                               (0.3 * s, 3.4)], 0.02, "corvo", origem=(0, 0, dz)), 0)
    c.oscilar(ga, "esc", "y", 0.55, ciclos=8)
    tx = [(0, -9.0)] + [(q, lerp(-8.0, 8.0, (q - 8) / 112)) for q in range(8, 121, 8)] + [(LOOP, -9.0)]
    ty = [(0, 0.0)] + [(q, 0.12 * math.sin((q - 8) / 112 * 5 * math.pi)) for q in range(8, 121, 8)] + [(LOOP, 0.0)]
    c.chaves_multi(g, {("pos", "x"): tx, ("pos", "y"): ty}, interp="LINEAR")

    # ------------------------------------------------ chão molhado, tapete, poças
    c.peca("chao_g", c.caixa((0, -0.5, -3), (28, 1.0, 10.2), "piso"), 0, plano=True)
    for k in range(-14, 15):
        c.peca("chao_g", c.tinta([(k * 0.5, 0.005, -2.3), (k * 0.5, 0.005, 2.2)], 0.012, normal=(0, 1, 0)), 0)
    for z in (-2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0):
        c.peca("chao_g", c.tinta([(-7, 0.005, z), (7, 0.005, z)], 0.012, normal=(0, 1, 0)), 0)
    for k in range(10):  # lajes mais escuras salpicadas
        x, z = rnd.choice((-1, 1)) * rnd.uniform(0.9, 4.0), rnd.uniform(-2.0, 1.8)
        c.peca("chao_g", c.caixa((x, 0.004, z), (0.5, 0.008, 0.5), "piso2"), 0, plano=True)
    c.peca("chao_g", c.caixa((0, 0.012, -0.1), (1.1, 0.024, 4.7), "tapete"), 0, plano=True)
    for sx in (-0.52, 0.52):
        c.peca("chao_g", c.caixa((sx, 0.014, -0.1), (0.05, 0.026, 4.7), "ouro"), 0, plano=True)
    for z in [-2.0 + 0.55 * i for i in range(8)]:
        c.peca("chao_g", c.tinta([(-0.26, 0.027, z), (0, 0.027, z + 0.18), (0.26, 0.027, z), (0, 0.027, z - 0.18)], 0.018,
                                 normal=(0, 1, 0), linha="ouro", fechado=True), 0)
    for k in range(18):  # reflexos molhados
        x, z = rnd.uniform(-4, 4), rnd.uniform(-2.1, 1.9)
        if abs(x) < 0.6:
            continue
        c.peca("chao_g", c.tinta([(x, 0.008, z), (x + rnd.uniform(0.15, 0.4), 0.008, z)], 0.012, normal=(0, 1, 0), linha="chuva_luz"),
               0, luz=True)
    for k, (x, z, r) in enumerate(((-1.9, 0.7, 0.42), (1.85, 0.5, 0.36), (-2.9, -0.5, 0.5), (2.8, -0.6, 0.4))):
        c.peca("chao_g", c.cilindro((x, 0.0, z), 0.012, r, "poca", segs=14), 0, plano=True)
        if k < 3:
            g = c.grupo(f"ondas{k}", pivo=(x, 0.02, z))
            c.peca(g, c.toro((x, 0.02, z), r * 0.8, 0.012, "chuva_luz", segs=14, segs_tubo=3), 0, luz=True)
            n = 4 + k
            seg = LOOP // n
            tr = []
            for i in range(n):
                tr += [(i * seg, 0.12), (i * seg + seg - 2, 1.0)]
            tr.append((LOOP, 0.12))
            c.chaves(g, "esc", "xyz", tr, interp="LINEAR")

    # ------------------------------------------------ muralha, torres, casa do portão
    WH, GH = 1.15, 1.75     # altura da muralha e da casa do portão
    c.peca("fundo", c.caixa((0, WH / 2, -2.55), (9.6, WH, 0.4), "obsid"), 0.008, plano=True)
    c.peca("fundo", c.caixa((0, GH / 2, -2.72), (2.7, GH, 0.7), "obsid"), 0.009, plano=True)  # casa do portão
    c.peca("fundo", c.caixa((0, 0.05, ZW + 0.04), (9.6, 0.10, 0.10), "obsid_esc"), 0.005, plano=True)
    for x0, x1 in ((-4.8, -0.62), (0.62, 4.8)):
        c.peca("fundo", c.caixa(((x0 + x1) / 2, WH - 0.05, ZW + 0.03), (x1 - x0, 0.07, 0.10), "ouro"), 0.005, plano=True)
    c.peca("fundo", c.caixa((0, GH - 0.06, -2.34), (2.74, 0.07, 0.07), "ouro"), 0.005, plano=True)
    for k in range(-11, 12):  # ameias da muralha
        x = k * 0.42
        if abs(x) > 1.5 and abs(x) < 4.6:
            c.peca("fundo", c.caixa((x, WH + 0.13, -2.55), (0.24, 0.26, 0.36), "obsid"), 0.006, plano=True)
    for k in range(-3, 4):    # ameias da casa do portão
        c.peca("fundo", c.caixa((k * 0.40, GH + 0.14, -2.45), (0.24, 0.28, 0.36), "obsid"), 0.006, plano=True)
    for row in range(4):  # blocos (tinta)
        y = 0.3 + row * 0.33
        c.peca("fundo", c.tinta([(-4.8, y, ZW + 0.003), (-1.4, y, ZW + 0.003)], 0.011), 0)
        c.peca("fundo", c.tinta([(1.4, y, ZW + 0.003), (4.8, y, ZW + 0.003)], 0.011), 0)
        for x in range(-12, 13, 1):
            xx = x * 0.4 + (0.2 if row % 2 else 0)
            if 1.4 < abs(xx) < 4.8:
                c.peca("fundo", c.tinta([(xx, y - 0.33, ZW + 0.003), (xx, y, ZW + 0.003)], 0.010), 0)
    for row in range(5):  # blocos da casa do portão
        y = 0.3 + row * 0.38
        if y > 1.7:
            continue
        c.peca("fundo", c.tinta([(-1.3, y, -2.372), (-0.62, y, -2.372)], 0.011), 0)
        c.peca("fundo", c.tinta([(0.62, y, -2.372), (1.3, y, -2.372)], 0.011), 0)
    # torres laterais com janelas
    for sx in (-1, 1):
        tx = sx * 3.05
        c.peca("fundo", c.cilindro((tx, 0.0, -2.9), 1.55, 0.62, "obsid", r_topo=0.60, segs=10), 0.010)
        c.peca("fundo", c.cilindro((tx, 1.55, -2.9), 0.15, 0.72, "obsid_esc", r_topo=0.78, segs=10), 0.008)
        c.peca("fundo", c.cilindro((tx, 1.70, -2.9), 0.04, 0.78, "ouro", segs=10), 0.005)
        for a in range(8):
            ang = a * math.pi / 4
            c.peca("fundo", c.caixa((tx + 0.70 * math.cos(ang), 1.86, -2.9 + 0.70 * math.sin(ang)), (0.22, 0.2, 0.22), "obsid",
                                    rot=(0, -math.degrees(ang), 0)), 0.005, plano=True)
        c.peca("fundo", c.cilindro((tx, 0.0, -2.9), 0.10, 0.70, "obsid_esc", segs=10), 0.006)
        c.peca("fundo", c.cilindro((tx, 1.05, -2.9), 0.05, 0.64, "ouro", segs=10), 0.004)
    for k, sx in enumerate((-1, 1)):  # janelas das torres (piscam)
        g = c.grupo(f"janelas_torre{k}")
        for y in (0.45, 0.80, 1.25):
            for da in (-0.45, 0.0, 0.45):
                tx = sx * 3.05
                a = math.pi / 2 + da
                px, pz = tx + 0.62 * math.cos(a), -2.9 + 0.62 * math.sin(a)
                c.peca(g, c.caixa((px, y, pz + 0.005), (0.055, 0.20, 0.02), "janela_luz"), 0, luz=True)
        c.piscar(g, [(0, 70 + 40 * k), (76 + 40 * k, 190 - 20 * k), (200 - 20 * k, LOOP)])
    for k, sx in enumerate((-1, 1)):  # bandeira no alto de cada torre
        tx = sx * 3.05
        c.peca("fundo", c.cilindro((tx, 1.9, -2.9), 0.75, 0.018, "ferro", segs=5), 0.004)
        g = c.grupo(f"bandeira_torre{k}", pivo=(tx, 2.55, -2.9))
        fl = c.folha(lambda s, t, tx=tx, sx=sx: (tx + sx * (0.03 + s * 0.5), 2.6 - t * 0.2 + 0.03 * math.sin(s * 9 + t * 2) * s,
                                                 -2.9 + 0.05 * math.sin(s * 8)), 6, 2, "vermelho")
        c.peca(g, c.solidify(fl, 0.01), 0.005)
        c.oscilar_multi(g, [("rot", "y", 10, 3, k * 0.5)])

    # ------------------------------------------------ portão com brasão de dragão
    AY = 0.85   # início do arco
    c.peca("fundo", c.caixa((0, AY / 2, ZW + 0.004), (0.96, AY, 0.01), "vao_luz"), 0, luz=True)
    c.peca("fundo", c.cilindro((0, AY, ZW + 0.004), 0.01, 0.48, "vao_luz", segs=14, eixo="z"), 0, luz=True)
    for sx in (-1, 1):
        c.peca("fundo", c.caixa((sx * 0.56, AY / 2, ZW + 0.02), (0.10, AY, 0.08), "obsid_esc"), 0.005, plano=True)
    c.peca("fundo", c.toro((0, AY, ZW + 0.065), 0.52, 0.035, "ouro", segs=14, segs_tubo=4, rot=(90, 0, 0)), 0.005)
    for sx in (-1, 1):
        c.peca("fundo", c.caixa((0.52 * sx, AY / 2, ZW + 0.065), (0.07, AY, 0.07), "ouro"), 0.005, plano=True)
    c.peca("fundo", c.caixa((0, 0.02, ZW + 0.065), (1.1, 0.04, 0.12), "ouro"), 0.004, plano=True)
    for sx, nome in ((-1, "porta_e"), (1, "porta_d")):
        g = c.grupo(nome, pivo=(sx * 0.47, 0.5, ZW + 0.04))
        cx = sx * 0.235
        c.peca(g, c.caixa((cx, AY / 2, ZW + 0.04), (0.47, AY, 0.05), "madeira"), 0.006, plano=True)
        for y in (0.2, 0.5, 0.8):
            c.peca(g, c.caixa((cx, y, ZW + 0.075), (0.47, 0.05, 0.02), "ouro"), 0)
        for y in (0.35, 0.65):
            for xx in (cx - 0.12, cx + 0.12):
                c.peca(g, c.esfera((xx, y, ZW + 0.09), 0.02, "ferro", segs=6, aneis=4), 0)
        c.peca(g, c.cilindro((sx * 0.12, 0.45, ZW + 0.085), 0.02, 0.045, "ouro", segs=8, eixo="z"), 0.003)
        c.chaves(g, "rot", "y", [(0, 0), (60, 0), (95, -sx * 40), (140, -sx * 40), (175, 0), (LOOP, 0)])
    # brasão: placa dourada + cabeça de dragão negra com olhos vermelhos
    by = 1.58
    c.peca("fundo", c.cilindro((0, by, ZW - 0.02), 0.05, 0.27, "ouro", segs=8, eixo="z"), 0.006)
    cab = [(0, -0.20), (0.10, -0.11), (0.16, 0.0), (0.10, 0.08), (0.0, 0.11), (-0.10, 0.08), (-0.16, 0.0), (-0.10, -0.11)]
    c.peca("fundo", c.extrudar([(a, b + by) for a, b in cab], 0.04, "obsid_esc", origem=(0, 0, ZW + 0.03)), 0.004)
    for s in (-1, 1):
        c.peca("fundo", c.extrudar([(0.10 * s, by + 0.05), (0.28 * s, by + 0.25), (0.18 * s, by + 0.02)], 0.03, "ouro",
                                   origem=(0, 0, ZW + 0.06)), 0.003)
    g = c.grupo("brasao_olhos", pivo=(0, by, ZW + 0.09))
    for s in (-1, 1):
        c.peca(g, c.extrudar([(0.03 * s, by + 0.03), (0.11 * s, by + 0.06), (0.09 * s, by + 0.015)], 0.01, "olho_luz",
                             origem=(0, 0, ZW + 0.09)), 0, luz=True)
    c.chaves(g, "esc", "xyz", [(0, 1), (56, 1), (60, 1.5), (68, 1.0), (166, 1), (170, 1.5), (178, 1.0), (LOOP, 1)], interp="LINEAR")
    # tochas ao lado do portão
    for k, sx in enumerate((-1, 1)):
        x = sx * 0.88
        c.peca("fundo", c.cilindro((x, 0.95, ZW + 0.03), 0.10, 0.04, "ferro", r_topo=0.07, segs=8), 0.005)
        c.peca("fundo", c.cilindro((x, 0.85, ZW + 0.03), 0.10, 0.015, "ferro", segs=5), 0.003)
        dc.chama(c, f"tocha_m{k}", x, 1.06, ZW + 0.03, "chama_ext", "chama_int", alt=0.20, r=0.06, fase=k * 0.4)
    # estandartes negros com brasão dourado
    def brasao(g, cx, cy, zf):
        c.peca(g, c.cilindro((cx, cy, zf), 0.015, 0.08, "ouro", segs=8, eixo="z"), 0)
        c.peca(g, c.esfera((cx, cy, zf + 0.012), 0.022, "olho_luz", segs=6, aneis=4, escala=(1.6, 0.6, 0.3)), 0, luz=True)
    dc.bandeira(c, "estandarte_e", -1.65, WH - 0.12, ZW + 0.12, 0.32, 0.62, "bandeira", "ouro", brasao, fase=0.0)
    dc.bandeira(c, "estandarte_d", 1.65, WH - 0.12, ZW + 0.12, 0.32, 0.62, "bandeira", "ouro", brasao, fase=0.5, dir_=-1)
    # escudo e espadas cruzadas (esquerda)
    c.peca("fundo", c.cilindro((-2.2, 0.8, ZW), 0.05, 0.18, "ferro", segs=10, eixo="z"), 0.006)
    c.peca("fundo", c.cilindro((-2.2, 0.8, ZW + 0.05), 0.02, 0.13, "vermelho", segs=10, eixo="z"), 0.003)
    c.peca("fundo", c.esfera((-2.2, 0.8, ZW + 0.08), 0.04, "ouro", segs=8, aneis=5), 0.004)
    for s in (-1, 1):
        c.peca("fundo", c.caixa((-2.2, 0.8, ZW + 0.1), (0.05, 0.56, 0.02), "ferro", rot=(0, 0, 38 * s)), 0.004)
        c.peca("fundo", c.caixa((-2.2 - 0.16 * s, 0.62, ZW + 0.1), (0.13, 0.03, 0.03), "ouro", rot=(0, 0, 38 * s)), 0.003)
    # gancho para decoração (direita)
    c.peca("fundo", c.cilindro((2.1, 0.9, ZW), 0.05, 0.05, "ouro", segs=8, eixo="z"), 0.004)
    # corvo na ameia da casa do portão
    c.peca("fundo", c.esfera((1.12, GH + 0.37, -2.45), 0.075, "corvo", segs=8, aneis=5, escala=(1.0, 0.85, 1.5)), 0.005)
    c.peca("fundo", c.extrudar([(0, 0), (-0.04, -0.14), (0.04, -0.14)], 0.02, "corvo", origem=(1.12, GH + 0.34, -2.56), rot=(60, 0, 0)), 0.003)
    g = c.grupo("corvo_cabeca", pivo=(1.12, GH + 0.43, -2.40))
    c.peca(g, c.esfera((1.12, GH + 0.46, -2.39), 0.045, "corvo", segs=8, aneis=5), 0.004)
    c.peca(g, c.cilindro((1.12, GH + 0.46, -2.35), 0.07, 0.016, "ouro", r_topo=0.0, segs=4, eixo=(0, -0.1, 1)), 0.003)
    c.peca(g, c.esfera((1.10, GH + 0.48, -2.36), 0.009, "olho_luz", segs=4, aneis=3), 0, luz=True)
    c.chaves(g, "rot", "y", [(0, 0), (80, 0), (92, 70), (115, 70), (125, -30), (140, -30), (150, 0), (LOOP, 0)])

    # ------------------------------------------------ cerca de lanças e cristais de obsidiana
    for sx in (-1, 1):
        for k in range(8):
            x = sx * (1.75 + k * 0.30)
            c.peca("fundo", c.cilindro((x, 0.0, -1.85), 0.50, 0.02, "ferro", segs=4), 0.004)
            c.peca("fundo", c.cilindro((x, 0.50, -1.85), 0.16, 0.035, "ferro", r_topo=0.0, segs=4), 0.004)
        c.peca("fundo", c.caixa((sx * 3.0, 0.22, -1.85), (2.4, 0.04, 0.04), "ferro"), 0.004)
        c.peca("fundo", c.caixa((sx * 3.0, 0.42, -1.85), (2.4, 0.04, 0.04), "ferro"), 0.004)
    for sx, x in ((-1, -4.1), (1, 4.2)):
        for dx, dz, h, r, inc in ((0, 0, 1.3, 0.14, (0, 0, 4 * sx)), (0.3, 0.1, 0.8, 0.10, (5, 0, -12)),
                                  (-0.3, 0.0, 0.6, 0.09, (-4, 0, 16))):
            dc.cristal(c, "fundo", x + dx, 0.0, -1.2 + dz, h, r, "obsid", incl=inc)

    # ------------------------------------------------ braseiros com fogo e brasas
    for k, sx in enumerate((-1, 1)):
        x, z = sx * 1.30, -1.0
        for a in range(3):
            ang = a * 2.094 + 0.5
            c.peca("fundo", c.cilindro((x + 0.14 * math.cos(ang), 0.0, z + 0.14 * math.sin(ang)), 0.46, 0.022, "ferro", segs=5,
                                       r_topo=0.016, eixo=(-0.10 * math.cos(ang), 1, -0.10 * math.sin(ang))), 0.004)
        c.peca("fundo", c.cilindro((x, 0.44, z), 0.14, 0.12, "ferro", r_topo=0.20, segs=10), 0.008)
        c.peca("fundo", c.toro((x, 0.58, z), 0.20, 0.025, "ouro", segs=10, segs_tubo=4), 0.005)
        c.peca("fundo", c.cilindro((x, 0.55, z), 0.03, 0.18, "vermelho", segs=10), 0)
        dc.chama(c, f"braseiro{k}", x, 0.58, z, "chama_ext", "chama_int", alt=0.42, r=0.15, fase=0.2 * k)
        gg = f"braseiro{k}"
        for dx, dz, hh in ((0.09, 0.03, 0.30), (-0.08, -0.04, 0.26)):
            c.peca(gg, c.cilindro((x + dx, 0.58, z + dz), hh, 0.075, "chama_ext", r_topo=0.004, segs=6,
                                  eixo=(dx * 1.5, 1, dz)), 0, luz=True)
        dc.brasas(c, f"brasa{k}_", 2, x - 0.1, x + 0.1, 0.75, 1.3, z - 0.1, z + 0.1, "chama_ext", seed=60 + k, tam=0.025,
                  lin2="chama_int")

    # ------------------------------------------------ correntes com lanternas (balançam)
    for k, sx in enumerate((-1, 1)):
        x = sx * 2.45
        c.peca("fundo", c.caixa((x, 1.16, ZW + 0.10), (0.06, 0.06, 0.24), "ferro"), 0.004)
        g = c.grupo(f"corrente{k}", pivo=(x, 1.14, ZW + 0.20))
        for j in range(4):
            c.peca(g, c.toro((x, 1.08 - j * 0.09, ZW + 0.20), 0.034, 0.010, "ferro", segs=6, segs_tubo=3,
                             rot=(90, 0, 0) if j % 2 else (90, 90, 0)), 0)
        c.peca(g, c.cilindro((x, 0.70, ZW + 0.20), 0.05, 0.09, "ferro", r_topo=0.05, segs=6), 0.005)
        c.peca(g, c.esfera((x, 0.62, ZW + 0.20), 0.07, "chama_ext", segs=8, aneis=5, escala=(1, 1.3, 1)), 0, luz=True)
        c.peca(g, c.cilindro((x, 0.50, ZW + 0.20), 0.04, 0.09, "ferro", segs=6), 0.005)
        c.oscilar(g, "rot", "z", 5.0, ciclos=1, fase=k * 0.5)
    # mastros de ferro com corrente de bandeirolas (varal do "teto")
    for sx in (-1, 1):
        c.peca("fundo", c.cilindro((sx * 1.85, 0.0, -2.0), 2.72, 0.03, "ferro", segs=6), 0.006)
        c.peca("fundo", c.cilindro((sx * 1.85, 2.70, -2.0), 0.22, 0.05, "ferro", r_topo=0.0, segs=6), 0.005)
        c.peca("fundo", c.esfera((sx * 1.85, 2.5, -2.0), 0.05, "ouro", segs=8, aneis=5), 0.004)
    c.peca("fundo", c.tubo([(-1.85, 2.5, -2.0), (-1.0, 2.40, -2.0), (0.0, 2.36, -2.0), (1.0, 2.40, -2.0), (1.85, 2.5, -2.0)],
                           0.012, segs=5, linhas="ferro"), 0.004)
    for k in range(7):
        x = -1.5 + k * 0.5
        yy = 2.46 - 0.10 * math.sin((x + 1.85) / 3.7 * math.pi)
        c.peca("fundo", c.poligonos([[(x - 0.08, yy, -1.98), (x + 0.08, yy, -1.98), (x, yy - 0.2, -1.98)]],
                                    "vermelho" if k % 2 else "ouro"), 0, plano=True)

    # ------------------------------------------------ mesa de guerra e estante de armas
    mx, mz = -2.05, -0.75
    c.peca("fundo", c.caixa((mx, 0.40, mz), (0.80, 0.05, 0.50), "madeira"), 0.007, plano=True)
    for dx in (-0.34, 0.34):
        for dz in (-0.2, 0.2):
            c.peca("fundo", c.caixa((mx + dx, 0.19, mz + dz), (0.06, 0.38, 0.06), "madeira"), 0.005)
    c.peca("fundo", c.caixa((mx, 0.427, mz), (0.70, 0.004, 0.42), "ouro"), 0)
    c.peca("fundo", c.tinta([(mx - 0.30, 0.431, mz + 0.12), (mx - 0.1, 0.431, mz - 0.08), (mx + 0.1, 0.431, mz + 0.05),
                             (mx + 0.28, 0.431, mz - 0.12)], 0.012, normal=(0, 1, 0), linha="vermelho"), 0)
    for dx, dz, lin in ((-0.15, 0.1, "obsid"), (0.18, -0.05, "vermelho"), (0.05, 0.14, "obsid")):
        c.peca("fundo", c.cilindro((mx + dx, 0.43, mz + dz), 0.09, 0.025, lin, r_topo=0.015, segs=6), 0.004)
    c.peca("fundo", c.cilindro((mx + 0.30, 0.43, mz + 0.18), 0.12, 0.03, "ouro", segs=8), 0.004)
    dc.chama(c, "vela_mesa", mx + 0.30, 0.55, mz + 0.18, "chama_ext", "chama_int", alt=0.07, r=0.018, fase=0.7)
    rx, rz = 2.15, -1.0
    c.peca("fundo", c.caixa((rx, 0.05, rz), (0.8, 0.08, 0.22), "madeira"), 0.006, plano=True)
    c.peca("fundo", c.caixa((rx, 0.62, rz - 0.05), (0.80, 0.05, 0.05), "madeira"), 0.004)
    for dx in (-0.36, 0.36):
        c.peca("fundo", c.caixa((rx + dx, 0.33, rz - 0.05), (0.05, 0.62, 0.05), "madeira"), 0.004)
    for k in range(4):
        x = rx - 0.27 + k * 0.18
        c.peca("fundo", c.cilindro((x, 0.06, rz + 0.04 * (k % 2)), 0.95, 0.012, "madeira", segs=4, eixo=(0.12 * (k - 1.5), 1, 0)), 0)
        c.peca("fundo", c.cilindro((x + 0.12 * (k - 1.5) * 0.95, 1.01, rz + 0.04 * (k % 2)), 0.16, 0.03, "ferro", r_topo=0.0,
                                   segs=4, eixo=(0.12 * (k - 1.5), 1, 0)), 0.003)
    c.peca("fundo", c.cilindro((rx + 0.5, 0.28, rz + 0.25), 0.05, 0.22, "obsid_esc", segs=10, eixo="z"), 0.006)
    c.peca("fundo", c.cilindro((rx + 0.5, 0.28, rz + 0.30), 0.02, 0.17, "ouro", segs=10, eixo="z"), 0.003)

    # barris com aro de ouro (cantos)
    for x, z in ((-3.9, -0.9), (-3.55, -1.25), (3.8, -1.0)):
        c.peca("fundo", c.cilindro((x, 0.0, z), 0.34, 0.14, "madeira", r_topo=0.14, segs=8), 0.006)
        for y in (0.07, 0.27):
            c.peca("fundo", c.cilindro((x, y, z), 0.03, 0.15, "ouro", segs=8), 0.003)
    # ------------------------------------------------ chuva (duas camadas) e olhos no escuro
    dc.chuva(c, "chuva_fundo", None, 34, -5.0, 5.0, -2.2, -0.9, 0.0, 3.6, "chuva_luz", k=16, seed=2)
    dc.chuva(c, "chuva_perto", None, 12, -3.4, 3.4, 0.2, 1.9, 0.0, 3.0, "chuva_luz", k=12, seed=4, comp=0.28)
    for k, pares in enumerate((((-3.9, 0.35, -1.3), (-4.5, 0.25, -0.2)), ((4.3, 0.3, -1.0), (3.6, 0.45, 0.2)))):
        g = c.grupo(f"olhos{k}", pivo=pares[0], periodo="noite")
        for (x, y, z) in pares:
            for dx in (-0.06, 0.06):
                c.peca(g, c.extrudar([(dx - 0.03, 0), (dx + 0.03, 0.012), (dx - 0.01, 0.03)], 0.01, "olho_luz",
                                     origem=(x, y, z)), 0, luz=True)
        c.piscar(g, [(0, 50 + 40 * k), (56 + 40 * k, 160 + 20 * k), (166 + 20 * k, LOOP)])

    # ------------------------------------------------ âncoras
    c.ancora("parede", (2.1, 0.9, ZW + 0.05), 0.5)
    c.ancora("teto", (0.0, 2.68, -2.0), 1.3)
    c.ancora("chao_e", (-1.85, 0.0, 0.05), 0.85)
    c.ancora("chao_d", (1.85, 0.0, 0.05), 0.85)
    c.ancora("mesa", (mx, 0.43, mz), 0.45)
    c.ancora("porta", (0.0, 1.66, ZW + 0.12), 0.45)


def main():
    a = args_padrao("lazer_dragao_negro")
    c = Cena("lazer_dragao_negro", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
