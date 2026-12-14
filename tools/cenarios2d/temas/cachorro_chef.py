"""Tema CAO CHEF: cozinha de restaurante.  Trabalho = cozinha profissional; Lazer = horta de ervas e estufa nos fundos;
Casa = loft sob o telhado; Comer = salao do restaurante."""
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

NOME = "Cão Chef"
PAL = dict(pedra="#aab4be", pedra_claro="#e8eef2", piso="#8a94a0", madeira="#7a4a2c", metal="#b8c0cc", ouro="#d8a040",
           luz="#ffe0a0", luz2="#ffb050", tecido="#a82a2a", neblina="#c8a870")


def _ceu_dourado(c):
    ceus.degrade(c, [(0, "#5a98d0"), (170, "#a8c8e0"), (290, "#f8d8a0"), (448, "#f0b878")])
    ceus.nuvens(c, [(110, 80, 70, 18, "#ffe8c8"), (350, 120, 80, 20, "#ffe0b8")], seed=4)
    ceus.silhueta(c, 336, 44, 42, "#7a9aa8", "#5a7a88", haze=0.4, haze_cor="#f8d8a0", seed=41)
    ceus.arvores_silh(c, 396, "#4a7a48", n=12, h=(50, 100), larg=(26, 44), seed=3)


def _frente_cz(c, seed=3, tipo="moveis"):
    if tipo == "folhas":
        frente_bordas(c, "folhas", seed=seed, cor="#173a1c", cor2="#25602b", n_glow=12, glow="#fff0a0")
    elif tipo == "cortina":
        frente_bordas(c, "cortina", seed=seed, cor="#3a0e14", cor2="#5a1a22", n_glow=8, glow="#ffd890")
    else:
        frente_bordas(c, tipo, seed=seed, cor="#1a1a20", cor2="#2a2a34", n_glow=8, glow="#ffe0a0")


def _azulejo(c, y0, y1, cor="#eef2f4", junta="#aab4be", w=26):
    L = c.L
    L.paint(rect(0, y0, pix.W - 1, y1), hexa(cor), ld=(0, -1), tones=3, grain=0.2, seed=4)
    for x in range(0, pix.W, w):
        L.fill(rect(x, y0, x, y1), hexa(junta))
    for y in range(y0, y1, int(w * 0.6)):
        L.fill(rect(0, y, pix.W - 1, y), hexa(junta))


# ------------------------------------------------------------------------------------------------ TRABALHO: cozinha
def t_longe(c):
    _ceu_dourado(c)


def t_fundo(c):
    L = c.L
    _azulejo(c, 0, 345, "#9aaab6", "#6a7a88", 24)
    L.paint(rect(0, 280, 767, 345), hx("#6a7684"), ld=(0, -1), tones=4)
    # janela de passagem para o salao
    L.paint(rect(470, 80, 700, 190), hx("#8a96a4"), ld=(-0.3, -0.9), tones=3)
    L.paint_v(rect(480, 90, 690, 180), hx("#ffd890"), hx("#a8683a"), dither=False)
    for x in (520, 600, 660):
        L.fill(ell(x, 140, 16, 6), hx("#6a2a22")); L.fill(rect(x - 3, 124, x + 3, 140), hx("#6a2a22"))
    L.glow(585, 135, 150, hx("#ffd890"), 0.3, ry=60)
    L.paint(rect(470, 186, 700, 194), hx("#c8d0d8"), ld=(0, -1), tones=3)
    for x, col in ((500, "#f4ecd8"), (560, "#f8f0b0"), (620, "#f4ecd8")):
        L.paint(rect(x, 60, x + 30, 80), hexa(col), ld=(0, -1), tones=3)
        L.fill(rect(x + 4, 66, x + 22, 66), hx("#3a3a44")); L.fill(rect(x + 4, 71, x + 18, 71), hx("#3a3a44"))
    L.fill(rect(470, 56, 700, 58), hx("#aab0bc"))
    panelas_penduradas(c, 190, 96, 220, 7, "#aab0bc", seed=3)
    panelas_penduradas(c, 60, 150, 100, 3, "#c8903a", seed=4)
    prateleira(c, 130, 250, 120, "#8a96a4", "potes", seed=6)
    for x in (130, 330):
        L.paint(rect(x - 1, 20, x + 1, 96), hx("#6a7280"), ld=(-1, 0), tones=3)
    L.paint(rect(0, 4, 767, 12), hx("#8a96a4"), ld=(0, -1), tones=3)
    for x in (60, 360, 600):
        L.paint(rect(x, 14, x + 70, 20), hx("#eaf4ff"), ld=(0, -1), tones=3)
        L.glow(x + 35, 20, 50, hx("#eaf4ff"), 0.3, ry=22)
    c.luz(400, 20, 140, hx("#eaf4ff"), 0.3, "PULSO")


