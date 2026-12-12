#!/usr/bin/env python3
"""Lazer do PATO CLÁSSICO: lagoa ensolarada.

Deque de madeira sobre a água, bote a remo amarrado balançando, patinhos de borracha boiando, vitórias-régias com
flores abrindo, juncos e taboas balançando, libélula em oito, borboleta, pássaros cruzando o céu, moinho girando
na colina, salgueiro com cipós balançando, vara de pescar (a boia afunda quando um peixe belisca), peixes que
saltam (evento), sapo que pula de folha em folha (evento), moeda brilhando no fundo da lagoa (evento de brilho).
Dia: sol com raios girando. Tarde: sol baixo alaranjado. Noite: lua, estrelas, vaga-lumes e lanternas acesas.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pato_classico.py -o /tmp/cenarios/lazer_pato_classico.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _pato_comum import (CenaLeve, exportar, bandeira, brilho_estrela, estrela, estrelas_piscando, nuvem_deriva, pisca_estrela,  # noqa
                              pulso, subir)

PALETA = {
    "deque": tons("C8924F", 0.14, 0.30, 0.18),
    "deque_esc": tons("8A5C30", 0.18, 0.34, 0.12),
    "agua": tons("4DB6DA", 0.12, 0.26, 0.28),
    "espuma": plano("F4FDFF"),
    "grama": tons("6CC04A", 0.16, 0.32, 0.22),
    "pedra": tons("A9B0B8", 0.18, 0.34, 0.30),
    "vitoria": tons("3FB05C", 0.18, 0.34, 0.30),
    "flor": tons("F9A9CC", 0.14, 0.28, 0.25),
    "amarelo": tons("FFD93B", 0.16, 0.30, 0.35),
    "laranja": tons("F59A2C", 0.18, 0.34, 0.25),
    "bote": tons("D9503C", 0.18, 0.34, 0.25),
    "branco": tons("F7F4EC", 0.10, 0.22, 0.0),
    "corda": tons("D9C08A", 0.18, 0.34, 0.15),
    "tronco": tons("7A5233", 0.18, 0.34, 0.12),
    "salgueiro": tons("7ECB59", 0.16, 0.30, 0.28),
    "arvore": tons("4E9F4A", 0.18, 0.34, 0.25),
    "peixe": tons("F28B3D", 0.16, 0.30, 0.30),
    "ouro": tons("F2BE3A", 0.18, 0.34, 0.40),
    "colina_a": tons("8FCB78", 0.16, 0.30, 0.0),
    "colina_b": tons("6FB06A", 0.16, 0.30, 0.0),
    "azul": tons("3F7CC4", 0.18, 0.34, 0.22),
    "ceu_dia": plano("8FD6F7"),
    "ceu_tarde": plano("F7A35E"),
    "ceu_tarde2": plano("FFD58A"),
    "ceu_noite": plano("1B2760"),
    "sol": plano("FFE27A"),
    "sol_t": plano("FF9A4A"),
    "lua": plano("FFF6CF"),
    "nuvem": plano("FFFFFF"),
    "luz": plano("FFE98A"),
}

ZD = -0.95  # borda de trás do deque
YA = -0.22  # nível da água


def trilha_arco(segs, passo=2):
    """segs: [(q0,q1,(x0,y0,z0),(x1,y1,z1),altura)] -> trilhas pos x,y,z (mantém a posição entre saltos)."""
    ts = {"x": [], "y": [], "z": []}
    ult = None
    for q0, q1, a, b, h in segs:
        if ult is None or ts["x"][-1][0] != q0:
            if ult is None and q0 > 0:
                for k, e in enumerate("xyz"):
                    ts[e].append((0, a[k]))
            for k, e in enumerate("xyz"):
                ts[e].append((q0, a[k]))
        for q in range(q0 + passo, q1 + 1, passo):
            t = (q - q0) / (q1 - q0)
            for k, e in enumerate("xyz"):
                v = lerp(a[k], b[k], t) + (h * 4 * t * (1 - t) if e == "y" else 0)
                ts[e].append((q, v))
        ult = b
    return ts


def construir(c: Cena):
    rnd = random.Random(11)

    # ================================================== céu / períodos
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 5.0, -9.0), (40, 14, 0.2), ceu), 0, luz=True)
    c.peca("ceu_tarde", c.caixa((0, 1.4, -8.85), (40, 2.4, 0.2), "ceu_tarde2"), 0, luz=True)
    c.peca("ceu_tarde", c.caixa((0, 2.2, -8.8), (40, 0.9, 0.2), "ceu_tarde2"), 0, luz=True)
    # sol do dia + raios girando
    g = c.grupo("sol_dia", pivo=(2.2, 3.6, -8.5), periodo="dia")
    c.peca(g, c.cilindro((2.2, 3.6, -8.55), 0.1, 0.75, "sol", eixo="z", segs=24), 0, luz=True)
    g = c.grupo("raios_dia", pivo=(2.2, 3.6, -8.45), pai="sol_dia")
    raios = []
    for k in range(12):
        a = math.radians(k * 30)
        d = 1.05
        raios.append(c.extrudar([(-0.08, 0), (0.08, 0), (0.0, 0.34)], 0.04, "sol",
                                origem=(2.2 + math.sin(a) * d, 3.6 + math.cos(a) * d, -8.45), rot=(0, 0, -math.degrees(a))))
    c.peca(g, c.juntar_obs(raios), 0, luz=True)
    c.girar(g, "z", -1)
    # sol baixo da tarde
    g = c.grupo("sol_tarde", pivo=(1.6, 1.25, -8.5), periodo="tarde")
    c.peca(g, c.cilindro((1.6, 1.25, -8.55), 0.1, 1.05, "sol_t", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    # lua + estrelas
    c.peca("ceu_noite", c.cilindro((-2.4, 3.8, -8.5), 0.1, 0.62, "lua", eixo="z", segs=24), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((-2.18, 3.95, -8.4), 0.1, 0.5, "ceu_noite", eixo="z", segs=24), 0, luz=True)
    pts = [(rnd.uniform(-9, 9), rnd.uniform(1.8, 6.5)) for _ in range(30)]
    estrelas_piscando(c, "est", pts, -8.6, "lua", s=0.07, periodo="noite", grupos=3)
    for k, (x, y) in enumerate([(-1.0, 4.4), (3.4, 5.0), (-5.0, 3.0), (5.8, 3.6)]):
        pisca_estrela(c, f"estb{k}", (x, y, -8.55), 0.14, "luz", ciclos=[2, 3, 1, 2][k], fase=k * 0.2, periodo="noite")
    # nuvens
    for k, (y, esc, fase, z) in enumerate([(3.9, 0.9, 0.05, -8.2), (3.3, 1.1, 0.6, -8.1), (4.8, 0.8, 0.3, -8.4)]):
        nuvem_deriva(c, f"nuvem_d{k}", 0, y, z, esc, "nuvem", fase, largura=22, periodo="dia")
    for k, (y, esc, fase, z) in enumerate([(3.0, 1.0, 0.15, -8.2), (2.3, 0.9, 0.6, -8.1)]):
        nuvem_deriva(c, f"nuvem_t{k}", 0, y, z, esc, "ceu_tarde2", fase, largura=22, periodo="tarde")
    nuvem_deriva(c, "nuvem_n0", 0, 4.2, -8.2, 0.9, "ceu_noite", 0.3, largura=22, periodo="noite")

    # ================================================== colinas + moinho (longe)
    def colina(x0, x1, base, alt, z, linha, fase, n=24):
        pts = [(x0, base - 0.5), (x1, base - 0.5)]
        for i in range(n, -1, -1):
            x = lerp(x0, x1, i / n)
            pts.append((x, base + alt * (0.55 + 0.45 * math.sin(fase + x * 0.55)) + 0.25 * math.sin(fase * 2 + x * 1.3)))
        return c.extrudar(pts, 0.4, linha, origem=(0, 0, z))
    g = c.grupo("colinas")
    c.peca(g, colina(-12, 12, 0.0, 1.1, -7.2, "colina_b", 0.5), 0.0)
    c.peca(g, colina(-12, 12, -0.1, 0.9, -5.6, "colina_a", 2.2), 0.012, ratio=0.3)
    arv = []
    for i in range(8):
        x = rnd.uniform(-10, 10)
        z = rnd.choice((-5.3, -6.9))
        y = 0.35 + 0.3 * math.sin(2.2 + x * 0.55) + (0.0 if z > -6 else 0.3)
        arv.append(c.cilindro((x, y, z), 0.28, 0.03, "tronco", segs=4))
        arv.append(c.esfera((x, y + 0.42, z), 0.2 + 0.05 * (i % 3), "arvore", segs=6, aneis=4))
    c.peca(g, c.juntar_obs(arv), 0.0)
    mx_, mz_ = -2.3, -5.0
    c.peca(g, c.cilindro((mx_, 0.5, mz_), 0.55, 0.15, "branco", r_topo=0.1, segs=7), 0.01)
    c.peca(g, c.cilindro((mx_, 1.05, mz_), 0.15, 0.15, "bote", r_topo=0.01, segs=7), 0.01)
    g = c.grupo("moinho_pas", pivo=(mx_, 0.95, mz_ + 0.15))
    pas2 = [c.caixa((mx_ + math.sin(math.radians(k * 90)) * 0.3, 0.95 + math.cos(math.radians(k * 90)) * 0.3, mz_ + 0.15),
                    (0.1, 0.55, 0.02), "corda", rot=(0, 0, -k * 90)) for k in range(4)]
    c.peca(g, c.juntar_obs(pas2), 0.006)
    c.girar(g, "z", -1)
    # ilhota com palmeira no meio da lagoa
    c.grupo("ilhota")
    ix_, iz_ = 2.0, -3.6
    ilh = c.cilindro((ix_, YA - 0.1, iz_), 0.3, 0.55, "deque_esc", segs=8, r_topo=0.4)
    c.peca("ilhota", ilh, 0.01)
    c.peca("ilhota", c.cilindro((ix_, YA + 0.2, iz_), 0.05, 0.42, "grama", segs=8), 0.01)
    c.peca("ilhota", c.tubo([(ix_, YA + 0.22, iz_), (ix_ + 0.06, YA + 0.65, iz_), (ix_ + 0.02, YA + 1.0, iz_)], [0.04, 0.035, 0.025],
                            segs=5, linhas="tronco"), 0.006)
    fol = [c.esfera((ix_ + 0.02 + math.cos(a) * 0.22, YA + 1.0 - 0.03 * (k % 2), iz_ + math.sin(a) * 0.22), 0.13, "vitoria",
                    segs=5, aneis=3, escala=(1.5, 0.35, 0.6)) for k, a in enumerate([0.3, 1.5, 2.7, 3.9, 5.1])]
    c.peca("ilhota", c.juntar_obs(fol), 0.006)
    c.peca("ilhota", c.juntar_obs([c.esfera((ix_ + dx, YA + 0.95, iz_ + dz), 0.04, "tronco", segs=5, aneis=3)
                                   for dx, dz in ((0.05, 0.05), (-0.03, 0.04))]), 0.004)
    c.peca("ilhota", c.esfera((ix_ - 0.25, YA + 0.27, iz_ + 0.1), 0.1, "pedra", segs=5, aneis=3), 0.005)

    # ================================================== água
    c.grupo("lagoa")
    c.peca("lagoa", c.caixa((0, YA - 0.4, -2.2), (26, 0.8, 9.6), "agua"), 0, plano=True)
    # margens
    for lado in (-1, 1):
        x0 = lado * 3.6
        banco = c.cilindro((x0, -0.5, 0.9), 0.5, 1.0, "grama", segs=18)
        c.mover(banco, escala=(2.6, 1.0, 2.2), pivo=(x0, 0, 0.9))
        c.peca("lagoa", banco, 0.012)
        banco2 = c.cilindro((lado * 5.8, -0.5, -0.5), 0.55, 1.0, "grama", segs=18)
        c.mover(banco2, escala=(2.6, 1.0, 2.8), pivo=(lado * 5.8, 0, -0.5))
        c.peca("lagoa", banco2, 0.012)
        c.peca("lagoa", c.cilindro((x0, -0.5, 0.9), 0.3, 2.3, "deque_esc", segs=18, r_topo=2.4), 0.0)
    # pedrinhas e florzinhas nas margens
    pedras = []
    for lado in (-1, 1):
        for k in range(4):
            x = lado * (2.3 + k * 0.45 + rnd.uniform(0, .2))
            z = rnd.uniform(-0.6, 1.8) if k > 1 else rnd.uniform(-1.0, -0.4)
            pedras.append(c.esfera((x, 0.02, z), rnd.uniform(0.05, 0.11), "pedra", segs=6, aneis=3, escala=(1.2, 0.7, 1)))
    c.peca("lagoa", c.juntar_obs(pedras), 0.007)
    flores = []
    cores = ["flor", "branco", "amarelo", "bote"]
    for lado in (-1, 1):
        for k in range(8):
            x = lado * rnd.uniform(2.35, 5.0)
            z = rnd.uniform(-0.8, 2.0)
            flores.append(c.esfera((x, 0.1, z), 0.04, cores[k % 4], segs=5, aneis=3))
    c.peca("lagoa", c.juntar_obs(flores), 0)
    # brilho de água fixo (tracinhos claros)
    for k in range(10):
        x = rnd.uniform(-5, 5)
        z = rnd.uniform(-4.2, -1.3)
        c.peca("lagoa", c.tinta([(x - 0.25, YA, z), (x + 0.25, YA, z)], 0.02, normal=(0, 1, 0), linha="espuma"), 0)
    # ondas deslizando (uma fileira de cristas por grupo)
    for r, (z, n, ph) in enumerate([(-1.3, 7, 0.0), (-2.0, 8, 0.3), (-2.8, 9, 0.6), (-3.8, 9, 0.1)]):
        g = c.grupo(f"ondas{r}", pivo=(0, YA, z))
        polis = []
        for i in range(n):
            x = -7.0 + (i + 0.5) * 14.0 / n
            w = 0.34
            pts = [(x - w, YA + 0.002, z), (x - w * 0.5, YA + 0.002, z + 0.07), (x + w * 0.5, YA + 0.002, z + 0.07),
                   (x + w, YA + 0.002, z), (x + w * 0.5, YA + 0.002, z - 0.025), (x - w * 0.5, YA + 0.002, z - 0.025)]
            polis.append(pts[::-1])
        c.peca(g, c.poligonos(polis, "espuma"), 0)
        c.oscilar(g, "pos", "x", 0.2, ciclos=1, fase=ph)

    # ================================================== deque
    g = "deque"
    c.grupo(g)
    c.peca(g, c.caixa((0, -0.07, 0.65), (3.8, 0.14, 3.1), "deque"), 0.012, plano=True)
    for i in range(1, 14):
        x = -1.9 + i * 3.8 / 14
        c.peca(g, c.tinta([(x, 0.0, ZD + 0.02), (x, 0.0, 2.2)], 0.014, normal=(0, 1, 0)), 0)
    for k, z in enumerate([-0.6, 0.1, 0.9, 1.7]):
        for i in range(14):
            x = -1.9 + i * 3.8 / 14
            if (i * 3 + k * 5) % 7 == 0:
                c.peca(g, c.tinta([(x, 0.0, z), (x + 3.8 / 14, 0.0, z)], 0.012, normal=(0, 1, 0)), 0)
    # vigas de apoio e estacas (bordas laterais)
    for x in (-1.9, 1.9):
        c.peca(g, c.caixa((x, -0.12, 0.65), (0.14, 0.26, 3.1), "deque_esc"), 0.01, plano=True)
    # estacas do fundo (com lanternas)
    for x in (-1.9, -0.95, 0.95, 1.9):
        c.peca(g, c.cilindro((x, -0.5, ZD), 1.3 if abs(x) > 1 else 0.7, 0.07, "deque_esc", segs=8), 0.01)
        c.peca(g, c.cilindro((x, 0.8 if abs(x) > 1 else 0.2, ZD), 0.04, 0.085, "corda", segs=8), 0.005)
    # corda frouxa entre as estacas
    for x0, x1 in ((-1.9, -0.95), (0.95, 1.9)):
        pts = [(lerp(x0, x1, t), 0.78 - 0.1 * math.sin(math.pi * t), ZD) for t in (0, 0.5, 1)]
        c.peca(g, c.tubo(pts, 0.014, segs=4, linhas="corda"), 0.004)
    # arco do portal (parede): duas estacas altas e viga com placa
    for x in (-1.9, 1.9):
        c.peca(g, c.cilindro((x, 1.1, ZD), 1.2, 0.07, "deque_esc", segs=8), 0.01)
    c.peca(g, c.caixa((0, 2.3, ZD), (4.1, 0.1, 0.12), "deque_esc"), 0.01)
    # placa pendurada com patinho
    c.peca(g, c.caixa((0, 2.0, ZD + 0.02), (1.15, 0.62, 0.05), "deque"), 0.01, plano=True)
    for x in (-0.45, 0.45):
        c.peca(g, c.tinta([(x, 2.3, ZD + 0.03), (x, 2.31 - 0.0, ZD + 0.03)], 0.02), 0)
        c.peca(g, c.cilindro((x, 2.31, ZD + 0.02), 0.01, 0.0, "preto", segs=3) if False else
               c.tubo([(x, 2.31, ZD + 0.03), (x, 2.31, ZD + 0.03)], 0.001), 0)
    for x in (-0.5, 0.5):
        c.peca(g, c.tubo([(x, 2.3, ZD + 0.03), (x, 2.31, ZD + 0.03)], 0.012, segs=6, linhas="corda"), 0.003)
    c.peca(g, c.tinta([(-0.52, 1.75, ZD + 0.05), (0.52, 1.75, ZD + 0.05), (0.52, 2.25, ZD + 0.05), (-0.52, 2.25, ZD + 0.05)],
                      0.012, fechado=True), 0)
    pat = [c.esfera((-0.1, 1.97, ZD + 0.06), 0.14, "amarelo", segs=12, aneis=8, escala=(1.2, 0.9, 0.35)),
           c.esfera((0.08, 2.1, ZD + 0.06), 0.085, "amarelo", segs=10, aneis=6, escala=(1, 1, 0.4)),
           c.caixa((0.19, 2.09, ZD + 0.065), (0.1, 0.035, 0.03), "laranja")]
    c.peca(g, c.juntar_obs(pat), 0.006)
    c.peca(g, c.esfera((0.1, 2.12, ZD + 0.09), 0.012, "preto", segs=6, aneis=4), 0)
    c.ancora("parede", (0.0, 2.0, ZD + 0.06), 0.5)
    c.ancora("teto", (0.0, 2.78, ZD - 0.35), 3.4)
    # boia salva-vidas na estaca
    c.peca(g, c.toro((1.9, 1.0, ZD + 0.1), 0.17, 0.05, "bote", segs=16, segs_tubo=8, rot=(90, 0, 0)), 0.008)
    for k in range(4):
        a = math.radians(k * 90 + 45)
        c.peca(g, c.caixa((1.9 + 0.17 * math.cos(a), 1.0 + 0.17 * math.sin(a), ZD + 0.1), (0.1, 0.10, 0.12), "branco",
                          rot=(0, 0, math.degrees(a) + 90)), 0.004)
    c.ancora("porta", (1.9, 1.0, ZD + 0.16), 0.4)

    # lanternas nas estacas baixas
    for k, x in enumerate((-0.95, 0.95)):
        gl = c.grupo(f"lanterna{k}", pivo=(x, 0.78, ZD))
        c.peca(gl, c.cilindro((x, 0.27, ZD), 0.2, 0.07, "deque_esc", segs=8, r_topo=0.085), 0.006)
        c.peca(gl, c.esfera((x, 0.4, ZD + 0.05), 0.075, "luz", segs=10, aneis=6), 0, luz=True)
        c.peca(gl, c.cilindro((x, 0.5, ZD), 0.05, 0.1, "deque_esc", segs=8, r_topo=0.02), 0.005)
    # barril/caixote e cesta de piquenique
    g = "objetos"
    c.grupo(g)
    c.peca(g, c.caixa((1.5, 0.15, -0.3), (0.46, 0.30, 0.46), "deque"), 0.01, plano=True)
    for y in (0.08, 0.22):
        c.peca(g, c.tinta([(1.27, y, -0.069), (1.73, y, -0.069)], 0.014), 0)
    c.ancora("mesa", (1.5, 0.30, -0.3), 0.45)
    # cesta
    c.peca(g, c.cilindro((1.35, 0.0, 0.85), 0.2, 0.2, "corda", r_topo=0.25, segs=14), 0.01)
    for k in range(5):
        c.peca(g, c.tinta([(1.35 - 0.2 + k * 0.1, 0.02, 1.05), (1.35 - 0.22 + k * 0.1, 0.17, 1.065)], 0.01), 0)
    c.peca(g, c.toro((1.35, 0.2, 0.85), 0.23, 0.015, "deque_esc", segs=14, segs_tubo=5), 0.004)
    # toalha xadrez
    c.peca(g, c.caixa((1.35, 0.008, 0.85), (0.9, 0.016, 0.9), "bote", rot=(0, 18, 0)), 0.0, plano=True)
    ob = []
    for k in range(5):
        ob.append(c.caixa((1.35, 0.018, 0.85 - 0.4 + k * 0.2), (0.9, 0.004, 0.06), "branco", rot=(0, 18, 0)))
    for ob_ in ob:
        c.mover(ob_, rot=(0, 0, 0))
    c.peca(g, c.juntar_obs(ob), 0)
    for k in range(3):
        c.peca(g, c.esfera((1.2 + k * 0.12, 0.23, 0.85 + 0.03 * k), 0.07, "bote" if k != 1 else "amarelo", segs=10, aneis=6),
               0.006)
    c.peca(g, c.esfera((1.62, 0.04, 1.2), 0.04, "bote", segs=8, aneis=5), 0.005)
    # balde com peixes
    c.peca(g, c.cilindro((-1.55, 0.0, 0.35), 0.22, 0.13, "azul", r_topo=0.16 + 0.0, segs=12, tampa=True), 0.008)
    c.peca(g, c.toro((-1.55, 0.22, 0.35), 0.15, 0.012, "pedra", segs=12, segs_tubo=4), 0.004)
    c.peca(g, c.esfera((-1.55, 0.2, 0.35), 0.08, "peixe", segs=8, aneis=5, escala=(1.4, 0.7, 0.7)), 0.005)

    # vara de pescar + boia que afunda
    c.peca(g, c.tubo([(-1.7, 0.0, -0.2), (-1.75, 0.5, -0.45), (-1.95, 1.0, -0.8), (-2.2, 1.28, -1.25)], 0.018, segs=6,
                     linhas="tronco"), 0.005)
    c.peca(g, c.cilindro((-1.7, 0.0, -0.2), 0.14, 0.035, "preto", segs=6), 0)
    c.peca(g, c.tubo([(-2.2, 1.28, -1.25), (-2.25, 0.4, -1.5), (-2.25, YA + 0.1, -1.52)], 0.003, segs=4, linhas="preto"), 0)
    gb = c.grupo("boia", pivo=(-2.25, YA, -1.52))
    c.peca(gb, c.esfera((-2.25, YA + 0.07, -1.52), 0.07, "bote", segs=10, aneis=6), 0.006)
    c.peca(gb, c.esfera((-2.25, YA + 0.045, -1.52), 0.071, "branco", segs=10, aneis=3, escala=(1, 0.5, 1)), 0)
    c.chaves_multi(gb, {("pos", "y"): [(0, 0), (60, 0.015), (110, -0.01), (128, -0.1), (140, -0.11), (156, 0.01), (180, 0.02),
                                       (LOOP, 0)],
                        ("rot", "z"): [(0, 0), (60, 5), (110, -3), (128, 10), (150, -8), (180, 3), (LOOP, 0)]})

    # ================================================== bote a remo
    bx, bz = 2.55, -1.55
    g = c.grupo("bote", pivo=(bx, YA, bz))

    def casco(s, t):
        u = (s - 0.5) * 2
        w = 0.34 * (1 - u * u) ** 0.55 + 0.02
        th = math.pi * t
        lat = -w * math.cos(th)
        y = -0.20 * math.sin(th) * (1 - 0.5 * u * u) + 0.12 * u * u * 1.0 + 0.1
        return (bx + u * 0.85, YA + y, bz + lat)
    hull = c.solidify(c.folha(casco, 10, 5, "bote"), 0.035, offset=-1.0)
    c.peca(g, hull, 0.012)
    c.peca(g, c.tinta([(bx - 0.8, YA + 0.17, bz + 0.0)], 0.0) if False else
           c.caixa((bx, YA + 0.04, bz), (0.05, 0.05, 0.5), "branco"), 0.0)
    for dx in (-0.35, 0.3):
        c.peca(g, c.caixa((bx + dx, YA + 0.17, bz), (0.12, 0.03, 0.6), "deque"), 0.005)
    # remos
    for lado in (-1, 1):
        c.peca(g, c.tubo([(bx - 0.05, YA + 0.24, bz + lado * 0.28), (bx - 0.1, YA + 0.2, bz + lado * 0.55),
                          (bx - 0.14, YA + 0.0, bz + lado * 0.85)], 0.012, segs=6, linhas="tronco"), 0.004)
        c.peca(g, c.caixa((bx - 0.14, YA - 0.01, bz + lado * 0.92), (0.1, 0.02, 0.14), "deque"), 0.004)
    c.peca(g, c.tubo([(bx - 0.85, YA + 0.22, bz), (bx - 1.15, YA + 0.0, bz - 0.1), (1.9, 0.5, ZD)][:2], 0.012, segs=5,
                     linhas="corda"), 0.003)
    c.oscilar_multi(g, [("rot", "z", 2.2, 1, 0.0), ("rot", "x", 2.8, 2, 0.2), ("pos", "y", 0.018, 2, 0.35)])
    # corda do bote até a estaca
    cd = [(bx - 0.85, YA + 0.22, bz), (bx - 0.95, YA + 0.14, bz + 0.3), (1.95, 0.45, ZD + 0.06)]
    c.peca("deque", c.tubo([cd[0], (2.1, 0.12, -1.3), (2.0, 0.3, -1.0), cd[2]], 0.012, segs=5, linhas="corda"), 0.003)
    g = c.grupo("bote_ripple", pivo=(bx, YA, bz))
    c.peca(g, c.toro((bx, YA + 0.005, bz), 0.95, 0.012, "espuma", segs=20, segs_tubo=4, rot=(0, 0, 0)), 0)
    c.chaves(g, "esc", "xyz", [(0, 0.9), (120, 1.08), (240, 0.9)])

    # ================================================== patinhos de borracha
    def patinho(cx, cz, esc=1.0):
        b = [c.esfera((cx, YA + 0.055 * esc, cz), 0.085 * esc, "amarelo", segs=8, aneis=5, escala=(1.25, 0.85, 1)),
             c.esfera((cx + 0.075 * esc, YA + 0.13 * esc, cz), 0.055 * esc, "amarelo", segs=7, aneis=4),
             c.caixa((cx + 0.125 * esc, YA + 0.125 * esc, cz), (0.05 * esc, 0.018 * esc, 0.04 * esc), "laranja"),
             c.esfera((cx - 0.11 * esc, YA + 0.09 * esc, cz), 0.03 * esc, "amarelo", segs=5, aneis=3, escala=(1, 1.2, 0.7))]
        return c.juntar_obs(b), [c.esfera((cx + 0.105 * esc, YA + 0.15 * esc, cz + dz * esc), 0.009 * esc, "preto", segs=5,
                                          aneis=3) for dz in (-0.032, 0.032)]
    for k, (x, z, e) in enumerate([(-1.0, -1.45, 1.0), (-0.2, -2.15, 1.0), (0.85, -1.7, 1.0), (1.4, -2.5, 0.8)]):
        g = c.grupo(f"patinho{k}", pivo=(x, YA, z))
        ob, olhos = patinho(x, z, e)
        c.peca(g, ob, 0.006)
        c.peca(g, c.juntar_obs(olhos), 0)
        c.oscilar_multi(g, [("rot", "z", 6, 2, k * 0.31), ("rot", "x", 5, 1, k * 0.2), ("rot", "y", 14, 1, k * 0.13)])

    # ================================================== vitórias-régias, flores e sapo
    pads = [(-0.8, -1.9), (-0.15, -2.3), (0.55, -1.25), (1.55, -1.7), (-1.7, -1.8), (0.1, -3.0), (-1.2, -2.9),
            (1.0, -2.9), (-2.6, -2.2)]
    plis = []
    for k, (x, z) in enumerate(pads):
        r = 0.27 + 0.05 * (k % 3)
        plis.append(c.cilindro((x, YA, z), 0.025, r, "vitoria", segs=8))
    c.peca("lagoa", c.juntar_obs(plis), 0.007)
    for k, (x, z) in enumerate(pads):
        r = 0.27 + 0.05 * (k % 3)
        c.peca("lagoa", c.tinta([(x, YA + 0.026, z), (x + r * 0.9, YA + 0.026, z + 0.12 * (1 if k % 2 else -1))], 0.02,
                                normal=(0, 1, 0), linha="agua"), 0)
    for k, grupo_f in enumerate([[(-0.55, -2.15, "flor"), (0.3, -3.1, "branco")], [(0.85, -1.65, "branco"),
                                                                                       (-1.9, -2.0, "flor")]]):
        g = c.grupo(f"flor_v{k}", pivo=(0.0, YA + 0.03, -2.4))
        pet = []
        for (x, z, lin) in grupo_f:
            for j in range(5):
                a = 2 * math.pi * j / 5
                pet.append(c.esfera((x + 0.06 * math.cos(a), YA + 0.08, z + 0.06 * math.sin(a)), 0.045, lin, segs=4, aneis=3,
                                    escala=(0.7, 1.5, 0.7)))
            pet.append(c.esfera((x, YA + 0.06, z), 0.035, "amarelo", segs=5, aneis=3))
        c.peca(g, c.juntar_obs(pet), 0.004)
        c.chaves(g, "esc", "y", [(0, 0.4), (70 + k * 40, 1.0), (150 + k * 20, 1.0), (200 + k * 10, 0.4), (LOOP, 0.4)])
    # sapo (evento): pula pad0 -> pad1 -> pad2 e volta
    p0, p1, p2 = pads[0], pads[1], pads[5]
    y0 = YA + 0.06
    g = c.grupo("sapo", pivo=(p0[0], y0, p0[1]))
    sx, sz = p0
    parts = [c.esfera((sx, y0 + 0.05, sz), 0.075, "vitoria", segs=8, aneis=5, escala=(1.2, 0.8, 1)),
             c.esfera((sx + 0.07, y0 + 0.1, sz), 0.05, "vitoria", segs=6, aneis=4)]
    for dz in (-0.04, 0.04):
        parts.append(c.esfera((sx + 0.085, y0 + 0.145, sz + dz), 0.022, "branco", segs=6, aneis=4))
        parts.append(c.esfera((sx - 0.07, y0 + 0.02, sz + dz * 2.2), 0.03, "vitoria", segs=6, aneis=4, escala=(1.6, 0.6, 0.8)))
    c.peca(g, c.juntar_obs(parts), 0.005)
    c.peca(g, c.juntar_obs([c.esfera((sx + 0.098, y0 + 0.155, sz + dz), 0.008, "preto", segs=5, aneis=3) for dz in (-0.04, 0.04)]), 0)
    seg = [(72, 84, (0, 0, 0), (p1[0] - p0[0], 0, p1[1] - p0[1]), 0.18),
           (110, 122, (p1[0] - p0[0], 0, p1[1] - p0[1]), (p2[0] - p0[0], 0, p2[1] - p0[1]), 0.2),
           (172, 184, (p2[0] - p0[0], 0, p2[1] - p0[1]), (p1[0] - p0[0], 0, p1[1] - p0[1]), 0.2),
           (206, 218, (p1[0] - p0[0], 0, p1[1] - p0[1]), (0, 0, 0), 0.18)]
    tr = trilha_arco(seg, 2)
    # fecha o loop
    for e in "xyz":
        if tr[e][0][0] != 0:
            tr[e].insert(0, (0, tr[e][0][1]))
        if tr[e][-1][0] != LOOP:
            tr[e].append((LOOP, tr[e][-1][1]))
    tre = {("pos", e): tr[e] for e in "xyz"}
    # agacha antes de pular
    tre[("esc", "y")] = [(0, 1), (68, 1), (72, 0.7), (76, 1.1), (84, 0.9), (90, 1), (106, 1), (110, 0.7), (114, 1.1),
                         (122, 0.9), (128, 1), (168, 1), (172, 0.7), (176, 1.1), (184, 0.9), (190, 1), (202, 1),
                         (206, 0.7), (210, 1.1), (218, 0.9), (224, 1), (LOOP, 1)]
    c.chaves_multi(g, tre, interp="LINEAR")

    # ================================================== peixes que saltam (eventos)
    def peixe(nome, x0, z0, dirx, q0, q1, altura=0.75):
        g = c.grupo(nome, pivo=(x0, YA, z0))
        corpo = [c.esfera((x0, YA, z0), 0.13, "peixe", segs=10, aneis=6, escala=(1.5, 0.8, 0.55)),
                 c.extrudar([(0, 0), (0.12, 0.09), (0.12, -0.09)], 0.025, "peixe", origem=(x0 - 0.2, YA, z0), rot=(0, 0, 180)),
                 c.extrudar([(0, 0), (0.08, 0.07), (-0.03, 0.07)], 0.02, "laranja", origem=(x0, YA + 0.09, z0))]
        c.peca(g, c.juntar_obs(corpo), 0.007)
        c.peca(g, c.esfera((x0 + 0.13, YA + 0.03, z0 + 0.055), 0.016, "preto", segs=5, aneis=3), 0)
        n = 14
        tx, ty, rz = [], [], []
        tx.append((0, 0)); ty.append((0, -0.5)); rz.append((0, 0))
        tx.append((q0 - 1, 0)); ty.append((q0 - 1, -0.5)); rz.append((q0 - 1, 0))
        for i in range(n + 1):
            t = i / n
            q = int(lerp(q0, q1, t))
            tx.append((q, dirx * 0.9 * t))
            ty.append((q, -0.5 + (altura + 0.5) * 4 * t * (1 - t) * 1.0 if False else -0.1 + altura * 4 * t * (1 - t)))
            rz.append((q, dirx * lerp(-65, 65, t) * -1))
        tx.append((LOOP, dirx * 0.9)); ty.append((LOOP, -0.5)); rz.append((LOOP, 0))
        # inicio e fim submersos (esconde pela água via escala 0)
        vis = [(0, 0), (q0 - 1, 0), (q0, 1), (q1, 1), (q1 + 1, 0), (LOOP, 0)]
        tx = [(q, v) for q, v in sorted(set(tx))]
        # evita chaves duplicadas no mesmo quadro
        def dedup(l):
            d = {}
            for q, v in l:
                d[q] = v
            return sorted(d.items())
        c.chaves_multi(g, {("pos", "x"): dedup(tx), ("pos", "y"): dedup(ty), ("rot", "z"): dedup(rz),
                           ("vis", "xyz"): vis}, interp="LINEAR")
        return g
    peixe("peixe_a", 0.2, -1.1, 1, 44, 70)
    peixe("peixe_b", -1.55, -3.2, -1, 160, 188, 0.9)
    # respingos dos peixes (anéis e gotas)
    for nome, x, z, q0 in (("splash_a1", 0.2, -1.1, 44), ("splash_a2", 1.1, -1.1, 70), ("splash_b1", -1.55, -3.2, 160),
                           ("splash_b2", -2.45, -3.2, 188)):
        g = c.grupo(nome, pivo=(x, YA, z))
        c.peca(g, c.toro((x, YA + 0.01, z), 0.25, 0.018, "espuma", segs=18, segs_tubo=4), 0)
        c.chaves(g, "esc", "xyz", pulso(q0, 22, 1.7), interp="LINEAR")
        gd = c.grupo(f"{nome}_gotas", pivo=(x, YA, z))
        gts = [c.esfera((x + dx, YA + 0.02 * j, z), 0.024, "espuma", segs=5, aneis=3) for j, dx in enumerate((-0.07, 0.0, 0.07))]
        c.peca(gd, c.juntar_obs(gts), 0, luz=True)
        c.chaves_multi(gd, {("pos", "y"): [(0, 0), (q0, 0), (q0 + 7, 0.3), (q0 + 15, 0), (LOOP, 0)],
                            ("esc", "xyz"): [(0, 0.01), (q0, 0.01), (q0 + 1, 1), (q0 + 14, 1), (q0 + 15, 0.01),
                                             (LOOP, 0.01)]}, interp="LINEAR")

    # moeda no fundo: poça clara + moeda + brilho + anéis
    mx_, mz_ = -0.45, -1.1
    c.peca("lagoa", c.cilindro((mx_, YA, mz_), 0.004, 0.24, "espuma", segs=18), 0)
    g = c.grupo("moeda_fundo", pivo=(mx_, YA + 0.01, mz_))
    c.peca(g, c.cilindro((mx_, YA + 0.006, mz_), 0.008, 0.11, "ouro", segs=14), 0.005)
    c.peca(g, c.tinta([(mx_ - 0.04, YA + 0.016, mz_ - 0.0), (mx_ + 0.04, YA + 0.016, mz_)], 0.03, normal=(0, 1, 0),
                      linha="ouro", afasta=0.0), 0)
    c.oscilar(g, "rot", "y", 12, ciclos=2)
    for j, off in enumerate((20, 140)):
        brilho_estrela(c, f"brilho_moeda{j}", (mx_ + 0.05, YA + 0.2, mz_ + 0.1), 0.16, "luz", off, dur=22)
    for j in range(2):
        g = c.grupo(f"anel_moeda{j}", pivo=(mx_, YA, mz_))
        c.peca(g, c.toro((mx_, YA + 0.012, mz_), 0.22, 0.012, "espuma", segs=18, segs_tubo=4), 0)
        c.chaves(g, "esc", "xyz", [(0, 0.2), (120, 1.4), (121, 0.2), (240, 1.4)] if j == 0 else
                 [(0, 0.8), (60, 1.4), (61, 0.2), (180, 1.4), (181, 0.2), (240, 0.8)], interp="LINEAR")
    # brilhos na água (dia/tarde)
    for k in range(4):
        x = rnd.uniform(-3.5, 3.5)
        z = rnd.uniform(-4.0, -1.3)
        pisca_estrela(c, f"brilho_agua{k}", (x, YA + 0.03, z), 0.12, "espuma", ciclos=[2, 3, 4][k % 3], fase=k * 0.11)

    # ================================================== juncos e taboas (balançam)
    for k, (x, z, lado) in enumerate([(-2.5, -1.0, -1), (-3.2, -1.5, -1), (2.9, -0.9, 1), (3.5, -1.5, 1), (-1.0, -3.4, -1),
                                      (1.8, -3.5, 1)]):
        g = c.grupo(f"junco{k}", pivo=(x, YA, z))
        talos, topos = [], []
        for j in range(4):
            dx = (j - 1.5) * 0.06
            h = 0.7 + 0.25 * ((j * 5 + k) % 4) / 3
            pts = [(x + dx, YA, z + 0.02 * (j % 2)), (x + dx * 2.5 + 0.03 * lado, YA + h * 0.6, z), (x + dx * 3.5 + 0.08 * lado, YA + h, z)]
            talos.append(c.tubo(pts, [0.016, 0.012, 0.004], segs=4, linhas="vitoria"))
            if j % 2 == 0:
                topos.append(c.cilindro((pts[2][0], YA + h - 0.2, z), 0.2, 0.032, "tronco", segs=5, r_topo=0.032))
        c.peca(g, c.juntar_obs(talos), 0.0045)
        c.peca(g, c.juntar_obs(topos), 0.005)
        c.oscilar_multi(g, [("rot", "z", 4.5, 1, k * 0.13), ("rot", "x", 2.5, 2, k * 0.31)])

    # ================================================== salgueiro (esquerda) e macieira (direita)
    tx_, tz_ = -3.9, -1.2
    c.peca("lagoa", c.tubo([(tx_, 0.0, tz_), (tx_ + 0.05, 1.0, tz_), (tx_ - 0.1, 2.0, tz_ - 0.05), (tx_ - 0.25, 2.8, tz_)],
                           [0.28, 0.2, 0.15, 0.1], segs=7, linhas="tronco"), 0.014)
    c.peca("lagoa", c.tubo([(tx_ - 0.05, 1.9, tz_), (tx_ + 0.6, 2.4, tz_ + 0.1), (tx_ + 1.2, 2.55, tz_ + 0.1)], 0.07, segs=6,
                           linhas="tronco"), 0.01)
    copa = []
    for dx, dy, dz, r in ((-0.3, 3.0, 0, 0.9), (0.5, 2.75, 0.1, 0.75), (-1.1, 2.7, 0.1, 0.65), (1.3, 2.6, 0.1, 0.55),
                          (0.1, 3.4, -0.2, 0.6)):
        copa.append(c.esfera((tx_ + dx, dy, tz_ + dz), r, "salgueiro", segs=8, aneis=5, escala=(1.2, 0.8, 1)))
    c.peca("lagoa", c.juntar_obs(copa), 0.014, ratio=0.4)
    for k, dx in enumerate([-1.4, -0.7, 0.0, 0.7, 1.4]):
        g = c.grupo(f"cipo{k}", pivo=(tx_ + dx, 2.6, tz_ + 0.5))
        comp = 1.0 + 0.4 * ((k * 3) % 3) / 2
        pts = [(tx_ + dx, 2.6, tz_ + 0.5), (tx_ + dx + 0.02, 2.6 - comp * 0.5, tz_ + 0.55), (tx_ + dx - 0.03, 2.6 - comp, tz_ + 0.6)]
        c.peca(g, c.tubo(pts, [0.028, 0.02, 0.008], segs=5, linhas="salgueiro"), 0.005)
        for j in range(4):
            c.peca(g, c.esfera((pts[1][0] + 0.03 * (j % 2), 2.6 - comp * (0.3 + 0.2 * j), tz_ + 0.58), 0.04, "salgueiro",
                               segs=6, aneis=4, escala=(0.6, 1.6, 0.4)), 0)
        c.oscilar(g, "rot", "z", 5.0, ciclos=1, fase=k * 0.09)
    # balanço no galho
    g = c.grupo("balanco", pivo=(tx_ + 1.0, 2.5, tz_ + 0.2))
    c.peca(g, c.tubo([(tx_ + 0.85, 2.5, tz_ + 0.2), (tx_ + 0.85, 0.6, tz_ + 0.2)], 0.01, segs=4, linhas="corda"), 0.003)
    c.peca(g, c.tubo([(tx_ + 1.15, 2.5, tz_ + 0.2), (tx_ + 1.15, 0.6, tz_ + 0.2)], 0.01, segs=4, linhas="corda"), 0.003)
    c.peca(g, c.caixa((tx_ + 1.0, 0.58, tz_ + 0.2), (0.38, 0.04, 0.16), "deque"), 0.006)
    c.oscilar(g, "rot", "z", 8.0, ciclos=1)
    ax_, az_ = 4.0, -1.3
    c.peca("lagoa", c.tubo([(ax_, 0.0, az_), (ax_ - 0.05, 0.9, az_), (ax_ + 0.05, 1.7, az_)], [0.2, 0.15, 0.12], segs=9,
                           linhas="tronco"), 0.012)
    copa = [c.esfera((ax_ + dx, dy, az_ + dz), r, "arvore", segs=8, aneis=5) for dx, dy, dz, r in
            ((0, 2.1, 0, 0.85), (0.6, 1.85, 0.1, 0.6), (-0.65, 1.9, 0.0, 0.6), (0.0, 2.7, 0.0, 0.5))]
    c.peca("lagoa", c.juntar_obs(copa), 0.014)
    mac = [c.esfera((ax_ + dx, dy, az_ + 0.62), 0.06, "bote", segs=8, aneis=5) for dx, dy in
           ((0.2, 2.0), (-0.4, 1.8), (0.55, 1.75), (-0.1, 2.5), (0.0, 2.2))]
    c.peca("lagoa", c.juntar_obs(mac), 0.005)
    # casinha de passarinho
    c.peca("lagoa", c.caixa((ax_ - 0.75, 1.05, az_ + 0.1), (0.3, 0.3, 0.26), "deque"), 0.008)
    c.peca("lagoa", c.extrudar([(-0.22, 0), (0.22, 0), (0, 0.18)], 0.32, "bote", origem=(ax_ - 0.75, 1.2, az_ + 0.1)), 0.008)
    c.peca("lagoa", c.cilindro((ax_ - 0.75, 1.0, az_ + 0.235), 0.01, 0.06, "preto", eixo="z", segs=10), 0)
    c.peca("lagoa", c.tubo([(ax_ - 0.75, 0.9, az_ + 0.1), (ax_ - 0.5, 0.0, az_ + 0.1)], 0.015, segs=5, linhas="tronco"), 0.004)
    g = c.grupo("passarinho", pivo=(ax_ - 0.75, 0.98, az_ + 0.3))
    pa = [c.esfera((ax_ - 0.75, 1.09, az_ + 0.35), 0.06, "azul", segs=8, aneis=6, escala=(1.2, 1, 0.9)),
          c.esfera((ax_ - 0.68, 1.15, az_ + 0.35), 0.04, "azul", segs=7, aneis=5),
          c.caixa((ax_ - 0.635, 1.15, az_ + 0.35), (0.04, 0.015, 0.015), "laranja")]
    c.peca(g, c.juntar_obs(pa), 0.005)
    c.chaves_multi(g, {("pos", "y"): [(0, 0), (30, 0), (36, 0.04), (42, 0), (130, 0), (136, 0.05), (142, 0), (LOOP, 0)],
                       ("rot", "z"): [(0, 0), (30, 0), (36, -12), (42, 0), (130, 0), (136, 12), (142, 0), (LOOP, 0)]})

    # ================================================== libélula em oito + borboleta
    ox, oy, oz = -2.0, 1.05, -0.2
    g = c.grupo("libelula", pivo=(ox, oy, oz))
    c.peca(g, c.tubo([(ox - 0.09, oy, oz), (ox + 0.09, oy, oz)], [0.012, 0.012], segs=6, linhas="azul"), 0.004)
    c.peca(g, c.esfera((ox + 0.1, oy, oz), 0.022, "azul", segs=7, aneis=5), 0.004)
    c.peca(g, c.tubo([(ox - 0.09, oy, oz), (ox - 0.25, oy, oz)], [0.008, 0.004], segs=5, linhas="azul"), 0.003)
    gl = c.grupo("libelula_asas", pivo=(ox + 0.03, oy + 0.01, oz), pai="libelula")
    asas = []
    for dx in (0.0, -0.045):
        for dz in (-1, 1):
            asas.append(c.esfera((ox + 0.03 + dx, oy + 0.014, oz + dz * 0.08), 0.06, "espuma", segs=6, aneis=3,
                                 escala=(0.4, 0.05, 1.0)))
    c.peca(gl, c.juntar_obs(asas), 0.003)
    c.oscilar(gl, "rot", "x", 22, ciclos=20)
    xs, ys, zs, ry = [], [], [], []
    prev = None
    for q in range(0, LOOP + 1, 4):
        t = q / LOOP * 2 * math.pi
        x = 0.8 * math.sin(t)
        z = 0.45 * math.sin(2 * t)
        y = 0.12 * math.sin(3 * t)
        vx = 0.8 * math.cos(t)
        vz = 0.9 * math.cos(2 * t)
        ang = math.degrees(math.atan2(-vz, vx))
        if prev is not None:
            while ang - prev > 180:
                ang -= 360
            while ang - prev < -180:
                ang += 360
        prev = ang
        xs.append((q, x)); ys.append((q, y)); zs.append((q, z)); ry.append((q, ang))
    ry[-1] = (LOOP, ry[0][1])
    c.chaves_multi(g, {("pos", "x"): xs, ("pos", "y"): ys, ("pos", "z"): zs, ("rot", "y"): ry}, interp="LINEAR")
    bxx, byy, bzz = 3.0, 1.5, 0.2
    g = c.grupo("borboleta", pivo=(bxx, byy, bzz))
    c.peca(g, c.tubo([(bxx, byy - 0.04, bzz), (bxx, byy + 0.04, bzz)], 0.008, segs=5, linhas="preto"), 0)
    for lado in (-1, 1):
        ga = c.grupo(f"borboleta_asa{lado}", pivo=(bxx, byy, bzz), pai="borboleta")
        asa = c.esfera((bxx + lado * 0.07, byy + 0.01, bzz), 0.07, "flor", segs=8, aneis=5, escala=(1, 1.1, 0.12))
        c.peca(ga, asa, 0.004)
        c.oscilar(ga, "rot", "y", 55 * lado, ciclos=20)
    xs, ys, zs = [], [], []
    for q in range(0, LOOP + 1, 6):
        t = q / LOOP * 2 * math.pi
        xs.append((q, 0.45 * math.sin(t))); ys.append((q, 0.18 * math.sin(2 * t) + 0.08 * math.sin(7 * t)))
        zs.append((q, 0.3 * math.cos(t)))
    c.chaves_multi(g, {("pos", "x"): xs, ("pos", "y"): ys, ("pos", "z"): zs}, interp="LINEAR")

    # pássaros cruzando o céu (dia e tarde)
    for k, (y, z, fase, esc) in enumerate([(3.3, -7.5, 0.1, 1.0), (3.7, -7.5, 0.18, 0.8)]):
        for per in (("dia", "tarde") if k == 0 else ("dia",)):
            gb = c.grupo(f"passaro{k}_{per}", pivo=(0, y, z), periodo=per)
            c.peca(gb, c.esfera((0, y, z), 0.06 * esc, "preto", segs=6, aneis=4, escala=(1.3, 0.8, 0.8)), 0, luz=True)
            for lado in (-1, 1):
                ga = c.grupo(f"passaro{k}_{per}_a{lado}", pivo=(0, y, z), pai=gb)
                c.peca(ga, c.poligonos([[(lado * 0.02, y, z), (lado * 0.3 * esc, y + 0.06 * esc, z), (lado * 0.1, y - 0.05, z)]][::1]
                                       if lado > 0 else [[(0.0, y, z), (-0.1, y - 0.05, z), (-0.3 * esc, y + 0.06 * esc, z)]],
                                       "preto"), 0, luz=True)
                c.oscilar(ga, "rot", "z", 28 * lado, ciclos=10, fase=k * 0.1)
            xa = lerp(-10, 10, fase)
            q0 = int(round(LOOP * (1 - fase)))
            tr = [(0, xa), (q0 - 1, 10), (q0, -10), (LOOP, xa)]
            c.chaves_multi(gb, {("pos", "x"): tr, ("pos", "y"): [(0, 0), (60, 0.25), (120, 0), (180, 0.25), (LOOP, 0)]},
                           interp="LINEAR")

    # ================================================== noite: vaga-lumes
    for k in range(10):
        x = rnd.uniform(-3.3, 3.3)
        z = rnd.uniform(-2.4, -0.7) if abs(x) < 1.2 else rnd.uniform(-1.0, 1.5)
        y = rnd.uniform(0.3, 1.3)
        g = c.grupo(f"vagalume{k}", pivo=(x, y, z), periodo="noite")
        c.peca(g, c.esfera((x, y, z), 0.032, "luz", segs=6, aneis=4), 0, luz=True)
        c.oscilar_multi(g, [("pos", "x", 0.25, 1, k * 0.1), ("pos", "y", 0.12, 2, k * 0.2), ("pos", "z", 0.15, 1, k * 0.3),
                            ("esc", "xyz", 0.5, [2, 3, 4][k % 3], k * 0.17)])
    # luzes extras à noite
    gl = c.grupo("halo_lanternas", periodo="noite")
    for x in (-0.95, 0.95):
        c.peca(gl, c.cilindro((x, 0.4, ZD - 0.04), 0.01, 0.22, "luz", eixo="z", segs=12), 0, luz=True)
    # chão/ancoras laterais
    c.ancora("chao_e", (-2.75, 0.0, 0.9), 0.85)
    c.ancora("chao_d", (2.9, 0.0, 0.95), 0.85)


def main():
    a = args_padrao("lazer_pato_classico")
    c = CenaLeve("lazer_pato_classico", PALETA)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
