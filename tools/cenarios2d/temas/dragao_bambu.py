"""Tema DRAGAO BAMBU: bambuzal e vila japonesa.  Trabalho = casa de estudo com shoji; Lazer = bambuzal com riacho e lagoa de carpas;
Casa = quarto de tatame com parede de bambu; Comer = varanda de casa de cha com mesa baixa."""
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

NOME = "Dragão Bambu"
PAL = dict(pedra="#7a8a6a", pedra_claro="#aab890", piso="#8aa050", madeira="#8a6a3a", metal="#a8a070", ouro="#d8b858",
           luz="#fff0b0", luz2="#a8ff90", tecido="#3a6a3a", neblina="#d0e8c0", folha="#4a9a3a")
BAM = "#6a9a3a"


def _ceu(c):
    ceus.degrade(c, [(0, "#8ac0c8"), (170, "#c8e0c0"), (300, "#e8ecc0"), (448, "#b8d8a0")])
    ceus.nuvens(c, [(100, 70, 80, 20, "#fffff0"), (360, 120, 100, 24, "#fffff0")], seed=3)
    ceus.silhueta(c, 290, 56, 34, "#7aa890", "#6a9880", haze=0.5, haze_cor="#e0f0d0", seed=41)
    ceus.silhueta(c, 340, 40, 28, "#5a8a6a", "#4a7a5a", haze=0.3, haze_cor="#d0e8c0", seed=42)
    ceus.arvores_silh(c, 400, "#3a7a4a", n=22, h=(100, 190), larg=(8, 14), tipo="pinheiro", seed=4, topo="#5aa060")


def _bambuzal_fundo(c, seed=3, n=26):
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = rng.uniform(0, 768)
        bambu(c, x, 346, rng.uniform(220, 345), "#4a8a3a" if k % 2 else "#5a9a42", 7, True, seed=int(x))


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (50, 200, 1080, 1230):
        bambu(c, x, 470, rng.uniform(420, 520), "#1e4a22", 18, True, seed=int(x))
    for x in (330, 640, 960):
        moita(c, x, 452, 70, 40, "#1a4a22", "#2a6a30", seed=int(x))
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#e0ffb0"), rng.uniform(0.12, 0.28))


def _casa_fundo(c, seed=4):
    arq.parede_bambu(c, 0, 345, BAM, "#2a3a22", seed=seed)
    for x0 in (60, 330, 600):
        arq.parede_shoji(c, x0, 70, x0 + 150, 318, "#5a3c22", "#e8e0c0", 28, None)
    for x in (30, 300, 570, 740):
        arq.pilastra(c, x, 0, 345, 14, cor="#6a4a28")
    arq.rodape(c, 322, 345, "#4a3418")
    arq.viga_teto(c, h=16, cor="#4a3418", passo=128, larg=10)


# ------------------------------------------------------------------------------------------------ TRABALHO
def t_longe(c): _ceu(c)


def t_fundo(c):
    _casa_fundo(c, 4)
    for x in (200, 470):
        lanterna_papel(c, x, 60, 10, "#ffcf70", fio=60, forca=0.4)


def t_chao(c):
    chaos.tabuas(c, "#a88a50", seed=4, tile=300)
    D2.tapete_tema(c, kind="bambu", cor="#3a6a3a", borda="#d8b858", faixa="#6a9a4a", losango=("#d8b858", "#2a4a2a"), franjas="#e8d890", brilho="#fff0b0")


def t_meio(c):
    ty = mesa(c, 290, GY, w=180, h=28, tampo="#7a5a30", perna="#4a3418")
    livro_aberto(c, 290, ty - 2, 44, luz="#fff0b0", forca=0.4)
    pergaminho(c, 350, ty - 2, 26)
    pilha_livros(c, 230, ty + 2, 3, 24, seed=3)
    book_rows(c.L, 560, 250, 660, 372, 4, np.random.default_rng(3), shelf="#5a3c22")
    jarra(c, 740, GY - 30, 18, "#6a9a7a")
    bambu(c, 820, GY, 110, BAM, 7, True, seed=2); bambu(c, 850, GY, 90, BAM, 6, True, seed=3)
    lanterna_pedra(c, 950, GY, 50, "#9aa88a", "#ffd890", 0.4)
    lanterna_pedra(c, 100, GY, 50, "#9aa88a", "#ffd890", 0.4)
    pix.outline(c.L, 0.3)


def t_frente(c): _frente(c, 3)


# ------------------------------------------------------------------------------------------------ LAZER (bambuzal + lagoa)
def l_longe(c): _ceu(c)


