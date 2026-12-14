"""Tema UNICORNIO ARCO-IRIS: campos e nuvens de arco-iris.  Trabalho = gazebo de colunas brancas no campo florido; Lazer = ilhas de nuvem com cachoeira e arco-iris;
Casa = chale de nuvem com janelas redondas e cama fofa; Comer = piquenique com toalha xadrez, cesta e arvore."""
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
NOME = "Unicórnio Arco-íris"
PAL = dict(pedra="#d8c8f0", pedra_claro="#f4e8ff", piso="#7ac870", madeira="#c8a0d8", metal="#c8c8e8", ouro="#ffd870",
           luz="#fff8e0", luz2="#ffd8f0", tecido="#ff8ac8", neblina="#e8d8f8", folha="#5ac870")


def _ceu(c, seed=3, arco=True):
    ceus.degrade(c, [(0, "#3a80cc"), (170, "#5a9ada"), (300, "#8aa8d4"), (448, "#a8a0c4")])
    ceus.nuvens(c, [(80, 70, 70, 16, "#e4e0f4"), (300, 50, 80, 16, "#e4e0f4"), (420, 140, 90, 18, "#ece0f4"), (200, 170, 70, 14, "#e4e0f4")], seed=seed)
    if arco:
        arco_iris(c, 256, 380, 230, 14, 0.5)
    ceus.silhueta(c, 345, 26, 36, "#78b868", "#60a058", haze=0.4, haze_cor="#c8c8e8", seed=seed + 2)
    ceus.silhueta(c, 390, 20, 28, "#58a058", "#489048", haze=0.2, haze_cor="#c8c8e8", seed=seed + 3)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (80, 330, 700, 1000, 1200):
        flor_alta(c, x, 470, rng.uniform(150, 240), ["#ff7aa8", "#ffe45a", "#c08aff", "#7ac8ff"][int(x) % 4], "#fff0a0", "#2a8a4a")
    for _ in range(30):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 420), rng.uniform(3, 7), hx(["#ffd8f0", "#fff8c0", "#d8f0ff"][int(rng.integers(0, 3))]), rng.uniform(.14, .3))


def _flores_chao(c, seed=3, n=70):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x = rng.uniform(0, 1024); y = rng.uniform(320, 440)
        c.L.fill(ell(x, y, 2.4, 2.4), hexa(["#ff7aa8", "#ffe45a", "#ffffff", "#c08aff"][int(rng.integers(0, 4))]))


# ---------------------------------------------------------------------------------------------- TRABALHO (gazebo)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    ceus.silhueta(c, 300, 30, 40, "#60a860", "#4a9850", haze=0.3, haze_cor="#c8c8e8", seed=4)
    cerejeira(c, 120, 346, 220, "#8a6a5a", ("#a8e8a0", "#58b868", "#2e8a48"), seed=3, folhas_chao=False); cerejeira(c, 680, 346, 200, "#8a6a5a", ("#a8e8a0", "#58b868", "#2e8a48"), seed=6, folhas_chao=False)
    c.L.paint(rect(300, 20, 470, 40), hx("#d0c0e8"), ld=(0, -1), tones=3)
    for x in (300, 470): coluna_marmore(c, x, 20, 346, 20, "#d8c8f0", "#e8b848")
    c.L.paint(poly([(280, 24), (385, -30), (490, 24)]), hx("#ffb8d8"), ld=(-0.5, -1), tones=4)
def t_chao(c): chaos.terreno(c, "#58b058", "#3a9048", "grama", seed=3, amp=10, rim="#d8ffa0"); _flores_chao(c, 3)
def t_meio(c):
    luz_sol(c, 300, 40, "#fff0d0", 0.5)
    ty = mesa(c, 770, GY + 4, w=190, h=40, tampo="#c8b0e0", perna="#9070c0", toalha="#e8a8d0")
    pergaminho(c, 730, ty, 28); livro_aberto(c, 790, ty - 2, 40, luz="#fff8e0", forca=0.3); jarra(c, 840, ty, 16, "#ff9ac8")
    cadeira(c, 690, GY + 4, 1, "#c8a0d8")
    for x in (140, 250): flor_alta(c, x, GY + 6, 70, ["#ff7aa8", "#c08aff"][x % 2], "#fff0a0")
    moita_flor(c, 330, GY + 6, 56, 30, "#4ac870", "#ff7aa8", seed=2); moita_flor(c, 950, GY + 6, 56, 30, "#4ac870", "#ffe45a", seed=4)
    pedestal(c, 70, GY + 4, 40, 30, "#d8c8f0"); cristal_flutuante(c, 70, GY - 60, 26, "#ff9ad8")
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (ilhas de nuvem)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    ceus.nuvens(c, [(100, 100, 70, 20, "#ffffff"), (400, 60, 90, 22, "#fff0ff"), (640, 160, 80, 20, "#ffffff"), (250, 230, 100, 24, "#ffffff")], seed=3)
    ceus.ilhas(c, [(180, 160, 70), (560, 110, 80)], cor="#c8a8e8", topo="#7ad070", luz=(0.6, -0.6), cascata="#c8f0ff")
    arco_iris(c, 384, 345, 270, 15, 0.6)
    for x in (110, 620): nuvem_prop(c, x, 300, 70, "#e4e0f4", "#a898d8")
