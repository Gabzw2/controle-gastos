"""Tema REI SLIME: castelo real vermelho e ouro.  Trabalho = sala do trono com tapete e estandartes; Lazer = jardim real com sebes, fonte e castelo ao fundo;
Casa = quarto real com dossel e cortinas; Comer = salao de banquete com lareira e mesa farta."""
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

NOME = "Rei Slime"
PAL = dict(pedra="#7a5a5a", pedra_claro="#b89a8a", piso="#8a6a5a", madeira="#5a3020", metal="#e8b83a", ouro="#e8b83a",
           luz="#ffe0a0", luz2="#ffa850", tecido="#a02a3a", neblina="#3a1a20", folha="#3a8a3a")
OURO = "#e8b83a"; VERM = "#a02a3a"


def _ceu_real(c, tipo="dia", seed=3):
    if tipo == "dia":
        ceus.degrade(c, [(0, "#4a90e0"), (170, "#8cc4f0"), (320, "#f0e8c8"), (448, "#f8e0a8")])
        ceus.nuvens(c, [(100, 70, 70, 20, "#ffffff"), (330, 110, 90, 24, "#fff8f0")], seed=seed)
        ceus.silhueta(c, 340, 50, 36, "#7a9ab8", "#6a8aa8", haze=0.5, haze_cor="#f0e8d0", seed=91)
        ceus.torres(c, [(150, 24, 110, "ponta"), (200, 36, 80, "cupula"), (270, 22, 140, "ponta"), (330, 30, 90, "ameia")], 372, "#9a8aa0", "#a02a3a", janelas="#ffe0a0")
    else:
        ceus.degrade(c, [(0, "#2a1038"), (150, "#5a2048"), (300, "#c86858"), (448, "#f0b068")])
        ceus.astro(c, 380, 250, 30, "#ffe0a0", brilho=0.7, seed=2)
        ceus.silhueta(c, 350, 50, 36, "#6a3a4a", "#5a2a3a", haze=0.5, haze_cor="#f0b078", seed=92)
        ceus.torres(c, [(120, 26, 120, "ponta"), (180, 40, 84, "cupula"), (250, 24, 150, "ponta"), (320, 32, 100, "ameia")], 374, "#4a2a3a", "#a02a3a", janelas="#ffe0a0")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (50, 1230):
        c.L.paint(poly([(x - 40, 0), (x + 40, 0), (x + 34, 300), (x + 20, 460), (x - 20, 460), (x - 34, 300)]), hx("#6a1a28"), ld=(0.6, -0.3), tones=4)
        c.L.paint(rect(x - 44, 0, x + 44, 18), hx(OURO), ld=(0, -1), tones=3)
        c.L.fill(line([(x, 20), (x, 300)], 2), hx(OURO))
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#ffe0a0"), rng.uniform(0.1, 0.26))


# ------------------------------------------------------------------------------------------------ TRABALHO: sala do trono
def t_longe(c):
    _ceu_real(c, "dia", 3)


def t_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#8a6a5a", bloco=16, seed=3, escurece_topo=0.5)
    for x in (50, 230, 520, 700):
        arq.pilar(c, x, 0, 345, 28, cor="#c8a89a", ornato=OURO)
    arq.janela(c, 330, 40, 220, 100, "gotica", cor=OURO, vidro=None)
    for x in (120, 600):
        estandarte(c, x, 30, 34, 140, VERM, OURO, "sol")
    for x in (150, 570):
        lustre(c, x, 90, 28, OURO, "#ffd070", 4, 90, "CHAMA")
    friso(c, 8, 16, "#5a3020", OURO, 22, "quadrado")
    quadro_arte(c, 440, 60, 56, 70, "retrato", OURO, ("#6a1a28", "#e8c8a0", "#2a1a10"), seed=3)
    quadro_arte(c, 270, 90, 50, 62, "retrato", OURO, ("#1e3a78", "#e8c8a0", "#2a1a10"), seed=4)
    quadro_arte(c, 570, 100, 40, 50, "paisagem", OURO, ("#8ac8e8", "#e8f4ff", "#3a8a3a"), seed=5)
    arq.tocha_parede(c, 90, 200, "#ffb050", 0.5, 38, ouro=OURO); arq.tocha_parede(c, 660, 200, "#ffb050", 0.5, 38, ouro=OURO)
    prateleira(c, 280, 262, 100, (OURO, "#4ad8e8", "#e84a5a"), "#5a3020", seed=3, tipo="frascos")
    luz_janela(c, 380, 140, "#ffe8b0", 170, 0.45)
    sombra_parede(c, 0, 345, 0.3, (30, 10, 10))
    arq.rodape(c, 322, 345, "#c8a89a")


