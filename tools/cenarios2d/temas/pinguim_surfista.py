"""Tema PINGUIM SURFISTA: praia tropical, ondas, quiosque.  Trabalho = galpao de pranchas (oficina); Lazer = praia com onda grande, palmeiras e guarda-sol;
Casa = cabana de praia com rede e janela para o mar; Comer = quiosque de palha com balcao de sucos."""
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

NOME = "Pinguim Surfista"
PAL = dict(pedra="#c8b088", pedra_claro="#e8d8b0", piso="#e8d4a0", madeira="#8a5a30", metal="#8a98a8", ouro="#f0c040",
           luz="#fff0c0", luz2="#ffb060", tecido="#ff5a4a", neblina="#f4e8c0", folha="#2a8a4a")


def _ceu_praia(c, seed=3, sol=True, ilha=True):
    ceus.degrade(c, [(0, "#2a8ae0"), (160, "#5ab8f0"), (300, "#a8e0f8"), (448, "#d8f4f8")])
    ceus.nuvens(c, [(100, 70, 70, 20, "#ffffff"), (320, 100, 90, 22, "#ffffff"), (470, 50, 40, 12, "#ffffff")], seed=seed)
    if sol:
        ceus.astro(c, 400, 70, 26, "#fff4a0", brilho=0.9, seed=2)
    if ilha:
        ceus.silhueta(c, 372, 30, 32, "#4a9a8a", "#3a8a7a", haze=0.55, haze_cor="#d8f4f8", seed=51)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x, sgn in ((20, 1), (1260, -1)):
        for k in range(5):
            a = 0.3 + k * 0.3
            ex = x + sgn * (50 + k * 40); ey = 20 + k * 36
            c.L.paint(line([(x - sgn * 20, -10), ((x + ex) / 2, -20 + k * 10), (ex, ey)], 12 - k), hx("#14602c"), ld=(0, -1), tones=3)
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 8), hx("#fff4c0"), rng.uniform(0.1, 0.26))


