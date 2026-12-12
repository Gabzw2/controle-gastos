#!/usr/bin/env python3
"""Lazer do PSICOPATO (pato de terno): beco noir chuvoso.

Muro de tijolos, poste de luz que falha e pisca, letreiro de neon "HOTEL" que apaga letra por letra, escada de
incêndio com degrau solto balançando, lixeiras (a tampa pula e um rato espia, evento), poças com ondas de chuva,
vapor do bueiro, neblina rolando, cartazes rasgados balançando, corvo no fio, janela com TV piscando, olhos
brilhando numa janela escura (evento), jornal levado pelo vento (evento), placa de bar balançando, gotejar da calha.
Dia nublado, tarde de fumaça avermelhada e noite com cidade acesa.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pato_psicopato.py -o /tmp/cenarios/lazer_pato_psicopato.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, args_padrao, lerp, plano, tons  # noqa: E402
from _pato_comum import (CenaLeve, cair, chuva, exportar, letra, ligado_menos, nuvem_deriva, pulso,  # noqa: E402
                              subir)

PALETA = {
    "tijolo": tons("8A4638", 0.18, 0.34, 0.12),
    "tijolo_esc": tons("5E2F2C", 0.18, 0.34, 0.0),
    "asfalto": tons("45435A", 0.16, 0.30, 0.10),
    "calcada": tons("77758C", 0.16, 0.30, 0.15),
    "poca": tons("6C7BA6", 0.12, 0.24, 0.35),
    "metal": tons("8E96A6", 0.20, 0.36, 0.35),
    "ferro": tons("3E3F52", 0.20, 0.36, 0.30),
    "lixeira": tons("667F73", 0.20, 0.36, 0.25),
    "madeira": tons("8B6A48", 0.2, 0.36, 0.15),
    "neon_v": plano("FF3B5C"),
    "neon_a": plano("4FD6FF"),
    "luz_am": plano("FFC857"),
    "luz_azul": plano("5CA8FF"),
    "luz_roxa": plano("B96CFF"),
    "ceu_dia": plano("8A94A8"),
    "ceu_tarde": plano("D96A4E"),
    "ceu_noite": plano("1A1232"),
    "predio": tons("3F3A5C", 0.2, 0.36, 0.0),
    "predio_b": tons("554F78", 0.2, 0.36, 0.0),
    "cartaz1": tons("E3C768", 0.16, 0.3, 0.2),
    "cartaz2": tons("D9593E", 0.16, 0.3, 0.2),
    "corvo": tons("3A3548", 0.2, 0.4, 0.4),
    "nevoa": tons("A39CBC", 0.12, 0.24, 0.0),
    "chuva": plano("A9C0E8"),
    "rato": tons("8A8196", 0.2, 0.36, 0.3),
    "nuvem": plano("6F7A90"),
    "branco": tons("F2EFE6", 0.1, 0.22, 0.0),
    "rosa": tons("E8899F", 0.14, 0.28, 0.2),
}

ZP = -1.60
YM = 1.9  # topo do muro


def construir(c):
    rnd = __import__("random").Random(5)
    # ================================================== céu, cidade ao fundo, nuvens
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 5.0, -9.0), (40, 14, 0.2), ceu), 0, luz=True)
    c.grupo("cidade")
    preds = []
    for i, x in enumerate(range(-12, 13, 2)):
        h = 2.6 + ((i * 7) % 5) * 0.5
        preds.append(c.caixa((x * 0.5 * 1.0 + 0.3, h / 2, -4.5 - (i % 2) * 1.2), (0.78, h, 0.8), "predio" if i % 2 else "predio_b"))
    c.peca("cidade", c.juntar_obs(preds), 0.0, plano=True)
    # janelas acesas à noite (3 grupos que piscam fora de fase)
    for k in range(3):
        g = c.grupo(f"janelas_noite{k}", periodo="noite")
        obs = []
        for i, x in enumerate(range(-12, 13, 2)):
            h = 2.6 + ((i * 7) % 5) * 0.5
            zz = -4.5 - (i % 2) * 1.2 + 0.41
            for j in range(int(h / 0.45)):
                if (i + j + k) % 3 == 0:
                    obs.append(c.caixa((x * 0.5 + 0.3 + (0.2 if j % 2 else -0.2), 0.5 + j * 0.45, zz), (0.14, 0.2, 0.01), "luz_am"))
        c.peca(g, c.juntar_obs(obs), 0, luz=True)
        c.piscar(g, [(0, 40 + k * 50), (62 + k * 50, LOOP)])
    # lua atrás da nuvem
    c.peca("ceu_noite", c.cilindro((2.8, 4.2, -8.4), 0.1, 0.6, "branco", eixo="z", segs=16), 0, luz=True)
    for k, (y, esc, fase, per, lin) in enumerate([(3.6, 1.2, 0.1, "dia", "nuvem"), (3.0, 1.0, 0.55, "dia", "nuvem"),
                                                  (3.5, 1.3, 0.3, "tarde", "nuvem"), (4.1, 1.4, 0.2, "noite", "nuvem"),
                                                  (4.3, 1.1, 0.7, "noite", "nuvem")]):
        nuvem_deriva(c, f"nuvem_{per}{k}", 0, y, -8.0, esc, lin, fase, largura=22, periodo=per)

    # ================================================== chão: rua, calçada, poças
    g = "chao"
    c.grupo(g)
    c.peca(g, c.caixa((0, -0.05, 0.3), (8.4, 0.1, 3.8), "asfalto"), 0, plano=True)
    c.peca(g, c.caixa((0, 0.05, -1.3), (8.4, 0.1, 0.7), "calcada", chanfro=0.015), 0.008, plano=True)
    for i in range(-8, 9):
        c.peca(g, c.tinta([(i * 0.5, 0.101, -1.65), (i * 0.5, 0.101, -0.95)], 0.012, normal=(0, 1, 0)), 0)
    for x, z in ((-3, 1.4), (-1.2, 1.9), (0.9, 1.6), (2.6, 1.2), (3.2, 0.2)):
        c.peca(g, c.tinta([(x, 0.0, z), (x + 0.5, 0.0, z)], 0.02, normal=(0, 1, 0), linha="calcada"), 0)
    for zl in (0.5, 1.5):
        for i in range(-8, 8):
            c.peca(g, c.tinta([(i * 0.5 + 0.05, 0.0, zl), (i * 0.5 + 0.35, 0.0, zl)], 0.025, normal=(0, 1, 0), linha="cartaz1", afasta=0.0), 0)
    for k, (x, z, r) in enumerate([(0.95, 0.45, 0.42), (-1.15, 0.95, 0.5), (0.25, 1.45, 0.38), (2.4, 0.5, 0.35)]):
        po = c.cilindro((x, 0.0, z), 0.006, r, "poca", segs=14)
        c.mover(po, escala=(1.4, 1, 0.7), pivo=(x, 0, z))
        c.peca(g, po, 0)
        c.peca(g, c.tinta([(x - r * 0.7, 0.008, z - 0.04), (x - r * 0.2, 0.008, z - 0.04)], 0.02, normal=(0, 1, 0), linha="branco",
                          afasta=0.0), 0)
        for j in range(2):
            gg = c.grupo(f"ondinha{k}_{j}", pivo=(x + 0.1 * j, 0.01, z))
            c.peca(gg, c.toro((x + 0.1 * j - 0.05, 0.012, z), 0.09, 0.008, "branco", segs=10, segs_tubo=3), 0)
            c.chaves(gg, "esc", "xyz", [(0, 0.2), (24, 1.3), (25, 0.2), (48, 1.3), (49, 0.2), (72, 1.3), (73, 0.2), (96, 1.3),
                                        (97, 0.2), (120, 1.3), (121, 0.2), (144, 1.3), (145, 0.2), (168, 1.3), (169, 0.2),
                                        (192, 1.3), (193, 0.2), (216, 1.3), (217, 0.2), (LOOP, 0.2)][(j * 0):],
                     interp="LINEAR") if False else c.chaves(gg, "esc", "xyz", [(0, 0.2 + 0.2 * j), (24 + 6 * j + 6 * k, 1.3),
                                                                                  (25 + 6 * j + 6 * k, 0.2)] +
                                                              [(q, v) for base in range(48 + 6 * j + 6 * k, 230, 24)
                                                               for q, v in ((base, 1.3), (base + 1, 0.2))] +
                                                              [(LOOP, 0.2 + 0.2 * j)], interp="LINEAR")

    # ================================================== muro de tijolos (com abertura para a rua à direita)
    g = "muro"
    c.grupo(g)
    c.peca(g, c.caixa((0, YM / 2, ZP - 0.05), (8.4, YM, 0.1), "tijolo"), 0, plano=True)
    c.peca(g, c.caixa((0, YM + 0.06, ZP - 0.02), (8.5, 0.12, 0.22), "calcada"), 0.008, plano=True)
    for r in range(15):
        y = 0.12 + r * 0.125
        c.peca(g, c.tinta([(-4.1, y, ZP + 0.003), (4.1, y, ZP + 0.003)], 0.012, linha="tijolo_esc", afasta=0.0), 0)
        for i in range(0, 25):
            x = -4.0 + i * 0.34 + (0.17 if r % 2 else 0)
            if x < 4.0 and (i * 3 + r) % 2 == 0:
                c.peca(g, c.tinta([(x, y, ZP + 0.003), (x, y + 0.125, ZP + 0.003)], 0.01, linha="tijolo_esc", afasta=0.0), 0)
    # tijolos soltos/rachadura
    c.peca(g, c.tinta([(-0.9, 1.0, ZP + 0.004), (-0.85, 1.15, ZP + 0.004), (-0.95, 1.3, ZP + 0.004), (-0.88, 1.5, ZP + 0.004)], 0.018,
                      afasta=0.0), 0)
    # rodapé de concreto
    c.peca(g, c.caixa((-0.7, 0.22, ZP + 0.03), (6.6, 0.14, 0.06), "calcada"), 0.006, plano=True)
    # porta de serviço (centro-esquerda)
    px = -0.45
    c.peca(g, c.caixa((px, 0.7, ZP + 0.03), (0.9, 1.4, 0.06), "ferro"), 0.01, plano=True)
    for y in (0.2, 0.8):
        c.peca(g, c.tinta([(px - 0.3, y, ZP + 0.065), (px + 0.3, y, ZP + 0.065), (px + 0.3, y + 0.45, ZP + 0.065),
                           (px - 0.3, y + 0.45, ZP + 0.065)], 0.014, fechado=True, linha="metal", afasta=0.0), 0)
    c.peca(g, c.esfera((px + 0.32, 0.7, ZP + 0.09), 0.035, "metal", segs=6, aneis=4), 0.004)
    c.peca(g, c.caixa((px, 1.6, ZP + 0.07), (0.6, 0.16, 0.1), "ferro"), 0.007)
    c.ancora("porta", (px, 0.9, ZP + 0.08), 0.42)
    g2 = c.grupo("luz_saida", pivo=(px, 1.6, ZP + 0.13))
    c.peca(g2, c.caixa((px, 1.6, ZP + 0.125), (0.5, 0.1, 0.01), "neon_v"), 0, luz=True)
    c.piscar(g2, ligado_menos([(60, 66), (70, 74), (150, 152), (180, 200)]))
    # janela da TV (piscando azul/roxo) e janela escura com olhos
    wx, wy = -1.45, 1.2
    c.peca(g, c.caixa((wx, wy, ZP + 0.03), (0.62, 0.78, 0.06), "ferro"), 0.008, plano=True)
    g3 = c.grupo("tv_azul", pivo=(wx, wy, ZP + 0.065))
    c.peca(g3, c.caixa((wx, wy, ZP + 0.062), (0.5, 0.66, 0.01), "luz_azul"), 0, luz=True)
    c.piscar(g3, [(0, 20), (30, 60), (70, 100), (118, 150), (160, 190), (200, 235)])
    g3 = c.grupo("tv_roxa", pivo=(wx, wy, ZP + 0.065))
    c.peca(g3, c.caixa((wx, wy, ZP + 0.063), (0.5, 0.66, 0.01), "luz_roxa"), 0, luz=True)
    c.piscar(g3, [(20, 30), (60, 70), (100, 118), (150, 160), (190, 200), (235, LOOP)])
    c.peca(g, c.caixa((wx, wy, ZP + 0.07), (0.5, 0.04, 0.01), "ferro"), 0)
    c.peca(g, c.caixa((wx, wy, ZP + 0.07), (0.04, 0.66, 0.01), "ferro"), 0)
    c.peca(g, c.caixa((wx, wy - 0.45, ZP + 0.07), (0.78, 0.06, 0.16), "calcada"), 0.006)
    wx2, wy2 = 2.75, 1.15
    c.peca(g, c.caixa((wx2, wy2, ZP + 0.03), (0.5, 0.7, 0.06), "ferro"), 0.008, plano=True)
    c.peca(g, c.caixa((wx2, wy2, ZP + 0.062), (0.4, 0.6, 0.01), "preto"), 0)
    g3 = c.grupo("olhos_janela", pivo=(wx2, wy2 + 0.08, ZP + 0.07))
    c.peca(g3, c.juntar_obs([c.esfera((wx2 + dx, wy2 + 0.08, ZP + 0.075), 0.035, "luz_am", segs=6, aneis=4, escala=(1.3, 0.8, 0.3))
                             for dx in (-0.08, 0.08)]), 0, luz=True)
    c.piscar(g3, [(96, 112), (116, 124), (128, 180)])
    c.ancora("parede", (2.7, 1.0, ZP + 0.06), 0.55) if False else None

    # ================================================== letreiro HOTEL (neon, letra por letra)
    hx, hy = 1.35, 1.55
    c.peca(g, c.caixa((hx, hy, ZP + 0.03), (1.5, 0.38, 0.06), "ferro"), 0.01, plano=True)
    for k, ch in enumerate("HOTEL"):
        gx = hx - 0.64 + k * 0.28
        gg = c.grupo(f"hotel_{k}", pivo=(gx, hy, ZP + 0.07))
        obs = letra(c, ch, gx, hy - 0.11, ZP + 0.062, 0.17, 0.22, 0.035, "neon_v")
        c.peca(gg, c.juntar_obs(obs), 0, luz=True)
        c.piscar(gg, ligado_menos([(30 + k * 18, 42 + k * 18), (150 + k * 6, 156 + k * 6), (210, 218)]))
    c.peca(g, c.tubo([(hx - 0.7, hy + 0.19, ZP + 0.06), (hx - 0.7, 1.9, ZP + 0.05)], 0.01, segs=4, linhas="ferro"), 0.003)
    c.peca(g, c.tubo([(hx + 0.7, hy + 0.19, ZP + 0.06), (hx + 0.7, 1.9, ZP + 0.05)], 0.01, segs=4, linhas="ferro"), 0.003)

    # placa de bar pendurada (balança)
    bx_, by_ = 3.5, 0.95
    gg = c.grupo("placa_bar", pivo=(bx_, by_ + 0.5, ZP + 0.25))
    c.peca(g, c.caixa((bx_, by_ + 0.5, ZP + 0.14), (0.05, 0.05, 0.3), "ferro"), 0.005)
    c.peca(gg, c.tubo([(bx_ - 0.2, by_ + 0.5, ZP + 0.25), (bx_ - 0.2, by_ + 0.32, ZP + 0.25)], 0.006, segs=4, linhas="metal"), 0.002)
    c.peca(gg, c.tubo([(bx_ + 0.2, by_ + 0.5, ZP + 0.25), (bx_ + 0.2, by_ + 0.32, ZP + 0.25)], 0.006, segs=4, linhas="metal"), 0.002)
    c.peca(gg, c.caixa((bx_, by_ + 0.18, ZP + 0.25), (0.55, 0.28, 0.04), "ferro"), 0.008)
    c.peca(gg, c.juntar_obs([c.cilindro((bx_ - 0.1, by_ + 0.1, ZP + 0.276), 0.01, 0.07, "neon_a", eixo="z", segs=8),
                             c.cilindro((bx_ + 0.1, by_ + 0.1, ZP + 0.276), 0.01, 0.07, "neon_a", eixo="z", segs=8),
                             c.caixa((bx_, by_ + 0.2, ZP + 0.276), (0.3, 0.03, 0.01), "neon_a")]), 0, luz=True)
    c.oscilar(gg, "rot", "z", 6, ciclos=2)

    # ================================================== cartazes rasgados
    g = "cartazes"
    c.grupo(g)
    c.peca(g, c.caixa((0.95, 0.85, ZP + 0.012), (0.5, 0.7, 0.015), "cartaz1", rot=(0, 0, 3)), 0.006, plano=True)
    c.peca(g, c.tinta([(0.8, 1.0, ZP + 0.02), (1.1, 1.0, ZP + 0.02)], 0.06, linha="preto", afasta=0.0), 0)
    c.peca(g, c.tinta([(0.8, 0.8, ZP + 0.02), (1.05, 0.8, ZP + 0.02)], 0.02, linha="preto", afasta=0.0), 0)
    c.peca(g, c.caixa((2.0, 0.7, ZP + 0.012), (0.55, 0.45, 0.015), "cartaz2", rot=(0, 0, -4)), 0.006, plano=True)
    c.peca(g, c.cilindro((2.0, 0.7, ZP + 0.02), 0.004, 0.1, "preto", eixo="z", segs=8), 0)
    gg = c.grupo("cartaz_solto", pivo=(0.7, 1.4, ZP + 0.03))
    c.peca(gg, c.extrudar([(0, 0), (0.42, 0.0), (0.38, -0.4), (0.06, -0.46)], 0.012, "cartaz2", origem=(0.5, 1.4, ZP + 0.03)), 0.006)
    c.peca(gg, c.tinta([(0.55, 1.25, ZP + 0.042), (0.85, 1.23, ZP + 0.042)], 0.04, linha="preto", afasta=0.0), 0)
    c.oscilar(gg, "rot", "y", 22, ciclos=2)
    gg = c.grupo("cartaz_solto2", pivo=(2.2, 1.35, ZP + 0.03))
    c.peca(gg, c.extrudar([(0, 0), (0.3, 0.02), (0.26, -0.34), (0.02, -0.3)], 0.012, "cartaz1", origem=(2.15, 1.35, ZP + 0.03)), 0.006)
    c.oscilar(gg, "rot", "x", 14, ciclos=3, fase=0.3)

    # ================================================== escada de incêndio (esquerda)
    g = "escada"
    c.grupo(g)
    fx = -3.0
    c.peca(g, c.caixa((fx, 1.2, ZP + 0.35), (1.3, 0.05, 0.7), "ferro"), 0.008, plano=True)
    for x in (fx - 0.6, fx + 0.6):
        c.peca(g, c.cilindro((x, 1.2, ZP + 0.7), 0.5, 0.025, "ferro", segs=5), 0.004)
    c.peca(g, c.cilindro((fx - 0.6, 1.95, ZP + 0.7), 0.01, 0.0, "ferro", segs=3) if False else
           c.caixa((fx, 1.7, ZP + 0.7), (1.25, 0.04, 0.04), "ferro"), 0.005)
    for k in range(7):
        c.peca(g, c.caixa((fx - 0.6 + k * 0.2, 0.0, 0.0), (0.001, 0.001, 0.001), "ferro"), 0) if False else None
    for k in range(7):
        x = fx - 0.58 + k * 0.2
        c.peca(g, c.cilindro((x, 1.22, ZP + 0.69), 0.48, 0.012, "ferro", segs=4), 0.002)
    c.peca(g, c.tubo([(fx - 0.6, 1.2, ZP + 0.35), (fx - 0.6, 0.8, ZP + 0.35), (fx - 0.55, 0.45, ZP + 0.35)], 0.02, segs=4, linhas="ferro"),
           0.004)
    for k in range(5):
        c.peca(g, c.caixa((fx - 0.55, 1.1 - k * 0.18, ZP + 0.2), (0.5, 0.02, 0.06), "ferro"), 0.003)
    gg = c.grupo("escada_solta", pivo=(fx + 0.6, 1.15, ZP + 0.35))
    c.peca(gg, c.tubo([(fx + 0.6, 1.15, ZP + 0.35), (fx + 0.6, 0.45, ZP + 0.35)], 0.02, segs=4, linhas="ferro"), 0.004)
    for k in range(4):
        c.peca(gg, c.caixa((fx + 0.6, 1.0 - k * 0.17, ZP + 0.35), (0.3, 0.025, 0.04), "ferro"), 0.003)
    c.oscilar(gg, "rot", "x", 5, ciclos=1)
    c.ancora("parede", (-2.2, 1.45, ZP + 0.06), 0.5)

    # calha pingando
    c.peca("escada", c.tubo([(-3.8, 1.85, ZP + 0.1), (-3.8, 0.25, ZP + 0.1)], 0.045, segs=6, linhas="metal"), 0.006)
    c.peca("escada", c.caixa((-3.75, 0.22, ZP + 0.12), (0.2, 0.06, 0.16), "metal"), 0.004)
    cair(c, "pingo_calha0", (-3.7, 0.4, ZP + 0.2), "chuva", 0.018, 0.4, off=0, ciclo=40, luz=True, segs=5)
    cair(c, "pingo_calha1", (-3.7, 0.4, ZP + 0.2), "chuva", 0.018, 0.4, off=20, ciclo=40, luz=True, segs=5)

    # ================================================== poste de luz (falha) + halo
    g = "poste"
    c.grupo(g)
    sx_, sz_ = -1.7, -1.0
    c.peca(g, c.cilindro((sx_, 0.0, sz_), 0.08, 0.12, "ferro", segs=7, r_topo=0.1), 0.006)
    c.peca(g, c.cilindro((sx_, 0.08, sz_), 1.95, 0.045, "ferro", segs=6, r_topo=0.032), 0.008)
    c.peca(g, c.tubo([(sx_, 2.0, sz_), (sx_ + 0.2, 2.17, sz_), (sx_ + 0.4, 2.14, sz_)], 0.03, segs=5, linhas="ferro"), 0.005)
    c.peca(g, c.cilindro((sx_ + 0.4, 2.04, sz_), 0.1, 0.17, "ferro", r_topo=0.05, segs=7, eixo="y"), 0.006)
    for per in ("tarde", "noite"):
        gg = c.grupo(f"lampada_{per}", pivo=(sx_ + 0.4, 2.0, sz_), periodo=per)
        c.peca(gg, c.esfera((sx_ + 0.4, 2.0, sz_), 0.075, "luz_am", segs=7, aneis=5), 0, luz=True)
        c.peca(gg, c.cilindro((sx_ + 0.4, 0.01, sz_ + 0.1), 0.006, 0.9, "luz_am", segs=14), 0, luz=True) if False else None
        c.piscar(gg, ligado_menos([(40, 44), (48, 54), (58, 60), (170, 176), (180, 184)]))
        gh = c.grupo(f"halo_{per}", pivo=(sx_ + 0.4, 0.2, sz_), periodo=per)
        pool = c.cilindro((sx_ + 0.4, 0.102, sz_), 0.004, 0.55, "luz_am", segs=14)
        c.mover(pool, escala=(1.2, 1, 0.55), pivo=(sx_ + 0.4, 0, sz_))
        c.peca(gh, pool, 0, luz=True)
        cone = c.poligonos([[(sx_ + 0.4, 1.98, ZP + 0.02), (sx_ - 0.5, 0.2, ZP + 0.02), (sx_ + 1.3, 0.2, ZP + 0.02)]], "luz_am")
        c.peca(gh, cone, 0, luz=True)
        c.piscar(gh, ligado_menos([(40, 44), (48, 54), (58, 60), (170, 176), (180, 184)]))
    for k in range(2):
        gg = c.grupo(f"mariposa{k}", pivo=(sx_ + 0.4, 1.95, sz_ + 0.1), periodo="noite")
        c.peca(gg, c.esfera((sx_ + 0.4, 1.95, sz_ + 0.1), 0.02, "branco", segs=5, aneis=3, escala=(1.6, 0.5, 1)), 0, luz=True)
        xs, ys = [], []
        for q in range(0, LOOP + 1, 6):
            t = q / LOOP * 2 * math.pi * (2 + k)
            xs.append((q, 0.16 * math.cos(t + k))); ys.append((q, 0.12 * math.sin(t * 1.5)))
        c.chaves_multi(gg, {("pos", "x"): xs, ("pos", "y"): ys}, interp="LINEAR")

    # ================================================== lixeiras com tampa saltitante e rato
    g = "lixo"
    c.grupo(g)
    for k, lx in enumerate((1.35, 1.82)):
        lz = -1.15 + 0.05 * k
        c.peca(g, c.cilindro((lx, 0.1, lz), 0.42, 0.17, "lixeira", r_topo=0.2, segs=8), 0.008)
        for a in (-0.1, 0.0, 0.1):
            c.peca(g, c.tinta([(lx + a, 0.15, lz + 0.185), (lx + a * 1.1, 0.48, lz + 0.205)], 0.014, afasta=0.0), 0)
    c.peca(g, c.caixa((2.12, 0.0, 0.0), (0.001, 0.001, 0.001), "preto"), 0) if False else None
    gg = c.grupo("lixeira_tampa", pivo=(1.35, 0.52, -1.15))
    c.peca(gg, c.cilindro((1.35, 0.52, -1.15), 0.04, 0.2, "lixeira", segs=8), 0.006)
    c.peca(gg, c.esfera((1.35, 0.57, -1.15), 0.035, "ferro", segs=5, aneis=3), 0.003)
    c.chaves_multi(gg, {("pos", "y"): [(0, 0), (100, 0), (106, 0.28), (112, 0.0), (116, 0.1), (120, 0.0), (LOOP, 0)],
                        ("rot", "z"): [(0, 0), (100, 0), (106, 40), (112, 0), (116, -15), (120, 0), (LOOP, 0)]}, interp="LINEAR")
    gg = c.grupo("rato", pivo=(1.35, 0.5, -1.0))
    rt = [c.esfera((1.35, 0.55, -1.0), 0.06, "rato", segs=7, aneis=5, escala=(1.3, 0.9, 0.9)),
          c.esfera((1.43, 0.58, -1.0), 0.04, "rato", segs=6, aneis=4),
          c.esfera((1.4, 0.64, -0.97), 0.022, "rosa", segs=5, aneis=3), c.esfera((1.4, 0.64, -1.03), 0.022, "rosa", segs=5, aneis=3),
          c.tubo([(1.29, 0.54, -1.0), (1.2, 0.5, -1.0), (1.15, 0.56, -1.0)], 0.008, segs=4, linhas="rosa")]
    c.peca(gg, c.juntar_obs(rt), 0.004)
    c.peca(gg, c.esfera((1.465, 0.595, -1.0), 0.008, "preto", segs=4, aneis=3), 0)
    c.chaves_multi(gg, {("pos", "y"): [(0, -0.3), (104, -0.3), (110, 0.0), (130, 0.0), (140, -0.3), (LOOP, -0.3)],
                        ("pos", "x"): [(0, 0), (110, 0), (140, 0.1), (LOOP, 0.1)],
                        ("vis", "xyz"): [(0, 0), (104, 1), (140, 1), (141, 0), (LOOP, 0)]}, interp="LINEAR")
    # caçamba
    c.peca(g, c.caixa((2.95, 0.4, -1.1), (1.0, 0.7, 0.55), "lixeira", chanfro=0.02), 0.01, plano=True)
    c.peca(g, c.caixa((2.95, 0.78, -1.1), (1.06, 0.05, 0.6), "ferro"), 0.007)
    c.peca(g, c.juntar_obs([c.cilindro((x, 0.0, -0.8), 0.1, 0.05, "preto", segs=6, eixo="y") for x in (2.5, 3.4)]), 0)
    c.ancora("chao_d", (2.9, 0.0, 0.7), 0.85)
    c.ancora("mesa", (2.95, 0.83, -1.1), 0.4)
    # caixotes à esquerda (chão)
    c.peca(g, c.caixa((-2.2, 0.2, -0.5), (0.45, 0.4, 0.4), "madeira", chanfro=0.015), 0.01, plano=True)
    c.peca(g, c.caixa((-1.9, 0.14, -0.15), (0.3, 0.28, 0.3), "madeira", rot=(0, 20, 0)), 0.008, plano=True)
    c.peca(g, c.tinta([(-2.42, 0.2, -0.299), (-1.98, 0.2, -0.299)], 0.012, normal=(0, 0, 1)), 0)
    c.ancora("chao_e", (-2.9, 0.0, 0.9), 0.85)


    # hidrante e cone de trânsito
    hx_, hz_ = -2.5, 0.0
    c.peca("lixo", c.cilindro((hx_, 0.0, hz_), 0.34, 0.09, "neon_v", segs=8, r_topo=0.07), 0.008)
    c.peca("lixo", c.cilindro((hx_, 0.3, hz_), 0.06, 0.1, "neon_v", segs=8, r_topo=0.02), 0.006)
    c.peca("lixo", c.cilindro((hx_ - 0.07, 0.2, hz_), 0.14, 0.04, "metal", segs=6, eixo="x"), 0.004)
    c.peca("lixo", c.cilindro((hx_ + 0.0, 0.2, hz_ + 0.07), 0.1, 0.035, "metal", segs=6, eixo="z"), 0.004)
    c.peca("lixo", c.cilindro((2.35, 0.0, 0.9), 0.4, 0.12, "cartaz2", segs=8, r_topo=0.02), 0.008)
    c.peca("lixo", c.cilindro((2.35, 0.17, 0.9), 0.04, 0.08, "branco", segs=8, r_topo=0.07), 0.0)
    c.peca("lixo", c.caixa((2.35, 0.01, 0.9), (0.3, 0.02, 0.3), "cartaz2"), 0.004)

    # ================================================== bueiro com vapor, jornal ao vento, neblina
    c.peca("chao", c.cilindro((1.2, 0.0, 0.0), 0.01, 0.18, "ferro", segs=10), 0.0)
    for k in range(3):
        c.peca("chao", c.tinta([(1.05, 0.012, -0.05 + k * 0.05), (1.35, 0.012, -0.05 + k * 0.05)], 0.012, normal=(0, 1, 0),
                               linha="preto", afasta=0.0), 0)
    for k in range(3):
        g_ = subir(c, f"vapor_bueiro{k}", (1.2, 0.1, 0.0), "branco", 0.15, 1.0, off=k * 80, sway=0.14, luz=False, segs=7, achatar=0.8, contorno=0.0)
    gg = c.grupo("jornal", pivo=(-2.0, 0.05, 1.5))
    c.peca(gg, c.caixa((-2.0, 0.05, 1.5), (0.3, 0.012, 0.22), "branco"), 0.004)
    c.peca(gg, c.tinta([(-2.12, 0.062, 1.5), (-1.88, 0.062, 1.5)], 0.03, normal=(0, 1, 0), afasta=0.0), 0)
    c.chaves_multi(gg, {("pos", "x"): [(0, 0), (40, 0), (100, 4.2), (LOOP, 4.2)], ("pos", "y"): [(0, 0), (40, 0), (55, 0.5), (70, 0.15),
                                                                                                  (85, 0.7), (100, 0.35), (LOOP, 0.35)],
                        ("rot", "y"): [(0, 0), (40, 0), (100, 720), (LOOP, 720)], ("rot", "z"): [(0, 0), (40, 0), (100, 300), (LOOP, 300)],
                        ("vis", "xyz"): [(0, 0), (40, 1), (99, 1), (101, 0), (LOOP, 0)]}, interp="LINEAR")
    for k, (x, z, esc, fase) in enumerate([(-1.0, -0.9, 1.0, 0.0), (1.5, -0.7, 1.2, 0.5)]):
        gg = c.grupo(f"neblina{k}", pivo=(x, 0.1, z))
        bl = [c.esfera((x + dx, 0.12 + dy, z), r, "nevoa", segs=7, aneis=4, escala=(2.0, 0.4, 1.0))
              for dx, dy, r in ((0, 0, 0.5), (0.7, 0.02, 0.4), (-0.7, 0.0, 0.4))]
        c.peca(gg, c.juntar_obs(bl), 0)
        c.oscilar(gg, "pos", "x", 0.6, ciclos=1, fase=fase)

    # ================================================== fio, corvo
    c.peca("poste", c.tubo([(-4.0, 2.6, -1.2), (-2.0, 2.48, -1.2), (0.0, 2.55, -1.2), (2.0, 2.46, -1.2), (4.0, 2.58, -1.2)], 0.01, segs=4,
                           linhas="preto"), 0.0)
    c.peca("poste", c.cilindro((-3.9, 0.0, -1.2), 2.7, 0.05, "madeira", segs=5), 0.008)
    c.peca("poste", c.caixa((-3.9, 2.55, -1.2), (0.6, 0.05, 0.05), "madeira"), 0.006)
    cx_, cy_, cz_ = 0.9, 2.52, -1.2
    gg = c.grupo("corvo", pivo=(cx_, cy_, cz_))
    cv = [c.esfera((cx_, cy_ + 0.1, cz_), 0.09, "corvo", segs=8, aneis=5, escala=(1.2, 1.0, 0.9)),
          c.esfera((cx_ + 0.1, cy_ + 0.18, cz_), 0.055, "corvo", segs=7, aneis=5),
          c.cilindro((cx_ + 0.15, cy_ + 0.18, cz_), 0.08, 0.02, "metal", r_topo=0.002, segs=5, eixo="x"),
          c.extrudar([(0, 0), (0.12, -0.08), (0.14, 0.02)], 0.025, "corvo", origem=(cx_ - 0.13, cy_ + 0.08, cz_), rot=(0, 0, 160))]
    c.peca(gg, c.juntar_obs(cv), 0.005)
    c.peca(gg, c.esfera((cx_ + 0.14, cy_ + 0.2, cz_ + 0.04), 0.01, "luz_am", segs=4, aneis=3), 0, luz=True)
    c.chaves_multi(gg, {("rot", "y"): [(0, 0), (50, 0), (60, 35), (90, 35), (100, 0), (170, 0), (180, -25), (200, -25), (210, 0), (LOOP, 0)],
                        ("pos", "y"): [(0, 0), (116, 0), (120, 0.04), (124, 0), (LOOP, 0)]})
    c.ancora("teto", (0.0, 2.75, ZP + 0.35), 3.4)

    # ================================================== chuva (2 camadas) e brilho de relâmpago (noite)
    chuva(c, "chuva", -4.2, 4.2, 3.2, -0.2, -0.9, 50, "chuva", inclina=0.1, comp=0.22, larg=0.006, passo_q=15, seed=2)
    chuva(c, "chuvaf", -4.2, 4.2, 3.2, -0.2, -1.3, 40, "chuva", inclina=0.1, comp=0.18, larg=0.005, passo_q=20, seed=9)


def main():
    a = args_padrao("lazer_pato_psicopato")
    c = CenaLeve("lazer_pato_psicopato", PALETA)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
