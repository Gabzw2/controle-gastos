"""Tema PATO (classico): lagoa de fazenda, celeiro.  Trabalho = dentro do celeiro (fardos, livro de contas);
Lazer = lagoa com salgueiro e pier; Casa = sala da casa de fazenda; Comer = mesa de piquenique diante do celeiro."""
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

NOME = "Pato"
PAL = dict(pedra="#8a8a7a", pedra_claro="#b8b8a0", piso="#6a9a3a", madeira="#7a4a2a", metal="#7a7a82", ouro="#e8c050",
           luz="#fff0b0", luz2="#ffb050", tecido="#c83a3a", neblina="#d8f0c0", folha="#4a9a3a", folha2="#7ac050")


def _ceu_fazenda(c, golden=True):
    ceus.degrade(c, [(0, "#5ab0e8"), (150, "#98d0f0"), (280, "#e0f0e0"), (448, "#c8e0a0")])
    ceus.nuvens(c, [(90, 80, 70, 20, "#ffffff"), (320, 120, 90, 24, "#ffffff"), (450, 60, 50, 14, "#ffffff")], seed=3)
    ceus.silhueta(c, 300, 40, 40, "#8ac070", "#6aa850", haze=0.45, haze_cor="#e8f4c8", seed=2)
    ceus.silhueta(c, 340, 30, 28, "#6aa848", "#4a8a3a", haze=0.2, haze_cor="#e8f4c8", seed=7)
    moinho(c, 420, 320, 90, "#e8e0d0", "#a84a3a", "#f8f0e0", 0.4)
    celeiro_fachada(c, 110, 340, 90, 56, "#a83a2a", "#5a4a44")


def _frente_capim(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1240):
        tronco_gigante(c, x, 460, 110, 460, seed=int(x))
    for x in (260, 700, 980):
        moita(c, x, 452, 76, 40, "#1e4a22", "#2a6a2e", seed=int(x))
    folhagem_frente(c, rng)
    for _ in range(22):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 6), hx("#fff0a0"), rng.uniform(0.1, 0.25))


def _frente_celeiro(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (24, 1256):
        c.L.paint(rect(x - 10, 0, x + 10, 448), hx("#3a1a10"), ld=(-1, 0), tones=3, grain=0.35, seed=x)
    for x in (130, 1150):
        c.L.paint(ell(x, 480, 84, 46), hx("#2a1a0c"), ld=(0, -1), tones=3, grain=0.3, seed=int(x))
        for k in range(6):
            F(c, line([(x - 60 + k * 24, 452), (x - 54 + k * 24, 420)], 1), "#8a7a38")
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 6), hx("#ffe890"), rng.uniform(0.1, 0.28))


