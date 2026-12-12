#!/usr/bin/env python3
"""Lazer do Pinguim Surfista: PRAIA TROPICAL.

Areia com castelo de areia (bandeirinha), guarda-sol listrado com toalha, pranchas fincadas, palmeiras balançando
(um coco cai e quica), quiosque de sucos com letreiro, lanternas e tochas que acendem à noite, mar com ondas que
quebram na praia, espuma avançando e recuando, veleiro boiando, ilha ao fundo, sol com raios girando, gaivotas
voando, pipa de rabo ondulando, bola que quica e caranguejo que atravessa de lado; EVENTO: gaivota-surfista pegando
onda. Céu por período (nuvens, sol alto, pôr do sol laranja, lua e estrelas).

  /tmp/bvenv/bin/python tools/cenarios/lazer_pinguim_surfista.py -o /tmp/cenarios/lazer_pinguim_surfista.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, plano, tons  # noqa: E402
from _pinguim_comum import estrela4  # noqa: E402

PALETA = {
    "areia": tons("F4DA9E", 0.12, 0.26, 0.0),
    "areia2": tons("D9B67A", 0.14, 0.28, 0.0),
    "agua": tons("2FB9D9", 0.18, 0.34, 0.30),
    "agua2": tons("1E8CC4", 0.18, 0.34, 0.25),
    "espuma": tons("FFFFFF", 0.10, 0.22, 0.0),
    "ceu_dia": plano("7FD6F5"), "ceu_dia2": plano("CFF3FF"),
    "ceu_tarde": plano("F9885A"), "ceu_tarde2": plano("FFC77A"),
    "ceu_noite": plano("141E55"), "ceu_noite2": plano("2A3F8A"),
    "sol": plano("FFE07A"), "lua": plano("FFF6CF"), "nuvem": plano("FFFFFF"),
    "tronco": tons("A8703F", 0.20, 0.36, 0.0),
    "tronco2": tons("7A4A28", 0.20, 0.36, 0.0),
    "folha": tons("3FAE5A", 0.22, 0.40, 0.25),
    "vermelho": tons("E5483C", 0.18, 0.34, 0.25),
    "madeira": tons("C48A55", 0.20, 0.36, 0.18),
    "palha": tons("E0B04A", 0.20, 0.36, 0.2),
    "coral": tons("FF7A5C", 0.18, 0.34, 0.25),
    "turquesa": tons("2EC4C0", 0.18, 0.34, 0.25),
    "amarelo": tons("FFD23F", 0.16, 0.30, 0.25),
    "rosa": tons("F29BB5", 0.16, 0.30, 0.22),
    "laranja": tons("FF8A3D", 0.18, 0.34, 0.25),
    "luz": plano("FFD25A"),
}

ZS = -2.0   # linha d'água


def ceu(c):
    for per, (a, b) in (("dia", ("ceu_dia", "ceu_dia2")), ("tarde", ("ceu_tarde", "ceu_tarde2")),
                        ("noite", ("ceu_noite", "ceu_noite2"))):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 6.0, -11.0), (50, 18, 0.2), a), 0, luz=True)
        c.peca(g, c.caixa((0, 0.5, -10.9), (50, 3.0, 0.2), b), 0, luz=True)
        c.peca(g, c.caixa((0, 2.3, -10.9), (50, 0.9, 0.2), b), 0, luz=True)
    g = c.grupo("sol_dia", pivo=(1.5, 3.4, -10.5), periodo="dia")
    c.peca(g, c.cilindro((1.5, 3.4, -10.5), 0.05, 0.7, "sol", eixo="z", segs=24), 0, luz=True)
    g = c.grupo("sol_raios", pivo=(1.5, 3.4, -10.45), pai="sol_dia")
    for k in range(12):
        a = 2 * math.pi * k / 12
        r0, r1 = 0.9, 1.35 if k % 2 == 0 else 1.15
        c.peca(g, c.poligonos([[(1.5 + r0 * math.cos(a - 0.1), 3.4 + r0 * math.sin(a - 0.1), -10.45),
                                (1.5 + r1 * math.cos(a), 3.4 + r1 * math.sin(a), -10.45),
                                (1.5 + r0 * math.cos(a + 0.1), 3.4 + r0 * math.sin(a + 0.1), -10.45)]], "sol"), 0, luz=True)
    c.girar(g, "z", -1)
    g = c.grupo("sol_tarde", pivo=(-0.6, 0.9, -10.5), periodo="tarde")
    c.peca(g, c.cilindro((-0.6, 0.9, -10.5), 0.05, 1.3, "sol", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    # reflexo do sol no mar (tarde)
    g = c.grupo("reflexo_tarde", pivo=(-0.6, 0, -6), periodo="tarde")
    for k in range(7):
        c.peca(g, c.tinta([(-0.6 - 0.9 + 0.1 * k - 0.4 * (k % 2), -0.04, -3.0 - 0.9 * k),
                           (-0.6 + 0.9 - 0.1 * k + 0.4 * (k % 2), -0.04, -3.0 - 0.9 * k)], 0.07 - 0.006 * k, normal=(0, 1, 0), linha="sol"), 0,
               luz=True)
    c.oscilar(g, "esc", "x", 0.12, ciclos=4)
    g = c.grupo("lua_noite", pivo=(1.2, 3.6, -10.5), periodo="noite")
    c.peca(g, c.cilindro((1.2, 3.6, -10.5), 0.05, 0.6, "lua", eixo="z", segs=24), 0, luz=True)
    c.peca(g, c.cilindro((1.4, 3.72, -10.45), 0.05, 0.5, "ceu_noite", eixo="z", segs=24), 0, luz=True)
    rng = random.Random(4)
    for k in range(3):
        g = c.grupo(f"estrelas{k}", pivo=(0, 4.5, -10.4), periodo="noite")
        for _ in range(9):
            estrela4(c, g, rng.uniform(-8, 8), rng.uniform(1.4, 7.0), -10.4, rng.uniform(0.06, 0.14), "lua")
        c.oscilar(g, "esc", "xyz", 0.35, ciclos=[2, 3, 4][k], fase=k * 0.3)
    for k, (y, x0, esc) in enumerate(((3.6, -4.5, 1.0), (2.4, 2.0, 0.8), (4.3, 6.0, 1.2))):
        g = c.grupo(f"nuvem{k}", pivo=(x0, y, -9.0))
        bolas = [c.esfera((x0 + dx * esc, y + dy * esc, -9.0), r * esc, "nuvem", segs=8, aneis=4, escala=(1.5, 0.9, 0.3))
                 for dx, dy, r in ((0, 0, 0.55), (0.65, -0.1, 0.42), (-0.65, -0.1, 0.40), (0.2, 0.28, 0.38))]
        c.peca(g, c.juntar_obs(bolas), 0)
        c.oscilar(g, "pos", "x", 1.4 + 0.3 * k, ciclos=1, fase=k * 0.3)


def terreno(c):
    c.grupo("chao")
    c.peca("chao", c.caixa((0, -0.25, 0.2), (44, 0.5, 4.4), "areia"), 0, plano=True)    # areia z -2.0..2.4
    c.peca("chao", c.caixa((0, -0.255, -1.88), (44, 0.5, 0.4), "areia2"), 0, plano=True)  # areia molhada
    c.peca("chao", c.caixa((0, -0.35, -6.0), (44, 0.6, 8.0), "agua"), 0, plano=True)       # mar (topo y=-0.05)
    c.peca("chao", c.caixa((0, -0.046, -9.0), (44, 0.012, 2.6), "agua2"), 0, plano=True)
    # linhas de brilho no mar
    for k in range(34):
        x = -8 + 0.5 * k + 0.2 * ((k * 7) % 3)
        z = -3.2 - 0.55 * ((k * 5) % 10)
        c.peca("chao", c.tinta([(x, -0.04, z), (x + 0.4, -0.04, z + 0.02)], 0.02, normal=(0, 1, 0), linha="espuma"), 0)
    # pegadas / marcas de areia
    for k in range(6):
        c.peca("chao", c.tinta([(-2.6 + 0.9 * k, 0.0, 1.5 + 0.2 * math.sin(k)), (-2.3 + 0.9 * k, 0.0, 1.45 + 0.2 * math.sin(k))], 0.03,
                               normal=(0, 1, 0), linha="areia2"), 0)
    for k in range(5):
        x = -2.8 + 1.4 * k
        c.peca("chao", c.tinta([(x, 0.0, 0.9), (x + 0.2, 0.0, 0.93), (x + 0.4, 0.0, 0.9)], 0.015, normal=(0, 1, 0), linha="areia2"), 0)
    # pegadas de nadadeira (do mar até perto do mascote)
    for k in range(11):
        t = k / 10
        x = -2.4 + 2.0 * t + 0.14 * (1 if k % 2 else -1)
        z = -1.55 + 2.1 * t + 0.0
        pr = c.cilindro((x, 0.0, z), 0.004, 0.05, "areia2", segs=6)
        c.mover(pr, escala=(1.0, 1.0, 1.6), pivo=(x, 0, z), rot=(0, -30 + 0 * k, 0))
        c.peca("chao", pr, 0)
    # estrelas-do-mar e conchas
    for (x, z, rot, lin) in ((-0.7, 1.2, 10, "coral"), (1.6, 0.5, 40, "rosa"), (-2.1, -0.3, 70, "coral")):
        pts = []
        for i in range(10):
            a = math.radians(rot + 36 * i + 90)
            r = 0.12 if i % 2 == 0 else 0.05
            pts.append((x + r * math.cos(a), 0.004, z - r * math.sin(a)))
        c.peca("chao", c.poligonos([pts], lin), 0)
    for (x, z) in ((0.8, 0.9), (-1.8, 0.7), (2.4, 0.3)):
        c.peca("chao", c.cilindro((x, 0, z), 0.035, 0.04, "espuma", segs=6, r_topo=0.006), 0.004)
    # ilha ao fundo
    c.grupo("ilha")
    c.peca("ilha", c.esfera((-2.6, -0.1, -8.4), 1.2, "folha", segs=10, aneis=5, escala=(1.6, 0.9, 0.8)), 0.012)
    c.peca("ilha", c.esfera((-2.2, 0.1, -8.2), 0.5, "areia", segs=8, aneis=4, escala=(2.0, 0.6, 0.8)), 0.006)
    for dx in (-0.4, 0.3, 0.9):
        c.peca("ilha", c.tubo([(-2.6 + dx, 0.5, -8.3), (-2.55 + dx, 1.05, -8.3), (-2.4 + dx, 1.5, -8.3)], 0.04, segs=5,
                              linhas="tronco2"), 0.006)
        for k in range(4):
            a = math.radians(k * 90 + 45 * (dx > 0))
            c.peca("ilha", c.cilindro((-2.4 + dx, 1.5, -8.3), 0.38, 0.06, "folha", segs=4, r_topo=0.002,
                                      eixo=(math.cos(a), -0.25, math.sin(a))), 0.006)


def palmeira(c, nome, x, z, h, incl, esc=1.0, fase=0.0, cocos=True):
    n = 8
    caminho = [(x + incl * (i / (n - 1)) ** 2 * h, h * i / (n - 1), z) for i in range(n)]
    rr = [0.075 * esc - 0.03 * esc * i / (n - 1) for i in range(n)]
    c.grupo(f"{nome}_tronco")
    c.peca(f"{nome}_tronco", c.tubo(caminho, rr, segs=7, linhas=["tronco", "tronco2"] * 4), 0.010)
    tx, ty, tz = caminho[-1]
    g = c.grupo(nome, pivo=(tx, ty, tz))
    rng = random.Random(int(x * 100) + 3)
    for k in range(7):
        a = 360 * k / 7 + rng.uniform(-10, 10)
        L = (0.62 + 0.1 * rng.random()) * esc
        pts = [(0, 0), (0.25 * L, -0.045 * L), (0.55 * L, -0.07 * L), (0.85 * L, -0.07 * L), (L, -0.13 * L),
               (0.82 * L, 0.04 * L), (0.5 * L, 0.10 * L), (0.22 * L, 0.075 * L)]
        leaf = c.extrudar(pts, 0.012, "folha", plano="xy", origem=(tx, ty, tz), linha_lado="folha")
        c.mover(leaf, rot=(rng.uniform(-35, 35), -a, 28 + rng.uniform(-8, 8)), pivo=(tx, ty, tz))
        c.peca(g, leaf, 0.006)
    if cocos:
        for dx, dz in ((0.05, 0.03), (-0.04, 0.05), (0.0, -0.05)):
            c.peca(g, c.esfera((tx + dx, ty - 0.05, tz + dz), 0.045 * esc, "tronco2", segs=7, aneis=4), 0.004)
    c.oscilar_multi(g, [("rot", "z", 2.6, 1, fase), ("rot", "x", 1.6, 2, fase + 0.2)])
    return tx, ty, tz


def praia(c):
    # palmeiras
    palmeira(c, "palmeira_a", -1.60, -1.55, 1.35, 0.30, 1.0, 0.0)
    palmeira(c, "palmeira_b", 2.55, -1.8, 1.5, -0.25, 1.1, 0.4)
    palmeira(c, "palmeira_c", -3.5, -1.7, 1.25, 0.2, 0.95, 0.7)
    palmeira(c, "palmeira_d", 4.1, -1.2, 1.1, -0.2, 0.9, 0.2)
    # coco que cai (EVENTO): cai da palmeira A, quica e some
    tx, ty, tz = -1.60 + 0.30 * 1.35 * 1.0, 1.35, -1.55
    g = c.grupo("coco_cai", pivo=(tx + 0.0, ty - 0.1, tz + 0.1))
    c.peca(g, c.esfera((tx, ty - 0.1, tz + 0.1), 0.055, "tronco2", segs=8, aneis=5), 0.005)
    c.peca(g, c.esfera((tx - 0.02, ty - 0.085, tz + 0.15), 0.012, "preto", segs=4, aneis=3), 0)
    q = lambda a: a  # noqa: E731
    caindo = [(0, 0.0), (160, 0.0), (162, 0.0)]
    ys = [(0, 0.0), (165, 0.0)]
    # queda 165->185 (altura ~1.25), quique 185->195 (0.25) -> 205 repouso
    for f in range(166, 186, 2):
        t = (f - 165) / 20
        ys.append((f, -1.25 * t * t))
    for f in range(186, 198, 2):
        t = (f - 186) / 12
        ys.append((f, -1.25 + 0.25 * 4 * t * (1 - t)))
    ys += [(200, -1.25), (224, -1.25), (225, 0.0), (LOOP, 0.0)]
    xs = [(0, 0), (165, 0), (200, 0.35), (224, 0.35), (225, 0), (LOOP, 0)]
    esc = [(0, 1), (222, 1), (224, 0.001), (226, 0.001), (230, 1), (LOOP, 1)]
    c.chaves_multi(g, {("pos", "y"): ys, ("pos", "x"): xs, ("esc", "xyz"): esc,
                       ("rot", "z"): [(0, 0), (165, 0), (200, -300), (LOOP, -300)]}, interp="LINEAR")

    # castelo de areia com bandeirinha
    cx, cz = -0.98, -0.95
    c.grupo("castelo")
    c.peca("castelo", c.cilindro((cx, 0, cz), 0.20, 0.22, "areia", segs=10, r_topo=0.18), 0.008)
    for dx, dz in ((-0.2, -0.06), (0.2, -0.06), (-0.12, 0.14), (0.12, 0.14)):
        c.peca("castelo", c.cilindro((cx + dx, 0, cz + dz), 0.27, 0.075, "areia", segs=8, r_topo=0.065), 0.006)
        c.peca("castelo", c.cilindro((cx + dx, 0.27, cz + dz), 0.06, 0.07, "areia", segs=8, r_topo=0.002), 0.004)
    c.peca("castelo", c.cilindro((cx, 0.2, cz), 0.16, 0.12, "areia2", segs=8, r_topo=0.10), 0.006)
    c.peca("castelo", c.cilindro((cx, 0.36, cz), 0.16, 0.003, "madeira", segs=4), 0.003)
    g = c.grupo("bandeira_castelo", pivo=(cx, 0.50, cz))

    def ond(s, t):
        return (cx + s * 0.16, 0.52 - t * 0.07 + 0.01 * math.sin(s * 9), cz + 0.02 * math.sin(s * 8))
    c.peca(g, c.solidify(c.folha(ond, 5, 1, "vermelho"), 0.006), 0.004)
    c.oscilar_multi(g, [("rot", "y", 14, 4, 0.0)])

    # guarda-sol listrado + toalha + bola
    ux, uz = 1.20, -1.05
    c.grupo("guardasol")
    c.peca("guardasol", c.cilindro((ux, 0, uz), 1.12, 0.017, "madeira", segs=6), 0.005)
    c.peca("guardasol", c.caixa((ux + 0.15, 0.004, uz + 0.45), (0.78, 0.008, 0.40), "turquesa", rot=(0, -10, 0)), 0.0, plano=True)
    for k in range(5):
        c.peca("guardasol", c.caixa((ux + 0.15 - 0.30 + 0.15 * k + 0.0, 0.011, uz + 0.45 + 0.0), (0.04, 0.004, 0.38), "espuma",
                                    rot=(0, -10, 0)), 0.0)
    g = c.grupo("guardasol_copa", pivo=(ux, 1.12, uz), pai="guardasol")
    n = 8
    R1, R2, H0 = 0.50, 0.70, 1.12
    polis, lins = [], []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        P = lambda r, h, a: (ux + r * math.cos(a), h, uz + r * math.sin(a))  # noqa: E731
        lin = "vermelho" if k % 2 == 0 else "espuma"
        polis.append([P(0, H0 + 0.14, 0), P(R1, H0 + 0.02, a1), P(R1, H0 + 0.02, a0)])
        lins.append(lin)
        polis.append([P(R1, H0 + 0.02, a0), P(R1, H0 + 0.02, a1), P(R2, H0 - 0.08, a1), P(R2, H0 - 0.08, a0)])
        lins.append(lin)
        polis.append([P(R2, H0 - 0.08, a0), P(R2, H0 - 0.08, a1), P(R1 * 0.2, H0 - 0.04, a1), P(R1 * 0.2, H0 - 0.04, a0)])
        lins.append("espuma" if k % 2 == 0 else "vermelho")
    c.peca(g, c.poligonos(polis, lins), 0.012)
    c.peca(g, c.esfera((ux, H0 + 0.16, uz), 0.03, "amarelo", segs=6, aneis=4), 0.004)
    c.oscilar(g, "rot", "z", 1.2, ciclos=2)
    # bola de praia quicando (perto da toalha)
    bx, bz = 0.78, -0.62
    g = c.grupo("bola", pivo=(bx, 0.0, bz))
    obs = []
    c.peca(g, c.esfera((bx, 0.11, bz), 0.11, "coral", segs=10, aneis=6), 0.008)
    c.peca(g, c.esfera((bx, 0.11, bz), 0.112, "amarelo", segs=10, aneis=6, escala=(1.0, 1.0, 0.45)), 0)
    pk = [(q, 0.30 * abs(math.sin(math.pi * q / 40)) ** 0.8) for q in range(0, LOOP + 1, 2)]
    c.chaves_multi(g, {("pos", "y"): pk, ("rot", "z"): [(0, 0), (LOOP, -720)]}, interp="LINEAR")

    # pranchas fincadas na areia
    for k, (px, pz, cor, tilt) in enumerate(((1.78, -1.45, "laranja", 8), (1.95, -1.38, "turquesa", -6), (-2.2, -1.1, "rosa", 5))):
        pts = [(0.0, 0.0), (0.14, 0.12), (0.17, 0.5), (0.13, 0.85), (0.0, 1.05), (-0.13, 0.85), (-0.17, 0.5), (-0.14, 0.12)]
        pts = [(a, b) for (a, b) in pts]
        prancha = c.extrudar(pts, 0.035, cor, plano="xy", origem=(px, 0.15, pz), chanfro=0.008)
        c.mover(prancha, rot=(0, 0, -tilt), pivo=(px, 0.15, pz))
        c.peca("castelo", prancha, 0.008)
        c.peca("castelo", c.tinta([(px - 0.03 * 0 + math.sin(math.radians(tilt)) * -0.0, 0.40, pz + 0.0185),
                                   (px, 1.05, pz + 0.0185)], 0.02, linha="espuma", afasta=0.0), 0) if False else None

    # quiosque de sucos (direita)
    kx, kz = 3.0, -1.55
    c.grupo("quiosque")
    c.peca("quiosque", c.caixa((kx, 0.38, kz), (1.1, 0.76, 0.5), "madeira", chanfro=0.015), 0.010, plano=True)
    for k in range(6):
        c.peca("quiosque", c.tinta([(kx - 0.5 + 0.2 * k, 0.04, kz + 0.255), (kx - 0.5 + 0.2 * k, 0.72, kz + 0.255)], 0.012,
                                   linha="tronco2"), 0)
    c.peca("quiosque", c.caixa((kx, 0.78, kz + 0.05), (1.22, 0.05, 0.62), "tronco", chanfro=0.01), 0.008, plano=True)
    for s in (-1, 1):
        c.peca("quiosque", c.cilindro((kx + s * 0.58, 0.76, kz + 0.28), 0.9, 0.03, "tronco2", segs=6), 0.005)
        c.peca("quiosque", c.cilindro((kx + s * 0.58, 0.76, kz - 0.24), 0.9, 0.03, "tronco2", segs=6), 0.005)
    c.peca("quiosque", c.cilindro((kx, 1.62, kz + 0.02), 0.5, 0.82, "palha", segs=4, r_topo=0.01), 0.010)
    for k in range(9):
        c.peca("quiosque", c.tinta([(kx - 0.74 + 0.185 * k, 1.64, kz + 0.60), (kx - 0.7 + 0.185 * k, 1.78 - 0.0, kz + 0.5)], 0.02, linha="tronco",
                                   normal=(0, 0, 1)), 0) if False else None
    c.peca("quiosque", c.caixa((kx, 1.66, kz + 0.40), (1.55, 0.14, 0.04), "vermelho"), 0.006, plano=True)
    for k in range(7):
        c.peca("quiosque", c.caixa((kx - 0.62 + 0.206 * k, 1.66, kz + 0.43), (0.10, 0.14, 0.02), "espuma"), 0.0)
    # letreiro com fruta
    c.peca("quiosque", c.caixa((kx, 1.22, kz + 0.28), (0.62, 0.22, 0.03), "espuma", chanfro=0.008), 0.006)
    c.peca("quiosque", c.cilindro((kx - 0.17, 1.22, kz + 0.30), 0.015, 0.075, "laranja", eixo="z", segs=10), 0.0)
    c.peca("quiosque", c.cilindro((kx + 0.02, 1.22, kz + 0.30), 0.015, 0.065, "folha", eixo="z", segs=10), 0.0)
    c.peca("quiosque", c.cilindro((kx + 0.19, 1.22, kz + 0.30), 0.015, 0.07, "rosa", eixo="z", segs=10), 0.0)
    # copos e frutas no balcão
    for k, (dx, cor) in enumerate(((-0.35, "laranja"), (-0.2, "rosa"), (0.30, "amarelo"))):
        c.peca("quiosque", c.cilindro((kx + dx, 0.805, kz + 0.1), 0.11, 0.035, cor, segs=8, r_topo=0.045), 0.005)
        c.peca("quiosque", c.cilindro((kx + dx + 0.02, 0.90, kz + 0.1), 0.10, 0.006, "espuma", segs=4, eixo=(0.3, 1, 0)), 0.0)
    c.peca("quiosque", c.esfera((kx + 0.45, 0.85, kz + 0.1), 0.06, "folha", segs=8, aneis=5), 0.005)
    c.peca("quiosque", c.cilindro((kx + 0.05, 0.805, kz + 0.1), 0.06, 0.05, "madeira", segs=8), 0.005)
    # luzinhas do quiosque (noite)
    for k, grp in enumerate(("luzes_a", "luzes_b")):
        g = c.grupo(grp, pivo=(kx, 1.55, kz + 0.45), periodo="noite")
        for i in range(k, 7, 2):
            c.peca(g, c.esfera((kx - 0.72 + 0.24 * i, 1.55 - 0.03 * (i % 2), kz + 0.5), 0.032, "luz", segs=6, aneis=4), 0, luz=True)
        c.piscar(g, [(0, 60), (120, 180)] if k == 0 else [(60, 120), (180, LOOP)])
    # tochas tiki (noite com fogo) perto do quiosque
    for k, tx_ in enumerate((2.2, -0.35)):
        tz_ = -1.0 if k == 0 else -1.7
        c.peca("quiosque", c.cilindro((tx_, 0, tz_), 0.72, 0.022, "tronco2", segs=5), 0.005)
        c.peca("quiosque", c.cilindro((tx_, 0.66, tz_), 0.08, 0.04, "madeira", segs=6, r_topo=0.055), 0.004)
        g = c.grupo(f"fogo{k}", pivo=(tx_, 0.74, tz_), periodo="noite")
        c.peca(g, c.cilindro((tx_, 0.74, tz_), 0.17, 0.05, "luz", segs=5, r_topo=0.003), 0, luz=True)
        c.peca(g, c.cilindro((tx_, 0.74, tz_), 0.10, 0.03, "coral", segs=5, r_topo=0.003), 0, luz=True)
        c.chaves(g, "esc", "xyz", [(i, 1.0 + 0.14 * math.sin(i * 0.9 + k)) for i in range(0, LOOP + 1, 6)])


def mar(c):
    # ondas que rolam para a praia (EVENTO contínuo, três fases)
    perfil = [(2.1, -0.1), (3.4, -0.1), (3.1, 0.08), (2.8, 0.23), (2.62, 0.31), (2.5, 0.29), (2.42, 0.18), (2.34, 0.06)]
    for k, ph in enumerate((0, 80, 160)):
        g = c.grupo(f"onda{k}", pivo=(0, 0, -3.0))
        ob = c.extrudar(perfil, 14.0, "agua2", plano="zy", origem=(0, 0, 0), chanfro=0.0, linha_lado="agua2")
        c.mover(ob, desloc=(0, 0, -0.9 * k))
        c.peca(g, ob, 0.008, plano=True)
        # espuma na crista e faixa na face
        c.peca(g, c.tinta([(-7, 0.31, -2.62 - 0.9 * k), (7, 0.31, -2.62 - 0.9 * k)], 0.13, normal=(0, 1, 0), linha="espuma", afasta=0.006), 0)
        c.peca(g, c.tinta([(-7, 0.13, -2.40 - 0.9 * k), (7, 0.13, -2.40 - 0.9 * k)], 0.05, normal=(0, 0, 1), linha="espuma", afasta=0.02), 0) if False else None
        z_ini, z_fim = 0.0, 0.85
        per = 240
        ys = []
        ptz, esc = [], []
        # cada onda sobe 1.0 de z em 240 quadros (ph decide o ponto de partida)
        for q in range(0, LOOP + 1, 6):
            t = ((q + ph) % per) / per
            ptz.append((q, 0.55 * t))
            e = 1.0
            if t < 0.12:
                e = 0.15 + 0.85 * t / 0.12
            elif t > 0.82:
                e = max(0.05, 1.0 - (t - 0.82) / 0.18 * 0.95)
            esc.append((q, e))
        # saltos de reinício: troca por escala pequena
        c.chaves_multi(g, {("pos", "z"): ptz, ("esc", "y"): esc}, interp="LINEAR")
    # espuma avançando/recuando na areia
    for k, (z0, ph) in enumerate(((-1.78, 0.0), (-1.9, 0.5))):
        g = c.grupo(f"espuma_beira{k}", pivo=(0, 0.0, z0))
        for i in range(-12, 13):
            c.peca(g, c.esfera((i * 0.52 + 0.1 * k, 0.012, z0 + 0.04 * math.sin(i * 1.7)), 0.30, "espuma", segs=7, aneis=3,
                               escala=(1.0, 0.12, 0.55)), 0)
        c.oscilar(g, "pos", "z", 0.20, ciclos=1, fase=ph)
    # veleiro
    bx, bz = 2.4, -6.4
    g = c.grupo("veleiro", pivo=(bx, -0.05, bz))
    c.peca(g, c.caixa((bx, 0.04, bz), (0.9, 0.12, 0.25), "madeira", chanfro=0.03), 0.010)
    c.peca(g, c.cilindro((bx, 0.1, bz), 1.1, 0.02, "tronco2", segs=5), 0.005)
    c.peca(g, c.poligonos([[(bx + 0.03, 0.2, bz + 0.01), (bx + 0.45, 0.22, bz + 0.01), (bx + 0.03, 1.1, bz + 0.01)]], "espuma"), 0.006)
    c.peca(g, c.poligonos([[(bx - 0.03, 0.2, bz + 0.01), (bx - 0.03, 0.95, bz + 0.01), (bx - 0.38, 0.22, bz + 0.01)]], "coral"), 0.006)
    c.oscilar_multi(g, [("rot", "z", 3.0, 2, 0.0), ("pos", "y", 0.03, 2, 0.2)])
    # brilhos na água
    for k, (x, z, ph) in enumerate(((-1.0, -4.2, 0), (1.2, -3.4, 1), (3.5, -5.0, 2))):
        g = c.grupo(f"brilho_mar{k}", pivo=(x, 0.0, z))
        estrela4(c, g, x, 0.12, z, 0.12, "espuma")
        c.chaves(g, "esc", "xyz", [(0, 0.001), (30 * (ph + 1), 0.001), (30 * (ph + 1) + 8, 1.0), (30 * (ph + 1) + 16, 0.001), (LOOP, 0.001)])
    # gaivota-surfista (EVENTO): pega a onda cruzando o mar
    zg = -3.15
    g = c.grupo("gaivota_surfista", pivo=(-5.0, 0.0, zg))
    gx = -5.0
    c.peca(g, c.extrudar([(-0.2, 0), (0.18, 0.0), (0.26, 0.04), (0.15, 0.06), (-0.18, 0.06)], 0.07, "amarelo", plano="xz",
                         origem=(gx, 0.15, zg), chanfro=0.01), 0.008) if False else None
    prancha = c.esfera((gx, 0.17, zg), 0.2, "amarelo", segs=10, aneis=5, escala=(1.0, 0.18, 0.5))
    c.peca(g, prancha, 0.008)
    c.peca(g, c.esfera((gx, 0.34, zg), 0.10, "espuma", segs=9, aneis=6, escala=(1.0, 1.25, 0.9)), 0.008)
    c.peca(g, c.esfera((gx + 0.03, 0.49, zg + 0.02), 0.065, "espuma", segs=8, aneis=5), 0.006)
    c.peca(g, c.cilindro((gx + 0.09, 0.485, zg + 0.04), 0.07, 0.022, "laranja", segs=5, r_topo=0.003, eixo="x"), 0.004)
    c.peca(g, c.caixa((gx + 0.055, 0.515, zg + 0.075), (0.09, 0.03, 0.02), "preto"), 0)
    for s in (-1, 1):
        c.peca(g, c.esfera((gx + s * 0.13, 0.36, zg), 0.05, "espuma", segs=6, aneis=4, escala=(0.6, 1.5, 0.6)), 0.004)
    xs = [(0, 0), (40, 0), (125, 10.0), (126, 10.0), (128, 0), (LOOP, 0)]
    ys = []
    for q in range(0, LOOP + 1, 3):
        if 40 <= q <= 125:
            ys.append((q, 0.10 * math.sin((q - 40) * 0.13) + 0.04))
        else:
            ys.append((q, 0.0))
    rz = [(q, 8 * math.sin((q - 40) * 0.13 + 1.3)) if 40 <= q <= 125 else (q, 0) for q in range(0, LOOP + 1, 3)]
    esc = [(0, 1), (125, 1), (126, 0.001), (128, 0.001), (129, 1), (LOOP, 1)]
    c.chaves_multi(g, {("pos", "x"): xs, ("pos", "y"): ys, ("rot", "z"): rz, ("esc", "xyz"): esc}, interp="LINEAR")


def bichos_ceu(c):
    # caranguejo que cruza de lado (EVENTO)
    cz = -0.68
    cx0 = -4.6
    g = c.grupo("caranguejo", pivo=(cx0, 0, cz))
    c.peca(g, c.esfera((cx0, 0.07, cz), 0.085, "coral", segs=8, aneis=5, escala=(1.35, 0.7, 1.0)), 0.007)
    for s in (-1, 1):
        c.peca(g, c.esfera((cx0 + s * 0.17, 0.14, cz + 0.05), 0.04, "coral", segs=6, aneis=4), 0.005)
        c.peca(g, c.cilindro((cx0 + s * 0.045, 0.12, cz + 0.07), 0.05, 0.01, "coral", segs=4, eixo=(0, 1, 0)), 0.0)
        c.peca(g, c.esfera((cx0 + s * 0.045, 0.18, cz + 0.07), 0.016, "espuma", segs=5, aneis=3), 0.0)
        c.peca(g, c.esfera((cx0 + s * 0.045, 0.18, cz + 0.085), 0.007, "preto", segs=4, aneis=3), 0)
        for k in range(3):
            c.peca(g, c.cilindro((cx0 + s * 0.08, 0.04, cz + 0.02 * (k - 1)), 0.09, 0.008, "coral", segs=4,
                                 eixo=(s * 1.0, -0.4, 0.2 * (k - 1))), 0.0)
    xs = [(0, 0), (60, 0), (120, 9.2), (121, 9.2), (123, 0), (LOOP, 0)]
    rz = [(q, 6 * math.sin(q * 0.9)) if 60 <= q <= 120 else (q, 0) for q in range(0, LOOP + 1, 3)]
    esc = [(0, 1), (120, 1), (121, 0.001), (123, 0.001), (124, 1), (LOOP, 1)]
    c.chaves_multi(g, {("pos", "x"): xs, ("rot", "z"): rz, ("esc", "xyz"): esc}, interp="LINEAR")
    # gaivotas voando (duas)
    for k, (x, y, z) in enumerate(((-1.2, 3.1, -7.0), (2.8, 2.5, -7.5))):
        g = c.grupo(f"gaivota_voa{k}", pivo=(x, y, z))
        for s in (-1, 1):
            c.peca(g, c.poligonos([[(x, y, z), (x + s * 0.28, y + 0.07, z), (x + s * 0.34, y + 0.01, z), (x + s * 0.1, y - 0.04, z)][::s]],
                                  "espuma"), 0.0)
        c.peca(g, c.esfera((x, y - 0.01, z), 0.06, "espuma", segs=6, aneis=4, escala=(1.2, 0.8, 1.0)), 0.0)
        c.oscilar_multi(g, [("pos", "x", 1.4 + 0.3 * k, 1, 0.25 * k), ("pos", "y", 0.25, 2, 0.1 * k), ("esc", "y", 0.4, 12, 0.0)])
    # pipa no céu
    px, py, pz = -0.5, 2.9, -4.5
    g = c.grupo("pipa", pivo=(px, py - 0.4, pz))
    c.peca(g, c.poligonos([[(px, py - 0.4, pz), (px + 0.25, py, pz), (px, py + 0.4, pz), (px - 0.25, py, pz)]], "vermelho"), 0.01)
    c.peca(g, c.poligonos([[(px, py - 0.4, pz + 0.001), (px + 0.25, py, pz + 0.001), (px, py, pz + 0.001)]], "amarelo"), 0.0)
    c.peca(g, c.tinta([(px, py + 0.4, pz), (px, py - 0.4, pz)], 0.012, linha="preto", afasta=0.003), 0)
    rabo = [(px, py - 0.42, pz)]
    for i in range(1, 8):
        rabo.append((px + 0.12 * math.sin(i * 1.3), py - 0.42 - 0.13 * i, pz))
    c.peca(g, c.tinta(rabo, 0.018, linha="coral"), 0)
    for i in range(2, 8, 2):
        c.peca(g, c.poligonos([[(rabo[i][0] - 0.05, rabo[i][1] - 0.03, pz), (rabo[i][0] + 0.05, rabo[i][1] - 0.03, pz),
                                (rabo[i][0] + 0.05, rabo[i][1] + 0.03, pz), (rabo[i][0] - 0.05, rabo[i][1] + 0.03, pz)]], "turquesa"), 0)
    c.oscilar_multi(g, [("rot", "z", 6.0, 2, 0.0), ("pos", "x", 0.12, 1, 0.3)])


def extras(c):
    # chinelos, balde com pá e montinho de areia na frente
    c.grupo("frente")
    for k, (x, z, rot) in enumerate(((0.38, 1.12, 20), (0.62, 1.05, 12))):
        sol = c.esfera((x, 0.015, z), 0.09, "turquesa", segs=8, aneis=3, escala=(0.55, 0.22, 1.35))
        c.mover(sol, rot=(0, rot, 0), pivo=(x, 0, z))
        c.peca("frente", sol, 0.006)
        tira = c.toro((x, 0.03, z - 0.02), 0.05, 0.009, "amarelo", segs=8, segs_tubo=3, rot=(80, rot, 0))
        c.peca("frente", tira, 0.0)
    bx, bz = -0.9, 0.7
    c.peca("frente", c.cilindro((bx, 0.0, bz), 0.15, 0.09, "coral", segs=10, r_topo=0.115), 0.007)
    c.peca("frente", c.toro((bx, 0.15, bz), 0.115, 0.012, "amarelo", segs=10, segs_tubo=3), 0.0)
    c.peca("frente", c.cilindro((bx + 0.2, 0.0, bz + 0.1), 0.2, 0.012, "madeira", segs=5, eixo=(0.4, 1, -0.2)), 0.003)
    c.peca("frente", c.cilindro((bx + 0.24, 0.17, bz + 0.08), 0.05, 0.035, "amarelo", segs=6, r_topo=0.012, eixo=(0.4, 1, -0.2)), 0.003)
    c.peca("frente", c.esfera((bx + 0.3, 0.0, bz - 0.02), 0.12, "areia", segs=8, aneis=4, escala=(1.0, 0.4, 0.8)), 0.0)
    # fogueira da praia à noite
    fx, fz = -1.45, -0.2
    c.peca("frente", c.cilindro((fx - 0.12, 0.05, fz), 0.26, 0.03, "tronco2", segs=5, eixo=(1, 0.3, 0.2)), 0.004)
    c.peca("frente", c.cilindro((fx - 0.1, 0.05, fz + 0.1), 0.26, 0.03, "tronco", segs=5, eixo=(1, 0.3, -0.35)), 0.004)
    for k in range(7):
        a = 2 * math.pi * k / 7
        c.peca("frente", c.esfera((fx + 0.19 * math.cos(a), 0.03, fz + 0.19 * math.sin(a)), 0.04, "areia2", segs=5, aneis=3), 0.004)
    g = c.grupo("fogueira", pivo=(fx, 0.06, fz), periodo="noite")
    c.peca(g, c.cilindro((fx, 0.06, fz), 0.36, 0.12, "luz", segs=6, r_topo=0.004), 0, luz=True)
    c.peca(g, c.cilindro((fx - 0.08, 0.06, fz + 0.03), 0.22, 0.08, "coral", segs=6, r_topo=0.004), 0, luz=True)
    c.peca(g, c.cilindro((fx + 0.09, 0.06, fz), 0.26, 0.08, "coral", segs=6, r_topo=0.004), 0, luz=True)
    c.chaves(g, "esc", "y", [(i, 1.0 + 0.2 * math.sin(i * 0.8)) for i in range(0, LOOP + 1, 4)])
    g = c.grupo("brasa_luz", pivo=(fx, 0.01, fz), periodo="noite")
    ch = c.cilindro((fx, 0.0, fz), 0.004, 0.55, "luz", segs=16)
    c.mover(ch, escala=(1, 1, 0.7), pivo=(fx, 0, fz))
    c.peca(g, ch, 0, luz=True)
    c.oscilar(g, "esc", "x", 0.06, ciclos=5)
    # faíscas subindo
    g = c.grupo("fagulhas", pivo=(fx, 0.4, fz), periodo="noite")
    for (dx, dy) in ((0.0, 0.0), (0.08, 0.15), (-0.06, 0.28)):
        c.peca(g, c.esfera((fx + dx, 0.5 + dy, fz), 0.014, "luz", segs=4, aneis=3), 0, luz=True)
    c.chaves_multi(g, {("pos", "y"): [(q, 0.35 * ((q % 40) / 40)) for q in range(0, LOOP + 1, 4)],
                       ("esc", "xyz"): [(q, max(0.05, 1.0 - ((q % 40) / 40))) for q in range(0, LOOP + 1, 4)]}, interp="LINEAR")


def construir(c: Cena):
    ceu(c)
    terreno(c)
    praia(c)
    mar(c)
    bichos_ceu(c)
    extras(c)
    c.ancora("parede", (0.1, 2.3, -3.0), 0.55)
    c.ancora("teto", (0.0, 2.80, -2.6), 3.4)
    c.ancora("chao_e", (-1.8, 0.0, -0.4), 0.85)
    c.ancora("chao_d", (1.95, 0.0, 0.1), 0.85)
    c.ancora("mesa", (3.0, 0.82, -1.45), 0.45)
    c.ancora("porta", (3.0, 1.2, -1.2), 0.45)


def main():
    a = args_padrao("lazer_pinguim_surfista")
    c = Cena("lazer_pinguim_surfista", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
