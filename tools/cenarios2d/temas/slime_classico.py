"""Tema SLIME VERDE: jardim e pantano encantado com cogumelos.  Trabalho = estufa de vidro com canteiros; Lazer = pantano ao entardecer com vitorias-regias, salgueiros e
vagalumes; Casa = casa-cogumelo com cama de folhas; Comer = piquenique na clareira com toalha xadrez e cogumelos-banco."""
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

NOME = "Slime Verde"
PAL = dict(pedra="#6a7a5a", pedra_claro="#9aaa7a", piso="#5a8a3a", madeira="#6a4a2a", metal="#8a9a7a", ouro="#d8c050",
           luz="#d8ffb0", luz2="#a0ff80", tecido="#8a3a5a", neblina="#c8e8b0", folha="#3a8a3a")
VERDE = "#58d868"


def _ceu_jardim(c, tipo="dia", seed=3):
    if tipo == "dia":
        ceus.degrade(c, [(0, "#5ab0e0"), (170, "#9ad8d0"), (320, "#d8f0b0"), (448, "#c0e090")])
        ceus.nuvens(c, [(100, 80, 70, 20, "#f4fff0"), (340, 120, 90, 24, "#f4fff0")], seed=seed)
        ceus.silhueta(c, 330, 50, 36, "#5a9a5a", "#4a8a4a", haze=0.5, haze_cor="#d8f0b8", seed=21)
    else:
        ceus.degrade(c, [(0, "#2a3a6a"), (140, "#5a6a98"), (280, "#a8a888"), (448, "#8aa860")])
        ceus.astro(c, 400, 80, 22, "#fff8c8", brilho=0.6, seed=2)
        ceus.estrelas(c, 60, 140, ("#ffffff",), grandes=2, seed=seed)
        ceus.silhueta(c, 340, 56, 40, "#3a5a48", "#2a4a3a", haze=0.5, haze_cor="#b8d098", seed=22)
    ceus.arvores_silh(c, 380, "#2a5a32", n=16, h=(80, 150), larg=(26, 44), seed=seed, topo="#3a7a3a")


def _frente(c, seed=3, tronco=True):
    rng = np.random.default_rng(seed)
    folhagem_frente(c, rng, "#12301a")
    if tronco:
        for x in (50, 1230):
            tronco_gigante(c, x, 460, 100, 460, seed=int(x))
    for x in (400, 840):
        moita(c, x, 452, 70, 40, "#16401e", "#226a2a", seed=int(x))
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#e8ffa0"), rng.uniform(0.1, 0.26))


# ------------------------------------------------------------------------------------------------ TRABALHO: estufa
def t_longe(c):
    _ceu_jardim(c, "dia", 3)


def t_fundo(c):
    L = c.L
    # estrutura de estufa: ferro branco com vidro (furos) sobre o jardim
    L.paint(rect(0, 0, 768, 345), hx("#9ab890"), ld=(0, -1), tones=3)
    for x0 in range(10, 768, 150):
        hole = rect(x0 + 8, 20, x0 + 142, 300) | ell(x0 + 75, 20, 67, 40)
        L.cut(hole)
    for x0 in range(10, 768, 150):
        L.fill(line([(x0 + 75, 0), (x0 + 75, 300)], 2), hx("#f4f8ec"))
        L.fill(line([(x0 + 8, 150), (x0 + 142, 150)], 2), hx("#f4f8ec"))
    for x in range(10, 768, 150):
        arq.pilastra(c, x, 0, 345, 10, cor="#f4f8ec")
    for x in (120, 400, 640):
        arvore(c, x, 346, 140, "copa", "#6a4a2a", "#3a8a3a", "#6ac058", seed=x)
    for x, col in ((90, "#e8603a"), (230, "#a05ac0"), (360, "#e8c050"), (520, "#e84a8a"), (690, "#58b8e8")):
        vaso_planta(c, x, 250, 38, "#b0623a", "#3a9a4a", "flor" if x % 2 else "folhas", x)
    L.paint(rect(40, 250, 730, 256), hx("#8a6a3a"), ld=(0, -1), tones=3, grain=0.3, seed=3)       # bancada alta de vasos
    for x in (60, 300, 560):
        L.fill(line([(x, 0), (x, 36)], 1), (60, 60, 50)); vaso_planta(c, x, 76, 30, "#b0623a", "#3a9a4a", "folhas", x)     # vasos pendurados
    pegboard(c, 20, 262, 100, 316, "#8a6a3a", ("pa", "alicate", "serra"), seed=3)
    placa_madeira(c, 740, 330, 40, 34)
    luzinhas(c, 10, 760, 20, 18, ("#ffe8a0", "#d8ffb0", "#ffd890"), 22, 0.12)
    luz_janela(c, 160, 150, "#fff4c0", 180, 0.5); luz_janela(c, 460, 150, "#fff4c0", 180, 0.5)
    arq.rodape(c, 322, 345, "#8a9a7a")


