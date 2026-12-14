"""Tema PATO PUNHO DE FOGO: navio + ilha vulcanica, chamas.  Trabalho = conves a noite com braseiros e vulcao ao fundo;
Lazer = ilha vulcanica com rios de lava e arena de fogo; Casa = cabine com braseiro e janela para o vulcao; Comer = churrasco na praia de cinzas."""
from __future__ import annotations

import math
import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import vulcao, rio_lava, lava_poca, rack_armas, mesa_pedra, espeto_assado, cranio_dragao, pilha_ossos, escoria_rocha, espinho_obsidiana
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Punho de Fogo"
PAL = dict(pedra="#3a2a2a", pedra_claro="#6a4a42", piso="#2a2024", madeira="#4a2418", metal="#3a3a44", ouro="#e8a030",
           luz="#ffb060", luz2="#ff7a30", tecido="#9a1e1e", neblina="#5a1a10", folha="#3a5a2a", folha2="#6a8a3a")
LAVA = "#ff6a1c"


def _ceu_fogo(c, mar_y=270, vx=300):
    ceus.degrade(c, [(0, "#14061e"), (90, "#3a0e2a"), (180, "#8a2a1e"), (mar_y - 10, "#e8701c"), (mar_y, "#ff9a30"), (448, "#2a0a10")])
    ceus.nuvens(c, [(90, 80, 80, 14, "#5a1a28"), (430, 110, 70, 12, "#6a2020"), (240, 50, 90, 10, "#3a1224")], seed=7)
    vulcao_fundo(c, vx, mar_y + 4, 210, 150, "#1a0a14", LAVA, seed=3)
    for k in range(5):
        x = vx + (k - 2) * 8
        c.L.fill(rect(x, mar_y - 170 - k * 10, x + 3, mar_y - 150), hx("#3a1a1e"))
    c.L.paint_v(rect(0, mar_y, 512, 448), hx("#7a2a1a"), hx("#12060c"), y0=mar_y, y1=448)
    rng = np.random.default_rng(5)
    for _ in range(70):
        x = rng.uniform(0, 512); y = rng.uniform(mar_y + 2, 440)
        near = abs(x - vx) < 90
        c.L.fill(line([(x, y), (x + rng.uniform(6, 24), y)], 1), hx("#ff9a3a") if near and rng.random() < 0.6 else hx("#3a1a2a"))
    c.L.glow(vx, mar_y + 24, 80, hx("#ff7a20"), 0.5, ry=26)


def _frente_brasa(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (30, 1250):
        c.L.paint(rect(x - 9, 0, x + 9, 448), hx("#1a0a08"), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    for (x0, x1) in ((30, 240), (1250, 1030)):
        F(c, line([(x0, 8), (x1, 120)], 3), "#0e0504")
    for x in (120, 1160):
        c.L.paint(ell(x, 478, 90, 46), hx("#12070a"), ld=(0, -1), tones=3, grain=0.3, seed=int(x))
        c.L.glow(x, 440, 70, hx(LAVA), 0.3, ry=24)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 5), hx("#ffa050"), rng.uniform(0.15, 0.35))


# ================================================================================================ TRABALHO: convés
def t_longe(c):
    _ceu_fogo(c, 270, 330)


def t_fundo(c):
    mar(c, 232, 300, "#7a2a1a", "#12060c", seed=3, sol=(300, "#ff8a30"), espuma="#ff9a50")
    vulcao_fundo(c, 560, 244, 250, 130, "#1a0a14", LAVA, seed=4)
    mastro(c, 140, 0, 300, 15, "#2a1210")
    vela(c, 140, 30, 160, 170, "#4a2a30", bojo=14, seed=1, emblema="chama")
    vela(c, 140, 168, 262, 200, "#3a2028", bojo=10, seed=2)
    mastro(c, 640, 0, 300, 14, "#2a1210")
    vela(c, 640, 60, 190, 150, "#4a2a30", bojo=12, seed=3)
    for x0, x1 in ((140, 0), (140, 330), (640, 480), (640, 768)):
        cordas(c, [(x0, 6), (x1, 296)], "#0e0504", 1)
    balaustrada(c, 0, 768, 300, 30, "#2a1210", 20, topo="#4a2418")
    c.L.glow(384, 270, 150, hx(LAVA), 0.18, ry=40)
    punho_emblema(c, 384, 150, 34) if False else None
    for x in (20, 250, 520, 748):
        tocha_navio(c, x, 232, 36)
    bandeira_pirata(c, 384, 40, 0, 0, haste=0) if False else None
    F(c, poly([(300, 20), (468, 20), (468, 44), (384, 60), (300, 44)]), "#4a1a1a")
    punho_emblema(c, 384, 62, 20)
    luz_janela(c, 384, 250, 260, "#ff8a40", 0.55, prof=110)
    luz_janela(c, 560, 220, 150, "#ff7a30", 0.4, prof=140)


