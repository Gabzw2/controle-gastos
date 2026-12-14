"""Tema GATO COSMICO: telhados lunares e constelacoes.  Trabalho = observatorio no telhado; Lazer = telhados sob lua gigante com cometas;
Casa = sotao com claraboia redonda e planetario; Comer = cafe-terraco de telhado com lanternas estelares."""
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

NOME = "Gato Cósmico"
PAL = dict(pedra="#2a2a5a", pedra_claro="#5a5a9a", piso="#34346a", madeira="#4a3a6a", metal="#9a9ad0", ouro="#ffd878",
           luz="#cfc0ff", luz2="#9fe8ff", tecido="#6a3a9a", neblina="#14143a", folha="#6a6aff")


def _ceu(c, lua_x=330, lua_y=170, r=64, seed=3):
    ceus.degrade(c, [(0, "#06031c"), (170, "#16104a"), (320, "#2c2070"), (448, "#3a2a7a")])
    ceus.nebulosa(c, ["#5a2aa0", "#2a5ad0", "#c04aa0"], 10, 330, seed=seed, forca=0.45, brilho=0.1)
    ceus.estrelas(c, 230, 330, ("#dfe8ff", "#ffe8ff", "#ffffff"), grandes=5, seed=seed)
    lua(c, lua_x, lua_y, r, "#8f8ac0", halo="#8a7aff")
    cidade_silh(c, 440, "#14103a", seed=seed + 1, h=(30, 80), w=(24, 50), janelas="#ffd890", telhado="ponta")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (60, 1210):
        chamine(c, x, 470, 56, 190, "#120e30")
    for x, y, r in ((300, 450, 30), (900, 440, 26)):
        asteroide(c, x, y, r, r * 0.7, "#1a1448", seed=int(x))
    for _ in range(36):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 6), hx("#cfc0ff" if rng.random() < .6 else "#9fe8ff"), rng.uniform(.12, .3))


def _telhas(c, base="#3a3a7a", rim="#8a8aff", seed=5):
    chaos.terreno(c, base, "#22224a", "rocha", seed=seed, amp=8, rim=rim)
    for r in range(0, 6):
        y = 312 + r * 20
        for x in range(-10 + (r % 2) * 14, 1030, 28):
            c.L.fill(ell(x, y + 6, 14, 7) & ~ell(x, y + 2, 14, 7) & (pix.YY >= 304), hexa("#1c1c44"))


# ------------------------------------------------------------------------------------------------ TRABALHO
def t_longe(c): _ceu(c, 360, 150, 70, 3)
def t_fundo(c):
    ceus.silhueta(c, 330, 30, 40, "#1c1650", "#120e38", haze=0.35, haze_cor="#5a4aa0", seed=11)
    cidade_silh(c, 340, "#0e0a2a", seed=7, h=(50, 130), w=(34, 64), janelas="#ffd890", telhado="misto")
    constelacao(c, [(90, 60), (140, 92), (196, 70), (240, 118), (300, 96)], "#cfe8ff")
    constelacao(c, [(520, 50), (570, 88), (630, 64), (690, 100)], "#ffe8c0")
    # cupula do observatorio atras
    c.L.paint(ell(560, 300, 90, 90) & (pix.YY <= 300), hx("#3a3a7a"), ld=(-0.6, -0.8), tones=4, grain=0.2, seed=3)
    c.L.paint(rect(470, 296, 650, 344), hx("#2a2a5a"), ld=(-0.4, -0.8), tones=3)
    c.L.cut(rect(548, 224, 574, 300)); c.L.fill(rect(548, 224, 574, 300), hx("#0a0828"))
    c.L.glow(561, 262, 30, hx("#9fe8ff"), 0.4)
    for x in (140, 260):
        chamine(c, x, 346, 24, 70, "#2a2a5a")
