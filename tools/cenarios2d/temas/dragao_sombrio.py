"""Tema DRAGAO SOMBRIO: castelo sombrio em ruinas, cristais roxos.  Trabalho = sala do conselho em ruinas (grimorio); Lazer = patio
em ruinas sob a lua roxa; Casa = cripta-quarto; Comer = salao de banquete decadente."""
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

NOME = "Dragão Sombrio"
PAL = dict(pedra="#2e2a40", pedra_claro="#5a5470", piso="#363048", madeira="#2e2028", metal="#5a5870", ouro="#a88a50",
           luz="#c8a0ff", luz2="#a06aff", tecido="#4a1a5a", neblina="#14102a", folha="#2a2a3a")
ROXO = "#a06aff"


def _noite_roxa(c, lua=True, castelo=True):
    ceus.degrade(c, [(0, "#05030e"), (130, "#140a2a"), (260, "#2e1a52"), (340, "#4a2a6a"), (448, "#201236")])
    ceus.estrelas(c, 110, 220, ("#d8c8ff", "#ffffff"), grandes=2)
    ceus.nebulosa(c, ["#4a1a7a"], 60, 330, seed=5, forca=0.3, escala=90)
    if lua:
        lua_grande(c, 360, 120, 48)
    ceus.silhueta(c, 330, 60, 34, "#2e1c4a", "#1e1236", haze=0.3, haze_cor="#6a3aaa", seed=61, rim="#a06aff", rim_k=0.35)
    if castelo:
        ceus.torres(c, [(60, 26, 110), (100, 20, 150, "ponta"), (134, 34, 90, "ameia"), (190, 16, 170, "ponta"), (230, 40, 100, "ameia"), (300, 20, 130, "ponta")], 350, "#1a1230", "#1e1438", janelas="#c8a0ff")
    ceus.silhueta(c, 385, 40, 28, "#1a1030", "#120a22", haze=0.1, haze_cor="#6a3aaa", seed=62)


def _frente_sombria(c, seed=4):
    rng = np.random.default_rng(seed)
    for x in (70, 1210):
        arvore_morta(c, x, 470, 330, "#120c1c", seed=int(x))
    for x in (330, 600, 880):
        h = rng.uniform(30, 70)
        c.L.paint(poly([(x - 10, 0), (x - 2, h), (x + 10, 0)]), hx("#120c1c"), ld=(-0.5, -1), tones=3)
    for sgn, x0 in ((1, -10), (-1, 1290)):
        pts = [(x0, 380), (x0 + sgn * 80, 390), (x0 + sgn * 130, 430), (x0, 448)]
        c.L.paint(poly(pts), hx("#120c1c"), ld=(0.5 * sgn, -1), tones=3)
    for _ in range(30):
        x = rng.uniform(0, 1280); y = rng.uniform(40, 440)
        c.L.glow(x, y, rng.uniform(3, 8), hx("#a06aff"), rng.uniform(0.1, 0.26))


# ------------------------------------------------------------------------------------------------ TRABALHO
def t_longe(c):
    _noite_roxa(c)


def t_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#2e2a40", bloco=14, seed=5, escurece_topo=0.55)
    for k, x0 in enumerate((70, 330, 590)):
        vitral(c, x0, 40, 290, 64, quebrado=(k != 1))
    for x in (20, 250, 510, 740):
        arq.pilastra(c, x, 0, 345, 14, cor="#4a4460")
    # rachaduras e teias
    rng = np.random.default_rng(3)
    for _ in range(5):
        x = rng.uniform(60, 700); y = rng.uniform(40, 120)
        pts = [(x, y)]
        for k in range(5):
            x += rng.uniform(-8, 8); y += rng.uniform(12, 26); pts.append((x, y))
        L.shade_add(line(pts, 1), (0, 0, 0), 0.7)
    teia(c, 4, 4, 50, 1); teia(c, 764, 4, 50, -1); teia(c, 262, 4, 36, 1)
    for x in (212, 468):
        arq.tocha_parede(c, x, 200, "#a06aff", 0.55, 40, ouro="#5a5870")
    estandarte(c, 300, 28, 22, 80, "#3a1a4a", "#a88a50", "lua")
    arq.rodape(c, 322, 345, "#3a3450")
    arq.viga_teto(c, h=18, cor="#1a1020", passo=96, larg=10)


