"""Tema PATO JASON: acampamento no lago a noite, cabanas, neblina (terror leve).  Trabalho = galpao de ferramentas da cabana;
Lazer = cais do lago sob a lua; Casa = cabine com lareira e beliche; Comer = refeitorio do acampamento com luzinhas."""
from __future__ import annotations

import math
import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import tronco_gigante, folhagem_frente, raiz
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Jason"
PAL = dict(pedra="#3a4048", pedra_claro="#6a7a80", piso="#2a3a38", madeira="#4a3424", metal="#7a828a", ouro="#c8a050",
           luz="#ffd890", luz2="#ff9a40", tecido="#7a2a2a", neblina="#8ab0b8", folha="#1e4a3a", folha2="#3a7a5a")


def _ceu_lago(c, seed=3):
    ceus.degrade(c, [(0, "#04081a"), (130, "#0e1e3a"), (240, "#1e3a58"), (320, "#2a4a68"), (448, "#0a1a2a")])
    ceus.estrelas(c, 120, 220, ("#cfe0ff", "#ffffff"), grandes=2, seed=seed)
    ceus.astro(c, 330, 120, 52, "#eaf0e0", brilho=1.0, seed=3)
    ceus.nuvens(c, [(90, 80, 70, 8, "#2a3a58"), (440, 160, 60, 8, "#2a3a58")], seed=2)
    ceus.silhueta(c, 300, 40, 40, "#0a1a28", "#08121e", haze=0.3, haze_cor="#3a5a78", seed=4)
    ceus.arvores_silh(c, 340, "#050e16", n=20, h=(100, 200), larg=(30, 50), tipo="pinheiro", seed=6)
    c.L.paint_v(rect(0, 340, 512, 448), hx("#1e3a58"), hx("#050e18"), y0=340, y1=448)
    c.L.glow(330, 350, 40, hx("#eaf0e0"), 0.45, ry=40)
    rng = np.random.default_rng(seed)
    for _ in range(40):
        y = rng.uniform(342, 446); x = 330 + rng.uniform(-24, 24)
        c.L.fill(line([(x - 10, y), (x + 10, y)], 1), hx("#c8d8e0"))
    for y in (330, 360):
        for x in range(0, 520, 110):
            c.L.glow(x, y, 100, hx("#8ab0b8"), 0.16, ry=14)


def _frente_mata(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (30, 1250):
        tronco_gigante(c, x, 460, 96, 460, cor="#1a1410", musgo="#1a3a2a", seed=int(x))
    for x in (300, 720, 1000):
        moita(c, x, 452, 76, 44, "#08141a", "#0e2a22", seed=int(x))
    folhagem_frente(c, rng, "#050e12", 12)
    for y in (360, 410):
        for x in range(0, 1281, 120):
            c.L.glow(x, y, 120, hx("#8ab0b8"), 0.12, ry=16)
    for _ in range(14):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(40, 440), rng.uniform(2, 5), hx("#c8ffe0"), rng.uniform(0.06, 0.16))


