"""Tema CAO COPIADOR (vila ninja generica): Trabalho = sala de pergaminhos; Lazer = campo de treino na floresta;
Casa = sala japonesa com futon e jardim ao luar; Comer = barraca de lamen na vila a noite."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import tronco_gigante, raiz, folhagem_frente
from props import crystal, crystal_cluster, book_rows, rock
from props_cao_coruja import *
from props_cao_coruja_2 import *
from mundo import YH

NOME = "Cão Copiador"
PAL = dict(pedra="#6a6a70", pedra_claro="#aaaab0", piso="#b8c080", madeira="#6a4a2c", metal="#8a8a96", ouro="#d8b050",
           luz="#ffe8b0", luz2="#ffb050", tecido="#8a2a3a", neblina="#2a2a30", folha="#3a7a3a", folha2="#5aa04a")


def _ceu_treino(c):
    ceus.degrade(c, [(0, "#3a5a7a"), (150, "#8aa0b0"), (290, "#f0c890"), (380, "#d8b080"), (448, "#a89870")])
    ceus.nuvens(c, [(110, 90, 80, 14, "#f8e0c0"), (360, 70, 90, 16, "#f8e0c0")], seed=5)
    ceus.pico(c, 150, 160, 120, 380, "#6a7a8a", "#e8e8f0", seed=3, haze=0.45, haze_cor="#d8b898")
    ceus.pico(c, 400, 190, 110, 380, "#5a6a7a", None, seed=5, haze=0.4, haze_cor="#d8b898")
    ceus.arvores_silh(c, 392, "#3a5a42", n=22, h=(60, 120), larg=(20, 36), tipo="pinheiro", seed=3)
    ceus.arvores_silh(c, 430, "#2a4a32", n=16, h=(70, 140), larg=(24, 40), tipo="pinheiro", seed=6)


def _ceu_vila(c):
    ceus.degrade(c, [(0, "#0a0e22"), (170, "#1c2850"), (310, "#3a4a7a"), (448, "#4a4a6a")])
    ceus.estrelas(c, 80, 170, ("#dff0ff", "#ffffff"), grandes=2, seed=3)
    ceus.astro(c, 380, 80, 24, "#f4ecd0", brilho=0.55)
    ceus.silhueta(c, 340, 40, 40, "#1c2a48", "#14203a", haze=0.3, haze_cor="#3a4a7a", seed=7)
    ceus.torres(c, [(20, 40, 50, "ponta"), (90, 50, 40, "ponta"), (200, 36, 60, "ponta"), (300, 56, 44, "ponta"), (420, 44, 56, "ponta")], 392, "#10182c", "#10182c", janelas="#ffcf70")


def _frente(c, seed=3, tipo="folhas"):
    if tipo == "folhas":
        frente_bordas(c, "galhos", seed=seed, cor="#10281a", cor2="#1c4a2a", n_glow=12, glow="#fff0a0")
    elif tipo == "noite":
        frente_bordas(c, "galhos", seed=seed, cor="#080c18", cor2="#101a2c", n_glow=12, glow="#bfd0ff")
    else:
        frente_bordas(c, tipo, seed=seed, cor="#1c1210", cor2="#2e1c18", n_glow=8, glow="#ffd890")


# ------------------------------------------------------------------------------------------------ TRABALHO: sala de pergaminhos
def t_longe(c):
    _ceu_treino(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#4a3020", larg=26, seed=3)
    arq.teto_escuro(c, 80, 0.5)
    arq.parede_shoji(c, 250, 70, 520, 280, quadro="#2a1c12", papel="#f0e4c8", cel=30, luz_interna="#ffe0a0")
    for x, h in ((290, 120), (370, 90), (440, 140), (490, 100)):
        L.fill(line([(x, 280), (x, 280 - h)], 2) & rect(250, 70, 520, 280), hx("#6a8a4a"))
        for k in range(4):
            L.fill(ell(x + (8 if k % 2 else -8), 280 - h + k * 26 + 20, 9, 3) & rect(250, 70, 520, 280), hx("#6a8a4a"))
    rolo_parede(c, 130, 50, 36, 140, "#f0e4c8", "#4a3220", "#8a2a3a")
    rolo_parede(c, 640, 60, 36, 130, "#f0e4c8", "#4a3220", "#8a2a3a")
    lanterna_papel(c, 200, 64, 13, "#ffcf70", fio=64, forca=0.45)
    lanterna_papel(c, 570, 64, 13, "#ffcf70", fio=64, forca=0.45)
    for x in (230, 540):
        L.paint(rect(x - 5, 0, x + 5, 345), hx("#2a1c12"), ld=(-1, 0), tones=3)
    arq.rodape(c, 322, 345, "#2a1c12")


def t_chao(c):
    tatame(c, 0, 1024, 320, 448, "#b8c080", "#3a4a2a", 128)


def t_meio(c):
    L = c.L
    ty = mesa_baixa(c, 220, GY + 4, 170, 30, "#7a5a3a", "#4a3220")
    pergaminhos_pilha(c, 160, ty + 1, 4, 44)
    pergaminho(c, 240, ty, 36)
    vela(c, 280, ty, 14)
    xicara(c, 200, ty, 5, "#d8d0c0", "#4a6a3a")
    almofada(c, 130, GY + 12, 40)
    almofada(c, 310, GY + 12, 40)
    estante_pergaminhos(c, 850, GY + 3, 170, 130)
    vaso_ikebana(c, 700, GY + 4, 44)
    pergaminhos_pilha(c, 740, GY + 4, 3, 36)
    tigela_cao(c, 470, GY + 8, 20, "#8a2a3a", osso_=True)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5, "moveis")


# ------------------------------------------------------------------------------------------------ LAZER: campo de treino
def l_longe(c):
    _ceu_treino(c)


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 346, "#2a5a38", n=14, h=(160, 260), larg=(40, 64), tipo="pinheiro", seed=9)
    for x in (100, 330, 600, 740):
        tronco_gigante(c, x, 360, 22, 360, seed=int(x))
    cerca_bambu(c, 150, 330, 352, 40)
    cerca_bambu(c, 520, 700, 352, 40)
    L.paint(rect(342, 270, 350, 352), hx("#5a3c28"), ld=(-1, 0), tones=3)
    L.paint(rect(496, 270, 504, 352), hx("#5a3c28"), ld=(-1, 0), tones=3)
    L.paint(rect(332, 262, 514, 274), hx("#7a3a2a"), ld=(0, -1), tones=3)
    L.paint(rect(344, 282, 502, 288), hx("#7a3a2a"), ld=(0, -1), tones=3)
    lanterna_papel(c, 423, 300, 10, "#ffcf70", fio=0, forca=0.3)


def l_chao(c):
    chaos.terreno(c, "#8a7a52", "#5a6a3a", "terra", seed=12, amp=12, rim="#b8c070", pontos=("#6a8a4a", 40))
    c.L.paint(ell(520, 420, 300, 18), hx("#a8946a"), ld=(0, -1), tones=3, grain=0.3, seed=2)


def l_meio(c):
    L = c.L
    for x, h in ((120, 90), (170, 70), (220, 80)):
        tronco_treino(c, x, GY + 6, h, 9)
    boneco_treino(c, 330, GY + 6, 86)
    alvo_treino(c, 720, GY + 6, 70, 17)
    alvo_treino(c, 800, GY + 6, 58, 14)
    boneco_treino(c, 900, GY + 6, 80)
    bambu(c, 960, GY, 150, "#7a9a4a", 5, True, seed=3)
    rock(L, 600, GY + 12, 24, 11, "#7a7a70", 4)
    osso(c, 470, GY + 12, 14, ang=0.2)
    tigela_cao(c, 640, GY + 8, 16, "#8a8a96", osso_=False)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6, "folhas")


# ------------------------------------------------------------------------------------------------ CASA: sala japonesa
def c_longe(c):
    _ceu_vila(c)


def c_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#3a2818", larg=30, seed=5)
    arq.teto_escuro(c, 90, 0.6)
    for x0 in (30, 150, 420, 540):
        arq.parede_shoji(c, x0, 60, x0 + 110, 300, quadro="#1c1008", papel="#ecdcb8", cel=36, luz_interna="#ffd890")
    hole = rect(270, 60, 410, 300)
    L.cut(hole)
    L.paint(rect(262, 56, 418, 64), hx("#1c1008"), ld=(0, -1), tones=3)
    L.paint(rect(262, 296, 418, 304), hx("#1c1008"), ld=(0, -1), tones=3)
    # tokonoma
    L.paint_v(rect(660, 70, 750, 300), hx("#c8b080"), hx("#8a7048"), dither=False)
    L.paint(rect(650, 64, 760, 74), hx("#2a1c10"), ld=(0, -1), tones=3)
    L.paint(rect(650, 296, 760, 306), hx("#2a1c10"), ld=(0, -1), tones=3)
    rolo_parede(c, 705, 92, 40, 130, "#f0e4c8", "#2a1c10", "#6a2a2a")
    lanterna_papel(c, 330, 40, 12, "#ffcf70", fio=40, forca=0.4)
    lanterna_papel(c, 620, 40, 12, "#ffcf70", fio=40, forca=0.4)
    arq.rodape(c, 322, 345, "#1c1008")


def c_chao(c):
    tatame(c, 0, 1024, 320, 448, "#a8b078", "#2a3a1a", 128)


def c_meio(c):
    L = c.L
    futon(c, 170, GY + 6, 150, "#3a5a8a", "#f0e8d8")
    cama_cao(c, 310, GY + 10, 60, "#8a2a3a", "#f4e8d0", "redonda")
    vaso_ikebana(c, 705, GY + 4, 46)
    lanterna_pedra(c, 590, GY + 4, 50, "#7a7a82", "#ffcf80")
    ty = mesa_baixa(c, 850, GY + 4, 110, 26, "#6a4a2c", "#3a2818")
    bule_cha(c, 840, ty - 6, 8, "#4a6a5a")
    xicara(c, 870, ty, 5, "#d8d0c0", "#4a6a3a")
    almofada(c, 790, GY + 12, 38)
    almofada(c, 920, GY + 12, 38)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7, "moveis")


# ------------------------------------------------------------------------------------------------ COMER: barraca de lamen
def m_longe(c):
    _ceu_vila(c)


def m_fundo(c):
    L = c.L
    casa_vila(c, 90, 352, 150, 80, "#c8b890", "#3a2a1c", "#3a3040")
    casa_vila(c, 330, 352, 170, 90, "#d0c098", "#3a2a1c", "#3a3040", andar2=True)
    casa_vila(c, 590, 352, 140, 76, "#c8b890", "#3a2a1c", "#3a3040", andar2=False)
    casa_vila(c, 740, 352, 100, 70, "#c8b890", "#3a2a1c", "#3a3040", andar2=False)
    for x in (200, 450):
        lanterna_pedra(c, x, 352, 56, "#6a6a72", "#ffcf80", 0.35)
    for k, x in enumerate(range(30, 760, 90)):
        lanterna_papel(c, x, 46 + (k % 2) * 8, 10, "#e83a3a", fio=0, forca=0.25)
    L.fill(line([(0, 42), (400, 56), (767, 40)], 1), hx("#2a2a30"))


def m_chao(c):
    chaos.terreno(c, "#6a5a48", "#4a3a2c", "terra", seed=15, amp=8, rim="#9a8a68", pontos=("#8a7a5a", 60))
    chaos.pedras_caminho(c, 408, 40, 984, 60, "#8a8a94", seed=2)


def m_meio(c):
    L = c.L
    yatai(c, 740, GY + 4, 220, 126)
    noren(c, 740, GY - 126 + 18, 150, 36, "#c83a3a", n=3)
    for x in (650, 740, 830):
        banqueta(c, x, GY + 16, 34, "#5a3c28", "#4a3220")
    ty = GY - 38
    tigela_lamen(c, 700, ty, 8)
    tigela_lamen(c, 790, ty, 8)
    barril(c, 590, GY + 4, 32, 44, "#6a4a2c")
    caixote_frutas(c, 130, GY + 6, 50, 26, "#e8a030", folha="#3a8a3a")
    tigela_cao(c, 400, GY + 8, 20, "#c83a3a", osso_=True)
    lanterna_papel(c, 280, 130, 14, "#e83a3a", fio=130, forca=0.45)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8, "noite")


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#3A5A7A", "#B8C080"), luz=("#FFE8B0", "#1C1008"),
                    emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFE0A0", tam=1.3, periodo=6),
                               emissor("FAISCA", 6, 270, 290, 300, 330, "#FFC060", "#FF8030", tam=1.0, periodo=3.4)],
                    vivos=[vivo("FEIXE", "FUNDO", 330, 70, a=110, b=250, cor="#FFE8B0", n=1, alfa=0.25, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=("#3A5A7A", "#A89870"), luz=("#FFD8A0", "#14301A"),
                 emissores=[emissor("FOLHA", 14, 0, 0, 1024, 200, "#4A8A3A", "#8AC858", tam=2.0, periodo=10),
                            emissor("VENTO", 10, 0, 280, 1024, 400, "#D8C898", tam=1.3, periodo=8, alfa=0.5),
                            emissor("BRILHO", 26, 0, 60, 1024, 380, "#FFE0A0", tam=1.4, periodo=6)],
                 vivos=[vivo("FEIXE", "FUNDO", 150, 0, a=70, b=340, cor="#FFE0A0", n=1, alfa=0.28, seed=2),
                        vivo("FEIXE", "FUNDO", 460, 0, a=90, b=340, cor="#FFE0A0", n=1, alfa=0.25, seed=3),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#F8E0C0", n=2, alfa=0.6, seed=5, periodo=45)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#0A0E22", "#A8B078"), luz=("#FFD890", "#10080A"),
                emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFE0A0", tam=1.3, periodo=6),
                           emissor("VAGALUME", 8, 280, 120, 400, 330, "#C8FF90", "#FFF0A0", tam=1.3, periodo=10)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=170, cor="#DFF0FF", n=18, alfa=0.9, seed=4),
                       vivo("FEIXE", "FUNDO", 300, 60, a=80, b=250, cor="#C8D8FF", n=1, alfa=0.18, seed=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=("#0A0E22", "#4A3A2C"), luz=("#FFB878", "#10080A"),
                 emissores=[emissor("VAPOR", 10, 720, 280, 800, 340, "#F4ECD8", tam=1.6, periodo=5, alfa=0.5),
                            emissor("VAGALUME", 8, 24, 200, 1000, 390, "#FFE8A0", "#C8FF90", tam=1.3, periodo=12, frente=True)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=170, cor="#DFF0FF", n=22, alfa=0.9, seed=6),
                        vivo("COLUNA", "MEIO", 720, 320, a=90, b=12, cor="#F4ECD8", n=6, alfa=0.22, seed=7, periodo=4),
                        vivo("CHAMA", "MEIO", 280, 142, a=10, b=14, cor="#FF5030", cor2="#FFB060", alfa=0.9, seed=2)]),
}


# ================================================================================================ CAPRICHO (extras por camada)
def x_t_fundo(c):
    L = c.L
    cartaz(c, 20, 200, 34, 44, "#f0e4c8", "texto", "#8a2a3a")
    cartaz(c, 62, 214, 30, 40, "#f0e4c8", "pata", "#8a2a3a")
    post_its(c, 570, 220, 5, 3)
    quadro_fotos(c, 560, 250, 2, "#4a3220", seed=3, tema="cao")
    colar_pendurado(c, 180, 232, "#8a2a3a", "#d8b050")
    placa_nome(c, 330, 292, 110, 12, "#d8b050", "#2a1c12")
    for x in (100, 700):
        L.fill(line([(x, 4), (x + 3, 40)], 1), hx("#c8b080"))
        L.paint(ell(x + 3, 46, 5, 7), hx("#8a2a3a"), ld=(-0.4, -0.8), tones=3)
    manchas(c, 20, 330, "#1a0e06", 9, seed=2, k=0.22)
    rodape_sombra(c, 330, 14, "#1a0e06", 0.4)
    c.ilumina(385, 175, 170, "#FFE0A0", 0.3, "PULSO", prof=50, tremor=0.1, glow=0.2)
    c.ilumina(150, 100, 90, "#FFD890", 0.2, "PULSO", prof=40)


def x_t_chao(c):
    for x in range(128, 1024, 128):
        c.L.fill(rect(x, 322, x, 448), hx("#2a3a1a"))
    riscos_piso(c, 330, 446, 60, seed=3, claro_="#e8f0b8", escuro_="#2a3a1a", k=0.18)
    manchas(c, 330, 446, "#2a3a1a", 7, seed=4, k=0.2, rx=(30, 90), ry=(6, 14))
    pegadas(c, 80, 330, 436, 6, "#2a3a1a", 0.35, seed=2)
    pegadas(c, 700, 960, 438, 6, "#2a3a1a", 0.35, seed=3)


def x_t_meio(c):
    caneca(c, 150, GY + 4 - 30, "#d8d0c0", r=4)
    pilha_caixas(c, 40, GY + 4, 2, 28, 18, "#8a6a40", seed=2)
    pote_comida_cao(c, 560, GY + 10, "#8a2a3a")
    corda_brinquedo(c, 400, GY + 14, 24, "#8a2a3a")
    bola_ten(c, 440, GY + 14, 6, "#c8e84a")
    livros_chao(c, 990, GY + 6, 2, seed=3)
    lata(c, 780, GY + 6, 10, "#5a6a3a")
    osso(c, 640, GY + 14, 14, ang=0.2)


def x_t_frente(c):
    frente_pendentes(c, "lampioes", seed=4, cor="#1c1210", cor2="#8a2a3a", luz="#ffcf70", n=4)


def x_l_fundo(c):
    L = c.L
    fiacao(c, 340, 520, 258, 10, "#5a3c28", 1, n=1, seed=3)
    for x, y in ((250, 276), (560, 280)):
        L.fill(ell(x, y, 2), hx("#ffcf70")); L.glow(x, y, 10, hx("#ffcf70"), 0.35)
    c.ilumina(423, 300, 100, "#FFCF70", 0.25, "PULSO", prof=60, tremor=0.2)
    c.ilumina(200, 20, 240, "#FFE0A0", 0.35, "PULSO", prof=70, tremor=0.05, solar=True)


def x_l_chao(c):
    tufos(c, 330, 446, 120, "#4a6a2a", ("#ffe85a", "#ffffff"), seed=3, h=(4, 10))
    pegadas(c, 80, 340, 436, 7, "#4a3a1a", 0.4, seed=2)
    pegadas(c, 660, 960, 440, 7, "#4a3a1a", 0.4, seed=3)
    manchas(c, 340, 446, "#4a3a1a", 8, seed=5, k=0.22, rx=(30, 80), ry=(6, 14))


def x_l_meio(c):
    pneus(c, 480, GY + 8, 2, 10)
    caixa_papelao(c, 40, GY + 4, 26, 20, "#8a6a40")
    pote_comida_cao(c, 410, GY + 10, "#8a2a3a")
    pena(c, 580, GY + 6, 0.1, 14, "#8a2a3a", "#f4ecd8")
    bola_ten(c, 650, GY + 14, 6, "#c8e84a")
    caneca(c, 1000, GY + 3, "#d8d0c0")
    corda_brinquedo(c, 860, GY + 16, 26, "#d8b050", "#f4ecd8")


def x_l_frente(c):
    frente_pendentes(c, "vinhas", seed=5, cor="#0c2414", cor2="#1c4a2a", n=6)


def x_c_fundo(c):
    L = c.L
    colar_pendurado(c, 700, 240, "#8a2a3a", "#d8b050")
    cartaz(c, 20, 256, 34, 44, "#ecdcb8", "pata", "#8a2a3a")
    for x in (130, 480):
        L.fill(ell(x, 40, 3), hx("#ffcf70"))
    manchas(c, 20, 330, "#10080a", 9, seed=2, k=0.22)
    rodape_sombra(c, 330, 14, "#10080a", 0.4)
    c.ilumina(340, 180, 130, "#7AA0D8", 0.3, "PULSO", prof=50, tremor=0.1, glow=0.15)
    c.ilumina(85, 180, 110, "#FFD890", 0.25, "PULSO", prof=40, tremor=0.1)
    c.ilumina(475, 180, 110, "#FFD890", 0.25, "PULSO", prof=40, tremor=0.1)
    c.ilumina(705, 190, 90, "#FFE0A0", 0.2, "PULSO", prof=40)


def x_c_chao(c):
    for x in range(128, 1024, 128):
        c.L.fill(rect(x, 322, x, 448), hx("#2a3a1a"))
    riscos_piso(c, 330, 446, 50, seed=8, claro_="#d8e0a8", escuro_="#2a3a1a", k=0.18)
    manchas(c, 330, 446, "#2a3a1a", 6, seed=9, k=0.22)
    pegadas(c, 60, 130, 436, 2, "#2a3a1a", 0.3, seed=2)
    pegadas(c, 700, 960, 438, 5, "#2a3a1a", 0.3, seed=3)


def x_c_meio(c):
    pote_comida_cao(c, 410, GY + 10, "#8a2a3a")
    bola(c, 480, GY + 16, 8, "#c8b890", "#4a3a2a")
    livros_chao(c, 640, GY + 8, 2, seed=2)
    chinelo(c, 90, GY + 14, "#6a5a48")
    caneca(c, 880, GY - 30, "#d8d0c0")
    pilha_caixas(c, 1000, GY + 4, 2, 26, 18, "#8a6a40", seed=3)


def x_c_frente(c):
    frente_pendentes(c, "lampioes", seed=6, cor="#10080a", cor2="#8a2a3a", luz="#ffcf70", n=4)


def x_m_fundo(c):
    L = c.L
    c.ilumina(150, 300, 110, "#FFE0A0", 0.2, "PULSO", prof=60)
    c.ilumina(420, 310, 120, "#FFE0A0", 0.2, "PULSO", prof=60)
    c.ilumina(650, 300, 110, "#FFE0A0", 0.2, "PULSO", prof=60)


def x_m_chao(c):
    pegadas(c, 80, 330, 438, 6, "#2a2218", 0.4, seed=2)
    pegadas(c, 560, 700, 440, 4, "#2a2218", 0.4, seed=3)
    tufos(c, 350, 446, 60, "#4a4a2a", None, seed=4, h=(3, 7))
    manchas(c, 350, 446, "#2a2218", 8, seed=5, k=0.25)


def x_m_meio(c):
    pote_comida_cao(c, 560, GY + 12, "#c83a3a")
    caneca(c, 160, GY - 2, "#d8d0c0", r=4)
    lata(c, 40, GY + 6, 10, "#c83a3a")
    pena(c, 480, GY + 8, 0.1, 14, "#c83a3a", "#f4ecd8")
    bola_ten(c, 1000, GY + 14, 6, "#c8e84a")
    caixa_papelao(c, 340, GY + 4, 24, 18, "#8a6a40")


def x_m_frente(c):
    frente_pendentes(c, "lampioes", seed=8, cor="#1c0a0a", cor2="#c83a3a", luz="#ffcf70", n=5)


aplicar(AMBIENTES, {
    "trabalho": dict(fundo=x_t_fundo, chao=x_t_chao, meio=x_t_meio, frente=x_t_frente),
    "lazer": dict(fundo=x_l_fundo, chao=x_l_chao, meio=x_l_meio, frente=x_l_frente),
    "casa": dict(fundo=x_c_fundo, chao=x_c_chao, meio=x_c_meio, frente=x_c_frente),
    "comer": dict(fundo=x_m_fundo, chao=x_m_chao, meio=x_m_meio, frente=x_m_frente),
})
