"""Tema UNICORNIO ARCO-IRIS: campos e nuvens de arco-iris.  Trabalho = gazebo de colunas brancas no campo florido; Lazer = ilhas de nuvem com cachoeira e arco-iris;
Casa = chale de nuvem com janelas redondas e cama fofa; Comer = piquenique com toalha xadrez, cesta e arvore."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, book_rows, rock
from props_cenas_gato_uni import *
from mundo import YH
NOME = "Unicórnio Arco-íris"
PAL = dict(pedra="#d8c8f0", pedra_claro="#f4e8ff", piso="#7ac870", madeira="#c8a0d8", metal="#c8c8e8", ouro="#ffd870",
           luz="#fff8e0", luz2="#ffd8f0", tecido="#ff8ac8", neblina="#e8d8f8", folha="#5ac870")


def _ceu(c, seed=3, arco=True):
    ceus.degrade(c, [(0, "#4a90d8"), (170, "#6aaae6"), (300, "#a8bce0"), (448, "#c8b8d0")])
    ceus.nuvens(c, [(80, 70, 70, 16, "#e4e0f4"), (300, 50, 80, 16, "#e4e0f4"), (420, 140, 90, 18, "#ece0f4"), (200, 170, 70, 14, "#e4e0f4")], seed=seed)
    if arco:
        arco_iris(c, 256, 380, 230, 14, 0.5)
    ceus.silhueta(c, 345, 26, 36, "#78b868", "#60a058", haze=0.4, haze_cor="#c8c8e8", seed=seed + 2)
    ceus.silhueta(c, 390, 20, 28, "#58a058", "#489048", haze=0.2, haze_cor="#c8c8e8", seed=seed + 3)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (80, 330, 700, 1000, 1200):
        flor_alta(c, x, 470, rng.uniform(150, 240), ["#ff7aa8", "#ffe45a", "#c08aff", "#7ac8ff"][int(x) % 4], "#fff0a0", "#2a8a4a")
    for _ in range(30):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 420), rng.uniform(3, 7), hx(["#ffd8f0", "#fff8c0", "#d8f0ff"][int(rng.integers(0, 3))]), rng.uniform(.14, .3))


def _flores_chao(c, seed=3, n=70):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x = rng.uniform(0, 1024); y = rng.uniform(320, 440)
        c.L.fill(ell(x, y, 2.4, 2.4), hexa(["#ff7aa8", "#ffe45a", "#ffffff", "#c08aff"][int(rng.integers(0, 4))]))


# ---------------------------------------------------------------------------------------------- TRABALHO (gazebo)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    ceus.silhueta(c, 300, 30, 40, "#60a860", "#4a9850", haze=0.3, haze_cor="#c8c8e8", seed=4)
    arvore(c, 120, 346, 190, "copa", "#8a6a5a", "#58b868", "#78d888"); arvore(c, 680, 346, 170, "copa", "#8a6a5a", "#58b868", "#78d888")
    c.L.paint(rect(300, 20, 470, 40), hx("#d0c0e8"), ld=(0, -1), tones=3)
    for x in (300, 470): coluna_marmore(c, x, 20, 346, 20, "#d8c8f0", "#e8b848")
    c.L.paint(poly([(280, 24), (385, -30), (490, 24)]), hx("#ffb8d8"), ld=(-0.5, -1), tones=4)
def t_chao(c): chaos.terreno(c, "#58b058", "#3a9048", "grama", seed=3, amp=10, rim="#d8ffa0"); _flores_chao(c, 3)
def t_meio(c):
    luz_sol(c, 300, 40, "#fff0d0", 0.5)
    ty = mesa(c, 770, GY + 4, w=190, h=40, tampo="#c8b0e0", perna="#9070c0", toalha="#e8a8d0")
    pergaminho(c, 730, ty, 28); livro_aberto(c, 790, ty - 2, 40, luz="#fff8e0", forca=0.3); jarra(c, 840, ty, 16, "#ff9ac8")
    cadeira(c, 690, GY + 4, 1, "#c8a0d8")
    for x in (140, 250): flor_alta(c, x, GY + 6, 70, ["#ff7aa8", "#c08aff"][x % 2], "#fff0a0")
    moita_flor(c, 330, GY + 6, 56, 30, "#4ac870", "#ff7aa8", seed=2); moita_flor(c, 950, GY + 6, 56, 30, "#4ac870", "#ffe45a", seed=4)
    pedestal(c, 70, GY + 4, 40, 30, "#d8c8f0"); cristal_flutuante(c, 70, GY - 60, 26, "#ff9ad8")
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (ilhas de nuvem)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    ceus.nuvens(c, [(100, 100, 70, 20, "#ffffff"), (400, 60, 90, 22, "#fff0ff"), (640, 160, 80, 20, "#ffffff"), (250, 230, 100, 24, "#ffffff")], seed=3)
    ceus.ilhas(c, [(180, 160, 70), (560, 110, 80)], cor="#c8a8e8", topo="#7ad070", luz=(0.6, -0.6), cascata="#c8f0ff")
    arco_iris(c, 384, 345, 270, 15, 0.6)
    for x in (110, 620): nuvem_prop(c, x, 300, 70, "#e4e0f4", "#a898d8")
def l_chao(c): chaos.piso_nuvem(c, "#d8d0f0", "#8878c0", seed=4, rim="#ffffff")
def l_meio(c):
    luz_sol(c, 300, 40, "#fff0d0", 0.5)
    cachoeira(c, 160, GY - 150, GY + 4, 24, "#d8f4ff", True, "#8ac8f0"); nuvem_prop(c, 160, GY - 150, 50, "#e4e0f4", "#a898d8")
    for x in (400, 900): nuvem_prop(c, x, GY - 10, 44, "#e4e0f4", "#a898d8")
    cristal_flutuante(c, 600, GY - 120, 30, "#ff9ad8"); cristal_flutuante(c, 800, GY - 160, 26, "#7ac8ff")
    estrela_chao(c, 500, GY + 8, 5, "#fff2a0"); estrela_chao(c, 700, GY + 12, 4, "#ffd8f0")
    banco(c, 960, GY + 4, 70, "#c8a0d8"); flor_alta(c, 300, GY + 6, 56, "#ff7aa8", "#fff0a0")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (chale de nuvem)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#d890c8", "#b870a8", seed=3, ruido=0.4, listras=32)
    for x0 in (90, 520): arq.janela(c, x0, 60, 250, 120, estilo="redonda", cor="#c8a0d8", vidro=None)
    arq.rodape(c, 316, 345, "#a870b8")
    for x in range(40, 768, 90): c.L.fill(line([(x, 0), (x, 40 + (x * 7) % 40)], 1), (160, 120, 180)); c.L.fill(poly([(x, 52 + (x * 7) % 40), (x + 6, 40 + (x * 7) % 40), (x - 6, 40 + (x * 7) % 40)]), hx("#ffe45a"))
    for x in (30, 380, 744): arq.pilastra(c, x, 0, 345, 12, cor="#b890d0")
def c_chao(c): chaos.tabuas(c, "#c898c0", seed=3, tile=260); tapete_redondo(c, 512, 410, 250, 24, "#e86aa8", "#f0d070")
def c_meio(c):
    cama(c, 220, GY + 4, 170, estrutura="#c8b0e0", colcha="#e86aa8", travesseiro="#e8e0f4", altura=34, dossel=True)
    nuvem_prop(c, 800, GY - 30, 70, "#e4e0f4", "#b8a0d8"); nuvem_prop(c, 870, GY - 14, 54, "#e4e0f4", "#b8a0d8")
    pedestal(c, 960, GY + 4, 40, 30, "#b8a0d8"); orbe(c, 960, GY - 50, 10, "#ff9ad8")
    novelo(c, 640, GY + 8, 9, "#7ac8ff"); cesta(c, 100, GY + 6, 34, 22, "#e8b8d0")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (piquenique)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    ceus.silhueta(c, 300, 28, 40, "#60a860", "#4a9850", haze=0.3, haze_cor="#c8c8e8", seed=7)
    arvore(c, 100, 346, 240, "copa", "#8a6a5a", "#58b868", "#78d888"); arvore(c, 640, 346, 210, "copa", "#8a6a5a", "#58b868", "#78d888")
    arvore(c, 400, 346, 150, "cerejeira", "#8a6a5a", "#ff9ac8", "#ffc8e0")
    _flores = np.random.default_rng(5)
    for x in range(10, 768, 36): flor_alta(c, x, 346, _flores.uniform(18, 40), ["#ff7aa8", "#ffe45a", "#c08aff", "#7ac8ff"][x % 4], "#fff0a0")
def m_chao(c): chaos.terreno(c, "#58b058", "#3a9048", "grama", seed=5, amp=8, rim="#d8ffa0"); _flores_chao(c, 5)
def m_meio(c):
    luz_sol(c, 300, 40, "#fff0d0", 0.5)
    toalha_chao(c, 780, GY + 14, 240, 26, "#e8506a", "#e8e0f0")
    cesta(c, 700, GY - 10, 40, 28, "#c8a068"); fruta(c, 760, GY - 8, 6, "#e03a4a"); fruta(c, 780, GY - 8, 6, "#ffd040"); fruta(c, 800, GY - 8, 6, "#8ad050")
    tigela(c, 850, GY - 8, 16, "#e8e0f0", "#ff9ac8"); pao(c, 880, GY - 6, 14); jarra(c, 830, GY - 10, 14, "#7ac8ff")
    cesta(c, 120, GY + 6, 34, 22, "#c8a068"); novelo(c, 160, GY + 6, 8, "#ff9ac8")
    moita_flor(c, 300, GY + 6, 56, 30, "#4ac870", "#ffe45a", seed=2)
    banco(c, 960, GY + 4, 70, "#c8a0d8")
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_DIA = ("#78B8F0", "#F8E8D0")
def _br(n=30): return emissor("BRILHO", n, 0, 60, 1024, 380, "#FFFFFF", "#FFD8F0", tam=1.5, periodo=6)
def _bor(): return emissor("VAGALUME", 10, 24, 160, 1000, 390, "#FF9AD8", "#7AC8FF", tam=1.6, periodo=11, frente=True)
def _nuv(): return vivo("NUVENS", "LONGE", 0, 50, a=512, b=120, cor="#E4E0F4", n=4, alfa=0.8, seed=3, periodo=40)
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_DIA, luz=("#FFF8E0", "#6A3A8A"),
                    emissores=[_br(), _bor()], vivos=[_nuv(), vivo("FEIXE", "FUNDO", 330, 0, a=90, b=340, cor="#FFF8C0", n=1, alfa=0.2, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=("#FFF8E0", "#6A3A8A"),
                 emissores=[_br(40), _bor()], vivos=[_nuv(), vivo("NUVENS", "FUNDO", 0, 80, a=768, b=200, cor="#FFFFFF", n=3, alfa=0.6, seed=4, periodo=30), vivo("SOBE", "MEIO", 120, 220, a=70, b=170, cor="#FFFFFF", n=8, alfa=0.5, seed=6, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_DIA, luz=("#FFF8E0", "#6A3A8A"),
                emissores=[_br(26)], vivos=[vivo("FEIXE", "FUNDO", 110, 60, a=120, b=290, cor="#FFF8C0", n=1, alfa=0.2, seed=3), vivo("FEIXE", "FUNDO", 540, 60, a=120, b=290, cor="#FFF8C0", n=1, alfa=0.2, seed=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_DIA, luz=("#FFF8E0", "#6A3A8A"),
                 emissores=[_br(), _bor(), emissor("FOLHA", 10, 0, 0, 1024, 220, "#FF9AC8", "#FFC8E0", tam=2.0, periodo=10, frente=True)], vivos=[_nuv(), vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#6A4A8A", n=4, seed=4)]),
}