def t_chao(c):
    chaos.tabuas(c, "#4a2a1c", seed=3, tile=220)
    chaos.aneis_runicos(c, (240, 520, 790), "#ff6a1c", "#ffc040", rx=60, ry=12, pontos="#ffd070", luz=0.1)
    desgaste_piso(c, "#0a0404", 0.28, seed=3)
    for x in (240, 520, 790):
        c.L.shade_add(ell(x, 396, 80, 14), (255, 120, 40), 0.18)
    sombra_chao(c, [(300, GY + 4, 170), (130, GY + 6, 50), (940, GY + 6, 50), (400, GY + 4, 60), (790, GY + 6, 60)])


def t_meio(c):
    L = c.L
    braseiro(c, 130, GY + 6, 42, "#ff7a30", "#3a3a44", 0.6, 36, 14)
    braseiro(c, 940, GY + 6, 42, "#ff7a30", "#3a3a44", 0.6, 36, 14)
    mesa_pedra(c, 300, GY + 4, 170, 40, "#3a2a2a", "#5a3a34")
    mapa_parede(c, 260, GY - 46, 80, 8, "#e0c890", "#8a2a1c")
    rack_armas(c, 400, GY + 4, 60, 70, "#2a1210", "#c0c8d8")
    leme(c, 790, GY + 6, 30, "#3a1e14", "#e8a030")
    canhao(c, 680, GY + 6, -1, "#1a1a22", "#3a1e14", 50)
    barril(c, 880, GY + 8, 26, 32, "#3a1e14")
    escoria_rocha(c, 600, GY + 8, 24, 12)
    saco_pancada(c, 560, 60, GY + 4, 24)
    haltere_pedra(c, 640, GY + 8, 46)
    corda_rolo(c, 860, GY + 8, 12, "#6a4a2a") if False else None
    balas_pilha(c, 740, GY + 8, 3)
    miudeza(c, "garrafa", 240, GY - 40, "#6a2a3a", 0.9) if False else None
    miudeza(c, "caneca", 330, GY - 42, "#c8a040") if False else None
    miudeza(c, "cranio", 380, GY - 40, "#e8e0d0", 0.8) if False else None
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_brasa(c, 5)
    frente_particulas_luz(c, 14, "#ff9a40", seed=9, k=(0.1, 0.26))


# ================================================================================================ LAZER: ilha vulcânica
def l_longe(c):
    _ceu_fogo(c, 250, 250)


def l_fundo(c):
    ceus.silhueta(c, 272, 40, 46, "#2a1218", "#1e0c12", haze=0.25, haze_cor="#8a3018", seed=3, y_end=310)
    vulcao(c, 400, 300, 560, 270, "#241418", LAVA, cratera=0.09, brilho=1.0, seed=3)
    vulcao(c, 90, 300, 220, 110, "#2a1a22", LAVA, cratera=0.14, brilho=0.6, seed=5)
    vulcao(c, 700, 300, 200, 90, "#2a1a22", LAVA, cratera=0.14, brilho=0.6, seed=6)
    c.L.fill(rect(0, 296, 768, 304), hx("#1a0c10"))
    punho_emblema(c, 400, 120, 28) if False else None
    for x, y in ((250, 270), (560, 262)):
        c.L.glow(x, y, 60, hx(LAVA), 0.3, ry=20)
    nevoa(c, ys=(290, 302), cor="#8a3018", k=0.16, passo=100, raio=110, ry=10, x1=768)
    luz_janela(c, 400, 90, 260, "#ff8a40", 0.65, prof=160)