def l_chao(c): chaos.piso_nuvem(c, "#d8d0f0", "#8878c0", seed=4, rim="#ffffff")
def l_meio(c):
    luz_sol(c, 300, 40, "#fff0d0", 0.5)
    cachoeira(c, 160, GY - 150, GY + 4, 24, "#d8f4ff", True, "#8ac8f0"); nuvem_prop(c, 160, GY - 150, 50, "#e4e0f4", "#a898d8")
    for x in (400, 900): nuvem_prop(c, x, GY - 10, 44, "#e4e0f4", "#a898d8")
    cristal_flutuante(c, 600, GY - 120, 30, "#ff9ad8"); cristal_flutuante(c, 800, GY - 160, 26, "#7ac8ff")
    estrela_chao(c, 500, GY + 8, 5, "#fff2a0"); estrela_chao(c, 700, GY + 12, 4, "#ffd8f0")
    banco(c, 960, GY + 4, 70, "#c8a0d8"); flor_alta(c, 300, GY + 6, 56, "#ff7aa8", "#fff0a0")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (chale de nuvem)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#d890c8", "#b870a8", seed=3, ruido=0.4, listras=32)
    for x0 in (90, 520): arq.janela(c, x0, 60, 250, 120, estilo="redonda", cor="#c8a0d8", vidro=None)
    arq.rodape(c, 316, 345, "#a870b8")
    for x in range(40, 768, 90): c.L.fill(line([(x, 0), (x, 40 + (x * 7) % 40)], 1), (160, 120, 180)); c.L.fill(poly([(x, 52 + (x * 7) % 40), (x + 6, 40 + (x * 7) % 40), (x - 6, 40 + (x * 7) % 40)]), hx("#ffe45a"))
    for x in (30, 380, 744): arq.pilastra(c, x, 0, 345, 12, cor="#b890d0")
def c_chao(c): chaos.tabuas(c, "#c898c0", seed=3, tile=260); tapete_redondo(c, 512, 410, 250, 24, "#e86aa8", "#f0d070")
def c_meio(c):
    cama(c, 220, GY + 4, 170, estrutura="#c8b0e0", colcha="#e86aa8", travesseiro="#e8e0f4", altura=34, dossel=True)
    nuvem_prop(c, 800, GY - 30, 70, "#e4e0f4", "#b8a0d8"); nuvem_prop(c, 870, GY - 14, 54, "#e4e0f4", "#b8a0d8")
    pedestal(c, 960, GY + 4, 40, 30, "#b8a0d8"); orbe(c, 960, GY - 50, 10, "#ff9ad8")
    novelo(c, 640, GY + 8, 9, "#7ac8ff"); cesta(c, 100, GY + 6, 34, 22, "#e8b8d0")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (piquenique)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    ceus.silhueta(c, 300, 28, 40, "#60a860", "#4a9850", haze=0.3, haze_cor="#c8c8e8", seed=7)
    cerejeira(c, 100, 346, 250, "#8a6a5a", ("#a8e8a0", "#58b868", "#2e8a48"), seed=2, folhas_chao=False); cerejeira(c, 650, 346, 230, "#8a6a5a", ("#a8e8a0", "#58b868", "#2e8a48"), seed=9, folhas_chao=False)
    cerejeira(c, 400, 346, 190, "#6a4a3a", ("#ffd8e8", "#ff9ac8", "#e86a9a"), seed=4)
    _flores = np.random.default_rng(5)
    for x in range(10, 768, 36): flor_alta(c, x, 346, _flores.uniform(18, 40), ["#ff7aa8", "#ffe45a", "#c08aff", "#7ac8ff"][x % 4], "#fff0a0")