def t_chao(c):
    chaos.lajes(c, "#4a4262", tile=92, seed=5, haze=("#14102a", 0.55, 60))
    D2.tapete_tema(c, kind="gema", cor="#3a1048", borda="#a88a50", faixa="#6a3a8a", losango=("#a88a50", "#2a0a38"), franjas="#8a7a9a", brilho="#a06aff")
    chaos.aneis_runicos(c, (230, 520, 810), cor="#a06aff", cor2="#d8c0ff", pontos="#e8d8ff")


def t_meio(c):
    L = c.L
    arq.pilar(c, 80, 40, GY + 4, 22, cor="#4a4460")
    ty = mesa(c, 250, GY, w=170, h=38, tampo="#3a2a38", perna="#241a24")
    livro_aberto(c, 250, ty - 2, 44, luz="#c8a0ff", forca=0.5)
    pilha_livros(c, 200, ty + 2, 3, 24, seed=2)
    L.fill(line([(310, ty), (320, ty - 24)], 1), hx("#d8d0c0")); L.fill(poly([(320, ty - 24), (336, ty - 20), (322, ty - 14)]), hx("#d8d0c0"))
    orbe(c, 430, GY - 56, 12, "#a06aff", pedestal="#4a4460", yb=GY)
    cristais_gelo(c, 520, GY + 2, 1.3, 4, "#a06aff")
    cristais_gelo(c, 580, GY + 2, 0.8, 7, "#c07aff")
    cadeira(c, 330, GY + 2, -1, "#3a2a38", 66)
    candelabro(c, 690, GY, 70, ouro="#a88a50")
    book_rows(L, 760, 250, 840, 372, 4, np.random.default_rng(8), shelf="#2e2028")
    arq_quebrada = poly([(900, 372), (905, 300), (925, 276), (950, 296), (960, 372)])
    L.paint(arq_quebrada, hx("#4a4460"), ld=(-0.6, -0.5), tones=4, grain=0.5, seed=4)
    rock(L, 990, 376, 18, 9, "#4a4460", 3)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_sombria(c, 11)


# ------------------------------------------------------------------------------------------------ LAZER (patio em ruinas)
def l_longe(c):
    _noite_roxa(c)


def l_fundo(c):
    L = c.L
    ceus.silhueta(c, 300, 60, 40, "#2e1c4a", "#1e1236", haze=0.25, haze_cor="#6a3aaa", seed=71, y_end=360, rim="#a06aff", rim_k=0.3)
    # muralha em ruinas com ameias e brechas
    wall = rect(0, 220, 768, 345)
    L.paint(wall, hx("#3a3450"), ld=(0.1, -1), tones=4, grain=0.45, seed=3)
    rng = np.random.default_rng(5)
    for x in range(0, 768, 26):
        if rng.random() < 0.65:
            L.paint(rect(x, 200, x + 16, 220), hx("#3a3450"), ld=(0, -1), tones=3)
    for (x0, x1) in ((140, 220), (440, 530)):
        L.cut(poly([(x0, 220), (x1, 220), (x1 - 14, 345), (x0 + 14, 345)]))
    ceus.torres(c, [(40, 50, 210, "ameia"), (640, 56, 230, "ameia")], 345, "#3a3450", "#3a3450", janelas="#c8a0ff")
    for x in (260, 600):
        arvore_morta(c, x, 346, 130, "#1e1630")
    crystal_cluster(L, 360, 346, 1.4, "#a06aff", glow=0.7, seed=4)


def l_chao(c):
    chaos.terreno(c, "#2e2a3a", "#1a1626", "rocha", seed=9, amp=16, rim="#6a5a8a")
    chaos.pedras_caminho(c, 392, 40, 984, 62, "#5a5470", seed=2)


