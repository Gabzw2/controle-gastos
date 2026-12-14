"""Tema PATO AVENTUREIRO: acampamento de explorador, mapas, balao.  Trabalho = tenda de cartografia com mesa de mapas;
Lazer = mirante com balao de ar quente e ruinas; Casa = barraca de dormir a noite; Comer = fogueira com panela ao entardecer."""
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

NOME = "Pato Aventureiro"
PAL = dict(pedra="#8a7a5a", pedra_claro="#b8a880", piso="#a89060", madeira="#6a4a2c", metal="#5a5a64", ouro="#e0b040",
           luz="#ffd890", luz2="#ffb050", tecido="#b8402a", neblina="#e8d0a0", folha="#4a8a3a", folha2="#7ab050")


def _ceu_manha(c):
    ceus.degrade(c, [(0, "#5aa0d8"), (140, "#a8d0e8"), (250, "#ffe0b0"), (320, "#ffc890"), (448, "#d8a070")])
    ceus.nuvens(c, [(110, 90, 70, 16, "#fff4e0"), (350, 140, 90, 18, "#fff0d8"), (440, 60, 50, 12, "#ffffff")], seed=3)
    ceus.astro(c, 400, 170, 20, "#fff4c0", brilho=0.8, seed=2)
    ceus.silhueta(c, 296, 70, 60, "#a8887a", "#907060", haze=0.5, haze_cor="#ffe0c0", seed=4)
    ceus.silhueta(c, 336, 50, 40, "#8a6a58", "#6a4a40", haze=0.3, haze_cor="#ffd0a0", seed=9)


def _ceu_entardecer(c):
    ceus.degrade(c, [(0, "#1a1a4a"), (110, "#5a3a7a"), (220, "#d8706a"), (300, "#ffa860"), (448, "#3a2a40")])
    ceus.estrelas(c, 90, 150, ("#ffffff", "#ffe8d0"), grandes=2, seed=4)
    ceus.nuvens(c, [(120, 150, 80, 12, "#c8607a"), (380, 120, 60, 10, "#d8708a")], seed=3)
    ceus.silhueta(c, 306, 60, 50, "#4a2a4a", "#3a1e3a", haze=0.4, haze_cor="#e08a6a", seed=6)
    ceus.arvores_silh(c, 380, "#1e1226", n=18, h=(80, 170), larg=(26, 46), tipo="pinheiro", seed=3)


def _ceu_noite_estrelada(c):
    ceus.degrade(c, [(0, "#0a0e2a"), (160, "#1a2250"), (300, "#2a3060"), (448, "#10142e")])
    ceus.estrelas(c, 220, 320, ("#cfe0ff", "#ffffff", "#ffe8c0"), grandes=5, seed=6)
    ceus.astro(c, 150, 100, 22, "#f4f0d0", brilho=0.8, seed=3)
    ceus.silhueta(c, 330, 60, 50, "#1a1e3a", "#12162e", haze=0.3, haze_cor="#3a4a8a", seed=8)


def _frente_lona(c, seed=3, cor="#2a1a10"):
    rng = np.random.default_rng(seed)
    for x in (24, 1256):
        c.L.paint(rect(x - 8, 0, x + 8, 448), hexa(cor), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    for (x0, x1) in ((24, 200), (1256, 1080)):
        F(c, line([(x0, 4), (x1, 90)], 3), "#120a06")
    for x in (130, 1150):
        c.L.paint(ell(x, 478, 84, 44), hexa(cor), ld=(0, -1), tones=3, grain=0.3, seed=int(x))
    for _ in range(18):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 6), hx("#ffe8b0"), rng.uniform(0.1, 0.22))


def _frente_mato(c, seed=3, cor="#14301a"):
    rng = np.random.default_rng(seed)
    for x in (60, 1220):
        tronco_gigante(c, x, 460, 100, 460, seed=int(x))
    for x in (300, 700, 980):
        moita(c, x, 450, 70, 40, cor, "#2a5a2e", seed=int(x))
    for _ in range(22):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 6), hx("#fff0b0"), rng.uniform(0.1, 0.25))


