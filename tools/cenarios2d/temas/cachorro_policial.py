"""Tema CAO FISCAL (policial): Trabalho = delegacia; Lazer = patio de treino K9 com viatura; Casa = alojamento com beliche;
Comer = lanchonete 24h de rosquinhas com neon."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props import crystal, crystal_cluster, book_rows, rock
from props_cao_coruja import *
from props_cao_coruja_2 import *
from mundo import YH

NOME = "Cão Fiscal"
PAL = dict(pedra="#34425e", pedra_claro="#7a8aa8", piso="#5a6a8a", madeira="#6a5a48", metal="#aab0bc", ouro="#f0c040",
           luz="#ffe8b0", luz2="#ffcf70", tecido="#2a4a8a", neblina="#202a44")


def _ceu_tarde(c):
    ceus.degrade(c, [(0, "#3a78c8"), (180, "#78b0e0"), (300, "#f0d8a0"), (448, "#e8b878")])
    ceus.nuvens(c, [(90, 70, 70, 18, "#fff4e0"), (360, 100, 90, 22, "#fff4e0")], seed=2)
    ceus.silhueta(c, 336, 40, 40, "#7a8aa8", "#5a6a8a", haze=0.4, haze_cor="#f0d8b0", seed=31)
    ceus.torres(c, [(20, 36, 100, "plana"), (70, 30, 70, "plana"), (300, 40, 120, "plana"), (360, 30, 80, "plana"), (410, 44, 104, "plana")], 366, "#6a7a98", None, janelas="#ffe8b0")


def _ceu_noite_cidade(c, chuva=False):
    ceus.degrade(c, [(0, "#0a0e22"), (200, "#1c2650"), (330, "#3a4a7a"), (448, "#4a5a88")])
    ceus.estrelas(c, 70, 160, ("#dff0ff", "#ffffff"), seed=3)
    ceus.astro(c, 400, 80, 18, "#f0e8d0", brilho=0.5)
    ceus.torres(c, [(0, 40, 160, "plana"), (50, 36, 120, "plana"), (110, 50, 190, "plana"), (190, 40, 100, "plana"), (250, 44, 150, "plana"), (320, 36, 130, "plana"), (380, 50, 180, "plana"), (450, 40, 110, "plana")], 380, "#1c2442", None, janelas="#ffd890")
    ceus.torres(c, [(20, 30, 80, "plana"), (90, 26, 60, "plana"), (160, 34, 90, "plana"), (300, 28, 70, "plana"), (420, 30, 84, "plana")], 400, "#10162c", None, janelas="#ffc870")


def _frente(c, seed=3, tipo="folhas"):
    if tipo == "folhas":
        frente_bordas(c, "galhos", seed=seed, cor="#14301a", cor2="#22502a", n_glow=12, glow="#fff0a0")
    elif tipo == "moveis":
        frente_bordas(c, "moveis", seed=seed, cor="#10182a", cor2="#1c2a44", n_glow=8, glow="#bfe0ff")
    else:
        frente_bordas(c, tipo, seed=seed, cor="#2a1018", cor2="#401a28", n_glow=8, glow="#ffd890")


# ------------------------------------------------------------------------------------------------ TRABALHO: delegacia
def t_longe(c):
    _ceu_tarde(c)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#4a5a7a", base="#34425e", seed=5, ruido=0.4)
    L.paint(rect(0, 200, 767, 204), hx("#f4ecd8"), ld=(0, -1), tones=3)
    L.paint(rect(0, 204, 767, 345), hx("#2a364e"), ld=(0, -1), tones=3, grain=0.2, seed=3)
    arq.janela(c, 340, 50, 180, 100, estilo="retangular", cor="#aab0bc", vidro=None)
    for yy in range(56, 176, 9):
        L.fill(rect(340, yy, 440, yy + 2), hx("#d8dce8"))
    quadro_procurados(c, 130, 118, 150, 100)
    quadro(c, 384, 262, 56, 40, "#aab0bc", "mapa", ("#d8d0b0", "#3a6ab8"), seed=4)
    estandarte(c, 480, 24, 24, 80, "#2a4a8a", "#f0c040", "estrela")
    estandarte(c, 740, 24, 24, 80, "#2a4a8a", "#f0c040", "estrela")
    for x in (80, 330, 520, 700):
        L.paint(rect(x, 6, x + 60, 14), hx("#eaf4ff"), ld=(0, -1), tones=3)
        L.glow(x + 30, 14, 40, hx("#eaf4ff"), 0.35, ry=18)
    sirene(c, 280, 40, "#ff3a3a", 0.4, 50)
    escudo_distintivo(c, 250, 245, 1.4)
    cela_grades(c, 560, 120, 700, 300)
    relogio(c, 470, 52, 12, "#f4ecd8", "#2a2a34")
    arq.rodape(c, 322, 345, "#2a364e")
    c.luz(370, 30, 120, hx("#eaf4ff"), 0.3, "PULSO")


def t_chao(c):
    chaos.lajes(c, "#5a6a8a", tile=92, seed=4, haze=("#202a44", 0.5, 60))
    tapete_motivos(c, "estrela", y0=350, y1=420, x0=80, x1=944, cor="#22407a", borda="#f0c040", motivo_cor="#f0c040", motivo_cor2="#22407a", faixa="#4a6ab0", passo=60, franjas="#f0c040")


def t_meio(c):
    L = c.L
    ty = escrivaninha(c, 230, GY + 3, w=170, h=44, tampo="#8a7a60", corpo="#5a4a38")
    monitor(c, 190, ty, 48, 32, tela="#58d8ff", seed=1)
    pilha_livros(c, 262, ty + 1, 4, 30, seed=3)
    pergaminho(c, 290, ty + 1, 16)
    cadeira(c, 340, GY + 2, -1, "#2a4a8a", 56)
    for x in (66, 106):
        arquivo(c, x, GY + 2, 34, 74 if x == 66 else 56, "#7a8a9a")
    bancada(c, 800, GY + 4, 230, 50, "#c8c0a8", "#4a5878", 4)
    monitor(c, 760, GY - 48, 44, 30, tela="#7affc0", seed=3)
    pilha_livros(c, 850, GY - 46, 3, 28, seed=5)
    bandeira(c, 960, GY + 4, 130, 54, "#2a4a8a", "#f0c040")
    cone(c, 600, GY + 8, 20)
    planta(c, 480, GY + 2, 50, "#8a7a60", "#3a9a4a", seed=3)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5, "moveis")


# ------------------------------------------------------------------------------------------------ LAZER: patio de treino K9
def l_longe(c):
    _ceu_tarde(c)


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 348, "#4a7a4a", n=12, h=(90, 160), larg=(36, 60), seed=15)
    # predio da academia
    L.paint(rect(300, 190, 560, 350), hx("#8a96b0"), ld=(-0.3, -0.9), tones=4, grain=0.3, seed=3)
    L.paint(rect(292, 180, 568, 194), hx("#5a6a88"), ld=(0, -1), tones=3)
    for x in range(320, 540, 46):
        L.paint_v(rect(x, 220, x + 28, 280), hx("#ffe8a0"), hx("#c89a50"), dither=False)
    L.paint(rrect(400, 290, 460, 350, 2), hx("#2a4a8a"), ld=(-0.4, -0.9), tones=3)
    bandeira(c, 580, 350, 150, 60, "#2a4a8a", "#f0c040")
    cerca(c, 0, 260, 350, 36, "#aab0bc", 8, "postes")
    cerca(c, 580, 768, 350, 36, "#aab0bc", 8, "postes")
    for x in (60, 700):
        arvore(c, x, 350, 170, "copa", "#6a4a30", "#3a8a3a", "#5aaa4a", seed=x)


def l_chao(c):
    chaos.terreno(c, "#7a9a4a", "#5a7a3a", "grama", seed=5, amp=12, rim="#c0e078")
    c.L.paint(rect(0, 392, pix.W, 424), hx("#b8946a"), ld=(0, -1), tones=3, grain=0.3, seed=9)
    c.L.fill(rect(0, 392, pix.W, 393), hx("#d8b88a"))


def l_meio(c):
    L = c.L
    viatura(c, 150, GY + 4, 170)
    barra_salto(c, 340, GY + 4, 90, 44)
    cone(c, 400, GY + 6, 20)
    tunel_treino(c, 700, GY + 4, 140, 58)
    rampa_a(c, 860, GY + 4, 150, 100)
    barra_salto(c, 570, GY + 6, 70, 30, ("#4a8ad8", "#f4ecd8"))
    for x in (600, 630, 780):
        cone(c, x, GY + 8, 18)
    osso(c, 480, GY + 10, 14, ang=0.1)
    bola(c, 440, GY + 8, 7, "#f0c040", "#d83a3a")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: alojamento
def c_longe(c):
    _ceu_noite_cidade(c)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#566080", base="#3c4562", seed=6, ruido=0.3)
    L.paint(rect(0, 220, 767, 224), hx("#d8c8a0"), ld=(0, -1), tones=3)
    arq.janela(c, 330, 50, 200, 100, estilo="retangular", cor="#7a7a88", vidro=None)
    L.fill(rect(330, 125, 430, 127), hx("#5a5a68"))
    quadro(c, 130, 80, 40, 30, "#c8a85a", "diploma", ("#f4ecd8", "#5a5a68"))
    for k in range(4):
        medalha_x = 188 + k * 14
        L.fill(line([(medalha_x, 66), (medalha_x, 84)], 1), hx("#d83a3a"))
        L.fill(ell(medalha_x, 88, 4), hx("#f0c040") if k % 2 else hx("#c0c8d0"))
    quadro(c, 560, 90, 60, 44, "#7a6a50", "paisagem", ("#2a3a6a", "#3a5a8a"))
    quadro(c, 660, 112, 34, 44, "#7a6a50", "cartaz", ("#e8dcb8", "#6a5a4a"))
    arq.rodape(c, 322, 345, "#1c2236")
    lanterna_papel(c, 290, 60, 10, "#ffcf70", fio=60, forca=0.3)


def c_chao(c):
    chaos.tabuas(c, "#6a5a48", seed=8, tile=260, haze=("#1c1a22", 0.5, 60))
    tapete_pegadas(c, y0=348, y1=426, x0=340, x1=690, cor="#2a3a5a", borda="#d8c8a0", pata="#d8c8a0", faixa="#4a5a7a", passo=56, franjas="#d8c8a0", osso_=True)


def c_meio(c):
    L = c.L
    beliche(c, 150, GY + 4, 160, 132, "#6a5a48", "#3a5a8a", "#8a3a3a")
    cama_cao(c, 300, GY + 8, 64, "#2a4a8a", "#f4e8d0")
    armario_locker(c, 640, GY + 3, 70, 104, "#5a6a82", 2)
    armario_locker(c, 720, GY + 3, 36, 92, "#6a7a92", 1)
    ty = mesa_baixa(c, 860, GY + 3, 80, 40, "#7a6a50", "#4a3a28")
    orbe(c, 860, ty - 24, 10, "#ffcf70", pedestal="#5a4a38", yb=ty + 1)
    pilha_livros(c, 892, ty + 1, 3, 24, seed=2)
    cadeira(c, 930, GY + 3, 1, "#2a4a8a", 50)
    tigela_cao(c, 440, GY + 5, 20, "#aab0bc", osso_=False)
    bau(c, 500, GY + 4, 40, 26, "#5a4a38", "#aab0bc")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7, "moveis")


# ------------------------------------------------------------------------------------------------ COMER: lanchonete 24h de rosquinhas
def m_longe(c):
    _ceu_noite_cidade(c)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#e8a0b8", base="#c8789a", seed=3, ruido=0.08)
    L.paint(rect(0, 190, 767, 200), hx("#3ab8b0"), ld=(0, -1), tones=3)
    L.paint(rect(0, 200, 767, 345), hx("#f4ecd8"), ld=(0, -1), tones=3)
    for x in range(0, 768, 24):
        L.fill(rect(x, 200, x, 345), hx("#3ab8b0"))
    arq.janela(c, 30, 60, 180, 130, estilo="retangular", cor="#aab0bc", vidro=None)
    neon(c, 330, 70, 150, 50, "#ff4a9a", "#1a1420", "rosquinha", 0.55)
    neon(c, 600, 120, 100, 34, "#58d8ff", "#1a1420", "barra", 0.4)
    L.paint(rect(470, 50, 570, 150), hx("#26302c"), ld=(0, -1), tones=3)
    for k in range(6):
        L.fill(rect(480, 62 + k * 14, 480 + 40 + (k % 3) * 14, 62 + k * 14), hx("#f4ecd8"))
    prateleira(c, 330, 150, 150, "#6a3a2a", "potes", seed=4)
    relogio(c, 700, 70, 13, "#f4ecd8", "#d83a6a")


def m_chao(c):
    piso_xadrez(c, "#f0e8d8", "#2a2a34", haze="#3a2a3a")


def m_meio(c):
    L = c.L
    ty = bancada(c, 780, GY + 4, 280, 54, "#f4ecd8", "#d83a6a", 5)
    cafeteira(c, 880, ty + 2)
    for x, col in ((700, "#ff7ab0"), (730, "#f0c040"), (760, "#9a6a3a")):
        rosquinha(c, x, ty - 2, 8, "#d8a050", col)
    xicara(c, 810, ty, 6)
    for x in (640, 720, 800, 880):
        banqueta(c, x, GY + 14, 38, "#d83a6a")
    # cabine (booth) a esquerda
    jukebox(c, 80, GY + 2, 60, 90)
    ty2 = mesa(c, 260, GY + 4, w=110, h=38, tampo="#f4ecd8", perna="#aab0bc")
    xicara(c, 240, ty2 + 1, 5)
    rosquinha(c, 280, ty2, 7)
    L.paint(rrect(150, GY - 50, 176, GY, 5), hx("#d83a6a"), ld=(-0.5, -0.8), tones=3)
    L.paint(rrect(344, GY - 50, 370, GY, 5), hx("#d83a6a"), ld=(0.5, -0.8), tones=3)
    L.paint(rect(150, GY - 26, 190, GY - 6), claro(hx("#d83a6a"), 1.1), ld=(0, -1), tones=3)
    L.paint(rect(330, GY - 26, 370, GY - 6), claro(hx("#d83a6a"), 1.1), ld=(0, -1), tones=3)
    osso(c, 480, GY + 10, 14, ang=0.2)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8, "moveis")


_TARDE = ("#3A78C8", "#E8B878")
_NOITE = ("#0A0E22", "#4A5A88")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_TARDE, luz=("#EAF4FF", "#10182A"),
                    emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#EAF4FF", tam=1.3, periodo=6)],
                    vivos=[vivo("FEIXE", "FUNDO", 350, 50, a=90, b=290, cor="#FFE8B0", n=1, alfa=0.25, seed=3),
                           vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFF4E0", n=2, alfa=0.7, seed=5, periodo=40)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_TARDE, luz=("#FFE0A0", "#2A2010"),
                 emissores=[emissor("FOLHA", 10, 0, 0, 1024, 200, "#6AA04A", "#A8D870", tam=2.0, periodo=10),
                            emissor("BRILHO", 26, 0, 60, 1024, 380, "#FFF0A0", tam=1.5, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A3A4A", n=4, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFF4E0", n=3, alfa=0.7, seed=5, periodo=40),
                        vivo("FEIXE", "FUNDO", 300, 0, a=80, b=340, cor="#FFF0A0", n=1, alfa=0.2, seed=2)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#0A0E22", "#6A5A48"), luz=("#FFC890", "#10101A"),
                emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFE0B0", tam=1.3, periodo=6)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=160, cor="#DFF0FF", n=16, alfa=0.8, seed=3),
                       vivo("FEIXE", "FUNDO", 350, 50, a=70, b=290, cor="#BFD8FF", n=1, alfa=0.18, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#C8789A", "#2A2A34"), luz=("#FFB0D0", "#201020"),
                 emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFB0D0", tam=1.3, periodo=6),
                            emissor("VAPOR", 6, 860, 300, 900, 330, "#F4ECD8", tam=1.4, periodo=5, alfa=0.5)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=160, cor="#DFF0FF", n=14, alfa=0.8, seed=5),
                        vivo("COLUNA", "MEIO", 880, 300, a=40, b=8, cor="#F4ECD8", n=4, alfa=0.14, seed=6, periodo=5)]),
}


# ================================================================================================ CAPRICHO (extras por camada)
def x_t_fundo(c):
    L = c.L
    fiacao(c, 0, 120, 20, 14, "#14182a", 2, n=2, seed=2)
    cartaz(c, 24, 70, 34, 44, "#f4ecd8", "listras", "#d83a3a")
    cartaz(c, 68, 120, 30, 40, "#f0d8a0", "texto", "#2a4a8a")
    post_its(c, 292, 150, 5, 3)
    post_its(c, 120, 236, 4, 2)
    cartaz(c, 20, 240, 34, 44, "#cfd8ec", "pata", "#2a4a8a")
    quadro_fotos(c, 464, 262, 3, "#aab0bc", seed=3, tema="cao")
    calendario(c, 570, 52, 34, 46)
    placa_nome(c, 360, 190, 56, 11, "#f0c040", "#10182a")
    placa_nome(c, 590, 306, 100, 12, "#aab0bc", "#10182a")
    for x in (590, 650):
        L.fill(rect(x, 112, x + 1, 120), hx("#aab0bc"))
    manchas(c, 20, 330, "#10182a", 9, seed=4, k=0.18)
    rachaduras(c, 210, 330, 4, seed=5, cor="#10182a")
    rodape_sombra(c, 330, 14, "#10182a", 0.35)
    c.ilumina(390, 100, 150, "#BFD8FF", 0.3, "PULSO", prof=50, tremor=0.1, glow=0.15)
    c.ilumina(110, 18, 110, "#EAF4FF", 0.25, "PULSO", prof=40)
    c.ilumina(610, 18, 110, "#EAF4FF", 0.25, "PULSO", prof=40)
    c.ilumina(280, 44, 100, "#FF3A3A", 0.3, "PULSO", prof=40, tremor=0.8)


def x_t_chao(c):
    riscos_piso(c, 348, 446, 60, seed=3, claro_="#aab8d8", escuro_="#10182a", k=0.16)
    manchas(c, 350, 446, "#10182a", 6, seed=4, k=0.22, rx=(30, 90), ry=(6, 14))
    pegadas(c, 80, 320, 436, 5, "#10182a", 0.3, seed=2)
    pegadas(c, 720, 950, 438, 5, "#10182a", 0.3, seed=3)


def x_t_meio(c):
    ty = GY + 3 - 44
    caneca(c, 270, ty, "#f4ecd8"); quepe(c, 160, ty + 2)
    algemas(c, 300, ty); post_its(c, 215, ty - 30, 2, 5)
    pilha_caixas(c, 530, GY + 4, 3, 36, 20, "#b8905a", seed=2)
    megafone(c, 700, GY + 6)
    pote_comida_cao(c, 610, GY + 10, "#2a4a8a")
    lata(c, 860, GY - 44, 10, "#d83a3a"); caneca(c, 840, GY - 46, "#d8503a")
    bola_ten(c, 460, GY + 14, 6)
    corda_brinquedo(c, 400, GY + 14, 24, "#2a4a8a")
    fita_isolamento(c, 20, 66, GY - 20, 4, 4)
    bebedouro(c, 1000, GY + 4, 56, "#d8e0e8", "#8ac8f0")


def x_t_frente(c):
    frente_pendentes(c, "cabos", seed=4, cor="#0c1220", cor2="#1c2a44", luz="#ff3a3a", n=5)


def x_l_fundo(c):
    L = c.L
    # torre de observacao e arquibancada
    L.paint(rect(640, 210, 664, 306), hx("#6a7280"), ld=(-1, 0), tones=3)
    L.paint(rect(620, 192, 684, 214), hx("#8a96b0"), ld=(0, -1), tones=3)
    L.fill(rect(626, 198, 678, 208), hx("#ffe8a0")); L.paint(rect(612, 186, 692, 194), hx("#2a4a8a"), ld=(0, -1), tones=3)
    for k in range(4):
        L.paint(rect(20 + k * 6, 290 - k * 8, 220 - k * 6, 298 - k * 8), hx("#aab0bc"), ld=(0, -1), tones=3)
    bandeirolas(c, 300, 560, 160, 16, 12, ("#2a4a8a", "#f0c040", "#d83a3a", "#f4ecd8"))
    placa(c, 40, 262, 80, 26, "#2a4a8a", "#f0c040", poste_h=0)
    cerca(c, 250, 300, 306, 22, "#aab0bc", 8, "postes")
    c.ilumina(652, 202, 100, "#FFE8A0", 0.3, "PULSO", prof=60)
    c.ilumina(600, 40, 200, "#FFD890", 0.3, "PULSO", prof=60, tremor=0.05, solar=True)


def x_l_chao(c):
    L = c.L
    for x in range(40, pix.W, 150):
        L.fill(rect(x, 394, x + 60, 395), hx("#f4ecd8")); L.fill(rect(x, 420, x + 60, 421), hx("#f4ecd8"))
    tufos(c, 350, 446, 110, "#3a6a2a", ("#ffe85a", "#ffffff"), seed=3, h=(4, 9))
    pegadas(c, 80, 360, 410, 8, "#6a5030", 0.35, seed=2)
    pegadas(c, 600, 940, 408, 8, "#6a5030", 0.35, seed=3)
    manchas(c, 395, 424, "#6a5030", 8, seed=6, k=0.2, rx=(20, 60), ry=(4, 8))


def x_l_meio(c):
    pneus(c, 40, GY + 6, 3, 11)
    pneus(c, 270, GY + 8, 2, 10)
    megafone(c, 520, GY + 8)
    bebedouro(c, 960, GY + 4, 52, "#d8e0e8", "#8ac8f0")
    placa(c, 480, GY + 6, 40, 20, "#2a4a8a", "#f0c040", poste_h=24)
    fita_isolamento(c, 620, 660, GY - 14, 4, 4)
    pote_comida_cao(c, 670, GY + 10, "#2a4a8a")
    caixa_papelao(c, 1000, GY + 4, 28, 22, "#b8905a")
    corda_brinquedo(c, 410, GY + 14, 24, "#d83a3a")
    quepe(c, 760, GY + 4)


def x_l_frente(c):
    frente_pendentes(c, "vinhas", seed=4, cor="#0f2a12", cor2="#1f5a24", n=6)


def x_c_fundo(c):
    L = c.L
    quadro_fotos(c, 20, 100, 3, "#c8a85a", seed=5, tema="cao")
    cartaz(c, 230, 90, 30, 40, "#e8dcb8", "estrela", "#2a4a8a")
    cartaz(c, 610, 230, 30, 40, "#e8dcb8", "texto", "#8a3a3a")
    post_its(c, 700, 240, 4, 4)
    relogio(c, 290, 150, 11, "#f4ecd8", "#2a2a34")
    colar_pendurado(c, 90, 220, "#d83a3a", "#f0c040")
    cartaz(c, 20, 240, 30, 40, "#cfd8ec", "pata", "#2a4a8a")
    for x in (100, 560):
        L.paint(rect(x, 6, x + 60, 12), hx("#ffe8b0"), ld=(0, -1), tones=3)
    manchas(c, 20, 330, "#10101a", 9, seed=2, k=0.2)
    rodape_sombra(c, 330, 14, "#10101a", 0.35)
    c.ilumina(430, 100, 150, "#7AA0D8", 0.3, "PULSO", prof=50, tremor=0.1, glow=0.2)
    c.ilumina(130, 14, 100, "#FFE8B0", 0.22, "PULSO", prof=40)
    c.ilumina(590, 14, 100, "#FFE8B0", 0.22, "PULSO", prof=40)


def x_c_chao(c):
    riscos_piso(c, 348, 446, 50, seed=8, claro_="#c8b898", escuro_="#10101a", k=0.16)
    manchas(c, 350, 446, "#10101a", 6, seed=9, k=0.22)
    pegadas(c, 60, 300, 436, 5, "#10101a", 0.3, seed=2)
    pegadas(c, 720, 960, 438, 5, "#10101a", 0.3, seed=3)


def x_c_meio(c):
    caneca(c, 880, GY - 38, "#f4ecd8")
    quepe(c, 770, GY + 2)
    livros_chao(c, 430, GY + 8, 3, seed=2)
    pote_comida_cao(c, 380, GY + 10, "#aab0bc")
    bola(c, 600, GY + 16, 8, "#f0c040", "#d83a3a")
    chinelo(c, 120, GY + 12, "#3a5a8a")
    algemas(c, 560, GY + 6)
    pilha_caixas(c, 990, GY + 4, 2, 30, 20, "#b8905a", seed=4)


def x_c_frente(c):
    frente_pendentes(c, "cabos", seed=6, cor="#10101a", cor2="#2a2a3a", luz="#ffe8b0", n=4)


def x_m_fundo(c):
    L = c.L
    fiacao(c, 200, 330, 22, 12, "#3a2a3a", 2, n=1, seed=3)
    cartaz(c, 20, 215, 30, 40, "#fff4f4", "estrela", "#d83a6a")
    cartaz(c, 60, 230, 30, 40, "#fff4f4", "pata", "#3ab8b0")
    quadro_fotos(c, 560, 230, 3, "#d83a6a", seed=3, tema="cao")
    post_its(c, 500, 216, 4, 5)
    placa_nome(c, 330, 140, 60, 10, "#f4ecd8", "#d83a6a")
    colar_pendurado(c, 120, 52, "#d83a6a", "#f0c040")
    manchas(c, 20, 330, "#3a1a2a", 8, seed=3, k=0.12)
    rodape_sombra(c, 330, 12, "#3a1a2a", 0.3)
    c.ilumina(100, 125, 140, "#FFB0D0", 0.25, "PULSO", prof=50, glow=0.15)
    c.ilumina(540, 100, 120, "#58D8FF", 0.22, "PULSO", prof=40)


def x_m_chao(c):
    riscos_piso(c, 348, 446, 60, seed=3, claro_="#ffffff", escuro_="#2a1a2a", k=0.14)
    manchas(c, 350, 446, "#3a1a2a", 6, seed=4, k=0.2, rx=(30, 90), ry=(6, 14))
    pegadas(c, 100, 330, 438, 5, "#3a1a2a", 0.25, seed=2)
    pegadas(c, 700, 940, 440, 5, "#3a1a2a", 0.25, seed=3)


def x_m_meio(c):
    pote_comida_cao(c, 560, GY + 10, "#d83a6a")
    caixa_papelao(c, 40, GY + 4, 30, 22, "#f4a0c0", "#ffffff")
    moedas_chao(c, 440, GY + 16, 5, seed=2)
    caneca(c, 330, GY - 34, "#3ab8b0")
    bola_ten(c, 610, GY + 14, 6, "#ff9ac8")
    vaso_flor_pequeno(c, 1000, GY + 6, 20)


def x_m_frente(c):
    frente_pendentes(c, "cabos", seed=8, cor="#2a1018", cor2="#401a28", luz="#ff7ab0", n=5)


aplicar(AMBIENTES, {
    "trabalho": dict(fundo=x_t_fundo, chao=x_t_chao, meio=x_t_meio, frente=x_t_frente),
    "lazer": dict(fundo=x_l_fundo, chao=x_l_chao, meio=x_l_meio, frente=x_l_frente),
    "casa": dict(fundo=x_c_fundo, chao=x_c_chao, meio=x_c_meio, frente=x_c_frente),
    "comer": dict(fundo=x_m_fundo, chao=x_m_chao, meio=x_m_meio, frente=x_m_frente),
})


from props_final import aplicar_final
import props_final_temas
aplicar_final(AMBIENTES, "cachorro_policial")