def t_chao(c):
    chaos.lajes(c, "#8a9a7a", tile=96, seed=5, haze=("#4a6a3a", 0.3, 50))
    c.L.paint(rect(60, 380, 960, 394), hx("#6a4a2a"), ld=(0, -1), tones=3, grain=0.4, seed=3)
    desgaste_piso(c, "#2a3a1a", 70, 350, 440, seed=3, rachaduras=3, manchas="#5a3a22")
    for _ in range(30):
        x = c.rng.uniform(40, 980); c.L.fill(ell(x, c.rng.uniform(396, 444), 2, 1.2), hx("#5a3a22"))   # terra espalhada
    tapete_listras(c, 410, 436, 350, 680, ("#4a8a5a", "#e8e0c8", "#8a6a3a", "#e8e0c8"), 14, "#e8e0c8", seed=2)


def t_meio(c):
    L = c.L
    for x0, x1, flor in ((40, 260, "#ff8ac8"), (760, 980, "#ffe04a")):
        L.paint(rect(x0, GY - 26, x1, GY + 2), hx("#6a4a2a"), ld=(0, -1), tones=3, grain=0.3, seed=int(x0))
        for k in range(int(x0) + 14, int(x1) - 8, 26):
            moita(c, k, GY - 20, 22, 20, "#2a7a34", "#4aa048", flores=flor, seed=k)
    ty = mesa(c, 420, GY, w=110, h=34, tampo="#9a7a4a", perna="#5a3a1a")
    tigela(c, 400, ty - 1, 14, "#8a5a3a", "#6a4a2a"); frasco(c, 440, ty, 16, "#a0ff80", "tubo")
    cogumelo(c, 600, GY, 32, "#e84a5a"); cogumelo(c, 636, GY, 22, "#e8c050")
    barril(c, 330, GY + 2, 26, 36, "#6a4a2a")
    jarra(c, 520, GY - 2, 18, "#6a9a5a")
    regador(c, 330, GY - 40, 28, "#58a8d8"); regador(c, 560, GY + 2, 30, "#e8c050")
    carrinho_mao(c, 700, GY + 4, 50)
    caneca(c, 460, ty - 1, "#e8603a"); papeis(c, 380, ty - 1, 2, seed=3)
    caixa_suprimentos(c, 990, GY + 4, 30, 22, "#8a6a3a", "#a0ff80", 4)
    borboleta(c, 640, GY - 70); borboleta(c, 200, GY - 90, "#ffe04a")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5, tronco=False)


# ------------------------------------------------------------------------------------------------ LAZER: pantano ao entardecer
def l_longe(c):
    _ceu_jardim(c, "noite", 5)


