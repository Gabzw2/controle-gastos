"""Tema PINGUIM NOEL: oficina de presentes e vila nevada.  Trabalho = oficina do papai com esteira de presentes e engrenagens; Lazer = vila nevada a noite com casinhas
acesas e trenó; Casa = sala com lareira, meias e arvore; Comer = salao da ceia com mesa farta e guirlandas."""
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

NOME = "Pinguim Noel"
PAL = dict(pedra="#7a6a5a", pedra_claro="#b8a890", piso="#8a5a3a", madeira="#7a4a2a", metal="#c8a040", ouro="#f0c040",
           luz="#ffe0a0", luz2="#ffb060", tecido="#c03a3a", neblina="#3a2a2a", folha="#2a7a3a")
VERM = "#c8322e"; VERDE = "#2a7a3a"; OURO = "#f0c040"


def _noite_nevada(c, seed=3, lua=True):
    ceus.degrade(c, [(0, "#0a1038"), (160, "#1a2a68"), (300, "#4a6ab0"), (448, "#a8c0e0")])
    ceus.estrelas(c, 160, 260, ("#ffffff", "#fff4c8"), grandes=5, seed=seed)
    if lua:
        ceus.astro(c, 90, 90, 26, "#fff8e0", brilho=0.6, seed=2)
    ceus.silhueta(c, 340, 60, 40, "#4a6aa0", "#3a5a90", haze=0.4, haze_cor="#a8c0e0", seed=71, rim="#dfeaff", rim_k=0.4)
    ceus.arvores_silh(c, 380, "#1e4a5a", n=16, h=(50, 110), larg=(18, 30), tipo="pinheiro", seed=4, topo="#e8f4ff")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (30, 1250):
        c.L.paint(rect(x - 28, 0, x + 28, 460), hx("#5a1a1a"), ld=(0.6, -0.3), tones=4)
    for x0 in (60, 500, 900):
        guirlanda(c, x0, x0 + 300, 8, 30, "#1f6a30", n=9)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#ffe0a0"), rng.uniform(0.1, 0.26))


# ------------------------------------------------------------------------------------------------ TRABALHO: oficina de presentes
def t_longe(c):
    _noite_nevada(c)


def t_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#8a5a32", larg=18, seed=3)
    arq.janela(c, 330, 70, 210, 80, "arco", cor="#5a3a20", vidro=None)
    engrenagem(c, 120, 120, 44, "#c8a040", 12, 0.3)
    engrenagem(c, 190, 160, 28, "#a07820", 10, 0.3, 0.2)
    engrenagem(c, 610, 110, 40, "#c8a040", 12, 0.3)
    engrenagem(c, 670, 170, 24, "#a07820", 8, 0.3, 0.4)
    for x in (230, 500):                  # prateleiras de brinquedos
        L.paint(rect(x, 190, x + 90, 196), hx("#5a3a20"), ld=(0, -1), tones=3)
        for k in range(4):
            L.paint(rect(x + 6 + k * 21, 160, x + 22 + k * 21, 190), hx(("#d83a3a", "#3a8ad8", "#e8c040", "#3aa84a")[k]), ld=(-0.5, -1), tones=3)
        L.paint(rect(x, 250, x + 90, 256), hx("#5a3a20"), ld=(0, -1), tones=3)
        for k in range(3):
            L.paint(ell(x + 16 + k * 28, 238, 11, 12), hx(("#e87aa8", "#58c8e0", "#f0c040")[k]), ld=(-0.5, -0.8), tones=3)
    guirlanda(c, 0, 768, 24, 22, "#1f6a30", n=16)
    friso(c, 36, 44, "#5a3a20", "#f0c040", 20, "dente")
    pegboard(c, 240, 78, 330, 140, "#7a5a3a", ("martelo", "serra", "chave"), seed=3)
    relogio_parede(c, 440, 64, 12, "#f4f0e0", "#c03a3a")
    quadro_arte(c, 600, 215, 50, 34, "estrelas", "#5a3a20", ("#1a2a68", "#4a6ab0", "#ffe0a0"), seed=4)
    cabides(c, 700, 170, 3, 20, ("#c8322e", "#2a7a3a", "#c8322e"), "#5a3a20")
    prateleira(c, 40, 262, 110, ("#d83a3a", "#3a8ad8", "#e8c040"), "#5a3a20", seed=3, tipo="caixas")
    lanterna_papel(c, 200, 100, 9, "#ffd890", fio=76, forca=0.4); lanterna_papel(c, 470, 110, 9, "#ffd890", fio=86, forca=0.4)
    luz_janela(c, 370, 150, "#aac8ff", 140, 0.3)
    sombra_parede(c, 0, 345, 0.25, (30, 12, 8))
    arq.rodape(c, 322, 345, "#5a3a20")