# ================================================================================================ TRABALHO: tenda de cartografia
def t_longe(c):
    _ceu_manha(c)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#d8b880", "#9a7a50", seed=5, ruido=0.8, listras=64)
    arq.teto_escuro(c, 90, 0.5)
    aba_tenda(c, 0, 768, 0, 16, ("#b8402a", "#e8dcc0"))
    arq.arco(c, 384, 330, 190, 250, cor="#6a4a2c", espessura=10)
    luz_janela(c, 384, 170, 140, "#fff0c0", 0.55, solar=True, prof=100)
    # parede esquerda: mapa-mundi grande + anotacoes; direita: mapas menores + estante
    mapa_grande(c, 30, 60, 170, 110, seed=2)
    for (x, y, w, h) in ((40, 190, 70, 48), (120, 196, 52, 40)):
        mapa_parede(c, x, y, w, h)
    F(c, line([(70, 238), (150, 236)], 1), "#4a3622")
    quadro_cortica(c, 560, 70, 690, 140, seed=5)
    prateleira(c, 560, 176, 140, ("pilha_livros", "frasco", "trofeu", "caneca", "cranio"), "#5a3c22")
    prateleira(c, 560, 226, 140, ("bule", "relogio", "livro", "lupa", "vaso"), "#5a3c22")
    for x in (240, 532):
        F(c, line([(x, 0), (x, 30)], 1), "#4a3622")
        lampiao(c, x, 44, "#ffd890", 0, 0.32)
    for x in (14, 218, 548, 750):
        P(c, rect(x - 5, 0, x + 5, 322), "#5a3c22", ld=(-1, 0), tones=3, grain=0.3, seed=x)
    chapeu_gancho(c, 236, 252); cantil(c, 262, 250)
    lambril(c, 280, 345, "#7a5a38", "ripado", topo="#4a3022", seed=3)
    F(c, rect(0, 276, 768, 280), "#6a4a2c")
    luz_janela(c, 100, 120, 80, "#ffe0a0", 0.25, prof=50)


def t_chao(c):
    chaos.terreno(c, "#a88858", "#8a6a44", "terra", seed=4, amp=6, rim="#c8a878", bias=0.6)
    tapete_tema(c, 340, 438, 190, 840, "mapa", "#9a6a3a", "#e0b040", "#4a2a14", franjas="#e8d8a8")
    chao_detalhes(c, "terra", seed=4, n=1.0)
    desgaste_piso(c, "#2a1608", 0.22, seed=4)
    sombra_chao(c, [(250, GY + 4, 200), (700, GY + 6, 50), (930, GY + 8, 50), (120, GY + 6, 40)])


def t_meio(c):
    L = c.L
    mesa_mapas(c, 250, GY + 4, 220, 44, "#6a4a2c", "#f0e0b0")
    cadeira(c, 380, GY + 4, -1, "#6a4a2c", 60)
    miudeza(c, "lupa", 188, GY - 40); miudeza(c, "caneca", 300, GY - 40, "#c8c0b0"); miudeza(c, "vela", 330, GY - 40)
    globo_terra(c, 110, GY + 6, 17)
    rolo_mapas(c, 46, GY + 8, 6, 54)
    telescopio(c, 820, GY + 6, -50, 84, "#8a6a40", "#e0b040")
    caixote(c, 700, GY + 6, 40, 34, "#8a6238"); caixote(c, 744, GY + 6, 32, 28, "#9a7248"); caixote(c, 722, GY - 28, 28, 24, "#7a5a30")
    idolo_dourado(c, 640, GY + 8, 40)
    bau(c, 930, GY + 8, 42, 28, "#6a4a2c", "#e0b040")
    miudeza(c, "cranio", 930, GY - 20, "#e0d8c0", 0.8)
    fossil_costela(c, 990, GY + 8, 5)
    miudeza(c, "papel", 500, GY + 12); miudeza(c, "papel", 560, GY + 10, s=0.8)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_lona(c, 5)
    pts = [(x, 6 + 10 * math.sin(x / 90)) for x in range(0, 1281, 16)]
    F(c, line(pts, 3), "#2a1a10")
    for x in range(30, 1260, 120):
        F(c, poly([(x, 10), (x + 14, 10), (x + 7, 30)]), "#a8402a")


# ================================================================================================ LAZER: mirante com balão
def l_longe(c):
    _ceu_manha(c)