# ================================================================================================ TRABALHO: galpão
def t_longe(c):
    _ceu_lago(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#3a2a1c", larg=24, seed=5)
    arq.teto_escuro(c, 90, 0.65)
    arq.janela(c, 330, 80, 230, 120, estilo="retangular", cor="#1e140c", vidro=None, grade=True, peitoril=True)
    ferramentas_parede(c, 80, 110)
    ferramentas_parede(c, 560, 110, "#8a8a96", "#5a3a22")
    cervo_cabeca(c, 190, 80)
    # prateleira com latas
    P(c, rect(470, 190, 560, 196), "#1e140c", ld=(0, -1), tones=3)
    for k in range(5):
        F(c, rect(476 + k * 16, 172, 486 + k * 16, 190), ["#8a8a96", "#a83a2a", "#6a8a5a"][k % 3])
    for x in (20, 290, 470, 736):
        arq.pilastra(c, x - 6, 0, 345, 14, cor="#1e140c")
    lampiao(c, 400, 50, "#ffcf80", 50, 0.45)
    arq.rodape(c, 322, 345, "#1e140c")
    friso_topo(c, 0, 12, "#1e140c", "#7a5a30", dentes=False)
    lambril(c, 276, 345, "#2a1e14", "ripado", topo="#4a3424", seed=3)
    rede_pesca(c, 600, 720, 220, 44)
    remo_par(c, 52, 316, 130) if False else None
    P(c, rect(600, 70, 700, 130), "#4a3424", ld=(-0.4, -0.9), tones=3, grain=0.4, seed=4)
    F(c, rect(608, 80, 692, 84), "#d8d0b8"); F(c, rect(608, 92, 670, 95), "#d8d0b8"); F(c, rect(608, 104, 680, 107), "#d8d0b8"); F(c, rect(608, 116, 650, 119), "#d8d0b8")
    quadro_cortica(c, 40, 220, 120, 262, "#a83a2a", seed=3) if False else None
    prateleira(c, 130, 246, 90, ("lanterna_vazio",), "#1e140c") if False else None
    luz_janela(c, 390, 150, 150, "#9ab8e8", 0.45, prof=90)
    lampiao(c, 70, 40, "#ffcf80", 20, 0.35); lampiao(c, 700, 40, "#ffcf80", 20, 0.35)
    P(c, rect(470, 196, 560, 200), "#1e140c", ld=(0, -1), tones=3)


def t_chao(c):
    chaos.tabuas(c, "#3a2a1c", seed=5, tile=280, haze=("#08121a", 0.45, 50))
    tapete_tema(c, 354, 430, 330, 720, "xadrez", "#7a2a2a", "#d8c8a0", "#2a1414", franjas="#c8b890")
    luar_piso(c, [(300, YH + 4), (460, YH + 4), (560, 440), (260, 440)], (150, 190, 255), 0.16)
    desgaste_piso(c, "#05080c", 0.3, seed=5)
    sombra_chao(c, [(230, GY + 6, 230), (780, GY + 8, 80), (960, GY + 8, 34)])


def t_meio(c):
    L = c.L
    ty = mesa(c, 230, GY + 6, w=230, h=44, tampo="#4a3424", perna="#1e140c")
    F(c, rect(170, ty - 12, 200, ty - 2), "#6a6a72"); F(c, line([(215, ty - 3), (250, ty - 3)], 3), "#8a8a96")
    pergaminho(c, 270, ty - 1, 26)
    lampiao(c, 160, ty - 10, "#ffcf80", 0, 0.45)
    cadeira(c, 350, GY + 6, -1, "#4a3424", 60)
    lenha_pilha(c, 780, GY + 8, 80, 40)
    machado_toco(c, 880, GY + 8)
    barril(c, 960, GY + 8, 28, 36, "#3a2a1c")
    caixote(c, 700, GY + 8, 34, 28, "#4a3424")
    remo_par(c, 640, GY + 8, 96)
    vara_pesca(c, 990, GY + 8, 90, -1)
    cooler(c, 580, GY + 8, 40, 28)
    miudeza(c, "caneca", 300, ty - 0, "#c8c0b0"); miudeza(c, "frasco", 140, ty, "#d8ff90"); miudeza(c, "papel", 215, ty - 4, s=0.8)
    P(c, rrect(980, GY - 12, 1020, GY + 8, 4), "#3a2a1c", ld=(-0.5, -0.8), tones=3) if False else None
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_mata(c, 5)
    frente_particulas_luz(c, 10, "#c8e0ff", seed=9, k=(0.06, 0.12))


# ================================================================================================ LAZER: cais do lago
def l_longe(c):
    _ceu_lago(c, 5)


def l_fundo(c):
    L = c.L
    mar(c, 220, 300, "#1e3a58", "#06101a", seed=5, sol=(300, "#eaf0e0"), espuma="#8ab0c0")
    ceus.arvores_silh(c, 224, "#050e16", n=18, h=(80, 170), larg=(30, 50), tipo="pinheiro", seed=7)
    cabana(c, 580, 234, 120, 80, "#2a2018", "#14100c", "#ffd890")
    cabana(c, 120, 238, 90, 60, "#2a2018", "#14100c", None)
    nevoa(c, (230, 270), "#8ab0b8", 0.2, 80, 100, 16, 768)
    # chamas de tochas ao longo da margem e luzes das cabanas refletindo no lago
    for x in (60, 330, 470, 700):
        lampiao(c, x, 270, "#ffcf80", 0, 0.3)
        F(c, rect(x - 1, 280, x + 1, 304), "#2a1e14")
    luz_janela(c, 340, 110, 160, "#c8d8e8", 0.5, solar=False, prof=140)
    c.L.glow(580, 270, 60, hx("#ffd890"), 0.35, ry=20)


def l_chao(c):
    chaos.terreno(c, "#1e3a38", "#142a2a", "musgo", seed=11, amp=12, rim="#4a6a68", tufos="#3a6a58", bias=0.0)
    chaos.poca(c, 380, 424, 330, 18, cor="#1e3a58", brilho="#c8d8e0", seed=5)
    chao_detalhes(c, "folhas", seed=11, cor="#2a3a2a", cor2="#4a5a3a", n=0.9)
    desgaste_piso(c, "#050a0c", 0.2, seed=11)
    sombra_chao(c, [(830, GY + 10, 380), (90, GY + 6, 80)])


def l_meio(c):
    L = c.L
    pier(c, 640, 1010, GY + 10, "#3a2a1c", 34)
    for x in (700, 850, 980):
        F(c, rect(x, GY - 36, x + 5, GY + 10), "#2a1e14")
    lampiao(c, 702, GY - 40, "#ffcf80", 0, 0.45)
    canoa(c, 300, 418, 110, "#3a2a1c")
    arvore(c, 90, GY + 6, 250, "pinheiro", "#1a120c", "#0e2a22", None, largura=70, seed=3)
    junco(c, 460, GY + 14, 6, 64, "#1e4a3a", "#3a2a1c"); junco(c, 520, GY + 18, 5, 52, "#1e4a3a", "#3a2a1c")
    rock(L, 580, GY + 12, 24, 10, "#3a4048", 3)
    caixote(c, 780, GY - 8, 30, 24, "#3a2a1c")
    vara_pesca(c, 760, GY - 6, 80, 1)
    cooler(c, 940, GY - 6, 36, 24, "#a83a2a")
    miudeza(c, "garrafa", 900, GY - 6, "#3a7a4a", 0.9)
    lampiao(c, 850, GY - 40, "#ffcf80", 0, 0.35)
    toras_assento(c, 400, GY + 10, 50, "#3a2a1c")
    F(c, ell(470, GY + 10, 6, 2), "#c8ffe0") if False else None
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_mata(c, 6)
    frente_particulas_luz(c, 10, "#c8e0ff", seed=9, k=(0.06, 0.12))


# ================================================================================================ CASA: cabine com lareira
def c_longe(c):
    _ceu_lago(c, 7)


def c_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#4a3424", larg=26, seed=7, horizontal=True)
    arq.teto_escuro(c, 80, 0.6)
    arq.janela(c, 90, 80, 220, 100, estilo="retangular", cor="#1e140c", vidro=None, grade=True, peitoril=True)
    cervo_cabeca(c, 560, 70)
    P(c, rect(430, 150, 690, 158), "#1e140c", ld=(0, -1), tones=3)
    for k in range(5):
        F(c, rect(440 + k * 48, 126, 462 + k * 48, 150), ["#8a8a96", "#a83a2a", "#6a8a5a", "#c8a050", "#4a6a8a"][k])
    for x in (20, 250, 700, 744):
        arq.pilastra(c, x - 6, 0, 345, 14, cor="#1e140c")
    lampiao(c, 340, 80, "#ffcf80", 80, 0.4)
    arq.rodape(c, 322, 345, "#1e140c")
    lambril(c, 280, 345, "#2a1e14", "painel", topo="#4a3424", seed=3, passo=96)
    friso_topo(c, 0, 10, "#1e140c", "#7a5a30", dentes=False)
    luz_janela(c, 155, 150, 110, "#9ab8e8", 0.35, prof=80)
    quadro_cortica(c, 270, 90, 350, 150, "#a83a2a", seed=9)
    ferramentas_parede(c, 410, 190, "#8a8a96", "#5a3a22") if False else None
    rede_pesca(c, 20, 80, 240, 40) if False else None
    P(c, rect(40, 186, 74, 200), "#1e140c", ld=(0, -1), tones=3)
    miudeza(c, "frasco", 56, 186, "#d8ff90"); miudeza(c, "pote", 68, 186)
    cantil(c, 740, 90) if False else None


def c_chao(c):
    chaos.tabuas(c, "#3a2a1c", seed=8, tile=280, haze=("#08121a", 0.45, 50))
    luar_piso(c, [(60, YH + 4), (200, YH + 4), (260, 440), (30, 440)], (150, 190, 255), 0.14)
    c.L.shade_add(ell(560, 400, 200, 30), (255, 140, 50), 0.22)
    desgaste_piso(c, "#05080c", 0.3, seed=8)
    sombra_chao(c, [(130, GY + 8, 150), (760, GY + 8, 60), (880, GY + 8, 70)])


def c_meio(c):
    L = c.L
    lareira(c, 560, 345, 190, 160, "#ff9040", "#5a5a60", "BRASA")
    pele_urso(c, 420, GY + 22, 70, 14, "#4a3222")
    beliche(c, 130, GY + 8, 150, "#6a4a2c", "#7a2a2a", "#2a4a6a")
    cadeira_balanco(c, 760, GY + 8, "#5a3a22", "#6a2a2a")
    lenha_pilha(c, 880, GY + 8, 70, 36)
    barril(c, 960, GY + 8, 26, 32, "#3a2a1c")
    mesa(c, 330, GY + 8, w=70, h=30, tampo="#4a3424", perna="#1e140c") if False else None
    miudeza(c, "livro", 130, GY - 66, "#a83a3a", 1.0) if False else None
    planta_vaso(c, 1000, GY + 8, 44, "samambaia", "#3a2a1c", "#1e5a3a", "#3a8a5a")
    remo_par(c, 330, GY + 8, 86)
    miudeza(c, "caneca", 640, GY - 8, "#c8c0b0") if False else None
    lampiao(c, 650, GY - 20, "#ffcf80", 0, 0.3) if False else None
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_mata(c, 7)
    frente_particulas_luz(c, 10, "#ffb060", seed=9, k=(0.06, 0.12))


# ================================================================================================ COMER: refeitório do acampamento
def m_longe(c):
    _ceu_lago(c, 9)


def m_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 304, "#050e16", n=14, h=(120, 220), larg=(40, 64), tipo="pinheiro", seed=9)
    cabana(c, 150, 304, 150, 100, "#2a2018", "#14100c", "#ffd890")
    cabana(c, 640, 304, 140, 94, "#2a2018", "#14100c", "#ffd890")
    lamparinas_cordao(c, 0, 768, 70, 12, 22, "#ffcf70", 0.3)
    nevoa(c, (290, 320), "#8ab0b8", 0.2, 80, 100, 16, 768)
    P(c, rect(300, 262, 470, 304), "#2a2018", ld=(0, -1), tones=3, grain=0.3, seed=2)
    F(c, rect(300, 262, 470, 266), "#14100c")
    for x in range(310, 470, 40):
        c.L.glow(x, 276, 22, hx("#ffcf70"), 0.4); F(c, rect(x - 8, 272, x + 8, 286), "#ffd890")
    luz_janela(c, 385, 276, 120, "#ffd890", 0.4, prof=60)
    luz_janela(c, 360, 90, 150, "#c8d8e8", 0.4, prof=140)


