"""Tema PATO AVENTUREIRO: acampamento de explorador, mapas, balao.  Trabalho = tenda de cartografia com mesa de mapas;
Lazer = mirante com balao de ar quente e ruinas; Casa = barraca de dormir a noite; Comer = fogueira com panela ao entardecer."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import tronco_gigante
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Aventureiro"
PAL = dict(pedra="#8a7a5a", pedra_claro="#b8a880", piso="#a89060", madeira="#6a4a2c", metal="#5a5a64", ouro="#e0b040",
           luz="#ffd890", luz2="#ffb050", tecido="#b8402a", neblina="#e8d0a0", folha="#4a8a3a", folha2="#7ab050")


def _ceu_manha(c):
    ceus.degrade(c, [(0, "#5aa0d8"), (140, "#a8d0e8"), (250, "#ffe0b0"), (320, "#ffc890"), (448, "#d8a070")])
    ceus.nuvens(c, [(110, 90, 70, 16, "#fff4e0"), (350, 140, 90, 18, "#fff0d8"), (440, 60, 50, 12, "#ffffff")], seed=3)
    ceus.astro(c, 400, 170, 20, "#fff4c0", brilho=0.8, seed=2)
    ceus.silhueta(c, 296, 70, 60, "#a8887a", "#907060", haze=0.5, haze_cor="#ffe0c0", seed=4)
    ceus.silhueta(c, 336, 50, 40, "#8a6a58", "#6a4a40", haze=0.3, haze_cor="#ffd0a0", seed=9)


def _ceu_entardecer(c):
    ceus.degrade(c, [(0, "#1a1a4a"), (110, "#5a3a7a"), (220, "#d8706a"), (300, "#ffa860"), (448, "#3a2a40")])
    ceus.estrelas(c, 90, 150, ("#ffffff", "#ffe8d0"), grandes=2, seed=4)
    ceus.nuvens(c, [(120, 150, 80, 12, "#c8607a"), (380, 120, 60, 10, "#d8708a")], seed=3)
    ceus.silhueta(c, 306, 60, 50, "#4a2a4a", "#3a1e3a", haze=0.4, haze_cor="#e08a6a", seed=6)
    ceus.arvores_silh(c, 380, "#1e1226", n=18, h=(80, 170), larg=(26, 46), tipo="pinheiro", seed=3)


def _ceu_noite_estrelada(c):
    ceus.degrade(c, [(0, "#0a0e2a"), (160, "#1a2250"), (300, "#2a3060"), (448, "#10142e")])
    ceus.estrelas(c, 220, 320, ("#cfe0ff", "#ffffff", "#ffe8c0"), grandes=5, seed=6)
    ceus.astro(c, 150, 100, 22, "#f4f0d0", brilho=0.8, seed=3)
    ceus.silhueta(c, 330, 60, 50, "#1a1e3a", "#12162e", haze=0.3, haze_cor="#3a4a8a", seed=8)


def _frente_lona(c, seed=3, cor="#2a1a10"):
    rng = np.random.default_rng(seed)
    for x in (24, 1256):
        c.L.paint(rect(x - 8, 0, x + 8, 448), hexa(cor), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    for (x0, x1) in ((24, 200), (1256, 1080)):
        F(c, line([(x0, 4), (x1, 90)], 3), "#120a06")
    for x in (130, 1150):
        c.L.paint(ell(x, 478, 84, 44), hexa(cor), ld=(0, -1), tones=3, grain=0.3, seed=int(x))
    for _ in range(18):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 6), hx("#ffe8b0"), rng.uniform(0.1, 0.22))


def _frente_mato(c, seed=3, cor="#14301a"):
    rng = np.random.default_rng(seed)
    for x in (60, 1220):
        tronco_gigante(c, x, 460, 100, 460, seed=int(x))
    for x in (300, 700, 980):
        moita(c, x, 450, 70, 40, cor, "#2a5a2e", seed=int(x))
    for _ in range(22):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 6), hx("#fff0b0"), rng.uniform(0.1, 0.25))


# ================================================================================================ TRABALHO: tenda de cartografia
def t_longe(c):
    _ceu_manha(c)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#d8b880", "#9a7a50", seed=5, ruido=0.8, listras=64)
    arq.teto_escuro(c, 90, 0.5)
    arq.arco(c, 384, 330, 210, 270, cor="#6a4a2c", espessura=10)
    # quadro de mapas e anotacoes
    for (x, y, w, h) in ((40, 80, 90, 64), (150, 100, 60, 44), (590, 70, 100, 70), (610, 160, 70, 50)):
        mapa_parede(c, x, y, w, h)
    F(c, line([(60, 144), (170, 144)], 1), "#4a3622")
    for x in (260, 540):
        F(c, line([(x, 0), (x, 26)], 1), "#4a3622")
        lampiao(c, x, 40, "#ffd890", 0, 0.3)
    for x in (120, 650):
        P(c, rect(x - 5, 0, x + 5, 322), "#5a3c22", ld=(-1, 0), tones=3, grain=0.3, seed=x)
    F(c, rect(0, 316, 768, 322), "#6a4a2c")
    arq.rodape(c, 322, 345, "#6a4a2c")


def t_chao(c):
    chaos.terreno(c, "#a88858", "#8a6a44", "terra", seed=4, amp=6, rim="#c8a878", bias=0.6)
    chaos.tapete(c, 340, 436, 200, 830, "#8a3a2a", "#e0b040", "#5a2218", ("#e0b040", "#5a2218"), 44, "#e8d8a8")


def t_meio(c):
    L = c.L
    mesa_mapas(c, 250, GY + 4, 220, 44, "#6a4a2c", "#f0e0b0")
    cadeira(c, 380, GY + 4, -1, "#6a4a2c", 60)
    globo_terra(c, 120, GY + 6, 17)
    telescopio(c, 820, GY + 6, -50, 84, "#8a6a40", "#e0b040")
    caixote(c, 700, GY + 6, 40, 34, "#8a6238"); caixote(c, 744, GY + 6, 32, 28, "#9a7248")
    bau(c, 930, GY + 8, 42, 28, "#6a4a2c", "#e0b040")
    saco_dormir(c, 600, GY + 8, 0) if False else None
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_lona(c, 5)


# ================================================================================================ LAZER: mirante com balão
def l_longe(c):
    _ceu_manha(c)


def l_fundo(c):
    ceus.silhueta(c, 250, 80, 70, "#c8987a", "#a87a64", haze=0.35, haze_cor="#fff0d0", seed=5, y_end=320)
    ceus.nuvens(c, [(140, 200, 120, 18, "#fff4e0"), (520, 170, 110, 16, "#fff0d8"), (330, 240, 90, 14, "#ffffff")], seed=4)
    balao_ar(c, 560, 120, 46, ("#d8402a", "#f0d050", "#2a7ad0"), cesta=True, seed=2)
    balao_ar(c, 80, 70, 24, ("#2a9a6a", "#f0e8d0"), cesta=True, seed=5)
    ceus.silhueta(c, 296, 40, 34, "#8a6a5a", "#6a4a40", haze=0.1, haze_cor="#ffe0c0", seed=7, y_end=330)


def l_chao(c):
    chaos.terreno(c, "#9a8a5a", "#7a7448", "grama", seed=3, amp=14, rim="#d8d090", tufos="#c8c070", bias=0.6)
    chaos.pedras_caminho(c, 408, 40, 984, 70, "#b8a888", seed=3)


def l_meio(c):
    L = c.L
    balao_ar(c, 790, GY - 118, 62, ("#d8402a", "#f0d050", "#2a7ad0"), cesta=True, seed=3)
    for dx in (-26, 26):
        caixote(c, 790 + dx, GY + 8, 20, 16, "#8a6238")
    coluna_ruina(c, 120, GY + 6, 150, 24)
    coluna_ruina(c, 200, GY + 8, 100, 22, quebrada=True)
    coluna_ruina(c, 300, GY + 6, 90, 20, quebrada=True)
    cacto(c, 930, GY + 6, 64)
    cacto(c, 640, GY + 6, 40)
    rock(L, 480, GY + 10, 28, 12, "#a89a7a", 4)
    F(c, line([(440, GY + 8), (440, GY - 36)], 2), "#4a3222"); F(c, poly([(441, GY - 36), (466, GY - 30), (441, GY - 24)]), "#d8402a")
    mochila = None
    pix.outline(L, 0.3)


def l_frente(c):
    rng = np.random.default_rng(6)
    for x in (40, 1240):
        c.L.paint(ell(x, 470, 80, 60), hx("#4a3a28"), ld=(-0.3, -1), tones=3, grain=0.4, seed=int(x))
    for _ in range(18):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#fff4c8"), rng.uniform(0.1, 0.22))


# ================================================================================================ CASA: barraca à noite
def c_longe(c):
    _ceu_noite_estrelada(c)


def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#9a5a2a", "#5a3018", seed=6, ruido=0.9, listras=64)
    arq.teto_escuro(c, 110, 0.6)
    arq.arco(c, 560, 330, 150, 230, cor="#3a2210", espessura=8)
    for x in (140, 300):
        lampiao(c, x, 70, "#ffc070", 70, 0.4)
    mapa_parede(c, 40, 120, 60, 44, "#d8c490")
    F(c, line([(0, 322), (768, 322)], 2), "#3a2210")
    arq.rodape(c, 322, 345, "#3a2210")


def c_chao(c):
    chaos.terreno(c, "#6a4a2c", "#4a3220", "terra", seed=8, amp=6, rim="#8a6a44", bias=0.6)
    chaos.tapete(c, 342, 436, 250, 800, "#2a5a6a", "#e0b040", "#1a3a4a", ("#e0b040", "#1a3a4a"), 40, "#d8c8a0")


def c_meio(c):
    L = c.L
    saco_dormir(c, 200, GY + 8, 140, "#3a6a4a", "#f0e8d8")
    F(c, line([(130, GY - 4), (130, GY - 40)], 1), "#3a2a1a")
    lampiao(c, 330, GY - 10, "#ffc070", 0, 0.5)
    F(c, rect(325, GY - 2, 335, GY + 2), "#3a3a42")
    caixote(c, 420, GY + 6, 40, 32, "#7a5a30")
    bau(c, 750, GY + 8, 46, 30, "#5a3a22", "#e0b040")
    # mochila
    P(c, rrect(660, GY - 40, 704, GY + 6, 8), "#8a5a2a", ld=(-0.4, -0.8), tones=4, grain=0.3, seed=3)
    P(c, rrect(668, GY - 20, 696, GY + 2, 4), "#6a4220", ld=(-0.4, -0.8), tones=3)
    F(c, rect(676, GY - 44, 688, GY - 38), "#3a2a1a")
    # botas
    for dx in (0, 16):
        P(c, poly([(880 + dx, GY + 8), (880 + dx, GY - 18), (890 + dx, GY - 18), (892 + dx, GY - 2), (904 + dx, GY + 2), (904 + dx, GY + 8)]), "#4a2a18", ld=(-0.4, -0.8), tones=3)
    globo_terra(c, 540, GY + 6, 15)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_lona(c, 7)


# ================================================================================================ COMER: fogueira ao entardecer
def m_longe(c):
    _ceu_entardecer(c)


def m_fundo(c):
    ceus.arvores_silh(c, 300, "#241a30", n=20, h=(120, 240), larg=(40, 70), tipo="pinheiro", seed=9)
    tenda(c, 140, 312, 140, 100, "#8a5a4a", "#6a3a30", True, "#d8402a")
    tenda(c, 640, 312, 130, 92, "#5a6a8a", "#3a4a6a", True, "#e0b040")
    F(c, line([(0, 312), (768, 312)], 2), "#1a1220")


def m_chao(c):
    chaos.terreno(c, "#5a4a30", "#3a3020", "grama", seed=12, amp=12, rim="#8a7a4a", tufos="#7a6a3a", bias=0.6)
    chaos.pedras_caminho(c, 408, 300, 760, 60, "#6a5a48", seed=2)


def m_meio(c):
    L = c.L
    fogueira(c, 780, GY + 8, 44, "#ffb050", 0.8, 56)
    tripe_panela(c, 780, GY + 8, "#ffb050")
    toras_assento(c, 690, GY + 10, 56); toras_assento(c, 880, GY + 10, 56)
    caixote(c, 300, GY + 8, 40, 34, "#7a5a30"); barril(c, 350, GY + 8, 28, 36, "#5a3c28")
    bau(c, 200, GY + 8, 42, 28, "#5a3a22", "#e0b040")
    saco_dormir(c, 120, GY + 10, 90, "#3a5a6a", "#e8e0d0") if False else None
    caixote(c, 100, GY + 8, 36, 30, "#6a4a28")
    lampiao(c, 960, GY - 24, "#ffc070", 0, 0.4)
    F(c, line([(960, GY - 12), (960, GY + 8)], 2), "#3a2a1a")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_mato(c, 8, "#0e1a16")


_MAN = ("#5AA0D8", "#FFC890")
_ENT = ("#1A1A4A", "#FFA860")
_NOI = ("#0A0E2A", "#2A3060")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_MAN, luz=("#FFD890", "#3A2410"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFE8B0", tam=1.4, periodo=6)],
                    vivos=[vivo("FEIXE", "FUNDO", 300, 50, a=130, b=270, cor="#FFF0C0", n=1, alfa=0.2, seed=3),
                           vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFF4E0", n=3, alfa=0.7, seed=5, periodo=50)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_MAN, luz=("#FFE8B0", "#3A2410"),
                 emissores=[emissor("VENTO", 10, 0, 100, 1024, 380, "#FFF0D0", tam=1.3, periodo=7, alfa=0.5),
                            emissor("BRILHO", 30, 0, 80, 1024, 390, "#FFF0C0", tam=1.5, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#4A3A3A", n=5, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFF4E0", n=3, alfa=0.8, seed=6, periodo=50),
                        vivo("NUVENS", "FUNDO", 0, 160, a=768, b=100, cor="#FFF4E0", n=3, alfa=0.6, seed=7, periodo=40)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOI, luz=("#FFC070", "#0A0E20"),
                emissores=[emissor("VAGALUME", 8, 480, 200, 640, 330, "#FFF0A0", "#C8FF90", tam=1.3, periodo=10),
                           emissor("BRILHO", 18, 0, 80, 1024, 370, "#FFD890", tam=1.2, periodo=6)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=260, cor="#DFE8FF", n=30, alfa=0.9, seed=2),
                       vivo("FEIXE", "FUNDO", 520, 60, a=70, b=270, cor="#9AB0FF", n=1, alfa=0.12, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_ENT, luz=("#FFA860", "#1A1230"),
                 emissores=[emissor("FAISCA", 16, 470, 280, 570, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("VAGALUME", 10, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.3, periodo=12, frente=True)],
                 vivos=[vivo("COLUNA", "MEIO", 520, 330, a=90, b=14, cor="#B8A898", n=6, alfa=0.22, seed=6, periodo=5),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=150, cor="#FFFFFF", n=20, alfa=0.8, seed=2)]),
}