def l_meio(c):
    L = c.L
    for x, h, w in ((90, 250, 26), (940, 220, 26)):
        arq.pilar(c, x, 372 - h, GY + 4, w, cor="#4a4460")
    L.paint(poly([(20, 130), (170, 110), (210, 150), (20, 160)]), hx("#3a3450"), ld=(0, -1), tones=3)
    for x in (270, 340, 410, 700, 770, 850):
        lapide(c, x, GY + 6, 22, 36 + x % 11, "#6a6a7a", seed=x)
    lapide(c, 480, GY + 4, 20, 54, "#6a6a7a", cruz=True); lapide(c, 620, GY + 4, 20, 50, "#6a6a7a", cruz=True)
    arvore_morta(c, 560, GY + 6, 150)
    crystal_cluster(L, 200, GY + 4, 1.2, "#a06aff", glow=0.7, seed=3)
    crystal_cluster(L, 900, GY + 4, 1.0, "#c07aff", glow=0.7, seed=5)
    c.luz(200, GY - 30, 50, hexa("#a06aff"), 0.45, "PULSO"); c.fonte(200, GY - 30, hexa("#a06aff"), 0.5, 260, prof=30, tremor=0.2)
    c.luz(900, GY - 28, 50, hexa("#c07aff"), 0.45, "PULSO"); c.fonte(900, GY - 28, hexa("#c07aff"), 0.5, 260, prof=30, tremor=0.2)
    braseiro(c, 330, GY, h=52, cor_luz="#a06aff", cor="#4a4460")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_sombria(c, 12)


# ------------------------------------------------------------------------------------------------ CASA (cripta)
def c_longe(c):
    _noite_roxa(c, castelo=False)


def c_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#2a263c", bloco=14, seed=7, escurece_topo=0.6)
    vitral(c, 90, 60, 290, 60, quebrado=True)
    arq.arco(c, 560, 335, 130, 250, cor="#4a4460", interior="#0c0818", espessura=16)
    for x in (20, 250, 470, 740):
        arq.pilastra(c, x, 0, 345, 14, cor="#4a4460")
    teia(c, 4, 4, 54, 1); teia(c, 764, 4, 44, -1)
    for x in (230, 400, 700):
        arq.tocha_parede(c, x, 200, "#a06aff", 0.5, 38, ouro="#5a5870")
    crystal_cluster(L, 330, 345, 1.1, "#a06aff", glow=0.7, seed=3)
    arq.rodape(c, 322, 345, "#3a3450")
    arq.viga_teto(c, h=16, cor="#1a1020", passo=96, larg=10)


def c_chao(c):
    chaos.lajes(c, "#463e5c", tile=92, seed=8, haze=("#14102a", 0.55, 60))
    c.L.paint(ell(512, 398, 210, 32), hx("#2a0a38"), ld=(0, -1), tones=4, grain=0.3, seed=4)
    c.L.fill(ell(512, 398, 210, 32) & ~ell(512, 398, 202, 28), hx("#a88a50"))
    c.L.glow(512, 398, 200, hx("#a06aff"), 0.1, ry=36)


def c_meio(c):
    L = c.L
    cama(c, 210, GY + 4, 160, estrutura="#241a24", colcha="#4a1a5a", travesseiro="#c8c0d8", altura=44, dossel=True)
    sarcofago(c, 480, GY + 2, 100, 34)
    cristal_flutuante(c, 640, GY - 70, 34, "#a06aff")
    pedestal(c, 760, GY, 44, 26, cor="#4a4460")
    cranio_dragao(c, 760, GY - 42, 34, "#d8d0e0")
    candelabro(c, 860, GY, 76, ouro="#a88a50")
    bau(c, 950, GY + 2, 40, 26, cor="#2e2028", metal="#a88a50")
    arvore_morta(c, 70, GY + 6, 90, "#1e1630")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_sombria(c, 13)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c):
    _noite_roxa(c, castelo=False)


def m_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#2e2a40", bloco=14, seed=11, escurece_topo=0.55)
    vitral(c, 60, 50, 290, 60, quebrado=True)
    vitral(c, 650, 50, 290, 60, quebrado=False)
    lareira(c, 384, 345, w=200, h=170, cor_luz="#a06aff", pedra="#4a4460", tipo="CHAMA_COR")
    for x in (20, 250, 520, 735):
        arq.pilastra(c, x, 0, 345, 14, cor="#4a4460")
    teia(c, 4, 4, 50, 1); teia(c, 764, 4, 50, -1)
    lustre(c, 250, 36, 32, "#5a5870", "#c8a0ff", 5, corrente_alt=36, luz_tipo="CHAMA_COR", forca=0.3)
    lustre(c, 520, 36, 32, "#5a5870", "#c8a0ff", 5, corrente_alt=36, luz_tipo="CHAMA_COR", forca=0.3)
    estandarte(c, 170, 28, 22, 78, "#3a1a4a", "#a88a50", "lua")
    estandarte(c, 600, 28, 22, 78, "#3a1a4a", "#a88a50", "lua")
    arq.rodape(c, 322, 345, "#3a3450")


