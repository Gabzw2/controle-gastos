"""Tema CORUJA CLASSICA: biblioteca no oco da arvore.  Trabalho = biblioteca de tronco com escada e globo; Lazer = jardim de leitura ao por do sol;
Casa = ninho no oco com cama de penas; Comer = mesa de cha sobre um galho com bandeirolas."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props import book_rows
from props_cao_coruja import *

NOME = "Coruja Clássica"
PAL = dict(pedra="#6a5a48", pedra_claro="#a89878", piso="#7a5a3a", madeira="#6a4a30", metal="#c8a850", ouro="#e8c060",
           luz="#ffd890", luz2="#ffb060", tecido="#8a3a3a", neblina="#3a2a1e", folha="#5a8a3a")
_ESP = ("#1A1208", "#4A3420")


def _copa(c, tom="dia", seed=3):
    if tom == "por":
        ceus.degrade(c, [(0, "#3a3a7a"), (120, "#c8607a"), (260, "#f0a050"), (448, "#f8d890")])
        ceus.astro(c, 330, 210, 50, "#fff0b0", brilho=0.8, seed=2)
        ceus.silhueta(c, 330, 36, 40, "#6a4a6a", "#4a3458", haze=0.4, haze_cor="#f0a060", seed=seed)
        ceus.arvores_silh(c, 392, "#3a2a40", n=14, h=(60, 120), larg=(26, 44), seed=seed)
    else:
        ceus.degrade(c, [(0, "#2a2a1a"), (200, "#4a3a22"), (448, "#6a4a2a")])


def _fr(c, tipo="galhos", seed=3, cor="#1a1008", cor2="#3a2410", glow="#ffd890"):
    frente_bordas(c, tipo, seed=seed, cor=cor, cor2=cor2, n_glow=12, glow=glow)


# ---------------------------------------------------------------- TRABALHO: biblioteca no tronco, com escada e porta redonda
def t_longe(c):
    _copa(c, "dia")


def t_fundo(c):
    L = c.L
    parede_casca(c, 0, 345, "#4a3422", "#e8c060", seed=4, veias=1, estria=0.8)
    arq.teto_escuro(c, 90, 0.55)
    # estantes embutidas curvas dos dois lados e porta redonda no centro-direita
    for x0, x1 in ((10, 230), (500, 750)):
        L.paint(rect(x0 - 6, 30, x1 + 6, 330), hx("#2a1a10"), ld=(-1, 0), tones=3)
        book_rows(L, x0, 40, x1, 330, 7, np.random.default_rng(x0), shelf="#2a1a10")
    arq.janela(c, 290, 60, 240, w=90, estilo="redonda", vidro="#ffd890") if False else None
    porta = ell(384, 240, 48, 70)
    L.cut(porta)
    L.paint(ell(384, 240, 56, 78) & ~porta, hx("#6a4a2a"), ld=(-0.4, -0.9), tones=4, grain=0.4, seed=3)
    L.fill(ell(384, 240, 48, 70) & ~porta, hx("#ffd890"))
    lampada_lua(c, 330, 96, 12, "#ffd890", 60)
    lampada_lua(c, 440, 96, 12, "#ffd890", 60)
    arq.rodape(c, 322, 345, "#2a1a10")


def t_chao(c):
    chaos.tabuas(c, "#6a4a2c", seed=4, tile=260, haze=("#2a1a10", 0.5, 60))
    chaos.tapete(c, y0=350, y1=426, x0=330, x1=700, cor="#7a2a2a", borda="#e8c060", faixa="#a84a3a", losango=("#e8c060", "#5a1a1a"), franjas="#e8c060")


def t_meio(c):
    L = c.L
    escada_biblioteca(c, 160, GY + 4, 170, 34)
    carrinho_livros(c, 280, GY + 4, 70, 56)
    globo(c, 700, GY + 4, 22)
    ty = mesa(c, 840, GY + 4, w=130, h=40, tampo="#7a5a3a", perna="#3a2418")
    livro_aberto(c, 840, ty - 2, 44, luz="#ffe8b0", forca=0.4)
    candelabro(c, 800, ty, 26, 2, forca=0.3)
    pilha_livros(c, 900, ty + 2, 3, 26, seed=5)
    poltrona(c, 960, GY + 4, 60, 58, "#6a2a2a")
    planta(c, 60, GY + 4, 40, "#7a5a3a", "#58a858", seed=2)
    pix.outline(L, 0.3)


def t_frente(c):
    _fr(c, "moveis", 4)


# ---------------------------------------------------------------- LAZER: jardim de leitura ao por do sol
def l_longe(c):
    _copa(c, "por", 5)


def l_fundo(c):
    L = c.L
    arvore(c, 120, 340, 230, "copa", "#3a2a1c", "#4a7a3a", "#6aa04a", seed=3)
    arvore(c, 640, 340, 200, "copa", "#3a2a1c", "#4a7a3a", "#6aa04a", seed=4)
    pergola(c, 400, 346, 220, 150, "#7a5a3a", "#3a8a4a", "#f08ab8")
    L.paint(rect(0, 340, 767, 356), hx("#3a5a2a"), ld=(0, -1), tones=3)


def l_chao(c):
    chaos.terreno(c, "#5a8a3a", "#3a6a2a", "grama", seed=31, amp=10, rim="#a8d060", pontos=("#e8d060", 30))
    chaos.pedras_caminho(c, y=410, x0=200, x1=860, passo=70, cor="#a89878", seed=3)


def l_meio(c):
    L = c.L
    banco(c, 160, GY + 4, 90, "#7a5a3a")
    livro_aberto(c, 160, GY - 26, 30, luz="#ffe8b0", forca=0.2)
    carrinho_livros(c, 290, GY + 4, 64, 56)
    cadeira_balanco(c, 760, GY + 4, "#7a5230", "#c8503a")
    ty = mesa_redonda(c, 880, GY + 4, 26, 34, "#e8d8b8", "#4a3a2a")
    bule_cha(c, 880, GY - 34, 7, "#e8d8b8")
    for x, col in ((60, "#f08ab8"), (90, "#f0d040"), (930, "#f08ab8"), (990, "#ffffff")):
        flor_luz(c, x, GY + 8, 22, col, luz=False)
    bandeirolas(c, 600, 1000, 110, 22, 10) if False else None
    pix.outline(L, 0.3)


def l_frente(c):
    _fr(c, "folhas", 5, "#1a2a10", "#2a4018", "#ffd890")


# ---------------------------------------------------------------- CASA: ninho no oco
def c_longe(c):
    _copa(c, "dia")


def c_fundo(c):
    L = c.L
    parede_casca(c, 0, 345, "#5a4028", "#ffd890", seed=8, veias=1)
    arq.teto_escuro(c, 100, 0.6)
    hole = ell(560, 150, 90, 100)
    L.cut(hole)
    L.paint(ell(560, 150, 102, 112) & ~hole, hx("#7a5a3a"), ld=(-0.4, -0.9), tones=4, grain=0.5, seed=2)
    L.fill(ell(560, 150, 92, 102) & ~hole, hx("#e8a860"))
    quadro(c, 150, 130, 54, 40, "#c8a85a", "paisagem", ("#78b8e8", "#4a8a4a"))
    quadro(c, 240, 150, 30, 40, "#c8a85a", "retrato", seed=2)
    abajur(c, 330, 330, 40) if False else None
    prateleira(c, 190, 250, 140, "#4a3220", "potes", seed=3)
    arq.rodape(c, 322, 345, "#3a2418")


def c_chao(c):
    chaos.tabuas(c, "#7a5a38", seed=6, tile=300, haze=("#2a1a10", 0.5, 60))
    chaos.tapete(c, y0=352, y1=428, x0=90, x1=470, cor="#8a4a2a", borda="#ffd890", faixa="#b86a3a", losango=("#ffd890", "#5a2a1a"), franjas="#ffd890")


def c_meio(c):
    L = c.L
    ninho(c, 240, GY + 10, 260, 60, "#8a6a3a", "#f0e8d8", "#e8d8b0")
    L.paint(ell(210, GY - 20, 74, 12), hx("#d8b878"), ld=(0, -1), tones=3, grain=0.3, seed=3)
    abajur(c, 420, GY + 4, 56)
    poltrona(c, 740, GY + 4, 66, 62, "#3a5a6a")
    ty = mesa_baixa(c, 870, GY + 4, 70, 26, "#7a5a3a", "#3a2418")
    xicara(c, 860, ty, 5, "#f0e8d8", "#5a3a22")
    pilha_livros(c, 600, GY + 4, 5, 34, seed=7)
    planta(c, 970, GY + 4, 56, "#7a5a3a", "#58a858", seed=4)
    pix.outline(L, 0.3)


def c_frente(c):
    _fr(c, "cortina", 6, "#2a1008", "#4a2410", "#ffd890")


# ---------------------------------------------------------------- COMER: cha sobre um galho
def m_longe(c):
    _copa(c, "por", 9)


def m_fundo(c):
    L = c.L
    galho(c, [(-10, 80), (200, 60), (460, 90), (780, 50)], w=30, cor="#3a2a1c", folhas=("#3a6a2a", "#5a8a3a"), seed=11)
    galho(c, [(780, 250), (600, 230), (420, 260)], w=22, cor="#3a2a1c", folhas=("#3a6a2a", "#5a8a3a"), seed=12)
    bandeirolas(c, 60, 700, 120, 26, 14)
    for x, y in ((140, 200), (600, 170)):
        lanterna_papel(c, x, y, 11, "#ffb060", fio=y - 70)
    L.paint(rect(0, 340, 767, 358), hx("#4a341e"), ld=(0, -1), tones=3, grain=0.4, seed=4)


def m_chao(c):
    chao_casca(c, "#6a4a30", "#e8c060", seed=9, amp=8, rim="#c8a060")


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 4, w=290, h=40, tampo="#7a5a3a", perna="#3a2418", toalha="#f4ecd8")
    bolo_prato(c, 520, ty, 38)
    bule_cha(c, 440, ty - 6, 9, "#e8d8b8")
    for x in (400, 470, 580, 640):
        xicara(c, x, ty + 2, 5, "#f0e8d8", "#6a3a22")
    for x in (590, 630):
        pao(c, x, ty + 2, 12)
    banco(c, 380, GY + 4, 80, "#7a5a3a"); banco(c, 660, GY + 4, 80, "#7a5a3a")
    arvore(c, 110, GY + 8, 240, "copa", "#3a2a1c", "#4a7a3a", "#6aa04a", seed=5)
    for x, col in ((820, "#f08ab8"), (850, "#f0d040"), (890, "#ffffff"), (940, "#f08ab8")):
        flor_luz(c, x, GY + 8, 20, col, luz=False)
    pix.outline(L, 0.3)


def m_frente(c):
    _fr(c, "folhas", 8, "#1a2a10", "#2a4018", "#ffd890")


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_ESP, luz=("#FFD890", "#1A1008"),
                    emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFD890", tam=1.3, periodo=6)],
                    vivos=[vivo("COLUNA", "MEIO", 520, 330, a=44, b=8, cor="#FFE8B0", n=4, alfa=0.14, seed=3, periodo=5)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_ESP, luz=("#FFC080", "#2A1A30"),
                 emissores=[emissor("FOLHA", 18, 0, 0, 1024, 300, "#8AB84A", "#E8C060", tam=1.6, periodo=14, frente=True),
                            emissor("VAGALUME", 10, 24, 200, 1000, 390, "#FFE8A0", "#FFB060", tam=1.3, periodo=12)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#F8C8A0", n=3, alfa=0.5, seed=5, periodo=50),
                        vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#3A2A40", n=4, alfa=0.9, seed=6)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_ESP, luz=("#FFD8A0", "#1A1008"),
                emissores=[emissor("BRILHO", 18, 0, 60, 1024, 370, "#FFD8A0", tam=1.3, periodo=6)],
                vivos=[vivo("COLUNA", "MEIO", 560, 330, a=44, b=8, cor="#FFE8B0", n=4, alfa=0.14, seed=4, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_ESP, luz=("#FFC080", "#2A1A30"),
                 emissores=[emissor("FOLHA", 14, 0, 0, 1024, 300, "#8AB84A", "#E8C060", tam=1.6, periodo=14, frente=True),
                            emissor("VAPOR", 6, 460, 300, 580, 340, "#FFF0D8", tam=1.8, periodo=5)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=100, cor="#3A2A40", n=3, alfa=0.9, seed=9),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#F8C8A0", n=3, alfa=0.5, seed=8, periodo=50)]),
}
