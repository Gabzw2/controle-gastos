"""Tema CORUJA NOTURNA: floresta ao luar.  Trabalho = posto de observacao num galho alto (vigia); Lazer = lago com lua; Casa = oco com cama de musgo;
Comer = mesa de pedra com cogumelos luminosos."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_cao_coruja import *
from props_cao_coruja_2 import *

NOME = "Coruja Noturna"
PAL = dict(pedra="#2a3a4a", pedra_claro="#6a8aa8", piso="#2a3a38", madeira="#3a2a22", metal="#8aa0b8", ouro="#e8e0a0",
           luz="#bfd8ff", luz2="#8affd8", tecido="#2a3a6a", neblina="#0a1626", folha="#2a5a4a")
_ESP = ("#040A14", "#14243A")
AZUL = "#bfd8ff"; VERDE = "#8affd8"


def _noite(c, seed=3, lua=(380, 100, 40), floresta=True, y=392):
    ceus.degrade(c, [(0, "#04081a"), (180, "#0a1a38"), (340, "#16304a"), (448, "#1a3a4a")])
    ceus.estrelas(c, 200, 330, ("#dfe8ff", "#ffffff"), grandes=5, seed=seed)
    ceus.astro(c, lua[0], lua[1], lua[2], "#f4f0d8", brilho=0.8, seed=2)
    if floresta:
        ceus.silhueta(c, 340, 30, 38, "#0e1e34", "#08142a", haze=0.25, haze_cor="#2a4a6a", seed=seed + 40)
        ceus.arvores_silh(c, y, "#071222", n=18, h=(90, 190), larg=(26, 46), tipo="pinheiro", seed=seed)


def _fr(c, tipo, seed, cor="#040a12", cor2="#0c1a28", glow=AZUL):
    frente_bordas(c, tipo, seed=seed, cor=cor, cor2=cor2, n_glow=14, glow=glow)


def _cogus(c, xs, base=GY + 6):
    for i, x in enumerate(xs):
        cogumelo(c, x, base, 22 + (i * 7) % 14, "#2a6a8a", "#8affd8", "#c8e8e0", brilho=VERDE)


# ---------------------------------------------------------------- TRABALHO: posto de vigia num galho alto
def t_longe(c):
    _noite(c, 3, (330, 120, 36))


def t_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 360, "#0a1828", n=10, h=(160, 260), larg=(40, 70), tipo="pinheiro", seed=9)
    galho(c, [(-10, 190), (200, 170), (420, 200), (780, 160)], w=30, cor="#14202a", folhas=("#0e2a2a", "#1a3a38"), seed=5)
    # deck de madeira do posto de vigia com corrimao
    L.paint(rect(0, 336, 767, 360), hx("#3a2c22"), ld=(0, -1), tones=3, grain=0.5, seed=4)
    for x in range(0, 767, 26):
        L.paint(rect(x, 296, x + 4, 336), hx("#4a3a2c"), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    L.paint(rect(0, 290, 767, 298), hx("#5a4636"), ld=(0, -1), tones=3)
    for x in (60, 360, 700):
        L.paint(rect(x, 262, x + 8, 336), hx("#5a4636"), ld=(-1, 0), tones=3)
        L.glow(x + 4, 258, 22, hx("#8affd8"), 0.4); L.fill(ell(x + 4, 258, 4), hx("#d8fff0"))
    for x, y in ((120, 120), (560, 90), (680, 220)):
        L.glow(x, y, 16, hexa(VERDE), 0.35)
        L.fill(ell(x, y, 2.4), hexa("#d8fff0"))


def t_chao(c):
    chaos.tabuas(c, "#2a2420", seed=3, tile=240, haze=("#08142a", 0.5, 60))


def t_meio(c):
    L = c.L
    telescopio(c, 180, GY + 4, -58, 100)
    ty = mesa(c, 760, GY + 4, w=150, h=38, tampo="#3a2a22", perna="#1a1210")
    livro_aberto(c, 740, ty - 2, 40, luz="#bfd8ff", forca=0.3)
    lanterna_papel(c, 810, ty - 20, 8, "#8affd8", 0, True, 0.35)
    xicara(c, 700, ty, 5, "#c8d8e8", "#2a2a3a")
    esfera_armilar(c, 920, GY + 4, 24, "#c8d8f0", "#8affd8", "#6a7a8a")
    bandeira(c, 330, GY + 4, 120, "#2a3a6a") if False else None
    lampada_lua(c, 430, 150, 14, "#bfd8ff", 70) if False else None
    for x in (60, 330):
        flor_luz(c, x, GY + 8, 24, VERDE)
    pix.outline(L, 0.3)


def t_frente(c):
    _fr(c, "galhos", 3)


# ---------------------------------------------------------------- LAZER: lago com lua
def l_longe(c):
    _noite(c, 5, (360, 130, 52))


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 340, "#0a1a2a", n=14, h=(110, 200), larg=(36, 60), tipo="copa", seed=11)
    # espelho d'agua
    agua = rect(0, 330, 767, 448)
    L.paint_v(agua, hx("#1a3a58"), hx("#0a1a30"), dither=True)
    L.glow(384, 350, 140, hx("#dfe8ff"), 0.3)
    for k in range(9):
        L.fill(rect(int(384 - 70 + k * 6), 340 + k * 6, int(384 + 70 - k * 6), 342 + k * 6), hx("#cfe0ff"))


def l_chao(c):
    chaos.terreno(c, "#1e3a34", "#0e2a28", "musgo", seed=41, amp=9, rim="#4a8a7a", pontos=("#8affd8", 24))


def l_meio(c):
    L = c.L
    arvore(c, 60, GY + 8, 240, "copa", "#1a1814", "#1e4a40", "#2a6a58", seed=2)
    tronco_caido(c, 330, GY + 6, 150, 12, "#2a2018", "#3a7a5a")
    _cogus(c, (600, 640, 700))
    carpa_koi(c, 470, 410, "#8affd8", 1) if False else None
    arvore(c, 990, GY + 8, 220, "copa", "#1a1814", "#1e4a40", "#2a6a58", seed=4)
    for x, col in ((780, VERDE), (810, AZUL), (850, VERDE)):
        flor_luz(c, x, GY + 8, 22, col)
    pix.outline(L, 0.3)


def l_frente(c):
    _fr(c, "folhas", 4, "#06141a", "#0c2a2a", VERDE)


# ---------------------------------------------------------------- CASA: oco com cama de musgo
def c_longe(c):
    _noite(c, 7, (260, 120, 30), True)


def c_fundo(c):
    L = c.L
    parede_casca(c, 0, 345, "#22201e", "#8affd8", seed=8, veias=1, estria=0.9)
    arq.teto_escuro(c, 100, 0.6)
    hole = ell(560, 150, 100, 110)
    L.cut(hole)
    L.paint(ell(560, 150, 114, 124) & ~hole, hx("#3a2e26"), ld=(-0.4, -0.9), tones=4, grain=0.5, seed=2)
    L.fill(ell(560, 150, 104, 114) & ~hole, hx("#0a1a38"))
    ceus.estrelas(c, 40, 280, ("#dfe8ff",), x0=470, x1=650, seed=4)
    L.glow(560, 120, 60, hx("#bfd8ff"), 0.25)
    prateleira(c, 190, 150, 150, "#2a1a14", "potes", seed=6)
    lampada_lua(c, 120, 90, 12, "#8affd8", 60)
    arq.rodape(c, 322, 345, "#1a1410")


def c_chao(c):
    chao_galho(c, "#4a4038", "#1a1612", "#7a9a8a", VERDE, seed=6, amp=6)


def c_meio(c):
    L = c.L
    cama(c, 280, GY + 4, 170, "#2a1e16", "#2a5a4a", "#c8e8d8", 30)
    L.paint(ell(280, GY - 14, 80, 8), hx("#3a7a5a"), ld=(0, -1), tones=3, grain=0.4, seed=5)
    abajur(c, 140, GY + 4, 50, "#8affd8", "#8affd8", 0.35)
    _cogus(c, (460, 490))
    pilha_livros(c, 700, GY + 4, 4, 30, seed=7)
    planta(c, 780, GY + 4, 50, "#2a2420", "#3a8a6a", seed=3)
    flor_luz(c, 900, GY + 8, 24, VERDE); flor_luz(c, 930, GY + 8, 18, AZUL)
    pix.outline(L, 0.3)


def c_frente(c):
    _fr(c, "cortina", 6, "#080c10", "#14202a", VERDE)


# ---------------------------------------------------------------- COMER: mesa de pedra e cogumelos luminosos
def m_longe(c):
    _noite(c, 9, (470, 90, 34))


def m_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 350, "#08182a", n=12, h=(150, 260), larg=(40, 70), tipo="pinheiro", seed=13)
    for x, y, r in ((100, 200, 8), (240, 240, 6), (560, 180, 8), (680, 230, 6)):
        L.glow(x, y, 22, hexa(VERDE), 0.35); L.fill(ell(x, y, 2.4), hexa("#d8fff0"))
    L.paint(rect(0, 346, 767, 360), hx("#14243a"), ld=(0, -1), tones=3)


def m_chao(c):
    chaos.terreno(c, "#22322e", "#101e1e", "musgo", seed=43, amp=8, rim="#4a7a6a", pontos=("#8affd8", 30))


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 4, w=250, h=42, tampo="#4a5a68", perna="#2a3640", toalha=None)
    for x in (430, 480, 560, 610):
        cogumelo(c, x, ty, 14 + (x % 10), "#2a6a8a", "#8affd8", "#c8e8e0", brilho=VERDE)
    prato(c, 520, ty + 4, 16, "#8ac8b8", "#c8d8e0")
    xicara(c, 560, ty, 5, "#c8d8e8", "#2a4a3a")
    for x in (380, 660):
        tronco_treino(c, x, GY + 4, 34, 18, "#3a2a20")
    _cogus(c, (150, 190, 880, 930, 970), GY + 6)
    lanterna_papel(c, 520, 130, 12, "#8affd8", fio=80)
    arvore(c, 80, GY + 8, 240, "copa", "#1a1814", "#1e4a40", "#2a6a58", seed=6)
    pix.outline(L, 0.3)


def m_frente(c):
    _fr(c, "folhas", 8, "#06141a", "#0c2a2a", VERDE)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_ESP, luz=("#BFD8FF", "#040A14"),
                    emissores=[emissor("VAGALUME", 14, 24, 150, 1000, 390, "#8AFFD8", "#BFD8FF", tam=1.4, periodo=12, frente=True)],
                    vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=30, alfa=0.9, seed=3),
                           vivo("COMETA", "LONGE", 60, 30, a=220, b=80, cor="#FFFFFF", alfa=0.9, seed=2, periodo=14)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_ESP, luz=("#BFD8FF", "#040A14"),
                 emissores=[emissor("VAGALUME", 18, 24, 150, 1000, 390, "#8AFFD8", "#BFD8FF", tam=1.4, periodo=12, frente=True),
                            emissor("VAPOR", 6, 100, 360, 700, 400, "#BFD8FF", tam=2.0, periodo=7, alfa=0.4)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=34, alfa=0.9, seed=5),
                        vivo("PASSAROS", "LONGE", 0, 100, a=3.0, b=100, cor="#0A1626", n=3, alfa=1.0, seed=7)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_ESP, luz=("#8AFFD8", "#060C14"),
                emissores=[emissor("BRILHO", 18, 0, 60, 1024, 370, "#8AFFD8", tam=1.4, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 480, 20, a=160, b=320, cor="#BFD8FF", n=1, alfa=0.18, seed=4),
                       vivo("ESTRELAS", "FUNDO", 470, 60, a=180, b=170, cor="#DFE8FF", n=10, alfa=0.9, seed=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_ESP, luz=("#BFD8FF", "#040A14"),
                 emissores=[emissor("VAGALUME", 16, 24, 150, 1000, 390, "#8AFFD8", "#BFD8FF", tam=1.4, periodo=12, frente=True),
                            emissor("BRILHO", 22, 0, 300, 1024, 390, "#8AFFD8", tam=1.3, periodo=6)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=30, alfa=0.9, seed=9)]),
}


# ================================================================================================ CAPRICHO (extras por camada)
def x_t_fundo(c):
    L = c.L
    nevoa_faixa(c, 300, "#6a8ab0", 0.16, n=6, ry=16, seed=2)
    # lanternas penduradas no deck e sinal de vigia
    for x, y in ((200, 270), (520, 268)):
        lanterna_papel(c, x, y, 9, "#8affd8", fio=40, forca=0.35)
    placa(c, 560, 262, 56, 22, "#2a3a4a", "#8affd8", poste_h=0)
    for x in (110, 640):
        L.fill(line([(x, 224), (x + 24, 190)], 2), hx("#2a2018")); L.fill(ell(x + 26, 188, 4), hx("#8affd8")); L.glow(x + 26, 188, 14, hx("#8affd8"), 0.4)
    c.ilumina(330, 120, 200, "#DFE8FF", 0.4, "PULSO", prof=70, tremor=0.05, glow=0.2)
    c.ilumina(64, 258, 90, "#8AFFD8", 0.3, "PULSO", prof=50, tremor=0.3)
    c.ilumina(364, 258, 90, "#8AFFD8", 0.3, "PULSO", prof=50, tremor=0.3)
    c.ilumina(704, 258, 90, "#8AFFD8", 0.3, "PULSO", prof=50, tremor=0.3)


def x_t_chao(c):
    riscos_piso(c, 348, 446, 40, seed=3, claro_="#8aa0b8", escuro_="#08060a", k=0.18)
    manchas(c, 350, 446, "#08060a", 6, seed=4, k=0.25)
    pegadas_pena(c, 60, 300, 436, 6, "#08060a", 0.4)
    pegadas_pena(c, 680, 960, 438, 6, "#08060a", 0.4)
    nevoa_faixa(c, 440, "#6a8ab0", 0.12, n=6, ry=8, seed=3)


def x_t_meio(c):
    pena(c, 420, GY + 12, 0.2, 14, "#2a3a6a", "#bfd8ff")
    cogumelos_grupo(c, 480, GY + 6, 3, 16, seed=2)
    caneca(c, 720, GY + 4 - 38 - 4, "#8aa0b8", r=4)
    livros_chao(c, 300, GY + 8, 3, seed=2, cores=("#2a3a6a", "#2a5a4a", "#5a3a6a"))
    pedra_musgo(c, 990, GY + 6, 50, 26)
    c.ilumina(480, GY - 10, 60, "#8AFFD8", 0.25, "PULSO", prof=20, tremor=0.3)


def x_t_frente(c):
    frente_pendentes(c, "vinhas", seed=3, cor="#040a12", cor2="#0c2a2a", n=6)


def x_l_fundo(c):
    L = c.L
    nevoa_faixa(c, 322, "#9ab8e0", 0.2, n=7, ry=14, seed=3)
    for x, y in ((120, 360), (260, 372), (560, 366), (680, 358)):
        nenufar(c, x, y, 12, "#1a4a3a", "#ff9ad8")
    for x, y in ((40, 330), (720, 332)):
        pedra_musgo(c, x, y + 12, 50, 26)
    for x, y in ((150, 300), (330, 290), (620, 296)):
        L.fill(ell(x, y, 1.8), hx("#8affd8")); L.glow(x, y, 12, hx("#8affd8"), 0.4)
    c.ilumina(384, 350, 220, "#DFE8FF", 0.4, "PULSO", prof=70, tremor=0.1, glow=0.3)
    c.ilumina(330, 290, 90, "#8AFFD8", 0.22, "PULSO", prof=50, tremor=0.5)
    c.ilumina(620, 296, 90, "#8AFFD8", 0.22, "PULSO", prof=50, tremor=0.5)


def x_l_chao(c):
    tufos(c, 350, 446, 90, "#2a6a5a", ("#8affd8", "#bfd8ff"), seed=3, h=(4, 9))
    pegadas_pena(c, 60, 300, 436, 6, "#06100e", 0.4)
    pegadas_pena(c, 700, 960, 438, 6, "#06100e", 0.4)
    nevoa_faixa(c, 420, "#6a8ab0", 0.12, n=6, ry=8, seed=5)


def x_l_meio(c):
    cogumelos_grupo(c, 520, GY + 6, 3, 14, seed=3)
    pedra_musgo(c, 440, GY + 12, 44, 22)
    pena(c, 220, GY + 14, 0.2, 14, "#2a3a6a", "#bfd8ff")
    cogumelos_grupo(c, 890, GY + 6, 2, 16, seed=5)
    caneca(c, 1000, GY + 3, "#8aa0b8", r=4)


def x_l_frente(c):
    frente_pendentes(c, "vinhas", seed=4, cor="#06141a", cor2="#0c2a2a", n=6)


def x_c_fundo(c):
    L = c.L
    cartaz(c, 20, 200, 30, 40, "#2a3a4a", "estrela", "#8affd8")
    quadro_fotos(c, 350, 215, 2, "#3a2a22", seed=5, tema="coruja")
    colar_pendurado(c, 280, 250, "#2a5a4a", "#8affd8")
    mobile_estrelas(c, 100, 10, 2, "#bfd8ff", 46)
    manchas(c, 20, 330, "#040408", 9, seed=2, k=0.3)
    rodape_sombra(c, 330, 14, "#040408", 0.4)
    c.ilumina(560, 140, 190, "#BFD8FF", 0.4, "PULSO", prof=60, tremor=0.1, glow=0.3)
    c.ilumina(120, 92, 100, "#8AFFD8", 0.28, "PULSO", prof=40, tremor=0.3)


def x_c_chao(c):
    riscos_piso(c, 348, 446, 40, seed=8, claro_="#7a9a8a", escuro_="#040408", k=0.18)
    manchas(c, 350, 446, "#040408", 6, seed=9, k=0.3)
    pegadas_pena(c, 520, 700, 436, 5, "#040408", 0.4)
    nevoa_faixa(c, 440, "#6a8ab0", 0.1, n=5, ry=8, seed=7)


def x_c_meio(c):
    cogumelos_grupo(c, 580, GY + 6, 3, 16, seed=4)
    pena(c, 100, GY + 14, 0.2, 14, "#2a3a6a", "#bfd8ff")
    livros_chao(c, 640, GY + 8, 2, seed=3, cores=("#2a3a6a", "#2a5a4a"))
    caneca(c, 760, GY - 30, "#8aa0b8")
    pedra_musgo(c, 1000, GY + 8, 44, 22)
    vaso_flor_pequeno(c, 380, GY + 6, 18, "#2a2420", "#8affd8", "#3a8a6a")


def x_c_frente(c):
    frente_pendentes(c, "estalactites", seed=6, cor="#080c10", cor2="#14202a", n=5)


def x_m_fundo(c):
    L = c.L
    nevoa_faixa(c, 326, "#6a8ab0", 0.16, n=6, ry=14, seed=4)
    for x, y in ((60, 300), (330, 290), (620, 296), (730, 305)):
        L.fill(ell(x, y, 1.8), hx("#8affd8")); L.glow(x, y, 12, hx("#8affd8"), 0.4)
    for x in (200, 450):
        cogumelos_grupo(c, x, 336, 3, 18, seed=x)
    c.ilumina(384, 100, 200, "#DFE8FF", 0.35, "PULSO", prof=70, tremor=0.05, glow=0.15)
    c.ilumina(330, 290, 90, "#8AFFD8", 0.22, "PULSO", prof=50, tremor=0.5)
    c.ilumina(620, 296, 90, "#8AFFD8", 0.22, "PULSO", prof=50, tremor=0.5)


def x_m_chao(c):
    tufos(c, 350, 446, 90, "#2a6a5a", ("#8affd8", "#bfd8ff"), seed=3, h=(4, 9))
    pegadas_pena(c, 60, 300, 436, 6, "#06100e", 0.4)
    pegadas_pena(c, 720, 960, 438, 6, "#06100e", 0.4)
    nevoa_faixa(c, 420, "#6a8ab0", 0.12, n=6, ry=8, seed=6)


def x_m_meio(c):
    pedra_musgo(c, 280, GY + 12, 40, 20)
    pena(c, 440, GY + 16, 0.2, 14, "#2a3a6a", "#bfd8ff")
    caneca(c, 560, GY - 46, "#8aa0b8", r=4)
    livros_chao(c, 740, GY + 10, 2, seed=2, cores=("#2a3a6a", "#2a5a4a"))
    pedra_musgo(c, 1000, GY + 8, 44, 22)
    cogumelos_grupo(c, 40, GY + 6, 2, 14, seed=7)


def x_m_frente(c):
    frente_pendentes(c, "vinhas", seed=8, cor="#06141a", cor2="#0c2a2a", n=6)


aplicar(AMBIENTES, {
    "trabalho": dict(fundo=x_t_fundo, chao=x_t_chao, meio=x_t_meio, frente=x_t_frente),
    "lazer": dict(fundo=x_l_fundo, chao=x_l_chao, meio=x_l_meio, frente=x_l_frente),
    "casa": dict(fundo=x_c_fundo, chao=x_c_chao, meio=x_c_meio, frente=x_c_frente),
    "comer": dict(fundo=x_m_fundo, chao=x_m_chao, meio=x_m_meio, frente=x_m_frente),
})


from props_final import aplicar_final
import props_final_temas
aplicar_final(AMBIENTES, "coruja_noturna")