# ================================================================================================ TRABALHO: celeiro
def t_longe(c):
    _ceu_fazenda(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#8a3a2a", larg=20, seed=4)
    arq.teto_escuro(c, 90, 0.6)
    for x in (20, 250, 520, 740):
        arq.pilastra(c, x, 0, 345, 14, cor="#5a2a1a")
    F(c, line([(0, 40), (768, 40)], 4), "#3a1a10")
    # grande abertura do celeiro (ve o campo)
    arq.arco(c, 384, 330, 250, 240, cor="#e8dcc0", espessura=10)
    # feno no sotao
    for k in range(6):
        fardo_feno(c, 80 + k * 38, 120, 34)
    for k in range(5):
        fardo_feno(c, 580 + k * 40, 120, 36)
    P(c, rect(40, 120, 300, 128), "#5a3a1a", ld=(0, -1), tones=3); P(c, rect(540, 120, 760, 128), "#5a3a1a", ld=(0, -1), tones=3)
    lanterna_papel(c, 260, 160, 10, "#ffcf70", fio=120, forca=0.4)
    lanterna_papel(c, 520, 160, 10, "#ffcf70", fio=120, forca=0.4)
    ferramentas_parede(c, 640, 210)
    arq.rodape(c, 322, 345, "#4a2a1a")
    friso_topo(c, 0, 12, "#3a1a10", "#c89a3a", dentes=False)
    lambril(c, 276, 345, "#5a2a1a", "painel", topo="#8a5a30", seed=3, passo=64)
    prateleira(c, 30, 250, 120, ("caneca", "ovo", "pote", "livro"), "#4a2a1a")
    prateleira(c, 610, 160, 120, ("vaso", "relogio", "caneca"), "#4a2a1a") if False else None
    quadro_moldura(c, 60, 180, 112, 224, "paisagem", "#8a5a30")
    quadro_moldura(c, 660, 90, 720, 140, "retrato", "#8a5a30") if False else None
    cata_vento(c, 700, 345, 0) if False else None
    luz_janela(c, 384, 180, 170, "#ffe8a0", 0.6, solar=True, prof=100)


def t_chao(c):
    chaos.tabuas(c, "#8a6a3a", seed=4, tile=260)
    chaos.terreno(c, "#c8a850", "#a88a3a", "terra", seed=8, amp=12, rim=None, bias=0.6) if False else None
    c.L.paint(ell(512, 398, 250, 26), hx("#d8b858"), ld=(0, -1), tones=3, grain=0.8, seed=6)
    c.L.shade_add(poly([(300, YH + 4), (470, YH + 4), (600, 440), (240, 440)]), (255, 232, 160), 0.2)
    for _ in range(0):
        pass
    chao_detalhes(c, "terra", seed=4, cor="#d8b048", n=0.8)
    desgaste_piso(c, "#3a1a08", 0.22, seed=4)
    sombra_chao(c, [(250, GY + 4, 190), (840, GY + 8, 130), (690, GY + 8, 40)])


def t_meio(c):
    L = c.L
    ty = mesa(c, 250, GY + 4, w=190, h=40, tampo="#8a5a30", perna="#4a2a1a")
    livro_aberto(c, 250, ty - 2, 44, luz="#ffe8a0", forca=0.35)
    pilha_livros(c, 190, ty + 2, 3, 24, seed=3)
    abajur(c, 310, ty + 2, 26, "#c83a3a", "#ffd070", 0.4)
    cadeira(c, 350, GY + 4, -1, "#8a5a30", 62)
    for k in range(3):
        fardo_feno(c, 790 + k * 38, GY + 8, 38)
    fardo_feno(c, 810, GY - 22, 36); fardo_feno(c, 850, GY - 22, 36)
    barril(c, 690, GY + 8, 28, 36, "#7a4a2a")
    caixote(c, 90, GY + 6, 36, 30, "#a87a48")
    # galinheiro-balde
    P(c, poly([(560, GY + 8), (570, GY - 14), (590, GY - 14), (600, GY + 8)]), "#8a8a96", ld=(-0.6, -0.5), tones=4)
    galinha(c, 470, GY + 10, 1); galinha(c, 620, GY + 12, -1, "#e8c890", "#d03a3a")
    carrinho_mao(c, 960, GY + 8) if False else None
    miudeza(c, "ovo", 540, GY + 14); miudeza(c, "caneca", 300, ty, "#c8c0b0") if False else None
    planta_vaso(c, 40, GY + 8, 44, "girassol", "#a8602a")
    miudeza(c, "garrafa", 214, ty - 0, "#e8f0f8", 0.9) if False else None
    miudeza(c, "papel", 150, GY + 12) if False else None
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_celeiro(c, 5)
    frente_particulas_luz(c, 14, "#ffe890", seed=9, k=(0.1, 0.22))


# ================================================================================================ LAZER: lagoa
def l_longe(c):
    _ceu_fazenda(c)


def l_fundo(c):
    ceus.arvores_silh(c, 300, "#4a8a3a", n=18, h=(80, 160), larg=(36, 60), seed=4, topo="#5aa84a")
    celeiro_fachada(c, 560, 300, 150, 100, "#a83a2a", "#5a4a44")
    silo(c, 650, 300, 28, 90)
    cerca(c, 60, 480, 304, 22, "#e8e0d0", 30)
    trigal(c, 0, 768, 300, 20, "#d8b048", seed=2)
    c.L.paint_v(rect(0, 290, 768, 304), hx("#6aa84a"), hx("#4a8a3a"), y0=290, y1=304)
    cata_vento(c, 40, 304, 80)
    for x in (260, 420):
        cabana(c, x, 304, 60, 40, "#a83a2a", "#5a4a44", None, False) if False else None
    nevoa(c, ys=(296, 308), cor="#f0f8e0", k=0.16, passo=100, raio=110, ry=10, x1=768)
    luz_janela(c, 384, 110, 200, "#fff4c0", 0.6, solar=True, prof=160)
    c.L.glow(384, 110, 80, hx("#fff4c0"), 0.5)
    luz_janela(c, 130, 300, 80, "#ffd070", 0.4)


def l_chao(c):
    chaos.terreno(c, "#6aa84a", "#4a8a3a", "grama", seed=7, amp=14, rim="#b0e080", bias=0.2)
    chaos.poca(c, 480, 418, 470, 44, cor="#2a88c0", brilho="#d8f4ff", seed=5)
    chaos.poca(c, 480, 422, 390, 30, cor="#3a98d0", brilho="#ffffff", seed=6)
    chao_detalhes(c, "grama", seed=7, cor="#fff0a0", n=1.3)
    for x in (300, 520, 420):
        c.L.shade_add(ell(x, 428, 90, 10), (255, 255, 255), 0.18)
    sombra_chao(c, [(110, GY + 4, 130), (800, GY + 18, 150)])


def l_meio(c):
    L = c.L
    arvore(c, 110, GY + 4, 280, "salgueiro", "#5a3a22", "#6aa850", "#8ac868", largura=150, seed=3)
    pier(c, 640, 960, GY + 18, "#8a6038", 18)
    for x in (760, 880):
        F(c, rect(x, GY - 6, x + 5, GY + 18), "#5a3a22")
    banco(c, 880, GY + 8, 56, "#8a6038") if False else None
    junco(c, 300, GY + 14, 7, 70); junco(c, 330, GY + 18, 5, 54); junco(c, 700, GY + 22, 6, 62)
    moita(c, 470, GY + 4, 40, 22, "#3a8a3a", "#5aa84a", flores="#fff0a0", seed=3)
    moita(c, 960, GY + 4, 40, 24, "#3a8a3a", "#5aa84a", flores="#ffd0e0", seed=4)
    canoa(c, 420, 418, 90, "#a8603a")
    rock(L, 560, GY + 12, 24, 10, "#8a8a7a", 3)
    for x, y in ((380, 420), (400, 424), (355, 428)):
        patinho(c, x, y, 1.0)
    colmeia(c, 560, GY + 12)
    lampiao(c, 760, GY - 30, "#ffd890", 0, 0.4)
    F(c, line([(760, GY - 18), (760, GY + 12)], 2), "#5a3a22")
    lampiao(c, 880, GY - 30, "#ffd890", 0, 0.4)
    F(c, line([(880, GY - 18), (880, GY + 12)], 2), "#5a3a22")
    cata_vento(c, 940, GY + 6, 50) if False else None
    miudeza(c, "papel", 700, GY + 22, "#ffffff") if False else None
    planta_vaso(c, 990, GY + 8, 40, "girassol", "#a8602a")
    galinha(c, 1000, GY + 12, -1) if False else None
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_capim(c, 6)
    frente_folhas(c, "#2a5a2a", "#3a7a3a", seed=6, alto=True, baixo=False, lados=False)


# ================================================================================================ CASA: sala da fazenda
def c_longe(c):
    _ceu_fazenda(c)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#e8d8a8", "#c8b078", seed=5, ruido=0.12, listras=34)
    arq.teto_escuro(c, 50, 0.3)
    arq.janela(c, 330, 70, 240, 110, estilo="retangular", cor="#ffffff", vidro=None, grade=True)
    cortina(c, 330, 440, 66, 246, "#c83a3a", "#ffffff", aberta=0.3)
    relogio_parede(c, 130, 110, 18)
    for (x, y) in ((570, 100), (610, 100), (650, 100)):
        P(c, rect(x - 14, y - 14, x + 14, y + 14), "#6a4428", ld=(-0.4, -0.8), tones=3)
        F(c, rect(x - 11, y - 11, x + 11, y + 11), ["#a8d078", "#e8b078", "#a8c8e8"][int(x) % 3])
    arq.rodape(c, 322, 345, "#8a5a30")
    lambril(c, 276, 345, "#8a5a30", "painel", topo="#c8a060", seed=3, passo=96)
    friso_topo(c, 0, 10, "#a87a48", "#c83a3a", dentes=False)
    prateleira(c, 470, 180, 100, ("vaso", "ovo", "pote"), "#8a5a30")
    prateleira(c, 40, 210, 70, ("livro", "caneca"), "#8a5a30")
    quadro_moldura(c, 50, 80, 110, 130, "paisagem", "#8a5a30")
    luz_janela(c, 385, 170, 150, "#fff0b0", 0.55, solar=True, prof=100)
    luz_janela(c, 120, 250, 90, "#ffc060", 0.5)
    luz_janela(c, 700, 262, 90, "#ff9a40", 0.55)
    quadro_grupo(c, 760, 70, ("paisagem", "retrato"), "#8a5a2a", 0.8) if False else None
    prateleira(c, 560, 230, 80, ("vaso", "livro"), "#6a4428") if False else None
    canto_teia(c, 12, 4, 1, 30)


def c_chao(c):
    chaos.tabuas(c, "#9a6a3a", seed=7, tile=260)
    tapete_tema(c, 352, 436, 250, 780, "oval", "#c8603a", "#e8c880", "#7a2a18")
    desgaste_piso(c, "#3a1a08", 0.2, seed=7)
    sombra_chao(c, [(180, GY + 6, 180), (760, GY + 6, 130), (640, GY + 8, 50)])


def c_meio(c):
    L = c.L
    cama(c, 180, GY + 6, 170, "#7a4a2a", "#c83a3a", "#f8f0e0", 40, dossel=False)
    lareira(c, 760, 345, 150, 150, "#ff9040", "#9a9a8a", "BRASA")
    cadeira_balanco(c, 640, GY + 8)
    cadeira_balanco(c, 880, GY + 8, almofada="#3a7a4a") if False else None
    barril(c, 960, GY + 8, 26, 32, "#7a4a2a") if False else None
    pilha_livros(c, 400, GY + 6, 4, 28, seed=3)
    jarra(c, 330, GY - 34, 16, "#6a8aa0")
    bau(c, 330, GY + 8, 40, 26, "#7a4a2a", "#e8c050")
    moita(c, 960, GY + 6, 34, 24, "#3a8a3a", "#5aa84a", flores="#ffd0e0", seed=2)
    planta_vaso(c, 40, GY + 8, 44, "girassol", "#a8602a") if False else None
    miudeza(c, "vela", 410, GY - 0) if False else None
    miudeza(c, "caneca", 330, GY - 34, "#e8e0d0") if False else None
    miudeza(c, "relogio", 340, GY - 38, "#6a4428") if False else None
    miudeza(c, "ovo", 560, GY + 12)
    galinha(c, 520, GY + 12, 1) if False else None
    miudeza(c, "livro", 330, GY - 32, "#3a5a8a")
    planta_vaso(c, 560, GY + 8, 46, "girassol") if False else None
    miudeza(c, "vela", 440, GY + 8, "#e8dcc0") if False else None
    sombra_chao(c, [(180, GY + 8, 90), (830, GY + 8, 60)])
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_celeiro(c, 7)
    frente_particulas_luz(c, 12, "#ffd890", seed=9, k=(0.1, 0.22))


# ================================================================================================ COMER: piquenique no celeiro
def m_longe(c):
    _ceu_fazenda(c)


def m_fundo(c):
    ceus.arvores_silh(c, 300, "#4a8a3a", n=12, h=(80, 150), larg=(36, 60), seed=6, topo="#5aa84a")
    celeiro_fachada(c, 200, 304, 260, 190, "#a83a2a", "#5a4a44")
    silo(c, 380, 304, 44, 160)
    silo(c, 430, 304, 36, 120)
    cerca(c, 480, 768, 306, 24, "#e8e0d0", 30)
    espantalho(c, 640, 306, 80)
    trigal(c, 470, 768, 302, 22, "#d8b048", seed=4)
    cata_vento(c, 600, 306, 70) if False else None
    colmeia(c, 560, 308) if False else None
    nevoa(c, ys=(296, 308), cor="#f0f8e0", k=0.14, passo=100, raio=110, ry=10, x1=768)
    luz_janela(c, 400, 90, 200, "#ffe8a0", 0.6, solar=True, prof=160)
    luz_janela(c, 280, 220, 110, "#ffe090", 0.55)
    luz_janela(c, 760, 262, 90, "#ffc060", 0.5)
    luz_janela(c, 560, 300, 80, "#ffd070", 0.4)


def m_chao(c):
    chaos.terreno(c, "#6aa84a", "#4a8a3a", "grama", seed=9, amp=12, rim="#b0e080", bias=0.2)
    chaos.pedras_caminho(c, 408, 60, 960, 66, "#c8b890", seed=2)
    chao_detalhes(c, "grama", seed=9, cor="#fff0a0", n=1.2)
    sombra_chao(c, [(520, GY + 6, 330), (120, GY + 8, 60), (890, GY + 8, 80)])


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 6, w=320, h=40, tampo="#8a5a30", perna="#4a2a1a", toalha="#c83a3a")
    for x in (430, 500, 580, 640):
        prato(c, x, ty + 1, 18, "#e8b040", "#f8f0e0")
    for x in (470, 600):
        jarra(c, x, ty, 16, "#e8f0f8")
    for x in (530, 560):
        fruta(c, x, ty + 3, 5, "#d03a3a", "#4a8a3a")
    pao(c, 400, ty + 3, 12)
    assado(c, 520, ty + 1, 30)
    banco(c, 410, GY + 10, 100, "#7a4a2a"); banco(c, 640, GY + 10, 100, "#7a4a2a")
    fardo_feno(c, 120, GY + 8, 40); fardo_feno(c, 120, GY - 18, 36)
    barril(c, 860, GY + 8, 30, 40, "#7a4a2a"); caixote(c, 920, GY + 8, 36, 30, "#a87a48")
    moita(c, 960, GY + 4, 40, 26, "#3a8a3a", "#5aa84a", flores="#fff0a0", seed=7)
    galinha(c, 250, GY + 12, 1); galinha(c, 300, GY + 14, -1, "#e8c890")
    carrinho_mao(c, 200, GY + 8) if False else None
    lampiao(c, 760, GY - 30, "#ffd890", 0, 0.4); F(c, line([(760, GY - 18), (760, GY + 12)], 2), "#5a3a22")
    miudeza(c, "ovo", 700, GY + 12); miudeza(c, "caneca", 480, ty, "#c8c0b0")
    planta_vaso(c, 1000, GY + 8, 40, "girassol", "#a8602a")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_capim(c, 8)
    frente_particulas_luz(c, 14, "#ffe890", seed=9, k=(0.1, 0.22))