def t_chao(c):
    chaos.lajes(c, "#8a96a4", tile=70, seed=7, haze=("#4a5260", 0.5, 60))
    chaos.tapete(c, y0=350, y1=420, x0=40, x1=500, cor="#3a3a44", borda="#2a2a34", faixa="#4a4a56", losango=None, franjas=None)


def t_meio(c):
    L = c.L
    coifa(c, 250, 140, 190, 44, "#aab2be")
    fogao_ind(c, 250, GY + 4, 160, 56)
    panela(c, 215, GY - 52, 14, 14, "#8a94a0")
    panela(c, 255, GY - 54, 12, 18, "#c8903a")
    panela(c, 292, GY - 52, 14, 12, "#8a94a0", tampa=False)
    ty = bancada(c, 640, GY + 4, 250, 56, "#c8d0d8", "#7a8694", 5)
    tabua_corte(c, 590, ty + 1, 40)
    tabua_corte(c, 700, ty + 1, 36)
    prato(c, 640, ty + 2, 14, "#c8803a", "#f4ecd8")
    jarra(c, 760, ty - 3, 16, "#a8c0d0")
    geladeira(c, 900, GY + 3, 56, 118, "#c8d0d8")
    barril(c, 60, GY + 2, 34, 48, "#8a96a4")
    caixote_frutas(c, 432, GY + 6, 48, 26, "#d83a3a", folha="#3a8a3a")
    chapeu_chef(c, 420, GY - 40, 1.0)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_cz(c, 5, "canos")


# ------------------------------------------------------------------------------------------------ LAZER: horta e estufa
def l_longe(c):
    _ceu_dourado(c)


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 348, "#4a7a48", n=12, h=(100, 170), larg=(36, 60), seed=21)
    muro(c, 0, 768, 352, 70, "#c88a5a", "#a8683a", seed=3)
    for x in range(10, 768, 22):
        L.shade_add(rect(x, 282, x, 352), (60, 20, 0), 0.18)
    for y in range(290, 352, 10):
        L.shade_add(rect(0, y, 767, y), (60, 20, 0), 0.2)
    casa_fachada(c, 420, 352, 240, 170, "#e8c898", "#8a4a32", "#6a3a22", "#ffd890", luz_jan="#ffd890", seed=4)
    c.ilumina(420, 280, 90, "#ffb050", 0.25, "PULSO")
    arvore(c, 120, 352, 190, "copa", "#6a4a30", "#4a8a3a", "#f0d040", seed=2)
    arvore(c, 640, 352, 170, "copa", "#6a4a30", "#3a8a3a", "#d8503a", seed=5)


def l_chao(c):
    chaos.terreno(c, "#6a9a44", "#4a7a34", "grama", seed=3, amp=10, rim="#b8e070")
    for y in (402, 424):
        c.L.paint(rect(60, y, 960, y + 8), hx("#6a4a2c"), ld=(0, -1), tones=3, grain=0.5, seed=y)


