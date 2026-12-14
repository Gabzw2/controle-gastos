"""Tema SLIME DE METAL: oficina e laboratorio de engrenagens.  Trabalho = oficina de engrenagens com prensa, bigorna e bancada; Lazer = ferro-velho ao ar livre com guindaste e
montanhas de sucata; Casa = garagem-dormitorio com estacao de recarga e canos; Comer = cantina de oleo com balcao e tonéis."""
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

NOME = "Slime de Metal"
PAL = dict(pedra="#5a6272", pedra_claro="#8a94a8", piso="#4a5060", madeira="#6a4a30", metal="#9aa4b4", ouro="#d8a040",
           luz="#ffb060", luz2="#ff8a3a", tecido="#8a3a2a", neblina="#2a2e3a", folha="#8a94a8")
LAR = "#ff8a3a"; LATAO = "#d8a040"


def _ceu_industrial(c, tipo="dia", seed=3):
    if tipo == "dia":
        ceus.degrade(c, [(0, "#5a6a80"), (160, "#8a98a8"), (300, "#d0b890"), (448, "#e8c888")])
    else:
        ceus.degrade(c, [(0, "#1a2030"), (170, "#3a4258"), (310, "#7a5a50"), (448, "#c8884a")])
    ceus.nuvens(c, [(100, 80, 80, 22, "#8a8a94"), (340, 120, 100, 26, "#7a7a86"), (470, 60, 40, 14, "#8a8a94")], seed=seed)
    ceus.silhueta(c, 340, 50, 36, "#4a505e", "#3a404e", haze=0.5, haze_cor="#d8b890", seed=101)
    ceus.torres(c, [(150, 20, 130, "plana"), (190, 30, 90, "plana"), (260, 22, 150, "plana"), (330, 28, 100, "plana"), (400, 18, 120, "plana")], 372, "#3a404e", None, janelas="#ffb060")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1240):
        c.L.paint(rect(x - 30, 0, x + 30, 460), hx("#22262e"), ld=(0.6, -0.3), tones=4)
        for yy in range(30, 440, 70):
            c.L.fill(rect(x - 30, yy, x + 30, yy + 4), hx("#3a404e"))
    for k in range(5):
        x = rng.uniform(150, 1130)
        engrenagem(c, x, rng.uniform(-10, 20), rng.uniform(26, 44), "#2a2e36", 10, 0.3, rng.uniform(0, 3))
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx(LAR), rng.uniform(0.08, 0.2))


# ------------------------------------------------------------------------------------------------ TRABALHO: oficina de engrenagens
def t_longe(c):
    _ceu_industrial(c, "dia", 3)


def t_fundo(c):
    L = c.L
    parede_painel(c, 0, 345, "#586070", "#4a5262", 96, 3, "#9aa4b4", LATAO)
    engrenagem(c, 120, 120, 70, "#b08830", 14, 0.3)
    engrenagem(c, 230, 190, 40, "#8a94a8", 10, 0.3, 0.3)
    engrenagem(c, 560, 110, 56, "#8a94a8", 12, 0.3)
    engrenagem(c, 640, 190, 38, "#b08830", 9, 0.3, 0.5)
    canos(c, [(380, 0), (380, 120), (440, 120), (440, 240)], 12, "#7a6a5a")
    canos(c, [(0, 250), (90, 250), (90, 300)], 10, "#7a6a5a")
    L.paint(rect(300, 40, 380, 100), hx("#2a2e36"), ld=(0, -1), tones=2)     # chamine de ventilacao
    for k in range(6):
        L.fill(line([(304, 48 + k * 9), (376, 48 + k * 9)], 2), hx("#4a505e"))
    canos(c, [(768, 60), (680, 60), (680, 140)], 9, "#c0392a", "#e86a5a")
    canos(c, [(0, 200), (60, 200), (60, 230)], 7, "#3a88c8", "#7ac0f0")
    bins_pecas(c, 20, 70, 140, 150, 5, 3, ("#d8a040", "#58b8e0", "#e8603a", "#58c878"), seed=2)
    tela_dados(c, 440, 130, 70, 46, "#58ff9a", 2); tela_dados(c, 520, 150, 52, 36, "#58d8ff", 3)
    neon_tira(c, 20, 332, 748, 332, LAR, 0.2, 4, 2)
    faixa_perigo(c, 0, 768, 336, 344, "#f0c040", "#22262e", 12)
    pegboard(c, 670, 200, 750, 280, "#5a6272", ("chave", "martelo", "serra"), seed=3)
    relogio_parede(c, 330, 280, 12, "#e8e0c8", "#4a505e")
    lampada_industrial(c, 200, 70, 50, "#ffd890", 0.45); lampada_industrial(c, 480, 52, 34, "#ffd890", 0.45)
    luz_janela(c, 380, 120, "#ffd8a0", 160, 0.3)
    sombra_parede(c, 0, 345, 0.3, (10, 12, 18))
    arq.rodape(c, 322, 345, "#2a2e3a")
    arq.viga_teto(c, h=16, cor="#2a2e3a", passo=96, larg=10)