def l_fundo(c):
    _bambuzal_fundo(c, 5, 30)
    cachoeira(c, 560, 120, 346, 18, "#d8f4ff", True, "#6ab8d0")


def l_chao(c):
    chaos.terreno(c, "#6a9a3a", "#4a7a2a", "musgo", seed=7, amp=14, rim="#b8e070")
    chaos.poca(c, 640, 416, 220, 20, cor="#4a98a8", brilho="#e8faff", seed=3)
    chaos.pedras_caminho(c, 400, 30, 500, 60, "#aab890", seed=3)


def l_meio(c):
    for x in (90, 960):
        bambu(c, x, GY + 4, 300, BAM, 10, True, seed=int(x))
    ponte_arco(c, 500, 780, GY + 6, 22, "#8a5a30", True, "#7a5a30")
    carpa_koi(c, 600, 408, "#ff7a3a", 1); carpa_koi(c, 680, 418, "#f4f0e0", -1); carpa_koi(c, 720, 410, "#ff9a3a", 1)
    lanterna_pedra(c, 300, GY, 52, "#9aa88a", "#ffd890", 0.45)
    banco(c, 400, GY, 76, "#8a6a3a")
    moita(c, 200, GY, 44, 26, "#3a7a3a", "#5aa04a", seed=2)
    cogumelo(c, 860, GY, 20, "#c0603a")
    pix.outline(c.L, 0.3)


def l_frente(c): _frente(c, 4)


# ------------------------------------------------------------------------------------------------ CASA (tatame)
def c_longe(c): _ceu(c)


def c_fundo(c):
    arq.parede_bambu(c, 0, 345, BAM, "#2a3a22", seed=6)
    arq.janela(c, 500, 60, 280, 150, estilo="redonda", cor="#6a4a28", vidro="#d8f0c0")
    arq.parede_shoji(c, 90, 70, 330, 318, "#5a3c22", "#e8e0c0", 28, None)
    for x in (30, 380, 740):
        arq.pilastra(c, x, 0, 345, 14, cor="#6a4a28")
    arq.rodape(c, 322, 345, "#4a3418")
    arq.viga_teto(c, h=16, cor="#4a3418", passo=128, larg=10)
    lanterna_papel(c, 420, 70, 10, "#ffcf70", fio=70, forca=0.4)


def c_chao(c):
    chaos.tabuas(c, "#a88a50", seed=6, tile=300)
    c.L.paint(rect(180, 372, 850, 436), hx("#98a860"), ld=(0, -1), tones=3, grain=0.3, seed=3)
    c.L.fill(rect(180, 372, 850, 374), hx("#3a5a2a")); c.L.fill(rect(180, 434, 850, 436), hx("#3a5a2a"))


def c_meio(c):
    cama(c, 240, GY + 4, 150, estrutura="#7a5a30", colcha="#4a8a5a", travesseiro="#f0f0d8", altura=26, dossel=False)
    mesa(c, 560, GY, w=110, h=26, tampo="#7a5a30", perna="#4a3418")
    jarra(c, 560, GY - 26, 18, "#6a9a7a")
    bambu(c, 760, GY, 120, BAM, 8, True, seed=5); bambu(c, 800, GY, 90, BAM, 6, True, seed=6)
    bau(c, 880, GY + 2, 42, 26, cor="#7a5a30", metal="#d8b858")
    lanterna_pedra(c, 970, GY, 50, "#9aa88a", "#ffd890", 0.4)
    pix.outline(c.L, 0.3)


def c_frente(c): _frente(c, 5)


# ------------------------------------------------------------------------------------------------ COMER (varanda de cha)
def m_longe(c): _ceu(c)


def m_fundo(c):
    _bambuzal_fundo(c, 8, 20)
    c.L.paint(rect(0, 0, 768, 20), hx("#4a3418"), ld=(0, -1), tones=3)
    for x in (30, 270, 510, 740):
        c.L.paint(rect(x - 7, 0, x + 7, 345), hx("#6a4a28"), ld=(-0.8, 0), tones=4, grain=0.3, seed=x)
    arq.rodape(c, 322, 345, "#4a3418")
    for x in (150, 400, 630):
        lanterna_papel(c, x, 50, 11, "#ffcf70", fio=50, forca=0.45)


def m_chao(c):
    chaos.tabuas(c, "#a88a50", seed=7, tile=300)
    D2.tapete_tema(c, kind="bambu", y0=346, y1=420, x0=210, x1=830, cor="#3a6a3a", borda="#d8b858", faixa="#6a9a4a", losango=("#d8b858", "#2a4a2a"), brilho="#fff0b0")


