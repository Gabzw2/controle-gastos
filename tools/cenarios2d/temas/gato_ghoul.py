"""Tema GATO GHOUL: cafeteria sombria e cidade noturna chuvosa.  Trabalho = balcao do cafe com maquina e xicaras; Lazer = rua molhada com neon, poste e vitrine;
Casa = apartamento escuro com sofa e janela de chuva; Comer = mesinhas do cafe junto a janelao com chuva."""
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
NOME = "Gato Ghoul"
PAL = dict(pedra="#2a2c34", pedra_claro="#4a4e5a", piso="#3a3430", madeira="#3a2a22", metal="#8a8e9a", ouro="#c8a060",
           luz="#ffb070", luz2="#ff3a5a", tecido="#6a1a2a", neblina="#14161c", folha="#3a5a4a")


def _ceu(c, seed=3):
    ceus.degrade(c, [(0, "#0a0c12"), (170, "#161c26"), (300, "#26303c"), (448, "#2e3640")])
    ceus.nuvens(c, [(90, 70, 110, 16, "#1a222c"), (360, 120, 130, 18, "#1a222c"), (460, 40, 60, 12, "#1a222c")], seed=seed)
    cidade_silh(c, 405, "#0c1016", seed=seed + 2, h=(80, 200), w=(24, 48), janelas="#ffb070", telhado="plana")
    ceus.arvores_silh(c, 440, "#080a0e", n=4, h=(30, 50), larg=(20, 30), tipo="copa", seed=seed)
    chuva_fundo(c, 90, "#6a7a90", seed)
    neon(c, 130, 250, 40, 14, "#ff3a5a"); neon(c, 360, 220, 30, 12, "#3affc8")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (50, 1230):
        c.L.paint(rect(x - 22, 0, x + 22, 470), hx("#0a0c10"), ld=(-1, 0), tones=3)
    for x in (260, 620, 960):
        c.L.fill(line([(x, 0), (x, 60 + x % 30)], 2), (20, 22, 28))
    chuva_fundo(c, 110, "#8a9ab0", seed + 5, 1280)
    for _ in range(14):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(3, 7), hx("#ff3a5a" if rng.random() < .4 else "#ffb070"), rng.uniform(.08, .16))


def _tijolo(c, cor="#4a2a2a", seed=3):
    arq.parede_pedra(c, 0, 345, cor=cor, bloco=11, seed=seed, escurece_topo=0.5)


# ---------------------------------------------------------------------------------------------- TRABALHO (balcao do cafe)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    _tijolo(c, "#3a2a2e", 3)
    c.L.paint(rect(60, 70, 330, 250), hx("#1a1a20"), ld=(0, -1), tones=3)   # quadro-menu
    for r in range(6): c.L.fill(line([(80, 92 + r * 26), (80 + 60 + (r * 37) % 120, 92 + r * 26)], 1), hx("#e8e0c0"))
    c.L.fill(rect(300, 90, 312, 104), hx("#c8503a"))
    prateleira_frascos(c, 580, 120, 220, 3, 6, ("#c8a060", "#8a5a30", "#e8e0c0", "#6a1a2a"), "#2a1a14")
    arq.janela(c, 450, 60, 250, 56, estilo="retangular", cor="#2a2c34", vidro=None)
    neon(c, 640, 60, 80, 26, "#ff3a5a")
    for x in (180, 480, 700): lanterna_papel(c, x, 50, 10, "#ffb070", fio=50, forca=0.4)
    arq.rodape(c, 322, 345, "#1a1a20")
