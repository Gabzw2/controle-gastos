#!/usr/bin/env python3
"""Lazer do DRAGÃO DO TESOURO: o covil.

Montanhas de moedas com gemas, baús (um abre: evento), cálices, coroa, espadas fincadas, escudo, armadura, candelabro,
lustre balançando, gema gigante girando no pedestal, tochas na parede, bandeiras balançando, claraboia com céu por
período (raio de luz dourado), moeda que rola morro abaixo, moeda que cai do teto, avalanche de moedas, ratinho ladrão
que foge com uma moeda, brilhos por todo o ouro, poeira dourada no ar.

  /tmp/bvenv/bin/python tools/cenarios/lazer_dragao_tesouro.py -o /tmp/cenarios/lazer_dragao_tesouro.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, plano, tons  # noqa: E402
from _dragao_lib import (blob, brilho, chama, ciclo, cone, cristal, descarregar, exportar, meia_esfera,  # noqa: E402
                         parabola, particula, pb)
from mathutils import Vector  # noqa: E402

PALETA = {
    "rocha": tons("5E4358", 0.22, 0.40, 0.15),
    "rocha2": tons("3D2B3E", 0.22, 0.40, 0.12),
    "chao": tons("6E5058", 0.20, 0.36, 0.12),
    "ouro": tons("F7C93C", 0.22, 0.40, 0.40),
    "ouro2": tons("D9972A", 0.22, 0.40, 0.30),
    "ouro_l": plano("FFEB9A"),
    "prata": tons("C6CFDC", 0.22, 0.40, 0.40),
    "cobre": tons("C47A42", 0.20, 0.36, 0.30),
    "madeira": tons("7A4A30", 0.22, 0.40, 0.15),
    "gr": tons("E0364E", 0.22, 0.40, 0.40),
    "ga": tons("3C8DEB", 0.22, 0.40, 0.40),
    "gv": tons("3FCB7A", 0.22, 0.40, 0.40),
    "vermelho": tons("B02F3E", 0.22, 0.40, 0.25),
    "roxo": tons("6C42A8", 0.22, 0.40, 0.25),
    "rato": tons("A79B96", 0.20, 0.36, 0.15),
    "rosa": tons("F2A0B8", 0.14, 0.28, 0.2),
    "fogo1": plano("FF6A1A"),
    "fogo2": plano("FFB93A"),
    "fogo3": plano("FFF1A8"),
    "ceu_dia": plano("8CD6F6"),
    "ceu_tarde": plano("F59A5B"),
    "ceu_noite": plano("141B4A"),
    "sol": plano("FFE27A"),
    "lua": plano("FFF6D8"),
    "luar": plano("A9BFFF"),
}

ZW = -4.3
ZF = -3.55   # face da parede (onde pendem tochas, bandeiras, claraboia)


def gema_luz(c, nome, pos, r, linha, quando, g_pai=None):
    return brilho(c, nome, pos[0], pos[1], pos[2], r, "ouro_l", quando, pai=g_pai, dur=8)


def moeda(c, g, p, n, r, cor="ouro", esp=0.028, segs=6):
    n = Vector(n).normalized()
    base = Vector(p) - n * (esp / 2)
    return c.cilindro(tuple(base), esp, r, cor, segs=segs, eixo=tuple(n))


def monte(c, g, cx, cz, rx, ry, rz, seed, ncoins, gemas=5, lumps=3):
    """Montanha de moedas: lombo de ouro escuro coberto de moedas brilhantes e gemas."""
    rng = random.Random(seed)
    pb(g, blob(c, (cx, 0.0, cz), 1.0, "ouro2", seed=seed, esc=(rx, ry, rz), segs=9, aneis=6, jit=0.10), 0.014)
    for k in range(lumps):
        a = rng.uniform(0, 2 * math.pi)
        pb(g, blob(c, (cx + rx * 0.7 * math.cos(a), 0.0, cz + rz * 0.55 * math.sin(a) + 0.2), 0.6, "ouro2", seed=seed + k + 1,
                   esc=(rx * 0.5, ry * 0.55, rz * 0.5), segs=7, aneis=5, jit=0.12), 0.010)
    for i in range(int(ncoins * 0.85)):
        th = rng.uniform(0.15, 1.35)
        ph = rng.uniform(-0.3, math.pi + 0.3)
        d = Vector((math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)))
        p = (cx + rx * d.x, ry * d.y, cz + rz * d.z)
        nrm = (d.x / rx, d.y / ry, d.z / rz)
        if Vector(nrm).dot(Vector((0, 0.35, 1))) < 0.05:
            continue
        pb(g + "_moedas", moeda(c, g, (p[0] + nrm[0] * 0.01, p[1] + nrm[1] * 0.01, p[2] + nrm[2] * 0.01),
                                (nrm[0] + rng.uniform(-0.3, 0.3), nrm[1] + rng.uniform(-0.2, 0.2), nrm[2] + rng.uniform(-0.2, 0.3)),
                                rng.uniform(0.075, 0.11), "ouro" if i % 5 else "ouro_l" if False else "ouro"), 0.0)
    for i in range(max(1, int(gemas * 0.7))):
        th = rng.uniform(0.3, 1.2)
        ph = rng.uniform(0.1, math.pi - 0.1)
        d = Vector((math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)))
        pb(g + "_gemas", c.esfera((cx + rx * d.x * 1.02, ry * d.y * 1.02, cz + rz * d.z * 1.02), 0.07 + 0.02 * (i % 2), ["gr", "ga", "gv"][i % 3], segs=5, aneis=3), 0.006)


def taca(c, x, y, z, esc=1.0, cor="ouro"):
    obs = [c.cilindro((x, y, z), 0.02 * esc, 0.06 * esc, cor, segs=8),
           c.cilindro((x, y + 0.02 * esc, z), 0.1 * esc, 0.014 * esc, cor, segs=6),
           meia_esfera(c, (x, y + 0.2 * esc, z), 0.09 * esc, cor, cima=False, segs=8, aneis=4, esc=(1, 1.1, 1))]
    return c.juntar_obs(obs)


def construir(c: Cena):
    rnd = random.Random(11)
    # ================================================= caverna: parede de fundo, chão, teto
    g = c.grupo("caverna")
    for i, x in enumerate(range(-7, 8, 2)):
        for j, (y, r) in enumerate(((0.3, 1.6), (1.9, 1.6), (3.1, 1.5))):
            if abs(x) < 1.7 and y < 2.2:
                continue   # túnel central
            pb(g, blob(c, (x * 1.0 + 0.5 * (j % 2), y + 0.2 * math.sin(i), ZW - 0.3 * (i % 2)), r, "rocha" if (i + j) % 3 else "rocha2", seed=i * 7 + j,
                       esc=(1.1, 1.0, 0.45), segs=7, aneis=4), 0.0)
    for i, (x, z) in enumerate(((-4.2, -2.0), (-4.8, -0.5), (4.3, -2.0), (4.9, -0.5), (-3.8, 1.0), (3.9, 1.1))):
        pb(g, blob(c, (x, 1.3 + 0.2 * (i % 2), z), 1.3, "rocha" if i % 2 else "rocha2", seed=40 + i, esc=(1.0, 1.4, 1.0), segs=7, aneis=5), 0.014)
    c.peca(g, c.caixa((0, -0.1, -1.0), (22, 0.2, 7.0), "chao"), 0.0)
    for k in range(9):   # lajes
        z = -3.8 + k * 0.7
        c.peca(g, c.tinta([(-7, 0, z), (7, 0, z)], 0.02, normal=(0, 1, 0)), 0)
    for k in range(10):
        x = -5.0 + k * 1.1
        for z0 in (-3.45, -2.05, -0.65, 0.75):
            c.peca(g, c.tinta([(x + 0.5 * (z0 > -2), 0, z0 - 0.35), (x + 0.5 * (z0 > -2), 0, z0 + 0.35)], 0.016, normal=(0, 1, 0)), 0)
    # estalactites
    for i, x in enumerate((-4.5, -3.2, -2.0, -0.6, 0.8, 2.2, 3.5, 4.6)):
        h = 0.7 + 0.4 * ((i * 5) % 3)
        pb(g, c.cilindro((x, 3.4 - h, -2.6 - 0.5 * (i % 2)), h, 0.004, "rocha2", r_topo=0.2, segs=5), 0.010)
    # túnel escuro no centro, com moldura de ouro e gema no pedestal
    c.peca(g, c.poligonos([[(-0.9, 0, ZF - 0.1), (0.9, 0, ZF - 0.1), (0.9, 1.8, ZF - 0.1)] + [(0.9 * math.cos(a), 1.8 + 0.7 * math.sin(a), ZF - 0.1) for a in [i * math.pi / 10 for i in range(1, 11)]]], "preto"), 0)
    arco = [(0.95 * math.cos(a), 1.8 + 0.78 * math.sin(a), ZF - 0.08) for a in [math.pi - i * math.pi / 14 for i in range(15)]]
    c.peca(g, c.tubo([(-0.95, 0, ZF - 0.08)] + arco + [(0.95, 0, ZF - 0.08)], 0.045, segs=5, linhas="ouro"), 0.008)
    # tapete vermelho com borda dourada
    tap = c.cilindro((0, 0.0, 0.05), 0.02, 1.25, "vermelho", segs=36)
    c.mover(tap, escala=(1.15, 1, 0.66), pivo=(0, 0, 0.05))
    c.peca(g, tap, 0.008)
    borda = c.toro((0, 0.022, 0.05), 1.22, 0.02, "ouro", segs=36, segs_tubo=4)
    c.mover(borda, escala=(1.15, 1, 0.66), pivo=(0, 0, 0.05))
    c.peca(g, borda, 0)
    borda2 = c.toro((0, 0.022, 0.05), 0.98, 0.012, "ouro2", segs=32, segs_tubo=3)
    c.mover(borda2, escala=(1.15, 1, 0.66), pivo=(0, 0, 0.05))
    c.peca(g, borda2, 0)

    # ================================================= claraboia com céu por período + raio de luz
    wx, wy, wz = -3.5, 2.55, ZF + 0.05
    for per, ln in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        gg = c.grupo(f"janela_{per}", periodo=per)
        c.peca(gg, c.caixa((wx, wy, wz - 0.02), (1.1, 1.3, 0.04), ln), 0, luz=True)
    c.peca("janela_dia", c.cilindro((wx + 0.2, wy + 0.25, wz), 0.01, 0.2, "sol", eixo="z", segs=16), 0, luz=True)
    gg = c.grupo("sol_tarde", pivo=(wx - 0.1, wy - 0.2, wz), periodo="tarde")
    c.peca(gg, c.cilindro((wx - 0.1, wy - 0.2, wz), 0.01, 0.26, "sol", eixo="z", segs=18), 0, luz=True)
    c.oscilar(gg, "pos", "y", 0.04, ciclos=1)
    c.peca("janela_noite", c.cilindro((wx + 0.2, wy + 0.3, wz), 0.01, 0.2, "lua", eixo="z", segs=16), 0, luz=True)
    c.peca("janela_noite", c.cilindro((wx + 0.28, wy + 0.34, wz + 0.005), 0.01, 0.17, "ceu_noite", eixo="z", segs=16), 0, luz=True)
    for k, (dx, dy, q) in enumerate(((-0.3, 0.45, [20, 130]), (0.0, 0.0, [70, 190]), (-0.25, -0.35, [100, 220]))):
        brilho(c, f"estrela{k}", wx + dx, wy + dy, wz + 0.01, 0.06, "lua", q, periodo="noite", dur=8)
    # moldura de pedra da claraboia
    for i, (dx, dy, r) in enumerate(((-0.62, 0.0, 0.35), (0.62, 0.0, 0.35), (0.0, 0.72, 0.4), (0.0, -0.72, 0.35), (-0.5, 0.6, 0.3), (0.5, 0.6, 0.3))):
        pb("caverna", blob(c, (wx + dx, wy + dy, wz - 0.05), r, "rocha2", seed=70 + i, esc=(1, 1, 0.5), segs=6, aneis=4), 0.010)
    for per, ln, ax in (("dia", "fogo3", 0.14), ("tarde", "fogo2", 0.14), ("noite", "luar", 0.11)):
        gg = c.grupo(f"feixe_{per}", pivo=(wx, wy - 0.6, wz + 0.1), periodo=per)
        c.peca(gg, c.poligonos([[(wx - 0.4, wy - 0.6, wz + 0.2), (wx + 0.4, wy - 0.6, wz + 0.2), (wx + 2.1, 0.6, wz + 0.2), (wx + 0.9, 0.6, wz + 0.2)]], ln), 0, luz=True)
        c.oscilar_multi(gg, [("esc", "x", 0.10, 1, 0.0), ("rot", "z", 1.0, 1, 0.0)])
    for k in range(6):   # poeira dourada no feixe
        particula(c, f"poeira{k}", (wx + 0.5 + 0.22 * k, 1.5 - 0.15 * (k % 3), wz + 0.4), 0.022, "ouro_l", dy=-0.4 if k % 2 else 0.5, dx=0.18, off=k * 40, T=240, onda=(0.08, 2), forma="esfera")

    # ================================================= montanhas de moedas
    gm = c.grupo("montes")
    monte(c, "montes", -2.15, -2.45, 1.7, 1.45, 1.3, 3, 40, 6, lumps=2)
    monte(c, "montes", 2.15, -2.2, 1.8, 1.85, 1.4, 8, 44, 7, lumps=2)
    monte(c, "montes", 4.4, -1.2, 1.3, 0.9, 1.0, 12, 16, 3, lumps=2)
    monte(c, "montes", -4.4, -1.0, 1.2, 0.85, 0.9, 15, 14, 3, lumps=2)
    monte(c, "montes", 0.0, -3.6, 1.5, 0.75, 0.7, 19, 8, 2, lumps=1)
    # pilhas pequenas na frente
    for i, (x, z, s) in enumerate(((-1.45, 0.25, 0.55), (1.5, 0.35, 0.5), (-1.0, -1.35, 0.4), (1.2, -1.2, 0.45), (-3.0, 0.6, 0.5), (3.1, 0.7, 0.5))):
        monte(c, "montes", x, z, s * 1.2, s * 0.55, s, 30 + i, 5, 1, lumps=1)
    # lingotes empilhados
    for i, (x, y, z) in enumerate(((1.0, 0.07, -1.55), (1.38, 0.07, -1.55), (1.19, 0.2, -1.55), (-0.2, 0.07, -1.7), (0.18, 0.07, -1.7))):
        pb("montes", c.caixa((x, y, z), (0.34, 0.12, 0.2), "ouro", chanfro=0.025, rot=(0, 5 * (i % 3), 0)), 0.008)

    # ================================================= objetos nas pilhas: coroa, espadas, escudo, cálices, mapa
    g = c.grupo("tesouros")
    # coroa
    kx, ky, kz = -1.0, 1.28, -2.2
    pb(g, c.cilindro((kx, ky, kz), 0.12, 0.16, "ouro", r_topo=0.18, segs=10, tampa=False), 0.008)
    for k in range(6):
        a = 2 * math.pi * k / 6
        pb(g, cone(c, (kx + 0.17 * math.cos(a), ky + 0.12, kz + 0.17 * math.sin(a)), 0.13, 0.04, "ouro", segs=4), 0.005)
        pb(g, c.esfera((kx + 0.17 * math.cos(a), ky + 0.27, kz + 0.17 * math.sin(a)), 0.025, ["gr", "ga", "gv"][k % 3], segs=5, aneis=3), 0.0)
    pb(g, c.esfera((kx, ky + 0.06, kz + 0.175), 0.03, "gr", segs=5, aneis=3), 0.0)
    # espadas fincadas
    for i, (x, z, rot, h) in enumerate(((2.9, -1.2, 18, 1.2), (-0.35, -2.8, -14, 1.1), (3.2, -2.4, -25, 1.0))):
        base_y = 1.35 if i == 0 else 1.0
        e = Vector((math.sin(math.radians(rot)), math.cos(math.radians(rot)), 0.0))
        b0 = Vector((x, base_y, z))
        pb(g, c.cilindro(tuple(b0), h * 0.7, 0.045, "prata", r_topo=0.012, segs=4, eixo=tuple(e)), 0.007)
        g0 = b0 + e * (h * 0.0)
        pb(g, c.caixa(tuple(b0 + e * 0.02), (0.2, 0.04, 0.05), "ouro", rot=(0, 0, -rot)), 0.006)
        pb(g, c.cilindro(tuple(b0 - e * 0.28), 0.28, 0.025, "madeira", segs=5, eixo=tuple(e)), 0.005)
        pb(g, c.esfera(tuple(b0 - e * 0.3), 0.04, "ouro", segs=5, aneis=3), 0.004)
    # escudo
    sx, sy, sz = 1.05, 0.8, -1.62
    pb(g, c.cilindro((sx, sy, sz), 0.05, 0.3, "vermelho", segs=14, eixo=(0, 0.25, 1)), 0.010)
    pb(g, c.toro((sx, sy + 0.005, sz + 0.02), 0.29, 0.025, "ouro", segs=14, segs_tubo=4, rot=(75, 0, 0)), 0.0)
    c.peca(g, c.extrudar([(0, 0.2), (0.07, 0.04), (0.2, 0.0), (0.07, -0.04), (0, -0.2), (-0.07, -0.04), (-0.2, 0.0), (-0.07, 0.04)], 0.01, "ouro", origem=(sx, sy + 0.05, sz + 0.07), rot=(-14, 0, 0)), 0.0)
    # cálices
    for x, y, z, s in ((-1.55, 1.0, -1.9, 1.2), (1.45, 1.25, -1.5, 1.0), (-0.35, 0.58, -1.15, 0.9)):
        pb(g, taca(c, x, y, z, s), 0.007)
    # mapa do tesouro
    pb(g, c.caixa((-0.8, 0.07, -1.0), (0.3, 0.012, 0.22), "rosa" if False else "ouro_l", rot=(0, 25, 0)), 0.003)
    c.peca(g, c.tinta([(-0.9, 0.08, -1.0), (-0.84, 0.08, -0.96), (-0.78, 0.08, -1.02), (-0.7, 0.08, -0.97)], 0.012, normal=(0, 1, 0), linha="vermelho", afasta=0.0), 0)
    # vasos de cobre
    for x, z, s in ((-3.3, -0.6, 1.0), (3.5, -0.4, 1.1)):
        c.peca(g, c.tubo([(x, 0, z), (x, 0.12 * s, z), (x, 0.3 * s, z), (x, 0.5 * s, z), (x, 0.62 * s, z), (x, 0.7 * s, z)], [0.1 * s, 0.17 * s, 0.2 * s, 0.14 * s, 0.09 * s, 0.12 * s], segs=9, linhas="cobre"), 0.010)
        for k in range(4):
            a = k * 1.6
            pb(g, moeda(c, g, (x + 0.1 * math.cos(a), 0.74 * s, z + 0.1 * math.sin(a)), (0.3 * math.cos(a), 1, 0.3 * math.sin(a)), 0.07, "ouro"), 0.0)
    # armadura (estátua) à esquerda
    ax, az = -3.55, -1.5
    arm = [c.esfera((ax, 1.25, az), 0.14, "prata", segs=8, aneis=5), c.caixa((ax, 0.85, az), (0.32, 0.5, 0.22), "prata", chanfro=0.05),
           c.caixa((ax - 0.12, 0.38, az), (0.12, 0.7, 0.14), "prata", chanfro=0.03), c.caixa((ax + 0.12, 0.38, az), (0.12, 0.7, 0.14), "prata", chanfro=0.03),
           c.caixa((ax - 0.28, 0.88, az), (0.1, 0.4, 0.12), "prata", chanfro=0.03, rot=(0, 0, 14)), c.caixa((ax + 0.28, 0.88, az), (0.1, 0.4, 0.12), "prata", chanfro=0.03, rot=(0, 0, -14)),
           cone(c, (ax, 1.34, az), 0.22, 0.03, "vermelho", segs=4, eixo=(0, 1, -0.3))]
    c.peca(g, c.juntar_obs(arm), 0.010)
    c.peca(g, c.caixa((ax, 1.26, az + 0.12), (0.17, 0.03, 0.02), "preto"), 0)

    # ================================================= baús (um abre: evento) com gemas
    for nome, (bx, bz), aberto in (("bau_a", (-1.6, -0.75), True), ("bau_b", (1.8, -0.7), False)):
        gg = c.grupo(nome + "_base")
        c.peca(gg, c.caixa((bx, 0.17, bz), (0.52, 0.34, 0.34), "madeira", chanfro=0.02), 0.010)
        c.peca(gg, c.caixa((bx, 0.17, bz + 0.172), (0.55, 0.06, 0.02), "ouro"), 0.0)
        for dx in (-0.2, 0.2):
            c.peca(gg, c.caixa((bx + dx, 0.17, bz + 0.172), (0.05, 0.36, 0.02), "ouro"), 0.0)
        c.peca(gg, c.caixa((bx, 0.3, bz + 0.176), (0.06, 0.08, 0.02), "ouro", chanfro=0.01), 0.004)
        c.peca(gg, blob(c, (bx, 0.36, bz), 0.24, "ouro2", seed=200 + int(bx * 10), esc=(1.0, 0.55, 0.7), segs=7, aneis=4), 0.0)
        for i in range(7):
            a = i * 0.9 + bx
            pb(nome + "_conteudo", moeda(c, gg, (bx + 0.16 * math.cos(a), 0.5 + 0.03 * (i % 3), bz + 0.1 * math.sin(a)), (0.3 * math.cos(a), 1, 0.3 * math.sin(a)), 0.075, "ouro"), 0.0)
        for i, ln in enumerate(("gr", "ga", "gv", "gr")):
            pb(nome + "_conteudo", c.esfera((bx - 0.15 + 0.1 * i, 0.52 + 0.02 * (i % 2), bz + 0.05 * ((-1) ** i)), 0.05, ln, segs=5, aneis=3), 0.004)
        c.peca(nome + "_conteudo", c.tubo([(bx - 0.2, 0.5, bz + 0.1), (bx - 0.1, 0.45, bz + 0.2), (bx + 0.05, 0.40, bz + 0.22), (bx + 0.14, 0.30, bz + 0.19)], 0.012, segs=4, linhas="ouro"), 0.0)
        tp = c.grupo(nome + "_tampa", pivo=(bx, 0.34, bz - 0.17))
        t = c.cilindro((bx - 0.26, 0.34, bz), 0.52, 0.17, "madeira", eixo="x", segs=10)
        c.mover(t, escala=(1, 0.75, 1.0), pivo=(bx, 0.34, bz))
        c.peca(tp, t, 0.009)
        c.peca(tp, c.caixa((bx, 0.34, bz), (0.53, 0.03, 0.35), "madeira"), 0.0)
        c.peca(tp, c.caixa((bx, 0.34 + 0.06, bz + 0.17), (0.07, 0.06, 0.02), "ouro"), 0.0)
        if nome == "bau_a":   # abre mais e fecha (evento)
            c.chaves_multi(tp, {("rot", "x"): [(0, -70), (30, -70), (46, -100), (60, -100), (80, -70), (LOOP, -70)]}, interp="LINEAR")
            c.peca(nome + "_conteudo", c.esfera((bx, 0.62, bz), 0.001, "ouro", segs=3, aneis=2), 0)
        else:
            c.chaves_multi(tp, {("rot", "x"): [(0, -62), (LOOP, -62)]})
    brilho(c, "brilho_bau_a0", -1.7, 0.72, -0.55, 0.12, "ouro_l", [34, 55, 150], dur=8)
    brilho(c, "brilho_bau_a1", -1.45, 0.62, -0.55, 0.09, "ouro_l", [44, 62], dur=8)
    brilho(c, "brilho_bau_b0", 1.9, 0.7, -0.5, 0.11, "ouro_l", [100, 200], dur=8)

    # ================================================= gema gigante girando no pedestal
    gx, gz = 0.0, -3.2
    g = c.grupo("pedestal")
    c.peca(g, c.cilindro((gx, 0, gz), 0.6, 0.38, "rocha2", r_topo=0.28, segs=8), 0.012)
    c.peca(g, c.cilindro((gx, 0.6, gz), 0.06, 0.34, "ouro", segs=8), 0.006)
    g = c.grupo("gema_gigante", pivo=(gx, 1.35, gz))
    c.peca(g, cristal(c, (gx, 1.35, gz), 0.55, 0.3, "gr", segs=6, ponta=0.02), 0.012)
    c.peca(g, cristal(c, (gx, 1.35, gz), 0.45, 0.3, "gr", rot=(0, 0, 180), segs=6, ponta=0.02), 0.012)
    c.peca(g, cristal(c, (gx, 1.35, gz + 0.02), 0.4, 0.12, "fogo1", segs=6, ponta=0.02), 0, luz=True)
    c.peca(g, cristal(c, (gx, 1.35, gz + 0.02), 0.3, 0.12, "fogo1", rot=(0, 0, 180), segs=6, ponta=0.02), 0, luz=True)
    c.girar(g, "y", 1)
    gp = c.grupo("gema_pulso", pivo=(gx, 1.35, gz))
    c.peca(gp, c.toro((gx, 1.35, gz), 0.55, 0.012, "ouro_l", segs=20, segs_tubo=3, rot=(80, 0, 0)), 0, luz=True)
    c.oscilar_multi(gp, [("esc", "xyz", 0.1, 3, 0.0), ("rot", "z", 8, 1, 0.0)])
    brilho(c, "brilho_gema0", -0.35, 1.7, gz + 0.35, 0.13, "ouro_l", [10, 90, 170], dur=9)
    brilho(c, "brilho_gema1", 0.4, 1.15, gz + 0.35, 0.10, "ouro_l", [50, 130, 210], dur=9)

    # ================================================= tochas, bandeiras, lustre, candelabro
    for k, (x, y) in enumerate(((-1.25, 1.9), (1.25, 1.9), (-4.4, 2.1), (4.2, 2.2))):
        gg = c.grupo(f"tocha{k}_base")
        c.peca(gg, c.cilindro((x, y - 0.3, ZF + 0.12), 0.5, 0.045, "madeira", r_topo=0.05, segs=6), 0.008)
        c.peca(gg, c.cilindro((x, y + 0.16, ZF + 0.12), 0.1, 0.09, "prata", r_topo=0.11, segs=8), 0.007)
        c.peca(gg, c.caixa((x, y - 0.1, ZF + 0.05), (0.1, 0.1, 0.16), "prata", chanfro=0.02), 0.005)
        chama(c, f"tocha{k}", (x, y + 0.24, ZF + 0.12), 0.38, 0.12, ("fogo1", "fogo2", "fogo3"), fase=k * 0.2, ciclos=8)
        particula(c, f"fagulha{k}", (x, y + 0.5, ZF + 0.12), 0.02, "fogo2", dy=0.8, dx=0.1 * (1 if k % 2 else -1), off=k * 55, T=120, onda=(0.05, 3), forma="estrela")
    for k, (x, ln) in enumerate(((-1.7, "vermelho"), (1.7, "roxo"))):
        gg = c.grupo(f"bandeira{k}", pivo=(x, 2.9, ZF + 0.18))
        def pano(u, v, x=x):
            return (x + (u - 0.5) * 0.7, 2.9 - v * (1.6 + 0.2 * abs(u - 0.5) * -4 * (v > 0.85)), ZF + 0.18 + 0.035 * math.sin(v * 5 + u * 2))
        c.peca(gg, c.solidify(c.folha(pano, 4, 8, ln), 0.02), 0.008)
        c.peca(gg, c.cilindro((x, 2.95, ZW + 0.6), 0.02, 0.17, "ouro", eixo="z", segs=10), 0.0) if False else None
        c.peca(gg, c.cilindro((x, 2.2, ZF + 0.22), 0.015, 0.2, "ouro", eixo="z", segs=12), 0, luz=False)
        c.oscilar_multi(gg, [("rot", "z", 3, 1, k * 0.4), ("rot", "x", 4, 2, k * 0.2)])
    # lustre dourado balançando
    lx, ly, lz = 0.9, 3.3, -1.4
    g = c.grupo("lustre", pivo=(lx, ly, lz))
    c.peca(g, c.cilindro((lx, ly - 0.9, lz), 0.9, 0.01, "prata", segs=4), 0)
    c.peca(g, c.toro((lx, ly - 0.95, lz), 0.38, 0.03, "ouro", segs=16, segs_tubo=4), 0.006)
    for k in range(5):
        a = 2 * math.pi * k / 5
        c.peca(g, c.cilindro((lx + 0.38 * math.cos(a), ly - 0.95, lz + 0.38 * math.sin(a)), 0.12, 0.022, "ouro_l", segs=5), 0.0, luz=True)
    c.peca(g, c.esfera((lx, ly - 1.05, lz), 0.07, "ouro", segs=6, aneis=4), 0.005)
    c.oscilar(g, "rot", "z", 3.5, ciclos=1)
    gg = c.grupo("lustre_chamas", pivo=(lx, ly, lz))
    for k in range(5):
        a = 2 * math.pi * k / 5
        c.peca(gg, c.tubo([(lx + 0.38 * math.cos(a), ly - 0.83, lz + 0.38 * math.sin(a)), (lx + 0.38 * math.cos(a), ly - 0.76, lz + 0.38 * math.sin(a)), (lx + 0.38 * math.cos(a), ly - 0.7, lz + 0.38 * math.sin(a))],
                         [0.025, 0.02, 0.002], segs=5, linhas="fogo2", tampa1=False), 0, luz=True)
    c.oscilar_multi(gg, [("rot", "z", 3.5, 1, 0.0), ("esc", "y", 0.12, 6, 0.0)])
    # candelabro sobre a pilha da direita
    cx_, cy_, cz_ = 2.6, 1.95, -1.55
    g = c.grupo("candelabro")
    c.peca(g, c.cilindro((cx_, cy_, cz_), 0.4, 0.04, "ouro", r_topo=0.025, segs=6), 0.006)
    c.peca(g, c.cilindro((cx_, cy_, cz_), 0.03, 0.1, "ouro", segs=8), 0.005)
    for dx in (-0.14, 0.0, 0.14):
        c.peca(g, c.tubo([(cx_, cy_ + 0.26, cz_), (cx_ + dx, cy_ + 0.3, cz_), (cx_ + dx, cy_ + 0.4, cz_)], 0.012, segs=4, linhas="ouro"), 0.0)
        c.peca(g, c.cilindro((cx_ + dx, cy_ + 0.4, cz_), 0.08, 0.02, "branco" if False else "ouro_l", segs=5), 0.0, luz=True)
    for k, dx in enumerate((-0.14, 0.0, 0.14)):
        chama(c, f"vela{k}", (cx_ + dx, cy_ + 0.48, cz_), 0.14, 0.035, ("fogo1", "fogo2", "fogo3"), ciclos=6, fase=k * 0.3)

    # ================================================= eventos: moeda rolando, moeda caindo, avalanche, ratinho ladrão
    # moeda que rola morro abaixo (monte da direita)
    g = c.grupo("moeda_rola", pivo=(1.5, 2.0, -0.95))
    c.peca(g, c.cilindro((1.5, 2.0, -0.95 - 0.017), 0.034, 0.12, "ouro", eixo="z", segs=12), 0.006)
    c.peca(g, c.cilindro((1.5, 2.0, -0.95 + 0.012), 0.008, 0.075, "ouro2", eixo="z", segs=10), 0)
    xs, ys = [], []
    for q in range(0, 61, 3):
        u = q / 60.0
        xs.append((40 + q, -1.15 * u - 0.1 * math.sin(u * 3)))
        ys.append((40 + q, -(1.85 * u) + 0.0))
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (40, 0)] + xs[1:] + [(LOOP, xs[-1][1])],
                       ("pos", "y"): [(0, 0), (40, 0)] + ys[1:] + [(LOOP, ys[-1][1])],
                       ("rot", "z"): [(0, 0), (40, 0), (100, 1080), (LOOP, 1080)],
                       ("vis", "xyz"): [(0, 0), (40, 1), (100, 0), (LOOP, 0)]}, interp="LINEAR")
    # moeda que cai do teto e faz faíscas
    g = c.grupo("moeda_cai", pivo=(0.55, 3.2, -0.2))
    c.peca(g, c.cilindro((0.55, 3.2, -0.2 - 0.017), 0.034, 0.1, "ouro", eixo="z", segs=12), 0.006)
    c.chaves_multi(g, {("pos", "y"): [(0, 0), (150, 0), (166, -2.95), (LOOP, -2.95)],
                       ("rot", "z"): [(0, 0), (150, 0), (166, 540), (LOOP, 540)],
                       ("rot", "y"): [(0, 0), (150, 0), (166, 80), (LOOP, 80)],
                       ("vis", "xyz"): [(0, 0), (150, 1), (167, 0), (LOOP, 0)]}, interp="LINEAR")
    brilho(c, "impacto", 0.55, 0.32, -0.15, 0.22, "ouro_l", [168], dur=10)
    # avalanche de moedas no monte da esquerda
    for k in range(3):
        gg = c.grupo(f"avalanche{k}", pivo=(-2.0 + 0.25 * k, 1.35 - 0.1 * k, -1.3))
        c.peca(gg, c.cilindro((-2.0 + 0.25 * k, 1.35 - 0.1 * k, -1.3 - 0.015), 0.03, 0.085, "ouro", eixo="z", segs=8), 0.0)
        q0 = 190 + k * 7
        c.chaves_multi(gg, {("pos", "x"): [(0, 0), (q0, 0), (q0 + 26, -0.6 - 0.15 * k), (LOOP, -0.6 - 0.15 * k)],
                            ("pos", "y"): [(0, 0), (q0, 0), (q0 + 12, -0.35), (q0 + 26, -0.85), (LOOP, -0.85)],
                            ("rot", "z"): [(0, 0), (q0, 0), (q0 + 26, 400 + 60 * k), (LOOP, 400 + 60 * k)],
                            ("vis", "xyz"): [(0, 0), (q0, 1), (q0 + 27, 0), (LOOP, 0)]}, interp="LINEAR")
    # ratinho ladrão com moeda
    mx, my, mz = 2.6, 0.0, -0.9
    g = c.grupo("rato", pivo=(mx, 0.0, mz))
    rt = [c.esfera((mx, 0.09, mz), 0.085, "rato", segs=8, aneis=5, escala=(1.4, 0.95, 0.85)),
          c.esfera((mx - 0.11, 0.1, mz), 0.055, "rato", segs=7, aneis=4, escala=(1.2, 1, 0.9)),
          c.esfera((mx - 0.16, 0.1, mz), 0.015, "rosa", segs=4, aneis=3)]
    c.peca(g, c.juntar_obs(rt), 0.006)
    for dz in (-0.04, 0.04):
        c.peca(g, c.cilindro((mx - 0.09, 0.15, mz + dz), 0.01, 0.028, "rosa", eixo="z", segs=6), 0.003)
        c.peca(g, c.esfera((mx - 0.14, 0.12, mz + dz * 1.1), 0.01, "preto", segs=4, aneis=3), 0)
    c.peca(g, c.tubo([(mx + 0.1, 0.07, mz), (mx + 0.2, 0.04, mz), (mx + 0.3, 0.07, mz + 0.03), (mx + 0.36, 0.04, mz + 0.08)], 0.008, segs=4, linhas="rosa"), 0.0)
    c.peca(g, c.cilindro((mx - 0.02, 0.18, mz - 0.015), 0.03, 0.065, "ouro", eixo="z", segs=10), 0.005)
    ks_x = [(0, 0), (120, 0)]
    ks_y = [(0, 0), (120, 0)]
    for q in range(120, 221, 5):
        u = (q - 120) / 100.0
        ks_x.append((q, -4.6 * u))
        ks_y.append((q, 0.03 if (q // 5) % 2 else 0.0))
    ks_x.append((LOOP, -4.6)); ks_y.append((LOOP, 0))
    c.chaves_multi(g, {("pos", "x"): ks_x, ("pos", "y"): ks_y, ("vis", "xyz"): [(0, 0), (120, 1), (221, 0), (LOOP, 0)]}, interp="LINEAR")
    # brilhos no ouro
    spots = [(-2.4, 1.3, -1.3, [15, 125]), (-1.2, 0.95, -1.4, [45, 170]), (-2.9, 0.6, -1.0, [95, 205]), (2.0, 1.5, -1.0, [20, 140]), (2.8, 1.0, -0.8, [60, 185]),
             (1.3, 1.9, -1.9, [110, 225]), (3.6, 0.7, -0.5, [75, 160]), (-3.8, 0.55, -0.4, [30, 150]), (0.3, 0.45, -3.2, [55, 195])]
    for k, (x, y, z, q) in enumerate(spots):
        brilho(c, f"brilho{k}", x, y, z, 0.11 + 0.03 * (k % 2), "ouro_l", q, dur=8)
    for k, (x, y, z, q) in enumerate(((-1.25, 2.55, ZF + 0.2, [40, 180]), (1.25, 2.55, ZF + 0.2, [90, 220]), (-0.6, 1.0, -1.4, [20, 130]), (0.9, 0.95, -1.4, [70, 200]),
                                      (-3.0, 0.9, -1.0, [50, 160]), (3.3, 1.2, -1.0, [110, 235]))):
        brilho(c, f"brilho_n{k}", x, y, z, 0.14, "ouro_l", q, periodo="noite", dur=9)
    descarregar(c)

    c.ancora("parede", (2.9, 2.3, ZF + 0.1), 0.6)
    c.ancora("teto", (0.0, 2.9, -2.6), 4.2)
    c.ancora("chao_e", (-3.0, 0.0, 0.9), 0.8)
    c.ancora("chao_d", (3.0, 0.0, 0.8), 0.8)
    c.ancora("mesa", (0.0, 0.66, gz), 0.45)
    c.ancora("porta", (0.0, 2.75, ZF - 0.05), 0.45)


def main():
    a = args_padrao("lazer_dragao_tesouro")
    c = Cena("lazer_dragao_tesouro", PALETA)
    construir(c)
    exportar(c, a.saida)


if __name__ == "__main__":
    main()