def l_meio(c):
    L = c.L
    estufa(c, 150, GY + 4, 170, 120)
    canteiro(c, 360, GY + 6, 120, 22, planta_="#3a9a4a", fruto="#d83a3a", seed=3)
    canteiro(c, 690, GY + 6, 130, 22, planta_="#58b848", fruto="#f0a030", seed=5)
    espantalho(c, 860, GY + 4, 110, "#f4f0e8", "#d84a3a")
    canteiro(c, 960, GY + 8, 80, 20, planta_="#7ac848", seed=7)
    regador(c, 540, GY + 6)
    caixote_frutas(c, 590, GY + 6, 44, 24, "#d83a3a", folha="#3a8a3a")
    osso(c, 480, GY + 12, 14, ang=0.2)
    barril(c, 30, GY + 4, 30, 44, "#6a4a2c")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_cz(c, 6, "folhas")


# ------------------------------------------------------------------------------------------------ CASA: loft sob o telhado
def c_longe(c):
    ceus.degrade(c, [(0, "#0a0e22"), (200, "#1c2650"), (330, "#3a4a7a"), (448, "#5a4a70")])
    ceus.estrelas(c, 60, 160, ("#dff0ff", "#ffffff"), seed=3)
    ceus.torres(c, [(0, 40, 140, "plana"), (60, 50, 110, "ponta"), (130, 36, 170, "plana"), (230, 46, 100, "ponta"), (300, 40, 150, "plana"), (400, 50, 120, "plana")], 380, "#1c2442", "#2a2a50", janelas="#ffd890")


def c_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#7a5030", larg=20, seed=6)
    # telhado inclinado (vigas diagonais)
    for k in range(5):
        x0 = k * 190
        L.paint(line([(x0, 0), (x0 + 200, 120)], 12), hx("#3a2418"), ld=(0, -1), tones=3)
        L.paint(line([(x0 + 380, 0), (x0 + 180, 120)], 12), hx("#3a2418"), ld=(0, -1), tones=3)
    L.paint(rect(0, 0, 767, 18), hx("#2a1810"), ld=(0, -1), tones=3)
    arq.teto_escuro(c, 120, 0.5)
    arq.janela(c, 330, 90, 220, 70, estilo="redonda", cor="#3a2418", vidro=None, grade=True)
    quadro(c, 120, 150, 70, 50, "#d8b078", "retrato", ("#d8a050", "#6a3a22"))
    quadro(c, 220, 168, 40, 34, "#d8b078", "cartaz", ("#f4ecd8", "#a82a2a"))
    prateleira(c, 600, 160, 140, "#5a3418", "potes", seed=2)
    prateleira(c, 600, 215, 140, "#5a3418", "garrafas", seed=3)
    rack_vinho(c, 700, 270, 90, 60)
    lanterna_papel(c, 460, 40, 12, "#ffcf70", fio=40, forca=0.5)
    arq.rodape(c, 322, 345, "#3a2418")


def c_chao(c):
    chaos.tabuas(c, "#7a4a2c", seed=9, tile=260, haze=("#2a1810", 0.45, 60))
    tapete_pegadas(c, y0=350, y1=424, x0=300, x1=720, cor="#a82a2a", borda="#e8d8a0", pata="#e8d8a0", faixa="#c85a4a", passo=60, franjas="#e8d8a0", osso_=True)


def c_meio(c):
    L = c.L
    cama(c, 170, GY + 4, 210, estrutura="#5a3418", colcha="#c8602a", travesseiro="#f4ecd8", altura=48)
    chapeu_chef(c, 90, GY - 56, 0.9)
    book_rows(L, 880, 180, 980, GY + 2, 5, np.random.default_rng(3), shelf="#3a2418")
    ty = mesa_baixa(c, 780, GY + 3, 70, 36, "#8a5a38", "#4a2e1a")
    pergaminho(c, 770, ty, 20)
    xicara(c, 800, ty, 5)
    tigela_cao(c, 470, GY + 6, 20, "#c8602a", osso_=True)
    barril(c, 690, GY + 3, 32, 44, "#6a4a2c")
    baul = bau  # noqa
    bau(c, 560, GY + 4, 44, 28, "#5a3418", "#d8a040")
    planta(c, 940, GY + 3, 52, "#a85a3a", "#3a9a4a", seed=2)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_cz(c, 7, "moveis")


