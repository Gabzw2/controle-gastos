"""Tema DRAGAO SAFIRA: palacio celestial azul e dourado sobre nuvens.  Trabalho = sala do trono-escritorio; Lazer = terraco nas nuvens com
fonte; Casa = camara real com janelao; Comer = salao de banquete dourado."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, book_rows, rock
from mundo import YH

NOME = "Dragão Safira"
PAL = dict(pedra="#2a4aa0", pedra_claro="#6a8ae0", piso="#8aaaf0", madeira="#3a3a7a", metal="#d8b04a", ouro="#d8b04a",
           luz="#cfe0ff", luz2="#ffe8a0", tecido="#1e3a9a", neblina="#a8c8ff", folha="#5a8ae0")
AZ = "#2a4aa0"; OU = "#d8b04a"


def _ceu(c, sol=True):
    ceus.degrade(c, [(0, "#0e2a78"), (150, "#2a5ac8"), (290, "#7aa8f0"), (380, "#ffe0a0"), (448, "#a8c8ff")])
    ceus.estrelas(c, 60, 140, ("#ffffff", "#cfe0ff"), grandes=2)
    if sol:
        c.L.glow(300, 340, 150, hexa("#fff0b0"), 0.5, ry=70)
    ceus.nuvens(c, [(80, 330, 120, 30, "#fff4e0"), (260, 360, 150, 34, "#ffffff"), (440, 320, 110, 28, "#fff4e0")], seed=2)
    ceus.torres(c, [(30, 20, 120, "cupula"), (80, 28, 160, "ponta"), (330, 24, 140, "cupula"), (390, 18, 110, "ponta"), (440, 30, 150, "cupula")], 396, "#a8c0f0", "#d8b04a", janelas="#fff0b0")
    ceus.nuvens(c, [(120, 410, 160, 36, "#ffffff"), (380, 420, 190, 40, "#f4f0ff")], seed=9)


def _nuv_frente(c, seed=4):
    rng = np.random.default_rng(seed)
    for x in (80, 380, 700, 980, 1220):
        ceus.nuvem(c, x, 450 + rng.uniform(-6, 10), rng.uniform(110, 180), 34, "#f4f0ff", seed=int(x))
    for x in (40, 1240):
        coluna_marmore(c, x, 0, 440, 40, "#dce8ff", OU)
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(20, 430), rng.uniform(3, 7), hx("#fff0b0"), rng.uniform(0.12, 0.3))


def _sala_fundo(c, janelas=True):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2a4ab0", "#1a3088", seed=5, ruido=0.7, listras=8)
    for x in (30, 240, 450, 660):
        coluna_marmore(c, x, 0, 345, 26, "#dce8ff", OU)
    if janelas:
        for x in (110, 340, 560):
            arco_dourado(c, x, 345, 90, 250)
    arq.rodape(c, 322, 345, "#e8f0ff")
    for x in (95, 575):
        estandarte(c, x - 11, 22, 22, 90, "#1e3a9a", OU, "lua")


# ------------------------------------------------------------------------------------------------ TRABALHO
def t_longe(c): _ceu(c)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2a4ab0", "#1a3088", seed=5, ruido=0.7, listras=8)
    for x in (30, 240, 450, 660):
        coluna_marmore(c, x, 0, 345, 26, "#dce8ff", OU)
    arq.janela(c, 60, 50, 290, 120, estilo="arco", cor="#d8b04a", vidro="#7aa8f0")
    arq.janela(c, 520, 50, 290, 120, estilo="arco", cor="#d8b04a", vidro="#7aa8f0")
    arco_dourado(c, 384, 345, 120, 270, interior="#8ab4f4")
    estandarte(c, 180, 22, 22, 90, "#1e3a9a", OU, "lua"); estandarte(c, 600, 22, 22, 90, "#1e3a9a", OU, "lua")
    arq.rodape(c, 322, 345, "#e8f0ff")


def t_chao(c):
    chaos.lajes(c, "#cfdcff", tile=92, seed=5, haze=("#8aaaf0", 0.4, 60))
    chaos.tapete(c, cor="#1e3a9a", borda="#d8b04a", faixa="#5a7ae0", losango=("#d8b04a", "#12288a"), franjas="#ffe8a0", brilho="#cfe0ff")


def t_meio(c):
    ty = mesa(c, 270, GY, w=190, h=38, tampo="#d8dcf0", perna="#9aaad8", toalha="#1e3a9a")
    livro_aberto(c, 270, ty - 2, 44, luz="#ffe8a0", forca=0.4)
    pilha_livros(c, 210, ty + 2, 3, 24, seed=2)
    pergaminho(c, 330, ty - 2, 24)
    cadeira(c, 390, GY + 2, -1, "#d8b04a", 70)
    balanca(c, 560, GY, 70, "#d8b04a", "#d8b04a")
    orbe(c, 700, GY - 56, 12, "#7aa8ff", pedestal="#9aaad8", yb=GY)
    esfera_armilar(c, 820, GY, r=24, aneis="#d8b04a", nucleo="#7aa8ff", haste="#d8b04a")
    candelabro(c, 100, GY, 70, ouro="#d8b04a"); candelabro(c, 950, GY, 70, ouro="#d8b04a")
    pix.outline(c.L, 0.3)


def t_frente(c): _nuv_frente(c, 3)


# ------------------------------------------------------------------------------------------------ LAZER (terraco)
def l_longe(c): _ceu(c)


def l_fundo(c):
    for (x, y, r) in ((110, 260, 90), (330, 300, 120), (560, 270, 100), (700, 310, 80)):
        nuvem_prop(c, x, y, r, "#ffffff", "#9aaae0")
    for x in (200, 520):
        coluna_marmore(c, x, 160, 345, 22, "#dce8ff", OU)
    c.L.paint(rect(180, 140, 560, 162), hx("#dce8ff"), ld=(0, -1), tones=4)
    c.L.paint(rect(176, 134, 564, 142), hx("#d8b04a"), ld=(0, -1), tones=3)


def l_chao(c):
    chaos.piso_nuvem(c, "#d8e0ff", "#6a7ac8", seed=3, rim="#f4f0ff")


def l_meio(c):
    fonte_agua(c, 512, GY, 44, "#dce8ff", "#7fb8ff")
    for x in (240, 800):
        coluna_marmore(c, x, 180, GY + 6, 26, "#dce8ff", OU)
    banco(c, 380, GY, 80, "#dce8ff"); banco(c, 660, GY, 80, "#dce8ff")
    candelabro(c, 110, GY, 70, ouro="#d8b04a"); candelabro(c, 930, GY, 70, ouro="#d8b04a")
    estrela_chao(c, 600, GY + 18, 5, "#ffe8a0"); estrela_chao(c, 440, GY + 24, 4, "#ffe8a0")
    pix.outline(c.L, 0.3)


def l_frente(c): _nuv_frente(c, 4)


# ------------------------------------------------------------------------------------------------ CASA
def c_longe(c): _ceu(c)


def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#2a4ab0", "#1a3088", seed=6, ruido=0.7, listras=8)
    for x in (30, 360, 740):
        coluna_marmore(c, x, 0, 345, 26, "#dce8ff", OU)
    arq.janela(c, 130, 40, 290, 190, estilo="arco", cor="#d8b04a", vidro="#7aa8f0")
    arq.rodape(c, 322, 345, "#e8f0ff")
    lustre(c, 560, 36, 32, "#d8b04a", "#ffe8a0", 5, corrente_alt=36, forca=0.3)


def c_chao(c):
    chaos.lajes(c, "#cfdcff", tile=92, seed=7, haze=("#8aaaf0", 0.4, 60))
    chaos.tapete(c, y0=346, y1=420, x0=200, x1=830, cor="#1e3a9a", borda="#d8b04a", faixa="#5a7ae0", losango=("#d8b04a", "#12288a"), brilho="#cfe0ff")


def c_meio(c):
    cama(c, 220, GY + 4, 170, estrutura="#d8b04a", colcha="#2a4ab0", travesseiro="#f4f8ff", altura=46, dossel=True)
    bau(c, 520, GY + 2, 44, 28, cor="#2a4ab0", metal="#d8b04a")
    pedestal(c, 660, GY, 44, 26, cor="#cfdcff")
    orbe(c, 660, GY - 56, 10, "#7aa8ff")
    cristal_flutuante(c, 800, GY - 60, 34, "#7aa8ff")
    candelabro(c, 920, GY, 76, ouro="#d8b04a")
    pix.outline(c.L, 0.3)


def c_frente(c): _nuv_frente(c, 5)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c): _ceu(c)


def m_fundo(c):
    _sala_fundo(c)
    lustre(c, 250, 36, 32, "#d8b04a", "#ffe8a0", 5, corrente_alt=36, forca=0.3)
    lustre(c, 520, 36, 32, "#d8b04a", "#ffe8a0", 5, corrente_alt=36, forca=0.3)


def m_chao(c):
    chaos.lajes(c, "#cfdcff", tile=92, seed=9, haze=("#8aaaf0", 0.4, 60))
    chaos.tapete(c, y0=346, y1=420, x0=210, x1=830, cor="#1e3a9a", borda="#d8b04a", faixa="#5a7ae0", losango=("#d8b04a", "#12288a"), brilho="#cfe0ff")


def m_meio(c):
    ty = mesa(c, 520, GY + 4, w=320, h=40, tampo="#e8f0ff", perna="#9aaad8", toalha="#1e3a9a")
    for x in (430, 490, 560, 620):
        prato(c, x, ty + 1, 18, "#e8c060", "#f4f8ff")
    for x in (400, 460, 600, 650):
        calice(c, x, ty + 1, "#d8b04a", "#4a6ae0")
    for x in (450, 540, 590):
        fruta(c, x, ty + 3, 4, "#7ab8ff", "#4a8a6a")
    candelabro(c, 520, ty + 2, 52, ouro="#d8b04a"); candelabro(c, 360, ty + 2, 52, ouro="#d8b04a"); candelabro(c, 680, ty + 2, 52, ouro="#d8b04a")
    cadeira(c, 330, GY + 4, 1, "#d8b04a"); cadeira(c, 710, GY + 4, -1, "#d8b04a")
    barril(c, 90, GY + 2, 30, 40, "#9aaad8")
    pedestal(c, 900, GY, 44, 26, cor="#cfdcff"); orbe(c, 900, GY - 56, 10, "#7aa8ff")
    pix.outline(c.L, 0.3)


def m_frente(c): _nuv_frente(c, 6)


_CEU = ("#0E2A78", "#7AA8F0")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_CEU, luz=("#FFE8A0", "#0A1A50"),
                    emissores=[emissor("BRILHO", 50, 0, 40, 1024, 370, "#FFF0B0", tam=1.5, periodo=5),
                               emissor("BRILHO", 12, 0, 150, 1024, 448, "#CFE0FF", tam=4, periodo=8, frente=True, alfa=0.4)],
                    vivos=[vivo("NUVENS", "LONGE", 0, 330, a=512, b=100, cor="#FFFFFF", n=4, alfa=0.8, seed=5, periodo=40),
                           vivo("FEIXE", "FUNDO", 120, 50, a=60, b=290, cor="#FFF0B0", n=1, alfa=0.25, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_CEU, luz=("#FFE8A0", "#0A1A50"),
                 emissores=[emissor("BRILHO", 50, 0, 40, 1024, 380, "#FFF0B0", tam=1.5, periodo=5),
                            emissor("VAGALUME", 14, 24, 150, 1000, 380, "#FFF0B0", "#CFE0FF", tam=1.4, periodo=12, frente=True),
                            emissor("NUVEM", 6, -60, 380, 1100, 440, "#FFFFFF", "#CFE0FF", tam=1.0, periodo=26, alfa=0.35)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 300, a=512, b=120, cor="#FFFFFF", n=5, alfa=0.85, seed=2, periodo=35),
                        vivo("PASSAROS", "LONGE", 0, 100, a=3.0, b=120, cor="#FFFFFF", n=4, alfa=1.0, seed=4),
                        vivo("SOBE", "MEIO", 0, 160, a=1024, b=240, cor="#FFE8A0", cor2="#FFFFFF", n=20, alfa=0.7, seed=5, periodo=8, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_CEU, luz=("#FFE8A0", "#0A1A50"),
                emissores=[emissor("BRILHO", 40, 0, 40, 1024, 370, "#FFF0B0", tam=1.4, periodo=5)],
                vivos=[vivo("NUVENS", "LONGE", 0, 330, a=512, b=100, cor="#FFFFFF", n=4, alfa=0.8, seed=6, periodo=40),
                       vivo("CRISTAL", "MEIO", 760, 230, a=80, b=100, cor="#7AA8FF", cor2="#FFFFFF", n=5, alfa=1.0, seed=4, periodo=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_CEU, luz=("#FFE8A0", "#0A1A50"),
                 emissores=[emissor("BRILHO", 40, 0, 40, 1024, 370, "#FFF0B0", tam=1.4, periodo=5)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 330, a=512, b=100, cor="#FFFFFF", n=4, alfa=0.8, seed=7, periodo=40),
                        vivo("COLUNA", "MEIO", 520, 330, a=70, b=10, cor="#FFFFFF", n=5, alfa=0.16, seed=6, periodo=5)]),
}