def m_chao(c):
    chaos.lajes(c, "#463e5c", tile=92, seed=10, haze=("#14102a", 0.55, 60))
    D2.tapete_tema(c, kind="gema", y0=346, y1=420, x0=210, x1=830, cor="#3a1048", borda="#a88a50", faixa="#6a3a8a", losango=("#a88a50", "#2a0a38"), brilho="#a06aff")


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 4, w=310, h=40, tampo="#3a2a38", perna="#241a24", toalha="#2a0a38")
    for x in (420, 480, 560, 620):
        prato(c, x, ty + 1, 18, "#8a5a3a", "#a89aa8")
    for x in (400, 450, 600, 650):
        calice(c, x, ty + 1, "#a88a50", "#6a1a5a")
    for x in (450, 590):
        fruta(c, x, ty + 3, 4, "#7a2a6a", "#3a5a3a")
    candelabro(c, 520, ty + 2, 52, ouro="#a88a50"); candelabro(c, 360, ty + 2, 52, ouro="#a88a50"); candelabro(c, 680, ty + 2, 52, ouro="#a88a50")
    cadeira(c, 330, GY + 4, 1, "#2e2028"); cadeira(c, 710, GY + 4, -1, "#2e2028")
    barril(c, 90, GY + 2, 30, 40, "#3a2a2a")
    crystal_cluster(L, 160, GY + 2, 1.0, "#a06aff", glow=0.7, seed=3)
    c.luz(160, GY - 24, 44, hexa("#a06aff"), 0.45, "PULSO"); c.fonte(160, GY - 24, hexa("#a06aff"), 0.5, 240, prof=30, tremor=0.2)
    cranio_dragao(c, 900, GY + 4, 46, "#d8d0e0")
    arvore_morta(c, 990, GY + 6, 100, "#1e1630")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_sombria(c, 14)


# ------------------------------------------------------------------------------------------------ CAPRICHO (rodada 2)
_FU = dict(a="#a88a50", b="#2a0a38", fundo="#241030")
_ROXO = "#a06aff"


def t_fundo_x(c):
    D2.friso(c, 298, 314, "lua", **_FU)
    D2.quadro(c, 160, 34, 46, 58, moldura="#6a5a40", tela="#1a1028", kind="lua", cor="#c8b0ff")
    D2.escudo_armas(c, 178, 240, cor="#3a1048", aco="#9a9ab0", ouro="#a88a50", kind="lua")
    D2.tapecaria(c, 410, 56, 44, 120, cor="#3a1048", trim="#a88a50", kind="lua")
    D2.escudo_armas(c, 702, 150, cor="#3a1048", aco="#9a9ab0", ouro="#a88a50", kind="gema")
    D2.relogio_parede(c, 36, 100, 14, cor="#a88a50", face="#cfc8e0")
    D2.prateleira(c, 410, 210, 70, madeira="#3a2a30", itens=("cranio", "frasco", "livros"), seed=3)
    D2.manchar(c, 0, 345, "#10061a", 0.5, seed=3, lum_max=130)
    D2.rachaduras(c, 12, 20, 320, "#0e0814", seed=2)
    D2.pontos_luz(c, 22, 20, 330, _ROXO, 0.25, seed=3)


def t_meio_x(c):
    D2.vaso_planta(c, 40, GY, 28, cor="#3a2a40", folha="#4a3a6a", folha2="#7a5ac0", flor="#c8a0ff")
    D2.item(c, "vela", 148, GY - 34, 1, cor="#c8b0ff"); D2.item(c, "pena", 232, GY - 34); D2.papeis(c, 262, GY - 34, 2, seed=3)
    D2.caneca(c, 190, GY - 34, "#6a5a70")
    D2.caixote(c, 940, GY, 34, 26, cor="#3a2a30"); D2.item(c, "cranio", 940, GY - 26, 1)
    D2.saco(c, 976, GY, 22, 22, cor="#6a5a70")
    D2.tocha_chao(c, 420, GY, 38, cor_luz=_ROXO, haste="#3a2a40", forca=0.35)
    D2.item(c, "bola", 740, GY, 2, cor="#c8a0ff"); D2.pedras_soltas(c, 840, GY + 6, 3, "#4a4458", 3)


