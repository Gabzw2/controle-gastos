"""Tema DRAGAO DE GELO: fortaleza de gelo, cristais azuis, aurora.  Trabalho = sala de estrategia de gelo; Lazer = geleira com aurora;
Casa = aposento com lareira de fogo azul; Comer = salao de banquete de gelo."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster
from mundo import YH
import props_dragoes_2 as D2

NOME = "Dragão de Gelo"
PAL = dict(pedra="#4a6a9a", pedra_claro="#8ab8e8", piso="#9cc4e8", madeira="#5a6a8a", metal="#7a9ac0", ouro="#cfeaff",
           luz="#cfeaff", luz2="#6fd8ff", tecido="#2a5aa8", neblina="#2a4a7a", gelo="#bfe8ff")
AZ = "#6fd8ff"
CEU = [(0, "#050a22"), (110, "#0c2456"), (220, "#2a5a9a"), (320, "#7ab4e0"), (400, "#bfe0f8"), (448, "#d8eeff")]


def _ceu_aurora(c, fortaleza=True, lua=True):
    ceus.degrade(c, CEU)
    ceus.estrelas(c, 190, 220, ("#dff0ff", "#ffffff"), grandes=4)
    ceus.aurora(c, 30, 190, ["#4affc0", "#6a8aff", "#c07aff"], seed=3, forca=0.5)
    if lua:
        ceus.astro(c, 380, 96, 24, "#eaf4ff", brilho=0.5)
    ceus.silhueta(c, 330, 70, 40, "#7ab0dc", "#4a7aac", haze=0.35, haze_cor="#bfe0ff", seed=71, rim="#e8f6ff", rim_k=0.5)
    if fortaleza:
        ceus.torres(c, [(150, 22, 90), (186, 16, 130, "ponta"), (214, 30, 80), (262, 18, 110), (110, 18, 60)], 345, "#3a6a9c", "#4a7ab0", janelas="#cfeaff")
    ceus.silhueta(c, 372, 40, 28, "#e8f4ff", "#a8c8e8", haze=0.1, haze_cor="#ffffff", seed=72)
    ceus.silhueta(c, 410, 30, 22, "#cfe4f8", "#98b8d8", haze=0.0, seed=73)


def _frente_gelo(c, seed=5, neve=True):
    rng = np.random.default_rng(seed)
    for x in (80, 330, 620, 940, 1190):
        h = rng.uniform(40, 100)
        m = poly([(x - 12, 0), (x - 2, h), (x + 14, 0)])
        c.L.paint(m, hx("#bfe8ff"), ld=(-0.6, -0.7), tones=4)
        c.L.fill(line([(x - 2, 6), (x - 1, h * 0.6)], 1) & m, (255, 255, 255))
    for sgn, x0 in ((1, -10), (-1, 1290)):
        pts = [(x0, 330), (x0 + sgn * 70, 340), (x0 + sgn * 130, 390), (x0 + sgn * 150, 448), (x0, 448)]
        c.L.paint(poly(pts), hx("#b8d4ec"), ld=(0.5 * sgn, -1), tones=4, grain=0.15, seed=sgn + 3)
    for _ in range(30):
        x = rng.uniform(0, 1280); y = rng.uniform(40, 440)
        c.L.glow(x, y, rng.uniform(3, 8), hx("#bfe8ff"), rng.uniform(0.12, 0.3))


# ------------------------------------------------------------------------------------------------ TRABALHO
def t_longe(c):
    _ceu_aurora(c)


def t_fundo(c):
    arq.parede_pedra(c, 0, 345, cor="#4a6a9a", bloco=14, seed=3, escurece_topo=0.5)
    for k in range(3):
        x0 = 100 + k * 236
        arq.janela(c, x0, 40, 290, 70, "gotica", cor="#9cc8f0")
    for x in (30, 266, 502, 738):
        arq.pilastra(c, x - 7, 0, 345, 14, cor="#7aa8d8")
    for x in (230, 466, 702):
        arq.tocha_parede(c, x, 200, "#6fd8ff", 0.55, 40, ouro="#8ab4dc")
    estandarte(c, 300, 30, 22, 72, "#2a5aa8", "#e8f6ff", "estrela")
    estandarte(c, 536, 30, 22, 72, "#2a5aa8", "#e8f6ff", "estrela")
    arq.rodape(c, 322, 345, "#6a98c8")
    arq.viga_teto(c, h=18, cor="#2a4a7a", passo=96, larg=10)
    for x in (130, 250, 480, 610):
        estalactite(c, x, 6, 22 + x % 17, 12, cor="#bfe8ff")


def t_chao(c):
    chaos.lajes(c, "#8ab4dc", tile=92, seed=5, haze=("#2a4a7a", 0.5, 60))
    D2.tapete_tema(c, kind="floco", cor="#2a4a8a", borda="#cfeaff", faixa="#8ab8e8", losango=("#cfeaff", "#2a5aa8"), franjas="#e8f6ff", brilho="#6fd8ff")
    chaos.aneis_runicos(c, (210, 512, 814), cor="#6fd8ff", cor2="#e8f6ff")


def t_meio(c):
    L = c.L
    brasa_fria(c, 46, GY, h=70)
    esfera_armilar(c, 190, GY, r=24, aneis="#cfeaff", nucleo="#6fd8ff", haste="#8ab4dc")
    ty = mesa(c, 380, GY, w=170, h=38, tampo="#5a88b8", perna="#4a78a8")
    L.paint(poly([(318, ty - 3), (442, ty - 3), (452, ty + 10), (308, ty + 10)]), hx("#b8d4ec"), ld=(-0.2, -1), tones=3, grain=0.2, seed=9)
    for k in range(8):
        L.fill(line([(322 + k * 14, ty + (k % 3)), (332 + k * 14, ty + 6)], 1), hx("#5a8ac0"))
    orbe(c, 380, ty - 14, 9, "#6fd8ff")
    for fx, col in ((338, "#d03a4a"), (430, "#e0b050")):
        L.fill(rect(fx, ty - 14, fx, ty + 2), (40, 30, 30)); L.fill(poly([(fx + 1, ty - 14), (fx + 9, ty - 11), (fx + 1, ty - 8)]), hexa(col))
    orbe(c, 560, GY - 54, 12, "#6fd8ff", pedestal="#7aa8d8", yb=GY)
    trono_gelo(c, 700, GY, 106, 54)
    pilha_livros(c, 260, GY, 4, 28, seed=3); pilha_livros(c, 808, GY, 3, 26, seed=4)
    cristais_gelo(c, 880, GY + 2, 1.3, 3)
    cristais_gelo(c, 990, GY + 2, 0.9, 5)
    brasa_fria(c, 920, GY, h=64)
    bloco_gelo(c, 100, GY + 2, 44, 36, seed=2); bloco_gelo(c, 140, GY + 2, 30, 24, seed=3)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_gelo(c, 11)


# ------------------------------------------------------------------------------------------------ LAZER
def l_longe(c):
    _ceu_aurora(c)


def l_fundo(c):
    ceus.silhueta(c, 300, 80, 46, "#6a9ccc", "#4a7aac", haze=0.3, haze_cor="#cfe8ff", seed=81, y_end=360, rim="#ffffff", rim_k=0.5)
    for (px, py, w) in ((110, 120, 90), (360, 90, 110), (620, 140, 100)):
        ceus.pico(c, px, py, w, 350, "#5a8ab8", neve="#f4faff", luz=(0.9, -0.2), haze=0.2, haze_cor="#cfe8ff")
    ceus.arvores_silh(c, 350, "#2a5a6a", 40, (50, 100), (20, 34), "pinheiro", seed=4, x0=0, x1=768)
    ceus.silhueta(c, 336, 26, 26, "#dff0ff", "#a8c8e8", haze=0.0, seed=82, y_end=360)
    cachoeira(c, 250, 150, 340, 26, cor="#e8f6ff", cor2="#9ac8f0")
    for x in (60, 420, 700):
        pinheiro_nevado(c, x, 346, 120, seed=x)


def l_chao(c):
    chaos.terreno(c, "#cfe2f4", "#a4c4e4", "neve", seed=7, amp=14, rim="#ffffff", bias=1.1)
    chaos.poca(c, 420, 392, 220, 26, cor="#5a9ad0", brilho="#d8f0ff", seed=2)
    chaos.poca(c, 880, 410, 90, 14, cor="#5a9ad0", brilho="#d8f0ff", seed=4)


def l_meio(c):
    L = c.L
    left = poly([(0, 60), (40, 70), (80, 130), (110, 200), (136, 280), (150, 372), (0, 372)])
    L.paint(left, hx("#6a98c8"), ld=(0.8, -0.5), tones=5, grain=0.4, seed=3)
    right = poly([(1024, 40), (990, 58), (950, 110), (920, 180), (900, 260), (880, 372), (1024, 372)])
    L.paint(right, hx("#6a98c8"), ld=(-0.5, -0.8), tones=5, grain=0.4, seed=4)
    for sgn, x in ((1, 8), (-1, 1016)):
        for k in range(9):
            xx = x + sgn * k * 13; yy = 100 + k * 28
            L.shade_add(line([(xx, yy), (xx + sgn * 18, yy + 28)], 1) & (left if sgn > 0 else right), (20, 40, 90), 0.5)
    L.fill(poly([(0, 60), (40, 70), (62, 100), (20, 104), (0, 100)]), (248, 252, 255))
    L.fill(poly([(1024, 40), (990, 58), (970, 84), (1010, 84), (1024, 82)]), (248, 252, 255))
    for x, h in ((260, 150), (330, 110), (780, 130), (840, 96)):
        pinheiro_nevado(c, x, GY + 6, h, seed=x)
    boneco_neve(c, 600, GY + 6, 17)
    cristais_gelo(c, 700, GY + 2, 1.2, 3)
    cristais_gelo(c, 480, GY + 2, 0.8, 8)
    for x in (430, 520, 900):
        bloco_gelo(c, x, GY + 8, 40, 26, seed=int(x))
    fogueira(c, 380, GY + 4, 34, cor_luz="#6fd8ff", forca=0.5)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_gelo(c, 12)
    for x in (140, 1140):
        pinheiro_nevado(c, x, 460, 260, seed=x)


# ------------------------------------------------------------------------------------------------ CASA
def c_longe(c):
    _ceu_aurora(c, fortaleza=False)


def c_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#4a6a9a", bloco=14, seed=5, escurece_topo=0.5)
    arq.janela(c, 590, 70, 270, 80, "redonda", cor="#9cc8f0")
    arq.janela(c, 70, 60, 270, 56, "gotica", cor="#9cc8f0")
    lareira(c, 330, 345, w=190, h=170, cor_luz="#6fd8ff", pedra="#7aa8d8", tipo="CHAMA_COR")
    for x in (20, 250, 480, 730):
        arq.pilastra(c, x, 0, 345, 12, cor="#7aa8d8")
    arq.tocha_parede(c, 495, 200, "#6fd8ff", 0.5, 38, ouro="#8ab4dc")
    arq.tocha_parede(c, 175, 200, "#6fd8ff", 0.5, 38, ouro="#8ab4dc")
    arq.rodape(c, 322, 345, "#6a98c8")
    arq.viga_teto(c, h=16, cor="#2a4a7a", passo=96, larg=10)
    for x in (210, 450, 640):
        estalactite(c, x, 6, 20 + x % 15, 12, cor="#bfe8ff")


def c_chao(c):
    chaos.lajes(c, "#8ab4dc", tile=92, seed=8, haze=("#2a4a7a", 0.5, 60))
    # tapete de pele branca
    m = ell(512, 398, 200, 32)
    c.L.paint(m, hx("#f0f6ff"), ld=(0, -1), tones=3, grain=0.5, seed=4)
    rng = np.random.default_rng(2)
    for _ in range(160):
        x = 512 + rng.uniform(-190, 190); y = 398 + rng.uniform(-30, 30)
        if ((x - 512) / 196) ** 2 + ((y - 398) / 31) ** 2 < 1:
            c.L.fill(line([(x, y), (x + rng.uniform(-3, 3), y - 3)], 1), (210, 224, 244))
    c.L.glow(512, 398, 190, hx("#6fd8ff"), 0.08, ry=36)


def c_meio(c):
    L = c.L
    cama(c, 220, GY + 4, 150, estrutura="#9cc8f0", colcha="#2a5aa8", travesseiro="#f0f6ff", altura=40, dossel=True)
    bau(c, 60, GY + 2, 38, 26, cor="#6a90c0", metal="#cfeaff")
    pilha_livros(c, 380, GY + 2, 4, 26, seed=5)
    L.paint(ell(520, GY + 20, 40, 7), hx("#9cc8f0"), ld=(0, -1), tones=3)
    cristais_gelo(c, 680, GY + 2, 1.3, 11)
    brasa_fria(c, 760, GY, h=56)
    estante = None
    book_rows(L, 840, 230, 920, 372, 4, np.random.default_rng(3), shelf="#6a90c0")
    candelabro_gelo(c, 960, GY + 2, 70)
    bloco_gelo(c, 460, GY + 4, 36, 26, seed=1)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_gelo(c, 13)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c):
    _ceu_aurora(c, fortaleza=False)


def m_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#4a6a9a", bloco=14, seed=9, escurece_topo=0.5)
    for k in range(2):
        arq.janela(c, 60 + k * 560, 50, 280, 64, "gotica", cor="#9cc8f0")
    lareira(c, 384, 345, w=200, h=180, cor_luz="#6fd8ff", pedra="#7aa8d8", tipo="CHAMA_COR")
    for x in (20, 250, 520, 735):
        arq.pilastra(c, x, 0, 345, 12, cor="#7aa8d8")
    for x in (210, 560):
        arq.tocha_parede(c, x, 190, "#6fd8ff", 0.5, 38, ouro="#8ab4dc")
    estandarte(c, 130, 30, 20, 66, "#2a5aa8", "#e8f6ff", "estrela")
    estandarte(c, 640, 30, 20, 66, "#2a5aa8", "#e8f6ff", "estrela")
    lustre(c, 250, 40, 32, "#cfeaff", "#9fe8ff", 5, corrente_alt=40, luz_tipo="CHAMA_COR", forca=0.3)
    lustre(c, 520, 40, 32, "#cfeaff", "#9fe8ff", 5, corrente_alt=40, luz_tipo="CHAMA_COR", forca=0.3)
    arq.rodape(c, 322, 345, "#6a98c8")
    for x in (110, 330, 450, 690):
        estalactite(c, x, 6, 18 + x % 13, 12, cor="#bfe8ff")


def m_chao(c):
    chaos.lajes(c, "#8ab4dc", tile=92, seed=10, haze=("#2a4a7a", 0.5, 60))
    D2.tapete_tema(c, kind="floco", y0=346, y1=420, x0=210, x1=830, cor="#2a4a8a", borda="#cfeaff", faixa="#8ab8e8", losango=("#cfeaff", "#2a5aa8"), brilho="#6fd8ff")


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 4, w=300, h=40, tampo="#6a98c8", perna="#4a78a8", toalha="#c8e4f8")
    for x in (400, 470, 560, 640):
        prato(c, x, ty + 1, 18, "#e0b050", "#cfeaff")
    for x in (430, 590):
        peixe(c, x, ty - 6, 22)
    for x in (380, 520, 660):
        calice(c, x, ty + 1, "#cfeaff", "#6fd8ff")
    candelabro_gelo(c, 460, ty + 2, 50); candelabro_gelo(c, 580, ty + 2, 50)
    cadeira(c, 330, GY + 4, 1, "#7aa8d8"); cadeira(c, 710, GY + 4, -1, "#7aa8d8")
    barril(c, 90, GY + 2, 30, 40, "#5a6a8a"); barril(c, 130, GY + 2, 26, 34, "#5a6a8a")
    trono_gelo(c, 900, GY, 100, 50)
    brasa_fria(c, 40, GY, h=60); brasa_fria(c, 1000, GY, h=60)
    bloco_gelo(c, 200, GY + 4, 36, 26, seed=4)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_gelo(c, 14)


# ------------------------------------------------------------------------------------------------ CAPRICHO (rodada 2)
_FU = dict(a="#cfeaff", b="#2a5aa8", fundo="#1a3a6a")
_GI = "#6fd8ff"


def t_fundo_x(c):
    D2.friso(c, 296, 312, "floco", **_FU)
    D2.quadro(c, 184, 50, 46, 38, moldura="#cfeaff", tela="#0c2456", kind="montanha", cor="#9fe8ff")
    D2.prateleira(c, 180, 130, 70, madeira="#9ac8e8", itens=("frasco", "livros", "bola"), seed=2)
    D2.tapecaria(c, 424, 40, 44, 120, cor="#2a5aa8", trim="#cfeaff", kind="floco")
    D2.escudo_armas(c, 702, 150, cor="#2a5aa8", aco="#cfeaff", ouro="#9fe8ff", kind="floco")
    D2.relogio_parede(c, 196, 222, 13, cor="#9fe8ff", face="#e8f6ff")
    D2.prateleira(c, 424, 215, 70, madeira="#9ac8e8", itens=("ampulheta", "pergaminho", "frasco"), seed=5)
    D2.manchar(c, 0, 345, "#0a1c40", 0.35, seed=3, lum_max=140)
    D2.pontos_luz(c, 26, 20, 330, "#cfeaff", 0.3, seed=3)


def t_meio_x(c):
    D2.item(c, "caneca", 330, GY - 34, 1, cor="#9fe8ff"); D2.papeis(c, 296, GY - 34, 2, seed=1, cor="#e8f6ff")
    D2.vaso_planta(c, 36, GY, 28, cor="#cfeaff", folha="#4a8ac8", folha2="#9fe8ff", flor="#ffffff")
    D2.caixote(c, 940, GY, 32, 24, cor="#7ab0d8"); D2.item(c, "frasco", 940, GY - 24, 2, cor="#6fd8ff")
    D2.saco(c, 976, GY, 22, 22, cor="#cfeaff")
    D2.tocha_chao(c, 430, GY, 38, cor_luz=_GI, haste="#9ac8e8", forca=0.35)
    D2.pedras_soltas(c, 780, GY + 6, 3, "#cfeaff", 2)
    D2.item(c, "bola", 700, GY, 1, cor="#9fe8ff")


def t_chao_x(c):
    D2.desgaste_piso(c, cor="#0a1c40", k=0.3, seed=3, pedrinhas="#e8f6ff", n_pedras=12, rach="#cfeaff")


def t_frente_x(c):
    D2.moldura_frente(c, "gelo", seed=3, cor="#7ab0d8", cor2="#cfeaff")


def l_fundo_x(c):
    ceus.torres(c, [(40, 26, 100, "ponta"), (96, 22, 70, "plana"), (640, 28, 110, "ponta"), (700, 22, 80, "ponta")], 300, "#9ac8e8", "#cfeaff", janelas="#9fe8ff")
    D2.pontos_luz(c, 30, 60, 300, "#cfeaff", 0.3, seed=3)
    for x in (260, 330, 480, 560):
        pinheiro_nevado(c, x, 306, 40 + x % 23, tiers=4, seed=x)


def l_meio_x(c):
    pinheiro_nevado(c, 160, GY + 4, 90, tiers=5, seed=2)
    cristais_gelo(c, 880, GY, 0.8, seed=2); cristais_gelo(c, 300, GY + 2, 0.5, seed=6)
    bloco_gelo(c, 760, GY + 4, 40, 30, seed=3); bloco_gelo(c, 240, GY + 4, 30, 24, seed=5)
    D2.pedras_soltas(c, 620, GY + 6, 3, "#cfeaff", 3); D2.pedras_soltas(c, 960, GY + 6, 2, "#cfeaff", 4)
    D2.item(c, "frasco", 400, GY + 4, 1, cor="#6fd8ff")
    D2.tocha_chao(c, 100, GY, 40, cor_luz=_GI, haste="#9ac8e8", forca=0.4)
    D2.ferramenta(c, 840, GY, "pa", cabo="#8a6a4a", aco="#cfeaff")
    D2.balde(c, 700, GY, 18, 16, cor="#9ac8e8", agua="#6fd8ff")


def l_chao_x(c):
    D2.desgaste_piso(c, cor="#6a8ab8", k=0.25, seed=5, pedrinhas="#ffffff", n_pedras=20, rach="#9ac8e8", n_rach=8)
    rng = np.random.default_rng(3)
    for _ in range(26):
        x, y = rng.uniform(20, 1000), rng.uniform(YH + 12, 440)
        c.L.fill(ell(x, y, rng.uniform(5, 12), rng.uniform(1.5, 3)), (255, 255, 255))


def l_frente_x(c):
    D2.moldura_frente(c, "gelo", seed=4, cor="#7ab0d8", cor2="#cfeaff")


def c_fundo_x(c):
    D2.friso(c, 296, 312, "floco", **_FU)
    D2.quadro(c, 150, 40, 50, 40, moldura="#cfeaff", tela="#0c2456", kind="lua", cor="#e8f6ff")
    D2.prateleira(c, 150, 130, 60, madeira="#9ac8e8", itens=("vela", "frasco"), seed=3)
    D2.tapecaria(c, 440, 40, 38, 120, cor="#2a5aa8", trim="#cfeaff", kind="floco")
    D2.escudo_armas(c, 706, 130, cor="#2a5aa8", aco="#cfeaff", ouro="#9fe8ff", kind="floco")
    D2.relogio_parede(c, 100, 220, 13, cor="#9fe8ff", face="#e8f6ff")
    D2.manchar(c, 0, 345, "#0a1c40", 0.35, seed=5, lum_max=140)
    D2.pontos_luz(c, 26, 20, 330, "#cfeaff", 0.3, seed=5)


def c_meio_x(c):
    D2.vaso_planta(c, 340, GY, 28, cor="#cfeaff", folha="#4a8ac8", folha2="#9fe8ff", flor="#ffffff")
    D2.item(c, "vela", 770, GY, 1, cor="#e8f6ff"); D2.caneca(c, 790, GY, "#9fe8ff"); D2.item(c, "livros", 815, GY, 3)
    D2.caixote(c, 960, GY, 32, 24, cor="#7ab0d8"); D2.saco(c, 120, GY, 22, 24, cor="#cfeaff")
    D2.tocha_chao(c, 580, GY, 36, cor_luz=_GI, haste="#9ac8e8", forca=0.3)
    D2.pedras_soltas(c, 880, GY + 8, 3, "#cfeaff", 6)


def c_chao_x(c):
    D2.desgaste_piso(c, cor="#0a1c40", k=0.3, seed=7, pedrinhas="#e8f6ff", n_pedras=10, rach="#cfeaff", n_rach=6)


def c_frente_x(c):
    D2.moldura_frente(c, "gelo", seed=5, cor="#7ab0d8", cor2="#cfeaff")


def m_fundo_x(c):
    D2.friso(c, 296, 312, "floco", **_FU)
    D2.quadro(c, 148, 60, 46, 38, moldura="#cfeaff", tela="#0c2456", kind="estrela", cor="#e8f6ff")
    D2.prateleira(c, 144, 160, 70, madeira="#9ac8e8", itens=("garrafa", "caneca", "caneca"), seed=2)
    D2.tapecaria(c, 520, 40, 44, 110, cor="#2a5aa8", trim="#cfeaff", kind="floco")
    D2.prateleira(c, 520, 200, 70, madeira="#9ac8e8", itens=("garrafa", "garrafa", "vela"), seed=4)
    D2.escudo_armas(c, 400, 90, cor="#2a5aa8", aco="#cfeaff", ouro="#9fe8ff", kind="floco")
    D2.manchar(c, 0, 345, "#0a1c40", 0.35, seed=8, lum_max=140)
    D2.pontos_luz(c, 26, 20, 330, "#cfeaff", 0.3, seed=8)


def m_meio_x(c):
    D2.cesta(c, 860, GY, 26, 16, cor="#9ac8e8", conteudo=["#9fe8ff", "#e8f6ff"])
    D2.item(c, "garrafa", 906, GY, 2, cor="#3a7ac8"); D2.item(c, "garrafa", 924, GY, 3, cor="#6fd8ff")
    D2.pedras_soltas(c, 240, GY + 8, 3, "#cfeaff", 2)
    D2.vaso_planta(c, 990, GY, 28, cor="#cfeaff", folha="#4a8ac8", folha2="#9fe8ff")
    D2.item(c, "pergaminho", 340, GY - 32); D2.item(c, "vela", 700, GY - 32, 2, cor="#e8f6ff")
    D2.tocha_chao(c, 240, GY, 36, cor_luz=_GI, haste="#9ac8e8", forca=0.3)


def m_chao_x(c):
    D2.desgaste_piso(c, cor="#0a1c40", k=0.3, seed=9, pedrinhas="#e8f6ff", n_pedras=8, rach="#cfeaff", n_rach=6)


def m_frente_x(c):
    D2.moldura_frente(c, "gelo", seed=6, cor="#7ab0d8", cor2="#cfeaff")


t_fundo = D2.mais(t_fundo, t_fundo_x); t_meio = D2.mais(t_meio, t_meio_x, outline=True); t_chao = D2.mais(t_chao, t_chao_x); t_frente = D2.mais(t_frente, t_frente_x)
l_fundo = D2.mais(l_fundo, l_fundo_x); l_meio = D2.mais(l_meio, l_meio_x, outline=True); l_chao = D2.mais(l_chao, l_chao_x); l_frente = D2.mais(l_frente, l_frente_x)
c_fundo = D2.mais(c_fundo, c_fundo_x); c_meio = D2.mais(c_meio, c_meio_x, outline=True); c_chao = D2.mais(c_chao, c_chao_x); c_frente = D2.mais(c_frente, c_frente_x)
m_fundo = D2.mais(m_fundo, m_fundo_x); m_meio = D2.mais(m_meio, m_meio_x, outline=True); m_chao = D2.mais(m_chao, m_chao_x); m_frente = D2.mais(m_frente, m_frente_x)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#0C2456", "#4A6A9A"), luz=("#9FE8FF", "#0A1C40"),
                    emissores=[emissor("RUNA", 22, 40, 120, 984, 372, "#6FD8FF", "#E8F6FF", tam=7, periodo=7),
                               emissor("BRILHO", 70, 0, 40, 1024, 370, "#DFF0FF", tam=1.4, periodo=5),
                               emissor("BRILHO", 14, 0, 150, 1024, 448, "#BFE8FF", tam=4, periodo=8, frente=True, alfa=0.45)],
                    vivos=[vivo("NEVE", "MEIO", 0, 0, a=1024, b=420, cor="#FFFFFF", cor2="#BFE8FF", n=26, alfa=0.55, seed=3, periodo=9),
                           vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=220, cor="#DFF0FF", cor2="#FFFFFF", n=26, alfa=0.9, seed=5)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=("#0C2456", "#BFE0F8"), luz=("#BFE8FF", "#0A1C40"),
                 emissores=[emissor("BRILHO", 60, 0, 120, 1024, 390, "#EAF6FF", tam=1.3, periodo=5),
                            emissor("VENTO", 20, -20, 40, 1044, 380, "#FFFFFF", tam=1.0, periodo=3.2, frente=True, alfa=0.5)],
                 vivos=[vivo("NEVE", "MEIO", 0, 0, a=1024, b=420, cor="#FFFFFF", cor2="#BFE8FF", n=34, alfa=0.8, seed=2, periodo=8),
                        vivo("NEVE", "FUNDO", 0, 0, a=768, b=360, cor="#EAF6FF", cor2="#FFFFFF", n=22, alfa=0.5, seed=4, periodo=10),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=230, cor="#DFF0FF", cor2="#FFFFFF", n=40, alfa=1.0, seed=6),
                        vivo("COMETA", "LONGE", 60, 20, a=240, b=110, cor="#CFF0FF", n=1, alfa=0.9, seed=7, periodo=12),
                        vivo("NEVE", "MEIO", 0, 0, a=320, b=320, cor="#FFFFFF", cor2="#BFE8FF", n=10, alfa=0.7, seed=8, periodo=6, frente=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#0C2456", "#4A6A9A"), luz=("#7FE0FF", "#0A1C40"),
                emissores=[emissor("BRILHO", 50, 8, 80, 1016, 380, "#BFF0FF", tam=1.3, periodo=4),
                           emissor("FAISCA", 12, 270, 190, 400, 330, "#9FE8FF", "#6FD8FF", tam=1.1, periodo=3.5, plano="FUNDO"),
                           emissor("BRILHO", 12, 0, 150, 1024, 448, "#BFE8FF", tam=4, periodo=8, frente=True, alfa=0.4)],
                vivos=[vivo("CRISTAL", "MEIO", 640, 290, a=140, b=80, cor="#6FD8FF", cor2="#E8FBFF", n=6, alfa=0.9, seed=4, periodo=4),
                       vivo("SOBE", "FUNDO", 260, 220, a=140, b=120, cor="#9FE8FF", cor2="#E8FBFF", n=14, alfa=0.8, seed=2, periodo=5, plus=True)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#0C2456", "#4A6A9A"), luz=("#9FE8FF", "#0A1C40"),
                 emissores=[emissor("FAISCA", 16, 290, 140, 480, 330, "#9FE8FF", "#6FD8FF", tam=1.1, periodo=3.5, plano="FUNDO"),
                            emissor("BRILHO", 40, 0, 100, 1024, 380, "#BFF0FF", tam=1.3, periodo=6),
                            emissor("BRILHO", 12, 0, 150, 1024, 448, "#BFE8FF", tam=4, periodo=8, frente=True, alfa=0.4)],
                 vivos=[vivo("COLUNA", "MEIO", 460, 330, a=60, b=8, cor="#E8F6FF", n=5, alfa=0.2, seed=6, periodo=4.8),
                        vivo("COLUNA", "MEIO", 580, 330, a=60, b=8, cor="#E8F6FF", n=5, alfa=0.2, seed=7, periodo=4.4)]),
}


# EXTRA_VIVOS (capricho): garante 3+ elementos vivos por ambiente
for _k, _a in AMBIENTES.items():
    _n = len(_a.vivos)
    if _n < 3:
        _a.vivos.append(vivo("SOBE", "MEIO", 0, 150, a=1024, b=230, cor="#C0F0FF", cor2="#FFFFFF", n=14, alfa=0.55, seed=31, periodo=9, plus=True))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("PASSAROS", "LONGE", 0, 90, a=3.0, b=110, cor="#303040", n=3, alfa=1.0, seed=41))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("FEIXE", "FUNDO", 380, 0, a=60, b=330, cor="#C0F0FF", n=1, alfa=0.2, seed=51))
