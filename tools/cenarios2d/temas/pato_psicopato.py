"""Tema PSICOPATO: beco noir a noite, luz de poste, motel antigo.  Trabalho = beco sem saida com escada de incendio e lixeiras;
Lazer = estacionamento do motel com letreiro neon; Casa = quarto de motel; Comer = posto de beira de estrada com maquinas."""
from __future__ import annotations

import math
import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Psicopato"
PAL = dict(pedra="#3a3040", pedra_claro="#6a5a70", piso="#2a2a30", madeira="#4a3a32", metal="#6a6a72", ouro="#c8a050",
           luz="#ffe090", luz2="#58e88a", tecido="#5a2a3a", neblina="#1a1426", folha="#2a4a3a", folha2="#4a7a5a")
VERDE = "#58e88a"; ROSA = "#ff3a8a"


def _ceu_fumaca(c, seed=3, lua=True):
    ceus.degrade(c, [(0, "#0e0a1a"), (120, "#241430"), (240, "#4a2438"), (320, "#5a2a3a"), (448, "#140c1a")])
    ceus.nuvens(c, [(100, 100, 100, 14, "#3a2038"), (360, 70, 90, 12, "#3a2038"), (250, 190, 70, 10, "#4a2a44")], seed=seed)
    if lua:
        ceus.astro(c, 380, 120, 32, "#e8d8c0", brilho=0.7, seed=3)
    ceus.torres(c, [(20, 36, 120, "plana"), (100, 50, 90, "plana"), (190, 30, 140, "plana"), (290, 54, 100, "plana"), (420, 40, 130, "ameia")], 392, "#0a0610", "#0a0610", "#c8e87a")
    c.L.glow(250, 330, 90, hx("#ff3a5a"), 0.16, ry=50)


def _frente_sujo(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (22, 1258):
        c.L.paint(rect(x - 10, 0, x + 10, 448), hx("#06040a"), ld=(-1, 0), tones=3, grain=0.2, seed=x)
    F(c, rect(0, 0, 1280, 12), "#06040a")
    for x in (140, 1140):
        c.L.paint(ell(x, 486, 84, 46), hx("#06040a"), ld=(0, -1), tones=3, grain=0.2, seed=int(x))
    for _ in range(16):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(40, 440), rng.uniform(3, 6), hx("#58e88a" if rng.random() < 0.5 else "#ff3a5a"), rng.uniform(0.06, 0.14))
    for k in range(6):
        x = rng.uniform(100, 1180)
        F(c, line([(x, 0), (x + rng.uniform(-30, 30), rng.uniform(40, 90))], 1), "#06040a")


# ================================================================================================ TRABALHO: beco
def t_longe(c):
    _ceu_fumaca(c, 3)


