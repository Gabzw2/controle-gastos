"""Tema UNICORNIO DE OURO: templo dourado.  Trabalho = sala do templo com pilares, pergaminhos e altar; Lazer = jardim do templo com arvores douradas, fonte e escadaria;
Casa = cela de meditacao com braseiro e janela de arco; Comer = salao de banquete com mesa longa e lustres dourados."""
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
NOME = "Unicórnio de Ouro"
PAL = dict(pedra="#d8b868", pedra_claro="#d8b068", piso="#c8a050", madeira="#8a5a28", metal="#d8b050", ouro="#ffd860",
           luz="#fff0b0", luz2="#ffc860", tecido="#c8502a", neblina="#d8b878", folha="#c8a830")


def _ceu(c, seed=3, templo=True):
    ceus.degrade(c, [(0, "#d8a040"), (150, "#e8c068"), (290, "#f0d898"), (448, "#d8b880")])
    c.L.glow(256, 250, 220, hx("#f8e0a0"), 0.4, ry=140)
    ceus.nuvens(c, [(100, 70, 80, 14, "#e8d098"), (350, 110, 100, 16, "#e8c888"), (450, 50, 50, 10, "#e8d098")], seed=seed)
    ceus.silhueta(c, 335, 34, 36, "#b88838", "#a07028", haze=0.45, haze_cor="#e8d090", seed=seed + 2)
    if templo:
        pagode_silh(c, 380, 395, "#a87838", 4, 70, 24, "#fff0b0")
    ceus.silhueta(c, 395, 24, 28, "#987028", "#806020", haze=0.2, haze_cor="#e8d090", seed=seed + 4)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (60, 1220):
        c.L.paint(rect(x - 22, 0, x + 22, 470), hx("#7a4a18"), ld=(-1, 0), tones=3)
        c.L.paint(rect(x - 28, 400, x + 28, 470), hx("#a8742a"), ld=(0, -1), tones=3)
    for x in (320, 660, 980):
        c.L.fill(line([(x - 40, 0), (x, 30), (x + 40, 0)], 3), hx("#a8742a")); c.L.fill(ell(x, 36, 6, 6), hx("#ffd860"))
    for _ in range(30):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(3, 7), hx("#fff0b0"), rng.uniform(.12, .26))


# ---------------------------------------------------------------------------------------------- TRABALHO (sala do templo)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    arq.parede_lisa(c, 0, 345, "#d0a050", "#a07028", seed=3, ruido=0.5)
    for x in range(30, 768, 60):
        c.L.fill(rect(x, 60, x + 2, 300), hx("#c89848"))
    arq.arco(c, 384, 330, 200, 270, cor="#d8b050", espessura=16)
    c.L.cut(rect(0, 0, 0, 0))
    for x in (30, 220, 550, 738): arq.pilar(c, x, 0, 345, 24, cor="#d8b068")
    kakemono(c, 120, 80, 40, 150, "#e8d098", "#8a5a18", "#8a5a18"); kakemono(c, 650, 80, 40, 150, "#e8d098", "#8a5a18", "#8a5a18")
    arq.rodape(c, 316, 345, "#a87828"); arq.viga_teto(c, h=16, cor="#8a5a18", passo=128, larg=10)
    lustre(c, 384, 40, 22, "#d8b050", "#fff0b0", 4, 30, "CHAMA", 0.3)
