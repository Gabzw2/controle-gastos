"""Tema CORUJA DAS NEVES: tundra artica.  Trabalho = posto de pesquisa/observacao com instrumentos; Lazer = tundra aberta com aurora e trenó;
Casa = iglu aquecido com peles; Comer = mesa de neve com fogueira e peixe."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_cao_coruja import *
from props_cao_coruja_2 import *
from props_final import pele_boa, aplicar_final
import props_final_temas

NOME = "Coruja das Neves"
PAL = dict(pedra="#6a7a8a", pedra_claro="#c8d8e8", piso="#e8f0fa", madeira="#6a4a32", metal="#a8b8c8", ouro="#e8c060",
           luz="#ffd890", luz2="#9ad8ff", tecido="#2a5a8a", neblina="#c8d8ec", folha="#3a6a5a")
_ESP = ("#08121E", "#2A4A6A")
GELO = "#9ad8ff"


def _tundra(c, seed=3, aur=True, tom="noite"):
    if tom == "dia":
        ceus.degrade(c, [(0, "#6a9ac8"), (200, "#a8cce8"), (448, "#e8f0fa")])
        ceus.astro(c, 360, 120, 28, "#fff8e0", brilho=0.6, seed=2)
    else:
        ceus.degrade(c, [(0, "#040a1e"), (180, "#0a2040"), (340, "#1a4a6a"), (448, "#3a6a8a")])
        ceus.estrelas(c, 160, 300, ("#dfe8ff", "#ffffff"), grandes=4, seed=seed)
        if aur:
            ceus.aurora(c, 40, 220, ["#58ffb0", "#58c8ff", "#a078ff"], seed=seed, forca=0.55)
    topo, fund = ("#c8d8ec", "#a8bcd8") if tom == "dia" else ("#4a6a8a", "#2a4a6a")
    ceus.silhueta(c, 330, 40, 40, topo, fund, haze=0.35, haze_cor="#ffffff", seed=seed + 30, rim="#e8f4ff")
    ceus.pico(c, 120, 170, 160, 340, "#6a7a98" if tom != "dia" else "#8a9ab8", neve="#f0f8ff", seed=3)
    ceus.pico(c, 400, 140, 200, 340, "#6a7a98" if tom != "dia" else "#8a9ab8", neve="#f0f8ff", seed=5)


def _fr(c, tipo, seed, cor="#0c1a28", cor2="#1c3248", glow="#cfe8ff"):
    frente_bordas(c, tipo, seed=seed, cor=cor, cor2=cor2, n_glow=12, glow=glow)


# ---------------------------------------------------------------- TRABALHO: posto de pesquisa
def t_longe(c):
    _tundra(c, 3, False, "dia")


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#7a5a3a", 14, seed=4)
    arq.teto_escuro(c, 80, 0.5)
    moldura_vidro(c, 400, 60, 740, 280, "#3a2a1e", 3)
    quadro(c, 80, 120, 70, 50, "#3a2a1e", "mapa", ("#9ad8ff", "#e8f0fa"), seed=3)
    grafico(c, 180, 100, 300, 170, "#7affc0", seed=5, tipo="linha")
    L.paint(rect(176, 94, 304, 100), hx("#2a2e3a"), ld=(0, -1), tones=3)
    L.paint(rect(176, 170, 304, 176), hx("#2a2e3a"), ld=(0, -1), tones=3)
    prateleira(c, 60, 230, 220, "#4a3220", "potes", seed=4)
    arq.rodape(c, 322, 345, "#4a3220")


def t_chao(c):
    chaos.tabuas(c, "#6a4a32", seed=5, tile=300, haze=("#2a1a10", 0.4, 60))
    tapete_motivos(c, "floco", y0=352, y1=426, x0=320, x1=740, cor="#2a5a8a", borda="#e8f0fa", motivo_cor="#e8f0fa", motivo_cor2="#9ad8ff", faixa="#4a7aaa", passo=50, franjas="#e8f0fa")


def t_meio(c):
    L = c.L
    ty = mesa(c, 220, GY + 4, w=170, h=42, tampo="#8a6a42", perna="#3a2a18")
    monitor(c, 190, ty - 2, 36, 24, "#58d8ff", graf="#7affc0", seed=2)
    pilha_papeis(c, 250, ty, 5, 28)
    telescopio(c, 120, GY + 4, -50, 80)
    globo(c, 600, GY + 4, 20, "#4a8ad8", "#c8a850", "#e8f0fa")
    arquivo(c, 800, GY + 4, 36, 70, "#8a9aaa", 4)
    braseiro(c, 900, GY + 4, 34)
    lenha_pilha(c, 970, GY + 4, 60, 34)
    pix.outline(L, 0.3)


def t_frente(c):
    _fr(c, "moveis", 3, "#2a1a10", "#4a3220", "#ffd890")


# ---------------------------------------------------------------- LAZER: tundra com aurora
def l_longe(c):
    _tundra(c, 5, True)


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 350, "#0e2a38", n=16, h=(80, 160), larg=(26, 44), tipo="pinheiro", seed=7, topo="#d8e8f4")
    L.paint(rect(0, 346, 767, 362), hx("#c8d8ec"), ld=(0, -1), tones=3)


def l_chao(c):
    neve_suave(c, "#e8f0fc", "#9ab4d8", seed=51, amp=10, rim="#ffffff", sombra="#6a82b0")


def l_meio(c):
    L = c.L
    trenó(c, 230, GY + 4, 90)
    arvore(c, 70, GY + 8, 220, "pinheiro", "#4a3a2c", "#2a5a4a", "#e8f4ff", seed=4)
    arvore(c, 960, GY + 8, 200, "pinheiro", "#4a3a2c", "#2a5a4a", "#e8f4ff", seed=6)
    iglu(c, 800, GY + 6, 56, "#f0f8ff", "#a8c0e0", True, "#ffcf70")
    fogueira(c, 600, GY + 4, 34, "#ffb060", 0.6, 46) if False else None
    for x in (420, 460, 700):
        moita(c, x, GY + 6, 34, 20, "#e8f4ff", "#c8dcf0", None, seed=x)
    pix.outline(L, 0.3)


def l_frente(c):
    _fr(c, "neve", 4, "#e8f4ff", "#c8dcf0", "#ffffff")


# ---------------------------------------------------------------- CASA: iglu aquecido
def c_longe(c):
    _tundra(c, 7, True)


def c_fundo(c):
    L = c.L
    # interior de blocos de gelo
    arq.parede_lisa(c, 0, 345, "#d8e8f8", "#9ab4d4", seed=8, ruido=0.12)
    for yy in range(40, 330, 36):
        L.fill(rect(0, yy, 767, yy + 1), hx("#9ab4d4"))
    arq.teto_escuro(c, 80, 0.5)
    janela_alta = ell(560, 150, 70, 80)
    L.cut(janela_alta)
    L.paint(ell(560, 150, 82, 92) & ~janela_alta, hx("#a8c0e0"), ld=(-0.4, -0.9), tones=4, grain=0.4, seed=3)
    L.glow(560, 150, 70, hx("#58ffb0"), 0.18)
    pele_boa(c, 130, 118, 64, 86, "#8a6a48", "#5a3e26", seed=3)
    pele_boa(c, 250, 112, 46, 66, "#d8d4cc", "#9a9082", seed=4, belly="#f4f0e8")
    arq.rodape(c, 322, 345, "#8aa0c0")


def c_chao(c):
    chaos.tabuas(c, "#b8cce4", seed=6, tile=300, haze=("#5a7a9a", 0.4, 60))
    tapete_motivos(c, "floco", y0=350, y1=430, x0=120, x1=520, cor="#8a5a38", borda="#e8c060", motivo_cor="#f4ecd8", motivo_cor2="#8a5a38", faixa="#b8804a", passo=50, franjas="#e8c060")


def c_meio(c):
    L = c.L
    cama(c, 220, GY + 4, 160, "#6a4a32", "#c85a3a", "#f4ecd8", 28)
    L.paint(ell(220, GY - 18, 70, 8), hx("#8a5a38"), ld=(0, -1), tones=3, grain=0.4, seed=5)
    braseiro(c, 470, GY + 4, 36)
    almofada(c, 560, GY + 4, 38, "#2a5a8a", "#e8c060")
    mesa_baixa(c, 780, GY + 4, 90, 24, "#8a6a42", "#3a2a18")
    xicara(c, 770, GY - 22, 5, "#f0e8d8", "#6a3a22")
    pele_boa(c, 900, GY - 70, 48, 62, "#8a6a48", "#5a3e26", seed=6)
    lenha_pilha(c, 960, GY + 4, 56, 32)
    pix.outline(L, 0.3)


def c_frente(c):
    _fr(c, "cortina", 5, "#e8dcc8", "#c8b89a", "#ffd890")


# ---------------------------------------------------------------- COMER: mesa na neve com fogueira
def m_longe(c):
    _tundra(c, 9, True)


def m_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 350, "#0e2a38", n=14, h=(100, 190), larg=(30, 52), tipo="pinheiro", seed=9, topo="#d8e8f4")
    cabana(c, 620, 352, 160, 110, "#6a4a32", "#e8f0fa", "#ffcf70", "#3a2418", True)
    L.paint(rect(0, 346, 767, 362), hx("#c8d8ec"), ld=(0, -1), tones=3)


def m_chao(c):
    neve_suave(c, "#e8f0fc", "#9ab4d8", seed=53, amp=8, rim="#ffffff", sombra="#6a82b0")


def m_meio(c):
    L = c.L
    fogueira(c, 440, GY + 4, 38, "#ffb060", 0.8, 56)
    ty = mesa(c, 700, GY + 4, w=200, h=40, tampo="#8a6a42", perna="#3a2a18")
    prato(c, 660, ty + 4, 16, "#e8a070", "#d8d0c0"); prato(c, 740, ty + 4, 16, "#e8a070", "#d8d0c0")
    bule_cha(c, 700, ty - 6, 8, "#c8d8e8")
    banco(c, 620, GY + 4, 70, "#6a4a32"); banco(c, 790, GY + 4, 70, "#6a4a32")
    espeto_assado(c, 440, GY + 4, 60, 30)
    tronco_caido(c, 260, GY + 6, 110, 12, "#4a3a2c", "#e8f4ff")
    arvore(c, 70, GY + 8, 220, "pinheiro", "#4a3a2c", "#2a5a4a", "#e8f4ff", seed=3)
    iglu(c, 950, GY + 6, 48, "#f0f8ff", "#a8c0e0", True, "#ffcf70")
    pix.outline(L, 0.3)


def m_frente(c):
    _fr(c, "neve", 8, "#e8f4ff", "#c8dcf0", "#ffffff")


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_ESP, luz=("#FFD890", "#1A1008"),
                    emissores=[emissor("BRASA", 8, 880, 320, 930, 360, "#FFB060", "#FF6A1C", tam=1.2, periodo=4)],
                    vivos=[vivo("NEVE", "FUNDO", 400, 60, a=340, b=220, cor="#FFFFFF", n=26, alfa=0.7, seed=3, periodo=8),
                           vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=2, alfa=0.6, seed=4, periodo=60)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_ESP, luz=("#9AD8FF", "#08121E"),
                 emissores=[emissor("VENTO", 14, 0, 200, 1024, 380, "#E8F4FF", tam=1.4, periodo=8, frente=True),
                            emissor("BRILHO", 18, 0, 300, 1024, 390, "#9AD8FF", tam=1.3, periodo=6)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=28, alfa=0.9, seed=5),
                        vivo("NEVE", "LONGE", 0, 0, a=512, b=420, cor="#FFFFFF", n=34, alfa=0.8, seed=6, periodo=9),
                        vivo("COMETA", "LONGE", 220, 30, a=220, b=80, cor="#FFFFFF", alfa=0.9, seed=3, periodo=14)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_ESP, luz=("#FFC080", "#1A2A40"),
                emissores=[emissor("BRASA", 10, 450, 330, 500, 365, "#FFB060", "#FF6A1C", tam=1.2, periodo=4)],
                vivos=[vivo("CHAMA", "MEIO", 458, 336, a=24, b=28, cor="#FFB060", cor2="#FF6A1C", alfa=0.9, seed=3),
                       vivo("ESTRELAS", "FUNDO", 490, 80, a=140, b=140, cor="#DFE8FF", n=10, alfa=0.9, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_ESP, luz=("#FFB878", "#08121E"),
                 emissores=[emissor("BRASA", 14, 410, 300, 480, 370, "#FFB060", "#FF6A1C", tam=1.3, periodo=4),
                            emissor("FAISCA", 10, 410, 280, 480, 360, "#FFD890", "#FF8A30", tam=1.1, periodo=3)],
                 vivos=[vivo("NEVE", "LONGE", 0, 0, a=512, b=420, cor="#FFFFFF", n=30, alfa=0.8, seed=8, periodo=9),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=26, alfa=0.9, seed=9)]),
}


# ================================================================================================ CAPRICHO (extras por camada)
def x_t_fundo(c):
    L = c.L
    cartaz(c, 20, 110, 34, 44, "#e8f0fa", "estrela", "#2a5a8a")
    cartaz(c, 320, 100, 30, 40, "#e8f0fa", "grafico", "#3a8a6a")
    post_its(c, 330, 150, 4, 2)
    colar_pendurado(c, 340, 250, "#2a5a8a", "#e8c060")
    placa_nome(c, 90, 190, 100, 12, "#4a3220", "#e8f0fa")
    for x in (420, 480):
        L.fill(line([(x, 70), (x, 270)], 1), hx("#e8f4ff"), 120)
    manchas(c, 20, 330, "#1a0e06", 9, seed=2, k=0.22)
    rodape_sombra(c, 330, 14, "#1a0e06", 0.4)
    c.ilumina(570, 170, 220, "#BFE0FF", 0.45, "PULSO", prof=60, tremor=0.05, glow=0.25, solar=True)
    c.ilumina(240, 140, 100, "#7AFFC0", 0.22, "PULSO", prof=40, tremor=0.3)


def x_t_chao(c):
    riscos_piso(c, 348, 446, 40, seed=3, claro_="#d8b888", escuro_="#1a0e06", k=0.2)
    manchas(c, 350, 446, "#1a0e06", 6, seed=4, k=0.25)
    pegadas_pena(c, 60, 300, 436, 6, "#1a0e06", 0.4)
    pegadas_pena(c, 720, 960, 438, 6, "#1a0e06", 0.4)


def x_t_meio(c):
    ty = GY + 4 - 42
    caneca(c, 150, ty, "#2a5a8a"); lata(c, 300, GY + 6, 10, "#c8503a")
    livros_chao(c, 420, GY + 8, 3, seed=2, cores=("#2a5a8a", "#c8503a", "#3a8a5a"))
    pena(c, 500, GY + 14, 0.2, 14, "#8a9ab0", "#f4f8ff")
    pedra_musgo(c, 700, GY + 8, 44, 22, "#6a7a8a", "#e8f4ff")
    caixa_papelao(c, 40, GY + 4, 26, 20, "#b8905a")
    pegadas_pena(c, 560, 660, GY + 16, 4, "#1a0e06", 0.3)
    c.ilumina(900, GY - 20, 90, "#FF9A40", 0.3, "BRASA", prof=30, tremor=0.6)


def x_t_frente(c):
    frente_pendentes(c, "lampioes", seed=3, cor="#2a1a10", cor2="#8a5a38", luz="#ffd890", n=4)


def x_l_fundo(c):
    L = c.L
    nevoa_faixa(c, 330, "#bfe0ff", 0.2, n=7, ry=12, seed=3)
    for x, y in ((120, 300), (640, 296)):
        L.fill(rect(x, y, x + 1, 346), hx("#5a4a3a")); L.fill(ell(x, y - 2, 3), hx("#ffe8a0")); L.glow(x, y - 2, 14, hx("#ffe8a0"), 0.4)
    c.ilumina(330, 90, 260, "#58FFB0", 0.4, "PULSO", prof=80, tremor=0.15, glow=0.15)
    c.ilumina(120, 298, 100, "#FFE8A0", 0.28, "PULSO", prof=50, tremor=0.3)
    c.ilumina(640, 294, 100, "#FFE8A0", 0.28, "PULSO", prof=50, tremor=0.3)


def x_l_chao(c):
    pegadas_pena(c, 60, 360, 432, 8, "#6a82b0", 0.5)
    pegadas_pena(c, 560, 940, 434, 8, "#6a82b0", 0.5)
    pegadas(c, 380, 520, 426, 5, "#6a82b0", 0.45, tam=3.4)
    for yy in (418, 424):
        c.L.shade_add(line([(120, yy), (330, yy + 2)], 1) & (c.L.a > 128), hexa("#6a82b0"), 0.4)


def x_l_meio(c):
    pedra_musgo(c, 330, GY + 10, 40, 20, "#6a7a8a", "#e8f4ff")
    pena(c, 520, GY + 14, 0.2, 14, "#8a9ab0", "#f4f8ff")
    caixa_papelao(c, 560, GY + 4, 24, 18, "#b8905a", "#e8f4ff")
    lata(c, 880, GY + 8, 10, "#c8503a")
    caneca(c, 620, GY + 4, "#2a5a8a", r=4)
    c.ilumina(800, GY - 26, 120, "#FFCF70", 0.3, "PULSO", prof=40, tremor=0.2)
    c.ilumina(330, 60, 200, "#9AD8FF", 0.3, "PULSO", prof=70, tremor=0.1)


def _boneco(c, x, y, k=1.0):
    L = c.L
    L.fill(ell(x, y - 10 * k, 11 * k, 9 * k), hx("#f4f8ff")); L.fill(ell(x, y - 26 * k, 8 * k, 7 * k), hx("#f4f8ff"))
    L.fill(ell(x, y - 40 * k, 6 * k, 6 * k), hx("#ffffff"))
    L.fill(rect(x - 6 * k, y - 47 * k, x + 6 * k, y - 43 * k), hx("#2a3a5a")); L.fill(rect(x - 4 * k, y - 54 * k, x + 4 * k, y - 47 * k), hx("#2a3a5a"))
    L.fill(poly([(x, y - 40 * k), (x + 9 * k, y - 38 * k), (x, y - 37 * k)]), hx("#e8803a"))
    L.fill(ell(x - 2 * k, y - 42 * k, 1, 1), hx("#1a1a2a")); L.fill(ell(x + 2 * k, y - 42 * k, 1, 1), hx("#1a1a2a"))
    L.fill(rect(x - 7 * k, y - 36 * k, x + 7 * k, y - 34 * k), hx("#c8302a"))
    L.fill(line([(x - 10 * k, y - 26 * k), (x - 22 * k, y - 34 * k)], 1), hx("#5a3a20")); L.fill(line([(x + 10 * k, y - 26 * k), (x + 22 * k, y - 34 * k)], 1), hx("#5a3a20"))


def _lampiao_neve(c, x, y, cor="#ffd890"):
    L = c.L
    L.fill(rect(x, y - 44, x + 2, y), hx("#3a2a1a")); L.fill(rect(x - 4, y - 54, x + 6, y - 44), hx("#2a1a10"))
    L.fill(rect(x - 2, y - 52, x + 4, y - 46), hx(cor)); L.glow(x + 1, y - 49, 22, hx(cor), 0.5)
    c.ilumina(x + 1, y - 49, 120, cor, 0.35, "PULSO", prof=40, tremor=0.25)


def x_l_meio2(c):
    _boneco(c, 130, GY + 14, 1.3)
    _boneco(c, 940, GY + 12, 0.9)
    _lampiao_neve(c, 250, GY + 10)
    _lampiao_neve(c, 700, GY + 10, "#9ad8ff")
    L = c.L
    for x in range(380, 470, 18):
        L.fill(rect(x, GY - 8, x + 3, GY + 12), hx("#5a3a20"))
    L.fill(rect(380, GY - 2, 470, GY), hx("#6a4a2a")); L.fill(rect(380, GY + 5, 470, GY + 7), hx("#6a4a2a"))
    for x in range(380, 470, 18):
        L.fill(rect(x - 1, GY - 10, x + 4, GY - 8), hx("#f4f8ff"))


def x_l_frente(c):
    frente_pendentes(c, "estalactites", seed=4, cor="#c8dcf0", cor2="#e8f4ff", n=5)


def x_c_fundo(c):
    L = c.L
    cartaz(c, 20, 200, 30, 40, "#e8f0fa", "estrela", "#2a5a8a")
    quadro_fotos(c, 340, 230, 2, "#6a4a32", seed=4, tema="coruja")
    colar_pendurado(c, 90, 240, "#2a5a8a", "#e8c060")
    manchas(c, 20, 330, "#4a6a9a", 9, seed=2, k=0.2)
    rodape_sombra(c, 330, 14, "#4a6a9a", 0.3)
    c.ilumina(560, 150, 160, "#58FFB0", 0.3, "PULSO", prof=60, tremor=0.2, glow=0.2)
    c.ilumina(200, 130, 100, "#FFC080", 0.22, "PULSO", prof=40)


def x_c_chao(c):
    riscos_piso(c, 348, 446, 40, seed=8, claro_="#ffffff", escuro_="#4a6a9a", k=0.2)
    manchas(c, 350, 446, "#4a6a9a", 6, seed=9, k=0.2)
    pegadas_pena(c, 560, 700, 436, 5, "#4a6a9a", 0.35)


def x_c_meio(c):
    caneca(c, 760, GY - 24, "#2a5a8a")
    livros_chao(c, 640, GY + 8, 2, seed=2, cores=("#2a5a8a", "#c8503a"))
    pena(c, 360, GY + 14, 0.2, 14, "#8a9ab0", "#f4f8ff")
    lata(c, 1000, GY + 6, 10, "#c8503a")
    pegadas_pena(c, 60, 130, GY + 14, 3, "#4a6a9a", 0.3)
    c.ilumina(470, GY - 24, 90, "#FF9A40", 0.3, "BRASA", prof=30, tremor=0.6)


def x_c_frente(c):
    frente_pendentes(c, "lampioes", seed=6, cor="#c8b89a", cor2="#e8dcc8", luz="#ffd890", n=3)


def x_m_fundo(c):
    L = c.L
    nevoa_faixa(c, 330, "#bfe0ff", 0.2, n=7, ry=12, seed=4)
    for x, y in ((120, 300), (300, 296), (480, 300)):
        L.fill(rect(x, y, x + 1, 346), hx("#5a4a3a")); L.fill(ell(x, y - 2, 3), hx("#ffe8a0")); L.glow(x, y - 2, 14, hx("#ffe8a0"), 0.4)
    c.ilumina(330, 90, 260, "#58FFB0", 0.35, "PULSO", prof=80, tremor=0.15, glow=0.15)
    c.ilumina(120, 298, 100, "#FFE8A0", 0.26, "PULSO", prof=50, tremor=0.3)
    c.ilumina(480, 298, 100, "#FFE8A0", 0.26, "PULSO", prof=50, tremor=0.3)


def x_m_chao(c):
    pegadas_pena(c, 60, 360, 434, 8, "#6a82b0", 0.5)
    pegadas_pena(c, 700, 960, 436, 8, "#6a82b0", 0.5)
    pegadas(c, 540, 640, 428, 4, "#6a82b0", 0.45, tam=3.4)


def x_m_meio(c):
    caneca(c, 560, GY - 40, "#2a5a8a", r=4)
    pedra_musgo(c, 330, GY + 12, 36, 18, "#6a7a8a", "#e8f4ff")
    pena(c, 480, GY + 16, 0.2, 14, "#8a9ab0", "#f4f8ff")
    lata(c, 40, GY + 6, 10, "#c8503a")
    caixa_papelao(c, 880, GY + 4, 24, 18, "#b8905a", "#e8f4ff")


def x_m_frente(c):
    frente_pendentes(c, "estalactites", seed=8, cor="#c8dcf0", cor2="#e8f4ff", n=5)


aplicar(AMBIENTES, {
    "trabalho": dict(fundo=x_t_fundo, chao=x_t_chao, meio=x_t_meio, frente=x_t_frente),
    "lazer": dict(fundo=x_l_fundo, chao=x_l_chao, meio=lambda c: (x_l_meio(c), x_l_meio2(c)), frente=x_l_frente),
    "casa": dict(fundo=x_c_fundo, chao=x_c_chao, meio=x_c_meio, frente=x_c_frente),
    "comer": dict(fundo=x_m_fundo, chao=x_m_chao, meio=x_m_meio, frente=x_m_frente),
})


aplicar_final(AMBIENTES, "coruja_neve")
