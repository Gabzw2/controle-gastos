#!/usr/bin/env python3
"""Lazer do Pinguim Noel: OFICINA DO PAPAI NOEL.

Lareira de tijolos com fogo crepitando, meias balançando e velas; árvore de Natal com estrela girando e luzes piscando;
trenzinho de brinquedo rodando em volta da árvore (soltando fumaça); janela com neve caindo (de noite o trenó do Papai
Noel cruza o céu: evento); esteira levando presentes até a caixa de entrega, elfo acenando; presente que treme e abre
soltando estrelas (evento); rena de brinquedo com nariz brilhando, trenó com saco de presentes, bastões de doce,
guirlandas com sininhos, cortinas e brilhos. Céu por período.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pinguim_natal.py -o /tmp/cenarios/lazer_pinguim_natal.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, plano, tons  # noqa: E402
from _pinguim_comum import estrela4, neve, serie_sawtooth  # noqa: E402

PALETA = {
    "parede": tons("B04545", 0.16, 0.30, 0.12),
    "lambri": tons("8A5A3A", 0.18, 0.34, 0.15),
    "piso": tons("C28A52", 0.14, 0.28, 0.12),
    "tapete": tons("2F7A4A", 0.20, 0.36, 0.20),
    "verde": tons("2E8B57", 0.22, 0.40, 0.25),
    "vermelho": tons("D9443A", 0.20, 0.36, 0.25),
    "ouro": tons("F2BE3A", 0.18, 0.34, 0.35),
    "branco": tons("F7FAFF", 0.10, 0.22, 0.0),
    "madeira": tons("9A6440", 0.20, 0.36, 0.18),
    "tijolo": tons("A9553A", 0.20, 0.36, 0.15),
    "grafite": tons("3A3A48", 0.20, 0.36, 0.20),
    "azul": tons("3F7CC4", 0.18, 0.34, 0.25),
    "rosa": tons("F29BB5", 0.14, 0.28, 0.22),
    "pele": tons("F2C79A", 0.14, 0.28, 0.0),
    "amarelo_luz": plano("FFD25A"), "vermelho_luz": plano("FF5B5B"), "verde_luz": plano("5BE08A"),
    "azul_luz": plano("5CB8FF"), "fogo": plano("FF9A3A"),
    "ceu_dia": plano("8CD3F5"), "ceu_tarde": plano("F59A5B"), "ceu_noite": plano("141C48"),
    "sol": plano("FFE07A"), "lua": plano("FFF6CF"), "nuvem": plano("FFFFFF"),
}

ZP = -1.60
JX, JY, JW, JH = 0.0, 1.78, 1.0, 1.1   # janela central


def sala(c):
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.25, 0.3), (9.4, 0.5, 4.2), "piso"), 0, plano=True)
    for k in range(-14, 15):
        c.peca("sala", c.tinta([(k * 0.33, 0, ZP), (k * 0.33, 0, 2.1)], 0.010, normal=(0, 1, 0)), 0)
    # parede com buraco para a janela (a neve cai por trás dela)
    xl, xr = JX - JW / 2, JX + JW / 2
    yb, yt = JY - JH / 2, JY + JH / 2
    c.peca("sala", c.caixa(((-4.7 + xl) / 2, 1.9, ZP - 0.05), (xl + 4.7, 3.8, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa(((4.7 + xr) / 2, 1.9, ZP - 0.05), (4.7 - xr, 3.8, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa((JX, yb / 2, ZP - 0.05), (JW, yb, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa((JX, (yt + 3.8) / 2, ZP - 0.05), (JW, 3.8 - yt, 0.1), "parede"), 0, plano=True)
    # listras do papel de parede
    for i in range(-13, 14):
        x = i * 0.36
        if abs(x - JX) < JW / 2 + 0.2:
            continue
        c.peca("sala", c.tinta([(x, 0.8, ZP + 0.003), (x, 3.0, ZP + 0.003)], 0.05, linha="vermelho" if False else "lambri"), 0) if False else None
        c.peca("sala", c.tinta([(x, 0.85, ZP + 0.003), (x, 3.2, ZP + 0.003)], 0.012, linha="ouro"), 0)
    c.peca("sala", c.caixa((0, 0.40, ZP + 0.015), (9.4, 0.80, 0.07), "lambri"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.82, ZP + 0.04), (9.4, 0.05, 0.08), "madeira", chanfro=0.01), 0.006)
    c.peca("sala", c.caixa((0, 0.06, ZP + 0.05), (9.4, 0.12, 0.09), "madeira", chanfro=0.01), 0.006)
    for i in range(-13, 14):
        c.peca("sala", c.tinta([(i * 0.5, 0.14, ZP + 0.052), (i * 0.5, 0.76, ZP + 0.052)], 0.010), 0)
    for s in (-1, 1):
        c.peca("sala", c.caixa((s * 4.75, 1.9, 0.3), (0.1, 3.8, 4.2), "parede"), 0, plano=True)
        c.peca("sala", c.caixa((s * 4.68, 0.4, 0.3), (0.06, 0.8, 4.2), "lambri"), 0, plano=True)
    tap = c.cilindro((0, 0.0, 0.05), 0.02, 1.9, "tapete", segs=36)
    c.mover(tap, escala=(1.0, 1.0, 0.62), pivo=(0, 0, 0.05))
    c.peca("sala", tap, 0.006)
    for r, lin in ((1.62, "ouro"), (1.35, "branco")):
        t = c.toro((0, 0.022, 0.05), r, 0.018, lin, segs=36, segs_tubo=3)
        c.mover(t, escala=(1.0, 1.0, 0.62), pivo=(0, 0, 0.05))
        c.peca("sala", t, 0)
    # janela: moldura, vidraça, cortinas
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((JX, JY, ZP - 0.15), (JW + 0.3, JH + 0.3, 0.02), ceu), 0, luz=True)
    c.peca("ceu_dia", c.cilindro((JX + 0.22, JY + 0.25, ZP - 0.135), 0.01, 0.12, "sol", eixo="z", segs=16), 0, luz=True)
    c.peca("ceu_tarde", c.cilindro((JX - 0.15, JY - 0.2, ZP - 0.135), 0.01, 0.2, "sol", eixo="z", segs=16), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((JX - 0.22, JY + 0.28, ZP - 0.135), 0.01, 0.11, "lua", eixo="z", segs=16), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((JX - 0.18, JY + 0.31, ZP - 0.13), 0.01, 0.095, "ceu_noite", eixo="z", segs=16), 0, luz=True)
    # montanhas/casinhas nevadas na janela
    for per in ("dia", "tarde", "noite"):
        c.peca(f"ceu_{per}", c.poligonos([[(JX - 0.6, JY - 0.4, ZP - 0.13), (JX + 0.6, JY - 0.4, ZP - 0.13), (JX + 0.6, JY - 0.22, ZP - 0.13),
                                           (JX + 0.3, JY - 0.12, ZP - 0.13), (JX + 0.1, JY - 0.25, ZP - 0.13), (JX - 0.2, JY - 0.1, ZP - 0.13),
                                           (JX - 0.6, JY - 0.28, ZP - 0.13)]], "branco"), 0, luz=(per != "noite") or False)
    rng = random.Random(11)
    for k in range(2):
        g = c.grupo(f"estrelas_j{k}", pivo=(JX, JY, ZP - 0.12), periodo="noite")
        for _ in range(4):
            estrela4(c, g, JX + rng.uniform(-0.45, 0.45), JY + rng.uniform(-0.1, 0.5), ZP - 0.12, rng.uniform(0.025, 0.05), "lua")
        c.oscilar(g, "esc", "xyz", 0.4, ciclos=[2, 3][k], fase=k * 0.4)
    g = c.grupo("nuvem_j", pivo=(JX, JY + 0.3, ZP - 0.12), periodo="dia")
    c.peca(g, c.juntar_obs([c.esfera((JX - 0.1 + dx, JY + 0.3 + dy, ZP - 0.12), r, "nuvem", segs=8, aneis=4, escala=(1, 1, 0.2))
                            for dx, dy, r in ((0, 0, 0.08), (0.09, 0.0, 0.06), (-0.08, -0.01, 0.055))]), 0, luz=True)
    c.oscilar(g, "pos", "x", 0.25, ciclos=1)
    # neve que cai atrás da janela
    neve(c, "neve_janela1", JX - 0.55, JX + 0.55, ZP - 0.14, ZP - 0.125, JH, 18, 0.017, 21, periodo_q=120, deriva=0.05, y_base=JY - JH / 2)
    neve(c, "neve_janela2", JX - 0.55, JX + 0.55, ZP - 0.125, ZP - 0.11, JH, 12, 0.026, 22, periodo_q=80, deriva=0.04, y_base=JY - JH / 2)
    # EVENTO (noite): trenó do Papai Noel cruza o céu
    g = c.grupo("trenó_noel".replace("ó", "o"), pivo=(JX - 0.9, JY + 0.1, ZP - 0.1), periodo="noite")
    sx, sy, sz = JX - 0.9, JY + 0.12, ZP - 0.1
    c.peca(g, c.extrudar([(-0.08, 0.0), (0.06, 0.0), (0.09, 0.05), (0.05, 0.05), (0.03, 0.03), (-0.06, 0.03), (-0.09, 0.07), (-0.1, 0.07)], 0.03,
                         "vermelho", plano="xy", origem=(sx, sy, sz)), 0.004)
    c.peca(g, c.tubo([(sx - 0.1, sy - 0.015, sz), (sx + 0.1, sy - 0.015, sz)], 0.006, segs=4, linhas="ouro"), 0)
    c.peca(g, c.esfera((sx - 0.02, sy + 0.07, sz), 0.04, "madeira", segs=6, aneis=4), 0)
    for k in range(3):
        x = sx + 0.17 + 0.12 * k
        c.peca(g, c.esfera((x, sy + 0.03, sz), 0.035, "madeira", segs=6, aneis=4, escala=(1.4, 0.8, 0.8)), 0.0)
        c.peca(g, c.tubo([(x - 0.1, sy + 0.025, sz), (x - 0.03, sy + 0.025, sz)], 0.002, segs=3, linhas="preto"), 0)
    c.peca(g, c.esfera((sx + 0.39, sy + 0.04, sz + 0.02), 0.012, "vermelho_luz", segs=5, aneis=3), 0, luz=True)
    pos_x = [(0, 0.0), (68, 0.0), (125, 1.9), (LOOP, 1.9)]
    pos_y = [(q, (0.10 * math.sin((q - 68) / 57 * math.pi) if 68 <= q <= 125 else 0.0)) for q in range(0, LOOP + 1, 4)]
    esc = [(0, 0.001), (66, 0.001), (68, 1.0), (125, 1.0), (127, 0.001), (LOOP, 0.001)]
    c.chaves_multi(g, {("pos", "x"): pos_x, ("pos", "y"): pos_y, ("esc", "xyz"): esc}, interp="LINEAR")
    # moldura e cortinas
    t = 0.08
    for (cx, cy, w, h) in ((JX, JY + JH / 2 + t / 2, JW + 2 * t, t), (JX, JY - JH / 2 - t / 2, JW + 2 * t, t),
                           (JX - JW / 2 - t / 2, JY, t, JH), (JX + JW / 2 + t / 2, JY, t, JH), (JX, JY, 0.04, JH), (JX, JY, JW, 0.04)):
        c.peca("sala", c.caixa((cx, cy, ZP + 0.04), (w, h, 0.07), "branco", chanfro=0.01), 0.008, plano=True)
    c.peca("sala", c.caixa((JX, JY - JH / 2 - 0.1, ZP + 0.12), (JW + 0.3, 0.05, 0.2), "branco", chanfro=0.012), 0.008)
    c.peca("sala", c.cilindro((JX - JW / 2 - 0.42, JY + JH / 2 + 0.16, ZP + 0.12), JW + 0.84, 0.018, "ouro", eixo="x", segs=6), 0.005)
    for lado in (-1, 1):
        px_ = JX + lado * (JW / 2 + 0.2)
        g = c.grupo(f"cortina{'e' if lado < 0 else 'd'}", pivo=(px_, JY + JH / 2 + 0.16, ZP + 0.13))

        def ond(s, t, px_=px_, lado=lado):
            return (px_ + (s - 0.5) * 0.32 + lado * 0.03 * t * t, JY + JH / 2 + 0.16 - t * (JH + 0.35), ZP + 0.13 + 0.03 * math.sin(s * 4 * math.pi))
        c.peca(g, c.solidify(c.folha(ond, 8, 3, "vermelho"), 0.018), 0.008)
        c.oscilar(g, "rot", "z", 1.8 * lado, ciclos=1)


def lareira(c):
    fx, fz = -1.28, ZP + 0.28
    c.grupo("lareira")
    c.peca("lareira", c.caixa((fx, 0.55, fz), (1.3, 1.1, 0.56), "tijolo"), 0.010, plano=True)
    c.peca("lareira", c.caixa((fx, 1.85, fz - 0.12), (0.85, 1.6, 0.30), "tijolo"), 0.008, plano=True)
    c.peca("lareira", c.caixa((fx, 0.40, fz + 0.285), (0.62, 0.55, 0.02), "preto"), 0)
    c.peca("lareira", c.caixa((fx, 0.40, fz + 0.27), (0.70, 0.62, 0.015), "grafite"), 0.004)
    for r in range(8):
        y = 0.1 + r * 0.14
        c.peca("lareira", c.tinta([(fx - 0.65, y, fz + 0.2805), (fx + 0.65, y, fz + 0.2805)], 0.008, linha="grafite"), 0) if False else None
        c.peca("lareira", c.tinta([(fx - 0.65, y, fz + 0.281), (fx - 0.36, y, fz + 0.281)], 0.009, linha="branco"), 0)
        c.peca("lareira", c.tinta([(fx + 0.36, y, fz + 0.281), (fx + 0.65, y, fz + 0.281)], 0.009, linha="branco"), 0)
        for k in range(2):
            xj = fx - 0.58 + 0.22 * k + 0.11 * (r % 2)
            c.peca("lareira", c.tinta([(xj, y, fz + 0.281), (xj, y + 0.14, fz + 0.281)], 0.008, linha="branco"), 0)
            c.peca("lareira", c.tinta([(xj + 0.94, y, fz + 0.281), (xj + 0.94, y + 0.14, fz + 0.281)], 0.008, linha="branco"), 0)
    # manto de madeira
    c.peca("lareira", c.caixa((fx, 1.13, fz + 0.04), (1.55, 0.08, 0.70), "madeira", chanfro=0.015), 0.010)
    # toras
    for dx, rz in ((-0.08, 8), (0.08, -8)):
        c.peca("lareira", c.cilindro((fx + dx - 0.18, 0.10, fz + 0.30), 0.36, 0.045, "madeira", segs=6, eixo="x"), 0.004)
    # fogo
    for k in range(2):
        g = c.grupo(f"fogo{k}", pivo=(fx, 0.14, fz + 0.31))
        if k == 0:
            c.peca(g, c.cilindro((fx, 0.14, fz + 0.31), 0.34, 0.14, "fogo", segs=6, r_topo=0.004), 0, luz=True)
            c.peca(g, c.cilindro((fx - 0.15, 0.14, fz + 0.31), 0.22, 0.09, "fogo", segs=6, r_topo=0.004), 0, luz=True)
            c.peca(g, c.cilindro((fx + 0.16, 0.14, fz + 0.31), 0.26, 0.09, "fogo", segs=6, r_topo=0.004), 0, luz=True)
        else:
            c.peca(g, c.cilindro((fx, 0.14, fz + 0.32), 0.22, 0.09, "amarelo_luz", segs=6, r_topo=0.004), 0, luz=True)
            c.peca(g, c.cilindro((fx + 0.08, 0.14, fz + 0.32), 0.14, 0.06, "amarelo_luz", segs=6, r_topo=0.004), 0, luz=True)
        c.chaves(g, "esc", "xyz" if False else "y", [(i, 1.0 + 0.18 * math.sin(i * (0.7 + 0.2 * k) + k * 2)) for i in range(0, LOOP + 1, 4)])
    # meias penduradas
    boot = [(-0.045, 0), (-0.045, -0.20), (0.07, -0.27), (0.11, -0.23), (0.07, -0.16), (0.045, -0.14), (0.045, 0)]
    for k, (dx, lin, ph) in enumerate(((-0.5, "vermelho", 0.0), (-0.12, "verde", 0.3), (0.28, "azul", 0.6))):
        x = fx + dx
        g = c.grupo(f"meia{k}", pivo=(x, 1.07, fz + 0.4))
        c.peca(g, c.extrudar([(a, b - 0.0) for a, b in boot], 0.05, lin, plano="xy", origem=(x, 1.07, fz + 0.42)), 0.006)
        c.peca(g, c.caixa((x, 1.045, fz + 0.42), (0.11, 0.04, 0.055), "branco", chanfro=0.01), 0.005)
        if k == 1:
            c.peca(g, c.caixa((x + 0.02, 1.0, fz + 0.42), (0.05, 0.05, 0.05), "ouro"), 0.004)
        c.oscilar(g, "rot", "z", 5.0, ciclos=2, fase=ph)
    # velas e guirlanda no manto
    for k, dx in enumerate((0.58, 0.68)):
        c.peca("lareira", c.cilindro((fx + dx, 1.17, fz + 0.1), 0.10 + 0.05 * k, 0.022, "branco", segs=6), 0.004)
    g = c.grupo("velas_manto", pivo=(fx + 0.63, 1.3, fz + 0.1))
    for k, dx in enumerate((0.58, 0.68)):
        c.peca(g, c.cilindro((fx + dx, 1.27 + 0.05 * k, fz + 0.1), 0.05, 0.016, "amarelo_luz", segs=5, r_topo=0.002), 0, luz=True)
    c.chaves(g, "esc", "y", [(i, 1.0 + 0.2 * math.sin(i * 1.1)) for i in range(0, LOOP + 1, 4)])
    c.peca("lareira", c.tubo([(fx - 0.72, 1.20, fz + 0.38), (fx - 0.3, 1.14, fz + 0.4), (fx + 0.2, 1.17, fz + 0.4), (fx + 0.5, 1.14, fz + 0.38)], 0.03, segs=6,
                             linhas="verde"), 0.004)
    # quadro sobre a lareira
    c.peca("lareira", c.caixa((fx, 1.95, fz + 0.045), (0.5, 0.4, 0.04), "ouro", chanfro=0.01), 0.006)
    c.peca("lareira", c.caixa((fx, 1.95, fz + 0.07), (0.42, 0.32, 0.01), "ceu_noite"), 0, luz=True)
    c.peca("lareira", c.poligonos([[(fx - 0.2, 1.8, fz + 0.077), (fx + 0.2, 1.8, fz + 0.077), (fx + 0.2, 1.88, fz + 0.077), (fx, 1.94, fz + 0.077),
                                    (fx - 0.2, 1.86, fz + 0.077)]], "branco"), 0, luz=True)
    c.peca("lareira", c.esfera((fx + 0.1, 2.05, fz + 0.077), 0.04, "lua", segs=8, aneis=4), 0, luz=True) if False else None


def arvore(c):
    tx, tz = 1.2, -1.2
    c.grupo("arvore")
    c.peca("arvore", c.cilindro((tx, 0.0, tz), 0.22, 0.07, "madeira", segs=6), 0.006)
    c.peca("arvore", c.cilindro((tx, 0.0, tz), 0.14, 0.18, "vermelho", segs=8, r_topo=0.14), 0.006)
    tiers = ((0.2, 0.55, 0.50), (0.55, 0.50, 0.42), (0.9, 0.45, 0.33), (1.2, 0.40, 0.24))
    for (y0, h, r) in tiers:
        c.peca("arvore", c.cilindro((tx, y0, tz), h, r, "verde", segs=9, r_topo=0.005), 0.010)
    # bolas e fitas
    rng = random.Random(6)
    bolas = []
    cores = ["vermelho", "ouro", "azul", "rosa"]
    for k in range(13):
        y0, h, r = tiers[k % 4]
        t = 0.2 + 0.6 * rng.random()
        a = rng.uniform(0, 2 * math.pi)
        rr = r * (1 - t) * 0.95
        bolas.append(c.esfera((tx + rr * math.cos(a), y0 + h * t, tz + rr * math.sin(a) + 0.0), 0.033, cores[k % 4], segs=6, aneis=4))
    c.peca("arvore", c.juntar_obs(bolas), 0.0)
    # luzes (3 grupos piscam em fases)
    for k, lin in enumerate(("amarelo_luz", "vermelho_luz", "azul_luz")):
        g = c.grupo(f"luzes_arvore{k}", pivo=(tx, 0.8, tz))
        for n in range(9):
            y0, h, r = tiers[(n + k) % 4]
            t = 0.12 + 0.7 * ((n * 0.37 + k * 0.21) % 1.0)
            a = (n * 2.4 + k * 1.1)
            rr = r * (1 - t) * 1.0
            c.peca(g, c.esfera((tx + rr * math.cos(a), y0 + h * t, tz + rr * math.sin(a)), 0.026, lin, segs=5, aneis=3), 0, luz=True)
        c.piscar(g, [(r * 40 + 13 * k, r * 40 + 13 * k + 26) for r in range(6)])
    # estrela no topo (gira) + brilho
    g = c.grupo("estrela_topo", pivo=(tx, 1.66, tz))
    pts = []
    for i in range(10):
        a = math.pi / 2 + math.pi * i / 5
        rr = 0.12 if i % 2 == 0 else 0.055
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    c.peca(g, c.extrudar(pts, 0.035, "ouro", plano="xy", origem=(tx, 1.66, tz)), 0.007)
    c.girar(g, "y", 1)
    g = c.grupo("brilho_estrela", pivo=(tx, 1.66, tz + 0.05))
    estrela4(c, g, tx, 1.66, tz + 0.05, 0.22, "amarelo_luz", r=0.18)
    c.oscilar(g, "esc", "xyz", 0.35, ciclos=3)
    # presentes embaixo
    for (dx, dz, w, h, lin, fita) in ((-0.42, 0.18, 0.24, 0.20, "azul", "ouro"), (0.05, 0.38, 0.20, 0.16, "rosa", "vermelho"),
                                      (0.50, 0.12, 0.26, 0.24, "vermelho", "branco")):
        c.peca("arvore", c.caixa((tx + dx, h / 2, tz + dz), (w, h, w), lin, chanfro=0.008), 0.008, plano=True)
        c.peca("arvore", c.caixa((tx + dx, h / 2, tz + dz), (w + 0.006, h + 0.006, 0.04), fita), 0.0)
        c.peca("arvore", c.caixa((tx + dx, h / 2, tz + dz), (0.04, h + 0.006, w + 0.006), fita), 0.0)
        c.peca("arvore", c.esfera((tx + dx, h + 0.025, tz + dz), 0.035, fita, segs=6, aneis=4, escala=(1.4, 0.7, 0.8)), 0.003)
    # trem de brinquedo em volta da árvore
    R = 0.62
    for r_, lin in ((R - 0.03, "grafite"), (R + 0.03, "grafite")):
        c.peca("arvore", c.toro((tx, 0.012, tz), r_, 0.007, lin, segs=28, segs_tubo=3), 0)
    for k in range(14):
        a = 2 * math.pi * k / 14
        c.peca("arvore", c.caixa((tx + R * math.cos(a), 0.006, tz + R * math.sin(a)), (0.012, 0.01, 0.10), "madeira", rot=(0, -math.degrees(a), 0)), 0)
    g = c.grupo("trem", pivo=(tx, 0.0, tz))
    vagoes = ((0.0, "vermelho", 0.17), (0.30, "verde", 0.13), (0.50, "ouro", 0.13), (0.70, "azul", 0.13))
    for (ang, lin, comp) in vagoes:
        a = -ang
        px, pz = tx + R * math.cos(a), tz + R * math.sin(a)
        rot = (0, -math.degrees(a) + 0.0, 0)
        # eixo do vagão tangente (ao longo de z local antes de girar): caixa comprimento em x -> girar
        ob = c.caixa((px, 0.09, pz), (comp, 0.09, 0.09), lin, chanfro=0.012, rot=(0, -math.degrees(a) - 90, 0))
        c.peca(g, ob, 0.007)
        for s in (-1, 1):
            ob2 = c.cilindro((px, 0.035, pz), 0.07, 0.03, "grafite", segs=6, eixo="x")
            c.mover(ob2, desloc=(0, 0, 0), rot=(0, -math.degrees(a) - 90, 0), pivo=(px, 0.035, pz))
            c.mover(ob2, desloc=(0.0, 0.0, 0.0))
            c.peca(g, ob2, 0.0) if s == 1 else None
        if ang == 0.0:
            ob3 = c.cilindro((px, 0.14, pz), 0.09, 0.028, "grafite", segs=6)
            c.peca(g, ob3, 0.005)
            c.peca(g, c.cilindro((px, 0.23, pz), 0.025, 0.04, "grafite", segs=6, r_topo=0.025), 0.004)
    c.girar(g, "y", -1)
    # fumacinha da locomotiva
    g = c.grupo("fumaca_trem", pivo=(tx + R, 0.2, tz), pai="trem")
    c.peca(g, c.esfera((tx + R, 0.28, tz), 0.03, "branco", segs=6, aneis=4), 0, luz=True)
    c.chaves_multi(g, {("pos", "y"): [(q, 0.12 * ((q % 40) / 40)) for q in range(0, LOOP + 1, 4)],
                       ("esc", "xyz"): [(q, max(0.1, math.sin(math.pi * ((q % 40) / 40)))) for q in range(0, LOOP + 1, 4)]}, interp="LINEAR")


def presente_evento(c):
    px, pz = 0.92, -0.58
    c.grupo("presente_cx")
    # a caixa treme e a tampa salta (EVENTO)
    g = c.grupo("presente_base", pivo=(px, 0.0, pz))
    c.peca(g, c.caixa((px, 0.11, pz), (0.30, 0.22, 0.30), "rosa", chanfro=0.01), 0.008, plano=True)
    c.peca(g, c.caixa((px, 0.11, pz), (0.31, 0.23, 0.045), "ouro"), 0)
    c.peca(g, c.caixa((px, 0.11, pz), (0.045, 0.23, 0.31), "ouro"), 0)
    c.chaves(g, "rot", "z", [(0, 0), (136, 0), (139, 5), (142, -5), (145, 5), (148, -5), (151, 3), (154, 0), (LOOP, 0)], interp="LINEAR")
    g = c.grupo("presente_tampa", pivo=(px, 0.24, pz))
    c.peca(g, c.caixa((px, 0.255, pz), (0.34, 0.06, 0.34), "vermelho", chanfro=0.01), 0.008, plano=True)
    c.peca(g, c.caixa((px, 0.255, pz), (0.345, 0.065, 0.045), "ouro"), 0)
    c.peca(g, c.esfera((px, 0.31, pz), 0.045, "ouro", segs=6, aneis=4, escala=(1.5, 0.8, 0.8)), 0.004)
    c.chaves_multi(g, {("pos", "y"): [(0, 0), (154, 0), (162, 0.55), (172, 0.62), (184, 0.2), (192, 0.0), (LOOP, 0)],
                       ("rot", "z"): [(0, 0), (154, 0), (162, 40), (180, -25), (192, 0), (LOOP, 0)]}, interp="BEZIER")
    # estrelas que saem
    for k, (dx, dy, ini) in enumerate(((-0.18, 0.55, 158), (0.2, 0.62, 162), (0.0, 0.78, 166))):
        g = c.grupo(f"brilho_presente{k}", pivo=(px + dx * 0.3, 0.3, pz + 0.18))
        estrela4(c, g, px + dx * 0.3, 0.3, pz + 0.18, 0.09, "amarelo_luz")
        c.chaves_multi(g, {("pos", "x"): [(0, 0), (ini, 0), (ini + 22, dx * 0.7), (LOOP, dx * 0.7)],
                           ("pos", "y"): [(0, 0), (ini, 0), (ini + 22, dy - 0.2), (LOOP, dy - 0.2)],
                           ("esc", "xyz"): [(0, 0.001), (ini - 1, 0.001), (ini, 0.3), (ini + 7, 1.0), (ini + 22, 0.001), (LOOP, 0.001)]}, interp="LINEAR")


def esteira_e_elfo(c):
    bx, bz = 3.15, -1.15
    c.grupo("esteira")
    c.peca("esteira", c.caixa((bx, 0.2, bz), (2.0, 0.28, 0.46), "grafite", chanfro=0.015), 0.010, plano=True)
    for k in range(9):
        x = bx - 0.88 + 0.22 * k
        c.peca("esteira", c.cilindro((x, 0.34, bz + 0.235), 0.02, 0.05, "madeira", segs=6, eixo="z"), 0.0)
    for s in (-1, 1):
        for t in (-1, 1):
            c.peca("esteira", c.cilindro((bx + s * 0.85, 0.0, bz + t * 0.17), 0.06, 0.025, "madeira", segs=5), 0.003)
        c.peca("esteira", c.caixa((bx + s * 0.99, 0.18, bz), (0.02, 0.2, 0.46), "madeira"), 0.004)
    # máquina de embrulhar (esquerda) e caixa de entrega (direita) escondem as pontas
    c.peca("esteira", c.caixa((bx - 1.1, 0.55, bz), (0.6, 0.9, 0.75), "azul", chanfro=0.02), 0.010, plano=True)
    c.peca("esteira", c.caixa((bx - 1.1, 0.38, bz + 0.38), (0.36, 0.2, 0.01), "preto"), 0)
    c.peca("esteira", c.caixa((bx + 1.15, 0.33, bz), (0.6, 0.64, 0.75), "vermelho", chanfro=0.02), 0.010, plano=True)
    c.peca("esteira", c.caixa((bx + 1.15, 0.30, bz + 0.38), (0.36, 0.2, 0.01), "preto"), 0)
    c.peca("esteira", c.cilindro((bx - 1.1, 1.0, bz), 0.25, 0.05, "grafite", segs=6), 0.005)
    mx_ = bx - 1.1
    c.peca("esteira", c.caixa((mx_, 0.78, bz + 0.38), (0.46, 0.26, 0.01), "branco"), 0.004)
    for k, dx in enumerate((-0.12, 0.12)):
        c.peca("esteira", c.cilindro((mx_ + dx, 0.78, bz + 0.39), 0.012, 0.075, "grafite", segs=10, eixo="z"), 0.003)
    c.peca("esteira", c.tinta([(mx_ - 0.1, 0.78, bz + 0.403), (mx_ - 0.12, 0.83, bz + 0.403)], 0.012, normal=(0, 0, 1)), 0)
    c.peca("esteira", c.tinta([(mx_ + 0.12, 0.78, bz + 0.403), (mx_ + 0.15, 0.82, bz + 0.403)], 0.012, normal=(0, 0, 1)), 0)
    c.peca("esteira", c.caixa((mx_, 0.55, bz + 0.38), (0.5, 0.05, 0.01), "ouro"), 0)
    c.peca("esteira", c.caixa((mx_, 0.20, bz + 0.38), (0.5, 0.05, 0.01), "ouro"), 0)
    for k, lin in enumerate(("vermelho_luz", "amarelo_luz", "verde_luz")):
        g = c.grupo(f"luz_maquina{k}", pivo=(mx_ - 0.15 + 0.15 * k, 0.62, bz + 0.385))
        c.peca(g, c.cilindro((mx_ - 0.15 + 0.15 * k, 0.62, bz + 0.385), 0.01, 0.028, lin, segs=8, eixo="z"), 0, luz=True)
        c.piscar(g, [(r * 60 + k * 20, r * 60 + k * 20 + 20) for r in range(4)])
    g = c.grupo("fumaca_maquina", pivo=(mx_, 1.25, bz))
    c.peca(g, c.esfera((mx_, 1.28, bz), 0.05, "branco", segs=6, aneis=4), 0, luz=True)
    c.chaves_multi(g, {("pos", "y"): [(q, 0.3 * ((q % 60) / 60)) for q in range(0, LOOP + 1, 4)],
                       ("esc", "xyz"): [(q, max(0.1, math.sin(math.pi * ((q % 60) / 60)))) for q in range(0, LOOP + 1, 4)]}, interp="LINEAR")
    # presentes na esteira
    g = c.grupo("presentes_esteira", pivo=(bx, 0.36, bz))
    P = 0.55
    cores = (("vermelho", "ouro", 0.20, 0.16), ("azul", "branco", 0.17, 0.2), ("verde", "ouro", 0.19, 0.14), ("rosa", "vermelho", 0.16, 0.17))
    polis = 0
    for n in range(-1, 5):
        x = bx - 0.95 - P + n * P
        lin, fita, w, h = cores[n % 4]
        c.peca(g, c.caixa((x, 0.365 + h / 2, bz), (w, h, w), lin), 0.006, plano=True)
        c.peca(g, c.caixa((x, 0.365 + h / 2, bz), (w + 0.006, h + 0.006, 0.035), fita), 0)
        c.peca(g, c.caixa((x, 0.365 + h / 2, bz), (0.035, h + 0.006, w + 0.006), fita), 0)
    # período de 4 presentes (4*P) para fechar o loop com cores
    c.chaves(g, "pos", "x", serie_sawtooth(60, lambda t: P * 4 * t * 0.0 + P * t * 1.0), interp="LINEAR")
    # elfo ao lado (acena)
    ex, ez = bx + 0.15, bz + 0.62
    g = c.grupo("elfo", pivo=(ex, 0, ez))
    c.peca(g, c.cilindro((ex, 0.0, ez), 0.26, 0.10, "verde", segs=8, r_topo=0.045), 0.008)
    c.peca(g, c.esfera((ex, 0.32, ez), 0.075, "pele", segs=8, aneis=6), 0.007)
    c.peca(g, c.cilindro((ex, 0.36, ez), 0.19, 0.085, "vermelho", segs=8, r_topo=0.004), 0.007)
    c.peca(g, c.esfera((ex, 0.55, ez), 0.025, "branco", segs=6, aneis=4), 0.003)
    for s in (-1, 1):
        c.peca(g, c.esfera((ex + s * 0.075, 0.325, ez), 0.025, "pele", segs=5, aneis=3, escala=(0.6, 1.2, 0.6)), 0.003)
        c.peca(g, c.esfera((ex + s * 0.028, 0.335, ez + 0.067), 0.011, "preto", segs=5, aneis=3), 0)
        c.peca(g, c.cilindro((ex + s * 0.04, 0.0, ez + 0.02), 0.04, 0.03, "vermelho", segs=5), 0.003)
    c.oscilar(g, "rot", "z", 3.0, ciclos=3)
    ga = c.grupo("elfo_braco", pivo=(ex + 0.07, 0.2, ez), pai="elfo")
    c.peca(ga, c.tubo([(ex + 0.07, 0.2, ez), (ex + 0.14, 0.3, ez), (ex + 0.16, 0.38, ez)], 0.014, segs=5, linhas="verde"), 0.004)
    c.peca(ga, c.esfera((ex + 0.165, 0.39, ez), 0.022, "pele", segs=6, aneis=4), 0.003)
    c.chaves(ga, "rot", "z", [(0, 0), (30, 0), (38, -25), (46, 10), (54, -25), (62, 10), (70, 0), (LOOP, 0)])


def renas_e_trenó(c):
    # trenó com saco de presentes (esquerda)
    sx, sz = -3.15, -1.15
    c.grupo("treno")
    perfil = [(-0.55, 0.14), (0.5, 0.14), (0.62, 0.36), (0.54, 0.37), (0.46, 0.28), (0.40, 0.46), (-0.42, 0.46), (-0.52, 0.42)]
    c.peca("treno", c.extrudar(perfil, 0.34, "vermelho", plano="xy", origem=(sx, 0.0, sz), chanfro=0.012), 0.010)
    for s in (-1, 1):
        c.peca("treno", c.tubo([(sx - 0.62, 0.07, sz + s * 0.16), (sx + 0.4, 0.07, sz + s * 0.16), (sx + 0.58, 0.10, sz + s * 0.16),
                                (sx + 0.66, 0.2, sz + s * 0.16)], 0.016, segs=5, linhas="ouro"), 0.004)
        c.peca("treno", c.cilindro((sx - 0.3, 0.06, sz + s * 0.16), 0.1, 0.012, "ouro", segs=4), 0)
        c.peca("treno", c.cilindro((sx + 0.25, 0.06, sz + s * 0.16), 0.1, 0.012, "ouro", segs=4), 0)
    c.peca("treno", c.esfera((sx - 0.08, 0.62, sz), 0.26, "madeira", segs=10, aneis=6, escala=(1.2, 1.0, 1.0)), 0.010)
    c.peca("treno", c.cilindro((sx - 0.08, 0.84, sz), 0.04, 0.09, "vermelho", segs=6), 0.004)
    for (dx, dy, lin) in ((-0.2, 0.9, "azul"), (0.02, 0.92, "rosa"), (-0.1, 0.96, "verde")):
        c.peca("treno", c.caixa((sx + dx, dy, sz), (0.12, 0.12, 0.12), lin, rot=(0, 20, 10)), 0.005, plano=True)
    # rena de brinquedo
    rx, rz = -2.2, -0.78
    c.peca("treno", c.esfera((rx, 0.26, rz), 0.15, "madeira", segs=10, aneis=6, escala=(1.4, 0.85, 0.8)), 0.008)
    for dx in (-0.12, 0.12):
        for dz in (-0.05, 0.05):
            c.peca("treno", c.cilindro((rx + dx, 0.0, rz + dz), 0.2, 0.025, "madeira", segs=5), 0.004)
    g = c.grupo("rena_cabeca", pivo=(rx + 0.2, 0.36, rz))
    hx, hy = rx + 0.27, 0.46
    c.peca(g, c.tubo([(rx + 0.16, 0.34, rz), (hx, hy, rz)], 0.045, segs=6, linhas="madeira"), 0.005)
    c.peca(g, c.esfera((hx + 0.03, hy + 0.04, rz), 0.075, "madeira", segs=8, aneis=5, escala=(1.2, 1.0, 0.9)), 0.007)
    c.peca(g, c.esfera((hx + 0.09, hy + 0.03, rz), 0.045, "pele", segs=6, aneis=4), 0.004)
    for s in (-1, 1):
        c.peca(g, c.esfera((hx + 0.06, hy + 0.08, rz + s * 0.035), 0.016, "preto", segs=5, aneis=3), 0) if False else None
        c.peca(g, c.tubo([(hx, hy + 0.1, rz + s * 0.03), (hx - 0.02, hy + 0.2, rz + s * 0.07), (hx + 0.03, hy + 0.27, rz + s * 0.1)], 0.01, segs=4,
                         linhas="grafite"), 0.003)
        c.peca(g, c.tubo([(hx - 0.02, hy + 0.2, rz + s * 0.07), (hx - 0.07, hy + 0.25, rz + s * 0.08)], 0.008, segs=4, linhas="grafite"), 0.002)
    c.peca(g, c.esfera((hx + 0.1, hy + 0.045, rz + 0.04), 0.012, "preto", segs=5, aneis=3), 0)
    c.oscilar(g, "rot", "z", 8.0, ciclos=2)
    g = c.grupo("rena_nariz", pivo=(hx + 0.14, hy + 0.03, rz), pai="rena_cabeca")
    c.peca(g, c.esfera((hx + 0.14, hy + 0.03, rz), 0.026, "vermelho_luz", segs=6, aneis=4), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.35, ciclos=4)


def decoracao(c):
    # guirlanda de pinheiro com luzes e sininhos na parede
    pts = []
    for i in range(0, 25):
        t = i / 24
        x = -3.6 + 7.2 * t
        pts.append((x, 2.62 - 0.18 * math.sin(math.pi * t * 3) * 0.0 - 0.32 * math.sin(math.pi * ((t * 3) % 1)), ZP + 0.1))
    c.grupo("guirlanda")
    c.peca("guirlanda", c.tubo(pts, 0.045, segs=5, linhas="verde"), 0.004)
    rng = random.Random(3)
    for i in range(0, 25, 2):
        c.peca("guirlanda", c.esfera((pts[i][0], pts[i][1] - 0.02, pts[i][2] + 0.04), 0.03, ("vermelho", "ouro", "azul")[(i // 2) % 3], segs=5, aneis=3), 0)
    for k, (i, lin) in enumerate(((6, "amarelo_luz"), (12, "vermelho_luz"), (18, "azul_luz"))):
        g = c.grupo(f"laco_sino{k}", pivo=(pts[i][0], pts[i][1] - 0.05, pts[i][2] + 0.03))
        x, y, z = pts[i][0], pts[i][1] - 0.04, pts[i][2] + 0.04
        c.peca(g, c.cilindro((x, y - 0.14, z), 0.14, 0.003, "ouro", segs=3), 0)
        c.peca(g, c.cilindro((x, y - 0.18, z), 0.075, 0.05, "ouro", segs=8, r_topo=0.012), 0.006)
        c.peca(g, c.esfera((x, y - 0.185, z), 0.014, "grafite", segs=5, aneis=3), 0)
        c.oscilar(g, "rot", "z", 12.0, ciclos=[2, 3, 2][k], fase=k * 0.3)
    # bastões de doce gigantes (dois, nos lados da janela)
    for x in (-0.95, 0.95):
        cam = [(x, 0.0, ZP + 0.2), (x, 0.6, ZP + 0.2), (x, 0.95, ZP + 0.2)]
        for a in range(1, 9):
            t = math.pi * a / 8
            cam.append((x + 0.17 * (1 - math.cos(t)) * (1 if x < 0 else -1) * -1 if False else x - (1 if x > 0 else -1) * 0.17 * (1 - math.cos(t)) * -1,
                        0.95 + 0.17 * math.sin(t) * 1.0, ZP + 0.2))
        c.peca("guirlanda", c.tubo(cam, 0.045, segs=6, linhas=["vermelho", "branco"] * (len(cam) // 2) + ["vermelho"]), 0.007) if False else None
    # bastões simples (retos com gancho) via tubo de segmentos alternados
    for x, s in ((-0.62, 1), (0.62, -1)):
        cam = [(x, 0.0, ZP + 0.25), (x, 0.35, ZP + 0.25), (x, 0.7, ZP + 0.25)]
        for a in range(1, 7):
            t = math.pi * a / 6
            cam.append((x + s * 0.11 * (1 - math.cos(t)) * -1 * -1 * 1 if False else x + s * 0.11 * (1 - math.cos(t)), 0.7 + 0.11 * math.sin(t), ZP + 0.25))
        lins = [("vermelho", "branco")[i % 2] for i in range(len(cam) - 1)]
        c.peca("guirlanda", c.tubo(cam, 0.032, segs=6, linhas=lins), 0.006)
    # pilha de presentes no canto direito da frente
    for (x, z, w, h, lin, fita) in ((1.95, -0.25, 0.30, 0.26, "verde", "vermelho"), (2.28, -0.18, 0.24, 0.20, "azul", "ouro"), (2.05, -0.2, 0.18, 0.16, "rosa", "branco")):
        y0 = 0.0 if x != 2.05 else 0.26
        c.peca("guirlanda", c.caixa((x, y0 + h / 2, z), (w, h, w), lin), 0.008, plano=True)
        c.peca("guirlanda", c.caixa((x, y0 + h / 2, z), (w + 0.006, h + 0.006, 0.04), fita), 0)
        c.peca("guirlanda", c.caixa((x, y0 + h / 2, z), (0.04, h + 0.006, w + 0.006), fita), 0)
    # brilhos mágicos pela sala
    for k, (x, y, ini) in enumerate(((-0.4, 1.15, 10), (0.55, 1.05, 90), (-2.0, 1.6, 170))):
        g = c.grupo(f"brilho_sala{k}", pivo=(x, y, ZP + 0.2))
        estrela4(c, g, x, y, ZP + 0.2, 0.09, "amarelo_luz")
        c.chaves(g, "esc", "xyz", [(0, 0.001), (ini, 0.001), (ini + 8, 1.0), (ini + 18, 0.001), (LOOP, 0.001)])


def construir(c: Cena):
    sala(c)
    lareira(c)
    arvore(c)
    presente_evento(c)
    esteira_e_elfo(c)
    renas_e_trenó(c)
    decoracao(c)
    c.ancora("parede", (-1.28, 2.2, ZP + 0.2), 0.55)
    c.ancora("teto", (0.0, 2.80, ZP + 0.3), 3.4)
    c.ancora("chao_e", (-1.85, 0.0, 0.1), 0.85)
    c.ancora("chao_d", (2.25, 0.0, 0.35), 0.85)
    c.ancora("mesa", (-0.65, 1.17, ZP + 0.35), 0.45)
    c.ancora("porta", (JX, JY, ZP + 0.1), 0.45)


def main():
    a = args_padrao("lazer_pinguim_natal")
    c = Cena("lazer_pinguim_natal", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
