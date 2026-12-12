#!/usr/bin/env python3
"""Lazer da Coruja da Noite (noturna): FLORESTA ENCANTADA À NOITE.

Lua cheia enorme com nuvens cruzando, estrelas piscando e estrela cadente (evento), vaga-lumes, galho com ninho (filhotes
dormindo "z z z"), lanterna balançando e sinos de vento, coelhos que espiam atrás do arbusto (evento), cogumelos que
brilham, lagoa com o reflexo da lua e peixe que salta (evento), balanço de corda, janela redonda da casinha na árvore
que acende/apaga, olhos brilhando no oco da árvore, morcegos, névoa, caneca fumegando no toco, folhas caindo.
No "dia" é o crepúsculo (roxo/rosa), à "tarde" o pôr do sol vermelho-roxo e à noite a lua cheia.

  /tmp/bvenv/bin/python tools/cenarios/lazer_coruja_noturna.py -o /tmp/cenarios/lazer_coruja_noturna.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
import _coruja_comum as L  # noqa: E402

PALETA = {
    "ceu_d1": plano("7D6BC8"), "ceu_d2": plano("F08FA0"), "ceu_d3": plano("FFC56E"),
    "ceu_t1": plano("342870"), "ceu_t2": plano("9A3F7C"), "ceu_t3": plano("EE6F4A"),
    "ceu_n1": plano("0C1340"), "ceu_n2": plano("1F3478"),
    "sol": plano("FFC866"),
    "lua": plano("FFF6D0"),
    "lua_d": plano("E3D8A8"),
    "colina": tons("24474E", 0.15, 0.30, 0.0),
    "grama": tons("2F7A55", 0.20, 0.38, 0.14),
    "pedra": tons("7C879A", 0.20, 0.38, 0.22),
    "agua": tons("2F6FB0", 0.18, 0.34, 0.25),
    "agua_l": plano("C8ECFF"),
    "tronco": tons("6B4A3A", 0.20, 0.38, 0.12),
    "folha": tons("2E6B52", 0.20, 0.38, 0.16),
    "folha2": tons("43915E", 0.20, 0.38, 0.18),
    "folha_far": tons("1F4256", 0.15, 0.30, 0.0),
    "vaga": plano("D8FF8A"),
    "cog_luz": plano("63F2E4"),
    "cog_roxo": plano("C99BFF"),
    "pelo": tons("DDD3C6", 0.18, 0.34, 0.2),
    "rosa": tons("F29BB5", 0.14, 0.28, 0.22),
    "madeira": tons("A8794A", 0.20, 0.36, 0.18),
    "morcego": tons("3A3358", 0.15, 0.30, 0.2),
    "luz_am": plano("FFE08A"),
    "fogo": plano("FF9A3A"),
    "nuvem_c": plano("FFC4CE"),
    "nuvem_n": plano("2E4388"),
}


def construir(c: Cena):
    L.caixas_retas(c)
    rng = random.Random(11)
    zc = -7.5
    # ------------------------------------------------ céu por período
    L.ceu_bandas(c, {
        "dia": [("ceu_d1", 3.0, 10), ("ceu_d2", 1.3, 3.0), ("ceu_d3", -2, 1.3)],
        "tarde": [("ceu_t1", 3.0, 10), ("ceu_t2", 1.3, 3.0), ("ceu_t3", -2, 1.3)],
        "noite": [("ceu_n1", 2.4, 10), ("ceu_n2", -2, 2.4)],
    }, z=zc)
    # sol baixo (dia), lua em cada período
    g = c.grupo("sol_dia", pivo=(-1.6, 1.7, zc + 0.05), pai="ceu_dia")
    L.disco(c, g, -1.6, 1.7, zc + 0.05, 0.95, "sol", segs=24)
    c.oscilar(g, "pos", "y", 0.06, ciclos=1)
    for per, (mx, my, mr) in (("dia", (2.4, 2.3, 0.55)), ("tarde", (1.6, 2.7, 0.8)), ("noite", (1.0, 3.0, 1.15))):
        g = c.grupo(f"lua_{per}", pivo=(mx, my, zc + 0.06), pai=f"ceu_{per}")
        L.disco(c, g, mx, my, zc + 0.06, mr, "lua", segs=28)
        for (dx, dy, r) in ((-0.3, 0.25, 0.2), (0.28, -0.12, 0.26), (-0.12, -0.4, 0.14), (0.35, 0.38, 0.1)):
            L.disco(c, g, mx + dx * mr, my + dy * mr, zc + 0.065, r * mr, "lua_d", segs=12)
        if per == "noite":
            c.oscilar(g, "esc", "xyz", 0.02, ciclos=2)
    # estrelas
    rs = random.Random(3)
    estr = [(rs.uniform(-9, 9), rs.uniform(1.8, 4.4), rs.uniform(0.05, 0.1)) for _ in range(26)]
    L.estrelas_ceu(c, "ceu_noite", estr, zc + 0.08, prefixo="estr_n", n_grupos=4, indiv=7)
    L.estrelas_ceu(c, "ceu_tarde", [(x, y + 0.3, s * 0.8) for x, y, s in estr[:10]], zc + 0.08, prefixo="estr_t", n_grupos=2, indiv=3)
    L.estrelas_ceu(c, "ceu_dia", [(x, y + 0.6, s * 0.6) for x, y, s in estr[:6]], zc + 0.08, prefixo="estr_d", n_grupos=1, indiv=2)
    # nuvens cruzando a lua (escuras à noite, rosadas no crepúsculo)
    L.nuvem_vaga(c, "nuvem_n0", "ceu_noite", 3.0, zc + 0.12, 1.5, "nuvem_n", -10, 10, 0.1)
    L.nuvem_vaga(c, "nuvem_n1", "ceu_noite", 2.2, zc + 0.12, 1.1, "nuvem_n", -10, 10, 0.55)
    L.nuvem_vaga(c, "nuvem_t0", "ceu_tarde", 2.4, zc + 0.12, 1.3, "nuvem_c", -10, 10, 0.3)
    L.nuvem_vaga(c, "nuvem_d0", "ceu_dia", 2.0, zc + 0.12, 1.6, "nuvem_c", -10, 10, 0.7)
    # estrela cadente (evento) à noite e ao entardecer
    for per, (q0, x0, y0) in (("noite", (96, 5.2, 4.1)), ("tarde", (168, 4.0, 3.8))):
        g = c.grupo(f"cadente_{per}", pivo=(x0, y0, zc + 0.1), pai=f"ceu_{per}")
        c.peca(g, c.poligonos([[(x0, y0, zc + 0.1), (x0 + 1.0, y0 + 0.5, zc + 0.1), (x0 + 0.02, y0 + 0.06, zc + 0.1)]], "lua"), 0, luz=True)
        L.estrela4(c, g, x0, y0, zc + 0.1, 0.14, "lua")
        c.chaves_multi(g, {("pos", "x"): [(0, 0), (q0, 0), (q0 + 22, -6.5), (LOOP, -6.5)],
                           ("pos", "y"): [(0, 0), (q0, 0), (q0 + 22, -2.6), (LOOP, -2.6)],
                           ("vis", "xyz"): [(0, 0), (q0 - 1, 0), (q0, 1), (q0 + 20, 1), (q0 + 21, 0), (LOOP, 0)]}, interp="LINEAR")

    # ------------------------------------------------ colinas, chão, clareira
    c.grupo("terreno")
    for k, x in enumerate(range(-12, 13, 3)):
        c.peca("terreno", c.esfera((x + (k % 2), -0.6, -7.0), 2.6, "colina", segs=10, aneis=6, escala=(1.6, 0.75, 0.5)), 0)
    c.peca("terreno", c.caixa((0, -0.1, -3.0), (30, 0.2, 10.0), "grama"), 0, plano=True)
    c.peca("terreno", c.caixa((0, -0.1, 1.8), (30, 0.2, 1.0), "grama"), 0, plano=True)
    cl = c.cilindro((0, 0.0, 0.1), 0.012, 1.4, "folha2", segs=24)
    c.mover(cl, escala=(1.0, 1.0, 0.7), pivo=(0, 0, 0.1))
    c.peca("terreno", cl, 0)
    # floresta de fundo (silhuetas em camadas)
    for k in range(13):
        x = -9 + k * 1.5 + rng.uniform(-0.3, 0.3)
        z = -5.2 - 0.5 * (k % 3)
        h = rng.uniform(2.4, 3.4)
        c.peca("terreno", c.cilindro((x, 0, z), h * 0.3, 0.14, "folha_far", segs=5), 0)
        obs = [c.esfera((x, h * 0.45, z), 0.62, "folha_far", segs=7, aneis=5, escala=(1, 1.4, 1)),
               c.esfera((x, h * 0.75, z), 0.45, "folha_far", segs=7, aneis=5, escala=(1, 1.3, 1))]
        c.peca("terreno", c.juntar_obs(obs), 0)
    for k in range(9):
        x = -8.4 + k * 2.1 + rng.uniform(-0.4, 0.4)
        z = -3.6
        h = rng.uniform(2.0, 2.8)
        pts = c.cilindro((x, 0, z), h * 0.3, 0.12, "tronco", segs=5)
        c.peca("terreno", pts, 0.006)
        obs = [c.cilindro((x, h * 0.22, z), h * 0.45, 0.75, "folha", segs=7, r_topo=0.05),
               c.cilindro((x, h * 0.5, z), h * 0.4, 0.55, "folha", segs=7, r_topo=0.03)]
        c.peca("terreno", c.juntar_obs(obs), 0.008)
    L.tufos(c, "terreno", -4.5, 4.5, -2.2, 1.9, 40, "folha2", seed=4, h=0.14)
    for (x, z, r) in ((-0.9, 1.3, 0.10), (1.3, 1.0, 0.13), (-2.9, 0.9, 0.11), (3.1, 0.5, 0.09)):
        c.peca("terreno", c.esfera((x, r * 0.5, z), r, "pedra", segs=6, aneis=4, escala=(1.3, 0.7, 1)), 0.006)

    # ------------------------------------------------ árvore grande à esquerda com galho, ninho, lanterna, sinos
    tx, tz = -3.45, -1.95
    c.peca("terreno", c.tubo([(tx, 0, tz), (tx + 0.1, 1.0, tz), (tx - 0.05, 2.0, tz), (tx, 3.5, tz)], [0.62, 0.5, 0.42, 0.38], segs=9, linhas="tronco"), 0.014)
    for (dx, y0, h0) in ((-0.3, 0.1, 1.1), (0.28, 0.4, 1.3), (-0.05, 1.2, 0.9)):
        c.peca("terreno", c.tinta([(tx + dx, y0, tz + 0.52), (tx + dx + 0.03, y0 + h0 / 2, tz + 0.52), (tx + dx - 0.02, y0 + h0, tz + 0.52)], 0.014, linha="tronco"), 0)
    galho = [(tx, 1.6, tz), (tx + 0.7, 1.66, tz + 0.12), (tx + 1.5, 1.78, tz + 0.2), (tx + 2.2, 1.7, tz + 0.15), (tx + 2.7, 1.6, tz + 0.1)]
    c.peca("terreno", c.tubo(galho, [0.2, 0.15, 0.11, 0.08, 0.05], segs=7, linhas="tronco"), 0.012)
    c.peca("terreno", c.tubo([(tx + 1.2, 1.76, tz + 0.18), (tx + 1.5, 2.2, tz + 0.1), (tx + 1.8, 2.4, tz + 0.05)], [0.06, 0.04, 0.02], segs=5, linhas="tronco"), 0.006)
    folh = [c.esfera((tx - 0.1 + dx, 3.0 + dy, tz + 0.05), r, "folha", segs=8, aneis=5) for dx, dy, r in ((0, 0.2, 0.9), (0.9, 0.35, 0.7), (-0.8, 0.0, 0.7), (1.7, 0.45, 0.5))]
    c.peca("terreno", c.juntar_obs(folh), 0.012)
    # ninho (sobre o galho)
    nx, ny, nz = tx + 1.95, 1.78, tz + 0.15
    c.peca("terreno", c.cilindro((nx, ny - 0.04, nz), 0.12, 0.3, "madeira", r_topo=0.38, segs=12), 0.007)
    c.peca("terreno", c.toro((nx, ny + 0.07, nz), 0.37, 0.05, "madeira", segs=12, segs_tubo=4), 0.005)
    for k, (dx, cor) in enumerate(((-0.12, "rosa"), (0.12, "pelo"))):
        g = c.grupo(f"filhote_n{k}", pivo=(nx + dx, ny + 0.12, nz + 0.05))
        c.peca(g, c.esfera((nx + dx, ny + 0.2, nz + 0.05), 0.12, cor, segs=8, aneis=6), 0.006)
        c.peca(g, c.cilindro((nx + dx - 0.04, ny + 0.23, nz + 0.16), 0.01, 0.025, "preto", eixo="z", segs=6), 0)
        c.peca(g, c.cilindro((nx + dx + 0.04, ny + 0.23, nz + 0.16), 0.01, 0.025, "preto", eixo="z", segs=6), 0)
        c.oscilar(g, "esc", "y", 0.05, ciclos=4, fase=k * 0.5)
    for k in range(3):  # "z z z" subindo (evento repetido)
        g = c.grupo(f"zzz{k}", pivo=(nx + 0.1, ny + 0.5, nz + 0.2))
        s = 0.11 + 0.03 * k
        x_, y_ = nx + 0.1, ny + 0.45
        for seg in (((x_ - s, y_ + s), (x_ + s, y_ + s)), ((x_ + s, y_ + s), (x_ - s, y_ - s)), ((x_ - s, y_ - s), (x_ + s, y_ - s))):
            c.peca(g, c.tinta([(seg[0][0], seg[0][1], nz + 0.2), (seg[1][0], seg[1][1], nz + 0.2)], 0.035, linha="lua"), 0, luz=True)
        q0 = k * 28
        c.chaves_multi(g, {("pos", "y"): [(q, 0.4 * (((q + q0 * 1.0) % 80) / 80.0)) for q in range(0, LOOP + 1, 8)],
                           ("pos", "x"): [(q, 0.08 * math.sin(q / 80.0 * math.pi * 2)) for q in range(0, LOOP + 1, 8)],
                           ("esc", "xyz"): [(q, max(0.02, math.sin(math.pi * (((q + q0) % 80) / 80.0)))) for q in range(0, LOOP + 1, 8)]}, interp="LINEAR")
    # lanterna pendurada no galho + sinos de vento
    lx = tx + 1.0
    g = c.grupo("lanterna", pivo=(lx, 1.69, tz + 0.2))
    c.peca(g, c.cilindro((lx, 1.38, tz + 0.2), 0.3, 0.008, "preto", segs=4), 0)
    c.peca(g, c.cilindro((lx, 1.28, tz + 0.2), 0.09, 0.1, "madeira", r_topo=0.02, segs=8), 0.006)
    c.peca(g, c.cilindro((lx, 1.16, tz + 0.2), 0.14, 0.08, "luz_am", r_topo=0.09, segs=8), 0.006, luz=True)
    c.peca(g, c.cilindro((lx, 1.13, tz + 0.2), 0.04, 0.1, "madeira", segs=8), 0.005)
    c.oscilar_multi(g, [("rot", "z", 5, 2, 0.0), ("rot", "x", 2, 1, 0.3)])
    for k, (dx, h) in enumerate(((0.0, 0.2), (0.12, 0.28), (-0.12, 0.16))):
        cx_ = tx + 2.55 + dx
        g = c.grupo(f"sino{k}", pivo=(cx_, 1.58, tz + 0.15))
        c.peca(g, c.cilindro((cx_, 1.58 - h, tz + 0.15), h, 0.008, "preto", segs=4), 0)
        c.peca(g, c.cilindro((cx_, 1.58 - h - 0.12, tz + 0.15), 0.12, 0.025, "cog_luz", segs=6), 0.003, luz=True)
        c.oscilar(g, "rot", "z", 12, ciclos=3, fase=k * 0.27)
    L.vagalume(c, "traca0", "terreno", lx, 1.2, tz + 0.3, 0.22, 0.12, 0.1, 0.0, lin="vaga", kx=2, ky=3, kz=1, tam=0.03, piscar=1)
    L.vagalume(c, "traca1", "terreno", lx, 1.2, tz + 0.3, 0.25, 0.14, 0.1, 0.5, lin="vaga", kx=1, ky=2, kz=1, tam=0.025, piscar=1)

    # ------------------------------------------------ árvore da direita: casinha, olhos, balanço
    rx, rz = 3.55, -1.95
    c.peca("terreno", c.tubo([(rx, 0, rz), (rx, 1.0, rz), (rx + 0.05, 2.0, rz), (rx, 3.5, rz)], [0.6, 0.48, 0.4, 0.36], segs=9, linhas="tronco"), 0.014)
    c.peca("terreno", c.tubo([(rx - 0.2, 2.1, rz + 0.1), (rx - 1.0, 2.35, rz + 0.25), (rx - 1.9, 2.3, rz + 0.3)], [0.14, 0.1, 0.05], segs=6, linhas="tronco"), 0.01)
    folh = [c.esfera((rx + dx, 3.0 + dy, rz + 0.05), r, "folha", segs=8, aneis=5) for dx, dy, r in ((0, 0.2, 0.9), (-1.0, 0.45, 0.7), (0.8, 0.0, 0.7), (-1.8, 0.3, 0.5))]
    c.peca("terreno", c.juntar_obs(folh), 0.012)
    # porta redonda + janela
    c.peca("terreno", c.cilindro((rx - 0.1, 0.5, rz + 0.5), 0.06, 0.34, "madeira", eixo="z", segs=16), 0.008)
    c.peca("terreno", c.cilindro((rx - 0.1, 0.48, rz + 0.56), 0.02, 0.27, "tronco", eixo="z", segs=14), 0.003)
    c.peca("terreno", c.esfera((rx + 0.12, 0.48, rz + 0.6), 0.03, "luz_am", segs=6, aneis=4), 0.003, luz=True)
    g = c.grupo("janela_casa", pivo=(rx - 0.1, 1.35, rz + 0.5))
    c.peca("terreno", c.toro((rx - 0.1, 1.35, rz + 0.53), 0.2, 0.035, "madeira", segs=14, segs_tubo=4, rot=(90, 0, 0)), 0.005)
    c.peca(g, c.cilindro((rx - 0.1, 1.35, rz + 0.5), 0.03, 0.2, "luz_am", eixo="z", segs=14), 0, luz=True)
    c.peca(g, c.caixa((rx - 0.1, 1.35, rz + 0.54), (0.38, 0.03, 0.01), "tronco"), 0)
    c.peca(g, c.caixa((rx - 0.1, 1.35, rz + 0.54), (0.03, 0.38, 0.01), "tronco"), 0)
    c.piscar(g, [(0, 90), (101, 150), (161, 200), (210, LOOP)])
    # olhos no oco
    c.peca("terreno", c.cilindro((rx + 0.15, 2.45, rz + 0.45), 0.05, 0.2, "preto", eixo="z", segs=12), 0)
    g = c.grupo("olhos_oco", pivo=(rx + 0.15, 2.45, rz + 0.5))
    for s_ in (-1, 1):
        c.peca(g, c.cilindro((rx + 0.15 + s_ * 0.06, 2.45, rz + 0.5), 0.02, 0.028, "luz_am", eixo="z", segs=8), 0, luz=True)
    c.piscar(g, [(0, 40), (46, 130), (136, 200), (206, LOOP)])
    # balanço de corda
    sx = rx - 1.45
    g = c.grupo("balanco", pivo=(sx, 2.3, rz + 0.3))
    for s_ in (-0.17, 0.17):
        c.peca(g, c.cilindro((sx + s_, 0.55, rz + 0.3), 1.75, 0.008, "madeira", segs=4), 0)
    c.peca(g, c.caixa((sx, 0.55, rz + 0.3), (0.42, 0.05, 0.16), "madeira", chanfro=0.0), 0.007)
    c.oscilar(g, "rot", "z", 12, ciclos=2)
    # folhas caindo
    L.queda(c, "folhas_a", "terreno", 3.3, 2.6, -0.9, 3.4, 3.6, 1.8, 3, "folha", "folha2", seed=8, tam=0.04, sway=0.3, ciclos_sway=2, luz=False, contorno=0.0)
    L.queda(c, "folhas_b", "terreno", -2.6, 2.4, -0.9, 3.4, 3.6, 1.8, 3, "folha", "folha2", seed=9, tam=0.04, sway=0.3, ciclos_sway=1, luz=False, contorno=0.0)

    # ------------------------------------------------ lagoa com reflexo da lua e peixe (evento)
    lgx, lgz, lrx, lrz = 1.9, -1.35, 1.35, 0.55
    ag = c.cilindro((lgx, 0.0, lgz), 0.012, 1.0, "agua", segs=22)
    c.mover(ag, escala=(lrx, 1.0, lrz), pivo=(lgx, 0, lgz))
    c.peca("terreno", ag, 0.0)
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.3
        c.peca("terreno", c.esfera((lgx + lrx * 1.03 * math.cos(a), 0.06, lgz + lrz * 1.1 * math.sin(a)), 0.08 + 0.02 * (k % 3), "pedra", segs=6, aneis=4, escala=(1, 0.7, 1)), 0.006)
    g = c.grupo("reflexo_lua", pivo=(lgx + 0.1, 0.015, lgz - 0.05))
    c.peca(g, c.caixa((lgx + 0.1, 0.016, lgz - 0.05), (0.5, 0.004, 0.06), "agua_l"), 0, luz=True)
    c.peca(g, c.caixa((lgx + 0.1, 0.016, lgz + 0.1), (0.32, 0.004, 0.05), "agua_l"), 0, luz=True)
    c.peca(g, c.caixa((lgx + 0.1, 0.016, lgz - 0.2), (0.28, 0.004, 0.04), "agua_l"), 0, luz=True)
    c.oscilar_multi(g, [("esc", "x", 0.3, 3, 0.0), ("pos", "x", 0.05, 2, 0.2)])
    for k, (px_, pz_) in enumerate(((lgx - 0.6, lgz + 0.2), (lgx + 0.7, lgz - 0.25))):  # vitórias-régias
        c.peca("terreno", c.cilindro((px_, 0.012, pz_), 0.012, 0.11, "folha2", segs=8), 0.004)
    q0 = 70
    g = c.grupo("peixe", pivo=(lgx - 0.2, 0.0, lgz + 0.1))
    c.peca(g, c.esfera((lgx - 0.2, 0.0, lgz + 0.1), 0.07, "agua_l", segs=8, aneis=5, escala=(1.6, 0.8, 0.7)), 0.005, luz=True)
    c.peca(g, c.extrudar([(0, 0), (0.07, 0.06), (0.07, -0.06)], 0.01, "agua_l", origem=(lgx - 0.34, 0.0, lgz + 0.1)), 0.004, luz=True)
    c.chaves_multi(g, {("pos", "y"): [(0, -0.2), (q0, -0.2), (q0 + 10, 0.3), (q0 + 20, 0.5), (q0 + 30, 0.3), (q0 + 40, -0.2), (LOOP, -0.2)],
                       ("pos", "x"): [(0, 0), (q0, 0), (q0 + 40, 0.5), (LOOP, 0.5)],
                       ("rot", "z"): [(0, 0), (q0, 50), (q0 + 20, 0), (q0 + 40, -50), (LOOP, -50)]}, interp="LINEAR")
    g = c.grupo("ondas", pivo=(lgx - 0.2, 0.02, lgz + 0.1))
    c.peca(g, c.toro((lgx - 0.2, 0.02, lgz + 0.1), 0.2, 0.012, "agua_l", segs=14, segs_tubo=3), 0, luz=True)
    c.chaves_multi(g, {("esc", "xyz"): [(0, 0.01), (q0 + 36, 0.01), (q0 + 40, 0.3), (q0 + 80, 1.6), (LOOP, 1.6)],
                       ("vis", "xyz"): [(0, 0), (q0 + 38, 1), (q0 + 80, 0), (LOOP, 0)]}, interp="LINEAR")

    # ------------------------------------------------ cogumelos brilhantes
    for k, (x, z, r, lin) in enumerate(((-1.55, 0.75, 0.12, "cog_luz"), (-1.38, 0.62, 0.08, "cog_luz"), (2.55, 0.65, 0.13, "cog_roxo"), (3.2, 0.05, 0.1, "cog_luz"))):
        c.peca("terreno", c.cilindro((x, 0, z), r * 1.4, r * 0.3, "pelo", segs=6, r_topo=r * 0.24), 0.005)
        g = c.grupo(f"cogu{k}", pivo=(x, r * 1.4, z))
        c.peca(g, c.esfera((x, r * 1.4, z), r, lin, segs=8, aneis=5, escala=(1, 0.62, 1)), 0.006, luz=True)
        c.peca(g, c.esfera((x + r * 0.35, r * 1.75, z + r * 0.3), r * 0.15, "lua", segs=5, aneis=3), 0, luz=True)
        c.oscilar(g, "esc", "xyz", 0.10, ciclos=2 + k % 2, fase=k * 0.25)

    # ------------------------------------------------ toco com caneca fumegando e lanterna de chão
    kx_, kz_ = 1.45, 0.15
    c.peca("terreno", c.cilindro((kx_, 0, kz_), 0.34, 0.3, "tronco", r_topo=0.26, segs=10), 0.011)
    c.peca("terreno", c.cilindro((kx_, 0.34, kz_), 0.02, 0.27, "madeira", segs=10), 0.005)
    c.peca("terreno", c.cilindro((kx_ - 0.07, 0.36, kz_ + 0.02), 0.11, 0.055, "pelo", r_topo=0.065, segs=10), 0.006)
    c.peca("terreno", c.toro((kx_ - 0.0, 0.42, kz_ + 0.02), 0.035, 0.012, "pelo", segs=8, segs_tubo=4, rot=(90, 0, 0)), 0.003)
    L.fumaca(c, "vapor_cafe", "terreno", kx_ - 0.07, 0.5, kz_ + 0.02, lin="pelo", n=2, altura=0.35, r=0.03, deriva=0.03)
    c.peca("terreno", c.caixa((kx_ + 0.13, 0.375, kz_ - 0.06), (0.16, 0.03, 0.12), "rosa", rot=(0, 20, 0)), 0.004)
    # lanterna de chão
    gx_, gz_ = 0.98, -0.2
    c.peca("terreno", c.cilindro((gx_, 0, gz_), 0.03, 0.09, "preto", segs=8), 0.004)
    c.peca("terreno", c.cilindro((gx_, 0.03, gz_), 0.16, 0.075, "luz_am", r_topo=0.085, segs=8), 0.005, luz=True)
    c.peca("terreno", c.cilindro((gx_, 0.19, gz_), 0.03, 0.095, "preto", segs=8), 0.004)
    L.chama(c, "chama_lant", "terreno", gx_, 0.06, gz_, 0.1, "fogo", "luz_am", ciclos=5)

    # ------------------------------------------------ arbusto com coelhos que espiam (evento)
    for k, (bx, bz, q0) in enumerate(((-2.25, -0.7, 60), (2.6, 0.9, 150))):
        g = c.grupo(f"coelho{k}", pivo=(bx, 0.0, bz))
        c.peca(g, c.esfera((bx, 0.2, bz), 0.15, "pelo", segs=8, aneis=6), 0.007)
        c.peca(g, c.esfera((bx, 0.42, bz + 0.06), 0.1, "pelo", segs=8, aneis=6), 0.006)
        for s_ in (-1, 1):
            c.peca(g, c.cilindro((bx + s_ * 0.045, 0.5, bz + 0.05), 0.22, 0.03, "pelo", r_topo=0.018, segs=6), 0.004)
            c.peca(g, c.cilindro((bx + s_ * 0.045, 0.52, bz + 0.065), 0.16, 0.014, "rosa", r_topo=0.008, segs=5), 0)
            c.peca(g, c.cilindro((bx + s_ * 0.04, 0.45, bz + 0.15), 0.01, 0.02, "preto", eixo="z", segs=6), 0)
        c.peca(g, c.esfera((bx, 0.4, bz + 0.17), 0.02, "rosa", segs=5, aneis=3), 0)
        c.chaves_multi(g, {("pos", "y"): [(0, -0.5), (q0, -0.5), (q0 + 14, 0.0), (q0 + 60, 0.0), (q0 + 72, -0.5), (LOOP, -0.5)],
                           ("rot", "z"): [(0, 0), (q0 + 20, 0), (q0 + 28, 8), (q0 + 36, -8), (q0 + 44, 6), (q0 + 52, 0), (LOOP, 0)]}, interp="LINEAR")
        g = c.grupo(f"arbusto{k}", pivo=(bx, 0.0, bz + 0.35))
        obs = [c.esfera((bx + dx, 0.2, bz + 0.35 + dz), r, "folha", segs=8, aneis=5, escala=(1, 0.85, 1)) for dx, dz, r in ((-0.3, 0, 0.28), (0.0, 0.05, 0.33), (0.32, 0, 0.26))]
        c.peca(g, c.juntar_obs(obs), 0.010)
        c.oscilar(g, "rot", "z", 1.5, ciclos=2, fase=k * 0.4)

    # ------------------------------------------------ vaga-lumes, morcegos, névoa
    for k in range(8):
        L.vagalume(c, f"vaga{k}", "terreno", -3.0 + k * 0.85, 0.7 + 0.15 * (k % 3), -0.9 + 0.35 * (k % 4), 0.4, 0.2, 0.25, k * 0.13,
                   lin="vaga", kx=1 + k % 2, ky=2 + k % 3, kz=1, tam=0.027 + 0.006 * (k % 2), piscar=1 + k % 2)
    for k, (y, fase) in enumerate(((2.4, 0.0), (1.95, 0.5))):
        x_ini = -6.0 if k == 0 else 6.0
        g = c.grupo(f"morcego{k}", pivo=(x_ini, y, -2.5))
        c.peca(g, c.esfera((x_ini, y, -2.5), 0.07, "morcego", segs=6, aneis=4), 0.005)
        for s_ in (-1, 1):
            c.peca(g, c.extrudar([(0, 0), (s_ * 0.2, 0.08), (s_ * 0.17, -0.02), (s_ * 0.11, 0.0), (s_ * 0.06, -0.05)], 0.01, "morcego", origem=(x_ini, y, -2.5)), 0.003)
        tx_, ty_, te_ = [], [], []
        for q in range(0, LOOP + 1, 2):
            u = ((q / LOOP) + fase) % 1.0
            tx_.append((q, (12.0 * u) * (1 if k == 0 else -1)))
            ty_.append((q, 0.2 * math.sin(2 * math.pi * 3 * q / LOOP + k)))
            te_.append((q, 0.75 + 0.35 * math.sin(2 * math.pi * 20 * q / LOOP)))
        # o salto de volta (u: 1 -> 0) acontece fora da tela (|x| = 6)
        c.chaves_multi(g, {("pos", "x"): tx_, ("pos", "y"): ty_, ("esc", "y"): te_}, interp="LINEAR")
    # ------------------------------------------------ telescópio apontado para a lua e flores que brilham
    ex_, ez_ = -1.25, -0.05
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        c.peca("terreno", c.tubo([(ex_ + 0.22 * math.cos(a), 0, ez_ + 0.22 * math.sin(a)), (ex_, 0.7, ez_)], 0.014, segs=4, linhas="madeira"), 0.004)
    g = c.grupo("telescopio", pivo=(ex_, 0.72, ez_))
    c.peca(g, c.cilindro((ex_, 0.72, ez_), 0.62, 0.055, "morcego", r_topo=0.075, segs=8, eixo=(0.45, 0.62, -0.35)), 0.007)
    c.peca(g, c.cilindro((ex_ - 0.09, 0.68, ez_ + 0.07), 0.12, 0.04, "madeira", segs=6, eixo=(-0.45, -0.3, 0.35)), 0.004)
    c.oscilar(g, "rot", "y", 5, ciclos=1)
    cores_f = ["cog_roxo", "cog_luz", "rosa"]
    rf = random.Random(17)
    for k in range(14):
        fx_, fz_ = rf.uniform(-3.6, 3.8), rf.uniform(-1.4, 0.8)
        if abs(fx_) < 0.9 and -0.8 < fz_ < 1.0:
            continue
        c.peca("terreno", c.cilindro((fx_, 0, fz_), 0.14, 0.008, "folha", segs=3), 0)
        c.peca("terreno", c.esfera((fx_, 0.16, fz_), 0.04, cores_f[k % 3], segs=5, aneis=3), 0.003, luz=(k % 3 != 2))
    # ------------------------------------------------ âncoras
    c.ancora("parede", (-0.5, 2.55, -1.8), 0.55)
    c.ancora("teto", (0.0, 2.72, -1.75), 3.6)
    c.ancora("chao_e", (-1.45, 0.0, 0.25), 0.85)
    c.ancora("chao_d", (2.2, 0.0, 0.5), 0.85)
    c.ancora("mesa", (kx_ + 0.13, 0.36, kz_ - 0.06), 0.45)
    c.ancora("porta", (rx - 0.1, 0.5, rz + 0.58), 0.45)


def main():
    a = args_padrao("lazer_coruja_noturna")
    c = Cena("lazer_coruja_noturna", PALETA)
    construir(c)
    L.exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