def t_chao(c): chaos.lajes(c, "#34302e", tile=80, seed=3, haze=("#14161c", 0.4, 60))
def t_meio(c):
    balcao(c, 230, GY + 4, 340, 66, "#2a1a14", "#4a2e22", "#c8a060")
    maquina_cafe(c, 130, GY - 62, 50, 56, "#6a6a74", "#ffb070")
    for x in (230, 290, 340): xicara(c, x, GY - 62, 11)
    pao(c, 380, GY - 62, 14)
    for x in (700, 800, 900): c.L.paint(rect(x - 3, GY - 40, x + 3, GY + 4), hx("#3a2a22"), ld=(-1, 0), tones=3); c.L.paint(ell(x, GY - 42, 16, 5), hx("#6a1a2a"), ld=(0, -1), tones=3)
    ty = mesa(c, 850, GY + 4, w=1, h=1) if False else None
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (rua chuvosa)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    cidade_silh(c, 346, "#10141a", seed=5, h=(120, 300), w=(50, 90), janelas="#ffb070", telhado="plana")
    c.L.paint(rect(300, 170, 520, 346), hx("#1a141a"), ld=(-0.4, -0.5), tones=3)    # fachada do cafe
    vitrine(c, 322, 230, 430, 330, "#ffb070"); c.L.fill(rect(450, 240, 500, 340), hx("#2a1a14"))
    neon(c, 330, 190, 160, 26, "#ff3a5a"); c.L.fill(rect(350, 198, 380, 208), hx("#ffb0b0"))
    neon(c, 60, 140, 50, 22, "#3affc8"); neon(c, 640, 120, 60, 30, "#ff8a3a")
    chuva_fundo(c, 160, "#6a7a90", 4, 768)
def l_chao(c):
    chaos.lajes(c, "#2e2e36", tile=100, seed=5, haze=("#14161c", 0.4, 60))
    chaos.poca(c, 300, 414, 150, 16, cor="#2a3a50", brilho="#ff7a8a", seed=1); chaos.poca(c, 760, 420, 170, 14, cor="#2a3a50", brilho="#7affd8", seed=2)
def l_meio(c):
    poste(c, 150, GY + 2, 150, "#1a1c22", "#ffb070", 0.6, 80)
    poste(c, 900, GY + 2, 140, "#1a1c22", "#ffb070", 0.6, 80)
    c.L.paint(rect(60, GY - 40, 100, GY + 4), hx("#3a4a44"), ld=(-0.5, -0.5), tones=3); c.L.fill(rect(56, GY - 44, 104, GY - 38), hx("#2a3a34"))   # lixeira
    barril(c, 1000, GY + 4, 26, 34, "#3a3a44")
    c.L.paint(poly([(700, GY + 4), (700, GY - 20), (760, GY - 20), (760, GY + 4)]), hx("#2a2c34"), ld=(-0.5, -0.5), tones=3)   # bueiro/caixa
    cesta(c, 520, GY + 8, 30, 20, "#4a3a2a") if False else None
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (apartamento)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#3a3238", "#26202a", seed=3, ruido=0.7)
    janela_quadro(c, 90, 60, 330, 250, ceu=None, moldura="#1a1a20", cruz=True)
    c.L.cut(rect(94, 64, 326, 246))
    c.L.fill(rect(94, 64, 326, 246) & (pix.YY > 0), hx("#10141c")); c.L.cut(rect(94, 64, 326, 246))
    espelho_ou_quadro(c, 520, 100, 70, 90, "#1a1a20", "#6a1a2a"); espelho_ou_quadro(c, 640, 110, 54, 60, "#1a1a20", "#3a5a6a")
    neon(c, 430, 70, 40, 14, "#ff3a5a")
    arq.rodape(c, 316, 345, "#1a1a20")
    lanterna_papel(c, 640, 60, 10, "#ffb070", fio=60, forca=0.35)