def t_chao_x(c):
    D2.desgaste_piso(c, cor="#06020c", k=0.35, seed=3, pedrinhas="#5a5468", n_pedras=12, rach="#0e0814")


def t_frente_x(c):
    D2.moldura_frente(c, "galhos", seed=3, cor="#08040e", cor2="#1a1028")


def l_fundo_x(c):
    ceus.torres(c, [(60, 34, 150, "ponta"), (130, 26, 100, "ameia"), (600, 30, 120, "ponta"), (690, 36, 160, "ameia")], 300, "#241c34", "#1a1226", janelas="#a06aff")
    ceus.arvores_silh(c, 300, "#140c1c", n=8, h=(60, 110), larg=(16, 26), tipo="copa", seed=9)
    D2.pontos_luz(c, 22, 80, 300, _ROXO, 0.3, seed=7)
    D2.rachaduras(c, 6, 240, 300, "#0e0814", seed=5)


def l_meio_x(c):
    lapide(c, 90, GY, 24, 36, cruz=True, seed=2); lapide(c, 150, GY + 2, 20, 30, seed=3); lapide(c, 912, GY, 22, 34, seed=4); lapide(c, 962, GY + 2, 24, 38, cruz=True, seed=5)
    D2.flores_chao(c, 300, GY + 4, ("#c8a0ff", "#8a5ac0", "#ffffff"), 6, seed=2); D2.flores_chao(c, 760, GY + 4, ("#c8a0ff", "#8a5ac0"), 5, seed=3)
    D2.capim(c, 250, GY + 4, 9, "#3a4a3a", 12, seed=1); D2.capim(c, 840, GY + 4, 9, "#3a4a3a", 12, seed=2)
    D2.item(c, "cranio", 340, GY + 2, 1); D2.item(c, "vela", 800, GY + 2, 2, cor="#c8b0ff")
    D2.tocha_chao(c, 215, GY, 44, cor_luz=_ROXO, haste="#3a2a40", forca=0.4)
    D2.tocha_chao(c, 880, GY, 44, cor_luz=_ROXO, haste="#3a2a40", forca=0.4)
    D2.pedras_soltas(c, 590, GY + 6, 3, "#4a4458", 5)


def l_chao_x(c):
    D2.desgaste_piso(c, cor="#06020c", k=0.3, seed=5, pedrinhas="#5a5468", n_pedras=18, rach="#0e0814", n_rach=8)


def l_frente_x(c):
    D2.moldura_frente(c, "galhos", seed=4, cor="#08040e", cor2="#1a1028")


def c_fundo_x(c):
    D2.friso(c, 298, 314, "lua", **_FU)
    D2.quadro(c, 175, 56, 46, 58, moldura="#6a5a40", tela="#1a1028", kind="dragao", cor="#c8b0ff")
    D2.tapecaria(c, 290, 40, 40, 110, cor="#3a1048", trim="#a88a50", kind="lua")
    D2.escudo_armas(c, 420, 90, cor="#3a1048", aco="#9a9ab0", ouro="#a88a50", kind="lua")
    D2.escudo_armas(c, 620, 190, cor="#3a1048", aco="#9a9ab0", ouro="#a88a50", kind="gema")
    D2.relogio_parede(c, 690, 90, 15, cor="#a88a50", face="#cfc8e0")
    D2.prateleira(c, 170, 230, 70, madeira="#3a2a30", itens=("livros", "ampulheta", "frasco"), seed=2)
    D2.prateleira(c, 640, 120, 66, madeira="#3a2a30", itens=("cranio", "vela", "livros"), seed=4)
    D2.manchar(c, 0, 345, "#10061a", 0.5, seed=5, lum_max=130)
    D2.pontos_luz(c, 22, 20, 330, _ROXO, 0.25, seed=5)
    # interior do arco escuro: noite com lua
    D2.quadro(c, 548, 90, 40, 30, moldura="#3a2a30", tela="#0a0614", kind="estrela", cor="#c8b0ff")


def c_meio_x(c):
    D2.vaso_planta(c, 70, GY, 26, cor="#3a2a40", folha="#4a3a6a", folha2="#7a5ac0")
    D2.item(c, "livros", 90, GY - 18, 4)
    D2.caixote(c, 400, GY, 32, 24, cor="#3a2a30"); D2.item(c, "vela", 400, GY - 24, 1, cor="#c8b0ff")
    D2.item(c, "bola", 690, GY, 1, cor="#c8a0ff")
    D2.saco(c, 950, GY, 24, 24, cor="#6a5a70"); D2.item(c, "pena", 980, GY)
    D2.tapete_redondo(c, 880, GY + 20, 36, 7, cor="#3a1048", borda="#a88a50")
    D2.tocha_chao(c, 470, GY, 38, cor_luz=_ROXO, haste="#3a2a40", forca=0.35)
    D2.pedras_soltas(c, 130, GY + 6, 3, "#4a4458", 2)


