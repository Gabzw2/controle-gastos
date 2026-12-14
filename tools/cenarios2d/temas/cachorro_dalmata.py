"""Tema DALMATA INVESTIDOR: Trabalho = pregao da bolsa de valores; Lazer = campo de golfe com skyline; Casa = cobertura de luxo
com vidracaria; Comer = lounge/bar no terraco ao entardecer."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props import crystal, crystal_cluster, book_rows, rock
from props_cao_coruja import *
from mundo import YH

NOME = "Dálmata Investidor"
PAL = dict(pedra="#1c2438", pedra_claro="#4a5a7a", piso="#2a3048", madeira="#4a3226", metal="#aab0bc", ouro="#d8b050",
           luz="#bfe8ff", luz2="#ffd890", tecido="#1a3a5a", neblina="#10182c")


def _skyline(c, base, cor1, cor2, jan, n=10, seed=3):
    rng = np.random.default_rng(seed)
    lst = []
    x = 0
    while x < 512:
        w = int(rng.integers(26, 56)); h = int(rng.integers(90, 240))
        lst.append((x, w, h, "plana" if rng.random() < 0.7 else "ponta"))
        x += w + int(rng.integers(0, 10))
    ceus.torres(c, lst, base, cor1, None, janelas=jan)
    lst2 = []
    x = 10
    while x < 512:
        w = int(rng.integers(24, 44)); h = int(rng.integers(50, 120))
        lst2.append((x, w, h, "plana"))
        x += w + int(rng.integers(6, 30))
    ceus.torres(c, lst2, base + 24, cor2, None, janelas=jan)


def _ceu_dia_golfe(c):
    ceus.degrade(c, [(0, "#4a98d8"), (180, "#8ac8f0"), (300, "#dceef4"), (448, "#c8e0c0")])
    ceus.nuvens(c, [(100, 80, 70, 18, "#ffffff"), (350, 60, 80, 20, "#ffffff")], seed=6)
    _skyline(c, 330, "#8aa0b8", "#6a8098", None, seed=3)


def _ceu_noite(c):
    ceus.degrade(c, [(0, "#06081a"), (200, "#141a3a"), (330, "#2a3260"), (448, "#3a3a6a")])
    ceus.estrelas(c, 50, 140, ("#dff0ff", "#ffffff"), seed=5)
    ceus.astro(c, 120, 80, 16, "#f0ecd8", brilho=0.5)
    _skyline(c, 380, "#141a34", "#0c1226", "#ffd890", seed=5)


def _ceu_entardecer(c):
    ceus.degrade(c, [(0, "#2a2a6a"), (120, "#8a4a8a"), (240, "#e8806a"), (330, "#f8c080"), (448, "#a86a5a")])
    ceus.estrelas(c, 30, 80, ("#ffffff",), seed=8)
    ceus.nuvens(c, [(120, 150, 90, 10, "#f8a8a0"), (380, 190, 100, 12, "#f8b8a0")], seed=2)
    _skyline(c, 372, "#4a3a6a", "#2a2248", "#ffd890", seed=9)


def _frente(c, seed=3, tipo="moveis", cor="#0a0e16", cor2="#18202e"):
    frente_bordas(c, tipo, seed=seed, cor=cor, cor2=cor2, n_glow=10, glow="#bfe0ff")


# ------------------------------------------------------------------------------------------------ TRABALHO: pregao
def t_longe(c):
    _ceu_noite(c)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#141c30", base="#0c1220", seed=3, ruido=0.2)
    telao(c, 70, 22, 700, 150, cor="#58d8ff", n=5, seed=4, graf="#4aff9a", forca=0.5, tipo="velas")
    faixa_ticker(c, 70, 700, 160, 14, seed=2)
    faixa_ticker(c, 70, 700, 176, 14, seed=7)
    telao(c, 20, 200, 160, 280, cor="#4a8aff", n=2, seed=9, graf="#ffd05a")
    telao(c, 610, 200, 750, 280, cor="#4a8aff", n=2, seed=12, graf="#4aff9a")
    for x in (40, 370, 700):
        arq.pilastra(c, x, 0, 345, 12, cor="#2a3652")
    estandarte(c, 330, 190, 22, 70, "#1a3a5a", "#d8b050", "moeda")
    estandarte(c, 430, 190, 22, 70, "#1a3a5a", "#d8b050", "moeda")
    arq.rodape(c, 322, 345, "#2a3652")
    c.luz(380, 80, 200, hx("#58d8ff"), 0.35, "PULSO")


def t_chao(c):
    chaos.lajes(c, "#2e3652", tile=100, seed=5, haze=("#10182c", 0.5, 60), hi=1.2)
    chaos.tapete(c, y0=352, y1=420, x0=120, x1=904, cor="#10281e", borda="#d8b050", faixa="#1e4a38", losango=None, franjas=None)


def t_meio(c):
    L = c.L
    for x, sd in ((200, 1), (840, 4)):
        ty = escrivaninha(c, x, GY + 3, w=240, h=46, tampo="#d8dce4", corpo="#2a3652")
        monitor(c, x - 66, ty, 48, 34, tela="#4aff9a", graf=("#4aff9a", "velas"), seed=sd)
        monitor(c, x, ty, 48, 34, tela="#58d8ff", graf=("#ffd05a", "linha"), seed=sd + 1)
        monitor(c, x + 66, ty, 48, 34, tela="#ff7a7a", graf=("#ff7a7a", "linha"), seed=sd + 2)
    cadeira(c, 310, GY + 2, -1, "#1a3a5a", 60)
    cadeira(c, 730, GY + 2, 1, "#1a3a5a", 60)
    pedestal(c, 620, GY + 2, 40, 28, "#6a5a3a")
    sino_templo(c, 620, GY - 56, 14, "#d8b050")
    L.fill(rect(618, GY - 78, 622, GY - 56), hx("#6a5a3a"))
    pilha_livros(c, 90, GY + 2, 4, 30, seed=2)
    planta(c, 460, GY + 3, 50, "#2a3652", "#3a9a4a", seed=3)
    tigela_cao(c, 410, GY + 7, 18, "#d8b050", osso_=True)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5, "canos", "#080c14", "#141c2c")


# ------------------------------------------------------------------------------------------------ LAZER: golfe
def l_longe(c):
    _ceu_dia_golfe(c)


def l_fundo(c):
    L = c.L
    ceus.silhueta(c, 336, 26, 34, "#5a9a5a", "#4a8a4a", haze=0.3, haze_cor="#dceef4", seed=51)
    ceus.arvores_silh(c, 352, "#3a7a3a", n=16, h=(70, 140), larg=(30, 52), seed=4, topo="#4a9a4a")
    L.paint(ell(520, 352, 220, 26), hx("#6ab8e0"), ld=(0, -1), tones=3)
    L.shade_add(ell(520, 352, 220, 26), hx("#ffffff"), 0.1)
    for x in (400, 460, 540, 640):
        L.fill(line([(x - 20, 346), (x + 20, 346)], 1), hx("#d8f0ff"))
    arvore(c, 70, 352, 190, "copa", "#6a4a30", "#3a8a3a", "#5aaa4a", seed=3)
    arvore(c, 700, 352, 180, "copa", "#6a4a30", "#2a7a3a", "#4a9a4a", seed=6)


def l_chao(c):
    chaos.terreno(c, "#4aa24a", "#3a8a3a", "grama", seed=6, amp=8, rim="#a8e078", bias=0.2)
    c.L.paint(ell(800, 418, 120, 14), hx("#e8d8a0"), ld=(0, -1), tones=3, grain=0.4, seed=3)
    c.L.paint(ell(260, 430, 80, 10), hx("#8ad06a"), ld=(0, -1), tones=3)


def l_meio(c):
    L = c.L
    carrinho_golfe(c, 150, GY + 4, 96)
    bandeira_golfe(c, 330, GY + 6, 86, "#d83a3a")
    bola(c, 300, GY + 10, 4, "#ffffff", "#c8c8c8")
    bola(c, 470, GY + 12, 4, "#ffffff", "#c8c8c8")
    banco(c, 740, GY + 3, 80, "#c8c0a8")
    mesa_alta(c, 880, GY + 3, 20, 44, "#f4ecd8", "#6a6a74")
    calice(c, 880, GY - 46, "#c8c8d0", "#d8e8f0")
    moita(c, 600, GY, 46, 26, "#2a7a3a", "#3a9a4a", flores="#fff0a0", seed=2)
    moita(c, 960, GY + 2, 40, 24, "#2a7a3a", "#3a9a4a", flores="#ff9ab0", seed=3)
    osso(c, 540, GY + 10, 14, ang=0.2)
    pix.outline(L, 0.3)


def l_frente(c):
    frente_bordas(c, "galhos", seed=6, cor="#143a1c", cor2="#25602b", n_glow=10, glow="#fff0a0")


# ------------------------------------------------------------------------------------------------ CASA: cobertura
def c_longe(c):
    _ceu_noite(c)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#3a322c", base="#241e1a", seed=7, ruido=0.25)
    for x in (20, 640, 735):
        L.paint(rect(x, 0, x + 6, 345), hx("#1a1612"), ld=(-1, 0), tones=3)
    moldura_vidro(c, 150, 24, 560, 300, "#14100e", 4)
    quadro(c, 640, 120, 80, 100, "#d8b050", "paisagem", ("#2a3a6a", "#d8503a"))
    quadro(c, 60, 130, 50, 70, "#d8b050", "retrato", ("#e8dcb8", "#3a2a22"))
    arq.rodape(c, 322, 345, "#14100e")
    L.paint(rect(0, 2, 767, 12), hx("#14100e"), ld=(0, 1), tones=3)


def c_chao(c):
    chaos.tabuas(c, "#4a382a", seed=3, tile=300, haze=("#14100e", 0.5, 60))
    chaos.tapete(c, y0=348, y1=428, x0=190, x1=740, cor="#e8e0d0", borda="#d8b050", faixa="#c8b898", losango=None, franjas="#e8e0d0")


def c_meio(c):
    L = c.L
    sofa(c, 240, GY + 4, 190, 54, "#2a2a34", "#d8b050")
    ty = mesa_baixa(c, 400, GY + 6, 70, 22, "#14100e", "#d8b050")
    calice(c, 390, ty, "#d8b050", "#a02a3a")
    cama_cao(c, 520, GY + 8, 64, "#1a3a5a", "#e8e0d0")
    osso(c, 520, GY - 10, 20, "#f4ecd8", 0.2)
    abajur(c, 90, GY + 3, 80, "#e8dcb8")
    abajur(c, 690, GY + 3, 70, "#e8dcb8")
    book_rows(L, 840, 170, 990, GY + 2, 5, np.random.default_rng(3), shelf="#14100e")
    trofeu(c, 870, 170, 30)
    trofeu(c, 920, 170, 36)
    trofeu(c, 960, 170, 26, "#c0c8d0")
    planta(c, 770, GY + 3, 70, "#14100e", "#2a8a3a", seed=3)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7, "cortina", "#120c08", "#241810")


# ------------------------------------------------------------------------------------------------ COMER: lounge no terraco
def m_longe(c):
    _ceu_entardecer(c)


def m_fundo(c):
    L = c.L
    for x, w, h in ((40, 70, 230), (240, 90, 280), (500, 80, 250), (660, 100, 200)):
        predio(c, x, 350, w, h, "#3a2e5a", "#ffd890", 0.45, seed=x, antena=(x == 240))
    # guarda-corpo de vidro
    L.fill(rect(0, 310, 767, 345), hx("#bfe8ff"), 50)
    L.paint(rect(0, 306, 767, 312), hx("#aab0bc"), ld=(0, -1), tones=3)
    for x in range(0, 768, 64):
        L.paint(rect(x, 306, x + 4, 346), hx("#8a90a0"), ld=(-1, 0), tones=3)
    festao(c, 0, 380, 24, 30, 12)
    festao(c, 380, 768, 24, 30, 12)


def m_chao(c):
    chaos.tabuas(c, "#6a5a48", seed=7, tile=280, haze=("#3a2a3a", 0.45, 60))


def m_meio(c):
    L = c.L
    ty = bancada(c, 840, GY + 4, 250, 56, "#d8b050", "#1c2438", 4)
    for k, x in enumerate((790, 840, 890)):
        calice(c, x, ty, "#c8c8d0", "#d8e8f0")
    for x in (740, 810, 880, 950):
        banqueta(c, x, GY + 15, 40, "#d8b050", "#8a8a96")
    for x in (170, 340):
        ty2 = mesa_alta(c, x, GY + 4, 24, 58, "#2a2a34", "#c8a850")
        calice(c, x - 8, ty2, "#c8c8d0", "#d83a5a")
        prato(c, x + 8, ty2 + 1, 10, "#c8803a", "#f4ecd8")
        banqueta(c, x - 36, GY + 15, 40, "#1a3a5a", "#8a8a96")
        banqueta(c, x + 36, GY + 15, 40, "#1a3a5a", "#8a8a96")
    braseiro(c, 560, GY + 4, 44, "#ffa050", None, 0.6, 40)
    planta(c, 40, GY + 3, 76, "#2a2a34", "#2a8a3a", seed=4)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8, "galhos", "#10101e", "#1c1c30")


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#06081A", "#2E3652"), luz=("#BFE8FF", "#080C14"),
                    emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#BFE8FF", tam=1.3, periodo=6)],
                    vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=140, cor="#DFF0FF", n=14, alfa=0.8, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=("#4A98D8", "#C8E0C0"), luz=("#FFF0C0", "#14301A"),
                 emissores=[emissor("FOLHA", 8, 0, 0, 1024, 200, "#6AA04A", "#A8D870", tam=2.0, periodo=10),
                            emissor("BRILHO", 24, 0, 60, 1024, 380, "#FFFFFF", tam=1.4, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A4A2A", n=4, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.7, seed=5, periodo=40),
                        vivo("FEIXE", "FUNDO", 300, 0, a=80, b=340, cor="#FFF0C0", n=1, alfa=0.22, seed=3)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#141A3A", "#4A382A"), luz=("#FFD8A0", "#14100E"),
                emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFE0B0", tam=1.3, periodo=6)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=160, cor="#DFF0FF", n=16, alfa=0.8, seed=3),
                       vivo("COMETA", "LONGE", 60, 40, a=200, b=70, cor="#FFFFFF", alfa=0.7, seed=4, periodo=16)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=("#8A4A8A", "#A86A5A"), luz=("#FFC0A0", "#1C1030"),
                 emissores=[emissor("BRASA", 6, 540, 300, 580, 340, "#FFC060", "#FF8030", tam=1.0, periodo=3),
                            emissor("BRILHO", 26, 0, 60, 1024, 380, "#FFD8A0", tam=1.4, periodo=6)],
                 vivos=[vivo("CHAMA", "MEIO", 556, 316, a=12, b=20, cor="#FF9A40", cor2="#FFE080", alfa=1.0, seed=3),
                        vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=100, cor="#2A1A3A", n=3, alfa=1.0, seed=6),
                        vivo("NUVENS", "LONGE", 0, 100, a=512, b=100, cor="#F8A8A0", n=2, alfa=0.6, seed=5, periodo=45)]),
}
