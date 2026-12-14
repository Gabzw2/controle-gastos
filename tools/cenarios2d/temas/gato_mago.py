"""Tema GATO MAGO: torre do mago e pocoes.  Trabalho = laboratorio arcano com estantes e esfera; Lazer = terraco da torre com ameias, circulo magico e ilhas flutuantes;
Casa = quarto do mago com cama de dossel e lareira; Comer = cozinha de pocoes com caldeirao e ervas penduradas."""

from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, book_rows, rock
from props_cenas_gato_uni import *
from mundo import YH


NOME = "Gato Mago"
PAL = dict(pedra="#3a3a6a", pedra_claro="#5a5a9a", piso="#44447a", madeira="#4a3050", metal="#a0a0d0", ouro="#e8c050",
           luz="#c8a0ff", luz2="#7affc8", tecido="#6a2a9a", neblina="#14142e", folha="#4a9a6a")


def _ceu(c, seed=3, ilhas=True):
    ceus.degrade(c, [(0, "#0a0626"), (170, "#1e1058"), (320, "#3a2090"), (448, "#4a2a80")])
    ceus.nebulosa(c, ["#7a2ac0", "#2a6ad0", "#e04aa0"], 10, 340, seed=seed, forca=0.5, brilho=0.1)
    ceus.estrelas(c, 200, 320, ("#dfe8ff", "#ffe8ff", "#ffffff"), grandes=5, seed=seed)
    if ilhas:
        ceus.ilhas(c, [(110, 150, 40), (400, 100, 54), (330, 270, 30)], cor="#3a2a6a", topo="#5aa070", luz=(0.8, -0.5))
        torres_s = [(396, 8, 36, "ponta"), (410, 10, 22, "plana")]
        ceus.torres(c, torres_s, 98, "#1a1040", janelas="#ffd890")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (70, 1200):
        c.L.paint(rect(x - 30, 0, x + 30, 470), hx("#0e0a24"), ld=(-1, 0), tones=3)
    for x in (300, 960):
        c.L.paint(poly([(x - 12, 0), (x, 70 + (x % 40)), (x + 12, 0)]), hx("#0e0a24"), ld=(-0.5, -1), tones=3)
    for _ in range(36):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(2, 6), hx("#c8a0ff" if rng.random() < .6 else "#7affc8"), rng.uniform(.12, .3))


# ---------------------------------------------------------------------------------------------- TRABALHO
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    arq.parede_pedra(c, 0, 345, cor="#3a3a6a", bloco=14, seed=3, escurece_topo=0.55)
    arq.janela(c, 330, 50, 250, 90, estilo="gotica", cor="#5a5a9a", vidro=None)
    for x in (20, 250, 510, 740): arq.pilastra(c, x, 0, 345, 14, cor="#4a4a8a")
    prateleira_frascos(c, 130, 140, 190, 3, 3); prateleira_frascos(c, 600, 120, 220, 3, 4)
    constelacao(c, [(430, 60), (470, 90), (510, 70)], "#ffe8c0", linhas=True)
    arq.tocha_parede(c, 230, 210, "#7affc8", 0.5, 38, ouro="#8a8ad0"); arq.tocha_parede(c, 520, 210, "#c8a0ff", 0.5, 38, ouro="#8a8ad0")
    arq.rodape(c, 322, 345, "#2a2a58"); arq.teto_escuro(c, 60, 0.5)