def c_chao_x(c):
    D2.desgaste_piso(c, cor="#06020c", k=0.35, seed=7, pedrinhas="#5a5468", n_pedras=12, rach="#0e0814")


def c_frente_x(c):
    D2.moldura_frente(c, "galhos", seed=5, cor="#08040e", cor2="#1a1028")


def m_fundo_x(c):
    D2.friso(c, 298, 314, "lua", **_FU)
    D2.quadro(c, 160, 60, 40, 52, moldura="#6a5a40", tela="#1a1028", kind="lua", cor="#c8b0ff")
    D2.quadro(c, 548, 60, 40, 52, moldura="#6a5a40", tela="#1a1028", kind="dragao", cor="#c8b0ff")
    D2.escudo_armas(c, 400, 140, cor="#3a1048", aco="#9a9ab0", ouro="#a88a50", kind="lua")
    D2.prateleira(c, 40, 240, 70, madeira="#3a2a30", itens=("garrafa", "caneca", "cranio"), seed=2)
    D2.prateleira(c, 630, 240, 70, madeira="#3a2a30", itens=("garrafa", "garrafa", "vela"), seed=3)
    D2.manchar(c, 0, 345, "#10061a", 0.5, seed=8, lum_max=130)
    D2.pontos_luz(c, 22, 20, 330, _ROXO, 0.25, seed=8)


def m_meio_x(c):
    barril(c, 56, GY, 28, 38, "#4a3a40"); barril(c, 96, GY, 28, 38, "#4a3a40")
    D2.item(c, "garrafa", 880, GY, 2, cor="#4a1a6a"); D2.item(c, "garrafa", 902, GY, 3, cor="#2a2a5a")
    D2.cesta(c, 950, GY, 26, 16, cor="#4a3a40", conteudo=["#8a5ac0", "#c8a0ff"])
    D2.item(c, "cranio", 300, GY - 30, 2); D2.item(c, "pena", 740, GY - 30)
    D2.papeis(c, 700, GY - 30, 2, seed=5)
    D2.tocha_chao(c, 240, GY, 38, cor_luz=_ROXO, haste="#3a2a40", forca=0.35)
    D2.pedras_soltas(c, 800, GY + 8, 2, "#4a4458", 7)


def m_chao_x(c):
    D2.desgaste_piso(c, cor="#06020c", k=0.35, seed=9, pedrinhas="#5a5468", n_pedras=10, rach="#0e0814")


def m_frente_x(c):
    D2.moldura_frente(c, "galhos", seed=6, cor="#08040e", cor2="#1a1028")


