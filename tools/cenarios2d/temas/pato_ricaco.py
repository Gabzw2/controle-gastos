"""Tema PATO RICACO: mansao, sala de investimentos, cofre.  Trabalho = sala de investimentos com telas, ticker e cofre;
Lazer = jardim da mansao com fonte e topiarios; Casa = suite com cama de dossel; Comer = sala de jantar com mesa longa e candelabros."""
from __future__ import annotations

import math
import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import cofre_porta, lingotes, coluna_marmore, arco_dourado
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Ricaço"
PAL = dict(pedra="#6a5a48", pedra_claro="#a89878", piso="#d8c8a8", madeira="#4a2a1c", metal="#8a8a96", ouro="#e0b840",
           luz="#ffe8b0", luz2="#ffc060", tecido="#7a1e2a", neblina="#f0d8a8", folha="#2a7a3a", folha2="#4aa850")
OURO = "#e0b840"


def _ceu_dourado(c, seed=3):
    ceus.degrade(c, [(0, "#3a5aa8"), (110, "#8aa0d0"), (210, "#f0c890"), (300, "#ffb870"), (448, "#8a5a4a")])
    ceus.nuvens(c, [(100, 100, 80, 12, "#ffd8a0"), (360, 130, 90, 14, "#ffc890"), (440, 60, 50, 10, "#ffe8c0")], seed=seed)
    ceus.astro(c, 120, 300, 30, "#fff0b0", brilho=1.0, seed=2)
    ceus.torres(c, [(180, 40, 150, "plana"), (240, 50, 200, "ameia"), (320, 44, 170, "plana"), (390, 56, 130, "plana"), (460, 40, 190, "plana")], 392, "#3a3a58", "#3a3a58", "#ffe090")
    ceus.torres(c, [(30, 50, 100, "plana"), (100, 44, 140, "plana"), (210, 40, 90, "plana"), (300, 50, 110, "plana"), (420, 44, 80, "plana")], 410, "#242440", "#242440", "#ffe090")


def _frente_luxo(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (26, 1254):
        c.L.paint(rect(x - 12, 0, x + 12, 448), hx("#3a1a10"), ld=(-1, 0), tones=3, grain=0.2, seed=x)
        F(c, rect(x - 14, 0, x - 12, 448) if x < 600 else rect(x + 12, 0, x + 14, 448), "#c8a030")
    F(c, rect(0, 0, 1280, 12), "#2a1208")
    for x in (150, 1130):
        c.L.paint(ell(x, 486, 84, 46), hx("#2a1208"), ld=(0, -1), tones=3, grain=0.2, seed=int(x))
    for x in (70, 1210):
        F(c, line([(x, 12), (x, 110)], 2), "#c8a030"); c.L.paint(ell(x, 118, 14, 14), hx("#e0b840"), ld=(-0.4, -0.9), tones=3)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 6), hx("#ffe8a0"), rng.uniform(0.1, 0.26))


def _frente_jardim(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (300, 700, 980):
        moita(c, x, 452, 80, 44, "#1e4a22", "#2a6a2e", flores="#ffd0e0", seed=int(x))
    for x in (40, 1240):
        c.L.paint(ell(x, 470, 70, 64), hx("#1e4a22"), ld=(-0.3, -1), tones=3, grain=0.5, seed=int(x))
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 6), hx("#ffe8a0"), rng.uniform(0.1, 0.26))


