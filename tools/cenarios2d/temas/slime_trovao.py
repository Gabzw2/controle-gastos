"""Tema SLIME TROVAO: ceu de tempestade e torres de raio.  Trabalho = sala de controle da torre de bobinas com janela para a tempestade; Lazer = planicie com torres e raios caindo;
Casa = cabine no topo da torre com cama e bobina; Comer = acampamento sob toldo com mesa, fogueira e chuva."""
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

NOME = "Slime Trovão"
PAL = dict(pedra="#3a3a52", pedra_claro="#6a6a8a", piso="#34344c", madeira="#4a3a2a", metal="#8a94b0", ouro="#ffe84a",
           luz="#ffe84a", luz2="#9ad0ff", tecido="#4a3a8a", neblina="#14142a", folha="#4a5a6a")
AMAR = "#ffe84a"; AZUL = "#9ad0ff"


def _tempestade(c, seed=3, torres=True, clarao=True):
    ceus.degrade(c, [(0, "#0a0a1c"), (150, "#1c1c3a"), (300, "#3a3a62"), (448, "#5a5a80")])
    rng = np.random.default_rng(seed)
    for k in range(7):
        nuvem_tempestade(c, rng.uniform(20, 500), rng.uniform(40, 200), rng.uniform(70, 130), rng.uniform(24, 40), "#2a2a46" if k % 2 else "#34345a", AZUL, seed + k)
    if clarao:
        raio_pintado(c, 140, 70, 300, AMAR, AZUL, seed + 1, 2, 0.7)
        raio_pintado(c, 400, 90, 330, AMAR, AZUL, seed + 4, 2, 0.7)
    ceus.silhueta(c, 350, 40, 36, "#1c1c36", "#14142a", haze=0.5, haze_cor="#4a4a78", seed=121)
    if torres:
        ceus.torres(c, [(60, 10, 120, "ponta"), (230, 12, 150, "ponta"), (330, 10, 100, "ponta"), (450, 12, 140, "ponta")], 380, "#1a1a30", None)
    ceus.chuva_pontos(c, 160, 420, "#6a8ab0", seed=seed)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1240):
        c.L.paint(rect(x - 28, 0, x + 28, 460), hx("#14142a"), ld=(0.6, -0.3), tones=4)
    for k in range(10):
        x = rng.uniform(100, 1180)
        nuvem_tempestade(c, x, rng.uniform(0, 30), rng.uniform(60, 110), 24, "#10102a", AZUL, int(x))
    for _ in range(28):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 6), hx(AZUL), rng.uniform(0.08, 0.2))


# ------------------------------------------------------------------------------------------------ TRABALHO: sala de controle
def t_longe(c):
    _tempestade(c, 3)


def t_fundo(c):
    L = c.L
    parede_painel(c, 0, 345, "#3a3a58", "#32324c", 96, 3, "#8a94b0", AMAR)
    arq.janela(c, 250, 50, 240, 270, "retangular", cor="#8a94b0", vidro=None, grade=False)
    for x in (30, 620):
        monitor(c, x + 50, 110, 70, 50, AZUL, seed=x)
        monitor(c, x + 50, 190, 70, 40, AMAR, seed=x + 2)
    canos(c, [(0, 28), (768, 28)], 8, "#6a6a8a", "#9a9aba")
    canos(c, [(520, 28), (520, 130), (600, 130)], 6, "#4a4a6a", "#8a8aaa")
    friso(c, 36, 42, "#1e1e34", AMAR, 22, "quadrado")
    neon_tira(c, 20, 60, 20, 320, AZUL, 0.2, 2); neon_tira(c, 748, 60, 748, 320, AMAR, 0.2, 2)
    tela_dados(c, 40, 250, 60, 40, AMAR, 2); tela_dados(c, 640, 250, 60, 40, AZUL, 3)
    relogio_parede(c, 140, 70, 12, "#d8d8e8", "#4a4a6a")
    quadro_arte(c, 520, 160, 50, 40, "abstrato", "#4a4a6a", ("#14142a", AMAR, AZUL), seed=3)
    prateleira(c, 520, 262, 100, (AMAR, AZUL, "#ff5a4a"), "#4a4a6a", seed=3, tipo="frascos")
    faixa_perigo(c, 0, 768, 336, 344, AMAR, "#14142a", 12)
    lampada_industrial(c, 200, 70, 40, "#ffe84a", 0.4); lampada_industrial(c, 560, 70, 40, "#ffe84a", 0.4)
    luz_janela(c, 370, 150, "#cfe8ff", 200, 0.45)
    sombra_parede(c, 0, 345, 0.3, (4, 4, 16))
    arq.rodape(c, 322, 345, "#1e1e34")
    arq.viga_teto(c, h=14, cor="#1e1e34", passo=96, larg=10)


