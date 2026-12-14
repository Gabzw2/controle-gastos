"""Tema CORUJA COSMICA: arvore-mundo celeste.  Trabalho = observatorio dentro do tronco; Lazer = galho gigante com frutos estelares;
Casa = ninho com mobile de estrelas; Comer = mesa de frutos luminosos sob a copa."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import constelacao, astrolabio_parede, planetario, cristal_flutuante, plataforma_cosmica, asteroide
from props import crystal, crystal_cluster, book_rows, rock
from props_cao_coruja import *
from mundo import YH

NOME = "Coruja Cósmica"
PAL = dict(pedra="#3a2a58", pedra_claro="#7a5aa8", piso="#4a3a6a", madeira="#4a3050", metal="#a8a0d0", ouro="#ffd878",
           luz="#cfa8ff", luz2="#7fe8ff", tecido="#5a2a9a", neblina="#1a1038", folha="#6a4aff")
CIANO = "#7fe8ff"; OURO = "#ffd878"; ROSA = "#ff7ad0"


def _ceu_arvore(c, copa=True, seed=2):
    ceus.degrade(c, [(0, "#04021a"), (140, "#0e0a3a"), (280, "#241a64"), (448, "#2a1a5a")])
    ceus.nebulosa(c, ["#5a2aaa", "#1a6ad0", "#d04aa0"], 20, 400, seed=seed, forca=0.5, brilho=0.1)
    ceus.estrelas(c, 240, 400, ("#dfe8ff", "#ffe8ff", "#ffffff"), grandes=6, seed=seed)
    ceus.astro(c, 90, 90, 20, "#e8ecff", brilho=0.5, seed=3)
    if copa:
        # silhuetas de galhos e folhagem da arvore-mundo
        L = c.L
        for sgn, x0 in ((1, -10), (-1, 520)):
            pts = [(x0, 150), (x0 + sgn * 90, 120), (x0 + sgn * 170, 160), (x0 + sgn * 240, 110)]
            galho(c, pts, w=22, cor="#1a1038", folhas=("#1a1050", "#2a1a6a"), seed=seed + int(sgn))
        for x, y in ((220, 70), (300, 120), (160, 200), (400, 190)):
            L.glow(x, y, 16, hx(ROSA), 0.4)
            L.fill(ell(x, y, 3), hx("#ffc8f0"))


def _frente_arvore(c, seed=3, tipo="galhos"):
    frente_bordas(c, tipo, seed=seed, cor="#0a0620", cor2="#1a1048", n_glow=20, glow="#cfa8ff")


# ------------------------------------------------------------------------------------------------ TRABALHO: observatorio no tronco
def t_longe(c):
    _ceu_arvore(c, False, 3)


def t_fundo(c):
    L = c.L
    parede_casca(c, 0, 345, "#3a2a58", CIANO, seed=4, veias=10)
    arq.teto_escuro(c, 100, 0.6)
    oc = ell(384, 150, 120, 120)
    L.cut(oc)
    L.paint(ell(384, 150, 134, 134) & ~oc, hx("#5a3a78"), ld=(-0.4, -0.9), tones=4, grain=0.5, seed=3)
    L.fill(ell(384, 150, 125, 125) & ~oc, hx("#2a1a48"))
    for x in (30, 150, 640, 730):
        fruto_estelar(c, x, 90 + (x % 60), 8, ROSA if x % 2 else OURO, fio=70 + (x % 60), forca=0.3)
    book_rows(L, 20, 40, 170, 330, 7, np.random.default_rng(3), shelf="#2a1a3a")
    book_rows(L, 600, 40, 750, 330, 7, np.random.default_rng(4), shelf="#2a1a3a")
    constelacao(c, [(200, 280), (240, 250), (290, 266), (330, 240)], "#cfe0ff")
    arq.rodape(c, 322, 345, "#2a1a3a")


def t_chao(c):
    chaos.tabuas(c, "#4a3a6a", seed=3, tile=300, haze=("#1a1038", 0.5, 60))
    c.L.paint(ell(512, 412, 260, 22), hx("#2a2060"), ld=(0, -1), tones=3, grain=0.4, seed=2)
    chaos.aneis_runicos(c, (512,), cor="#7fe8ff", cor2="#ffd878", rx=130, ry=22, y=406)


def t_meio(c):
    L = c.L
    planetario(c, 220, GY + 4, 54)
    telescopio(c, 800, GY + 4, -52, 92)
    ty = mesa(c, 640, GY + 4, w=150, h=40, tampo="#6a4a78", perna="#2a1a3a")
    livro_aberto(c, 640, ty - 2, 44, luz="#cfe8ff", forca=0.4)
    pilha_livros(c, 590, ty + 2, 3, 24, seed=5)
    xicara(c, 690, ty, 5, "#e8e0f0", "#4a2a6a")
    esfera_armilar(c, 940, GY + 4, 26, "#ffd878", "#7fe8ff", "#8a6a30")
    cristal_flutuante(c, 90, GY - 70, 40, "#7fe8ff", seed=2)
    tigela_cao = None
    flor_luz(c, 440, GY + 6, 24, ROSA)
    flor_luz(c, 460, GY + 6, 18, CIANO)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_arvore(c, 5, "galhos")


# ------------------------------------------------------------------------------------------------ LAZER: galho gigante
def l_longe(c):
    _ceu_arvore(c, True, 5)


def l_fundo(c):
    L = c.L
    for x, y, w in ((110, 190, 80), (330, 150, 100), (610, 210, 90)):
        plataforma_cosmica(c, x, y, w, 14, "#4a3a8a", "#a08aff")
        arvore(c, x, y - 2, 56, "cristal", "#4a3a8a", "#a08aff", "#7fe8ff", seed=int(x))
    galho(c, [(-10, 120), (160, 90), (300, 110), (460, 70)], w=24, cor="#2a1a58", folhas=("#2a1a6a", "#3a2a8a"), seed=4)
    galho(c, [(780, 170), (640, 120), (520, 150)], w=20, cor="#2a1a58", folhas=("#2a1a6a", "#3a2a8a"), seed=5)
    for x, y, r, col in ((250, 150, 12, ROSA), (440, 98, 10, OURO), (600, 140, 12, CIANO), (60, 130, 9, OURO), (690, 130, 10, ROSA)):
        fruto_estelar(c, x, y, r, col, fio=28, forca=0.3)
    # galho-chao de fundo
    L.paint(rect(0, 332, 767, 352), hx("#2a1a58"), ld=(0, -1), tones=3, grain=0.4, seed=3)


def l_chao(c):
    chao_casca(c, "#4a3a72", CIANO, seed=7, amp=10, rim="#c0a8ff")


def l_meio(c):
    L = c.L
    arvore(c, 90, GY + 8, 220, "cristal", "#3a2a68", "#a08aff", "#7fe8ff", brilho="#a08aff", seed=3)
    for x, col in ((250, ROSA), (290, CIANO), (330, OURO), (700, ROSA), (740, CIANO)):
        flor_luz(c, x, GY + 8, 20 + (x % 14), col)
    banco(c, 600, GY + 4, 80, "#6a4a78")
    cogumelo(c, 430, GY + 6, 26, "#7a4ad8", "#cfa8ff", "#e8e0f0", brilho="#a08aff")
    cogumelo(c, 462, GY + 6, 18, "#d84aa0", "#ffd0f0", "#e8e0f0", brilho="#ff7ad0")
    arvore(c, 960, GY + 8, 190, "cristal", "#3a2a68", "#7fe8ff", "#a08aff", brilho="#7fe8ff", seed=5)
    cristal_flutuante(c, 800, GY - 90, 34, "#ff7ad0", seed=4)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_arvore(c, 6, "galhos")


# ------------------------------------------------------------------------------------------------ CASA: ninho
def c_longe(c):
    _ceu_arvore(c, False, 7)
    ceus.astro(c, 330, 110, 44, "#ffe8b0", brilho=0.6, seed=2)


def c_fundo(c):
    L = c.L
    parede_casca(c, 0, 345, "#4a3068", "#ffd878", seed=8, veias=7, estria=0.8)
    arq.teto_escuro(c, 90, 0.5)
    hole = ell(384, 160, 100, 130)
    L.cut(hole)
    L.paint(ell(384, 160, 114, 144) & ~hole, hx("#6a4a8a"), ld=(-0.4, -0.9), tones=4, grain=0.5, seed=2)
    L.fill(ell(384, 160, 105, 135) & ~hole, hx("#2a1a48"))
    mobile_estrelas(c, 130, 60, 3, OURO, 70)
    mobile_estrelas(c, 650, 40, 3, "#cfe8ff", 80)
    lampada_lua(c, 250, 96, 18, "#ffe8a0", 80)
    L.paint(rect(20, 270, 170, 276), hx("#2a1a3a"), ld=(0, -1), tones=3)
    for x in (50, 90, 130):
        bule_cha(c, x, 262, 7, "#c8a8f0") if x == 90 else xicara(c, x, 270, 5, "#e8e0f0", "#6a3a8a")
    arq.rodape(c, 322, 345, "#2a1a3a")


def c_chao(c):
    chaos.tabuas(c, "#4a3466", seed=5, tile=260, haze=("#1a1038", 0.5, 60))
    chaos.tapete(c, y0=350, y1=426, x0=100, x1=500, cor="#5a2a9a", borda="#ffd878", faixa="#8a5ad0", losango=("#ffd878", "#3a1a6a"), franjas="#ffd878")


def c_meio(c):
    L = c.L
    ninho(c, 230, GY + 10, 250, 58, "#7a5a3a", "#f0e8d8", "#b898e8")
    L.paint(ell(200, GY - 22, 70, 12), hx("#5a2a9a"), ld=(0, -1), tones=3, grain=0.3, seed=3)
    for dx, dy in ((-40, -18), (-10, -24), (30, -20), (55, -16)):
        L.fill(poly([(230 + dx, GY + dy - 4), (230 + dx + 3, GY + dy), (230 + dx, GY + dy + 4), (230 + dx - 3, GY + dy)]), hx(OURO))
    pilha_livros(c, 700, GY + 4, 5, 34, seed=6)
    ty = mesa_baixa(c, 820, GY + 4, 90, 26, "#5a3a78", "#2a1a3a")
    bule_cha(c, 810, ty - 6, 8, "#c8a8f0")
    xicara(c, 845, ty, 5, "#e8e0f0", "#6a3a8a")
    fruto_estelar(c, 900, GY - 8, 10, ROSA, 0, True, 0.3)
    flor_luz(c, 460, GY + 8, 24, CIANO)
    planta(c, 960, GY + 4, 52, "#5a3a78", "#58c8a0", seed=3)
    pix.outline(L, 0.3)


def c_frente(c):
    frente_bordas(c, "cortina", seed=7, cor="#14082a", cor2="#2a1250", n_glow=14, glow="#ffd878")


# ------------------------------------------------------------------------------------------------ COMER: mesa sob a copa
def m_longe(c):
    _ceu_arvore(c, True, 9)


def m_fundo(c):
    L = c.L
    galho(c, [(-10, 60), (200, 40), (420, 70), (780, 30)], w=28, cor="#1a1050", folhas=("#1a1050", "#2a1a6a"), seed=11)
    for x, y, r, col in ((90, 110, 12, ROSA), (190, 90, 10, OURO), (300, 120, 12, CIANO), (420, 100, 11, ROSA), (530, 84, 10, OURO), (640, 110, 13, CIANO), (720, 90, 10, ROSA)):
        fruto_estelar(c, x, y, r, col, fio=y - 50, forca=0.3)
    for x, y, w in ((140, 230, 70), (560, 250, 90)):
        plataforma_cosmica(c, x, y, w, 12, "#4a3a8a", "#a08aff")
    L.paint(rect(0, 330, 767, 352), hx("#2a1a58"), ld=(0, -1), tones=3, grain=0.4, seed=4)


def m_chao(c):
    chao_casca(c, "#4a3a72", OURO, seed=9, amp=8, rim="#c0a8ff")


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 4, w=300, h=40, tampo="#5a3a78", perna="#2a1a3a", toalha="#7a3ac8")
    for x, col in ((420, ROSA), (470, OURO), (580, CIANO), (630, ROSA)):
        fruto_estelar(c, x, ty - 6, 8, col, 0, True, 0.25)
    bule_cha(c, 520, ty - 6, 9, "#d8c0f8")
    for x in (400, 460, 580, 640):
        prato(c, x, ty + 4, 14, "#c8a8f0", "#f0e8ff")
    banco(c, 380, GY + 4, 90, "#6a4a78"); banco(c, 660, GY + 4, 90, "#6a4a78")
    lampada_lua(c, 520, 120, 22, "#ffe8a0", 90)
    arvore(c, 90, GY + 8, 230, "cristal", "#3a2a68", "#a08aff", "#7fe8ff", brilho="#a08aff", seed=4)
    flor_luz(c, 820, GY + 8, 26, ROSA); flor_luz(c, 850, GY + 8, 20, CIANO); flor_luz(c, 880, GY + 8, 24, OURO)
    cogumelo(c, 930, GY + 6, 26, "#7a4ad8", "#cfa8ff", "#e8e0f0", brilho="#a08aff")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_arvore(c, 8, "galhos")


_ESP = ("#04021A", "#2A1A5A")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_ESP, luz=("#CFA8FF", "#0C0620"),
                    emissores=[emissor("RUNA", 14, 380, 340, 640, 400, "#7FE8FF", "#FFD878", tam=1.2, periodo=6),
                               emissor("BRILHO", 26, 0, 60, 1024, 370, "#CFA8FF", tam=1.4, periodo=6)],
                    vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=28, alfa=0.9, seed=3),
                           vivo("CRISTAL", "MEIO", 420, 280, a=180, b=100, cor="#7FE8FF", n=10, alfa=0.9, seed=4),
                           vivo("COMETA", "LONGE", 40, 30, a=220, b=80, cor="#FFFFFF", alfa=0.9, seed=2, periodo=13)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_ESP, luz=("#CFA8FF", "#0C0620"),
                 emissores=[emissor("VAGALUME", 16, 24, 150, 1000, 390, "#FFD878", "#FF7AD0", tam=1.4, periodo=12, frente=True),
                            emissor("BRILHO", 40, 0, 60, 1024, 380, "#CFA8FF", tam=1.5, periodo=6)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=34, alfa=0.9, seed=5),
                        vivo("COMETA", "LONGE", 200, 20, a=240, b=90, cor="#FFFFFF", alfa=0.9, seed=3, periodo=11),
                        vivo("SOBE", "MEIO", 0, 200, a=1024, b=190, cor="#CFA8FF", n=14, alfa=0.45, seed=6, periodo=8, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_ESP, luz=("#FFD8A0", "#14082A"),
                emissores=[emissor("BRILHO", 24, 0, 60, 1024, 370, "#FFD8A0", tam=1.4, periodo=6)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=24, alfa=0.9, seed=7),
                       vivo("CRISTAL", "FUNDO", 200, 60, a=380, b=240, cor="#FFD878", n=10, alfa=0.9, seed=8)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_ESP, luz=("#CFA8FF", "#0C0620"),
                 emissores=[emissor("VAGALUME", 14, 24, 150, 1000, 390, "#FF7AD0", "#7FE8FF", tam=1.4, periodo=12, frente=True),
                            emissor("BRILHO", 36, 0, 60, 1024, 380, "#FFD878", tam=1.5, periodo=6)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=30, alfa=0.9, seed=9),
                        vivo("COMETA", "LONGE", 100, 40, a=220, b=70, cor="#BFE8FF", alfa=0.8, seed=8, periodo=15),
                        vivo("COLUNA", "MEIO", 520, 320, a=40, b=8, cor="#E8D8FF", n=4, alfa=0.14, seed=7, periodo=5)]),
}