# ================================================================================================ TRABALHO: sala de investimentos
def t_longe(c):
    _ceu_dourado(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#3a1e14", larg=36, seed=3)
    arq.teto_escuro(c, 70, 0.55)
    # janelao com skyline
    arq.janela(c, 270, 40, 270, 230, estilo="retangular", cor="#e0b840", vidro=None, grade=True, peitoril=True)
    # telas de grafico
    tela_grafico(c, 30, 70, 100, 60, "#58e88a", seed=1, cima=True)
    tela_grafico(c, 140, 70, 100, 60, "#58e88a", seed=2, cima=True)
    tela_grafico(c, 30, 140, 100, 60, "#ff6a6a", seed=3, cima=False)
    tela_grafico(c, 140, 140, 100, 60, "#58e88a", seed=4, cima=True)
    ticker(c, 0, 260, 214, 14, "#58e88a", seed=3)
    ticker(c, 520, 768, 214, 14, "#58e88a", seed=4)
    tela_grafico(c, 540, 70, 100, 60, "#58e88a", seed=5, cima=True)
    tela_grafico(c, 650, 70, 100, 60, "#ff6a6a", seed=6, cima=False)
    relogio_parede(c, 600, 170, 16, "#c8a030", "#f4ecd8")
    relogio_parede(c, 670, 170, 16, "#c8a030", "#f4ecd8")
    for x in (258, 560):
        arq.pilastra(c, x, 0, 345, 12, cor="#c8a030")
    arq.rodape(c, 322, 345, "#2a140c")
    friso_topo(c, 0, 14, "#2a140c", OURO)
    lambril(c, 262, 345, "#3a1e14", "painel", topo="#c8a030", seed=3, passo=96)
    friso_parede(c, 252, OURO, "#2a140c", "greca") if False else None
    cabine_cofre_parede(c, 450, 70, 58, 58) if False else None
    prateleira(c, 30, 226, 100, ("trofeu", "relogio", "moeda"), "#2a140c")
    prateleira(c, 640, 226, 100, ("pilha_livros", "trofeu", "caneca"), "#2a140c")
    quadro_moldura(c, 180, 232, 240, 262, "retrato") if False else None
    luz_janela(c, 400, 150, 150, "#ffc890", 0.55, solar=True, prof=110)
    for x in (140, 650):
        c.L.glow(x, 100, 60, hx("#58e88a"), 0.15)


def t_chao(c):
    chaos.lajes(c, "#4a3a30", tile=96, seed=3, haze=("#2a140c", 0.35, 50), hi=1.2)
    tapete_tema(c, 340, 438, 190, 840, "persa", "#1e5a3a", "#e0b840", "#0e3a24", franjas="#d8c890")
    desgaste_piso(c, "#140a06", 0.2, seed=3)
    sombra_chao(c, [(250, GY + 6, 250), (860, GY + 8, 90), (380, GY + 8, 70)])


def t_meio(c):
    L = c.L
    ty = mesa(c, 250, GY + 6, w=250, h=46, tampo="#5a2a1c", perna="#2a140c")
    tela_grafico(c, 200, ty - 38, 34, 24, "#58e88a", seed=8)
    tela_grafico(c, 250, ty - 38, 34, 24, "#ff6a6a", seed=9, cima=False)
    calice(c, 300, ty + 1, "#e0b840", "#8a1e3a")
    poltrona(c, 380, GY + 8, 70, "#1e5a3a", -1)
    cofre_porta(c, 860, GY + 8, 62, "#6a6a7a", OURO)
    lingotes(c, 950, GY + 8, 6, 26)
    globo_terra(c, 130, GY + 8, 16, "#3a7ac0", "#6aa050")
    esfera_armilar(c, 640, GY + 6, 20, "#e0b840", "#58d8ff", "#c8a030") if False else None
    saco_dinheiro(c, 1000, GY + 8, 16); saco_dinheiro(c, 975, GY + 8, 13, "#d8c8a0")
    pilha_notas(c, 700, GY + 8, 5); pilha_notas(c, 726, GY + 8, 3)
    estatua_pato_ouro(c, 60, GY + 8, 60)
    miudeza(c, "trofeu", 320, ty - 0, "#e0b840"); miudeza(c, "caneca", 210, ty, "#e8e0d0"); miudeza(c, "moeda", 280, ty)
    lampada_pendente(c, 250, 50, 30, "#ffe8a0", 0.5, False, "#1e5a3a", 80)
    miudeza(c, "relogio", 160, ty, "#c8a030")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_luxo(c, 5)
    frente_cortina(c, "#6a1a24", OURO, 90)


# ================================================================================================ LAZER: jardim da mansão
def l_longe(c):
    _ceu_dourado(c, 5)


def l_fundo(c):
    L = c.L
    mansao_fundo(c, 400, 304, 440, 220)
    for x in (80, 700):
        arvore(c, x, 304, 150, "copa", "#4a3022", "#2a7a3a", "#4aa850", largura=70, seed=x)
    portao_ferro(c, 120, 290, 304, 70)
    portao_ferro(c, 520, 690, 304, 70)
    for x in range(30, 760, 36):
        F(c, ell(x, 300, 14, 8), "#2a6a3a") if False else None
    P(c, rect(0, 292, 768, 304), "#2a6a3a", ld=(0, -1), tones=4, grain=0.5, seed=3)
    # alamedas, cerca viva, fonte distante e passaros
    for x in (210, 560):
        topiario(c, x, 304, 50, "esfera")
    F(c, rect(0, 288, 768, 292), "#1e5a2a")
    luz_janela(c, 400, 130, 170, "#ffe8b0", 0.6, solar=True, prof=140)
    for x in (30, 740):
        lanterna_pedra(c, x, 304, 40, "#d8d0c0", "#ffe0a0", 0.3)


def l_chao(c):
    chaos.terreno(c, "#58a048", "#3a8038", "grama", seed=13, amp=8, rim="#a8d870", bias=0.4)
    for k in range(7):
        y = YH + 14 + k * 20
        c.L.shade_add(rect(0, y, 1024, y + 6), (255, 255, 255), 0.05)
    c.L.paint(poly([(480, YH + 6), (560, YH + 6), (700, 448), (340, 448)]), hx("#d8c8a0"), ld=(0, -1), tones=3, grain=0.6, seed=4)
    chao_detalhes(c, "grama", seed=13, cor="#ffd0e0", n=1.2)
    for yy in range(YH + 14, 440, 18):
        c.L.shade_add(rect(0, yy, 480, yy + 3), (30, 70, 30), 0.1); c.L.shade_add(rect(580, yy, 1024, yy + 3), (30, 70, 30), 0.1)
    sombra_chao(c, [(220, GY + 8, 60), (700, GY + 8, 60), (840, GY + 10, 90), (960, GY + 8, 60)])


def l_meio(c):
    L = c.L
    fonte_agua(c, 120, GY + 8, 40, "#c8c0b0", "#58a8d8") if False else None
    fonte_agua(c, 840, GY + 10, 46, "#d8d0c0", "#68b8e8")
    topiario(c, 220, GY + 8, 76, "cone"); topiario(c, 330, GY + 8, 64, "esfera")
    topiario(c, 700, GY + 8, 70, "esfera"); topiario(c, 960, GY + 8, 80, "cone")
    topiario(c, 70, GY + 8, 84, "espiral")
    banco(c, 600, GY + 8, 80, "#d8d0c0") if False else None
    estatua_pedra(c, 130, GY + 8, 100, "#d8d0c0") if False else None
    lanterna_pedra(c, 440, GY + 6, 46, "#d8d0c0", "#ffe0a0", 0.35)
    lanterna_pedra(c, 640, GY + 6, 46, "#d8d0c0", "#ffe0a0", 0.35)
    for x, col in ((250, "#ff8aa8"), (900, "#ffd84a")):
        moita(c, x, GY + 12, 40, 22, "#2a7a3a", "#4aa850", flores=col, seed=int(x))
    estatua_pato_ouro(c, 520, GY + 8, 56) if False else None
    banco(c, 130, GY + 8, 70, "#d8d0c0")
    planta_vaso(c, 400, GY + 8, 44, "bonsai", "#d8d0c0", "#2a7a3a")
    miudeza(c, "caneca", 130, GY - 18, "#e8e0d0") if False else None
    miudeza(c, "papel", 520, GY + 12)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_jardim(c, 6)
    frente_folhas(c, "#1e4a22", "#2a6a2e", seed=6, alto=True, baixo=False, lados=True)


# ================================================================================================ CASA: suíte
def c_longe(c):
    _ceu_dourado(c, 7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#7a2a3a", "#4a1420", seed=7, ruido=0.5, listras=34)
    arq.teto_escuro(c, 70, 0.55)
    arq.janela(c, 520, 50, 270, 130, estilo="arco", cor="#e0b840", vidro=None, grade=True)
    cortina(c, 520, 650, 50, 286, "#e0b840", "#a88020", "#fff0b0", 0.4)
    quadro_moldura(c, 60, 80, 170, 180, "paisagem")
    quadro_moldura(c, 230, 100, 290, 190, "retrato")
    quadro_moldura(c, 330, 70, 450, 130, "abstrato")
    for x in (20, 210, 470, 744):
        arq.pilastra(c, x - 6, 0, 345, 12, cor="#c8a030")
    arq.rodape(c, 322, 345, "#c8a030")
    lambril(c, 268, 345, "#4a1420", "painel", topo="#c8a030", seed=3, passo=96)
    friso_topo(c, 0, 12, "#3a0e18", "#e0b840")
    friso_parede(c, 256, "#e0b840", "#3a0e18", "ondas")
    prateleira(c, 330, 220, 80, ("vaso", "relogio"), "#3a0e18") if False else None
    luz_janela(c, 585, 170, 140, "#a8b8ff", 0.4, prof=100)


def c_chao(c):
    chaos.lajes(c, "#5a3a2a", tile=100, seed=5, haze=("#2a140c", 0.35, 50), hi=1.2)
    tapete_tema(c, 338, 438, 150, 880, "persa", "#7a1e2a", "#e0b840", "#2a0a10", franjas="#f0e0b0")
    desgaste_piso(c, "#14060a", 0.2, seed=5)
    sombra_chao(c, [(220, GY + 8, 200), (760, GY + 8, 70), (900, GY + 8, 80)])


def c_meio(c):
    L = c.L
    cama(c, 220, GY + 8, 200, "#c8a030", "#7a1e2a", "#f8f0e0", 48, dossel=True)
    lustre(c, 560, 120, 40, "#e0b840", "#ffe8b0", 7, 120, "CHAMA")
    poltrona(c, 760, GY + 8, 70, "#1e3a6a", -1)
    ty = mesa(c, 900, GY + 8, w=80, h=38, tampo="#5a2a1c", perna="#2a140c")
    abajur(c, 900, ty + 2, 28, "#e0b840", "#ffe0a0", 0.4)
    candelabro(c, 400, GY + 8, 70, 3, OURO)
    piano_cauda(c, 640, GY + 8, 120) if False else None
    estatua_pato_ouro(c, 60, GY + 8, 56) if False else None
    saco_dinheiro(c, 330, GY + 8, 14) if False else None
    miudeza(c, "relogio", 900, ty, "#c8a030"); miudeza(c, "livro", 920, ty, "#2a3a6a") if False else None
    miudeza(c, "frasco", 880, ty, "#e0b840") if False else None
    planta_vaso(c, 470, GY + 8, 56, "palmeira", "#d8d0c0", "#2a7a3a", "#4aa850")
    miudeza(c, "caixa", 1000, GY + 8, "#6a2a2a", 1.4) if False else None
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_luxo(c, 7)
    frente_cortina(c, "#e0b840", "#a88020", 70)


# ================================================================================================ COMER: sala de jantar
def m_longe(c):
    _ceu_dourado(c, 9)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#c8a868", "#8a6a3a", seed=9, ruido=0.5, listras=0)
    arq.teto_escuro(c, 70, 0.5)
    P(c, rect(0, 220, 768, 345), "#3a1e14", ld=(0, -1), tones=3, grain=0.2, seed=2)
    for x in range(0, 768, 64):
        F(c, rect(x + 8, 232, x + 56, 330), "#4a2a1c"); F(c, rect(x + 8, 232, x + 56, 234), "#6a3a28")
    F(c, rect(0, 218, 768, 224), OURO)
    quadro_moldura(c, 60, 50, 170, 160, "retrato")
    quadro_moldura(c, 250, 50, 380, 130, "paisagem")
    quadro_moldura(c, 460, 60, 540, 160, "retrato")
    quadro_moldura(c, 600, 50, 720, 130, "abstrato")
    for x in (20, 230, 420, 744):
        arq.pilastra(c, x - 6, 0, 218, 12, cor="#e0b840")
    arq.rodape(c, 322, 345, "#2a140c")
    friso_topo(c, 0, 12, "#2a140c", OURO)
    luz_janela(c, 300, 140, 110, "#ffe8b0", 0.3, prof=60) if False else None
    for x in (150, 340, 520, 680):
        c.L.glow(x, 90, 50, hx("#ffd890"), 0.2)


def m_chao(c):
    piso_xadrez(c, "#e8d8b0", "#3a2a22", 70, haze=("#2a140c", 0.3, 50))
    desgaste_piso(c, "#100804", 0.14, seed=9)
    sombra_chao(c, [(520, GY + 10, 420), (110, GY + 8, 120), (920, GY + 8, 40)])


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 10, w=420, h=46, tampo="#5a2a1c", perna="#2a140c", toalha="#f4ecd8")
    candelabro(c, 440, ty - 2, 50, 3, OURO)
    candelabro(c, 600, ty - 2, 50, 3, OURO)
    for x in (380, 480, 560, 660):
        prato(c, x, ty + 2, 18, "#c8803a", "#f8f4ea")
    for x in (400, 520, 640):
        calice(c, x, ty + 1, "#e0b840", "#8a1e3a")
    assado(c, 520, ty + 1, 34)
    for x in (360, 460, 580, 680):
        cadeira_alta(c, x, GY + 14, "#7a1e2a", "#2a140c", 1 if x < 520 else -1) if False else None
    cadeira_alta(c, 300, GY + 12, "#7a1e2a", "#2a140c", 1); cadeira_alta(c, 740, GY + 12, "#7a1e2a", "#2a140c", -1)
    lareira(c, 110, 345, 140, 150, "#ff9040", "#c8b898", "BRASA")
    coluna_marmore(c, 920, GY - 190, GY + 8, 24)
    lustre(c, 520, 110, 50, "#e0b840", "#ffe8b0", 8, 110, "CHAMA")
    candelabro(c, 880, GY + 8, 80, 5, OURO)
    bar_garrafas(c, 960, GY + 8, 90, 90) if False else None
    miudeza(c, "vela", 360, ty, "#f8f0e0") if False else None
    miudeza(c, "garrafa", 420, ty, "#8a1e3a", 1.1); miudeza(c, "garrafa", 620, ty, "#e0b840", 1.1)
    estatua_pato_ouro(c, 1000, GY + 8, 50)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_luxo(c, 8)
    frente_cortina(c, "#6a1a24", OURO, 90)


_DOU = ("#3A5AA8", "#FFB870")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#3A1E14", "#4A3A30"), luz=("#FFE8B0", "#1A0E08"),
                    emissores=[emissor("BRILHO", 28, 0, 60, 1024, 370, "#FFE8A0", tam=1.4, periodo=6),
                               emissor("FAISCA", 6, 820, 280, 900, 340, "#FFE890", "#E0B840", tam=1.0, periodo=4)],
                    vivos=[vivo("FEIXE", "FUNDO", 270, 40, a=200, b=280, cor="#FFD890", n=1, alfa=0.2, seed=3),
                           vivo("CRISTAL", "FUNDO", 20, 60, a=230, b=150, cor="#58E88A", n=8, alfa=0.7, seed=4)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DOU, luz=("#FFE0A0", "#2A2038"),
                 emissores=[emissor("BRILHO", 40, 0, 120, 1024, 400, "#FFF0C0", tam=1.5, periodo=6),
                            emissor("FOLHA", 8, 0, 0, 1024, 200, "#6AA04A", "#A8D870", tam=1.8, periodo=10),
                            emissor("VAGALUME", 8, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFD8A0", n=3, alfa=0.7, seed=5, periodo=50),
                        vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#4A3A3A", n=4, alfa=1.0, seed=4),
                        vivo("FEIXE", "FUNDO", 300, 0, a=90, b=300, cor="#FFE8B0", n=1, alfa=0.2, seed=2)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#7A2A3A", "#5A3A2A"), luz=("#FFE0A0", "#1A0A10"),
                emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFE8A0", tam=1.4, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 520, 50, a=130, b=270, cor="#FFD890", n=1, alfa=0.22, seed=3),
                       vivo("CRISTAL", "MEIO", 520, 100, a=80, b=40, cor="#FFF0C0", n=8, alfa=0.8, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#C8A868", "#5A4A3A"), luz=("#FFE0A0", "#1A0A10"),
                 emissores=[emissor("FAISCA", 10, 60, 280, 160, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("BRILHO", 28, 0, 60, 1024, 370, "#FFE8A0", tam=1.4, periodo=6)],
                 vivos=[vivo("CRISTAL", "MEIO", 420, 90, a=200, b=50, cor="#FFF0C0", n=10, alfa=0.8, seed=4)]),
}