def t_fundo(c):
    L = c.L
    tijolos(c, 0, 345, "#5a3a40", seed=4, junta="#1a1218")
    arq.teto_escuro(c, 80, 0.6)
    escada_incendio(c, 130, 70, 300, 120)
    escada_incendio(c, 130, 190, 300, 120) if False else None
    # porta de aco no fim do beco com lampada nua
    P(c, rect(340, 120, 430, 316), "#3a4048", ld=(-0.5, -0.8), tones=4, grain=0.3, seed=3)
    F(c, rect(346, 128, 424, 312), "#2e343c")
    F(c, ell(415, 220, 3, 3), "#c8a050")
    F(c, rect(380, 100, 382, 116), "#1a1218"); F(c, ell(381, 120, 4, 5), "#ffe090")
    c.L.shaft([(376, 122), (386, 122), (440, 316), (322, 316)], hx("#ffe090"), 0.14, soft=4)
    c.L.glow(381, 122, 60, hx("#ffe090"), 0.55)
    c.luz(381, 122, 70, hx("#ffe090"), 0.45, "PULSO")
    c.fonte(381, 122, hx("#ffe090"), 0.5, 280, prof=60, tremor=0.8)
    # janelas escuras e uma acesa em verde
    for (x, y, lit) in ((520, 80, False), (600, 80, True), (680, 80, False), (520, 180, False), (680, 180, False)):
        F(c, rect(x, y, x + 40, y + 56), "#14101a"); F(c, rect(x - 3, y + 56, x + 43, y + 60), "#2a2230")
        if lit:
            F(c, rect(x, y, x + 40, y + 56), "#58e88a"); F(c, rect(x + 19, y, x + 21, y + 56), "#14101a")
            c.L.glow(x + 20, y + 28, 50, hx("#58e88a"), 0.3)
    for x in (480, 560):
        F(c, line([(x, 0), (x, 60)], 3), "#2a2230")
    F(c, line([(0, 40), (768, 56)], 1), "#14101a")
    arq.rodape(c, 322, 345, "#1a1218")
    # camadas extras: tubulacao, arame farpado, cartazes, grafites, varal, caixa de luz, letreiro lateral
    cano_vertical(c, 40, 0, 330, 7, "#3a3a46"); cano_vertical(c, 470, 0, 330, 6, "#4a4a56")
    F(c, rect(40, 120, 470, 124), "#3a3a46"); F(c, rect(40, 200, 120, 204), "#3a3a46")
    arame_farpado(c, 0, 768, 6, "#6a6a76")
    cartaz_procurado(c, 255, 140, 34, 46); cartaz_procurado(c, 296, 170, 30, 40)
    grafite(c, 560, 250, "#58e88a", "espiral", 1.0); grafite(c, 90, 270, "#ff3a8a", "olho", 0.8); grafite(c, 660, 240, "#58e8ff", "setas", 0.8)
    P(c, rect(700, 130, 740, 180), "#2a3038", ld=(-0.5, -0.8), tones=3); F(c, rect(706, 138, 734, 146), "#58e88a")
    varal(c, 140, 330, 36, ("camisa", "meia", "meia", "camisa"), 10)
    neon_aberto(c, 450, 96, "#ff3a5a", 40, 18, 0.45)
    lambril(c, 292, 345, "#2a1e24", "tijolo", topo="#4a3a44", seed=3)
    luz_janela(c, 600, 108, 100, "#58e88a", 0.35, prof=60)


def t_chao(c):
    chaos.lajes(c, "#2e2e38", tile=90, seed=5, haze=("#140c1a", 0.45, 60), joint=0.5)
    chaos.poca(c, 250, 414, 130, 12, cor="#10101a", brilho="#58e88a", seed=3)
    chaos.poca(c, 780, 426, 140, 12, cor="#10101a", brilho="#ff3a5a", seed=5)
    chao_detalhes(c, "asfalto", seed=5, n=1.2)
    fumaca_bueiro(c, 590, 420)
    desgaste_piso(c, "#05030a", 0.3, seed=5)
    c.L.shade_add(ell(130, 404, 90, 18), (255, 224, 144), 0.22)
    c.L.shade_add(ell(800, 404, 70, 16), (255, 140, 60), 0.2)


def t_meio(c):
    L = c.L
    poste_rua(c, 130, GY + 8, 190, "#ffe090", 0.7, "#14141c", 28)
    container(c, 330, GY + 8, 120, 74, "#2a4a40")
    lixeira(c, 440, GY + 8, 26, 34, "#4a525a"); lixeira(c, 470, GY + 8, 24, 30, "#3a424a")
    caixote(c, 680, GY + 8, 34, 28, "#5a4a38"); caixote(c, 716, GY + 8, 30, 24, "#4a3a2a")
    barril(c, 800, GY + 8, 30, 40, "#3a3a44")
    fogueira(c, 800, GY + 8, 20, "#ff9a40", 0.4, 30) if False else None
    ventilacao(c, 900, GY + 8, 60, 44)
    P(c, rect(960, GY - 6, 1010, GY + 8), "#3a3a44", ld=(0, -1), tones=3)
    lata_lixo_fogo(c, 820, GY + 8, 34, 22)
    pilha_pneus(c, 580, GY + 8, 4, 15)
    miudeza(c, "garrafa", 610, GY + 8, "#3a5a3a", 0.9); miudeza(c, "papel", 520, GY + 10); miudeza(c, "papel", 600, GY + 12, s=0.8)
    cabine_telefone(c, 60, GY + 8, 90, "#2a3a4a")
    F(c, ell(500, GY + 10, 6, 2), "#ffe090")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_sujo(c, 5)
    frente_particulas_luz(c, 10, "#ffe090", seed=9, k=(0.06, 0.12))


