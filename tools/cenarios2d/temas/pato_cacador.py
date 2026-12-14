"""Tema PATO CACADOR: floresta japonesa noturna de glicinias, vila antiga.  Trabalho = pavilhao de patrulha com mapas e racks;
Lazer = bosque de glicinias com lanternas de pedra; Casa = quarto tradicional aberto para o jardim de glicinias; Comer = casa de cha sob a pergola."""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import tronco_gigante
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Caçador"
PAL = dict(pedra="#3a3a52", pedra_claro="#6a6a8a", piso="#2a2a44", madeira="#3a2a2a", metal="#aab4c4", ouro="#d8a850",
           luz="#ffc890", luz2="#ff9a60", tecido="#6a3a8a", neblina="#5a4a8a", folha="#2a4a3a", folha2="#4a7a5a")
ROXO = "#a07ad8"


def _ceu_glicinia(c, seed=3):
    ceus.degrade(c, [(0, "#0a0a28"), (140, "#1e1a50"), (280, "#3a2a68"), (448, "#1a1438")])
    ceus.estrelas(c, 130, 240, ("#cfe0ff", "#e8d8ff"), grandes=3, seed=seed)
    ceus.astro(c, 360, 120, 44, "#f4ecd8", brilho=0.9, seed=3)
    ceus.silhueta(c, 300, 60, 50, "#2a2250", "#201a40", haze=0.45, haze_cor="#6a4aa8", seed=4)
    ceus.arvores_silh(c, 360, "#1a1438", n=20, h=(100, 190), larg=(34, 56), tipo="pinheiro", seed=6)
    ceus.silhueta(c, 400, 24, 30, "#4a3a88", "#3a2a70", haze=0.5, haze_cor="#8a6ad0", seed=9, rim="#b098f0", rim_k=0.15)


def _nevoa(c, ys=(300, 340, 380), cor="#8a6ad0", k=0.22):
    for i, y in enumerate(ys):
        for x in range(0, pix.W, 90):
            c.L.glow(x + 40 * i, y, 110, hexa(cor), k, ry=18)


def _frente_cachos(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (24, 1256):
        c.L.paint(rect(x - 10, 0, x + 10, 448), hx("#120a1e"), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    F(c, rect(0, 0, 1280, 14), "#0e0816")
    for x in rng.uniform(60, 1220, 16):
        glicinia_cacho(c, x, 12, rng.uniform(70, 140), "#7a52b8", "#a888e0", seed=int(x))
    for x in (150, 1140):
        c.L.paint(ell(x, 484, 84, 46), hx("#0e0816"), ld=(0, -1), tones=3, grain=0.3, seed=int(x))
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 6), hx("#c8a8ff"), rng.uniform(0.1, 0.26))


