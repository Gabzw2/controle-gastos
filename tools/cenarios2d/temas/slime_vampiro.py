"""Tema SLIME VAMPIRO: castelo gotico, vitrais e lua vermelha.  Trabalho = biblioteca gotica com vitral e mesa de estudos; Lazer = cemiterio sob lua vermelha com portao e morcegos;
Casa = cripta com caixao, teias e candelabros; Comer = salao de jantar com calices, retratos e lareira."""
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
from props import crystal, crystal_cluster, book_rows, rock
from mundo import YH

NOME = "Slime Vampiro"
PAL = dict(pedra="#4a2a44", pedra_claro="#7a4a6a", piso="#3a1e38", madeira="#3a1a1a", metal="#9a8aa0", ouro="#c8a050",
           luz="#ff8a8a", luz2="#ffa0a0", tecido="#8a1a2a", neblina="#1a0a1a", folha="#3a2a3a")
VINHO = "#8a1a2a"; LUA = "#ff5a4a"


def _noite_vermelha(c, seed=3, castelo=True):
    ceus.degrade(c, [(0, "#10041a"), (150, "#2a0a2e"), (300, "#5a1a3a"), (448, "#7a2a3a")])
    ceus.estrelas(c, 100, 220, ("#ffd8d8", "#ffffff"), grandes=3, seed=seed)
    lua_grande(c, 380, 130, 52, "#e86a5a", "#ff3a3a")
    ceus.silhueta(c, 340, 50, 38, "#2a0e2a", "#1c081e", haze=0.4, haze_cor="#7a2a4a", seed=141)
    if castelo:
        ceus.torres(c, [(80, 24, 130, "ponta"), (130, 36, 90, "ameia"), (210, 22, 170, "ponta"), (270, 30, 110, "cupula"), (330, 20, 140, "ponta")], 376, "#1a0a1e", "#2a0e2a", janelas="#ff8a5a")
    rng = np.random.default_rng(seed)
    for _ in range(5):
        morcego(c, rng.uniform(60, 460), rng.uniform(60, 220), rng.uniform(8, 14), "#10041a")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1240):
        c.L.paint(poly([(x - 38, 0), (x + 38, 0), (x + 30, 300), (x + 18, 460), (x - 18, 460), (x - 30, 300)]), hx("#2a0e24"), ld=(0.6, -0.3), tones=4)
        c.L.paint(rect(x - 42, 0, x + 42, 18), hx("#8a1a2a"), ld=(0, -1), tones=3)
    for k in range(8):
        x = rng.uniform(100, 1180)
        if k < 3:
            morcego(c, x, rng.uniform(20, 60), rng.uniform(10, 16), "#0a020e")
    for x in (200, 640, 1080):
        teia(c, x, 0, 60, 1 if x < 640 else -1, "#a898b8")
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#ff6a6a"), rng.uniform(0.08, 0.2))


