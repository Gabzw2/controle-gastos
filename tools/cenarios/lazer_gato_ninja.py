#!/usr/bin/env python3
"""Lazer do GATO NINJA: o dojo no jardim zen (luar, bambus, cerejeira, lanternas).

Tablado de dojo com tatame, pilares e beiral, lanternas de papel balançando, jardim de areia rastelada com lanterna
de pedra (chama tremendo), lago com carpas que circulam e uma que salta, muro de telhas com a silhueta de um gato
ninja que corre e salta ao luar, cerejeira com pétalas caindo, bambuzais balançando, alvo onde chega um shuriken,
boneco de treino que leva uma pancada, biombos shoji que acendem à noite, estandarte tremulando, estrelas, vagalumes.

  /tmp/bvenv/bin/python tools/cenarios/lazer_gato_ninja.py -o /tmp/cenarios/lazer_gato_ninja.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _gato_comum import (ceu, diamante, economizar, estrela_grande, estrelas_piscando, exportar,  # noqa: E402
                             fumaca, nuvem, pisca_intervalos, queda, vaga_lume)

PALETA = {
    "madeira": tons("6E4731", 0.20, 0.38, 0.15),
    "piso": tons("B17C4B", 0.16, 0.30, 0.14),
    "tatami": tons("AEBB70", 0.14, 0.28, 0.12),
    "tatami_b": tons("3E5239", 0.15, 0.30, 0.0),
    "papel": tons("F4EACB", 0.10, 0.22, 0.0),
    "vermelho": tons("D23C30", 0.18, 0.34, 0.22),
    "telha": tons("546A8E", 0.18, 0.34, 0.20),
    "pedra": tons("9098A6", 0.18, 0.34, 0.25),
    "bambu": tons("7FC561", 0.18, 0.34, 0.25),
    "bambu_f": tons("3F8F52", 0.20, 0.36, 0.20),
    "rosa": tons("F8A9C7", 0.14, 0.28, 0.22),
    "tronco": tons("5B3A2A", 0.18, 0.34, 0.15),
    "ouro": tons("F2B83A", 0.18, 0.34, 0.35),
    "branco": tons("FAF6EE", 0.10, 0.22, 0.0),
    "grafite": tons("3B4152", 0.20, 0.35, 0.18),
    "mont_a": tons("98ADD0", 0.14, 0.28, 0.0),
    "mont_b": tons("7189BA", 0.14, 0.28, 0.0),
    "ceu_dia": plano("7EC8F2"),
    "ceu_dia2": plano("CBEBF8"),
    "ceu_tarde": plano("F08A5A"),
    "ceu_tarde2": plano("FFCE86"),
    "ceu_noite": plano("141B4A"),
    "ceu_noite2": plano("33387A"),
    "lua": plano("FFF4C8"),
    "lua_b": plano("E9D79A"),
    "luz_amarela": plano("FFE27A"),
    "luz_laranja": plano("FFA640"),
    "nuvem": plano("FFFFFF"),
    "areia": tons("EADFB8", 0.12, 0.24, 0.0),
    "agua": tons("4FB4D6", 0.16, 0.30, 0.25),
    "laranja": tons("FF7B2B", 0.16, 0.30, 0.25),
}

ZP = -1.60          # beiral / frente
ZM = -3.60          # muro do jardim
YG = -0.07          # chão do jardim
XP = 2.30           # pilares


def poli_chao(c, pts, y, linha):
    P = [(x, y, z) for x, z in pts]
    (ax, _, az), (bx, _, bz), (cx_, _, cz) = P[0], P[1], P[2]
    if (bz - az) * (cx_ - ax) - (bx - ax) * (cz - az) < 0:
        P = P[::-1]
    return c.poligonos([P], linha)


def serra(c, g, z, base, amp, cor, fase, xs=(-16, 16), passo=0.45, luz=False):
    polis = []
    x = xs[0]
    ant = None
    while x <= xs[1]:
        h = base + amp * (0.55 + 0.30 * math.sin(x * 0.55 + fase) + 0.22 * math.sin(x * 1.3 + fase * 2.1)
                         + 0.12 * math.sin(x * 3.1 + fase))
        if ant is not None:
            polis.append([(ant[0], base - 6, z), (x, base - 6, z), (x, h, z), (ant[0], ant[1], z)])
        ant = (x, h)
        x += passo
    c.peca(g, c.poligonos(polis, cor), 0, luz=luz)


def bambu(c, g, x, z, h, r, inc=0.0, contorno=0.006, segs=6, cores=("bambu", "bambu_f")):
    n = max(2, int(h / 0.8))
    pts, lin, rad = [], [], []
    for i in range(n + 1):
        y0 = i * h / n
        px = x + inc * (y0 / h) ** 2
        pts.append((px, y0, z)); rad.append(r)
        if i < n:
            y1 = (i + 1) * h / n - 0.03
            pts.append((x + inc * (y1 / h) ** 2, y1, z)); rad.append(r)
            lin.append(cores[0]); lin.append(cores[1])
    lin = lin[:len(pts) - 1]
    c.peca(g, c.tubo(pts, rad, segs=segs, linhas=lin, tampa0=False), contorno)
    return pts[-1]


def folhas_bambu(c, g, topo, n, rng, s=0.30, cor="bambu_f", contorno=0.0):
    polis = []
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi)
        ang = rng.uniform(-0.9, 0.9) + (math.pi if math.cos(a) < 0 else 0)
        dx, dy = math.cos(ang), math.sin(ang) - 0.3
        ox, oy = topo[0] + rng.uniform(-0.05, 0.05), topo[1] - rng.uniform(0, 0.5)
        L = s * rng.uniform(0.7, 1.2)
        nx, ny = -dy, dx
        w = 0.035
        z = topo[2] + rng.uniform(-0.04, 0.04)
        polis.append([(ox, oy, z), (ox + dx * L * 0.5 + nx * w, oy + dy * L * 0.5 + ny * w, z),
                      (ox + dx * L, oy + dy * L, z), (ox + dx * L * 0.5 - nx * w, oy + dy * L * 0.5 - ny * w, z)])
    c.peca(g, c.poligonos(polis, cor), contorno)


def lanterna(c, nome, x, y, z, esc=1.0, fase=0.0):
    g = c.grupo(nome, pivo=(x, y + 0.42 * esc, z))
    r = 0.10 * esc
    c.peca(g, c.esfera((x, y, z), r, "vermelho", segs=10, aneis=6, escala=(1, 1.35, 1)), 0.006, luz=True)
    for dy in (-0.15, 0.15):
        c.peca(g, c.cilindro((x, y + dy * esc * 1.0 - 0.02 * esc, z), 0.04 * esc, r * 0.62, "preto", segs=10), 0)
    c.peca(g, c.toro((x, y, z), r * 0.99, 0.007, "preto", segs=10, segs_tubo=3), 0)
    c.peca(g, c.tubo([(x, y + 0.17 * esc, z), (x, y + 0.42 * esc, z)], 0.004, segs=4, linhas="preto"), 0)
    c.peca(g, c.tubo([(x, y - 0.17 * esc, z), (x, y - 0.27 * esc, z)], 0.006, segs=4, linhas="ouro"), 0)
    c.peca(g, c.esfera((x, y - 0.30 * esc, z), 0.018 * esc, "ouro", segs=6, aneis=4), 0)
    c.oscilar_multi(g, [("rot", "z", 5.0, 1, fase), ("rot", "x", 3.0, 2, fase + 0.3)])
    return g


def shuriken_pts(cx, cy, z, R, n=4, rot=0.0):
    pts = []
    for k in range(2 * n):
        a = rot + math.pi * k / n
        r = R if k % 2 == 0 else R * 0.32
        a2 = a + (0.0 if k % 2 == 0 else 0.0)
        pts.append((cx + r * math.cos(a2 + (0.35 if k % 2 == 0 else 0)), cy + r * math.sin(a2 + (0.35 if k % 2 == 0 else 0))))
    return pts


def shuriken(c, cx, cy, z, R, rot=0.0):
    return c.extrudar(shuriken_pts(0, 0, 0, R, 4, math.radians(rot)), 0.012, "grafite", origem=(cx, cy, z))


def construir(c: Cena):
    rng = random.Random(11)
    # =================================================== céu por período (muito ao fundo)
    ceu(c, {"dia": [("ceu_dia", 1.0, 14), ("ceu_dia2", -4, 1.0)],
            "tarde": [("ceu_tarde", 1.4, 14), ("ceu_tarde2", -4, 1.4)],
            "noite": [("ceu_noite", 1.4, 14), ("ceu_noite2", -4, 1.4)]}, z=-14)
    # sol / lua
    g = c.grupo("sol_dia", pivo=(-2.2, 3.4, -12.5), periodo="dia")
    c.peca(g, c.cilindro((-2.2, 3.4, -12.5), 0.05, 0.9, "luz_amarela", eixo="z", segs=24), 0, luz=True)
    for k in range(12):
        a = 2 * math.pi * k / 12
        c.peca(g, c.extrudar([(1.15, -0.12), (1.65, 0), (1.15, 0.12)], 0.03, "luz_amarela", origem=(-2.2, 3.4, -12.5),
                             rot=(0, 0, math.degrees(a))), 0, luz=True)
    c.girar(g, "z", -1)
    g = c.grupo("sol_tarde", pivo=(1.6, 1.9, -12.5), periodo="tarde")
    c.peca(g, c.cilindro((1.6, 1.9, -12.5), 0.05, 1.6, "luz_laranja", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.12, ciclos=1)
    g = c.grupo("lua", pivo=(1.2, 3.0, -12.5), periodo="noite")
    c.peca(g, c.cilindro((1.2, 3.0, -12.5), 0.05, 2.0, "lua", eixo="z", segs=32), 0, luz=True)
    for dx, dy, r in ((-0.6, 0.5, 0.35), (0.5, -0.4, 0.28), (0.7, 0.7, 0.18), (-0.3, -0.7, 0.2)):
        c.peca(g, c.cilindro((1.2 + dx, 3.0 + dy, -12.45), 0.02, r, "lua_b", eixo="z", segs=14), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.06, ciclos=1)
    nuvem(c, "nuv_a", -3.8, 3.7, -11.0, 1.5, "nuvem", per="dia", deriva=0.9, ciclos=1)
    nuvem(c, "nuv_b", 3.6, 3.4, -11.0, 1.1, "nuvem", per="dia", deriva=0.7, ciclos=1, fase=0.5)
    nuvem(c, "nuv_c", 0.4, 4.4, -11.0, 1.2, "nuvem", per="dia", deriva=0.8, ciclos=1, fase=0.25)
    nuvem(c, "nuv_t", -2.0, 3.0, -11.0, 1.4, "nuvem", per="tarde", deriva=0.8, ciclos=1)
    estrelas_piscando(c, [(rng.uniform(-9, 9), rng.uniform(2.6, 6.2)) for _ in range(40)], -13.0, "luz_amarela",
                      ngrupos=4, s=0.05, prefixo="estr")
    estrela_grande(c, "estr_g0", -3.0, 5.0, -13.0, 0.18, "lua", 2, 0.0)
    estrela_grande(c, "estr_g1", 4.0, 4.2, -13.0, 0.15, "lua", 1, 0.3)
    g = c.grupo("cadente", pivo=(2.5, 5.2, -12.9), periodo="noite")
    c.peca(g, c.extrudar([(0, 0), (-1.2, 0.07), (-1.2, -0.07)], 0.02, "lua", origem=(2.5, 5.2, -12.9), rot=(0, 0, 28)), 0, luz=True)
    c.chaves_multi(g, {("pos", "x"): [(0, 1.0), (60, 1.0), (80, -3.4), (LOOP, -3.4)],
                       ("pos", "y"): [(0, 0.5), (60, 0.5), (80, -2.1), (LOOP, -2.1)],
                       ("vis", "xyz"): [(0, 0), (60, 1), (80, 0), (LOOP, 0)]}, interp="LINEAR")
    # montanhas e pagode ao longe (toon: escurecem à noite)
    g = c.grupo("montanhas")
    serra(c, g, -10.0, 0.6, 2.6, "mont_a", 0.7)
    serra(c, g, -8.0, 0.0, 2.0, "mont_b", 2.9)
    # pagode
    px_, pz_ = 3.2, -7.4
    pag = []
    for i, (w, hh) in enumerate(((1.7, 0.42), (1.35, 0.40), (1.0, 0.38))):
        y0 = 0.1 + i * 0.78
        pag.append(c.caixa((px_, y0 + 0.22, pz_), (w * 0.62, 0.44, 0.3), "papel"))
        pag.append(c.poligonos([[(px_ - w * 0.95, y0 + 0.40, pz_ + 0.2), (px_ + w * 0.95, y0 + 0.40, pz_ + 0.2),
                                 (px_ + w * 0.55, y0 + 0.40 + hh, pz_ + 0.2), (px_ - w * 0.55, y0 + 0.40 + hh, pz_ + 0.2)]],
                               "telha"))
    pag.append(c.poligonos([[(px_ - 0.1, 2.5, pz_ + 0.2), (px_ + 0.1, 2.5, pz_ + 0.2), (px_, 3.1, pz_ + 0.2)]], "telha"))
    c.peca("montanhas", c.juntar_obs(pag), 0)
    gp = c.grupo("pagode_luz", periodo="noite")
    for i in range(3):
        y0 = 0.1 + i * 0.78
        for dx in (-0.14, 0.14):
            c.peca(gp, c.caixa((px_ + dx, y0 + 0.24, pz_ + 0.22), (0.10, 0.17, 0.01), "luz_laranja"), 0, luz=True)
    # árvores/bosque atrás do muro
    bos = [c.esfera((x, 0.95 + 0.25 * math.sin(x * 2.1), -4.6), 0.55 + 0.15 * math.sin(x * 1.7), "bambu_f", segs=8,
                    aneis=4, escala=(1.2, 0.9, 0.4)) for x in [i * 1.3 - 8 for i in range(13)]]
    c.peca("montanhas", c.juntar_obs(bos), 0)

    # =================================================== sala / tablado
    g = c.grupo("dojo")
    P = lambda ob, ct=0.0, **k: c.peca("dojo", ob, ct, **k)  # noqa: E731
    P(c.caixa((0, -0.05, 0.3), (10.6, 0.1, 3.8), "piso"), plano=True)
    for i in range(-17, 18):
        P(c.tinta([(i * 0.3, 0, ZP + 0.05), (i * 0.3, 0, 2.1)], 0.010, normal=(0, 1, 0)))
    for k, z in enumerate([-1.2, -0.5, 1.5, 2.0]):
        for i in range(-17, 17):
            if (i + k) % 3 == 0:
                P(c.tinta([(i * 0.3 + (0.15 if k % 2 else 0), 0, z), (i * 0.3 + 0.3 + (0.15 if k % 2 else 0), 0, z)], 0.008,
                          normal=(0, 1, 0)))
    P(c.caixa((0, -0.15, ZP - 0.02), (10.6, 0.30, 0.22), "madeira", chanfro=0.01), 0.008, plano=True)   # beirada
    # tatame
    for i in range(3):
        x0 = -1.3 + i * 0.866 + 0.433
        P(c.caixa((x0, 0.018, 0.2), (0.84, 0.036, 1.7), "tatami", chanfro=0.006), 0.006, plano=True)
        P(c.tinta([(x0 - 0.42, 0.037, -0.65), (x0 - 0.42, 0.037, 1.05)], 0.035, normal=(0, 1, 0), linha="tatami_b"))
        P(c.tinta([(x0 + 0.42, 0.037, -0.65), (x0 + 0.42, 0.037, 1.05)], 0.035, normal=(0, 1, 0), linha="tatami_b"))
        for z in (-0.62, 1.02):
            P(c.tinta([(x0 - 0.42, 0.037, z), (x0 + 0.42, 0.037, z)], 0.02, normal=(0, 1, 0), linha="tatami_b"))
        for k in range(1, 9):
            P(c.tinta([(x0 - 0.38, 0.037, -0.6 + k * 0.19), (x0 + 0.38, 0.037, -0.6 + k * 0.19)], 0.004, normal=(0, 1, 0),
                      linha="tatami_b"))
    # pilares, vigas e beiral
    for x in (-XP, XP):
        P(c.caixa((x, 1.3, ZP + 0.1), (0.24, 2.7, 0.24), "madeira", chanfro=0.01), 0.010, plano=True)
        P(c.cilindro((x, 0.0, ZP + 0.1), 0.10, 0.19, "pedra", segs=12), 0.007)
        P(c.caixa((x, 2.30, ZP + 0.1), (0.38, 0.10, 0.34), "madeira"), 0.006)
    P(c.caixa((0, 2.58, ZP + 0.1), (10.6, 0.22, 0.28), "madeira", chanfro=0.01), 0.010, plano=True)
    P(c.caixa((0, 2.42, ZP + 0.1), (2 * XP, 0.07, 0.20), "madeira", chanfro=0.005), 0.006, plano=True)
    P(c.caixa((0, 2.82, ZP + 0.0), (10.8, 0.16, 1.0), "telha", chanfro=0.02), 0.010, plano=True)
    for i in range(-17, 18):
        P(c.tinta([(i * 0.3, 2.74, ZP + 0.51), (i * 0.3, 2.9, ZP + 0.51)], 0.012, normal=(0, 0, 1)))
    # parede lateral com shoji (a partir dos pilares)
    for s in (-1, 1):
        xc = s * (XP + 1.5)
        P(c.caixa((xc, 1.25, ZP - 0.03), (3.0, 2.5, 0.08), "madeira"), 0.006, plano=True)
        for i in range(3):
            xx = s * (XP + 0.55 + i * 0.95)
            P(c.caixa((xx, 1.2, ZP + 0.04), (0.93, 1.9, 0.05), "madeira", chanfro=0.006), 0.006, plano=True)
    for per, lin, luz in (("dia", "papel", False), ("tarde", "papel", False), ("noite", "luz_amarela", True)):
        gg = c.grupo(f"shoji_{per}", periodo=per)
        for s in (-1, 1):
            for i in range(3):
                xx = s * (XP + 0.55 + i * 0.95)
                c.peca(gg, c.caixa((xx, 1.2, ZP + 0.07), (0.84, 1.82, 0.01), lin), 0, luz=luz)
    for s in (-1, 1):
        for i in range(3):
            xx = s * (XP + 0.55 + i * 0.95)
            for k in range(1, 4):
                P(c.tinta([(xx - 0.42, 0.29 + k * 0.455, ZP + 0.078), (xx + 0.42, 0.29 + k * 0.455, ZP + 0.078)], 0.012,
                          linha="madeira"))
            for k in range(1, 3):
                P(c.tinta([(xx - 0.42 + k * 0.28, 0.29, ZP + 0.078), (xx - 0.42 + k * 0.28, 2.11, ZP + 0.078)], 0.012,
                          linha="madeira"))
    # sombra de gato no shoji (noite): passa devagar
    gs = c.grupo("sombra_shoji", pivo=(XP + 0.55, 0.75, ZP + 0.085), periodo="noite")
    sxx, syy, szz = XP + 0.55, 0.62, ZP + 0.085
    cat = [c.esfera((sxx, syy, szz), 0.10, "grafite", segs=8, aneis=5, escala=(1.4, 1.0, 0.1)),
           c.esfera((sxx + 0.15, syy + 0.09, szz), 0.065, "grafite", segs=8, aneis=5, escala=(1, 1, 0.1)),
           c.extrudar([(0, 0), (0.025, 0.05), (0.05, 0)], 0.004, "grafite", origem=(sxx + 0.13, syy + 0.15, szz)),
           c.extrudar([(0, 0), (0.025, 0.05), (0.05, 0)], 0.004, "grafite", origem=(sxx + 0.18, syy + 0.15, szz)),
           c.tubo([(sxx - 0.14, syy + 0.02, szz), (sxx - 0.25, syy + 0.1, szz), (sxx - 0.22, syy + 0.22, szz)], 0.012,
                  segs=4, linhas="grafite")]
    c.peca(gs, c.juntar_obs(cat), 0, luz=False)
    c.chaves_multi(gs, {("pos", "x"): [(0, -0.2), (40, -0.2), (110, 1.7), (LOOP, 1.7)],
                        ("vis", "xyz"): [(0, 0), (40, 1), (110, 1), (111, 0), (LOOP, 0)]}, interp="LINEAR")
    # pergaminhos
    for (sx_, sy_, tipo) in ((-XP - 0.9, 1.55, 0), (XP + 1.9, 1.5, 1)):
        P(c.caixa((sx_, sy_, ZP + 0.07), (0.42, 1.0, 0.012), "papel"), 0.004)
        P(c.caixa((sx_, sy_, ZP + 0.075), (0.46, 1.04, 0.006), "vermelho"), 0.0)
        P(c.caixa((sx_, sy_ + 0.5, ZP + 0.085), (0.5, 0.03, 0.03), "madeira"), 0.004)
        P(c.caixa((sx_, sy_ - 0.5, ZP + 0.085), (0.5, 0.04, 0.04), "madeira"), 0.004)
        P(c.caixa((sx_, sy_, ZP + 0.082), (0.36, 0.90, 0.004), "papel"), 0)
        if tipo == 0:
            pts = [(sx_ + 0.12 * math.cos(a), sy_ + 0.08 + 0.12 * math.sin(a), ZP + 0.087) for a in [i * 0.35 + 0.6 for i in range(17)]]
            P(c.tinta(pts, 0.028, linha="preto"))
            P(c.caixa((sx_ + 0.10, sy_ - 0.28, ZP + 0.087), (0.07, 0.07, 0.004), "vermelho"))
        else:
            for k, (a, b, cc) in enumerate(((0.0, 0.25, 0.25), (-0.1, 0.0, 0.2), (0.1, -0.2, 0.2))):
                P(c.tinta([(sx_ - 0.1 + a * 0.4, sy_ + 0.3 - k * 0.22, ZP + 0.087), (sx_ + 0.1 + b * 0.4, sy_ + 0.3 - k * 0.22,
                                                                                    ZP + 0.087)], 0.022, linha="preto"))
            P(c.caixa((sx_ + 0.10, sy_ - 0.32, ZP + 0.087), (0.07, 0.07, 0.004), "vermelho"))
    # estandarte tremulando (nobori) no pilar esquerdo
    gb = c.grupo("estandarte", pivo=(-XP + 0.18, 2.3, ZP + 0.28))
    P(c.cilindro((-XP + 0.18, 1.2, ZP + 0.28), 1.12, 0.014, "madeira", segs=6), 0.004)

    def banner(s, t):
        return (-XP + 0.18 + 0.30 * s + 0.0, 2.28 - 1.05 * t, ZP + 0.28 + 0.05 * math.sin(t * 5 + s * 3) * (0.3 + t))
    ban = c.solidify(c.folha(banner, 4, 8, "vermelho"), 0.012)
    c.peca(gb, ban, 0.007)
    c.peca(gb, c.cilindro((-XP + 0.33, 1.78, ZP + 0.34), 0.01, 0.08, "branco", eixo="z", segs=10), 0)
    c.peca(gb, c.esfera((-XP + 0.2, 0.97, ZP + 0.28), 0.03, "ouro", segs=6, aneis=4), 0.003)
    c.oscilar_multi(gb, [("rot", "y", 10, 3, 0.0), ("rot", "z", 3, 3, 0.4)])
    # lanternas penduradas na viga
    # tabuleta do dojo (centro) pendurada na viga
    gt = c.grupo("tabuleta", pivo=(0.0, 2.42, ZP + 0.25))
    c.peca(gt, c.caixa((0.0, 2.02, ZP + 0.25), (0.62, 0.26, 0.04), "madeira", chanfro=0.012), 0.008, plano=True)
    for dx in (-0.25, 0.25):
        c.peca(gt, c.tubo([(dx, 2.15, ZP + 0.25), (dx, 2.42, ZP + 0.25)], 0.004, segs=4, linhas="preto"), 0)
    c.peca(gt, c.tinta([(-0.2, 2.06, ZP + 0.273), (-0.05, 2.1, ZP + 0.273), (0.05, 1.96, ZP + 0.273), (0.2, 2.02, ZP + 0.273)], 0.028,
                       linha="branco"), 0)
    c.peca(gt, c.caixa((0.22, 1.96, ZP + 0.273), (0.06, 0.06, 0.004), "vermelho"), 0)
    c.peca(gt, c.esfera((0.0, 1.88, ZP + 0.25), 0.03, "ouro", segs=6, aneis=4), 0.003)
    c.oscilar(gt, "rot", "z", 3.0, ciclos=1, fase=0.2)
    lanterna(c, "lant_e", -1.30, 2.05, ZP + 0.25, 1.0, 0.33)
    lanterna(c, "lant_d", 1.30, 2.05, ZP + 0.25, 1.0, 0.66)
    lanterna(c, "lant_e2", -3.4, 2.0, ZP + 0.25, 1.0, 0.15)
    lanterna(c, "lant_d2", 3.4, 2.0, ZP + 0.25, 1.0, 0.5)

    # =================================================== jardim zen
    P(c.caixa((0, YG - 0.10, -2.55), (12.0, 0.2, 2.2), "areia"), plano=True)
    for k in range(18):
        z = ZP - 0.15 - k * 0.11
        if z < ZM + 0.1:
            break
        P(c.tinta([(-6.0, YG + 0.002, z), (-1.9, YG + 0.002, z)], 0.010, normal=(0, 1, 0), linha="pedra"))
        P(c.tinta([(0.1, YG + 0.002, z), (6.0, YG + 0.002, z)], 0.010, normal=(0, 1, 0), linha="pedra"))
    for r in (0.30, 0.42, 0.54):  # círculos em volta da pedra
        pts = [(1.95 + r * math.cos(a), YG + 0.003, -2.7 + r * 0.55 * math.sin(a)) for a in [i * math.pi / 10 for i in range(21)]]
        P(c.tinta(pts, 0.010, normal=(0, 1, 0), linha="pedra"))
    P(c.esfera((1.95, YG + 0.07, -2.7), 0.19, "pedra", segs=8, aneis=5, escala=(1.2, 0.8, 0.9)), 0.007)
    P(c.esfera((2.2, YG + 0.04, -2.55), 0.10, "pedra", segs=8, aneis=4), 0.005)
    P(c.esfera((-3.4, YG + 0.08, -2.9), 0.22, "pedra", segs=8, aneis=5, escala=(1.3, 0.8, 0.9)), 0.007)
    # lanterna de pedra
    lx, lz = 0.95, -2.35
    pedras = [c.cilindro((lx, YG, lz), 0.07, 0.17, "pedra", segs=8), c.cilindro((lx, YG + 0.07, lz), 0.38, 0.05, "pedra", segs=8),
              c.cilindro((lx, YG + 0.45, lz), 0.05, 0.14, "pedra", segs=8),
              c.caixa((lx, YG + 0.62, lz), (0.22, 0.20, 0.22), "pedra"),
              c.cilindro((lx, YG + 0.72, lz), 0.14, 0.24, "pedra", r_topo=0.03, segs=8),
              c.esfera((lx, YG + 0.89, lz), 0.04, "pedra", segs=6, aneis=4)]
    P(c.juntar_obs(pedras), 0.009)
    gl = c.grupo("fogo_torro", pivo=(lx, YG + 0.62, lz))
    for sg in (1,):
        c.peca(gl, c.caixa((lx, YG + 0.62, lz + 0.112), (0.12, 0.12, 0.01), "luz_laranja"), 0, luz=True)
        c.peca(gl, c.caixa((lx + 0.112, YG + 0.62, lz), (0.01, 0.12, 0.12), "luz_laranja"), 0, luz=True)
    c.oscilar(gl, "esc", "xyz", 0.05, ciclos=6)
    # lago com carpas
    cx_, cz_, R = -1.30, -2.55, 0.95
    lago = c.cilindro((cx_, YG - 0.01, cz_), 0.018, R, "pedra", segs=24)
    c.mover(lago, escala=(1, 1, 0.55), pivo=(cx_, 0, cz_))
    P(lago, 0.007)
    agua = c.cilindro((cx_, YG + 0.008, cz_), 0.012, R - 0.08, "agua", segs=24)
    c.mover(agua, escala=(1, 1, 0.55), pivo=(cx_, 0, cz_))
    P(agua, 0)
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        P(c.esfera((cx_ + (R + 0.02) * math.cos(a), YG + 0.04, cz_ + (R + 0.02) * 0.55 * math.sin(a)), 0.11 + 0.03 * (k % 3), "pedra",
                   segs=6, aneis=4, escala=(1.1, 0.7, 0.9)), 0.005)
    P(c.cilindro((cx_ - 0.35, YG + 0.012, cz_ + 0.1), 0.012, 0.10, "bambu_f", segs=8), 0.0)
    P(c.cilindro((cx_ + 0.15, YG + 0.012, cz_ - 0.15), 0.012, 0.07, "bambu_f", segs=8), 0.0)
    P(c.esfera((cx_ - 0.35, YG + 0.035, cz_ + 0.1), 0.03, "rosa", segs=6, aneis=4), 0)
    for nome, rr, voltas, lin, off in (("carpa_a", 0.42, 1, "laranja", 0.0), ("carpa_b", 0.62, -1, "branco", 0.5)):
        gk = c.grupo(nome, pivo=(cx_, YG + 0.02, cz_))
        bx, bz = cx_ + rr, cz_
        c.peca(gk, c.esfera((bx, YG + 0.03, bz), 0.06, lin, segs=8, aneis=5, escala=(0.55, 0.5, 1.5)), 0.004)
        c.peca(gk, c.poligonos([[(bx, YG + 0.04, bz - 0.08), (bx + 0.05, YG + 0.04, bz - 0.17), (bx - 0.05, YG + 0.04, bz - 0.17)]],
                           lin), 0.0)
        c.peca(gk, c.caixa((bx, YG + 0.065, bz + 0.0), (0.02, 0.01, 0.07), "preto"), 0)
        c.girar(gk, "y", voltas)
    for k, (ph, sc) in enumerate(((0, 1.0), (120, 0.8))):
        gr = c.grupo(f"onda{k}", pivo=(cx_ + 0.2, YG + 0.02, cz_ - 0.05))
        c.peca(gr, c.toro((cx_ + 0.2, YG + 0.022, cz_ - 0.05), 0.25, 0.008, "branco", segs=16, segs_tubo=3), 0)
        tr = []
        for q in range(0, LOOP + 1, 10):
            f = ((q + ph) % LOOP) / LOOP
            tr.append((q, max(0.02, 1.1 * f)))
        c.chaves_multi(gr, {("esc", "x"): tr, ("esc", "z"): tr}, interp="LINEAR")
    gj = c.grupo("carpa_salto", pivo=(cx_ - 0.2, YG, cz_ + 0.05))
    jx0, jz0 = cx_ - 0.2, cz_ + 0.05
    c.peca(gj, c.esfera((jx0, YG + 0.0, jz0), 0.065, "laranja", segs=8, aneis=5, escala=(1.5, 0.6, 0.6)), 0.004)
    c.peca(gj, c.poligonos([[(jx0 - 0.09, YG, jz0), (jx0 - 0.17, YG + 0.05, jz0), (jx0 - 0.17, YG - 0.05, jz0)]], "laranja"), 0)
    c.peca(gj, c.esfera((jx0 + 0.07, YG + 0.01, jz0 + 0.04), 0.012, "preto", segs=5, aneis=3), 0)
    c.chaves_multi(gj, {("pos", "x"): [(0, 0), (150, 0), (178, 0.45), (LOOP, 0.45)],
                        ("pos", "y"): [(0, -0.2), (150, -0.2), (152, 0.0), (164, 0.55), (176, 0.0), (178, -0.2), (LOOP, -0.2)],
                        ("rot", "z"): [(0, 60), (150, 60), (164, 0), (178, -70), (LOOP, -70)],
                        ("vis", "xyz"): [(0, 0), (150, 1), (178, 0), (LOOP, 0)]}, interp="LINEAR")
    gsp = c.grupo("respingo", pivo=(jx0 + 0.45, YG + 0.02, jz0))
    c.peca(gsp, c.toro((jx0 + 0.45, YG + 0.022, jz0), 0.2, 0.01, "branco", segs=14, segs_tubo=3), 0)
    c.peca(gsp, c.esfera((jx0 + 0.45, YG + 0.1, jz0), 0.025, "branco", segs=5, aneis=3), 0)
    c.chaves_multi(gsp, {("esc", "x"): [(0, 0.02), (176, 0.02), (180, 0.3), (200, 1.2), (205, 0.02), (LOOP, 0.02)],
                         ("esc", "z"): [(0, 0.02), (176, 0.02), (180, 0.3), (200, 1.2), (205, 0.02), (LOOP, 0.02)]}, interp="LINEAR")
    # muro com telhado e o ninja
    P(c.caixa((0, 0.33, ZM), (12.5, 1.38, 0.3), "papel"), 0.0, plano=True)
    P(c.caixa((0, 1.10, ZM), (12.7, 0.14, 0.52), "telha", chanfro=0.03), 0.009, plano=True)
    P(c.caixa((0, 1.20, ZM), (12.6, 0.07, 0.30), "telha"), 0.0)
    for i in range(-35, 36):
        P(c.tinta([(i * 0.18, 1.04, ZM + 0.262), (i * 0.18, 1.16, ZM + 0.262)], 0.014, normal=(0, 0, 1)))
    for i in range(-6, 7):
        P(c.tinta([(i * 1.0, -0.3, ZM + 0.152), (i * 1.0, 1.0, ZM + 0.152)], 0.02, linha="madeira"))
    P(c.tinta([(-6.2, 0.35, ZM + 0.152), (6.2, 0.35, ZM + 0.152)], 0.02, linha="madeira"))

    gn = c.grupo("ninja_sombra", pivo=(0, 1.3, ZM + 0.05), periodo="noite")
    nx0, ny0, nz0 = 0.0, 1.38, ZM + 0.1
    ninja = [c.esfera((nx0, ny0 + 0.05, nz0), 0.12, "preto", segs=8, aneis=5, escala=(1.35, 0.9, 0.3)),
             c.esfera((nx0 + 0.15, ny0 + 0.14, nz0), 0.095, "preto", segs=8, aneis=5, escala=(1, 1, 0.3)),
             c.extrudar([(0, 0), (0.03, 0.07), (0.07, 0.0)], 0.01, "preto", origem=(nx0 + 0.10, ny0 + 0.22, nz0)),
             c.extrudar([(0, 0), (0.03, 0.07), (0.07, 0.0)], 0.01, "preto", origem=(nx0 + 0.18, ny0 + 0.22, nz0)),
             c.tubo([(nx0 - 0.14, ny0 + 0.08, nz0), (nx0 - 0.28, ny0 + 0.18, nz0), (nx0 - 0.30, ny0 + 0.32, nz0)], 0.018, segs=5,
                    linhas="preto"),
             c.tubo([(nx0 + 0.07, ny0 + 0.16, nz0), (nx0 - 0.10, ny0 + 0.22, nz0), (nx0 - 0.24, ny0 + 0.14, nz0)], 0.010, segs=4,
                    linhas="vermelho"),
             c.cilindro((nx0 + 0.05, ny0 - 0.04, nz0), 0.12, 0.022, "preto", segs=5, eixo=(0.5, -1, 0)),
             c.cilindro((nx0 - 0.05, ny0 - 0.04, nz0), 0.12, 0.022, "preto", segs=5, eixo=(-0.6, -1, 0)),
             c.cilindro((nx0 + 0.09, ny0 + 0.07, nz0), 0.12, 0.018, "preto", segs=5, eixo=(1, -0.3, 0))]
    nj_ = c.juntar_obs(ninja)
    c.mover(nj_, escala=1.9, pivo=(nx0, ny0 - 0.16, nz0))
    c.peca(gn, nj_, 0, luz=True)
    c.peca(gn, c.esfera((nx0 + 0.19 + 0.09 * 0.9, ny0 + 0.16 + 0.1 * 0.9, nz0 + 0.03), 0.022, "luz_amarela", segs=5, aneis=3), 0, luz=True)
    xs = [(108, -3.6), (118, -2.6), (130, -1.4), (140, -0.4), (150, 0.8), (160, 2.0), (170, 3.0), (176, 3.9), (LOOP, 3.9)]
    ys = [(0, 0), (108, 0)]
    for q in range(108, 176, 6):
        ys.append((q + 3, 0.12 if (q - 108) // 6 % 2 == 0 else 0.0))
        ys.append((q + 6, 0.0))
    ys = sorted(set(ys + [(138, 0.0), (144, 0.9), (152, 0.0)]))
    d = {}
    for q, v in ys:
        d[q] = max(d.get(q, 0), v) if q not in (138, 144, 152) else v
    ys = sorted(d.items()) + [(LOOP, 0.0)]
    c.chaves_multi(gn, {("pos", "x"): [(0, -3.6)] + xs,
                        ("pos", "y"): ys,
                        ("rot", "z"): [(0, 0), (140, 0), (146, 30), (152, -10), (160, 0), (LOOP, 0)],
                        ("vis", "xyz"): [(0, 0), (107, 0), (108, 1), (176, 1), (177, 0), (LOOP, 0)]}, interp="LINEAR")

    # =================================================== cerejeira + pétalas
    tr = c.tubo([(-1.72, YG, -2.5), (-1.78, 0.9, -2.5), (-1.55, 1.7, -2.45), (-1.0, 2.35, -2.4), (-0.35, 2.55, -2.4)],
                [0.20, 0.15, 0.11, 0.08, 0.04], segs=7, linhas="tronco")
    P(tr, 0.009)
    P(c.tubo([(-1.7, 1.45, -2.5), (-2.3, 2.0, -2.5), (-2.9, 2.55, -2.45)], [0.08, 0.05, 0.03], segs=6, linhas="tronco"), 0.006)
    gc = c.grupo("copa_cerejeira", pivo=(-1.6, 2.2, -2.4))
    for (dx, dy, dz, r, lin) in ((-1.0, 2.55, 0, 0.55, "rosa"), (-0.5, 2.5, 0.05, 0.5, "rosa"), (-1.6, 2.45, 0.05, 0.6, "rosa"),
                                 (-2.2, 2.45, -0.05, 0.5, "rosa"), (-0.1, 2.35, 0.1, 0.42, "rosa"), (-1.3, 2.75, -0.1, 0.5, "rosa")):
        c.peca(gc, c.esfera((dx, dy, -2.4 + dz), r, lin, segs=8, aneis=5, escala=(1.1, 0.8, 0.8)), 0.007)
    c.oscilar_multi(gc, [("rot", "z", 1.2, 1, 0.0), ("rot", "x", 0.8, 2, 0.3)])
    for k, (x0, x1, z, vz) in enumerate(((-3.6, 0.2, -2.4, 1), (-2.8, 2.2, -1.0, 1), (-1.0, 3.8, 1.2, 1))):
        queda(c, f"petalas{k}", x0, x1, z, -0.3 if z < -1.5 else 0.0, 3.2, 1.6, 2, 7, "rosa", tam=0.035, seed=k + 3, vezes=1,
              sway=0.18, sway_ciclos=2 + k, fase=0.33 * k, forma="petala")

    # =================================================== bambuzais
    for nome, x0, z0, n, hmax, sinal in (("bambu_e", -3.35, -2.2, 5, 3.8, -1), ("bambu_d", 3.2, -2.3, 6, 3.9, 1),
                                         ("bambu_d2", 2.0, -3.2, 4, 3.9, 1), ("bambu_e2", -0.1, -3.0, 3, 4.0, -1)):
        gb_ = c.grupo(nome, pivo=(x0, YG, z0))
        for i in range(n):
            xx = x0 + sinal * 0.0 + (i - n / 2) * 0.17 + rng.uniform(-0.04, 0.04)
            h = hmax - rng.uniform(0, 0.6)
            topo = bambu(c, gb_, xx, z0 + rng.uniform(-0.15, 0.15), h, 0.055, inc=rng.uniform(-0.12, 0.12),
                         contorno=0.006 if z0 > -2.8 else 0.0, segs=5)
            folhas_bambu(c, gb_, topo, 8, rng, s=0.40)
            for yy in (h * 0.55, h * 0.78):
                folhas_bambu(c, gb_, (topo[0], yy, topo[2]), 4, rng, s=0.30)
        c.oscilar_multi(gb_, [("rot", "z", 1.8, 1, rng.random()), ("rot", "x", 0.8, 2, rng.random())])

    # =================================================== alvo de shuriken e boneco de treino
    ax_, az_ = -1.55, -0.95
    P(c.cilindro((ax_, 0.0, az_), 0.80, 0.020, "madeira", segs=6, eixo=(0, 1, 0.0)), 0.005)
    for dx in (-0.25, 0.25):
        P(c.cilindro((ax_ + dx * 0.0, 0.62, az_ - 0.05), 0.6, 0.02, "madeira", segs=6, eixo=(dx * 2.4, -1, -0.3)), 0.004)
    P(c.cilindro((ax_, 0.40, az_), 0.04, 0.34, "madeira", segs=16, eixo="z"), 0.007)
    for k, (rr, lin) in enumerate(((0.32, "branco"), (0.25, "vermelho"), (0.18, "branco"), (0.11, "vermelho"), (0.05, "ouro"))):
        P(c.cilindro((ax_, 0.40, az_ + 0.04 + k * 0.003), 0.003, rr, lin, segs=16, eixo="z"), 0)
    for k, (dx, dy, rot) in enumerate(((0.12, 0.08, 10), (-0.15, 0.04, 40), (0.03, -0.17, 25))):
        P(shuriken(c, ax_ + dx, 0.40 + dy, az_ + 0.052, 0.055, rot), 0.003)
    gsh = c.grupo("shuriken_voa", pivo=(ax_, 0.40, az_ + 0.06))
    c.peca(gsh, shuriken(c, ax_, 0.40, az_ + 0.058, 0.065, 0), 0.004)
    c.chaves_multi(gsh, {("pos", "x"): [(0, -2.4), (90, -2.4), (100, 0.0), (LOOP, 0.0)],
                         ("pos", "y"): [(0, 0.9), (90, 0.9), (100, 0.0), (160, 0.0), (172, -0.05), (186, -0.38), (LOOP, -0.38)],
                         ("pos", "z"): [(0, 0.5), (90, 0.5), (100, 0.0), (LOOP, 0.0)],
                         ("rot", "z"): [(0, 0), (90, 0), (100, 1080), (104, 1090), (108, 1068), (112, 1084), (130, 1078),
                                        (160, 1080), (186, 1260), (LOOP, 1260)],
                         ("vis", "xyz"): [(0, 0), (90, 1), (188, 0), (LOOP, 0)]}, interp="LINEAR")
    # boneco de treino
    dx_, dz_ = 1.55, -0.95
    P(c.caixa((dx_, 0.07, dz_), (0.46, 0.14, 0.38), "madeira", chanfro=0.015), 0.008, plano=True)
    gdm = c.grupo("boneco_treino", pivo=(dx_, 0.14, dz_))
    c.peca(gdm, c.cilindro((dx_, 0.14, dz_), 0.72, 0.075, "tronco", segs=10), 0.008)
    c.peca(gdm, c.caixa((dx_, 0.52, dz_ + 0.02), (0.46, 0.05, 0.05), "tronco"), 0.005)
    c.peca(gdm, c.caixa((dx_ - 0.12, 0.38, dz_ + 0.02), (0.05, 0.05, 0.20), "tronco"), 0.005)
    c.peca(gdm, c.caixa((dx_ + 0.12, 0.30, dz_ + 0.04), (0.20, 0.04, 0.04), "tronco"), 0.005)
    c.peca(gdm, c.esfera((dx_, 0.90, dz_), 0.10, "tronco", segs=10, aneis=6), 0.006)
    c.peca(gdm, c.tinta([(dx_ - 0.10, 0.92, dz_ + 0.095), (dx_ + 0.10, 0.92, dz_ + 0.095)], 0.04, linha="vermelho", normal=(0, 0, 1)), 0)
    c.peca(gdm, c.cilindro((dx_, 0.58, dz_), 0.12, 0.085, "vermelho", segs=10), 0.005)
    c.chaves(gdm, "rot", "z", [(0, 0), (60, 0), (64, -14), (72, 11), (80, -8), (88, 5), (96, -3), (104, 0), (LOOP, 0)])
    # suporte de armas (bokken)
    wx, wz = XP + 0.35, -1.25
    P(c.caixa((wx, 0.05, wz), (0.9, 0.10, 0.28), "madeira"), 0.006, plano=True)
    for dx in (-0.34, 0.34):
        P(c.caixa((wx + dx, 0.45, wz), (0.07, 0.8, 0.07), "madeira"), 0.006)
    P(c.caixa((wx, 0.66, wz), (0.8, 0.06, 0.07), "madeira"), 0.006)
    P(c.caixa((wx, 0.36, wz), (0.8, 0.05, 0.07), "madeira"), 0.006)
    for k, (dx, ang) in enumerate(((-0.20, 7), (0.0, -5), (0.22, 10))):
        P(c.cilindro((wx + dx, 0.10, wz + 0.05), 0.92, 0.022, "piso", segs=5, eixo=(math.sin(math.radians(ang)), 1, 0)), 0.004)
        P(c.cilindro((wx + dx + 0.09 * math.sin(math.radians(ang)), 0.52, wz + 0.05), 0.08, 0.03, "preto", segs=5,
                     eixo=(math.sin(math.radians(ang)), 1, 0)), 0)
    P(shuriken(c, wx - 0.3, 0.56, wz + 0.04, 0.06, 20), 0.003)
    P(shuriken(c, wx + 0.3, 0.80, wz + 0.04, 0.05, 0), 0.003)

    # =================================================== vagalumes (noite) e âncoras
    for k in range(6):
        vaga_lume(c, f"vl{k}", (rng.uniform(-3.5, 3.5), rng.uniform(0.3, 1.6), rng.uniform(-3.0, -1.8)), 0.25, "luz_amarela",
                  per="noite", ciclos=1, fase=k * 0.17)
    c.ancora("parede", (XP + 1.55, 1.95, ZP + 0.09), 0.5)
    c.ancora("teto", (0.0, 2.48, ZP + 0.25), 3.6)
    c.ancora("chao_e", (-2.05, 0.0, 0.35), 0.8)
    c.ancora("chao_d", (2.05, 0.0, 0.35), 0.8)
    c.ancora("mesa", (wx, 0.69, wz), 0.45)
    c.ancora("porta", (0.0, 2.0, ZP + 0.3), 0.4)


def main():
    a = args_padrao("lazer_gato_ninja")
    c = Cena("lazer_gato_ninja", PALETA)
    economizar(c)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