def t_chao(c): _telhas(c, "#4a4a90", "#8a8aff", 5); chaos.aneis_runicos(c, (512,), cor="#9fe8ff", cor2="#ffd878", rx=110, ry=20)
def t_meio(c):
    telescopio(c, 300, GY, -55, 130, cor="#8a8ad0", ouro="#d8aa44")
    esfera_armilar(c, 190, GY, r=26, aneis="#d8aa44", nucleo="#9fe8ff")
    ty = mesa(c, 760, GY, w=170, h=36, tampo="#4a3a8a", perna="#2a1a6a")
    pergaminho(c, 730, ty - 2, 34); livro_aberto(c, 790, ty - 2, 40, luz="#cfc0ff", forca=0.45)
    orbe(c, 830, ty - 12, 8, "#9fe8ff")
    cadeira(c, 690, GY, 1, "#4a3a8a")
    planetario(c, 930, GY, 38)
    chamine(c, 70, GY + 4, 38, 90, "#2a2a5a"); chamine(c, 990, GY + 4, 30, 60, "#2a2a5a")
    pilha_livros(c, 140, GY, 3, 26, seed=2)
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ------------------------------------------------------------------------------------------------ LAZER
def l_longe(c): _ceu(c, 160, 120, 90, 7); estrelas_cadentes(c, 4, 200, seed=2)
def l_fundo(c):
    ceus.silhueta(c, 300, 26, 44, "#1c1650", "#120e38", haze=0.3, haze_cor="#5a4aa0", seed=13)
    lua(c, 560, 120, 46, "#8a84c0", halo="#8a7aff", seed=2)
    for i, (b, col) in enumerate(((310, "#1a1448"), (336, "#0e0a2a"))):
        telhados_curvos(c, b, col, seed=4 + i, n=7, x0=0, x1=768, esc=1.0, janelas="#ffd890")
    cometa(c, 300, 80, 70, "#9fe8ff", -0.5); cometa(c, 640, 190, 50, "#ffd8ff", -0.45)
def l_chao(c): _telhas(c, "#3e3e84", "#6a6af0", 8)
def l_meio(c):
    chamine(c, 140, GY + 4, 44, 100, "#3a3a7a"); chamine(c, 880, GY + 4, 36, 130, "#3a3a7a")
    poste(c, 280, GY + 2, 110, "#2a2a4a", "#9fe8ff", 0.5, 60)
    cristal_flutuante(c, 520, GY - 140, 32, "#7fe8ff")
    cesta(c, 700, GY + 2, 34, 22, "#6a4aa0"); novelo(c, 730, GY + 2, 9, "#ff8ad8")
    banco(c, 820, GY + 2, 76, "#4a3a8a")
    estrela_chao(c, 420, GY + 6, 5, "#fff2a0"); estrela_chao(c, 600, GY + 10, 4, "#9fe8ff")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ------------------------------------------------------------------------------------------------ CASA (sotao)
def c_longe(c): _ceu(c, 260, 160, 56, 9)
def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#2e2458", larg=16, seed=4)
    for x in (24, 384, 744):
        arq.pilastra(c, x, 0, 345, 12, cor="#4a3a7a")
    # vigas inclinadas do sotao
    c.L.fill(poly([(0, 0), (384, 0), (0, 130)]), hx("#1a1440")); c.L.fill(poly([(768, 0), (384, 0), (768, 130)]), hx("#1a1440"))
    janela_quadro(c, 300, 90, 470, 250, ceu=None, moldura="#6a4aa0", cruz=False)
    c.L.cut(ell(384, 170, 90, 90)); c.L.fill(ell(384, 170, 90, 90) & ~ell(384, 170, 84, 84), hx("#6a4aa0"))
    c.L.cut(ell(384, 170, 84, 84))
    constelacao(c, [(70, 180), (110, 210), (160, 190)], "#cfe8ff"); constelacao(c, [(600, 150), (650, 190), (700, 160)], "#ffe8c0")
    arq.rodape(c, 322, 345, "#3a2a6a")
    lanterna_papel(c, 160, 80, 10, "#cfc0ff", fio=80, forca=0.35); lanterna_papel(c, 620, 70, 10, "#9fe8ff", fio=70, forca=0.35)
def c_chao(c):
    chaos.tabuas(c, "#4a3a7a", seed=5, tile=260)
    c.L.paint(ell(512, 412, 260, 26), hx("#3a2a8a"), ld=(0, -1), tones=3, grain=0.2, seed=2)
    c.L.fill(ell(512, 412, 252, 20) & ~ell(512, 412, 244, 15), hx("#ffd878"))