def t_chao(c):
    chaos.lajes(c, "#b89a8a", tile=100, seed=4, haze=("#3a1a20", 0.45, 60))
    tapete_borda_tema(c, 336, 440, 30, 994, "#a02a3a", OURO, "coroas", OURO, 56, seed=3, franja="#f0e0a0")
    desgaste_piso(c, "#2a0a10", 60, 350, 440, seed=4, rachaduras=2)
    moedas_soltas(c, 330, 560, 420, 5, seed=2)


def t_meio(c):
    L = c.L
    trono_rei(c, 140, GY + 2, 160, 70, VERM, OURO)
    candelabro(c, 40, GY, 70, 3, OURO)
    candelabro(c, 250, GY, 70, 3, OURO)
    armadura(c, 700, GY, 90, "#a8a8b8", OURO)
    armadura(c, 800, GY, 90, "#a8a8b8", OURO)
    pedestal(c, 920, GY, 44, 28, cor="#c8a89a"); coroa(c, 920, GY - 48, 30, OURO, "#4ad8e8")
    banco(c, 590, GY + 2, 60, "#5a3020")
    bau(c, 990, GY + 2, 40, 26, cor="#5a3020", metal=OURO, ouro=True)
    caneca(c, 600, GY - 20, OURO); papeis(c, 560, GY - 2, 2, "#f0e4c0", 2)
    vaso_planta(c, 450, GY + 2, 32, "#c8a89a", "#58a8d8", "flor", 3)
    livro_solto(c, 330, GY + 6, "#a02a3a"); moedas_soltas(c, 880, 960, GY + 6, 4, seed=5)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: jardim real
def l_longe(c):
    _ceu_real(c, "dia", 5)


def l_fundo(c):
    L = c.L
    # castelo ao fundo
    L.paint(rect(250, 160, 520, 310), hx("#c8b0a0"), ld=(-0.4, -1), tones=4, grain=0.2, seed=3)
    for x, h, w in ((230, 230, 56), (540, 210, 50), (385, 250, 60)):
        L.paint(rect(x - w / 2, 310 - h, x + w / 2, 310), hx("#b89a8a"), ld=(-0.6, -0.5), tones=4, grain=0.2, seed=int(x))
        L.paint(poly([(x - w / 2 - 6, 310 - h), (x, 310 - h - 44), (x + w / 2 + 6, 310 - h)]), hx(VERM), ld=(-0.5, -1), tones=4)
        for k in range(2):
            L.paint(rect(x - 6, 310 - h + 30 + k * 50, x + 6, 310 - h + 54 + k * 50), hx("#ffe0a0"), ld=(0, -1), tones=2)
    arq.arco(c, 385, 310, 70, 90, cor=OURO, interior="#3a1a20", espessura=8)
    for x in range(250, 520, 24):
        L.paint(rect(x, 148, x + 12, 164), hx("#c8b0a0"), ld=(-0.4, -1), tones=3)
    # sebes
    for x0, x1 in ((0, 220), (560, 768)):
        L.paint(rect(x0, 258, x1, 310), hx("#2a6a34"), ld=(-0.3, -1), tones=4, grain=0.5, seed=int(x0) + 1)
    ceus.arvores_silh(c, 300, "#3a7a3a", n=8, h=(40, 80), larg=(20, 30), seed=8, topo="#4a9a4a")
    bandeirola(c, 0, 768, 150, 20, (OURO, VERM, "#ffffff", "#4ad8e8"), 20)
    for x in (30, 150, 620, 730):
        moita(c, x, 346, 60, 36, "#2a7a34", "#4aa048", "#ff8ac8", x)
    luz_janela(c, 385, 180, "#ffe0a0", 160, 0.3)