t_fundo = D2.mais(t_fundo, t_fundo_x); t_meio = D2.mais(t_meio, t_meio_x, outline=True); t_chao = D2.mais(t_chao, t_chao_x); t_frente = D2.mais(t_frente, t_frente_x)
l_fundo = D2.mais(l_fundo, l_fundo_x); l_meio = D2.mais(l_meio, l_meio_x, outline=True); l_chao = D2.mais(l_chao, l_chao_x); l_frente = D2.mais(l_frente, l_frente_x)
c_fundo = D2.mais(c_fundo, c_fundo_x); c_meio = D2.mais(c_meio, c_meio_x, outline=True); c_chao = D2.mais(c_chao, c_chao_x); c_frente = D2.mais(c_frente, c_frente_x)
m_fundo = D2.mais(m_fundo, m_fundo_x); m_meio = D2.mais(m_meio, m_meio_x, outline=True); m_chao = D2.mais(m_chao, m_chao_x); m_frente = D2.mais(m_frente, m_frente_x)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#05030E", "#363048"), luz=("#C8A0FF", "#0A0618"),
                    emissores=[emissor("RUNA", 22, 40, 120, 984, 372, "#A06AFF", "#D8C0FF", tam=7, periodo=7),
                               emissor("BRILHO", 50, 0, 40, 1024, 370, "#D8C8FF", tam=1.4, periodo=5),
                               emissor("BRILHO", 12, 0, 150, 1024, 448, "#A06AFF", tam=4, periodo=8, frente=True, alfa=0.4)],
                    vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=220, cor="#D8C8FF", cor2="#FFFFFF", n=26, alfa=0.9, seed=3),
                           vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=90, cor="#0A0618", n=3, alfa=1.0, seed=4),
                           vivo("COLUNA", "MEIO", 520, 372, a=70, b=12, cor="#B8A0E0", n=6, alfa=0.2, seed=6, periodo=5)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=("#05030E", "#4A2A6A"), luz=("#C8A0FF", "#0A0618"),
                 emissores=[emissor("BRILHO", 40, 0, 120, 1024, 380, "#D8C8FF", tam=1.2, periodo=6),
                            emissor("VAGALUME", 16, 24, 200, 1000, 390, "#C07AFF", "#A06AFF", tam=1.4, periodo=12, frente=True),
                            emissor("NUVEM", 6, -60, 300, 1100, 380, "#6A4A8A", "#3A2A5A", tam=1.0, periodo=24, alfa=0.35)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=240, cor="#D8C8FF", cor2="#FFFFFF", n=34, alfa=1.0, seed=3),
                        vivo("PASSAROS", "LONGE", 0, 60, a=3.2, b=110, cor="#0A0618", n=4, alfa=1.0, seed=7),
                        vivo("COLUNA", "MEIO", 520, 392, a=60, b=14, cor="#6A4A8A", n=8, alfa=0.22, seed=3, periodo=8),
                        vivo("COLUNA", "MEIO", 220, 392, a=50, b=12, cor="#6A4A8A", n=7, alfa=0.22, seed=4, periodo=7),
                        vivo("SOBE", "MEIO", 0, 160, a=1024, b=220, cor="#C07AFF", cor2="#E8D8FF", n=18, alfa=0.7, seed=5, periodo=8, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#05030E", "#363048"), luz=("#C8A0FF", "#0A0618"),
                emissores=[emissor("BRILHO", 40, 8, 80, 1016, 380, "#D8C8FF", tam=1.3, periodo=4),
                           emissor("VAGALUME", 14, 24, 150, 1000, 380, "#C07AFF", "#A06AFF", tam=1.4, periodo=12, frente=True)],
                vivos=[vivo("CRISTAL", "MEIO", 600, 240, a=120, b=100, cor="#A06AFF", cor2="#E8D8FF", n=6, alfa=1.0, seed=4, periodo=4),
                       vivo("CRISTAL", "FUNDO", 280, 240, a=120, b=100, cor="#A06AFF", cor2="#E8D8FF", n=6, alfa=1.0, seed=5, periodo=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#05030E", "#363048"), luz=("#C8A0FF", "#0A0618"),
                 emissores=[emissor("FAISCA", 14, 290, 140, 480, 330, "#C07AFF", "#A06AFF", tam=1.1, periodo=3.5, plano="FUNDO"),
                            emissor("BRILHO", 40, 0, 100, 1024, 380, "#D8C8FF", tam=1.3, periodo=6),
                            emissor("BRILHO", 12, 0, 150, 1024, 448, "#A06AFF", tam=4, periodo=8, frente=True, alfa=0.4)],
                 vivos=[vivo("COLUNA", "MEIO", 520, 330, a=70, b=10, cor="#B8A0E0", n=6, alfa=0.18, seed=6, periodo=4.8),
                        vivo("CRISTAL", "MEIO", 140, 280, a=60, b=80, cor="#A06AFF", cor2="#E8D8FF", n=4, alfa=1.0, seed=4, periodo=4)]),
}


# EXTRA_VIVOS (capricho): garante 3+ elementos vivos por ambiente
for _k, _a in AMBIENTES.items():
    _n = len(_a.vivos)
    if _n < 3:
        _a.vivos.append(vivo("SOBE", "MEIO", 0, 150, a=1024, b=230, cor="#B080FF", cor2="#FFFFFF", n=14, alfa=0.55, seed=31, periodo=9, plus=True))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("PASSAROS", "LONGE", 0, 90, a=3.0, b=110, cor="#303040", n=3, alfa=1.0, seed=41))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("FEIXE", "FUNDO", 380, 0, a=60, b=330, cor="#B080FF", n=1, alfa=0.2, seed=51))