def t_chao(c):
    chaos.lajes(c, "#4a5262", tile=96, seed=4, haze=("#2a2e3a", 0.4, 60))
    tapete_borda_tema(c, 346, 438, 300, 740, "#3a3e48", LATAO, "engrenagens", LATAO, 44, seed=3, franja="#9aa4b4")
    desgaste_piso(c, "#14161c", 80, 350, 440, seed=4, rachaduras=3, manchas="#c8a040")
    faixa_perigo(c, 60, 260, 430, 440, "#f0c040", "#22262e", 12); faixa_perigo(c, 770, 960, 430, 440, "#f0c040", "#22262e", 12)


def t_meio(c):
    L = c.L
    ty = bancada(c, 160, GY, 220, 50, "#9aa4b4", "#4a5262")
    engrenagem(c, 110, ty - 10, 12, "#d8a040", 8, 0.3); engrenagem(c, 150, ty - 8, 9, "#8a94a8", 7, 0.3)
    frasco(c, 200, ty, 16, "#ff8a3a", "tubo"); microscopio(c, 236, ty, 36, "#4a505e")
    bigorna(c, 330, GY, 44, "#4a505e")
    prensa(c, 700, GY, 96, 140, "#5a6272")
    forja(c, 880, GY, 90, 80, "#4a505e", LAR, True)
    barril(c, 570, GY + 2, 28, 38, "#6a4a30")
    sucata(c, 990, GY + 2, 60, 30, "#5a6272", "#8a5a3a", 3)
    caixa_ferramentas(c, 420, GY + 4, 46, 34, "#c0392a")
    caneca(c, 270, ty - 1, "#58b8e0"); papeis(c, 130, ty - 1, 2, seed=4)
    caixa_suprimentos(c, 610, GY + 4, 34, 26, "#3a88c8", "#f0c040", 2)
    vaso_planta(c, 40, GY + 4, 26, "#6a4a30", "#58c878", "cacto", 3)
    livro_solto(c, 480, GY + 6, "#d8a040")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: ferro-velho
def l_longe(c):
    _ceu_industrial(c, "dia", 5)


def l_fundo(c):
    L = c.L
    for x, w, h in ((100, 240, 130), (400, 280, 160), (680, 220, 110)):
        sucata(c, x, 312, w, h, "#4a505e", "#7a4a2a", seed=int(x))
    guindaste(c, 560, 312, 220, 120)
    for x in (230, 300):
        canos(c, [(x, 260), (x, 312)], 8, "#6a5a4a")
    bandeirola(c, 0, 768, 120, 24, ("#e8603a", "#f0c040", "#58b8e0", "#58c878"), 22, "#2a2e36")
    for x, col in ((40, "#c0392a"), (700, "#3a88c8")):
        L.paint(ell(x, 330, 24, 14), hx(col), ld=(-0.5, -0.8), tones=3)
    luz_janela(c, 560, 120, "#ffd8a0", 220, 0.3)
    lampada_industrial(c, 160, 190, 190, "#ffd890", 0.4)


def l_chao(c):
    chao_liso(c, "#7a6a58", "#3a322a", seed=7, amp=14, rim="#a8967a", ruido=0.3, pontos=("#c8b898", 140), linhas=("#5a4a3a", 40))
    for _ in range(14):      # trilhas de pneu e manchas de oleo
        x = c.rng.uniform(0, 1024); y = c.rng.uniform(360, 440)
        c.L.shade_add(ell(x, y, c.rng.uniform(16, 40), 3), hx("#14161c"), 0.45)
    for k in range(2):
        pts = [(40 + t * 22, 410 + k * 10 + np.sin(t / 5) * 3) for t in range(0, 44)]
        c.L.shade_add(line(pts, 2) & (pix.YY >= 340), hx("#2a2218"), 0.5)
    faixa_perigo(c, 400, 560, 436, 444, "#f0c040", "#22262e", 12)
    chaos.poca(c, 780, 420, 130, 8, cor="#2a3a4a", brilho="#7a8a9a", seed=2)


