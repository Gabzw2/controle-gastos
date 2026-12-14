"""Tema PATO PIRATA: Trabalho = conves com leme e mapas; Lazer = praia de ilha com bau enterrado; Casa = cabine do capitao com rede;
Comer = taverna do porto."""
from __future__ import annotations

import math
import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import tronco_gigante, montanha_ouro
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Pirata"
PAL = dict(pedra="#4a4038", pedra_claro="#7a6a58", piso="#c8a868", madeira="#5a3c28", metal="#3a3c48", ouro="#d8aa44",
           luz="#ffcf80", luz2="#ff9a40", tecido="#8a2a2a", neblina="#c87a50", folha="#2a7a3a", folha2="#4aa850")


def _ceu_poente(c, mar_y=262):
    ceus.degrade(c, [(0, "#3a3a7a"), (90, "#9a5a8a"), (170, "#e8805a"), (mar_y - 8, "#ffc070"), (mar_y, "#ffb060"), (448, "#3a6a98")])
    ceus.nuvens(c, [(90, 90, 70, 12, "#d8708a"), (330, 130, 80, 14, "#f09a70"), (450, 70, 50, 10, "#c0608a")], seed=4)
    ceus.astro(c, 250, mar_y - 20, 22, "#fff0b0", brilho=0.9, seed=2)
    c.L.paint_v(rect(0, mar_y, 512, 448), hx("#e89060"), hx("#2a4a80"), y0=mar_y, y1=448)
    rng = np.random.default_rng(3)
    for _ in range(70):
        x = rng.uniform(0, 512); y = rng.uniform(mar_y + 2, 440)
        c.L.fill(line([(x, y), (x + rng.uniform(6, 30) * (0.4 + (y - mar_y) / 150), y)], 1), hx("#ffd89a") if abs(x - 250) < 60 else hx("#6a8ab8"))
    c.L.glow(250, mar_y + 20, 60, hx("#ffd080"), 0.6, ry=24)
    barco_silh(c, 400, mar_y + 6, 70, 50, "#3a2a4a", 2)
    barco_silh(c, 110, mar_y + 2, 40, 30, "#4a3a5a", 1)


