"""Tema DRAGAO COSMICO: observatorio astral, nebulosas, planetas.  Trabalho = observatorio; Lazer = plataforma flutuante entre planetas;
Casa = alcova com janelao para a nebulosa; Comer = mesa celeste com frutas luminosas."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster
from mundo import YH

NOME = "Dragão Cósmico"
PAL = dict(pedra="#2a2060", pedra_claro="#5a4aa0", piso="#2c2268", madeira="#3a2a6a", metal="#8a8ac8", ouro="#ffd878",
           luz="#cfa8ff", luz2="#7fe8ff", tecido="#5a2a9a", neblina="#140c38", folha="#6a4aff")
ROXO = "#a08aff"; CIANO = "#7fe8ff"


def _espaco(c, planeta=True, lua=True, nebs=None, seed=2):
    ceus.degrade(c, [(0, "#05021a"), (150, "#120a3a"), (290, "#241660"), (448, "#1a1050")])
    ceus.nebulosa(c, nebs or ["#6a2aaa", "#2a6ad0", "#d04aa0"], 20, 400, seed=seed, forca=0.5, brilho=0.1)
    ceus.estrelas(c, 260, 400, ("#dfe8ff", "#ffe8ff", "#ffffff"), grandes=6, seed=seed)
    if planeta:
        ceus.astro(c, 360, 210, 70, "#d86aa0", bandas=((-0.5, 0.22, "#8a3a8a", 0.35), (0.1, 0.2, "#ffc0d0", 0.2), (0.55, 0.2, "#6a2a7a", 0.4)),
                   anel=("#e8c0ff", 1.9, 0.38, 4), brilho=0.3, seed=2)
    if lua:
        ceus.astro(c, 90, 120, 24, "#a8d8ff", brilho=0.5, seed=3)
        ceus.astro(c, 160, 300, 12, "#ffd89a", brilho=0.4, seed=4)


def _frente_cosmica(c, seed=3):
    rng = np.random.default_rng(seed)
    for x, y, r in ((40, 400, 46), (1230, 380, 56), (260, 440, 24)):
        asteroide(c, x, y, r, r * 0.7, "#3a2a6a", seed=int(x))
    for x in (90, 1180):
        crystal(c.L, x, 460, 120, "#a08aff", glow=0.8, tilt=0.1 if x < 600 else -0.1)
    for _ in range(40):
        x = rng.uniform(0, 1280); y = rng.uniform(30, 440)
        c.L.glow(x, y, rng.uniform(2, 7), hx("#cfa8ff" if rng.random() < 0.6 else "#7fe8ff"), rng.uniform(0.12, 0.34))


# ------------------------------------------------------------------------------------------------ TRABALHO
def t_longe(c):
    _espaco(c, True, True, seed=3)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2a2068", "#1a1448", seed=5, ruido=1.2)
    # constelacoes pintadas
    constelacao(c, [(80, 70), (120, 100), (170, 84), (210, 120), (258, 100)], "#cfe0ff")
    constelacao(c, [(560, 60), (610, 96), (660, 70), (700, 110)], "#ffe8c0")
    astrolabio_parede(c, 92, 190, 56)
    astrolabio_parede(c, 690, 200, 46)
    # grande abertura da cupula (ve a nebulosa)
    arq.arco(c, 384, 330, 210, 300, cor="#5a4aa0", espessura=18)
    for x in (30, 214, 554, 738):
        arq.pilastra(c, x - 6, 0, 345, 12, cor="#4a3a90")
    arq.tocha_parede(c, 200, 230, "#7fe8ff", 0.45, 36, ouro="#8a8ac8")
    arq.tocha_parede(c, 570, 230, "#7fe8ff", 0.45, 36, ouro="#8a8ac8")
    arq.rodape(c, 322, 345, "#3a2a7a")
    arq.teto_escuro(c, 70, 0.5)
    for x in (110, 660):
        lanterna_papel(c, x, 88, 9, "#a08aff", fio=88, forca=0.35)


def t_chao(c):
    chaos.lajes(c, "#34288a", tile=92, seed=4, haze=("#140c38", 0.5, 60))
    chaos.tapete(c, cor="#2a1a7a", borda="#ffd878", faixa="#a08aff", losango=("#ffd878", "#3a2a9a"), franjas="#cfa8ff", brilho="#7fe8ff")
    chaos.aneis_runicos(c, (240, 512, 800), cor="#7fe8ff", cor2="#ffd878")


def t_meio(c):
    L = c.L
    telescopio(c, 120, GY, -52, 96, cor="#6a6ab0", ouro="#d8aa44")
    esfera_armilar(c, 260, GY, r=24, aneis="#d8aa44", nucleo="#7fe8ff", haste="#c89a3a")
    ty = mesa(c, 430, GY, w=170, h=38, tampo="#4a3a8a", perna="#2a1a6a")
    L.paint(poly([(366, ty - 3), (494, ty - 3), (506, ty + 10), (354, ty + 10)]), hx("#cfc0ff"), ld=(-0.2, -1), tones=3, grain=0.25, seed=9)
    for (px, py) in ((380, ty + 1), (410, ty - 1), (452, ty + 2), (484, ty)):
        L.fill(rect(int(px), int(py), int(px), int(py)), hx("#4a3a8a"))
    L.fill(line([(380, ty + 1), (410, ty - 1), (452, ty + 2), (484, ty)], 1), hx("#7a6ac0"))
    orbe(c, 430, ty - 14, 10, "#7fe8ff")
    planetario(c, 600, GY, 46)
    livro_aberto(c, 760, GY - 36, 40, luz="#cfa8ff")
    pedestal(c, 760, GY, 36, 26, cor="#4a3a90")
    obelisco(c, 880, GY, 110, 24)
    cristal_flutuante(c, 960, GY - 70, 34)
    pilha_livros(c, 190, GY, 4, 28, seed=4)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_cosmica(c, 11)


# ------------------------------------------------------------------------------------------------ LAZER
def l_longe(c):
    _espaco(c, True, True, seed=7)


def l_fundo(c):
    L = c.L
    ceus.nebulosa(c, ["#6a2aaa", "#2a8ad0"], 40, 280, seed=9, forca=0.35, escala=90)
    ceus.astro(c, 120, 90, 34, "#ffb86a", bandas=((-0.3, 0.2, "#d8702a", 0.4), (0.3, 0.18, "#ffe0a0", 0.25)), brilho=0.3, seed=5)
    ceus.astro(c, 600, 130, 50, "#5ad0ff", bandas=((0.0, 0.3, "#2a7ac0", 0.35),), anel=("#cfe8ff", 1.7, 0.3, 3), brilho=0.3, seed=6)
    ceus.ilhas(c, [(300, 180, 70), (500, 260, 50), (60, 250, 40), (700, 280, 36)], cor="#4a3a8a", topo="#6a4aff", luz=(0.8, -0.5))
    for (x, y, r) in ((200, 110, 12), (430, 60, 9), (660, 220, 14), (360, 290, 10)):
        asteroide(c, x, y, r, r * 0.7, "#5a4a8a", seed=x)
    for x, h in ((120, 56), (330, 80), (560, 66), (700, 50)):
        crystal(L, x, 345, h, "#a08aff" if x % 2 else "#7fe8ff", glow=0.6)


def l_chao(c):
    chaos.lajes(c, "#2e2478", tile=100, seed=6, haze=("#140c38", 0.4, 60))
    for k in range(14):
        x = 40 + k * 70
        c.L.fill(rect(x, 394, x + 3, 394), hx("#7fe8ff"))
    chaos.aneis_runicos(c, (250, 790), cor="#a08aff", cor2="#7fe8ff", rx=76, ry=16, y=392)


def l_meio(c):
    L = c.L
    left = poly([(0, 150), (40, 160), (74, 210), (104, 270), (130, 330), (150, 372), (0, 372)])
    L.paint(left, hx("#4a3a8a"), ld=(0.8, -0.5), tones=5, grain=0.4, seed=3)
    right = poly([(1024, 120), (988, 134), (950, 190), (924, 250), (900, 310), (886, 372), (1024, 372)])
    L.paint(right, hx("#4a3a8a"), ld=(-0.5, -0.8), tones=5, grain=0.4, seed=4)
    crystal(L, 40, 200, 70, "#a08aff", glow=0.8, tilt=0.1); crystal(L, 990, 180, 60, "#7fe8ff", glow=0.8, tilt=-0.1)
    arvore_cristal(c, 300, GY + 4, 140)
    obelisco(c, 560, GY, 120)
    arvore_cristal(c, 760, GY + 4, 120, cor="#7fe8ff")
    plataforma_cosmica(c, 430, GY + 10, 90)
    cristal_flutuante(c, 430, GY - 48, 30, "#7fe8ff")
    for x, y, r in ((660, GY + 8, 16), (850, GY + 6, 12)):
        asteroide(c, x, y, r, r * 0.6, "#4a3a7a")
    cometa(c, 660, 160, 80, "#9fe8ff", -0.4)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_cosmica(c, 12)


# ------------------------------------------------------------------------------------------------ CASA
def c_longe(c):
    _espaco(c, True, False, nebs=["#d04aa0", "#6a2aaa", "#2a6ad0"], seed=11)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2e2470", "#1c1450", seed=8, ruido=1.0)
    arq.janela(c, 230, 60, 300, 280, "arco", cor="#5a4aa0")
    arq.janela(c, 60, 90, 250, 60, "redonda", cor="#5a4aa0")
    constelacao(c, [(620, 80), (670, 60), (720, 96), (700, 140)], "#cfe0ff")
    arq.pilastra(c, 190, 0, 345, 14, cor="#4a3a90"); arq.pilastra(c, 530, 0, 345, 14, cor="#4a3a90")
    arq.tocha_parede(c, 600, 200, "#cfa8ff", 0.45, 36, ouro="#8a8ac8")
    arq.tocha_parede(c, 30, 240, "#cfa8ff", 0.45, 36, ouro="#8a8ac8")
    arq.rodape(c, 322, 345, "#3a2a7a")
    arq.teto_escuro(c, 70, 0.5)
    for x in (300, 460):
        lanterna_papel(c, x, 60, 10, "#cfa8ff", fio=60, forca=0.35)


def c_chao(c):
    chaos.lajes(c, "#34288a", tile=92, seed=7, haze=("#140c38", 0.5, 60))
    c.L.paint(ell(512, 398, 210, 32), hx("#5a2a9a"), ld=(0, -1), tones=4, grain=0.4, seed=5)
    rng = np.random.default_rng(3)
    for _ in range(40):
        x = 512 + rng.uniform(-190, 190); y = 398 + rng.uniform(-28, 28)
        if ((x - 512) / 200) ** 2 + ((y - 398) / 30) ** 2 < 1:
            c.L.fill(rect(int(x), int(y), int(x), int(y)), hx("#ffe8a0"))
    c.L.glow(512, 398, 200, hx("#a08aff"), 0.1, ry=36)


def c_meio(c):
    L = c.L
    cama(c, 260, GY + 4, 170, estrutura="#4a3a90", colcha="#5a2a9a", travesseiro="#e8d8ff", altura=40, dossel=True)
    L.glow(260, GY - 40, 100, hx("#a08aff"), 0.15)
    pedestal(c, 120, GY, 50, 24, cor="#4a3a90")
    orbe(c, 120, GY - 64, 9, "#7fe8ff")
    book_rows(L, 880, 250, 950, 372, 4, np.random.default_rng(5), shelf="#3a2a6a")
    planetario(c, 660, GY, 40)
    cristal_flutuante(c, 800, GY - 80, 34, "#cfa8ff")
    bau(c, 520, GY + 2, 40, 26, cor="#4a3a90", metal="#ffd878")
    candelabro_gelo(c, 990, GY + 2, 70, "#d8aa44", "#cfa8ff")
    cristais_gelo(c, 40, GY + 2, 1.0, 2, "#a08aff")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_cosmica(c, 13)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c):
    _espaco(c, True, True, nebs=["#2a6ad0", "#6a2aaa", "#d04aa0"], seed=15)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2a2068", "#1a1448", seed=12, ruido=1.1)
    for k in range(2):
        arq.janela(c, 70 + k * 540, 50, 290, 70, "arco", cor="#5a4aa0")
    constelacao(c, [(300, 80), (350, 110), (400, 70), (450, 105), (500, 80)], "#ffe8c0")
    astrolabio_parede(c, 384, 200, 50)
    for x in (24, 230, 540, 740):
        arq.pilastra(c, x - 6, 0, 345, 12, cor="#4a3a90")
    for x in (180, 580):
        arq.tocha_parede(c, x, 190, "#7fe8ff", 0.45, 36, ouro="#8a8ac8")
    lustre(c, 270, 36, 30, "#d8aa44", "#cfa8ff", 5, corrente_alt=36, forca=0.28)
    lustre(c, 500, 36, 30, "#d8aa44", "#cfa8ff", 5, corrente_alt=36, forca=0.28)
    arq.rodape(c, 322, 345, "#3a2a7a")
    arq.teto_escuro(c, 70, 0.5)


def m_chao(c):
    chaos.lajes(c, "#34288a", tile=92, seed=9, haze=("#140c38", 0.5, 60))
    chaos.tapete(c, y0=346, y1=420, x0=210, x1=830, cor="#2a1a7a", borda="#ffd878", faixa="#a08aff", losango=("#ffd878", "#3a2a9a"), brilho="#7fe8ff")


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 4, w=300, h=40, tampo="#4a3a8a", perna="#2a1a6a", toalha="#3a1a8a")
    cores = ["#ff7ad0", "#7fe8ff", "#ffd878", "#a08aff", "#7affb0"]
    for i, x in enumerate((420, 470, 560, 610)):
        prato(c, x, ty + 1, 18, cores[i % 5], "#e8d8ff")
    for i, x in enumerate((440, 520, 590)):
        fruta_luz(c, x, ty - 2, 5, cores[(i + 2) % 5])
    for x in (390, 650):
        calice(c, x, ty + 1, "#d8aa44", "#7fe8ff")
    constelacao(c, [(470, ty - 52), (500, ty - 70), (540, ty - 56), (574, ty - 74)], "#ffe8c0", brilho=0.6)
    candelabro_gelo(c, 360, ty + 2, 52, "#d8aa44", "#cfa8ff"); candelabro_gelo(c, 680, ty + 2, 52, "#d8aa44", "#cfa8ff")
    cadeira(c, 330, GY + 4, 1, "#4a3a90"); cadeira(c, 710, GY + 4, -1, "#4a3a90")
    cristal_flutuante(c, 880, GY - 70, 34, "#7fe8ff")
    obelisco(c, 960, GY, 90, 22)
    planetario(c, 130, GY, 34)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_cosmica(c, 14)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#05021A", "#2C2268"), luz=("#CFA8FF", "#0A0620"),
                    emissores=[emissor("RUNA", 24, 40, 120, 984, 372, "#7FE8FF", "#FFD878", tam=7, periodo=7),
                               emissor("BRILHO", 70, 0, 40, 1024, 370, "#DFD0FF", tam=1.4, periodo=5),
                               emissor("BRILHO", 14, 0, 150, 1024, 448, "#CFA8FF", tam=4, periodo=8, frente=True, alfa=0.45)],
                    vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=330, cor="#DFE8FF", cor2="#FFE8FF", n=40, alfa=1.0, seed=3),
                           vivo("COMETA", "LONGE", 40, 30, a=300, b=140, cor="#9FE8FF", n=1, alfa=0.9, seed=5, periodo=10),
                           vivo("CRISTAL", "FUNDO", 0, 40, a=768, b=260, cor="#CFA8FF", cor2="#FFFFFF", n=8, alfa=0.9, seed=2, periodo=4)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=("#05021A", "#241660"), luz=("#CFA8FF", "#0A0620"),
                 emissores=[emissor("BRILHO", 60, 0, 100, 1024, 390, "#DFD0FF", tam=1.3, periodo=5),
                            emissor("VAGALUME", 20, 24, 150, 1000, 380, "#CFA8FF", "#7FE8FF", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=330, cor="#DFE8FF", cor2="#FFE8FF", n=46, alfa=1.0, seed=3),
                        vivo("COMETA", "LONGE", 20, 20, a=330, b=160, cor="#9FE8FF", n=1, alfa=0.95, seed=5, periodo=9),
                        vivo("COMETA", "FUNDO", 100, 40, a=400, b=120, cor="#FFD8A0", n=1, alfa=0.8, seed=8, periodo=14),
                        vivo("CRISTAL", "MEIO", 200, 200, a=640, b=160, cor="#CFA8FF", cor2="#FFFFFF", n=10, alfa=0.9, seed=4, periodo=4),
                        vivo("SOBE", "MEIO", 0, 100, a=1024, b=300, cor="#CFA8FF", cor2="#7FE8FF", n=24, alfa=0.7, seed=6, periodo=9, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#05021A", "#2C2268"), luz=("#CFA8FF", "#0A0620"),
                emissores=[emissor("BRILHO", 60, 8, 80, 1016, 380, "#DFD0FF", tam=1.3, periodo=4),
                           emissor("VAGALUME", 18, 24, 150, 1000, 380, "#CFA8FF", "#7FE8FF", tam=1.4, periodo=12, frente=True)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=330, cor="#DFE8FF", cor2="#FFE8FF", n=36, alfa=1.0, seed=2),
                       vivo("CRISTAL", "MEIO", 640, 220, a=300, b=150, cor="#CFA8FF", cor2="#FFFFFF", n=8, alfa=0.9, seed=3, periodo=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#05021A", "#2C2268"), luz=("#CFA8FF", "#0A0620"),
                 emissores=[emissor("BRILHO", 50, 0, 100, 1024, 380, "#DFD0FF", tam=1.3, periodo=6),
                            emissor("BRILHO", 12, 0, 150, 1024, 448, "#CFA8FF", tam=4, periodo=8, frente=True, alfa=0.4)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=330, cor="#DFE8FF", cor2="#FFE8FF", n=36, alfa=1.0, seed=4),
                        vivo("CRISTAL", "MEIO", 360, 230, a=330, b=100, cor="#FFD878", cor2="#FFFFFF", n=8, alfa=0.9, seed=5, periodo=4),
                        vivo("COLUNA", "MEIO", 470, 330, a=60, b=8, cor="#EFE0FF", n=5, alfa=0.2, seed=6, periodo=4.8)]),
}
