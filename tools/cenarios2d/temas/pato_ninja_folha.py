"""Tema PATO NINJA DA FOLHA: vila ninja na floresta, telhados, lamparinas.  Trabalho = pavilhao de missoes; Lazer = telhados da vila ao anoitecer;
Casa = quarto ninja com lua; Comer = barraca de macarrao no beco da vila."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import tronco_gigante, folhagem_frente
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Ninja da Folha"
PAL = dict(pedra="#5a5a5e", pedra_claro="#8a8a8a", piso="#5a4a3a", madeira="#5a3a22", metal="#9aa4b4", ouro="#d8a040",
           luz="#ffb870", luz2="#ff7a40", tecido="#c83a2a", neblina="#c8704a", folha="#3a8a3a", folha2="#6ab050")


def _ceu_anoitecer(c):
    ceus.degrade(c, [(0, "#2a2a6a"), (110, "#7a4a8a"), (210, "#e8705a"), (290, "#ffb070"), (448, "#3a2a3a")])
    ceus.estrelas(c, 50, 120, ("#ffffff", "#ffe8d0"), grandes=1, seed=4)
    ceus.nuvens(c, [(110, 130, 80, 12, "#c85a7a"), (380, 110, 70, 12, "#d8708a")], seed=3)
    ceus.astro(c, 400, 90, 20, "#ffe8c0", brilho=0.7, seed=3)
    ceus.silhueta(c, 318, 60, 50, "#6a3a5a", "#522a46", haze=0.4, haze_cor="#f08a6a", seed=3)
    ceus.arvores_silh(c, 372, "#2a1a3a", n=22, h=(100, 200), larg=(34, 56), seed=6)
    ceus.torres(c, [(60, 30, 40, "ponta"), (150, 24, 30, "ponta"), (330, 28, 36, "ponta")], 372, "#1a1020", "#1a1020", "#ffb870")


def _ceu_noite_vila(c):
    ceus.degrade(c, [(0, "#0a0a2a"), (150, "#1e1a4a"), (290, "#3a2a5a"), (448, "#1a1230")])
    ceus.estrelas(c, 150, 260, ("#cfe0ff", "#ffffff"), grandes=3, seed=6)
    ceus.astro(c, 120, 100, 30, "#fff0d0", brilho=0.9, seed=3)
    ceus.silhueta(c, 320, 60, 50, "#1a1230", "#120c24", haze=0.3, haze_cor="#4a2a6a", seed=5)
    ceus.arvores_silh(c, 380, "#0e0a1e", n=20, h=(100, 200), larg=(34, 56), seed=8)
    ceus.torres(c, [(260, 40, 50, "ponta"), (350, 30, 36, "ponta"), (420, 36, 44, "ponta")], 384, "#0e0a1e", "#0e0a1e", "#ffb870")


def _frente_vila(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (30, 1250):
        c.L.paint(rect(x - 10, 0, x + 10, 448), hx("#1a0e08"), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    folhagem_frente(c, rng, "#122a16", 10)
    for x in (130, 1150):
        c.L.paint(ell(x, 484, 84, 46), hx("#12081a"), ld=(0, -1), tones=3, grain=0.3, seed=int(x))
    for _ in range(20):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 6), hx("#ffc880"), rng.uniform(0.1, 0.26))
    for x, y in ((240, 80), (1050, 70)):
        lanterna_papel(c, x, y, 14, "#ff6a40", fio=y, luz=False)


# ================================================================================================ TRABALHO
def t_longe(c):
    _ceu_anoitecer(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#6a3a22", larg=26, seed=4)
    arq.teto_escuro(c, 70, 0.5)
    quadro_missoes(c, 70, 80, 220, 150)
    arq.janela(c, 360, 70, 250, 120, estilo="arco", cor="#3a2616", vidro=None)
    arq.parede_shoji(c, 520, 90, 740, 300, "#3a2616", "#f0e0c0", 34, luz_interna="#ffb870")
    for x in (20, 330, 500, 750):
        arq.pilastra(c, x - 6, 0, 345, 14, cor="#3a2616")
    estandarte(c, 300, 14, 26, 70, "#c83a2a", "#f0e0c0", "estrela") if False else None
    for x in (150, 440, 640):
        lanterna_papel(c, x, 40, 11, "#ff7a40", fio=40, forca=0.4)
    arq.rodape(c, 322, 345, "#3a2616")
    lambril(c, 262, 345, "#4a2a18", "ripado", seed=3)
    friso_topo(c, 0, 14, "#3a2616", "#c8903a")
    prateleira(c, 60, 250, 150, ("pilha_livros", "vaso", "caneca", "caixa"), "#3a2616")
    prateleira(c, 590, 66, 150, ("livro", "relogio", "frasco", "vela"), "#3a2616")
    quadro_grupo(c, 232, 30, ("paisagem", "abstrato"), "#c8903a", 0.9)
    enso(c, 650, 180, 26, "#1a1a22", "#e8dcc0")
    luz_janela(c, 435, 130, 110, "#7a8ad8", 0.4)
    luz_janela(c, 630, 195, 90, "#ffb870", 0.5)
    canto_teia(c, 12, 4, 1, 36)


def t_chao(c):
    chaos.tabuas(c, "#7a5030", seed=7, tile=280)
    tapete_tema(c, 340, 436, 300, 740, "persa", "#a82a2a", "#d8a040", "#6a1218")
    desgaste_piso(c, "#1a0e08", 0.25, seed=4)


def t_meio(c):
    L = c.L
    ty = mesa(c, 220, GY + 6, w=210, h=42, tampo="#6a4428", perna="#3a2616")
    pergaminhos_pilha(c, 170, ty + 2, 4)
    pergaminho(c, 240, ty - 1, 28)
    F(c, rect(270, ty - 8, 276, ty), "#c83a2a"); F(c, ell(273, ty - 9, 5, 3), "#c83a2a")
    cadeira(c, 330, GY + 6, -1, "#6a4428", 58)
    rack_katanas(c, 780, GY + 6, 2, 80)
    barril(c, 880, GY + 8, 26, 34, "#6a4428")
    andon(c, 940, GY + 8, 46, "#ffb870", 0.4)
    pergaminhos_pilha(c, 640, GY + 8, 5)
    miudeza(c, "vela", 205, ty, "#e8dcc0"); miudeza(c, "xicara", 255, ty)
    miudeza(c, "cartas", 700, GY + 6)
    planta_vaso(c, 960, GY + 8, 58, "bonsai")
    sombra_chao(c, [(220, GY + 8, 110), (780, GY + 8, 50), (880, GY + 10, 30)])
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_vila(c, 5)
    frente_cortina(c, "#5a1a22", "#c8903a", 90) if False else None
    frente_pilares(c, "#241408", 22, True)


# ================================================================================================ LAZER: telhados
def l_longe(c):
    _ceu_noite_vila(c)


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 300, "#1a1230", n=14, h=(120, 220), larg=(40, 70), seed=4)
    # casas da vila em degraus
    for x, w, h in ((60, 110, 110), (240, 100, 90), (540, 120, 120), (690, 90, 90)):
        casa_vila(c, x, 304, w, h, "#4a3a4a", "#2a2a40", "#ffb870", 2, seed=x)
    pagode(c, 400, 304, 100, 4, "#6a2a2a", "#1e1e32", "#d8a040", 30, "#ffd890", seed=2)
    lamparinas_cordao(c, 0, 768, 70, 12, 24, "#ff6a40", 0.3)
    lamparinas_cordao(c, 100, 668, 120, 9, 18, "#ffa050", 0.3)
    c.luz(60 + 55, 250, 100, hexa("#ffb870"), 0.5, "PULSO") if False else None
    luz_janela(c, 130, 250, 100, "#ffb870", 0.5)
    luz_janela(c, 600, 250, 100, "#ffb870", 0.5)
    luz_janela(c, 450, 220, 120, "#ffd890", 0.55)
    friso_topo(c, 0, 10, "#1e1e32", "#d8a040") if False else None


def l_chao(c):
    chaos.lajes(c, "#4a5a78", tile=70, seed=6, haze=("#1a1230", 0.45, 60), joint=0.5)
    c.L.paint(rect(0, YH, 1024, YH + 10), hx("#2a3248"), ld=(0, -1), tones=3)
    chao_detalhes(c, "folhas", seed=6, n=0.7)
    desgaste_piso(c, "#0a0818", 0.22, seed=6)


def l_meio(c):
    L = c.L
    # cumeeira lateral
    lanterna_pedra(c, 110, GY - 6, 44, "#6a6a7a", "#ffb870", 0.45)
    for x in (270, 800):
        P(c, rect(x - 10, GY - 50, x + 10, GY + 8), "#4a3a2a", ld=(-1, 0), tones=3)
        P(c, poly([(x - 16, GY - 50), (x, GY - 66), (x + 16, GY - 50)]), "#2a2a3a", ld=(0, -1), tones=3)
    boneco_treino(c, 930, GY + 8, 90, "#6a5030")
    for k in range(3):
        F(c, line([(450 + k * 40, GY + 10), (452 + k * 40, GY - 14)], 2), "#4a3a2a")
        F(c, poly([(447 + k * 40, GY - 14), (455 + k * 40, GY - 14), (451 + k * 40, GY - 26)]), "#aab4c4")
    estandarte(c, 640, GY - 60, 20, 70, "#c83a2a", "#f0e0c0", "lua")
    miudeza(c, "caixa", 340, GY + 8); miudeza(c, "garrafa", 372, GY + 8)
    miudeza(c, "pote", 720, GY + 8)
    planta_vaso(c, 60, GY + 8, 55, "bonsai")
    sombra_chao(c, [(110, GY + 8, 40), (270, GY + 8, 30), (800, GY + 8, 30), (930, GY + 10, 50)])
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_vila(c, 6)
    frente_galhos(c, "#1a1228", 4, "#2a1a3a", 3)


# ================================================================================================ CASA: quarto ninja
def c_longe(c):
    _ceu_noite_vila(c)


def c_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#7a5a3a", larg=34, seed=9)
    arq.teto_escuro(c, 70, 0.5)
    arq.janela(c, 310, 60, 270, 130, estilo="redonda", cor="#3a2616", vidro=None, grade=True, peitoril=False)
    for x in (20, 250, 520, 740):
        arq.pilastra(c, x - 6, 0, 345, 14, cor="#3a2616")
    kakejiku(c, 110, 90, 50, 130)
    # shurikens decorativos na parede (genericos)
    for (x, y) in ((560, 120), (610, 150), (660, 120)):
        pts = []
        for k in range(8):
            a = k * math.pi / 4; rr = 14 if k % 2 == 0 else 5
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        F(c, poly(pts), "#aab4c4"); F(c, ell(x, y, 3, 3), "#2a2a32")
    F(c, rect(540, 100, 690, 104), "#3a2616")
    arq.rodape(c, 322, 345, "#3a2616")
    lambril(c, 262, 345, "#3a2616", "painel", seed=5)
    friso_topo(c, 0, 12, "#3a2616", "#c8903a")
    prateleira(c, 150, 220, 130, ("vaso", "livro", "relogio"), "#3a2616") if False else None
    prateleira(c, 700, 240, 60, ("vaso", "pote"), "#3a2616")
    quadro_grupo(c, 420, 215, ("paisagem", "retrato"), "#c8903a", 0.8) if False else None
    luz_janela(c, 445, 125, 100, "#7a8ad8", 0.45)
    poeira_feixe(c, [(380, 60), (420, 60), (520, 340), (380, 340)], "#aab8f0", 0.12)
    canto_teia(c, 740, 4, -1, 34)


def c_chao(c):
    piso_tatame2(c, "#a8822e", "#2a2010", seed=7, haze=("#1a1230", 0.3, 60))
    tapete_tema(c, 345, 410, 400, 640, "oval", "#6a2a3a", "#d8a040", "#2a1018")
    desgaste_piso(c, "#10080a", 0.2, seed=7)


import math


def c_meio(c):
    L = c.L
    futon(c, 200, GY + 8, 170, "#e8e0d0", "#6a2a3a")
    andon(c, 360, GY + 8, 50, "#ffb870", 0.5)
    katana_kake(c, 790, GY + 6)
    mesa_baixa(c, 620, GY + 8, 100, 20, "#6a4428", "#3a2616")
    almofada_zabuton(c, 560, GY + 12, 38, "#c83a2a"); almofada_zabuton(c, 690, GY + 12, 38, "#c83a2a")
    # armario de madeira
    P(c, rect(880, GY - 110, 980, GY + 6), "#5a3a22", ld=(-0.4, -0.8), tones=4, grain=0.3, seed=3)
    F(c, rect(928, GY - 108, 931, GY + 4), "#2a1810")
    F(c, ell(922, GY - 50, 2, 2), "#d8a040"); F(c, ell(937, GY - 50, 2, 2), "#d8a040")
    miudeza(c, "livro", 330, GY + 8); miudeza(c, "vela", 640, GY + 8, "#e8dcc0") if False else None
    planta_vaso(c, 850, GY + 8, 50, "samambaia") if False else None
    sombra_chao(c, [(200, GY + 8, 90), (360, GY + 8, 30), (930, GY + 8, 50)])
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_vila(c, 7)
    frente_pilares(c, "#241408", 20, True)


# ================================================================================================ COMER: barraca de macarrão
def m_longe(c):
    _ceu_noite_vila(c)


def m_fundo(c):
    L = c.L
    for x, w, h in ((60, 120, 130), (220, 100, 100), (660, 110, 120)):
        casa_vila(c, x, 304, w, h, "#7a5a40", "#2a2a40", "#ffb870", 2, seed=x + 1)
    lamparinas_cordao(c, 0, 768, 60, 14, 28, "#ff6a40", 0.35)
    for x in (390, 470):
        P(c, rect(x - 5, 180, x + 5, 304), "#3a2616", ld=(-1, 0), tones=3)
    lamparinas_cordao(c, 330, 540, 120, 5, 20, "#ffa050", 0.3)
    luz_janela(c, 120, 255, 100, "#ffb870", 0.5)
    luz_janela(c, 275, 250, 90, "#ffb870", 0.45)
    luz_janela(c, 715, 255, 100, "#ffb870", 0.5)
    luz_janela(c, 430, 250, 110, "#ff9a60", 0.5)


def m_chao(c):
    chaos.lajes(c, "#6a5a4a", tile=80, seed=8, haze=("#1a1230", 0.4, 60), joint=0.5)
    chao_detalhes(c, "terra", seed=8, n=0.6)
    desgaste_piso(c, "#0a0818", 0.22, seed=8)


def m_meio(c):
    L = c.L
    barraca_macarrao(c, 700, GY + 8, 230)
    for x in (610, 680, 750, 810):
        banqueta(c, x, GY + 12, "#8a5a30")
    ty = GY - 34
    barril(c, 150, GY + 8, 28, 36, "#6a4428"); barril(c, 190, GY + 8, 24, 30, "#5a3a22")
    caixote(c, 100, GY + 8, 34, 28, "#8a6238")
    andon(c, 300, GY + 8, 46, "#ff9a60", 0.4)
    for k in range(3):
        F(c, ell(420 + k * 8, GY + 10, 4, 2), "#e8d8a0")
    miudeza(c, "garrafa", 250, GY + 8); miudeza(c, "bule", 540, GY + 8) if False else None
    planta_vaso(c, 60, GY + 8, 52, "bonsai") if False else None
    sombra_chao(c, [(150, GY + 8, 60), (700, GY + 8, 140), (960, GY + 8, 30)])
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_vila(c, 8)
    frente_galhos(c, "#1a1228", 5, "#2a1a3a", 3)


_ANO = ("#2A2A6A", "#FFB070")
_NOI = ("#0A0A2A", "#3A2A5A")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_ANO, luz=("#FFB870", "#1A0E18"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFD8A0", tam=1.4, periodo=6),
                               emissor("FOLHA", 8, 0, 0, 1024, 100, "#6AB050", "#A0D070", tam=1.8, periodo=9, frente=True)],
                    vivos=[vivo("FEIXE", "FUNDO", 380, 70, a=80, b=250, cor="#FFB870", n=1, alfa=0.2, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOI, luz=("#FFB870", "#0E0A20"),
                 emissores=[emissor("VAGALUME", 14, 24, 150, 1000, 390, "#FFD890", "#FFA050", tam=1.4, periodo=12, frente=True),
                            emissor("FOLHA", 12, 0, 0, 1024, 200, "#6AB050", "#A0D070", tam=1.8, periodo=9),
                            emissor("BRILHO", 26, 0, 60, 1024, 390, "#FFD8A0", tam=1.4, periodo=6)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=280, cor="#DFE8FF", n=36, alfa=0.9, seed=2),
                        vivo("NUVENS", "LONGE", 0, 80, a=512, b=100, cor="#3A2A5A", n=2, alfa=0.7, seed=5, periodo=60)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOI, luz=("#FFB870", "#0E0A20"),
                emissores=[emissor("VAGALUME", 6, 300, 100, 520, 320, "#FFF0A0", "#C8FF90", tam=1.3, periodo=10),
                           emissor("BRILHO", 18, 0, 60, 1024, 370, "#FFD8A0", tam=1.2, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 310, 60, a=130, b=270, cor="#B8C0FF", n=1, alfa=0.16, seed=3),
                       vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=260, cor="#DFE8FF", n=26, alfa=0.9, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_NOI, luz=("#FF9A50", "#0E0A20"),
                 emissores=[emissor("VAPOR", 12, 600, 200, 800, 330, "#F4F0E8", tam=2.0, periodo=5, alfa=0.5),
                            emissor("BRILHO", 22, 0, 60, 1024, 380, "#FFD8A0", tam=1.3, periodo=6)],
                 vivos=[vivo("COLUNA", "MEIO", 700, 330, a=100, b=16, cor="#F4F0E8", n=6, alfa=0.25, seed=6, periodo=5),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=260, cor="#DFE8FF", n=26, alfa=0.9, seed=4)]),
}
