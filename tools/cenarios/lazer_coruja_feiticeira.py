#!/usr/bin/env python3
"""Lazer da Coruja Feiticeira (feiticeira): CLAREIRA MÍSTICA DE FEITIÇARIA.

Círculo de runas no chão que gira (dois anéis em sentidos opostos) e solta um pulso mágico (evento), pedras em pé com
runas que acendem em sequência, portal de pedra com redemoinho girando, caldeirão borbulhando (bolha gigante que
estoura, evento) com fumaça roxa, livro de feitiços flutuando que vira páginas (evento), velas voando, cristais de
ametista pulsando, mesa de poções, gato preto de olhos brilhantes, vassoura que levanta voo e varre (evento), fogos-fátuos,
morcegos, cogumelos e árvores retorcidas com lanternas. No "dia" o céu é lilás, à tarde magenta, à noite lua crescente.

  /tmp/bvenv/bin/python tools/cenarios/lazer_coruja_feiticeira.py -o /tmp/cenarios/lazer_coruja_feiticeira.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
import _coruja_comum as L  # noqa: E402

PALETA = {
    "ceu_d1": plano("A58CE6"), "ceu_d2": plano("E3A9F2"), "ceu_d3": plano("FFDDC8"),
    "ceu_t1": plano("4A2A8C"), "ceu_t2": plano("BD4A9C"), "ceu_t3": plano("FF8C5E"),
    "ceu_n1": plano("150C42"), "ceu_n2": plano("3B2080"),
    "lua": plano("FFF1C8"),
    "grama": tons("33594F", 0.20, 0.38, 0.12),
    "grama2": tons("4C8A62", 0.20, 0.38, 0.16),
    "pedra": tons("7A769A", 0.20, 0.38, 0.22),
    "runa": plano("7FF7FF"),
    "runa2": plano("E58CFF"),
    "verde_luz": plano("78FF92"),
    "fogo": plano("FF9640"),
    "ametista": tons("9B5CE6", 0.22, 0.40, 0.30),
    "madeira": tons("9A6A45", 0.20, 0.36, 0.16),
    "tronco": tons("5E4062", 0.20, 0.38, 0.12),
    "folha_r": tons("8A52B8", 0.20, 0.38, 0.20),
    "folha_v": tons("3E7A5E", 0.20, 0.38, 0.16),
    "ferro": tons("3B3B4C", 0.20, 0.36, 0.28),
    "livro_c": tons("6B2FA8", 0.20, 0.36, 0.22),
    "papel": tons("F6ECD2", 0.12, 0.24, 0.0),
    "gato": tons("2D2640", 0.18, 0.34, 0.25),
    "cera": tons("F4EAD2", 0.14, 0.28, 0.0),
    "cogu_v": tons("D9443A", 0.18, 0.34, 0.22),
    "palha": tons("CDA54D", 0.20, 0.36, 0.2),
    "fumaca": plano("BC90F5"),
    "nuvem_p": plano("F2CCFF"),
    "nuvem_n": plano("3F2C86"),
}


def glifo(c, g, x, y, z, s, lin, k, normal=(0, 0, 1)):
    """Runa simples (tinta) variando por k, sobre uma superfície de normal +z."""
    padroes = [
        [((0, 1), (0, -1)), ((0, 0.3), (0.7, 0.8)), ((0, -0.1), (0.7, -0.6))],
        [((-0.5, 1), (-0.5, -1)), ((-0.5, 1), (0.5, 0.2)), ((0.5, 0.2), (-0.5, -0.4))],
        [((0, 1), (-0.6, -0.9)), ((0, 1), (0.6, -0.9)), ((-0.35, -0.1), (0.35, -0.1))],
        [((-0.6, 0.8), (0.6, 0.8)), ((0, 0.8), (0, -1)), ((-0.6, -0.4), (0.6, -0.4))],
        [((-0.5, 0.9), (0.5, -0.9)), ((0.5, 0.9), (-0.5, -0.9)), ((0, 0.9), (0, -0.9))],
    ]
    for (a, b) in padroes[k % len(padroes)]:
        c.peca(g, c.tinta([(x + a[0] * s, y + a[1] * s, z), (x + b[0] * s, y + b[1] * s, z)], 0.035 * s / 0.2 * 0.6,
                          normal=normal, afasta=0.0, linha=lin), 0, luz=True)


def construir(c: Cena):
    L.caixas_retas(c)
    rng = random.Random(21)
    zc = -7.5
    # ------------------------------------------------ céu por período
    L.ceu_bandas(c, {
        "dia": [("ceu_d1", 3.0, 10), ("ceu_d2", 1.3, 3.0), ("ceu_d3", -2, 1.3)],
        "tarde": [("ceu_t1", 1.9, 10), ("ceu_t2", 1.0, 1.9), ("ceu_t3", -2, 1.0)],
        "noite": [("ceu_n1", 1.2, 10), ("ceu_n2", -2, 1.2)],
    }, z=zc)
    g = c.grupo("sol_palido", pivo=(2.2, 2.1, zc + 0.05), pai="ceu_dia")
    L.disco(c, g, 2.2, 2.1, zc + 0.05, 0.7, "lua", segs=22)
    c.oscilar(g, "pos", "y", 0.08, ciclos=1)
    for per, (mx, my, mr, bg) in (("tarde", (3.1, 3.0, 0.8, "ceu_t1")), ("noite", (3.0, 2.95, 1.1, "ceu_n1"))):
        g = c.grupo(f"lua_{per}", pivo=(mx, my, zc + 0.06), pai=f"ceu_{per}")
        L.disco(c, g, mx, my, zc + 0.06, mr, "lua", segs=26)
        L.disco(c, g, mx + mr * 0.42, my + mr * 0.2, zc + 0.07, mr * 0.88, bg, segs=26)
    rs = random.Random(5)
    estr = [(rs.uniform(-9, 9), rs.uniform(1.9, 4.4), rs.uniform(0.05, 0.11)) for _ in range(28)]
    L.estrelas_ceu(c, "ceu_noite", estr, zc + 0.08, lin="lua", prefixo="estr_n", n_grupos=4, indiv=7)
    L.estrelas_ceu(c, "ceu_tarde", [(x, y + 0.4, s * 0.8) for x, y, s in estr[:9]], zc + 0.08, lin="lua", prefixo="estr_t", n_grupos=2, indiv=3)
    L.nuvem_vaga(c, "nuvem_d0", "ceu_dia", 2.9, zc + 0.1, 1.6, "nuvem_p", -10, 10, 0.2)
    L.nuvem_vaga(c, "nuvem_d1", "ceu_dia", 1.9, zc + 0.1, 1.2, "nuvem_p", -10, 10, 0.65)
    L.nuvem_vaga(c, "nuvem_t0", "ceu_tarde", 2.2, zc + 0.1, 1.4, "nuvem_p", -10, 10, 0.4)
    L.nuvem_vaga(c, "nuvem_n0", "ceu_noite", 3.1, zc + 0.1, 1.5, "nuvem_n", -10, 10, 0.5)
    for per, q0 in (("noite", 140),):
        x0, y0 = 5.0, 4.2
        g = c.grupo(f"cadente_{per}", pivo=(x0, y0, zc + 0.1), pai=f"ceu_{per}")
        c.peca(g, c.poligonos([[(x0, y0, zc + 0.1), (x0 + 1.0, y0 + 0.5, zc + 0.1), (x0 + 0.02, y0 + 0.06, zc + 0.1)]], "runa"), 0, luz=True)
        L.estrela4(c, g, x0, y0, zc + 0.1, 0.14, "runa")
        c.chaves_multi(g, {("pos", "x"): [(0, 0), (q0, 0), (q0 + 22, -6.5), (LOOP, -6.5)],
                           ("pos", "y"): [(0, 0), (q0, 0), (q0 + 22, -2.6), (LOOP, -2.6)],
                           ("vis", "xyz"): [(0, 0), (q0 - 1, 0), (q0, 1), (q0 + 20, 1), (q0 + 21, 0), (LOOP, 0)]}, interp="LINEAR")

    # ------------------------------------------------ terreno
    c.grupo("terreno")
    for k, x in enumerate(range(-12, 13, 3)):
        c.peca("terreno", c.esfera((x + (k % 2), -0.7, -7.0), 2.6, "folha_v", segs=10, aneis=6, escala=(1.6, 0.75, 0.5)), 0)
    c.peca("terreno", c.caixa((0, -0.1, -3.0), (30, 0.2, 10.0), "grama"), 0, plano=True)
    c.peca("terreno", c.caixa((0, -0.1, 1.8), (30, 0.2, 1.0), "grama"), 0, plano=True)
    cl = c.cilindro((0, 0.0, 0.0), 0.012, 1.95, "grama2", segs=28)
    c.peca("terreno", cl, 0)
    L.tufos(c, "terreno", -4.5, 4.5, -2.2, 1.9, 36, "grama2", seed=6, h=0.15)
    # árvores de fundo
    for k in range(10):
        x = -9 + k * 2.0 + rng.uniform(-0.4, 0.4)
        z = -5.0 - 0.6 * (k % 3)
        h = rng.uniform(2.4, 3.3)
        c.peca("terreno", c.cilindro((x, 0, z), h * 0.3, 0.13, "tronco", segs=5), 0)
        obs = [c.esfera((x, h * 0.5, z), 0.65, "folha_r", segs=7, aneis=5, escala=(1, 1.3, 1)),
               c.esfera((x, h * 0.78, z), 0.46, "folha_r", segs=7, aneis=5, escala=(1, 1.2, 1))]
        c.peca("terreno", c.juntar_obs(obs), 0)

    # ------------------------------------------------ círculo de runas no chão (gira) e pulso mágico (evento)
    cx0, cz0 = 0.0, 0.05
    y0 = 0.02
    g = c.grupo("circulo_ext", pivo=(cx0, y0, cz0))
    c.peca(g, c.toro((cx0, y0, cz0), 1.55, 0.022, "runa", segs=36, segs_tubo=3), 0, luz=True)
    c.peca(g, c.toro((cx0, y0, cz0), 1.28, 0.016, "runa", segs=32, segs_tubo=3), 0, luz=True)
    for k in range(12):
        a = 2 * math.pi * k / 12
        xr, zr = cx0 + 1.415 * math.cos(a), cz0 + 1.415 * math.sin(a)
        for (da, ds) in ((0, 0.11), (0.055, 0.06)):
            pts = [(cx0 + (1.415 - ds) * math.cos(a + da), y0, cz0 + (1.415 - ds) * math.sin(a + da)),
                   (cx0 + (1.415 + ds) * math.cos(a + da), y0, cz0 + (1.415 + ds) * math.sin(a + da))]
            c.peca(g, c.tinta(pts, 0.03, normal=(0, 1, 0), afasta=0.002, linha="runa2"), 0, luz=True)
    c.girar(g, "y", 1)
    g = c.grupo("circulo_int", pivo=(cx0, y0, cz0))
    c.peca(g, c.toro((cx0, y0 + 0.003, cz0), 0.95, 0.018, "runa2", segs=30, segs_tubo=3), 0, luz=True)
    estrela = [(cx0 + 0.95 * math.cos(math.radians(90 + 144 * k)), y0 + 0.004, cz0 + 0.95 * math.sin(math.radians(90 + 144 * k))) for k in range(6)]
    c.peca(g, c.tinta(estrela, 0.028, normal=(0, 1, 0), afasta=0.002, linha="runa"), 0, luz=True)
    c.girar(g, "y", -1)
    g = c.grupo("pulso_magico", pivo=(cx0, y0, cz0))
    c.peca(g, c.toro((cx0, y0 + 0.01, cz0), 1.0, 0.03, "runa", segs=32, segs_tubo=3), 0, luz=True)
    c.chaves_multi(g, {("esc", "xyz"): [(0, 0.01), (168, 0.01), (172, 0.4), (212, 1.9), (LOOP, 1.9)],
                       ("vis", "xyz"): [(0, 0), (170, 1), (212, 0), (LOOP, 0)]}, interp="LINEAR")
    for k, (dx, dz, q0) in enumerate(((-0.5, -0.3, 172), (0.55, -0.2, 178), (0.0, 0.5, 184))):
        g = c.grupo(f"fagulha{k}", pivo=(cx0 + dx, y0, cz0 + dz))
        L.estrela4(c, g, cx0 + dx, y0 + 0.05, cz0 + dz, 0.13, "runa2")
        c.chaves_multi(g, {("pos", "y"): [(0, 0), (q0, 0), (q0 + 40, 1.4), (LOOP, 1.4)],
                           ("esc", "xyz"): [(0, 0.01), (q0, 0.01), (q0 + 8, 1.2), (q0 + 30, 0.7), (q0 + 40, 0.01), (LOOP, 0.01)],
                           ("rot", "y"): [(0, 0), (q0, 0), (q0 + 40, 300), (LOOP, 300)]}, interp="LINEAR")

    # ------------------------------------------------ portal de pedra com redemoinho
    pz = -2.35
    for sx in (-1, 1):
        c.peca("terreno", c.cilindro((sx * 0.95, 0, pz), 2.05, 0.28, "pedra", r_topo=0.22, segs=6), 0.012)
    c.peca("terreno", c.caixa((0, 2.18, pz), (2.5, 0.28, 0.5), "pedra", chanfro=0.0), 0.012)
    c.peca("terreno", c.caixa((0, 2.4, pz), (0.9, 0.2, 0.4), "pedra"), 0.01)
    pc, pr = 1.18, 0.82
    disco = c.cilindro((0, pc, pz + 0.05), 0.02, pr, "ceu_n2", eixo="z", segs=28)
    c.mover(disco, escala=(1.0, 1.3, 1.0), pivo=(0, pc, pz + 0.05))
    c.peca("terreno", disco, 0, luz=True)
    g = c.grupo("portal_giro", pivo=(0, pc, pz + 0.09))
    for arm in range(3):
        pts = []
        for i in range(12):
            t = i / 11
            a = arm * 2 * math.pi / 3 + t * 3.4
            r = 0.08 + 0.7 * t
            pts.append((r * math.cos(a), pc + r * math.sin(a) * 1.28, pz + 0.09))
        c.peca(g, c.tubo(pts, [0.012 + 0.018 * (1 - i / 11) for i in range(12)], [0.004] * 12, segs=4, linhas="runa" if arm != 1 else "runa2"), 0, luz=True)
    c.peca(g, c.cilindro((0, pc, pz + 0.09), 0.02, 0.1, "lua", eixo="z", segs=10), 0, luz=True)
    c.girar(g, "z", -2)
    g = c.grupo("portal_pulso", pivo=(0, pc, pz + 0.07))
    pr2 = c.toro((0, pc, pz + 0.07), 0.72, 0.03, "runa2", segs=28, segs_tubo=3, rot=(90, 0, 0))
    c.mover(pr2, escala=(1.0, 1.3, 1.0), pivo=(0, pc, pz + 0.07))
    c.peca(g, pr2, 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.07, ciclos=3)
    g = c.grupo("runas_portal_a", pivo=(0, 1.0, pz))
    for k, yy in enumerate((0.55, 1.05, 1.55)):
        glifo(c, g, -0.95, yy, pz + 0.26, 0.11, "runa", k)
    c.piscar(g, [(0, 60), (70, 130), (140, 200), (210, LOOP)])
    g = c.grupo("runas_portal_b", pivo=(0, 1.0, pz))
    for k, yy in enumerate((0.55, 1.05, 1.55)):
        glifo(c, g, 0.95, yy, pz + 0.26, 0.11, "runa2", k + 2)
    c.piscar(g, [(0, 30), (40, 100), (110, 170), (180, LOOP)])

    # ------------------------------------------------ pedras em pé com runas que acendem em sequência
    pedras = [(-3.6, -1.7, 1.7), (-2.75, -2.0, 2.15), (-1.9, -2.3, 1.45), (1.95, -2.35, 1.55), (2.8, -2.0, 2.1), (3.7, -1.65, 1.5)]
    for k, (x, z, h) in enumerate(pedras):
        ob = c.cilindro((x, 0, z), h, 0.34, "pedra", r_topo=0.2, segs=5)
        c.mover(ob, rot=(0, 0, (k % 3 - 1) * 4), pivo=(x, 0, z))
        c.peca("terreno", ob, 0.013)
        g = c.grupo(f"runa_pedra{k}", pivo=(x, h * 0.5, z + 0.3))
        glifo(c, g, x, h * 0.62, z + 0.3, 0.13, "runa" if k % 2 else "runa2", k)
        glifo(c, g, x, h * 0.32, z + 0.31, 0.10, "runa" if k % 2 else "runa2", k + 3)
        a = k * 40
        c.piscar(g, [(a % 120, a % 120 + 50), (a % 120 + 120, a % 120 + 170)])

    # ------------------------------------------------ caldeirão borbulhando (esquerda)
    kx, kz = -1.75, -0.35
    for k in range(3):  # lenha
        c.peca("terreno", c.cilindro((kx - 0.2, 0.05, kz + 0.15 * k - 0.15), 0.4, 0.045, "madeira", eixo=(1, 0.1, 0.2 * (k - 1)), segs=5), 0.004)
    L.chama(c, "fogo_cald0", "terreno", kx - 0.05, 0.08, kz + 0.1, 0.24, "fogo", "lua", ciclos=5)
    L.chama(c, "fogo_cald1", "terreno", kx + 0.12, 0.08, kz - 0.08, 0.2, "fogo", "lua", ciclos=4, fase=0.4)
    for a in (0.5, 2.6, 4.7):
        c.peca("terreno", c.cilindro((kx + 0.3 * math.cos(a), 0.0, kz + 0.3 * math.sin(a)), 0.3, 0.025, "ferro", segs=5), 0.004)
    c.peca("terreno", c.esfera((kx, 0.52, kz), 0.42, "ferro", segs=14, aneis=9, escala=(1, 0.85, 1)), 0.012)
    c.peca("terreno", c.toro((kx, 0.78, kz), 0.33, 0.05, "ferro", segs=16, segs_tubo=5), 0.007)
    c.peca("terreno", c.cilindro((kx, 0.77, kz), 0.01, 0.33, "verde_luz", segs=16), 0, luz=True)
    g = c.grupo("caldo_ondas", pivo=(kx, 0.79, kz))
    c.peca(g, c.cilindro((kx, 0.785, kz), 0.01, 0.2, "lua", segs=12), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.12, ciclos=4)
    for k in range(3):  # bolhas
        g = c.grupo(f"bolha{k}", pivo=(kx + (k - 1) * 0.12, 0.8, kz + (1 - k) * 0.05))
        c.peca(g, c.esfera((kx + (k - 1) * 0.12, 0.8, kz + (1 - k) * 0.05), 0.055, "verde_luz", segs=6, aneis=4), 0.004, luz=True)
        off = k * 55
        tr_y = [(q, 0.35 * (((q + off) % 100) / 100.0)) for q in range(0, LOOP + 1, 10)]
        tr_e = [(q, max(0.02, math.sin(math.pi * (((q + off) % 100) / 100.0)) * 1.1)) for q in range(0, LOOP + 1, 10)]
        c.chaves_multi(g, {("pos", "y"): tr_y, ("esc", "xyz"): tr_e}, interp="LINEAR")
    g = c.grupo("bolha_gigante", pivo=(kx, 0.8, kz))
    c.peca(g, c.esfera((kx, 0.8, kz), 0.26, "verde_luz", segs=10, aneis=7), 0.006, luz=True)
    c.peca(g, c.esfera((kx - 0.08, 0.88, kz + 0.2), 0.05, "lua", segs=5, aneis=3), 0, luz=True)
    c.chaves_multi(g, {("esc", "xyz"): [(0, 0.01), (84, 0.01), (104, 1.0), (110, 1.15), (111, 0.01), (196, 0.01), (214, 1.0), (220, 1.15), (221, 0.01), (LOOP, 0.01)],
                       ("pos", "y"): [(0, 0), (84, 0), (110, 0.18), (111, 0.0), (196, 0), (220, 0.18), (221, 0), (LOOP, 0)]}, interp="LINEAR")
    L.fumaca(c, "fumaca_cald", "terreno", kx, 0.85, kz, lin="fumaca", n=3, altura=1.0, r=0.1, deriva=0.12, cresce=1.5)

    # ------------------------------------------------ mesa de poções (toco) e livro de feitiços flutuando
    mx_, mz_ = 1.85, -0.5
    c.peca("terreno", c.cilindro((mx_, 0, mz_), 0.5, 0.38, "tronco", r_topo=0.32, segs=10), 0.012)
    c.peca("terreno", c.cilindro((mx_, 0.5, mz_), 0.03, 0.36, "madeira", segs=10), 0.006)
    cores_p = ["runa", "runa2", "verde_luz"]
    for k, dx in enumerate((-0.17, 0.0, 0.17)):
        g = c.grupo(f"pocao{k}", pivo=(mx_ + dx, 0.53, mz_ + 0.05 * (k % 2)))
        px_, pz_ = mx_ + dx, mz_ + 0.05 * (k % 2) - 0.03
        c.peca(g, c.cilindro((px_, 0.53, pz_), 0.1 + 0.03 * k, 0.07 - 0.01 * k, cores_p[k], segs=8, r_topo=0.075 - 0.01 * k), 0.005, luz=True)
        c.peca(g, c.cilindro((px_, 0.63 + 0.03 * k, pz_), 0.06, 0.025, cores_p[k], segs=6), 0.004, luz=True)
        c.peca(g, c.cilindro((px_, 0.69 + 0.03 * k, pz_), 0.03, 0.03, "madeira", segs=6), 0.004)
        c.oscilar(g, "esc", "xyz", 0.05, ciclos=2 + k, fase=k * 0.2)
    c.peca("terreno", c.esfera((mx_ + 0.3, 0.56, mz_ + 0.05), 0.06, "ferro", segs=8, aneis=5, escala=(1, 0.6, 1)), 0.005)
    bx, by, bz = 1.35, 1.62, -0.75
    g = c.grupo("livro_voador", pivo=(bx, by, bz))
    c.peca(g, c.caixa((bx - 0.2, by, bz), (0.4, 0.5, 0.04), "livro_c"), 0.007)
    c.peca(g, c.caixa((bx + 0.2, by, bz), (0.4, 0.5, 0.04), "livro_c"), 0.007)
    c.peca(g, c.caixa((bx - 0.19, by, bz + 0.03), (0.34, 0.45, 0.02), "papel"), 0.003)
    c.peca(g, c.caixa((bx + 0.19, by, bz + 0.03), (0.34, 0.45, 0.02), "papel"), 0.003)
    c.peca(g, c.cilindro((bx, by - 0.25, bz), 0.5, 0.03, "livro_c", segs=6), 0.005)
    for r in range(5):
        for s_ in (-1, 1):
            c.peca(g, c.tinta([(bx + s_ * 0.05, by + 0.17 - r * 0.07, bz + 0.0405), (bx + s_ * 0.3, by + 0.17 - r * 0.07, bz + 0.0405)], 0.012, linha="tronco"), 0)
    c.oscilar_multi(g, [("pos", "y", 0.07, 1, 0.0), ("rot", "z", 3, 2, 0.0)])
    for k, q0 in enumerate((24, 118)):  # páginas que viram (eventos)
        gp = c.grupo(f"pag_voa{k}", pivo=(bx, by, bz + 0.045), pai="livro_voador")
        c.peca(gp, c.caixa((bx + 0.19, by, bz + 0.045), (0.34, 0.45, 0.006), "papel"), 0.003)
        c.peca(gp, c.tinta([(bx + 0.08, by + 0.1, bz + 0.049), (bx + 0.3, by + 0.1, bz + 0.049)], 0.012, linha="tronco"), 0)
        c.chaves_multi(gp, {("rot", "y"): [(0, 0), (q0, 0), (q0 + 14, -90), (q0 + 26, -176), (q0 + 27, -176), (q0 + 28, 0), (LOOP, 0)],
                            ("vis", "xyz"): [(0, 0), (q0, 1), (q0 + 27, 1), (q0 + 28, 0), (LOOP, 0)]}, interp="LINEAR")
    for k in range(3):
        L.vagalume(c, f"brilho_livro{k}", "terreno", bx, by + 0.1, bz + 0.1, 0.45, 0.3, 0.1, k * 0.33, lin="runa2", kx=1, ky=2, kz=1, tam=0.03, piscar=2)
    # velas flutuando
    for k, (x, y, z, ph) in enumerate(((-0.95, 1.65, -0.95, 0.0), (0.45, 2.05, -1.35, 0.4), (-1.35, 1.25, -0.2, 0.7))):
        g = c.grupo(f"vela{k}", pivo=(x, y, z))
        c.peca(g, c.cilindro((x, y, z), 0.2, 0.04, "cera", segs=8), 0.005)
        c.peca(g, c.cilindro((x, y + 0.19, z), 0.03, 0.045, "cera", segs=8, r_topo=0.012), 0)
        c.peca(g, c.cilindro((x, y - 0.03, z), 0.02, 0.06, "ferro", segs=8), 0.004)
        c.oscilar_multi(g, [("pos", "y", 0.07, 1, ph), ("pos", "x", 0.04, 2, ph)])
        L.chama(c, f"fogo_vela{k}", g, x, y + 0.2, z, 0.12, "fogo", "lua", ciclos=5, fase=ph)

    # ------------------------------------------------ cristais de ametista (direita e esquerda)
    for gx, gz, nome in ((3.0, 0.05, "cristais_d"), (-3.1, -0.15, "cristais_e")):
        obs_n, obs_l = [], []
        for k, (dx, dz, h, r, inc) in enumerate(((0, 0, 0.8, 0.13, (0.1, 0.0)), (0.2, 0.1, 0.55, 0.1, (0.35, 0.1)), (-0.2, 0.05, 0.6, 0.1, (-0.3, 0.0)),
                                                  (0.05, -0.2, 0.45, 0.09, (0.0, -0.3)), (0.32, -0.1, 0.35, 0.07, (0.4, 0.0)))):
            (obs_l if k % 2 == 0 else obs_n).extend(L.cristal(c, gx + dx, gz + dz, h, r, "runa2" if k % 2 == 0 else "ametista", incl=inc))
        c.peca("terreno", c.juntar_obs(obs_n), 0.008)
        g = c.grupo(nome, pivo=(gx, 0, gz))
        c.peca(g, c.juntar_obs(obs_l), 0.008, luz=True)
        c.oscilar(g, "esc", "xyz", 0.05, ciclos=2, fase=0.3 if gx < 0 else 0.0)

    # ------------------------------------------------ gato preto de olhos brilhantes
    ox, oz = -3.05, -0.95
    c.peca("terreno", c.esfera((ox, 0.1, oz), 0.26, "pedra", segs=8, aneis=5, escala=(1, 0.55, 1)), 0.009)
    c.peca("terreno", c.esfera((ox, 0.4, oz), 0.19, "gato", segs=9, aneis=7, escala=(1, 1.15, 1)), 0.008)
    c.peca("terreno", c.esfera((ox, 0.66, oz + 0.04), 0.13, "gato", segs=9, aneis=6), 0.007)
    for s_ in (-1, 1):
        c.peca("terreno", c.extrudar([(0, 0), (0.05 * s_, 0.09), (0.11 * s_, 0.0)], 0.04, "gato", origem=(ox + s_ * 0.03 - (0.0), 0.74, oz + 0.04)), 0.004)
    g = c.grupo("gato_olhos", pivo=(ox, 0.68, oz + 0.16))
    for s_ in (-1, 1):
        c.peca(g, c.esfera((ox + s_ * 0.05, 0.68, oz + 0.155), 0.028, "verde_luz", segs=6, aneis=4, escala=(1, 1, 0.5)), 0, luz=True)
        c.peca(g, c.caixa((ox + s_ * 0.05, 0.68, oz + 0.175), (0.01, 0.04, 0.005), "preto"), 0)
    c.piscar(g, [(0, 70), (74, 160), (164, 200), (204, LOOP)])
    g = c.grupo("gato_rabo", pivo=(ox + 0.12, 0.2, oz - 0.1))
    c.peca(g, c.tubo([(ox + 0.12, 0.2, oz - 0.1), (ox + 0.32, 0.2, oz - 0.05), (ox + 0.38, 0.38, oz + 0.05), (ox + 0.3, 0.55, oz + 0.1)], [0.04, 0.038, 0.03, 0.02], segs=6, linhas="gato"), 0.005)
    c.oscilar(g, "rot", "y", 20, ciclos=3)

    # ------------------------------------------------ vassoura que levanta voo e varre (evento)
    vx, vz = 2.75, -1.15
    g = c.grupo("vassoura", pivo=(vx, 0.0, vz))
    c.peca(g, c.cilindro((vx, 0.0, vz), 1.5, 0.022, "madeira", segs=5, eixo=(0.18, 1.0, -0.05)), 0.006)
    c.peca(g, c.cilindro((vx, 0.0, vz), 0.32, 0.1, "palha", segs=8, eixo=(-0.18, -1.0, 0.05), r_topo=0.02), 0.007)
    c.chaves_multi(g, {("pos", "y"): [(0, 0), (50, 0), (72, 0.55), (150, 0.55), (172, 0.0), (LOOP, 0)],
                       ("pos", "x"): [(0, 0), (50, 0), (72, -0.4), (150, -0.4), (172, 0), (LOOP, 0)],
                       ("rot", "z"): [(0, 0), (50, 0), (72, 55), (86, 50), (100, 60), (114, 50), (128, 60), (140, 52), (150, 52), (172, 0), (LOOP, 0)]},
                interp="LINEAR")

    # ------------------------------------------------ árvores retorcidas com lanternas roxas e ervas penduradas
    for x0, sg in ((-4.3, 1), (4.3, -1)):
        cam = [(x0, 0, -1.6), (x0 + 0.25 * sg, 0.9, -1.6), (x0 - 0.1 * sg, 1.8, -1.6), (x0 + 0.3 * sg, 2.8, -1.6)]
        c.peca("terreno", c.tubo(cam, [0.4, 0.3, 0.26, 0.2], segs=8, linhas="tronco"), 0.012)
        gal = [(x0 - 0.05 * sg, 1.75, -1.6), (x0 - 0.8 * sg, 2.0, -1.5), (x0 - 1.5 * sg, 1.85, -1.4)]
        c.peca("terreno", c.tubo(gal, [0.12, 0.08, 0.04], segs=6, linhas="tronco"), 0.008)
        f = [c.esfera((x0 + dx * sg, 3.0 + dy, -1.6), r, "folha_r", segs=8, aneis=5) for dx, dy, r in ((0, 0, 0.7), (-0.7, 0.2, 0.55), (0.6, 0.1, 0.5))]
        c.peca("terreno", c.juntar_obs(f), 0.01)
    for k, (x, sg) in enumerate(((-2.9, 1), (2.9, -1))):
        g = c.grupo(f"lanterna{k}", pivo=(x, 1.9, -1.45))
        c.peca(g, c.cilindro((x, 1.55, -1.45), 0.35, 0.008, "preto", segs=4), 0)
        c.peca(g, c.cilindro((x, 1.35, -1.45), 0.12, 0.09, "ferro", segs=8, r_topo=0.02), 0.005)
        c.peca(g, c.cilindro((x, 1.2, -1.45), 0.16, 0.075, "runa2", segs=8, r_topo=0.09), 0.005, luz=True)
        c.peca(g, c.cilindro((x, 1.17, -1.45), 0.04, 0.095, "ferro", segs=8), 0.004)
        c.oscilar_multi(g, [("rot", "z", 5, 2, 0.2 * k), ("rot", "x", 2, 1, 0.1)])
    g = c.grupo("ervas", pivo=(-2.0, 2.05, -1.2))
    c.peca(g, c.cilindro((-2.0, 1.75, -1.2), 0.3, 0.008, "preto", segs=4), 0)
    for k in range(5):
        a = -0.5 + k * 0.25
        c.peca(g, c.tubo([(-2.0, 1.75, -1.2), (-2.0 + a * 0.2, 1.55, -1.2), (-2.0 + a * 0.35, 1.35, -1.2)], [0.01, 0.014, 0.01], segs=4, linhas="folha_v"), 0.003)
        c.peca(g, c.esfera((-2.0 + a * 0.38, 1.33, -1.2), 0.04, "folha_r" if k % 2 else "folha_v", segs=5, aneis=3), 0.003)
    c.oscilar_multi(g, [("rot", "z", 5, 2, 0.0), ("rot", "x", 3, 1, 0.3)])

    # ------------------------------------------------ cogumelos, fogos-fátuos, morcegos
    for k, (x, z, r) in enumerate(((-0.95, 0.9, 0.13), (-0.78, 1.05, 0.09), (1.2, 1.1, 0.12), (1.38, 0.98, 0.08), (-2.4, 0.75, 0.1), (2.35, 0.8, 0.11))):
        c.peca("terreno", c.juntar_obs(L.cogumelo(c, x, 0, z, r, r * 1.2, "cogu_v", haste="cera", pintas="papel", segs=8)), 0.005)
    for k in range(5):
        L.vagalume(c, f"fatuo{k}", "terreno", -3.0 + k * 1.5, 0.9 + 0.2 * (k % 2), -0.5 - 0.4 * (k % 3), 0.5, 0.3, 0.3, k * 0.2,
                   lin="runa" if k % 2 else "runa2", kx=1, ky=2, kz=1, tam=0.045, piscar=1)
    L.morcego(c, "morcego0", "terreno", 2.6, -3.0, 0, 0.1, "gato", largura=6.0, sentido=1)
    L.morcego(c, "morcego1", "terreno", 2.1, -3.2, 1, 0.6, "gato", largura=6.0, sentido=-1)
    L.queda(c, "petalas", "terreno", 0.0, 7.0, -0.2, 3.4, 3.6, 1.8, 3, "folha", "runa2", seed=31, tam=0.03, sway=0.3, ciclos_sway=2)

    # ------------------------------------------------ âncoras
    c.ancora("parede", (0.0, 2.75, pz + 0.3), 0.55)
    c.ancora("teto", (0.0, 2.75, -1.75), 3.6)
    c.ancora("chao_e", (-1.6, 0.0, 0.7), 0.85)
    c.ancora("chao_d", (1.9, 0.0, 0.8), 0.85)
    c.ancora("mesa", (mx_, 0.53, mz_ - 0.1), 0.45)
    c.ancora("porta", (0.0, 2.0, pz + 0.35), 0.45)


def main():
    a = args_padrao("lazer_coruja_feiticeira")
    c = Cena("lazer_coruja_feiticeira", PALETA)
    construir(c)
    L.exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