def _frente_cordame(c, seed=3, lado=True):
    rng = np.random.default_rng(seed)
    for x in (30, 1250):
        F(c, rect(x - 8, 0, x + 8, 448), "#1e1208")
        c.L.paint(rect(x - 8, 0, x + 8, 448), hx("#2a1a10"), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    for (x0, x1) in ((30, 240), (1250, 1020)):
        F(c, line([(x0, 6), (x1, 110), ], 3), "#1a1208")
        F(c, line([(x0, 70), (x1, 200)], 2), "#1a1208")
    for k in range(18):
        x = rng.uniform(0, 1280); y = rng.uniform(40, 440)
        c.L.glow(x, y, rng.uniform(3, 6), hx("#ffd890"), rng.uniform(0.1, 0.25))
    for x in (110, 1170):
        c.L.paint(ell(x, 470, 70, 40), hx("#1a1208"), ld=(0, -1), tones=3, grain=0.3, seed=int(x))


# ================================================================================================ TRABALHO: convés
def t_longe(c):
    _ceu_poente(c)


def t_fundo(c):
    L = c.L
    # velas grandes sobre o mar e amurada
    mar(c, 215, 300, "#d89060", "#305a88", seed=2, sol=(380, "#ffc880"))
    barco_silh(c, 120, 226, 60, 40, "#4a3a5a", 1)
    ceus.nuvens(c, [(420, 40, 60, 10, "#f09a70")], seed=2)
    mastro(c, 130, 0, 300, 14, "#4a2e1c")
    vela(c, 130, 26, 168, 150, "#e8d0a8", bojo=14, seed=1, emblema="caveira")
    vela(c, 130, 176, 270, 190, "#dcc498", bojo=12, seed=2)
    mastro(c, 600, 0, 300, 14, "#4a2e1c", ninho=True)
    vela(c, 600, 40, 180, 170, "#e8d0a8", bojo=14, seed=3)
    vela(c, 600, 186, 270, 200, "#dcc498", bojo=10, seed=4)
    for x0, x1 in ((130, 0), (130, 300), (600, 440), (600, 768)):
        cordas(c, [(x0, 8), (x1, 296)], "#2a1a10", 1)
    balaustrada(c, 0, 768, 300, 30, "#4a2e1c", 20)
    bandeira_pirata(c, 600, 2, 50, 30, haste=0)
    # cordame de gurupes e painel de bandeiras de sinal na amurada
    for k in range(10):
        co = ["#d83a3a", "#e8c040", "#2a6ac0", "#f0e8d0", "#2a8a4a"][k % 5]
        F(c, poly([(300 + k * 14, 150), (312 + k * 14, 150), (312 + k * 14, 164), (306 + k * 14, 160), (300 + k * 14, 164)]), co) if False else None
    cordas(c, [(250, 150), (360, 164), (470, 150)], "#2a1a10", 1) if False else None
    lanterna_cranio(c, 350, 120) if False else None
    for k in range(9):
        co = ["#d83a3a", "#e8c040", "#2a6ac0", "#f0e8d0", "#2a8a4a"][k % 5]
        x0 = 280 + k * 20; yy = 140 + 8 * math.sin(k * 0.7)
        F(c, poly([(x0, yy), (x0 + 14, yy), (x0 + 14, yy + 12), (x0 + 7, yy + 8), (x0, yy + 12)]), co)
    F(c, line([(270, 134), (300, 146), (360, 152), (420, 146), (460, 134)], 1), "#2a1a10")
    luz_janela(c, 380, 200, 200, "#ffc880", 0.55, solar=True, prof=140)


def t_chao(c):
    chaos.tabuas(c, "#8a6038", seed=5, tile=220)
    c.L.shade_add(rect(0, YH, 1024, YH + 30), (40, 20, 10), 0.35)
    for x in (300, 560, 820):
        c.L.shade_add(line([(x, YH + 4), (x - 14, 440)], 1), (20, 10, 5), 0.3)
    desgaste_piso(c, "#201006", 0.28, seed=5)
    c.L.shade_add(ell(900, 410, 120, 22), (255, 200, 120), 0.1)
    sombra_chao(c, [(270, GY + 2, 200), (800, GY + 6, 70), (110, GY + 6, 60), (940, GY + 6, 60), (60, GY + 8, 40)])


def t_meio(c):
    L = c.L
    ty = mesa(c, 270, GY + 2, w=190, h=40, tampo="#6a4428", perna="#3a2616")
    mapa_parede(c, 220, ty - 6, 76, 14, "#e0cc98")
    F(c, ell(330, ty - 2, 9, 3), "#d8aa44"); F(c, rect(325, ty - 10, 335, ty - 2), "#c8a020")  # bussola/caneca
    calice(c, 220, ty + 1, "#c89a3a", "#8a1e3a")
    cadeira(c, 380, GY + 2, -1, "#5a3c28", 62)
    leme(c, 800, GY + 6, 30, "#6a4428", "#d8aa44")
    canhao(c, 110, GY + 6, 1, w=52)
    canhao(c, 940, GY + 6, -1, w=52)
    barril(c, 650, GY + 4, 28, 36, "#5a3c28")
    barril(c, 680, GY + 4, 24, 30, "#4a3020")
    bau(c, 60, GY + 8, 40, 28, "#5a3c28", "#d8aa44")
    ancora(c, 960, GY + 10, 56)
    lanterna_pedra(c, 560, GY + 2, 40, "#6a5a40", "#ffcf80", 0.4)
    corda_rolo(c, 470, GY + 8, 14); balas_pilha(c, 160, GY + 8, 3); balas_pilha(c, 900, GY + 8, 3)
    papagaio(c, 700, GY - 18) if False else None
    miudeza(c, "garrafa", 300, ty, "#6a2a3a", 0.9) if False else None
    garrafa_mensagem(c, 240, ty - 4); miudeza(c, "cranio", 214, ty, "#e8e0d0", 0.9)
    papagaio(c, 560, GY - 26)
    F(c, line([(560, GY - 10), (560, GY + 6)], 2), "#4a3022"); P(c, rect(548, GY + 4, 572, GY + 8), "#4a3022", ld=(0, -1), tones=3)
    miudeza(c, "moeda", 400, GY + 12); miudeza(c, "papel", 520, GY + 14, s=0.8)
    luz_janela(c, 800, 320, 70, "#ffc060", 0.45)
    luz_janela(c, 250, 300, 60, "#ffd890", 0.35)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_cordame(c, 5)
    frente_particulas_luz(c, 10, "#ffd890", seed=9, k=(0.08, 0.16))


# ================================================================================================ LAZER: praia
def l_longe(c):
    _ceu_poente(c, 250)


def l_fundo(c):
    mar(c, 222, 300, "#e89060", "#2a5a88", seed=6, sol=(300, "#ffc880"))
    # ilhota e navio ancorado
    c.L.fill(ell(560, 226, 80, 20), hx("#2a4a3a")); c.L.fill(ell(560, 214, 50, 20), hx("#3a5a3a"))
    for x in (540, 570, 588):
        palmeira(c, x, 232, 50, 0.1, "#4a3a2a", "#1e4a30", "#2a5a3a", seed=x)
    barco_silh(c, 190, 232, 110, 70, "#2a2038", 2, "#3a2a48")
    bandeira_pirata(c, 190, 150, 24, 14, haste=20)
    # areia ao fundo
    c.L.fill(poly([(0, 300), (0, 276), (240, 290), (420, 278), (768, 296), (768, 300)]), hx("#e8c888"))
    nevoa(c, ys=(290, 300), cor="#ffe0c0", k=0.14, passo=100, raio=110, ry=8, x1=768)
    luz_janela(c, 300, 190, 220, "#ffc880", 0.6, solar=True, prof=160)
    for x in (30, 720):
        palmeira(c, x, 304, 70, 0.1, "#4a3a2a", "#1e4a30", "#2a5a3a", seed=x)


def l_chao(c):
    chaos.terreno(c, "#e0bc80", "#d0a870", "areia", seed=7, amp=10, rim="#f8e8b8", bias=0.7)
    chaos.poca(c, 150, 424, 160, 12, cor="#4a98c0", brilho="#e8faff", seed=2)
    chaos.poca(c, 900, 430, 120, 10, cor="#4a98c0", brilho="#e8faff", seed=5)
    chao_detalhes(c, "areia", seed=7, n=1.3)
    sombra_chao(c, [(100, GY + 6, 70), (960, GY + 6, 70), (790, GY + 6, 56), (300, GY + 8, 50)])


def l_meio(c):
    L = c.L
    palmeira(c, 100, GY + 6, 230, 0.2, seed=3)
    palmeira(c, 960, GY + 6, 250, -0.22, seed=4)
    palmeira(c, 190, GY + 4, 150, 0.15, "#6a4a2c", "#2a7a3a", "#4aa850", seed=9)
    bau_enterrado(c, 790, GY + 6, 46)
    ancora(c, 300, GY + 8, 52)
    rock(L, 860, GY + 8, 30, 14, "#8a8a7a", 3)
    rock(L, 450, GY + 12, 24, 10, "#a89a8a", 5)
    F(c, ell(700, GY + 10, 6, 2), "#e8d0c0"); F(c, ell(715, GY + 12, 5, 2), "#e8a0a0")
    # estrela-do-mar e bandeira na areia
    F(c, line([(600, GY + 8), (600, GY - 40)], 2), "#4a3022"); bandeira_pirata(c, 600, GY - 44, 28, 17, haste=0)
    pilha_moedas(c, 860, GY + 22, 40, 18) if False else None
    lampiao(c, 700, GY - 20, "#ffcf80", 0, 0.4); F(c, line([(700, GY - 8), (700, GY + 10)], 2), "#4a3022")
    garrafa_mensagem(c, 380, GY + 14); corda_rolo(c, 640, GY + 12, 12)
    fogueira(c, 450, GY + 12, 24, "#ff9a40", 0.5, 30) if False else None
    papagaio(c, 230, GY - 100) if False else None
    miudeza(c, "cranio", 740, GY + 12, "#e8e0d0", 0.9)
    toras_assento(c, 330, GY + 12, 40, "#6a4a2c")
    luz_janela(c, 700, 360, 60, "#ffd890", 0.4)
    pix.outline(L, 0.3)


def l_frente(c):
    rng = np.random.default_rng(6)
    for x, h in ((60, 300), (1230, 320)):
        palmeira(c, x, 470, h, 0.3 if x < 600 else -0.3, "#1e1208", "#12301a", "#1a4020", seed=int(x))
    for _ in range(18):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(40, 440), rng.uniform(3, 6), hx("#ffd890"), rng.uniform(0.1, 0.22))
    frente_folhas(c, "#12301a", "#1a4020", seed=6, alto=True, baixo=False, lados=False)


