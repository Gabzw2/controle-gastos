#!/usr/bin/env python3
"""Lazer do PATO JASON (moletom verde + máscara de hóquei): acampamento no lago, terror leve.

Cabana de toras (a janela acende e apaga, evento), fogueira crepitando com faíscas, barraca com lanterna, canoa presa
ao píer, placa de acampamento torta e rangendo, lua cheia com morcegos cruzando e brilho na água, névoa rolando sobre
o lago, árvores secas balançando com coruja virando a cabeça (evento), machado no toco, lanterna caída piscando,
vaga-lumes, chaminé soltando fumaça, anéis na água. Dia: manhã cinzenta e enevoada; tarde: crepúsculo roxo.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pato_jason.py -o /tmp/cenarios/lazer_pato_jason.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, args_padrao, lerp, plano, tons  # noqa: E402
from _pato_comum import (CenaLeve, cair, estrela, estrelas_piscando, exportar, ligado_menos, nuvem_deriva,  # noqa: E402
                              pisca_estrela, pulso, subir)

PALETA = {
    "grama": tons("34523C", 0.2, 0.38, 0.10),
    "terra": tons("65503C", 0.2, 0.36, 0.08),
    "madeira": tons("86593A", 0.2, 0.36, 0.15),
    "madeira_esc": tons("523524", 0.2, 0.36, 0.1),
    "telhado": tons("5E3E46", 0.2, 0.36, 0.15),
    "pedra": tons("7F8A96", 0.2, 0.36, 0.3),
    "agua": tons("2F5D7E", 0.16, 0.3, 0.25),
    "luar": plano("DDE8FF"),
    "nevoa": tons("9FB6BE", 0.1, 0.2, 0.0),
    "ceu_dia": plano("AABFB8"),
    "ceu_tarde": plano("7A4C86"),
    "ceu_tarde2": plano("E8905C"),
    "ceu_noite": plano("0F1638"),
    "lua": plano("F7F1D2"),
    "lua_cr": plano("DCD5AF"),
    "fogo": plano("FF8A2A"),
    "fogo2": plano("FFD24A"),
    "luz_am": plano("FFD06A"),
    "barraca": tons("D08038", 0.2, 0.36, 0.25),
    "pinheiro": tons("1F3D37", 0.2, 0.36, 0.1),
    "arvore_seca": tons("55443B", 0.2, 0.36, 0.1),
    "coruja": tons("A07E52", 0.2, 0.36, 0.25),
    "morcego": tons("2E2640", 0.2, 0.36, 0.2),
    "canoa": tons("3E8496", 0.2, 0.36, 0.25),
    "vermelho": tons("C03640", 0.2, 0.36, 0.25),
    "branco": tons("F2EFE6", 0.1, 0.22, 0.0),
    "vagalume": plano("C8FF6A"),
    "metal": tons("96A2AE", 0.2, 0.36, 0.4),
    "nuvem": plano("8A9C9A"),
}

ZS = -1.9  # beira do lago


def construir(c):
    rnd = random.Random(3)
    # ================================================== céu e astros
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 5.0, -9.0), (40, 14, 0.2), ceu), 0, luz=True)
    c.peca("ceu_tarde", c.caixa((0, 1.3, -8.85), (40, 2.2, 0.2), "ceu_tarde2"), 0, luz=True)
    c.peca("ceu_tarde", c.caixa((0, 2.3, -8.8), (40, 0.8, 0.2), "ceu_tarde2"), 0, luz=True)
    c.peca("ceu_tarde", c.cilindro((-1.6, 1.1, -8.7), 0.1, 0.9, "fogo", eixo="z", segs=24), 0, luz=True)
    # lua cheia com crateras
    c.peca("ceu_noite", c.cilindro((1.3, 3.1, -8.5), 0.1, 0.95, "lua", eixo="z", segs=28), 0, luz=True)
    for dx, dy, r in ((-0.25, 0.2, 0.2), (0.3, -0.1, 0.15), (0.1, 0.45, 0.1), (-0.35, -0.3, 0.12)):
        c.peca("ceu_noite", c.cilindro((1.3 + dx, 3.1 + dy, -8.4), 0.1, r, "lua_cr", eixo="z", segs=10), 0, luz=True)
    pts = [(rnd.uniform(-9, 9), rnd.uniform(1.2, 6.5)) for _ in range(30)]
    estrelas_piscando(c, "est", pts, -8.6, "lua", s=0.07, periodo="noite", grupos=3)
    for k, (y, esc, fase, per) in enumerate([(3.8, 1.2, 0.1, "dia"), (2.9, 1.5, 0.6, "dia"), (4.2, 1.0, 0.3, "tarde"),
                                             (3.4, 1.2, 0.2, "noite")]):
        nuvem_deriva(c, f"nuvem_{per}{k}", 0, y, -8.2, esc, "nuvem", fase, largura=22, periodo=per)
    # morcegos cruzando a lua
    for k, (y, fase, esc) in enumerate([(3.3, 0.35, 1.0), (3.8, 0.65, 0.8)]):
        gb = c.grupo(f"morcego{k}", pivo=(0, y, -7.0), periodo="noite")
        c.peca(gb, c.esfera((0, y, -7.0), 0.08 * esc, "morcego", segs=6, aneis=4), 0, luz=False)
        for lado in (-1, 1):
            ga = c.grupo(f"morcego{k}_asa{lado}", pivo=(0, y, -7.0), pai=gb)
            pts_ = [(lado * 0.04, y + 0.03, -7.0), (lado * 0.38 * esc, y + 0.1 * esc, -7.0), (lado * 0.26 * esc, y - 0.02, -7.0),
                    (lado * 0.18 * esc, y - 0.1 * esc, -7.0), (lado * 0.08, y - 0.04, -7.0)]
            c.peca(ga, c.poligonos([pts_ if lado > 0 else pts_[::-1]], "morcego"), 0)
            c.oscilar(ga, "rot", "z", 30 * lado, ciclos=12, fase=k * 0.1)
        xa = lerp(-10, 10, fase)
        q0 = int(round(LOOP * (1 - fase)))
        c.chaves_multi(gb, {("pos", "x"): [(0, xa), (q0 - 1, 10), (q0, -10), (LOOP, xa)],
                            ("pos", "y"): [(0, 0), (60, 0.35), (120, 0), (180, 0.35), (LOOP, 0)]}, interp="LINEAR")

    # ================================================== margem oposta: colinas e pinheiros
    g = c.grupo("margem")
    for z, base, alt, fase, col in ((-7.0, 0.0, 1.0, 1.0, "pinheiro"), (-5.0, -0.1, 0.7, 2.5, "pinheiro")):
        pts = [(-12, base - 0.4), (12, base - 0.4)]
        for i in range(24, -1, -1):
            x = lerp(-12, 12, i / 24)
            pts.append((x, base + alt * (0.55 + 0.45 * math.sin(fase + x * 0.5)) + 0.2 * math.sin(fase * 2 + x * 1.4)))
        c.peca(g, c.extrudar(pts, 0.4, col, origem=(0, 0, z)), 0.0, plano=True)
    cones = []
    for i in range(22):
        x = rnd.uniform(-10, 10)
        z = rnd.choice((-4.8, -6.6))
        h = rnd.uniform(0.9, 1.5)
        cones.append(c.cilindro((x, 0.1 if z < -6 else 0.0, z), h, 0.3, "pinheiro", r_topo=0.0, segs=5))
    c.peca(g, c.juntar_obs(cones), 0.0)

    # ================================================== lago
    g = c.grupo("lago")
    c.peca(g, c.caixa((0, -0.3, -4.9), (26, 0.4, 6.0), "agua"), 0, plano=True)
    c.peca(g, c.caixa((0, -0.15, ZS - 0.05), (26, 0.3, 0.2), "terra"), 0.0, plano=True)
    for j in range(2):
        gg = c.grupo(f"luar_agua{j}", pivo=(1.3, -0.09, -3.5), periodo="noite")
        for k in range(4):
            z = -2.2 - k * 0.55 - j * 0.28
            w = 0.5 - k * 0.05
            c.peca(gg, c.tinta([(1.3 - w, -0.09, z), (1.3 + w, -0.09, z)], 0.045, normal=(0, 1, 0), linha="luar", afasta=0.0), 0, luz=True)
        c.piscar(gg, ligado_menos([(j * 20 + 0, j * 20 + 20), (60 + j * 10, 80 + j * 10)]) if j else ligado_menos([(40, 50), (120, 135)]))
    for k, (x, z) in enumerate([(-1.5, -2.6), (2.8, -3.2), (-2.6, -3.8)]):
        gg = c.grupo(f"anel_agua{k}", pivo=(x, -0.08, z))
        c.peca(gg, c.toro((x, -0.075, z), 0.25, 0.012, "nevoa", segs=14, segs_tubo=3), 0)
        c.chaves(gg, "esc", "xyz", [(0, 0.2 + 0.2 * k), (80, 1.3), (81, 0.2), (160, 1.3), (161, 0.2), (240, 0.2 + 0.2 * k)]
                 if False else [(0, 0.2), (60 + k * 10, 1.3), (61 + k * 10, 0.2), (150 + k * 10, 1.3), (151 + k * 10, 0.2), (LOOP, 0.2)],
                 interp="LINEAR")
    # névoa
    for k, (x, z, y, fase, e) in enumerate([(-1.5, -2.8, 0.0, 0.0, 1.0), (2.2, -3.6, 0.02, 0.5, 1.2)]):
        gg = c.grupo(f"nevoa{k}", pivo=(x, y, z))
        bl = [c.esfera((x + dx * e, y + dy, z), r * e, "nevoa", segs=7, aneis=4, escala=(2.2, 0.28, 0.8))
              for dx, dy, r in ((0, 0, 0.32), (0.8, 0.02, 0.24))]
        c.peca(gg, c.juntar_obs(bl), 0)
        c.oscilar(gg, "pos", "x", 0.9, ciclos=1, fase=fase)

    # ================================================== chão do acampamento
    g = c.grupo("chao")
    c.peca(g, c.caixa((0, -0.05, 0.15), (9.0, 0.1, 4.1), "grama"), 0, plano=True)
    trilha = c.cilindro((0.0, 0.0, 0.2), 0.012, 1.7, "terra", segs=16)
    c.mover(trilha, escala=(0.85, 1, 0.6), pivo=(0, 0, 0.2))
    c.peca(g, trilha, 0.0)
    for k in range(14):
        x = rnd.uniform(-4, 4)
        z = rnd.uniform(-1.7, 2.0)
        c.peca(g, c.tinta([(x - 0.08, 0.002, z), (x, 0.002, z - 0.1), (x + 0.08, 0.002, z)], 0.02, normal=(0, 1, 0),
                          linha="pinheiro", afasta=0.0), 0)
    folhas = [c.esfera((rnd.uniform(-3.5, 3.5), 0.01, rnd.uniform(-1.4, 1.8)), 0.04, "madeira", segs=4, aneis=3, escala=(1.3, 0.2, 1))
              for _ in range(10)]
    c.peca(g, c.juntar_obs(folhas), 0)
    # pedras e touceiras
    ped = [c.esfera((rnd.choice((-1, 1)) * rnd.uniform(1.3, 4.0), 0.04, rnd.uniform(-1.5, 1.8)), rnd.uniform(0.06, 0.13), "pedra",
                    segs=5, aneis=3, escala=(1.2, 0.7, 1)) for _ in range(8)]
    c.peca(g, c.juntar_obs(ped), 0.006)


    # touceiras, pegadas molhadas, mochila, saco de dormir e caixa térmica
    tuf = []
    for k in range(26):
        x = rnd.uniform(-4.2, 4.2)
        z = rnd.uniform(-1.7, 2.1)
        if abs(x) < 0.9 and -0.6 < z < 1.0:
            continue
        for j in range(3):
            tuf.append(c.cilindro((x + 0.04 * j, 0.0, z), 0.16 + 0.05 * (j % 2), 0.03, "pinheiro", r_topo=0.0, segs=3,
                                  eixo=(0.15 * (j - 1), 1, 0.05)))
    c.peca(g, c.juntar_obs(tuf), 0.0)
    pegs = []
    for k in range(9):
        t = k / 8
        px = lerp(0.8, -0.9, t) + (0.07 if k % 2 else -0.07)
        pz = lerp(-1.85, -0.55, t) + 0.0
        e = c.cilindro((px, 0.004, pz), 0.004, 0.06, "madeira_esc", segs=6)
        c.mover(e, escala=(0.6, 1, 1.3), pivo=(px, 0, pz))
        pegs.append(e)
    c.peca(g, c.juntar_obs(pegs), 0.0)
    mx_, mz_ = 2.75, 0.2
    c.peca(g, c.caixa((mx_, 0.22, mz_), (0.32, 0.44, 0.2), "vermelho"), 0.008, plano=True)
    c.peca(g, c.caixa((mx_, 0.18, mz_ + 0.11), (0.24, 0.22, 0.04), "vermelho"), 0.005)
    c.peca(g, c.cilindro((2.1, 0.09, 0.55), 0.7, 0.09, "pinheiro", segs=7, eixo="x"), 0.008)
    c.peca(g, c.caixa((2.3, 0.1, 0.9), (0.4, 0.2, 0.25), "branco"), 0.008, plano=True)
    c.peca(g, c.caixa((2.3, 0.21, 0.9), (0.42, 0.04, 0.27), "canoa"), 0.005)

    # ================================================== cabana de toras (esquerda)
    cx_, cz_ = -2.75, -1.05
    g = c.grupo("cabana")
    c.peca(g, c.caixa((cx_, 0.62, cz_), (2.0, 1.24, 1.1), "madeira"), 0.01, plano=True)
    for k in range(9):
        y = 0.1 + k * 0.14
        c.peca(g, c.tinta([(cx_ - 1.0, y, cz_ + 0.551), (cx_ + 1.0, y, cz_ + 0.551)], 0.018, linha="madeira_esc", afasta=0.0), 0)
        c.peca(g, c.cilindro((cx_ - 1.03, y, cz_ - 0.45), 0.1, 0.075, "madeira", segs=5, eixo="z"), 0.0) if False else None
    for k in range(9):  # pontas das toras nos cantos
        y = 0.1 + k * 0.14
        for sx in (-1, 1):
            c.peca(g, c.cilindro((cx_ + sx * 1.01, y, cz_ + 0.55), 0.14, 0.055, "madeira_esc", segs=5, eixo="z") if False else
                   c.caixa((cx_ + sx * 1.0, y, cz_ + 0.55), (0.1, 0.1, 0.1), "madeira_esc"), 0.0)
    # telhado
    c.peca(g, c.caixa((cx_ - 0.5, 1.5, cz_), (1.25, 0.08, 1.35), "telhado", rot=(0, 0, 33)), 0.01, plano=True)
    c.peca(g, c.caixa((cx_ + 0.5, 1.5, cz_), (1.25, 0.08, 1.35), "telhado", rot=(0, 0, -33)), 0.01, plano=True)
    c.peca(g, c.extrudar([(-1.0, 1.24), (1.0, 1.24), (0.0, 1.86)], 1.0, "madeira", origem=(cx_, 0.0, cz_)), 0.0, plano=True) if False else None
    c.peca(g, c.poligonos([[(cx_ - 0.97, 1.24, cz_ + 0.6), (cx_ + 0.97, 1.24, cz_ + 0.6), (cx_, 1.82, cz_ + 0.6)]], "madeira"), 0.0)
    # porta e janela
    c.peca(g, c.caixa((cx_ + 0.55, 0.45, cz_ + 0.56), (0.42, 0.85, 0.05), "madeira_esc"), 0.008, plano=True)
    c.peca(g, c.esfera((cx_ + 0.7, 0.42, cz_ + 0.6), 0.025, "metal", segs=5, aneis=3), 0.003)
    c.ancora("porta", (cx_ + 0.55, 0.6, cz_ + 0.6), 0.4)
    c.peca(g, c.caixa((cx_ - 0.45, 0.72, cz_ + 0.56), (0.5, 0.42, 0.05), "madeira_esc"), 0.008, plano=True)
    gg = c.grupo("janela_luz", pivo=(cx_ - 0.45, 0.72, cz_ + 0.6))
    c.peca(gg, c.caixa((cx_ - 0.45, 0.72, cz_ + 0.587), (0.4, 0.32, 0.01), "luz_am"), 0, luz=True)
    c.piscar(gg, [(30, 120), (126, 132), (138, 170), (176, 178)])
    c.peca(g, c.caixa((cx_ - 0.45, 0.72, cz_ + 0.6), (0.4, 0.03, 0.01), "madeira_esc"), 0)
    c.peca(g, c.caixa((cx_ - 0.45, 0.72, cz_ + 0.6), (0.03, 0.32, 0.01), "madeira_esc"), 0)
    c.peca(g, c.caixa((cx_ - 0.45, 0.46, cz_ + 0.62), (0.6, 0.05, 0.12), "madeira_esc"), 0.005)
    # chaminé
    c.peca(g, c.caixa((cx_ + 0.65, 1.7, cz_ - 0.2), (0.28, 0.9, 0.28), "pedra"), 0.01, plano=True)
    for k in range(3):
        subir(c, f"fumaca_cab{k}", (cx_ + 0.65, 2.2, cz_ - 0.2), "nevoa", 0.1, 0.8, off=k * 80, sway=0.18, luz=False, segs=6, achatar=0.8)
    # degraus
    c.peca(g, c.caixa((cx_ + 0.55, 0.05, cz_ + 0.75), (0.6, 0.1, 0.25), "madeira_esc"), 0.006)
    c.ancora("parede", (cx_ - 0.1, 1.42, cz_ + 0.6), 0.5)
    # lampião na parede da cabana
    c.peca(g, c.caixa((cx_ + 0.95, 0.95, cz_ + 0.6), (0.1, 0.16, 0.1), "metal"), 0.005)
    gg = c.grupo("lampiao_luz", pivo=(cx_ + 0.95, 0.95, cz_ + 0.66))
    c.peca(gg, c.esfera((cx_ + 0.95, 0.95, cz_ + 0.66), 0.05, "luz_am", segs=6, aneis=4), 0, luz=True)
    c.piscar(gg, ligado_menos([(60, 64), (70, 72), (150, 160)]))

    # ================================================== fogueira
    fx, fz = -0.95, 1.15
    g = c.grupo("fogueira")
    for k in range(8):
        a = 2 * math.pi * k / 8
        c.peca(g, c.esfera((fx + 0.3 * math.cos(a), 0.05, fz + 0.3 * math.sin(a)), 0.075, "pedra", segs=5, aneis=3, escala=(1, 0.8, 1)), 0.005)
    for k in range(3):
        a = 60 * k
        c.peca(g, c.cilindro((fx, 0.06, fz), 0.5, 0.05, "madeira_esc", segs=5, eixo=(math.cos(math.radians(a)), 0.25, math.sin(math.radians(a)))), 0.005)
    # brilho no chão (pulsa)
    gg = c.grupo("brilho_fogo", pivo=(fx, 0.01, fz))
    c.peca(gg, c.cilindro((fx, 0.004, fz), 0.004, 0.7, "fogo2", segs=14), 0, luz=True)
    c.oscilar(gg, "esc", "xyz", 0.08, ciclos=6)
    for k, (dx, dz, h, per) in enumerate([(0.0, 0.0, 0.5, 16), (0.1, 0.05, 0.4, 24), (-0.1, -0.05, 0.36, 12)]):
        gg = c.grupo(f"chama{k}", pivo=(fx + dx, 0.08, fz + dz))
        pol = [(-0.12, 0.0), (0.12, 0.0), (0.14, h * 0.35), (0.04, h * 0.7), (0.0, h), (-0.04, h * 0.65), (-0.14, h * 0.35)]
        c.peca(gg, c.extrudar(pol, 0.04, "fogo" if k != 1 else "fogo2", origem=(fx + dx, 0.08, fz + dz)), 0, luz=True)
        c.oscilar_multi(gg, [("esc", "y", 0.18, 240 // per, k * 0.2), ("esc", "x", 0.1, 240 // per * 2 // 2, k * 0.4)])
    for k in range(4):
        subir(c, f"faisca{k}", (fx + 0.05 * (k - 1.5), 0.4, fz), "fogo2", 0.018, 1.0, off=k * 60, sway=0.15, luz=True, segs=4, ciclo=120)
    # bancos de tora
    c.peca(g, c.cilindro((fx - 0.75, 0.12, fz - 0.6), 0.9, 0.12, "madeira", segs=7, eixo=(1, 0, 0.35)), 0.008)
    # espetinho de marshmallow
    c.peca(g, c.tubo([(fx - 0.7, 0.55, fz + 0.45), (fx - 0.3, 0.27, fz + 0.1)], 0.008, segs=4, linhas="madeira"), 0.003)
    c.peca(g, c.esfera((fx - 0.28, 0.26, fz + 0.09), 0.04, "branco", segs=6, aneis=4), 0.004)
    c.ancora("chao_e", (-2.3, 0.0, 1.0), 0.85)

    # ================================================== barraca + lanterna (direita)
    tx, tz = 2.0, -0.6
    g = c.grupo("barraca")
    c.peca(g, c.extrudar([(-0.7, 0.0), (0.7, 0.0), (0.0, 0.95)], 1.2, "barraca", origem=(tx, 0.0, tz)), 0.012, plano=True)
    c.peca(g, c.poligonos([[(tx - 0.2, 0.0, tz + 0.601), (tx + 0.2, 0.0, tz + 0.601), (tx, 0.62, tz + 0.601)]], "madeira_esc"), 0.0)
    c.peca(g, c.cilindro((tx, 0.95, tz - 0.6), 1.2, 0.02, "madeira_esc", segs=4, eixo="z"), 0.0)
    for sx in (-1, 1):
        c.peca(g, c.tubo([(tx + sx * 0.35, 0.5, tz + 0.5), (tx + sx * 1.0, 0.05, tz + 0.95)], 0.006, segs=3, linhas="branco"), 0.0)
        c.peca(g, c.cilindro((tx + sx * 1.0, 0.0, tz + 0.95), 0.12, 0.02, "madeira", segs=4), 0.003)
    gg = c.grupo("aba_barraca", pivo=(tx, 0.62, tz + 0.605))
    c.peca(gg, c.poligonos([[(tx - 0.02, 0.0, tz + 0.606), (tx + 0.18, 0.0, tz + 0.606), (tx + 0.02, 0.6, tz + 0.606)]], "barraca"), 0.0)
    c.oscilar(gg, "rot", "y", 12, ciclos=2)
    # lanterna no poste
    lx, lz = 1.35, -0.1
    c.peca(g, c.cilindro((lx, 0.0, lz), 1.05, 0.025, "madeira_esc", segs=5), 0.005)
    c.peca(g, c.caixa((lx, 0.55, lz), (0.0, 0.0, 0.0), "preto"), 0) if False else None
    c.peca(g, c.tubo([(lx, 1.02, lz), (lx + 0.12, 1.05, lz), (lx + 0.12, 0.98, lz)], 0.01, segs=4, linhas="metal"), 0.003)
    gg = c.grupo("lanterna_poste", pivo=(lx + 0.12, 0.98, lz))
    c.peca(gg, c.cilindro((lx + 0.12, 0.8, lz), 0.18, 0.06, "metal", segs=6), 0.005)
    c.peca(gg, c.esfera((lx + 0.12, 0.89, lz), 0.05, "luz_am", segs=6, aneis=4), 0, luz=True)
    c.oscilar(gg, "rot", "z", 5, ciclos=1)
    gg = c.grupo("halo_lanterna", pivo=(lx + 0.12, 0.89, lz - 0.04))
    c.peca(gg, c.cilindro((lx + 0.12, 0.89, lz - 0.05), 0.01, 0.2, "luz_am", eixo="z", segs=12), 0, luz=True)
    c.piscar(gg, ligado_menos([(30, 36), (90, 92), (170, 180)]))
    # lanterna caída piscando
    gg = c.grupo("lanterna_caida", pivo=(0.95, 0.07, 0.65))
    c.peca(gg, c.cilindro((0.95, 0.07, 0.65), 0.18, 0.06, "metal", segs=6, eixo=(1, 0.1, 0.3)), 0.005)
    c.peca(g, c.cilindro((1.0, 0.0, 0.7), 0.01, 0.09, "luz_am", segs=8) if False else c.caixa((1.15, 0.01, 0.75), (0.4, 0.004, 0.25), "madeira_esc", rot=(0, 20, 0)), 0)
    gl = c.grupo("luz_lanterna_caida", pivo=(1.15, 0.09, 0.75))
    c.peca(gl, c.esfera((1.14, 0.1, 0.74), 0.05, "luz_am", segs=6, aneis=4), 0, luz=True)
    c.peca(gl, c.cilindro((1.14, 0.004, 0.74), 0.004, 0.32, "luz_am", segs=12), 0, luz=True)
    c.piscar(gl, ligado_menos([(20, 30), (50, 56), (60, 62), (110, 140), (180, 186), (200, 230)]))
    c.ancora("chao_d", (2.95, 0.0, 0.9), 0.85)

    # ================================================== placa torta + toco com machado + píer + canoa
    g = c.grupo("placa")
    sx_, sz_ = 0.95, -1.15
    c.peca(g, c.cilindro((sx_ - 0.3, 0.0, sz_), 1.3, 0.04, "madeira_esc", segs=5), 0.006)
    c.peca(g, c.cilindro((sx_ + 0.3, 0.0, sz_), 1.05, 0.04, "madeira_esc", segs=5, eixo=(0.04, 1, 0)), 0.006)
    gg = c.grupo("placa_tabua", pivo=(sx_, 1.15, sz_ + 0.05))
    c.peca(gg, c.caixa((sx_, 1.1, sz_ + 0.05), (0.9, 0.34, 0.05), "madeira", rot=(0, 0, -7)), 0.01, plano=True)
    c.peca(gg, c.tinta([(sx_ - 0.35, 1.12, sz_ + 0.08), (sx_ - 0.05, 1.1, sz_ + 0.08)], 0.04, linha="madeira_esc", afasta=0.0), 0)
    c.peca(gg, c.tinta([(sx_ - 0.35, 1.03, sz_ + 0.08), (sx_ + 0.3, 1.0, sz_ + 0.08)], 0.03, linha="madeira_esc", afasta=0.0), 0)
    c.peca(gg, c.extrudar([(-0.1, 0), (0.1, 0), (0.0, 0.14)], 0.01, "vermelho", origem=(sx_ + 0.25, 1.1, sz_ + 0.08), rot=(0, 0, -7)), 0)
    c.oscilar(gg, "rot", "z", 3.5, ciclos=2)
    # toco + machado
    stx, stz = -0.55, -1.0
    c.peca(g, c.cilindro((stx, 0.0, stz), 0.32, 0.2, "madeira", segs=8, r_topo=0.18), 0.01)
    c.peca(g, c.toro((stx, 0.321, stz), 0.1, 0.008, "madeira_esc", segs=10, segs_tubo=3), 0)
    c.peca(g, c.tubo([(stx + 0.05, 0.3, stz), (stx + 0.15, 0.62, stz + 0.02)], 0.018, segs=5, linhas="madeira_esc"), 0.004)
    c.peca(g, c.caixa((stx + 0.0, 0.28, stz), (0.16, 0.12, 0.03), "metal", rot=(0, 0, -20)), 0.005)
    c.ancora("mesa", (stx, 0.33, stz), 0.4)
    # píer
    px_ = 1.5
    g = c.grupo("pier")
    c.peca(g, c.caixa((px_, 0.0, -3.0), (0.8, 0.07, 2.4), "madeira"), 0.01, plano=True)
    for k in range(8):
        c.peca(g, c.tinta([(px_ - 0.4, 0.04, -1.9 - k * 0.3), (px_ + 0.4, 0.04, -1.9 - k * 0.3)], 0.012, normal=(0, 1, 0), afasta=0.0), 0)
    for z in (-2.0, -3.0, -4.1):
        for sx in (-1, 1):
            c.peca(g, c.cilindro((px_ + sx * 0.4, -0.4, z), 0.7 if z < -4 else 0.55, 0.035, "madeira_esc", segs=5), 0.005)
    gg = c.grupo("lanterna_pier", pivo=(px_ + 0.4, 0.6, -4.1))
    c.peca(gg, c.esfera((px_ + 0.4, 0.65, -4.1), 0.05, "luz_am", segs=6, aneis=4), 0, luz=True)
    c.peca(gg, c.cilindro((px_ + 0.4, 0.55, -4.1), 0.07, 0.04, "metal", segs=5), 0.003)
    # canoa amarrada ao lado do píer
    cbx, cbz = px_ - 0.95, -3.1
    gg = c.grupo("canoa", pivo=(cbx, -0.08, cbz))

    def casco(s, t):
        u = (s - 0.5) * 2
        w = 0.17 * (1 - u * u) ** 0.5 + 0.015
        th = math.pi * t
        y = -0.11 * math.sin(th) * (1 - 0.4 * u * u) + 0.08 * u * u + 0.05
        return (cbx + (-w * math.cos(th)), -0.04 + y, cbz + u * 0.75)
    hull = c.solidify(c.folha(casco, 10, 5, "canoa"), 0.025, offset=-1.0)
    c.peca(gg, hull, 0.01)
    c.peca(gg, c.tubo([(cbx, 0.0, cbz + 0.4), (cbx + 0.5, 0.2, cbz - 0.1)], 0.008, segs=4, linhas="madeira"), 0.003)
    c.oscilar_multi(gg, [("rot", "x", 3, 1, 0.0), ("rot", "z", 3, 2, 0.3)])

    # ================================================== árvore seca com coruja (direita) e outra à esquerda
    for k, (tx_, tz_, sg) in enumerate(((3.2, -1.2, -1), (-1.35, -1.55, 1))):
        gg = c.grupo(f"arvore_seca{k}", pivo=(tx_, 0.0, tz_))
        tr = c.tubo([(tx_, 0.0, tz_), (tx_ + 0.03 * sg, 0.8, tz_), (tx_ - 0.05 * sg, 1.5, tz_)], [0.14, 0.1, 0.06], segs=6, linhas="arvore_seca")
        c.peca(gg, tr, 0.01)
        ramos = []
        for j, (hy, dx, up) in enumerate(((1.2, 0.7, 0.35), (1.5, -0.6, 0.4), (1.8, 0.4, 0.3), (0.9, -0.5, 0.2), (2.05, -0.3, 0.25))):
            ramos.append(c.tubo([(tx_ - 0.04 * sg, hy, tz_), (tx_ + dx * 0.5 * sg, hy + up * 0.6, tz_ + 0.02 * j),
                                 (tx_ + dx * sg, hy + up, tz_ + 0.03 * j)], [0.04, 0.025, 0.008], segs=4, linhas="arvore_seca"))
            ramos.append(c.tubo([(tx_ + dx * 0.6 * sg, hy + up * 0.7, tz_), (tx_ + dx * 0.85 * sg, hy + up * 1.3, tz_)], 0.01, segs=3,
                                linhas="arvore_seca"))
        c.peca(gg, c.juntar_obs(ramos), 0.006)
        c.oscilar(gg, "rot", "z", 1.6, ciclos=1, fase=k * 0.3)
    # coruja no galho
    ox, oy, oz = 3.2 + 0.45, 1.53, -1.2
    c.peca("arvore_seca0", c.cilindro((ox - 0.25, oy - 0.02, oz), 0.5, 0.022, "arvore_seca", segs=4, eixo="x"), 0.003)
    c.peca("arvore_seca0", c.esfera((ox, oy + 0.1, oz), 0.1, "coruja", segs=8, aneis=6, escala=(0.9, 1.2, 0.9)), 0.006)
    gg = c.grupo("coruja_cabeca", pivo=(ox, oy + 0.27, oz), pai="arvore_seca0")
    c.peca(gg, c.esfera((ox, oy + 0.27, oz), 0.085, "coruja", segs=8, aneis=5), 0.006)
    c.peca(gg, c.juntar_obs([c.extrudar([(0, 0), (0.025, 0.06), (0.05, 0)], 0.02, "coruja", origem=(ox + dx, oy + 0.33, oz)) for dx in (-0.07, 0.02)]), 0.003)
    c.peca(gg, c.juntar_obs([c.esfera((ox + dx, oy + 0.28, oz + 0.07), 0.03, "luz_am", segs=6, aneis=4) for dx in (-0.035, 0.035)]), 0, luz=True)
    c.peca(gg, c.esfera((ox, oy + 0.255, oz + 0.085), 0.017, "metal", segs=4, aneis=3, escala=(0.8, 1.2, 0.8)), 0)
    c.chaves(gg, "rot", "y", [(0, 0), (90, 0), (100, 150), (150, 150), (160, 0), (LOOP, 0)])

    # vaga-lumes
    for k in range(8):
        x = rnd.uniform(-3.2, 3.2)
        z = rnd.uniform(-1.4, 1.6) if abs(x) > 1.0 else rnd.uniform(-1.4, -0.7)
        y = rnd.uniform(0.3, 1.2)
        gg = c.grupo(f"vagalume{k}", pivo=(x, y, z), periodo="noite")
        c.peca(gg, c.esfera((x, y, z), 0.03, "vagalume", segs=5, aneis=3), 0, luz=True)
        c.oscilar_multi(gg, [("pos", "x", 0.25, 1, k * 0.1), ("pos", "y", 0.12, 2, k * 0.2), ("esc", "xyz", 0.5, [2, 3, 4][k % 3], k * 0.17)])
    # folhas caindo
    for k in range(3):
        cair(c, f"folha{k}", (-0.6 + k * 1.3, 2.4, -0.5 + 0.3 * k), "madeira", 0.04, 2.2, off=k * 70, ciclo=120, sway=0.25, luz=False,
             segs=4, comprido=0.4)
    c.ancora("teto", (0.0, 2.72, -1.5), 3.4)


def main():
    a = args_padrao("lazer_pato_jason")
    c = CenaLeve("lazer_pato_jason", PALETA)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