# ------------------------------------------------------------------------------------------------ TRABALHO: biblioteca gotica
def t_longe(c):
    _noite_vermelha(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#4a2a44", bloco=16, seed=3, escurece_topo=0.6)
    rng = np.random.default_rng(5)
    for x0 in (30, 560):
        book_rows(L, x0, 70, x0 + 170, 335, 6, rng, shelf="#2a1018")
    vitral(c, 300, 40, 260, 80, ("#6a1a3e", "#4a1a6a", "#8a1a2a", "#1e2e6a"), False, "#ff5a8a")
    for x in (230, 520):
        arq.tocha_parede(c, x, 200, "#ff8a5a", 0.5, 38, ouro="#9a8aa0")
    lustre(c, 384, 30, 26, "#9a8aa0", "#ff9a6a", 5, 30, "CHAMA")
    teia(c, 0, 0, 70, 1, "#a898b8"); teia(c, 768, 0, 70, -1, "#a898b8")
    friso(c, 14, 22, "#2a1018", "#c8a050", 22, "dente")
    espelho_vazio(c, 250, 140, 40, 80); espelho_vazio(c, 515, 150, 36, 70)
    prateleira(c, 250, 262, 120, ("#c8a050", "#8a1a2a", "#e8d8d0", "#4a1a6a"), "#2a1018", seed=3, tipo="frascos")
    prateleira(c, 410, 262, 110, ("#8a1a2a", "#4a1a6a", "#c8a050"), "#2a1018", seed=4, tipo="livros")
    morcegos_teto(c, 20, 748, 30, 6, seed=2)
    luz_janela(c, 380, 150, "#ff6a6a", 180, 0.4)
    sombra_parede(c, 0, 345, 0.3, (20, 4, 16))
    arq.rodape(c, 322, 345, "#2a1018")
    arq.viga_teto(c, h=16, cor="#2a1018", passo=96, larg=10)


def t_chao(c):
    chaos.lajes(c, "#3e2240", tile=92, seed=4, haze=("#1a0a1a", 0.5, 60))
    tapete_borda_tema(c, 346, 438, 300, 740, "#6a0e1e", "#c8a050", "gotas", "#c8a050", 44, seed=3, franja="#d8b880")
    desgaste_piso(c, "#0a020e", 70, 350, 440, seed=4, rachaduras=3, manchas="#8a1a2a")


def t_meio(c):
    L = c.L
    ty = mesa(c, 200, GY, w=170, h=40, tampo="#3a1a1a", perna="#220e0e")
    livro_aberto(c, 190, ty - 2, 40, luz="#ff9a8a", forca=0.4)
    candelabro(c, 250, ty + 4, 34, 3, "#9a8aa0")
    pilha_livros(c, 140, ty + 2, 4, 24, seed=3)
    cadeira(c, 310, GY + 2, -1, "#3a1a1a", 66)
    caixao(c, 780, GY + 2, 90, 34)
    candelabro(c, 700, GY, 66, 4, "#9a8aa0"); candelabro(c, 870, GY, 66, 4, "#9a8aa0")
    pilha_livros(c, 960, GY, 5, 28, seed=6)
    pedestal(c, 80, GY, 40, 26, cor="#7a4a6a"); orbe(c, 80, GY - 52, 10, "#ff5a6a")
    rosa_vaso(c, 560, GY + 2, 34); papeis(c, 160, ty - 1, 2, "#e8d8c0", 3)
    caneca(c, 230, ty - 1, "#c8a050"); livro_solto(c, 420, GY + 6, "#8a1a2a")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)
    cortina_frente(c, "#4a0a1a", "#c8a050", 110, 3)


# ------------------------------------------------------------------------------------------------ LAZER: cemiterio
def l_longe(c):
    _noite_vermelha(c, 7)


def l_fundo(c):
    L = c.L
    ceus.silhueta(c, 296, 20, 26, "#220a22", "#180618", haze=0.3, haze_cor="#5a1a3a", seed=142, y_end=330)
    for x in (80, 330, 640):
        arvore_morta(c, x, 306, 190, "#1a0820", int(x))
    for x, h in ((190, 34), (240, 40), (440, 36), (500, 30), (560, 38), (700, 34)):
        lapide(c, x, 306, 22, h, "#4a3a5a", False, int(x))
    for x in (400, 460):
        lapide(c, x, 306, 20, 46, "#4a3a5a", True)
    luzinhas(c, 20, 740, 90, 20, ("#ff6a6a", "#ffb0b0"), 12, 0.1)
    morcegos_teto(c, 20, 740, 40, 5, seed=3)
    for x in (30, 130, 330, 570, 690, 740):
        c.L.paint(rect(x - 3, 262, x + 3, 306), hx("#2a1a2a"), ld=(-1, 0), tones=3)        # grade do cemiterio
    luz_janela(c, 384, 140, "#ff5a4a", 220, 0.4)
    # portao
    grade(c, 290, 390, 200, 306, "#2a1a2a", 12, 3)
    L.paint(rect(282, 190, 292, 306), hx("#3a2a3a"), ld=(-1, 0), tones=3); L.paint(rect(390, 190, 400, 306), hx("#3a2a3a"), ld=(-1, 0), tones=3)
    for x in (287, 395):
        L.paint(poly([(x - 8, 190), (x, 170), (x + 8, 190)]), hx("#4a3a4a"), ld=(-0.4, -1), tones=3)