# ================================================================================================ TRABALHO: pavilhão
def t_longe(c):
    _ceu_glicinia(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#3a2420", larg=30, seed=3)
    arq.teto_escuro(c, 80, 0.6)
    # abertura larga para o bosque
    arq.janela(c, 250, 90, 300, 330, estilo="retangular", cor="#2a1a16", vidro=None, grade=False, peitoril=False)
    for x in (250, 370, 490, 580):
        F(c, rect(x, 90, x + 4, 300), "#2a1a16")
    for x in (20, 236, 590, 740):
        arq.pilastra(c, x - 6, 0, 345, 16, cor="#2a1a16")
    for (x, y, w, h) in ((50, 90, 150, 100), ):
        mapa_parede(c, x, y, w, h, "#c8b890", "#6a2a1c")
    kakejiku(c, 640, 90, 60, 150, "#d8cca8", "#2a1a16", "#1a1a22", "#8a3aa8")
    for x in (150, 440, 690):
        lanterna_papel(c, x, 50, 10, "#ff9a60", fio=50, forca=0.4)
    F(c, rect(0, 60, 768, 68), "#2a1a16")
    arq.rodape(c, 322, 345, "#2a1a16")
    lambril(c, 262, 345, "#2a1a16", "ripado", seed=4)
    friso_topo(c, 0, 12, "#2a1a16", "#a07ad8")
    prateleira(c, 40, 250, 150, ("pote", "frasco", "livro", "vela"), "#2a1a16")
    prateleira(c, 600, 250, 130, ("caixa", "garrafa", "vaso"), "#2a1a16")
    quadro_grupo(c, 640, 100, ("paisagem", "abstrato"), "#a07ad8", 0.8) if False else None
    luz_janela(c, 400, 200, 130, "#b898ff", 0.45)
    luz_janela(c, 150, 90, 80, "#ffc890", 0.4)
    canto_teia(c, 12, 4, 1, 34)


def t_chao(c):
    chaos.tabuas(c, "#4a3228", seed=5, tile=280, haze=("#1a1438", 0.4, 50))
    tapete_tema(c, 345, 425, 330, 700, "persa", "#4a2a6a", "#d8a850", "#1e1030")
    desgaste_piso(c, "#0a0614", 0.25, seed=5)


def t_meio(c):
    L = c.L
    ty = mesa_baixa(c, 210, GY + 8, 200, 24, "#4a3228", "#2a1a16")
    pergaminho(c, 190, ty - 1, 40); F(c, rect(230, ty - 3, 246, ty), "#c8b890")
    almofada_zabuton(c, 140, GY + 12, 40, "#6a3a8a"); almofada_zabuton(c, 290, GY + 12, 40, "#6a3a8a")
    rack_katanas(c, 820, GY + 6, 3, 100)
    sino_templo(c, 920, GY - 60, 16, "#8a7a58")
    F(c, line([(920, GY - 100), (920, GY - 76)], 1), "#2a1a16")
    andon(c, 700, GY + 8, 48, "#ff9a60", 0.45)
    barril(c, 960, GY + 8, 24, 30, "#3a2a2a")
    miudeza(c, "vela", 140, GY + 6, "#e8dcc0") if False else None
    miudeza(c, "xicara", 215, ty); miudeza(c, "bule", 160, ty)
    miudeza(c, "cranio", 870, GY + 8) if False else None
    planta_vaso(c, 60, GY + 8, 56, "bonsai")
    sombra_chao(c, [(210, GY + 8, 110), (840, GY + 8, 60), (960, GY + 10, 40)])
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_cachos(c, 5)
    frente_pilares(c, "#100816", 18, True) if False else None


# ================================================================================================ LAZER: bosque de glicínias
def l_longe(c):
    _ceu_glicinia(c, 5)


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 304, "#241a48", n=14, h=(120, 200), larg=(40, 70), tipo="copa", seed=4)
    for x, h in ((90, 200), (300, 180), (520, 210), (700, 190)):
        arvore_glicinia(c, x, 304, h, "#2a2030", "#7a52b8", "#a888e0", "#1e3a30", seed=x, cachos=20, glow=0.3)
    torii(c, 400, 300, 80, 80, "#8a2a3a", "#1a1a28", 8)
    lanterna_pedra(c, 190, 304, 40, "#5a5a74", "#ffc890", 0.3)
    lanterna_pedra(c, 600, 304, 40, "#5a5a74", "#ffc890", 0.3)
    _nevoa(c, (270, 296), "#7a5ab8", 0.25)
    luz_janela(c, 190, 276, 90, "#ffc890", 0.45)
    luz_janela(c, 600, 276, 90, "#ffc890", 0.45)
    luz_janela(c, 440, 330, 120, "#c8a8ff", 0.4)
    cairn(c, 680, 304, 4, "#5a5a74")


def l_chao(c):
    chaos.terreno(c, "#2a3a4a", "#1e2a3a", "musgo", seed=9, amp=14, rim="#6a7ab8", tufos="#4a6a7a", pontos=("#c8a8ff", 40), bias=0.1)
    chaos.pedras_caminho(c, 404, 60, 980, 62, "#5a5a78", seed=3)
    chao_detalhes(c, "folhas", seed=9, n=0.7, cor="#7a5ab8")
    desgaste_piso(c, "#0a0614", 0.2, seed=9)


def l_meio(c):
    L = c.L
    arvore_glicinia(c, 110, GY + 6, 270, "#2a2030", "#7a52b8", "#a888e0", "#1e3a30", seed=3, cachos=26, glow=0.4)
    arvore_glicinia(c, 940, GY + 6, 250, "#2a2030", "#7a52b8", "#a888e0", "#1e3a30", seed=5, cachos=26, glow=0.4)
    lanterna_pedra(c, 290, GY + 4, 52, "#6a6a88", "#ffc890", 0.5)
    lanterna_pedra(c, 760, GY + 4, 52, "#6a6a88", "#ffc890", 0.5)
    banco(c, 860, GY + 6, 70, "#3a2a2a")
    rock(L, 470, GY + 12, 22, 9, "#5a5a74", 4)
    for x in (410, 560, 640):
        F(c, ell(x, GY + 10, 3, 1.5), "#d8c0ff")
    miudeza(c, "caixa", 340, GY + 8) if False else None
    miudeza(c, "garrafa", 810, GY + 8); miudeza(c, "xicara", 840, GY + 8)
    planta_vaso(c, 400, GY + 8, 40, "bonsai") if False else None
    sombra_chao(c, [(290, GY + 8, 34), (760, GY + 8, 34), (860, GY + 8, 70)])
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_cachos(c, 6)