def l_fundo(c):
    ceus.silhueta(c, 250, 80, 70, "#c8987a", "#a87a64", haze=0.35, haze_cor="#fff0d0", seed=5, y_end=320)
    ceus.nuvens(c, [(140, 200, 120, 18, "#fff4e0"), (520, 170, 110, 16, "#fff0d8"), (330, 240, 90, 14, "#ffffff")], seed=4)
    balao_ar(c, 560, 120, 46, ("#d8402a", "#f0d050", "#2a7ad0"), cesta=True, seed=2)
    balao_ar(c, 80, 70, 24, ("#2a9a6a", "#f0e8d0"), cesta=True, seed=5)
    ceus.silhueta(c, 296, 40, 34, "#8a6a5a", "#6a4a40", haze=0.1, haze_cor="#ffe0c0", seed=7, y_end=330)
    # plano medio: ruinas com arco, mesa-rochosa, palmeiras, placas
    arco_ruina(c, 210, 304, 110, 130)
    for x, h in ((470, 70), (500, 54), (680, 80)):
        arvore(c, x, 306, h, "copa", "#5a3a22", "#4a7a3a", "#6aa04a", largura=h * 0.5, seed=x)
    placa_direcao(c, 330, 306, 56, 3)
    cairn(c, 420, 306, 4)
    nevoa(c, ys=(296, 308), cor="#fff0d0", k=0.18, passo=90, raio=110, ry=10, x1=768)
    luz_janela(c, 380, 150, 170, "#fff4c8", 0.6, solar=True, prof=140)


def l_chao(c):
    chaos.terreno(c, "#9a8a5a", "#7a7448", "grama", seed=3, amp=14, rim="#d8d090", tufos="#c8c070", bias=0.6)
    chaos.pedras_caminho(c, 408, 40, 984, 70, "#b8a888", seed=3)
    chao_detalhes(c, "terra", seed=5, n=1.0)
    chao_detalhes(c, "grama", seed=6, cor="#f8e060", n=0.8)
    sombra_chao(c, [(790, GY + 8, 70), (120, GY + 6, 30), (200, GY + 8, 30), (930, GY + 6, 30)])


def l_meio(c):
    L = c.L
    balao_ar(c, 790, GY - 118, 62, ("#d8402a", "#f0d050", "#2a7ad0"), cesta=True, seed=3)
    for dx in (-26, 26):
        caixote(c, 790 + dx, GY + 8, 20, 16, "#8a6238")
    coluna_ruina(c, 80, GY + 6, 150, 24)
    coluna_ruina(c, 150, GY + 8, 100, 22, quebrada=True)
    coluna_ruina(c, 250, GY + 6, 90, 20, quebrada=True)
    lampiao(c, 80, GY - 160, "#ffd890", 0, 0.35)
    cacto(c, 930, GY + 6, 64)
    cacto(c, 640, GY + 6, 40)
    planta_vaso(c, 990, GY + 8, 40, "cacto", "#a8602a", "#3a8a4a")
    rock(L, 480, GY + 10, 28, 12, "#a89a7a", 4)
    F(c, line([(440, GY + 8), (440, GY - 36)], 2), "#4a3222"); F(c, poly([(441, GY - 36), (466, GY - 30), (441, GY - 24)]), "#d8402a")
    cairn(c, 350, GY + 10, 3)
    secador_peixe(c, 690, GY + 8) if False else None
    saco_dormir(c, 560, GY + 12, 70, "#3a5a6a", "#e8e0d0") if False else None
    fossil_costela(c, 580, GY + 12, 5)
    miudeza(c, "cantil", 520, GY + 10) if False else None
    toras_assento(c, 380, GY + 10, 40)
    miudeza(c, "papel", 610, GY + 12)
    pix.outline(L, 0.3)


def l_frente(c):
    rng = np.random.default_rng(6)
    for x in (40, 1240):
        c.L.paint(ell(x, 470, 80, 60), hx("#4a3a28"), ld=(-0.3, -1), tones=3, grain=0.4, seed=int(x))
    frente_folhas(c, "#2a4a1e", "#3a6a2a", seed=6, alto=True, baixo=False, lados=True)
    for _ in range(18):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#fff4c8"), rng.uniform(0.1, 0.22))


# ================================================================================================ CASA: barraca à noite
def c_longe(c):
    _ceu_noite_estrelada(c)


def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#9a5a2a", "#5a3018", seed=6, ruido=0.9, listras=64)
    arq.teto_escuro(c, 110, 0.6)
    aba_tenda(c, 0, 768, 0, 16, ("#2a5a6a", "#d8c8a0"))
    arq.arco(c, 560, 330, 150, 230, cor="#3a2210", espessura=8)
    luz_janela(c, 560, 190, 110, "#9ab0ff", 0.35, prof=80)
    for x in (140, 300, 440):
        lampiao(c, x, 70, "#ffc070", 70 if x != 440 else 50, 0.4)
    mapa_grande(c, 30, 100, 100, 66, seed=7)
    quadro_cortica(c, 170, 150, 250, 200, seed=2)
    chapeu_gancho(c, 330, 150); cantil(c, 360, 150, "#7a5a3a")
    F(c, line([(400, 140), (400, 170)], 1), "#3a2a1a"); varal(c, 330, 440, 208, ("meia", "meia"), 6)
    varal(c, 30, 220, 262, ("camisa", "meia", "bandeira"), 8)
    prateleira(c, 650, 140, 100, ("livro", "vela", "caneca"), "#3a2210") if False else None
    F(c, line([(0, 322), (768, 322)], 2), "#3a2210")
    lambril(c, 296, 345, "#5a3018", "ripado", topo="#3a2210", seed=3)


