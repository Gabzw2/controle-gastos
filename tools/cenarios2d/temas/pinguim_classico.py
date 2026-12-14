"""Tema PINGUIM CLASSICO: geleira antartica de dia, iglu.  Trabalho = estacao polar de pesquisa (cabana de madeira); Lazer = geleira com
escorregador e iglu; Casa = interior de iglu com fogueira e peles; Comer = acampamento de pesca com tenda e peixes no espeto."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props_cenas_ping_slime import *
from props import crystal, crystal_cluster, rock
from mundo import YH

NOME = "Pinguim"
PAL = dict(pedra="#7a98b8", pedra_claro="#b8d4ec", piso="#dceaf6", madeira="#6a4a30", metal="#8a98a8", ouro="#e8c060",
           luz="#fff0c8", luz2="#ffb060", tecido="#c0503a", neblina="#b8d0e8", gelo="#dff0ff")


def _ceu_polar(c, sol=True, seed=3):
    ceus.degrade(c, [(0, "#4a90d0"), (180, "#8cc4ec"), (320, "#d0e8f8"), (448, "#eaf4fc")])
    ceus.nuvens(c, [(90, 70, 70, 20, "#ffffff"), (330, 110, 90, 24, "#f4faff"), (460, 60, 40, 14, "#ffffff")], seed=seed)
    if sol:
        ceus.astro(c, 420, 70, 20, "#fff4c0", brilho=0.7, seed=2)
    ceus.silhueta(c, 330, 80, 46, "#a8c8e8", "#88acd4", haze=0.4, haze_cor="#eaf4ff", seed=31, rim="#ffffff", rim_k=0.4)
    ceus.silhueta(c, 378, 40, 28, "#d8eaf8", "#b8d0ea", haze=0.2, haze_cor="#ffffff", seed=32)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for sgn, x0 in ((1, -10), (-1, 1290)):
        pts = [(x0, 320), (x0 + sgn * 80, 336), (x0 + sgn * 140, 388), (x0 + sgn * 160, 448), (x0, 448)]
        c.L.paint(poly(pts), hx("#a8c4e0"), ld=(0.5 * sgn, -1), tones=4, grain=0.15, seed=seed + 3)
    for x in (60, 420, 800, 1180):
        h = rng.uniform(40, 90)
        m = poly([(x - 12, 0), (x - 2, h), (x + 12, 0)])
        c.L.paint(m, hx("#d8ecff"), ld=(-0.6, -0.7), tones=4)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 8), hx("#ffffff"), rng.uniform(0.1, 0.25))


# ------------------------------------------------------------------------------------------------ TRABALHO: estacao polar (cabana)
def t_longe(c):
    _ceu_polar(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#7a5a3a", larg=16, seed=3)
    arq.janela(c, 60, 50, 230, 120, "retangular", cor="#4a3220", vidro=None)       # ve a geleira
    arq.janela(c, 600, 50, 230, 110, "retangular", cor="#4a3220", vidro=None)
    # mapa e quadros
    L.paint(rect(300, 60, 480, 190), (232, 220, 186), ld=(-0.2, -1), tones=3, grain=0.2, seed=3)
    L.fill(line([(310, 150), (350, 110), (390, 140), (430, 90), (470, 120)], 1), (180, 60, 40))
    L.fill(ell(350, 110, 3, 3), (200, 40, 40)); L.fill(ell(430, 90, 3, 3), (200, 40, 40))
    L.paint(rect(300, 60, 480, 63), (80, 50, 30), ld=(0, -1), tones=2); L.paint(rect(300, 187, 480, 190), (80, 50, 30), ld=(0, -1), tones=2)
    L.paint(rect(510, 80, 570, 160), (60, 66, 80), ld=(-0.2, -1), tones=3)    # painel de instrumentos
    for k in range(6):
        L.fill(ell(524 + (k % 3) * 18, 100 + (k // 3) * 30, 4, 4), hx("#58ff9a") if k % 2 else hx("#ffd04a"))
    lanterna_papel(c, 280, 100, 9, "#ffd890", fio=100, forca=0.4)
    arq.rodape(c, 322, 345, "#4a3220")
    arq.viga_teto(c, h=18, cor="#4a3220", passo=110, larg=10)


def t_chao(c):
    chaos.tabuas(c, "#8a6a42", seed=3, tile=260)
    chaos.tapete(c, 346, 436, 280, 744, cor="#8a3a2a", borda="#e8c060", faixa="#c8785a", losango=("#e8c060", "#6a2a22"), franjas="#e8d8b0", brilho=None)


def t_meio(c):
    L = c.L
    antena(c, 70, GY, 120, "#9aa4b4")
    ty = mesa(c, 220, GY, w=150, h=38, tampo="#6a4a30", perna="#3a2616")
    monitor(c, 200, ty - 20, 34, 24, "#58ff9a")
    jarra(c, 250, ty - 2, 14, "#c04a3a")
    pergaminho(c, 170, ty - 1, 22)
    cadeira(c, 310, GY + 2, -1, "#5a3c28", 64)
    globo_terra(c, 700, GY, 22, "#3a7ac0", "#58a050", "#8a6a40")
    bau(c, 800, GY + 2, 44, 28, cor="#5a3c28", metal="#c8a050")
    barril(c, 880, GY + 2, 30, 40, "#6a4a30")
    braseiro(c, 560, GY, 34, "#ffb060")
    rock(L, 980, GY + 6, 26, 12, "#8a98a8", 4)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: geleira
def l_longe(c):
    _ceu_polar(c, seed=5)


def l_fundo(c):
    L = c.L
    for (px, py, w) in ((120, 130, 110), (420, 90, 130), (680, 150, 100)):
        ceus.pico(c, px, py, w, 345, "#8ab4dc", neve="#f4faff", luz=(0.9, -0.2), haze=0.15, haze_cor="#eaf4ff")
    ceus.silhueta(c, 338, 22, 26, "#e8f4ff", "#bcd4ee", haze=0.0, seed=33, y_end=360)
    iglu(c, 560, 312, 60, "#e8f4ff", seed=2)
    pinheiro_nevado(c, 90, 330, 90, "#3a6a7a", seed=3)


def l_chao(c):
    chao_liso(c, "#d2e4f6", "#8aaed6", seed=7, amp=14, rim="#ffffff", linhas=("#8ab0d8", 40), pontos=("#ffffff", 220))
    chaos.poca(c, 780, 412, 150, 12, cor="#5ab4e8", brilho="#e8faff", seed=2)


def l_meio(c):
    L = c.L
    sol_fonte(c)
    escorregador_gelo(c, 60, 250, GY + 2, 96, "#d8ecff")
    boneco_neve(c, 330, GY, 22, "#d03a3a")
    peixe_gelo(c, 440, GY + 8, 14, "#ffb090")
    iglu(c, 780, GY + 6, 78, "#f0f8ff", luz="#ffd890", seed=4)
    pinheiro_nevado(c, 930, GY, 120, "#3a6a7a", seed=5)
    bloco_gelo(c, 640, GY + 2, 40, 30, seed=3)
    cristais_gelo(c, 990, GY + 2, 0.9, 6, "#9ad8ff")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: interior de iglu
def c_longe(c):
    _ceu_polar(c, seed=7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#c4d8ee", "#a0bcdc", seed=3, ruido=0.25)
    # fiadas de blocos curvos
    for k, yy in enumerate(range(20, 345, 34)):
        L.shade_add(line([(0, yy), (768, yy)], 1), (60, 90, 140), 0.3)
        for bx in range((k % 2) * 40, 768, 80):
            L.shade_add(line([(bx, yy), (bx, yy + 34)], 1), (60, 90, 140), 0.25)
    L.shade_add(rect(0, 0, 768, 345), (30, 50, 90), 0.0)
    arq.janela(c, 330, 70, 210, 80, "redonda", cor="#dff0ff", vidro=None)
    # tunel de entrada ao fundo (arco escuro)
    arq.arco(c, 90, 345, 90, 140, cor="#dff0ff", interior="#2a3a58", espessura=10)
    lanterna_papel(c, 230, 110, 9, "#ffd890", fio=110, forca=0.4)
    lanterna_papel(c, 520, 100, 9, "#ffd890", fio=100, forca=0.4)
    arq.rodape(c, 322, 345, "#7a9cc4")


def c_chao(c):
    chaos.lajes(c, "#d8e8f6", tile=110, seed=8, haze=("#7a9cc4", 0.35, 50), hi=0.9)
    c.L.paint(ell(512, 400, 230, 32), hx("#c8a888"), ld=(0, -1), tones=4, grain=0.5, seed=4)   # pele no chao


def c_meio(c):
    L = c.L
    cama(c, 780, GY + 4, 150, estrutura="#b8d0e8", colcha="#c0503a", travesseiro="#fff4e0", altura=34, dossel=False)
    fogueira(c, 480, GY + 2, 30, "#ffb060")
    peixe_espeto(c, 560, GY, 34)
    barril(c, 70, GY + 2, 30, 40, "#7a5a3a")
    bau(c, 230, GY + 2, 40, 26, cor="#7a5a3a", metal="#c8a050")
    jarra(c, 300, GY - 2, 14, "#c0503a")
    bloco_gelo(c, 940, GY + 2, 36, 28, seed=2)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: acampamento de pesca
def m_longe(c):
    _ceu_polar(c, sol=False, seed=9)


def m_fundo(c):
    for (px, py, w) in ((200, 150, 120), (560, 110, 140)):
        ceus.pico(c, px, py, w, 345, "#92b8de", neve="#f4faff", luz=(0.9, -0.2), haze=0.2, haze_cor="#eaf4ff")
    tenda_polar(c, 640, 346, 80, 66, "#d86a3a")
    lanterna_papel(c, 330, 180, 9, "#ffd890", fio=70, forca=0.4)


def m_chao(c):
    chao_liso(c, "#d2e4f6", "#8aaed6", seed=9, amp=12, rim="#ffffff", linhas=("#8ab0d8", 40), pontos=("#ffffff", 200))


def m_meio(c):
    L = c.L
    sol_fonte(c)
    tenda_polar(c, 110, GY + 4, 150, 110, "#e8803a")
    buraco_gelo(c, 330, GY + 22, 60, 10, "#1a4a7a")
    peixe_gelo(c, 320, GY + 21, 16, "#7ab0d8")
    L.paint(line([(280, GY - 52), (300, GY + 18)], 2), (120, 90, 60), ld=(-1, 0), tones=2)  # vara de pescar
    L.fill(line([(280, GY - 52), (308, GY - 60), (322, GY + 14)], 1), (230, 230, 240))
    fogueira(c, 740, GY + 2, 36, "#ffb060")
    peixe_espeto(c, 712, GY, 40); peixe_espeto(c, 770, GY, 36)
    banco(c, 640, GY + 2, 70, "#7a5a3a"); banco(c, 850, GY + 2, 70, "#7a5a3a")
    barril(c, 960, GY + 2, 30, 40, "#7a5a3a")
    pinheiro_nevado(c, 40, GY - 2, 110, "#3a6a7a", seed=9)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_DIA = ("#4A90D0", "#EAF4FC")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_DIA, luz=("#FFF0C8", "#3A5A80"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFF0C8", tam=1.4, periodo=6),
                               emissor("FAISCA", 8, 540, 300, 580, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4)],
                    vivos=[vivo("NEVE", "FUNDO", 40, 40, a=160, b=200, cor="#FFFFFF", n=16, alfa=0.9, seed=3, periodo=6),
                           vivo("FEIXE", "FUNDO", 100, 50, a=70, b=290, cor="#FFF4D0", n=1, alfa=0.25, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=("#FFF4D8", "#3A5A80"),
                 emissores=[emissor("NUVEM", 6, 0, 280, 1024, 392, "#FFFFFF", "#DCEAF6", tam=1.0, periodo=14, alfa=0.3),
                            emissor("BRILHO", 40, 0, 120, 1024, 390, "#FFFFFF", tam=1.5, periodo=5)],
                 vivos=[vivo("NEVE", "MEIO", 0, 0, a=1024, b=392, cor="#FFFFFF", n=40, alfa=0.9, seed=4, periodo=7),
                        vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.7, seed=5, periodo=40),
                        vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=90, cor="#2A4A6A", n=3, alfa=1.0, seed=6)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_DIA, luz=("#FFC070", "#2A4A70"),
                emissores=[emissor("FAISCA", 12, 450, 290, 510, 345, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                           emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFF0C8", tam=1.3, periodo=6)],
                vivos=[vivo("COLUNA", "MEIO", 480, 335, a=80, b=12, cor="#E8E8F0", n=5, alfa=0.14, seed=5, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_DIA, luz=("#FFF0D0", "#3A5A80"),
                 emissores=[emissor("FAISCA", 12, 700, 290, 780, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("VENTO", 8, 0, 150, 1024, 340, "#FFFFFF", tam=1.0, periodo=8, alfa=0.4)],
                 vivos=[vivo("COLUNA", "MEIO", 740, 330, a=90, b=12, cor="#C8C8D0", n=5, alfa=0.2, seed=6, periodo=5),
                        vivo("NEVE", "MEIO", 0, 0, a=1024, b=392, cor="#FFFFFF", n=26, alfa=0.9, seed=7, periodo=7)]),
}