def l_fundo(c):
    L = c.L
    mar(c, 270, 346, ("#4a8a6a", "#2a6a4a", "#143a2a"), "#a8d8a0", seed=3)
    for x, h in ((80, 200), (330, 220), (620, 190)):
        arvore(c, x, 330, h, "salgueiro", "#3a2a1a", "#2a6a3a", "#4a9a4a", seed=x)
    for x in (200, 500, 700):
        cogumelo_gigante(c, x, 346, 90, "#a05ac0", "#f0e0ff", "#d8d0c0", brilho="#c8a0ff")
    L.shade_add(rect(0, 250, 768, 346), "#c8e8b0" and (200, 232, 176), 0.14)
    raizes_pendentes(c, 0, 768, 10, "#3a6a3a", (60, 140), seed=3, folhas="#7ad868")
    tronco_caido(c, 380, 346, 140, 26)
    for x in (70, 700):
        placa_madeira(c, x, 340, 44, 36)
    luzinhas(c, 20, 740, 60, 24, ("#e8ff90", "#a0ff80", "#fff0a0"), 20, 0.1)
    luz_janela(c, 384, 60, "#c8ffa0", 200, 0.25)


def l_chao(c):
    chao_liso(c, "#3a6a3a", "#16301a", seed=7, amp=10, rim="#7ac060", ruido=0.2, pontos=("#a0ff80", 80), linhas=("#58a048", 24), y0=346)
    chaos.poca(c, 512, 414, 470, 22, cor="#3a8a6a", brilho="#c8ffd0", seed=3)
    pedras_caminho = chaos.pedras_caminho
    pedras_caminho(c, 392, 60, 460, 70, "#8a9a7a", seed=3)
    for _ in range(36):
        x = c.rng.uniform(0, 1024); y = c.rng.uniform(350, 444)
        c.L.fill(rect(x, y, x + 1, y + 4), hx("#58a048")); c.L.fill(rect(x + 2, y + 1, x + 3, y + 4), hx("#3a7a3a"))


def l_meio(c):
    L = c.L
    vitoria_regia(c, 90, GY + 20, 36, "#3a9a4a", "#ff8ac8"); vitoria_regia(c, 200, GY + 28, 28, "#3a9a4a", "#ffe04a")
    junco(c, 280, GY, 70, "#3a7a3a", 6, 3)
    cogumelo(c, 390, GY, 30, "#e84a5a"); cogumelo(c, 428, GY, 20, "#e8c050")
    arvore(c, 760, GY + 4, 230, "salgueiro", "#3a2a1a", "#2a6a3a", "#4a9a4a", seed=4)
    banco(c, 640, GY + 2, 70, "#6a4a2a")
    vitoria_regia(c, 920, GY + 22, 30, "#3a9a4a", "#ff8ac8")
    lanterna_papel(c, 560, GY - 70, 9, "#a0ff80", fio=0, forca=0.4)
    junco(c, 980, GY, 56, "#3a7a3a", 5, 6)
    sapo(c, 130, GY + 18, 16); sapo(c, 700, GY + 6, 14, "#7ad868")
    vidro_vagalumes(c, 600, GY + 2, 22)
    cogumelo(c, 470, GY, 18, "#a05ac0", "#f0e0ff", "#d8d0c0", brilho="#c8a0ff")
    samambaia(c, 40, GY + 2, 42, "#3a9a5a", 3)
    tronco_caido(c, 880, GY + 4, 80, 20)
    borboleta(c, 520, GY - 80, "#c8a0ff"); borboleta(c, 300, GY - 100, "#a0ff80")
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: casa-cogumelo
def c_longe(c):
    _ceu_jardim(c, "dia", 7)


