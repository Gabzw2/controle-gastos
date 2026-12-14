"""Tema PINGUIM NERD: escola de ciencias.  Trabalho = laboratorio com quadro negro e tubos; Lazer = patio da escola em feira de ciencias (foguete, bandeirolas);
Casa = dormitorio com escrivaninha, posteres e monitor; Comer = refeitorio com mesas compridas e balcao de comida."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props_cenas_ping_slime import *
from props import crystal, crystal_cluster, book_rows, rock
from mundo import YH

NOME = "Pinguim Nerd"
PAL = dict(pedra="#8a9ab8", pedra_claro="#c8d4e8", piso="#c8d0b8", madeira="#8a6a40", metal="#8a98a8", ouro="#f0c040",
           luz="#fff8d0", luz2="#7aff9a", tecido="#3a6ab0", neblina="#c8d4e8", folha="#4aa040")


def _ceu_dia(c, seed=3):
    ceus.degrade(c, [(0, "#4a98e0"), (170, "#8ccaf0"), (320, "#d0eef0"), (448, "#e8f6e0")])
    ceus.nuvens(c, [(90, 70, 70, 20, "#ffffff"), (330, 110, 90, 24, "#ffffff"), (470, 54, 40, 12, "#ffffff")], seed=seed)
    ceus.silhueta(c, 340, 40, 36, "#7ab080", "#6aa070", haze=0.5, haze_cor="#e0f4e8", seed=61)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1240):
        c.L.paint(rect(x - 30, 0, x + 30, 460), hx("#26405a"), ld=(0.6, -0.3), tones=4)
        c.L.paint(rect(x - 34, 0, x + 34, 16), hx("#f0c040"), ld=(0, -1), tones=3)
    for _ in range(22):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#fff8d0"), rng.uniform(0.1, 0.24))


def _frente_ext(c, seed=3):
    rng = np.random.default_rng(seed)
    folhagem_frente(c, rng, "#1a4a22")
    for x in (50, 1230):
        tronco_gigante(c, x, 460, 100, 460, seed=int(x))
    for _ in range(22):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#fff8c0"), rng.uniform(0.1, 0.24))


# ------------------------------------------------------------------------------------------------ TRABALHO: laboratorio
def t_longe(c):
    _ceu_dia(c)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#d8e4ec", "#b8c8d8", seed=3, ruido=0.2)
    for yy in range(0, 345, 28):
        L.shade_add(line([(0, yy), (768, yy)], 1), (90, 110, 140), 0.18)        # azulejos
    for xx in range(0, 768, 28):
        L.shade_add(line([(xx, 0), (xx, 345)], 1), (90, 110, 140), 0.14)
    quadro_negro(c, 40, 50, 330, 200, seed=2)
    periodica(c, 380, 60, 520, 170, seed=3)
    arq.janela(c, 570, 50, 220, 120, "retangular", cor="#6a7a90", vidro=None)
    tubo_vidro(c, 726, 90, 300, 26, "#58ff9a", 0.65)
    arq.rodape(c, 322, 345, "#7a8aa0")
    arq.viga_teto(c, h=14, cor="#8a9ab8", passo=128, larg=8)


def t_chao(c):
    chaos.lajes(c, "#a8b4c8", tile=84, seed=5, haze=("#6a7a90", 0.35, 50))


def t_meio(c):
    L = c.L
    c.fonte(520, 40, hx("#fff8d0"), 0.45, 800, prof=60, tremor=0.05)
    ty = bancada(c, 190, GY, 220, 50, "#e8eef4", "#4a6a8a")
    frasco(c, 120, ty, 20, "#58ff9a"); frasco(c, 150, ty, 18, "#ff6aa8"); frasco(c, 175, ty, 16, "#ffd04a", "tubo")
    microscopio(c, 230, ty, 40, "#2a3a4a")
    tigela(c, 275, ty - 1, 14, "#8ab0d8", "#58ff9a")
    foguete(c, 640, GY, 96, "#e8eef6", "#e84a3a")
    globo_terra(c, 780, GY, 22, "#3a7ac0", "#58a050", "#8a6a40")
    armario_escolar(c, 910, GY, 56, 150, "#3a6ab0")
    pilha_livros(c, 40, GY, 4, 28, seed=2)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: patio / feira de ciencias
def l_longe(c):
    _ceu_dia(c, 5)


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 345, "#3a7a44", n=16, h=(60, 120), larg=(26, 44), seed=3, topo="#4a9a50", x0=0, x1=768)
    # predio da escola
    L.paint(rect(180, 190, 590, 308), hx("#d8c098"), ld=(-0.3, -1), tones=4, grain=0.2, seed=3)
    L.paint(poly([(170, 190), (385, 140), (600, 190)]), hx("#8a3a2a"), ld=(-0.3, -1), tones=4)
    for i in range(8):
        for j in range(2):
            L.paint(rect(210 + i * 46, 214 + j * 60, 236 + i * 46, 252 + j * 60), hx("#8ac8e8"), ld=(-0.4, -1), tones=3)
    L.paint(rect(358, 250, 412, 308), hx("#6a4a30"), ld=(-0.4, -1), tones=3)
    L.paint(ell(385, 172, 14, 14), hx("#f4f0e0"), ld=(-0.4, -1), tones=3)
    L.fill(line([(385, 172), (385, 164)], 1), (40, 40, 50)); L.fill(line([(385, 172), (392, 174)], 1), (40, 40, 50))
    L.fill(line([(385, 140), (385, 118)], 1), (90, 80, 70)); L.paint(rect(386, 118, 404, 128), hx("#e84a3a"), ld=(0, -1), tones=2)


def l_chao(c):
    chaos.terreno(c, "#6ab050", "#4a9040", "grama", seed=7, amp=14, rim="#a8e070", bias=0.1)
    chaos.pedras_caminho(c, 420, 60, 960, 74, "#c8c8c0", seed=2)


def l_meio(c):
    L = c.L
    sol_fonte(c)
    foguete(c, 130, GY + 2, 140, "#f4f4fa", "#e8403a")
    for x0, x1 in ((20, 240),):
        for k in range(8):
            xx = x0 + k * (x1 - x0) / 7
            L.fill(poly([(xx, GY - 150), (xx + 8, GY - 142), (xx, GY - 134)]), hx(("#ff5a8a", "#ffe04a", "#58d8ff", "#8aff7a")[k % 4]))
        L.fill(line([(x0, GY - 150), (x1, GY - 150)], 1), (80, 70, 60))
    arvore(c, 330, GY + 4, 200, "copa", "#6a4a30", "#2f8a3a", "#5ac058", seed=3)
    banco(c, 740, GY + 2, 80, "#8a6a40")
    mesa(c, 880, GY + 2, 90, 34, "#e8eef4", "#4a6a8a")
    frasco(c, 870, GY - 30, 16, "#58ff9a"); frasco(c, 896, GY - 30, 14, "#ff6aa8")
    quadro_negro(c, 590, GY - 96, 690, GY - 40, seed=5)
    L.fill(rect(588, GY - 40, 592, GY + 2), (90, 70, 50)); L.fill(rect(688, GY - 40, 692, GY + 2), (90, 70, 50))
    moita(c, 490, GY, 36, 22, "#2a7a34", "#4aa048", flores="#ffe04a", seed=4)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_ext(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: dormitorio
def c_longe(c):
    _ceu_dia(c, 7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#5a8ad0", "#3a66ac", seed=4, ruido=0.2)
    for xx in range(0, 768, 40):
        L.shade_add(rect(xx, 0, xx + 14, 345), (255, 255, 255), 0.08)         # listras do papel de parede
    arq.janela(c, 300, 60, 220, 100, "retangular", cor="#f4f0e0", vidro=None)
    for (x, y, w, h, col) in ((60, 70, 70, 90, "#f0c040"), (150, 90, 56, 70, "#e8603a"), (590, 60, 80, 100, "#8aff7a"), (680, 100, 50, 60, "#ff7ac8")):
        L.paint(rect(x, y, x + w, y + h), hx(col), ld=(-0.4, -1), tones=3)
        L.fill(rect(x + 6, y + 6, x + w - 6, y + h - 6), (20, 24, 40))
        L.fill(ell(x + w / 2, y + h / 2, w * 0.22, w * 0.22), hx(col))
    arq.rodape(c, 322, 345, "#2a4a80")


def c_chao(c):
    chaos.tabuas(c, "#a88858", seed=6, tile=280)
    c.L.paint(ell(512, 402, 210, 26), hx("#3a6ab0"), ld=(0, -1), tones=3, grain=0.4, seed=5)


def c_meio(c):
    L = c.L
    c.fonte(520, 60, hx("#fff8d0"), 0.4, 800, prof=60, tremor=0.05)
    cama(c, 160, GY + 4, 160, estrutura="#6a4a30", colcha="#3a6ab0", travesseiro="#fff8e8", altura=40, dossel=False)
    ty = mesa(c, 760, GY, w=170, h=40, tampo="#d8c098", perna="#6a4a30")
    monitor(c, 740, ty - 24, 40, 28, "#58ff9a")
    monitor(c, 790, ty - 20, 30, 22, "#58d8ff")
    frasco(c, 840, ty, 14, "#ffd04a", "tubo")
    cadeira(c, 680, GY + 2, 1, "#3a6ab0", 62)
    L.paint(rect(398, GY - 130, 452, GY + 2), hx("#6a4a30"), ld=(-0.5, -1), tones=3)
    book_rows(L, 402, GY - 126, 448, GY - 4, 5, np.random.default_rng(3))
    globo_terra(c, 520, GY, 18, "#3a7ac0", "#58a050", "#8a6a40")
    pilha_livros(c, 580, GY, 5, 30, seed=5)
    foguete(c, 960, GY, 70, "#f4f4fa", "#e8403a")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: refeitorio
def m_longe(c):
    _ceu_dia(c, 9)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#e0cc98", "#bca868", seed=5, ruido=0.12)
    for x in (70, 300, 530):
        arq.janela(c, x, 60, 210, 90, "retangular", cor="#8a6a40", vidro=None)
    # balcao de self-service ao fundo
    L.paint(rect(560, 250, 760, 330), hx("#c8d4e0"), ld=(-0.2, -1), tones=4)
    L.paint(rect(556, 244, 764, 256), hx("#e8eef4"), ld=(0, -1), tones=3)
    for k, col in enumerate(("#ff8a3a", "#58c060", "#e8d050", "#d0503a")):
        L.paint(ell(590 + k * 44, 242, 16, 6), hx(col), ld=(0, -1), tones=3)
    L.paint(rect(40, 40, 180, 56), hx("#2a4a80"), ld=(0, -1), tones=3)       # placa 'CANTINA' (barra)
    for k in range(7):
        L.fill(rect(50 + k * 18, 44, 58 + k * 18, 52), hx("#f0e4c0"))
    arq.rodape(c, 322, 345, "#8a6a40")


def m_chao(c):
    chaos.lajes(c, "#b8a878", tile=80, seed=9, haze=("#6a5a3a", 0.3, 50), hi=0.9)


def m_meio(c):
    L = c.L
    c.fonte(520, 40, hx("#fff4d0"), 0.45, 900, prof=60, tremor=0.05)
    for cx in (170, 500, 830):
        ty = mesa(c, cx, GY + 4, w=200, h=40, tampo="#c8d4e0", perna="#4a6a8a")
        for k in range(2):
            px = cx - 50 + k * 100
            L.paint(rect(px - 22, ty + 1, px + 22, ty + 5), hx("#3a6ab0"), ld=(0, -1), tones=3)
            prato(c, px - 8, ty, 14, "#e8a050", "#e8eef4"); fruta(c, px + 12, ty + 2, 4, "#d03a3a", "#3a8a3a")
        jarra(c, cx, ty - 2, 14, "#58b8e0")
    for cx in (110, 240, 440, 570, 770, 900):
        banco(c, cx, GY + 16, 50, "#3a6ab0")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_D = ("#4A98E0", "#E8F6E0")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_D, luz=("#FFF8D0", "#2A3A5A"),
                    emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFF8D0", tam=1.3, periodo=6),
                               emissor("VAPOR", 8, 100, 280, 280, 330, "#9AFFB8", "#E8FFF0", tam=1.1, periodo=4, alfa=0.35)],
                    vivos=[vivo("COLUNA", "MEIO", 150, 330, a=50, b=10, cor="#9AFFB8", n=4, alfa=0.2, seed=3, periodo=4),
                           vivo("FEIXE", "FUNDO", 570, 50, a=100, b=290, cor="#FFF8D0", n=1, alfa=0.25, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_D, luz=("#FFF8D0", "#1A3A2A"),
                 emissores=[emissor("FOLHA", 12, 0, 0, 1024, 200, "#4AA040", "#A8E070", tam=2.0, periodo=10),
                            emissor("BRILHO", 30, 0, 80, 1024, 390, "#FFF8C0", tam=1.5, periodo=6)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=5, periodo=40),
                        vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A4A2A", n=4, alfa=1.0, seed=6),
                        vivo("FEIXE", "FUNDO", 100, 0, a=80, b=340, cor="#FFF8C0", n=1, alfa=0.25, seed=4)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_D, luz=("#FFF8D0", "#1A2A5A"),
                emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFF8D0", tam=1.3, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 300, 60, a=100, b=290, cor="#FFF8C0", n=1, alfa=0.28, seed=3),
                       vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=8, periodo=40)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_D, luz=("#FFF4D0", "#3A3A2A"),
                 emissores=[emissor("VAPOR", 10, 560, 230, 760, 260, "#FFFFFF", "#E8E8E0", tam=1.2, periodo=4, alfa=0.3),
                            emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFF8D0", tam=1.3, periodo=6)],
                 vivos=[vivo("FEIXE", "FUNDO", 70, 60, a=90, b=290, cor="#FFF8C0", n=1, alfa=0.28, seed=3),
                        vivo("FEIXE", "FUNDO", 300, 60, a=90, b=290, cor="#FFF8C0", n=1, alfa=0.25, seed=4),
                        vivo("COLUNA", "FUNDO", 660, 240, a=50, b=14, cor="#FFFFFF", n=4, alfa=0.2, seed=5, periodo=5)]),
}