def t_chao(c):
    chaos.lajes(c, "#34344c", tile=96, seed=4, haze=("#14142a", 0.45, 60))
    chaos.aneis_runicos(c, (210, 512, 814), cor=AZUL, cor2=AMAR)
    desgaste_piso(c, "#08081a", 70, 350, 440, seed=4, rachaduras=3, manchas=AZUL)
    faixa_perigo(c, 40, 190, 434, 444, AMAR, "#14142a", 12); faixa_perigo(c, 830, 980, 434, 444, AMAR, "#14142a", 12)


def t_meio(c):
    L = c.L
    painel_controle(c, 190, GY, 190, 90, "#3a3a58", (AMAR, "#ff5a4a", "#58ff9a", AZUL), AZUL)
    torre_raio(c, 90, GY, 150, "#4a5468", AZUL, 30)
    torre_raio(c, 700, GY, 190, "#4a5468", AMAR, 38)
    antena(c, 820, GY, 130, "#8a94b0", AMAR)
    tubo_vidro(c, 900, GY - 110, GY, 26, AMAR, 0.7)
    painel_controle(c, 980, GY + 2, 80, 66, "#32324c", (AMAR, AZUL), AMAR)
    barril(c, 330, GY + 2, 26, 36, "#4a3a2a")
    caixa_ferramentas(c, 440, GY + 4, 44, 32, "#c0392a")
    caneca(c, 150, GY - 70, AMAR); papeis(c, 570, GY + 6, 3, "#d8d8e8", 3)
    vaso_planta(c, 600, GY + 2, 28, "#4a4a6a", "#5a8a6a", "cacto", 3)
    isopor(c, 960, GY + 4, 28, 20, "#3a5a9a")
    c.ilumina(250, GY - 40, 60, AMAR, 0.3, "PULSO", prof=30, tremor=0.4, glow=0.5)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: planicie das torres
def l_longe(c):
    _tempestade(c, 7)


def l_fundo(c):
    L = c.L
    ceus.silhueta(c, 300, 30, 30, "#22223e", "#18182e", haze=0.4, haze_cor="#4a4a78", seed=131, y_end=330)
    for x, h in ((90, 200), (330, 240), (600, 180)):
        torre_raio(c, x, 306, h, "#3a3a52", AMAR, 34)
    raio_pintado(c, 330, 20, 70, AMAR, AZUL, 5, 3, 0.9)
    grade(c, 0, 220, 310, 340, "#4a4a6a", 12, 2); grade(c, 520, 768, 310, 340, "#4a4a6a", 12, 2)
    for x in (200, 470, 720):
        antena(c, x, 330, 70, "#6a6a8a", AMAR)
    placa_madeira(c, 60, 340, 36, 30, "#6a5a3a", AMAR)
    luz_janela(c, 380, 80, "#cfe8ff", 260, 0.4)
    raio_pintado(c, 600, 30, 130, AMAR, AZUL, 8, 2, 0.8)