def c_fundo(c):
    L = c.L
    L.paint(rect(0, 0, 768, 345), hx("#f0e4d0"), ld=(0, -1), tones=3)
    arq.parede_lisa(c, 0, 345, "#d8c8a0", "#b8a070", seed=3, ruido=0.18)
    # teto em forma de chapeu de cogumelo
    L.paint(ell(384, -60, 460, 150) & rect(0, 0, 768, 120), hx("#d8383e"), ld=(-0.3, -1), tones=4, grain=0.2, seed=4)
    for (x, y, r) in ((90, 40, 16), (230, 70, 12), (384, 28, 18), (540, 66, 12), (680, 38, 16)):
        L.fill(ell(x, y, r, r * 0.7), hx("#fff0f0"))
    arq.janela(c, 320, 130, 250, 128, "redonda", cor="#6a4a2a", vidro=None)
    arq.janela(c, 90, 150, 250, 70, "arco", cor="#6a4a2a", vidro=None)
    arq.janela(c, 620, 150, 250, 70, "arco", cor="#6a4a2a", vidro=None)
    lanterna_papel(c, 240, 150, 9, "#d8ffb0", fio=100, forca=0.4)
    lanterna_papel(c, 530, 150, 9, "#d8ffb0", fio=100, forca=0.4)
    friso(c, 120, 128, "#a03a30", "#fff0f0", 22, "ponto")
    quadro_arte(c, 200, 190, 46, 36, "paisagem", "#6a4a2a", ("#8ac8e8", "#e8f4ff", "#3a8a3a"), seed=3)
    quadro_arte(c, 520, 200, 40, 50, "retrato", "#6a4a2a", ("#d8c8a0", "#e8dcc0", "#3a6a3a"), seed=4)
    prateleira(c, 40, 262, 120, ("#e8603a", "#58b8e8", "#e8c050", "#a0ff80"), "#6a4a2a", seed=3, tipo="frascos")
    prateleira(c, 590, 262, 130, ("#c04a3a", "#3a7ac0", "#e8c050"), "#6a4a2a", seed=4, tipo="livros")
    for x in (270, 480):
        L.fill(line([(x, 128), (x, 170)], 1), (70, 60, 40)); vaso_planta(c, x, 196, 24, "#b0623a", "#3a9a4a", "folhas", x)
    cabides(c, 660, 180, 2, 18, ("#58b858", "#e8c050"), "#6a4a2a")
    luz_janela(c, 355, 190, "#fff4c0", 160, 0.45)
    sombra_parede(c, 0, 345, 0.2, (30, 24, 10))
    arq.rodape(c, 322, 345, "#6a4a2a")


def c_chao(c):
    chaos.tabuas(c, "#a07a48", seed=6, tile=300)
    tapete_trancado(c, 512, 404, 230, 26, ("#4aa048", "#e8e0c8", "#8a3a5a", "#e8e0c8"), 5, seed=3)
    desgaste_piso(c, "#2a1a08", 60, 350, 440, seed=6, rachaduras=2)
    for x, y in ((150, 430), (860, 420)):
        c.L.paint(ell(x, y, 40, 8), hx("#4aa048"), ld=(0, -1), tones=3, grain=0.5, seed=int(x))


def c_meio(c):
    L = c.L
    cama(c, 160, GY + 4, 150, estrutura="#6a4a2a", colcha="#58b858", travesseiro="#f0f8e8", altura=34, dossel=False)
    for k in range(5):
        L.paint(poly([(90 + k * 28, GY - 36), (104 + k * 28, GY - 28), (92 + k * 28, GY - 20)]), hx("#3a9a3a"), ld=(0, -1), tones=3)
    cogumelo(c, 420, GY, 40, "#e84a5a"); cogumelo(c, 470, GY, 28, "#e8c050")
    ty = mesa(c, 760, GY, w=100, h=32, tampo="#a07a48", perna="#5a3a1a")
    jarra(c, 740, ty - 2, 16, "#6a9a5a"); fruta(c, 780, ty + 2, 5, "#d03a3a", "#3a8a3a")
    cadeira(c, 840, GY + 2, -1, "#6a4a2a", 52)
    bau(c, 940, GY + 2, 42, 26, cor="#6a4a2a", metal="#d8c050")
    cogumelo_gigante(c, 620, GY + 2, 70, "#a05ac0", "#f0e0ff", "#d8d0c0", brilho="#c8a0ff")
    abajur(c, 60, GY - 2, 26, "#d8ffb0", "#6a4a2a", 0.4)
    vaso_planta(c, 360, GY + 2, 28, "#b0623a", "#ff8ac8", "flor", 4)
    caneca(c, 720, ty - 1, "#e8603a"); papeis(c, 790, ty - 1, 2, seed=3)
    samambaia(c, 1000, GY + 4, 40, "#3a9a5a", 5)
    borboleta(c, 540, GY - 70)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: piquenique
