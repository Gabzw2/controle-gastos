"""Tema CORUJA CONTADORA: escritorio de contabilidade.  Trabalho = escritorio com calculadora gigante, arquivos e calendario; Lazer = cafe no terraco
do predio ao entardecer; Casa = apartamento limpo e organizado; Comer = copa do escritorio com maquina de venda e microondas."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_cao_coruja import *

NOME = "Coruja Contadora"
PAL = dict(pedra="#5a6a7a", pedra_claro="#9aaabb", piso="#6a7a88", madeira="#6a5038", metal="#aab4c0", ouro="#d8b858",
           luz="#cfe8ff", luz2="#ffe8a0", tecido="#2a4a6a", neblina="#1a2a3a", folha="#4a8a5a")
_ESP = ("#0C1620", "#2A3A4A")
VERDE = "#7affc0"


def _cidade(c, tom="dia", seed=3):
    if tom == "por":
        ceus.degrade(c, [(0, "#2a3a6a"), (150, "#c8708a"), (280, "#f8b060"), (448, "#f8d8a0")])
        ceus.astro(c, 330, 250, 40, "#fff0c0", brilho=0.8, seed=2)
    else:
        ceus.degrade(c, [(0, "#3a5a8a"), (200, "#7aa8d0"), (448, "#cfe0f0")])
    ceus.nuvens(c, [(90, 70, 60, 14, "#ffffff"), (320, 110, 80, 16, "#ffffff")], seed=seed) if tom == "dia" else None
    x = 0
    ceus.torres(c, [(x + i * 52, 40, 60 + (i * 37) % 90, "plana") for i in range(11)], 392, "#4a5a78" if tom == "dia" else "#4a3a5a", janelas="#ffe8a0")


def _fr(c, tipo, seed, cor="#101c28", cor2="#1c2e40", glow="#cfe8ff"):
    frente_bordas(c, tipo, seed=seed, cor=cor, cor2=cor2, n_glow=10, glow=glow)


# ---------------------------------------------------------------- TRABALHO
def t_longe(c):
    _cidade(c, "dia", 2)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#d8dee6", "#aab4c0", seed=3, ruido=0.06)
    arq.janela(c, 40, 70, 250, w=110, estilo="reta", vidro="#9ad0f0") if False else None
    # grade de janelas de vidro com a cidade ao fundo
    moldura_vidro(c, 20, 50, 260, 300, "#5a6a7a", 3)
    calendario(c, 330, 120)
    relogio(c, 410, 100, 16, "#f4f0e8", "#3a3a44")
    quadro(c, 480, 130, 60, 44, "#3a3a44", "paisagem", ("#78b8e8", "#4a8a4a"))
    grafico(c, 560, 70, 740, 190, VERDE, seed=4, tipo="barras", subir=True)
    L.paint(rect(560, 64, 746, 70), hx("#2a2e3a"), ld=(0, -1), tones=3)
    L.paint(rect(560, 190, 746, 196), hx("#2a2e3a"), ld=(0, -1), tones=3)
    arq.rodape(c, 322, 345, "#6a7a88")


def t_chao(c):
    chaos.lajes(c, "#7a8896", tile=92, seed=3, haze=("#1a2a3a", 0.4, 60))
    chaos.tapete(c, y0=356, y1=430, x0=420, x1=900, cor="#2a4a6a", borda="#d8b858", faixa="#3a6a8a", losango=("#d8b858", "#1a3a5a"), franjas="#d8b858")


def t_meio(c):
    L = c.L
    arquivo(c, 60, GY + 4, 34, 70, "#7a8a9a", 4); arquivo(c, 100, GY + 4, 34, 62, "#7a8a9a", 3)
    pilha_papeis(c, 150, GY + 4, 6, 30)
    calculadora_gigante(c, 240, GY + 4, 52, 66)
    escrivaninha(c, 760, GY + 4, 150, 42)
    monitor(c, 740, GY - 40, 40, 28, "#58d8ff", graf=VERDE, seed=3)
    pilha_papeis(c, 800, GY - 40, 4, 26)
    bebedouro(c, 920, GY + 4, 62)
    planta(c, 980, GY + 4, 56, "#5a6a7a", "#3a8a4a", seed=2)
    trofeu(c, 580, GY + 4, 30)
    pix.outline(L, 0.3)


def t_frente(c):
    _fr(c, "canos", 3)


# ---------------------------------------------------------------- LAZER: cafe no terraco
def l_longe(c):
    _cidade(c, "por", 4)


def l_fundo(c):
    L = c.L
    ceus.torres(c, [(40 + i * 70, 54, 120 + (i * 53) % 110, "plana") for i in range(10)], 350, "#3a4a68", janelas="#ffe8a0")
    L.paint(rect(0, 332, 767, 352), hx("#2a3446"), ld=(0, -1), tones=3)
    for x in range(10, 767, 24):
        L.paint(rect(x, 300, x + 3, 332), hx("#6a7a8a"), ld=(-1, 0), tones=3)
    L.paint(rect(0, 296, 767, 302), hx("#8a9aaa"), ld=(0, -1), tones=3)


def l_chao(c):
    chaos.lajes(c, "#8a8a92", tile=70, seed=5, haze=("#3a2a3a", 0.4, 60))


def l_meio(c):
    L = c.L
    for x in (160, 330):
        mesa_redonda(c, x, GY + 4, 26, 34, "#f4ecd8", "#3a3a44")
        banco(c, x - 40, GY + 4, 30, "#8a5a3a"); banco(c, x + 40, GY + 4, 30, "#8a5a3a")
        xicara(c, x, GY - 34, 5, "#ffffff", "#5a3a22")
    balcao_vitrine(c, 760, GY + 4, 150, 56) if False else None
    poste(c, 560, GY + 4, 150, "#2a2e3a", "#ffd890", 0.5, 18, 80)
    planta(c, 480, GY + 4, 56, "#a05a3a", "#3a8a4a", seed=3)
    planta(c, 700, GY + 4, 70, "#a05a3a", "#58a858", seed=4)
    bandeirolas(c, 740, 1000, 170, 20, 9)
    mesa_alta(c, 860, GY + 4, 20, 56, "#2a2a34", "#d8b858")
    mesa_alta(c, 940, GY + 4, 20, 56, "#2a2a34", "#d8b858")
    pix.outline(L, 0.3)


def l_frente(c):
    _fr(c, "folhas", 4, "#1a2a20", "#2a4030", "#ffd890")


# ---------------------------------------------------------------- CASA: apartamento organizado
def c_longe(c):
    _cidade(c, "dia", 6)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#e4e0d4", "#c8c2b2", seed=6, ruido=0.06)
    moldura_vidro(c, 440, 50, 740, 300, "#f4f0e8", 3)
    quadro(c, 120, 120, 50, 40, "#3a3a44", "paisagem", ("#e8a060", "#4a6a8a"))
    quadro(c, 200, 140, 30, 40, "#3a3a44", "retrato", seed=3)
    calendario(c, 290, 130)
    prateleira(c, 130, 230, 150, "#8a6a4a", "potes", seed=2)
    arq.rodape(c, 322, 345, "#b8b2a2")


def c_chao(c):
    chaos.tabuas(c, "#b89a6a", seed=3, tile=300, haze=("#6a5a3a", 0.3, 60))
    chaos.tapete(c, y0=352, y1=426, x0=100, x1=520, cor="#4a6a8a", borda="#e8e0d0", faixa="#6a8aaa", losango=("#e8e0d0", "#3a5a7a"), franjas="#e8e0d0")


def c_meio(c):
    L = c.L
    sofa(c, 240, GY + 4, 150, 48, "#4a6a8a", "#e8c880")
    abajur(c, 130, GY + 4, 60, "#e8e0d0")
    cama(c, 760, GY + 4, 150, "#d8d2c0", "#4a6a8a", "#ffffff", 30)
    escrivaninha(c, 600, GY + 4, 90, 40)
    monitor(c, 590, GY - 38, 34, 24, "#58d8ff", seed=3)
    planta(c, 900, GY + 4, 60, "#d8d2c0", "#3a8a4a", seed=5)
    planta(c, 450, GY + 4, 44, "#a05a3a", "#58a858", seed=6)
    pix.outline(L, 0.3)


def c_frente(c):
    _fr(c, "cortina", 5, "#c8c2b0", "#a8a290", "#ffffff")


# ---------------------------------------------------------------- COMER: copa do escritorio
def m_longe(c):
    _cidade(c, "dia", 8)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#9ab8a8", "#7a9888", seed=8, ruido=0.06)
    prateleira(c, 120, 140, 200, "#6a4a30", "potes", seed=4)
    prateleira(c, 120, 200, 200, "#6a4a30", "potes", seed=5)
    quadro_negro(c, 520, 120, 90, 60, "#6a4a30", "#f4ecd8", seed=4)
    relogio(c, 330, 90, 14, "#f4f0e8", "#3a3a44")
    L.paint(rect(560, 250, 740, 254), hx("#8a8a92"), ld=(0, -1), tones=3)
    arq.rodape(c, 322, 345, "#6a8878")


def m_chao(c):
    chaos.lajes(c, "#d8d4c8", tile=64, seed=7, haze=("#6a6a62", 0.3, 60))


def m_meio(c):
    L = c.L
    maquina_venda(c, 90, GY + 4, 60, 100)
    geladeira(c, 190, GY + 4, 52, 104, "#d8e0e8")
    bancada(c, 330, GY + 4, 140, 46)
    microondas(c, 300, GY - 42)
    cafeteira(c, 360, GY - 42)
    mesa_redonda(c, 700, GY + 4, 34, 36, "#f4ecd8", "#3a3a44")
    for x in (650, 750):
        banco(c, x, GY + 4, 34, "#8a5a3a")
    prato(c, 690, GY - 36, 14, "#c8803a"); xicara(c, 720, GY - 36, 5, "#ffffff", "#5a3a22")
    bebedouro(c, 870, GY + 4, 62)
    planta(c, 960, GY + 4, 56, "#a05a3a", "#3a8a4a", seed=7)
    pix.outline(L, 0.3)


def m_frente(c):
    _fr(c, "moveis", 8, "#1a2a24", "#2a4034", "#cfe8ff")


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_ESP, luz=("#CFE8FF", "#0C1620"),
                    emissores=[emissor("BRILHO", 16, 0, 60, 1024, 370, "#CFE8FF", tam=1.2, periodo=7)],
                    vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=2, alfa=0.6, seed=4, periodo=60)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_ESP, luz=("#FFB878", "#2A2040"),
                 emissores=[emissor("VAPOR", 6, 150, 300, 360, 340, "#FFF0D8", tam=1.6, periodo=5),
                            emissor("VAGALUME", 8, 24, 200, 1000, 390, "#FFE8A0", "#FFB060", tam=1.3, periodo=12)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=100, cor="#2A2A3A", n=4, alfa=1.0, seed=5),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#F8C8A0", n=2, alfa=0.5, seed=5, periodo=50)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_ESP, luz=("#FFF0D0", "#1A2030"),
                emissores=[emissor("BRILHO", 14, 0, 60, 1024, 370, "#FFF0D0", tam=1.2, periodo=7)],
                vivos=[vivo("FEIXE", "FUNDO", 440, 40, a=200, b=300, cor="#FFF0C0", n=1, alfa=0.2, seed=3),
                       vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=2, alfa=0.6, seed=6, periodo=60)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_ESP, luz=("#E8F4FF", "#102018"),
                 emissores=[emissor("VAPOR", 6, 290, 300, 400, 340, "#FFFFFF", tam=1.5, periodo=5)],
                 vivos=[vivo("COLUNA", "MEIO", 360, 330, a=40, b=8, cor="#FFFFFF", n=3, alfa=0.14, seed=7, periodo=5),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=2, alfa=0.6, seed=8, periodo=60)]),
}
