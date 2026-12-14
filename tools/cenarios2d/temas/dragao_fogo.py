"""Tema DRAGAO DE FOGO: vulcao e forja, lava.  Trabalho = forja; Lazer = cratera com rios de lava; Casa = covil quente em rocha
vulcanica; Comer = mesa de pedra com carne assada na lava."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, coins_pile
from mundo import YH
import props_dragoes_2 as D2

NOME = "Dragão de Fogo"
PAL = dict(pedra="#3a2428", pedra_claro="#5e3832", piso="#3c2a2c", madeira="#4a2c20", metal="#3a3236", ouro="#e0a040",
           luz="#ffb060", luz2="#ff7a30", tecido="#8a2a1a", neblina="#3a0e10", lava="#ff6a1c")
LAVA = "#ff6a1c"
CEU_VULCAO = [(0, "#12060c"), (110, "#2c0c14"), (230, "#8a2a18"), (320, "#ff7a2a"), (380, "#ffb050"), (448, "#ff9a3a")]


# ------------------------------------------------------------------------------------------------ comuns
def _longe_vulcao(c, x=270, h=210, w=400, fuma=True):
    ceus.degrade(c, CEU_VULCAO)
    ceus.estrelas(c, 60, 130, ("#ffd8b0", "#ffffff"))
    c.L.glow(x, 330, 230, hx("#ff7a28"), 0.45, ry=90)
    ceus.nuvens(c, [(90, 120, 90, 9, "#4a1c28"), (420, 90, 100, 10, "#3a1420"), (330, 190, 120, 9, "#6a2420"), (60, 250, 110, 8, "#8a3a20")])
    vulcao(c, x, 400, w, h, "#2a1620", brilho=0.9)
    ceus.silhueta(c, 380, 36, 30, "#2a141c", "#1e0e16", haze=0.12, haze_cor="#ff7a30", seed=33, rim="#ff8a40", rim_k=0.35)
    ceus.silhueta(c, 410, 26, 24, "#1c0c12", "#140a10", haze=0.05, haze_cor="#ff6a1c", seed=34)


def _rocha_lava_cavernas(c, y1=345, topo_escuro=True, estrato=12):
    arq.parede_rocha(c, 0, y1, cor="#4a2a2e", seed=7, estratos=estrato, brilho="#ff9a50")
    if topo_escuro:
        arq.teto_escuro(c, 90, 0.7)


def _frente_rochas(c, lava=True, correntes=True, brasas=22, seed=3):
    rng = np.random.default_rng(seed)
    for sgn, x0 in ((1, -10), (-1, 1290)):
        pts = [(x0, 300), (x0 + sgn * 60, 310), (x0 + sgn * 110, 350), (x0 + sgn * 140, 400), (x0 + sgn * 150, 448), (x0, 448)]
        c.L.paint(poly(pts), hx("#1e1218"), ld=(0.7 * sgn, -0.7), tones=4, grain=0.4, seed=sgn + 8)
        c.L.fill(line([(x0 + sgn * 60, 310), (x0 + sgn * 110, 350)], 2), hx("#ff6a1c"))
    for x in (60, 240, 1010, 1210):
        h = rng.uniform(40, 90)
        c.L.paint(poly([(x - 12, 0), (x - 3, h), (x + 12, 0)]), hx("#1a0e14"), ld=(-0.5, -1), tones=3)
    if correntes:
        for x in (150, 1130):
            corrente(c, x, 0, 130 + (x % 50))
    for _ in range(brasas):
        x = rng.uniform(0, 1280); y = rng.uniform(40, 440)
        c.L.glow(x, y, rng.uniform(3, 8), hx("#ff9a40"), rng.uniform(0.12, 0.3))


# ------------------------------------------------------------------------------------------------ TRABALHO (forja)
def t_longe(c):
    _longe_vulcao(c, 270, 190, 380)
    c.L.glow(256, 420, 240, hx("#ff6a28"), 0.3, ry=60)


def t_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, cor="#4a2a2e", seed=11, estratos=10, brilho="#ff9a50")
    for x in (150, 384, 618):
        arq.arco(c, x, 322, 120, 250, cor="#6a3a34", espessura=16)
    for x in (30, 267, 501, 735):
        arq.pilastra(c, x - 7, 0, 345, 16, cor="#5a3430")
    for x in (267, 501):
        arq.tocha_parede(c, x + 1, 170, "#ff8a3a", 0.55, 44)
    arq.teto_escuro(c, 80, 0.7)
    arq.rodape(c, 322, 345, "#4a2a2c")
    for x in (80, 450, 700):
        corrente(c, x, 0, 60 + x % 40)
    arq.viga_teto(c, h=18, cor="#2a1414", passo=128, larg=12)
    # estandartes de forja
    estandarte(c, 215, 40, 22, 66, "#7a1e18", "#e0a040", "sol")
    estandarte(c, 450, 40, 22, 66, "#7a1e18", "#e0a040", "sol")


def t_chao(c):
    chaos.lajes(c, "#4a3034", tile=96, seed=5, haze=("#3a0e10", 0.5, 70))
    rio_lava(c, [(0, 436), (160, 430), (330, 440), (520, 432), (700, 441), (880, 432), (1024, 438)], larg=9)
    for cx in (230, 780):
        for (rx, ry, w, col, k) in ((70, 14, 2, "#ff7a2a", 0.7), (54, 10, 1, "#ffd070", 0.6)):
            ring = ell(cx, 393, rx, ry) & ~ell(cx, 393, rx - w, ry - 1)
            c.L.fill(ring, hexa(col)); c.L.glow(cx, 393, rx, hexa(col), 0.06 * k, ry=ry * 1.4)
    for k in range(18):
        x = 30 + k * 56
        c.L.fill(rect(x, 394, x + 3, 394), hx("#ff9a40"))


def t_meio(c):
    L = c.L
    forja(c, 170, GY + 4, w=130, h=104)
    # fole ao lado da forja
    L.paint(poly([(268, GY - 20), (300, GY - 14), (300, GY - 4), (268, GY)]), hx("#6a3a28"), ld=(-0.4, -1), tones=3)
    L.paint(poly([(300, GY - 14), (326, GY - 8), (326, GY - 6), (300, GY - 4)]), hx("#8a6a3a"), ld=(0, -1), tones=3)
    bigorna(c, 350, GY + 2, 44)
    # martelo no chão
    L.fill(line([(402, GY + 2), (420, GY - 6)], 2), hx("#6a4a2a")); L.fill(rect(414, GY - 12, 426, GY - 4), hx("#8a8a96"))
    rack_armas(c, 470, GY, 78, 70)
    barril(c, 530, GY + 1, 28, 36, "#5a3a24")
    ty = mesa(c, 650, GY + 2, w=150, h=38, tampo="#5a3a28")
    pergaminho(c, 620, ty, 26); pergaminho(c, 650, ty - 1, 20)
    L.fill(line([(676, ty), (700 - 12, ty - 18)], 2), hx("#6a4a2a")); L.fill(rect(678, ty - 24, 690, ty - 16), hx("#8a8a96"))
    L.paint(poly([(716, ty - 4), (740, ty - 10), (740, ty - 5), (716, ty)]), hx("#aab4c4"), ld=(0, -1), tones=3)
    caldeirao(c, 820, GY + 2, r=30, cor="#2a2a32", liquido="#ffb040", fogo=True, forca=0.65)
    # lingotes e pilha de minério
    for i, (bx, by) in enumerate(((910, GY + 1), (938, GY + 1), (924, GY - 8), (952, GY + 1), (966, GY - 8))):
        L.paint(poly([(bx - 12, by), (bx + 12, by), (bx + 9, by - 8), (bx - 9, by - 8)]), hx("#e0a040"), ld=(-0.3, -1), tones=4)
    L.glow(940, GY - 6, 40, hx("#ffb040"), 0.25)
    braseiro(c, 590, GY, h=46, cor_luz="#ff7a30")
    braseiro(c, 990, GY, h=46, cor_luz="#ff7a30")
    # pilhas de carvão
    for x in (60, 100):
        c.L.paint(ell(x, GY, 14, 7), hx("#1a1014"), ld=(-0.4, -1), tones=3, grain=0.5, seed=x)
        c.L.fill(rect(x - 3, GY - 4, x - 2, GY - 4), hx("#ff6a1c"))
    pix.outline(L, 0.32)


def t_frente(c):
    _frente_rochas(c, seed=21)


# ------------------------------------------------------------------------------------------------ LAZER (cratera)
def l_longe(c):
    _longe_vulcao(c, 300, 240, 480)
    ceus.ilhas(c, [(80, 120, 26), (440, 150, 34), (220, 70, 18)], cor="#2a1a24", topo="#3a2a24", luz=(0.8, -0.5))
    for (bx, by, s) in ((120, 190, 1.3), (160, 206, 1.0), (440, 130, 1.1)):
        c.L.fill(poly([(bx - 12 * s, by), (bx, by - 4 * s), (bx + 12 * s, by), (bx, by - 1 * s)]), hx("#1a0c14"))


def l_fundo(c):
    L = c.L
    ceus.silhueta(c, 280, 70, 46, "#4a2430", "#3a1c26", haze=0.2, haze_cor="#ff7a30", seed=41, y_end=360, rim="#ff9a50", rim_k=0.5)
    for (px, py, w) in ((120, 130, 80), (400, 100, 100), (640, 150, 90)):
        ceus.pico(c, px, py, w, 350, "#3a1c28", luz=(0.9, -0.2), haze=0.15, haze_cor="#ff7a30")
        c.L.glow(px, py + 4, 40, hx("#ff7a30"), 0.35)
    ceus.silhueta(c, 318, 40, 26, "#2e1620", "#241018", haze=0.12, haze_cor="#ff6a1c", seed=42, y_end=360)
    rio_lava(c, [(60, 190), (82, 230), (70, 270), (96, 310), (80, 345)], larg=6)
    rio_lava(c, [(420, 150), (440, 200), (420, 250), (450, 300), (440, 345)], larg=8)
    rio_lava(c, [(660, 220), (640, 270), (670, 320), (655, 345)], larg=5)
    for (x, y, h) in ((250, 345, 70), (540, 345, 90), (710, 345, 60)):
        espinho_obsidiana(c, x, y, h, 28, seed=x)


def l_chao(c):
    chaos.rocha_vulcanica(c, "#32222a", seed=6, rachaduras=26, amp=18)
    rio_lava(c, [(-10, 352), (90, 346), (210, 358), (330, 350), (450, 362), (580, 352), (700, 360), (820, 350), (940, 358), (1034, 352)], larg=11)
    for cx in (230, 800):
        for (rx, ry, w, col, k) in ((80, 17, 2, "#ff8a3a", 0.7), (62, 12, 1, "#ffd070", 0.6)):
            ring = ell(cx, 392, rx, ry) & ~ell(cx, 392, rx - w, ry - 1)
            c.L.fill(ring, hexa(col)); c.L.glow(cx, 392, rx, hexa(col), 0.06 * k, ry=ry * 1.4)
    rio_lava(c, [(0, 438), (140, 432), (300, 444), (470, 436), (640, 446), (800, 436), (1024, 442)], larg=8)


def l_meio(c):
    L = c.L
    left = poly([(0, 60), (34, 70), (70, 120), (104, 180), (134, 250), (152, 310), (160, 372), (0, 372)])
    L.paint(left, hx("#4a2c34"), ld=(0.8, -0.5), tones=5, grain=0.5, seed=3)
    right = poly([(1024, 40), (990, 54), (950, 100), (922, 160), (900, 230), (886, 300), (878, 372), (1024, 372)])
    L.paint(right, hx("#4a2c34"), ld=(-0.5, -0.8), tones=5, grain=0.5, seed=4)
    for sgn, x in ((1, 8), (-1, 1016)):
        for k in range(9):
            xx = x + sgn * k * 13; yy = 90 + k * 30
            L.shade_add(line([(xx, yy), (xx + sgn * 20, yy + 30)], 1) & (left if sgn > 0 else right), (20, 8, 16), 0.6)
    rio_lava(c, [(120, 190), (126, 240), (118, 290), (130, 340), (140, 372)], larg=5)
    rio_lava(c, [(925, 180), (918, 230), (922, 280), (910, 330), (905, 372)], larg=5)
    lava_poca(c, 430, GY + 12, 90, 12)
    lava_poca(c, 760, GY + 10, 60, 9)
    # pedras de salto
    for x, y, rx in ((340, GY + 14, 18), (385, GY + 8, 14), (480, GY + 16, 16), (525, GY + 10, 14)):
        L.paint(ell(x, y, rx, 6), hx("#4a3238"), ld=(-0.4, -1), tones=4, grain=0.4, seed=int(x))
    for x, h in ((540, 120), (600, 76), (880 - 40, 90), (205, 60)):
        espinho_obsidiana(c, x, GY + 2, h, 30, seed=x)
    cranio_dragao(c, 660, GY + 4, 70)
    pilha_ossos(c, 700, GY + 4, 7, seed=3)
    escoria_rocha(c, 280, GY + 6, 22, 12, seed=2); escoria_rocha(c, 820, GY + 8, 26, 14, seed=5)
    braseiro(c, 590, GY, h=40, cor_luz="#ff7a30")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_rochas(c, correntes=False, seed=31)


# ------------------------------------------------------------------------------------------------ CASA (covil)
def c_longe(c):
    ceus.degrade(c, [(0, "#0e0408"), (160, "#2a0c10"), (300, "#6a1c10"), (400, "#c8421a"), (448, "#ff7a2a")])
    c.L.glow(256, 440, 260, hx("#ff6a1c"), 0.6, ry=100)
    vulcao(c, 250, 430, 300, 140, "#1c0c12", cratera=0.15)


def c_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, cor="#4a2830", seed=17, estratos=13, brilho="#ff9a50")
    arq.arco(c, 384, 336, 200, 280, cor="#5a3030", espessura=22)
    # cascata de lava na parede
    for x0 in (80, 640):
        L.fill(rect(x0 - 12, 60, x0 + 12, 330), hx("#ff6a1c"))
        L.paint_v(rect(x0 - 10, 60, x0 + 10, 330), (255, 230, 140), hx("#ff5a18"), y0=60, y1=330)
        for k in range(8):
            L.fill(line([(x0 - 8 + k * 2.4, 60), (x0 - 8 + k * 2.4, 330)], 1), (255, 244, 190) if k % 2 else hx("#ff7a28"))
        L.glow(x0, 200, 90, hx("#ff6a1c"), 0.5, ry=170)
        c.luz(x0, 220, 90, hexa("#ff6a1c"), 0.45, "BRASA")
        c.fonte(x0, 220, hexa("#ff6a1c"), 0.8, 380, prof=80, tremor=0.8)
    for x in (30, 220, 530, 735):
        h = 40 + (x % 3) * 22
        estalactite(c, x, 0, h + 20, 30, cor="#3a2028")
    arq.teto_escuro(c, 90, 0.75)
    arq.tocha_parede(c, 230, 190, "#ff8a3a", 0.5, 40)
    arq.tocha_parede(c, 500, 190, "#ff8a3a", 0.5, 40)
    for x, col in ((330, "#ff3a4a"), (440, "#ff7a3a"), (580, "#ff3a4a")):
        crystal_cluster(L, x, 345, 0.9, col, glow=0.6, seed=int(x))


def c_chao(c):
    chaos.rocha_vulcanica(c, "#3a2428", seed=9, rachaduras=18, amp=10, rim="#7a3028")
    # leito aquecido (ninho): oval de brasa no centro
    c.L.fill(ell(512, 398, 196, 37), hx("#2a1418"))
    m = ell(512, 398, 186, 33)
    c.L.paint_v(m, hx("#8a3a1c"), hx("#2a0e10"), y0=364, y1=432)
    rng = np.random.default_rng(4)
    for _ in range(120):
        x = 512 + rng.uniform(-170, 170); y = 398 + rng.uniform(-28, 28)
        if ((x - 512) / 180) ** 2 + ((y - 398) / 32) ** 2 < 1:
            d = ((x - 512) / 180) ** 2 + ((y - 398) / 32) ** 2
            c.L.fill(ell(x, y, rng.uniform(3, 7), rng.uniform(1.6, 3)), hx("#2e181c") if d > 0.35 else hx("#5a2a1c"))
    for _ in range(30):
        x = 512 + rng.uniform(-130, 130); y = 398 + rng.uniform(-20, 20)
        c.L.fill(line([(x - 4, y), (x + 4, y + 1)], 1), hx("#ff9a40"))
    c.L.glow(512, 398, 200, hx("#ff6a1c"), 0.18, ry=44)
    c.luz(512, 396, 220, hexa("#ff6a1c"), 0.3, "BRASA")
    c.fonte(512, 396, hexa("#ff6a1c"), 0.8, 460, prof=10, tremor=0.8)


def c_meio(c):
    L = c.L
    # tesouro empilhado
    coins_pile(L, 130, GY + 6, 70, 30, seed=2)
    bau(c, 240, GY + 2, 40, 28, aberto=True)
    bau(c, 1000, GY + 2, 40, 28)
    coins_pile(L, 930, GY + 6, 56, 24, seed=5)
    # borda do ninho: rochas
    for x in (360, 400, 450, 510, 570, 620, 670):
        L.paint(ell(x, GY + 4 + (x % 5), 20 + (x % 7), 9), hx("#4a2c34"), ld=(-0.4, -1), tones=4, grain=0.5, seed=int(x))
    cranio_dragao(c, 770, GY + 4, 64)
    pilha_ossos(c, 820, GY + 4, 6, seed=9)
    crystal_cluster(L, 330, GY + 2, 1.1, "#ff3a4a", glow=0.7, seed=3)
    crystal_cluster(L, 880, GY + 2, 1.0, "#ff7a3a", glow=0.7, seed=4)
    braseiro(c, 60, GY, h=60, cor_luz="#ff7a30")
    braseiro(c, 700, GY, h=44, cor_luz="#ff7a30")
    lava_poca(c, 520, GY + 22, 36, 6, luz=False)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_rochas(c, correntes=False, seed=41)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c):
    c_longe(c)


def m_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, cor="#4a2a2c", seed=23, estratos=12, brilho="#ff9a50")
    # cascata larga de lava que alimenta a cova de brasa atras da mesa
    x0, x1 = 300, 470
    L.paint_v(rect(x0, 40, x1, 330), (255, 170, 60), hx("#d8420f"), y0=40, y1=330)
    rr_ = np.random.default_rng(3)
    for k in range(0, x1 - x0, 3):
        yy0 = 40 + rr_.integers(0, 60)
        L.fill(line([(x0 + k, yy0), (x0 + k, 330 - rr_.integers(0, 30))], 1), (255, 230, 150) if (k // 3) % 4 == 0 else hx("#ff8a30"))
        if (k // 3) % 5 == 2:
            L.fill(line([(x0 + k, 40), (x0 + k, 330)], 1), hx("#7a2410"))
    L.paint(ell(385, 334, 100, 9), hx("#ff8a30"), ld=(0, -1), tones=3)
    L.fill(rect(x0 - 8, 36, x1 + 8, 46), hx("#3a1c20"))
    L.glow(385, 190, 200, hx("#ff6a1c"), 0.55, ry=180)
    c.luz(385, 200, 170, hexa("#ff6a1c"), 0.55, "BRASA")
    c.fonte(385, 200, hexa("#ff6a1c"), 0.95, 520, prof=85, tremor=1.0)
    # ganchos com carne
    for x in (100, 150, 560, 610, 670):
        corrente(c, x, 0, 56)
        gancho_carne(c, x, 66, "#a03a2a" if x % 3 else "#c0602a")
    for x in (20, 250, 520, 735):
        arq.pilastra(c, x, 0, 345, 14, cor="#5a3430")
    for x in (70, 240, 720):
        arq.tocha_parede(c, x, 176, "#ff8a3a", 0.5, 40)
    arq.teto_escuro(c, 80, 0.7)
    arq.rodape(c, 322, 345, "#4a2a2c")


def m_chao(c):
    chaos.rocha_vulcanica(c, "#3a2428", seed=12, rachaduras=14, amp=10, rim="#7a3028")
    rio_lava(c, [(0, 440), (180, 434), (360, 442), (560, 436), (760, 443), (1024, 436)], larg=8)
    D2.tapete_tema(c, kind="chama", y0=346, y1=420, x0=250, x1=780, cor="#6a2a1e", borda="#e0a040", faixa="#c0603a", losango=("#e0a040", "#4a1a14"), brilho="#ffb050")


def m_meio(c):
    L = c.L
    ty = mesa_pedra(c, 500, GY + 4, w=250, h=46)
    assado(c, 500, ty - 1, 52, "#b0561e")
    assado(c, 420, ty, 30, "#a04a1e")
    prato(c, 580, ty, 16, "#c8803a"); prato(c, 620, ty, 16, "#7a9a3a"); prato(c, 380, ty + 1, 16, "#e8d8a0")
    calice(c, 360, ty + 1, "#c8903a", "#a03a2a"); calice(c, 640, ty + 1, "#c8903a", "#a03a2a")
    fruta(c, 550, ty + 3, 4, "#d03a2a"); fruta(c, 560, ty + 4, 4, "#e08a2a")
    L.glow(500, ty - 12, 80, hx("#ff9a50"), 0.18)
    banco(c, 340, GY + 8, 84, "#5a3a28"); banco(c, 660, GY + 8, 84, "#5a3a28")
    espeto_assado(c, 850, GY + 2, 90)
    barril(c, 90, GY + 2, 30, 40, "#5a3a24"); barril(c, 130, GY + 2, 26, 36, "#5a3a24")
    rack_armas(c, 200, GY, 70, 62)
    pilha_ossos(c, 960, GY + 4, 6, seed=2)
    lava_poca(c, 700, GY + 26, 30, 6, luz=False)
    braseiro(c, 40, GY, h=50, cor_luz="#ff7a30")
    braseiro(c, 1000, GY, h=50, cor_luz="#ff7a30")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_rochas(c, correntes=True, seed=51)


POSTE = {}

# ------------------------------------------------------------------------------------------------ CAPRICHO (rodada 2)
_FU = dict(a="#e0a040", b="#6a2a1e", fundo="#2a1418")


def t_fundo_x(c):
    D2.friso(c, 268, 284, "chama", **_FU)
    D2.trofeu_chifres(c, 268, 70, cor="#d8c8a8", base="#4a2a1e")
    D2.escudo_armas(c, 268, 150, cor="#7a1e1e", aco="#9aa4b4", ouro="#e0a040", kind="chama")
    D2.tapecaria(c, 472, 70, 36, 120, cor="#6a1a1a", trim="#e0a040", kind="chama")
    D2.prateleira(c, 232, 224, 74, madeira="#4a2a1e", itens=("frasco", "cranio", "caneca"), seed=3)
    D2.prateleira(c, 470, 232, 60, madeira="#4a2a1e", itens=("livros", "frasco"), seed=6)
    D2.manchar(c, 0, 345, "#000000", 0.5, seed=3, lum_max=110)
    D2.rachaduras(c, 5, 20, 320, "#c0501c", seed=4)
    D2.pontos_luz(c, 22, 20, 320, "#ffb050", 0.3, seed=2)


def t_meio_x(c):
    D2.saco(c, 262, GY, 22, 24, cor="#4a4048")
    D2.cesta(c, 296, GY, 22, 14, cor="#5a3a2a", conteudo=["#2a2428", "#ff6a1c", "#3a3036"])
    D2.ferramenta(c, 880, GY, "martelo"); D2.ferramenta(c, 902, GY, "picareta")
    D2.balde(c, 760, GY, 18, 16, cor="#5a3a2a", agua="#ff8a3a")
    D2.caneca(c, 708, GY - 38, "#9a6a3a"); D2.papeis(c, 652, GY - 38, 2, seed=1)
    D2.caixote(c, 988, GY, 34, 26, cor="#4a3a30")
    D2.tocha_chao(c, 360, GY, 40, cor_luz="#ff9a3a", haste="#4a3828", forca=0.4)
    D2.moedas_soltas(c, 820, GY + 4, 4, 3)


def t_chao_x(c):
    D2.desgaste_piso(c, cor="#000000", k=0.35, seed=3, pedrinhas="#5a4a50", n_pedras=12, rach="#ff7a2a")


def t_frente_x(c):
    D2.moldura_frente(c, "estalactites", seed=2, cor="#12080a", cor2="#2a1418")


def l_fundo_x(c):
    ceus.torres(c, [(60, 30, 90, "ponta"), (150, 24, 60, "plana"), (610, 30, 100, "ponta"), (700, 26, 70, "ameia")], 300, "#3a1a22", "#2a1018", janelas="#ff8a3a")
    D2.pontos_luz(c, 20, 100, 300, "#ffb050", 0.3, seed=5)
    D2.rachaduras(c, 4, 220, 300, "#c0501c", seed=8)


def l_meio_x(c):
    espinho_obsidiana(c, 80, GY, 70, 20, seed=3); espinho_obsidiana(c, 960, GY, 80, 22, seed=5)
    pilha_ossos(c, 280, GY, 5, seed=2); cranio_dragao(c, 760, GY, 44)
    D2.pedras_soltas(c, 330, GY + 4, 3, "#4a3a40", 4); D2.pedras_soltas(c, 880, GY + 4, 3, "#4a3a40", 6)
    D2.tocha_chao(c, 215, GY, 44, cor_luz="#ff9a3a", haste="#3a2a2a", forca=0.45)
    D2.tocha_chao(c, 850, GY, 44, cor_luz="#ff9a3a", haste="#3a2a2a", forca=0.45)
    D2.ferramenta(c, 640, GY, "espada")
    lava_poca(c, 170, GY + 14, 22, 5, forca=0.4)


def l_chao_x(c):
    D2.desgaste_piso(c, cor="#000000", k=0.3, seed=5, pedrinhas="#4a3a40", n_pedras=16, rach="#ff7a2a", n_rach=14)


def l_frente_x(c):
    D2.moldura_frente(c, "chamas", seed=3, cor="#1a0a0c", cor2="#4a1a14", extra="#ff7a2a")


def c_fundo_x(c):
    D2.friso(c, 250, 266, "chama", **_FU)
    D2.escudo_armas(c, 150, 120, cor="#7a1e1e", aco="#9aa4b4", ouro="#e0a040", kind="chama")
    D2.trofeu_chifres(c, 66, 160, cor="#d8c8a8")
    D2.tapecaria(c, 600, 60, 46, 130, cor="#6a1a1a", trim="#e0a040", kind="asa")
    D2.quadro(c, 40, 56, 50, 36, moldura="#4a2a1e", tela="#2a1418", kind="dragao", cor="#e0a040")
    D2.prateleira(c, 560, 220, 80, madeira="#4a2a1e", itens=("cranio", "frasco", "livros", "vela"), seed=4)
    D2.prateleira(c, 130, 215, 70, madeira="#4a2a1e", itens=("moedas", "caneca", "frasco"), seed=7)
    D2.manchar(c, 0, 345, "#000000", 0.5, seed=5, lum_max=110)
    D2.rachaduras(c, 5, 20, 320, "#c0501c", seed=6)
    D2.pontos_luz(c, 20, 20, 320, "#ffb050", 0.3, seed=9)


def c_meio_x(c):
    cama(c, 872, GY + 2, 120, estrutura="#4a2a1e", colcha="#7a2a1e", travesseiro="#e8d8b8", altura=30)
    D2.tapete_redondo(c, 262, GY + 16, 54, 8, cor="#7a2a1e", borda="#e0a040")
    D2.caixote(c, 120, GY, 36, 26, cor="#4a3a30", conteudo=["#e0b050"])
    D2.saco(c, 160, GY, 24, 26, cor="#8a6a4a")
    D2.moedas_soltas(c, 140, GY + 6, 6, 2)
    D2.tocha_chao(c, 360, GY, 40, cor_luz="#ff9a3a", haste="#4a3828", forca=0.4)
    D2.item(c, "vela", 760, GY, 2); D2.caneca(c, 788, GY, "#9a6a3a")
    D2.ferramenta(c, 960, GY, "espada")


def c_chao_x(c):
    D2.desgaste_piso(c, cor="#000000", k=0.3, seed=7, pedrinhas="#4a3a40", n_pedras=12, rach="#ff7a2a")


def c_frente_x(c):
    D2.moldura_frente(c, "estalactites", seed=4, cor="#12080a", cor2="#2a1418")


def m_fundo_x(c):
    D2.friso(c, 250, 266, "chama", **_FU)
    D2.escudo_armas(c, 130, 120, cor="#7a1e1e", aco="#9aa4b4", ouro="#e0a040", kind="chama")
    D2.escudo_armas(c, 640, 120, cor="#7a1e1e", aco="#9aa4b4", ouro="#e0a040", kind="chama")
    D2.trofeu_chifres(c, 130, 190); D2.trofeu_chifres(c, 640, 190)
    D2.tapecaria(c, 40, 50, 40, 90, cor="#6a1a1a", trim="#e0a040", kind="chama")
    D2.prateleira(c, 40, 232, 70, madeira="#4a2a1e", itens=("garrafa", "caneca", "caneca"), seed=1)
    D2.prateleira(c, 640, 232, 80, madeira="#4a2a1e", itens=("garrafa", "garrafa", "caneca", "garrafa"), seed=2)
    D2.manchar(c, 0, 345, "#000000", 0.5, seed=7, lum_max=110)
    D2.pontos_luz(c, 20, 20, 320, "#ffb050", 0.3, seed=3)


def m_meio_x(c):
    barril(c, 56, GY, 28, 38, "#6a4a30"); barril(c, 100, GY, 28, 38, "#6a4a30"); barril(c, 78, GY - 36, 28, 36, "#6a4a30")
    D2.caneca(c, 300, 342, "#9a6a3a"); D2.item(c, "caneca", 330, 342, 1)
    pao(c, 700, 340, 14); pao(c, 720, 340, 12)
    D2.cesta(c, 860, GY, 26, 16, conteudo=["#c03a2a", "#e0a040"])
    D2.item(c, "garrafa", 900, GY, 2, cor="#6a2a1e")
    D2.pedras_soltas(c, 950, GY + 6, 2, "#4a3a40", 2)
    D2.tocha_chao(c, 240, GY, 40, cor_luz="#ff9a3a", haste="#4a3828", forca=0.4)


def m_chao_x(c):
    D2.desgaste_piso(c, cor="#000000", k=0.3, seed=9, pedrinhas="#4a3a40", n_pedras=10, rach="#ff7a2a")


def m_frente_x(c):
    D2.moldura_frente(c, "estalactites", seed=6, cor="#12080a", cor2="#2a1418")


t_fundo = D2.mais(t_fundo, t_fundo_x); t_meio = D2.mais(t_meio, t_meio_x, outline=True); t_chao = D2.mais(t_chao, t_chao_x); t_frente = D2.mais(t_frente, t_frente_x)
l_fundo = D2.mais(l_fundo, l_fundo_x); l_meio = D2.mais(l_meio, l_meio_x, outline=True); l_chao = D2.mais(l_chao, l_chao_x); l_frente = D2.mais(l_frente, l_frente_x)
c_fundo = D2.mais(c_fundo, c_fundo_x); c_meio = D2.mais(c_meio, c_meio_x, outline=True); c_chao = D2.mais(c_chao, c_chao_x); c_frente = D2.mais(c_frente, c_frente_x)
m_fundo = D2.mais(m_fundo, m_fundo_x); m_meio = D2.mais(m_meio, m_meio_x, outline=True); m_chao = D2.mais(m_chao, m_chao_x); m_frente = D2.mais(m_frente, m_frente_x)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#2A0C12", "#5A2418"), luz=("#FF8A3A", "#1A0608"),
                    emissores=[
                        emissor("FAISCA", 18, 120, 280, 230, 340, "#FFC060", "#FF6A20", tam=1.2, periodo=3.2),
                        emissor("BRASA", 40, 20, 100, 1000, 380, "#FFB050", "#FF5A20", tam=1.1, periodo=7),
                        emissor("BRILHO", 12, 0, 150, 1024, 448, "#FF9A50", tam=4, periodo=8, frente=True, alfa=0.4)],
                    vivos=[vivo("COLUNA", "MEIO", 170, 270, a=150, b=22, cor="#3A2A30", n=8, alfa=0.35, seed=4, periodo=6.5),
                           vivo("SOBE", "MEIO", 20, 120, a=984, b=260, cor="#FF8A3A", cor2="#FFD890", n=26, alfa=0.7, seed=9, periodo=7, plus=True)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=("#2C0C14", "#FF8A3A"), luz=("#FF7A30", "#1A0608"),
                 emissores=[
                     emissor("BRASA", 50, 0, 120, 1024, 380, "#FFB050", "#FF5A20", tam=1.2, periodo=6),
                     emissor("FAISCA", 14, 340, 330, 520, 380, "#FFC060", "#FF6A20", tam=1.1, periodo=3.5),
                     emissor("BRILHO", 40, 0, 120, 1024, 380, "#FFD890", tam=1.2, periodo=6),
                     emissor("VENTO", 14, -20, 60, 1044, 380, "#FFC8A0", tam=1.0, periodo=3.2, frente=True, alfa=0.5)],
                 vivos=[vivo("COLUNA", "MEIO", 150, 372, a=120, b=18, cor="#4A3038", n=7, alfa=0.3, seed=3, periodo=6),
                        vivo("COLUNA", "MEIO", 900, 372, a=140, b=22, cor="#4A3038", n=7, alfa=0.3, seed=5, periodo=7),
                        vivo("NUVENS", "LONGE", 0, 60, a=90, b=170, cor="#7A3A3A", cor2="#2A1018", n=5, alfa=0.55, seed=2, periodo=11),
                        vivo("SOBE", "MEIO", 0, 150, a=1024, b=230, cor="#FF8A3A", cor2="#FFD890", n=30, alfa=0.7, seed=7, periodo=6, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#1A0A0E", "#5A1C10"), luz=("#FF7A30", "#12060A"),
                emissores=[
                    emissor("BRASA", 36, 40, 80, 990, 380, "#FFB050", "#FF5A20", tam=1.1, periodo=7),
                    emissor("BRILHO", 40, 0, 120, 1024, 380, "#FFD890", tam=1.2, periodo=6),
                    emissor("BRILHO", 12, 0, 150, 1024, 448, "#FF9A50", tam=4, periodo=8, frente=True, alfa=0.4)],
                vivos=[vivo("CRISTAL", "MEIO", 280, 280, a=640, b=80, cor="#FF8A5A", cor2="#FFE8D0", n=10, alfa=0.9, seed=4, periodo=4),
                       vivo("SOBE", "MEIO", 340, 200, a=340, b=190, cor="#FF8A3A", cor2="#FFD890", n=18, alfa=0.8, seed=2, periodo=5.5, plus=True)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#1C0C10", "#7A3A20"), luz=("#FF8A3A", "#12060A"),
                 emissores=[
                     emissor("FAISCA", 18, 300, 150, 470, 330, "#FFC060", "#FF6A20", tam=1.1, periodo=3.5, plano="FUNDO"),
                     emissor("BRASA", 30, 20, 100, 1000, 380, "#FFB050", "#FF5A20", tam=1.1, periodo=7),
                     emissor("BRILHO", 12, 0, 150, 1024, 448, "#FF9A50", tam=4, periodo=8, frente=True, alfa=0.4)],
                 vivos=[vivo("COLUNA", "MEIO", 500, 330, a=80, b=10, cor="#FFF1E0", n=6, alfa=0.2, seed=6, periodo=4.8),
                        vivo("COLUNA", "MEIO", 850, 340, a=70, b=10, cor="#FFE0C0", n=5, alfa=0.2, seed=8, periodo=4.2),
                        vivo("SOBE", "MEIO", 20, 120, a=984, b=260, cor="#FF8A3A", cor2="#FFD890", n=22, alfa=0.7, seed=3, periodo=7, plus=True)]),
}


# EXTRA_VIVOS (capricho): garante 3+ elementos vivos por ambiente
for _k, _a in AMBIENTES.items():
    _n = len(_a.vivos)
    if _n < 3:
        _a.vivos.append(vivo("SOBE", "MEIO", 0, 150, a=1024, b=230, cor="#FFB060", cor2="#FFFFFF", n=14, alfa=0.55, seed=31, periodo=9, plus=True))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("PASSAROS", "LONGE", 0, 90, a=3.0, b=110, cor="#303040", n=3, alfa=1.0, seed=41))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("FEIXE", "FUNDO", 380, 0, a=60, b=330, cor="#FFB060", n=1, alfa=0.2, seed=51))