def l_chao(c):
    chaos.rocha_vulcanica(c, "#2e2228", LAVA, seed=6, rachaduras=26, amp=14, rim="#7a2a1a")
    chaos.aneis_runicos(c, (512,), "#ff6a1c", "#ffc040", rx=110, ry=16, y=398, pontos="#ffd070", luz=0.1)
    chao_detalhes(c, "terra", seed=6, n=0.9, cor="#ff6a1c") if False else None
    desgaste_piso(c, "#050204", 0.22, seed=6)
    sombra_chao(c, [(80, GY + 6, 50), (950, GY + 6, 50), (610, GY + 4, 70)])


def l_meio(c):
    L = c.L
    rio_lava(c, [(0, GY + 20), (120, GY + 14), (230, GY + 22), (330, GY + 14)], 9)
    rio_lava(c, [(700, GY + 18), (800, GY + 24), (900, GY + 14), (1024, GY + 20)], 9)
    lava_poca(c, 180, GY + 34, 50, 8)
    lava_poca(c, 860, GY + 34, 44, 8)
    espinho_obsidiana(c, 80, GY + 6, 100, 28, seed=2)
    espinho_obsidiana(c, 950, GY + 6, 110, 30, seed=5)
    espinho_obsidiana(c, 330, GY + 4, 60, 20, seed=8)
    geiser(c, 720, GY + 4, 40, "#4a3a3a", "#ff7a30")
    escoria_rocha(c, 270, GY + 8, 24, 12)
    cranio_dragao(c, 610, GY + 4, 54)
    pilha_ossos(c, 650, GY + 6, 4)
    punho_emblema(c, 470, GY - 40, 24) if False else None
    arco_ruina(c, 450, GY + 6, 90, 120, "#3a2a2a", "#ff6a1c") if False else None
    tocha_navio(c, 220, GY - 14, 40); tocha_navio(c, 800, GY - 14, 40)
    haltere_pedra(c, 400, GY + 10, 40) if False else None
    miudeza(c, "papel", 540, GY + 12, "#d8c8a0", 0.8)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_brasa(c, 6)
    frente_folhas(c, "#12070a", "#2a0e0a", seed=6, alto=True, baixo=False, lados=False)


# ================================================================================================ CASA: cabine
def c_longe(c):
    _ceu_fogo(c, 270, 280)


def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#3a1e14", larg=24, seed=7)
    arq.teto_escuro(c, 70, 0.55)
    arq.janela(c, 250, 70, 250, 190, estilo="retangular", cor="#7a5a2a", vidro=None, grade=True)
    for x in (20, 220, 470, 720):
        arq.pilastra(c, x, 0, 345, 12, cor="#2a1210")
    estandarte(c, 90, 40, 36, 110, "#9a1e1e", "#e8a030", "sol")
    estandarte(c, 640, 40, 36, 110, "#9a1e1e", "#e8a030", "sol")
    mapa_parede(c, 520, 170, 70, 50, "#8a6a4a", "#5a1a10")
    arq.rodape(c, 322, 345, "#2a1210")
    lambril(c, 276, 345, "#2a1210", "ripado", topo="#7a4a2a", seed=3)
    friso_topo(c, 0, 10, "#2a1210", "#e8a030", dentes=False)
    punho_emblema(c, 384, 110, 26) if False else None
    prateleira(c, 40, 230, 120, ("trofeu", "caneca", "cranio"), "#2a1210")
    P(c, rect(560, 76, 660, 140), "#4a2418", ld=(-0.4, -0.9), tones=3, grain=0.3, seed=4)
    punho_emblema(c, 610, 120, 18)
    luz_janela(c, 375, 160, 170, "#ff8a40", 0.5, prof=100)


