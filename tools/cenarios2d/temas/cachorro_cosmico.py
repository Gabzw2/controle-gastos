"""Tema CAO COSMICO: parque na lua.  Trabalho = posto de controle lunar com janela para a Terra; Lazer = parque lunar (roda-gigante, balanco);
Casa = casinha-domo aconchegante; Comer = piquenique lunar com food-truck foguete."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props import crystal, crystal_cluster, book_rows, rock
from props_cao_coruja import *
from mundo import YH

NOME = "Cão Cósmico"
PAL = dict(pedra="#3a4a6a", pedra_claro="#7a8ab0", piso="#8a90a8", madeira="#7a5a48", metal="#9aa6c0", ouro="#f0c040",
           luz="#bfe8ff", luz2="#58d8ff", tecido="#c8503a", neblina="#1c2440")
CEU = [(0, "#04061a"), (120, "#0a1236"), (240, "#18285a"), (340, "#2c3c78"), (448, "#3a4a86")]


def _ceu_lua(c, terra=(110, 120, 46), nebs=True):
    ceus.degrade(c, CEU)
    ceus.estrelas(c, 170, 300, ("#dff0ff", "#ffffff", "#ffe8b0"), grandes=5, seed=4)
    if nebs:
        ceus.nebulosa(c, ["#4a2a8a", "#1a5a8a"], 20, 250, seed=5, escala=70, forca=0.4)
    terra_astro(c, terra[0], terra[1], terra[2], seed=3)
    ceus.silhueta(c, 345, 40, 40, "#7a86a8", "#4a5478", haze=0.25, haze_cor="#8a9ac8", seed=21, rim="#c8d4f0", rim_k=0.45)
    ceus.silhueta(c, 392, 26, 26, "#5a6688", "#343c5c", haze=0.1, seed=22)


def _frente_lunar(c, seed=3, tipo="pedras"):
    frente_bordas(c, tipo, seed=seed, cor="#0c1020", cor2="#1a2238", n_glow=18, glow="#bfe8ff")


# ------------------------------------------------------------------------------------------------ TRABALHO: posto de controle lunar
def t_longe(c):
    _ceu_lua(c, terra=(300, 110, 70))


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#2e3c5e", base="#1c2844", seed=5, ruido=0.7, listras=64)
    arq.janela(c, 250, 36, 290, 190, estilo="redonda", cor="#aab6d0", vidro=None, grade=False)
    L.fill(ell(345, 163, 98) & ~ell(345, 163, 84), hx("#1c2438"))
    telao(c, 30, 70, 190, 160, cor="#58d8ff", n=2, seed=2, graf="#7affc0", forca=0.35)
    telao(c, 540, 60, 730, 150, cor="#7aa8ff", n=3, seed=5, graf="#ffd05a", forca=0.35)
    for x in (214, 506):
        arq.pilastra(c, x, 0, 345, 12, cor="#5a6a8c")
    for k in range(4):
        L.fill(rect(int(560 + k * 40), 176, int(580 + k * 40), 180), hx("#58d8ff") if k % 2 else hx("#f0c040"))
        L.glow(570 + k * 40, 178, 9, hx("#58d8ff") if k % 2 else hx("#f0c040"), 0.35)
    tubos_teto(c, 6, "#5a6a8c", n=2)
    arq.rodape(c, 322, 345, "#4a5878")
    quadro(c, 100, 215, 50, 34, "#aab6d0", "mapa", ("#2c3a5a", "#58d8ff"), seed=3)
    for x in (88, 118):
        L.fill(ell(x, 262, 3), hx("#ff5a5a"))
    placa(c, 640, 210, 40, 22, "#f0c040", "#2a2a30")


def t_chao(c):
    chaos.lajes(c, "#3a4a6c", tile=96, seed=3, haze=("#1c2440", 0.5, 60))
    chaos.tapete(c, y0=352, y1=420, x0=60, x1=964, cor="#243050", borda="#f0c040", faixa="#3a4a7a", losango=("#f0c040", "#243050"), franjas=None, brilho="#58d8ff")


def t_meio(c):
    L = c.L
    ty = escrivaninha(c, 235, GY + 3, w=250, h=48, tampo="#8a98b8", corpo="#4a5878")
    monitor(c, 170, ty, 56, 38, tela="#58d8ff", graf=("#7affc0", "linha"), seed=1)
    monitor(c, 238, ty, 52, 34, tela="#7aa8ff", graf=("#ffd05a", "velas"), seed=2)
    monitor(c, 298, ty, 40, 28, tela="#58ffb0", seed=3)
    osso(c, 126, ty - 3, 18, ang=0.1)
    cadeira(c, 392, GY + 2, -1, "#d85a3a", 62)
    arquivo(c, 70, GY, 36, 70, "#6a7a98")
    antena_parab(c, 850, GY, 110, "#e8ecf4", 32)
    orbe(c, 760, GY - 54, 11, "#58d8ff", pedestal="#7a8ab0", yb=GY)
    caixas = [(930, 30, 28), (962, 22, 20)]
    for x, w, h in caixas:
        L.paint(rect(x - w / 2, GY - h, x + w / 2, GY), hx("#6a7a98"), ld=(-0.5, -0.8), tones=4)
        L.fill(rect(int(x - w / 2), int(GY - h / 2), int(x + w / 2), int(GY - h / 2) + 1), hx("#f0c040"))
    planta(c, 880, GY, 44, "#8a90a8", "#58d890", seed=2)
    tigela_cao(c, 690, GY + 2, 22, "#d84a4a", osso_=True)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_lunar(c, 5, "canos")


# ------------------------------------------------------------------------------------------------ LAZER: parque lunar
def l_longe(c):
    _ceu_lua(c, terra=(120, 120, 52))


def l_fundo(c):
    L = c.L
    ceus.silhueta(c, 318, 34, 30, "#8a96b8", "#5a6688", haze=0.35, haze_cor="#9aa8d0", seed=31, rim="#dde6ff", rim_k=0.4)
    domo_vidro(c, 110, 346, 150, 76, "#9ae0ff", "#b8c4dc", 55)
    for x, h in ((70, 28), (130, 40)):
        L.paint(rect(x - 10, 346 - h, x + 10, 346), hx("#7a86a8"), ld=(-0.6, -0.5), tones=3)
    roda_gigante(c, 470, 350, r=78)
    foguete(c, 640, 350, 120, "#e8ecf4", "#d83a3a", "#d83a3a")
    modulo(c, 720, 350, 90, 46, "#c8d0e0", "#58d8ff")
    for x in (20, 300, 560):
        L.fill(rect(x, 330, x + 1, 346), hx("#aab0bc")); L.fill(ell(x, 329, 2), hx("#ff5050"))
    c.ilumina(470, 272, 120, "#ffd86a", 0.3, "PULSO", prof=60, tremor=0.1)


def l_chao(c):
    chaos.terreno(c, "#8a90a8", "#5a6078", "rocha", seed=9, amp=14, rim="#c8d0e8", pontos=("#aab2cc", 90))
    for cx, cy, rx, ry in ((170, 420, 70, 10), (840, 412, 54, 8), (520, 438, 90, 9)):
        cratera_chao(c, cx, cy, rx, ry, "#6a7084", "#b8c0d8")


def l_meio(c):
    L = c.L
    balanco(c, 170, GY, 124, 98, "#d8503a", "#f0c040")
    gangorra(c, 310, GY, 140, "#4a8ad8", inclina=0.2)
    poste(c, 385, GY, 150, "#4a5878", "#ffe8a0", 0.55, braco=-1)
    escorregador(c, 780, GY, 92, 84, "#e8a030")
    bandeira(c, 940, GY, 120, 54, "#e8e8f0", "#d83a3a")
    estatua_osso(c, 690, GY, 86)
    banco(c, 600, GY, 66, "#c8503a")
    rock(L, 450, GY + 10, 22, 10, "#7a8098", 3)
    bola(c, 560, GY + 4, 8, "#f0c040", "#d83a3a")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_lunar(c, 6, "pedras")


# ------------------------------------------------------------------------------------------------ CASA: casinha-domo
def c_longe(c):
    _ceu_lua(c, terra=(380, 130, 64))


def c_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#6a4a58", larg=22, seed=8, horizontal=True)
    arq.teto_escuro(c, 90, 0.55)
    arq.janela(c, 270, 40, 290, 180, estilo="arco", cor="#d8b078", vidro=None)
    arq.janela(c, 60, 90, 240, 70, estilo="redonda", cor="#d8b078", vidro=None, grade=False)
    festao(c, 6, 250, 20, 22, 9)
    festao(c, 500, 760, 24, 24, 10)
    quadro(c, 590, 130, 50, 36, "#d8b078", "retrato", ("#b8a0d0", "#6a4a7a"))
    quadro(c, 660, 112, 30, 24, "#d8b078", "paisagem", ("#6a8ac0", "#4a8a5a"))
    prateleira(c, 612, 200, 110, "#8a6a48", "livros", seed=3)
    L.paint(ell(160, 90, 4), hx("#ffd86a"))
    arq.rodape(c, 322, 345, "#4a3040")
    lanterna_papel(c, 480, 90, 12, "#ffcf70", fio=90, forca=0.45)


def c_chao(c):
    chaos.tabuas(c, "#7a5a48", seed=6, tile=300, haze=("#2a1c28", 0.4, 60))
    chaos.tapete(c, y0=345, y1=430, x0=330, x1=700, cor="#c8503a", borda="#f4e8d0", faixa="#e8806a", losango=("#f4e8d0", "#a83a2a"), franjas="#f4e8d0")


def c_meio(c):
    L = c.L
    cama_cao(c, 200, GY + 8, 160, "#c8503a", "#f4e8d0")
    osso(c, 160, GY - 20, 30, ang=0.3)
    c_ = candelabro  # noqa
    book_rows(L, 880, 190, 980, GY + 2, 5, np.random.default_rng(8), shelf="#4a3040")
    orbe(c, 790, GY - 50, 12, "#ffb050", pedestal="#d8b078", yb=GY)
    planta(c, 70, GY, 56, "#d8b078", "#58d890", seed=4)
    planta(c, 840, GY + 2, 50, "#d8b078", "#7ad870", seed=9)
    tigela_cao(c, 330, GY + 3, 22, "#4a8ad8", osso_=False)
    tigela_cao(c, 360, GY + 3, 18, "#d8b078")
    lareira(c, 640, 345, w=110, h=100, cor_luz="#ff9a50", pedra="#8a6a58", tipo="BRASA")
    mesa_baixa(c, 790, GY + 2, 80, 20, "#8a6a48", "#5a3c28")
    pix.outline(L, 0.3)


def c_frente(c):
    frente_bordas(c, "cortina", seed=7, cor="#2a1018", cor2="#401a28", n_glow=10, glow="#ffd890")


# ------------------------------------------------------------------------------------------------ COMER: piquenique + food truck foguete
def m_longe(c):
    _ceu_lua(c, terra=(400, 100, 56))


def m_fundo(c):
    L = c.L
    ceus.silhueta(c, 322, 40, 34, "#8a96b8", "#5a6688", haze=0.3, haze_cor="#9aa8d0", seed=41, rim="#dde6ff", rim_k=0.4)
    domo_vidro(c, 640, 350, 170, 86, "#9ae0ff", "#b8c4dc", 55)
    for x in (610, 650, 690):
        arvore(c, x, 348, 34, "copa", "#6a4a38", "#58d890", "#9aff8a", seed=x)
    foguete(c, 120, 350, 140, "#e8ecf4", "#e8a030", "#e8a030", janela="#ffd86a")
    modulo(c, 300, 350, 100, 52, "#c8d0e0", "#ffd86a")
    festao(c, 20, 420, 250, 30, 12)
    c.ilumina(300, 330, 100, "#ffd86a", 0.25, "PULSO", prof=60, tremor=0.2)


def m_chao(c):
    chaos.terreno(c, "#8a90a8", "#5a6078", "rocha", seed=13, amp=12, rim="#c8d0e8", pontos=("#aab2cc", 70))
    chaos.pedras_caminho(c, 408, 200, 880, 76, "#aab2cc", seed=3)


def m_meio(c):
    L = c.L
    ty = mesa_piquenique(c, 520, GY + 4, 190, 36, ("#d84a4a", "#f4ecd8"))
    for x in (452, 520, 590):
        prato(c, x, ty + 2, 16, "#c8803a", "#f4ecd8")
    tigela_cao(c, 480, ty + 4, 16, "#4a8ad8", osso_=True)
    jarra(c, 560, ty - 4, 14, "#58a8d8", "#9ae0ff")
    osso(c, 500, ty + 1, 14)
    # food truck foguete (a direita)
    foguete(c, 850, GY + 4, 170, "#f4ecd8", "#d83a3a", "#d83a3a", janela="#ffd86a")
    L.paint(rect(790, GY - 56, 910, GY - 50), hx("#d83a3a"), ld=(0, -1), tones=3)
    toldo(c, 786, 914, GY - 62, ("#d83a3a", "#f4ecd8"), 18, 14)
    placa(c, 790, GY - 100, 36, 20, "#2a2a30", "#f0c040")
    balcao = bancada(c, 770, GY + 4, 74, 34, "#f4ecd8", "#c8503a", 2)
    prato(c, 760, balcao + 2, 12, "#c8803a", "#f4ecd8")
    banco(c, 300, GY + 2, 70, "#c8503a")
    ty2 = mesa_piquenique(c, 220, GY + 4, 120, 30, ("#4a8ad8", "#f4ecd8"))
    bule_cha(c, 220, ty2 - 6, 8, "#d8e0f0")
    xicara(c, 250, ty2 - 2, 5)
    bau(c, 700, GY + 2, 40, 28, "#4a78b8", "#d8e0f0")
    festao(c, 140, 460, 190, 24, 11)
    for x in (140, 460):
        L.paint(rect(x - 2, 190, x + 2, GY + 4), hx("#5a3c28"), ld=(-1, 0), tones=3)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_lunar(c, 8, "pedras")


_NOITE = ("#04061A", "#3A4A86")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#0A1236", "#3A4A6C"), luz=("#BFE8FF", "#0C1020"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#BFE8FF", tam=1.4, periodo=6)],
                    vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFF0FF", n=26, alfa=0.9, seed=3),
                           vivo("COMETA", "LONGE", 40, 30, a=200, b=80, cor="#BFE8FF", alfa=0.8, seed=2, periodo=14),
                           vivo("SOBE", "MEIO", 120, 300, a=240, b=70, cor="#58D8FF", n=12, alfa=0.5, seed=4, periodo=6, plus=True)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#DDE6FF", "#0C1020"),
                 emissores=[emissor("BRILHO", 40, 0, 60, 1024, 380, "#DDE6FF", tam=1.4, periodo=6),
                            emissor("VENTO", 10, 0, 280, 1024, 390, "#AAB2CC", tam=1.2, periodo=9, alfa=0.5)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFF0FF", n=34, alfa=0.9, seed=5),
                        vivo("COMETA", "LONGE", 200, 20, a=240, b=90, cor="#FFFFFF", alfa=0.9, seed=3, periodo=11),
                        vivo("CRISTAL", "FUNDO", 400, 230, a=140, b=120, cor="#FFF0A0", n=10, alfa=0.9, seed=6)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#0A1236", "#7A5A48"), luz=("#FFC890", "#1A1018"),
                emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFE0B0", tam=1.4, periodo=6),
                           emissor("FAISCA", 10, 600, 270, 680, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFF0FF", n=24, alfa=0.9, seed=7),
                       vivo("COLUNA", "MEIO", 900, 340, a=40, b=6, cor="#FFE8B0", n=4, alfa=0.14, seed=5, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_NOITE, luz=("#FFE8A0", "#0C1020"),
                 emissores=[emissor("BRILHO", 36, 0, 60, 1024, 380, "#FFE8A0", tam=1.4, periodo=6),
                            emissor("VAPOR", 8, 780, 320, 900, 360, "#F4ECD8", tam=1.5, periodo=5, alfa=0.5)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFF0FF", n=30, alfa=0.9, seed=9),
                        vivo("COLUNA", "MEIO", 860, 330, a=60, b=10, cor="#F4ECD8", n=5, alfa=0.18, seed=7, periodo=5),
                        vivo("COMETA", "LONGE", 100, 40, a=220, b=70, cor="#BFE8FF", alfa=0.8, seed=8, periodo=15)]),
}
