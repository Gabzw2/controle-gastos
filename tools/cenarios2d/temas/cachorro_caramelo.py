"""Tema VIRA-LATA CARAMELO: rua de bairro brasileiro.  Trabalho = mercadinho do bairro; Lazer = praca com coreto e trave de pelada;
Casa = varanda/quintal com rede e casinha; Comer = padaria com mesinhas na calcada."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props import crystal, crystal_cluster, book_rows, rock
from props_cao_coruja import *
from props_cao_coruja_2 import *
from mundo import YH

NOME = "Vira-lata Caramelo"
PAL = dict(pedra="#c8b898", pedra_claro="#e8d8b8", piso="#c8683a", madeira="#a8683a", metal="#9aa0aa", ouro="#f0c040",
           luz="#ffe8b0", luz2="#ffcf70", tecido="#d8503a", neblina="#e8c890", folha="#3a8a3a", folha2="#5aaa4a")
_SOL = ("#FFE8B0", "#3A2A1A")


def _ceu_bairro(c, predios=True):
    ceus.degrade(c, [(0, "#4a98d8"), (160, "#7ac0ec"), (300, "#d8ecf0"), (380, "#f4e8c0"), (448, "#e8d4a0")])
    ceus.nuvens(c, [(100, 70, 60, 18, "#ffffff"), (330, 110, 80, 22, "#ffffff"), (450, 50, 40, 12, "#ffffff")], seed=3)
    ceus.silhueta(c, 330, 40, 40, "#8ab0c0", "#6a90a0", haze=0.4, haze_cor="#d8ecf0", seed=11)
    if predios:
        ceus.torres(c, [(30, 40, 90, "plana"), (84, 30, 60, "plana"), (130, 46, 110, "plana"), (260, 36, 80, "plana"), (330, 50, 100, "plana"), (410, 34, 70, "plana"), (460, 40, 96, "plana")], 360, "#8aa0b0", None, janelas="#fff0c0")
    ceus.arvores_silh(c, 392, "#5a8a58", n=14, h=(40, 80), larg=(22, 38), seed=4)


def _frente_bairro(c, seed=3, tipo="folhas"):
    if tipo == "folhas":
        frente_bordas(c, "folhas", seed=seed, cor="#173a1c", cor2="#25602b", n_glow=14, glow="#fff0a0")
    else:
        frente_bordas(c, tipo, seed=seed, cor="#3a2418", cor2="#5a3a22", n_glow=8, glow="#fff0c0")


# ------------------------------------------------------------------------------------------------ TRABALHO: mercadinho
def t_longe(c):
    _ceu_bairro(c)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#d8c490", base="#b89c68", seed=4, ruido=0.4)
    # azulejo baixo
    L.paint(rect(0, 230, 767, 345), hx("#2a6a88"), ld=(0, -1), tones=3)
    for x in range(0, 768, 22):
        L.fill(rect(x, 230, x, 345), hx("#c8ecf4"))
    for y in range(230, 345, 22):
        L.fill(rect(0, y, 767, y), hx("#c8ecf4"))
    L.fill(rect(0, 228, 767, 232), hx("#f4ecd8"))
    arq.janela(c, 300, 40, 200, 150, estilo="retangular", cor="#a8683a", vidro=None, grade=True)
    for yy, x in ((112, 110), (160, 110), (208, 110), (112, 640), (160, 640), (208, 640)):
        prateleira(c, x, yy, 170, "#8a5a2a", "potes" if yy != 160 else "garrafas", seed=x + yy)
    festao(c, 10, 760, 18, 16, 20, ("#d83a3a", "#f0d040", "#3aa858", "#4a8ad8"), luz=False)
    quadro(c, 380, 250, 60, 38, "#8a5a2a", "cartaz", ("#f8e060", "#d83a3a"))
    relogio(c, 560, 70, 14)
    quadro(c, 740, 80, 28, 36, "#8a5a2a", "cartaz", ("#f4ecd8", "#3a3a44"))
    lanterna_papel(c, 250, 70, 11, "#fff0c0", fio=70, forca=0.35)
    lanterna_papel(c, 520, 70, 11, "#fff0c0", fio=70, forca=0.35)


def t_chao(c):
    chaos.lajes(c, "#d4c4a0", tile=84, seed=3, haze=("#c8b078", 0.45, 60))


def t_meio(c):
    L = c.L
    ty = bancada(c, 260, GY + 3, 230, 50, "#b8854a", "#7a4a28", 4)
    caixa_registradora(c, 190, ty + 2, 38)
    balanca_loja(c, 290, ty + 2, 32)
    for x, col in ((330, "#d83a3a"), (346, "#e8a030")):
        fruta(c, x, ty, 5, col, "#3a8a3a")
    pilha_livros(c, 130, ty + 2, 3, 26, seed=4)
    caixote_frutas(c, 700, GY + 2, 56, 30, "#e8a030", folha="#3a8a3a")
    caixote_frutas(c, 760, GY + 2, 56, 30, "#d83a3a", folha="#3a8a3a")
    caixote_frutas(c, 730, GY - 26, 56, 30, "#e8d040", folha="#3a8a3a")
    caixote_frutas(c, 830, GY + 2, 56, 30, "#7ac040", folha="#3a8a3a")
    bicicleta(c, 930, GY + 4, 80, "#3a8ad8")
    barril(c, 60, GY + 2, 30, 44, "#a8683a")
    caixote_frutas(c, 560, GY + 4, 50, 26, "#f4ecd8", madeira="#8a5a2a")
    planta(c, 400, GY, 46, "#d8503a", "#3a9a4a", seed=3)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_bairro(c, 5, "moveis")


# ------------------------------------------------------------------------------------------------ LAZER: praca
def l_longe(c):
    _ceu_bairro(c)
    pipa(c, 90, 90, 12, "#e84a4a", "#f0d040", 30)
    pipa(c, 360, 60, 10, "#4a9ae8", "#f4ecd8", 26)


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 346, "#4a7a4a", n=14, h=(110, 190), larg=(40, 70), seed=14, topo="#5a9a52")
    coreto(c, 420, 350, 190, 140)
    for x, h in ((90, 200), (680, 220)):
        arvore(c, x, 350, h, "copa", "#6a4a30", "#3a8a3a", "#5aaa4a", seed=x)
    cerca(c, 0, 250, 350, 22, "#f4ecd8", 12)
    cerca(c, 560, 768, 350, 22, "#f4ecd8", 12)
    pipa(c, 560, 110, 11, "#f0a030", "#d83a3a", 26)


def l_chao(c):
    chaos.terreno(c, "#6aa84a", "#4a8a3a", "grama", seed=7, amp=14, rim="#b8e078")
    chaos.pedras_caminho(c, 408, 40, 984, 52, "#d8c8a0", seed=5)


def l_meio(c):
    L = c.L
    arvore(c, 80, GY + 6, 280, "copa", "#6a4a30", "#3a8a3a", "#5aaa4a", seed=3)
    banco(c, 250, GY + 2, 84, "#a8683a")
    poste(c, 330, GY, 130, "#2e4a38", "#ffe8a0", 0.45)
    fonte_agua(c, 740, GY + 2, 46, "#c8b898", "#7fd0ff")
    trave_gol(c, 910, GY + 2, 120, 70)
    bola(c, 800, GY + 6, 9, "#f4f0e8", "#2a2a2a")
    moita(c, 460, GY, 44, 26, "#2a7a3a", "#3a9a4a", flores="#ff9ab0", seed=2)
    moita(c, 600, GY, 46, 26, "#2a7a3a", "#3a9a4a", flores="#fff0a0", seed=4)
    hidrante(c, 620, GY + 4, 24)
    osso(c, 540, GY + 8, 14, ang=0.2)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_bairro(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: varanda / quintal
def c_longe(c):
    _ceu_bairro(c)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#d8a060", base="#b8743a", seed=6, ruido=0.35)
    for x in range(0, 768, 36):
        L.shade_add(rect(x, 0, x, 345), (60, 20, 0), 0.07)
    L.paint(rect(0, 270, 767, 345), hx("#a85a3a"), ld=(0, -1), tones=3, grain=0.3, seed=2)
    for x in range(0, 768, 32):
        L.fill(rect(x, 270, x, 345), hx("#7a3a28"))
    L.fill(rect(0, 268, 767, 272), hx("#f4ecd8"))
    arq.janela(c, 90, 70, 220, 90, estilo="retangular", cor="#3a6a8a", vidro=None)
    L.paint(poly([(80, 62), (100, 62), (100, 214), (80, 214)]), hx("#f4ecd8"), ld=(-1, 0), tones=3)
    L.paint(poly([(190, 62), (210, 62), (210, 214), (190, 214)]), hx("#f4ecd8"), ld=(1, 0), tones=3)
    # porta
    L.paint(rrect(420, 80, 520, 268, 3), hx("#3a78b8"), ld=(-0.4, -0.9), tones=3)
    L.paint(rect(428, 92, 512, 150), escuro(hx("#3a78b8"), 0.8), ld=(0, -1), tones=3)
    L.fill(rect(468, 92, 470, 150), hx("#c8d8f0"))
    L.fill(ell(504, 190, 3), hx("#f0c040"))
    arq.janela(c, 600, 90, 200, 70, estilo="redonda", cor="#a85a3a", vidro=None, grade=False)
    for x in (40, 380, 560, 700):
        arq.pilastra(c, x, 0, 270, 10, cor="#f4ecd8")
    lanterna_papel(c, 470, 54, 11, "#ffd890", fio=54, forca=0.4)


def c_chao(c):
    chaos.lajes(c, "#c8683a", tile=64, seed=4, haze=("#7a3a28", 0.4, 60), joint=0.7)


def c_meio(c):
    L = c.L
    rede_descanso(c, 50, 330, 150, 40, "#e8503a", "#f4ecd8", yb=GY + 4)
    cama_cao(c, 260, GY + 8, 80, "#3a78b8", "#f4e8d0")
    varal(c, 560, 900, 60, 14, seed=3)
    casinha_cao(c, 860, GY + 2, 110, 96, "#d8503a", "#6a4a30")
    planta(c, 430, GY + 2, 60, "#a85a3a", "#3a9a4a", seed=5)
    planta(c, 480, GY + 2, 46, "#e8c050", "#58b858", seed=6)
    planta(c, 700, GY + 2, 70, "#a85a3a", "#2a8a3a", seed=7)
    cadeira_balanco(c, 620, GY + 4, "#8a5a2a", "#e8503a")
    tigela_cao(c, 780, GY + 5, 22, "#d84a4a", osso_=False)
    barril(c, 980, GY + 2, 30, 44, "#4a78b8")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_bairro(c, 7, "moveis")


# ------------------------------------------------------------------------------------------------ COMER: padaria
def m_longe(c):
    _ceu_bairro(c)


def m_fundo(c):
    L = c.L
    ceus.torres(c, [(0, 70, 220, "plana"), (60, 50, 180, "plana")], 350, "#a89080", None, janelas="#ffe8a0")
    # fachada
    L.paint(rect(150, 36, 767, 350), hx("#e8a0a0"), ld=(-0.3, -0.9), tones=4, grain=0.3, seed=3)
    for x in range(150, 768, 28):
        L.shade_add(rect(x, 36, x, 350), (80, 20, 20), 0.07)
    L.paint(rect(146, 30, 768, 44), hx("#a85a5a"), ld=(0, -1), tones=3)
    L.paint(rrect(300, 56, 600, 104, 4), hx("#6a3a22"), ld=(-0.4, -0.9), tones=3)
    L.paint(rrect(306, 62, 594, 98, 3), hx("#3a2216"), ld=(0, -1), tones=3)
    for k in range(4):
        pao(c, 350 + k * 70, 90, 24, "#e8a850")
    vitrine_loja(c, 200, 150, 420, 300, "#6a3a22", "#bfe8ff", "#ffd890")
    vitrine_loja(c, 540, 150, 640, 300, "#6a3a22", "#bfe8ff", "#ffd890")
    L.paint(rrect(450, 140, 510, 346, 3), hx("#6a3a22"), ld=(-0.4, -0.9), tones=3)
    L.paint_v(rect(458, 150, 502, 280), hx("#ffd890"), hx("#c88a4a"), dither=False)
    toldo(c, 170, 690, 112, ("#d83a3a", "#f4ecd8"), 30, 22)
    for x, k in ((250, 0), (340, 1), (570, 0)):
        for j in range(3):
            pao(c, x + j * 26 - 20, 296, 10 + j, "#d8a050")
    c.ilumina(310, 230, 160, "#ffd890", 0.4, "PULSO", prof=40, tremor=0.1)
    lanterna_papel(c, 700, 150, 9, "#ffd890", fio=0, forca=0.3, luz=True)


def m_chao(c):
    chaos.lajes(c, "#bcb4a4", tile=70, seed=5, haze=("#8a8274", 0.45, 60))
    c.L.paint(rect(0, 430, pix.W, 448), hx("#4a4a54"), ld=(0, -1), tones=3)
    c.L.fill(rect(0, 428, pix.W, 430), hx("#e8e0d0"))
    for x in range(30, pix.W, 90):
        c.L.fill(rect(x, 438, x + 34, 440), hx("#f0d040"))


def m_meio(c):
    L = c.L
    for x, sinal in ((200, 1), (400, -1)):
        ty = mesa_redonda(c, x, GY + 4, 30, 38, "#f4ecd8", "#3a3a44")
        xicara(c, x - 8, ty + 1, 5)
        prato(c, x + 8, ty + 2, 12, "#d8a050", "#f4ecd8")
        cadeira(c, x - 44, GY + 4, 1, "#d84a4a", 46)
        cadeira(c, x + 44, GY + 4, -1, "#d84a4a", 46)
    balcao_vitrine(c, 830, GY + 4, 170, 70, "#c85a3a")
    quadro_negro(c, 80, GY - 42, 44, 56)
    poste(c, 640, GY, 140, "#2e4a38", "#ffe8a0", 0.45)
    osso(c, 540, GY + 8, 14, ang=0.2)
    planta(c, 700, GY + 2, 48, "#a85a3a", "#3a9a4a", seed=8)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_bairro(c, 8, "moveis")


_DIA = ("#4A98D8", "#E8D4A0")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#4A98D8", "#D4C4A0"), luz=("#FFE8B0", "#3A2A1A"),
                    emissores=[emissor("BRILHO", 24, 0, 60, 1024, 370, "#FFF0C0", tam=1.4, periodo=6)],
                    vivos=[vivo("FEIXE", "FUNDO", 330, 40, a=100, b=300, cor="#FFF0C0", n=1, alfa=0.3, seed=3),
                           vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.7, seed=5, periodo=40)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=_SOL,
                 emissores=[emissor("FOLHA", 14, 0, 0, 1024, 200, "#6AA04A", "#A8D870", tam=2.0, periodo=10),
                            emissor("BRILHO", 30, 0, 60, 1024, 380, "#FFF0A0", tam=1.5, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A4A2A", n=4, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.7, seed=5, periodo=40),
                        vivo("FEIXE", "FUNDO", 460, 0, a=90, b=340, cor="#FFF0A0", n=1, alfa=0.25, seed=3)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#E8B878", "#A85A3A"), luz=("#FFD890", "#3A1A10"),
                emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFE0A0", tam=1.4, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 110, 60, a=80, b=290, cor="#FFF0C0", n=1, alfa=0.3, seed=3),
                       vivo("COLUNA", "MEIO", 860, 330, a=30, b=6, cor="#FFE8B0", n=3, alfa=0.1, seed=5, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_DIA, luz=_SOL,
                 emissores=[emissor("VAPOR", 8, 780, 300, 900, 340, "#F4ECD8", tam=1.5, periodo=5, alfa=0.5),
                            emissor("BRILHO", 28, 0, 60, 1024, 380, "#FFF0A0", tam=1.5, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A4A2A", n=3, alfa=1.0, seed=6),
                        vivo("COLUNA", "MEIO", 200, 300, a=40, b=8, cor="#F4ECD8", n=4, alfa=0.14, seed=7, periodo=5),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=2, alfa=0.7, seed=5, periodo=40)]),
}


# ================================================================================================ CAPRICHO (extras por camada)
def x_t_fundo(c):
    L = c.L
    fiacao(c, 0, 300, 14, 12, "#3a3a44", 2, n=1, seed=2)
    cartaz(c, 16, 58, 40, 46, "#f8e060", "listras", "#d83a3a")
    cartaz(c, 64, 40, 34, 40, "#f4ecd8", "texto", "#3a8a3a")
    calendario(c, 596, 54, 34, 46)
    placa_nome(c, 440, 214, 52, 11, "#f8e060", "#5a2a10")
    quadro_fotos(c, 470, 252, 3, "#8a5a2a", seed=5, tema="cao")
    post_its(c, 330, 205, 4, 3)
    for k, y in enumerate((126, 174, 222)):
        for x in (116, 646):
            placa_nome(c, x, y, 30, 6, "#f4ecd8", "#c83a3a", seed=k + x)
    L.paint(rect(300, 196, 500, 202), hx("#a8683a"), ld=(0, -1), tones=3)
    sacos_graos(c, 360, 230, 0)
    manchas(c, 20, 330, "#3a2410", 8, seed=3, k=0.12)
    rodape_sombra(c, 330, 14, "#3a2410", 0.3)
    c.ilumina(400, 110, 170, "#FFF0C0", 0.35, "PULSO", prof=50, tremor=0.1, glow=0.2)
    c.ilumina(150, 24, 110, "#FFFFFF", 0.22, "PULSO", prof=40)
    c.ilumina(610, 24, 110, "#FFFFFF", 0.22, "PULSO", prof=40)
    for x in (150, 610):
        L.paint(rect(x - 40, 14, x + 40, 20), hx("#f4f4f4"), ld=(0, -1), tones=3)


def x_t_chao(c):
    tapete_trilho(c, 372, 410, 390, 650, "#a83a2a", "#f4ecd8", "#3a6a8a", passo=26, franjas="#f4ecd8")
    riscos_piso(c, 348, 446, 60, seed=3, claro_="#fff4d8", escuro_="#6a5a38", k=0.16)
    manchas(c, 350, 446, "#6a5a38", 6, seed=4, k=0.15, rx=(30, 90), ry=(6, 14))
    pegadas(c, 90, 340, 432, 6, "#6a5a38", 0.35, seed=2)
    pegadas(c, 680, 940, 436, 6, "#6a5a38", 0.35, seed=3)


def x_t_meio(c):
    ty = GY + 3 - 50
    caneca(c, 230, ty, "#d8503a"); pilha_papeis(c, 330, ty, 3, 20)
    lata(c, 360, ty, 10, "#d83a3a"); lata(c, 372, ty, 10, "#f0c040")
    sacos_graos(c, 540, GY + 4, 2, 28, 32)
    sacos_graos(c, 660, GY + 4, 2, 28, 32, "#c8a878", "#d8c8a0")
    geladeira(c, 1005, GY + 4, 50, 110, "#e8e8ee")
    pote_comida_cao(c, 440, GY + 10, "#d83a3a")
    bola_ten(c, 960, GY + 12, 6)
    corda_brinquedo(c, 480, GY + 14, 24, "#3a9ad8")
    pilha_caixas(c, 110, GY + 4, 2, 34, 20, "#c8a060", seed=3)
    placa(c, 620, GY + 4, 38, 20, "#f8e060", "#d83a3a", poste_h=22)


def x_t_frente(c):
    frente_pendentes(c, "bandeirolas", seed=4, cor="#d83a3a", cor2="#f0c040", n=6)


def x_l_fundo(c):
    L = c.L
    poste_fios(c, 540, 350, 170, "#6a5a48", [(518, 186, 720, 192), (562, 186, 760, 190), (520, 200, 330, 205)])
    poste_fios(c, 720, 350, 160, "#6a5a48", [(698, 196, 540, 190)], trafo=False)
    festa_junina(c, 230, 640, 120, 22)
    muro(c, 600, 768, 350, 40, "#e8c890", "#c8a870")
    mural_grafite(c, 610, 318, 764, 348, seed=3)
    cartaz(c, 20, 300, 24, 32, "#f4ecd8", "texto", "#d83a3a")
    c.ilumina(420, 200, 150, "#FFE8B0", 0.3, "PULSO", prof=60, tremor=0.1, solar=True)
    c.ilumina(560, 120, 90, "#FFD890", 0.2, "PULSO", prof=50)


def x_l_chao(c):
    tufos(c, 350, 446, 130, "#2a6a2a", ("#ffe85a", "#ff9ab0", "#ffffff"), seed=3, h=(4, 10))
    pegadas(c, 80, 360, 436, 6, "#2a5a2a", 0.4, seed=2)
    pegadas(c, 660, 960, 440, 6, "#2a5a2a", 0.4, seed=3)
    manchas(c, 350, 446, "#2a4a1a", 8, seed=5, k=0.18, rx=(30, 80), ry=(6, 14))


def x_l_meio(c):
    carrinho_picole(c, 160, GY + 6, 72, 76)
    caixa_papelao(c, 700, GY + 4, 26, 20, "#c8a060")
    bola_ten(c, 440, GY + 14, 6, "#f4f0e8")
    placa(c, 880, GY + 4, 44, 22, "#2a6aa0", "#f4ecd8", poste_h=34)
    lata(c, 690, GY + 6, 10, "#3a9ad8")
    vaso_flor_pequeno(c, 600, GY + 6, 18)
    corda_brinquedo(c, 520, GY + 14, 24, "#e8503a")


def x_l_frente(c):
    frente_pendentes(c, "vinhas", seed=5, cor="#0f2a12", cor2="#1f5a24", n=6)


def x_c_fundo(c):
    L = c.L
    quadro_fotos(c, 560, 108, 3, "#f4ecd8", seed=8, tema="cao")
    relogio(c, 330, 56, 12, "#f4ecd8", "#6a4a2c")
    colar_pendurado(c, 60, 60, "#d83a3a", "#f0c040")
    cartaz(c, 24, 140, 30, 38, "#f4ecd8", "pata", "#d8503a")
    cartaz(c, 618, 195, 28, 34, "#f8e060", "texto", "#3a78b8")
    festa_junina(c, 0, 380, 40, 18)
    for x in (140, 240, 560, 650):
        L.paint(rect(x, 268, x + 14, 276), hx("#6a3a28"), ld=(0, -1), tones=3)
        vaso_flor_pequeno(c, x + 7, 268, 12, "#d8703a", ("#ff7aa8", "#f0d040", "#ffffff")[x % 3])
    manchas(c, 20, 330, "#3a1a0a", 9, seed=2, k=0.14)
    rodape_sombra(c, 330, 14, "#3a1a0a", 0.3)
    c.ilumina(150, 150, 130, "#FFE8C0", 0.35, "PULSO", prof=50, tremor=0.1, glow=0.2, solar=True)
    c.ilumina(470, 120, 90, "#FFD890", 0.2, "PULSO", prof=40)


def x_c_chao(c):
    tapete_pegadas(c, y0=372, y1=420, x0=200, x1=330, cor="#3a78b8", borda="#f4ecd8", pata="#f4ecd8", passo=40)
    riscos_piso(c, 348, 446, 55, seed=3, claro_="#ffd8a8", escuro_="#4a1a10", k=0.18)
    manchas(c, 350, 446, "#4a1a10", 6, seed=4, k=0.2)
    pegadas(c, 450, 600, 436, 4, "#4a1a10", 0.3, seed=2)


def x_c_meio(c):
    caneca(c, 600, GY - 1, "#f4ecd8")
    pote_comida_cao(c, 360, GY + 10, "#d83a3a")
    osso(c, 395, GY + 14, 14, ang=0.2)
    bola(c, 340, GY + 16, 8, "#f0d040", "#d83a3a")
    chinelo(c, 760, GY + 14, "#3aa858")
    livros_chao(c, 530, GY + 8, 2, seed=3)
    lata(c, 800, GY + 8, 10, "#3a78b8")


def x_c_frente(c):
    frente_pendentes(c, "vinhas", seed=6, cor="#173a1c", cor2="#25602b", n=4)


def x_m_fundo(c):
    L = c.L
    poste_fios(c, 40, 350, 190, "#6a5a48", [(18, 166, 140, 170)])
    for x in (210, 560):
        L.fill(rect(x, 118, x + 30, 120), hx("#a85a5a"))
    c.ilumina(530, 140, 100, "#FFD890", 0.25, "PULSO", prof=50)


def x_m_chao(c):
    pegadas(c, 90, 330, 438, 6, "#5a5444", 0.3, seed=2)
    pegadas(c, 560, 780, 440, 6, "#5a5444", 0.3, seed=3)
    riscos_piso(c, 348, 428, 60, seed=4, claro_="#f4ecd8", escuro_="#5a5444", k=0.16)
    manchas(c, 350, 428, "#5a5444", 6, seed=5, k=0.16)
    c.L.fill(rect(300, 436, 340, 437), hx("#f0d040"))


def x_m_meio(c):
    pote_comida_cao(c, 580, GY + 10, "#d83a3a")
    caixa_papelao(c, 60, GY + 4, 28, 22, "#c8a060")
    bola_ten(c, 610, GY + 14, 6)
    lata(c, 120, GY + 6, 10, "#d83a3a")
    placa(c, 360, GY + 4, 38, 22, "#f8e060", "#d83a3a", poste_h=30)
    vaso_flor_pequeno(c, 760, GY + 6, 18)
    caneca(c, 200, GY - 28, "#d8503a")


def x_m_frente(c):
    frente_pendentes(c, "bandeirolas", seed=8, cor="#d83a3a", cor2="#3aa858", n=6)


aplicar(AMBIENTES, {
    "trabalho": dict(fundo=x_t_fundo, chao=x_t_chao, meio=x_t_meio, frente=x_t_frente),
    "lazer": dict(fundo=x_l_fundo, chao=x_l_chao, meio=x_l_meio, frente=x_l_frente),
    "casa": dict(fundo=x_c_fundo, chao=x_c_chao, meio=x_c_meio, frente=x_c_frente),
    "comer": dict(fundo=x_m_fundo, chao=x_m_chao, meio=x_m_meio, frente=x_m_frente),
})


from props_final import aplicar_final
import props_final_temas
aplicar_final(AMBIENTES, "cachorro_caramelo")