def l_meio(c):
    L = c.L
    sol_fonte(c, 620, -40, "#ffd8a0", 0.5)
    sucata(c, 120, GY + 4, 170, 90, "#5a6272", "#8a5a3a", seed=3)
    L.paint(ell(300, GY - 12, 13, 13) & ~ell(300, GY - 12, 5, 5), (30, 30, 34), ld=(-0.6, -0.8), tones=3)
    engrenagem(c, 330, GY - 18, 16, "#8a94a8", 9, 0.3)
    barril(c, 690, GY + 2, 30, 40, "#8a3a2a"); barril(c, 730, GY + 2, 30, 38, "#4a6a8a")
    sucata(c, 880, GY + 4, 150, 80, "#5a6272", "#8a5a3a", seed=8)
    braseiro(c, 580, GY, 34, LAR)
    rock(L, 470, GY + 8, 24, 11, "#6a6a74", 3)
    caixa_ferramentas(c, 400, GY + 6, 44, 32, "#c0392a")
    caixa_suprimentos(c, 650, GY + 4, 34, 26, "#3a88c8", "#f0c040", 3)
    barril(c, 990, GY + 4, 28, 36, "#f0c040")
    antena(c, 520, GY + 2, 80, "#8a94a8", "#58ff9a")
    c.ilumina(230, GY - 60, 60, "#ffd890", 0.3, "PULSO", prof=40, tremor=0.2, glow=0.5)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: garagem-dormitorio
def c_longe(c):
    _ceu_industrial(c, "noite", 7)


def c_fundo(c):
    L = c.L
    parede_painel(c, 0, 345, "#4a5268", "#3e465a", 128, 5, "#9aa4b4", LAR)
    arq.janela(c, 330, 80, 220, 100, "redonda", cor="#8a94a8", vidro=None)
    canos(c, [(0, 70), (250, 70), (250, 160), (520, 160)], 10, "#7a6a5a")
    canos(c, [(768, 110), (640, 110), (640, 300)], 10, "#7a6a5a")
    L.paint(rect(60, 80, 200, 220), hx("#2a2e36"), ld=(0, -1), tones=3)       # porta da garagem
    for k in range(9):
        L.fill(line([(62, 90 + k * 14), (198, 90 + k * 14)], 2), hx("#3e444e"))
    canos(c, [(768, 250), (700, 250), (700, 300)], 8, "#c0392a", "#e86a5a")
    neon_tira(c, 20, 40, 748, 40, "#58d8ff", 0.2, 4, 2)
    bins_pecas(c, 560, 200, 680, 270, 5, 3, ("#d8a040", "#58b8e0", "#e8603a", "#58c878"), seed=3)
    tela_dados(c, 230, 130, 70, 46, "#58d8ff", 4); tela_dados(c, 40, 250, 60, 40, "#58ff9a", 5)
    quadro_arte(c, 640, 70, 50, 38, "abstrato", "#3a404e", ("#2a2e36", "#ff8a3a", "#58d8ff"), seed=3)
    relogio_parede(c, 470, 90, 12, "#e8e0c8", "#4a505e")
    lampada_industrial(c, 120, 60, 40, "#ffd890", 0.4); lampada_industrial(c, 520, 60, 40, "#ffd890", 0.4)
    luz_janela(c, 385, 150, "#9ae8ff", 150, 0.3)
    sombra_parede(c, 0, 345, 0.3, (6, 8, 16))
    arq.rodape(c, 322, 345, "#2a2e3a")


def c_chao(c):
    chaos.lajes(c, "#464e60", tile=100, seed=6, haze=("#262a38", 0.4, 60))
    tapete_borda_tema(c, 384, 428, 330, 700, "#3a4a68", "#58d8ff", "engrenagens", "#58d8ff", 40, seed=3, franja="#9aa4b4")
    desgaste_piso(c, "#14161c", 60, 350, 440, seed=6, rachaduras=3, manchas="#58d8ff")
    faixa_perigo(c, 90, 240, 432, 442, "#f0c040", "#22262e", 12)