# ------------------------------------------------------------------------------------------------ COMER: salao do restaurante
def m_longe(c):
    c_longe(c)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#6a1e26", base="#4a1018", seed=4, ruido=0.5, listras=40)
    L.paint(rect(0, 220, 767, 345), hx("#3a2418"), ld=(0, -1), tones=4, grain=0.3, seed=2)
    for x in range(0, 768, 48):
        L.fill(rect(x, 224, x + 1, 345), hx("#2a1810"))
    L.fill(rect(0, 220, 767, 224), hx("#d8a040"))
    arq.janela(c, 330, 50, 200, 100, estilo="arco", cor="#d8a040", vidro=None)
    quadro(c, 130, 120, 90, 64, "#d8a040", "paisagem", ("#a86a3a", "#3a6a3a"))
    quadro(c, 600, 120, 90, 64, "#d8a040", "retrato", ("#c8a878", "#4a2a22"))
    estandarte(c, 480, 20, 20, 70, "#a82a2a", "#d8a040", "estrela")
    rack_vinho(c, 700, 250, 90, 70)
    for x in (30, 250, 500, 720):
        arq.tocha_parede(c, x, 120, "#ffb050", 0.5, 40, ouro="#d8a040")
    arq.rodape(c, 322, 345, "#2a1810")


def m_chao(c):
    chaos.tabuas(c, "#5a3418", seed=11, tile=280, haze=("#2a1010", 0.5, 60))
    tapete_trilho(c, y0=345, y1=432, x0=100, x1=924, cor="#6a141c", listra="#d8a040", listra2="#a83a3a", passo=36, franjas="#d8a040")


def m_meio(c):
    L = c.L
    for x in (230, 520, 810):
        ty = mesa(c, x, GY + 3, w=130, h=40, tampo="#f4ecd8", perna="#3a2418", toalha="#f4ecd8")
        calice(c, x - 30, ty, "#d8a040", "#a02a3a")
        calice(c, x + 30, ty, "#d8a040", "#a02a3a")
        prato(c, x, ty + 2, 16, "#c8803a", "#ffffff")
        candelabro(c, x - 4, ty + 2, 30, 1, "#d8a040")
        cadeira(c, x - 76, GY + 3, 1, "#7a1a22", 56)
        cadeira(c, x + 76, GY + 3, -1, "#7a1a22", 56)
    lustre(c, 520, 60, 38, "#d8a040", "#ffd070", 6, corrente_alt=60, luz_tipo="CHAMA", forca=0.3)
    lustre(c, 230, 70, 30, "#d8a040", "#ffd070", 5, corrente_alt=70, luz_tipo="CHAMA", forca=0.3)
    lustre(c, 810, 70, 30, "#d8a040", "#ffd070", 5, corrente_alt=70, luz_tipo="CHAMA", forca=0.3)
    planta(c, 60, GY + 3, 60, "#8a5a38", "#2a8a3a", seed=1)
    planta(c, 970, GY + 3, 60, "#8a5a38", "#2a8a3a", seed=2)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_cz(c, 8, "cortina")