def t_chao(c):
    chaos.tabuas(c, "#9a6a3a", seed=4, tile=280)
    tapete_listras(c, 400, 432, 420, 700, ("#c8322e", "#f4f0e8", "#2a7a3a", "#f4f0e8"), 14, "#f4f0e8", seed=2)
    desgaste_piso(c, "#2a1608", 60, 350, 440, seed=4, rachaduras=2, manchas="#c8322e")
    for k in range(8):
        c.L.fill(ell(c.rng.uniform(40, 980), c.rng.uniform(360, 440), 1.5, 1.5), hx(("#ffffff", "#f0c040", "#c8322e")[k % 3]))   # confete e brilhos


def t_meio(c):
    L = c.L
    # esteira de presentes
    L.paint(rect(60, GY - 20, 400, GY - 8), hx("#4a4a58"), ld=(0, -1), tones=3)
    for k in range(9):
        L.fill(ell(70 + k * 40, GY - 14, 4, 4), hx("#8a8a98"))
    for dx in (80, 240, 380):
        L.paint(rect(dx - 4, GY - 8, dx + 4, GY + 2), hx("#3a3a48"), ld=(-1, 0), tones=2)
    for x, col, w in ((110, "#d83a3a", 26), (180, "#3a8a4a", 30), (260, "#4a8ad8", 24), (330, "#e8c040", 28)):
        presente(c, x, GY - 20, w, 22, col, "#ffffff" if col != "#e8c040" else "#d83a3a")
    arvore_natal(c, 800, GY + 2, 170)
    for k, col in enumerate(("#d83a3a", "#3a8a4a", "#4a8ad8", "#e8c040")):
        presente(c, 730 + k * 28 + (k % 2) * 6, GY + 2, 24, 20 + (k % 2) * 4, col, "#ffffff")
    ty = mesa(c, 560, GY, w=110, h=36, tampo="#a8783a", perna="#5a3a20")
    pergaminho(c, 540, ty - 1, 24); tigela(c, 590, ty - 1, 12, "#c03a3a", "#f0c040")
    barril(c, 960, GY + 2, 30, 40, "#7a4a2a")
    saco_dinheiro(c, 420, GY + 2, 40, "#c8322e", "#f0c040")
    caneca(c, 600, ty - 1, "#f4f0e8"); papeis(c, 515, ty - 1, 2, seed=2)
    pinguinhos(c, 470, 500, GY + 8, 2, 1.1, seed=3)
    vaso_planta(c, 40, GY + 2, 30, "#b0623a", "#c8322e", "flor", 4)
    presente(c, 990, GY + 2, 22, 18, "#3a8ad8", "#ffffff")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: vila nevada
def l_longe(c):
    _noite_nevada(c, 5)


def l_fundo(c):
    L = c.L
    for x, w, h, p in ((90, 96, 96, "#a05a3a"), (240, 120, 110, "#7a8ac0"), (520, 112, 104, "#c0803a"), (670, 100, 96, "#a05a3a")):
        casinha(c, x, 312, w, h, p, "#f4f8ff")
    pinheiro_nevado(c, 380, 312, 110, "#1e5a3a", seed=2); pinheiro_nevado(c, 420, 312, 86, "#1e5a3a", seed=3)
    lanterna_pedra(c, 460, 312, 40, "#8a6a40", "#ffd070", 0.4)
    luzinhas(c, 20, 740, 150, 28, ("#ff4a4a", "#ffe04a", "#4ac8ff", "#58d870"), 24, 0.12)
    pinguinhos(c, 320, 400, 330, 4, 0.8, seed=2)
    grade(c, 600, 768, 300, 330, "#6a5a40", 12, 2); grade(c, 0, 80, 300, 330, "#6a5a40", 12, 2)
    luz_janela(c, 384, 160, "#aac8ff", 160, 0.25)