# ================================================================================================ CASA: cabine do capitão
def c_longe(c):
    _ceu_poente(c, 270)


def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#4a2e1c", larg=22, seed=8)
    arq.teto_escuro(c, 70, 0.55)
    for x in (50, 330, 610):
        pass
    # janelas de popa (vitral) mostrando o mar
    for x0 in (260, 340, 420):
        arq.janela(c, x0, 80, 250, 52, estilo="arco", cor="#c89a3a", vidro=None, grade=True)
    # prateleira com garrafas e mapas
    P(c, rect(40, 150, 200, 156), "#3a2616", ld=(0, -1), tones=3)
    for k in range(6):
        F(c, rect(52 + k * 24, 126, 60 + k * 24, 150), ["#2a6a4a", "#6a2a3a", "#2a4a6a"][k % 3])
    mapa_parede(c, 60, 180, 84, 60)
    mapa_parede(c, 610, 100, 70, 52, "#d8c490")
    bandeira_pirata(c, 660, 175, 40, 26, haste=0)
    arq.rodape(c, 322, 345, "#2a1a10")
    F(c, line([(0, 0), (768, 0)], 1), "#1a1008")
    friso_topo(c, 0, 12, "#2a1a10", "#c89a3a", dentes=False)
    lambril(c, 276, 345, "#3a2212", "painel", topo="#6a4428", seed=3, passo=96)
    espadas_cruzadas(c, 140, 270 - 60, 54) if False else None
    espadas_cruzadas(c, 470, 100, 54)
    luz_janela(c, 340, 170, 170, "#ffb860", 0.55, solar=True, prof=100)
    prateleira(c, 30, 252, 100, ("garrafa", "cranio", "livro"), "#3a2212")
    lanterna_cranio(c, 700, 230)