def l_chao(c):
    chao_liso(c, "#3a3a58", "#161628", seed=7, amp=12, rim="#6a6a9a", ruido=0.2, pontos=(AZUL, 140), linhas=("#5a5a8a", 30))
    chaos.poca(c, 300, 420, 150, 9, cor="#34447a", brilho=AZUL, seed=2)
    chaos.poca(c, 780, 430, 120, 8, cor="#34447a", brilho=AZUL, seed=3)
    chaos.poca(c, 520, 380, 80, 6, cor="#34447a", brilho=AZUL, seed=4)
    desgaste_piso(c, "#08081a", 50, 350, 440, seed=4, rachaduras=4, manchas=AZUL)
    for k in range(4):
        pts = [(560 + k * 4, 350 + t * 6) for t in range(0, 16)]
        c.L.shade_add(line(pts, 1), hx(AMAR), 0.35)


def l_meio(c):
    L = c.L
    torre_raio(c, 90, GY + 2, 200, "#4a5468", AMAR, 40)
    rock(L, 250, GY + 8, 34, 16, "#4a4a62", 3)
    arvore_morta(c, 800, GY, 150, "#1c1c2e", 3)
    rock(L, 900, GY + 8, 28, 13, "#4a4a62", 5)
    antena(c, 960, GY, 120, "#8a94b0", AMAR)
    crystal_cluster(L, 640, GY + 2, 1.0, AMAR, 0.8, seed=3)
    barril(c, 330, GY + 4, 28, 38, "#4a3a2a"); barril(c, 366, GY + 4, 26, 34, "#6a3a2a")
    caixa_suprimentos(c, 420, GY + 4, 34, 24, "#4a4a6a", AMAR, 3)
    placa_madeira(c, 560, GY + 4, 40, 34, "#6a5a3a", AMAR)
    tronco_caido(c, 700, GY + 6, 90, 20, "#2a2a3a", "#4a5a6a")
    c.ilumina(190, GY - 90, 60, AMAR, 0.35, "PULSO", prof=40, tremor=0.8, glow=0.6)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: cabine no topo da torre
def c_longe(c):
    _tempestade(c, 11, torres=False)


def c_fundo(c):
    L = c.L
    parede_painel(c, 0, 345, "#40405e", "#363652", 128, 5, "#8a94b0", AZUL)
    for x in (60, 330, 600):
        arq.janela(c, x, 70, 240, 110, "arco", cor="#8a94b0", vidro=None)
    canos(c, [(0, 40), (768, 40)], 10, "#6a6a8a")
    for x in (190, 460):
        lanterna_papel(c, x, 110, 9, AMAR, fio=110, forca=0.4)
    friso(c, 48, 54, "#1e1e34", AMAR, 22, "quadrado")
    relogio_parede(c, 245, 110, 12, "#d8d8e8", "#4a4a6a")
    tela_dados(c, 520, 250, 60, 40, AZUL, 3)
    prateleira(c, 40, 250, 110, (AMAR, AZUL, "#ff5a4a"), "#4a4a6a", seed=3, tipo="frascos")
    prateleira(c, 600, 262, 100, ("#e8d8b0", "#4a4a6a", AMAR), "#4a4a6a", seed=4, tipo="caixas")
    cabides(c, 200, 190, 3, 18, ("#4a4aaa", "#8a94b0", AMAR), "#4a3a2a")
    luz_janela(c, 115, 170, "#cfe8ff", 130, 0.4); luz_janela(c, 385, 170, "#cfe8ff", 130, 0.4); luz_janela(c, 655, 170, "#cfe8ff", 130, 0.4)
    sombra_parede(c, 0, 345, 0.3, (4, 4, 16))
    arq.rodape(c, 322, 345, "#1e1e34")


def c_chao(c):
    chaos.tabuas(c, "#4a3a2a", seed=5, tile=280)
    tapete_borda_tema(c, 346, 438, 280, 760, "#34346a", AMAR, "raios", AMAR, 44, seed=3, franja="#d8d8f0")
    desgaste_piso(c, "#08081a", 50, 350, 440, seed=6, rachaduras=2)