def t_chao(c): chaos.lajes(c, "#3a3a7a", tile=92, seed=4); chaos.aneis_runicos(c, (512,), cor="#7affc8", cor2="#e8c050", rx=130, ry=22)
def t_meio(c):
    estante(c, 100, GY + 2, 110, 210, "#4a3050", seed=2, itens=["#6a2a9a", "#2a6a9a", "#9a2a5a", "#c8a84a", "#2a9a6a"])
    ty = mesa(c, 290, GY + 2, w=170, h=38, tampo="#5a3a60", perna="#2a1a30")
    frasco(c, 240, ty, 22, "#7affc8"); frasco(c, 270, ty, 18, "#ff5a8a"); livro_aberto(c, 330, ty - 2, 40, luz="#c8a0ff", forca=0.4); pergaminho(c, 360, ty, 24)
    esfera_armilar(c, 740, GY + 2, 30, "#e8c050", "#c8a0ff")
    caldeirao(c, 880, GY + 4, 28, "#3a3a4a", "#7affc8", fogo=True, forca=0.5)
    pedestal(c, 600, GY + 2, 40, 30, "#4a4a8a"); orbe(c, 600, GY - 50, 11, "#c8a0ff")
    vassoura_rack(c, 970, GY + 2, 110)
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (terraco da torre)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    ceus.silhueta(c, 330, 40, 40, "#1e1258", "#14083a", haze=0.4, haze_cor="#6a3ac0", seed=31)
    ceus.ilhas(c, [(150, 110, 50), (560, 70, 64), (400, 200, 34), (690, 230, 30)], cor="#3a2a6a", topo="#5aa070", cascata="#8ad8ff")
    ceus.torres(c, [(540, 12, 44, "ponta"), (562, 14, 30, "cupula"), (584, 10, 40, "ponta")], 100, "#1a1040", janelas="#ffd890")
    ceus.torres(c, [(40, 26, 160, "ponta"), (80, 20, 120, "ameia"), (660, 30, 190, "cupula")], 345, "#14083a", "#1e1050", janelas="#ffd890")
    ameias(c, 0, 768, 330, 22, "#2a2a5a", 40, 24)
def l_chao(c): chaos.lajes(c, "#4a4a8a", tile=110, seed=6, haze=("#14083a", 0.4, 60)); chaos.aneis_runicos(c, (512,), cor="#7affc8", cor2="#e8c050", rx=170, ry=26)
def l_meio(c):
    telescopio(c, 150, GY + 2, -56, 120, cor="#8a8ad0", ouro="#e8c050")
    cristal_flutuante(c, 330, GY - 110, 36, "#7affc8"); cristal_flutuante(c, 700, GY - 140, 30, "#c8a0ff")
    obelisco(c, 900, GY + 2, 120, 26, "#3a2a7a", "#7affc8")
    banco(c, 780, GY + 4, 70, "#4a3050"); frasco(c, 770, GY - 22, 20, "#ff5a8a")
    estrela_chao(c, 450, GY + 12, 5, "#fff2a0"); estrela_chao(c, 580, GY + 8, 4, "#7affc8")
    caldeirao(c, 250, GY + 4, 20, "#3a3a4a", "#c8a0ff", fogo=False)
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (quarto)
def c_longe(c): _ceu(c, 9, False)
def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#4a2a70", "#2e1a50", seed=3, ruido=0.7)
    for x in range(40, 768, 70):   # estrelas pintadas na parede
        for y in (60 + (x * 7) % 120, 200 + (x * 3) % 60):
            c.L.fill(rect(x, y, x + 1, y + 1), hx("#ffe8a0"))
    arq.janela(c, 580, 60, 260, 80, estilo="arco", cor="#6a4aa0", vidro=None)
    lareira(c, 220, 345, 190, 170, "#ff8030", "#4a4a6a", "BRASA")
    estandarte(c, 420, 30, 26, 120, "#4a1a7a", "#e8c050", "estrela"); estandarte(c, 40, 30, 26, 120, "#4a1a7a", "#e8c050", "lua")
    arq.rodape(c, 322, 345, "#2a1a48"); arq.viga_teto(c, h=16, cor="#1a1030", passo=128, larg=10)
def c_chao(c): chaos.tabuas(c, "#4a3050", seed=3, tile=300); chaos.tapete(c, y0=350, y1=432, x0=180, x1=880, cor="#4a1a7a", borda="#e8c050", faixa="#c8a0ff", losango=("#e8c050", "#2a0a4a"), brilho="#c8a0ff")
def c_meio(c):
    cama(c, 700, GY + 4, 170, estrutura="#4a3050", colcha="#5a2a9a", travesseiro="#e8e0ff", altura=34, dossel=True)
    bau(c, 420, GY + 4, 50, 30, "#4a3050", "#e8c050")
    pedestal(c, 480, GY + 2, 44, 28, "#4a4a8a"); orbe(c, 480, GY - 52, 11, "#7affc8")
    pilha_livros(c, 380, GY + 4, 4, 28, seed=6); vassoura_rack(c, 60, GY + 4, 120)
    cesta(c, 910, GY + 6, 38, 22, "#6a4a30"); novelo(c, 940, GY + 8, 9, "#c8a0ff")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (cozinha de pocoes)
