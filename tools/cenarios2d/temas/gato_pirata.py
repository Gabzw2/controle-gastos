"""Tema GATO PIRATA: porto pirata e docas.  Trabalho = convés do navio com leme, canhoes e mastro; Lazer = docas ao por do sol com barris e redes;
Casa = cabine do capitao com janela traseira e mapa; Comer = taverna do porto com lustre de roda e barris."""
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
NOME = "Gato Pirata"
PAL = dict(pedra="#6a5a4a", pedra_claro="#9a8a70", piso="#7a5430", madeira="#6a4428", metal="#8a8a94", ouro="#e8c050",
           luz="#ffd890", luz2="#ff9a50", tecido="#a82a2a", neblina="#4a3a30", folha="#3a8a4a")


def _ceu(c, seed=3, barcos=True):
    ceus.degrade(c, [(0, "#3a5a98"), (150, "#c07a6a"), (260, "#f0a860"), (330, "#f8c878"), (448, "#2a5a7a")])
    ceus.nuvens(c, [(100, 80, 80, 14, "#e8a080"), (360, 130, 100, 16, "#f0b080"), (460, 60, 50, 10, "#e8a080")], seed=seed)
    c.L.glow(256, 300, 160, hx("#ffd890"), 0.5, ry=60)
    c.L.fill(ell(256, 300, 34, 34) & (pix.YY <= 330), hx("#fff0b0"))
    agua(c, 330, 448, "#d88a60", "#1a4a6a", "#ffe8b0", seed=seed)
    if barcos:
        barcos_silh(c, 336, "#2a1a20", (120, 400), 0.9)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (60, 1210):
        c.L.paint(rect(x - 16, 0, x + 16, 470), hx("#1a0e08"), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    for x in (300, 700, 1000):
        c.L.fill(line([(x - 60, 0), (x - 20, 40 + (x % 30)), (x + 30, 6), (x + 70, 36)], 2), (30, 20, 14))
    for _ in range(20):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(3, 7), hx("#ffcf90"), rng.uniform(.08, .2))


def _tabuas_navio(c, base="#8a5a30", seed=4):
    chaos.tabuas(c, base, seed=seed, tile=240)


# ---------------------------------------------------------------------------------------------- TRABALHO (convés)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    barcos_silh(c, 300, "#3a2a30", (90, 560), 1.6)
    ceus.silhueta(c, 280, 30, 34, "#5a4a5a", "#3a2a3a", haze=0.4, haze_cor="#f0a860", seed=12)
    for x in (60, 710):   # cordame
        c.L.fill(line([(x, 0), (x + (60 if x < 300 else -60), 300)], 1), (50, 34, 24))
    c.L.paint(rect(0, 306, 768, 316), hx("#6a4428"), ld=(0, -1), tones=3)
    for x in range(8, 768, 22): c.L.paint(rect(x, 316, x + 4, 345), hx("#4a2e18"), ld=(-1, 0), tones=3)
def t_chao(c): _tabuas_navio(c)
def t_meio(c):
    luz_sol(c, 256, 40, "#ffb870", 0.5)
    mastro(c, 230, 20, GY + 6, 16, "#5a3a20", "#b8a888", 150, 170, True)
    leme(c, 760, GY + 4, 36)
    canhao(c, 560, GY + 4, 1); canhao(c, 940, GY + 4, -1)
    ty = mesa(c, 400, GY + 4, w=120, h=26, tampo="#6a4428", perna="#3a2410")
    mapa_parede(c, 400, ty - 12, 60, 30); jarra(c, 440, ty, 14, "#3a8a4a")
    barril(c, 90, GY + 4, 30, 40, "#5a3a20"); barril(c, 124, GY + 4, 26, 34, "#6a4428")
    bau(c, 880, GY + 4, 44, 28, "#5a3a20", "#e8c050", ouro=True, aberto=True)
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (docas)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    agua(c, 300, 345, "#d88a60", "#2a5a7a", "#ffe8b0", seed=3)
    barcos_silh(c, 304, "#2a1a20", (160, 520), 1.9)
    telhados_curvos(c, 300, "#3a2a30", seed=3, n=4, x0=480, x1=768, esc=0.9, janelas="#ffcf70")
    c.L.paint(poly([(40, 300), (120, 300), (100, 250), (60, 250)]), hx("#3a2a30"), ld=(-1, 0), tones=3)
    for x in (120, 560, 700): c.L.fill(line([(x, 304), (x, 250)], 2), (40, 30, 24)); c.L.fill(poly([(x, 250), (x + 22, 256), (x, 262)]), hx("#c02a2a"))
