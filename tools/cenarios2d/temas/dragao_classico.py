"""Tema DRAGAO CLASSICO: floresta ancestral, arvores gigantes, musgo, raios de sol.  Trabalho = biblioteca dentro de arvore gigante;
Lazer = clareira com raios de sol e riacho; Casa = casa na arvore; Comer = mesa de tronco com frutas e fogueira."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, book_rows, rock
from mundo import YH
import props_dragoes_2 as D2

NOME = "Dragão Clássico"
PAL = dict(pedra="#5a5a4a", pedra_claro="#8a8a6a", piso="#4a6a30", madeira="#4a3322", metal="#8a8a6a", ouro="#d8b04a",
           luz="#ffe8a0", luz2="#a0ff80", tecido="#7a2a2a", neblina="#c8e8b0", folha="#3a7a3a", folha2="#5aa04a")
OURO = "#ffd890"


def _ceu_floresta(c, copas=True):
    ceus.degrade(c, [(0, "#6aa8c8"), (160, "#a8d0b8"), (300, "#d8e8b0"), (448, "#b8d090")])
    ceus.nuvens(c, [(120, 80, 70, 22, "#f4f8e8"), (330, 140, 90, 26, "#f4f8e8")], seed=3)
    ceus.silhueta(c, 300, 50, 36, "#5a8a5a", "#4a7a4a", haze=0.45, haze_cor="#d8eab8", seed=21)
    ceus.arvores_silh(c, 370, "#3a6a3a", n=18, h=(80, 160), larg=(26, 44), seed=3, topo="#4a8a44")
    ceus.arvores_silh(c, 420, "#2a5a2a", n=14, h=(120, 220), larg=(34, 56), seed=5, topo="#3a7a38")


def _frente_flor(c, seed=3):
    rng = np.random.default_rng(seed)
    folhagem_frente(c, rng)
    for x in (60, 1220):
        tronco_gigante(c, x, 460, 120, 460, seed=int(x))
    for x in (300, 700, 950):
        moita(c, x, 450, 70, 40, "#1e4a22", "#2a6a2e", seed=int(x))
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#fff0a0"), rng.uniform(0.12, 0.3))


def _tronco_interno(c):
    arq.parede_tabuas(c, 0, 345, "#4a3322", larg=18, seed=4)
    arq.teto_escuro(c, 80, 0.5)


# ------------------------------------------------------------------------------------------------ TRABALHO (biblioteca na arvore)
def t_longe(c):
    _ceu_floresta(c)


def t_fundo(c):
    L = c.L
    _tronco_interno(c)
    arq.janela(c, 330, 40, 220, 100, estilo="redonda", cor="#5a3c28", vidro="#c8e8a0")
    for x in (30, 220, 560, 700):
        book_rows(L, x, 50, x + 120 if x < 300 else x + 60, 330, 6 if x < 300 else 6, np.random.default_rng(x), shelf="#3a2616")
    for x in (140, 600):
        lanterna_papel(c, x, 120, 10, "#ffcf70", fio=120, forca=0.4)
    arq.rodape(c, 322, 345, "#3a2616")


def t_chao(c):
    chaos.tabuas(c, "#6a4a2c", seed=4, tile=300)
    D2.tapete_tema(c, kind="folha", cor="#2a5a2a", borda="#d8b04a", faixa="#5a8a3a", losango=("#d8b04a", "#2a4a22"), franjas="#c8b88a", brilho="#ffe8a0")


def t_meio(c):
    L = c.L
    ty = mesa(c, 300, GY, w=180, h=38, tampo="#5a3c28", perna="#3a2616")
    livro_aberto(c, 300, ty - 2, 44, luz="#ffe8a0", forca=0.4)
    pilha_livros(c, 240, ty + 2, 3, 24, seed=3)
    pergaminho(c, 360, ty - 2, 24)
    cadeira(c, 410, GY + 2, -1, "#5a3c28", 66)
    esfera_armilar(c, 560, GY, r=24, aneis="#d8b04a", nucleo="#a0ff80", haste="#8a6a30")
    orbe(c, 700, GY - 56, 12, "#a0ff80", pedestal="#6a5a3a", yb=GY)
    pilha_livros(c, 800, GY, 5, 30, seed=7)
    cogumelo(c, 880, GY, 26, "#c03a3a")
    cogumelo(c, 910, GY, 18, "#c0a03a")
    raiz(c, 960, GY + 6, 80, 30)
    candelabro(c, 100, GY, 70, ouro="#d8b04a")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_flor(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER (clareira)
def l_longe(c):
    _ceu_floresta(c)


def l_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 345, "#3a6a3a", n=16, h=(120, 220), larg=(40, 70), seed=11, topo="#4a8a44")
    for x, h in ((110, 190), (400, 220), (680, 180)):
        arvore(c, x, 346, h, "copa", "#4a3322", "#3a7a3a", "#5aa04a", seed=x)
    cachoeira(c, 560, 130, 346, 20, "#d8f4ff", True, "#6ab8d0")


def l_chao(c):
    chaos.terreno(c, "#5a8a3a", "#3a6a2a", "grama", seed=7, amp=16, rim="#a8d870")
    chaos.poca(c, 520, 420, 280, 18, cor="#4a98c0", brilho="#e8faff", seed=2)


def l_meio(c):
    L = c.L
    arvore(c, 90, GY + 4, 270, "copa", "#4a3322", "#3a7a3a", "#5aa04a", seed=3)
    arvore(c, 960, GY + 4, 250, "copa", "#4a3322", "#3a7a3a", "#5aa04a", seed=4)
    for x in (260, 360, 700, 800):
        moita(c, x, GY, 40, 24, "#2a6a2e", "#3a8a3a", flores="#ffd0e0" if x % 200 else "#fff0a0", seed=x)
    cogumelo(c, 440, GY, 22, "#c03a3a"); cogumelo(c, 468, GY, 16, "#e8c050")
    rock(L, 620, GY + 8, 30, 14, "#7a7a6a", 3)
    banco(c, 580, GY, 76, "#6a4a30")
    fogueira(c, 800, GY, 34, "#ffb050")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_flor(c, 6)


# ------------------------------------------------------------------------------------------------ CASA (casa na arvore)
def c_longe(c):
    _ceu_floresta(c)


def c_fundo(c):
    L = c.L
    _tronco_interno(c)
    arq.janela(c, 520, 50, 250, 100, estilo="arco", cor="#5a3c28", vidro="#b8e098")
    arq.janela(c, 110, 90, 240, 70, estilo="redonda", cor="#5a3c28", vidro="#b8e098")
    for x in (20, 250, 450, 720):
        arq.pilastra(c, x, 0, 345, 12, cor="#3a2616")
    lanterna_papel(c, 300, 110, 10, "#ffcf70", fio=110, forca=0.4)
    lanterna_papel(c, 420, 90, 10, "#ffcf70", fio=90, forca=0.4)
    arq.rodape(c, 322, 345, "#3a2616")


def c_chao(c):
    chaos.tabuas(c, "#6a4a2c", seed=6, tile=300)
    c.L.paint(ell(512, 398, 200, 30), hx("#6a8a3a"), ld=(0, -1), tones=4, grain=0.4, seed=4)


def c_meio(c):
    L = c.L
    cama(c, 200, GY + 4, 150, estrutura="#5a3c28", colcha="#3a7a4a", travesseiro="#f0e8d0", altura=38, dossel=False)
    lareira(c, 480, 345, w=160, h=140, cor_luz="#ff9040", pedra="#6a6a5a", tipo="BRASA")
    bau(c, 700, GY + 2, 40, 26, cor="#5a3c28", metal="#c89a3a")
    jarra(c, 780, GY - 30, 16, "#8a6a40")
    cogumelo(c, 850, GY, 24, "#c03a3a")
    moita(c, 920, GY, 40, 26, "#2a6a2e", "#3a8a3a", seed=3)
    barril(c, 80, GY + 2, 30, 40, "#5a3c28")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_flor(c, 7)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c):
    _ceu_floresta(c)


def m_fundo(c):
    L = c.L
    ceus.arvores_silh(c, 345, "#3a6a3a", n=14, h=(120, 220), larg=(40, 70), seed=12, topo="#4a8a44")
    for x, h in ((80, 200), (330, 230), (640, 190)):
        arvore(c, x, 346, h, "copa", "#4a3322", "#3a7a3a", "#5aa04a", seed=x + 1)
    for x in (200, 500):
        lanterna_papel(c, x, 60, 10, "#ffcf70", fio=60, forca=0.4)


def m_chao(c):
    chaos.terreno(c, "#5a8a3a", "#3a6a2a", "musgo", seed=9, amp=14, rim="#a8d870")
    chaos.pedras_caminho(c, 400, 200, 830, 64, "#8a8a6a", seed=3)


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 4, w=320, h=40, tampo="#6a4a30", perna="#3a2616")
    for x in (430, 490, 560, 620):
        prato(c, x, ty + 1, 18, "#c8803a", "#e8dcc0")
    for x in (400, 460, 600, 650):
        calice(c, x, ty + 1, "#c89a3a", "#a02a3a")
    for x in (450, 540, 590):
        fruta(c, x, ty + 3, 4, "#d03a3a", "#4a8a3a")
    assado(c, 520, ty + 1, 34)
    pao(c, 480, ty + 3, 12)
    banco(c, 400, GY + 2, 90, "#5a3c28"); banco(c, 640, GY + 2, 90, "#5a3c28")
    fogueira(c, 860, GY, 36, "#ffb050")
    arvore(c, 90, GY + 4, 230, "copa", "#4a3322", "#3a7a3a", "#5aa04a", seed=5)
    cogumelo(c, 280, GY, 24, "#c03a3a")
    barril(c, 780, GY + 2, 30, 40, "#5a3c28")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_flor(c, 8)


_DIA = ("#6AA8C8", "#D8E8B0")
# ------------------------------------------------------------------------------------------------ CAPRICHO (rodada 2)
_FU = dict(a="#d8b04a", b="#2a4a22", fundo="#2a1a10")
_VD = "#6ab04a"


def t_fundo_x(c):
    D2.friso(c, 296, 312, "folha", **_FU)
    D2.quadro(c, 154, 50, 46, 36, moldura="#6a4a2a", tela="#2a4a22", kind="montanha", cor="#cfe890")
    D2.prateleira(c, 154, 150, 56, madeira="#6a4a2a", itens=("vela", "frasco", "vaso"), seed=2)
    D2.quadro(c, 446, 42, 48, 38, moldura="#6a4a2a", tela="#1a3a22", kind="flor", cor="#ff9ac0")
    D2.mapa_parede(c, 498, 100, 54, 40, papel="#d8c89a", tinta="#4a6a2a")
    D2.prateleira(c, 440, 210, 110, madeira="#6a4a2a", itens=("vaso", "frasco", "caneca", "livros"), seed=4)
    D2.tapecaria(c, 636, 40, 46, 120, cor="#2a5a2a", trim="#d8b04a", kind="folha")
    D2.relogio_parede(c, 160, 230, 13, cor="#c89a3a")
    D2.manchar(c, 0, 345, "#0a1a08", 0.35, seed=3, lum_max=120)
    D2.pontos_luz(c, 26, 20, 330, "#ffe8a0", 0.25, seed=2)


def t_meio_x(c):
    D2.vaso_planta(c, 36, GY, 34, cor="#8a5a3a", folha="#3a7a2a", folha2="#6ab04a")
    D2.caneca(c, 190, GY - 36, "#c89a3a"); D2.item(c, "pena", 345, GY - 36); D2.papeis(c, 160, GY - 36, 2, seed=1)
    D2.cesta(c, 690, GY, 28, 18, conteudo=["#c03a2a", "#e0b040", "#7aa04a"])
    D2.caixote(c, 930, GY, 34, 24, cor="#6a4a2a"); D2.item(c, "livros", 930, GY - 24, 3)
    D2.vaso_planta(c, 980, GY, 30, cor="#8a5a3a", folha="#3a7a2a", folha2="#6ab04a", flor="#ff9ac0")
    D2.pedras_soltas(c, 800, GY + 6, 2, "#6a7a5a", 2); D2.capim(c, 760, GY + 4, 6, "#4a8a3a", 12, 3)


def t_chao_x(c):
    D2.desgaste_piso(c, cor="#0a1a08", k=0.3, seed=3, pedrinhas="#8a7a5a", n_pedras=10, rach="#1a2a12")


def t_frente_x(c):
    D2.moldura_frente(c, "folhas", seed=3, cor="#0e2a14", cor2="#1e4a22")


def l_fundo_x(c):
    D2.pontos_luz(c, 30, 60, 300, "#ffe8a0", 0.3, seed=3)
    c.L.glow(384, 60, 120, hx("#fff0b0"), 0.2, ry=80)
    for x in (60, 330, 600, 700):
        moita(c, x, 308, 56, 30, flores="#ff9ac0", seed=x)
    ceus.nuvens(c, [(140, 60, 60, 10, "#ffffff"), (520, 40, 70, 12, "#ffffff")], seed=3)


def l_meio_x(c):
    raiz(c, 230, GY, 80, 28, dir=1); raiz(c, 850, GY, 80, 28, dir=-1)
    for x in (200, 300, 760, 900):
        cogumelo(c, x, GY + 2, 18 + x % 9, cor="#c03a5a")
    D2.flores_chao(c, 130, GY + 4, ("#ff7aa0", "#ffe060", "#ffffff"), 7, seed=1); D2.flores_chao(c, 560, GY + 8, ("#ffe060", "#ffffff"), 6, seed=2)
    D2.flores_chao(c, 940, GY + 4, ("#ff7aa0", "#a08aff"), 6, seed=3)
    D2.capim(c, 330, GY + 6, 10, "#4a8a3a", 14, 2); D2.capim(c, 690, GY + 6, 10, "#4a8a3a", 14, 5)
    D2.pedras_soltas(c, 120, GY + 8, 3, "#7a8a6a", 4); D2.pedras_soltas(c, 990, GY + 8, 3, "#7a8a6a", 7)
    D2.item(c, "frasco", 410, GY + 6, 1, cor="#8aff6a")
    D2.cesta(c, 820, GY, 24, 16, conteudo=["#e0b040", "#c03a2a"])


def l_chao_x(c):
    rng = np.random.default_rng(4)
    for _ in range(40):
        x, y = rng.uniform(10, 1010), rng.uniform(YH + 12, 440)
        c.L.fill(line([(x, y), (x + rng.uniform(-2, 2), y - rng.uniform(4, 9))], 1), (60, 140, 50))
    for _ in range(18):
        x, y = rng.uniform(10, 1010), rng.uniform(YH + 14, 440)
        c.L.fill(ell(x, y, 1.6), [(255, 224, 96), (255, 255, 255), (255, 122, 160)][int(rng.integers(0, 3))])


def l_frente_x(c):
    D2.moldura_frente(c, "folhas", seed=4, cor="#0e2a14", cor2="#1e4a22")


def c_fundo_x(c):
    D2.friso(c, 296, 312, "folha", **_FU)
    D2.quadro(c, 196, 60, 46, 36, moldura="#6a4a2a", tela="#1a3a22", kind="flor", cor="#ff9ac0")
    D2.prateleira(c, 196, 150, 90, madeira="#6a4a2a", itens=("vaso", "livros", "caneca"), seed=3)
    D2.tapecaria(c, 436, 36, 44, 110, cor="#2a5a2a", trim="#d8b04a", kind="folha")
    D2.quadro(c, 640, 60, 50, 38, moldura="#6a4a2a", tela="#1a3a22", kind="montanha", cor="#cfe890")
    D2.prateleira(c, 640, 150, 56, madeira="#6a4a2a", itens=("vela", "frasco"), seed=5)
    D2.relogio_parede(c, 80, 50, 14, cor="#c89a3a")
    D2.manchar(c, 0, 345, "#0a1a08", 0.35, seed=5, lum_max=120)
    D2.pontos_luz(c, 26, 20, 330, "#ffe8a0", 0.25, seed=5)


def c_meio_x(c):
    D2.vaso_planta(c, 330, GY, 30, cor="#8a5a3a", folha="#3a7a2a", folha2="#6ab04a", flor="#ff9ac0")
    D2.cesta(c, 700, GY, 28, 18, conteudo=["#e0b040", "#c03a2a"])
    D2.item(c, "livros", 760, GY, 2); D2.item(c, "vela", 790, GY, 1)
    D2.saco(c, 960, GY, 24, 26, cor="#b8a070")
    D2.tapete_redondo(c, 170, GY + 20, 40, 7, cor="#2a5a2a", borda="#d8b04a")
    D2.caneca(c, 120, GY - 22, "#c89a3a")
    D2.pedras_soltas(c, 460, GY + 8, 2, "#8a7a5a", 3)


def c_chao_x(c):
    D2.desgaste_piso(c, cor="#0a1a08", k=0.3, seed=7, pedrinhas="#8a7a5a", n_pedras=8, rach="#1a2a12")


def c_frente_x(c):
    D2.moldura_frente(c, "folhas", seed=5, cor="#0e2a14", cor2="#1e4a22")


def m_fundo_x(c):
    D2.pontos_luz(c, 30, 60, 300, "#ffe8a0", 0.3, seed=8)
    for x in (80, 300, 560, 690):
        moita(c, x, 308, 54, 28, flores="#ffe060", seed=x)


def m_meio_x(c):
    D2.tapete_redondo(c, 520, GY + 16, 190, 12, cor="#a02a2a", borda="#f4f0e0")
    for x in range(360, 700, 40):
        D2.motivo(c, "losango", x, GY + 16, 4, "#f4f0e0", "#a02a2a")
    D2.cesta(c, 140, GY, 28, 18, conteudo=["#c03a2a", "#e0b040", "#7aa04a"])
    D2.flores_chao(c, 100, GY + 6, ("#ff7aa0", "#ffe060", "#ffffff"), 6, seed=4); D2.flores_chao(c, 900, GY + 6, ("#ff7aa0", "#a08aff"), 6, seed=5)
    for x in (200, 840):
        cogumelo(c, x, GY + 2, 22, cor="#c03a5a")
    D2.item(c, "frasco", 300, GY + 4, 2, cor="#ffb04a"); D2.item(c, "caneca", 740, GY + 4, 1, cor="#c89a3a")
    D2.capim(c, 440, GY + 8, 8, "#4a8a3a", 14, 4); D2.capim(c, 680, GY + 8, 8, "#4a8a3a", 14, 6)
    D2.saco(c, 990, GY, 22, 24, cor="#b8a070")
    D2.balde(c, 60, GY, 18, 16, cor="#8a6a3a", agua="#7fb8ff")


def m_chao_x(c):
    rng = np.random.default_rng(9)
    for _ in range(40):
        x, y = rng.uniform(10, 1010), rng.uniform(YH + 12, 440)
        c.L.fill(line([(x, y), (x + rng.uniform(-2, 2), y - rng.uniform(4, 9))], 1), (60, 140, 50))


def m_frente_x(c):
    D2.moldura_frente(c, "folhas", seed=6, cor="#0e2a14", cor2="#1e4a22")


t_fundo = D2.mais(t_fundo, t_fundo_x); t_meio = D2.mais(t_meio, t_meio_x, outline=True); t_chao = D2.mais(t_chao, t_chao_x); t_frente = D2.mais(t_frente, t_frente_x)
l_fundo = D2.mais(l_fundo, l_fundo_x); l_meio = D2.mais(l_meio, l_meio_x, outline=True); l_chao = D2.mais(l_chao, l_chao_x); l_frente = D2.mais(l_frente, l_frente_x)
c_fundo = D2.mais(c_fundo, c_fundo_x); c_meio = D2.mais(c_meio, c_meio_x, outline=True); c_chao = D2.mais(c_chao, c_chao_x); c_frente = D2.mais(c_frente, c_frente_x)
m_fundo = D2.mais(m_fundo, m_fundo_x); m_meio = D2.mais(m_meio, m_meio_x, outline=True); m_chao = D2.mais(m_chao, m_chao_x); m_frente = D2.mais(m_frente, m_frente_x)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#6AA8C8", "#6A4A2C"), luz=("#FFE8A0", "#14301A"),
                    emissores=[emissor("BRILHO", 30, 0, 60, 1024, 370, "#FFF0A0", tam=1.5, periodo=6),
                               emissor("FOLHA", 12, 0, 0, 1024, 100, "#6AA04A", "#A8D870", tam=2.0, periodo=10, frente=True)],
                    vivos=[vivo("FEIXE", "FUNDO", 330, 40, a=90, b=290, cor="#FFF0A0", n=1, alfa=0.35, seed=3),
                           vivo("COLUNA", "MEIO", 300, 330, a=50, b=10, cor="#FFE8B0", n=5, alfa=0.15, seed=5, periodo=5)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=("#FFE8A0", "#14301A"),
                 emissores=[emissor("FOLHA", 18, 0, 0, 1024, 200, "#6AA04A", "#A8D870", tam=2.0, periodo=10),
                            emissor("VAGALUME", 14, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True),
                            emissor("BRILHO", 40, 0, 60, 1024, 380, "#FFF0A0", tam=1.5, periodo=6)],
                 vivos=[vivo("FEIXE", "FUNDO", 200, 0, a=70, b=340, cor="#FFF0A0", n=1, alfa=0.3, seed=2),
                        vivo("FEIXE", "FUNDO", 460, 0, a=90, b=340, cor="#FFF0A0", n=1, alfa=0.28, seed=3),
                        vivo("FEIXE", "FUNDO", 640, 0, a=60, b=340, cor="#FFF0A0", n=1, alfa=0.25, seed=4),
                        vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A4A2A", n=4, alfa=1.0, seed=4),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#F4F8E8", n=3, alfa=0.7, seed=5, periodo=40)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#6AA8C8", "#6A4A2C"), luz=("#FFE8A0", "#14301A"),
                emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFF0A0", tam=1.4, periodo=6),
                           emissor("FAISCA", 12, 420, 270, 540, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4)],
                vivos=[vivo("FEIXE", "FUNDO", 570, 50, a=60, b=290, cor="#FFF0A0", n=1, alfa=0.3, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_DIA, luz=("#FFE8A0", "#14301A"),
                 emissores=[emissor("FAISCA", 14, 860, 280, 940, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("FOLHA", 14, 0, 0, 1024, 200, "#6AA04A", "#A8D870", tam=2.0, periodo=10),
                            emissor("VAGALUME", 12, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("FEIXE", "FUNDO", 300, 0, a=80, b=340, cor="#FFF0A0", n=1, alfa=0.28, seed=2),
                        vivo("COLUNA", "MEIO", 900, 340, a=90, b=12, cor="#9A9A8A", n=6, alfa=0.2, seed=6, periodo=5)]),
}


# EXTRA_VIVOS (capricho): garante 3+ elementos vivos por ambiente
for _k, _a in AMBIENTES.items():
    _n = len(_a.vivos)
    if _n < 3:
        _a.vivos.append(vivo("SOBE", "MEIO", 0, 150, a=1024, b=230, cor="#FFE0A0", cor2="#FFFFFF", n=14, alfa=0.55, seed=31, periodo=9, plus=True))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("PASSAROS", "LONGE", 0, 90, a=3.0, b=110, cor="#303040", n=3, alfa=1.0, seed=41))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("FEIXE", "FUNDO", 380, 0, a=60, b=330, cor="#FFE0A0", n=1, alfa=0.2, seed=51))