def l_chao(c):
    chao_liso(c, "#9ab0d8", "#5a74a8", seed=7, amp=12, rim="#e8f0ff", ruido=0.22, linhas=("#4a68a0", 70), pontos=("#e8f0ff", 220))
    chaos.pedras_caminho(c, 408, 40, 984, 80, "#b8c4d8", seed=4)
    for off in (0, 8):
        pts = [(160 + t * 14, 428 + off + np.sin(t / 6) * 3) for t in range(0, 36)]
        c.L.shade_add(line(pts, 1) & (pix.YY >= 340), hx("#3a5488"), 0.5)
    pegadas(c, 300, 480, 412, "#4a68a0", 10, seed=3)
    for x, y, w in ((230, 380, 90), (700, 430, 100)):
        monte_neve(c, x, y, w, 12, "#aac0e4", "#5a74a8", seed=x)


def l_meio(c):
    L = c.L
    treno(c, 110, GY + 4, 120)
    arvore_natal(c, 800, GY + 4, 220)
    for k, col in enumerate(("#d83a3a", "#3a8a4a", "#4a8ad8")):
        presente(c, 740 + k * 30, GY + 4, 26, 20 + k * 2, col, "#ffffff")
    boneco_natal(c, 280, GY, 84)
    lanterna_pedra(c, 640, GY, 56, "#8a6a40", "#ffd070", 0.45)
    pinheiro_nevado(c, 940, GY, 120, "#1e5a3a", seed=7)
    bloco_gelo(c, 450, GY + 2, 34, 26, seed=3)
    pinguinhos(c, 540, 600, GY + 8, 4, 1.1, seed=4)
    boneco_natal(c, 880, GY, 70)
    caixa_suprimentos(c, 60, GY - 40, 20, 14, "#c8322e", "#f0c040", 2)
    c.ilumina(640, GY - 40, 60, "#ffd070", 0.35, "PULSO", prof=40, tremor=0.2, glow=0.4)
    moita(c, 360, GY + 2, 34, 20, "#1f6a30", "#2a8a40", "#ff4a4a", 2)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: sala com lareira