def l_chao(c): cais(c, 340, 0, 1024, "#8a5a30", True, 108)
def l_meio(c):
    barril(c, 100, GY + 4, 32, 44, "#5a3a20"); barril(c, 140, GY + 4, 28, 38, "#6a4428"); barril(c, 120, GY - 42, 26, 34, "#6a4428")
    bau(c, 280, GY + 4, 46, 28, "#5a3a20", "#e8c050")
    poste(c, 480, GY + 2, 140, "#3a2a20", "#ffcf80", 0.55, 70)
    luz_sol(c, 256, 40, "#ffb870", 0.5)
    mastro(c, 900, 120, GY + 6, 10, "#5a3a20", None, 0, 0, False)
    c.L.paint(poly([(905, 126), (960, 136), (905, 160)]), hx("#1a1a22"), ld=(-0.5, -0.5), tones=3)
    fogueira(c, 700, GY + 6, 30, "#ffa040", 0.55, 44)
    cesta(c, 340, GY + 6, 34, 22, "#b08848")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (cabine)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#5a3a20", larg=24, seed=3, horizontal=True)
    janela_quadro(c, 260, 70, 560, 240, ceu=None, moldura="#3a2410", cruz=True)
    c.L.cut(rect(264, 74, 556, 236))
    c.L.fill(rect(262, 150, 558, 154), hx("#3a2410")); c.L.cut(rect(264, 76, 275, 236))
    c.L.shaft([(260, 70), (560, 70), (700, 345), (140, 345)], hx("#ffd890"), 0.15)
    mapa_parede(c, 120, 90, 100, 70); mapa_parede(c, 660, 110, 70, 50, "#d8c498")
    for x in (30, 740): arq.pilastra(c, x, 0, 345, 14, cor="#3a2410")
    arq.viga_teto(c, h=16, cor="#2a1808", passo=96, larg=10); arq.rodape(c, 322, 345, "#3a2410")
    lustre(c, 420, 60, 24, "#6a5a3a", "#ffd070", 4, 30, "CHAMA", 0.3)
def c_chao(c): chaos.tabuas(c, "#7a5030", seed=5, tile=260); chaos.tapete(c, y0=352, y1=430, x0=200, x1=820, cor="#7a1a1a", borda="#e8c050", faixa="#b04a3a", losango=None, franjas="#e8c050")
def c_meio(c):
    cama(c, 200, GY + 4, 160, estrutura="#5a3a20", colcha="#a82a2a", travesseiro="#e8e0d0", altura=30)
    bau(c, 600, GY + 4, 60, 34, "#5a3a20", "#e8c050", ouro=True, aberto=True)
    esfera_armilar(c, 760, GY + 4, 22, "#e8c050", "#58d8ff")
    ty = mesa(c, 880, GY + 4, w=110, h=30, tampo="#6a4428", perna="#3a2410")
    pergaminho(c, 860, ty, 24); calice(c, 900, ty, "#c8a850", "#8a1e3a")
    barril(c, 70, GY + 4, 26, 34, "#5a3a20")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (taverna)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#4a2e18", larg=20, seed=6)
    for x in (30, 250, 510, 740): arq.pilastra(c, x, 0, 345, 16, cor="#2a1808")
    arq.viga_teto(c, h=18, cor="#2a1808", passo=128, larg=12)
    for x in (110, 400, 640): c.L.paint(ell(x, 160, 44, 44), hx("#5a3a20"), ld=(-0.5, -0.8), tones=4); c.L.fill(ell(x, 160, 36, 36), hx("#2a1808")); c.L.fill(ell(x, 160, 30, 30) & ~ell(x, 160, 26, 26), hx("#7a5030"))
    mapa_parede(c, 520, 70, 90, 56)
    for x in (110, 400, 640): c.L.cut(ell(x, 160, 34, 34)); c.L.fill(ell(x, 160, 34, 34), hx("#3a7aa8")); c.L.glow(x, 160, 40, hx("#ffd890"), 0.2)
    estandarte(c, 40, 20, 24, 100, "#1a1a22", "#e8e0c0", "estrela")
    arq.rodape(c, 322, 345, "#2a1808")
    lustre(c, 420, 90, 30, "#4a3a2a", "#ffd070", 6, 50, "CHAMA", 0.35)