def m_meio(c):
    ty = mesa(c, 520, GY + 4, w=320, h=26, tampo="#7a5a30", perna="#4a3418", toalha="#3a6a3a")
    for x in (430, 490, 560, 620):
        tigela(c, x, ty + 1, 16, "#f0e8e0", "#e8c870")
    for x in (400, 460, 600, 650):
        jarra(c, x, ty + 2, 12, "#6a9a7a")
    pao(c, 520, ty + 3, 12); assado(c, 480, ty + 1, 26, "#a85a2a", False)
    lanterna_pedra(c, 330, GY, 50, "#9aa88a", "#ffd890", 0.4); lanterna_pedra(c, 720, GY, 50, "#9aa88a", "#ffd890", 0.4)
    bambu(c, 90, GY, 160, BAM, 8, True, seed=7)
    barril(c, 880, GY + 2, 30, 40, "#7a5a30")
    moita(c, 960, GY, 44, 26, "#3a7a3a", "#5aa04a", seed=3)
    pix.outline(c.L, 0.3)


def m_frente(c): _frente(c, 6)


_DIA = ("#8AC0C8", "#E8ECC0")
def _folha(): return emissor("FOLHA", 14, 0, 0, 1024, 220, "#5AA04A", "#B8E070", tam=2.0, periodo=10, frente=True)
# ------------------------------------------------------------------------------------------------ CAPRICHO (rodada 2)
_FU = dict(a="#d8b858", b="#2a4a2a", fundo="#2a3a1e")
_BV = "#6a9a4a"


def t_fundo_x(c):
    D2.friso(c, 300, 316, "bambu", **_FU)
    D2.tapecaria(c, 226, 70, 50, 160, cor="#e8dcb0", trim="#6a4a2a", kind="bambu")
    D2.tapecaria(c, 496, 60, 56, 150, cor="#e8dcb0", trim="#6a4a2a", kind="folha")
    D2.prateleira(c, 492, 240, 72, madeira="#5a3c28", itens=("vaso", "caneca", "livros"), seed=3)
    D2.quadro(c, 740, 30, 26, 60, moldura="#5a3c28", tela="#e8dcb0", kind="montanha", cor="#2a4a2a")
    D2.relogio_parede(c, 16, 30, 11, cor="#c89a3a")
    D2.manchar(c, 0, 345, "#0e2a0e", 0.25, seed=3, lum_max=150)
    D2.pontos_luz(c, 26, 20, 330, "#fff0b0", 0.25, seed=3)


def t_meio_x(c):
    D2.vaso_planta(c, 36, GY, 30, cor="#6a5a3a", folha="#3a7a2a", folha2="#6ab04a")
    D2.item(c, "pena", 350, GY - 22); D2.caneca(c, 190, GY - 22, "#e8e0d0"); D2.papeis(c, 160, GY - 22, 2, seed=1)
    D2.item(c, "vaso", 440, GY, 1, cor="#3a7a5a")
    D2.caixote(c, 900, GY, 32, 22, cor="#6a4a2a"); D2.saco(c, 936, GY, 22, 22, cor="#e8dcb0")
    D2.cesta(c, 990, GY, 24, 16, conteudo=["#6ab04a", "#e8dcb0"])
    D2.pedras_soltas(c, 760, GY + 8, 3, "#9aa890", 2)
    D2.balde(c, 700, GY, 18, 16, cor="#8a6a3a", agua="#7fb8ff")


def t_chao_x(c):
    D2.desgaste_piso(c, cor="#0e2a0e", k=0.25, seed=3, pedrinhas="#9aa890", n_pedras=8, rach="#2a4a2a")


def t_frente_x(c):
    D2.moldura_frente(c, "bambu", seed=3, cor="#102a14", cor2="#2a5a2a")


def l_fundo_x(c):
    D2.pontos_luz(c, 28, 60, 300, "#fff0b0", 0.3, seed=3)
    for x in (80, 350, 620):
        moita(c, x, 308, 50, 26, flores="#ff9ac0", seed=x)
    ceus.nuvens(c, [(180, 60, 60, 10, "#ffffff"), (560, 44, 70, 12, "#ffffff")], seed=3)