def l_chao(c):
    chao_liso(c, "#3a2a3a", "#160c18", seed=7, amp=12, rim="#7a3a5a", ruido=0.22, pontos=("#ff6a6a", 60), linhas=("#5a2a4a", 30))
    chaos.poca(c, 512, 420, 280, 12, cor="#5a1a3a", brilho="#ff6a6a", seed=2)
    chaos.pedras_caminho(c, 392, 40, 980, 64, "#5a4a6a", seed=3)
    desgaste_piso(c, "#0a020e", 50, 350, 440, seed=4, rachaduras=3, manchas="#5a1a3a")
    for _ in range(26):
        x = c.rng.uniform(0, 1024); y = c.rng.uniform(350, 440)
        c.L.fill(rect(x, y, x + 1, y + 3), hx("#3a2a3a"))


def l_meio(c):
    L = c.L
    arvore_morta(c, 60, GY + 4, 220, "#1a0820", 4)
    lapide(c, 200, GY + 2, 28, 48, "#5a4a6a", False, 3); lapide(c, 260, GY + 4, 24, 38, "#5a4a6a", False, 5)
    lapide(c, 330, GY + 4, 22, 54, "#5a4a6a", True)
    sarcofago(c, 720, GY + 2, 100, 36, "#5a4a6a")
    lapide(c, 830, GY + 2, 26, 44, "#5a4a6a", False, 8); lapide(c, 890, GY + 4, 20, 34, "#5a4a6a", False, 9)
    lanterna_pedra(c, 640, GY, 58, "#5a4a6a", "#ff7a5a", 0.4)
    arvore_morta(c, 980, GY + 4, 170, "#1a0820", 7)
    rock(L, 780, GY + 10, 18, 8, "#4a3a5a", 3)
    rosa_vaso(c, 400, GY + 4, 30); rosa_vaso(c, 600, GY + 4, 26, "#e8d8d0")
    placa_madeira(c, 460, GY + 4, 40, 32, "#3a2a3a", "#c8a050")
    tronco_caido(c, 530, GY + 8, 80, 18, "#2a1a2a", "#3a2a3a")
    c.ilumina(215, GY - 36, 40, "#ff7a5a", 0.3, "CHAMA", prof=30, tremor=0.8, glow=0.5)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: cripta
def c_longe(c):
    _noite_vermelha(c, 11, castelo=False)


def c_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#3a2038", bloco=14, seed=7, escurece_topo=0.7)
    for k in range(5):
        arq.arco(c, 70 + k * 150, 345, 100, 210, cor="#6a3a5a", interior="#14060e", espessura=8)
    vitral(c, 352, 50, 240, 60, ("#8a1a2a", "#4a1a6a", "#6a1a3e", "#1e2e6a"), True, "#ff5a6a")
    for x in (230, 540):
        teia(c, x - 40, 0, 56, 1, "#a898b8")
    for x in (160, 610):
        arq.tocha_parede(c, x, 190, "#ff8a5a", 0.5, 36, ouro="#9a8aa0")
    friso(c, 10, 18, "#1e0a1e", "#c8a050", 22, "dente")
    espelho_vazio(c, 384, 160, 50, 90)
    quadro_arte(c, 60, 120, 40, 52, "retrato", "#c8a050", ("#2a1a2a", "#a88a84", "#1a0a1a"), seed=3)
    quadro_arte(c, 670, 120, 40, 52, "retrato", "#c8a050", ("#2a1a2a", "#a88a84", "#1a0a1a"), seed=4)
    prateleira(c, 40, 262, 100, ("#c8a050", "#8a1a2a", "#e8d8d0"), "#2a1018", seed=3, tipo="frascos")
    morcegos_teto(c, 20, 748, 24, 6, seed=4)
    luz_janela(c, 384, 150, "#ff5a6a", 160, 0.35)
    sombra_parede(c, 0, 345, 0.3, (16, 4, 12))
    arq.rodape(c, 322, 345, "#1e0a1e")


def c_chao(c):
    chaos.lajes(c, "#34203a", tile=92, seed=6, haze=("#120614", 0.5, 60))
    tapete_borda_tema(c, 346, 438, 300, 740, "#5a0e1e", "#c8a050", "estrelas", "#c8a050", 46, seed=4, franja="#d8b880")
    desgaste_piso(c, "#0a020e", 60, 350, 440, seed=6, rachaduras=3, manchas="#8a1a2a")