def m_chao(c): chaos.tabuas(c, "#6a4428", seed=7, tile=200)
def m_meio(c):
    balcao(c, 190, GY + 4, 280, 60, "#4a2e18", "#6a4428", "#e8c050")
    for x in (110, 160, 240): calice(c, x, GY - 58, "#c8a850", "#8a1e3a")
    barril(c, 330, GY + 4, 34, 46, "#5a3a20")
    for x in (640, 860):
        ty = mesa(c, x, GY + 4, w=130, h=30, tampo="#6a4428", perna="#3a2410")
        calice(c, x - 30, ty, "#c8a850", "#8a1e3a"); jarra(c, x + 6, ty, 14, "#8a5a30"); assado(c, x + 36, ty, 22, "#a85a2a")
        barril(c, x - 80, GY + 4, 24, 28, "#5a3a20")
    mastro(c, 990, 30, GY + 6, 12, "#4a2e18", None, 0, 0, False)
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_POR = ("#3A5A98", "#2A5A7A")
def _ondas(): return emissor("BRILHO", 22, 0, 300, 1024, 400, "#FFE8B0", tam=1.5, periodo=4)
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_POR, luz=("#FFD890", "#2A1A20"),
                    emissores=[_ondas()], vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.5, b=120, cor="#2A1A20", n=5, seed=3), vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#F0B080", n=3, alfa=0.7, seed=2, periodo=40)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_POR, luz=("#FFB870", "#2A1A20"),
                 emissores=[_ondas(), emissor("FAISCA", 6, 650, 330, 750, 392, "#FFA040", tam=1.2, periodo=3)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 60, a=3.5, b=120, cor="#2A1A20", n=6, seed=4), vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#F0B080", n=3, alfa=0.7, seed=2, periodo=40)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_POR, luz=("#FFD890", "#2A1A20"),
                emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFE8B0", tam=1.3, periodo=6)], vivos=[vivo("FEIXE", "FUNDO", 300, 70, a=240, b=280, cor="#FFD890", n=1, alfa=0.14, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_POR, luz=("#FFB060", "#2A1A20"),
                 emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFCF80", tam=1.3, periodo=6)], vivos=[vivo("COLUNA", "MEIO", 640, 330, a=50, b=12, cor="#E8E0D0", n=4, alfa=0.15, seed=3, periodo=5)]),
}

# ====== CAPRICHO (rodada 2)
def X_t_fundo(c):
    rede_pesca(c, 20, 120, 120, 250); bandeira_pirata(c, 600, 70, 70, 46)
    c.L.fill(line([(600, 60), (600, 200)], 2), hx("#3a2410"))
    for x in (160, 340, 520): lampiao(c, x, 150 + (x % 3) * 8, "#ffcf70", 0.35, 70)
    for x, y in ((420, 90), (470, 70), (380, 60)): gaivota_silh(c, x, y, 1.0, "#f0ece0")
def X_t_meio(c):
    ancora(c, 70, GY + 6, 60); corda_rolo(c, 200, GY + 6); balas_canhao(c, 1000, GY + 6, 6)
    caixote(c, 330, GY + 4, 32, 28); caixote(c, 366, GY + 4, 30, 24); caixote(c, 348, GY - 24, 28, 22)
    bandeira_pirata(c, 800, GY - 160, 0, 0) if False else None
def X_t_chao(c):
    pegadas_gato(c, 400, 620, 414, 8, "#3a2410", 70, 3)
def X_t_frente(c): pass

def X_l_fundo(c):
    c.L.paint(poly([(330, 300), (338, 210), (356, 210), (364, 300)]), hx("#e8e0d0"), ld=(-0.8, -0.2), tones=3)
    c.L.fill(rect(335, 226, 361, 236), hx("#c02a2a")); c.L.paint(rect(333, 196, 361, 210), hx("#3a2a30"), ld=(0, -1), tones=3); c.L.fill(rect(338, 200, 356, 208), hx("#fff0a0"))
    c.L.paint(poly([(331, 196), (347, 180), (363, 196)]), hx("#8a2a2a"), ld=(-0.4, -1), tones=3)
    c.L.glow(347, 204, 40, hx("#fff0a0"), 0.5); luz_prop(c, 347, 204, 80, "#fff0a0", 0.35, "PULSO", glow=0.0)
    rede_pesca(c, 640, 190, 740, 290)
    for x, y, s in ((200, 70, 1.0), (250, 90, 0.8), (560, 60, 1.1), (610, 80, 0.8)): gaivota_silh(c, x, y, s)
def X_l_meio(c):
    ancora(c, 330, GY + 6, 50) if False else None
    caixote(c, 220, GY + 4, 34, 30); caixote(c, 254, GY + 4, 30, 26); caixote(c, 238, GY - 28, 30, 24)
    corda_rolo(c, 780, GY + 6, 15); balas_canhao(c, 860, GY + 6, 3)
    for x in (30, 1000): lampiao(c, x, GY - 70, "#ffcf70", 0.35, 0) if False else None
    for x in (800, 830, 860): c.L.fill(line([(x, GY + 4), (x + 3, GY - 40)], 2), hx("#6a4a2a")) if False else None
def X_l_chao(c): pegadas_gato(c, 380, 640, 412, 8, "#3a2410", 70, 4)
def X_l_frente(c): pass