def l_meio_x(c):
    D2.flores_chao(c, 130, GY + 6, ("#ff9ac0", "#ffffff"), 7, seed=1); D2.flores_chao(c, 880, GY + 6, ("#ff9ac0", "#ffe060"), 6, seed=2)
    for x in (230, 790):
        cogumelo(c, x, GY + 2, 18, cor="#c03a5a")
    D2.capim(c, 330, GY + 6, 10, "#4a8a3a", 14, 2); D2.capim(c, 700, GY + 6, 10, "#4a8a3a", 14, 5)
    D2.pedras_soltas(c, 120, GY + 8, 3, "#9aa890", 4); D2.pedras_soltas(c, 960, GY + 8, 3, "#9aa890", 7)
    lanterna_pedra(c, 240, GY, 40, cor="#c8c0b0", luz_cor="#ffcf80", forca=0.35)
    D2.item(c, "vaso", 600, GY + 4, 2, cor="#3a7a5a"); D2.cesta(c, 840, GY, 24, 16, conteudo=["#6ab04a", "#e8dcb0"])
    D2.ferramenta(c, 920, GY, "pa", cabo="#8a6a3a")


def l_chao_x(c):
    rng = np.random.default_rng(4)
    for _ in range(40):
        x, y = rng.uniform(10, 1010), rng.uniform(YH + 12, 440)
        c.L.fill(line([(x, y), (x + rng.uniform(-2, 2), y - rng.uniform(4, 9))], 1), (60, 140, 50))
    for _ in range(26):
        x, y = rng.uniform(10, 1010), rng.uniform(YH + 14, 440)
        c.L.fill(ell(x, y, 2, 1), (255, 200, 216))


def l_frente_x(c):
    D2.moldura_frente(c, "bambu", seed=4, cor="#102a14", cor2="#2a5a2a")


def c_fundo_x(c):
    D2.friso(c, 300, 316, "bambu", **_FU)
    D2.tapecaria(c, 338, 70, 38, 140, cor="#e8dcb0", trim="#6a4a2a", kind="bambu")
    D2.quadro(c, 398, 70, 54, 44, moldura="#5a3c28", tela="#e8dcb0", kind="montanha", cor="#2a4a2a")
    D2.prateleira(c, 396, 160, 80, madeira="#5a3c28", itens=("vaso", "caneca", "vela"), seed=4)
    D2.tapecaria(c, 690, 60, 44, 150, cor="#e8dcb0", trim="#6a4a2a", kind="folha")
    D2.quadro(c, 20, 60, 44, 56, moldura="#5a3c28", tela="#e8dcb0", kind="onda", cor="#2a4a6a")
    D2.manchar(c, 0, 345, "#0e2a0e", 0.25, seed=5, lum_max=150)
    D2.pontos_luz(c, 26, 20, 330, "#fff0b0", 0.25, seed=5)


def c_meio_x(c):
    D2.vaso_planta(c, 330, GY, 28, cor="#6a5a3a", folha="#3a7a2a", folha2="#6ab04a", flor="#ff9ac0")
    D2.item(c, "vela", 700, GY, 1); D2.caneca(c, 730, GY, "#e8e0d0")
    D2.tapete_redondo(c, 110, GY + 22, 44, 7, cor="#2a4a2a", borda="#d8b858")
    D2.saco(c, 960, GY, 24, 26, cor="#e8dcb0"); D2.cesta(c, 990, GY, 22, 14, conteudo=["#6ab04a"])
    D2.pedras_soltas(c, 880, GY + 8, 2, "#9aa890", 3); D2.item(c, "livros", 440, GY, 2)


def c_chao_x(c):
    D2.desgaste_piso(c, cor="#0e2a0e", k=0.25, seed=7, pedrinhas="#9aa890", n_pedras=6, rach="#2a4a2a")


def c_frente_x(c):
    D2.moldura_frente(c, "bambu", seed=5, cor="#102a14", cor2="#2a5a2a")


def m_fundo_x(c):
    for x in (110, 300, 480, 650):
        lanterna_papel(c, x, 80 + (x % 3) * 12, 11, "#ffcf70", fio=80 + (x % 3) * 12)
    D2.pontos_luz(c, 28, 20, 330, "#fff0b0", 0.25, seed=8)
    for x in (60, 360, 620):
        moita(c, x, 308, 48, 24, flores="#ffe060", seed=x)


