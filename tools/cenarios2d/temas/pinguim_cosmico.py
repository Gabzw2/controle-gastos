"""Tema PINGUIM COSMICO: iceberg orbital sob aurora cosmica.  Trabalho = observatorio de gelo com cupula aberta; Lazer = topo de iceberg
flutuando no espaco (planeta anelado, aurora); Casa = habitat de gelo com cupula-janela e cama de blocos; Comer = pesca no buraco de gelo orbital."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props_cenas_ping_slime import *
from props import crystal, crystal_cluster, rock
from mundo import YH

NOME = "Pinguim Cósmico"
PAL = dict(pedra="#4a68a0", pedra_claro="#9cc4f0", piso="#7aa4d8", madeira="#4a5a8a", metal="#9ab4e0", ouro="#cfeaff",
           luz="#cfeaff", luz2="#7fe8ff", tecido="#3a5ac0", neblina="#14204a", gelo="#bfe8ff")
CIANO = "#7fe8ff"


def _espaco(c, seed=2, aurora=True, planeta=True):
    ceus.degrade(c, [(0, "#03061a"), (150, "#0a1650"), (300, "#16307a"), (448, "#2a5aa0")])
    ceus.nebulosa(c, ["#2a6ad0", "#2ad0b0", "#7a4ad0"], 20, 380, seed=seed, forca=0.45, brilho=0.1)
    ceus.estrelas(c, 240, 400, ("#dff0ff", "#ffffff", "#c8ffff"), grandes=6, seed=seed)
    if aurora:
        ceus.aurora(c, 90, 280, ["#4affc0", "#6a8aff", "#c07aff"], seed=seed + 1, forca=0.55)
    if planeta:
        ceus.astro(c, 380, 190, 56, "#c8864a", bandas=((-0.4, 0.2, "#984e1a", 0.35), (0.2, 0.2, "#e8b880", 0.25)), anel=("#cfe8ff", 1.9, 0.34, 4), brilho=0.15, seed=3)
    ceus.astro(c, 80, 110, 18, "#e8f4ff", brilho=0.5, seed=4)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x, y, r in ((30, 410, 44), (1250, 400, 52), (300, 446, 22)):
        iceberg(c, x, y, r * 3.2, r * 1.3, "#7aa8d8", "#3a5a98", seed=int(x))
    for x in (110, 1170):
        crystal(c.L, x, 470, 110, "#7fe8ff", glow=0.8, tilt=0.1 if x < 600 else -0.1)
    for _ in range(38):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 7), hx("#cfeaff" if rng.random() < 0.6 else "#7fe8ff"), rng.uniform(0.12, 0.34))


# ------------------------------------------------------------------------------------------------ TRABALHO: observatorio de gelo
def t_longe(c):
    _espaco(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, cor="#4a6aa8", bloco=15, seed=5, escurece_topo=0.5)
    arq.arco(c, 384, 335, 330, 320, cor="#cfeaff", espessura=16)   # cupula aberta ao espaco
    for x in (24, 744):
        arq.pilastra(c, x - 7, 0, 345, 14, cor="#9cc4f0")
    constelacao(c, [(80, 70), (118, 100), (165, 84), (205, 120)], "#cfe8ff")
    constelacao(c, [(580, 60), (625, 96), (668, 72), (712, 110)], "#ffe8c0")
    astrolabio_parede(c, 90, 220, 44)
    astrolabio_parede(c, 690, 224, 38)
    arq.tocha_parede(c, 180, 230, CIANO, 0.45, 36, ouro="#9ab4e0")
    arq.tocha_parede(c, 590, 230, CIANO, 0.45, 36, ouro="#9ab4e0")
    arq.rodape(c, 322, 345, "#6a98c8")
    arq.teto_escuro(c, 60, 0.5)


def t_chao(c):
    chaos.lajes(c, "#6a94c8", tile=92, seed=5, haze=("#14204a", 0.5, 60))
    chaos.aneis_runicos(c, (250, 512, 780), cor="#7fe8ff", cor2="#cfeaff")


def t_meio(c):
    L = c.L
    telescopio(c, 120, GY, -50, 100, cor="#8ab4e0", ouro="#cfeaff")
    ty = mesa(c, 260, GY, w=130, h=36, tampo="#5a88b8", perna="#3a5888")
    pergaminho(c, 244, ty - 1, 24, "#d8ecff")
    orbe(c, 284, ty - 12, 8, CIANO)
    pilha_livros(c, 330, GY, 3, 24, seed=3)
    planetario(c, 640, GY, 44, "#ffe8a0", ("#7fe8ff", "#ff8a6a", "#a08aff"), "#cfeaff")
    cristais_gelo(c, 780, GY + 2, 1.2, 5, "#7fe8ff")
    esfera_armilar(c, 880, GY, r=22, aneis="#cfeaff", nucleo=CIANO, haste="#8ab4dc")
    bloco_gelo(c, 970, GY + 2, 40, 30, seed=2)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: iceberg flutuando no espaco
def l_longe(c):
    _espaco(c, 7, planeta=False)
    ceus.astro(c, 330, 140, 62, "#3a8ad0", bandas=((0.0, 0.3, "#1a4a90", 0.4), (-0.5, 0.2, "#7ac0f0", 0.2)), anel=("#cfe8ff", 1.8, 0.32, 3), brilho=0.12, seed=8)


def l_fundo(c):
    ceus.ilhas(c, [(150, 190, 70), (520, 150, 56), (690, 250, 40)], cor="#3a5a98", topo="#cfeaff", luz=(0.8, -0.5))
    for (x, y) in ((60, 70), (330, 50), (600, 110)):
        cometa(c, x, y, 50, "#9fe8ff", -0.5)
    iceberg(c, 400, 320, 260, 90, "#9ac4f0", "#4a6ab0", seed=4)
    iceberg(c, 90, 340, 160, 60, "#8ab4e8", "#3a5a98", seed=5)


def l_chao(c):
    chao_liso(c, "#d0e6fa", "#6a94c8", seed=7, amp=14, rim="#ffffff", linhas=("#4a78b8", 30), pontos=("#ffffff", 200))
    chaos.poca(c, 520, 420, 220, 14, cor="#4aa8e0", brilho="#e8faff", seed=3)


def l_meio(c):
    L = c.L
    cristais_gelo(c, 90, GY + 4, 1.6, 2, "#7fe8ff")
    boneco_neve(c, 220, GY, 20, "#7a4ad0")
    estrela_chao(c, 320, GY - 16, 5, "#fff2a0")
    iglu(c, 800, GY + 4, 66, "#dff0ff", luz="#7fe8ff", seed=3)
    pinheiro_nevado(c, 940, GY, 110, "#2a5a7a", seed=2)
    bloco_gelo(c, 630, GY + 2, 40, 30, seed=3)
    cristal_flutuante(c, 700, GY - 96, 30, "#a08aff")
    escorregador_gelo(c, 450, 560, GY + 2, 54)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: habitat de gelo (cupula)
def c_longe(c):
    _espaco(c, 11, planeta=True)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#3a5a98", "#24407a", seed=5, ruido=0.3)
    for k in range(7):                   # blocos de gelo em arco
        L.shade_add(line([(k * 128, 0), (k * 128, 345)], 1), (150, 190, 240), 0.2)
    arq.janela(c, 270, 60, 260, 230, "arco", cor="#cfeaff", vidro=None)
    arq.janela(c, 60, 100, 250, 60, "redonda", cor="#cfeaff", vidro=None)
    arq.janela(c, 650, 100, 250, 60, "redonda", cor="#cfeaff", vidro=None)
    arq.rodape(c, 322, 345, "#6a98c8")
    lanterna_papel(c, 230, 100, 9, "#7fe8ff", fio=100, forca=0.35)
    lanterna_papel(c, 540, 100, 9, "#7fe8ff", fio=100, forca=0.35)


def c_chao(c):
    chaos.lajes(c, "#7aa8dc", tile=100, seed=6, haze=("#14204a", 0.45, 60))
    chaos.tapete(c, 346, 436, 280, 744, cor="#2a4a98", borda="#cfeaff", faixa="#7fe8ff", losango=("#cfeaff", "#3a5ac0"), franjas="#e8f6ff", brilho=CIANO)


def c_meio(c):
    L = c.L
    cama(c, 160, GY + 4, 150, estrutura="#8ab4dc", colcha="#3a5ac0", travesseiro="#f0f8ff", altura=36, dossel=False)
    bloco_gelo(c, 300, GY + 2, 44, 36, seed=1)
    brasa_fria(c, 460, GY, h=48, cor="#6fd8ff", forca=0.6, raio=40)
    banco(c, 620, GY, 70, "#8ab4dc")
    bau(c, 760, GY + 2, 44, 28, cor="#5a88b8", metal="#cfeaff")
    globo_terra(c, 870, GY, 20, "#3a7ac0", "#58a050", "#8ab4dc")
    peixe_gelo(c, 960, GY - 6, 18, "#ffb0c8")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: pesca no buraco de gelo orbital
def m_longe(c):
    _espaco(c, 13, aurora=True, planeta=False)
    ceus.astro(c, 120, 200, 60, "#c07aff", bandas=((0.0, 0.3, "#6a2a9a", 0.4),), brilho=0.3, seed=9)


def m_fundo(c):
    iceberg(c, 560, 330, 300, 120, "#8ab4e8", "#3a5a98", seed=8)
    iceberg(c, 130, 350, 200, 90, "#9ac4f0", "#4a6ab0", seed=9)
    for x in (610, 700):
        pinheiro_nevado(c, x, 300, 80, "#2a5a7a", seed=int(x))
    lanterna_papel(c, 320, 170, 9, "#7fe8ff", fio=60, forca=0.35)


def m_chao(c):
    chao_liso(c, "#c0dcf4", "#5a84b8", seed=9, amp=12, rim="#ffffff", linhas=("#4a78b8", 30), pontos=("#ffffff", 200))


def m_meio(c):
    L = c.L
    buraco_gelo(c, 330, GY + 20, 56, 9, "#103a78")
    peixe_gelo(c, 320, GY + 19, 16, "#7ab0d8")
    ty = mesa(c, 790, GY + 2, w=230, h=40, tampo="#8ab4dc", perna="#5a88b8", toalha="#3a5ac0")
    for x in (720, 770, 820, 860):
        prato(c, x, ty + 1, 18, "#e8a070", "#e8f4ff")
    for x in (745, 795, 840):
        calice(c, x, ty + 1, "#9ad8f0", "#58d8ff")
    peixe_gelo(c, 790, ty - 4, 28, "#ffb090")
    bloco_gelo(c, 660, GY + 2, 40, 30, seed=3); bloco_gelo(c, 930, GY + 2, 40, 30, seed=4)
    peixe_espeto(c, 140, GY, 40); peixe_espeto(c, 172, GY, 34)
    brasa_fria(c, 560, GY, h=50)
    barril(c, 60, GY + 2, 30, 40, "#5a88b8")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_CEU = ("#05103a", "#2a5aa0")
_LZ = ("#CFEAFF", "#0A1440")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_CEU, luz=("#7FE8FF", "#0A1440"),
                    emissores=[emissor("BRILHO", 40, 0, 40, 1024, 370, "#CFEAFF", "#7FE8FF", tam=1.5, periodo=6),
                               emissor("RUNA", 8, 200, 330, 830, 392, "#7FE8FF", "#CFEAFF", tam=1.3, periodo=5)],
                    vivos=[vivo("ESTRELAS", "FUNDO", 220, 30, a=330, b=260, cor="#CFEAFF", n=26, alfa=0.9, seed=3),
                           vivo("COMETA", "FUNDO", 100, 60, a=420, b=120, cor="#9FE8FF", n=1, alfa=0.9, seed=4, periodo=9)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_CEU, luz=_LZ,
                 emissores=[emissor("BRILHO", 50, 0, 40, 1024, 380, "#CFEAFF", "#7FE8FF", tam=1.5, periodo=6),
                            emissor("NUVEM", 6, 0, 330, 1024, 392, "#E8F4FF", "#9AC4F0", tam=1.0, periodo=14, alfa=0.35)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=250, cor="#FFFFFF", n=40, alfa=0.9, seed=5),
                        vivo("COMETA", "LONGE", 40, 40, a=400, b=140, cor="#9FE8FF", n=1, alfa=0.9, seed=6, periodo=8),
                        vivo("CRISTAL", "MEIO", 80, 250, a=110, b=140, cor="#7FE8FF", n=8, alfa=0.9, seed=7)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_CEU, luz=("#7FE8FF", "#0A1440"),
                emissores=[emissor("BRILHO", 30, 0, 60, 1024, 370, "#CFEAFF", tam=1.4, periodo=6),
                           emissor("VAPOR", 8, 440, 300, 480, 345, "#9AE8FF", "#CFEAFF", tam=1.2, periodo=4, alfa=0.4)],
                vivos=[vivo("ESTRELAS", "FUNDO", 270, 60, a=230, b=200, cor="#FFFFFF", n=22, alfa=0.9, seed=8),
                       vivo("CHAMA", "MEIO", 458, 320, a=14, b=26, cor="#6FD8FF", cor2="#CFF4FF", n=1, alfa=0.8, seed=2)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_CEU, luz=_LZ,
                 emissores=[emissor("BRILHO", 40, 0, 40, 1024, 380, "#CFEAFF", tam=1.5, periodo=6),
                            emissor("VENTO", 8, 0, 120, 1024, 300, "#E8F4FF", tam=1.0, periodo=9, alfa=0.4)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=250, cor="#FFFFFF", n=36, alfa=0.9, seed=9),
                        vivo("COLUNA", "MEIO", 940, 330, a=60, b=10, cor="#9AE8FF", n=4, alfa=0.2, seed=6, periodo=5)]),
}