def X_c_fundo(c):
    bandeira_pirata(c, 60, 150, 52, 34) if False else None
    c.L.fill(line([(110, 200), (150, 232)], 3), hx("#c8d0e0")); c.L.fill(line([(150, 200), (110, 232)], 3), hx("#c8d0e0")); c.L.fill(rect(122, 214, 138, 218), hx("#6a4a2a"))
    c.L.fill(line([(700, 180), (740, 212)], 3), hx("#c8d0e0")); c.L.fill(line([(740, 180), (700, 212)], 3), hx("#c8d0e0")); c.L.fill(rect(712, 194, 728, 198), hx("#6a4a2a"))
    prateleira(c, 600, 250, 100, "livros", "#3a2410", seed=3) if False else None
    prateleira(c, 40, 270, 110, "frascos", "#3a2410", seed=4)
    bussola(c, 200, 100, 12); quadro_pequeno(c, 590, 190, 50, 36, "#3a2410", "#d8c498", "paisagem") if False else None
    lampiao(c, 80, 80, "#ffcf70", 0.35, 50); lampiao(c, 690, 90, "#ffcf70", 0.35, 50)
    luz_prop(c, 410, 150, 170, "#ffb870", 0.55, "PULSO", glow=0.0, solar=True)
def X_c_meio(c):
    garrafa_navio(c, 870, GY - 30) if False else None
    corda_rolo(c, 450, GY + 6, 14) if False else None
    ancora(c, 960, GY + 6, 56); caixote(c, 40, GY + 4, 30, 26)
    c.L.paint(rect(310, GY - 36, 340, GY + 4), hx("#5a3a20"), ld=(-0.7, -0.4), tones=3)
    garrafa_navio(c, 326, GY - 36)
def X_c_chao(c): tapete_estilo(c, "ondas", 352, 430, 200, 820, "#7a1a1a", "#b04a3a", "#e8c050")
def X_c_frente(c): pass

def X_m_fundo(c):
    lareira(c, 250, 345, 150, 110, "#ff8030", "#4a3a2a", "BRASA", 0.8)
    for i, x in enumerate((470, 530)): c.L.fill(line([(x, 20), (x, 40 + i * 6)], 1), hx("#3a2a20")); c.L.paint(ell(x, 56 + i * 6, 10, 15), hx("#a85a3a"), ld=(-0.5, -0.8), tones=3)
    for x in (560, 600, 640): c.L.fill(line([(x, 22), (x, 30)], 1), hx("#8a8e9a")); c.L.fill(rect(x - 4, 30, x + 4, 42), hx("#c8a850"))
    alvo_arco(c, 700, 260, 18, "#e8dcc0", "#2a1808", 2)
    prateleira(c, 420, 270, 100, "frascos", "#3a2410", seed=5)
    bandeira_pirata(c, 700, 100, 46, 32)
    lampiao(c, 190, 120, "#ffcf70", 0.35, 80)
def X_m_meio(c):
    garrafa_navio(c, 300, GY - 62) if False else None
    caixote(c, 40, GY + 4, 30, 26); caixote(c, 1000, GY + 4, 30, 26); balas_canhao(c, 960, GY + 6, 3)
def X_m_chao(c): tapete_estilo(c, "ondas", 358, 428, 480, 960, "#5a2a14", "#8a5a30", "#c8a850") if False else None
def X_m_frente(c): pass

AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], fundo=X_t_fundo, meio=X_t_meio, chao=X_t_chao,
                     vivos=[vivo("PASSAROS", "FUNDO", 0, 40, a=3.5, b=90, cor="#F0ECE0", n=4, seed=8), vivo("SOBE", "MEIO", 0, 250, a=1024, b=130, cor="#FFE8B0", n=8, alfa=0.7, seed=3, periodo=8, plus=True)]),
    "lazer": mais(_AMB_BASE["lazer"], fundo=X_l_fundo, meio=X_l_meio, chao=X_l_chao,
                  vivos=[vivo("PASSAROS", "FUNDO", 0, 30, a=3.5, b=90, cor="#F0ECE0", n=4, seed=9), vivo("COLUNA", "MEIO", 700, 372, a=70, b=20, cor="#6A5A50", n=5, alfa=0.2, seed=2, periodo=5)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio, chao=X_c_chao,
                 vivos=[vivo("SOBE", "MEIO", 200, 100, a=600, b=270, cor="#FFD890", n=10, alfa=0.7, seed=3, periodo=9, plus=True)]),
    "comer": mais(_AMB_BASE["comer"], fundo=X_m_fundo, meio=X_m_meio,
                  vivos=[vivo("CHAMA", "FUNDO", 220, 300, a=60, b=44, cor="#FF8A30", cor2="#FFD070", n=1, seed=3), vivo("SOBE", "MEIO", 100, 100, a=800, b=270, cor="#FFD890", n=8, alfa=0.7, seed=4, periodo=9, plus=True)]),
}
