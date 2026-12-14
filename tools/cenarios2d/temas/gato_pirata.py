"""Tema GATO PIRATA: porto pirata e docas.  Trabalho = convés do navio com leme, canhoes e mastro; Lazer = docas ao por do sol com barris e redes;
Casa = cabine do capitao com janela traseira e mapa; Comer = taverna do porto com lustre de roda e barris."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, book_rows, rock
from props_cenas_gato_uni import *
from mundo import YH
NOME = "Gato Pirata"
PAL = dict(pedra="#6a5a4a", pedra_claro="#9a8a70", piso="#7a5430", madeira="#6a4428", metal="#8a8a94", ouro="#e8c050",
           luz="#ffd890", luz2="#ff9a50", tecido="#a82a2a", neblina="#4a3a30", folha="#3a8a4a")


def _ceu(c, seed=3, barcos=True):
    ceus.degrade(c, [(0, "#3a5a98"), (150, "#c07a6a"), (260, "#f0a860"), (330, "#f8c878"), (448, "#2a5a7a")])
    ceus.nuvens(c, [(100, 80, 80, 14, "#e8a080"), (360, 130, 100, 16, "#f0b080"), (460, 60, 50, 10, "#e8a080")], seed=seed)
    c.L.glow(256, 300, 160, hx("#ffd890"), 0.5, ry=60)
    c.L.fill(ell(256, 300, 34, 34) & (pix.YY <= 330), hx("#fff0b0"))
    agua(c, 330, 448, "#d88a60", "#1a4a6a", "#ffe8b0", seed=seed)
    if barcos:
        barcos_silh(c, 336, "#2a1a20", (120, 400), 0.9)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (60, 1210):
        c.L.paint(rect(x - 16, 0, x + 16, 470), hx("#1a0e08"), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    for x in (300, 700, 1000):
        c.L.fill(line([(x - 60, 0), (x - 20, 40 + (x % 30)), (x + 30, 6), (x + 70, 36)], 2), (30, 20, 14))
    for _ in range(20):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(3, 7), hx("#ffcf90"), rng.uniform(.08, .2))


def _tabuas_navio(c, base="#8a5a30", seed=4):
    chaos.tabuas(c, base, seed=seed, tile=240)


# ---------------------------------------------------------------------------------------------- TRABALHO (convés)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    barcos_silh(c, 300, "#3a2a30", (90, 560), 1.6)
    ceus.silhueta(c, 280, 30, 34, "#5a4a5a", "#3a2a3a", haze=0.4, haze_cor="#f0a860", seed=12)
    for x in (60, 710):   # cordame
        c.L.fill(line([(x, 0), (x + (60 if x < 300 else -60), 300)], 1), (50, 34, 24))
    c.L.paint(rect(0, 306, 768, 316), hx("#6a4428"), ld=(0, -1), tones=3)
    for x in range(8, 768, 22): c.L.paint(rect(x, 316, x + 4, 345), hx("#4a2e18"), ld=(-1, 0), tones=3)
def t_chao(c): _tabuas_navio(c)
def t_meio(c):
    luz_sol(c, 256, 40, "#ffb870", 0.5)
    mastro(c, 230, 20, GY + 6, 16, "#5a3a20", "#b8a888", 150, 170, True)
    leme(c, 760, GY + 4, 36)
    canhao(c, 560, GY + 4, 1); canhao(c, 940, GY + 4, -1)
    ty = mesa(c, 400, GY + 4, w=120, h=26, tampo="#6a4428", perna="#3a2410")
    mapa_parede(c, 400, ty - 12, 60, 30); jarra(c, 440, ty, 14, "#3a8a4a")
    barril(c, 90, GY + 4, 30, 40, "#5a3a20"); barril(c, 124, GY + 4, 26, 34, "#6a4428")
    bau(c, 880, GY + 4, 44, 28, "#5a3a20", "#e8c050", ouro=True, aberto=True)
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (docas)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    agua(c, 300, 345, "#d88a60", "#2a5a7a", "#ffe8b0", seed=3)
    barcos_silh(c, 304, "#2a1a20", (160, 520), 1.9)
    telhados_curvos(c, 300, "#3a2a30", seed=3, n=4, x0=480, x1=768, esc=0.9, janelas="#ffcf70")
    c.L.paint(poly([(40, 300), (120, 300), (100, 250), (60, 250)]), hx("#3a2a30"), ld=(-1, 0), tones=3)
    for x in (120, 560, 700): c.L.fill(line([(x, 304), (x, 250)], 2), (40, 30, 24)); c.L.fill(poly([(x, 250), (x + 22, 256), (x, 262)]), hx("#c02a2a"))
def l_chao(c): cais(c, 340, 0, 1024, "#8a5a30", True, 108)
def l_meio(c):
    barril(c, 100, GY + 4, 32, 44, "#5a3a20"); barril(c, 140, GY + 4, 28, 38, "#6a4428"); barril(c, 120, GY - 42, 26, 34, "#6a4428")
    bau(c, 280, GY + 4, 46, 28, "#5a3a20", "#e8c050")
    poste(c, 480, GY + 2, 140, "#3a2a20", "#ffcf80", 0.55, 70)
    luz_sol(c, 256, 40, "#ffb870", 0.5)
    mastro(c, 900, 120, GY + 6, 10, "#5a3a20", None, 0, 0, False)
    c.L.paint(poly([(905, 126), (960, 136), (905, 160)]), hx("#1a1a22"), ld=(-0.5, -0.5), tones=3)
    fogueira(c, 700, GY + 6, 30, "#ffa040", 0.55, 44)
    cesta(c, 340, GY + 6, 34, 22, "#b08848")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (cabine)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#5a3a20", larg=24, seed=3, horizontal=True)
    janela_quadro(c, 260, 70, 560, 240, ceu=None, moldura="#3a2410", cruz=True)
    c.L.cut(rect(264, 74, 556, 236))
    c.L.fill(rect(262, 150, 558, 154), hx("#3a2410")); c.L.cut(rect(264, 76, 275, 236))
    c.L.shaft([(260, 70), (560, 70), (700, 345), (140, 345)], hx("#ffd890"), 0.15)
    mapa_parede(c, 120, 90, 100, 70); mapa_parede(c, 660, 110, 70, 50, "#d8c498")
    for x in (30, 740): arq.pilastra(c, x, 0, 345, 14, cor="#3a2410")
    arq.viga_teto(c, h=16, cor="#2a1808", passo=96, larg=10); arq.rodape(c, 322, 345, "#3a2410")
    lustre(c, 420, 60, 24, "#6a5a3a", "#ffd070", 4, 30, "CHAMA", 0.3)
def c_chao(c): chaos.tabuas(c, "#7a5030", seed=5, tile=260); chaos.tapete(c, y0=352, y1=430, x0=200, x1=820, cor="#7a1a1a", borda="#e8c050", faixa="#b04a3a", losango=None, franjas="#e8c050")
def c_meio(c):
    cama(c, 200, GY + 4, 160, estrutura="#5a3a20", colcha="#a82a2a", travesseiro="#e8e0d0", altura=30)
    bau(c, 600, GY + 4, 60, 34, "#5a3a20", "#e8c050", ouro=True, aberto=True)
    esfera_armilar(c, 760, GY + 4, 22, "#e8c050", "#58d8ff")
    ty = mesa(c, 880, GY + 4, w=110, h=30, tampo="#6a4428", perna="#3a2410")
    pergaminho(c, 860, ty, 24); calice(c, 900, ty, "#c8a850", "#8a1e3a")
    barril(c, 70, GY + 4, 26, 34, "#5a3a20")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (taverna)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#4a2e18", larg=20, seed=6)
    for x in (30, 250, 510, 740): arq.pilastra(c, x, 0, 345, 16, cor="#2a1808")
    arq.viga_teto(c, h=18, cor="#2a1808", passo=128, larg=12)
    for x in (110, 400, 640): c.L.paint(ell(x, 160, 44, 44), hx("#5a3a20"), ld=(-0.5, -0.8), tones=4); c.L.fill(ell(x, 160, 36, 36), hx("#2a1808")); c.L.fill(ell(x, 160, 30, 30) & ~ell(x, 160, 26, 26), hx("#7a5030"))
    mapa_parede(c, 520, 70, 90, 56)
    for x in (110, 400, 640): c.L.cut(ell(x, 160, 34, 34)); c.L.fill(ell(x, 160, 34, 34), hx("#3a7aa8")); c.L.glow(x, 160, 40, hx("#ffd890"), 0.2)
    estandarte(c, 40, 20, 24, 100, "#1a1a22", "#e8e0c0", "estrela")
    arq.rodape(c, 322, 345, "#2a1808")
    lustre(c, 420, 90, 30, "#4a3a2a", "#ffd070", 6, 50, "CHAMA", 0.35)
def m_chao(c): chaos.tabuas(c, "#6a4428", seed=7, tile=200)
def m_meio(c):
    balcao(c, 190, GY + 4, 280, 60, "#4a2e18", "#6a4428", "#e8c050")
    for x in (110, 160, 240): calice(c, x, GY - 58, "#c8a850", "#8a1e3a")
    barril(c, 330, GY + 4, 34, 46, "#5a3a20")
    for x in (640, 860):
        ty = mesa(c, x, GY + 4, w=130, h=30, tampo="#6a4428", perna="#3a2410")
        calice(c, x - 30, ty, "#c8a850", "#8a1e3a"); jarra(c, x + 6, ty, 14, "#8a5a30"); assado(c, x + 36, ty, 22, "#a85a2a")
        barril(c, x - 80, GY + 4, 24, 28, "#5a3a20")
    mastro(c, 990, 30, GY + 6, 12, "#4a2e18", None, 0, 0, False)
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_POR = ("#3A5A98", "#2A5A7A")
def _ondas(): return emissor("BRILHO", 22, 0, 300, 1024, 400, "#FFE8B0", tam=1.5, periodo=4)
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_POR, luz=("#FFD890", "#2A1A20"),
                    emissores=[_ondas()], vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.5, b=120, cor="#2A1A20", n=5, seed=3), vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#F0B080", n=3, alfa=0.7, seed=2, periodo=40)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_POR, luz=("#FFB870", "#2A1A20"),
                 emissores=[_ondas(), emissor("FAISCA", 6, 650, 330, 750, 392, "#FFA040", tam=1.2, periodo=3)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.5, b=120, cor="#2A1A20", n=6, seed=4), vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#F0B080", n=3, alfa=0.7, seed=2, periodo=40)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_POR, luz=("#FFD890", "#2A1A20"),
                emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFE8B0", tam=1.3, periodo=6)], vivos=[vivo("FEIXE", "FUNDO", 300, 70, a=240, b=280, cor="#FFD890", n=1, alfa=0.14, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_POR, luz=("#FFB060", "#2A1A20"),
                 emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFCF80", tam=1.3, periodo=6)], vivos=[vivo("COLUNA", "MEIO", 640, 330, a=50, b=12, cor="#E8E0D0", n=4, alfa=0.15, seed=3, periodo=5)]),
}