def c_chao(c):
    chaos.tabuas(c, "#6a4428", seed=6, tile=260)
    tapete_tema(c, 336, 440, 270, 770, "mapa", "#9a3a2a", "#d8aa44", "#3a1008", franjas="#d8c890")
    desgaste_piso(c, "#1a0c06", 0.26, seed=6)
    sombra_chao(c, [(420, GY + 4, 50), (330, GY + 6, 40), (760, GY + 4, 200), (900, GY + 4, 50), (80, GY + 8, 30), (165, GY + 2, 160)])


def c_meio(c):
    L = c.L
    rede_dormir(c, 70, 260, 232, 24, "#d8c8a0")
    F(c, rect(66, 214, 70, 340), "#3a2616"); F(c, rect(258, 214, 262, 340), "#3a2616")
    ty = mesa(c, 760, GY + 4, w=210, h=42, tampo="#5a3c28", perna="#2a1a10")
    esfera_armilar(c, 720, ty - 14, 16, "#d8aa44", "#58d8ff", "#8a6a30")
    mapa_parede(c, 770, ty - 2, 60, 6, "#e0cc98")
    calice(c, 840, ty + 1, "#c89a3a", "#8a1e3a")
    cadeira(c, 900, GY + 4, -1, "#5a3c28", 64)
    bau(c, 420, GY + 4, 44, 30, "#4a2e1c", "#d8aa44", ouro=False)
    bau(c, 330, GY + 6, 34, 24, "#5a3c28", "#c89a3a")
    lustre(c, 512, 112, 36, "#8a6a30", "#ffcf70", 5, 112)
    barril(c, 80, GY + 8, 26, 34, "#5a3c28")
    pilha_moedas(c, 480, GY + 8, 40, 16) if False else None
    papagaio(c, 640, GY - 52) if False else None
    garrafa_mensagem(c, 850, ty - 4)
    miudeza(c, "vela", 800, ty); miudeza(c, "papel", 890, ty - 2)
    balas_pilha(c, 1000, GY + 8, 3)
    corda_rolo(c, 580, GY + 8, 13)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_cordame(c, 7)
    frente_particulas_luz(c, 10, "#ffb860", seed=9, k=(0.08, 0.16))