def c_chao(c): chaos.tabuas(c, "#3a2e2a", seed=5, tile=240); tapete_redondo(c, 500, 410, 180, 22, "#4a1a2a", "#c8a060")
def c_meio(c):
    sofa(c, 760, GY + 6, 190, "#5a2a3a", "#c8a060")
    ty = mesa(c, 940, GY + 4, w=1, h=1) if False else None
    estante(c, 80, GY + 4, 90, 170, "#2a1a14", seed=3, itens=["#6a1a2a", "#8a8e9a", "#c8a060", "#3a5a4a"])
    c.L.fill(line([(240, GY - 80), (240, GY + 4)], 2), (30, 30, 36)); c.L.paint(poly([(222, GY - 80), (258, GY - 80), (250, GY - 100), (230, GY - 100)]), hx("#ffb070"), ld=(0, -1), tones=3)   # abajur
    c.L.glow(240, GY - 92, 50, hx("#ffb070"), 0.45); c.luz(240, GY - 92, 60, hx("#ffb070"), 0.4, "PULSO"); c.fonte(240, GY - 92, hx("#ffb070"), 0.4, 300, prof=30, tremor=0.1)
    xicara(c, 330, GY + 4, 10); novelo(c, 420, GY + 8, 8, "#6a1a2a")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (mesinhas junto ao janelao)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    _tijolo(c, "#34262a", 7)
    c.L.cut(rect(60, 50, 708, 290))
    c.L.paint(rect(52, 42, 716, 50), hx("#1a1a20"), ld=(0, -1), tones=3); c.L.paint(rect(52, 290, 716, 298), hx("#1a1a20"), ld=(0, -1), tones=3)
    for x in (52, 276, 492, 708): c.L.paint(rect(x, 42, x + 8, 298), hx("#1a1a20"), ld=(-1, 0), tones=3)
    neon(c, 100, 300, 70, 16, "#ff3a5a") if False else None
    for x in (160, 400, 620): lanterna_papel(c, x, 40, 12, "#ffb070", fio=40, forca=0.45)
    arq.rodape(c, 322, 345, "#1a1a20")
def m_chao(c): chaos.lajes(c, "#34302e", tile=80, seed=6, haze=("#14161c", 0.4, 60)); chaos.tapete(c, y0=356, y1=430, x0=560, x1=980, cor="#4a1a2a", borda="#c8a060", faixa="#8a3a4a", losango=None)
def m_meio(c):
    for x in (160, 260):
        ty = mesa(c, x, GY + 4, w=80, h=34, tampo="#4a2e22", perna="#1a1a20")
        xicara(c, x - 14, ty, 10); xicara(c, x + 16, ty, 10)
        cadeira(c, x - 52, GY + 4, 1, "#2a2a34"); cadeira(c, x + 52, GY + 4, -1, "#2a2a34")
    ty = mesa(c, 780, GY + 4, w=120, h=34, tampo="#4a2e22", perna="#1a1a20")
    xicara(c, 750, ty, 10); prato(c, 790, ty, 14, "#e8c070"); jarra(c, 830, ty, 14, "#3a5a4a")
    cadeira(c, 700, GY + 4, 1, "#2a2a34"); cadeira(c, 860, GY + 4, -1, "#2a2a34")
    c.L.paint(rect(940, GY - 64, 970, GY + 4), hx("#3a2a22"), ld=(-1, 0), tones=3); c.L.paint(ell(955, GY - 80, 28, 28), hx("#3a5a4a"), ld=(-0.5, -0.8), tones=4)   # planta
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_NOITE = ("#0A0C12", "#2E3640")
def _br(n=18): return emissor("BRILHO", n, 0, 60, 1024, 380, "#FF7A5A", tam=1.3, periodo=6)
def _chuva(a, b, n=70): return vivo("NEVE", "FUNDO", 0, 0, a=a, b=b, cor="#8AA0B8", n=min(n, 80), alfa=0.5, seed=3, periodo=1.2)

# ============================================================ CAPRICHO (rodada 2): densidade, luz propria, chuva de verdade, molduras
_AZ = "#3affc8"; _RS = "#ff3a5a"; _AM = "#ffb070"
def _frente_chuva(c, seed=1, n=170):
    chuva_traco(c, 0, 0, 1280, 440, n=n, cor="#c0d0e4", seed=seed, comp=(18, 40), inc=0.2, alfa=120)
    vinheta_frente(c, "#04060a", 0.55, 120)
    planta_frente(c, 36, 470, 110, "#0e2018", "#183428", 8, seed=seed)
    planta_frente(c, 1244, 470, 120, "#0e2018", "#183428", 8, seed=seed + 3)