def l_chao(c):
    chaos.terreno(c, "#5ab04a", "#3a8a3a", "grama", seed=7, amp=10, rim="#b0e070", bias=0.1)
    chaos.pedras_caminho(c, 408, 40, 984, 70, "#d8c8b0", seed=3)
    for _ in range(50):
        x = c.rng.uniform(0, 1024); y = c.rng.uniform(350, 444)
        c.L.fill(rect(x, y, x + 1, y + 4), hx("#a8e070" if _ % 2 else "#2a6a2a"))
    for x, y, col in ((70, 410, "#ff8ac8"), (330, 436, "#ffe04a"), (600, 424, "#ffffff"), (900, 438, "#ff8ac8")):
        c.L.fill(ell(x, y, 2, 2), hx(col)); c.L.fill(rect(x, y + 2, x, y + 5), hx("#2a6a2a"))


def l_meio(c):
    L = c.L
    sol_fonte(c)
    fonte_agua(c, 160, GY, 44, "#c8b0a0", "#7fd0ff")
    for x in (40, 290):
        L.paint(rect(x - 20, GY - 66, x + 20, GY + 2), hx("#2a6a34"), ld=(-0.4, -1), tones=4, grain=0.5, seed=int(x))
        L.fill(ell(x - 8, GY - 40, 2, 2), hx("#ff8ac8")); L.fill(ell(x + 8, GY - 20, 2, 2), hx("#ffe04a"))
    for x, f in ((740, 1), (940, -1)):
        pedestal(c, x, GY, 36, 30, cor="#c8b0a0")
        L.paint(poly([(x - 10, GY - 36), (x + 10, GY - 36), (x + 8, GY - 84), (x, GY - 100), (x - 8, GY - 84)]), hx("#e8dcd0"), ld=(-0.6 * f, -0.8), tones=4)
        coroa(c, x, GY - 96, 16, OURO, "#e84a5a")
    banco(c, 840, GY + 2, 80, "#e8dcd0")
    moita(c, 520, GY, 40, 24, "#2a7a34", "#4aa048", flores="#ff8ac8", seed=3)
    lanterna_pedra(c, 640, GY, 56, "#c8b0a0", "#ffd070", 0.4)
    borboleta(c, 430, GY - 90, "#ff9ad0"); borboleta(c, 600, GY - 110, "#ffe04a")
    vaso_planta(c, 990, GY + 4, 34, "#c8b0a0", "#ff8ac8", "flor", 3)
    moedas_soltas(c, 440, 560, GY + 8, 3, seed=4)
    pix.outline(L, 0.3)


def l_frente(c):
    rng = np.random.default_rng(6)
    folhagem_frente(c, rng, "#16401e")
    for x in (50, 1230):
        c.L.paint(poly([(x - 36, 0), (x + 36, 0), (x + 30, 300), (x + 20, 460), (x - 20, 460), (x - 30, 300)]), hx("#5a4a3a"), ld=(0.6, -0.3), tones=4, grain=0.3, seed=int(x))
    for _ in range(22):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#ffeab0"), rng.uniform(0.1, 0.24))