def m_longe(c): _ceu(c, 11, False)
def m_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#3a2a4a", larg=18, seed=5)
    c.L.paint(rect(0, 0, 768, 26), hx("#1a1030"), ld=(0, -1), tones=3)
    for x in range(40, 768, 90):   # ervas penduradas
        c.L.fill(line([(x, 26), (x, 60)], 1), (60, 40, 30)); c.L.paint(poly([(x - 7, 60), (x + 7, 60), (x + 3, 100), (x - 3, 100)]), hx(["#4a9a5a", "#9a6a3a", "#8a4a9a"][x % 3]), ld=(-0.4, -0.8), tones=3)
    prateleira_frascos(c, 150, 150, 240, 3, 8); prateleira_frascos(c, 600, 150, 200, 3, 9)
    arq.janela(c, 340, 110, 270, 70, estilo="arco", cor="#5a4a7a", vidro=None)
    arq.rodape(c, 322, 345, "#2a1a38")
    lanterna_papel(c, 460, 70, 11, "#7affc8", fio=44, forca=0.4)
def m_chao(c): chaos.lajes(c, "#4a3a5a", tile=80, seed=7)
def m_meio(c):
    caldeirao(c, 220, GY + 6, 42, "#2a2a38", "#7affc8", fogo=True, forca=0.6)
    ty = mesa(c, 770, GY + 4, w=240, h=42, tampo="#5a3a60", perna="#2a1a30", toalha="#6a2a9a")
    for x, cc in ((690, "#c8a0ff"), (740, "#7affc8"), (790, "#ff5a8a")): frasco(c, x, ty, 20, cc)
    cogumelo(c, 840, ty, 18, "#a05aff", "#ffe8ff"); tigela(c, 880, ty, 18, "#6a9ac8", "#7affc8"); pao(c, 660, ty, 14)
    banco(c, 680, GY + 6, 50, "#4a3050"); banco(c, 860, GY + 6, 50, "#4a3050")
    barril(c, 970, GY + 4, 30, 40, "#4a3050"); barril(c, 460, GY + 4, 26, 34, "#5a3a60")
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_NOITE = ("#0A0626", "#4A2A80")
def _est(): return vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#FFFFFF", n=34, alfa=0.9, seed=3, periodo=4)
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_NOITE, luz=("#C8A0FF", "#0E0A24"),
                    emissores=[emissor("RUNA", 14, 380, 330, 650, 392, "#7AFFC8", tam=1.4, periodo=7), emissor("BRILHO", 22, 0, 60, 1024, 370, "#C8A0FF", tam=1.3, periodo=6)],
                    vivos=[vivo("SOBE", "MEIO", 850, 300, a=60, b=70, cor="#7AFFC8", n=8, alfa=0.7, seed=3, plus=True), vivo("CRISTAL", "FUNDO", 110, 100, a=200, b=120, cor="#FFFFFF", n=8, seed=4)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#C8A0FF", "#0E0A24"),
                 emissores=[emissor("BRILHO", 40, 0, 60, 1024, 380, "#C8A0FF", tam=1.4, periodo=6), emissor("RUNA", 12, 340, 340, 690, 392, "#7AFFC8", tam=1.3, periodo=7)],
                 vivos=[_est(), vivo("COMETA", "LONGE", 100, 30, a=240, b=110, cor="#FFD8FF", n=1, alfa=0.9, seed=4, periodo=8), vivo("NUVENS", "FUNDO", 0, 130, a=768, b=70, cor="#6A4AB0", n=3, alfa=0.3, seed=5, periodo=50)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOITE, luz=("#FF9A60", "#0E0A24"),
                emissores=[emissor("BRILHO", 24, 0, 60, 1024, 370, "#C8A0FF", tam=1.3, periodo=6), emissor("BRASA", 8, 150, 250, 290, 340, "#FF9A40", tam=1.2, periodo=3)],
                vivos=[vivo("CHAMA", "MEIO", 220, 290, a=40, b=40, cor="#FF8A30", cor2="#FFD070", n=1, seed=2)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_NOITE, luz=("#7AFFC8", "#0E0A24"),
                 emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#7AFFC8", tam=1.3, periodo=6), emissor("FAISCA", 8, 180, 280, 270, 360, "#7AFFC8", tam=1.2, periodo=3)],
                 vivos=[vivo("COLUNA", "MEIO", 220, 290, a=70, b=24, cor="#9AFFD8", n=6, alfa=0.25, seed=6, periodo=4.5)]),
}
