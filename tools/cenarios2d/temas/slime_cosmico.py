"""Tema SLIME GALAXIA: estacao espacial e poca de galaxia.  Trabalho = ponte de comando da estacao com painel e janela panoramica; Lazer = asteroide com poca de galaxia
e cristais; Casa = cabine-dormitorio com beliche e vigia; Comer = refeitorio da estacao com mesa compacta e janela de nebulosa."""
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

NOME = "Slime Galáxia"
PAL = dict(pedra="#3a3a6a", pedra_claro="#6a6aa8", piso="#2a2a52", madeira="#4a4a7a", metal="#8a94b8", ouro="#ffd878",
           luz="#c8a8ff", luz2="#58f0ff", tecido="#6a3ab0", neblina="#14102e", folha="#58f0ff")
ROSA = "#ff6ad0"; CIANO = "#58f0ff"; ROXO = "#a070ff"


def _galaxia(c, seed=2, planeta=True, espiral=True):
    ceus.degrade(c, [(0, "#04021a"), (170, "#180a44"), (320, "#2a1068"), (448, "#1a0c4a")])
    ceus.nebulosa(c, ["#7a2ad0", "#d02aa8", "#2ad0e0"], 10, 420, seed=seed, forca=0.6, brilho=0.14)
    ceus.estrelas(c, 280, 420, ("#ffffff", "#ffe0ff", "#c8ffff"), grandes=7, seed=seed)
    if planeta:
        ceus.astro(c, 100, 200, 54, "#58b0e8", bandas=((-0.3, 0.2, "#2a70b8", 0.35), (0.3, 0.2, "#a8e0ff", 0.25)), anel=("#ffe0ff", 1.8, 0.3, 3), brilho=0.2, seed=3)
        ceus.astro(c, 420, 90, 22, "#ffb0d8", brilho=0.5, seed=4)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x, y, r in ((30, 410, 40), (1250, 395, 50)):
        asteroide(c, x, y, r, r * 0.7, "#2a2058", seed=int(x))
    for x in (110, 1180):
        crystal(c.L, x, 470, 100, ROSA, glow=0.8, tilt=0.1 if x < 600 else -0.1)
    for _ in range(40):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 7), hx(ROSA if rng.random() < 0.5 else CIANO), rng.uniform(0.12, 0.32))


def _frente_int(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (30, 1250):
        c.L.paint(rect(x - 26, 0, x + 26, 460), hx("#1c2038"), ld=(0.6, -0.3), tones=4)
        c.L.fill(rect(x - 26, 100, x + 26, 108), hx("#ffd878"))
    for k in range(5):
        c.L.glow(rng.uniform(100, 1180), rng.uniform(20, 60), rng.uniform(6, 14), hx(CIANO), 0.25)
    for _ in range(18):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 6), hx(ROSA), rng.uniform(0.1, 0.22))


# ------------------------------------------------------------------------------------------------ TRABALHO: ponte de comando
def t_longe(c):
    _galaxia(c, 3)


def t_fundo(c):
    L = c.L
    parede_painel(c, 0, 345, "#3e4868", "#343c5a", 96, 3, "#8a94b8", "#ffd878")
    arq.janela(c, 180, 50, 240, 400, "retangular", cor="#8a94b8", vidro=None, grade=False)      # janela panoramica
    for x in (30, 610):
        monitor(c, x + 40, 120, 60, 44, CIANO, seed=x)
        monitor(c, x + 40, 190, 60, 36, ROSA, seed=x + 1)
    canos(c, [(0, 28), (768, 28)], 8, "#5a6482", "#8a94b8")
    canos(c, [(0, 300), (160, 300), (160, 250)], 6, "#5a6482", "#8a94b8")
    friso(c, 36, 42, "#2a3050", CIANO, 24, "quadrado")
    neon_tira(c, 20, 60, 20, 320, ROSA, 0.25, 2); neon_tira(c, 748, 60, 748, 320, CIANO, 0.25, 2)
    quadro_arte(c, 440, 70, 56, 44, "estrelas", "#8a94b8", ("#0a0a3a", "#2a1a78", ROSA), seed=2)
    ventilacao(c, 440, 130, 50, 30)
    prateleira(c, 440, 250, 110, (CIANO, ROSA, "#ffd878", "#a8ff9a"), "#5a6482", seed=3, tipo="frascos")
    prateleira(c, 40, 262, 100, ("#a070ff", CIANO), "#5a6482", seed=4, tipo="caixas")
    lampada_fluor(c, 120, 52, 60, "#c8f8ff", 0.35); lampada_fluor(c, 650, 52, 60, "#ffd0f8", 0.35)
    luz_janela(c, 300, 150, "#a8c8ff", 200, 0.4)
    sombra_parede(c, 0, 345, 0.3, (8, 6, 30))
    arq.rodape(c, 322, 345, "#2a3050")
    arq.viga_teto(c, h=14, cor="#2a3050", passo=96, larg=10)


