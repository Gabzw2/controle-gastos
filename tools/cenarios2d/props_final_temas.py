"""Reforcos finais por tema/ambiente (registrados em props_final._R; aplicados por aplicar_final no fim de cada tema)."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import GY, hexa, emissor, vivo
from props_base import *
from props_cao_coruja import *
from props_cao_coruja_2 import *
from props_dragoes_2 import (caixote, saco, ferramenta, balde, pocao, vela_mesa, papeis, vaso_planta, moedas_soltas, capim, flores_chao,
                             tocha_chao, pedras_soltas, friso, escudo_armas, tapecaria, caneca as caneca2, cesta as cesta2)
from props_dragoes import cachoeira_moedas, lingotes, cofre_porta, montanha_ouro
import props_dragoes_2 as D2
import props_cenas_gato_uni as GU
import props_cenas_patos as PA
import props_cenas_ping_slime as PS
from props_final import *

# ================================================================================================ coruja_neve / casa
def _neve_casa_fundo(c):
    L = c.L
    L.shade_add(rect(0, 0, 767, 345), hx("#1a3a6a"), 0.42)
    for j, yy in enumerate(range(14, 345, 34)):
        L.fill(rect(0, yy, 767, yy), hx("#3a5a8a"), 150)
        for xx in range(0 if j % 2 else 30, 768, 60):
            L.fill(rect(xx, yy, xx, yy + 34), hx("#3a5a8a"), 120)
    D2.tapecaria(c, 372, 50, 64, 104, "#2a5a8a", "#e8c060", "estrela")
    D2.mapa_parede(c, 470, 230, 60, 44, "#d8c89a", "#6a4a2a")
    raquetes_neve(c, 40, 120)
    peixes_secos(c, 160, 300, 36, 6, seed=3)
    ervas_secas(c, 680, 84, 4, seed=2)
    prateleira_potes(c, 40, 262, 96, seed=4)
    prateleira_potes(c, 640, 232, 92, seed=7, cores=("#2a5a8a", "#e8c060", "#c8503a", "#e8e0d0"))
    arpao_rack(c, 380, 340, 120)
    estante_madeira(c, 690, 244, 64, 92, seed=3)
    lanterna_oleo(c, 190, 96, "#ffc070", 0.4, 100, 40)
    lanterna_oleo(c, 420, 190, "#ffd890", 0.35, 90, 60)
    lanterna_oleo(c, 740, 170, "#ffb060", 0.35, 90, 80)
    janela_gelo(c, 80, 190, 56, 46) if False else None
    for yy in (60, 100):
        L.fill(rect(0, yy, 767, yy), hx("#7a98bc"), 90)


def _neve_casa_chao(c):
    pele_chao(c, 770, 410, 78, 13, "#f2eee6", "#c4baa8", seed=5)
    pele_chao(c, 90, 428, 54, 10, "#b89a70", "#7a5a38", seed=6, cabeca=False)


def _neve_casa_meio(c):
    caixote(c, 40, GY + 4, 34, 24, "#6a4a2a")
    saco(c, 82, GY + 4, 24, 28, "#b8a070")
    bule_cha(c, 330, GY - 10, 8, "#c8d8e8")
    banqueta(c, 340, GY + 6, 22, "#8a6a42", "#3a2a18")
    pocao(c, 350, GY + 4, "#58ffb0", 12)
    vela_mesa(c, 784, GY - 24)
    balde(c, 620, GY + 8, 16, 14, "#7a5a3a", "#9ad8ff")
    ferramenta(c, 1000, GY + 6, "martelo")
    c.ilumina(330, GY - 16, 70, "#FFB060", 0.2, "PULSO", prof=30, tremor=0.4)


reg("coruja_neve", "casa", fundo=_neve_casa_fundo, chao=_neve_casa_chao, meio=_neve_casa_meio,
    vivos=[vivo("SOBE", "FUNDO", 420, 150, a=240, b=170, cor="#FFD890", n=10, alfa=0.7, seed=11, periodo=9, plus=True)])


def pedras_caminho_n(c):
    import chaos
    chaos.pedras_caminho(c, 420, 40, 984, 56, "#6a7288", seed=7)


def flores_chao_f(c, x, y):
    D2.flores_chao(c, x, y, ("#ff7aa0", "#ffe060", "#ffffff"))


# ================================================================================================ cachorro_chef / lazer (horta ensolarada)
def _chef_l_fundo(c):
    L = c.L
    balao_ar(c, 600, 74, 30, ("#e8503a", "#f4ecd8", "#e8b83a", "#3a8ad8"))
    balao_ar(c, 90, 52, 18, ("#58b858", "#f4ecd8", "#d83a8a", "#f4ecd8"))
    bando(c, 300, 70, 7, 1.2, "#2a3a2a", seed=2); bando(c, 470, 44, 5, 0.9, "#2a3a2a", seed=5)
    moinho(c, 262, 306, 84, "#f0e4c8", "#8a3a2a", "#f4ecd8")
    for px, py, cc in ((380, 40, ("#e84a4a", "#f0d040")), (700, 96, ("#4a9ae8", "#f4ecd8"))):
        pipa(c, px, py, 11, cc[0], cc[1], 32)
    cordao_luzes(c, 10, 758, 104, 26, 12, "#ffe8a0", forca=0.26, raio=50, luz_cada=3)
    c.ilumina(560, 20, 260, "#FFF0C0", 0.35, "PULSO", prof=60, tremor=0.05, solar=True)


def _chef_l_chao(c):
    tufos(c, 380, 446, 90, "#3a6a2a", ("#ff6a4a", "#ffe85a", "#ffffff", "#c08aff"), seed=11, h=(5, 12))
    for x in range(120, 900, 120):
        flores_chao_f(c, x + (x % 37), 436 + (x % 7))


def _chef_l_meio(c):
    churrasqueira(c, 290, GY + 4, 44, 36)
    carrinho_mao(c, 790, GY + 6, 48, "#c8503a", "#6a4a2a")
    colmeia(c, 935, GY + 6, 38)
    caixote_frutas(c, 1005, GY + 6, 34, 22, "#d8503a", folha="#3a8a3a")
    fruteira_mesa(c, 400, GY - 22, 0) if False else None
    D2.flores_chao(c, 215, GY + 12, ("#ff7aa0", "#ffe060", "#ffffff"))
    D2.flores_chao(c, 720, GY + 14, ("#c08aff", "#ffe060", "#ffffff"))
    D2.vaso_planta(c, 60, GY + 6, 28, "#c8703a", "#3a9a4a", "#6ab04a", flor="#ff7aa0")
    tocha_chao(c, 250, GY + 4, 44, "#ffb060", "#4a3828", 0.3)


reg("cachorro_chef", "lazer", fundo=_chef_l_fundo, chao=_chef_l_chao, meio=_chef_l_meio,
    vivos=[vivo("PASSAROS", "LONGE", 0, 30, a=6, b=110, cor="#2A3A2A", n=5, alfa=0.8, seed=4),
           vivo("FEIXE", "FUNDO", 520, 20, a=90, b=300, cor="#FFF0C0", alfa=0.25, seed=2),
           vivo("SOBE", "MEIO", 270, 270, a=40, b=50, cor="#EEEEEE", n=6, alfa=0.45, seed=3, periodo=5)],
    emissores=[emissor("FOLHA", 8, 0, 60, 1024, 330, "#6AB04A", "#E8C040", tam=1.1, periodo=9)])


# ================================================================================================ cachorro_caramelo / comer (padaria)
def _car_m_fundo(c):
    L = c.L
    fachada_tijolo(c, 150, 304, 767, 350, "#a8503a", "#e8d8c0", seed=3)
    L.fill(rect(150, 302, 767, 304), hx("#6a3a22"))
    for x in (150, 428, 650):                      # pilastras
        L.paint(rect(x, 36, x + 20, 350), hx("#e8dcc8"), ld=(-0.5, -0.8), tones=4, grain=0.2)
        L.fill(rect(x - 3, 36, x + 23, 42), hx("#c8b898")); L.fill(rect(x - 3, 344, x + 23, 350), hx("#c8b898"))
    vaso_janela(c, 204, 416, 300, seed=2); vaso_janela(c, 544, 636, 300, seed=4)
    hera(c, 166, 50, 300, seed=1); hera(c, 660, 60, 300, seed=2, cor="#3a8a3a")
    placa_loja(c, 700, 176, 56, 32, "#c8503a", "pao")
    placa_loja(c, 232, 40, 44, 26, "#3a7a5a", "xicara") if False else None
    cartaz(c, 668, 215, 30, 44, "#f4ecd8", "texto", "#d83a3a")
    cordao_luzes(c, 150, 700, 40, 14, 12, "#ffe0a0", forca=0.3, raio=56, luz_cada=3)
    for x in (140, 436, 652):
        L.paint(rect(x + 4, 120, x + 16, 128), hx("#3a2a1c"), ld=(0, -1), tones=2)
        L.fill(ell(x + 10, 132, 5, 4), hx("#ffe8a0")); L.glow(x + 10, 132, 20, hx("#ffe8a0"), 0.5)
        c.ilumina(x + 10, 132, 90, "#FFD890", 0.3, "PULSO", prof=40, tremor=0.15)
    # xicaras de cafe e bolo na vitrine
    for x, y in ((230, 270), (300, 270), (360, 272)):
        bolo_prato(c, x, y, 30)


def _car_m_chao(c):
    tapete_novo(c, 376, 422, 280, 560, "xadrez", "#a84a3a", "#f4ecd8", "#6a2a1a", "#f4ecd8", passo=18, seed=6, taper=4)  # capacho listrado da entrada


def _car_m_meio(c):
    bicicleta(c, 990, GY + 4, 66, "#3a8ad8", True)
    sacos_graos(c, 120, GY + 6, 2, 26, 30, "#f0e8d8", "#c8b890")
    D2.vaso_planta(c, 560, GY + 8, 22, "#a05a3a", "#3a8a3a", "#6ab04a", flor="#ff7aa0")
    cesta2(c, 330, GY + 8, 26, 16, "#a07a3a")
    pao(c, 330, GY - 4, 12); pao(c, 338, GY - 2, 10, "#d8a050")
    c.ilumina(995, GY - 40, 70, "#FFD890", 0.18, "PULSO", prof=30)


reg("cachorro_caramelo", "comer", fundo=_car_m_fundo, chao=_car_m_chao, meio=_car_m_meio,
    vivos=[vivo("COLUNA", "FUNDO", 330, 240, a=40, b=14, cor="#FFFFFF", n=3, alfa=0.35, seed=2, periodo=5),
           vivo("SOBE", "MEIO", 300, 290, a=380, b=80, cor="#FFE8A0", n=8, alfa=0.6, seed=7, periodo=8, plus=True)])


# ================================================================================================ cachorro_caramelo / lazer (parque)
def _car_l_fundo(c):
    roda_gigante(c, 245, 350, 56, "#e8c050", ("#d84a4a", "#4a8ad8", "#58c878", "#e8a030"))
    balao_ar(c, 560, 70, 26, ("#e8503a", "#f4ecd8", "#e8b83a", "#3a8ad8"))
    bando(c, 330, 60, 7, 1.1, "#2a3a2a", seed=3)
    cordao_luzes(c, 250, 640, 160, 20, 10, "#ffe8a0", forca=0.28, raio=50, luz_cada=3)
    c.ilumina(245, 292, 120, "#FFD060", 0.3, "PULSO", prof=60, tremor=0.2)


def _car_l_meio(c):
    for i, x in enumerate((500, 524, 548)):
        cone(c, x, GY + 14 + (i % 2), 20, "#f07a2a")
    barra_salto(c, 1000, GY + 4, 70, 40, ("#d83a3a", "#f4ecd8"))
    mesa_piquenique(c, 150, GY + 10, 120, 28, ("#d84a4a", "#f4ecd8"))
    caixote_frutas(c, 400, GY + 10, 34, 20, "#e8a030", folha="#3a8a3a")
    girassol(c, 20, GY + 6, 70) if False else None
    D2.flores_chao(c, 660, GY + 14, ("#ff7aa0", "#ffe060", "#ffffff"))
    D2.capim(c, 440, GY + 14, 8, "#4a8a3a", 12)
    tocha_bambu(c, 780, GY + 4, 50, "#ffcf70", 0.25, 60) if False else None


reg("cachorro_caramelo", "lazer", fundo=_car_l_fundo, meio=_car_l_meio,
    vivos=[vivo("PASSAROS", "LONGE", 0, 40, a=6, b=110, cor="#2A3A2A", n=5, alfa=0.8, seed=5),
           vivo("FEIXE", "FUNDO", 430, 10, a=90, b=300, cor="#FFF0C0", alfa=0.22, seed=3)],
    emissores=[emissor("FOLHA", 8, 0, 80, 1024, 330, "#6AB04A", "#E8C040", tam=1.1, periodo=9)])


# ================================================================================================ slime_moedas / comer (cafe do tesouro)
def _moe_m_fundo(c):
    L = c.L
    cachoeira_moedas(c, 730, 50, 335, 34)
    D2.tapecaria(c, 258, 58, 36, 110, "#2a5a3a", "#f0c040", "estrela") if False else None
    estandarte(c, 268, 54, 30, 96, "#2a5a3a", "#f0c040", "estrela")
    estandarte(c, 486, 54, 30, 96, "#2a5a3a", "#f0c040", "estrela")
    L.fill(rect(0, 322, 767, 326), hx("#3a2a14"), 120)
    prateleira_potes(c, 30, 250, 100, seed=2, cores=("#f0c040", "#c07a3a", "#58a868", "#e8e0e0"))
    prateleira_potes(c, 600, 250, 100, seed=5, cores=("#f0c040", "#c07a3a", "#58a868", "#e8e0e0"))
    cordao_luzes(c, 60, 700, 22, 14, 10, "#ffe090", forca=0.26, raio=56, luz_cada=3)
    c.ilumina(730, 200, 150, "#FFD060", 0.4, "PULSO", prof=60, tremor=0.3, glow=0.3)


def _moe_m_chao(c):
    pilha_ouro(c, 40, 426, 70, 26, seed=2) if False else None
    tapete_novo(c, 350, 394, 120, 330, "moeda", "#2a5a3a", "#f0c040", "#10281e", "#f0c040", passo=32, seed=4, taper=6, franja="#e8d890")


def _moe_m_meio(c):
    pilha_ouro(c, 30, GY + 6, 56, 34, seed=3)
    pilha_ouro(c, 250, GY + 6, 40, 26, seed=5)
    coluna_moedas(c, 300, GY + 6, 9, 9, seed=2); coluna_moedas(c, 316, GY + 6, 6, 8, seed=3)
    coluna_moedas(c, 600, GY + 6, 8, 8, seed=4)
    saco_moedas(c, 410, GY + 6, 30); saco_moedas(c, 432, GY + 6, 24, "#6a5030")
    saco_moedas(c, 960, GY + 6, 34)
    pilha_ouro(c, 650, GY + 6, 52, 30, seed=8)
    balanca(c, 560, GY + 2, 40)
    lingotes(c, 1000, GY + 6, 4, 24)
    c.ilumina(30, GY - 10, 70, "#FFD060", 0.22, "PULSO", prof=30, tremor=0.3)
    c.ilumina(650, GY - 10, 70, "#FFD060", 0.22, "PULSO", prof=30, tremor=0.3)


reg("slime_moedas", "comer", fundo=_moe_m_fundo, chao=_moe_m_chao, meio=_moe_m_meio,
    vivos=[vivo("CRISTAL", "FUNDO", 690, 60, a=80, b=260, cor="#FFE080", n=14, alfa=0.9, seed=6),
           vivo("SOBE", "MEIO", 20, 280, a=120, b=70, cor="#FFD060", n=8, alfa=0.7, seed=9, periodo=7, plus=True)])


# ================================================================================================ slime_classico / comer (piquenique no jardim)
def _sc_m_fundo(c):
    L = c.L
    PS.casa_cogumelo(c, 560, 346, 84, "#ff7aa8", "#fff0f0", "#8a5a3a") if hasattr(PS, "casa_cogumelo") else GU.casa_cogumelo(c, 560, 346, 84, "#ff7aa8", "#fff0f0", "#8a5a3a")
    GU.pergola(c, 230, 346, 150, 120, "#7a5a3a", "#3a8a4a", "#f08ab8") if hasattr(GU, "pergola") else pergola(c, 230, 346, 150, 120, "#7a5a3a", "#3a8a4a", "#f08ab8")
    cordao_luzes(c, 20, 748, 66, 26, 12, "#fff0a0", forca=0.26, raio=60, luz_cada=3)
    for x, col in ((40, "#ff7aa8"), (330, "#ffe45a"), (700, "#c08aff")):
        GU.flor_alta(c, x, 346, 62, col)
    c.ilumina(100, 20, 240, "#FFF4C0", 0.35, "PULSO", prof=60, tremor=0.05, solar=True)


def _sc_m_meio(c):
    GU.balanco(c, 985, 150, GY + 6, 28, "#e8a8d0", "#c8a878")
    GU.tulipa_gigante(c, 300, GY + 6, 70, "#ff7aa8", "#3a9a4a")
    GU.cogumelo_luz(c, 420, GY + 6, 30, "#a05aff", "#d8a0ff", True)
    GU.cesta(c, 640, GY + 8, 26, 18, "#b08848")
    D2.flores_chao(c, 560, GY + 14, ("#ff7aa0", "#ffe060", "#ffffff"))
    GU.novelo(c, 480, GY + 12, 8, "#ff6a8a")
    D2.capim(c, 20, GY + 12, 9, "#4a8a3a", 14)


reg("slime_classico", "comer", fundo=_sc_m_fundo, meio=_sc_m_meio,
    vivos=[vivo("SOBE", "MEIO", 380, 260, a=300, b=120, cor="#FFF0A0", n=10, alfa=0.7, seed=12, periodo=9, plus=True)],
    emissores=[emissor("VAGALUME", 8, 0, 200, 1024, 380, "#FFF0A0", tam=1.1, periodo=8),
               emissor("FOLHA", 6, 0, 60, 1024, 320, "#6AC058", "#FFD0E0", tam=1.0, periodo=10)])


# ================================================================================================ slime_classico / casa (tapete estourado)
def _sc_c_fundo(c):
    cordao_luzes(c, 0, 768, 176, 16, 11, "#fff0b0", forca=0.24, raio=50, luz_cada=3)
    GU.cogumelo_luz(c, 20, 345, 30, "#d8ffb0", "#d8ffb0", True) if False else None


def _sc_c_chao(c):
    tapete_oval(c, 512, 410, 200, 20, ("#6a8a4a", "#e0d4b0", "#9a5a3a", "#4a6a3a", "#e0d4b0"), seed=3, rim="#3a2410")


def _sc_c_meio(c):
    GU.cogumelo_luz(c, 300, GY + 6, 26, "#a05aff", "#d8a0ff", True)
    D2.pocao(c, 540, GY + 6, "#7fe8ff", 12)
    D2.flores_chao(c, 880, GY + 14, ("#ff7aa0", "#ffe060", "#ffffff"))


reg("slime_classico", "casa", fundo=_sc_c_fundo, chao=_sc_c_chao, meio=_sc_c_meio)


# ================================================================================================ pato_chapeu_palha / lazer (ilha selvagem)
def _cp_l_fundo(c):
    L = c.L
    balao_ar(c, 610, 62, 0.001) if False else None
    bando(c, 200, 70, 7, 1.2, "#1a3a2a", seed=2); bando(c, 560, 50, 5, 1.0, "#1a3a2a", seed=7)
    cordao_luzes(c, 40, 360, 262, 20, 7, "#ffd890", forca=0.3, raio=56, luz_cada=3)
    cordao_luzes(c, 440, 740, 262, 20, 7, "#ffd890", forca=0.3, raio=56, luz_cada=3)
    for x in (30, 250, 560, 740):
        rede_frutas(c, x, 250, 3) if False else None
    barraca_praia(c, 150, 304, 120, 90, "#d8503a", "#f4ecd8") if False else None


def _cp_l_chao(c):
    for x, y in ((120, 432), (300, 438), (470, 442), (640, 436), (820, 440), (960, 430)):
        concha(c, x, y, 5, "#f0c8d0", "#d8a0b0")
    for x, y in ((200, 440), (560, 446), (900, 444)):
        estrela_mar(c, x, y, 7)
    for x in range(60, 1000, 70):
        c.L.fill(line([(x, 428 + (x % 13)), (x + 14, 428 + (x % 13))], 1), hx("#c8b070"), 120)


def _cp_l_meio(c):
    canoa(c, 420, GY + 12, 100)
    barraca_praia(c, 840, GY + 4, 120, 96, "#2a8a9a", "#f4ecd8")
    tocha_bambu(c, 250, GY + 6, 60); tocha_bambu(c, 700, GY + 6, 60); tocha_bambu(c, 36, GY + 6, 56)
    coco_cacho(c, 560, GY + 10); coco_cacho(c, 600, GY + 12, 2)
    barril(c, 990, GY + 6, 24, 32, "#6a4a2c")
    caixote(c, 330, GY + 8, 30, 22, "#a88a48") if False else D2.caixote(c, 330, GY + 8, 30, 22, "#a88a48")
    GU.ancora(c, 25, GY + 10, 46, "#4a4a54")
    GU.garrafa_navio(c, 700, GY + 12, "#3a8a6a") if False else None
    rede_frutas(c, 470, GY - 20, 3)


reg("pato_chapeu_palha", "lazer", fundo=_cp_l_fundo, chao=_cp_l_chao, meio=_cp_l_meio,
    vivos=[vivo("PASSAROS", "LONGE", 0, 40, a=6, b=100, cor="#1A3A2A", n=5, alfa=0.8, seed=3),
           vivo("SOBE", "MEIO", 280, 270, a=420, b=100, cor="#FFE8A0", n=10, alfa=0.7, seed=5, periodo=8, plus=True)],
    emissores=[emissor("FOLHA", 8, 0, 60, 1024, 330, "#58C060", "#E8E040", tam=1.1, periodo=9)])


# ================================================================================================ pinguim_classico / trabalho (tapete listrado branco)
def _pc_t_chao(c):
    tapete_novo(c, 346, 436, 280, 744, "trama", "#24365a", "#3a5688", "#141e38", "#b89a50", passo=24, seed=4, taper=12, franja="#b89a50")


def _pc_t_meio(c):
    GU.lampiao(c, 120, GY - 70, "#ffd890", 0.32, 40) if False else None
    c.ilumina(180, GY - 50, 90, "#FFD890", 0.25, "PULSO", prof=30, tremor=0.3)


reg("pinguim_classico", "trabalho", chao=_pc_t_chao,
    vivos=[vivo("SOBE", "MEIO", 520, 270, a=140, b=90, cor="#FFD890", n=8, alfa=0.7, seed=4, periodo=7, plus=True)])


# ================================================================================================ cachorro_dalmata / trabalho (pregao)
def _dal_t_fundo(c):
    L = c.L
    for i, x in enumerate((120, 330, 540, 700)):
        relogio(c, x, 56, 11, "#e8e0c8", "#2a2a3a")
    faixa_ticker(c, 0, 768, 66, 10, "#0a1020", seed=3) if False else None
    neon(c, 600, 40, 110, 34, "#4aff9a", "#0a1420", "rect", 0.45) if False else None
    for x, col in ((40, "#4A8AFF"), (240, "#4AFF9A"), (470, "#FFD05A"), (700, "#FF7A7A")):
        c.ilumina(x, 70, 120, col, 0.25, "PULSO", prof=50, tremor=0.5, glow=0.25)


def _dal_t_chao(c):
    tapete_novo(c, 352, 424, 100, 924, "persa", "#16284a", "#d8b050", "#f4f0e8", "#d8b050", passo=34, seed=3, taper=14, franja="#d8b050")


def _dal_t_meio(c):
    lampada_pendente(c, 110, 40, 200, "#ffe8b0", "#2a7a4a", 100, 0.32)
    lampada_pendente(c, 930, 40, 200, "#ffe8b0", "#2a7a4a", 100, 0.32)
    lampada_pendente(c, 520, 40, 170, "#ffe8b0", "#2a7a4a", 100, 0.3)
    D2.vaso_planta(c, 360, GY + 6, 26, "#2a3652", "#3a9a4a", "#6ab04a")
    D2.papeis(c, 560, GY + 12, 4, "#e8dcb8", seed=3)
    D2.papeis(c, 670, GY + 12, 3, "#e8dcb8", seed=5)
    c.ilumina(200, GY - 70, 110, "#4AFF9A", 0.2, "PULSO", prof=30, tremor=0.5)
    c.ilumina(840, GY - 70, 110, "#58D8FF", 0.2, "PULSO", prof=30, tremor=0.5)


reg("cachorro_dalmata", "trabalho", fundo=_dal_t_fundo, chao=_dal_t_chao, meio=_dal_t_meio,
    vivos=[vivo("CRISTAL", "FUNDO", 90, 80, a=600, b=90, cor="#7AFFC0", n=12, alfa=0.8, seed=8),
           vivo("SOBE", "MEIO", 300, 260, a=400, b=100, cor="#FFD890", n=8, alfa=0.6, seed=2, periodo=8, plus=True)])


# ================================================================================================ cachorro_dalmata / lazer (campo de golfe)
def _dal_l_fundo(c):
    L = c.L
    balao_ar(c, 590, 84, 24, ("#e8503a", "#f4ecd8", "#e8b83a", "#3a8ad8"))
    bando(c, 300, 60, 6, 1.1, "#2a3a2a", seed=4)
    cordao_luzes(c, 30, 220, 300, 12, 5, "#ffe8a0", forca=0.3, raio=50, luz_cada=2)
    ponte_arco(c, 430, 610, 350, 14, "#c8c0a8", True, "#7a6a50") if False else None
    for x in (300, 600):
        c.ilumina(x, 280, 80, "#FFE8A0", 0.2, "PULSO", prof=40, tremor=0.1)


def _dal_l_chao(c):
    for i in range(10):                                   # faixas de corte do gramado
        c.L.shade_add(rect(0, 352 + i * 10, 1023, 352 + i * 10 + 5), hx("#ffffff"), 0.05)
    tapete_oval(c, 360, 404, 26, 5, ("#e8e0c0", "#6ab86a"), seed=1, rim="#2a5a2a") if False else None


def _dal_l_meio(c):
    poste(c, 250, GY, 124, "#2a3a2a", "#ffe8a0", 0.45, 18, 80)
    poste(c, 800, GY, 124, "#2a3a2a", "#ffe8a0", 0.45, 18, 80)
    D2.balde(c, 560, GY + 12, 16, 12, "#4a8ad8", "#ffffff")
    for dx in (-8, 0, 8):
        c.L.fill(ell(560 + dx, GY + 1, 3), hx("#ffffff"))
    cerca(c, 700, 790, GY + 2, 22, "#f4ecd8", 10)
    D2.flores_chao(c, 470, GY + 14, ("#ffffff", "#ffe060", "#ff9ab0"))
    D2.vaso_planta(c, 1000, GY + 6, 26, "#8a5a3a", "#3a9a4a", "#6ab04a", flor="#ff7aa0")
    c.ilumina(560, GY - 4, 60, "#FFFFFF", 0.12, "PULSO", prof=20)


reg("cachorro_dalmata", "lazer", fundo=_dal_l_fundo, chao=_dal_l_chao, meio=_dal_l_meio,
    vivos=[vivo("PASSAROS", "LONGE", 0, 40, a=6, b=110, cor="#2A3A2A", n=4, alfa=0.8, seed=6),
           vivo("FEIXE", "FUNDO", 460, 10, a=90, b=300, cor="#FFF0C0", alfa=0.22, seed=3)],
    emissores=[emissor("FOLHA", 8, 0, 80, 1024, 330, "#6AB04A", "#E8C040", tam=1.1, periodo=9)])


# ================================================================================================ coruja_noturna / lazer (floresta do luar)
def _cn_l_fundo(c):
    L = c.L
    cabana(c, 180, 350, 130, 96, "#3a2a22", "#1a1830", "#ffcf70", "#2a1a14", True)
    cordao_luzes(c, 20, 330, 228, 26, 8, "#a8ffe0", forca=0.26, raio=50, luz_cada=3, glow=0.45)
    cordao_luzes(c, 440, 750, 214, 22, 8, "#c8a0ff", forca=0.26, raio=50, luz_cada=3, glow=0.45)
    cogumelos_grupo(c, 330, 350, 4, 26, "#3a8aa8", "#8affd8", seed=3)
    cogumelos_grupo(c, 640, 350, 3, 22, "#8a4aa8", "#d8a0ff", seed=4)
    poco_luz(c, 520, 350, 22, "#4a4a5a", "#8affd8")
    c.ilumina(180, 300, 100, "#FFCF70", 0.3, "PULSO", prof=40, tremor=0.2)


def _cn_l_chao(c):
    pedras_c = (60, 130, 200, 270, 340)
    pedras_caminho_n(c)
    tufos(c, 350, 446, 120, "#1a4a3a", ("#8affd8", "#d8a0ff", "#ffffff"), seed=6, h=(4, 10))


def _cn_l_meio(c):
    GU.poco_pedra(c, 840, GY + 6, 26, "#4a4a58", "#2a1a24") if False else None
    GU.lampiao(c, 110, GY - 90, "#a8ffe0", 0.4, 60)
    GU.lampiao(c, 920, GY - 90, "#c8a0ff", 0.4, 60)
    for x in (140, 900):
        c.L.fill(rect(x - 2, GY - 76, x + 2, GY + 6), hx("#3a2a22"))
    GU.corvo_prop(c, 905, GY - 80, 1.0, -1)
    cogumelos_grupo(c, 260, GY + 8, 3, 22, "#2a6a8a", "#8affd8", seed=5)
    cogumelos_grupo(c, 700, GY + 8, 4, 26, "#8a4aa8", "#d8a0ff", seed=6)
    ninho(c, 780, GY + 8, 56, 20)
    GU.arranhador(c, 40, GY + 6, 80) if False else None
    D2.pedras_soltas(c, 600, GY + 12, 4, "#5a6278", seed=2)
    D2.capim(c, 360, GY + 12, 9, "#2a6a4a", 14)
    c.ilumina(260, GY - 10, 70, "#8AFFD8", 0.25, "PULSO", prof=30, tremor=0.5)
    c.ilumina(700, GY - 10, 70, "#D8A0FF", 0.25, "PULSO", prof=30, tremor=0.5)


reg("coruja_noturna", "lazer", fundo=_cn_l_fundo, chao=_cn_l_chao, meio=_cn_l_meio,
    vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=6, b=80, cor="#05080F", n=4, alfa=0.9, seed=2),
           vivo("SOBE", "MEIO", 100, 200, a=800, b=190, cor="#A8FFE0", n=14, alfa=0.8, seed=14, periodo=10, plus=True)],
    emissores=[emissor("VAGALUME", 8, 0, 200, 1024, 380, "#C8FFB0", tam=1.1, periodo=8)])


# ================================================================================================ unicornio_sombrio / comer (banquete sombrio)
def _us_m_fundo(c):
    L = c.L
    import ceus
    ceus.torres(c, [(40, 36, 150, "ponta"), (110, 30, 120, "plana"), (610, 34, 140, "ponta"), (680, 40, 170, "ameia")], 300, "#201438", None, janelas="#ffcf70")
    cordao_luzes(c, 0, 768, 150, 30, 12, "#d0a0ff", forca=0.26, raio=56, luz_cada=3, glow=0.45)
    lapide_cruz(c, 60, 352, 34); lapide_cruz(c, 720, 352, 30)
    c.ilumina(100, 210, 120, "#FFCF70", 0.25, "PULSO", prof=60, tremor=0.2)
    c.ilumina(650, 210, 120, "#FFCF70", 0.25, "PULSO", prof=60, tremor=0.2)


def _us_m_chao(c):
    tapete_novo(c, 360, 424, 220, 560, "persa", "#2a1438", "#8a5ad8", "#10081a", "#8a5ad8", passo=30, seed=7, taper=12, franja="#8a5ad8")


def _us_m_meio(c):
    ty = mesa(c, 250, GY + 4, w=190, h=40, tampo="#3a2a44", perna="#1a1020", toalha="#4a1a5a")
    candelabro(c, 200, ty, 40, 3, "#c8a85a", 0.4)
    candelabro(c, 300, ty, 40, 3, "#c8a85a", 0.4)
    calice(c, 250, ty, "#c8a85a", "#6a1a4a")
    prato(c, 225, ty + 1, 14, "#8a2a4a", "#d8d0e0"); prato(c, 275, ty + 1, 14, "#8a2a4a", "#d8d0e0")
    abobora(c, 330, ty + 1, 7)
    cadeira(c, 150, GY + 4, 1, "#2a1a38", 56); cadeira(c, 350, GY + 4, -1, "#2a1a38", 56)
    caldeirao(c, 760, GY + 4, 26, "#2a2a34", "#a060ff", True, 0.5)
    gato_preto(c, 840, GY + 6, 1.2)
    abobora(c, 920, GY + 6, 11); abobora(c, 950, GY + 6, 8)
    lapide_cruz(c, 1000, GY + 6, 34)
    cogumelos_grupo(c, 640, GY + 8, 3, 20, "#6a3aa8", "#d8a0ff", seed=2)


reg("unicornio_sombrio", "comer", fundo=_us_m_fundo, chao=_us_m_chao, meio=_us_m_meio,
    vivos=[vivo("SOBE", "MEIO", 180, 250, a=700, b=120, cor="#C8A0FF", n=12, alfa=0.8, seed=21, periodo=9, plus=True)],
    emissores=[emissor("VAGALUME", 8, 0, 200, 1024, 380, "#D0A0FF", tam=1.1, periodo=8)])


# ================================================================================================ cachorro_astronauta / lazer (Marte)
def _as_l_fundo(c):
    L = c.L
    domo_vidro(c, 520, 330, 170, 100, "#aee8ff", "#c8d0dc", 50)
    modulo(c, 170, 330, 110, 66, "#dde2ea", "#58d8ff", True)
    modulo(c, 300, 332, 80, 52, "#cfd6e0", "#ffcf70", True)
    L.fill(rect(215, 322, 262, 326), hx("#8a94a6"))
    antena_parab(c, 620, 332, 56, "#e8e8f0", 20, -0.6)
    painel_solar(c, 700, 334, 60, 30, "#2a4a9a", "#8a8a96")
    terra_astro(c, 380, 70, 20, seed=2)
    c.ilumina(170, 300, 110, "#58D8FF", 0.3, "PULSO", prof=60, tremor=0.2)
    c.ilumina(300, 306, 90, "#FFCF70", 0.28, "PULSO", prof=60, tremor=0.2)
    c.ilumina(520, 300, 130, "#AEE8FF", 0.25, "PULSO", prof=60, tremor=0.2)
    L.fill(ell(620, 300, 2.4), hx("#ff4a4a")); c.luz(620, 300, 60, hx("#ff4a4a"), 0.3, "PULSO")


def _as_l_chao(c):
    for x, y, r in ((200, 424, 36), (620, 436, 30), (880, 422, 26)):
        cratera_chao(c, x, y, r, r * 0.22, "#6a2a1a", "#a8503a")
    for x in range(80, 1000, 90):
        c.L.fill(line([(x, 440 + (x % 9)), (x + 40, 440 + (x % 9))], 1), hx("#4a1a10"), 120)


def _as_l_meio(c):
    bandeira(c, 120, GY + 6, 70, 36, "#e8e8f0", "#d83a3a", "#aab0bc")
    painel_solar(c, 760, GY + 6, 60, 30, "#2a4a9a", "#8a8a96")
    antena_parab(c, 40, GY + 6, 50, "#e8e8f0", 18, -0.6)
    D2.caixote(c, 980, GY + 6, 30, 22, "#c8d0dc")
    D2.pedras_soltas(c, 470, GY + 12, 4, "#8a4a3a", seed=3)
    D2.pedras_soltas(c, 690, GY + 12, 3, "#8a4a3a", seed=5)
    c.L.fill(rect(300, GY - 18, 303, GY + 6), hx("#c8d0dc")); c.L.fill(ell(301, GY - 20, 3), hx("#ff4a4a"))
    c.ilumina(301, GY - 20, 60, "#FF4A4A", 0.25, "PULSO", prof=20, tremor=0.5)


reg("cachorro_astronauta", "lazer", fundo=_as_l_fundo, chao=_as_l_chao, meio=_as_l_meio,
    vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=160, cor="#FFE8D0", n=14, alfa=0.8, seed=3),
           vivo("SOBE", "MEIO", 80, 300, a=900, b=70, cor="#E8A070", n=10, alfa=0.5, seed=6, periodo=10)],
    emissores=[emissor("VENTO", 10, 0, 250, 1024, 400, "#C8704A", tam=1.3, periodo=7, frente=True)])


# ================================================================================================ cachorro_policial / comer (lanchonete)
def _po_m_fundo(c):
    L = c.L
    for x in (60, 330, 600):
        lampada_pendente(c, x, 0, 78, "#ffe8b0", "#d83a6a", 110, 0.3)
    neon_aberto_ok = None
    neon(c, 190, 60, 90, 30, "#58f0ff", "#1a1420", "xicara" if False else "rosquinha", 0.45)
    quadro(c, 480, 170, 40, 30, "#c8a85a", "paisagem", ("#78b8e8", "#4a8a4a"))
    quadro(c, 540, 170, 36, 30, "#c8a85a", "paisagem", ("#e8b878", "#8a4a4a"))
    quadro(c, 600, 170, 32, 30, "#c8a85a", "paisagem", ("#a8d8a8", "#4a6a8a"))
    GU.prateleira(c, 40, 226, 160, "xicaras", "#5a3a22", 2) if False else None
    prateleira(c, 40, 222, 110, "#6a4a30", "potes", seed=3)
    relogio(c, 330, 30, 11, "#e8e0c8", "#3a2a22") if False else None
    cartaz(c, 690, 90, 40, 56, "#f4ecd8", "texto", "#d83a6a")
    for x in range(0, 768, 64):                               # faixa de azulejo rosa/branco
        L.fill(rect(x, 300, x + 32, 316), hx("#ff9ac8"), 190)
        L.fill(rect(x + 32, 316, x + 64, 332), hx("#ff9ac8"), 190)
    c.ilumina(190, 74, 100, "#58F0FF", 0.3, "PULSO", prof=40, tremor=0.4, glow=0.3)


def _po_m_meio(c):
    D2.vaso_planta(c, 35, GY + 6, 30, "#d83a6a", "#3a9a4a", "#6ab04a")
    cafeteira(c, 700, GY - 70, 22, 28)
    for dx in (0, 22, 44):
        rosquinha(c, 740 + dx, GY - 76, 6)
    D2.papeis(c, 440, GY + 12, 3, "#f4ecd8", seed=2)
    maquina_cafe(c, 20, GY + 6, 44, 52) if False else None
    D2.caneca(c, 420, GY - 20, "#e8e0d0") if False else None
    c.ilumina(750, GY - 70, 90, "#FF9AC8", 0.25, "PULSO", prof=30, tremor=0.3)


reg("cachorro_policial", "comer", fundo=_po_m_fundo, meio=_po_m_meio,
    vivos=[vivo("SOBE", "MEIO", 140, 250, a=700, b=110, cor="#FF9AC8", n=8, alfa=0.7, seed=31, periodo=9, plus=True)])


# ================================================================================================ coruja_feiticeira / lazer (patio da lua)
def _cf_l_fundo(c):
    L = c.L
    import ceus
    ceus.torres(c, [(20, 40, 140, "ponta"), (90, 34, 110, "cupula"), (620, 40, 150, "ponta"), (690, 36, 120, "ameia")], 320, "#1c1034", None, janelas="#ffcf70")
    cordao_luzes(c, 0, 768, 190, 28, 12, "#d8a0ff", forca=0.28, raio=56, luz_cada=3, glow=0.45)
    poco_luz(c, 330, 352, 24, "#3a2e50", "#a0ffd8")
    c.ilumina(60, 250, 110, "#FFCF70", 0.25, "PULSO", prof=50, tremor=0.2)
    c.ilumina(650, 250, 110, "#FFCF70", 0.25, "PULSO", prof=50, tremor=0.2)


def _cf_l_meio(c):
    GU.velas_flutuantes(c, [(190, GY - 90), (240, GY - 120), (300, GY - 80), (700, GY - 100), (760, GY - 70), (820, GY - 120)], "#ffd890", 0.22)
    GU.livros_voando(c, [(150, GY - 150), (880, GY - 140)])
    abobora(c, 80, GY + 6, 11); abobora(c, 110, GY + 6, 8)
    gato_preto(c, 940, GY + 6, 1.1, "#a0ff60")
    caldeirao(c, 760, GY + 6, 26, "#2a2a34", "#7ad040", True, 0.5)
    GU.chapeu_mago(c, 640, GY + 10, "#4a1a7a", "#e8c050")
    GU.bola_cristal(c, 300, GY + 10, 11, "#c8a0ff")
    cogumelos_grupo(c, 420, GY + 8, 3, 20, "#6a3aa8", "#d8a0ff", seed=4)
    lapide_cruz(c, 1000, GY + 6, 32)
    D2.pocao(c, 520, GY + 8, "#a0ffd8", 12)


reg("coruja_feiticeira", "lazer", fundo=_cf_l_fundo, meio=_cf_l_meio,
    vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=6, b=80, cor="#05050F", n=4, alfa=0.9, seed=4),
           vivo("SOBE", "MEIO", 120, 180, a=800, b=190, cor="#D8A0FF", n=14, alfa=0.8, seed=41, periodo=10, plus=True)],
    emissores=[emissor("VAGALUME", 8, 0, 200, 1024, 380, "#D0A0FF", tam=1.1, periodo=8)])


# ================================================================================================ cachorro_javali / casa (toca)
def _jv_c_fundo(c):
    prateleira_potes(c, 30, 200, 100, seed=3, cores=("#8a5a3a", "#c8b070", "#6a7a4a", "#a8503a"))
    prateleira_potes(c, 380, 150, 90, seed=5, cores=("#8a5a3a", "#c8b070", "#6a7a4a"))
    ervas_secas(c, 560, 70, 5, seed=3)
    peixes_secos(c, 230, 330, 60, 5, "#a8704a", seed=2)
    arpao_rack(c, 700, 345, 120)
    lanterna_oleo(c, 300, 130, "#ffb060", 0.4, 100, 50)
    lanterna_oleo(c, 520, 200, "#ffb060", 0.35, 100, 70)
    D2.escudo_armas(c, 460, 80, "#5a3a22", "#9aa4b4", "#c8a050", "losango") if False else None


def _jv_c_chao(c):
    pele_chao(c, 700, 420, 74, 13, "#6a4a38", "#2a1a10", seed=3)


def _jv_c_meio(c):
    D2.caixote(c, 40, GY + 6, 34, 24, "#6a4a2a")
    D2.saco(c, 84, GY + 6, 24, 28, "#a89060")
    tocha_chao(c, 330, GY + 6, 50, "#ff9a3a", "#4a3828", 0.4)
    D2.pedras_soltas(c, 600, GY + 12, 3, "#5a5048", seed=4)
    D2.ferramenta(c, 760, GY + 8, "martelo")
    D2.balde(c, 820, GY + 8, 16, 14, "#6a4a2a", None)


reg("cachorro_javali", "casa", fundo=_jv_c_fundo, chao=_jv_c_chao, meio=_jv_c_meio,
    vivos=[vivo("SOBE", "MEIO", 300, 250, a=400, b=120, cor="#FFB060", n=8, alfa=0.7, seed=51, periodo=8, plus=True)])


# ================================================================================================ unicornio_dourado / comer (faltava FonteLuz)
def _ud_m_fundo(c):
    for x, y in ((150, 160), (400, 90), (650, 160)):
        c.ilumina(x, y, 140, "#FFD860", 0.3, "PULSO", prof=60, tremor=0.2, glow=0.15)


reg("unicornio_dourado", "comer", fundo=_ud_m_fundo)