_DOURADO = ("#5A98D0", "#F0B878")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#DFE6EA", "#8A96A4"), luz=("#FFE0A0", "#202630"),
                    emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFE8B0", tam=1.3, periodo=6),
                               emissor("FAISCA", 8, 200, 250, 300, 330, "#FFC060", "#FF8030", tam=1.0, periodo=3)],
                    vivos=[vivo("COLUNA", "MEIO", 250, 320, a=70, b=12, cor="#F4F4F4", n=6, alfa=0.22, seed=3, periodo=4),
                           vivo("COLUNA", "MEIO", 640, 330, a=40, b=8, cor="#F4F4F4", n=3, alfa=0.12, seed=4, periodo=5)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DOURADO, luz=("#FFD890", "#2A2010"),
                 emissores=[emissor("FOLHA", 10, 0, 0, 1024, 200, "#6AA04A", "#A8D870", tam=2.0, periodo=10),
                            emissor("VAGALUME", 10, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True),
                            emissor("BRILHO", 28, 0, 60, 1024, 380, "#FFE0A0", tam=1.5, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A3A2A", n=4, alfa=1.0, seed=4),
                        vivo("FEIXE", "FUNDO", 230, 0, a=90, b=340, cor="#FFE0A0", n=1, alfa=0.25, seed=3),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFE8C8", n=2, alfa=0.7, seed=5, periodo=40)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#0A0E22", "#7A4A2C"), luz=("#FFC080", "#1A1008"),
                emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFD8A0", tam=1.3, periodo=6)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=160, cor="#DFF0FF", n=14, alfa=0.8, seed=3),
                       vivo("COLUNA", "MEIO", 460, 330, a=20, b=4, cor="#FFE8B0", n=2, alfa=0.1, seed=5, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#6A1E26", "#3A2418"), luz=("#FFC890", "#1A0A08"),
                 emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFD8A0", tam=1.3, periodo=6),
                            emissor("FAISCA", 8, 500, 280, 540, 340, "#FFC060", "#FF8030", tam=1.0, periodo=3)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=160, cor="#DFF0FF", n=14, alfa=0.8, seed=4)]),
}


# ================================================================================================ CAPRICHO (extras por camada)
def x_t_fundo(c):
    L = c.L
    trapos_pendurados(c, 20, 200, 70)
    cartaz(c, 20, 120, 34, 44, "#f4ecd8", "texto", "#d83a3a")
    cartaz(c, 710, 90, 34, 44, "#f4ecd8", "listras", "#3a8a3a")
    post_its(c, 450, 120, 5, 3)
    quadro_fotos(c, 270, 250, 3, "#aab0bc", seed=4, tema="cao")
    placa_nome(c, 500, 36, 120, 12, "#c8d0d8", "#2a2a34")
    calendario(c, 740, 200, 34, 46)
    for x in (250, 510, 690):
        L.paint(rect(x - 4, 281, x + 44, 285), hx("#6a7280"), ld=(0, -1), tones=3)
        for k in range(3):
            pote_tempero(c, x + k * 12, 280, ("#d8503a", "#f0c040", "#58a858")[k], h=12)
    manchas(c, 20, 330, "#3a2410", 9, seed=2, k=0.14)
    rodape_sombra(c, 330, 14, "#2a3038", 0.3)
    c.ilumina(585, 135, 140, "#FFD890", 0.35, "PULSO", prof=40, tremor=0.1, glow=0.2)
    c.ilumina(95, 16, 110, "#EAF4FF", 0.25, "PULSO", prof=40)
    c.ilumina(395, 16, 110, "#EAF4FF", 0.25, "PULSO", prof=40)
    c.ilumina(635, 16, 110, "#EAF4FF", 0.25, "PULSO", prof=40)


def x_t_chao(c):
    riscos_piso(c, 348, 446, 60, seed=3, claro_="#ffffff", escuro_="#2a3038", k=0.16)
    manchas(c, 350, 446, "#5a3a20", 6, seed=4, k=0.18, rx=(30, 90), ry=(6, 14))
    pegadas(c, 560, 940, 438, 6, "#3a2a1a", 0.35, seed=2)