def c_meio(c):
    L = c.L
    cama(c, 170, GY + 4, 160, estrutura="#4a3a2a", colcha="#4a4aaa", travesseiro="#e8e8f8", altura=36, dossel=False)
    torre_raio(c, 430, GY, 110, "#4a5468", AZUL, 30)
    bau(c, 640, GY + 2, 46, 30, cor="#4a3a2a", metal=AMAR)
    ty = mesa(c, 780, GY, w=100, h=32, tampo="#6a4a30", perna="#3a2a1a")
    jarra(c, 760, ty - 2, 16, "#6a8ab0"); frasco(c, 800, ty, 14, AMAR, "tubo")
    cadeira(c, 870, GY + 2, -1, "#4a3a2a", 52)
    tubo_vidro(c, 960, GY - 100, GY, 24, AMAR, 0.6)
    abajur(c, 340, GY - 2, 28, "#ffe84a", "#4a3a2a", 0.4)
    caneca(c, 540, GY - 2, AMAR); vaso_planta(c, 560, GY + 2, 28, "#4a4a6a", "#5a8a6a", "cacto", 3)
    livro_solto(c, 600, GY + 6, "#4a4aaa"); caixa_suprimentos(c, 700, GY + 4, 30, 22, "#4a4a6a", AMAR, 2)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: acampamento sob toldo
def m_longe(c):
    _tempestade(c, 13)


def m_fundo(c):
    L = c.L
    ceus.silhueta(c, 300, 30, 30, "#22223e", "#18182e", haze=0.4, haze_cor="#4a4a78", seed=133, y_end=330)
    ceus.arvores_silh(c, 304, "#14142a", n=16, h=(50, 110), larg=(18, 30), tipo="pinheiro", seed=5)
    torre_raio(c, 120, 306, 170, "#3a3a52", AMAR, 30)
    raio_pintado(c, 560, 20, 150, AMAR, AZUL, 11, 2, 0.8)
    corda_roupa(c, 300, 480, 250, ("#4a4aaa", AMAR, "#8a94b0"), caida=8)
    antena(c, 700, 330, 70, "#6a6a8a", AMAR); placa_madeira(c, 50, 340, 36, 30, "#6a5a3a", AMAR)
    luz_janela(c, 380, 100, "#cfe8ff", 240, 0.4)


def m_chao(c):
    chao_liso(c, "#3a3a52", "#161628", seed=9, amp=10, rim="#6a6a9a", ruido=0.2, pontos=(AZUL, 140), linhas=("#5a5a8a", 30))
    chaos.pedras_caminho(c, 408, 300, 984, 62, "#5a5a7a", seed=4)
    chaos.poca(c, 440, 420, 90, 7, cor="#34447a", brilho=AZUL, seed=5)
    tapete_listras(c, 396, 436, 640, 960, ("#4a4aaa", "#d8d8f0", AMAR, "#d8d8f0"), 14, "#d8d8f0", seed=2)
    desgaste_piso(c, "#08081a", 50, 350, 440, seed=8, rachaduras=2, manchas=AZUL)


def m_meio(c):
    L = c.L
    # toldo
    L.paint(poly([(600, GY - 150), (1000, GY - 150), (1030, GY - 110), (570, GY - 110)]), hx("#6a5ab0"), ld=(-0.3, -1), tones=4)
    for k in range(8):
        L.fill(poly([(600 + k * 50, GY - 150), (625 + k * 50, GY - 150), (615 + k * 50, GY - 110), (590 + k * 50, GY - 110)]), hx("#ffe84a") if k % 2 else hx("#4a3a8a"))
    for x in (610, 990):
        L.paint(rect(x - 3, GY - 110, x + 3, GY + 2), hx("#6a4a2a"), ld=(-1, 0), tones=3)
    ty = mesa(c, 800, GY + 2, w=240, h=40, tampo="#5a3a20", perna="#3a2410")
    for x in (730, 790, 850):
        prato(c, x, ty + 1, 18, "#e8a050", "#d8d8e8")
    calice(c, 760, ty + 1, "#b8b8c8", AMAR); calice(c, 880, ty + 1, "#b8b8c8", AZUL)
    lanterna_papel(c, 800, GY - 100, 10, AMAR, fio=0, forca=0.45)
    banco(c, 700, GY + 14, 60, "#4a3a2a"); banco(c, 900, GY + 14, 60, "#4a3a2a")
    fogueira(c, 230, GY + 2, 38, "#ffb050")
    banco(c, 150, GY + 4, 56, "#4a3a2a")
    torre_raio(c, 40, GY + 4, 120, "#4a5468", AZUL, 28)
    caixa_suprimentos(c, 330, GY + 4, 34, 24, "#4a4a6a", AMAR, 2); barril(c, 400, GY + 4, 28, 38, "#4a3a2a")
    caneca(c, 740, ty - 1, AMAR); caneca(c, 860, ty - 1, AZUL)
    tronco_caido(c, 480, GY + 8, 80, 18, "#2a2a3a", "#4a5a6a")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_T = ("#0A0A1C", "#5A5A80")
