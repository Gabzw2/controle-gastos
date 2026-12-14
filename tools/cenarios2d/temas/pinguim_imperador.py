"""Tema PINGUIM IMPERADOR: palacio de gelo real, azul e ouro.  Trabalho = biblioteca real de gelo com globo; Lazer = patio do palacio com lago de
patinacao e estatuas; Casa = camara real com dossel e estandartes; Comer = salao de banquete com trono ao fundo."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props_cenas_ping_slime import *
from props_ping_slime_2 import *
from props import crystal, crystal_cluster, book_rows, rock
from mundo import YH

NOME = "Pinguim Imperador"
PAL = dict(pedra="#4a70b0", pedra_claro="#9cc4f0", piso="#8ab0e0", madeira="#3a4a7a", metal="#d8b04a", ouro="#e8c050",
           luz="#fff0c0", luz2="#7fd8ff", tecido="#2a4aa8", neblina="#1a2a5a", gelo="#bfe8ff")
OURO = "#e8c050"


def _ceu_real(c, seed=3, torres=True):
    ceus.degrade(c, [(0, "#0a1a4a"), (140, "#2a4a9a"), (280, "#7aa8e0"), (400, "#c8e0f8"), (448, "#e0f0ff")])
    ceus.estrelas(c, 90, 180, ("#dff0ff", "#ffffff"), grandes=3, seed=seed)
    ceus.astro(c, 90, 90, 22, "#f0f8ff", brilho=0.5, seed=2)
    ceus.silhueta(c, 330, 60, 40, "#7ab0dc", "#4a7aac", haze=0.35, haze_cor="#bfe0ff", seed=41, rim="#e8f6ff", rim_k=0.5)
    if torres:
        ceus.torres(c, [(170, 24, 100, "ponta"), (210, 34, 70, "cupula"), (258, 20, 130, "ponta"), (300, 28, 84, "ameia"), (346, 18, 112, "ponta")], 360, "#6a98d0", "#e8c050", janelas="#fff0c0")
    ceus.silhueta(c, 392, 30, 26, "#dff0ff", "#a8c8e8", haze=0.0, seed=42)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (50, 1230):
        c.L.paint(poly([(x - 40, 0), (x + 40, 0), (x + 34, 300), (x + 20, 460), (x - 20, 460), (x - 34, 300)]), hx("#26407a"), ld=(0.6, -0.3), tones=4)
        c.L.paint(rect(x - 44, 0, x + 44, 20), hx("#e8c050"), ld=(0, -1), tones=3)
    for x in (300, 780, 1000):
        h = rng.uniform(40, 90)
        c.L.paint(poly([(x - 12, 0), (x - 2, h), (x + 14, 0)]), hx("#bfe8ff"), ld=(-0.6, -0.7), tones=4)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#fff0c0" if rng.random() < 0.5 else "#bfe8ff"), rng.uniform(0.1, 0.28))


# ------------------------------------------------------------------------------------------------ TRABALHO: biblioteca real
def t_longe(c):
    _ceu_real(c)


def t_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#3a5a98", bloco=16, seed=2, escurece_topo=0.45)
    rng = np.random.default_rng(3)
    for x0 in (30, 230, 520):
        arq.arco(c, x0 + 80, 345, 170, 300, cor="#9cc4f0", interior="#1a2a58", espessura=12)
        book_rows(L, x0 + 6, 70, x0 + 154, 335, 6, rng, shelf="#2a3a68")
    arq.janela(c, 440, 60, 220, 60, "gotica", cor="#e8c050", vidro=None)
    estandarte(c, 700, 30, 22, 74, "#2a4aa8", OURO, "estrela")
    estandarte(c, 330, 30, 22, 74, "#2a4aa8", OURO, "estrela")
    friso(c, 10, 18, "#1e3a78", OURO, 20, "quadrado")
    luzinhas(c, 20, 740, 40, 10, ("#fff0c0", "#bfeaff"), 18, 0.1)
    relogio_parede(c, 414, 120, 11, "#f0f4ff", OURO)
    quadro_arte(c, 704, 150, 44, 52, "retrato", OURO, ("#2a4aa8", "#9cc4f0", "#e8c050"), seed=4)
    prateleira(c, 434, 266, 80, (OURO, "#7fd8ff", "#c04a5a"), "#1e3a78", seed=3)
    pedestal(c, 720, 340, 40, 24, cor="#9cc4f0"); coroa(c, 720, 292, 20, OURO, "#7fd8ff")
    luz_janela(c, 470, 140, "#cfe8ff", 150, 0.35)
    sombra_parede(c, 0, 345, 0.3)
    arq.rodape(c, 322, 345, "#6a98c8")
    arq.viga_teto(c, h=18, cor="#1e3a78", passo=96, larg=10)
    lustre(c, 380, 90, 30, OURO, "#bfeaff", 5, 90, "CHAMA")


def t_chao(c):
    chaos.lajes(c, "#7aa4d8", tile=96, seed=4, haze=("#1a2a5a", 0.5, 60))
    tapete_borda_tema(c, 340, 440, 40, 984, "#1e3a98", OURO, "coroas", OURO, 52, seed=2, franja="#f0e0a0")
    desgaste_piso(c, "#0a1a4a", 50, 350, 440, seed=5, rachaduras=2)


def t_meio(c):
    L = c.L
    globo_terra(c, 130, GY, 24, "#3a7ac0", "#58a050", OURO)
    ty = mesa(c, 270, GY, w=130, h=38, tampo="#3a4a8a", perna="#222c5c")
    livro_aberto(c, 262, ty - 2, 40, luz="#bfeaff", forca=0.4)
    pilha_livros(c, 320, ty + 2, 3, 22, seed=3)
    candelabro(c, 190, GY, 64, 3, OURO)
    cadeira(c, 360, GY + 2, -1, "#3a4a8a", 66)
    trono_gelo(c, 800, GY, 112, 54, "#7ab4e0")
    pedestal(c, 940, GY, 40, 26, cor="#9cc4f0"); coroa(c, 940, GY - 44, 26, OURO, "#7fd8ff")
    esfera_armilar(c, 620, GY, r=22, aneis=OURO, nucleo="#7fd8ff", haste="#8ab4dc")
    caneca(c, 300, ty - 1, "#e8c050"); papeis(c, 240, ty - 1, 3, "#e8f0ff", 4)
    vaso_planta(c, 700, GY + 2, 34, "#9cc4f0", "#58a8d8", "flor", 2)
    pilha_livros(c, 470, GY + 2, 4, 26, seed=6)
    pinguinhos(c, 520, 560, GY + 6, 2, 1.1, seed=3)
    livro_solto(c, 410, GY + 6, "#c04a5a")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: patio com pista de patinacao
def l_longe(c):
    _ceu_real(c, 5)


def l_fundo(c):
    L = c.L
    ceus.torres(c, [(110, 40, 180, "ponta"), (200, 50, 130, "cupula"), (330, 40, 200, "ponta"), (460, 54, 120, "ameia"), (590, 40, 170, "ponta"), (690, 36, 120, "cupula")],
                346, "#5a88c8", "#e8c050", janelas="#fff0c0")
    arq.arco(c, 384, 346, 120, 150, cor="#bfe0ff", interior="#2a4a88", espessura=10)
    for x in (260, 520):
        lanterna_pedra(c, x, 346, 50, "#9cc4f0", "#fff0c0", 0.4)
    pinheiro_nevado(c, 40, 346, 80, "#2a5a7a", seed=2); pinheiro_nevado(c, 730, 346, 80, "#2a5a7a", seed=3)
    bandeirola(c, 130, 640, 180, 22, (OURO, "#2a4aa8", "#9ad8ff", "#ffffff"), 18)
    pinguinhos(c, 150, 330, 342, 6, 0.8, seed=2); pinguinhos(c, 440, 640, 342, 6, 0.8, seed=3)
    for x in (40, 150, 640, 730):
        moita(c, x, 346, 40, 26, "#3a7a8a", "#5aa8b0", None, x)
    luz_janela(c, 384, 200, "#fff0c0", 160, 0.35)


def l_chao(c):
    chao_liso(c, "#b0cce8", "#7a9cc8", seed=11, amp=8, rim="#eaf4ff", ruido=0.22, linhas=("#6a8cb8", 50), pontos=("#eaf4ff", 200))
    chaos.poca(c, 512, 396, 400, 38, cor="#4a98d0", brilho="#bfe4ff", seed=3)    # pista de patinacao
    for k in range(6):
        pts = [(140 + t * 12, 396 + np.sin(t / 5 + k) * (6 + k * 2)) for t in range(0, 62)]
        c.L.shade_add(line(pts, 1) & (pix.YY >= 345), hx("#e8f8ff"), 0.45)
    pegadas(c, 30, 120, 420, "#6a8cb8", 6, seed=2); pegadas(c, 900, 990, 422, "#6a8cb8", 6, seed=3)


def l_meio(c):
    L = c.L
    for x, f in ((80, 1), (940, -1)):
        pedestal(c, x, GY, 34, 30, cor="#9cc4f0")
        L.paint(poly([(x - 10, GY - 34), (x + 10, GY - 34), (x + 8, GY - 80), (x, GY - 96), (x - 8, GY - 80)]), hx("#cfeaff"), ld=(-0.6 * f, -0.8), tones=4)
        coroa(c, x, GY - 90, 16, OURO, "#7fd8ff")
    fonte_agua(c, 220, GY, 30, "#9cc4f0", "#7fd8ff")
    cristais_gelo(c, 820, GY + 2, 1.1, 3, "#7fd8ff")
    banco(c, 740, GY + 2, 74, "#6a98c8")
    lanterna_pedra(c, 660, GY, 52, "#9cc4f0", "#fff0c0", 0.4)
    boneco_neve(c, 340, GY, 20, "#2a4aa8")
    pinguinhos(c, 410, 460, GY + 14, 3, 1.1, seed=4)
    caixa_suprimentos(c, 980, GY + 4, 32, 24, "#3a4a8a", OURO, 2)
    vaso_planta(c, 560, GY + 2, 30, "#9cc4f0", "#58a8d8", "flor", 3)
    esqui_par(c, 40, GY + 4, 56, "#2a4aa8")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: camara real
def c_longe(c):
    _ceu_real(c, 7, torres=False)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2a468a", "#18306a", seed=3, ruido=0.3, listras=18)
    arq.janela(c, 330, 40, 230, 100, "gotica", cor="#e8c050", vidro=None)
    for x in (230, 540):                  # cortinas
        L.paint(poly([(x, 20), (x + 70, 20), (x + 60, 300), (x + 10, 300)]), hx("#3a2a98"), ld=(-0.4, -0.6), tones=4, grain=0.2, seed=x)
        for k in range(1, 6):
            L.shade_add(line([(x + k * 11, 20), (x + k * 9 + 3, 300)], 1), (10, 10, 50), 0.3)
    estandarte(c, 60, 30, 30, 120, "#1e3a98", OURO, "estrela")
    estandarte(c, 690, 30, 30, 120, "#1e3a98", OURO, "estrela")
    arq.pilastra(c, 14, 0, 345, 14, cor="#e8c050"); arq.pilastra(c, 740, 0, 345, 14, cor="#e8c050")
    friso(c, 8, 16, "#18306a", OURO, 18, "onda")
    arq.tocha_parede(c, 150, 190, "#7fd8ff", 0.45, 36, ouro=OURO); arq.tocha_parede(c, 620, 190, "#7fd8ff", 0.45, 36, ouro=OURO)
    quadro_arte(c, 120, 80, 50, 62, "retrato", OURO, ("#1e3a98", "#9cc4f0", "#e8c050"), seed=2)
    quadro_arte(c, 630, 80, 50, 62, "retrato", OURO, ("#1e3a98", "#7fd8ff", "#e8c050"), seed=3)
    relogio_parede(c, 384, 280, 11, "#f0f4ff", OURO)
    prateleira(c, 24, 262, 100, (OURO, "#7fd8ff", "#c04a5a"), "#3a3ab8", seed=4)
    luz_janela(c, 380, 140, "#cfe8ff", 150, 0.35)
    sombra_parede(c, 0, 345, 0.3)
    arq.rodape(c, 322, 345, "#e8c050")
    lustre(c, 384, 60, 24, OURO, "#bfeaff", 4, 60, "CHAMA")


def c_chao(c):
    chaos.lajes(c, "#5a7ab8", tile=100, seed=6, haze=("#18306a", 0.45, 60))
    tapete_borda_tema(c, 346, 436, 220, 800, "#2a2a98", OURO, "estrelas", OURO, 46, seed=3, franja="#f0e0a0")
    desgaste_piso(c, "#10205a", 50, 350, 440, seed=6, rachaduras=2)


def c_meio(c):
    L = c.L
    cama(c, 200, GY + 4, 170, estrutura="#e8c050", colcha="#2a2a98", travesseiro="#f4f0ff", altura=48, dossel=True)
    lareira(c, 640, 345, w=150, h=130, cor_luz="#6fd8ff", pedra="#9cc4f0", tipo="CHAMA_COR")
    bau(c, 420, GY + 2, 46, 30, cor="#2a3a78", metal=OURO)
    pedestal(c, 880, GY, 40, 26, cor="#9cc4f0"); coroa(c, 880, GY - 44, 26, OURO, "#e84a5a")
    candelabro(c, 790, GY, 60, 3, OURO)
    jarra(c, 990, GY - 4, 16, "#3a7ac0")
    vaso_planta(c, 370, GY + 2, 32, "#9cc4f0", "#58a8d8", "flor", 5)
    pinguinhos(c, 340, 365, GY + 6, 1, 1.2, seed=7)
    livro_solto(c, 470, GY + 6, "#2a4aa8"); caneca(c, 430, GY - 14, "#e8c050")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: salao de banquete
def m_longe(c):
    _ceu_real(c, 9, torres=False)


def m_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#385ea0", bloco=15, seed=5, escurece_topo=0.5)
    for x in (30, 220, 540, 730):
        arq.pilar(c, x, 0, 345, 24, cor="#9cc4f0")
    arq.arco(c, 384, 345, 200, 270, cor="#e8c050", interior="#1a2a58", espessura=12)
    for x in (130, 640):
        arq.tocha_parede(c, x, 180, "#7fd8ff", 0.5, 38, ouro=OURO)
    estandarte(c, 380, 40, 30, 130, "#2a4aa8", OURO, "estrela")
    lustre(c, 160, 70, 26, OURO, "#bfeaff", 4, 70, "CHAMA"); lustre(c, 610, 70, 26, OURO, "#bfeaff", 4, 70, "CHAMA")
    friso(c, 8, 16, "#1e3a78", OURO, 20, "quadrado")
    quadro_arte(c, 90, 90, 46, 56, "retrato", OURO, ("#1e3a98", "#9cc4f0", "#e8c050"), seed=5)
    quadro_arte(c, 660, 90, 46, 56, "retrato", OURO, ("#1e3a98", "#7fd8ff", "#e8c050"), seed=6)
    prateleira(c, 40, 270, 100, (OURO, "#7fd8ff", "#c04a5a"), "#3a4a8a", seed=7)
    prateleira(c, 640, 270, 100, ("#e8d8b0", OURO, "#7fd8ff"), "#3a4a8a", seed=8)
    luzinhas(c, 20, 740, 24, 8, ("#fff0c0", "#bfeaff"), 20, 0.1)
    luz_janela(c, 384, 150, "#cfe8ff", 140, 0.3)
    arq.rodape(c, 322, 345, "#6a98c8")


def m_chao(c):
    chaos.lajes(c, "#7aa4d8", tile=96, seed=9, haze=("#1a2a5a", 0.5, 60))
    tapete_borda_tema(c, 346, 436, 30, 994, "#1e3a98", OURO, "flocos", "#cfeaff", 48, seed=4, franja="#f0e0a0")
    desgaste_piso(c, "#0a1a4a", 50, 350, 440, seed=7, rachaduras=2)


def m_meio(c):
    L = c.L
    ty = mesa(c, 250, GY + 4, w=250, h=42, tampo="#3a4a8a", perna="#222c5c", toalha="#f4f8ff")
    for x in (170, 230, 290, 340):
        prato(c, x, ty + 1, 18, "#e8a070", "#e8f4ff")
    for x in (200, 260, 316):
        calice(c, x, ty + 1, OURO, "#58b8ff")
    peixe_gelo(c, 250, ty - 5, 30, "#ffb090")
    candelabro(c, 130, ty + 4, 36, 3, OURO)
    ty2 = mesa(c, 800, GY + 4, w=250, h=42, tampo="#3a4a8a", perna="#222c5c", toalha="#f4f8ff")
    for x in (720, 780, 840, 890):
        prato(c, x, ty2 + 1, 18, "#9ad0e8", "#e8f4ff")
    for x in (750, 810, 870):
        fruta(c, x, ty2 + 3, 4, "#d03a4a", "#4a8a3a")
    assado(c, 800, ty2 + 1, 34)
    trono_gelo(c, 560, GY, 98, 50, "#7ab4e0")
    barril(c, 40, GY + 2, 28, 38, "#3a4a8a"); barril(c, 74, GY + 2, 26, 34, "#3a4a8a")
    vaso_planta(c, 990, GY + 2, 36, "#9cc4f0", "#58a8d8", "flor", 8)
    pinguinhos(c, 470, 500, GY + 6, 1, 1.2, seed=3); pinguinhos(c, 620, 650, GY + 6, 1, 1.2, seed=4)
    peixe_balde(c, 150, GY + 6, 20, "#3a4a8a")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_C = ("#0A1A4A", "#C8E0F8")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_C, luz=("#FFF0C0", "#10205A"),
                    emissores=[emissor("BRILHO", 28, 0, 60, 1024, 370, "#FFF0C0", "#BFEAFF", tam=1.4, periodo=6),
                               emissor("RUNA", 6, 200, 330, 830, 392, "#7FD8FF", "#E8C050", tam=1.2, periodo=5)],
                    vivos=[vivo("FEIXE", "FUNDO", 440, 60, a=70, b=290, cor="#E8F4FF", n=1, alfa=0.25, seed=3),
                           vivo("CHAMA", "MEIO", 190, 300, a=14, b=22, cor="#FFB050", cor2="#FFE090", n=1, alfa=0.9, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_C, luz=("#FFF0D0", "#1A3A7A"),
                 emissores=[emissor("BRILHO", 40, 0, 120, 1024, 390, "#FFFFFF", tam=1.5, periodo=5),
                            emissor("VENTO", 8, 0, 160, 1024, 340, "#FFFFFF", tam=1.0, periodo=8, alfa=0.4)],
                 vivos=[vivo("NEVE", "MEIO", 0, 0, a=1024, b=392, cor="#FFFFFF", n=32, alfa=0.9, seed=4, periodo=7),
                        vivo("CRISTAL", "MEIO", 780, 300, a=90, b=80, cor="#7FD8FF", n=7, alfa=0.9, seed=5),
                        vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=100, cor="#1A2A5A", n=3, alfa=1.0, seed=6)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_C, luz=("#9AD8FF", "#10205A"),
                emissores=[emissor("BRILHO", 24, 0, 60, 1024, 370, "#BFEAFF", tam=1.3, periodo=6),
                           emissor("FAISCA", 10, 590, 280, 690, 340, "#6FD8FF", "#CFF4FF", tam=1.1, periodo=3.4)],
                vivos=[vivo("CHAMA", "MEIO", 640, 290, a=40, b=40, cor="#4FC8FF", cor2="#CFF4FF", n=2, alfa=0.8, seed=3),
                       vivo("FEIXE", "FUNDO", 330, 50, a=70, b=290, cor="#BFE0FF", n=1, alfa=0.2, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_C, luz=("#FFF0C0", "#10205A"),
                 emissores=[emissor("BRILHO", 30, 0, 60, 1024, 370, "#FFF0C0", tam=1.4, periodo=6),
                            emissor("VAPOR", 8, 150, 290, 340, 340, "#FFFFFF", "#DCEAF6", tam=1.2, periodo=4, alfa=0.3)],
                 vivos=[vivo("COLUNA", "MEIO", 250, 330, a=60, b=10, cor="#FFFFFF", n=4, alfa=0.15, seed=5, periodo=5),
                        vivo("CHAMA", "FUNDO", 130, 160, a=14, b=22, cor="#7FD8FF", cor2="#E8FAFF", n=1, alfa=0.8, seed=2)]),
}