# ================================================================================================ LAZER: estacionamento do motel
def l_longe(c):
    _ceu_fumaca(c, 5)


def l_fundo(c):
    L = c.L
    motel_predio(c, 20, 540, 304, 110, "#5a4a58")
    # cobertura de telhado do corredor
    P(c, rect(20, 202, 540, 210), "#2a2430", ld=(0, -1), tones=3)
    for x in range(40, 540, 120):
        F(c, rect(x, 210, x + 4, 304), "#2a2430")
    ceus.arvores_silh(c, 304, "#120c18", n=6, h=(60, 110), larg=(26, 40), tipo="pinheiro", seed=4, x0=560, x1=768)
    F(c, rect(0, 300, 768, 304), "#0e0a14")
    # letreiro de cobertura, escada, maquina de gelo e arvores de borda
    neon_aberto(c, 90, 150, "#ff3a8a", 60, 20, 0.5)
    for x in (130, 260, 390, 500):
        c.L.glow(x, 262, 44, hx("#ffd890"), 0.3)
    escada_incendio(c, 560, 150, 300, 70)
    F(c, rect(20, 296, 540, 300), "#1a1620")
    for x in (80, 210, 340, 460):
        miudeza(c, "vaso", x, 304, "#4a3a4a", 1.2)
    luz_janela(c, 520, 120, 130, "#e8d8c0", 0.3, prof=100)


def l_chao(c):
    chaos.lajes(c, "#2a2a32", tile=110, seed=6, haze=("#140c1a", 0.45, 60), joint=0.4)
    for x in range(60, 1024, 150):
        c.L.fill(poly([(x, YH + 10), (x + 6, YH + 10), (x + 22, 440), (x + 10, 440)]), hx("#c8b050"))
    chaos.poca(c, 520, 420, 170, 12, cor="#10101a", brilho="#ff3a8a", seed=4)
    chao_detalhes(c, "asfalto", seed=6, n=1.3)
    desgaste_piso(c, "#05030a", 0.28, seed=6)
    c.L.shade_add(ell(250, 406, 120, 18), (255, 160, 160), 0.14)


def l_meio(c):
    L = c.L
    carro_velho(c, 250, GY + 10, 150, "#6a2a3a", "#ffe8a0")
    letreiro_poste(c, 820, GY + 10, 190, 90, 56, ROSA, "#58e8ff", 0.6)
    poste_rua(c, 560, GY + 10, 150, "#c8e87a", 0.5, "#14141c", -26) if False else None
    lixeira(c, 440, GY + 8, 24, 32, "#4a525a")
    vending(c, 940, GY + 10, 42, 84, "#2a4a6a", "#bfe8ff") if False else None
    P(c, rect(630, GY - 4, 660, GY + 8), "#4a4a56", ld=(0, -1), tones=3)
    cabine_telefone(c, 60, GY + 10, 90, "#4a2a4a")
    vending(c, 330, GY + 10, 42, 84, "#2a4a6a", "#bfe8ff")
    banco(c, 600, GY + 12, 56, "#4a4a56")
    lata_lixo_fogo(c, 980, GY + 10, 34, 22, "#ff5a8a")
    miudeza(c, "papel", 380, GY + 14); miudeza(c, "garrafa", 650, GY + 12, "#3a5a3a", 0.9)
    arame_farpado(c, 700, 780, GY - 20) if False else None
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_sujo(c, 6)
    frente_particulas_luz(c, 10, "#ff9ac8", seed=9, k=(0.06, 0.12))