def t_chao(c): chaos.lajes(c, "#d8b060", tile=90, seed=3, haze=("#d8b878", 0.3, 60)); chaos.tapete(c, y0=354, y1=430, x0=240, x1=830, cor="#a8301a", borda="#ffd860", faixa="#e88a3a", losango=("#ffd860", "#6a1a0a"), brilho="#fff0b0")
def t_meio(c):
    altar(c, 130, GY + 4, 130, 70, "#8a5a28", "#ffd860", "#ffc860")
    estante(c, 960, GY + 4, 96, 190, "#8a5a28", seed=8, itens=["#c8502a", "#ffd860", "#e8d098", "#8a5a18"])
    ty = mesa(c, 780, GY + 4, w=130, h=30, tampo="#a8742a", perna="#6a4018")
    pergaminho(c, 760, ty, 28); calice(c, 810, ty, "#ffd860", "#c8502a")
    sino_templo(c, 330, GY - 40, 16, "#ffd860"); c.L.fill(rect(318, GY - 60, 342, GY - 56), hx("#8a5a28")); c.L.fill(rect(328, GY - 60, 332, GY - 46), hx("#8a5a28"))
    lanterna_pedra(c, 470, GY + 2, 50, "#d8b868", "#ffd890", 0.45)
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (jardim do templo)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    ceus.silhueta(c, 300, 30, 40, "#b88838", "#a07028", haze=0.35, haze_cor="#e8d090", seed=11)
    for x in (80, 250, 560, 700): arvore(c, x, 346, 220 + (x % 50), "copa", "#7a4a18", "#d8a830", "#ffd860")
    for k in range(7): c.L.paint(rect(300 - k * 10, 346 - k * 9, 470 + k * 10, 346 - k * 9 + 9), hx("#c8a860"), ld=(0, -1), tones=3, grain=0.3, seed=k)
    pagode_silh(c, 384, 290, "#a87838", 3, 60, 22, "#fff0b0")
def l_chao(c): chaos.terreno(c, "#c8a048", "#a07828", "areia", seed=4, amp=8, rim="#fff0b0"); chaos.pedras_caminho(c, 416, 40, 1000, 62, "#d8b878", seed=3)
def l_meio(c):
    luz_sol(c, 256, 80, "#fff0c0", 0.5)
    fonte_agua(c, 800, GY + 6, 48, "#d8b878", "#ffe890")
    coluna_marmore(c, 90, GY - 150, GY + 4, 24, "#d8b068", "#ffd860"); coluna_marmore(c, 220, GY - 150, GY + 4, 24, "#d8b068", "#ffd860")
    estatua_raposa(c, 960, GY + 4, 60, "#d8b868", "#c8502a", None, -1) if False else None
    lanterna_pedra(c, 330, GY + 2, 56, "#d8b868", "#ffd890", 0.45)
    moita_flor(c, 460, GY + 6, 56, 30, "#a89828", "#ffd860", seed=3); moita_flor(c, 600, GY + 6, 56, 30, "#a89828", "#fff0b0", seed=5)
    banco(c, 960, GY + 4, 70, "#8a5a28")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (cela de meditacao)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_bambu(c, 0, 345, "#d8b868", "#7a5a28", seed=4, larg=13)
    arq.janela(c, 520, 60, 260, 120, estilo="arco", cor="#d8b050", vidro=None)
    c.L.shaft([(520, 70), (640, 70), (760, 345), (400, 345)], hx("#fff0b0"), 0.18)
    arq.parede_shoji(c, 60, 80, 240, 290, "#7a4a18", "#e8d098", 30, "#ffc860")
    for x in (30, 280, 740): arq.pilastra(c, x, 0, 345, 14, cor="#8a5a28")
    arq.rodape(c, 322, 345, "#7a4a18"); arq.viga_teto(c, h=16, cor="#6a3a10", passo=128, larg=10)
    lanterna_papel(c, 360, 54, 10, "#ffd890", fio=54, forca=0.4)
def c_chao(c):
    chaos.tabuas(c, "#a8742a", seed=4, tile=300)
    c.L.paint(rect(150, 352, 880, 434), hx("#c8b060"), ld=(0, -1), tones=3, grain=0.3, seed=4)
    for x in range(150, 881, 122): c.L.fill(rect(x, 352, x + 1, 434), hx("#5a4818"))
    c.L.fill(rect(150, 352, 880, 353), hx("#5a4818")); c.L.fill(rect(150, 433, 880, 434), hx("#5a4818"))
