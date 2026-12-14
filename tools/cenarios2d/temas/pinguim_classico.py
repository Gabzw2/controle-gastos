"""Tema PINGUIM CLASSICO: geleira antartica de dia, iglu.  Trabalho = estacao polar de pesquisa (cabana de madeira); Lazer = geleira com
escorregador e iglu; Casa = interior de iglu com fogueira e peles; Comer = acampamento de pesca com tenda e peixes no espeto."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props_cenas_ping_slime import *
from props_ping_slime_2 import *
from props import crystal, crystal_cluster, rock
from mundo import YH

NOME = "Pinguim"
PAL = dict(pedra="#7a98b8", pedra_claro="#b8d4ec", piso="#dceaf6", madeira="#6a4a30", metal="#8a98a8", ouro="#e8c060",
           luz="#fff0c8", luz2="#ffb060", tecido="#c0503a", neblina="#b8d0e8", gelo="#dff0ff")


def _ceu_polar(c, sol=True, seed=3):
    ceus.degrade(c, [(0, "#3a7cc0"), (150, "#6aaee0"), (300, "#a8d0ee"), (448, "#cfe4f4")])
    ceus.nuvens(c, [(90, 70, 70, 16, "#f4faff"), (330, 110, 90, 20, "#e4f0fa"), (460, 60, 40, 12, "#f4faff"), (200, 150, 60, 10, "#d8e8f6")], seed=seed)
    if sol:
        ceus.astro(c, 420, 90, 18, "#fff4c0", brilho=0.55, seed=2)
    ceus.silhueta(c, 330, 80, 46, "#9ab8dc", "#7898c4", haze=0.45, haze_cor="#d8eaf8", seed=31, rim="#eaf4ff", rim_k=0.3)
    ceus.silhueta(c, 382, 34, 24, "#bcd4ec", "#8aaed6", haze=0.25, haze_cor="#e0eefa", seed=32)


def _frente(c, seed=3):
    moldura_gelo(c, seed)
    for _ in range(26):
        c.L.glow(c.rng.uniform(0, 1280), c.rng.uniform(30, 440), c.rng.uniform(3, 8), hx("#ffffff"), c.rng.uniform(0.08, 0.18))


def _frente_cabana(c, seed=3):
    pilar_frente(c, "#2a1a10", 64, seed)
    vara_cabo(c, 150, 0, 120, "#1a1a20", n=2, seed=seed); vara_cabo(c, 1130, 0, 90, "#1a1a20", n=2, seed=seed + 1)
    for sgn, x0 in ((1, 64), (-1, 1216)):
        c.L.paint(ell(x0 + sgn * 22, 440, 46, 20), hx("#c8dcf0"), ld=(0.5 * sgn, -1), tones=4)      # neve que entra pela porta


def _mar_polar(c, y0=300, seed=3):
    mar(c, y0, 346, ("#7ac8e0", "#3a88b8", "#1a5a90"), cristas="#dff4ff", seed=seed)
    iceberg(c, 130, y0 + 16, 120, 44, "#d8ecfa", "#6a98c8", seed=1)
    iceberg(c, 470, y0 + 10, 90, 30, "#d0e6f8", "#6a98c8", seed=2)
    iceberg(c, 660, y0 + 18, 150, 50, "#d8ecfa", "#6a98c8", seed=3)


# ------------------------------------------------------------------------------------------------ TRABALHO: estacao polar (cabana)
def t_longe(c):
    _ceu_polar(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#7a5a3a", larg=16, seed=3)
    arq.janela(c, 60, 50, 230, 120, "retangular", cor="#4a3220", vidro=None)       # ve a geleira
    arq.janela(c, 600, 50, 230, 110, "retangular", cor="#4a3220", vidro=None)
    friso(c, 20, 30, "#4a3220", "#c8a050", 24, "dente")
    # mapa e quadros
    L.paint(rect(300, 60, 480, 190), (232, 220, 186), ld=(-0.2, -1), tones=3, grain=0.2, seed=3)
    L.fill(line([(310, 150), (350, 110), (390, 140), (430, 90), (470, 120)], 1), (180, 60, 40))
    L.fill(ell(350, 110, 3, 3), (200, 40, 40)); L.fill(ell(430, 90, 3, 3), (200, 40, 40))
    for px_, py_ in ((322, 82), (452, 168), (404, 98)):
        L.fill(ell(px_, py_, 2, 2), (60, 90, 200)); L.fill(line([(px_, py_), (px_, py_ + 8)], 1), (80, 80, 90))
    L.paint(rect(300, 60, 480, 63), (80, 50, 30), ld=(0, -1), tones=2); L.paint(rect(300, 187, 480, 190), (80, 50, 30), ld=(0, -1), tones=2)
    L.paint(rect(510, 80, 570, 160), (60, 66, 80), ld=(-0.2, -1), tones=3)    # painel de instrumentos
    for k in range(6):
        L.fill(ell(524 + (k % 3) * 18, 100 + (k // 3) * 30, 4, 4), hx("#58ff9a") if k % 2 else hx("#ffd04a"))
    quadro_arte(c, 204, 66, 48, 58, "retrato", "#4a3220", ("#bcd8ee", "#e8f2fa", "#2a3240"), seed=3)    # foto de equipe
    relogio_parede(c, 228, 150, 13)
    termometro_parede(c, 586, 70, 46, 0.3)
    cabides(c, 496, 188, 4, 17, ("#c04a3a", "#3a7ac0", "#e8c050", "#58a050"))
    pegboard(c, 72, 246, 176, 318, "#6a5a48", seed=2)
    prateleira(c, 604, 270, 100, ("#c04a3a", "#3a7ac0", "#e8c050", "#58a050"), "#4a3220", seed=4)
    prateleira(c, 604, 302, 100, ("#e8d8b0", "#9a6a3a", "#5a8aa0"), "#4a3220", seed=5, tipo="caixas")
    corda_roupa(c, 230, 330, 214, ("#e84a4a", "#3a7ac0", "#ffd04a"))
    lanterna_papel(c, 280, 100, 9, "#ffd890", fio=100, forca=0.4)
    luz_janela(c, 120, 140, "#d8ecff", 150, 0.4); luz_janela(c, 655, 140, "#d8ecff", 140, 0.35)
    arq.rodape(c, 322, 345, "#4a3220")
    arq.viga_teto(c, h=18, cor="#4a3220", passo=110, larg=10)
    sombra_parede(c, 0, 345, 0.3, (20, 14, 8))


def t_chao(c):
    chaos.tabuas(c, "#8a6a42", seed=3, tile=260)
    tapete_listras(c, 346, 436, 280, 744, ("#6a2a22", "#bca880", "#2a4a78", "#bca880", "#8a6a30"), larg=16, seed=4)
    desgaste_piso(c, "#201208", 60, 350, 440, seed=3, rachaduras=2, manchas="#2a1a10")
    L = c.L
    L.shade_add(ell(60, 410, 40, 8) & (pix.YY >= 345), hx("#c8dcf0"), 0.4)       # neve trazida pelas botas
    L.shade_add(ell(980, 420, 50, 9) & (pix.YY >= 345), hx("#c8dcf0"), 0.35)


def t_meio(c):
    L = c.L
    antena(c, 70, GY, 120, "#9aa4b4")
    esqui_par(c, 128, GY, 70, "#c04a3a")
    ty = mesa(c, 220, GY, w=150, h=38, tampo="#6a4a30", perna="#3a2616")
    monitor(c, 200, ty - 20, 34, 24, "#58ff9a")
    jarra(c, 250, ty - 2, 14, "#c04a3a")
    pergaminho(c, 170, ty - 1, 22)
    caneca(c, 236, ty - 1, "#e8c050"); papeis(c, 262, ty - 1, 3, seed=2)
    radio_antigo(c, 158, ty - 1)
    cadeira(c, 310, GY + 2, -1, "#5a3c28", 64)
    vaso_planta(c, 612, GY + 2, 30, "#b0623a", "#3a9a4a", "cacto")
    globo_terra(c, 700, GY, 22, "#3a7ac0", "#58a050", "#8a6a40")
    bau(c, 800, GY + 2, 44, 28, cor="#5a3c28", metal="#c8a050")
    caixa_suprimentos(c, 850, GY + 2, 34, 26, seed=2)
    barril(c, 900, GY + 2, 30, 40, "#6a4a30")
    peixe_balde(c, 944, GY + 2, 20)
    braseiro(c, 560, GY, 34, "#ffb060")
    rock(L, 990, GY + 6, 26, 12, "#8a98a8", 4)
    livro_solto(c, 440, GY + 6, "#3a6aa0"); livro_solto(c, 452, GY + 4, "#b04a3a", 14)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_cabana(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: geleira
def l_longe(c):
    _ceu_polar(c, seed=5)


def l_fundo(c):
    L = c.L
    for (px, py, w) in ((120, 110, 120), (420, 70, 140), (680, 130, 110)):
        ceus.pico(c, px, py, w, 300, "#7ea4d0", neve="#e4f0fa", luz=(0.9, -0.2), haze=0.2, haze_cor="#d8eaf8")
    ceus.silhueta(c, 300, 16, 24, "#d4e6f6", "#9abcdc", haze=0.0, seed=33, y_end=312, rim="#ffffff", rim_k=0.5)
    _mar_polar(c, 304, seed=5)
    pinguinhos(c, 520, 700, 338, 9, 0.8, seed=3)
    pinguinhos(c, 60, 200, 340, 5, 0.7, seed=4)
    iglu(c, 600, 346, 56, "#dce9f6", seed=2)
    pinheiro_nevado(c, 90, 346, 80, "#3a6a7a", seed=3)
    bandeira_polar(c, 330, 346, 70)
    L.shade_add(rect(0, 330, 768, 346), (40, 70, 120), 0.2)


def l_chao(c):
    chao_liso(c, "#b4cce6", "#7a9cc8", seed=7, amp=10, rim="#eaf4ff", ruido=0.22, linhas=("#6a8cb8", 70), pontos=("#f4faff", 220), y0=340)
    chaos.poca(c, 780, 412, 150, 12, cor="#4a98c8", brilho="#d8f0ff", seed=2)
    trilha_neve(c, 400, 60, 560, 20, "#8aaed6", seed=2)
    pegadas(c, 120, 500, 404, "#6a8cb8", 16, seed=2)
    pegadas(c, 560, 700, 424, "#6a8cb8", 8, seed=5)
    for x, y, w in ((220, 380, 90), (620, 430, 110), (930, 400, 90)):
        monte_neve(c, x, y, w, 12, "#c8dcf0", "#7a9cc8", seed=x)


def l_meio(c):
    L = c.L
    sol_fonte(c, 620, -40, "#fff0c0", 0.5)
    c.fonte(150, 200, hx("#d8ecff"), 0.25, 700, prof=100, tremor=0.1)
    escorregador_gelo(c, 60, 250, GY + 2, 96, "#d8ecff")
    esqui_par(c, 270, GY + 2, 60, "#2a7ac0")
    boneco_neve(c, 330, GY, 22, "#d03a3a")
    peixe_gelo(c, 440, GY + 8, 14, "#ffb090")
    bloco_gelo(c, 640, GY + 2, 40, 30, seed=3)
    pinguinhos(c, 566, 620, GY + 4, 3, 0.9, seed=8)
    iglu(c, 780, GY + 6, 78, "#e8f2fc", luz="#ffd890", seed=4)
    caixa_suprimentos(c, 880, GY + 4, 34, 24, seed=3)
    pinheiro_nevado(c, 930, GY, 120, "#3a6a7a", seed=5)
    cristais_gelo(c, 990, GY + 2, 0.9, 6, "#9ad8ff")
    bandeira_polar(c, 200, GY + 4, 80, "#e8a030")
    monte_neve(c, 500, GY + 6, 70, 12, "#d4e4f4", "#7a9cc8", seed=6)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: interior de iglu
def c_longe(c):
    _ceu_polar(c, seed=7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#8aa8d0", "#6a8cb8", seed=3, ruido=0.45)
    # fiadas de blocos curvos
    for k, yy in enumerate(range(20, 345, 34)):
        L.shade_add(line([(0, yy), (768, yy)], 1), (30, 50, 100), 0.5)
        L.shade_add(line([(0, yy + 1), (768, yy + 1)], 1), (230, 244, 255), 0.18)
        for bx in range((k % 2) * 40, 768, 80):
            L.shade_add(line([(bx, yy), (bx, yy + 34)], 1), (30, 50, 100), 0.4)
    sombra_parede(c, 0, 345, 0.5, (10, 20, 50))
    arq.janela(c, 330, 70, 210, 80, "redonda", cor="#dff0ff", vidro=None)
    arq.arco(c, 90, 345, 90, 140, cor="#dff0ff", interior="#2a3a58", espessura=10)      # tunel de entrada
    L.glow(90, 300, 70, hx("#a8d0ff"), 0.15)
    # nichos escavados com tesouros e velas
    nicho_gelo(c, 210, 190, 38, 30, ("#ffb090", "#7ab0d8"), luz="#ffd890")
    nicho_gelo(c, 470, 150, 34, 28, ("#e8c050", "#c0503a"))
    nicho_gelo(c, 600, 215, 40, 30, ("#58a050", "#ffd0a0"), luz="#ffb870")
    nicho_gelo(c, 700, 120, 32, 26, ("#7ab0d8", "#ffffff"))
    # peixes secando e pele de urso polar na parede
    corda_roupa(c, 460, 600, 70, ("#d89a6a", "#9ac0e0", "#e8a090"), caida=6)
    L.paint(poly([(540, 120), (600, 110), (630, 150), (610, 200), (560, 210), (530, 170)]), hx("#e8e0d0"), ld=(-0.4, -0.8), tones=4, grain=0.6, seed=4)
    quadro_arte(c, 150, 90, 54, 40, "peixe", "#7a5a3a", ("#9ac8e8", "#dff0ff", "#e8a090"), seed=2)
    lanterna_papel(c, 230, 110, 9, "#ffd890", fio=110, forca=0.4)
    lanterna_papel(c, 520, 100, 9, "#ffd890", fio=100, forca=0.4)
    luz_janela(c, 370, 140, "#cfe4ff", 120, 0.3)
    prateleira(c, 150, 244, 112, ("#e8c050", "#c0503a", "#7ab0d8"), "#b8d0e8", seed=6)
    prateleira(c, 150, 276, 112, ("#ffb090", "#e8e0d0"), "#b8d0e8", seed=7, tipo="caixas")
    cabides(c, 640, 104, 3, 18, ("#c04a3a", "#3a7ac0", "#e8c050"), "#8a6a40")
    luzinhas(c, 130, 420, 36, 12, n=12)
    arq.rodape(c, 322, 345, "#5a7aa4")


def c_chao(c):
    chaos.lajes(c, "#a8c0dc", tile=110, seed=8, haze=("#5a7aa4", 0.35, 50), hi=0.9)
    tapete_trancado(c, 512, 404, 240, 30, ("#a07a58", "#c8a888", "#7a5a40", "#d8c0a0"), 4, seed=4)
    c.L.paint(ell(512, 400, 230, 26), hx("#c8a888"), ld=(0, -1), tones=4, grain=0.6, seed=4)           # pele no chao
    tapete_trancado(c, 130, 410, 70, 14, ("#3a6aa0", "#e8d8b0"), 3, seed=7)
    desgaste_piso(c, "#2a4a7a", 50, 350, 440, seed=6, rachaduras=3)


def c_meio(c):
    L = c.L
    cama(c, 780, GY + 4, 150, estrutura="#b8d0e8", colcha="#c0503a", travesseiro="#fff4e0", altura=34, dossel=False)
    fogueira(c, 480, GY + 2, 30, "#ffb060")
    caldeirao(c, 540, GY + 2, 16, "#3a3a44", "#c8803a", fogo=False)
    peixe_espeto(c, 590, GY, 34)
    barril(c, 70, GY + 2, 30, 40, "#7a5a3a")
    peixe_balde(c, 112, GY + 2, 20)
    bau(c, 230, GY + 2, 40, 26, cor="#7a5a3a", metal="#c8a050")
    jarra(c, 300, GY - 2, 14, "#c0503a")
    caneca(c, 330, GY + 2, "#e8c050")
    bloco_gelo(c, 940, GY + 2, 36, 28, seed=2)
    pinguinhos(c, 160, 200, GY + 4, 2, 1.1, seed=9)
    esqui_par(c, 40, GY + 4, 60)
    banco(c, 380, GY + 6, 50, "#7a5a3a")
    vaso_planta(c, 900, GY + 4, 26, "#b0623a", "#58a050", "flor", seed=2)
    pix.outline(L, 0.3)


def c_frente(c):
    moldura_gelo(c, 7, "#9ab8dc", "#3a5a88", True)


# ------------------------------------------------------------------------------------------------ COMER: acampamento de pesca
def m_longe(c):
    _ceu_polar(c, sol=False, seed=9)


def m_fundo(c):
    for (px, py, w) in ((200, 130, 130), (560, 90, 150)):
        ceus.pico(c, px, py, w, 300, "#7ea4d0", neve="#e4f0fa", luz=(0.9, -0.2), haze=0.25, haze_cor="#d8eaf8")
    ceus.silhueta(c, 300, 14, 24, "#d4e6f6", "#9abcdc", haze=0.0, seed=34, y_end=312, rim="#ffffff", rim_k=0.5)
    _mar_polar(c, 304, seed=9)
    tenda_polar(c, 640, 346, 80, 66, "#d86a3a")
    pinguinhos(c, 60, 260, 340, 5, 0.75, seed=6)
    corda_roupa(c, 560, 700, 290, ("#d89a6a", "#9ac0e0"), caida=6)
    lanterna_papel(c, 330, 180, 9, "#ffd890", fio=70, forca=0.4)
    bandeira_polar(c, 420, 346, 64, "#3a8ad8")


def m_chao(c):
    chao_liso(c, "#b4cce6", "#7a9cc8", seed=9, amp=10, rim="#eaf4ff", ruido=0.22, linhas=("#6a8cb8", 70), pontos=("#f4faff", 200), y0=340)
    trilha_neve(c, 406, 40, 980, 22, "#8aaed6", seed=4)
    pegadas(c, 160, 360, 410, "#6a8cb8", 12, seed=3)
    for x, y, w in ((200, 424, 100), (860, 430, 110)):
        monte_neve(c, x, y, w, 12, "#c8dcf0", "#7a9cc8", seed=x)


def m_meio(c):
    L = c.L
    sol_fonte(c, 540, -40, "#fff0d0", 0.45)
    tenda_polar(c, 110, GY + 4, 150, 110, "#e8803a")
    caixa_suprimentos(c, 214, GY + 4, 30, 22, seed=5)
    buraco_gelo(c, 330, GY + 22, 60, 10, "#1a4a7a")
    peixe_gelo(c, 320, GY + 21, 16, "#7ab0d8")
    L.paint(line([(280, GY - 52), (300, GY + 18)], 2), (120, 90, 60), ld=(-1, 0), tones=2)  # vara de pescar
    L.fill(line([(280, GY - 52), (308, GY - 60), (322, GY + 14)], 1), (230, 230, 240))
    peixe_balde(c, 384, GY + 4, 22); peixe_balde(c, 410, GY + 6, 18, "#7a5a3a")
    fogueira(c, 740, GY + 2, 36, "#ffb060")
    caldeirao(c, 700, GY + 4, 14, "#3a3a44", "#c8803a", fogo=False)
    peixe_espeto(c, 712, GY, 40); peixe_espeto(c, 770, GY, 36)
    banco(c, 640, GY + 2, 70, "#7a5a3a"); banco(c, 850, GY + 2, 70, "#7a5a3a")
    caneca(c, 830, GY - 6, "#e8c050")
    barril(c, 960, GY + 2, 30, 40, "#7a5a3a")
    pinguinhos(c, 600, 632, GY + 8, 2, 1.0, seed=2)
    esqui_par(c, 920, GY + 4, 58, "#c04a3a")
    pinheiro_nevado(c, 40, GY - 2, 110, "#3a6a7a", seed=9)
    monte_neve(c, 520, GY + 10, 60, 10, "#d4e4f4", "#7a9cc8", seed=3)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_DIA = ("#4A90D0", "#EAF4FC")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_DIA, luz=("#FFF0C8", "#3A5A80"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFF0C8", tam=1.4, periodo=6),
                               emissor("FAISCA", 8, 540, 300, 580, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4)],
                    vivos=[vivo("NEVE", "FUNDO", 40, 40, a=160, b=200, cor="#FFFFFF", n=16, alfa=0.9, seed=3, periodo=6),
                           vivo("FEIXE", "FUNDO", 100, 50, a=70, b=290, cor="#FFF4D0", n=1, alfa=0.25, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=("#FFF4D8", "#3A5A80"),
                 emissores=[emissor("NUVEM", 6, 0, 280, 1024, 392, "#FFFFFF", "#DCEAF6", tam=1.0, periodo=14, alfa=0.3),
                            emissor("BRILHO", 40, 0, 120, 1024, 390, "#FFFFFF", tam=1.5, periodo=5)],
                 vivos=[vivo("NEVE", "MEIO", 0, 0, a=1024, b=392, cor="#FFFFFF", n=40, alfa=0.9, seed=4, periodo=7),
                        vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.7, seed=5, periodo=40),
                        vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=90, cor="#2A4A6A", n=3, alfa=1.0, seed=6)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_DIA, luz=("#FFC070", "#2A4A70"),
                emissores=[emissor("FAISCA", 12, 450, 290, 510, 345, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                           emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFF0C8", tam=1.3, periodo=6)],
                vivos=[vivo("COLUNA", "MEIO", 480, 335, a=80, b=12, cor="#E8E8F0", n=5, alfa=0.14, seed=5, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_DIA, luz=("#FFF0D0", "#3A5A80"),
                 emissores=[emissor("FAISCA", 12, 700, 290, 780, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("VENTO", 8, 0, 150, 1024, 340, "#FFFFFF", tam=1.0, periodo=8, alfa=0.4)],
                 vivos=[vivo("COLUNA", "MEIO", 740, 330, a=90, b=12, cor="#C8C8D0", n=5, alfa=0.2, seed=6, periodo=5),
                        vivo("NEVE", "MEIO", 0, 0, a=1024, b=392, cor="#FFFFFF", n=26, alfa=0.9, seed=7, periodo=7)]),
}


from props_final import aplicar_final
import props_final_temas
aplicar_final(AMBIENTES, "pinguim_classico")