def c_meio(c):
    L = c.L
    # capsula de recarga
    tubo_vidro(c, 160, GY - 120, GY, 60, "#58d8ff", 0.8)
    L.paint(rect(120, GY - 126, 200, GY - 118), hx("#4a505e"), ld=(0, -1), tones=3)
    for k in range(3):
        L.fill(line([(100 + k * 8, GY - 130), (80 + k * 6, GY - 60)], 2), hx("#2a2e36"))
    cama(c, 400, GY + 4, 140, estrutura="#5a6272", colcha="#8a3a2a", travesseiro="#c8c8d0", altura=34, dossel=False)
    bau(c, 600, GY + 2, 44, 28, cor="#4a505e", metal=LATAO)
    engrenagem(c, 780, GY - 40, 30, "#d8a040", 10, 0.3)
    L.paint(rect(774, GY - 14, 786, GY + 2), hx("#5a6272"), ld=(-1, 0), tones=3)
    painel_controle(c, 900, GY + 2, 100, 74, "#4a5262", ("#ff8a3a", "#58ff9a"), LAR)
    caixa_ferramentas(c, 290, GY + 4, 44, 32, "#c0392a")
    abajur(c, 540, GY - 2, 28, "#ffb060", "#5a6272", 0.4)
    caneca(c, 330, GY - 36, "#ffb060"); livro_solto(c, 640, GY + 6, "#58b8e0")
    vaso_planta(c, 720, GY + 2, 26, "#6a4a30", "#58c878", "cacto", 3)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: cantina de oleo
def m_longe(c):
    _ceu_industrial(c, "noite", 9)


def m_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#5a5058", bloco=14, seed=6, escurece_topo=0.5)
    for x in (110, 400, 650):
        lustre(c, x, 90, 24, "#8a94a8", "#ffb060", 3, 90, "CHAMA")
    L.paint(rect(470, 150, 640, 156), hx("#4a3a2a"), ld=(0, -1), tones=3)
    for k in range(9):
        L.paint(rect(476 + k * 17, 118, 486 + k * 17, 150), hx(("#d8a040", "#ff8a3a", "#58b8e0", "#8a6a4a")[k % 4]), ld=(-0.8, -0.2), tones=3)
    canos(c, [(0, 60), (330, 60), (330, 0)], 10, "#7a6a5a")
    arq.tocha_parede(c, 90, 220, LAR, 0.5, 36, ouro=LATAO)
    arq.tocha_parede(c, 700, 220, LAR, 0.5, 36, ouro=LATAO)
    engrenagem(c, 250, 200, 46, "#8a7040", 12, 0.3); engrenagem(c, 320, 250, 28, "#6a6a78", 9, 0.3, 0.4)
    L.paint(rect(40, 60, 160, 110), hx("#2a1a10"), ld=(0, -1), tones=3)
    L.fill(rect(48, 68, 152, 102), hx("#ff8a3a")); L.glow(100, 85, 80, hx("#ff8a3a"), 0.4, ry=30)
    L.fill(poly([(100, 72), (112, 88), (100, 98), (88, 88)]), hx("#fff0b0"))
    canos(c, [(768, 200), (720, 200), (720, 320)], 8, "#3a88c8", "#7ac0f0")
    neon_tira(c, 200, 330, 560, 330, "#58d8ff", 0.2, 3, 2)
    tela_dados(c, 200, 70, 90, 56, "#ffd04a", 4)
    quadro_arte(c, 360, 80, 50, 40, "abstrato", "#4a3a2a", ("#2a1a10", "#ff8a3a", "#d8a040"), seed=3)
    bins_pecas(c, 20, 200, 80, 300, 2, 4, ("#d8a040", "#58b8e0", "#e8603a"), seed=4)
    prateleira(c, 470, 205, 160, ("#d8a040", "#ff8a3a", "#58b8e0", "#8a94a8"), "#4a3a2a", seed=5, tipo="frascos")
    faixa_perigo(c, 0, 768, 336, 344, "#f0c040", "#22262e", 12)
    luz_janela(c, 380, 140, "#ffb060", 150, 0.25)
    sombra_parede(c, 0, 345, 0.3, (10, 8, 8))
    arq.rodape(c, 322, 345, "#3a3238")


def m_chao(c):
    chaos.tabuas(c, "#6a4a30", seed=9, tile=260)
    tapete_borda_tema(c, 396, 436, 330, 640, "#4a3a2a", LATAO, "engrenagens", LATAO, 40, seed=5, franja="#9aa4b4")
    desgaste_piso(c, "#14100a", 70, 350, 440, seed=8, rachaduras=2, manchas="#ff8a3a")