# ================================================================================================ CASA: quarto de motel
def c_longe(c):
    _ceu_fumaca(c, 7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#6a6a3a", "#4a4a2a", seed=9, ruido=1.0, listras=22)
    arq.teto_escuro(c, 80, 0.6)
    arq.janela(c, 500, 70, 250, 120, estilo="retangular", cor="#2a2230", vidro=None, grade=False, peitoril=True)
    cortina(c, 500, 620, 66, 256, "#6a2a3a", None, "#c8a050", 0.4)
    c.L.glow(560, 160, 110, hx("#ff3a5a"), 0.3, ry=80)
    c.luz(560, 160, 140, hx("#ff3a5a"), 0.35, "PULSO")
    c.fonte(560, 160, hx("#ff3a5a"), 0.5, 300, prof=80, tremor=0.6)
    P(c, rect(60, 90, 160, 150), "#c8a050", ld=(-0.4, -0.9), tones=3)
    P(c, rect(66, 96, 154, 144), "#4a6a6a", ld=(0, -1), tones=3, grain=0.4, seed=3)
    F(c, line([(70, 138), (96, 118), (120, 132), (150, 106)], 2), "#2a3a3a")
    # porta com corrente
    P(c, rect(250, 90, 340, 316), "#5a3a32", ld=(-0.5, -0.8), tones=4, grain=0.3, seed=6)
    F(c, rect(300, 150, 302, 166), "#c8a050")
    F(c, line([(300, 150), (320, 158)], 1), "#c8a050")
    F(c, ell(326, 200, 3, 3), "#c8a050")
    arq.rodape(c, 322, 345, "#2a2218")
    lambril(c, 262, 345, "#3a2a22", "painel", topo="#6a4a38", seed=4, passo=96)
    friso_topo(c, 0, 10, "#2a2218", "#c8a050", dentes=False)
    friso_parede(c, 250, "#c8a050", "#2a2218", "greca")
    # luminarias de parede, porta do banheiro entreaberta com luz, quadro duplo
    tocha_parede(c, 215, 170, "#ffcf70", 0.4, 34, "#c8a050") if False else None
    c.L.glow(215, 150, 40, hx("#ffcf70"), 0.5); c.luz(215, 150, 60, hx("#ffcf70"), 0.4, "PULSO"); c.fonte(215, 150, hx("#ffcf70"), 0.45, 240, prof=40, tremor=0.2)
    P(c, poly([(205, 150), (225, 150), (219, 138), (211, 138)]), "#c8a050", ld=(0, -1), tones=3)
    quadro_grupo(c, 400, 80, ("paisagem", "retrato"), "#c8a050", 1.0)
    luz_janela(c, 120, 120, 80, "#bfe8c8", 0.3, prof=50)


def c_chao(c):
    chaos.tabuas(c, "#4a3a32", seed=7, tile=280, haze=("#140c1a", 0.4, 50))
    tapete_tema(c, 340, 436, 300, 780, "persa", "#5a2a3a", "#c8a050", "#2a1620", franjas="#a89060")
    desgaste_piso(c, "#0a060a", 0.3, seed=7)
    sombra_chao(c, [(760, GY + 6, 180), (160, GY + 6, 110), (620, GY + 6, 60), (330, GY + 8, 66)])


def c_meio(c):
    L = c.L
    cama(c, 760, GY + 6, 180, "#3a2a22", "#6a2a3a", "#e8e0d0", 40, dossel=False)
    ty = mesa(c, 160, GY + 6, w=110, h=34, tampo="#4a3a32", perna="#2a2218")
    tv_velha(c, 160, ty - 6, 46, 38, "#8ad0a0")
    telefone(c, 400, GY - 10) if False else None
    ty2 = mesa(c, 620, GY + 6, w=60, h=36, tampo="#4a3a32", perna="#2a2218")
    abajur(c, 620, ty2 + 2, 26, "#c8a050", "#ffcf70", 0.45)
    telefone(c, 330, GY - 2) if False else None
    poltrona(c, 330, GY + 8, 66, "#3a5a4a", 1)
    mala(c, 480, GY + 10, 40, 26, "#5a3a2a")
    radio_antigo(c, 400, GY + 10) if False else None
    lampada_pendente(c, 470, 70, 40, "#ffd070", 0.5, True, "#6a2a3a", 80)
    ty3 = GY - 28
    miudeza(c, "garrafa", 180, ty3 - 2, "#3a5a3a", 0.9) if False else None
    miudeza(c, "caneca", 130, GY - 36, "#e8e0d0")
    planta_vaso(c, 40, GY + 8, 54, "samambaia", "#6a3a2a", "#2a6a3a", "#4a8a4a")
    miudeza(c, "cartas", 600, GY - 36)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_sujo(c, 7)
    frente_particulas_luz(c, 10, "#ffcf70", seed=9, k=(0.06, 0.12))


# ================================================================================================ COMER: posto de beira de estrada
def m_longe(c):
    _ceu_fumaca(c, 9, lua=False)


def m_fundo(c):
    L = c.L
    # cobertura do posto com luz fluorescente
    P(c, rect(0, 90, 768, 130), "#a8a498", ld=(0, -1), tones=3, grain=0.2, seed=2)
    F(c, rect(0, 126, 768, 134), "#c83a3a"); F(c, rect(0, 134, 768, 140), "#2a2a32")
    for x in (70, 300, 560):
        F(c, rect(x, 140, x + 10, 304), "#9a9aa0")
    c.L.shaft([(40, 140), (200, 140), (260, 304), (-20, 304)], hx("#c8f0d8"), 0.12, soft=5)
    c.L.shaft([(520, 140), (680, 140), (760, 304), (460, 304)], hx("#c8f0d8"), 0.12, soft=5)
    # lojinha
    P(c, rect(380, 170, 560, 304), "#5a5a66", ld=(-0.3, -0.9), tones=4, grain=0.3, seed=4)
    F(c, rect(392, 196, 548, 280), "#d8e8d0")
    F(c, rect(392, 196, 548, 200), "#2a2a32")
    for k in range(4):
        F(c, rect(400 + k * 38, 210, 420 + k * 38, 270), ["#c8803a", "#58a8d8", "#e8c040", "#c83a3a"][k])
    c.L.glow(470, 240, 90, hx("#c8f0d8"), 0.4, ry=50)
    c.luz(470, 240, 110, hx("#c8f0d8"), 0.4, "PULSO")
    c.fonte(470, 240, hx("#c8f0d8"), 0.45, 280, prof=60, tremor=0.5)
    neon_placa(c, 410, 150, 100, 34, "#58e88a", "barras", 0.5)
    F(c, rect(0, 300, 768, 304), "#0e0a14")
    # elementos do posto: tubos fluorescentes, placa de precos, faixas, ceu mais rico
    for x in (120, 360, 600):
        F(c, rect(x - 28, 140, x + 28, 144), "#e8f0e8")
        c.L.glow(x, 146, 40, hx("#c8f0d8"), 0.35, ry=20)
    P(c, rect(40, 40, 110, 110), "#2a2a32", ld=(0, -1), tones=3)
    for k in range(3):
        F(c, rect(46, 50 + k * 18, 76, 58 + k * 18), "#ff4a5a" if k == 0 else "#58e88a" if k == 1 else "#ffd860")
        for d in range(3):
            F(c, rect(82 + d * 8, 50 + k * 18, 88 + d * 8, 58 + k * 18), "#e8f0e8")
    F(c, rect(74, 110, 78, 296), "#6a6a76")
    c.L.glow(75, 80, 50, hx("#ffd860"), 0.4)
    c.luz(75, 80, 70, hx("#ffd860"), 0.3, "PULSO")
    lousa_cardapio(c, 570, 190, 60, 44) if False else None
    P(c, rect(0, 282, 768, 304), "#1e1c26", ld=(0, -1), tones=3)


def m_chao(c):
    chaos.lajes(c, "#34343c", tile=120, seed=8, haze=("#140c1a", 0.4, 60), joint=0.4)
    for x in (60, 360, 660, 960):
        c.L.fill(poly([(x, YH + 14), (x + 6, YH + 14), (x + 22, 444), (x + 8, 444)]), hx("#c8b050"))
    chaos.poca(c, 700, 424, 150, 12, cor="#10101a", brilho="#58e88a", seed=3)
    chao_detalhes(c, "asfalto", seed=8, n=1.3)
    desgaste_piso(c, "#05030a", 0.26, seed=8)
    c.L.shade_add(ell(520, 410, 200, 20), (200, 255, 224), 0.12)


def m_meio(c):
    L = c.L
    bomba_gas(c, 120, GY + 10); bomba_gas(c, 190, GY + 10, "#2a6a8a")
    vending(c, 740, GY + 10, 46, 90, "#c83a3a", "#bfe8c8")
    vending(c, 800, GY + 10, 46, 90, "#2a5a9a", "#c8e0ff")
    ty = mesa(c, 900, GY + 8, w=100, h=36, tampo="#6a6a72", perna="#3a3a44")
    banco(c, 860, GY + 12, 50, "#6a6a72")
    lixeira(c, 280, GY + 8, 26, 34, "#4a525a")
    caixote(c, 330, GY + 8, 34, 28, "#5a4a38")
    pilha_pneus(c, 215, GY + 10, 4, 16)
    prateleira_oleo(c, 345, GY + 10, 76, 70)
    miudeza(c, "caneca", 900, GY - 40, "#e8e0d0"); miudeza(c, "papel", 920, GY - 40)
    jukebox(c, 640, GY + 10, 80, "#c83a4a") if False else None
    neon_aberto(c, 700, 120, "#58e88a", 44, 16, 0.4) if False else None
    cabine_telefone(c, 40, GY + 10, 90, "#4a3a5a") if False else None
    lata_lixo_fogo(c, 560, GY + 10, 30, 20, "#ffb050") if False else None
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_sujo(c, 8)
    frente_particulas_luz(c, 10, "#c8f0d8", seed=9, k=(0.06, 0.12))


_FUM = ("#0E0A1A", "#5A2A3A")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_FUM, luz=("#FFE090", "#0A0610"),
                    emissores=[emissor("VAPOR", 8, 780, 270, 900, 340, "#B8B8C8", tam=1.8, periodo=5, alfa=0.3),
                               emissor("BRILHO", 18, 0, 60, 1024, 380, "#B8E8C8", tam=1.2, periodo=6)],
                    vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=120, cor="#3A2038", n=3, alfa=0.8, seed=5, periodo=55),
                           vivo("COLUNA", "MEIO", 900, 330, a=110, b=16, cor="#A8A8B8", n=4, alfa=0.2, seed=6, periodo=6)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_FUM, luz=("#FF3A8A", "#0A0610"),
                 emissores=[emissor("BRILHO", 22, 0, 60, 1024, 390, "#FF9AC8", tam=1.2, periodo=6),
                            emissor("VAGALUME", 6, 560, 200, 760, 330, "#C8FF90", "#58E88A", tam=1.3, periodo=10)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=120, cor="#3A2038", n=3, alfa=0.8, seed=6, periodo=55),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=120, cor="#FFE8F0", n=10, alfa=0.7, seed=2)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#6A6A3A", "#4A3A32"), luz=("#FFCF70", "#0A0610"),
                emissores=[emissor("BRILHO", 16, 0, 60, 1024, 370, "#FFD890", tam=1.1, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 500, 70, a=120, b=250, cor="#FF3A5A", n=1, alfa=0.12, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_FUM, luz=("#C8F0D8", "#0A0610"),
                 emissores=[emissor("BRILHO", 22, 0, 60, 1024, 380, "#C8F0D8", tam=1.2, periodo=6),
                            emissor("VAGALUME", 8, 24, 160, 1000, 380, "#C8FF90", "#58E88A", tam=1.3, periodo=12, frente=True)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=120, cor="#3A2038", n=3, alfa=0.8, seed=7, periodo=55),
                        vivo("FEIXE", "FUNDO", 40, 140, a=160, b=170, cor="#C8F0D8", n=1, alfa=0.12, seed=3)]),
}