def m_longe(c):
    _ceu_jardim(c, "dia", 9)


def m_fundo(c):
    L = c.L
    for x, h in ((100, 210), (400, 230), (680, 200)):
        arvore(c, x, 346, h, "copa", "#6a4a2a", "#3a8a3a", "#6ac058", seed=x)
    for x in (230, 540):
        lanterna_papel(c, x, 90, 10, "#fff0a0", fio=90, forca=0.4)
    guirlanda(c, 0, 768, 40, 22, "#3a8a3a", ("#ff8ac8", "#ffe04a", "#8ad8ff"), 16)
    bandeirola(c, 0, 768, 130, 20, ("#ff8ac8", "#ffe04a", "#8ad8ff", "#a0ff80"), 20)
    raizes_pendentes(c, 0, 768, 6, "#3a6a3a", (40, 90), seed=4)
    for x in (60, 330, 600):
        moita(c, x, 346, 60, 34, "#2a7a34", "#4aa048", "#ffd0e0", x)
    placa_madeira(c, 740, 340, 44, 36)
    luz_janela(c, 160, 40, "#fff4c0", 220, 0.4)


def m_chao(c):
    chaos.terreno(c, "#5ab04a", "#3a8a3a", "grama", seed=9, amp=12, rim="#b0e070", bias=0.1)
    for _ in range(50):
        x = c.rng.uniform(0, 1024); y = c.rng.uniform(350, 444)
        c.L.fill(rect(x, y, x + 1, y + 4), hx("#a8e070" if _ % 2 else "#2a6a2a"))
    for x, y, col in ((90, 400, "#ff8ac8"), (260, 430, "#ffe04a"), (450, 440, "#ffffff"), (570, 392, "#ff8ac8"), (980, 424, "#ffe04a")):
        c.L.fill(ell(x, y, 2, 2), hx(col)); c.L.fill(rect(x, y + 2, x, y + 5), hx("#2a6a2a"))
    chaos.pedras_caminho(c, 440, 40, 520, 70, "#b8b8a0", seed=2)
    # toalha xadrez
    m = ell(760, 404, 190, 26)
    c.L.paint(m, hx("#f4f0e8"), ld=(0, -1), tones=3)
    for k in range(-190, 190, 28):
        c.L.fill(rect(760 + k, 380, 760 + k + 14, 430) & m, hx("#e84a4a"))
    for yy in range(380, 430, 14):
        c.L.shade_add(rect(560, yy, 960, yy + 7) & m, (200, 60, 60), 0.3)