def c_meio(c):
    cama(c, 240, GY + 4, 160, estrutura="#4a3a8a", colcha="#6a3aa0", travesseiro="#e8e0ff", altura=30)
    planetario(c, 560, GY, 42)
    pedestal(c, 800, GY, 40, 30, "#4a3a8a"); orbe(c, 800, GY - 48, 10, "#ff9ad8")
    novelo(c, 450, GY + 10, 8, "#9fe8ff")
    telescopio(c, 930, GY, -60, 90, cor="#8a8ad0", ouro="#d8aa44")
    pilha_livros(c, 90, GY, 3, 24, seed=5)
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ------------------------------------------------------------------------------------------------ COMER (cafe-terraco)
def m_longe(c): _ceu(c, 700, 140, 60, 11)
def m_fundo(c):
    ceus.silhueta(c, 320, 30, 40, "#1c1650", "#120e38", haze=0.3, haze_cor="#5a4aa0", seed=17)
    telhados_curvos(c, 330, "#14103a", seed=9, n=8, x0=0, x1=768, janelas="#ffd890")
    ceus.torres(c, [(120, 28, 110, "cupula"), (600, 30, 130, "ponta")], 338, "#0e0a2a", janelas="#ffd890")
    # toldo listrado
    for k, x in enumerate(range(0, 768, 48)):
        c.L.fill(poly([(x, 0), (x + 48, 0), (x + 44, 48), (x - 4, 48)]), hx("#6a3aa0" if k % 2 else "#a090d8"))
    for x in (60, 384, 708):
        c.L.paint(rect(x - 6, 40, x + 6, 345), hx("#4a3a7a"), ld=(-1, 0), tones=3)
    # guarda-corpo
    c.L.paint(rect(0, 300, 768, 308), hx("#4a3a7a"), ld=(0, -1), tones=3)
    for x in range(8, 768, 24):
        c.L.paint(rect(x, 308, x + 5, 345), hx("#3a2a6a"), ld=(-1, 0), tones=3)
    for x in (200, 540):
        lanterna_papel(c, x, 70, 11, "#ffd890", fio=24, forca=0.45)
def m_chao(c): chaos.tabuas(c, "#3a2a6a", seed=6, tile=200); chaos.tapete(c, y0=350, y1=426, x0=150, x1=880, cor="#4a2a8a", borda="#ffd878", faixa="#cfc0ff", losango=("#ffd878", "#2a1a6a"), brilho="#fff0b0")
def m_meio(c):
    for x in (360, 650):
        ty = mesa(c, x, GY + 4, w=120, h=34, tampo="#5a4a9a", perna="#2a1a6a", toalha="#a898d8" if x < 500 else "#6a3aa0")
        xicara(c, x - 24, ty, 10); xicara(c, x + 26, ty, 10); prato(c, x, ty, 14, "#ffd878")
        cadeira(c, x - 78, GY + 4, 1, "#5a4a9a"); cadeira(c, x + 78, GY + 4, -1, "#5a4a9a")
    balcao(c, 130, GY + 4, 200, 52, "#4a3a8a", "#6a4aaa", "#ffd878")
    maquina_cafe(c, 120, GY - 48, 40, 44, "#8a8ad0", "#9fe8ff")
    pedestal(c, 920, GY, 44, 30, "#4a3a8a"); orbe(c, 920, GY - 52, 10, "#cfc0ff")
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_NOITE = ("#06031C", "#3A2A7A")
def _estr(): return vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#FFFFFF", n=40, alfa=0.9, seed=3, periodo=4)
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_NOITE, luz=("#CFC0FF", "#0E0A2A"),
                    emissores=[emissor("RUNA", 12, 380, 330, 650, 392, "#9FE8FF", tam=1.4, periodo=7), emissor("BRILHO", 36, 0, 60, 1024, 380, "#CFC0FF", tam=1.4, periodo=6)],
                    vivos=[_estr(), vivo("COMETA", "LONGE", 60, 40, a=220, b=90, cor="#9FE8FF", n=1, alfa=0.9, seed=2, periodo=9)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#CFC0FF", "#0E0A2A"),
                 emissores=[emissor("BRILHO", 40, 0, 60, 1024, 380, "#CFC0FF", tam=1.4, periodo=6), emissor("VAGALUME", 10, 24, 200, 1000, 390, "#9FE8FF", "#FFD8FF", tam=1.4, periodo=12, frente=True)],
                 vivos=[_estr(), vivo("COMETA", "LONGE", 200, 30, a=240, b=110, cor="#FFD8FF", n=1, alfa=0.9, seed=4, periodo=7),
                        vivo("NUVENS", "FUNDO", 0, 110, a=768, b=70, cor="#6A5AB0", n=3, alfa=0.35, seed=5, periodo=50)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOITE, luz=("#CFC0FF", "#0E0A2A"),
                emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#CFC0FF", tam=1.4, periodo=6), emissor("RUNA", 8, 400, 300, 700, 380, "#FF9AD8", tam=1.2, periodo=8)],
                vivos=[vivo("ESTRELAS", "FUNDO", 300, 90, a=170, b=170, cor="#FFFFFF", n=18, alfa=0.9, seed=6, periodo=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_NOITE, luz=("#FFD890", "#0E0A2A"),
                 emissores=[emissor("BRILHO", 30, 0, 60, 1024, 380, "#FFD890", tam=1.4, periodo=6), emissor("VAGALUME", 8, 24, 200, 1000, 390, "#FFD890", "#9FE8FF", tam=1.4, periodo=12, frente=True)],
                 vivos=[_estr(), vivo("COLUNA", "MEIO", 360, 330, a=60, b=10, cor="#F0F0FF", n=4, alfa=0.2, seed=6, periodo=4.8)]),
}