def c_meio(c):
    futon(c, 220, GY + 8, 170, "#c8502a", "#e8d098")
    braseiro(c, 760, GY + 4, 38, "#ffb040", "#8a6a28", 0.55, 40)
    altar(c, 900, GY + 4, 100, 60, "#8a5a28", "#ffd860", "#ffc860")
    c.L.paint(ell(540, GY + 4, 40, 12), hx("#c8502a"), ld=(0, -1), tones=3); c.L.paint(ell(540, GY - 4, 30, 12), hx("#e88a3a"), ld=(0, -1), tones=3)   # almofada de meditacao
    jarra(c, 80, GY + 4, 24, "#d8b868"); pilha_livros(c, 360, GY + 6, 3, 24, seed=3)
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (salao de banquete)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    arq.parede_lisa(c, 0, 345, "#d0a050", "#a07028", seed=6, ruido=0.5)
    for x0 in (60, 300, 540): arq.janela(c, x0, 50, 270, 80, estilo="gotica", cor="#d8b050", vidro=None)
    for x in (24, 264, 504, 744): arq.pilar(c, x, 0, 345, 22, cor="#d8b068")
    estandarte(c, 190, 24, 30, 130, "#a8301a", "#ffd860", "sol"); estandarte(c, 640, 24, 30, 130, "#a8301a", "#ffd860", "sol")
    arq.rodape(c, 316, 345, "#a87828"); arq.viga_teto(c, h=16, cor="#8a5a18", passo=128, larg=10)
    for x in (130, 400, 660): lustre(c, x, 56, 26, "#d8b050", "#fff0b0", 5, 36, "CHAMA", 0.3)
def m_chao(c): chaos.lajes(c, "#d0a858", tile=88, seed=6, haze=("#d8b878", 0.3, 60))
def m_meio(c):
    ty = mesa(c, 780, GY + 4, w=300, h=40, tampo="#a8742a", perna="#6a4018", toalha="#c8502a")
    for x, cc in ((680, "#e03a3a"), (720, "#ffd860"), (840, "#8ad050"), (880, "#e8903a")): fruta(c, x, ty, 7, cc)
    assado(c, 780, ty - 2, 30, "#c87a3a", True); tigela(c, 740, ty, 16, "#ffd860", "#fff0b0"); jarra(c, 820, ty, 16, "#d8b868"); calice(c, 900, ty, "#ffd860", "#a8301a"); pao(c, 660, ty, 12)
    for x in (680, 880): cadeira(c, x, GY + 4, 1 if x < 780 else -1, "#8a5a28", 50)
    c.L.paint(rect(60, GY - 60, 200, GY + 4), hx("#8a5a28"), ld=(0, -1), tones=3); c.L.paint(rect(54, GY - 70, 206, GY - 58), hx("#a8742a"), ld=(0, -1), tones=3)
    for x in (90, 130, 170): jarra(c, x, GY - 70, 18, "#d8b868")
    barril(c, 300, GY + 4, 28, 36, "#8a5a28")
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_OURO = ("#F0C870", "#F4D8A0")
def _br(n=28): return emissor("BRILHO", n, 0, 60, 1024, 380, "#FFF0B0", tam=1.5, periodo=6)
def _nuv(): return vivo("NUVENS", "LONGE", 0, 50, a=512, b=100, cor="#FFF4D0", n=3, alfa=0.7, seed=3, periodo=40)
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_OURO, luz=("#FFF0B0", "#5A3A10"),
                    emissores=[_br(24)], vivos=[vivo("FEIXE", "FUNDO", 300, 20, a=170, b=320, cor="#FFF8C0", n=1, alfa=0.16, seed=2), vivo("CHAMA", "MEIO", 100, 305, a=14, b=22, cor="#FFB040", cor2="#FFF0B0", n=1, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_OURO, luz=("#FFF0B0", "#5A3A10"),
                 emissores=[_br(36), emissor("FOLHA", 12, 0, 0, 1024, 220, "#D8A830", "#FFD860", tam=2.0, periodo=10, frente=True)], vivos=[_nuv(), vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=100, cor="#8A5A18", n=4, seed=4), vivo("FEIXE", "FUNDO", 150, 0, a=80, b=340, cor="#FFF8C0", n=1, alfa=0.2, seed=5)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_OURO, luz=("#FFC860", "#5A3A10"),
                emissores=[_br(22), emissor("BRASA", 8, 730, 280, 790, 340, "#FFB040", tam=1.2, periodo=3)], vivos=[vivo("CHAMA", "MEIO", 748, 322, a=26, b=34, cor="#FF9A30", cor2="#FFE070", n=1, seed=2)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_OURO, luz=("#FFF0B0", "#5A3A10"),
                 emissores=[_br(24)], vivos=[vivo("COLUNA", "MEIO", 780, 330, a=60, b=14, cor="#FFFFFF", n=4, alfa=0.15, seed=3, periodo=5)]),
}