def m_chao(c):
    chaos.terreno(c, "#1e3a38", "#142a2a", "musgo", seed=12, amp=10, rim="#4a6a68", tufos="#3a6a58", bias=0.0)
    chaos.pedras_caminho(c, 408, 80, 960, 62, "#4a5a5a", seed=3)
    chao_detalhes(c, "folhas", seed=12, cor="#2a3a2a", cor2="#4a5a3a", n=0.8)
    c.L.shade_add(ell(780, 408, 170, 28), (255, 140, 50), 0.26)
    desgaste_piso(c, "#050a0c", 0.2, seed=12)
    sombra_chao(c, [(400, GY + 8, 290), (780, GY + 10, 90), (100, GY + 8, 40)])


def m_meio(c):
    L = c.L
    ty = mesa_piquenique(c, 400, GY + 8, 280, "#5a4028")
    for x in (320, 400, 480):
        F(c, ell(x, ty + 2, 10, 3), "#9aa0a8")
    lampiao(c, 400, ty - 8, "#ffcf80", 0, 0.45)
    banco(c, 310, GY + 12, 150, "#4a3424") if False else None
    fogueira(c, 780, GY + 8, 48, "#ff9a40", 0.85, 60)
    toras_assento(c, 700, GY + 10, 54, "#4a3424"); toras_assento(c, 860, GY + 10, 54, "#4a3424")
    for dx in (-10, 12):
        F(c, line([(780 + dx * 2, GY - 4), (780 + dx * 4, GY - 44)], 1), "#5a4028")
        F(c, ell(780 + dx * 4, GY - 46, 3, 3), "#f4f0e8")
    barril(c, 100, GY + 8, 30, 40, "#3a2a1c"); caixote(c, 150, GY + 8, 34, 28, "#4a3424")
    cooler(c, 230, GY + 8, 40, 28, "#2a6aa8")
    vara_pesca(c, 1000, GY + 8, 76, -1)
    miudeza(c, "caneca", 350, ty, "#c8c0b0"); miudeza(c, "pote", 440, ty); miudeza(c, "pao", 440, ty) if False else None
    lampiao(c, 990, GY - 60, "#ffcf80", 0, 0.3) if False else None
    miudeza(c, "papel", 580, GY + 12)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_mata(c, 8)
    frente_particulas_luz(c, 12, "#ffb060", seed=9, k=(0.06, 0.12))