def m_meio(c):
    L = c.L
    sol_fonte(c)
    cesta_x = 700
    L.paint(rect(cesta_x - 24, GY - 22, cesta_x + 24, GY + 2), hx("#b08040"), ld=(-0.4, -1), tones=3, grain=0.3, seed=2)
    L.fill(line([(cesta_x - 22, GY - 22), (cesta_x, GY - 44), (cesta_x + 22, GY - 22)], 2), hx("#8a5a2a"))
    fruta(c, cesta_x - 8, GY - 22, 5, "#d03a3a", "#3a8a3a"); fruta(c, cesta_x + 8, GY - 22, 5, "#e8a030", "#3a8a3a")
    for x, col in ((780, "#e84a5a"), (860, "#e8c050")):
        cogumelo_gigante(c, x, GY + 8, 44, col, "#fff0f0", "#f0e4c8")
    prato(c, 800, GY - 4, 18, "#e8a050", "#f4f0e8"); pao(c, 840, GY - 6, 14)
    jarra(c, 740, GY - 6, 16, "#6a9a5a"); calice(c, 880, GY - 4, "#d8c050", "#d03a3a")
    arvore(c, 90, GY + 4, 230, "copa", "#6a4a2a", "#3a8a3a", "#6ac058", seed=5)
    moita(c, 260, GY, 40, 24, "#2a7a34", "#4aa048", flores="#ffd0e0", seed=3)
    cogumelo(c, 330, GY, 24, "#e84a5a")
    regador(c, 40, GY + 4, 26, "#e8c050")
    sapo(c, 480, GY + 10, 14)
    tronco_caido(c, 540, GY + 6, 70, 18)
    borboleta(c, 620, GY - 80, "#ff9ad0"); borboleta(c, 450, GY - 100, "#ffe04a")
    vidro_vagalumes(c, 390, GY + 2, 20)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_D = ("#5AB0E0", "#C0E090")
_N = ("#2A3A6A", "#8AA860")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_D, luz=("#D8FFB0", "#143018"),
                    emissores=[emissor("BRILHO", 28, 0, 60, 1024, 370, "#E8FFA0", tam=1.5, periodo=6),
                               emissor("FOLHA", 8, 0, 0, 1024, 140, "#4AA048", "#A8E070", tam=2.0, periodo=10)],
                    vivos=[vivo("FEIXE", "FUNDO", 100, 20, a=90, b=300, cor="#FFF8C0", n=1, alfa=0.3, seed=3),
                           vivo("FEIXE", "FUNDO", 400, 20, a=90, b=300, cor="#FFF8C0", n=1, alfa=0.28, seed=4),
                           vivo("SOBE", "MEIO", 40, 280, a=220, b=90, cor="#E8FFA0", n=8, alfa=0.8, seed=5, plus=True)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_N, luz=("#C8FFA0", "#102018"),
                 emissores=[emissor("VAGALUME", 30, 24, 160, 1000, 390, "#E8FF90", "#A0FF80", tam=1.5, periodo=12, frente=True),
                            emissor("VAPOR", 10, 0, 330, 1024, 392, "#C8E8B0", "#E8FFE0", tam=1.5, periodo=9, alfa=0.3),
                            emissor("BRILHO", 20, 0, 100, 1024, 380, "#C8FFA0", tam=1.4, periodo=6)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#C8D0C0", n=3, alfa=0.5, seed=5, periodo=44),
                        vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=100, cor="#1A2A2A", n=3, alfa=1.0, seed=6)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_D, luz=("#D8FFB0", "#143018"),
                emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#E8FFA0", tam=1.4, periodo=6),
                           emissor("VAGALUME", 8, 24, 160, 1000, 380, "#E8FF90", "#A0FF80", tam=1.4, periodo=12)],
                vivos=[vivo("FEIXE", "FUNDO", 320, 130, a=100, b=210, cor="#FFF8C0", n=1, alfa=0.28, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_D, luz=("#FFF4C0", "#143018"),
                 emissores=[emissor("FOLHA", 14, 0, 0, 1024, 200, "#4AA048", "#A8E070", tam=2.0, periodo=10),
                            emissor("VAGALUME", 12, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True),
                            emissor("BRILHO", 30, 0, 80, 1024, 380, "#FFF0A0", tam=1.5, periodo=6)],
                 vivos=[vivo("FEIXE", "FUNDO", 150, 0, a=70, b=340, cor="#FFF0A0", n=1, alfa=0.3, seed=2),
                        vivo("FEIXE", "FUNDO", 460, 0, a=80, b=340, cor="#FFF0A0", n=1, alfa=0.26, seed=3),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#F4FFF0", n=3, alfa=0.7, seed=5, periodo=40)]),
}


from props_final import aplicar_final
import props_final_temas
aplicar_final(AMBIENTES, "slime_classico")
