"""Tema PATO ESPADACHIM: dojo de espadas e campo de treino.  Trabalho = salao do dojo com racks de katanas; Lazer = patio de treino ao amanhecer;
Casa = quarto japones a noite; Comer = varanda de casa de cha ao entardecer."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import tronco_gigante
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Espadachim"
PAL = dict(pedra="#6a6a62", pedra_claro="#9a9a8a", piso="#c89a58", madeira="#5a3a22", metal="#c8d0dc", ouro="#d8b04a",
           luz="#ffe8b0", luz2="#ffb870", tecido="#a83a3a", neblina="#f0e0c0", folha="#4a8a4a", folha2="#7ab060")


def _ceu_alvorada(c):
    ceus.degrade(c, [(0, "#6a98d0"), (110, "#b8c8e0"), (210, "#f8d8b8"), (300, "#ffc8a0"), (448, "#d8b890")])
    ceus.nuvens(c, [(100, 90, 80, 12, "#fff0e0"), (340, 130, 90, 14, "#ffe8d0"), (450, 70, 50, 10, "#ffffff")], seed=4)
    ceus.astro(c, 330, 250, 26, "#fff4d0", brilho=1.0, seed=2)
    ceus.pico(c, 170, 170, 150, 330, "#7a8aa8", neve="#f4f0f8", luz=(0.9, -0.2), seed=3, haze=0.3, haze_cor="#f8d8c0")
    ceus.silhueta(c, 320, 36, 40, "#5a7a68", "#4a6a58", haze=0.35, haze_cor="#f0d8c0", seed=6)
    ceus.arvores_silh(c, 380, "#3a5a48", n=16, h=(70, 140), larg=(26, 44), tipo="pinheiro", seed=4)


def _ceu_noite_lua(c):
    ceus.degrade(c, [(0, "#0a1030"), (180, "#1a2850"), (320, "#2a3a60"), (448, "#10183a")])
    ceus.estrelas(c, 140, 260, ("#cfe0ff", "#ffffff"), grandes=3, seed=5)
    ceus.astro(c, 360, 130, 38, "#f4f0d0", brilho=0.9, seed=3)
    ceus.silhueta(c, 330, 50, 40, "#10183a", "#0a1030", haze=0.3, haze_cor="#3a4a80", seed=8)
    ceus.arvores_silh(c, 392, "#0a1228", n=14, h=(80, 150), larg=(26, 44), tipo="pinheiro", seed=2)


def _ceu_poente(c):
    ceus.degrade(c, [(0, "#4a4a90"), (120, "#c8708a"), (230, "#ffa870"), (320, "#ffd890"), (448, "#a87a5a")])
    ceus.nuvens(c, [(120, 100, 80, 12, "#ff8a7a"), (360, 140, 90, 14, "#ffa88a"), (440, 70, 50, 10, "#d8708a")], seed=3)
    ceus.astro(c, 260, 300, 30, "#fff0b0", brilho=1.0, seed=2)
    ceus.silhueta(c, 320, 40, 40, "#6a4a5a", "#5a3a4a", haze=0.4, haze_cor="#ffc890", seed=5)
    ceus.arvores_silh(c, 390, "#3a2a3a", n=14, h=(70, 130), larg=(26, 44), tipo="pinheiro", seed=6)


def _frente_madeira(c, seed=3, cor="#2a1a10"):
    rng = np.random.default_rng(seed)
    for x in (26, 1254):
        c.L.paint(rect(x - 11, 0, x + 11, 448), hexa(cor), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    F(c, rect(0, 0, 1280, 10), "#1a0e08")
    for x in (140, 1140):
        c.L.paint(ell(x, 484, 80, 46), hexa(cor), ld=(0, -1), tones=3, grain=0.3, seed=int(x))
    for _ in range(18):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 6), hx("#ffe8b0"), rng.uniform(0.1, 0.22))


def _frente_cerejeira(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (50, 1230):
        tronco_gigante(c, x, 460, 100, 460, seed=int(x))
    for _ in range(40):
        x = rng.uniform(0, 1280); y = rng.uniform(0, 440)
        c.L.paint(ell(x, y, rng.uniform(3, 6), rng.uniform(2, 4)), hx("#ffb8d0"), ld=(0, -1), tones=3, seed=int(x))
    for x in (300, 760, 1000):
        moita(c, x, 452, 70, 40, "#1e3a22", "#2a5a2e", seed=int(x))


# ================================================================================================ TRABALHO: dojo
def t_longe(c):
    _ceu_alvorada(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#7a5a38", larg=28, seed=2)
    arq.teto_escuro(c, 70, 0.55)
    for (x0, x1) in ((60, 300), (468, 708)):
        arq.parede_shoji(c, x0, 80, x1, 316, "#3a2616", "#d4c49c", 40, luz_interna="#c89a58")
    kakejiku(c, 340, 70, 90, 210, "#f4ead0", "#2a1a10", "#1a1a22", "#c83a3a")
    for x in (20, 310, 458, 720):
        arq.pilastra(c, x, 0, 345, 14, cor="#3a2616")
    F(c, rect(0, 60, 768, 68), "#3a2616"); F(c, rect(0, 316, 768, 324), "#3a2616")
    estandarte(c, 190, 8, 30, 54, "#f4ead0", "#1a1a22", "sol") if False else None
    arq.rodape(c, 322, 345, "#3a2616")


def t_chao(c):
    chaos.tabuas(c, "#b88a50", seed=4, tile=320, haze=("#e8c890", 0.25, 40))
    F(c, rect(0, YH, 1024, YH + 2), "#3a2616")


def t_meio(c):
    L = c.L
    rack_katanas(c, 150, GY + 6, 3, 100)
    rack_katanas(c, 870, GY + 6, 3, 100)
    boneco_treino(c, 780, GY + 6, 96)
    boneco_treino(c, 260, GY + 6, 88)
    almofada_zabuton(c, 360, GY + 8, 44, "#a83a3a") if False else None
    lanterna_pedra(c, 700, GY + 4, 38, "#8a7a68", "#ffe0a0", 0.35) if False else None
    andon(c, 660, GY + 6, 46, "#ffe0a0", 0.4)
    barril(c, 960, GY + 8, 26, 32, "#7a5a38")
    # balde de agua e concha
    P(c, poly([(420, GY + 8), (426, GY - 12), (446, GY - 12), (452, GY + 8)]), "#8a6038", ld=(-0.6, -0.5), tones=4, grain=0.3, seed=2)
    F(c, ell(436, GY - 12, 10, 2.5), "#58a8d8")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_madeira(c, 5)


# ================================================================================================ LAZER: patio de treino
def l_longe(c):
    _ceu_alvorada(c)


def l_fundo(c):
    ceus.silhueta(c, 280, 50, 44, "#8a9a88", "#6a8a70", haze=0.4, haze_cor="#f8e0c0", seed=4, y_end=320)
    torii(c, 560, 300, 90, 90, "#c83a3a", "#2a2a32", 8)
    ceus.arvores_silh(c, 304, "#4a7a58", n=14, h=(60, 120), larg=(26, 44), tipo="pinheiro", seed=7)
    pagode(c, 150, 304, 70, 3, "#a83a3a", "#3a4a5a", "#d8b04a", 28, "#ffd890", seed=3)
    cerca(c, 250, 740, 304, 22, "#d8c8a0", 28)
    for x in (360, 620):
        arvore(c, x, 304, 140, "cerejeira", "#4a2a22", "#f0a8c0", "#ffd0e0", largura=70, seed=x)


def l_chao(c):
    chaos.terreno(c, "#d8c8a0", "#c0b088", "areia", seed=8, amp=8, rim="#f0e4c0", bias=0.7)
    for yy in range(YH + 16, 448, 12):
        pts = [(x, yy + 2 * np.sin(x / 24 + yy)) for x in range(0, 1040, 16)]
        c.L.shade_add(line(pts, 1), (90, 70, 40), 0.18)


def l_meio(c):
    L = c.L
    boneco_treino(c, 130, GY + 8, 100)
    boneco_treino(c, 210, GY + 8, 92)
    alvo_treino(c, 780, GY + 8, 24)
    alvo_treino(c, 880, GY + 8, 20)
    estandarte(c, 980, GY - 100, 22, 90, "#f4ead0", "#1a1a22", "sol")
    arvore(c, 960, GY + 6, 200, "pinheiro", "#4a3022", "#3a6a48", None, largura=60, seed=3)
    rock(L, 450, GY + 12, 26, 10, "#8a8a7a", 3)
    rock(L, 600, GY + 12, 18, 8, "#9a9a8a", 5)
    rack_katanas(c, 320, GY + 8, 2, 80)
    lanterna_pedra(c, 700, GY + 4, 40, "#8a8a7a", "#ffe0a0", 0.3)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_cerejeira(c, 6)


# ================================================================================================ CASA: quarto a noite
def c_longe(c):
    _ceu_noite_lua(c)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#c8b890", "#9a8860", seed=4, ruido=0.6, listras=0)
    arq.teto_escuro(c, 60, 0.4)
    # shoji aberto para a noite de lua
    arq.janela(c, 250, 70, 300, 250, estilo="retangular", cor="#3a2616", vidro=None, grade=False, peitoril=False)
    for x in range(250, 501, 42):
        F(c, rect(x, 70, x + 2, 300), "#3a2616")
    for y in range(70, 301, 42):
        F(c, rect(250, y, 500, y + 2), "#3a2616")
    for x in (20, 230, 520, 730):
        arq.pilastra(c, x, 0, 345, 14, cor="#3a2616")
    kakejiku(c, 90, 90, 44, 130)
    kakejiku(c, 620, 100, 44, 120, sel="#2a2a30")
    arq.rodape(c, 322, 345, "#3a2616")


def c_chao(c):
    piso_tatame(c, "#c8b878", "#3a4a2a", seed=5, haze=("#10183a", 0.3, 60))


def c_meio(c):
    L = c.L
    futon(c, 170, GY + 8, 170, "#e8e0d0", "#3a5a8a")
    andon(c, 330, GY + 8, 50, "#ffcf80", 0.5)
    katana_kake(c, 760, GY + 6)
    biombo(c, 900, GY + 8, 140, 110)
    ty = mesa_baixa(c, 620, GY + 8, 110, 22, "#6a4428", "#3a2616")
    F(c, rrect(600, ty - 10, 622, ty, 3), "#d8d0c0"); F(c, rect(626, ty - 6, 638, ty), "#d8d0c0")
    almofada_zabuton(c, 560, GY + 12, 40, "#a83a3a"); almofada_zabuton(c, 690, GY + 12, 40, "#a83a3a")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_madeira(c, 7)


# ================================================================================================ COMER: varanda da casa de cha
def m_longe(c):
    _ceu_poente(c)


def m_fundo(c):
    L = c.L
    ceus.silhueta(c, 270, 30, 40, "#7a5a64", "#5a3a4a", haze=0.4, haze_cor="#ffc890", seed=6, y_end=300)
    for x, h, col in ((100, 150, "#c84a2a"), (330, 130, "#d8702a"), (640, 160, "#b83a2a")):
        arvore(c, x, 296, h, "cerejeira", "#3a2a22", col, "#f0a050", largura=h * 0.45, seed=x)
    c.L.fill(ell(384, 296, 260, 10), hx("#4a98c0"))
    ponte_arco(c, 220, 540, 296, 20, "#a83a3a", True, "#5a3c28")
    for x in (80, 700):
        lanterna_pedra(c, x, 300, 40, "#8a7a68", "#ffcf80", 0.35)
    F(c, rect(0, 296, 768, 304), "#2a1a10")


def m_chao(c):
    chaos.tabuas(c, "#a87a48", seed=6, tile=300, haze=("#ffd8a0", 0.3, 40))
    F(c, rect(0, YH, 1024, YH + 3), "#3a2616")


def m_meio(c):
    L = c.L
    ty = mesa_baixa(c, 520, GY + 8, 200, 24, "#6a4428", "#3a2616", "#f4ead0")
    for x in (450, 520, 590):
        prato(c, x, ty + 2, 16, "#e8a0a0", "#f4f0e8")
    F(c, ell(470, ty - 5, 9, 7), "#58805a"); F(c, rect(476, ty - 8, 484, ty - 4), "#58805a"); F(c, line([(462, ty - 8), (470, ty - 14), (479, ty - 8)], 2), "#2a2a30")
    for x in (420, 520, 620):
        almofada_zabuton(c, x, GY + 14 if x == 520 else GY + 12, 44, "#a83a3a")
    # bule e xicaras
    for x in (550, 570):
        F(c, ell(x, ty - 1, 4, 3), "#f4f0e8")
    arq.pilar(c, 60, GY - 150, GY + 6, 20, "#5a3a22", False)
    arq.pilar(c, 980, GY - 150, GY + 6, 20, "#5a3a22", False)
    lanterna_papel(c, 160, 120, 12, "#ff7a40", fio=120, forca=0.4)
    lanterna_papel(c, 880, 120, 12, "#ff7a40", fio=120, forca=0.4)
    P(c, rect(0, 0, 1024, 30), "#3a2616", ld=(0, -1), tones=3)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_madeira(c, 8)


_ALV = ("#6A98D0", "#F8D8B8")
_NOI = ("#0A1030", "#2A3A60")
_POE = ("#4A4A90", "#FFD890")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#7A5A38", "#B88A50"), luz=("#FFE8B0", "#2A1A10"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFF0C0", tam=1.4, periodo=6)],
                    vivos=[vivo("FEIXE", "FUNDO", 100, 80, a=90, b=240, cor="#FFF0C0", n=1, alfa=0.2, seed=3),
                           vivo("FEIXE", "FUNDO", 500, 80, a=90, b=240, cor="#FFF0C0", n=1, alfa=0.18, seed=4)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_ALV, luz=("#FFE8B0", "#2A2A4A"),
                 emissores=[emissor("FOLHA", 24, 0, 0, 1024, 260, "#FFB8D0", "#FFD8E8", tam=2.0, periodo=10),
                            emissor("BRILHO", 30, 0, 120, 1024, 390, "#FFF0C0", tam=1.5, periodo=6),
                            emissor("VENTO", 6, 0, 120, 1024, 380, "#FFFFFF", tam=1.3, periodo=7, alfa=0.4)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=110, cor="#4A4A5A", n=4, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFF0E0", n=3, alfa=0.7, seed=5, periodo=50)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOI, luz=("#FFCF80", "#0A1030"),
                emissores=[emissor("VAGALUME", 8, 260, 100, 500, 330, "#FFF0A0", "#C8FF90", tam=1.3, periodo=10),
                           emissor("BRILHO", 18, 0, 60, 1024, 370, "#FFE8B0", tam=1.2, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 260, 70, a=240, b=250, cor="#A8B8FF", n=1, alfa=0.14, seed=3),
                       vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=260, cor="#DFE8FF", n=26, alfa=0.9, seed=2)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_POE, luz=("#FFC080", "#3A2438"),
                 emissores=[emissor("FOLHA", 20, 0, 0, 1024, 260, "#E8602A", "#F0A050", tam=2.0, periodo=10),
                            emissor("BRILHO", 26, 0, 120, 1024, 390, "#FFD8A0", tam=1.4, periodo=6)],
                 vivos=[vivo("COLUNA", "MEIO", 540, 320, a=60, b=10, cor="#F4F0E8", n=4, alfa=0.2, seed=6, periodo=5),
                        vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=100, cor="#4A2A3A", n=4, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FF8A7A", n=3, alfa=0.7, seed=6, periodo=50)]),
}