def X_t_fundo(c):
    prateleira(c, 338, 150, 100, "xicaras", "#3a2a22", seed=3); prateleira(c, 338, 190, 100, "latas", "#3a2a22", seed=4)
    relogio_parede(c, 385, 62, 17, "#e8e0c0", "#2a1a14")
    quadros_fila(c, [(530, 250, 44, 30, "#2a1a14", "#6a4a3a", "paisagem"), (582, 262, 30, 24, "#2a1a14", "#4a6a7a", "pata")])
    gotas_janela(c, 450, 60, 506, 250, 22, seed=2)
    for yy in (14, 26): c.L.fill(rect(0, yy, 768, yy + 4), hx("#1a1a20")); c.L.fill(rect(0, yy, 768, yy), hx("#4a4e5a"))     # canos no teto
    c.L.fill(rect(36, 248, 328, 252), hx("#2a1a14")); c.L.fill(rect(60, 236, 76, 248), hx("#e8e0c0"))            # calha do giz
    luz_prop(c, 640, 236, 70, _RS, 0.25, glow=0.0)
    chuva_traco(c, 450, 60, 506, 250, 14, "#8aa0c0", seed=3, comp=(6, 12))
def X_t_meio(c):
    sacos(c, 70, GY + 4, 3, "#8a6a40"); estande_guarda_chuva(c, 640 + 330, GY + 4)
    cabideiro(c, 1000, GY + 4, 118)
    c.L.paint(rect(250, GY - 82, 330, GY - 62), hx("#14161c"), ld=(0, -1), tones=3); c.L.fill(rect(254, GY - 79, 326, GY - 66), hx("#ffcf90")); c.luz(290, GY - 72, 50, hx("#ffcf90"), 0.3, "PULSO")  # vitrine de doces
    placa_seta(c, 20, GY + 4, 0, textos=0) if False else None
    c.L.paint(poly([(690, GY + 4), (700, GY - 54), (740, GY - 54), (750, GY + 4)]), hx("#2a2c34"), ld=(-0.5, -0.5), tones=3); c.L.fill(rect(704, GY - 48, 736, GY - 24), hx("#e8e0c0")); c.L.fill(rect(708, GY - 44, 728, GY - 42), hx("#6a1a2a"))
def X_t_chao(c):
    chaos.poca(c, 1000, 408, 70, 8, cor="#2a3a50", brilho="#ffb070", seed=5)
    pegadas_gato(c, 380, 640, 404, 8, "#14161c", 120, 3)
def X_t_frente(c): _frente_chuva(c, 31, 110)

def X_l_fundo(c):
    calha_pingo(c, 296, 170, 346); calha_pingo(c, 522, 170, 346)
    for x in (80, 600): quadro_pequeno(c, x, 200, 0, 0, "#14141a", "#14141a") if False else None
    guirlanda(c, 40, 280, 120, ("#ff3a5a", "#3affc8", "#ffb070"), 10, 12, luz=True, seed=2)
    guirlanda(c, 560, 740, 140, ("#ffb070", "#ff3a5a", "#3affc8"), 8, 12, luz=True, seed=3)
    c.L.paint(rect(552, 250, 640, 345), hx("#1a141a"), ld=(-0.4, -0.5), tones=3); c.L.fill(rect(562, 262, 580, 345), hx("#2a1a14")); c.L.fill(rect(590, 262, 630, 300), hx("#ffb070")); c.luz(610, 281, 50, hx("#ffb070"), 0.3, "PULSO")
    chuva_traco(c, 0, 0, 768, 346, 180, "#7a8aa0", seed=11, comp=(6, 14), alfa=110)
    c.L.glow(380, 300, 90, hx("#ff3a5a"), 0.25, ry=40)