def x_t_meio(c):
    L = c.L
    ty = GY + 4 - 56
    faca_bloco(c, 580, ty); pote_tempero(c, 665, ty, "#f0c040"); pote_tempero(c, 680, ty, "#d83a3a")
    tabua_pao_cesta(c, 730, ty)
    sacos_graos(c, 40, GY + 6, 2, 28, 34, "#f4ecd8", "#e8e0c8")
    pote_comida_cao(c, 470, GY + 10, "#d8a040")
    bola_ten(c, 520, GY + 14, 6, "#f4f0e8")
    osso(c, 600, GY + 14, 14, ang=0.1)
    lata(c, 340, GY + 6, 12, "#d83a3a"); lata(c, 355, GY + 6, 12, "#f0c040")
    corda_brinquedo(c, 390, GY + 14, 24, "#d83a3a")
    c.ilumina(250, GY - 40, 70, "#FF9A40", 0.3, "CHAMA", prof=30, tremor=0.8)


def x_t_frente(c):
    frente_pendentes(c, "cabos", seed=4, cor="#1a1a20", cor2="#2a2a34", luz="#ffe0a0", n=4)


def x_l_fundo(c):
    L = c.L
    cerca(c, 0, 150, 332, 20, "#d8c8a0", 10)
    cerca(c, 600, 768, 332, 20, "#d8c8a0", 10)
    festao(c, 20, 740, 130, 22, 20, ("#f0d040", "#ff9a3a", "#ffffff"), luz=False)
    placa(c, 330, 300, 80, 24, "#4a8a3a", "#f4ecd8", poste_h=6)
    c.ilumina(420, 160, 130, "#FFD890", 0.3, "PULSO", prof=60, tremor=0.1)
    c.ilumina(150, 40, 220, "#FFE0A0", 0.3, "PULSO", prof=60, tremor=0.05, solar=True)


def x_l_chao(c):
    tufos(c, 350, 446, 140, "#3a6a2a", ("#ff6a4a", "#ffe85a", "#ffffff"), seed=4, h=(4, 10))
    pegadas(c, 80, 340, 436, 6, "#2a4a1a", 0.35, seed=2)
    pegadas(c, 700, 950, 438, 6, "#2a4a1a", 0.35, seed=3)
    manchas(c, 350, 446, "#2a4a1a", 8, seed=5, k=0.18, rx=(30, 80), ry=(6, 14))


def x_l_meio(c):
    sacos_graos(c, 40, GY + 6, 2, 26, 30, "#c8a878", "#d8c8a0")
    for x in (430, 620):
        L = c.L
        L.fill(rect(x, GY - 20, x + 2, GY + 8), hx("#7a5a3a")); L.paint(ell(x + 1, GY - 22, 9, 7), hx("#d83a3a"), ld=(-0.4, -0.8), tones=3)
    pote_comida_cao(c, 560, GY + 10, "#d8a040")
    bola_ten(c, 790, GY + 14, 6, "#f0c040")
    vaso_flor_pequeno(c, 700, GY + 8, 20, "#c8703a", "#ffe85a")
    lata(c, 330, GY + 8, 10, "#d83a3a")
    corda_brinquedo(c, 480, GY + 14, 24, "#3a8a3a")


def x_l_frente(c):
    frente_pendentes(c, "vinhas", seed=5, cor="#173a1c", cor2="#25602b", n=6)


def x_c_fundo(c):
    L = c.L
    cartaz(c, 20, 240, 36, 44, "#e8d8b0", "texto", "#a82a2a")
    cartaz(c, 70, 252, 30, 38, "#e8d8b0", "pata", "#a82a2a")
    quadro_fotos(c, 540, 260, 2, "#d8b078", seed=2, tema="cao")
    colar_pendurado(c, 300, 240, "#d83a3a", "#f0c040")
    trapos_pendurados(c, 460, 160, 50)
    post_its(c, 270, 240, 4, 2)
    manchas(c, 20, 330, "#1a0e08", 9, seed=4, k=0.2)
    rodape_sombra(c, 330, 14, "#1a0e08", 0.35)
    c.ilumina(440, 125, 120, "#7AA0D8", 0.28, "PULSO", prof=50, tremor=0.1, glow=0.15)
    c.ilumina(670, 190, 90, "#FFB050", 0.2, "PULSO", prof=40)