def m_meio(c):
    L = c.L
    balcao_bar(c, 780, GY + 4, 280, 64)
    for x in (680, 760, 840, 910):
        calice(c, x, GY - 62, "#b8b8c8", "#d8a040")
    for x in (660, 790, 920):
        L.paint(rect(x - 3, GY - 56, x + 3, GY - 40), hx("#8a94a8"), ld=(-1, 0), tones=2)
        L.paint(rect(x - 11, GY - 40, x + 11, GY - 34), hx("#6a4a30"), ld=(0, -1), tones=2)
    for x in (120, 170):
        barril(c, x, GY + 2, 36, 48, "#6a4a30", "#8a94a8")
    braseiro(c, 300, GY, 36, LAR)
    engrenagem(c, 450, GY - 30, 20, "#d8a040", 9, 0.3)
    caixa_ferramentas(c, 230, GY + 4, 40, 30, "#c0392a")
    caneca(c, 720, GY - 62, "#58b8e0"); papeis(c, 880, GY - 62, 2, seed=2)
    vaso_planta(c, 560, GY + 2, 26, "#6a4a30", "#58c878", "cacto", 5)
    isopor(c, 40, GY + 4, 30, 22, "#3a88c8")
    for x in (680, 770, 860):
        L.paint(rect(x - 10, GY + 4, x + 10, GY + 8), hx("#4a505e"), ld=(0, -1), tones=2)
        L.paint(rect(x - 2, GY + 8, x + 2, GY + 22), hx("#4a505e"), ld=(-1, 0), tones=2)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_I = ("#5A6A80", "#E8C888")
_N = ("#1A2030", "#C8884A")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_I, luz=("#FFB060", "#1A1E28"),
                    emissores=[emissor("FAISCA", 14, 850, 290, 920, 350, "#FFC060", "#FF8030", tam=1.1, periodo=3.0),
                               emissor("VAPOR", 8, 300, 20, 380, 100, "#C8C8D0", "#FFFFFF", tam=1.2, periodo=5, alfa=0.3)],
                    vivos=[vivo("CHAMA", "MEIO", 868, 296, a=26, b=30, cor="#FF8A3A", cor2="#FFE090", n=1, alfa=0.9, seed=3),
                           vivo("COLUNA", "FUNDO", 340, 40, a=50, b=14, cor="#C8C8D0", n=4, alfa=0.2, seed=4, periodo=5),
                           vivo("SOBE", "MEIO", 380, 230, a=260, b=160, cor="#FFC060", cor2="#FF8030", n=10, alfa=0.7, seed=5, periodo=4, plus=True)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_I, luz=("#FFD8A0", "#1A1E28"),
                 emissores=[emissor("FAISCA", 10, 560, 300, 600, 350, "#FFC060", "#FF8030", tam=1.1, periodo=3.0),
                            emissor("VENTO", 8, 0, 140, 1024, 340, "#B8A890", tam=1.0, periodo=8, alfa=0.35)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#8A8A94", n=3, alfa=0.7, seed=5, periodo=40),
                        vivo("COLUNA", "LONGE", 200, 340, a=120, b=30, cor="#6A6A74", n=4, alfa=0.3, seed=6, periodo=7),
                        vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=100, cor="#222630", n=3, alfa=1.0, seed=7)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_N, luz=("#58D8FF", "#10141E"),
                emissores=[emissor("BRILHO", 18, 0, 60, 1024, 370, "#9AE8FF", tam=1.3, periodo=6),
                           emissor("VAPOR", 6, 20, 240, 120, 330, "#9AE8FF", "#FFFFFF", tam=1.0, periodo=4, alfa=0.3)],
                vivos=[vivo("COLUNA", "MEIO", 150, 300, a=70, b=40, cor="#58D8FF", n=6, alfa=0.3, seed=3, periodo=3, plus=True),
                       vivo("ESTRELAS", "FUNDO", 330, 80, a=100, b=100, cor="#FFD8A0", n=6, alfa=0.8, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_N, luz=("#FFB060", "#10141E"),
                 emissores=[emissor("FAISCA", 10, 280, 300, 320, 350, "#FFC060", "#FF8030", tam=1.1, periodo=3.0),
                            emissor("VAPOR", 8, 650, 290, 900, 330, "#FFFFFF", "#D8D8E0", tam=1.1, periodo=4, alfa=0.25)],
                 vivos=[vivo("CHAMA", "FUNDO", 88, 190, a=18, b=26, cor="#FF8A3A", cor2="#FFE090", n=1, alfa=0.9, seed=4),
                        vivo("CHAMA", "FUNDO", 698, 190, a=18, b=26, cor="#FF8A3A", cor2="#FFE090", n=1, alfa=0.9, seed=5)]),
}