def c_longe(c):
    _noite_nevada(c, 7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#8a2a2a", "#5a1a1a", seed=4, ruido=0.25, listras=14)
    arq.janela(c, 520, 70, 220, 100, "retangular", cor="#f4f0e0", vidro=None)
    arq.janela(c, 90, 90, 220, 80, "arco", cor="#f4f0e0", vidro=None)
    for x, y in ((250, 70), (300, 90), (350, 70)):
        meia_natal(c, x, y, "#2a7a3a" if x == 300 else "#d83a3a")
    L.paint(rect(230, 62, 380, 66), hx("#5a3a20"), ld=(0, -1), tones=3)
    guirlanda(c, 0, 768, 20, 24, "#1f6a30", n=16)
    friso(c, 36, 44, "#5a3a20", "#f0c040", 20, "dente")
    quadro_arte(c, 410, 120, 56, 44, "paisagem", "#f0c040", ("#1a2a68", "#e8f0ff", "#4a6ab0"), seed=3)
    quadro_arte(c, 260, 150, 44, 56, "retrato", "#f0c040", ("#8a2a2a", "#e8c8a0", "#2a3240"), seed=4)
    relogio_parede(c, 450, 220, 13, "#f4f0e0", "#f0c040")
    prateleira(c, 310, 255, 100, ("#d83a3a", "#3a8a4a", "#e8c040", "#f4f0e8"), "#5a3a20", seed=5, tipo="frascos")
    cabides(c, 640, 190, 2, 20, ("#c8322e", "#2a7a3a"), "#5a3a20")
    luzinhas(c, 20, 740, 54, 20, ("#ff4a4a", "#ffe04a", "#4ac8ff", "#58d870"), 24, 0.12)
    luz_janela(c, 570, 150, "#aac8ff", 130, 0.25); luz_janela(c, 130, 170, "#aac8ff", 100, 0.2)
    sombra_parede(c, 0, 345, 0.25, (30, 8, 8))
    arq.rodape(c, 322, 345, "#5a3a20")


def c_chao(c):
    chaos.tabuas(c, "#8a5a32", seed=5, tile=300)
    tapete_borda_tema(c, 346, 438, 260, 760, "#2a6a3a", "#f0c040", "flocos", "#f4f0e8", 40, seed=3, franja="#f4e8c0")
    tapete_trancado(c, 100, 416, 70, 14, ("#c8322e", "#f4f0e8"), 4, seed=4)
    desgaste_piso(c, "#2a1608", 50, 350, 440, seed=5, rachaduras=2)


def c_meio(c):
    L = c.L
    arvore_natal(c, 110, GY + 4, 200)
    for k, col in enumerate(("#d83a3a", "#4a8ad8", "#e8c040")):
        presente(c, 190 + k * 30, GY + 4, 26, 20 + 2 * k, col, "#ffffff")
    lareira_natal(c, 560, 345, 170, 140)
    cama(c, 860, GY + 4, 140, estrutura="#7a4a2a", colcha="#c03a3a", travesseiro="#fff8e8", altura=36, dossel=False)
    banco(c, 340, GY + 2, 60, "#7a4a2a")
    tigela(c, 340, GY - 24, 14, "#c03a3a", "#f0c040")
    pilha_livros(c, 980, GY, 4, 26, seed=3)
    abajur(c, 790, GY - 36, 24, "#ffd890", "#7a4a2a", 0.35)
    caneca(c, 360, GY - 22, "#f4f0e8"); caneca(c, 330, GY - 22, "#c8322e")
    vaso_planta(c, 440, GY + 2, 28, "#b0623a", "#c8322e", "flor", 3)
    pinguinhos(c, 640, 690, GY + 8, 2, 1.15, seed=3)
    presente(c, 970, GY + 2, 24, 20, "#3a8ad8", "#ffffff")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: ceia
def m_longe(c):
    _noite_nevada(c, 9)


def m_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#8a4a3a", bloco=14, seed=7, escurece_topo=0.4)
    for x in (110, 600):
        arq.janela(c, x, 60, 220, 70, "gotica", cor="#f4f0e0", vidro=None)
    arq.arco(c, 384, 345, 100, 230, cor="#f0c040", interior="#3a1a1a", espessura=10)
    for x in (40, 700):
        estandarte(c, x, 30, 26, 110, "#c8322e", "#f0c040", "estrela")
    guirlanda(c, 0, 768, 22, 28, "#1f6a30", n=16)
    guirlanda(c, 100, 668, 60, 20, "#2a8a40", n=10)
    friso(c, 36, 44, "#5a3a20", "#f0c040", 20, "dente")
    quadro_arte(c, 160, 130, 46, 58, "retrato", "#f0c040", ("#8a2a2a", "#e8c8a0", "#2a3240"), seed=3)
    quadro_arte(c, 560, 130, 46, 58, "retrato", "#f0c040", ("#2a5a3a", "#e8c8a0", "#2a3240"), seed=4)
    relogio_parede(c, 384, 40, 12, "#f4f0e0", "#f0c040")
    prateleira(c, 30, 250, 100, ("#d83a3a", "#3a8a4a", "#e8c040"), "#5a3a20", seed=5, tipo="frascos")
    prateleira(c, 640, 250, 100, ("#f4f0e8", "#c8322e", "#e8c040"), "#5a3a20", seed=6, tipo="caixas")
    luz_janela(c, 145, 150, "#aac8ff", 120, 0.25); luz_janela(c, 635, 150, "#aac8ff", 120, 0.25)
    for x in (230, 540):
        lustre(c, x, 100, 24, "#f0c040", "#ffd070", 4, 100, "CHAMA")
    arq.rodape(c, 322, 345, "#5a3a20")


def m_chao(c):
    chaos.tabuas(c, "#9a6a3a", seed=9, tile=300)
    tapete_borda_tema(c, 346, 438, 40, 984, "#8a1e24", "#f0c040", "estrelas", "#f0c040", 50, seed=4, franja="#f4e8c0")
    desgaste_piso(c, "#2a1608", 50, 350, 440, seed=6, rachaduras=2, manchas="#c8322e")


def m_meio(c):
    L = c.L
    ty = mesa(c, 760, GY + 4, w=300, h=42, tampo="#7a4a2a", perna="#4a2a18", toalha="#f4f0e8")
    for x in (660, 720, 790, 850):
        prato(c, x, ty + 1, 18, "#e8a050", "#ffffff")
    for x in (690, 760, 820):
        calice(c, x, ty + 1, OURO, "#c8322e")
    assado(c, 755, ty + 1, 36)
    bolo(c, 880, ty + 3, 44, 2, ("#c8322e", "#ffffff", "#7a4a2a"), True)
    candelabro(c, 650, ty + 3, 34, 3, OURO)
    arvore_natal(c, 130, GY + 4, 190)
    presente(c, 210, GY + 4, 26, 22, "#4a8ad8", "#ffffff"); presente(c, 240, GY + 4, 22, 18, "#e8c040", "#d83a3a")
    cadeira(c, 560, GY + 2, 1, "#7a4a2a", 62)
    cadeira(c, 950, GY + 2, -1, "#7a4a2a", 62)
    vaso_planta(c, 40, GY + 2, 30, "#b0623a", "#c8322e", "flor", 4)
    vaso_planta(c, 990, GY + 2, 30, "#b0623a", "#2a7a3a", "folhas", 5)
    pinguinhos(c, 480, 520, GY + 8, 2, 1.15, seed=3)
    caneca(c, 640, ty - 1, "#f4f0e8"); barril(c, 330, GY + 2, 28, 36, "#7a4a2a")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_N = ("#0A1038", "#A8C0E0")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_N, luz=("#FFE0A0", "#2A1A10"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFE0A0", "#FFF4C0", tam=1.4, periodo=6),
                               emissor("FAISCA", 8, 60, 330, 400, 360, "#FFD070", "#FFF4C0", tam=1.0, periodo=3)],
                    vivos=[vivo("NEVE", "FUNDO", 330, 70, a=100, b=140, cor="#FFFFFF", n=10, alfa=0.9, seed=3, periodo=6),
                           vivo("CRISTAL", "MEIO", 740, 150, a=120, b=190, cor="#FFE070", n=12, alfa=0.9, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_N, luz=("#FFE0A0", "#0A1440"),
                 emissores=[emissor("BRILHO", 36, 0, 120, 1024, 390, "#FFF4C0", tam=1.5, periodo=5)],
                 vivos=[vivo("NEVE", "MEIO", 0, 0, a=1024, b=392, cor="#FFFFFF", n=48, alfa=0.9, seed=4, periodo=7),
                        vivo("CRISTAL", "MEIO", 740, 130, a=120, b=220, cor="#FFE070", n=14, alfa=0.9, seed=5),
                        vivo("COLUNA", "FUNDO", 100, 300, a=60, b=14, cor="#D8D8E8", n=4, alfa=0.2, seed=6, periodo=6)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_N, luz=("#FFB060", "#2A1010"),
                emissores=[emissor("FAISCA", 14, 490, 280, 630, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                           emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFE0A0", tam=1.3, periodo=6)],
                vivos=[vivo("NEVE", "FUNDO", 520, 70, a=100, b=150, cor="#FFFFFF", n=10, alfa=0.9, seed=3, periodo=6),
                       vivo("CRISTAL", "MEIO", 30, 150, a=170, b=190, cor="#FFE070", n=12, alfa=0.9, seed=2),
                       vivo("COLUNA", "MEIO", 560, 220, a=70, b=14, cor="#9A9A9A", n=5, alfa=0.2, seed=5, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_N, luz=("#FFE0A0", "#2A1010"),
                 emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFE0A0", tam=1.4, periodo=6),
                            emissor("VAPOR", 6, 700, 290, 800, 330, "#FFFFFF", "#F0E8D8", tam=1.1, periodo=4, alfa=0.3)],
                 vivos=[vivo("CRISTAL", "MEIO", 50, 150, a=170, b=190, cor="#FFE070", n=12, alfa=0.9, seed=2),
                        vivo("COLUNA", "MEIO", 755, 330, a=60, b=10, cor="#FFFFFF", n=4, alfa=0.15, seed=5, periodo=5)]),
}