# ------------------------------------------------------------------------------------------------ CASA: quarto real
def c_longe(c):
    _ceu_real(c, "noite", 7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#7a2a3a", "#4a1a24", seed=3, ruido=0.2, listras=22)
    arq.janela(c, 320, 50, 230, 120, "arco", cor=OURO, vidro=None)
    for x in (250, 460):
        L.paint(poly([(x, 24), (x + 72, 24), (x + 64, 250), (x + 8, 250)]), hx("#c8a040"), ld=(-0.4, -0.6), tones=4, grain=0.2, seed=x)
        for k in range(1, 6):
            L.shade_add(line([(x + k * 12, 24), (x + k * 10 + 2, 250)], 1), (70, 40, 0), 0.3)
    for x in (60, 690):
        estandarte(c, x, 30, 30, 120, "#4a1a24", OURO, "estrela")
    lustre(c, 384, 40, 24, OURO, "#ffd070", 4, 40, "CHAMA")
    friso(c, 8, 16, "#4a1a24", OURO, 22, "onda")
    quadro_arte(c, 80, 120, 50, 64, "retrato", OURO, ("#4a1a24", "#e8c8a0", "#2a1a10"), seed=3)
    quadro_arte(c, 640, 130, 46, 58, "retrato", OURO, ("#1e3a78", "#e8c8a0", "#2a1a10"), seed=4)
    arq.tocha_parede(c, 190, 190, "#ffb050", 0.45, 36, ouro=OURO); arq.tocha_parede(c, 570, 190, "#ffb050", 0.45, 36, ouro=OURO)
    prateleira(c, 620, 262, 100, (OURO, "#4ad8e8", "#e84a5a"), "#5a3020", seed=3, tipo="frascos")
    luz_janela(c, 385, 150, "#ffd8a0", 150, 0.3)
    sombra_parede(c, 0, 345, 0.3, (20, 6, 10))
    arq.rodape(c, 322, 345, OURO)


def c_chao(c):
    chaos.tabuas(c, "#6a4228", seed=5, tile=300)
    tapete_borda_tema(c, 346, 438, 240, 800, "#5a2a8a", OURO, "estrelas", OURO, 46, seed=4, franja="#f0e0a0")
    desgaste_piso(c, "#1a0a08", 50, 350, 440, seed=5, rachaduras=2)


def c_meio(c):
    L = c.L
    cama(c, 180, GY + 4, 190, estrutura=OURO, colcha="#a02a3a", travesseiro="#fff4e0", altura=52, dossel=True)
    bau(c, 440, GY + 2, 50, 32, cor="#5a3020", metal=OURO)
    pedestal(c, 640, GY, 40, 26, cor="#c8a89a"); coroa(c, 640, GY - 44, 28, OURO, "#4ad8e8")
    candelabro(c, 780, GY, 66, 3, OURO)
    cadeira(c, 870, GY + 2, -1, "#5a3020", 64)
    armadura(c, 960, GY, 84, "#a8a8b8", OURO)
    abajur(c, 340, GY - 2, 30, "#ffd890", "#5a3020", 0.4)
    vaso_planta(c, 540, GY + 2, 30, "#c8a89a", "#58a8d8", "flor", 3)
    caneca(c, 740, GY - 2, OURO); livro_solto(c, 560, GY + 6, "#1e3a78")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: banquete
def m_longe(c):
    _ceu_real(c, "noite", 9)


def m_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#7a5a50", bloco=15, seed=6, escurece_topo=0.5)
    lareira(c, 120, 345, w=190, h=170, cor_luz="#ff9040", pedra="#9a8070", tipo="BRASA")
    for x in (330, 480, 620):
        arq.tocha_parede(c, x, 200, "#ffb050", 0.55, 40, ouro=OURO)
    for x in (400, 560):
        estandarte(c, x, 30, 34, 130, VERM, OURO, "sol")
    lustre(c, 700, 80, 24, OURO, "#ffd070", 4, 80, "CHAMA")
    arq.viga_teto(c, h=18, cor="#4a2a1a", passo=96, larg=10)
    quadro_arte(c, 250, 70, 46, 56, "retrato", OURO, ("#4a1a24", "#e8c8a0", "#2a1a10"), seed=3)
    quadro_arte(c, 690, 90, 46, 56, "retrato", OURO, ("#1e3a78", "#e8c8a0", "#2a1a10"), seed=4)
    prateleira(c, 300, 262, 110, (OURO, "#e84a5a", "#4ad8e8"), "#5a3020", seed=3, tipo="frascos")
    prateleira(c, 520, 262, 110, ("#e8d8b0", OURO), "#5a3020", seed=4, tipo="caixas")
    friso(c, 22, 28, "#4a2a1a", OURO, 22, "dente")
    luz_janela(c, 560, 150, "#ffd8a0", 150, 0.3)
    sombra_parede(c, 0, 345, 0.3, (20, 6, 10))
    arq.rodape(c, 322, 345, "#5a3020")


def m_chao(c):
    chaos.lajes(c, "#a08070", tile=96, seed=9, haze=("#3a1a20", 0.4, 60))
    tapete_borda_tema(c, 346, 438, 30, 994, "#2a5a3a", OURO, "coroas", OURO, 54, seed=5, franja="#f0e0a0")
    desgaste_piso(c, "#1a0a08", 60, 350, 440, seed=7, rachaduras=2, manchas="#a02a3a")


def m_meio(c):
    L = c.L
    ty = mesa(c, 780, GY + 4, w=340, h=44, tampo="#5a3020", perna="#3a1a10", toalha="#f4ecd8")
    for x in (660, 720, 790, 860, 910):
        prato(c, x, ty + 1, 18, "#e8a050", "#f4ecd8")
    for x in (690, 750, 830, 890):
        calice(c, x, ty + 1, OURO, "#a02a3a")
    assado(c, 790, ty + 1, 40)
    fruta(c, 740, ty + 3, 4, "#d03a3a", "#3a8a3a"); fruta(c, 850, ty + 3, 4, "#e8a030", "#3a8a3a")
    candelabro(c, 650, ty + 4, 38, 3, OURO); candelabro(c, 930, ty + 4, 38, 3, OURO)
    for x in (680, 870):
        cadeira(c, x, GY + 14, 1 if x < 760 else -1, "#5a3020", 58)
    barril(c, 300, GY + 2, 34, 44, "#5a3020"); barril(c, 340, GY + 2, 30, 40, "#5a3020")
    jarra(c, 270, GY - 4, 18, "#8a5a3a")
    vaso_planta(c, 460, GY + 2, 30, "#c8a89a", "#58a8d8", "flor", 3)
    caixa_suprimentos(c, 990, GY + 4, 30, 22, "#5a3020", OURO, 3)
    moedas_soltas(c, 600, 640, GY + 8, 3, seed=6)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_D = ("#4A90E0", "#F8E0A8")
_N = ("#2A1038", "#F0B068")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_D, luz=("#FFE0A0", "#2A1018"),
                    emissores=[emissor("BRILHO", 28, 0, 60, 1024, 370, "#FFE0A0", tam=1.4, periodo=6),
                               emissor("FAISCA", 10, 20, 280, 280, 340, "#FFC060", "#FF8030", tam=1.0, periodo=3.4)],
                    vivos=[vivo("FEIXE", "FUNDO", 330, 40, a=100, b=300, cor="#FFE8B0", n=1, alfa=0.28, seed=3),
                           vivo("COLUNA", "MEIO", 140, 300, a=40, b=10, cor="#FFE0A0", n=4, alfa=0.14, seed=4, periodo=5)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_D, luz=("#FFF0C0", "#1A3A20"),
                 emissores=[emissor("FOLHA", 12, 0, 0, 1024, 200, "#4AA048", "#A8E070", tam=2.0, periodo=10),
                            emissor("BRILHO", 34, 0, 80, 1024, 380, "#FFF0A0", tam=1.5, periodo=6)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 50, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=5, periodo=40),
                        vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=100, cor="#2A3A4A", n=4, alfa=1.0, seed=6),
                        vivo("CRISTAL", "MEIO", 130, 280, a=60, b=60, cor="#CFF4FF", n=8, alfa=0.9, seed=7)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_N, luz=("#FFC080", "#2A1018"),
                emissores=[emissor("BRILHO", 24, 0, 60, 1024, 370, "#FFE0A0", tam=1.3, periodo=6),
                           emissor("FAISCA", 8, 740, 280, 820, 340, "#FFC060", "#FF8030", tam=1.0, periodo=3.4)],
                vivos=[vivo("ESTRELAS", "FUNDO", 320, 60, a=120, b=160, cor="#FFFFFF", n=10, alfa=0.9, seed=8),
                       vivo("FEIXE", "FUNDO", 320, 50, a=100, b=290, cor="#FFD890", n=1, alfa=0.2, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_N, luz=("#FFB060", "#2A1018"),
                 emissores=[emissor("FAISCA", 14, 60, 270, 190, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("VAPOR", 6, 740, 290, 820, 330, "#FFFFFF", "#F0E8D8", tam=1.1, periodo=4, alfa=0.3)],
                 vivos=[vivo("CHAMA", "FUNDO", 118, 250, a=50, b=60, cor="#FF9040", cor2="#FFE090", n=2, alfa=0.9, seed=4),
                        vivo("COLUNA", "MEIO", 790, 330, a=60, b=10, cor="#FFFFFF", n=4, alfa=0.15, seed=5, periodo=5)]),
}