def t_chao(c):
    chaos.lajes(c, "#2e3258", tile=100, seed=4, haze=("#14102e", 0.5, 60))
    chaos.aneis_runicos(c, (210, 512, 814), cor=CIANO, cor2=ROSA)
    desgaste_piso(c, "#0a0820", 70, 350, 440, seed=4, rachaduras=2, manchas="#58f0ff")
    for k in range(10):
        c.L.fill(poly([(30 + k * 24, 436), (42 + k * 24, 436), (32 + k * 24, 446), (20 + k * 24, 446)]) & (pix.YY < 448), hx("#ffd878" if k % 2 == 0 else "#14102e"))


def t_meio(c):
    L = c.L
    painel_controle(c, 230, GY, 200, 90, "#3e4868", ("#58ff9a", "#ff5a4a", "#ffd04a", CIANO), CIANO)
    cadeira(c, 340, GY + 2, -1, "#6a3ab0", 60)
    planetario(c, 660, GY, 40, "#ffd070", (CIANO, "#ff8a6a", ROXO), "#c8a8ff")
    antena(c, 810, GY, 120, "#8a94b8", ROSA)
    tubo_vidro(c, 900, GY - 110, GY, 26, "#58f0ff", 0.7)
    painel_controle(c, 980, GY + 2, 80, 70, "#343c5a", (CIANO, ROSA), ROSA)
    orbe(c, 100, GY - 40, 10, ROSA, pedestal="#6a6aa8", yb=GY)
    caneca(c, 270, GY - 58, CIANO); papeis(c, 200, GY - 58, 2, "#c8d8ff", 2)
    vaso_planta(c, 560, GY + 2, 30, "#4a4a7a", "#58f0ff", "flor", 3)
    caixa_suprimentos(c, 440, GY + 4, 32, 24, "#4a4a7a", ROSA, 2)
    isopor(c, 880, GY + 4, 30, 22, "#6a3ab0")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_int(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: asteroide com poca de galaxia
def l_longe(c):
    _galaxia(c, 7, planeta=False)
    ceus.astro(c, 360, 180, 70, "#a060e0", bandas=((0.0, 0.3, "#5a2a98", 0.4), (-0.5, 0.2, "#e0a8ff", 0.2)), brilho=0.2, seed=5)


def l_fundo(c):
    ceus.ilhas(c, [(120, 150, 60), (560, 190, 70), (400, 280, 40)], cor="#3a2a78", topo="#7a58d8", luz=(0.8, -0.5))
    for (x, y) in ((60, 60), (400, 40)):
        cometa(c, x, y, 50, CIANO, -0.5)
    for x, h in ((200, 90), (350, 130), (640, 100)):
        crystal(c.L, x, 346, h, ROSA if x != 350 else CIANO, glow=0.7)
    ilha_fl = [(60, 280), (700, 250)]
    for x, y in ilha_fl:
        asteroide(c, x, y, 40, 22, "#3a2a78", seed=int(x))
    luz_janela(c, 400, 200, "#c8a8ff", 200, 0.3)


def l_chao(c):
    chao_liso(c, "#4a3a98", "#241a58", seed=5, amp=16, rim="#a070ff", ruido=0.2, pontos=("#ffffff", 120), linhas=("#7a58d8", 24))
    chaos.poca(c, 512, 410, 300, 20, cor="#a040e0", brilho="#58f0ff", seed=2)
    chaos.poca(c, 330, 424, 80, 8, cor=CIANO, brilho="#ffffff", seed=3)
    for _ in range(26):
        x = c.rng.uniform(0, 1024); y = c.rng.uniform(340, 444)
        c.L.fill(ell(x, y, c.rng.uniform(4, 12), 1.6), hx("#7a58d8"))
    for x, y in ((150, 392), (620, 430), (900, 408)):
        estrela_mar(c, x, y, 6, "#ff6ad0")


def l_meio(c):
    L = c.L
    asteroide(c, 100, GY + 6, 40, 26, "#3a2a78", seed=3)
    crystal_cluster(L, 220, GY + 2, 1.2, ROSA, 0.8, seed=2)
    arvore_cristal(c, 820, GY, 130, "#4a3a8a", ROSA)
    cristal_flutuante(c, 700, GY - 90, 32, CIANO)
    estrela_chao(c, 640, GY - 8, 5, "#fff2a0")
    rock(L, 950, GY + 8, 30, 14, "#4a3a8a", 4)
    foguete(c, 40, GY + 2, 80, "#c8c8e8", "#a070ff")
    bandeira_polar(c, 400, GY + 4, 70, ROSA)
    antena(c, 560, GY + 2, 90, "#8a94b8", CIANO)
    caixa_suprimentos(c, 880, GY + 4, 30, 22, "#4a3a8a", CIANO, 2)
    cristais_gelo(c, 740, GY + 2, 0.8, 4, "#58f0ff")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: cabine dormitorio
def c_longe(c):
    _galaxia(c, 11)


def c_fundo(c):
    L = c.L
    parede_painel(c, 0, 345, "#40386a", "#352e58", 128, 5, "#8a84b8", ROSA)
    arq.janela(c, 330, 90, 230, 90, "redonda", cor="#8a84b8", vidro=None)
    arq.janela(c, 90, 110, 220, 56, "redonda", cor="#8a84b8", vidro=None)
    arq.janela(c, 620, 110, 220, 56, "redonda", cor="#8a84b8", vidro=None)
    L.paint(rect(40, 240, 230, 244), hx("#8a84b8"), ld=(0, -1), tones=3)
    for k in range(6):
        L.fill(ell(60 + k * 30, 232, 5, 6), hx(("#ff6ad0", "#58f0ff", "#ffd878")[k % 3]))
    friso(c, 30, 36, "#2a2448", ROSA, 24, "quadrado")
    neon_tira(c, 20, 60, 748, 60, ROSA, 0.2, 4, 2)
    quadro_arte(c, 440, 130, 60, 46, "estrelas", "#8a84b8", ("#0a0a3a", "#2a1a78", CIANO), seed=3)
    quadro_arte(c, 520, 220, 44, 34, "abstrato", "#8a84b8", ("#1a0a4a", ROSA, CIANO), seed=4)
    prateleira(c, 640, 252, 100, (ROSA, CIANO, "#ffd878"), "#8a84b8", seed=3, tipo="frascos")
    ventilacao(c, 250, 130, 50, 30, "#5a5488")
    cabides(c, 30, 130, 2, 20, ("#a070ff", CIANO), "#8a84b8")
    luz_janela(c, 355, 150, "#a8c8ff", 160, 0.35)
    sombra_parede(c, 0, 345, 0.3, (8, 6, 30))
    arq.rodape(c, 322, 345, "#2a2448")


def c_chao(c):
    chaos.lajes(c, "#34306a", tile=100, seed=6, haze=("#14102e", 0.45, 60))
    tapete_borda_tema(c, 346, 436, 300, 740, "#3a2a8a", ROSA, "estrelas", CIANO, 42, seed=3, franja="#e8c0ff")
    c.L.glow(520, 392, 220, hx(ROSA), 0.07, ry=26)
    desgaste_piso(c, "#0a0820", 50, 350, 440, seed=6, rachaduras=2)
    chaos.poca(c, 880, 412, 90, 9, cor="#a040e0", brilho=CIANO, seed=3)


def c_meio(c):
    L = c.L
    # beliche
    for x in (80, 330):
        L.paint(rect(x - 4, GY - 130, x + 4, GY + 2), hx("#8a84b8"), ld=(-1, 0), tones=3)
    for yy, col in ((GY - 28, "#6a3ab0"), (GY - 92, "#2a70b8")):
        L.paint(rect(80, yy, 330, yy + 12), hx("#4a3a8a"), ld=(0, -1), tones=3)
        L.paint(ell(205, yy - 2, 122, 8), hx(col), ld=(0, -1), tones=4)
        L.paint(ell(105, yy - 8, 16, 7), hx("#f0e8ff"), ld=(0, -1), tones=3)
    L.paint(rect(330, GY - 90, 336, GY + 2), hx("#8a84b8"), ld=(-1, 0), tones=3)
    bau(c, 460, GY + 2, 44, 28, cor="#4a3a8a", metal="#ffd878")
    orbe(c, 640, GY - 56, 12, CIANO, pedestal="#6a6aa8", yb=GY)
    globo_terra(c, 790, GY, 20, "#3a7ac0", "#58a050", "#8a84b8")
    tubo_vidro(c, 900, GY - 100, GY, 24, ROSA, 0.6)
    pilha_livros(c, 970, GY, 3, 24, seed=2)
    abajur(c, 420, GY - 2, 28, "#ffb0f0", "#6a6aa8", 0.35)
    vaso_planta(c, 560, GY + 2, 30, "#4a4a7a", "#58f0ff", "flor", 4)
    caneca(c, 700, GY - 2, CIANO); livro_solto(c, 740, GY + 6, ROSA)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_int(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: refeitorio
def m_longe(c):
    _galaxia(c, 13, planeta=True)


def m_fundo(c):
    L = c.L
    parede_painel(c, 0, 345, "#3a4262", "#30385a", 96, 9, "#8a94b8", None)
    arq.janela(c, 60, 50, 250, 650, "retangular", cor="#8a94b8", vidro=None, grade=False)      # longa janela de nebulosa
    L.paint(rect(60, 252, 710, 268), hx("#6a74a0"), ld=(0, -1), tones=3)
    for k in range(6):
        L.fill(ell(90 + k * 110, 276, 6, 6), hx(("#58ff9a", CIANO, "#ffd04a")[k % 3]))
    canos(c, [(0, 28), (768, 28)], 8, "#5a6482", "#8a94b8")
    friso(c, 36, 42, "#2a3050", ROSA, 24, "quadrado")
    neon_tira(c, 20, 300, 740, 300, CIANO, 0.2, 4, 2)
    ventilacao(c, 30, 80, 50, 30); ventilacao(c, 700, 80, 50, 30)
    lampada_fluor(c, 200, 52, 80, "#c8f8ff", 0.4); lampada_fluor(c, 560, 52, 80, "#ffd0f8", 0.4)
    luz_janela(c, 380, 150, "#a8c8ff", 200, 0.4)
    sombra_parede(c, 0, 345, 0.3, (8, 6, 30))
    arq.rodape(c, 322, 345, "#2a3050")


def m_chao(c):
    chaos.lajes(c, "#2e3258", tile=90, seed=9, haze=("#14102e", 0.5, 60))
    tapete_borda_tema(c, 396, 436, 620, 990, "#3a2a8a", ROSA, "estrelas", CIANO, 40, seed=4, franja="#e8c0ff")
    desgaste_piso(c, "#0a0820", 60, 350, 440, seed=8, rachaduras=2, manchas="#ff6ad0")


def m_meio(c):
    L = c.L
    ty = mesa(c, 800, GY + 4, w=250, h=40, tampo="#8a94b8", perna="#4a5468")
    for x in (730, 790, 850):
        L.paint(rect(x - 16, ty - 1, x + 16, ty + 4), hx("#4a5468"), ld=(0, -1), tones=3)
        tigela(c, x, ty, 14, "#58f0ff" if x != 790 else "#ff6ad0", "#a8ff9a")
    for x in (690, 910):
        banco(c, x, GY + 4, 40, "#6a3ab0")
    tubo_vidro(c, 160, GY - 110, GY, 28, "#a8ff9a", 0.75)
    tubo_vidro(c, 210, GY - 110, GY, 28, ROSA, 0.6)
    tubo_vidro(c, 260, GY - 110, GY, 28, CIANO, 0.5)
    painel_controle(c, 380, GY + 2, 100, 70, "#3e4868", ("#58ff9a", "#ffd04a"), "#a8ff9a")
    caneca(c, 740, ty - 1, CIANO); caneca(c, 860, ty - 1, ROSA)
    vaso_planta(c, 560, GY + 2, 30, "#4a4a7a", "#a8ff9a", "flor", 3)
    isopor(c, 40, GY + 4, 30, 22, "#6a3ab0"); caixa_suprimentos(c, 990, GY + 4, 30, 22, "#4a3a8a", CIANO, 2)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_int(c, 8)


_R = ("#04021A", "#1A0C4A")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_R, luz=("#58F0FF", "#0A0A2E"),
                    emissores=[emissor("BRILHO", 30, 0, 60, 1024, 370, "#C8F8FF", "#FF6AD0", tam=1.4, periodo=6),
                               emissor("RUNA", 8, 200, 330, 830, 392, "#58F0FF", "#FF6AD0", tam=1.2, periodo=5)],
                    vivos=[vivo("ESTRELAS", "FUNDO", 180, 50, a=400, b=190, cor="#FFFFFF", n=26, alfa=0.9, seed=3),
                           vivo("COMETA", "FUNDO", 180, 60, a=380, b=120, cor="#9FE8FF", n=1, alfa=0.9, seed=4, periodo=9)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_R, luz=("#C8A8FF", "#0A0A2E"),
                 emissores=[emissor("BRILHO", 50, 0, 40, 1024, 390, "#C8F8FF", "#FF6AD0", tam=1.5, periodo=6),
                            emissor("SOBE", 14, 300, 340, 720, 420, "#58F0FF", "#FF6AD0", tam=1.2, periodo=5, alfa=0.8)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=250, cor="#FFFFFF", n=40, alfa=0.9, seed=5),
                        vivo("COMETA", "LONGE", 40, 40, a=400, b=140, cor="#9FE8FF", n=1, alfa=0.9, seed=6, periodo=8),
                        vivo("CRISTAL", "MEIO", 180, 250, a=110, b=130, cor="#FF6AD0", n=8, alfa=0.9, seed=7)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_R, luz=("#C8A8FF", "#0A0A2E"),
                emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#C8F8FF", tam=1.3, periodo=6)],
                vivos=[vivo("ESTRELAS", "FUNDO", 90, 60, a=600, b=200, cor="#FFFFFF", n=20, alfa=0.9, seed=8),
                       vivo("COMETA", "FUNDO", 300, 80, a=200, b=100, cor="#9FE8FF", n=1, alfa=0.9, seed=3, periodo=11)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_R, luz=("#C8A8FF", "#0A0A2E"),
                 emissores=[emissor("BRILHO", 28, 0, 60, 1024, 370, "#C8F8FF", tam=1.3, periodo=6),
                            emissor("VAPOR", 8, 720, 290, 880, 330, "#C8F8FF", "#FFFFFF", tam=1.1, periodo=4, alfa=0.3)],
                 vivos=[vivo("ESTRELAS", "FUNDO", 60, 50, a=650, b=200, cor="#FFFFFF", n=26, alfa=0.9, seed=9),
                        vivo("COMETA", "FUNDO", 100, 70, a=500, b=110, cor="#FFB0F0", n=1, alfa=0.9, seed=5, periodo=10)]),
}