def m_chao(c): chaos.terreno(c, "#58b058", "#3a9048", "grama", seed=5, amp=8, rim="#d8ffa0"); _flores_chao(c, 5)
def m_meio(c):
    luz_sol(c, 300, 40, "#fff0d0", 0.5)
    toalha_chao(c, 780, GY + 14, 240, 26, "#e8506a", "#e8e0f0")
    cesta(c, 700, GY - 10, 40, 28, "#c8a068"); fruta(c, 760, GY - 8, 6, "#e03a4a"); fruta(c, 780, GY - 8, 6, "#ffd040"); fruta(c, 800, GY - 8, 6, "#8ad050")
    tigela(c, 850, GY - 8, 16, "#e8e0f0", "#ff9ac8"); pao(c, 880, GY - 6, 14); jarra(c, 830, GY - 10, 14, "#7ac8ff")
    cesta(c, 120, GY + 6, 34, 22, "#c8a068"); novelo(c, 160, GY + 6, 8, "#ff9ac8")
    moita_flor(c, 300, GY + 6, 56, 30, "#4ac870", "#ffe45a", seed=2)
    banco(c, 960, GY + 4, 70, "#c8a0d8")
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_DIA = ("#78B8F0", "#F8E8D0")
def _br(n=30): return emissor("BRILHO", n, 0, 60, 1024, 380, "#FFFFFF", "#FFD8F0", tam=1.5, periodo=6)
def _bor(): return emissor("VAGALUME", 10, 24, 160, 1000, 390, "#FF9AD8", "#7AC8FF", tam=1.6, periodo=11, frente=True)
def _nuv(): return vivo("NUVENS", "LONGE", 0, 50, a=512, b=120, cor="#E4E0F4", n=4, alfa=0.8, seed=3, periodo=40)
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_DIA, luz=("#FFF8E0", "#6A3A8A"),
                    emissores=[_br(), _bor()], vivos=[_nuv(), vivo("FEIXE", "FUNDO", 330, 0, a=90, b=340, cor="#FFF8C0", n=1, alfa=0.2, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=("#FFF8E0", "#6A3A8A"),
                 emissores=[_br(40), _bor()], vivos=[_nuv(), vivo("NUVENS", "FUNDO", 0, 80, a=768, b=200, cor="#FFFFFF", n=3, alfa=0.6, seed=4, periodo=30), vivo("SOBE", "MEIO", 120, 220, a=70, b=170, cor="#FFFFFF", n=8, alfa=0.5, seed=6, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_DIA, luz=("#FFF8E0", "#6A3A8A"),
                emissores=[_br(26)], vivos=[vivo("FEIXE", "FUNDO", 110, 60, a=120, b=290, cor="#FFF8C0", n=1, alfa=0.2, seed=3), vivo("FEIXE", "FUNDO", 540, 60, a=120, b=290, cor="#FFF8C0", n=1, alfa=0.2, seed=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_DIA, luz=("#FFF8E0", "#6A3A8A"),
                 emissores=[_br(), _bor(), emissor("FOLHA", 10, 0, 0, 1024, 220, "#FF9AC8", "#FFC8E0", tam=2.0, periodo=10, frente=True)], vivos=[_nuv(), vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#6A4A8A", n=4, seed=4)]),
}

# ====== CAPRICHO (rodada 2)
def X_t_fundo(c):
    for x, y in ((250, 150), (500, 120), (580, 200), (60, 210)): borboleta(c, x, y, 1.0, ("#ff9ad8", "#7ac8ff", "#ffe45a")[x % 3])
    tulipa_gigante(c, 40, 346, 100, "#ff7aa8"); tulipa_gigante(c, 730, 346, 90, "#c08aff")
    c.L.fill(rect(310, 40, 460, 44), hx("#e8b848"))
    for x in (340, 385, 430): c.L.fill(line([(x, 44), (x, 70)], 1), hx("#e8b848")); c.L.fill(ell(x, 78, 6, 8), hx(("#ff9ac8", "#7ac8ff", "#ffe45a")[x % 3]))
def X_t_meio(c):
    casa_cogumelo(c, 960, GY + 4, 80) if False else None
    cesta(c, 340, GY + 8, 30, 20, "#c8a068") if False else None
    for x in (400, 440): c.L.paint(ell(x, GY + 6, 3, 3), hx("#ffffff")) if False else None
def X_t_chao(c): pass
def X_t_frente(c): galho_frente(c, 1, "#6a4a3a", ("#ffd0e0", "#ff9ec2"), seed=3, comp=250, n_flor=22); galho_frente(c, -1, "#6a4a3a", ("#ffd0e0", "#ff9ec2"), seed=5, comp=230, n_flor=22)

def X_l_fundo(c):
    ponte_arco_iris(c, 540, 740, 345, 60, 5) if False else None
    for x, y in ((200, 120), (360, 90), (480, 200), (700, 220)): borboleta(c, x, y, 1.0, ("#ff9ad8", "#7ac8ff", "#ffe45a")[x % 3])
    for x, y in ((40, 200), (300, 280), (700, 90)): c.L.fill(ell(x, y, 3, 3), hx("#fff8c0")); c.L.glow(x, y, 8, hx("#fff8c0"), 0.4)
def X_l_meio(c):
    ponte_arco_iris(c, 760, 1000, GY + 6, 46, 5)
    casa_cogumelo(c, 80, GY + 6, 78, "#ff7aa8")
    tulipa_gigante(c, 360, GY + 8, 70, "#c08aff") if False else None
def X_l_chao(c): pass
def X_l_frente(c): pass

def X_c_fundo(c):
    prateleira(c, 40, 230, 110, "vasos", "#f4ecd8", seed=2); prateleira(c, 40, 280, 110, "brinquedos", "#f4ecd8", seed=3)
    quadro_pequeno(c, 330, 90, 40, 50, "#f4ecd8", "#7ac8ff", "estrela"); quadro_pequeno(c, 330, 170, 40, 40, "#f4ecd8", "#ffd0e0", "pata")
    relogio_parede(c, 440, 90, 16, "#fff0f0", "#c8a0d8")
    for x, y in ((400, 140), (470, 210), (690, 90)): borboleta(c, x, y, 0.9, ("#ff9ad8", "#7ac8ff", "#ffe45a")[x % 3])
    guirlanda(c, 0, 768, 20, ("#ff7aa8", "#ffe45a", "#7ac8ff", "#c08aff"), 18, 14, luz=False, seed=2)
    luz_prop(c, 170, 160, 100, "#fff8e0", 0.5, glow=0.0, solar=True); luz_prop(c, 600, 160, 100, "#fff8e0", 0.5, glow=0.0, solar=True)
def X_c_meio(c):
    cama_gato(c, 340, GY + 8, 50, "#ff7aa8", "#fff0a0") if False else None
    planta_vaso(c, 1000, GY + 4, 70, "#4ac870", "#e8b8d0", "flor")
    c.L.paint(rect(40, GY - 26, 70, GY + 4), hx("#e8b8d0"), ld=(-0.6, -0.4), tones=3) if False else None
def X_c_chao(c): tapete_estilo(c, "nuvens", 380, 440, 270, 750, "#e86aa8", "#fff0f0", "#f0d070", franjas=False) if False else None
def X_c_frente(c): cortina_frente(c, 1, "#e870b0", "#f0d070", 90, 240, 2)

def X_m_fundo(c):
    for x, y in ((150, 160), (300, 110), (480, 190), (640, 120)): borboleta(c, x, y, 1.0, ("#ff9ad8", "#7ac8ff", "#ffe45a")[x % 3])
def X_m_meio(c):
    balanco(c, 100, 150, GY + 4) if False else None
    tulipa_gigante(c, 40, GY + 8, 80, "#ff7aa8")
    borboleta(c, 600, GY - 60, 1.0)
def X_m_chao(c): pass
def X_m_frente(c): galho_frente(c, 1, "#6a4a3a", ("#ffd0e0", "#ff9ec2"), seed=7, comp=240, n_flor=22)

AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], longe=lambda c: sol_ext(c, 440, 40, "#fff4d0", 0.65, 150, disco=14), fundo=X_t_fundo, meio=X_t_meio, frente=X_t_frente,
                     vivos=[vivo("SOBE", "MEIO", 0, 150, a=1024, b=240, cor="#FFD8F0", n=10, alfa=0.7, seed=3, periodo=9, plus=True), vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=100, cor="#6A5A8A", n=3, seed=2)]),
    "lazer": mais(_AMB_BASE["lazer"], longe=lambda c: sol_ext(c, 440, 40, "#fff4d0", 0.65, 150, disco=14), fundo=X_l_fundo, meio=X_l_meio,
                  vivos=[vivo("SOBE", "MEIO", 0, 150, a=1024, b=240, cor="#FFFFFF", n=10, alfa=0.7, seed=4, periodo=9, plus=True)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio, frente=X_c_frente,
                 vivos=[vivo("SOBE", "MEIO", 100, 100, a=800, b=260, cor="#FFF8C0", n=8, alfa=0.6, seed=5, periodo=9, plus=True)]),
    "comer": mais(_AMB_BASE["comer"], longe=lambda c: sol_ext(c, 440, 40, "#fff4d0", 0.65, 150, disco=14), fundo=X_m_fundo, meio=X_m_meio, frente=X_m_frente,
                  vivos=[vivo("SOBE", "MEIO", 0, 150, a=1024, b=240, cor="#FFD8F0", n=8, alfa=0.7, seed=6, periodo=9, plus=True)]),
}