_L = ("#9AD0FF", "#080818")
_chuva = vivo("NEVE", "MEIO", 0, 0, a=1024, b=392, cor="#8AB8E8", n=60, alfa=0.6, seed=3, periodo=1.2)
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_T, luz=_L,
                    emissores=[emissor("FAISCA", 16, 60, 220, 140, 340, AMAR, "#FFFFFF", tam=1.1, periodo=1.6),
                               emissor("FAISCA", 16, 670, 200, 750, 340, AMAR, "#FFFFFF", tam=1.1, periodo=1.8),
                               emissor("BRILHO", 18, 0, 60, 1024, 370, "#CFF0FF", tam=1.3, periodo=6)],
                    vivos=[vivo("CRISTAL", "FUNDO", 250, 50, a=240, b=250, cor="#FFFFFF", n=8, alfa=0.9, seed=3),
                           vivo("FEIXE", "FUNDO", 250, 50, a=240, b=290, cor="#CFE8FF", n=1, alfa=0.2, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_T, luz=_L,
                 emissores=[emissor("FAISCA", 18, 60, 200, 130, 340, AMAR, "#FFFFFF", tam=1.1, periodo=1.6),
                            emissor("FAISCA", 12, 420, 260, 480, 340, AMAR, "#FFFFFF", tam=1.1, periodo=2.0),
                            emissor("VENTO", 8, 0, 120, 1024, 340, "#8AB8E8", tam=1.0, periodo=6, alfa=0.4)],
                 vivos=[_chuva,
                        vivo("NUVENS", "LONGE", 0, 20, a=512, b=140, cor="#2A2A46", n=3, alfa=0.8, seed=5, periodo=34),
                        vivo("FEIXE", "FUNDO", 320, 0, a=70, b=300, cor="#FFF4A0", n=1, alfa=0.22, seed=4)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_T, luz=("#FFE84A", "#080818"),
                emissores=[emissor("FAISCA", 12, 400, 270, 460, 340, AZUL, "#FFFFFF", tam=1.0, periodo=1.8),
                           emissor("BRILHO", 16, 0, 60, 1024, 370, "#CFF0FF", tam=1.3, periodo=6)],
                vivos=[vivo("NEVE", "FUNDO", 60, 70, a=640, b=170, cor="#8AB8E8", n=24, alfa=0.7, seed=3, periodo=1.2),
                       vivo("CRISTAL", "FUNDO", 60, 70, a=640, b=170, cor="#FFFFFF", n=8, alfa=0.9, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_T, luz=("#FFB060", "#080818"),
                 emissores=[emissor("FAISCA", 12, 200, 290, 260, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.0),
                            emissor("FAISCA", 10, 100, 220, 150, 340, AZUL, "#FFFFFF", tam=1.0, periodo=2.0)],
                 vivos=[_chuva,
                        vivo("CHAMA", "MEIO", 212, 300, a=36, b=40, cor="#FF9040", cor2="#FFE090", n=2, alfa=0.9, seed=3)]),
}