# ------------------------------------------------------------------------------------------------ TRABALHO: galpao de pranchas
def t_longe(c):
    _ceu_praia(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#8a5a32", larg=20, seed=5)
    arq.janela(c, 330, 50, 210, 130, "retangular", cor="#5a3a20", vidro=None)
    # pranchas na parede
    cols = [("#ff7a3a", "#fff0a0"), ("#3ad8e8", "#ffffff"), ("#ff5a8a", "#ffe04a"), ("#8aff7a", "#ffffff"), ("#c07aff", "#ffe04a")]
    for i, x in enumerate((70, 130, 520, 580, 640)):
        co = cols[i % 5]
        L.paint(poly([(x, 50), (x + 30, 76), (x + 28, 256), (x + 14, 284), (x, 258)]), hx(co[0]), ld=(-0.7, -0.3), tones=4)
        L.fill(line([(x + 14, 62), (x + 14, 272)], 3), hx(co[1]))
    lanterna_papel(c, 250, 90, 9, "#ffd890", fio=90, forca=0.4)
    lanterna_papel(c, 470, 90, 9, "#ffd890", fio=90, forca=0.4)
    friso(c, 8, 15, "#5a3a20", "#ffd04a", 22, "onda")
    pegboard(c, 178, 150, 300, 240, "#7a5a3a", ("martelo", "chave", "serra", "alicate"), seed=3)
    prateleira(c, 336, 262, 120, ("#ff7a3a", "#3ad8e8", "#ffe04a", "#ff5a8a"), "#5a3a20", seed=3, tipo="frascos")
    prateleira(c, 336, 296, 120, ("#e8d8b0", "#c8a070"), "#5a3a20", seed=4, tipo="caixas")
    quadro_arte(c, 690, 90, 54, 44, "sol", "#5a3a20", ("#ffb04a", "#ff7a5a", "#3a90c8"), seed=2)
    cabides(c, 680, 170, 4, 18, ("#ff7a3a", "#3ad8e8", "#ff5a8a", "#58a050"), "#5a3a20")
    bandeirola(c, 20, 330, 30, 14, ("#ff7a3a", "#3ad8e8", "#ffe04a", "#ff5a8a"), 12)
    bandeirola(c, 450, 740, 30, 14, ("#ff7a3a", "#3ad8e8", "#ffe04a", "#ff5a8a"), 12)
    luz_janela(c, 395, 130, "#fff4c8", 160, 0.45)
    sombra_parede(c, 0, 345, 0.3, (30, 16, 6))
    arq.rodape(c, 322, 345, "#5a3a20")
    arq.viga_teto(c, h=16, cor="#5a3a20", passo=120, larg=10)


def t_chao(c):
    chaos.tabuas(c, "#b08850", seed=4, tile=280)
    c.L.paint(ell(300, 405, 150, 22), hx("#b89860"), ld=(0, -1), tones=3, grain=0.3, seed=2)   # areia entrando
    c.L.paint(ell(960, 420, 90, 12), hx("#b89860"), ld=(0, -1), tones=3, grain=0.3, seed=3)
    tapete_listras(c, 400, 430, 620, 800, ("#ff7a3a", "#ffffff", "#3ad8e8", "#ffffff"), 12, "#ffffff", seed=3)
    desgaste_piso(c, "#2a1608", 70, 350, 440, seed=4, rachaduras=2, manchas="#f0e0b0")
    for x, y in ((220, 412), (420, 430), (880, 404)):
        concha(c, x, y, 5); 
    estrela_mar(c, 500, 436, 6)


def t_meio(c):
    L = c.L
    ty = bancada(c, 190, GY, 200, 48, "#c8a070", "#7a5230")
    frasco(c, 130, ty, 18, "#ff7a3a", "tubo"); frasco(c, 150, ty, 14, "#3ad8e8", "tubo")
    L.paint(poly([(190, ty - 4), (260, ty - 12), (262, ty - 6), (192, ty + 2)]), hx("#ff7a3a"), ld=(-0.5, -1), tones=3)   # prancha em reparo
    prancha(c, 330, GY, 100, "#3ad8e8", "#ffffff", 0.14)
    prancha(c, 366, GY, 110, "#ff5a8a", "#ffe04a", 0.1)
    barril(c, 770, GY + 2, 30, 40, "#8a5a30")
    L.paint(poly([(820, GY), (835, GY - 40), (900, GY - 40), (915, GY)]), hx("#ff7a3a"), ld=(-0.5, -1), tones=3)      # caixote de cera
    cadeira_praia(c, 960, GY, "#3a90e0")
    boia(c, 640, GY - 18, 14)
    caneca(c, 120, ty - 2, "#ffd04a"); papeis(c, 100, ty - 2, 2, seed=3)
    isopor(c, 700, GY + 2, 36, 24)
    vaso_planta(c, 40, GY + 2, 34, "#b0623a", "#3a9a4a", "folhas", 3)
    coco(c, 560, GY + 4); coco(c, 580, GY + 6)
    pinguinhos(c, 470, 500, GY + 6, 2, 1.1, seed=3)
    caixa_suprimentos(c, 880, GY + 4, 32, 24, "#c89050", "#ff7a3a", 2)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: praia com onda
def l_longe(c):
    _ceu_praia(c, 5)


def l_fundo(c):
    L = c.L
    mar(c, 215, 346, ("#5ae8f0", "#1a9ad0", "#0a58a0"), seed=3)
    onda_grande(c, 420, 346, 250, 100, "#2ab8e0")
    L.paint(poly([(0, 346), (0, 330), (240, 336), (768, 344), (768, 346)]), hx("#f0dca8"), ld=(0, -1), tones=3)
    pier(c, 0, 240, 318, 28)
    veleiro(c, 560, 262, 60); veleiro(c, 120, 244, 40, "#ffe8a0", "#3a90e0")
    pinguinhos(c, 20, 220, 316, 3, 0.7, seed=2)
    for x, inc in ((60, 14), (700, -14)):
        palmeira(c, x, 346, 150, inc=inc, seed=int(x))
    quiosque(c, 560, 346, 120, 80, "#8a5a30", "#d8b050", "#c89050", "#ff5a4a")
    ceus.silhueta(c, 218, 8, 20, "#3a9a8a", "#2a8a7a", haze=0.5, haze_cor="#d8f4f8", seed=52, y_end=222)


def l_chao(c):
    chao_liso(c, "#e8d4a0", "#c8a870", seed=7, amp=12, rim="#fff4d0", linhas=("#b89050", 70), pontos=("#fffbe8", 180), ruido=0.2)
    for k in range(5):
        pts = [(t, 310 + 8 * k + np.sin(t / 40 + k) * 3) for t in range(0, 1024, 16)]
        c.L.shade_add(line(pts, 1) & (pix.YY >= 300), hx("#a88850"), 0.25)
    pegadas(c, 100, 500, 410, "#a88850", 16, seed=4, tam=3.2)
    for x, y in ((180, 430), (420, 440), (700, 424), (860, 438)):
        estrela_mar(c, x, y, 6) if x % 2 else concha(c, x, y, 6)


def l_meio(c):
    L = c.L
    sol_fonte(c)
    palmeira(c, 80, GY + 4, 230, "#8a6a40", "#1f7a3a", "#4ab058", 24, seed=3)
    guarda_sol(c, 760, GY, 110, "#ff5a4a", "#fff4e0", 80)
    cadeira_praia(c, 740, GY + 2, "#3a90e0"); cadeira_praia(c, 800, GY + 2, "#ff7a3a")
    prancha(c, 300, GY + 2, 100, "#ff7a3a", "#fff0a0", 0.16)
    prancha(c, 340, GY + 2, 96, "#3ad8e8", "#ffffff", 0.1)
    rock(L, 560, GY + 10, 18, 9, "#c8b088", 3)
    boia(c, 900, GY - 8, 13)
    palmeira(c, 960, GY + 4, 190, "#8a6a40", "#1f7a3a", "#4ab058", -22, seed=8)
    castelo_areia(c, 420, GY + 6, 60)
    braseiro(c, 860, GY + 2, 30, "#ffb060")
    rede_volei(c, 610, GY + 4, 110, 64)
    pinguinhos(c, 650, 700, GY + 8, 2, 1.1, seed=5)
    isopor(c, 700, GY + 6, 34, 22); coco(c, 860, GY + 6)
    vaso_planta(c, 180, GY + 4, 30, "#b0623a", "#3a9a4a", "folhas", 3)
    moita(c, 540, GY + 4, 44, 24, "#2a8a4a", "#58c068", None, 3)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: cabana de praia
def c_longe(c):
    _ceu_praia(c, 7, sol=False)


def c_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#c8a068", larg=22, seed=7)
    arq.janela(c, 290, 60, 230, 190, "retangular", cor="#7a5230", vidro=None)
    arq.janela(c, 60, 100, 220, 70, "redonda", cor="#7a5230", vidro=None)
    # rede e quadros
    L.paint(poly([(540, 120), (700, 120), (690, 170), (550, 170)]), hx("#f0e0c0"), ld=(0, -1), tones=3)
    L.fill(line([(540, 120), (700, 120)], 2), hx("#8a5a30"))
    for k in range(5):
        L.fill(line([(556 + k * 28, 124), (556 + k * 28, 166)], 1), hx("#c8a068"))
    lanterna_papel(c, 230, 90, 9, "#ffd890", fio=90, forca=0.4)
    lanterna_papel(c, 500, 90, 9, "#ffd890", fio=90, forca=0.4)
    friso(c, 8, 15, "#7a5230", "#fff0a0", 20, "ponto")
    quadro_arte(c, 180, 60, 48, 40, "sol", "#7a5230", ("#ffb04a", "#ff7a5a", "#3a90c8"), seed=3)
    quadro_arte(c, 690, 70, 46, 56, "retrato", "#7a5230", ("#3a90c8", "#e8f4ff", "#2a3240"), seed=4)
    prateleira(c, 520, 210, 110, ("#f8d8d0", "#ff7a5a", "#3ad8e8", "#ffe04a"), "#7a5230", seed=5, tipo="frascos")
    prateleira(c, 640, 250, 100, ("#c04a3a", "#3a7ac0", "#e8c050"), "#7a5230", seed=6)
    cabides(c, 20, 140, 3, 18, ("#ff7a3a", "#3ad8e8", "#ffe04a"), "#7a5230")
    luzinhas(c, 240, 700, 22, 14, ("#ffd890", "#ffb870", "#fff0c0"), 16, 0.12)
    luz_janela(c, 385, 150, "#fff4c8", 170, 0.45)
    luz_janela(c, 95, 160, "#fff4c8", 100, 0.3)
    sombra_parede(c, 0, 345, 0.25, (30, 16, 6))
    arq.rodape(c, 322, 345, "#7a5230")


def c_chao(c):
    chaos.tabuas(c, "#a87c48", seed=8, tile=300)
    c.L.paint(ell(520, 404, 220, 28), hx("#b89860"), ld=(0, -1), tones=3, grain=0.3, seed=3)
    tapete_trancado(c, 180, 414, 90, 16, ("#ff7a5a", "#fff0a0", "#3ad8e8"), 4, seed=3)
    tapete_trancado(c, 850, 416, 80, 14, ("#3ad8e8", "#ffffff", "#ff5a8a"), 4, seed=5)
    desgaste_piso(c, "#2a1608", 60, 350, 440, seed=7, rachaduras=2, manchas="#f0e0b0")
    for x, y in ((420, 434), (600, 430)):
        concha(c, x, y, 5)


def c_meio(c):
    L = c.L
    # rede de dormir entre dois postes
    for x in (90, 330):
        L.paint(rect(x - 4, GY - 90, x + 4, GY + 2), hx("#7a5230"), ld=(-1, 0), tones=3)
    L.paint(poly([(94, GY - 80), (326, GY - 80), (290, GY - 40), (240, GY - 28), (180, GY - 26), (130, GY - 40)]), hx("#ff7a5a"), ld=(0, -1), tones=4, grain=0.2, seed=2)
    for k in range(6):
        L.shade_add(line([(110 + k * 34, GY - 78), (130 + k * 28, GY - 34)], 1), (255, 240, 200), 0.3)
    prancha(c, 600, GY, 120, "#ff5a8a", "#ffe04a", 0.08)
    ty = mesa(c, 760, GY, w=110, h=34, tampo="#c8a068", perna="#7a5230")
    jarra(c, 740, ty - 2, 16, "#3ad8e8"); fruta(c, 780, ty + 2, 5, "#ffa030", "#3a8a3a")
    cadeira(c, 850, GY + 2, -1, "#7a5230", 54)
    bau(c, 930, GY + 2, 44, 28, cor="#7a5230", metal="#d8b04a")
    vaso_planta(c, 40, GY + 4, 34, "#b0623a", "#3a9a4a", "folhas", 4)
    vaso_planta(c, 450, GY + 4, 26, "#b0623a", "#ff8ab0", "flor", 5)
    coco(c, 560, GY + 6); caneca(c, 720, ty - 2, "#ffd04a")
    pinguinhos(c, 700, 730, GY + 8, 1, 1.15, seed=4)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: quiosque
def m_longe(c):
    _ceu_praia(c, 9)


def m_fundo(c):
    L = c.L
    mar(c, 225, 346, ("#5ae8f0", "#1a9ad0", "#0a58a0"), seed=5)
    L.paint(poly([(0, 346), (0, 334), (300, 340), (768, 344), (768, 346)]), hx("#f0dca8"), ld=(0, -1), tones=3)
    pier(c, 440, 768, 322, 26)
    veleiro(c, 300, 262, 50)
    pinguinhos(c, 460, 700, 320, 4, 0.7, seed=3)
    palmeira(c, 120, 346, 140, inc=-12, seed=9); palmeira(c, 660, 346, 150, inc=14, seed=10)
    ceus.silhueta(c, 228, 8, 18, "#3a9a8a", "#2a8a7a", haze=0.5, haze_cor="#d8f4f8", seed=53, y_end=232)


def m_chao(c):
    chao_liso(c, "#e8d4a0", "#c8a870", seed=9, amp=10, rim="#fff4d0", linhas=("#b89050", 70), pontos=("#fffbe8", 180), ruido=0.2)
    pegadas(c, 380, 560, 412, "#a88850", 9, seed=6, tam=3.2)
    tapete_listras(c, 396, 432, 40, 160, ("#ff5a4a", "#ffffff"), 10, "#ffffff", seed=2)
    for x, y in ((300, 432), (640, 440), (900, 430)):
        concha(c, x, y, 5)
    estrela_mar(c, 480, 438, 6, "#ffa05a")


def m_meio(c):
    L = c.L
    sol_fonte(c)
    quiosque(c, 740, GY + 4, 300, 190, "#8a5a30", "#d8b050", "#c89050", "#ff5a4a")
    for x in (560, 640):
        L.paint(rect(x - 11, GY - 28, x + 11, GY - 22), hx("#ff5a4a"), ld=(0, -1), tones=3)
        L.paint(rect(x - 2, GY - 22, x + 2, GY), hx("#8a5a30"), ld=(-1, 0), tones=2)
    guarda_sol(c, 200, GY, 104, "#3ad8e8", "#ffffff", 76)
    ty = mesa(c, 200, GY + 2, w=90, h=32, tampo="#c8a068", perna="#7a5230")
    calice(c, 180, ty + 1, "#ffa030", "#ff7a2a"); calice(c, 220, ty + 1, "#ff5a8a", "#ff5a8a")
    cadeira_praia(c, 100, GY + 2, "#ff7a3a"); cadeira_praia(c, 310, GY + 2, "#3a90e0")
    prancha(c, 360, GY, 96, "#8aff7a", "#ffffff", 0.14)
    boia(c, 960, GY - 6, 12)
    bandeirola(c, 560, 1000, 40, 16, ("#ff5a4a", "#ffe04a", "#3ad8e8", "#ffffff"), 14)
    luzinhas(c, 600, 880, GY - 150, 8, ("#fff0c0", "#ffd890"), 12, 0.12)
    isopor(c, 420, GY + 4, 38, 24, "#3a90e0"); coco(c, 460, GY + 6); coco(c, 476, GY + 7)
    pinguinhos(c, 150, 180, GY + 10, 2, 1.1, seed=7)
    braseiro(c, 600, GY + 4, 28, "#ffb060"); braseiro(c, 990, GY + 4, 28, "#ffb060")
    fruta(c, 700, GY - 36, 5, "#ffa030", "#3a8a3a"); fruta(c, 712, GY - 36, 5, "#e8e04a", "#3a8a3a")
    vaso_planta(c, 40, GY + 4, 30, "#b0623a", "#3a9a4a", "folhas", 5)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_D = ("#2A8AE0", "#D8F4F8")
_L = ("#FFF4C0", "#1A4A7A")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_D, luz=("#FFF0C0", "#4A3220"),
                    emissores=[emissor("BRILHO", 24, 0, 60, 1024, 370, "#FFF0C0", tam=1.4, periodo=6)],
                    vivos=[vivo("FEIXE", "FUNDO", 330, 50, a=110, b=290, cor="#FFF4C0", n=1, alfa=0.3, seed=3),
                           vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=90, cor="#3A4A5A", n=3, alfa=1.0, seed=4)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_D, luz=_L,
                 emissores=[emissor("BRILHO", 40, 0, 120, 1024, 390, "#FFFFFF", tam=1.5, periodo=5),
                            emissor("VENTO", 8, 0, 140, 1024, 340, "#FFFFFF", tam=1.0, periodo=8, alfa=0.4)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=5, periodo=40),
                        vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A4A5A", n=4, alfa=1.0, seed=6),
                        vivo("CRISTAL", "FUNDO", 0, 230, a=768, b=110, cor="#FFFFFF", n=24, alfa=0.8, seed=7)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_D, luz=("#FFF0C0", "#4A3220"),
                emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFF0C0", tam=1.3, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 290, 60, a=130, b=290, cor="#FFF4C0", n=1, alfa=0.3, seed=3),
                       vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=8, periodo=40)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_D, luz=_L,
                 emissores=[emissor("BRILHO", 36, 0, 120, 1024, 390, "#FFFFFF", tam=1.5, periodo=5),
                            emissor("FOLHA", 8, 0, 0, 1024, 200, "#4AB058", "#8AE070", tam=2.0, periodo=10)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#2A4A5A", n=3, alfa=1.0, seed=9),
                        vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=10, periodo=40),
                        vivo("CRISTAL", "FUNDO", 0, 235, a=768, b=110, cor="#FFFFFF", n=22, alfa=0.8, seed=11)]),
}