def c_meio(c):
    L = c.L
    caixao(c, 180, GY + 2, 130, 44, "#3a1a2a", "#c8a050")
    candelabro(c, 80, GY, 70, 3, "#9a8aa0"); candelabro(c, 290, GY, 70, 3, "#9a8aa0")
    bau(c, 520, GY + 2, 46, 30, cor="#3a1a1a", metal="#c8a050")
    pedestal(c, 700, GY, 44, 28, cor="#7a4a6a"); calice(c, 700, GY - 46, "#c8a050", VINHO)
    sarcofago(c, 840, GY + 2, 90, 34, "#5a3a58")
    candelabro(c, 950, GY, 60, 3, "#9a8aa0")
    pilha_ossos(c, 640, GY + 4, 4, "#c8b8a0", 3)
    rosa_vaso(c, 420, GY + 4, 32); caneca(c, 600, GY - 2, "#c8a050")
    livro_solto(c, 470, GY + 6, "#4a1a6a")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)
    cortina_frente(c, "#4a0a1a", "#c8a050", 110, 4)


# ------------------------------------------------------------------------------------------------ COMER: salao de jantar
def m_longe(c):
    _noite_vermelha(c, 13)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#4a1824", "#2a0c14", seed=3, ruido=0.2, listras=20)
    lareira(c, 640, 345, w=170, h=150, cor_luz="#ff7a3a", pedra="#6a4a5a", tipo="BRASA")
    for x, w, h in ((90, 80, 110), (230, 70, 100), (400, 90, 120)):
        L.paint(rect(x - w / 2 - 6, 70, x + w / 2 + 6, 70 + h + 12), hx("#c8a050"), ld=(-0.3, -1), tones=3)
        L.paint(rect(x - w / 2, 76, x + w / 2, 76 + h), hx("#2a1a2a"), ld=(0, -1), tones=3)
        L.paint(ell(x, 76 + h * 0.4, w * 0.22, h * 0.22), hx("#a88a84"), ld=(-0.4, -0.8), tones=3)        # rosto pálido
        L.paint(poly([(x - w * 0.4, 76 + h), (x - w * 0.2, 76 + h * 0.62), (x + w * 0.2, 76 + h * 0.62), (x + w * 0.4, 76 + h)]), hx("#1a0a1a"), ld=(0, -1), tones=2)
    lustre(c, 300, 40, 28, "#9a8aa0", "#ff9a6a", 5, 40, "CHAMA")
    friso(c, 14, 22, "#1e0a14", "#c8a050", 22, "dente")
    espelho_vazio(c, 520, 150, 40, 80)
    prateleira(c, 360, 262, 100, ("#c8a050", "#8a1a2a", "#e8d8d0"), "#2a1018", seed=3, tipo="frascos")
    prateleira(c, 20, 262, 100, ("#c8a050", "#4a1a6a"), "#2a1018", seed=4, tipo="caixas")
    luzinhas(c, 20, 500, 40, 16, ("#ff8a5a", "#ffb090"), 12, 0.1)
    morcegos_teto(c, 20, 748, 26, 5, seed=5)
    luz_janela(c, 384, 120, "#ff6a5a", 160, 0.3)
    sombra_parede(c, 0, 345, 0.3, (16, 4, 12))
    arq.rodape(c, 322, 345, "#1e0a1e")
    arq.viga_teto(c, h=16, cor="#1e0a14", passo=110, larg=10)


def m_chao(c):
    chaos.tabuas(c, "#3a1e1e", seed=9, tile=300)
    tapete_borda_tema(c, 346, 438, 30, 994, "#5a0e1e", "#c8a050", "gotas", "#c8a050", 54, seed=5, franja="#d8b880")
    desgaste_piso(c, "#0a020e", 60, 350, 440, seed=7, rachaduras=2, manchas="#8a1a2a")


