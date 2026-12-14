"""Tema PATO COSMICO: lago estelar flutuando no espaco.  Trabalho = observatorio do lago (janelao redondo, telescopio, planetario);
Lazer = ilha-lago com nenufares luminosos; Casa = ninho em domo de vidro; Comer = piquenique no pier flutuante."""
from __future__ import annotations

import math
import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import (constelacao, astrolabio_parede, planetario, cristal_flutuante, plataforma_cosmica, obelisco, arvore_cristal,
                           asteroide, fruta_luz)
from props import crystal, crystal_cluster, rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Cósmico"
PAL = dict(pedra="#1e3a6a", pedra_claro="#4a7ab0", piso="#2a5a8a", madeira="#3a5a7a", metal="#8ab0d8", ouro="#ffd878",
           luz="#bfe8ff", luz2="#ff9ad8", tecido="#3a5a9a", neblina="#0a1a48", folha="#2aa88a", folha2="#6ae0b8")
ROSA = "#ff8ad0"; CIANO = "#7fe8ff"


def _espaco(c, seed=2, lago=True):
    ceus.degrade(c, [(0, "#04041a"), (120, "#0e1a4a"), (260, "#1e3a7a"), (448, "#0e2a5a")])
    ceus.nebulosa(c, ["#2a8ab8", "#c04a9a", "#4a4ad0"], 10, 330, seed=seed, forca=0.5, brilho=0.1)
    ceus.estrelas(c, 260, 400, ("#dfe8ff", "#ffe8ff", "#ffffff"), grandes=6, seed=seed)
    ceus.astro(c, 380, 150, 52, "#ff9ac8", bandas=((-0.4, 0.2, "#c0508a", 0.35), (0.2, 0.2, "#ffd0e0", 0.2)), anel=("#e8d0ff", 1.9, 0.36, 4), brilho=0.3, seed=2)
    ceus.astro(c, 90, 90, 22, "#b8e8ff", brilho=0.5, seed=3)
    if lago:
        c.L.paint_v(rect(0, 330, 512, 448), hx("#1e5a9a"), hx("#081a48"), y0=330, y1=448)
        c.L.glow(380, 344, 70, hx("#ff9ac8"), 0.4, ry=18)
        rng = np.random.default_rng(seed)
        for _ in range(60):
            x = rng.uniform(0, 512); y = rng.uniform(332, 446)
            c.L.fill(line([(x, y), (x + rng.uniform(3, 14), y)], 1), hx("#cfe8ff") if rng.random() < 0.4 else hx("#3a7ac0"))


def _frente_estelar(c, seed=3):
    rng = np.random.default_rng(seed)
    for x, y, r in ((40, 410, 50), (1235, 392, 58), (270, 448, 24)):
        asteroide(c, x, y, r, r * 0.7, "#142a5a", seed=int(x))
    for x in (90, 1180):
        crystal(c.L, x, 460, 130, "#7fe8ff" if x < 600 else "#ff8ad0", glow=0.8, tilt=0.1 if x < 600 else -0.1)
    for _ in range(40):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 6), hx("#bfe8ff" if rng.random() < 0.6 else "#ffb0e0"), rng.uniform(0.12, 0.34))


