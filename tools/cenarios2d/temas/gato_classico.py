"""Tema GATO LARANJA (classico): casa aconchegante, janela com sol.  Trabalho = escritorio caseiro com estante e janelao; Lazer = quintal com cerca,
arvore e varal; Casa = sala com sofa e tapete redondo; Comer = cozinha de azulejos com mesa xadrez."""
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

NOME = "Gato Laranja"
PAL = dict(pedra="#d8b890", pedra_claro="#f0dcb8", piso="#b08050", madeira="#8a5a30", metal="#a8a098", ouro="#e8b040",
           luz="#fff0c0", luz2="#ffd890", tecido="#c85a3a", neblina="#e8d0a0", folha="#5aa040")


def _ceu(c, seed=2):
    ceus.degrade(c, [(0, "#5a9ad0"), (170, "#88c0e0"), (300, "#c0dcd8"), (448, "#d8d8b8")])
    ceus.nuvens(c, [(90, 70, 70, 18, "#ffffff"), (330, 110, 90, 22, "#ffffff"), (450, 50, 50, 14, "#ffffff")], seed=seed)
    ceus.silhueta(c, 330, 30, 30, "#9ab88a", "#86a876", haze=0.45, haze_cor="#e8f0d8", seed=21)
    cidade_silh(c, 395, "#b8a890", seed=seed + 3, h=(24, 50), w=(24, 44), telhado="ponta")
    ceus.arvores_silh(c, 405, "#6a9a4a", n=14, h=(40, 80), larg=(20, 34), tipo="copa", seed=seed, topo="#8ab868")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1230):
        folhagem_frente(c, rng, "#2a5a2a", 4)
    for x in (300, 700, 1000):
        moita(c, x, 460, 70, 40, "#2a5a2a", "#3a7a38", seed=int(x))
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 420), rng.uniform(3, 7), hx("#fff0b0"), rng.uniform(.1, .22))


def _azulejo(c, cor="#e8f0f0", rejunte="#a8b8c0", y0=0, y1=345, t=22):
    arq.parede_lisa(c, y0, y1, cor, cor, seed=3, ruido=0.3)
    for x in range(0, 768, t):
        c.L.fill(rect(x, y0, x, y1), hexa(rejunte))
    for y in range(y0, y1, t):
        c.L.fill(rect(0, y, 768, y), hexa(rejunte))


# ---------------------------------------------------------------------------------------------- TRABALHO
def t_longe(c): _ceu(c, 2)
def t_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#9a6a3a", larg=20, seed=3, horizontal=False)
    arq.parede_lisa(c, 0, 150, "#e8d0a0", "#d8b880", seed=2, ruido=0.4)
    janela_quadro(c, 90, 56, 330, 260, ceu="#7ab0d8", moldura="#f4ecd8", cortina="#e8a050", luz="#fff0c0", forca=0.5)
    c.L.cut(rect(100, 66, 320, 250)); c.L.fill(rect(100, 66, 320, 250), hx("#bfe4f8")); c.L.cut(rect(100, 66, 320, 250))
    c.L.shaft([(100, 66), (320, 66), (470, 345), (230, 345)], hx("#fff0b0"), 0.18)
    espelho_ou_quadro(c, 520, 70, 64, 80, "#8a5a30", "#e8b050"); espelho_ou_quadro(c, 640, 96, 50, 60, "#8a5a30", "#6aa070")
    arq.rodape(c, 322, 345, "#6a4220")
def t_chao(c):
    chaos.tabuas(c, "#b88a58", seed=3, tile=300)
    chaos.tapete(c, y0=352, y1=430, x0=300, x1=760, cor="#c8503a", borda="#f0d890", faixa="#e89a6a", losango=None, franjas="#f0d890")