# ================================================================================================ COMER: taverna do porto
def m_longe(c):
    ceus.degrade(c, [(0, "#0a1030"), (200, "#1a2a58"), (300, "#2a3a68"), (448, "#10183a")])
    ceus.estrelas(c, 120, 260, ("#cfe0ff", "#ffffff"), grandes=3, seed=5)
    ceus.astro(c, 380, 90, 26, "#f0ecc8", brilho=0.7, seed=3)
    c.L.paint_v(rect(0, 280, 512, 448), hx("#1a2a58"), hx("#080e28"), y0=280, y1=448)
    c.L.glow(380, 300, 50, hx("#c8d8ff"), 0.4, ry=16)
    barco_silh(c, 150, 286, 90, 60, "#0a0e22", 2)
    barco_silh(c, 420, 288, 60, 44, "#0a0e22", 1)


def m_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, "#4a4038", bloco=15, seed=4, escurece_topo=0.5)
    arq.viga_teto(c, 0, 22, "#2a1a10", 112, 12)
    # janela com vista do porto
    arq.janela(c, 350, 70, 235, 64, estilo="arco", cor="#6a4a30", vidro=None)
    # prateleira de garrafas e canecas
    for y in (110, 170):
        P(c, rect(30, y, 190, y + 5), "#2a1a10", ld=(0, -1), tones=3)
        for k in range(9):
            F(c, rect(38 + k * 17, y - 22, 46 + k * 17, y), ["#2a6a4a", "#8a5a1e", "#2a4a6a", "#6a2a3a"][k % 4])
            F(c, rect(40 + k * 17, y - 30, 44 + k * 17, y - 22), "#2a1a10")
    # barris na parede ao fundo
    for x in (560, 610, 660):
        barril(c, x, 342, 34, 44, "#4a3020")
    barril(c, 585, 300, 30, 40, "#5a3c28")
    estandarte(c, 480, 60, 26, 80, "#2a2a30", "#d8aa44", "estrela") if False else None
    bandeira_pirata(c, 470, 40, 44, 28, haste=0)
    arq.rodape(c, 322, 345, "#2a1a10")
    friso_topo(c, 0, 10, "#1a1008", "#8a6a30", dentes=False) if False else None
    lambril(c, 282, 345, "#3a2616", "painel", topo="#6a4428", seed=3, passo=96)
    espadas_cruzadas(c, 300, 130, 50) if False else None
    quadro_moldura(c, 230, 90, 300, 150, "retrato", "#8a6a30") if False else None
    lanterna_cranio(c, 220, 200)
    luz_janela(c, 292, 150, 120, "#c8d8ff", 0.35, prof=80)
    prateleira(c, 690, 150, 70, ("caneca", "garrafa"), "#2a1a10")


def m_chao(c):
    chaos.tabuas(c, "#5a3c24", seed=9, tile=240)
    tapete_tema(c, 352, 436, 400, 700, "oval", "#6a2a22", "#c89a3a", "#2a0e0a")
    desgaste_piso(c, "#100804", 0.24, seed=9)
    c.L.shade_add(ell(860, 410, 150, 26), (255, 140, 60), 0.2)
    sombra_chao(c, [(560, GY + 6, 200), (330, GY + 6, 40), (135, GY + 6, 220)])