def x_c_chao(c):
    riscos_piso(c, 348, 446, 50, seed=8, claro_="#d8a878", escuro_="#1a0e08", k=0.16)
    manchas(c, 350, 446, "#1a0e08", 6, seed=9, k=0.2)
    pegadas(c, 60, 280, 436, 5, "#1a0e08", 0.3, seed=2)
    pegadas(c, 740, 960, 438, 5, "#1a0e08", 0.3, seed=3)


def x_c_meio(c):
    faca_bloco(c, 760, GY - 38)
    pote_comida_cao(c, 400, GY + 10, "#c8602a")
    bola(c, 330, GY + 16, 8, "#f0c040", "#d83a3a")
    chinelo(c, 620, GY + 12, "#3a78b8")
    livros_chao(c, 840, GY + 6, 3, seed=2)
    caneca(c, 820, GY - 36, "#f4ecd8")
    pote_tempero(c, 1000, GY + 4, "#d83a3a")
    corda_brinquedo(c, 480, GY + 16, 24, "#d83a3a")


def x_c_frente(c):
    frente_pendentes(c, "cabos", seed=6, cor="#1a1008", cor2="#3a2418", luz="#ffcf70", n=4)


def x_m_fundo(c):
    L = c.L
    cartaz(c, 20, 80, 34, 44, "#f0d8a0", "texto", "#7a1a22")
    placa_nome(c, 330, 170, 200, 14, "#d8a040", "#3a0e14")
    quadro_fotos(c, 20, 240, 3, "#d8a040", seed=5, tema="cao")
    cartaz(c, 690, 90, 30, 40, "#f0d8a0", "estrela", "#7a1a22")
    for x in (130, 330, 600):
        L.paint(ell(x, 235, 5, 8), hx("#3a8a3a"), ld=(-0.4, -0.8), tones=3)
    manchas(c, 20, 330, "#1a0408", 9, seed=2, k=0.2)
    rodape_sombra(c, 330, 14, "#1a0408", 0.4)
    c.ilumina(430, 100, 150, "#FFC070", 0.3, "PULSO", prof=50, tremor=0.2, glow=0.2)


def x_m_chao(c):
    riscos_piso(c, 348, 446, 50, seed=3, claro_="#d89a60", escuro_="#1a0408", k=0.15)
    manchas(c, 350, 446, "#1a0408", 6, seed=4, k=0.22)
    pegadas(c, 60, 300, 440, 5, "#1a0408", 0.3, seed=2)
    pegadas(c, 760, 960, 438, 5, "#1a0408", 0.3, seed=3)


def x_m_meio(c):
    pote_comida_cao(c, 400, GY + 10, "#d8a040")
    moedas_chao(c, 680, GY + 12, 4, seed=2)
    bola_ten(c, 450, GY + 14, 6)
    osso(c, 700, GY + 14, 14, ang=0.2)
    pote_tempero(c, 940, GY + 4, "#f0c040")
    tabua_pao_cesta(c, 130, GY + 6)
    lata(c, 380, GY + 8, 10, "#d83a3a")


def x_m_frente(c):
    frente_pendentes(c, "estrelas", seed=8, cor="#1a0408", cor2="#3a0e14", luz="#ffd890", n=4)


aplicar(AMBIENTES, {
    "trabalho": dict(fundo=x_t_fundo, chao=x_t_chao, meio=x_t_meio, frente=x_t_frente),
    "lazer": dict(fundo=x_l_fundo, chao=x_l_chao, meio=x_l_meio, frente=x_l_frente),
    "casa": dict(fundo=x_c_fundo, chao=x_c_chao, meio=x_c_meio, frente=x_c_frente),
    "comer": dict(fundo=x_m_fundo, chao=x_m_chao, meio=x_m_meio, frente=x_m_frente),
})


from props_final import aplicar_final
import props_final_temas
aplicar_final(AMBIENTES, "cachorro_chef")
