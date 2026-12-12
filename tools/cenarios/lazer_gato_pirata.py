#!/usr/bin/env python3
"""Lazer do GATO PIRATA: a ILHA DO TESOURO (praia, não é convés de navio: o navio fica ancorado lá longe).

Praia com X marcado e pá que cava sozinha (evento), baú do tesouro que abre com moedas e brilhos (evento), mapa preso
numa estaca, coqueiros balançando (um coco cai e quica), ilha-caveira com olhos que brilham à noite, navio de velas
ancorado ao longe balançando, ondas e espuma, garrafa com mensagem boiando, caranguejo que anda de lado (evento),
gaivotas, fogueira com fagulhas, barris, âncora, bandeirinhas entre as palmeiras e estrelas/lua à noite.

  /tmp/bvenv/bin/python tools/cenarios/lazer_gato_pirata.py -o /tmp/cenarios/lazer_gato_pirata.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _gato_comum import (ceu, diamante, economizar, estrela4, estrela_grande, estrelas_piscando, exportar,  # noqa: E402
                             fumaca, nuvem, pisca_intervalos, queda, vaga_lume)

PALETA = {
    "areia": tons("F0D08E", 0.12, 0.24, 0.10),
    "areia_e": tons("D2AC6C", 0.14, 0.26, 0.0),
    "mar": tons("4FC9D9", 0.14, 0.28, 0.20),
    "mar_e": tons("2D9CBC", 0.14, 0.28, 0.10),
    "folha": tons("43A653", 0.20, 0.38, 0.22),
    "folha_e": tons("2E7C42", 0.20, 0.38, 0.10),
    "tronco": tons("93613B", 0.20, 0.36, 0.15),
    "coco": tons("5A3A24", 0.18, 0.34, 0.15),
    "pedra": tons("9A958F", 0.18, 0.34, 0.22),
    "madeira": tons("A06F40", 0.20, 0.36, 0.18),
    "madeira_e": tons("6B4528", 0.20, 0.36, 0.10),
    "ouro": tons("F6BE3C", 0.18, 0.34, 0.38),
    "vermelho": tons("D63A30", 0.18, 0.34, 0.22),
    "branco": tons("FBF6EE", 0.10, 0.22, 0.0),
    "perg": tons("EBD8A2", 0.14, 0.28, 0.0),
    "vela": tons("F6EDD4", 0.12, 0.26, 0.0),
    "metal": tons("8E97A6", 0.20, 0.38, 0.35),
    "caranguejo": tons("EA5640", 0.18, 0.34, 0.25),
    "ceu_dia": plano("78C8F2"),
    "ceu_dia2": plano("C9EBF8"),
    "ceu_tarde": plano("F28E5A"),
    "ceu_tarde2": plano("FFD08A"),
    "ceu_noite": plano("141B4A"),
    "ceu_noite2": plano("2E3678"),
    "nuvem": plano("FFFFFF"),
    "luz_amarela": plano("FFE27A"),
    "lua": plano("FFF4C8"),
    "chama": plano("FFA83A"),
    "luz_verde": plano("84FFA0"),
}

ZS = -1.30    # linha da praia


def poli_chao(c, pts, y, linha):
    P = [(x, y, z) for x, z in pts]
    (ax, _, az), (bx, _, bz), (cx_, _, cz) = P[0], P[1], P[2]
    if (bz - az) * (cx_ - ax) - (bx - ax) * (cz - az) < 0:
        P = P[::-1]
    return c.poligonos([P], linha)


def palmeira(c, nome, bx, bz, h, lean, seed, pivo_sway=1.0, grande=True, contorno=0.009, fronds=7):
    rng = random.Random(seed)
    n = 7
    pts, rad, lin = [], [], []
    for i in range(n + 1):
        t = i / n
        pts.append((bx + lean * t ** 1.7, h * t, bz))
        rad.append(0.13 - 0.06 * t if grande else 0.09 - 0.04 * t)
        if i < n:
            lin.append("tronco" if i % 2 == 0 else "madeira_e")
    c.peca("ilha", c.tubo(pts, rad, segs=7, linhas=lin, tampa0=False), contorno)
    topo = pts[-1]
    g = c.grupo(nome + "_copa", pivo=topo)
    c.peca(g, c.esfera((topo[0], topo[1] + 0.02, topo[2]), 0.10 if grande else 0.07, "tronco", segs=7, aneis=4), contorno * 0.7)
    for k in range(fronds):
        a = 2 * math.pi * k / fronds + rng.uniform(-0.2, 0.2)
        L = (1.05 if grande else 0.7) * rng.uniform(0.85, 1.1)

        def fn(s, t, a=a, L=L):
            w = 0.16 * (L / 1.0) * math.sin(math.pi * min(1, t * 0.95 + 0.05)) ** 0.8
            x0 = topo[0] + math.cos(a) * L * t
            z0 = topo[2] + math.sin(a) * L * t
            y0 = topo[1] + 0.22 * math.sin(math.pi * t * 0.75) - 0.55 * t ** 2
            px, pz = -math.sin(a), math.cos(a)
            return (x0 + px * w * (s - 0.5) * 2, y0 - 0.05 * abs(s - 0.5) * 2, z0 + pz * w * (s - 0.5) * 2)
        folha = c.solidify(c.folha(fn, 2, 5, "folha" if k % 2 == 0 else "folha_e"), 0.012)
        c.peca(g, folha, contorno * 0.6, ratio=0.4)
    for k in range(3):
        a = 2 * math.pi * k / 3 + seed
        c.peca(g, c.esfera((topo[0] + 0.1 * math.cos(a), topo[1] - 0.09, topo[2] + 0.1 * math.sin(a)), 0.065 if grande else 0.045, "coco",
                           segs=6, aneis=4), 0.005)
    c.oscilar_multi(g, [("rot", "z", 2.2 * pivo_sway, 1, rng.random()), ("rot", "x", 1.4 * pivo_sway, 2, rng.random())])
    return topo


def barril(c, x, z, h=0.42, r=0.17):
    ys = [0.0, h * 0.2, h * 0.5, h * 0.8, h]
    rs = [r * 0.82, r * 0.96, r, r * 0.96, r * 0.82]
    c.peca("ilha", c.tubo([(x, y, z) for y in ys], rs, segs=9, linhas=["madeira", "metal", "madeira", "metal"]), 0.008)
    c.peca("ilha", c.cilindro((x, h - 0.005, z), 0.01, r * 0.82, "madeira_e", segs=9), 0.0)


def construir(c: Cena):
    rng = random.Random(21)
    # =================================================== céu por período, sol, lua, nuvens
    ceu(c, {"dia": [("ceu_dia", 1.7, 16), ("ceu_dia2", -3, 1.7)],
            "tarde": [("ceu_tarde", 2.0, 16), ("ceu_tarde2", -3, 2.0)],
            "noite": [("ceu_noite", 2.0, 16), ("ceu_noite2", -3, 2.0)]}, z=-16)
    g = c.grupo("sol_dia", pivo=(2.6, 5.4, -15.0), periodo="dia")
    c.peca(g, c.cilindro((2.6, 5.4, -15.0), 0.05, 1.0, "luz_amarela", eixo="z", segs=22), 0, luz=True)
    for k in range(12):
        a = 2 * math.pi * k / 12
        c.peca(g, c.extrudar([(1.25, -0.13), (1.8, 0), (1.25, 0.13)], 0.03, "luz_amarela", origem=(2.6, 5.4, -15.0), rot=(0, 0, math.degrees(a))),
               0, luz=True)
    c.girar(g, "z", -1)
    g = c.grupo("sol_tarde", pivo=(-1.2, 1.9, -15.0), periodo="tarde")
    c.peca(g, c.cilindro((-1.2, 1.9, -15.0), 0.05, 1.7, "luz_amarela", eixo="z", segs=26), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.10, ciclos=1)
    g = c.grupo("lua", pivo=(-1.6, 5.4, -15.0), periodo="noite")
    c.peca(g, c.cilindro((-1.6, 5.4, -15.0), 0.05, 1.25, "lua", eixo="z", segs=26), 0, luz=True)
    c.peca(g, c.cilindro((-1.3, 5.6, -14.95), 0.02, 0.2, "ceu_noite2", eixo="z", segs=12), 0, luz=True)
    c.peca(g, c.cilindro((-1.9, 5.1, -14.95), 0.02, 0.15, "ceu_noite2", eixo="z", segs=12), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.08, ciclos=1)
    nuvem(c, "nuv_a", -3.0, 4.0, -13.0, 1.3, "nuvem", per="dia", deriva=0.8)
    nuvem(c, "nuv_b", 1.0, 3.1, -13.0, 1.0, "nuvem", per="dia", deriva=0.7, fase=0.4)
    nuvem(c, "nuv_c", 4.6, 4.4, -13.0, 1.2, "nuvem", per="dia", deriva=0.8, fase=0.7)
    nuvem(c, "nuv_t", -4.0, 3.2, -13.0, 1.2, "nuvem", per="tarde", deriva=0.8)
    nuvem(c, "nuv_t2", 3.5, 3.6, -13.0, 1.0, "nuvem", per="tarde", deriva=0.7, fase=0.5)
    estrelas_piscando(c, [(rng.uniform(-8, 8), rng.uniform(2.8, 7.5)) for _ in range(36)], -15.5, "luz_amarela", ngrupos=4, s=0.05,
                      prefixo="estr")
    estrela_grande(c, "estr_g0", 3.3, 4.8, -15.5, 0.18, "lua", 2, 0.0)
    estrela_grande(c, "estr_g1", -4.6, 3.6, -15.5, 0.15, "lua", 1, 0.4)
    # gaivotas (silhueta simétrica, bate asa por escala)
    for k, (cx, cy, amp, fa) in enumerate(((-1.8, 3.6, 2.0, 0.0), (2.2, 4.3, 2.4, 0.5))):
        for per in ("dia", "tarde"):
            gg = c.grupo(f"gaivota{k}_{per}", pivo=(cx, cy, -9.0), periodo=per)
            c.peca(gg, c.poligonos([[(cx - 0.50, cy + 0.10, -9.0), (cx - 0.24, cy + 0.06, -9.0), (cx, cy - 0.12, -9.0), (cx + 0.24, cy + 0.06, -9.0),
                                     (cx + 0.50, cy + 0.10, -9.0), (cx + 0.24, cy + 0.20, -9.0), (cx, cy, -9.0), (cx - 0.24, cy + 0.20, -9.0)]],
                               "branco"), 0)
            c.chaves_multi(gg, {("pos", "x"): [(q, amp * math.sin(2 * math.pi * (q / LOOP + fa))) for q in range(0, LOOP + 1, 10)],
                                ("pos", "y"): [(q, 0.35 * math.sin(2 * math.pi * 2 * (q / LOOP + fa))) for q in range(0, LOOP + 1, 10)],
                                ("esc", "y"): [(q, 0.55 + 0.45 * math.sin(2 * math.pi * 12 * q / LOOP)) for q in range(0, LOOP + 1, 4)]},
                       interp="LINEAR")

    # =================================================== mar, praia, espuma
    c.grupo("ilha")
    P = lambda ob, ct=0.0, **k: c.peca("ilha", ob, ct, **k)  # noqa: E731
    P(c.caixa((0, -0.08, -8.0), (40, 0.1, 13.4), "mar"), plano=True)
    P(c.caixa((0, -0.08, 0.6), (30, 0.16, 3.7 + 0.0), "areia"), plano=True)
    P(c.caixa((0, -0.04, ZS - 0.1), (30, 0.1, 0.5), "areia_e"), plano=True)
    for k in range(5):   # faixas de mar mais fundo
        P(c.tinta([(-12, -0.027, -2.3 - k * 0.9), (12, -0.027, -2.3 - k * 0.9)], 0.30 + 0.06 * k, normal=(0, 1, 0), linha="mar_e"))
    gm = c.grupo("espuma")
    pts_f = [(x, 0.012, ZS - 0.12 + 0.06 * math.sin(x * 2.2)) for x in [i * 0.5 - 6 for i in range(25)]]
    c.peca(gm, c.tinta(pts_f, 0.10, normal=(0, 1, 0), afasta=0.0, linha="branco"), 0)
    pts_f2 = [(x, 0.012, ZS - 0.30 + 0.05 * math.sin(x * 1.7 + 1)) for x in [i * 0.5 - 6 for i in range(25)]]
    c.peca(gm, c.tinta(pts_f2, 0.05, normal=(0, 1, 0), afasta=0.0, linha="branco"), 0)
    c.chaves_multi(gm, {("pos", "z"): [(q, 0.12 * math.sin(2 * math.pi * 3 * q / LOOP)) for q in range(0, LOOP + 1, 10)]}, interp="LINEAR")
    for k in range(4):
        go = c.grupo(f"ondas{k}", pivo=(0, -0.02, -3.0))
        for j in range(6):
            x = -5 + j * 2.0 + (k % 2) * 0.9
            z = -2.2 - k * 1.25 - 0.3 * (j % 2)
            c.peca(go, c.tinta([(x - 0.35, -0.02, z), (x, -0.02, z + 0.04), (x + 0.35, -0.02, z)], 0.035 + 0.01 * k, normal=(0, 1, 0), afasta=0.0,
                               linha="branco"), 0)
        c.oscilar(go, "pos", "x", 0.35, ciclos=1, fase=0.25 * k)
    # areia: dunas e detalhes
    for (x, z, r, hh) in ((-3.3, -0.5, 0.9, 0.28), (3.4, -0.6, 1.0, 0.3), (-4.3, 0.6, 0.9, 0.22), (4.6, 0.5, 0.9, 0.22)):
        P(c.esfera((x, 0.0, z), r, "areia", segs=10, aneis=5, escala=(1.0, hh / r, 0.7)), 0.0)
    for k, (x, z) in enumerate(((-0.6, 1.5), (0.9, 1.7), (-2.6, 1.3), (2.7, 1.4), (1.5, -0.9))):   # estrelas-do-mar e conchas
        if k % 2 == 0:
            pts = []
            for j in range(10):
                a = math.pi * j / 5 + 0.3 * k
                r = 0.075 if j % 2 == 0 else 0.032
                pts.append((x + r * math.cos(a), z + r * math.sin(a)))
            P(poli_chao(c, pts, 0.004, "vermelho"))
        else:
            P(c.esfera((x, 0.015, z), 0.04, "branco", segs=6, aneis=4, escala=(1.2, 0.6, 1.0)), 0.003)
    pegadas = [(-1.9 + 0.38 * i, 1.8 - 0.20 * i + (0.07 if i % 2 else -0.07)) for i in range(6)]
    for (x, z) in pegadas:
        P(c.cilindro((x, 0.001, z), 0.003, 0.028, "areia_e", segs=6))
        for dx, dz in ((-0.03, -0.04), (0.0, -0.05), (0.03, -0.04)):
            P(c.cilindro((x + dx, 0.001, z + dz), 0.003, 0.011, "areia_e", segs=5))

    # =================================================== ilha-caveira (direita ao fundo)
    sx, sz = 1.85, -3.3
    rocha = [c.esfera((sx, 0.45, sz), 0.95, "pedra", segs=10, aneis=6, escala=(1.15, 0.8, 0.85)),
             c.esfera((sx - 0.55, 0.15, sz + 0.25), 0.45, "pedra", segs=8, aneis=5),
             c.esfera((sx + 0.75, 0.12, sz + 0.2), 0.40, "pedra", segs=8, aneis=5),
             c.caixa((sx, 0.05, sz + 0.5), (0.7, 0.3, 0.3), "pedra", chanfro=0.05)]
    P(c.juntar_obs(rocha), 0.012)
    for dx in (-0.33, 0.33):
        P(c.esfera((sx + dx, 0.58, sz + 0.68), 0.20, "preto", segs=8, aneis=5, escala=(1, 1.2, 0.35)), 0.0)
    P(c.extrudar([(0, 0), (0.07, 0.0), (0.035, 0.16)], 0.02, "preto", origem=(sx - 0.035, 0.28, sz + 0.78)), 0.0)
    for k in range(5):
        P(c.caixa((sx - 0.20 + k * 0.10, 0.06, sz + 0.78), (0.07, 0.13, 0.02), "branco"), 0.0)
    ge = c.grupo("olhos_caveira", periodo="noite")
    for dx in (-0.33, 0.33):
        c.peca(ge, c.esfera((sx + dx, 0.55, sz + 0.76), 0.085, "luz_verde", segs=6, aneis=4, escala=(1, 1.1, 0.4)), 0, luz=True)
    c.oscilar(ge, "esc", "xyz", 0.12, ciclos=4)
    # coqueiro pequeno no topo e ondas ao redor da ilha
    palmeira(c, "palma_ilha", sx - 0.2, sz - 0.1, 1.55, 0.35, 4, grande=False, contorno=0.007, fronds=6)
    for k, ph in enumerate((0, 120)):
        gr = c.grupo(f"espuma_ilha{k}", pivo=(sx, -0.02, sz + 0.2))
        c.peca(gr, c.toro((sx, -0.01, sz + 0.2), 1.15, 0.018, "branco", segs=18, segs_tubo=3), 0)
        c.chaves_multi(gr, {("esc", "x"): [(q, 0.9 + 0.18 * (((q + ph) % LOOP) / LOOP)) for q in range(0, LOOP + 1, 10)],
                            ("esc", "z"): [(q, 0.6 + 0.12 * (((q + ph) % LOOP) / LOOP)) for q in range(0, LOOP + 1, 10)]}, interp="LINEAR")

    # =================================================== navio ancorado ao longe (balançando)
    nx, nz, ny = -1.15, -6.4, -0.05
    gn = c.grupo("navio", pivo=(nx, ny, nz))
    hull = c.extrudar([(-0.8, 0.0), (0.75, 0.0), (1.15, 0.34), (0.80, 0.30), (-0.55, 0.30), (-0.95, 0.50), (-1.05, 0.22)], 0.55, "madeira_e",
                      origem=(nx, ny, nz))
    c.peca(gn, hull, 0.02)
    c.peca(gn, c.extrudar([(-0.95, 0.30), (-0.55, 0.30), (-0.55, 0.62), (-0.95, 0.62)], 0.5, "madeira", origem=(nx, ny, nz)), 0.02)
    for k in range(4):
        c.peca(gn, c.cilindro((nx - 0.5 + k * 0.4, ny + 0.16, nz + 0.28), 0.005, 0.04, "preto", eixo="z", segs=6), 0)
    for mx, mh, mw in ((nx - 0.15, 1.5, 0.9), (nx + 0.55, 1.15, 0.7)):
        c.peca(gn, c.cilindro((mx, ny + 0.28, nz), mh, 0.035, "madeira", segs=6), 0.012)
        c.peca(gn, c.cilindro((mx - mw / 2, ny + 0.28 + mh * 0.80, nz + 0.05), mw, 0.018, "madeira", eixo="x", segs=5), 0.008)
        c.peca(gn, c.cilindro((mx - mw * 0.35, ny + 0.28 + mh * 0.32, nz + 0.05), mw * 0.7, 0.018, "madeira", eixo="x", segs=5), 0.008)
    c.peca(gn, c.tinta([(nx - 0.15, ny + 1.75, nz + 0.0), (nx + 1.1, ny + 0.5, nz + 0.0)], 0.012, linha="preto", afasta=0.0), 0)
    c.peca(gn, c.tinta([(nx - 0.15, ny + 1.75, nz + 0.0), (nx - 0.95, ny + 0.6, nz + 0.0)], 0.012, linha="preto", afasta=0.0), 0)
    c.oscilar_multi(gn, [("rot", "z", 2.0, 1, 0.0), ("pos", "y", 0.04, 2, 0.3)])
    for k, (mx, mh, mw) in enumerate(((nx - 0.15, 1.5, 0.9), (nx + 0.55, 1.15, 0.7))):
        gs = c.grupo(f"velas{k}", pivo=(mx, ny + 0.3 + mh * 0.5, nz + 0.07), pai="navio")
        for (yb, yt, w) in ((0.32, 0.80, 0.8), (0.82, 1.0, 0.6)) if k == 0 else ((0.32, 0.78, 0.7), (0.8, 1.0, 0.5)):
            yb_, yt_ = ny + 0.28 + mh * yb, ny + 0.28 + mh * yt

            def vela(s, t, mx=mx, yb_=yb_, yt_=yt_, w=mw * w / 0.9):
                return (mx + (s - 0.5) * w, lerp(yb_, yt_, t), nz + 0.06 + 0.13 * math.sin(math.pi * s) * (1 - 0.3 * t))
            c.peca(gs, c.solidify(c.folha(vela, 4, 3, "vela"), 0.01), 0.010)
        c.oscilar(gs, "rot", "y", 3.0, ciclos=2, fase=0.2 * k)
    gfn = c.grupo("bandeira_navio", pivo=(nx - 0.15, ny + 1.75, nz), pai="navio")

    def band(s, t, bx=nx - 0.15, by=ny + 1.75):
        return (bx + 0.35 * s, by - 0.20 * t + 0.03 * math.sin(s * 8), nz + 0.02 * math.sin(s * 6))
    c.peca(gfn, c.solidify(c.folha(band, 4, 2, "preto"), 0.008), 0.0)
    c.peca(gfn, c.esfera((nx - 0.15 + 0.12, ny + 1.65, nz + 0.03), 0.035, "branco", segs=5, aneis=3, escala=(1, 1, 0.3)), 0)
    c.oscilar_multi(gfn, [("rot", "y", 12, 4, 0.0), ("rot", "z", 3, 2, 0.3)])
    gl_ = c.grupo("janelas_navio", periodo="noite")
    for k in range(4):
        c.peca(gl_, c.caixa((nx - 0.5 + k * 0.38, ny + 0.17, nz + 0.282), (0.08, 0.07, 0.01), "luz_amarela"), 0, luz=True)
    c.peca(gl_, c.esfera((nx - 0.85, ny + 0.72, nz + 0.25), 0.05, "luz_amarela", segs=6, aneis=4), 0, luz=True)
    c.piscar(gl_, [(0, LOOP)])

    # =================================================== palmeiras e bandeirinhas
    topoA = palmeira(c, "palmA", -2.55, -1.0, 2.35, 0.75, 1)
    topoB = palmeira(c, "palmB", 2.65, -1.05, 2.25, -0.65, 2)
    palmeira(c, "palmC", -4.3, -1.2, 2.2, -0.4, 3, pivo_sway=0.8)
    palmeira(c, "palmD", 4.5, -1.3, 2.1, 0.4, 5, pivo_sway=0.8)
    # coco que cai (filho da copa A)
    gco = c.grupo("coco_cai", pivo=(topoA[0] + 0.25, topoA[1] - 0.12, topoA[2] + 0.12), pai="palmA_copa")
    c.peca(gco, c.esfera((topoA[0] + 0.25, topoA[1] - 0.12, topoA[2] + 0.12), 0.07, "coco", segs=7, aneis=4), 0.006)
    queda_h = topoA[1] - 0.12 - 0.07
    c.chaves_multi(gco, {("pos", "y"): [(0, 0), (130, 0), (150, -queda_h), (156, -queda_h + 0.28), (162, -queda_h), (166, -queda_h + 0.08),
                                        (170, -queda_h), (200, -queda_h), (LOOP, 0)],
                         ("pos", "x"): [(0, 0), (130, 0), (150, 0.35), (170, 0.55), (200, 0.55), (LOOP, 0)],
                         ("rot", "z"): [(0, 0), (130, 0), (170, -400), (200, -400), (LOOP, 0)],
                         ("esc", "xyz"): [(0, 1), (200, 1), (206, 0.01), (230, 0.01), (236, 1), (LOOP, 1)]}, interp="LINEAR")
    gpo = c.grupo("poeira_coco", pivo=(topoA[0] + 0.8, 0.03, topoA[2] + 0.12))
    c.peca(gpo, c.esfera((topoA[0] + 0.8, 0.05, topoA[2] + 0.12), 0.07, "areia", segs=6, aneis=4), 0)
    c.peca(gpo, c.esfera((topoA[0] + 0.88, 0.04, topoA[2] + 0.16), 0.05, "areia", segs=6, aneis=4), 0)
    c.chaves_multi(gpo, {("esc", "xyz"): [(0, 0.01), (150, 0.01), (153, 1.0), (172, 1.5), (180, 0.01), (LOOP, 0.01)]}, interp="LINEAR")
    # varal de bandeirinhas entre as palmeiras
    ax_, ay_ = topoA[0] + 0.3, topoA[1] - 0.2
    bx_, by_ = topoB[0] - 0.3, topoB[1] - 0.2
    caminho = [(lerp(ax_, bx_, t), lerp(ay_, by_, t) - 0.45 * math.sin(math.pi * t), -1.1) for t in [i / 10 for i in range(11)]]
    gv = c.grupo("bandeirinhas", pivo=(0, ay_, -1.1))
    c.peca(gv, c.tubo(caminho, 0.008, segs=4, linhas="madeira_e"), 0)
    cores = ["vermelho", "ouro", "branco", "mar_e", "folha"]
    for i in range(1, 10):
        px_, py_, pz_ = caminho[i]
        c.peca(gv, c.poligonos([[(px_ - 0.09, py_ - 0.01, pz_), (px_, py_ - 0.24, pz_), (px_ + 0.09, py_ - 0.01, pz_)]], cores[i % 5]), 0.004)
    c.oscilar_multi(gv, [("rot", "z", 1.2, 2, 0.0), ("rot", "x", 3.0, 3, 0.2)])

    # =================================================== baú do tesouro (evento: abre, solta moedas e brilhos)
    cx0, cz0 = 0.98, -0.78
    P(c.esfera((cx0, 0.0, cz0), 0.42, "areia_e", segs=9, aneis=4, escala=(1.2, 0.30, 1.0)), 0.0)
    P(c.caixa((cx0, 0.15, cz0), (0.56, 0.28, 0.34), "madeira", chanfro=0.015), 0.010, plano=True)
    P(c.caixa((cx0, 0.14, cz0 + 0.172), (0.58, 0.04, 0.01), "metal"), 0.0)
    for dx in (-0.2, 0.2):
        P(c.caixa((cx0 + dx, 0.15, cz0 + 0.172), (0.05, 0.30, 0.012), "metal"), 0.003)
    P(c.caixa((cx0, 0.19, cz0 + 0.178), (0.07, 0.09, 0.016), "ouro"), 0.003)
    P(c.caixa((cx0, 0.285, cz0), (0.50, 0.01, 0.30), "preto"), 0)
    gpilha = c.grupo("tesouro_pilha")
    for k, (dx, dz, dy, r) in enumerate(((0, 0, 0.0, 0.20), (-0.1, 0.03, 0.04, 0.14), (0.1, -0.02, 0.05, 0.13), (0.0, 0.05, 0.1, 0.1))):
        c.peca(gpilha, c.esfera((cx0 + dx, 0.29 + dy, cz0 + dz), r, "ouro", segs=7, aneis=4, escala=(1.2, 0.55, 0.9)), 0.004)
    for k, (dx, dz) in enumerate(((-0.15, 0.08), (0.12, 0.06), (0.0, -0.06), (0.18, -0.03))):
        c.peca(gpilha, c.cilindro((cx0 + dx, 0.40, cz0 + dz), 0.012, 0.04, "luz_amarela", eixo="z", segs=6), 0, luz=True)
    c.chaves(gpilha, "esc", "y", [(0, 1), (LOOP, 1)])
    gb = c.grupo("tampa_bau", pivo=(cx0, 0.29, cz0 - 0.17))
    c.peca(gb, c.cilindro((cx0 - 0.28, 0.29, cz0), 0.56, 0.18, "madeira", eixo="x", segs=10, tampa=True), 0.010)
    for dx in (-0.2, 0.2):
        c.peca(gb, c.toro((cx0 + dx, 0.29, cz0), 0.182, 0.012, "metal", segs=10, segs_tubo=3, rot=(0, 0, 90)), 0)
    c.peca(gb, c.caixa((cx0, 0.285, cz0 + 0.19), (0.07, 0.08, 0.016), "ouro"), 0.003)
    c.chaves_multi(gb, {("rot", "x"): [(0, 0), (50, 0), (62, -30), (66, -22), (80, -112), (170, -112), (188, -20), (196, 0), (LOOP, 0)]},
                   interp="BEZIER")
    # brilhos e moedas saltando
    for k, (dx, dy, qa) in enumerate(((-0.18, 0.62, 70), (0.12, 0.78, 98), (0.02, 0.55, 126), (0.22, 0.58, 144))):
        gs = c.grupo(f"brilho_bau{k}", pivo=(cx0 + dx, dy, cz0 + 0.1))
        c.peca(gs, estrela4(c, cx0 + dx, dy, cz0 + 0.1, 0.07, "luz_amarela"), 0, luz=True)
        c.chaves_multi(gs, {("esc", "xyz"): [(0, 0.001), (qa, 0.001), (qa + 6, 1.0), (qa + 14, 0.001), (LOOP, 0.001)],
                            ("rot", "z"): [(0, 0), (qa, 0), (qa + 14, 90), (LOOP, 90)]}, interp="LINEAR")
    for k, (dx, qa) in enumerate(((-0.1, 82), (0.1, 108))):
        gm_ = c.grupo(f"moeda_bau{k}", pivo=(cx0 + dx, 0.32, cz0))
        c.peca(gm_, c.cilindro((cx0 + dx, 0.32, cz0), 0.015, 0.045, "ouro", eixo="z", segs=7), 0.004)
        c.chaves_multi(gm_, {("pos", "y"): [(0, -0.1), (qa, -0.1), (qa + 12, 0.35), (qa + 26, -0.02), (qa + 28, -0.1), (LOOP, -0.1)],
                             ("pos", "x"): [(0, 0), (qa, 0), (qa + 28, 0.2 * (1 if k else -1)), (LOOP, 0.2 * (1 if k else -1))],
                             ("rot", "y"): [(0, 0), (qa, 0), (qa + 26, 540), (LOOP, 540)],
                             ("vis", "xyz"): [(0, 0), (qa, 1), (qa + 27, 1), (qa + 28, 0), (LOOP, 0)]}, interp="LINEAR")

    # =================================================== X do tesouro e pá que cava (evento)
    xx, xz = -1.05, -0.45
    for sg in (-1, 1):
        P(c.tinta([(xx - 0.2, 0.005, xz - 0.2 * sg), (xx + 0.2, 0.005, xz + 0.2 * sg)], 0.075, normal=(0, 1, 0), afasta=0.0, linha="vermelho"))
    P(c.esfera((xx + 0.45, 0.0, xz - 0.15), 0.26, "areia_e", segs=8, aneis=4, escala=(1.3, 0.45, 0.9)), 0.0)
    gp = c.grupo("pa", pivo=(xx - 0.15, 0.0, xz + 0.05))
    c.peca(gp, c.cilindro((xx - 0.15, 0.30, xz + 0.05), 0.55, 0.018, "madeira", segs=5, eixo=(0.0, 1, 0.0)), 0.005)
    c.peca(gp, c.cilindro((xx - 0.15, 0.84, xz + 0.05), 0.07, 0.03, "madeira", eixo="x", segs=5), 0.004)
    c.peca(gp, c.extrudar([(-0.07, 0.0), (0.07, 0.0), (0.055, 0.2), (0.0, 0.25), (-0.055, 0.2)], 0.015, "metal", origem=(xx - 0.15, 0.12, xz + 0.05)), 0.006)
    c.chaves_multi(gp, {("rot", "z"): [(0, 0), (8, 0), (16, 22), (24, 0), (32, 22), (40, 0), (48, 22), (56, 0), (LOOP, 0)],
                        ("pos", "y"): [(0, 0), (8, 0), (16, 0.10), (24, 0.0), (32, 0.10), (40, 0), (48, 0.10), (56, 0), (LOOP, 0)]},
                interp="BEZIER")
    for k, qa in enumerate((16, 32, 48)):
        gt = c.grupo(f"terra_voa{k}", pivo=(xx - 0.05, 0.2, xz))
        c.peca(gt, c.esfera((xx - 0.05, 0.2, xz), 0.04, "areia_e", segs=5, aneis=3), 0)
        c.chaves_multi(gt, {("pos", "x"): [(0, 0), (qa, 0), (qa + 14, 0.5), (LOOP, 0.5)],
                            ("pos", "y"): [(0, 0), (qa, 0), (qa + 7, 0.35), (qa + 14, -0.15), (LOOP, -0.15)],
                            ("vis", "xyz"): [(0, 0), (qa, 1), (qa + 14, 1), (qa + 15, 0), (LOOP, 0)]}, interp="LINEAR")

    # =================================================== mapa na estaca, bandeira pirata, âncora, barris, fogueira
    mx_, mz_ = -1.95, -0.2
    P(c.cilindro((mx_, 0.0, mz_), 1.45, 0.035, "madeira_e", segs=6), 0.007)
    gmp = c.grupo("mapa", pivo=(mx_, 1.38, mz_ + 0.05))

    def papel(s, t):
        return (mx_ - 0.30 + 0.60 * s, 1.40 - 0.50 * t + 0.015 * math.sin(s * 5), mz_ + 0.05 + 0.02 * math.sin(t * 4 + s * 3))
    c.peca(gmp, c.solidify(c.folha(papel, 4, 4, "perg"), 0.008), 0.006)
    coast = [(mx_ - 0.2, 1.25, mz_ + 0.075), (mx_ - 0.1, 1.31, mz_ + 0.078), (mx_ + 0.05, 1.28, mz_ + 0.078), (mx_ + 0.15, 1.20, mz_ + 0.075),
             (mx_ + 0.10, 1.12, mz_ + 0.075), (mx_ - 0.05, 1.10, mz_ + 0.075), (mx_ - 0.18, 1.16, mz_ + 0.075)]
    c.peca(gmp, c.tinta(coast, 0.012, fechado=True, afasta=0.0), 0)
    c.peca(gmp, c.tinta([(mx_ - 0.24, 1.05, mz_ + 0.076), (mx_ - 0.1, 1.07, mz_ + 0.076), (mx_ + 0.02, 1.02, mz_ + 0.076),
                         (mx_ + 0.12, 1.06, mz_ + 0.076)], 0.008, afasta=0.0, linha="vermelho"), 0)
    for sg in (-1, 1):
        c.peca(gmp, c.tinta([(mx_ + 0.10 - 0.04, 1.22 - 0.04 * sg, mz_ + 0.08), (mx_ + 0.10 + 0.04, 1.22 + 0.04 * sg, mz_ + 0.08)], 0.016,
                            linha="vermelho", afasta=0.0), 0)
    c.peca(gmp, c.cilindro((mx_ + 0.22, 1.36, mz_ + 0.075), 0.03, 0.014, "metal", eixo=(0.3, -0.4, 1), segs=5), 0.003)
    c.oscilar_multi(gmp, [("rot", "y", 5, 2, 0.0), ("rot", "z", 1.5, 1, 0.2)])
    # bandeira pirata (gato) numa vara
    fx, fz = 3.05, -0.30
    P(c.cilindro((fx, 0.0, fz), 1.75, 0.025, "madeira_e", segs=6), 0.007)
    gf = c.grupo("bandeira", pivo=(fx, 1.65, fz))

    def banda(s, t):
        return (fx + 0.05 + 0.55 * s, 1.72 - 0.38 * t + 0.03 * math.sin(s * 7), fz + 0.05 * math.sin(s * 9 + t))
    c.peca(gf, c.solidify(c.folha(banda, 6, 3, "preto"), 0.008), 0.0)
    c.peca(gf, c.esfera((fx + 0.28, 1.56, fz + 0.03), 0.075, "branco", segs=7, aneis=4, escala=(1, 1, 0.3)), 0)
    for sg in (-1, 1):
        c.peca(gf, c.extrudar([(0, 0), (0.025 * sg, 0.05), (0.05 * sg, 0.0)], 0.01, "branco", origem=(fx + 0.28 + 0.03 * sg, 1.62, fz + 0.04)), 0)
        c.peca(gf, c.tinta([(fx + 0.17, 1.46, fz + 0.04), (fx + 0.39, 1.50, fz + 0.04)], 0.014, linha="branco", afasta=0.0), 0)
        c.peca(gf, c.tinta([(fx + 0.17, 1.50, fz + 0.04), (fx + 0.39, 1.46, fz + 0.04)], 0.014, linha="branco", afasta=0.0), 0)
    c.oscilar_multi(gf, [("rot", "y", 9, 3, 0.0), ("rot", "z", 2, 2, 0.4)])
    # barris e caixote (direita)
    barril(c, 3.45, 0.25)
    barril(c, 3.05, 0.55, 0.38, 0.15)
    P(c.caixa((3.6, 0.14, -0.35), (0.42, 0.28, 0.42), "madeira", chanfro=0.012), 0.009, plano=True)
    P(c.tinta([(3.4, 0.285, -0.14), (3.8, 0.285, -0.14)], 0.02, normal=(0, 1, 0), linha="madeira_e"))
    # âncora
    ax0, az0 = 3.9, 0.75
    P(c.tubo([(ax0, 0.02, az0), (ax0, 0.55, az0)], 0.025, segs=6, linhas="metal"), 0.006)
    P(c.toro((ax0, 0.60, az0), 0.045, 0.012, "metal", segs=8, segs_tubo=3, rot=(90, 0, 0)), 0.003)
    P(c.tubo([(ax0 - 0.22, 0.14, az0), (ax0 - 0.15, 0.03, az0), (ax0, 0.0, az0), (ax0 + 0.15, 0.03, az0), (ax0 + 0.22, 0.14, az0)], 0.02, segs=5,
             linhas="metal"), 0.005)
    P(c.cilindro((ax0 - 0.12, 0.46, az0), 0.24, 0.018, "metal", eixo="x", segs=5), 0.004)
    # fogueira (esquerda, na frente)
    fx0, fz0 = -2.35, 0.65
    for k in range(7):
        a = 2 * math.pi * k / 7
        P(c.esfera((fx0 + 0.28 * math.cos(a), 0.05, fz0 + 0.28 * math.sin(a)), 0.07, "pedra", segs=6, aneis=4), 0.004)
    lenha = [c.cilindro((fx0 - 0.17, 0.08, fz0 - 0.05), 0.34, 0.04, "madeira_e", segs=5, eixo=(1, 0.15, 0.5)),
             c.cilindro((fx0 - 0.12, 0.08, fz0 + 0.14), 0.34, 0.04, "madeira_e", segs=5, eixo=(1, 0.15, -0.6)),
             c.cilindro((fx0 + 0.15, 0.08, fz0 - 0.10), 0.3, 0.04, "madeira_e", segs=5, eixo=(-0.3, 0.2, 1))]
    P(c.juntar_obs(lenha), 0.005)
    gf1 = c.grupo("fogo_a", pivo=(fx0, 0.1, fz0))
    for dx, h, rr in ((0, 0.36, 0.12), (-0.1, 0.24, 0.08), (0.11, 0.26, 0.08)):
        c.peca(gf1, c.cilindro((fx0 + dx, 0.1, fz0), h, rr, "chama", r_topo=0.005, segs=6), 0, luz=True)
    c.oscilar_multi(gf1, [("esc", "y", 0.2, 5, 0.0), ("esc", "x", 0.08, 7, 0.3)])
    gf2 = c.grupo("fogo_b", pivo=(fx0, 0.1, fz0))
    for dx, h in ((-0.04, 0.2), (0.06, 0.17)):
        c.peca(gf2, c.cilindro((fx0 + dx, 0.1, fz0 + 0.05), h, 0.06, "luz_amarela", r_topo=0.004, segs=5), 0, luz=True)
    c.oscilar_multi(gf2, [("esc", "y", 0.28, 6, 0.4)])
    fumaca(c, "fumaca_fogo", (fx0, 0.5, fz0), 1.1, 0.10, "branco", n=3, deriva=0.10, segs=6, subir_x=0.2)
    queda(c, "fagulhas", fx0 - 0.25, fx0 + 0.25, fz0, 0.2, 2.2, 0.6, 2, 2, "chama", tam=0.016, seed=2, vezes=1, sway=0.08, sway_ciclos=3,
          luz=True, subindo=True)
    P(c.cilindro((fx0 - 0.45, 0.07, fz0 + 0.5), 0.55, 0.075, "madeira", segs=6, eixo=(1, 0, -0.35)), 0.006)
    # garrafa com mensagem boiando
    gg = c.grupo("garrafa_mar", pivo=(-0.4, -0.02, -1.85))
    c.peca(gg, c.esfera((-0.4, 0.0, -1.85), 0.04, "luz_verde", segs=6, aneis=4, escala=(2.0, 0.8, 0.8)), 0.004)
    c.peca(gg, c.cilindro((-0.28, 0.0, -1.85), 0.05, 0.015, "luz_verde", segs=5, eixo=(1, 0.3, 0)), 0.003)
    c.peca(gg, c.cilindro((-0.22, 0.01, -1.85), 0.02, 0.016, "madeira", segs=5, eixo=(1, 0.3, 0)), 0.002)
    c.peca(gg, c.tinta([(-0.45, 0.02, -1.84), (-0.36, 0.02, -1.84)], 0.02, linha="perg", afasta=0.0), 0)
    c.chaves_multi(gg, {("pos", "y"): [(q, 0.02 * math.sin(2 * math.pi * 3 * q / LOOP)) for q in range(0, LOOP + 1, 10)],
                        ("rot", "z"): [(q, 12 * math.sin(2 * math.pi * 3 * q / LOOP + 1)) for q in range(0, LOOP + 1, 10)],
                        ("pos", "x"): [(q, 0.15 * math.sin(2 * math.pi * q / LOOP)) for q in range(0, LOOP + 1, 10)]}, interp="LINEAR")
    # caranguejo (evento: anda de lado)
    kx, kz = 1.0, 1.25
    gc = c.grupo("caranguejo", pivo=(kx, 0.0, kz))
    c.peca(gc, c.esfera((kx, 0.07, kz), 0.085, "caranguejo", segs=8, aneis=5, escala=(1.4, 0.6, 1.0)), 0.006)
    for sg in (-1, 1):
        c.peca(gc, c.tubo([(kx + 0.10 * sg, 0.08, kz + 0.06), (kx + 0.17 * sg, 0.13, kz + 0.10)], 0.012, segs=4, linhas="caranguejo"), 0.003)
        c.peca(gc, c.esfera((kx + 0.19 * sg, 0.14, kz + 0.11), 0.04, "caranguejo", segs=6, aneis=4, escala=(1.1, 0.8, 0.8)), 0.004)
        c.peca(gc, c.cilindro((kx + 0.04 * sg, 0.12, kz + 0.07), 0.04, 0.008, "preto", segs=4), 0)
        c.peca(gc, c.esfera((kx + 0.04 * sg, 0.17, kz + 0.07), 0.014, "branco", segs=5, aneis=3), 0)
        for j in range(3):
            c.peca(gc, c.tubo([(kx + 0.08 * sg, 0.06, kz + 0.02 - 0.04 * j), (kx + 0.16 * sg, 0.07, kz + 0.01 - 0.04 * j),
                               (kx + 0.19 * sg, 0.0, kz + 0.0 - 0.04 * j)], 0.007, segs=3, linhas="caranguejo"), 0)
    c.chaves_multi(gc, {("pos", "x"): [(0, 0), (60, 0), (84, 0.45), (110, 0.45), (140, 1.0), (170, 1.0), (205, 0.5), (230, 0.0), (LOOP, 0)],
                        ("pos", "y"): [(q, 0.012 * (1 if (q // 3) % 2 else 0) * (1 if 60 <= q <= 140 else 0)) for q in range(0, LOOP + 1, 3)],
                        ("pos", "z"): [(0, 0), (140, 0), (170, 0.0), (LOOP, 0)]}, interp="LINEAR")

    # =================================================== tabuleta (âncora de parede), âncoras
    tx, tz = 2.1, -0.95
    P(c.cilindro((tx - 0.52, 0.0, tz), 1.55, 0.04, "madeira_e", segs=6), 0.008)
    P(c.cilindro((tx + 0.52, 0.0, tz), 1.55, 0.04, "madeira_e", segs=6), 0.008)
    P(c.caixa((tx, 1.35, tz + 0.02), (1.20, 0.42, 0.05), "madeira", chanfro=0.012), 0.010, plano=True)
    for k in range(3):
        P(c.tinta([(tx - 0.55, 1.22 + k * 0.13, tz + 0.05), (tx + 0.55, 1.22 + k * 0.13, tz + 0.05)], 0.008, linha="madeira_e"))
    P(c.tinta([(tx - 0.45, 1.35, tz + 0.052), (tx - 0.1, 1.35, tz + 0.052), (tx - 0.19, 1.42, tz + 0.052)], 0.028, linha="vermelho", afasta=0.0))
    P(c.tinta([(tx - 0.1, 1.35, tz + 0.052), (tx - 0.19, 1.28, tz + 0.052)], 0.028, linha="vermelho", afasta=0.0))
    for sg in (-1, 1):
        P(c.tinta([(tx + 0.22 - 0.07, 1.35 - 0.07 * sg, tz + 0.052), (tx + 0.22 + 0.07, 1.35 + 0.07 * sg, tz + 0.052)], 0.03, linha="vermelho", afasta=0.0))
    P(c.tinta([(tx + 0.43, 1.25, tz + 0.052), (tx + 0.5, 1.45, tz + 0.052)], 0.012, linha="preto", afasta=0.0))
    c.ancora("parede", (tx, 1.35, tz + 0.07), 0.5)
    c.ancora("teto", (0.0, (ay_ + by_) / 2 + 0.02, -1.1), 2.35)
    c.ancora("chao_e", (-1.85, 0.0, 0.2), 0.8)
    c.ancora("chao_d", (3.0, 0.0, 1.15), 0.8)
    c.ancora("mesa", (3.45, 0.43, 0.25), 0.4)
    c.ancora("porta", (-2.55 + 0.75 * (1.2 / 2.35) ** 1.7, 1.2, -1.0 + 0.11), 0.45)


def main():
    a = args_padrao("lazer_gato_pirata")
    c = Cena("lazer_gato_pirata", PALETA)
    economizar(c)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