# ================================================================================================ TRABALHO
def t_longe(c):
    _espaco(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#1e3a78", "#0e2050", seed=4, ruido=1.0, listras=96)
    arq.teto_escuro(c, 60, 0.5)
    # janelao redondo com vista do lago estelar
    arq.janela(c, 270, 40, 300, 230, estilo="redonda", cor="#6a9ad0", vidro=None, grade=False, peitoril=False)
    constelacao(c, [(60, 70), (100, 104), (150, 86), (190, 120), (228, 96)], "#cfe8ff")
    constelacao(c, [(580, 70), (630, 104), (680, 80), (720, 120)], "#ffd0f0")
    astrolabio_parede(c, 90, 220, 50, "#8ab0d8", "#0e2050")
    astrolabio_parede(c, 690, 220, 44, "#8ab0d8", "#0e2050")
    for x in (20, 214, 554, 738):
        arq.pilastra(c, x - 6, 0, 345, 12, cor="#3a6aa8")
    arq.rodape(c, 322, 345, "#2a4a88")
    friso_topo(c, 0, 12, "#0e2050", "#7fe8ff", dentes=False)
    lambril(c, 270, 345, "#12306a", "painel", topo="#7fe8ff", seed=3, passo=96)
    holograma(c, 60, 130, 76, 50, "#7fe8ff", "orbita", 1) if False else None
    holograma(c, 90, 150, 80, 54, "#7fe8ff", "orbita")
    holograma(c, 690, 150, 80, 54, "#ff9ad8", "grafico", 4)
    prateleira(c, 580, 240, 140, ("frasco", "pote", "trofeu", "livro"), "#1e3a78")
    prateleira(c, 30, 252, 120, ("globo_x",), "#1e3a78") if False else None
    for x in (330, 440):
        F(c, line([(x, 0), (x, 26)], 1), "#8ab0d8")
        anel_luz(c, x, 30, 16, "#7fe8ff", 0.3)
    luz_janela(c, 384, 150, 160, "#8ab8ff", 0.5, prof=100)


def t_chao(c):
    chaos.lajes(c, "#2a5aa0", tile=96, seed=5, haze=("#0a1a48", 0.5, 60))
    chaos.aneis_runicos(c, (230, 800), cor="#7fe8ff", cor2="#ff9ad8", rx=70, ry=15)
    desgaste_piso(c, "#04082a", 0.18, seed=5)
    c.L.shade_add(ell(512, 400, 400, 20), (60, 120, 220), 0.12)
    sombra_chao(c, [(300, GY + 4, 190), (130, GY + 4, 40), (760, GY + 4, 70)])


def t_meio(c):
    L = c.L
    telescopio(c, 130, GY + 4, -52, 100, "#8ab0d8", "#ffd878")
    ty = mesa(c, 300, GY + 4, w=190, h=40, tampo="#3a6aa8", perna="#1e3a78")
    L.paint(poly([(240, ty - 3), (360, ty - 3), (372, ty + 10), (228, ty + 10)]), hx("#bfe8ff"), ld=(-0.2, -1), tones=3, grain=0.25, seed=9)
    L.fill(line([(250, ty + 2), (285, ty - 1), (320, ty + 4), (355, ty)], 1), hx("#4a7ac0"))
    orbe(c, 300, ty - 14, 10, "#ff9ad8")
    cadeira(c, 400, GY + 4, -1, "#3a6aa8", 60)
    planetario(c, 760, GY + 4, 46)
    esfera_armilar(c, 880, GY + 4, 22, "#ffd878", "#7fe8ff", "#8ab0d8")
    pilha_livros(c, 960, GY + 4, 4, 28, seed=3)
    cristal_flutuante(c, 620, GY - 80, 30, "#ff8ad0")
    console_nav(c, 580, GY + 6, 100, 38) if False else None
    nave_mini(c, 970, GY - 40, 52) if False else None
    miudeza(c, "xicara", 260, ty, "#e8f0ff"); miudeza(c, "frasco", 345, ty, "#ff9ad8")
    bandeira_lua(c, 1000, GY + 8, 60)
    miudeza(c, "papel", 520, GY + 12, "#bfe8ff"); miudeza(c, "papel", 690, GY + 12, "#bfe8ff", 0.8)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_estelar(c, 11)
    frente_pilares(c, "#0a1448", 26, True)


# ================================================================================================ LAZER: ilha-lago
def l_longe(c):
    _espaco(c, 7)


def l_fundo(c):
    ceus.nebulosa(c, ["#2a8ab8", "#c04a9a"], 30, 230, seed=9, forca=0.3, escala=90)
    ceus.ilhas(c, [(150, 150, 60), (560, 120, 70), (360, 200, 40), (700, 210, 30)], cor="#1e3a78", topo="#2aa88a", luz=(0.8, -0.5), cascata="#cfe8ff")
    for (x, y, r) in ((60, 100, 10), (260, 70, 8), (470, 180, 12)):
        asteroide(c, x, y, r, r * 0.7, "#2a4a8a", seed=x)
    mar(c, 248, 300, "#2a6aa8", "#0e2a68", seed=4, sol=(300, "#ff9ac8"), espuma="#cfe8ff")
    for x, h in ((130, 60), (330, 84), (580, 70), (700, 54)):
        crystal(c.L, x, 296, h, "#ff8ad0" if x % 2 else "#7fe8ff", glow=0.6)
    for x, y, k in ((200, 270, 0), (480, 280, 1), (660, 276, 0)):
        peixe_estelar(c, x, y, 1.0, "#7fe8ff" if k == 0 else "#ff9ad8")
    anel_luz(c, 380, 254, 80, "#ff9ad8", 0.3)
    luz_janela(c, 380, 150, 200, "#ff9ac8", 0.45, prof=140)


def l_chao(c):
    chaos.terreno(c, "#2a8a8a", "#1e6a7a", "grama", seed=5, amp=14, rim="#8af0d8", tufos="#8af0d8", pontos=("#cfffff", 60), bias=0.3)
    chaos.poca(c, 512, 424, 330, 16, cor="#2a7ac0", brilho="#bfe8ff", seed=4)
    chao_detalhes(c, "grama", seed=5, cor="#cfffff", cor2="#ffd0f0", n=1.2)
    sombra_chao(c, [(120, GY + 4, 70), (940, GY + 4, 70), (880, GY + 8, 90)])


def l_meio(c):
    L = c.L
    arvore_cristal(c, 120, GY + 4, 160, "#3a6aa8", "#7fe8ff")
    arvore_cristal(c, 940, GY + 4, 140, "#3a6aa8", "#ff8ad0")
    junco(c, 250, GY + 8, 6, 64); junco(c, 780, GY + 8, 7, 70); junco(c, 830, GY + 10, 5, 52)
    nenufar(c, 330, 410, 24, "#2a9a7a", "#ff8ad0")
    nenufar(c, 450, 428, 28, "#2a8a6a", "#bfe8ff")
    nenufar(c, 590, 420, 26, "#2a9a7a", "#ffd0f0")
    nenufar(c, 700, 432, 22, "#2a8a6a", "#7fe8ff")
    plataforma_cosmica(c, 880, GY + 8, 90, 16, "#2a5a98", "#7fe8ff")
    cristal_flutuante(c, 880, GY - 40, 28, "#7fe8ff")
    cometa(c, 560, 120, 90, "#bfe8ff", -0.35)
    rock(L, 420, GY + 12, 24, 10, "#4a6aa0", 3)
    nave_mini(c, 640, GY + 10, 60)
    peixe_estelar(c, 520, 396, 1.2, "#ff9ad8") if False else None
    bandeira_lua(c, 440, GY + 12, 64, "#7fe8ff")
    miudeza(c, "planta", 300, GY + 12, "#4a7ab0", 1.2) if False else None
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_estelar(c, 12)
    frente_particulas_luz(c, 12, "#cfe8ff", seed=9, k=(0.1, 0.25))


# ================================================================================================ CASA: ninho em domo
def c_longe(c):
    _espaco(c, 5)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2a3a8a", "#12206a", seed=6, ruido=1.0, listras=0)
    arq.teto_escuro(c, 80, 0.5)
    janela_domo(c, 384, 330, 400, 300, "#8ab0e0")
    for x in (40, 128, 640, 728):
        pass
    for x, y in ((90, 90), (120, 140), (660, 100), (690, 150)):
        lanterna_papel(c, x, y, 9, "#ff9ad8", fio=y, forca=0.35)
    constelacao(c, [(40, 210), (70, 190), (100, 214), (130, 200)], "#ffd0f0", luz=False)
    astrolabio_parede(c, 700, 230, 36, "#8ab0d8", "#12206a")
    arq.rodape(c, 322, 345, "#2a4a88")
    lambril(c, 268, 345, "#1a2a78", "azulejo", topo="#ff9ad8", seed=3)
    friso_topo(c, 0, 12, "#12206a", "#ff9ad8", dentes=False)
    escotilha(c, 150, 120, 30) if False else None
    prateleira(c, 40, 246, 120, ("frasco", "livro", "planta"), "#1e3a78")
    holograma(c, 90, 140, 70, 46, "#7fe8ff", "orbita", 2)
    luz_janela(c, 384, 160, 200, "#ff9ac8", 0.4, prof=120)


def c_chao(c):
    chaos.lajes(c, "#2a4a98", tile=96, seed=7, haze=("#0a1a48", 0.5, 60))
    c.L.paint(ell(512, 400, 260, 30), hx("#c04a9a"), ld=(0, -1), tones=4, grain=0.3, seed=4)
    c.L.paint(ell(512, 400, 200, 22), hx("#e07ac0"), ld=(0, -1), tones=3, grain=0.2, seed=5)
    desgaste_piso(c, "#04082a", 0.14, seed=7)
    sombra_chao(c, [(210, GY + 10, 260), (750, GY + 6, 100), (910, GY + 6, 80)])


def c_meio(c):
    L = c.L
    ninho(c, 210, GY + 10, 260, 70, "#d8b070", "#ff9ad0", "#f8f0ff")
    orbe(c, 340, GY - 40, 10, "#ff9ad8", pedestal="#6a9ad0", yb=GY + 4)
    cristal_flutuante(c, 90, GY - 110, 28, "#7fe8ff")
    estante = None
    P(c, rect(700, GY - 120, 800, GY + 6), "#3a5a8a", ld=(-0.5, -0.8), tones=4, grain=0.3, seed=3)
    for k in range(3):
        F(c, rect(704, GY - 112 + k * 38, 796, GY - 108 + k * 38), "#1e3a78")
        for j in range(6):
            F(c, rect(708 + j * 14, GY - 140 + 34 + k * 38 - 0, 718 + j * 14, GY - 110 + k * 38), ["#ff8ad0", "#7fe8ff", "#ffd878", "#a08aff", "#bfe8ff", "#ff9a9a"][(j + k) % 6]) if False else None
    from props import book_rows
    book_rows(L, 704, GY - 114, 796, GY + 2, 3, np.random.default_rng(4), shelf="#1e3a78")
    arvore_cristal(c, 910, GY + 6, 100, "#3a6aa8", "#ff8ad0")
    lustre(c, 512, 100, 30, "#8ab0d8", "#ff9ad8", 4, 100, "PULSO")
    pilha_livros(c, 440, GY + 4, 4, 26, seed=5)
    miudeza(c, "livro", 700, GY - 128) if False else None
    nave_mini(c, 460, GY - 4, 40) if False else None
    miudeza(c, "frasco", 150, GY - 70, "#7fe8ff", 1.2) if False else None
    bandeira_lua(c, 560, GY + 10, 54, "#ff9ad8") if False else None
    miudeza(c, "vela", 100, GY + 14, "#ffd0f0")
    planta_vaso(c, 30, GY + 8, 50, "palmeira", "#3a5aa8", "#2aa88a", "#6ae0b8")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_estelar(c, 13)
    frente_pilares(c, "#0a1448", 22, True)


# ================================================================================================ COMER: piquenique no pier
def m_longe(c):
    _espaco(c, 9)


def m_fundo(c):
    ceus.ilhas(c, [(120, 120, 50), (620, 90, 60), (440, 190, 30)], cor="#1e3a78", topo="#2aa88a", luz=(0.8, -0.5))
    mar(c, 230, 300, "#2a6aa8", "#0e2a68", seed=6, sol=(260, "#ff9ac8"), espuma="#cfe8ff")
    c.L.fill(ell(640, 240, 80, 14), hx("#1e3a78")); c.L.fill(ell(640, 232, 40, 12), hx("#2a7a8a"))
    ceus.astro(c, 540, 60, 26, "#b8e8ff", brilho=0.6, seed=2)
    balaustrada(c, 0, 768, 300, 30, "#3a5a7a", 20, topo="#8ab0d8")
    for x, y in ((180, 270), (520, 280), (380, 274)):
        peixe_estelar(c, x, y, 0.9, "#7fe8ff")
    anel_luz(c, 540, 220, 70, "#7fe8ff", 0.3)
    for x in (80, 700):
        orbe(c, x, 270, 8, "#ff9ad8")
    luz_janela(c, 280, 150, 180, "#ff9ac8", 0.4, prof=120)


def m_chao(c):
    chaos.tabuas(c, "#5a7aa0", seed=5, tile=220)
    c.L.shade_add(rect(0, YH, 1024, YH + 26), (10, 20, 60), 0.4)
    tapete_tema(c, 346, 436, 250, 780, "ondas", "#2a4a98", "#bfe8ff", "#ff9ad8", franjas="#e8f0ff")
    desgaste_piso(c, "#04082a", 0.18, seed=5)
    sombra_chao(c, [(520, GY + 6, 330), (110, GY + 6, 30), (920, GY + 6, 30)])


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 6, w=330, h=40, tampo="#8ab0d8", perna="#3a5a7a", toalha="#ff9ad8")
    for x in (420, 480, 560, 620):
        prato(c, x, ty + 1, 18, "#ffd878", "#e8f0ff")
    for x in (410, 460, 600, 640):
        calice(c, x, ty + 1, "#8ab0d8", "#ff7ad0")
    for x, col in ((470, "#ff7ad0"), (520, "#7fe8ff"), (570, "#ffd878")):
        fruta_luz(c, x, ty + 2, 6, col)
    banco(c, 400, GY + 8, 100, "#3a5a7a"); banco(c, 640, GY + 8, 100, "#3a5a7a")
    for x in (110, 920):
        F(c, rect(x - 2, GY - 84, x + 2, GY + 6), "#3a5a7a")
        orbe(c, x, GY - 90, 11, "#ff9ad8" if x < 500 else "#7fe8ff")
    cristal_flutuante(c, 230, GY - 60, 26, "#7fe8ff")
    cristal_flutuante(c, 790, GY - 70, 28, "#ff8ad0")
    nenufar(c, 170, GY + 40, 22, "#2a9a7a", "#ffd0f0")
    caixote(c, 860, GY + 8, 34, 28, "#5a7aa0")
    holograma(c, 880, GY - 70, 60, 42, "#ff9ad8", "grafico", 3) if False else None
    miudeza(c, "frasco", 540, ty, "#7fe8ff") if False else None
    nave_mini(c, 160, GY - 10, 44) if False else None
    bandeira_lua(c, 80, GY + 10, 58, "#7fe8ff")
    miudeza(c, "bule", 500, ty, "#8ab0d8")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_estelar(c, 14)
    frente_particulas_luz(c, 12, "#cfe8ff", seed=9, k=(0.1, 0.25))