# ================================================================================================ CASA: quarto aberto para o jardim
def c_longe(c):
    _ceu_glicinia(c, 7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#7a6a58", "#4a3e3a", seed=5, ruido=0.5)
    arq.teto_escuro(c, 70, 0.55)
    arq.janela(c, 40, 70, 300, 460, estilo="retangular", cor="#2a1a16", vidro=None, grade=False, peitoril=False)
    for x in range(40, 501, 77):
        F(c, rect(x, 70, x + 3, 300), "#2a1a16")
    F(c, rect(40, 70, 500, 74), "#2a1a16"); F(c, rect(40, 160, 500, 163), "#2a1a16")
    for x in (170, 330):
        glicinia_cacho(c, x, 74, 90, "#7a52b8", "#a888e0", seed=x)
        glicinia_cacho(c, x + 44, 74, 60, "#7a52b8", "#a888e0", seed=x + 1)
    arq.parede_shoji(c, 560, 90, 730, 300, "#2a1a16", "#e8dcc0", 34, luz_interna="#ffc890")
    for x in (20, 520, 744):
        arq.pilastra(c, x - 6, 0, 345, 14, cor="#2a1a16")
    arq.rodape(c, 322, 345, "#2a1a16")
    lambril(c, 262, 345, "#3a2a22", "painel", seed=6)
    friso_topo(c, 0, 12, "#2a1a16", "#a07ad8")
    prateleira(c, 560, 250, 150, ("vaso", "livro", "relogio"), "#2a1a16") if False else None
    quadro_grupo(c, 760, 100, ("paisagem", "retrato"), "#a07ad8", 0.8) if False else None
    luz_janela(c, 270, 170, 140, "#b898ff", 0.5)
    luz_janela(c, 645, 195, 100, "#ffc890", 0.5)
    canto_teia(c, 744, 4, -1, 34)


def c_chao(c):
    piso_tatame2(c, "#9a7430", "#201808", seed=8, haze=("#1a1438", 0.35, 60))
    tapete_tema(c, 345, 415, 380, 640, "oval", "#4a2a6a", "#d8a850", "#1e1030")
    desgaste_piso(c, "#0a0614", 0.2, seed=8)


def c_meio(c):
    L = c.L
    futon(c, 760, GY + 8, 170, "#e8e0d0", "#6a3a8a")
    andon(c, 880, GY + 8, 48, "#ffc890", 0.5) if False else None
    andon(c, 640, GY + 8, 48, "#ffc890", 0.5)
    braseiro(c, 220, GY + 6, 30, "#ff9a50", "#3a3a44", 0.5, 30, 14)
    F(c, ell(220, GY - 40, 10, 8), "#2a2a30"); F(c, rect(228, GY - 44, 240, GY - 40), "#2a2a30")
    almofada_zabuton(c, 150, GY + 12, 38, "#6a3a8a"); almofada_zabuton(c, 290, GY + 12, 38, "#6a3a8a")
    biombo(c, 100, GY + 8, 120, 90, "#d8cca8", "#2a1a16", "#6a3a8a") if False else None
    katana_kake(c, 940, GY + 6)
    miudeza(c, "livro", 330, GY + 8); miudeza(c, "vela", 700, GY + 8, "#e8dcc0") if False else None
    planta_vaso(c, 1000, GY + 8, 50, "bonsai") if False else None
    sombra_chao(c, [(220, GY + 8, 60), (760, GY + 8, 170), (940, GY + 8, 50)])
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_cachos(c, 7)


# ================================================================================================ COMER: casa de chá sob a pérgola
def m_longe(c):
    _ceu_glicinia(c, 9)


def m_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 304, "#241a48", n=12, h=(120, 200), larg=(40, 70), tipo="copa", seed=7)
    casa_vila(c, 150, 304, 160, 130, "#6a5a48", "#2a2a40", "#ffc890", 2, seed=4)
    casa_vila(c, 600, 304, 140, 110, "#6a5a48", "#2a2a40", "#ffc890", 2, seed=5)
    for x, h in ((380, 220),):
        arvore_glicinia(c, x, 304, h, "#2a2030", "#7a52b8", "#a888e0", "#1e3a30", seed=x, cachos=22, glow=0.3)
    lamparinas_cordao(c, 0, 768, 50, 14, 22, "#ff9a60", 0.3)
    _nevoa(c, (290, 310), "#7a5ab8", 0.22)
    luz_janela(c, 150, 265, 100, "#ffc890", 0.5)
    luz_janela(c, 600, 265, 100, "#ffc890", 0.5)
    luz_janela(c, 380, 230, 130, "#b898ff", 0.4)