_NOI = ("#04081A", "#2A4A68")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_NOI, luz=("#FFD890", "#04081A"),
                    emissores=[emissor("BRILHO", 18, 0, 60, 1024, 370, "#FFD890", tam=1.2, periodo=6),
                               emissor("VAPOR", 8, 0, 300, 1024, 400, "#8AB0B8", tam=2.0, periodo=8, alfa=0.2)],
                    vivos=[vivo("FEIXE", "FUNDO", 330, 80, a=120, b=250, cor="#C8D8E8", n=1, alfa=0.16, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOI, luz=("#C8D8E8", "#04081A"),
                 emissores=[emissor("VAPOR", 12, 0, 300, 1024, 420, "#8AB0B8", tam=2.2, periodo=8, alfa=0.25),
                            emissor("VAGALUME", 10, 24, 200, 1000, 400, "#C8FFE0", "#8AFFC0", tam=1.3, periodo=12, frente=True)],
                 vivos=[vivo("NUVENS", "FUNDO", 0, 220, a=768, b=60, cor="#8AB0B8", n=3, alfa=0.3, seed=5, periodo=60),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFE8FF", n=26, alfa=0.9, seed=2),
                        vivo("PASSAROS", "LONGE", 0, 100, a=3.0, b=90, cor="#050E16", n=2, alfa=1.0, seed=4)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#4A3424", "#3A2A1C"), luz=("#FF9A50", "#04081A"),
                emissores=[emissor("FAISCA", 12, 500, 280, 620, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                           emissor("BRILHO", 16, 0, 60, 1024, 370, "#FFD890", tam=1.2, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 90, 80, a=100, b=250, cor="#C8D8E8", n=1, alfa=0.15, seed=3),
                       vivo("COLUNA", "MEIO", 560, 220, a=60, b=12, cor="#8A8078", n=4, alfa=0.16, seed=6, periodo=6)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_NOI, luz=("#FF9A50", "#04081A"),
                 emissores=[emissor("FAISCA", 14, 740, 280, 820, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("VAPOR", 10, 0, 300, 1024, 420, "#8AB0B8", tam=2.2, periodo=8, alfa=0.22),
                            emissor("VAGALUME", 8, 24, 200, 1000, 400, "#C8FFE0", "#8AFFC0", tam=1.3, periodo=12, frente=True)],
                 vivos=[vivo("COLUNA", "MEIO", 780, 320, a=90, b=14, cor="#9A9288", n=6, alfa=0.2, seed=6, periodo=5),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFE8FF", n=26, alfa=0.9, seed=4)]),
}