_ESP = ("#04041A", "#1E3A7A")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_ESP, luz=("#BFE8FF", "#0A1448"),
                    emissores=[emissor("BRILHO", 40, 0, 60, 1024, 370, "#CFE8FF", tam=1.5, periodo=6),
                               emissor("RUNA", 8, 150, 330, 900, 400, "#7FE8FF", "#FF9AD8", tam=1.2, periodo=6)],
                    vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=40, alfa=0.9, seed=2),
                           vivo("COMETA", "LONGE", 40, 30, a=380, b=130, cor="#BFE8FF", n=1, alfa=0.9, seed=3, periodo=14)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_ESP, luz=("#BFE8FF", "#0A1448"),
                 emissores=[emissor("BRILHO", 60, 0, 120, 1024, 400, "#CFE8FF", tam=1.5, periodo=6),
                            emissor("VAGALUME", 14, 24, 200, 1000, 400, "#FF9AD8", "#7FE8FF", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=320, cor="#DFE8FF", n=45, alfa=0.9, seed=2),
                        vivo("COMETA", "FUNDO", 40, 20, a=500, b=160, cor="#BFE8FF", n=1, alfa=0.9, seed=4, periodo=12),
                        vivo("CRISTAL", "FUNDO", 100, 230, a=600, b=60, cor="#CFE8FF", n=8, alfa=0.9, seed=3)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_ESP, luz=("#FF9AD8", "#0A1448"),
                emissores=[emissor("BRILHO", 30, 0, 60, 1024, 370, "#FFC8F0", tam=1.4, periodo=6),
                           emissor("VAGALUME", 8, 100, 200, 400, 340, "#FF9AD8", "#7FE8FF", tam=1.3, periodo=10)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFE8FF", n=40, alfa=0.9, seed=3),
                       vivo("COMETA", "LONGE", 30, 40, a=400, b=140, cor="#BFE8FF", n=1, alfa=0.9, seed=5, periodo=16)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_ESP, luz=("#BFE8FF", "#0A1448"),
                 emissores=[emissor("BRILHO", 50, 0, 120, 1024, 390, "#CFE8FF", tam=1.5, periodo=6),
                            emissor("VAGALUME", 12, 24, 200, 1000, 400, "#FF9AD8", "#7FE8FF", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=320, cor="#DFE8FF", n=45, alfa=0.9, seed=4),
                        vivo("COMETA", "FUNDO", 60, 20, a=450, b=150, cor="#BFE8FF", n=1, alfa=0.9, seed=6, periodo=13)]),
}