def m_chao(c):
    chaos.tabuas(c, "#4a3a30", seed=6, tile=300, haze=("#1a1438", 0.4, 50))
    desgaste_piso(c, "#0a0614", 0.22, seed=6)
    F(c, rect(0, YH, 1024, YH + 3), "#1a1018")


def m_meio(c):
    L = c.L
    for x in (110, 920):
        arq.pilar(c, x, GY - 200, GY + 6, 20, "#3a2a2a", False)
    P(c, rect(60, GY - 206, 970, GY - 190), "#3a2a2a", ld=(0, -1), tones=3)
    for x in (230, 380, 700, 860):
        glicinia_cacho(c, x, GY - 190, 70, "#7a52b8", "#a888e0", seed=x)
    ty = mesa_baixa(c, 300, GY + 8, 150, 24, "#4a3228", "#2a1a16", "#e8dcc0")
    for x in (270, 330):
        F(c, ell(x, ty - 1, 6, 4), "#d8d0c0")
    F(c, ell(300, ty - 6, 8, 6), "#58805a")
    ty2 = mesa_baixa(c, 790, GY + 8, 150, 24, "#4a3228", "#2a1a16", "#e8dcc0")
    for x in (760, 820):
        prato(c, x, ty2 + 2, 14, "#e8a0b8", "#f4f0e8")
    for x in (220, 380, 720, 860):
        almofada_zabuton(c, x, GY + 12, 38, "#6a3a8a")
    lanterna_pedra(c, 540, GY + 4, 44, "#6a6a88", "#ffc890", 0.45)
    miudeza(c, "bule", 270, ty) if False else None
    miudeza(c, "garrafa", 130, GY + 8) if False else None
    sombra_chao(c, [(300, GY + 8, 150), (790, GY + 8, 150), (540, GY + 8, 30)])
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_cachos(c, 8)


_NOI = ("#0A0A28", "#3A2A68")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_NOI, luz=("#FFC890", "#0E0A22"),
                    emissores=[emissor("VAGALUME", 10, 250, 120, 600, 330, "#C8A8FF", "#FFC890", tam=1.3, periodo=10),
                               emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFD8B0", tam=1.3, periodo=6)],
                    vivos=[vivo("FEIXE", "FUNDO", 250, 80, a=330, b=250, cor="#B898FF", n=1, alfa=0.13, seed=3),
                           vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFE8FF", n=26, alfa=0.9, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOI, luz=("#C8A8FF", "#0E0A22"),
                 emissores=[emissor("VAGALUME", 22, 24, 100, 1000, 400, "#C8A8FF", "#FFE8C0", tam=1.5, periodo=12, frente=True),
                            emissor("FOLHA", 16, 0, 0, 1024, 260, "#A07AD8", "#D8B8F8", tam=1.8, periodo=10),
                            emissor("BRILHO", 26, 0, 80, 1024, 390, "#C8A8FF", tam=1.4, periodo=6)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=280, cor="#DFE8FF", n=34, alfa=0.9, seed=2),
                        vivo("NUVENS", "FUNDO", 0, 250, a=768, b=60, cor="#7A5AB8", n=3, alfa=0.35, seed=5, periodo=60)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOI, luz=("#FFC890", "#0E0A22"),
                emissores=[emissor("FOLHA", 10, 40, 60, 500, 300, "#A07AD8", "#D8B8F8", tam=1.8, periodo=9),
                           emissor("VAGALUME", 8, 40, 100, 500, 330, "#C8A8FF", "#FFE8C0", tam=1.3, periodo=10),
                           emissor("FAISCA", 6, 200, 280, 240, 330, "#FFC060", "#FF8030", tam=1.0, periodo=4)],
                vivos=[vivo("FEIXE", "FUNDO", 40, 70, a=460, b=250, cor="#B898FF", n=1, alfa=0.15, seed=3),
                       vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#DFE8FF", n=26, alfa=0.9, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_NOI, luz=("#FFC890", "#0E0A22"),
                 emissores=[emissor("VAPOR", 10, 230, 250, 400, 330, "#F4F0E8", tam=2.0, periodo=5, alfa=0.45),
                            emissor("FOLHA", 12, 0, 0, 1024, 260, "#A07AD8", "#D8B8F8", tam=1.8, periodo=10),
                            emissor("VAGALUME", 12, 24, 100, 1000, 400, "#C8A8FF", "#FFE8C0", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("COLUNA", "MEIO", 300, 330, a=60, b=10, cor="#F4F0E8", n=4, alfa=0.2, seed=6, periodo=5),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=260, cor="#DFE8FF", n=30, alfa=0.9, seed=4)]),
}