def m_meio(c):
    L = c.L
    lareira(c, 860, 345, w=150, h=140, cor_luz="#ff9040", pedra="#5a5048", tipo="BRASA")
    balcao_diner(c, 40, 250, GY + 6, "#5a3c28", "#3a2616", "#8a1e2a")
    for x in (80, 130, 180, 230):
        banqueta(c, x, GY + 8, "#6a2a2a")
    for x, col in ((70, "#c89a3a"), (150, "#c8c0a0"), (210, "#c89a3a")):
        calice(c, x, GY - 33, col, "#8a1e3a")
    jarra(c, 110, GY - 33, 14, "#6a8aa0")
    ty = mesa(c, 560, GY + 6, w=200, h=38, tampo="#6a4428", perna="#2a1a10")
    for x in (500, 560, 620):
        calice(c, x, ty + 1, "#c89a3a", "#a02a3a")
    assado(c, 560, ty + 2, 28)
    banco(c, 480, GY + 6, 70, "#4a3020"); banco(c, 650, GY + 6, 70, "#4a3020")
    barril(c, 330, GY + 6, 30, 40, "#4a3020")
    lustre(c, 330, 92, 40, "#2a2a30", "#ffd070", 6, 92)
    papagaio(c, 300, GY - 52) if False else None
    espadas_cruzadas(c, 700, GY - 120, 50) if False else None
    pilha_moedas(c, 580, ty + 2, 34, 10) if False else None
    miudeza(c, "cartas", 600, ty - 0); miudeza(c, "dado", 520, ty - 0) if False else None
    miudeza(c, "garrafa", 440, GY - 33, "#2a6a4a", 0.9) if False else None
    balas_pilha(c, 720, GY + 8, 3) if False else None
    corda_rolo(c, 1000, GY + 8, 12)
    papagaio(c, 760, GY - 70) if False else None
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_cordame(c, 8)
    frente_particulas_luz(c, 10, "#ff9a50", seed=9, k=(0.08, 0.16))


_POENTE = ("#E8805A", "#FFC070")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=("#9A5A8A", "#8A6038"), luz=("#FFC880", "#2A1830"),
                    emissores=[emissor("BRILHO", 34, 0, 160, 1024, 300, "#FFD89A", tam=1.5, periodo=6),
                               emissor("VENTO", 8, 0, 100, 1024, 300, "#FFE8C0", tam=1.4, periodo=7, alfa=0.5)],
                    vivos=[vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#3A2A3A", n=5, alfa=1.0, seed=4),
                           vivo("NUVENS", "LONGE", 0, 70, a=512, b=90, cor="#F09A70", n=3, alfa=0.6, seed=5, periodo=50),
                           vivo("FEIXE", "FUNDO", 330, 0, a=80, b=300, cor="#FFD890", n=1, alfa=0.14, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_POENTE, luz=("#FFC880", "#2A1830"),
                 emissores=[emissor("BRILHO", 40, 0, 200, 1024, 390, "#FFE8B0", tam=1.5, periodo=6),
                            emissor("FOLHA", 10, 0, 0, 1024, 200, "#4AA850", "#8AD070", tam=2.0, periodo=10),
                            emissor("VENTO", 8, 0, 100, 1024, 380, "#FFF0D0", tam=1.3, periodo=7, alfa=0.5)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=110, cor="#3A2A3A", n=6, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 70, a=512, b=90, cor="#F09A70", n=3, alfa=0.6, seed=6, periodo=50)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#9A5A8A", "#6A4428"), luz=("#FFC880", "#1E1018"),
                emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFD890", tam=1.4, periodo=6),
                           emissor("FAISCA", 6, 480, 80, 540, 130, "#FFD070", "#FF9030", tam=1.0, periodo=4)],
                vivos=[vivo("FEIXE", "FUNDO", 280, 90, a=120, b=250, cor="#FFC880", n=1, alfa=0.2, seed=3),
                       vivo("COLUNA", "MEIO", 800, 330, a=30, b=8, cor="#FFE8B0", n=3, alfa=0.1, seed=5, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#1A2A58", "#5A3C24"), luz=("#FF9A50", "#0A0A20"),
                 emissores=[emissor("FAISCA", 14, 800, 270, 920, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("BRILHO", 22, 0, 80, 1024, 370, "#FFD890", tam=1.3, periodo=6)],
                 vivos=[vivo("COLUNA", "MEIO", 860, 220, a=70, b=14, cor="#8A8078", n=5, alfa=0.18, seed=6, periodo=5),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFE8FF", n=30, alfa=0.9, seed=2)]),
}