_DIA = ("#5AB0E8", "#C8E0A0")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#8A3A2A", "#8A6A3A"), luz=("#FFE8A0", "#2A1A10"),
                    emissores=[emissor("BRILHO", 30, 0, 80, 1024, 370, "#FFE8A0", tam=1.5, periodo=6),
                               emissor("FOLHA", 10, 0, 0, 1024, 120, "#D8B848", "#F0D070", tam=1.6, periodo=9)],
                    vivos=[vivo("FEIXE", "FUNDO", 300, 40, a=110, b=300, cor="#FFF0B0", n=1, alfa=0.3, seed=3),
                           vivo("COLUNA", "MEIO", 250, 330, a=40, b=10, cor="#FFE8B0", n=4, alfa=0.14, seed=5, periodo=5)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=("#FFF0B0", "#1A3A1A"),
                 emissores=[emissor("FOLHA", 14, 0, 0, 1024, 200, "#6AA04A", "#A8D870", tam=2.0, periodo=10),
                            emissor("VAGALUME", 10, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True),
                            emissor("BRILHO", 40, 0, 120, 1024, 420, "#FFFFFF", tam=1.5, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A4A2A", n=5, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=5, periodo=45),
                        vivo("FEIXE", "FUNDO", 200, 0, a=70, b=300, cor="#FFF0B0", n=1, alfa=0.25, seed=2)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#E8D8A8", "#9A6A3A"), luz=("#FFE8A0", "#2A1A10"),
                emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFE8A0", tam=1.4, periodo=6),
                           emissor("FAISCA", 10, 700, 270, 820, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4)],
                vivos=[vivo("FEIXE", "FUNDO", 340, 70, a=100, b=270, cor="#FFF0B0", n=1, alfa=0.3, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_DIA, luz=("#FFF0B0", "#1A3A1A"),
                 emissores=[emissor("FOLHA", 12, 0, 0, 1024, 200, "#6AA04A", "#A8D870", tam=2.0, periodo=10),
                            emissor("VAGALUME", 10, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True),
                            emissor("BRILHO", 36, 0, 120, 1024, 400, "#FFFFFF", tam=1.5, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A4A2A", n=4, alfa=1.0, seed=6),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=7, periodo=45)]),
}