def c_chao(c):
    chaos.terreno(c, "#6a4a2c", "#4a3220", "terra", seed=8, amp=6, rim="#8a6a44", bias=0.6)
    tapete_tema(c, 342, 436, 250, 800, "oval", "#2a5a6a", "#e0b040", "#1a3a4a")
    chao_detalhes(c, "terra", seed=8, n=0.9)
    desgaste_piso(c, "#1a0c04", 0.25, seed=8)
    sombra_chao(c, [(200, GY + 8, 140), (330, GY + 6, 20), (420, GY + 6, 40), (750, GY + 8, 46)])


def c_meio(c):
    L = c.L
    saco_dormir(c, 200, GY + 8, 140, "#3a6a4a", "#f0e8d8")
    F(c, line([(130, GY - 4), (130, GY - 40)], 1), "#3a2a1a")
    lampiao(c, 330, GY - 10, "#ffc070", 0, 0.5)
    F(c, rect(325, GY - 2, 335, GY + 2), "#3a3a42")
    caixote(c, 420, GY + 6, 40, 32, "#7a5a30")
    miudeza(c, "livro", 420, GY - 26, "#a83a3a"); miudeza(c, "caneca", 436, GY - 26, "#c8c0b0"); miudeza(c, "lupa", 404, GY - 26)
    bau(c, 750, GY + 8, 46, 30, "#5a3a22", "#e0b040")
    miudeza(c, "moeda", 740, GY - 22); miudeza(c, "papel", 770, GY - 22, s=0.8)
    P(c, rrect(660, GY - 40, 704, GY + 6, 8), "#8a5a2a", ld=(-0.4, -0.8), tones=4, grain=0.3, seed=3)
    P(c, rrect(668, GY - 20, 696, GY + 2, 4), "#6a4220", ld=(-0.4, -0.8), tones=3)
    F(c, rect(676, GY - 44, 688, GY - 38), "#3a2a1a")
    for dx in (0, 16):
        P(c, poly([(880 + dx, GY + 8), (880 + dx, GY - 18), (890 + dx, GY - 18), (892 + dx, GY - 2), (904 + dx, GY + 2), (904 + dx, GY + 8)]), "#4a2a18", ld=(-0.4, -0.8), tones=3)
    globo_terra(c, 540, GY + 6, 15)
    planta_vaso(c, 60, GY + 8, 40, "cacto", "#a8602a", "#3a8a4a")
    rolo_mapas(c, 980, GY + 8, 5, 46)
    # frasco de vagalumes
    miudeza(c, "frasco", 290, GY + 10, "#d8ff90", 1.2)
    c.L.glow(290, GY - 4, 22, hx("#d8ff90"), 0.5)
    c.luz(290, GY - 4, 30, hx("#d8ff90"), 0.25, "PULSO")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_lona(c, 7)
    frente_particulas_luz(c, 16, "#ffd890", seed=7)


# ================================================================================================ COMER: fogueira ao entardecer
def m_longe(c):
    _ceu_entardecer(c)


def m_fundo(c):
    ceus.arvores_silh(c, 300, "#241a30", n=20, h=(120, 240), larg=(40, 70), tipo="pinheiro", seed=9)
    ceus.silhueta(c, 250, 40, 40, "#3a2a4a", "#2a1e38", haze=0.4, haze_cor="#d8706a", seed=3, y_end=300)
    tenda(c, 140, 312, 140, 100, "#8a5a4a", "#6a3a30", True, "#d8402a")
    tenda(c, 640, 312, 130, 92, "#5a6a8a", "#3a4a6a", True, "#e0b040")
    F(c, line([(0, 312), (768, 312)], 2), "#1a1220")
    # varal de lanternas entre as tendas, mesa de cozinha ao fundo, balao ao longe
    lamparinas_cordao(c, 150, 640, 190, 8, 26, "#ffb860", 0.35)
    balao_ar(c, 420, 110, 16, ("#d8402a", "#f0d050"), cesta=True, seed=9)
    luz_janela(c, 380, 250, 200, "#ff9a50", 0.45, prof=90)
    varal(c, 270, 360, 270, ("camisa", "meia", "meia"), 8)


