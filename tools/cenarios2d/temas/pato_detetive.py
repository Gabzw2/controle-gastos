"""Tema PATO DETETIVE: escritorio noir com chuva na janela.  Trabalho = escritorio (persiana, quadro de pistas, arquivos);
Lazer = telhado sob a chuva com letreiro neon; Casa = apartamento com vitrola e neon na janela; Comer = lanchonete noturna."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Detetive"
PAL = dict(pedra="#2a3a4a", pedra_claro="#5a6a7a", piso="#2a2a34", madeira="#4a3022", metal="#6a7a8a", ouro="#c8a050",
           luz="#ffcf70", luz2="#ffb050", tecido="#6a2a2a", neblina="#1a2438", folha="#2a4a3a", folha2="#4a7a5a")
AMBAR = "#ffc860"


def _cidade_chuva(c, seed=3, neon=True):
    ceus.degrade(c, [(0, "#0a1020"), (130, "#14203a"), (260, "#243452"), (330, "#3a4a68"), (448, "#10182a")])
    ceus.nuvens(c, [(120, 110, 90, 14, "#2a3a58"), (390, 80, 80, 12, "#2a3a58"), (250, 170, 70, 10, "#32426a")], seed=seed)
    ceus.torres(c, [(20, 40, 150, "plana"), (90, 50, 110, "plana"), (170, 34, 180, "plana"), (260, 60, 130, "plana"), (350, 44, 170, "ameia"), (430, 50, 120, "plana")],
                380, "#0e1424", "#0e1424", "#ffc860")
    ceus.torres(c, [(60, 36, 80, "plana"), (210, 46, 90, "plana"), (320, 40, 70, "plana"), (400, 36, 96, "plana"), (470, 36, 70, "plana")], 400, "#080c18", "#080c18", "#ffc860")
    if neon:
        c.L.glow(110, 280, 50, hx("#ff3a5a"), 0.25, ry=30); c.L.glow(380, 300, 60, hx("#3ad8ff"), 0.22, ry=30)
    ceus.chuva_pontos(c, 260, 440, "#8aa8d0", seed=seed)


def _frente_chuva(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (22, 1258):
        c.L.paint(rect(x - 10, 0, x + 10, 448), hx("#05070e"), ld=(-1, 0), tones=3, grain=0.2, seed=x)
    F(c, rect(0, 0, 1280, 12), "#05070e")
    for x in (140, 1140):
        c.L.paint(ell(x, 486, 84, 46), hx("#05070e"), ld=(0, -1), tones=3, grain=0.2, seed=int(x))
    for _ in range(70):
        x = rng.uniform(0, 1280); y = rng.uniform(0, 440)
        F(c, line([(x, y), (x - 4, y + 16)], 1), "#8aa8d0")
    for _ in range(12):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(40, 440), rng.uniform(3, 6), hx("#ffc860"), rng.uniform(0.08, 0.18))


# ================================================================================================ TRABALHO: escritório
def t_longe(c):
    _cidade_chuva(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2e4a58", "#1a2c3a", seed=5, ruido=0.7, listras=36)
    arq.teto_escuro(c, 70, 0.55)
    # wainscot de madeira
    P(c, rect(0, 238, 768, 345), "#3a2a20", ld=(0, -1), tones=4, grain=0.3, seed=4)
    F(c, rect(0, 236, 768, 240), "#5a4030")
    for x in range(0, 768, 56):
        F(c, rect(x, 244, x + 1, 345), "#22160e")
    # janela grande com persiana (a cidade chuvosa aparece nas frestas)
    hole = arq.janela(c, 250, 54, 230, 180, estilo="retangular", cor="#1a1a22", vidro=None, grade=False, peitoril=True)
    for yy in range(58, 230, 10):
        F(c, rect(250, yy, 430, yy + 5), "#1a2232")
    F(c, rect(250, 54, 430, 58), "#0e1018")
    for _ in range(40):
        x = np.random.default_rng(3).uniform(250, 430)
    c.L.glow(340, 140, 140, hx("#ffc860"), 0.18, ry=100)
    c.luz(340, 140, 160, hx("#7aa8e0"), 0.25, "PULSO")
    c.fonte(340, 140, hx("#7aa8e0"), 0.35, 300, prof=80, tremor=0.2)
    # porta com vidro fosco
    P(c, rect(600, 70, 700, 316), "#3a2a20", ld=(-0.5, -0.8), tones=4, grain=0.3, seed=3)
    F(c, rect(612, 90, 688, 200), "#6a8a8a")
    for k in range(4):
        F(c, rect(622 + k * 16, 122, 630 + k * 16, 168), "#14202a")
    F(c, rect(618, 98, 682, 106), "#14202a")
    c.L.glow(650, 145, 50, hx("#aadcdc"), 0.3, ry=50)
    F(c, ell(606, 200, 3, 3), "#c8a050")
    quadro_cortica(c, 40, 70, 210, 190, "#c02a2a", seed=5)
    relogio_parede(c, 520, 110, 16, "#2a1a10", "#e8e0c8")
    arq.rodape(c, 322, 345, "#22160e")


def t_chao(c):
    chaos.tabuas(c, "#4a3626", seed=4, tile=300, haze=("#0e1424", 0.4, 50))
    chaos.tapete(c, 340, 436, 240, 780, "#3a2a2a", "#c8a050", "#221616", ("#c8a050", "#221616"), 46, "#a89060")


def t_meio(c):
    L = c.L
    ty = mesa(c, 210, GY + 4, w=220, h=44, tampo="#4a3022", perna="#22160e")
    abajur(c, 150, ty + 2, 30, "#2a6a4a", "#ffcf70", 0.5)
    telefone(c, 230, ty + 1)
    F(c, rect(262, ty - 8, 280, ty - 1), "#e8e0c8"); F(c, rect(266, ty - 10, 276, ty - 8), "#6a6a72")
    cadeira(c, 340, GY + 4, -1, "#4a3022", 66)
    arquivo(c, 800, GY + 6, 44, 90, "#5a6a70"); arquivo(c, 850, GY + 6, 44, 74, "#4a5a60")
    cabide_chapeu(c, 930, GY + 6, 110)
    poltrona(c, 640, GY + 6, 64, "#6a2a2a", -1)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_chuva(c, 5)


# ================================================================================================ LAZER: telhado
def l_longe(c):
    _cidade_chuva(c, 5)


def l_fundo(c):
    L = c.L
    ceus.torres(c, [(0, 70, 220, "plana"), (110, 60, 160, "plana"), (460, 80, 240, "ameia"), (580, 70, 180, "plana"), (680, 80, 140, "plana")], 304, "#0e1424", "#0e1424", "#ffc860")
    ceus.torres(c, [(220, 90, 90, "plana"), (330, 70, 120, "plana")], 304, "#161e34", "#161e34", "#ffc860")
    neon_placa(c, 120, 90, 90, 40, "#ff3a5a", "lupa", 0.5)
    neon_placa(c, 520, 120, 70, 34, "#3ad8ff", "barras", 0.45)
    chuva_forte(c, 220, 300, "#8aa8d0", seed=3)
    F(c, rect(0, 296, 768, 304), "#0a0e1a")


def l_chao(c):
    chaos.lajes(c, "#303844", tile=100, seed=4, haze=("#0e1424", 0.4, 60), joint=0.55)
    chaos.poca(c, 300, 410, 120, 14, cor="#10141e", brilho="#ff4a5a", seed=3)
    chaos.poca(c, 760, 424, 150, 14, cor="#10141e", brilho="#3ad8ff", seed=5)


def l_meio(c):
    L = c.L
    caixa_dagua(c, 110, GY + 6, 76, 100)
    antena_tv(c, 230, GY + 6, 100)
    ventilacao(c, 840, GY + 6, 70, 46)
    P(c, rect(920, GY - 90, 960, GY + 6), "#3a3a44", ld=(-0.6, -0.5), tones=4, grain=0.3, seed=3)
    P(c, rect(914, GY - 98, 966, GY - 90), "#4a4a56", ld=(0, -1), tones=3)
    lixeira(c, 700, GY + 6, 26, 34, "#4a525a")
    guarda_chuva(c, 640, GY + 8)
    caixote(c, 480, GY + 8, 30, 24, "#4a4038") if False else None
    poste_rua(c, 520, GY + 8, 150, "#ffc860", 0.55) if False else None
    P(c, rect(380, GY - 4, 400, GY + 8), "#2a2a32", ld=(0, -1), tones=3)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_chuva(c, 6)


# ================================================================================================ CASA: apartamento
def c_longe(c):
    _cidade_chuva(c, 7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2a4a3a", "#1a3226", seed=7, ruido=0.6, listras=26)
    arq.teto_escuro(c, 70, 0.55)
    arq.janela(c, 90, 70, 250, 140, estilo="retangular", cor="#1a1a22", vidro=None, grade=True, peitoril=True)
    for yy in range(74, 250, 10):
        F(c, rect(90, yy, 230, yy + 4), "#10161e")
    # letreiro neon atras da persiana
    c.L.glow(160, 160, 120, hx("#ff3a5a"), 0.35, ry=90)
    c.luz(160, 160, 150, hx("#ff3a5a"), 0.4, "PULSO")
    c.fonte(160, 160, hx("#ff3a5a"), 0.5, 300, prof=80, tremor=0.5)
    for (x, y, w, h) in ((420, 90, 60, 80), (500, 110, 50, 60)):
        P(c, rect(x - 4, y - 4, x + w + 4, y + h + 4), "#c8a050", ld=(-0.4, -0.9), tones=3)
        P(c, rect(x, y, x + w, y + h), "#4a5a6a", ld=(0, -1), tones=3, grain=0.4, seed=x)
        F(c, line([(x + 6, y + h - 10), (x + w * 0.4, y + 20), (x + w - 8, y + h * 0.6)], 3), "#2a3240")
    arq.rodape(c, 322, 345, "#1a1410")


def c_chao(c):
    chaos.tabuas(c, "#40302a", seed=8, tile=280, haze=("#0e1424", 0.4, 50))
    c.L.paint(ell(512, 400, 240, 28), hx("#5a2a2a"), ld=(0, -1), tones=3, grain=0.3, seed=4)


def c_meio(c):
    L = c.L
    cama(c, 780, GY + 6, 170, "#3a2a20", "#6a2a2a", "#e8e0d0", 40, dossel=False)
    abajur(c, 900, GY - 30, 28, "#c8a050", "#ffcf70", 0.5) if False else None
    ty = mesa(c, 940, GY + 6, w=70, h=40, tampo="#3a2a20", perna="#22160e")
    abajur(c, 940, ty + 2, 28, "#6a2a2a", "#ffcf70", 0.5)
    vitrola(c, 270, GY + 6)
    poltrona(c, 120, GY + 8, 70, "#2a4a5a", 1)
    ty2 = mesa(c, 560, GY + 6, w=90, h=30, tampo="#3a2a20", perna="#22160e")
    F(c, rrect(548, ty2 - 9, 562, ty2, 2), "#e8e0d0"); F(c, ell(560, ty2 - 5, 4, 4) & ~ell(560, ty2 - 5, 2, 2), "#e8e0d0")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_chuva(c, 7)


# ================================================================================================ COMER: lanchonete
def m_longe(c):
    _cidade_chuva(c, 9)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#c8c0a8", "#a89c84", seed=9, ruido=0.4, listras=0)
    P(c, rect(0, 200, 768, 345), "#3a8a8a", ld=(0, -1), tones=3, grain=0.2, seed=2)
    for x in range(0, 768, 24):
        F(c, rect(x, 200, x, 345), "#2a6a6a")
    F(c, rect(0, 196, 768, 202), "#e8e0d0")
    # vitrine grande para a rua
    arq.janela(c, 40, 40, 190, 300, estilo="retangular", cor="#e8e0d0", vidro=None, grade=True, peitoril=True)
    F(c, rect(190, 40, 194, 190), "#e8e0d0")
    neon_placa(c, 460, 50, 120, 54, "#ff4a6a", "cafe", 0.55)
    # prateleira com tortas
    P(c, rect(620, 140, 750, 146), "#e8e0d0", ld=(0, -1), tones=3)
    for k in range(4):
        F(c, ell(640 + k * 30, 134, 12, 6), ["#c8803a", "#e8d8a0", "#a83a3a", "#c8803a"][k]); F(c, rect(630 + k * 30, 134, 650 + k * 30, 140), "#e8e0d0")
    chuva_forte(c, 100, 190, "#8aa8d0", seed=4, x0=40, x1=340)
    arq.rodape(c, 322, 345, "#2a6a6a")


def m_chao(c):
    piso_xadrez(c, "#d8d0c0", "#2a2a36", 64, haze=("#10141e", 0.3, 50))


def m_meio(c):
    L = c.L
    balcao_diner(c, 560, 980, GY + 8, "#c8c0b0", "#2a2a36", "#d03a4a")
    for x in (610, 680, 750, 820, 890, 950):
        banqueta(c, x, GY + 12, "#d03a4a")
    for x in (640, 740, 860):
        F(c, rrect(x - 5, GY - 50, x + 5, GY - 36, 2), "#e8e0d0"); F(c, ell(x + 7, GY - 43, 3, 3) & ~ell(x + 7, GY - 43, 1.5, 1.5), "#e8e0d0")
    F(c, rect(900, GY - 54, 912, GY - 38), "#8a8a96")
    # mesa de cabine esquerda
    ty = mesa(c, 200, GY + 8, w=150, h=38, tampo="#3a8a8a", perna="#2a2a36")
    calice(c, 170, ty + 1, "#e8e0d0", "#8a5a30") if False else None
    for x in (170, 230):
        F(c, rrect(x - 6, ty - 9, x + 6, ty, 2), "#e8e0d0")
    banco(c, 110, GY + 10, 60, "#d03a4a"); banco(c, 300, GY + 10, 60, "#d03a4a")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_chuva(c, 8)


_NOITE = ("#0A1020", "#243452")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#2E4A58", "#4A3626"), luz=("#FFC860", "#080C18"),
                    emissores=[emissor("BRILHO", 18, 0, 60, 1024, 370, "#FFD890", tam=1.2, periodo=6),
                               emissor("VAPOR", 6, 100, 270, 190, 330, "#C8D8E8", tam=1.6, periodo=5, alfa=0.3)],
                    vivos=[vivo("FEIXE", "FUNDO", 250, 54, a=180, b=260, cor="#FFC860", n=1, alfa=0.12, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#7AA8E0", "#080C18"),
                 emissores=[emissor("VAPOR", 8, 780, 250, 900, 330, "#C8D8E8", tam=1.8, periodo=5, alfa=0.35),
                            emissor("BRILHO", 22, 0, 60, 1024, 390, "#B8D0F0", tam=1.2, periodo=6)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=120, cor="#2A3A58", n=3, alfa=0.8, seed=5, periodo=55),
                        vivo("COLUNA", "MEIO", 840, 330, a=100, b=14, cor="#B8C8D8", n=4, alfa=0.2, seed=6, periodo=6)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#2A4A3A", "#40302A"), luz=("#FFC860", "#080C18"),
                emissores=[emissor("BRILHO", 18, 0, 60, 1024, 370, "#FFD890", tam=1.2, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 90, 70, a=140, b=260, cor="#FF3A5A", n=1, alfa=0.1, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#C8C0A8", "#2A2A36"), luz=("#FFD8A0", "#0A1020"),
                 emissores=[emissor("VAPOR", 6, 900, 280, 960, 330, "#F4F0E8", tam=1.4, periodo=5, alfa=0.3),
                            emissor("BRILHO", 18, 0, 60, 1024, 370, "#FFE8C0", tam=1.2, periodo=6)],
                 vivos=[vivo("FEIXE", "FUNDO", 40, 40, a=300, b=260, cor="#B8D0F0", n=1, alfa=0.1, seed=4)]),
}