def m_meio_x(c):
    D2.vaso_planta(c, 90, GY, 30, cor="#6a5a3a", folha="#3a7a2a", folha2="#6ab04a", flor="#ff9ac0")
    D2.cesta(c, 860, GY, 26, 16, conteudo=["#e8dcb0", "#6ab04a", "#e0b050"])
    D2.item(c, "vaso", 905, GY, 2, cor="#3a7a5a"); D2.saco(c, 950, GY, 22, 24, cor="#e8dcb0")
    D2.item(c, "caneca", 300, GY + 2, 1, cor="#e8e0d0"); D2.item(c, "vela", 740, GY + 2, 2)
    D2.pedras_soltas(c, 220, GY + 8, 2, "#9aa890", 4)
    D2.balde(c, 990, GY, 18, 16, cor="#8a6a3a", agua="#7fb8ff")
    D2.flores_chao(c, 160, GY + 8, ("#ff9ac0", "#ffffff"), 4, seed=3)


def m_chao_x(c):
    D2.desgaste_piso(c, cor="#0e2a0e", k=0.25, seed=9, pedrinhas="#9aa890", n_pedras=8, rach="#2a4a2a")


def m_frente_x(c):
    D2.moldura_frente(c, "bambu", seed=6, cor="#102a14", cor2="#2a5a2a")


t_fundo = D2.mais(t_fundo, t_fundo_x); t_meio = D2.mais(t_meio, t_meio_x, outline=True); t_chao = D2.mais(t_chao, t_chao_x); t_frente = D2.mais(t_frente, t_frente_x)
l_fundo = D2.mais(l_fundo, l_fundo_x); l_meio = D2.mais(l_meio, l_meio_x, outline=True); l_chao = D2.mais(l_chao, l_chao_x); l_frente = D2.mais(l_frente, l_frente_x)
c_fundo = D2.mais(c_fundo, c_fundo_x); c_meio = D2.mais(c_meio, c_meio_x, outline=True); c_chao = D2.mais(c_chao, c_chao_x); c_frente = D2.mais(c_frente, c_frente_x)
m_fundo = D2.mais(m_fundo, m_fundo_x); m_meio = D2.mais(m_meio, m_meio_x, outline=True); m_chao = D2.mais(m_chao, m_chao_x); m_frente = D2.mais(m_frente, m_frente_x)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_DIA, luz=("#FFF0B0", "#1A3A1E"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFF0A0", tam=1.4, periodo=6), _folha()],
                    vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=80, cor="#FFFFF0", n=3, alfa=0.7, seed=5, periodo=40)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=("#FFF0B0", "#1A3A1E"),
                 emissores=[emissor("BRILHO", 36, 0, 60, 1024, 380, "#FFF0A0", tam=1.4, periodo=6), _folha(),
                            emissor("VAGALUME", 12, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("FEIXE", "FUNDO", 200, 0, a=70, b=340, cor="#FFF8C0", n=1, alfa=0.28, seed=2),
                        vivo("FEIXE", "FUNDO", 520, 0, a=80, b=340, cor="#FFF8C0", n=1, alfa=0.25, seed=3),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFF0", n=3, alfa=0.7, seed=2, periodo=35),
                        vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#2A4A3A", n=4, alfa=1.0, seed=4)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_DIA, luz=("#FFF0B0", "#1A3A1E"),
                emissores=[emissor("BRILHO", 24, 0, 60, 1024, 370, "#FFF0A0", tam=1.4, periodo=6), _folha()],
                vivos=[vivo("FEIXE", "FUNDO", 540, 60, a=50, b=280, cor="#FFF8C0", n=1, alfa=0.25, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_DIA, luz=("#FFF0B0", "#1A3A1E"),
                 emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFF0A0", tam=1.4, periodo=6), _folha(),
                            emissor("VAGALUME", 10, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("COLUNA", "MEIO", 520, 330, a=70, b=10, cor="#F0F0E0", n=5, alfa=0.18, seed=6, periodo=4.8),
                        vivo("FEIXE", "FUNDO", 300, 0, a=70, b=340, cor="#FFF8C0", n=1, alfa=0.25, seed=4)]),
}


# EXTRA_VIVOS (capricho): garante 3+ elementos vivos por ambiente
for _k, _a in AMBIENTES.items():
    _n = len(_a.vivos)
    if _n < 3:
        _a.vivos.append(vivo("SOBE", "MEIO", 0, 150, a=1024, b=230, cor="#D0FFB0", cor2="#FFFFFF", n=14, alfa=0.55, seed=31, periodo=9, plus=True))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("PASSAROS", "LONGE", 0, 90, a=3.0, b=110, cor="#303040", n=3, alfa=1.0, seed=41))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("FEIXE", "FUNDO", 380, 0, a=60, b=330, cor="#D0FFB0", n=1, alfa=0.2, seed=51))