def X_l_chao(c):
    respingos(c, 372, 446, 0, 1024, 90, "#b8c8e0", seed=5)
    for x, k in ((200, "#ff7a8a"), (520, "#ffb070"), (880, "#7affd8")):
        c.L.glow(x, 400, 60, hx(k), 0.18, ry=14)
    pegadas_gato(c, 340, 600, 410, 7, "#0c0e12", 140, 4)
def X_l_meio(c):
    maquina_venda(c, 330, GY + 4, 48, 90, "#3a4a6a", "#7affd8", 0.4)
    hidrante(c, 60, GY + 4); bicicleta(c, 830, GY + 4); caixa_correio(c, 1000, GY + 4)
    tenda_listrada(c, 330, 2, 0, 0, "#3a3a44", "#8a1a2a") if False else None
    estande_guarda_chuva(c, 720, GY + 4)
def X_l_frente(c):
    _frente_chuva(c, 41, 200)
    galho_frente(c, -1, "#0c0e12", ("#2a3a30", "#2a3a30"), seed=3, comp=260, folha="#16241c", n_flor=14)

def X_c_fundo(c):
    c.L.paint(rect(330, 40, 420, 56), hx("#1a1a20"), ld=(0, -1), tones=3)  # trilho de luz
    for x in (350, 380, 410): c.L.fill(ell(x, 60, 4, 3), hx("#ffb070")); c.L.glow(x, 62, 18, hx("#ffb070"), 0.3)
    c.luz(380, 62, 60, hx("#ffb070"), 0.3, "PULSO")
    quadros_fila(c, [(470, 210, 50, 36, "#1a1a20", "#3a4a5a", "paisagem"), (540, 216, 34, 28, "#1a1a20", "#8a3a4a", "retrato"), (600, 205, 28, 40, "#1a1a20", "#5a7a6a", "pata")])
    prateleira(c, 470, 164, 130, "livros", "#2a1a14", seed=2); prateleira(c, 640, 190, 90, "vasos", "#2a1a14", seed=3)
    relogio_parede(c, 700, 90, 18, "#c8c0a8", "#1a1a20")
    gotas_janela(c, 94, 64, 326, 246, 40, seed=6)
    chuva_traco(c, 94, 64, 326, 246, 60, "#8aa0c0", seed=5, comp=(8, 18))
    c.L.shaft([(94, 246), (326, 246), (520, 345), (60, 345)], hx("#ff3a5a"), 0.05)
def X_c_meio(c):
    planta_vaso(c, 560, GY + 4, 70, "#2a5a3a", "#3a2a22"); planta_vaso(c, 1000, GY + 4, 90, "#2a5a3a", "#6a1a2a")
    c.L.paint(rect(920, GY - 24, 980, GY + 4), hx("#2a1a14"), ld=(-0.8, -0.3), tones=3); c.L.fill(rect(926, GY - 20, 974, GY - 8), hx("#14141a")); c.L.fill(rect(930, GY - 17, 970, GY - 11), hx("#3affc8")); c.luz(950, GY - 14, 40, hx("#3affc8"), 0.2, "PULSO")  # tv baixa
    for i in range(3): c.L.fill(rect(500 + i * 26, GY - 6, 520 + i * 26, GY + 4), hx(("#6a1a2a", "#3a4a5a", "#8a6a40")[i]))
def X_c_chao(c): pegadas_gato(c, 360, 640, 408, 9, "#0c0e12", 130, 7)
def X_c_frente(c):
    _frente_chuva(c, 51, 90)

def X_m_fundo(c):
    for x in (110, 330, 560): c.L.fill(line([(x, 40), (x, 60)], 1), hx("#1a1a20"))
    gotas_janela(c, 60, 50, 708, 290, 50, seed=8)
    chuva_traco(c, 60, 50, 708, 290, 150, "#9ab0cc", seed=9, comp=(8, 18))
    c.L.paint(rect(60, 300, 708, 310), hx("#1a1a20"), ld=(0, -1), tones=3)
    prateleira(c, 12, 140, 40, "xicaras", "#2a1a14") if False else None