def t_meio(c):
    estante(c, 120, GY + 4, 110, 190, "#6a4220", seed=4)
    ty = mesa(c, 800, GY + 4, w=190, h=40, tampo="#a06a38", perna="#5a3a1a")
    pergaminho(c, 760, ty - 2, 30); livro_aberto(c, 820, ty - 2, 40, luz="#fff0c0", forca=0.3); xicara(c, 868, ty, 10)
    lanterna_papel(c, 850, ty - 30, 9, "#ffd890", fio=0, forca=0.35)
    cadeira(c, 710, GY + 4, 1, "#7a4a20")
    tapete_redondo(c, 450, 408, 90, 14, "#e89a6a", "#f0d890")
    pilha_livros(c, 230, GY + 4, 4, 28, seed=3)
    cesta(c, 300, GY + 4, 40, 24, "#b08848"); novelo(c, 340, GY + 4, 10, "#e8506a")
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (quintal)
def l_longe(c): _ceu(c, 5)
def l_fundo(c):
    ceus.silhueta(c, 300, 24, 36, "#9ab88a", "#86a876", haze=0.4, haze_cor="#e8f0d8", seed=23)
    cidade_silh(c, 330, "#c8b098", seed=9, h=(40, 80), w=(40, 70), telhado="ponta")
    ceus.arvores_silh(c, 345, "#5a8a3a", n=8, h=(120, 200), larg=(50, 80), tipo="copa", seed=4)
    c.L.paint(rect(0, 300, 768, 345), hx("#7aa850"), ld=(0, -1), tones=3, grain=0.3, seed=3)
def l_chao(c): chaos.terreno(c, "#6aa844", "#4a8a30", "grama", seed=9, amp=10, rim="#c8f090"); chaos.pedras_caminho(c, 418, 80, 560, 54, "#c8b898", seed=3)
def l_meio(c):
    luz_sol(c)
    cerca(c, 0, 360, GY + 4, 40, "#f0e4c8"); cerca(c, 690, 1024, GY + 4, 40, "#f0e4c8")
    arvore(c, 860, GY + 4, 230, "copa", "#6a4a2a", "#4a9a3a", "#6ac04a")
    for x in (240, 300): moita_flor(c, x, GY + 4, 50, 28, "#3a8a3a", "#ff7aa8", seed=x)
    for x in (410, 470, 560): flor_alta(c, x, GY + 8, 40, "#ffe45a", "#e8903a")
    cesta(c, 620, GY + 6, 36, 22, "#b08848"); novelo(c, 660, GY + 6, 9, "#ff6a8a")
    banco(c, 130, GY + 4, 84, "#a06a38")
    barril(c, 960, GY + 4, 28, 36, "#8a5a30")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (sala)
def c_longe(c): _ceu(c, 7)
def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#e8a8a0", "#d8908a", seed=5, ruido=0.4, listras=26)
    arq.rodape(c, 300, 345, "#f4ecd8")
    janela_quadro(c, 470, 70, 660, 250, ceu="#7ab0d8", moldura="#f4ecd8", cortina="#c8503a", luz="#fff0c0", forca=0.5)
    c.L.shaft([(470, 70), (660, 70), (760, 345), (420, 345)], hx("#fff0b0"), 0.16)
    espelho_ou_quadro(c, 110, 80, 80, 60, "#6a4220", "#e8c060"); espelho_ou_quadro(c, 230, 100, 44, 56, "#6a4220", "#6aa0c8")
    lanterna_papel(c, 330, 70, 12, "#ffd890", fio=70, forca=0.4)
def c_chao(c): chaos.tabuas(c, "#b88a58", seed=6, tile=300); tapete_redondo(c, 420, 404, 230, 26, "#c8503a", "#f0d890")
def c_meio(c):
    sofa(c, 210, GY + 6, 170, "#c8603a", "#f0d890")
    ty = mesa(c, 700, GY + 6, w=110, h=30, tampo="#a06a38", perna="#5a3a1a")
    xicara(c, 690, ty, 10); jarra(c, 730, ty, 16, "#6a9ac8")
    novelo(c, 480, GY + 20, 10, "#e8506a"); tigela_gato(c, 560, GY + 12, 22)
    arvore(c, 910, GY + 6, 120, "copa", "#6a4a2a", "#4a8a3a", "#6aa84a")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (cozinha)
def m_longe(c): _ceu(c, 9)
def m_fundo(c):
    _azulejo(c, "#a8c8d0", "#7a98a4")
    arq.rodape(c, 322, 345, "#6a8aa0")
    c.L.paint(rect(40, 90, 300, 190), hx("#c8a070"), ld=(0, -1), tones=3, grain=0.2, seed=2)   # armarios altos
    for x in (40, 127, 214):
        c.L.fill(rect(x + 2, 94, x + 84, 186) & ~rect(x + 6, 98, x + 80, 182), hx("#7a5230"))
    janela_quadro(c, 420, 70, 560, 210, ceu="#7ab0d8", moldura="#f4ecd8", cortina="#e8c050", luz="#fff0c0", forca=0.45)
    lanterna_papel(c, 640, 60, 12, "#ffe8a0", fio=60, forca=0.4)
    c.L.paint(rect(600, 120, 700, 200), hx("#f4ecd8"), ld=(0, -1), tones=3); c.L.fill(ell(650, 160, 30, 30) & ~ell(650, 160, 27, 27), hx("#8a5a30"))
