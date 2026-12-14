"""Tema DRAGAO CELESTIAL: templo oriental nas nuvens (torii, pagodes, shoji, ponte, sino).  Trabalho = sala de estudo shoji;
Lazer = patio do templo com torii e ponte; Casa = quarto tatame; Comer = salao com mesa baixa e lanternas."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, book_rows, rock
from mundo import YH

NOME = "Dragão Celestial"
PAL = dict(pedra="#8a7a8a", pedra_claro="#c8b8c0", piso="#e8d0c0", madeira="#7a3a2a", metal="#c89a3a", ouro="#e0b050",
           luz="#ffd0a0", luz2="#ff9a7a", tecido="#b02a2a", neblina="#f8d8e0", folha="#e88aa0")
VERM = "#b02a2a"


def _ceu(c):
    ceus.degrade(c, [(0, "#4a3a8a"), (130, "#c06a9a"), (260, "#ffa07a"), (340, "#ffd890"), (448, "#f8c8b0")])
    c.L.glow(300, 330, 120, hexa("#fff0c0"), 0.5, ry=60)
    ceus.estrelas(c, 40, 100, ("#ffffff", "#ffe8f0"), grandes=1)
    ceus.silhueta(c, 370, 40, 40, "#c8809a", "#a86a8a", haze=0.5, haze_cor="#ffd8c0", seed=31)
    ceus.nuvens(c, [(80, 330, 120, 28, "#ffe8e0"), (280, 360, 160, 34, "#fff4ec"), (440, 340, 100, 26, "#ffe0d8")], seed=3)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1240):
        c.L.paint(rect(x - 16, 0, x + 16, 448), hexa(VERM), ld=(-0.8, 0), tones=4, grain=0.3, seed=int(x))
        c.L.paint(rect(x - 20, 0, x + 20, 14), hx("#20202a"), ld=(0, -1), tones=3)
    for x in (90, 300, 980, 1190):
        c.L.paint(ell(x, rng.uniform(-6, 18), rng.uniform(60, 100), rng.uniform(26, 40)), hx("#d8708f"), ld=(-0.3, -1), tones=4, grain=0.5, seed=int(x))
    for x in (320, 700, 1000):
        ceus.nuvem(c, x, 452, rng.uniform(100, 160), 32, "#fff0ec", seed=int(x))
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(20, 430), rng.uniform(3, 6), hx("#ffe0e8"), rng.uniform(0.12, 0.28))


def _interior(c, seed=4):
    arq.parede_tabuas(c, 0, 345, "#6a3a28", larg=26, seed=seed)
    for x0 in (60, 300, 540):
        arq.parede_shoji(c, x0, 60, x0 + 170, 322, "#4a2418", "#e0cfae", 28, None)
    for x in (30, 270, 510, 740):
        arq.pilastra(c, x, 0, 345, 14, cor="#9a2a2a")
    arq.rodape(c, 322, 345, "#4a2418")
    arq.viga_teto(c, h=16, cor="#3a1a14", passo=128, larg=10)


# ------------------------------------------------------------------------------------------------ TRABALHO
def t_longe(c): _ceu(c)


def t_fundo(c): _interior(c, 4)


def t_chao(c):
    chaos.tabuas(c, "#b08a58", seed=4, tile=300)
    chaos.tapete(c, cor="#8a1a2a", borda="#e0b050", faixa="#c04a4a", losango=("#e0b050", "#5a1018"), franjas="#e8c070", brilho="#ffd0a0")


def t_meio(c):
    ty = mesa(c, 290, GY, w=180, h=30, tampo="#6a3a28", perna="#4a2418")
    livro_aberto(c, 290, ty - 2, 44, luz="#ffd890", forca=0.4)
    pergaminho(c, 350, ty - 2, 26)
    pilha_livros(c, 230, ty + 2, 3, 24, seed=3)
    lanterna_pedra(c, 100, GY, 50, "#9a8a8a", "#ffd890", 0.4)
    bonsai = arvore(c, 470, GY, 60, "copa", "#4a3228", "#5a9a4a", "#7ac060", seed=3)
    sino_templo(c, 620, GY - 50, 16, "#e0b050")
    pedestal(c, 620, GY, 44, 22, "#8a7a8a")
    jarra(c, 740, GY - 30, 18, "#6a8aa0")
    banco(c, 820, GY, 76, "#6a3a28")
    lanterna_pedra(c, 950, GY, 50, "#9a8a8a", "#ffd890", 0.4)
    pix.outline(c.L, 0.3)


def t_frente(c): _frente(c, 3)


# ------------------------------------------------------------------------------------------------ LAZER (patio com torii)
def l_longe(c): _ceu(c)


def l_fundo(c):
    for x, w, a in ((120, 90, 4), (600, 100, 5)):
        pagode(c, x, 346, w, a, VERM, "#2a2a3a", "#e0b050", 40)
    arvore(c, 330, 346, 200, "cerejeira", "#4a3228", "#f0a0b8", "#ffc8d8", seed=5)
    torii(c, 440, 346, 120, 150, VERM, "#20202a")


def l_chao(c):
    chaos.piso_nuvem(c, "#f0d0d8", "#a8709a", seed=5, rim="#fff0ec")
    chaos.pedras_caminho(c, 410, 30, 990, 60, "#c8b8c0", seed=3)


def l_meio(c):
    torii(c, 512, GY + 4, 190, 210, VERM, "#20202a")
    ponte_arco(c, 640, 960, GY + 6, 26, VERM, True, "#6a3a28")
    arvore(c, 120, GY + 4, 260, "cerejeira", "#4a3228", "#f0a0b8", "#ffc8d8", seed=7)
    lanterna_pedra(c, 330, GY, 52, "#9a8a8a", "#ffd890", 0.45)
    lanterna_pedra(c, 700, GY, 52, "#9a8a8a", "#ffd890", 0.45)
    sino_templo(c, 880, GY - 90, 16, "#e0b050")
    pix.outline(c.L, 0.3)


def l_frente(c): _frente(c, 4)


# ------------------------------------------------------------------------------------------------ CASA (quarto tatame)
def c_longe(c): _ceu(c)


def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#4a2a20", larg=26, seed=9)
    arq.janela(c, 380, 60, 270, 150, estilo="redonda", cor="#7a3a28", vidro="#ffb890")
    for x in (30, 270, 740):
        arq.pilastra(c, x, 0, 345, 14, cor="#9a2a2a")
    arq.rodape(c, 322, 345, "#3a1a14")
    arq.viga_teto(c, h=16, cor="#3a1a14", passo=128, larg=10)
    lanterna_papel(c, 200, 70, 11, "#ffcf80", fio=70, forca=0.45)
    lanterna_papel(c, 650, 70, 11, "#ffcf80", fio=70, forca=0.45)


def c_chao(c):
    chaos.tabuas(c, "#c8b070", seed=6, tile=300)
    c.L.paint(rect(180, 372, 850, 436), hx("#a89458"), ld=(0, -1), tones=3, grain=0.3, seed=3)
    c.L.fill(rect(180, 372, 850, 374), hx("#8a1a2a")); c.L.fill(rect(180, 434, 850, 436), hx("#8a1a2a"))


def c_meio(c):
    cama(c, 240, GY + 4, 150, estrutura="#6a3a28", colcha="#c0404a", travesseiro="#fff0e0", altura=26, dossel=False)
    mesa(c, 560, GY, w=110, h=26, tampo="#6a3a28", perna="#4a2418")
    jarra(c, 560, GY - 26, 18, "#6a8aa0")
    pedestal(c, 760, GY, 44, 22, "#8a7a8a"); sino_templo(c, 760, GY - 52, 12, "#e0b050")
    bau(c, 880, GY + 2, 42, 26, cor="#6a3a28", metal="#e0b050")
    lanterna_pedra(c, 970, GY, 50, "#9a8a8a", "#ffd890", 0.4)
    arvore(c, 90, GY, 70, "copa", "#4a3228", "#5a9a4a", "#7ac060", seed=4)
    pix.outline(c.L, 0.3)


def c_frente(c): _frente(c, 5)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c): _ceu(c)


def m_fundo(c):
    for x, w, a in ((100, 100, 4), (560, 90, 3)):
        pagode(c, x, 346, w, a, VERM, "#2a2a3a", "#e0b050", 40)
    arvore(c, 340, 346, 190, "cerejeira", "#4a3228", "#f0a0b8", "#ffc8d8", seed=8)
    for x in (30, 270, 510, 740):
        c.L.paint(rect(x - 8, 0, x + 8, 345), hexa(VERM), ld=(-0.8, 0), tones=4, grain=0.3, seed=x)
    arq.viga_teto(c, h=22, cor="#3a1a14", passo=128, larg=10)
    arq.rodape(c, 322, 345, "#4a2418")
    estandarte(c, 140, 26, 22, 80, VERM, "#e0b050", "sol"); estandarte(c, 600, 26, 22, 80, VERM, "#e0b050", "sol")
    for x in (240, 520):
        lanterna_papel(c, x, 80, 12, "#ffcf80", fio=80, forca=0.45)


def m_chao(c):
    chaos.tabuas(c, "#b08a58", seed=7, tile=300)
    chaos.tapete(c, y0=346, y1=420, x0=210, x1=830, cor="#8a1a2a", borda="#e0b050", faixa="#c04a4a", losango=("#e0b050", "#5a1018"), brilho="#ffd0a0")


def m_meio(c):
    ty = mesa(c, 520, GY + 4, w=320, h=26, tampo="#6a3a28", perna="#4a2418", toalha="#8a1a2a")
    for x in (430, 490, 560, 620):
        tigela(c, x, ty + 1, 16, "#f0e8e0", "#e8c870")
    for x in (400, 460, 600, 650):
        jarra(c, x, ty + 2, 12, "#6a8aa0")
    assado(c, 520, ty + 1, 30, "#a85a2a", False)
    pao(c, 480, ty + 3, 12)
    lanterna_pedra(c, 330, GY, 50, "#9a8a8a", "#ffd890", 0.4); lanterna_pedra(c, 720, GY, 50, "#9a8a8a", "#ffd890", 0.4)
    barril(c, 90, GY + 2, 30, 40, "#6a3a28")
    arvore(c, 920, GY, 80, "copa", "#4a3228", "#5a9a4a", "#7ac060", seed=6)
    pix.outline(c.L, 0.3)


def m_frente(c): _frente(c, 6)


_CEU = ("#4A3A8A", "#F8C8B0")
def _pet(seed): return emissor("FOLHA", 16, 0, 0, 1024, 220, "#F0A0B8", "#FFC8D8", tam=2.0, periodo=10, frente=True)
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_CEU, luz=("#FFD0A0", "#2A1030"),
                    emissores=[emissor("BRILHO", 30, 0, 40, 1024, 370, "#FFE0C0", tam=1.4, periodo=5), _pet(1)],
                    vivos=[vivo("NUVENS", "LONGE", 0, 320, a=512, b=90, cor="#FFE8E0", n=4, alfa=0.8, seed=5, periodo=40)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_CEU, luz=("#FFD0A0", "#2A1030"),
                 emissores=[emissor("BRILHO", 40, 0, 40, 1024, 380, "#FFE0C0", tam=1.4, periodo=5), _pet(2),
                            emissor("FOLHA", 12, 0, 0, 1024, 300, "#F0A0B8", "#FFC8D8", tam=2.2, periodo=12)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 300, a=512, b=110, cor="#FFE8E0", n=5, alfa=0.85, seed=2, periodo=35),
                        vivo("PASSAROS", "LONGE", 0, 100, a=3.0, b=110, cor="#4A2A4A", n=4, alfa=1.0, seed=4),
                        vivo("SOBE", "MEIO", 0, 160, a=1024, b=240, cor="#FFD0A0", cor2="#FFFFFF", n=16, alfa=0.6, seed=5, periodo=8, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_CEU, luz=("#FFD0A0", "#2A1030"),
                emissores=[emissor("BRILHO", 26, 0, 40, 1024, 370, "#FFE0C0", tam=1.4, periodo=5), _pet(3)],
                vivos=[vivo("NUVENS", "LONGE", 0, 320, a=512, b=90, cor="#FFE8E0", n=3, alfa=0.8, seed=6, periodo=40)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_CEU, luz=("#FFD0A0", "#2A1030"),
                 emissores=[emissor("BRILHO", 26, 0, 40, 1024, 370, "#FFE0C0", tam=1.4, periodo=5), _pet(4)],
                 vivos=[vivo("COLUNA", "MEIO", 520, 330, a=70, b=10, cor="#FFF0E8", n=5, alfa=0.18, seed=6, periodo=4.8),
                        vivo("NUVENS", "LONGE", 0, 320, a=512, b=90, cor="#FFE8E0", n=3, alfa=0.8, seed=7, periodo=40)]),
}