def X_m_meio(c):
    planta_vaso(c, 1000, GY + 4, 90, "#2a5a3a", "#3a2a22")
    c.L.paint(rect(560, GY - 70, 586, GY + 4), hx("#1a1a20"), ld=(-1, 0), tones=3); c.L.paint(rect(552, GY - 80, 594, GY - 66), hx("#c8a060"), ld=(0, -1), tones=3)  # cartaz cavalete
    c.L.fill(rect(556, GY - 76, 590, GY - 70), hx("#1a1a20"))
def X_m_chao(c): chaos.poca(c, 300, 420, 60, 6, cor="#2a3a50", brilho="#ff3a5a", seed=4); pegadas_gato(c, 400, 640, 410, 7, "#0c0e12", 120, 2)
def X_m_frente(c): _frente_chuva(c, 61, 120)

_AMB0 = {k: v for k, v in AMBIENTES.items()} if "AMBIENTES" in globals() else {}
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_NOITE, luz=("#FFB070", "#0A0C10"),
                    emissores=[_br(20)], vivos=[vivo("COLUNA", "MEIO", 130, 300, a=60, b=14, cor="#F0F0F0", n=4, alfa=0.2, seed=2, periodo=4.5), _chuva(768, 345, 40)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#FFB070", "#0A0C10"),
                 emissores=[_br(24)], vivos=[_chuva(768, 345, 90), vivo("COLUNA", "MEIO", 720, 372, a=70, b=24, cor="#8A9AB0", n=5, alfa=0.2, seed=4, periodo=5)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOITE, luz=("#FFB070", "#0A0C10"),
                emissores=[_br(14)], vivos=[_chuva(300, 200, 30)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_NOITE, luz=("#FFB070", "#0A0C10"),
                 emissores=[_br(16)], vivos=[_chuva(768, 290, 60), vivo("COLUNA", "MEIO", 160, 320, a=50, b=12, cor="#F0F0F0", n=3, alfa=0.18, seed=5, periodo=5)]),
}

_cx = lambda a, y=372: emissor("BRILHO", 12, 0, 80, 1024, 340, "#FFB070", tam=1.4, periodo=7)
AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], fundo=X_t_fundo, meio=X_t_meio, chao=X_t_chao, frente=X_t_frente,
                     vivos=[vivo("COLUNA", "MEIO", 290, 300, a=50, b=12, cor="#F0F0F0", n=3, alfa=0.2, seed=8, periodo=5), vivo("SOBE", "MEIO", 230, 300, a=200, b=70, cor="#FFD8A0", n=6, alfa=0.5, seed=9, periodo=8, plus=True)]),
    "lazer": mais(_AMB_BASE["lazer"], fundo=X_l_fundo, chao=X_l_chao, meio=X_l_meio, frente=X_l_frente,
                  vivos=[vivo("NEVE", "MEIO", 0, 100, a=1024, b=280, cor="#B8C8E0", n=60, alfa=0.45, seed=7, periodo=0.9), vivo("COLUNA", "MEIO", 520, 372, a=60, b=22, cor="#8A9AB0", n=4, alfa=0.22, seed=6, periodo=5)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio, chao=X_c_chao, frente=X_c_frente,
                 vivos=[vivo("NEVE", "FUNDO", 94, 64, a=232, b=182, cor="#B8C8E0", n=26, alfa=0.5, seed=2, periodo=1.1), vivo("COLUNA", "MEIO", 330, 372, a=46, b=10, cor="#F0F0F0", n=3, alfa=0.18, seed=3, periodo=4)]),
    "comer": mais(_AMB_BASE["comer"], fundo=X_m_fundo, meio=X_m_meio, chao=X_m_chao, frente=X_m_frente,
                  vivos=[vivo("NEVE", "FUNDO", 60, 50, a=648, b=240, cor="#B8C8E0", n=40, alfa=0.5, seed=4, periodo=1.0), vivo("SOBE", "MEIO", 150, 300, a=200, b=60, cor="#FFD8A0", n=5, alfa=0.5, seed=5, periodo=8, plus=True)]),
}