def m_chao(c): chaos.lajes(c, "#c8b8a0", tile=70, seed=6, haze=("#e8d8b8", 0.3, 60)); chaos.tapete(c, y0=356, y1=430, x0=330, x1=720, cor="#4a8ac0", borda="#f4ecd8", faixa="#8ac0e8", losango=None, franjas="#f4ecd8")
def m_meio(c):
    # armario/bancada e fogao
    c.L.paint(rect(40, GY - 60, 330, GY + 4), hx("#8a5a30"), ld=(0, -1), tones=3, grain=0.2, seed=4)
    c.L.paint(rect(34, GY - 70, 336, GY - 58), hx("#e8e0d0"), ld=(0, -1), tones=3)
    for x in range(48, 330, 70): c.L.fill(rect(x, GY - 52, x + 56, GY - 4) & ~rect(x + 3, GY - 49, x + 53, GY - 7), hx("#5a3a1a"))
    caldeirao(c, 250, GY - 70, 18, "#6a6a74", "#c8803a", fogo=False)
    pao(c, 120, GY - 70, 16); fruta(c, 170, GY - 72, 6, "#e03a3a")
    ty = mesa(c, 640, GY + 4, w=190, h=42, tampo="#a06a38", perna="#5a3a1a", toalha="#c8503a")
    prato(c, 590, ty, 16, "#c8803a"); prato(c, 690, ty, 16, "#c89a5a"); jarra(c, 640, ty, 16, "#6a9ac8")
    cadeira(c, 540, GY + 4, 1, "#7a4a20"); cadeira(c, 745, GY + 4, -1, "#7a4a20")
    tigela_gato(c, 450, GY + 10, 24); tigela_gato(c, 490, GY + 10, 24, "#e8506a", "#e8e8f0")
    c.L.paint(rect(900, GY - 150, 980, GY + 4), hx("#e8f0f0"), ld=(-0.8, -0.3), tones=4)   # geladeira
    c.L.fill(rect(900, GY - 100, 980, GY - 99), hx("#8a9aa8")); c.L.fill(rect(970, GY - 130, 973, GY - 110), hx("#8a9aa8"))
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_DIA = ("#78B8E8", "#F0E8C8")
def _poeira(): return emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFF0B0", tam=1.4, periodo=6)
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_DIA, luz=("#FFF0C0", "#4A2E14"),
                    emissores=[_poeira()], vivos=[vivo("FEIXE", "FUNDO", 150, 40, a=120, b=300, cor="#FFF8C0", n=1, alfa=0.22, seed=2),
                                                 vivo("NUVENS", "LONGE", 0, 60, a=512, b=80, cor="#FFFFFF", n=3, alfa=0.7, seed=3, periodo=40)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=("#FFF0C0", "#2A4A20"),
                 emissores=[_poeira(), emissor("FOLHA", 12, 0, 0, 1024, 220, "#5AA040", "#B8E070", tam=2.0, periodo=10, frente=True)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 50, a=512, b=100, cor="#FFFFFF", n=4, alfa=0.8, seed=4, periodo=35), vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#3A4A5A", n=4, seed=5),
                        vivo("FEIXE", "FUNDO", 400, 0, a=80, b=330, cor="#FFF8C0", n=1, alfa=0.22, seed=3)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_DIA, luz=("#FFF0C0", "#4A2E14"),
                emissores=[_poeira()], vivos=[vivo("FEIXE", "FUNDO", 520, 60, a=110, b=290, cor="#FFF8C0", n=1, alfa=0.22, seed=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_DIA, luz=("#FFF0C0", "#4A2E14"),
                 emissores=[_poeira()], vivos=[vivo("COLUNA", "MEIO", 250, 300, a=60, b=14, cor="#FFFFFF", n=5, alfa=0.2, seed=6, periodo=4.5),
                                              vivo("FEIXE", "FUNDO", 440, 60, a=80, b=290, cor="#FFF8C0", n=1, alfa=0.2, seed=2)]),
}