def c_chao(c):
    chaos.tabuas(c, "#4a2418", seed=8, tile=260)
    tapete_tema(c, 340, 434, 290, 750, "persa", "#6a1218", "#e8a030", "#2a0a0e", franjas="#d8b878")
    desgaste_piso(c, "#0a0404", 0.26, seed=8)
    sombra_chao(c, [(170, GY + 6, 180), (760, GY + 4, 180), (440, GY + 6, 40), (620, GY + 8, 50), (960, GY + 4, 50)])


def c_meio(c):
    L = c.L
    cama(c, 170, GY + 6, 170, "#3a1e14", "#9a1e1e", "#f0e6d0", 40, dossel=False)
    braseiro(c, 440, GY + 6, 40, "#ff7a30", "#3a3a44", 0.6, 34, 14)
    ty = mesa(c, 760, GY + 4, w=170, h=42, tampo="#4a2418", perna="#2a1210")
    calice(c, 730, ty + 1, "#c89a3a", "#8a1e3a"); pergaminho(c, 790, ty - 1, 26)
    abajur(c, 800, ty + 1, 24, "#9a1e1e", "#ff9a40", 0.4) if False else None
    cadeira(c, 870, GY + 4, -1, "#4a2418", 62)
    bau(c, 620, GY + 8, 44, 30, "#3a1e14", "#e8a030")
    rack_armas(c, 960, GY + 4, 56, 66, "#2a1210", "#c0c8d8")
    lustre(c, 700, 120, 34, "#3a3a44", "#ff9a40", 5, 120, "CHAMA")
    saco_pancada(c, 340, 70, GY + 4, 20) if False else None
    haltere_pedra(c, 560, GY + 10, 40)
    tocha_navio(c, 20, GY - 70, 30) if False else None
    miudeza(c, "vela", 720, ty, "#f0e0c0"); miudeza(c, "livro", 800, ty, "#6a1218") if False else None
    miudeza(c, "papel", 520, GY + 14, "#d8c8a0")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_brasa(c, 7)
    frente_particulas_luz(c, 12, "#ff9a40", seed=9, k=(0.08, 0.2))


# ================================================================================================ COMER: churrasco na praia de cinzas
def m_longe(c):
    _ceu_fogo(c, 262, 190)


def m_fundo(c):
    mar(c, 240, 300, "#7a2a1a", "#12060c", seed=3, sol=(240, "#ff8a30"), espuma="#ff9a50")
    c.L.fill(ell(560, 250, 90, 14), hx("#1a0c10")); c.L.fill(ell(560, 242, 40, 14), hx("#2a1418"))
    vulcao_fundo(c, 190, 250, 280, 140, "#1a0a14", LAVA, seed=7)
    barco_silh(c, 600, 246, 130, 80, "#12060c", 2, "#2a1018")
    bandeira_pirata(c, 600, 170, 0, 0, haste=0) if False else None
    c.L.fill(poly([(0, 300), (0, 282), (200, 292), (420, 284), (768, 294), (768, 300)]), hx("#241418"))
    nevoa(c, ys=(292, 304), cor="#8a3018", k=0.14, passo=100, raio=110, ry=10, x1=768)
    luz_janela(c, 190, 130, 220, "#ff8a40", 0.55, prof=140)
    luz_janela(c, 560, 240, 150, "#ffb060", 0.35, prof=100)


def m_chao(c):
    chaos.terreno(c, "#4a2a26", "#2e1a1a", "terra", seed=11, amp=10, rim="#c84a20", bias=0.5)
    chaos.poca(c, 512, 428, 300, 12, cor="#ff6a1c", brilho="#ffe08a", seed=3)
    chaos.pedras_caminho(c, 408, 300, 800, 70, "#4a3a3c", seed=4)
    chao_detalhes(c, "terra", seed=11, n=0.9)
    c.L.shade_add(ell(700, 410, 130, 22), (255, 120, 40), 0.24)
    sombra_chao(c, [(330, GY + 4, 190), (700, GY + 6, 110), (110, GY + 8, 60), (890, GY + 6, 80)])


