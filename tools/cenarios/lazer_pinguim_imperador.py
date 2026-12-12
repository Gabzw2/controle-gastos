#!/usr/bin/env python3
"""Lazer do Pinguim Imperador: SALÃO DO TRONO NO PALÁCIO DE GELO.

Trono de gelo azul com almofada roxa e encosto em arco com cristais, tapete vermelho com bordas douradas, colunas de
cristal, estandartes reais balançando, lustre de gelo com velas e cristais, coroa girando num pedestal (explosão de
brilho), cristais mágicos pulsando, braseiros de chama azul, guardas-pinguim de lança (um bate a lança no chão),
janelas em arco com céu por período, neve mágica caindo dentro do salão e brilhos no piso xadrez de gelo.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pinguim_imperador.py -o /tmp/cenarios/lazer_pinguim_imperador.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, plano, tons  # noqa: E402
from _pinguim_comum import PAL_PG, cristal, estrela4, neve, pico, pinguim_mini  # noqa: E402

PALETA = {
    "parede": tons("A5D9F0", 0.12, 0.26, 0.10),
    "lambri": tons("6FAEDB", 0.16, 0.30, 0.15),
    "piso": tons("DDF3FB", 0.10, 0.22, 0.0),
    "piso2": tons("A6D3EE", 0.12, 0.26, 0.10),
    "coluna": tons("C9EBF8", 0.12, 0.26, 0.20),
    "cristal": tons("5CC8F5", 0.16, 0.32, 0.45),
    "cristal_luz": plano("A8EBFF"),
    "ouro": tons("F2BE3A", 0.18, 0.34, 0.35),
    "trono": tons("6FBFEF", 0.16, 0.32, 0.40),
    "roxo": tons("7A4BC2", 0.20, 0.36, 0.25),
    "vermelho": tons("C83A4A", 0.20, 0.36, 0.22),
    "azul": tons("2F4FA8", 0.20, 0.36, 0.22),
    "neve": tons("F4F9FF", 0.10, 0.22, 0.0),
    "prata": tons("B9C6D6", 0.18, 0.34, 0.35),
    "madeira": tons("9A6440", 0.20, 0.36, 0.18),
    "ceu_dia": plano("8CD3F5"), "ceu_tarde": plano("F59A5B"), "ceu_noite": plano("1B2860"),
    "sol": plano("FFE07A"), "lua": plano("FFF6CF"), "nuvem": plano("FFFFFF"),
    "chama": plano("7FD8FF"), "vela": plano("FFD25A"), "rubi": plano("FF5A6A"),
}
PALETA.update(PAL_PG)

ZP = -1.60


def arco(a, y0, y1, n=8):
    pts = [(-a, y0), (a, y0), (a, y1)]
    for i in range(1, n):
        t = math.pi * i / n
        pts.append((a * math.cos(t), y1 + a * math.sin(t)))
    pts.append((-a, y1))
    return pts


def sala(c):
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.25, 0.3), (9.4, 0.5, 4.2), "piso"), 0, plano=True)
    # xadrez de gelo
    quads = []
    for i in range(-11, 11):
        for j in range(0, 10):
            if (i + j) % 2:
                continue
            x0, x1 = i * 0.4, i * 0.4 + 0.4
            z0, z1 = ZP + j * 0.4, ZP + j * 0.4 + 0.4
            quads.append([(x0, 0.003, z0), (x0, 0.003, z1), (x1, 0.003, z1), (x1, 0.003, z0)])
    c.peca("sala", c.poligonos(quads, "piso2"), 0)
    # parede do fundo (tijolos de gelo) + lambri + frisos dourados
    c.peca("sala", c.caixa((0, 1.9, ZP - 0.05), (9.4, 3.8, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.38, ZP + 0.015), (9.4, 0.76, 0.07), "lambri"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.78, ZP + 0.04), (9.4, 0.06, 0.08), "ouro", chanfro=0.012), 0.006)
    c.peca("sala", c.caixa((0, 2.62, ZP + 0.04), (9.4, 0.07, 0.08), "ouro", chanfro=0.012), 0.006)
    c.peca("sala", c.caixa((0, 0.06, ZP + 0.05), (9.4, 0.12, 0.09), "coluna", chanfro=0.012), 0.006)
    for k in range(9):  # tijolos
        y = 0.95 + k * 0.215
        if y > 2.55:
            break
        c.peca("sala", c.tinta([(-4.6, y, ZP + 0.002), (4.6, y, ZP + 0.002)], 0.010, linha="lambri"), 0)
        for i in range(-12, 13):
            x = i * 0.42 + (0.21 if k % 2 else 0)
            c.peca("sala", c.tinta([(x, y, ZP + 0.002), (x, y + 0.215, ZP + 0.002)], 0.010, linha="lambri"), 0)
    # losangos do lambri
    for i in range(-10, 11):
        x = i * 0.46
        c.peca("sala", c.tinta([(x - 0.12, 0.38, ZP + 0.052), (x, 0.58, ZP + 0.052), (x + 0.12, 0.38, ZP + 0.052),
                                (x, 0.18, ZP + 0.052)], 0.012, linha="parede", fechado=True), 0)
    # arcada de dentículos no friso
    for i in range(-14, 15):
        c.peca("sala", c.caixa((i * 0.33, 2.52, ZP + 0.07), (0.10, 0.10, 0.06), "coluna", chanfro=0.01), 0.004)
    # paredes laterais (fecham o salão no modo largo)
    for s in (-1, 1):
        c.peca("sala", c.caixa((s * 4.75, 1.9, 0.3), (0.1, 3.8, 4.2), "parede"), 0, plano=True)
        c.peca("sala", c.caixa((s * 4.68, 0.38, 0.3), (0.06, 0.76, 4.2), "lambri"), 0, plano=True)
    # janelas em arco (céu por período)
    for jx in (-2.55, 2.55):
        c.peca("sala", c.extrudar(arco(0.50, 0.95, 1.95, 8), 0.08, "ouro", plano="xy", origem=(jx, 0, ZP + 0.04),
                                  chanfro=0.0), 0.010, plano=True)
        c.peca("sala", c.caixa((jx, 0.90, ZP + 0.14), (1.28, 0.07, 0.2), "coluna", chanfro=0.012), 0.008)
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        for jx in (-2.55, 2.55):
            c.peca(g, c.extrudar(arco(0.44, 0.99, 1.95, 8), 0.02, ceu, plano="xy", origem=(jx, 0, ZP + 0.085)), 0, luz=True)
            # montanhas na janela
            c.peca(g, c.poligonos([[(jx - 0.44, 0.99, ZP + 0.1), (jx + 0.44, 0.99, ZP + 0.1), (jx + 0.44, 1.25, ZP + 0.1),
                                    (jx + 0.2, 1.5, ZP + 0.1), (jx + 0.0, 1.22, ZP + 0.1), (jx - 0.22, 1.42, ZP + 0.1),
                                    (jx - 0.44, 1.2, ZP + 0.1)]], "neve" if per != "noite" else "lambri"), 0, luz=True)
    # sol/lua nas janelas
    for jx, per, lin, cy, r in ((-2.55, "dia", "sol", 1.78, 0.12), (2.55, "dia", "sol", 1.78, 0.12), (-2.55, "tarde", "sol", 1.3, 0.2),
                                (2.55, "tarde", "sol", 1.3, 0.2), (-2.55, "noite", "lua", 1.75, 0.13), (2.55, "noite", "lua", 1.75, 0.13)):
        g = f"astro_{per}_{'e' if jx < 0 else 'd'}"
        c.grupo(g, pivo=(jx, cy, ZP + 0.11), periodo=per)
        c.peca(g, c.cilindro((jx, cy, ZP + 0.105), 0.01, r, lin, eixo="z", segs=14), 0, luz=True)
        c.oscilar(g, "esc", "xyz", 0.10, ciclos=2)


def trono(c):
    tz = -1.18
    c.grupo("trono")
    # degraus
    c.peca("trono", c.caixa((0, 0.05, tz + 0.05), (2.0, 0.10, 1.1), "coluna", chanfro=0.02), 0.010, plano=True)
    c.peca("trono", c.caixa((0, 0.13, tz - 0.02), (1.5, 0.08, 0.8), "ouro", chanfro=0.02), 0.008, plano=True)
    # tapete vermelho com bordas douradas
    c.peca("trono", c.caixa((0, 0.007, 0.65), (0.95, 0.014, 3.1), "vermelho"), 0, plano=True)
    for s in (-1, 1):
        c.peca("trono", c.caixa((s * 0.46, 0.012, 0.65), (0.04, 0.012, 3.1), "ouro"), 0)
    c.peca("trono", c.caixa((0, 0.17, tz + 0.40), (0.9, 0.012, 0.28), "vermelho"), 0)
    for k in range(7):
        c.peca("trono", c.tinta([(-0.42, 0.0, 0.1 + 0.42 * k), (0.42, 0.0, 0.1 + 0.42 * k)], 0.012, normal=(0, 1, 0),
                                linha="ouro", afasta=0.016), 0)
    # trono: assento, braços, encosto em arco, moldura dourada
    c.peca("trono", c.caixa((0, 0.30, tz - 0.05), (0.78, 0.26, 0.55), "trono", chanfro=0.03, seg=2), 0.010)
    for s in (-1, 1):
        c.peca("trono", c.caixa((s * 0.40, 0.44, tz - 0.04), (0.10, 0.30, 0.55), "trono", chanfro=0.03), 0.008)
        c.peca("trono", c.esfera((s * 0.40, 0.62, tz + 0.18), 0.055, "ouro", segs=8, aneis=5), 0.006)
    c.peca("trono", c.caixa((0, 0.46, tz - 0.01), (0.62, 0.10, 0.46), "roxo", chanfro=0.04, seg=2), 0.008)
    back = c.extrudar(arco(0.40, 0.3, 1.25, 10), 0.12, "trono", plano="xy", origem=(0, 0, tz - 0.34), chanfro=0.015)
    c.peca("trono", back, 0.010, plano=True)
    c.peca("trono", c.extrudar(arco(0.31, 0.42, 1.25, 10), 0.03, "roxo", plano="xy", origem=(0, 0, tz - 0.255)), 0.004,
           plano=True)
    c.peca("trono", c.toro((0, 1.25, tz - 0.27), 0.37, 0.022, "ouro", segs=14, segs_tubo=4, rot=(90, 0, 0)), 0.0)
    for k in range(4):
        c.peca("trono", cristal(c, -0.30 + 0.2 * k, 1.28 + 0.38 * math.sin(math.pi * (0.1 + 0.8 * k / 3)) - 0.02, tz - 0.34,
                                0.22 + 0.05 * (k % 2), 0.045, "cristal", segs=5), 0.006)
    c.peca("trono", c.cilindro((0, 1.0, tz - 0.255), 0.02, 0.07, "ouro", eixo="z", segs=10), 0.004)
    g = c.grupo("trono_gema", pivo=(0, 1.0, tz - 0.24))
    c.peca(g, c.cilindro((0, 1.0, tz - 0.243), 0.016, 0.042, "rubi", eixo="z", segs=8), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.25, ciclos=3)


def colunas(c):
    c.grupo("colunas")
    for x in (-3.55, -1.78, 1.78, 3.55):
        z = ZP + 0.25
        c.peca("colunas", c.cilindro((x, 0, z), 0.14, 0.24, "coluna", segs=10, r_topo=0.20), 0.008)
        c.peca("colunas", c.cilindro((x, 0.14, z), 2.28, 0.17, "coluna", segs=10, r_topo=0.15), 0.008)
        c.peca("colunas", c.cilindro((x, 2.42, z), 0.14, 0.19, "coluna", segs=10, r_topo=0.26), 0.008)
        c.peca("colunas", c.caixa((x, 2.58, z), (0.56, 0.08, 0.56), "ouro", chanfro=0.015), 0.006)
        for k in range(3):  # sulcos de tinta
            a = (-0.6 + 0.6 * k)
            c.peca("colunas", c.tinta([(x + 0.14 * math.sin(a), 0.3, z + 0.17 * math.cos(a)),
                                       (x + 0.13 * math.sin(a), 2.3, z + 0.16 * math.cos(a))], 0.012, normal=(0, 0, 1), linha="cristal"), 0)
        c.peca("colunas", c.esfera((x, 1.35, z + 0.18), 0.05, "ouro", segs=8, aneis=5), 0.004)


def lustre(c):
    lx, ly, lz = 0.0, 2.22, -0.55
    g = c.grupo("lustre", pivo=(lx, 3.4, lz))
    c.peca(g, c.cilindro((lx, ly, lz), 1.0, 0.012, "ouro", segs=5), 0)
    c.peca(g, c.toro((lx, ly, lz), 0.36, 0.028, "ouro", segs=16, segs_tubo=5), 0.006)
    c.peca(g, c.toro((lx, ly - 0.16, lz), 0.21, 0.02, "prata", segs=12, segs_tubo=4), 0.004)
    for k in range(6):
        a = 2 * math.pi * k / 6
        x, z = lx + 0.36 * math.cos(a), lz + 0.36 * math.sin(a)
        c.peca(g, c.cilindro((x, ly + 0.02, z), 0.10, 0.022, "neve", segs=6), 0.004)
        c.peca(g, cristal(c, x, ly - 0.25, z, 0.23, 0.026, "cristal", segs=5), 0.004)
    for k in range(5):
        a = 2 * math.pi * (k + 0.5) / 5
        c.peca(g, cristal(c, lx + 0.21 * math.cos(a), ly - 0.45, lz + 0.21 * math.sin(a), 0.18, 0.021, "cristal", segs=5), 0.004)
    c.peca(g, cristal(c, lx, ly - 0.5, lz, 0.3, 0.05, "cristal", segs=6), 0.006)
    c.oscilar_multi(g, [("rot", "z", 2.2, 1, 0.0), ("rot", "x", 1.5, 1, 0.25)])
    g2 = c.grupo("velas", pivo=(lx, ly + 0.12, lz), pai="lustre")
    for k in range(6):
        a = 2 * math.pi * k / 6
        x, z = lx + 0.36 * math.cos(a), lz + 0.36 * math.sin(a)
        c.peca(g2, c.cilindro((x, ly + 0.12, z), 0.06, 0.02, "vela", segs=5, r_topo=0.002), 0, luz=True)
    c.oscilar(g2, "esc", "y", 0.20, ciclos=6)
    # EVENTO: tilintar do lustre (brilho que passa pelos cristais) em 150-175
    g3 = c.grupo("lustre_brilho", pivo=(lx + 0.38, ly - 0.45, lz + 0.3), pai="lustre")
    estrela4(c, g3, lx + 0.38, ly - 0.42, lz + 0.3, 0.14, "cristal_luz")
    estrela4(c, g3, lx - 0.22, ly - 0.6, lz + 0.26, 0.11, "cristal_luz")
    c.chaves(g3, "esc", "xyz", [(0, 0.001), (150, 0.001), (156, 1.0), (162, 0.2), (166, 0.9), (174, 0.001), (LOOP, 0.001)])


def estandartes(c):
    for k, x in enumerate((-1.12, 1.12)):
        top = 2.55
        g = c.grupo(f"estandarte{k}", pivo=(x, top, ZP + 0.14))
        c.peca(g, c.cilindro((x - 0.24, top, ZP + 0.14), 0.48, 0.016, "ouro", eixo="x", segs=6), 0.005)
        for s in (-1, 1):
            c.peca(g, c.esfera((x + s * 0.24, top, ZP + 0.14), 0.03, "ouro", segs=6, aneis=4), 0.004)
        pano = [(-0.19, 0), (-0.19, -1.05), (0.0, -0.86), (0.19, -1.05), (0.19, 0)]
        c.peca(g, c.extrudar(pano, 0.03, "azul" if k else "vermelho", plano="xy", origem=(x, top - 0.02, ZP + 0.14)), 0.008,
               plano=True)
        c.peca(g, c.cilindro((x, top - 0.38, ZP + 0.16), 0.012, 0.09, "ouro", eixo="z", segs=12), 0.004)
        c.peca(g, c.cilindro((x, top - 0.38, ZP + 0.17), 0.012, 0.045, "cristal", eixo="z", segs=8), 0)
        for s in (-1, 1):
            c.peca(g, c.tinta([(x + s * 0.165, top - 0.05, ZP + 0.158), (x + s * 0.165, top - 0.98, ZP + 0.158)], 0.014, linha="ouro"), 0)
        c.oscilar_multi(g, [("rot", "z", 3.0 * (1 if k else -1), 1, k * 0.25), ("rot", "x", 2.0, 2, 0.1)])


def coroa_e_cristais(c):
    # pedestal da coroa (direita)
    px, pz = 1.32, -0.85
    c.grupo("pedestais")
    c.peca("pedestais", c.cilindro((px, 0, pz), 0.07, 0.19, "coluna", segs=10, r_topo=0.17), 0.008)
    c.peca("pedestais", c.cilindro((px, 0.07, pz), 0.38, 0.09, "coluna", segs=10, r_topo=0.075), 0.008)
    c.peca("pedestais", c.cilindro((px, 0.45, pz), 0.06, 0.17, "ouro", segs=10, r_topo=0.19), 0.008)
    c.peca("pedestais", c.cilindro((px, 0.51, pz), 0.03, 0.12, "roxo", segs=10), 0.004)
    # coroa (gira) + gemas
    g = c.grupo("coroa", pivo=(px, 0.54, pz))
    c.peca(g, c.cilindro((px, 0.54, pz), 0.07, 0.085, "ouro", segs=10, r_topo=0.10), 0.006)
    for k in range(5):
        a = 2 * math.pi * k / 5
        x, z = px + 0.092 * math.cos(a), pz + 0.092 * math.sin(a)
        c.peca(g, c.cilindro((x, 0.61, z), 0.075, 0.026, "ouro", segs=5, r_topo=0.003), 0.004)
        c.peca(g, c.esfera((x, 0.69, z), 0.016, "rubi", segs=5, aneis=3), 0, luz=True)
    c.peca(g, c.esfera((px, 0.585, pz + 0.10), 0.018, "cristal_luz", segs=6, aneis=4), 0, luz=True)
    # evento: sobe, gira rápido e brilha em 90-140
    c.chaves_multi(g, {("rot", "y"): [(0, 0), (90, 120), (115, 480), (140, 600), (LOOP, 720)],
                       ("pos", "y"): [(0, 0.0), (86, 0.0), (104, 0.14), (128, 0.14), (142, 0.0), (LOOP, 0.0)]}, interp="BEZIER")
    # aro de luz sob a coroa (pulsa)
    g = c.grupo("coroa_aro", pivo=(px, 0.52, pz))
    c.peca(g, c.toro((px, 0.52, pz), 0.19, 0.012, "cristal_luz", segs=18, segs_tubo=4), 0, luz=True)
    c.chaves(g, "esc", "xyz", [(0, 0.9), (60, 1.05), (90, 0.9), (110, 1.5), (135, 1.0), (180, 1.05), (LOOP, 0.9)])
    # brilhos da coroa
    for k, (dx, dy, ini) in enumerate(((0.16, 0.74, 96), (-0.14, 0.82, 106), (0.02, 0.92, 116))):
        g = c.grupo(f"brilho_coroa{k}", pivo=(px + dx, dy, pz + 0.12))
        estrela4(c, g, px + dx, dy, pz + 0.12, 0.10 - 0.015 * k, "cristal_luz")
        c.chaves(g, "esc", "xyz", [(0, 0.001), (ini, 0.001), (ini + 6, 1.0), (ini + 16, 0.001), (LOOP, 0.001)])
    # cristais mágicos (esquerda): pulsam
    qx, qz = -1.32, -0.85
    c.peca("pedestais", c.cilindro((qx, 0, qz), 0.07, 0.19, "coluna", segs=10, r_topo=0.17), 0.008)
    c.peca("pedestais", c.cilindro((qx, 0.07, qz), 0.38, 0.09, "coluna", segs=10, r_topo=0.075), 0.008)
    c.peca("pedestais", c.cilindro((qx, 0.45, qz), 0.06, 0.17, "ouro", segs=10, r_topo=0.19), 0.008)
    g = c.grupo("cristais_magicos", pivo=(qx, 0.51, qz))
    for k, (dx, dz, h, rot) in enumerate(((0, 0, 0.42, (0, 0, 0)), (-0.09, 0.03, 0.28, (0, 0, 22)), (0.09, 0.02, 0.30, (0, 0, -20)),
                                           (0.0, 0.09, 0.2, (-24, 0, 0)))):
        c.peca(g, cristal(c, qx + dx, 0.51, qz + dz, h, 0.045, "cristal_luz", rot=rot, segs=5, linha_ponta="cristal_luz"), 0.006, luz=True)
    c.chaves(g, "esc", "xyz", [(0, 1.0), (40, 1.07), (80, 1.0), (120, 1.07), (160, 1.0), (200, 1.07), (LOOP, 1.0)])
    for k, (dx, dy, ini) in enumerate(((0.12, 0.62, 20), (-0.1, 0.84, 140))):
        g = c.grupo(f"brilho_cristal{k}", pivo=(qx + dx, dy, qz + 0.14))
        estrela4(c, g, qx + dx, dy, qz + 0.14, 0.10, "cristal_luz")
        c.chaves(g, "esc", "xyz", [(0, 0.001), (ini, 0.001), (ini + 8, 1.0), (ini + 18, 0.001), (LOOP, 0.001)])


def braseiros(c):
    for k, x in enumerate((-2.1, 2.1)):
        z = -1.1
        c.peca("pedestais", c.cilindro((x, 0, z), 0.4, 0.03, "ouro", segs=6, r_topo=0.045), 0.006)
        c.peca("pedestais", c.cilindro((x, 0.0, z), 0.04, 0.12, "ouro", segs=8, r_topo=0.10), 0.006)
        c.peca("pedestais", c.cilindro((x, 0.38, z), 0.12, 0.13, "ouro", segs=10, r_topo=0.20), 0.008)
        g = c.grupo(f"chama{k}", pivo=(x, 0.5, z))
        for dx, h in ((0, 0.28), (-0.07, 0.18), (0.07, 0.2)):
            c.peca(g, c.cilindro((x + dx, 0.48, z), h, 0.075 - abs(dx) * 0.4, "chama", segs=6, r_topo=0.004), 0, luz=True)
        c.chaves(g, "esc", "xyz", [(0, 1.0), (8, 1.12), (16, 0.95), (24, 1.1), (32, 1.0), (LOOP, 1.0)] if False else
                 [(i, 1.0 + 0.10 * math.sin(i * 0.8 + k)) for i in range(0, LOOP + 1, 6)])


def guardas(c):
    for k, x in enumerate((-0.98, 0.98)):
        z = -0.98
        g = c.grupo(f"guarda{k}", pivo=(x, 0, z))
        c.peca(g, c.juntar_obs(pinguim_mini(c, x, z, 0.0, 1.55)), 0.010)
        # elmo dourado + plumas
        c.peca(g, c.cilindro((x, 0.42, z), 0.07, 0.12, "ouro", segs=8, r_topo=0.07), 0.006)
        c.peca(g, c.cilindro((x, 0.49, z), 0.08, 0.025, "vermelho", segs=5, r_topo=0.004), 0.004)
        for s in (-1, 1):
            c.peca(g, c.esfera((x + s * 0.17, 0.30, z + 0.02), 0.05, "pg_corpo", segs=6, aneis=4, escala=(0.5, 1.6, 0.9)), 0.005)
        c.oscilar(g, "rot", "z", 2.0, ciclos=2, fase=k * 0.5)
        # lança (a da esquerda bate no chão duas vezes: eventos)
        sx = x + (0.25 if k else -0.25)
        gl = c.grupo(f"lanca{k}", pivo=(sx, 0.0, z + 0.06))
        c.peca(gl, c.cilindro((sx, 0.0, z + 0.06), 1.3, 0.014, "madeira", segs=5), 0.004)
        c.peca(gl, c.cilindro((sx, 1.3, z + 0.06), 0.16, 0.035, "prata", segs=5, r_topo=0.003), 0.005)
        c.peca(gl, c.cilindro((sx, 1.08, z + 0.06), 0.04, 0.03, "vermelho", segs=6, r_topo=0.016), 0.003)
        if k == 0:
            c.chaves(gl, "pos", "y", [(0, 0), (50, 0), (58, 0.10), (64, 0.0), (68, 0.0), (74, 0.08), (80, 0.0), (LOOP, 0)])
        else:
            c.chaves(gl, "pos", "y", [(0, 0), (170, 0), (178, 0.10), (184, 0.0), (188, 0.0), (194, 0.08), (200, 0.0), (LOOP, 0)])


def brilhos_piso(c):
    rng = random.Random(5)
    for k in range(4):
        g = c.grupo(f"piso_brilho{k}", pivo=(0, 0.02, 0))
        for _ in range(4):
            x, z = rng.uniform(-3.4, 3.4), rng.uniform(-1.4, 1.8)
            if abs(x) < 0.7 and -0.7 < z < 0.9:
                x += 1.6
            estrela4(c, g, x, 0.02, z, 0.08, "cristal_luz")
        # estrelas são verticais; ficam deitadas? mantidas de frente para a câmera
        c.chaves(g, "esc", "xyz", [(0, 0.001), (k * 55 + 10, 0.001), (k * 55 + 18, 1.0), (k * 55 + 30, 0.001), (LOOP, 0.001)])


def extras(c):
    # estalactites no friso
    for i in range(-13, 14):
        if abs(i) < 2 and False:
            continue
        c.peca("sala", pico(c, i * 0.34 + 0.07 * ((i * 5) % 3), 2.5, ZP + 0.12, 0.10 + 0.07 * ((i * 7) % 4) / 3, 0.022, "coluna", segs=4), 0.0)
    # aglomerados de cristal no chão (pulsam)
    g = c.grupo("cristais_chao", pivo=(0, 0, -1.0))
    for sx in (-1, 1):
        for k, (dx, dz, h, rot) in enumerate(((0, 0, 0.7, (0, 0, 0)), (0.18, 0.1, 0.45, (0, 0, -22)), (-0.2, 0.06, 0.5, (0, 0, 24)),
                                              (0.05, 0.2, 0.3, (-25, 0, 0)))):
            c.peca(g, cristal(c, sx * 3.25 + dx, 0.0, -1.05 + dz, h, 0.07, "cristal_luz", rot=rot, segs=5,
                              linha_ponta="cristal_luz"), 0.006, luz=True)
    c.chaves(g, "esc", "xyz", [(0, 1.0), (60, 1.05), (120, 1.0), (180, 1.05), (LOOP, 1.0)])
    # arauto: pinguim de capa que cruza o salão lendo um pergaminho (EVENTO)
    z = -0.78
    g = c.grupo("arauto", pivo=(-5.2, 0, z))
    c.peca(g, c.juntar_obs(pinguim_mini(c, -5.2, z, 0.0, 1.3)), 0.008)
    c.peca(g, c.caixa((-5.2, 0.20, z - 0.1), (0.2, 0.3, 0.02), "vermelho"), 0.004)
    c.peca(g, c.cilindro((-5.2, 0.43, z), 0.05, 0.1, "azul", segs=7, r_topo=0.07), 0.005)
    c.peca(g, c.cilindro((-5.12, 0.18, z + 0.15), 0.12, 0.018, "neve", segs=6, eixo="x"), 0.004)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (20, 0), (100, 10.4), (101, 10.4), (103, 0), (LOOP, 0)],
                       ("pos", "y"): [(q, 0.025 * abs(math.sin(q * 0.5))) if 20 <= q <= 100 else (q, 0.0) for q in range(0, LOOP + 1, 3)],
                       ("esc", "xyz"): [(0, 1), (100, 1), (101, 0.001), (103, 0.001), (104, 1), (LOOP, 1)]}, interp="LINEAR")


def construir(c: Cena):
    sala(c)
    extras(c)
    trono(c)
    colunas(c)
    lustre(c)
    estandartes(c)
    coroa_e_cristais(c)
    braseiros(c)
    guardas(c)
    brilhos_piso(c)
    neve(c, "neve_salao1", -3.6, 3.6, -1.4, -0.3, 3.3, 45, 0.016, 11, periodo_q=120, deriva=0.15)
    neve(c, "neve_salao2", -2.6, 2.6, 0.9, 2.0, 3.3, 22, 0.02, 12, periodo_q=80, deriva=0.1)
    c.ancora("parede", (-2.55, 1.5, ZP + 0.14), 0.55)
    c.ancora("teto", (0.0, 2.80, ZP + 0.3), 3.4)
    c.ancora("chao_e", (-1.65, 0.0, -0.25), 0.85)
    c.ancora("chao_d", (1.75, 0.0, 0.15), 0.85)
    c.ancora("mesa", (1.32, 0.45 + 0.06, -0.85), 0.45)
    c.ancora("porta", (0.0, 1.40, -1.5), 0.45)


def main():
    a = args_padrao("lazer_pinguim_imperador")
    c = Cena("lazer_pinguim_imperador", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
