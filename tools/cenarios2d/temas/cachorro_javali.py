"""Tema CAO JAVALI: floresta da montanha selvagem.  Trabalho = oficina/cabana de rastreador; Lazer = campina rochosa com cachoeira e lama;
Casa = toca na caverna com cama de palha; Comer = acampamento noturno com espeto na fogueira."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import tronco_gigante, raiz, pinheiro_nevado
from props import crystal, crystal_cluster, book_rows, rock
from props_cao_coruja import *
from props_cao_coruja_2 import *
from mundo import YH

NOME = "Cão Javali"
PAL = dict(pedra="#5a5a60", pedra_claro="#8a8a90", piso="#5a4a32", madeira="#5a3c28", metal="#7a7a84", ouro="#c8a050",
           luz="#ffd890", luz2="#ff9a40", tecido="#7a3a2a", neblina="#1c1a18", folha="#2a5a38", folha2="#3a7a48")


def _ceu_montanha(c, noite=False):
    if noite:
        ceus.degrade(c, [(0, "#05071a"), (160, "#10183a"), (300, "#26325a"), (448, "#2a3a4a")])
        ceus.estrelas(c, 150, 260, ("#dff0ff", "#ffffff", "#ffe8b0"), grandes=3, seed=4)
        ceus.astro(c, 120, 80, 18, "#e8ecf4", brilho=0.5)
        ceus.pico(c, 140, 150, 130, 400, "#2a3a56", "#9ab0d0", seed=3, haze=0.3, haze_cor="#3a4a6a")
        ceus.pico(c, 380, 120, 140, 400, "#222f4a", "#9ab0d0", seed=5, haze=0.3, haze_cor="#3a4a6a")
        ceus.arvores_silh(c, 392, "#101c2a", n=22, h=(70, 140), larg=(22, 40), tipo="pinheiro", seed=3)
        ceus.arvores_silh(c, 432, "#0a1420", n=16, h=(80, 160), larg=(26, 44), tipo="pinheiro", seed=6)
    else:
        ceus.degrade(c, [(0, "#4a7aa8"), (150, "#8ab0c8"), (290, "#d8dcd0"), (448, "#b8c0a8")])
        ceus.nuvens(c, [(100, 80, 70, 16, "#f4f4f0"), (380, 60, 80, 18, "#f4f4f0")], seed=3)
        ceus.pico(c, 120, 130, 140, 400, "#6a7a8a", "#f0f4f8", seed=3, haze=0.35, haze_cor="#d8dcd0")
        ceus.pico(c, 370, 110, 150, 400, "#5a6a7a", "#f0f4f8", seed=5, haze=0.3, haze_cor="#d8dcd0")
        ceus.pico(c, 500, 190, 90, 400, "#5a6a7a", None, seed=8, haze=0.4, haze_cor="#d8dcd0")
        ceus.arvores_silh(c, 392, "#3a5a48", n=20, h=(70, 130), larg=(22, 40), tipo="pinheiro", seed=3)
        ceus.arvores_silh(c, 432, "#2a4a38", n=16, h=(80, 150), larg=(26, 44), tipo="pinheiro", seed=6)


def _frente(c, seed=3, tipo="galhos", noite=False):
    if tipo == "galhos":
        frente_bordas(c, "galhos", seed=seed, cor="#0a1a10" if noite else "#10281a", cor2="#14301c", n_glow=10, glow="#fff0a0")
    else:
        frente_bordas(c, tipo, seed=seed, cor="#14100c", cor2="#241a14", n_glow=10, glow="#ffb060")


# ------------------------------------------------------------------------------------------------ TRABALHO: oficina de rastreador
def t_longe(c):
    _ceu_montanha(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#4a3220", larg=34, seed=9, horizontal=True)
    arq.teto_escuro(c, 90, 0.55)
    for x in (20, 740):
        L.paint(rect(x, 0, x + 18, 345), hx("#3a2418"), ld=(-1, 0), tones=3, grain=0.4, seed=x)
    quadro(c, 300, 110, 110, 74, "#6a4a2c", "mapa", ("#d8c898", "#3a6a3a"), seed=9)
    pele_boa(c, 150, 40, 56, 90, "#8a5a38", "#3a2214", seed=3)
    pele_boa(c, 610, 40, 60, 100, "#6a4a38", "#2a1a10", seed=4)
    cranio_javali(c, 460, 80, 1.6)
    cranio_javali(c, 460 + 120, 150, 1.2)
    L.paint(rect(330, 220, 500, 226), hx("#3a2418"), ld=(0, -1), tones=3)
    for x in (350, 400, 450):
        L.fill(line([(x, 226), (x, 250)], 1), hx("#b89858"))
        L.paint(ell(x, 254, 8, 4), hx("#b89858"), ld=(0, -1), tones=3)
    lanterna_papel(c, 250, 50, 11, "#ffb050", fio=50, forca=0.5)
    arq.rodape(c, 322, 345, "#3a2418")


def t_chao(c):
    chaos.tabuas(c, "#5a4028", seed=12, tile=240, haze=("#1c1208", 0.5, 60))
    c.L.paint(ell(520, 410, 190, 22), hx("#6a4a32"), ld=(0, -1), tones=4, grain=0.5, seed=4)


def t_meio(c):
    L = c.L
    ty = bancada(c, 200, GY + 4, 220, 52, "#8a6a40", "#4a3220", 3)
    machado_tronco(c, 130, ty + 4, 30)
    corda_rolo(c, 210, ty + 2, 11)
    pergaminho(c, 260, ty + 1, 26)
    lareira(c, 830, 345, w=190, h=150, cor_luz="#ff9a40", pedra="#6a6a70", tipo="BRASA")
    lenha_pilha(c, 700, GY + 4, 70, 40)
    pele_boa(c, 960, GY - 60, 40, 60, "#7a4a30", "#3a2214", seed=5)
    tronco_caido(c, 430, GY + 10, 70, 9)
    tigela_cao(c, 600, GY + 9, 20, "#8a5a38", osso_=True)
    barril(c, 70, GY + 3, 30, 44, "#5a3c28")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5, "moveis")


# ------------------------------------------------------------------------------------------------ LAZER: campina rochosa
def l_longe(c):
    _ceu_montanha(c)


def l_fundo(c):
    L = c.L
    ceus.pico(c, 130, 210, 120, 352, "#6a6a72", "#e8eef4", seed=11, haze=0.1, haze_cor="#d8dcd0")
    ceus.pico(c, 640, 190, 130, 352, "#5a5a66", "#e8eef4", seed=12, haze=0.1, haze_cor="#d8dcd0")
    ceus.arvores_silh(c, 350, "#2a5a38", n=14, h=(120, 220), larg=(36, 60), tipo="pinheiro", seed=13)
    ceus.pico(c, 390, 120, 150, 352, "#58586a", "#e8eef4", seed=15, haze=0.05, haze_cor="#d8dcd0")
    cachoeira_larga(c, 386, 140, 330, 96, "#e8f8ff", "#6aa8c8", "#4a4a58", 4, seed=5)
    for x in (60, 710):
        pinheiro_nevado(c, x, 352, 230, "#2a5a38", "#e8f0f4", None, 7, seed=x)


def l_chao(c):
    chaos.terreno(c, "#6a7a4a", "#4a5a3a", "musgo", seed=21, amp=12, rim="#b8c878", pontos=("#8a9a5a", 40))
    poca_lama(c, 760, 418, 110, 12, "#5a4028", "#8a6a48", seed=2)
    chaos.poca(c, 260, 424, 100, 10, "#4a88a8", "#d8f4ff", seed=3)


def l_meio(c):
    L = c.L
    pinheiro_nevado(c, 80, GY + 6, 270, "#2a5a38", "#e8f0f4", None, 7, seed=3)
    rock(L, 220, GY + 8, 50, 28, "#7a7a82", 4)
    rock(L, 270, GY + 12, 30, 16, "#6a6a72", 5)
    tronco_caido(c, 420, GY + 12, 110, 10)
    samambaia(c, 560, GY + 6, 36)
    samambaia(c, 600, GY + 6, 30)
    rock(L, 900, GY + 8, 60, 34, "#7a7a82", 8)
    cogumelo(c, 700, GY + 4, 22, "#c03a3a")
    cogumelo(c, 726, GY + 4, 16, "#e8c050")
    cranio_javali(c, 860, GY - 2, 1.0)
    osso(c, 640, GY + 12, 14, ang=0.2)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6, "galhos")


# ------------------------------------------------------------------------------------------------ CASA: toca na caverna
def c_longe(c):
    _ceu_montanha(c, True)


def c_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, "#4a4048", seed=8, estratos=16, brilho="#ffb060")
    arq.teto_escuro(c, 100, 0.7)
    hole = ell(560, 200, 100, 120) & (pix.YY < 330)
    L.cut(hole)
    L.paint(ell(560, 200, 110, 130) & ~ell(560, 200, 100, 120) & (pix.YY < 335), hx("#2a2430"), ld=(0, -1), tones=3, grain=0.5, seed=2)
    for x, h in ((80, 70), (180, 50), (300, 80), (420, 60), (660, 70), (720, 50)):
        estalactite(c, x, 0, h, 18, cor="#6a606a", seed=x)
    pele_boa(c, 170, 80, 72, 104, "#7a4a30", "#3a2214", seed=3)
    cranio_javali(c, 330, 150, 1.5)
    pele_boa(c, 640, 70, 54, 82, "#5a4030", "#2a1a10", seed=7)
    L.fill(ell(330, 150, 1), (0, 0, 0))


def c_chao(c):
    chaos.terreno(c, "#4a3e3a", "#2a2220", "rocha", seed=23, amp=10, rim="#7a6a62", pontos=("#6a5a52", 70))
    c.L.paint(ell(540, 416, 220, 22), hx("#8a6a38"), ld=(0, -1), tones=4, grain=0.5, seed=7)


def c_meio(c):
    L = c.L
    ninho(c, 200, GY + 8, 220, 48, "#8a6a3a", None, "#c8a860")
    pele_chao(c, 200, GY + 10, 60, 11, "#7a4a30", "#3a2214", seed=2)
    fogueira(c, 620, GY + 4, 40, "#ff9a40", 0.8, 56)
    rock(L, 590, GY + 8, 16, 8, "#6a6068", 3); rock(L, 654, GY + 8, 16, 8, "#6a6068", 4)
    cranio_javali(c, 430, GY - 2, 1.0)
    osso(c, 470, GY + 8, 16, ang=0.3)
    osso(c, 340, GY + 12, 12, ang=-0.2)
    estalagmite(c, 780, GY + 6, 60, 22, "#6a606a", 4)
    estalagmite(c, 840, GY + 6, 40, 16, "#5a5058", 6)
    barril(c, 940, GY + 4, 34, 46, "#5a3c28")
    tigela_cao(c, 330, GY + 6, 20, "#8a5a38", osso_=True)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7, "pedras")


# ------------------------------------------------------------------------------------------------ COMER: acampamento
def m_longe(c):
    _ceu_montanha(c, True)


def m_fundo(c):
    L = c.L
    ceus.silhueta(c, 330, 30, 30, "#14203a", "#0c1626", haze=0.2, haze_cor="#26325a", seed=61)
    ceus.arvores_silh(c, 350, "#0e1a26", n=14, h=(130, 230), larg=(36, 60), tipo="pinheiro", seed=17)
    for x in (80, 700):
        pinheiro_nevado(c, x, 352, 250, "#12281e", "#9ab0c0", None, 7, seed=x)
    c.ilumina(400, 300, 220, "#ffa050", 0.25, "PULSO", prof=70, tremor=0.5)


def m_chao(c):
    chaos.terreno(c, "#2e3a2c", "#1a2418", "musgo", seed=25, amp=10, rim="#4a6a42", pontos=("#4a6a42", 30))
    c.L.paint(ell(520, 416, 240, 22), hx("#5a4630"), ld=(0, -1), tones=4, grain=0.5, seed=8)


def m_meio(c):
    L = c.L
    fogueira(c, 500, GY + 6, 56, "#ff8a30", 0.9, 70)
    espeto_assado(c, 500, GY + 8, 110, 54, "#b8602a")
    tronco_caido(c, 380, GY + 12, 90, 9)
    tronco_caido(c, 630, GY + 12, 90, 9)
    tenda(c, 190, GY + 6, 170, 110, "#7a6a48", "#5a4a30")
    caldeirao(c, 790, GY + 6, 28, "#3a3a44", "#c8803a", True, 0.5)
    lenha_pilha(c, 910, GY + 6, 60, 36)
    bau(c, 90, GY + 6, 38, 26, "#4a3220", "#8a8a96")
    osso(c, 700, GY + 14, 16, ang=0.2)
    tigela_cao(c, 580, GY + 14, 20, "#8a5a38", osso_=True)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8, "galhos", True)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#4A7AA8", "#5A4028"), luz=("#FFC080", "#14100C"),
                    emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFD8A0", tam=1.3, periodo=6),
                               emissor("FAISCA", 10, 770, 280, 890, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.2)],
                    vivos=[vivo("COLUNA", "MEIO", 830, 330, a=60, b=10, cor="#9A8A7A", n=5, alfa=0.2, seed=3, periodo=5)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=("#4A7AA8", "#B8C0A8"), luz=("#FFF0D0", "#14301A"),
                 emissores=[emissor("VENTO", 12, 0, 120, 1024, 380, "#E8F0F4", tam=1.3, periodo=8, alfa=0.5),
                            emissor("FOLHA", 8, 0, 0, 1024, 200, "#4A7A3A", "#8AB858", tam=2.0, periodo=10),
                            emissor("BRILHO", 22, 0, 60, 1024, 380, "#FFFFFF", tam=1.4, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A3A4A", n=4, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#F4F4F0", n=3, alfa=0.7, seed=5, periodo=45),
                        vivo("FEIXE", "FUNDO", 560, 0, a=80, b=340, cor="#FFF0C0", n=1, alfa=0.22, seed=3)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#05071A", "#4A3E3A"), luz=("#FFA860", "#100A08"),
                emissores=[emissor("BRASA", 10, 590, 300, 650, 350, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                           emissor("BRILHO", 16, 0, 60, 1024, 370, "#FFB070", tam=1.2, periodo=6)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFF0FF", n=24, alfa=0.9, seed=4),
                       vivo("COLUNA", "MEIO", 620, 320, a=70, b=10, cor="#9A8A7A", n=5, alfa=0.2, seed=5, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=("#05071A", "#5A4630"), luz=("#FFA860", "#080C14"),
                 emissores=[emissor("FAISCA", 18, 470, 290, 540, 350, "#FFC060", "#FF8030", tam=1.1, periodo=3.2),
                            emissor("VAGALUME", 8, 24, 200, 1000, 390, "#FFE8A0", "#C8FF90", tam=1.3, periodo=12, frente=True),
                            emissor("BRILHO", 20, 0, 60, 1024, 380, "#FFC080", tam=1.3, periodo=6)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFF0FF", n=30, alfa=0.9, seed=6),
                        vivo("COLUNA", "MEIO", 800, 330, a=70, b=10, cor="#C8C8C0", n=5, alfa=0.18, seed=6, periodo=4),
                        vivo("COMETA", "LONGE", 150, 30, a=200, b=70, cor="#FFFFFF", alfa=0.7, seed=3, periodo=18)]),
}


# ================================================================================================ CAPRICHO (extras por camada)
def x_t_fundo(c):
    L = c.L
    fiacao(c, 60, 300, 12, 10, "#2a1a10", 2, n=2, seed=2)
    cartaz(c, 30, 240, 36, 44, "#d8c898", "pata", "#6a2a1a")
    cartaz(c, 76, 250, 30, 38, "#d8c898", "texto", "#4a3220")
    quadro_fotos(c, 560, 262, 2, "#6a4a2c", seed=3, tema="cao")
    for x in (120, 200):
        L.fill(line([(x, 12), (x + 30, 80)], 1), hx("#b89858"))
    colar_pendurado(c, 500, 200, "#8a5a38", "#c8a050")
    manchas(c, 20, 330, "#1a0e06", 10, seed=2, k=0.25)
    rachaduras(c, 40, 300, 4, seed=5, cor="#1a0e06")
    rodape_sombra(c, 330, 14, "#1a0e06", 0.4)
    c.ilumina(380, 150, 140, "#FFB868", 0.3, "PULSO", prof=50, tremor=0.2, glow=0.2)
    c.ilumina(640, 150, 150, "#FF8A30", 0.3, "CHAMA", prof=50, tremor=0.5)


def x_t_chao(c):
    riscos_piso(c, 348, 446, 60, seed=3, claro_="#a88858", escuro_="#1c1208", k=0.2)
    manchas(c, 350, 446, "#1c1208", 7, seed=4, k=0.3, rx=(30, 90), ry=(6, 14))
    pegadas(c, 80, 330, 438, 6, "#1c1208", 0.4, seed=2)
    pegadas(c, 700, 960, 440, 6, "#1c1208", 0.4, seed=3)


def x_t_meio(c):
    ty = GY + 4 - 52
    caneca(c, 300, ty, "#8a5a38"); post_its(c, 160, ty - 30, 2, 5)
    faca_bloco(c, 112, ty, "#4a3220")
    pilha_caixas(c, 40, GY + 4, 2, 30, 20, "#8a6a40", seed=2)
    pote_comida_cao(c, 560, GY + 10, "#8a5a38")
    corda_brinquedo(c, 480, GY + 14, 26, "#8a5a38", "#d8c898")
    lata(c, 690, GY + 6, 12, "#7a3a2a")
    osso(c, 620, GY + 14, 16, ang=0.3)
    chinelo(c, 940, GY + 12, "#6a5a48")
    livros_chao(c, 400, GY + 8, 2, seed=3)


def x_t_frente(c):
    frente_pendentes(c, "cabos", seed=4, cor="#140c06", cor2="#2a1a10", luz="#ff9a40", n=4)


def x_l_fundo(c):
    L = c.L
    # lago de degelo na base da cachoeira + nevoa
    L.paint(ell(386, 330, 120, 12), hx("#6aa8c8"), ld=(0, -1), tones=3)
    for k in range(6):
        L.fill(line([(300 + k * 30, 326 + (k % 2) * 3), (322 + k * 30, 326 + (k % 2) * 3)], 1), hx("#e8f8ff"))
    for x, y in ((250, 320), (520, 322), (600, 324)):
        L.paint(ell(x, y, 18, 9), hx("#6a6a72"), ld=(-0.5, -0.8), tones=4)
    c.ilumina(386, 260, 190, "#BFE8FF", 0.32, "PULSO", prof=60, tremor=0.2, glow=0.25)
    c.ilumina(120, 60, 240, "#FFF0D0", 0.4, "PULSO", prof=70, tremor=0.05, solar=True)
    c.ilumina(640, 190, 120, "#E8F4FF", 0.2, "PULSO", prof=60)


def x_l_chao(c):
    tufos(c, 350, 446, 120, "#3a5a2a", ("#ffffff", "#c8a0e8"), seed=3, h=(4, 10))
    pegadas(c, 80, 340, 436, 7, "#3a2a1a", 0.45, seed=2, tam=4.2)
    pegadas(c, 640, 960, 438, 7, "#3a2a1a", 0.45, seed=3, tam=4.2)
    manchas(c, 350, 446, "#1a2a1a", 8, seed=5, k=0.2, rx=(30, 80), ry=(6, 14))


def x_l_meio(c):
    cogumelo(c, 330, GY + 6, 18, "#c8503a")
    vaso_flor_pequeno(c, 500, GY + 8, 16, "#6a5a48", "#c8a0e8", "#3a6a3a")
    pote_comida_cao(c, 760, GY + 10, "#8a5a38")
    bola_ten(c, 590, GY + 14, 6, "#c8e84a")
    pena(c, 790, GY + 6, 0.1, 14, "#8a5a38", "#d8c898")
    pegadas(c, 440, 520, GY + 16, 4, "#1a1a10", 0.3)
    corda_brinquedo(c, 960, GY + 14, 24, "#8a5a38", "#d8c898")


def x_l_frente(c):
    frente_pendentes(c, "vinhas", seed=5, cor="#0a2012", cor2="#1a4a24", n=6)


def x_c_fundo(c):
    L = c.L
    cartaz(c, 360, 250, 34, 40, "#c8b890", "pata", "#4a2a1a")
    colar_pendurado(c, 250, 230, "#8a5a38", "#c8a050")
    for x, y in ((60, 100), (240, 220), (700, 190)):
        L.fill(ell(x, y, 3), hx("#ffe8a0")); L.glow(x, y, 10, hx("#ffa850"), 0.3)
    manchas(c, 20, 330, "#08060a", 10, seed=2, k=0.3)
    rodape_sombra(c, 330, 14, "#08060a", 0.4)
    c.ilumina(560, 200, 150, "#5A78C8", 0.3, "PULSO", prof=60, tremor=0.1, glow=0.2)
    c.ilumina(240, 220, 60, "#FFA850", 0.2, "CHAMA", prof=30, tremor=0.8)


def x_c_chao(c):
    riscos_piso(c, 348, 446, 50, seed=8, claro_="#9a8a82", escuro_="#100808", k=0.2)
    manchas(c, 350, 446, "#100808", 8, seed=9, k=0.3)
    pegadas(c, 60, 180, 436, 3, "#100808", 0.4, seed=2, tam=4.2)
    pegadas(c, 680, 960, 438, 6, "#100808", 0.4, seed=3, tam=4.2)


def x_c_meio(c):
    pote_comida_cao(c, 380, GY + 10, "#8a5a38")
    bola(c, 560, GY + 16, 8, "#c8b890", "#4a3a2a")
    livros_chao(c, 720, GY + 8, 2, seed=2)
    chinelo(c, 120, GY + 14, "#6a5a48")
    pena(c, 880, GY + 6, 0.1, 14, "#6a5a48", "#d8c898")
    caneca(c, 1000, GY + 3, "#8a5a38")
    lata(c, 300, GY + 6, 10, "#7a3a2a")


def x_c_frente(c):
    frente_pendentes(c, "estalactites", seed=6, cor="#0a0608", cor2="#1c1418", luz="#ffa850", n=6)


def x_m_fundo(c):
    L = c.L
    for x, y in ((190, 302), (560, 300), (660, 304)):
        L.fill(ell(x, y, 1.6), hx("#ffd890")); L.glow(x, y, 10, hx("#ffd890"), 0.3)
    c.ilumina(190, 300, 90, "#FFA050", 0.2, "CHAMA", prof=60, tremor=0.5)
    c.ilumina(620, 300, 100, "#FFA050", 0.2, "CHAMA", prof=60, tremor=0.5)


def x_m_chao(c):
    pegadas(c, 80, 320, 438, 6, "#10140c", 0.4, seed=2, tam=4.2)
    pegadas(c, 700, 960, 440, 6, "#10140c", 0.4, seed=3, tam=4.2)
    tufos(c, 350, 446, 100, "#2a4a2a", ("#ffffff",), seed=4, h=(3, 8))
    manchas(c, 350, 446, "#0a1008", 8, seed=5, k=0.25)


def x_m_meio(c):
    caneca(c, 440, GY + 4, "#c8a050", r=4)
    lata(c, 700, GY + 8, 10, "#7a3a2a")
    pote_comida_cao(c, 330, GY + 12, "#8a5a38")
    sacos_graos(c, 1000, GY + 4, 2, 26, 28, "#8a7a58", "#6a5a3a")
    bola_ten(c, 880, GY + 14, 6, "#c8e84a")
    corda_brinquedo(c, 740, GY + 16, 24, "#8a5a38", "#d8c898")
    cogumelo(c, 40, GY + 4, 16, "#c8503a")


def x_m_frente(c):
    frente_pendentes(c, "vinhas", seed=8, cor="#06100a", cor2="#0e2214", n=6)


aplicar(AMBIENTES, {
    "trabalho": dict(fundo=x_t_fundo, chao=x_t_chao, meio=x_t_meio, frente=x_t_frente),
    "lazer": dict(fundo=x_l_fundo, chao=x_l_chao, meio=x_l_meio, frente=x_l_frente),
    "casa": dict(fundo=x_c_fundo, chao=x_c_chao, meio=x_c_meio, frente=x_c_frente),
    "comer": dict(fundo=x_m_fundo, chao=x_m_chao, meio=x_m_meio, frente=x_m_frente),
})


from props_final import aplicar_final, pele_boa, pele_chao
import props_final_temas
aplicar_final(AMBIENTES, "cachorro_javali")