def m_chao(c):
    chaos.terreno(c, "#5a4a30", "#3a3020", "grama", seed=12, amp=12, rim="#8a7a4a", tufos="#7a6a3a", bias=0.6)
    chaos.pedras_caminho(c, 408, 300, 760, 60, "#6a5a48", seed=2)
    c.L.shade_add(ell(780, 410, 150, 26), (255, 150, 60), 0.25)
    chao_detalhes(c, "terra", seed=12, n=0.9)
    chao_detalhes(c, "folhas", seed=3, cor="#a86a2a", cor2="#7a4a1a", n=0.6)
    sombra_chao(c, [(780, GY + 10, 90), (690, GY + 10, 50), (880, GY + 10, 50), (330, GY + 8, 80)])


def m_meio(c):
    L = c.L
    fogueira(c, 780, GY + 8, 44, "#ffb050", 0.8, 56)
    tripe_panela(c, 780, GY + 8, "#ffb050")
    toras_assento(c, 690, GY + 10, 56); toras_assento(c, 880, GY + 10, 56)
    caixote(c, 300, GY + 8, 40, 34, "#7a5a30"); barril(c, 350, GY + 8, 28, 36, "#5a3c28")
    miudeza(c, "prato", 300, GY - 26) if False else None
    miudeza(c, "garrafa", 300, GY - 26, "#3a7a4a"); miudeza(c, "pote", 322, GY - 26)
    bau(c, 200, GY + 8, 42, 28, "#5a3a22", "#e0b040")
    caixote(c, 100, GY + 8, 36, 30, "#6a4a28")
    secador_peixe(c, 150, GY + 10, 80, 54)
    lampiao(c, 960, GY - 24, "#ffc070", 0, 0.4)
    F(c, line([(960, GY - 12), (960, GY + 8)], 2), "#3a2a1a")
    mesa(c, 440, GY + 8, w=90, h=28, tampo="#6a4a2c", perna="#3a2616") if False else None
    miudeza(c, "caneca", 650, GY - 10, "#c8c0b0"); miudeza(c, "pao", 650, GY) if False else None
    saco_dormir(c, 1000, GY + 12, 60, "#6a3a3a", "#e8e0d0")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_mato(c, 8, "#0e1a16")
    frente_galhos(c, "#1a1018", seed=8, folha="#2a1a28", n=2)


_MAN = ("#5AA0D8", "#FFC890")
_ENT = ("#1A1A4A", "#FFA860")
_NOI = ("#0A0E2A", "#2A3060")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_MAN, luz=("#FFD890", "#3A2410"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFE8B0", tam=1.4, periodo=6)],
                    vivos=[vivo("FEIXE", "FUNDO", 300, 50, a=130, b=270, cor="#FFF0C0", n=1, alfa=0.2, seed=3),
                           vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFF4E0", n=3, alfa=0.7, seed=5, periodo=50)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_MAN, luz=("#FFE8B0", "#3A2410"),
                 emissores=[emissor("VENTO", 10, 0, 100, 1024, 380, "#FFF0D0", tam=1.3, periodo=7, alfa=0.5),
                            emissor("BRILHO", 30, 0, 80, 1024, 390, "#FFF0C0", tam=1.5, periodo=6)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#4A3A3A", n=5, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFF4E0", n=3, alfa=0.8, seed=6, periodo=50),
                        vivo("NUVENS", "FUNDO", 0, 160, a=768, b=100, cor="#FFF4E0", n=3, alfa=0.6, seed=7, periodo=40)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOI, luz=("#FFC070", "#0A0E20"),
                emissores=[emissor("VAGALUME", 8, 480, 200, 640, 330, "#FFF0A0", "#C8FF90", tam=1.3, periodo=10),
                           emissor("BRILHO", 18, 0, 80, 1024, 370, "#FFD890", tam=1.2, periodo=6)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=260, cor="#DFE8FF", n=30, alfa=0.9, seed=2),
                       vivo("FEIXE", "FUNDO", 520, 60, a=70, b=270, cor="#9AB0FF", n=1, alfa=0.12, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_ENT, luz=("#FFA860", "#1A1230"),
                 emissores=[emissor("FAISCA", 16, 470, 280, 570, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("VAGALUME", 10, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.3, periodo=12, frente=True)],
                 vivos=[vivo("COLUNA", "MEIO", 520, 330, a=90, b=14, cor="#B8A898", n=6, alfa=0.22, seed=6, periodo=5),
                        vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=150, cor="#FFFFFF", n=20, alfa=0.8, seed=2)]),
}