def m_meio(c):
    L = c.L
    ty = mesa(c, 170, GY + 4, w=290, h=44, tampo="#2a1010", perna="#1a0808", toalha="#8a1a2a")
    for x in (80, 140, 200, 260):
        prato(c, x, ty + 1, 18, "#c8a050", "#e8d8d0")
    for x in (110, 170, 230, 290):
        calice(c, x, ty + 1, "#c8a050", "#b01a2a")
    candelabro(c, 170, ty + 4, 38, 5, "#9a8aa0")
    for x in (60, 290):
        cadeira(c, x, GY + 14, 1 if x < 200 else -1, "#3a1a1a", 62)
    cadeira(c, 780, GY + 2, 1, "#3a1a1a", 70)
    candelabro(c, 900, GY, 70, 4, "#9a8aa0")
    barril(c, 990, GY + 2, 30, 40, "#3a1a1a")
    rosa_vaso(c, 500, GY + 4, 32); rosa_vaso(c, 700, GY + 4, 28, "#e8d8d0")
    pilha_livros(c, 880, GY + 2, 3, 22, seed=4)
    caneca(c, 340, ty - 1, "#c8a050")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)
    cortina_frente(c, "#4a0a1a", "#c8a050", 110, 5)


_N = ("#10041A", "#7A2A3A")
_RZ = ("#FF8A8A", "#14040E")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_N, luz=_RZ,
                    emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFB0B0", tam=1.3, periodo=6),
                               emissor("FAISCA", 10, 40, 290, 120, 330, "#FF6A6A", "#FFB0B0", tam=1.0, periodo=4)],
                    vivos=[vivo("CHAMA", "FUNDO", 224, 190, a=20, b=28, cor="#FF8A5A", cor2="#FFE090", n=1, alfa=0.9, seed=3),
                           vivo("CHAMA", "FUNDO", 514, 190, a=20, b=28, cor="#FF8A5A", cor2="#FFE090", n=1, alfa=0.9, seed=4),
                           vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#10041A", n=3, alfa=1.0, seed=5)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_N, luz=("#FF7A7A", "#14040E"),
                 emissores=[emissor("VAPOR", 12, 0, 320, 1024, 392, "#C8A0B8", "#FFFFFF", tam=1.6, periodo=9, alfa=0.3),
                            emissor("VAGALUME", 10, 24, 200, 1000, 390, "#FF6A6A", "#FFB0B0", tam=1.3, periodo=12)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=4.0, b=150, cor="#10041A", n=6, alfa=1.0, seed=6),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=120, cor="#3A1030", n=3, alfa=0.7, seed=7, periodo=40),
                        vivo("COLUNA", "FUNDO", 250, 300, a=100, b=40, cor="#B898B0", n=6, alfa=0.2, seed=8, periodo=8)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_N, luz=("#FF8A5A", "#14040E"),
                emissores=[emissor("BRILHO", 18, 0, 60, 1024, 370, "#FFB0B0", tam=1.3, periodo=6),
                           emissor("FAISCA", 8, 60, 280, 110, 330, "#FF8A5A", "#FFE090", tam=1.0, periodo=3.4)],
                vivos=[vivo("CHAMA", "FUNDO", 148, 150, a=22, b=30, cor="#FF8A5A", cor2="#FFE090", n=1, alfa=0.9, seed=3),
                       vivo("CHAMA", "FUNDO", 598, 150, a=22, b=30, cor="#FF8A5A", cor2="#FFE090", n=1, alfa=0.9, seed=4),
                       vivo("FEIXE", "FUNDO", 340, 50, a=80, b=290, cor="#FF5A6A", n=1, alfa=0.18, seed=2)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_N, luz=("#FF8A5A", "#14040E"),
                 emissores=[emissor("FAISCA", 14, 590, 270, 690, 340, "#FFC060", "#FF7030", tam=1.1, periodo=3.4),
                            emissor("BRILHO", 18, 0, 60, 1024, 370, "#FFB0B0", tam=1.3, periodo=6)],
                 vivos=[vivo("CHAMA", "FUNDO", 640, 250, a=70, b=60, cor="#FF8A3A", cor2="#FFE090", n=2, alfa=0.9, seed=3),
                        vivo("COLUNA", "MEIO", 170, 330, a=40, b=10, cor="#FFE0C0", n=4, alfa=0.14, seed=5, periodo=5)]),
}