def m_meio(c):
    L = c.L
    espeto_assado(c, 700, GY + 6, 110, "#a8501e", LAVA, 44)
    ty = mesa_pedra(c, 330, GY + 4, 190, 40, "#3a2a2a", "#5a3a34")
    for x in (270, 330, 390):
        prato(c, x, ty + 1, 16, "#c8803a", "#e8dcc0")
    calice(c, 300, ty, "#c89a3a", "#a02a3a"); calice(c, 360, ty, "#c89a3a", "#a02a3a")
    toras_assento(c, 240, GY + 8, 50, "#3a2a1c"); toras_assento(c, 430, GY + 8, 50, "#3a2a1c")
    barril(c, 90, GY + 8, 30, 40, "#3a1e14"); barril(c, 130, GY + 8, 26, 32, "#2a1210")
    pilha_ossos(c, 860, GY + 8, 5)
    cranio_dragao(c, 910, GY + 6, 50)
    escoria_rocha(c, 560, GY + 10, 22, 10)
    lava_poca(c, 520, GY + 38, 40, 7)
    tocha_navio(c, 480, GY - 18, 40) if False else None
    miudeza(c, "garrafa", 280, ty, "#6a2a3a", 1.0) if False else None
    haltere_pedra(c, 1000, GY + 8, 36) if False else None
    saco_pancada(c, 1000, 60, GY + 6, 22) if False else None
    miudeza(c, "ovo", 360, ty, "#f0e8d0") if False else None
    corda_rolo(c, 480, GY + 10, 12, "#6a4a2a")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_brasa(c, 8)
    frente_particulas_luz(c, 14, "#ff9a40", seed=9, k=(0.1, 0.26))


_FOGO = ("#3A0E2A", "#E8701C")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_FOGO, luz=("#FF9A50", "#200808"),
                    emissores=[emissor("BRASA", 40, 0, 120, 1024, 380, "#FFA040", "#FF5A20", tam=1.5, periodo=5),
                               emissor("FAISCA", 12, 100, 280, 960, 350, "#FFC060", "#FF8030", tam=1.1, periodo=3.4)],
                    vivos=[vivo("COLUNA", "LONGE", 330, 270, a=140, b=30, cor="#3A1A1E", n=5, alfa=0.45, seed=3, periodo=9),
                           vivo("NUVENS", "LONGE", 0, 60, a=512, b=90, cor="#5A1A28", n=3, alfa=0.7, seed=5, periodo=50)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_FOGO, luz=("#FF9A50", "#200808"),
                 emissores=[emissor("BRASA", 60, 0, 60, 1024, 390, "#FFA040", "#FF5A20", tam=1.6, periodo=5),
                            emissor("FAISCA", 14, 100, 330, 900, 400, "#FFC060", "#FF8030", tam=1.1, periodo=3.4)],
                 vivos=[vivo("COLUNA", "FUNDO", 400, 40, a=180, b=40, cor="#3A1A1E", n=6, alfa=0.5, seed=3, periodo=9),
                        vivo("COLUNA", "MEIO", 720, 330, a=70, b=14, cor="#8A7A78", n=4, alfa=0.22, seed=6, periodo=5),
                        vivo("CHAMA", "MEIO", 170, 355, a=60, b=22, cor="#FFA040", cor2="#FF5A20", n=3, alfa=0.6, seed=2)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#3A0E2A", "#4A2418"), luz=("#FF9A50", "#180606"),
                emissores=[emissor("FAISCA", 12, 410, 300, 470, 345, "#FFC060", "#FF8030", tam=1.0, periodo=3.4),
                           emissor("BRASA", 24, 0, 60, 1024, 370, "#FFA040", "#FF5A20", tam=1.2, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 250, 70, a=190, b=270, cor="#FF8A30", n=1, alfa=0.14, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_FOGO, luz=("#FF9A50", "#200808"),
                 emissores=[emissor("FAISCA", 18, 640, 290, 760, 350, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("BRASA", 40, 0, 100, 1024, 390, "#FFA040", "#FF5A20", tam=1.5, periodo=5)],
                 vivos=[vivo("COLUNA", "MEIO", 700, 320, a=100, b=16, cor="#9A8A88", n=5, alfa=0.2, seed=6, periodo=5),
                        vivo("COLUNA", "LONGE", 190, 270, a=140, b=30, cor="#3A1A1E", n=5, alfa=0.45, seed=3, periodo=9)]),
}
