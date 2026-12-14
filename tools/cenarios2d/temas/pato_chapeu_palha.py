"""Tema PATO CHAPEU DE PALHA: navio de aventura ensolarado e ilha tropical.  Trabalho = convés de navegacao com rosa-dos-ventos e mapas;
Lazer = ilha tropical com cachoeira e rede; Casa = dormitorio de beliches com vigias; Comer = cozinha-refeitorio do navio."""
from __future__ import annotations

import math
import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import tronco_gigante
from props import rock
from props_cenas_patos import *
from mundo import YH

NOME = "Pato Chapéu de Palha"
PAL = dict(pedra="#8a7a5a", pedra_claro="#c8b890", piso="#e8d090", madeira="#a86a38", metal="#5a5a6a", ouro="#f0c040",
           luz="#fff0b0", luz2="#ffb050", tecido="#d84a3a", neblina="#c8f0f8", folha="#2a9a4a", folha2="#5ac060")


def _ceu_sol(c, horiz=270):
    ceus.degrade(c, [(0, "#3a98e0"), (120, "#68b8f0"), (horiz - 10, "#c8ecff"), (horiz, "#98e0f0"), (448, "#2a7ab8")])
    ceus.nuvens(c, [(90, 70, 70, 20, "#ffffff"), (300, 110, 90, 24, "#ffffff"), (440, 60, 50, 14, "#f4faff"), (210, 190, 60, 12, "#ffffff")], seed=2)
    c.L.paint_v(rect(0, horiz, 512, 448), hx("#68d0e0"), hx("#1a68a8"), y0=horiz, y1=448)
    rng = np.random.default_rng(4)
    for _ in range(80):
        x = rng.uniform(0, 512); y = rng.uniform(horiz + 2, 440)
        c.L.fill(line([(x, y), (x + rng.uniform(6, 26), y)], 1), hx("#e8faff") if rng.random() < 0.4 else hx("#4aa8d0"))
    c.L.glow(320, horiz + 10, 90, hx("#ffffff"), 0.35, ry=14)


def _frente_sol(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (30, 1250):
        c.L.paint(rect(x - 9, 0, x + 9, 448), hx("#7a4a24"), ld=(-1, 0), tones=3, grain=0.3, seed=x)
    for (x0, x1) in ((30, 250), (1250, 1030)):
        F(c, line([(x0, 8), (x1, 130)], 3), "#4a2e18")
    for _ in range(18):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#fffbd0"), rng.uniform(0.12, 0.3))
    for x in (160, 1140):
        c.L.paint(ell(x, 476, 80, 44), hx("#3a2410"), ld=(0, -1), tones=3, grain=0.3, seed=int(x))


# ================================================================================================ TRABALHO
def t_longe(c):
    _ceu_sol(c)


def t_fundo(c):
    mar(c, 225, 300, "#68d0e0", "#1a68a8", seed=3, sol=(300, "#ffffff"))
    ceus.nuvens(c, [(560, 40, 60, 16, "#ffffff"), (110, 120, 50, 12, "#ffffff")], seed=3)
    # ilhas ao longe
    c.L.fill(ell(640, 228, 70, 16), hx("#3a8a5a")); c.L.fill(ell(640, 220, 40, 14), hx("#4aa06a"))
    mastro(c, 384, 0, 300, 18, "#8a5a30", ninho=True)
    vela(c, 384, 40, 150, 230, "#d8c898", bojo=16, seed=1, emblema="sol")
    vela(c, 384, 158, 256, 280, "#d0bc88", bojo=12, seed=2)
    for x1 in (120, 650):
        cordas(c, [(384, 6), (x1, 296)], "#4a3220", 1)
    # amurada com borda clara
    balaustrada(c, 0, 768, 300, 28, "#a86a38", 22, topo="#e8b878")
    # cabine do timoneiro ao fundo, bandeira de sol, flâmulas e gaivotas
    P(c, rect(30, 220, 100, 300), "#a86a38", ld=(-0.5, -0.8), tones=4, grain=0.3, seed=2)
    P(c, poly([(24, 220), (65, 196), (106, 220)]), "#d84a3a", ld=(-0.3, -0.9), tones=3)
    F(c, rect(48, 236, 82, 268), "#68c8e0")
    luz_janela(c, 65, 252, 60, "#ffe8a0", 0.3, prof=40)
    for k in range(10):
        co = ["#d84a3a", "#f0c040", "#2a8ac0", "#f8f0e0"][k % 4]
        x0 = 120 + k * 16; yy = 246 + 4 * math.sin(k * 0.8)
        F(c, poly([(x0, yy), (x0 + 11, yy), (x0 + 5, yy + 14)]), co)
    F(c, line([(110, 236), (170, 252), (250, 236)], 1), "#3a2a1c") if False else None
    chapeu_palha_prop(c, 700, 262, 24, "#d83a3a") if False else None
    luz_janela(c, 384, 170, 220, "#fff8d0", 0.65, solar=True, prof=160)


def t_chao(c):
    chaos.tabuas(c, "#d09a58", seed=3, tile=200)
    rosa_ventos(c, 512, 395, 170, 30, "#fff0c0", "#2a5a8a", "#e04a3a")
    desgaste_piso(c, "#3a2008", 0.2, seed=3)
    c.L.shade_add(poly([(200, YH + 4), (460, YH + 4), (600, 440), (60, 440)]), (255, 240, 180), 0.14)
    sombra_chao(c, [(230, GY + 4, 190), (120, GY + 6, 40), (800, GY + 6, 50), (900, GY + 6, 80), (700, GY + 6, 40)])


def t_meio(c):
    L = c.L
    mesa_mapas(c, 230, GY + 4, 200, 42, "#a86a38", "#f0e0b0")
    cadeira(c, 340, GY + 4, -1, "#a86a38", 60)
    globo_terra(c, 120, GY + 6, 17)
    telescopio(c, 800, GY + 6, -50, 80, "#8a6a40", "#f0c040")
    caixote(c, 880, GY + 6, 36, 32, "#c88a48"); caixote(c, 922, GY + 6, 30, 26, "#b87a38")
    barril(c, 700, GY + 6, 28, 34, "#a86a38")
    bau(c, 60, GY + 8, 38, 26, "#a86a38", "#f0c040")
    lanterna_pedra(c, 640, GY + 4, 38, "#a89060", "#ffe0a0", 0.35)
    chapeu_palha_prop(c, 330, GY - 62, 20)
    F(c, rect(328, GY - 52, 332, GY - 44), "#3a2616") if False else None
    espeto_carne(c, 990, GY + 8, 44) if False else None
    rede_frutas(c, 600, GY - 60, 40)
    miudeza(c, "caneca", 300, GY - 34, "#e8d8b0") if False else None
    miudeza(c, "garrafa", 760, GY + 8, "#2a8a4a", 1.0)
    corda_rolo(c, 520, GY + 10, 13); miudeza(c, "papel", 460, GY + 12)
    laranjeira(c, 1000, GY + 8, 70) if False else None
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_sol(c, 5)
    frente_particulas_luz(c, 10, "#fffbd0", seed=9, k=(0.1, 0.22))


# ================================================================================================ LAZER: ilha tropical
def l_longe(c):
    _ceu_sol(c, 250)
    ceus.silhueta(c, 262, 36, 40, "#3a8a6a", "#2a7a5a", haze=0.5, haze_cor="#c8f0f0", seed=5, y_end=268)


def l_fundo(c):
    # selva densa em duas camadas + cachoeira
    ceus.silhueta(c, 280, 70, 50, "#2a8a5a", "#1a6a44", haze=0.2, haze_cor="#c8f0e0", seed=8, y_end=310)
    ceus.arvores_silh(c, 300, "#1a6a3a", n=14, h=(100, 200), larg=(36, 70), seed=4, topo="#2a8a4a")
    for x, h in ((60, 190), (250, 170), (520, 200), (700, 180)):
        arvore(c, x, 304, h, "copa", "#5a3a22", "#2a8a4a", "#58c060", largura=h * 0.5, seed=x)
    cachoeira(c, 400, 90, 300, 26, "#e8faff", True, "#68c8e0")
    for x, h in ((120, 220), (660, 200)):
        palmeira(c, x, 304, h, 0.2 if x < 400 else -0.2, "#7a5a34", "#2a9a4a", "#5ac060", seed=x)
    c.L.fill(ell(400, 296, 70, 10), hx("#68c8e0"))
    for x in (30, 150, 560, 740):
        c.L.fill(ell(x, 304, 30, 8), hx("#68d0a8")) if False else None
    nevoa(c, ys=(292, 306), cor="#e8fff8", k=0.14, passo=100, raio=110, ry=10, x1=768)
    luz_janela(c, 400, 120, 220, "#fff8d0", 0.65, solar=True, prof=170)
    luz_janela(c, 400, 280, 100, "#c8f8ff", 0.3, prof=80)
    luz_janela(c, 520, 200, 150, "#fff0c0", 0.5, solar=True, prof=120) if False else None
    luz_janela(c, 720, 330, 70, "#ffd890", 0.35)


def l_chao(c):
    chaos.terreno(c, "#f0d898", "#c8c080", "areia", seed=9, amp=10, rim="#fff4c8", bias=0.7)
    chaos.poca(c, 512, 428, 380, 14, cor="#58c8e8", brilho="#ffffff", seed=3)
    chaos.poca(c, 880, 332, 110, 8, cor="#58c8e8", brilho="#ffffff", seed=6)
    chao_detalhes(c, "areia", seed=9, n=1.3)
    sombra_chao(c, [(90, GY + 8, 80), (950, GY + 8, 80), (720, GY + 6, 50), (880, GY + 4, 50)])


def l_meio(c):
    L = c.L
    palmeira(c, 90, GY + 8, 250, 0.2, "#7a5a34", "#2a9a4a", "#5ac060", seed=3)
    palmeira(c, 950, GY + 8, 230, -0.2, "#7a5a34", "#2a9a4a", "#5ac060", seed=5)
    rede_dormir(c, 150, 300, GY - 60, 22, "#f0d080", "#8a5a30")
    F(c, rect(146, GY - 80, 150, GY + 8), "#7a5a34"); F(c, rect(298, GY - 80, 302, GY + 8), "#7a5a34")
    for x, col in ((330, "#ff6a8a"), (780, "#ffd84a"), (850, "#ff8a3a")):
        moita(c, x, GY + 4, 34, 22, "#2a9a4a", "#5ac060", flores=col, seed=int(x))
    toras_assento(c, 720, GY + 6, 50, "#a86a38")
    rock(L, 600, GY + 10, 26, 12, "#a8a090", 4)
    fogueira(c, 880, GY + 4, 30, "#ffb050")
    carranca(c, 640, GY - 40, 20) if False else None
    chapeu_palha_prop(c, 150, GY - 90, 22) if False else None
    espeto_carne(c, 860, GY + 8, 44) if False else None
    laranjeira(c, 40, GY + 8, 80) if False else None
    miudeza(c, "garrafa", 800, GY + 8, "#2a8a4a", 0.9) if False else None
    caixote(c, 440, GY + 10, 30, 24, "#c88a48") if False else None
    miudeza(c, "ovo", 920, GY + 8, "#f0d070") if False else None
    rede_frutas(c, 330, GY - 40, 30) if False else None
    lampiao(c, 720, GY - 40, "#ffe0a0", 0, 0.35); F(c, line([(720, GY - 28), (720, GY + 10)], 2), "#7a5a34")
    chapeu_palha_prop(c, 330, GY - 66, 20) if False else None
    miudeza(c, "caneca", 740, GY + 8, "#e8d8b0")
    miudeza(c, "garrafa", 330, GY + 8); miudeza(c, "caneca", 470, GY + 8)
    miudeza(c, "papel", 760, GY + 8) if False else None
    planta_vaso(c, 560, GY + 8, 40, "palmeira") if False else None
    sombra_chao(c, [(230, GY + 8, 80), (780, GY + 8, 60)])
    pix.outline(L, 0.3)


def l_frente(c):
    rng = np.random.default_rng(6)
    for x, h, inc in ((60, 320, 0.3), (1230, 340, -0.3)):
        palmeira(c, x, 470, h, inc, "#2a1a0c", "#0e3a1e", "#14502a", seed=int(x))
    for _ in range(18):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(40, 440), rng.uniform(3, 7), hx("#fffbd0"), rng.uniform(0.1, 0.25))
    frente_folhas(c, "#0e3a1e", "#14502a", seed=6, alto=True, baixo=False, lados=False)


# ================================================================================================ CASA: dormitorio
def c_longe(c):
    _ceu_sol(c, 270)


def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#c8904c", larg=20, seed=3)
    arq.teto_escuro(c, 60, 0.35)
    for x in (110, 330, 550):
        janela_navio(c, x, 128, 38, vidro=None, cor="#f0c040")
    # vigas
    for x in (20, 230, 440, 650):
        arq.pilastra(c, x, 0, 345, 12, cor="#7a4a24")
    lanterna_papel(c, 220, 80, 11, "#ffd070", fio=80, forca=0.35)
    lanterna_papel(c, 440, 70, 11, "#ffd070", fio=70, forca=0.35)
    mapa_parede(c, 600, 170, 70, 50, "#f0e0b0")
    arq.rodape(c, 322, 345, "#7a4a24")
    lambril(c, 276, 345, "#8a5a2a", "ripado", topo="#e8b878", seed=3)
    friso_topo(c, 0, 10, "#7a4a24", "#f0c040", dentes=False)
    chapeu_palha_prop(c, 540, 200, 22)
    cantil(c, 590, 190, "#6a8a5a") if False else None
    prateleira(c, 30, 230, 120, ("livro", "caneca", "planta"), "#7a4a24")
    quadro_moldura(c, 660, 80, 720, 130, "paisagem", "#c89a3a")


def c_chao(c):
    chaos.tabuas(c, "#b87a40", seed=3, tile=240)
    tapete_tema(c, 342, 432, 310, 740, "ondas", "#2a7a9a", "#f0e8c0", "#f0c040", franjas="#f0e8c0")
    desgaste_piso(c, "#3a2008", 0.2, seed=3)
    sombra_chao(c, [(200, GY + 8, 220), (760, GY + 8, 220), (480, GY + 6, 50), (540, GY + 8, 40), (370, GY + 4, 40)])


def _beliche(c, x, yb, w=150, cor="#a86a38", colcha1="#d84a3a", colcha2="#2a8ac0"):
    for dx in (-w / 2, w / 2 - 8):
        P(c, rect(x + dx, yb - 118, x + dx + 8, yb), cor, ld=(-1, 0), tones=3, grain=0.3, seed=x)
    for y, col in ((yb - 38, colcha1), (yb - 92, colcha2)):
        P(c, rect(x - w / 2, y, x + w / 2, y + 8), cor, ld=(0, -1), tones=3)
        P(c, rrect(x - w / 2 + 8, y - 12, x + w / 2 - 8, y, 4), col, ld=(0, -1), tones=3, grain=0.2, seed=y)
        P(c, rrect(x - w / 2 + 6, y - 16, x - w / 2 + 30, y - 4, 4), "#f8f0e0", ld=(0, -1), tones=3)
    F(c, rect(x + w / 2 - 6, yb - 92, x + w / 2 - 4, yb - 36), "#7a4a24")
    for k in range(5):
        F(c, rect(x + w / 2 - 6, yb - 90 + k * 12, x + w / 2 + 6, yb - 88 + k * 12), "#7a4a24")


def c_meio(c):
    L = c.L
    _beliche(c, 200, GY + 8, 200)
    rede_dormir(c, 640, 880, GY - 70, 26, "#f0d080", "#7a4a24")
    F(c, rect(636, GY - 92, 640, GY + 8), "#7a4a24"); F(c, rect(878, GY - 92, 882, GY + 8), "#7a4a24")
    bau(c, 480, GY + 6, 46, 30, "#a86a38", "#f0c040")
    bau(c, 540, GY + 8, 34, 24, "#c88a48", "#c89a3a")
    barril(c, 960, GY + 8, 26, 34, "#a86a38")
    lareira(c, 960, 345, 0, 0, "#ffb050") if False else None
    lanterna_pedra(c, 370, GY + 4, 34, "#a89060", "#ffe0a0", 0.35)
    miudeza(c, "vela", 580, GY - 20) if False else None
    miudeza(c, "livro", 480, GY - 30, "#3a5a8a"); miudeza(c, "frasco", 510, GY - 30, "#58e8a8") if False else None
    rede_frutas(c, 300, GY - 80, 30)
    planta_vaso(c, 40, GY + 8, 50, "palmeira", "#a86a38", "#2a9a4a", "#5ac060") if False else None
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_sol(c, 7)
    frente_particulas_luz(c, 10, "#fffbd0", seed=9, k=(0.1, 0.22))


# ================================================================================================ COMER: cozinha-refeitorio
def m_longe(c):
    _ceu_sol(c, 270)


def m_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#c8904c", larg=18, seed=5)
    arq.teto_escuro(c, 60, 0.35)
    janela_navio(c, 120, 130, 34, vidro=None, cor="#f0c040")
    janela_navio(c, 650, 130, 34, vidro=None, cor="#f0c040")
    # prateleiras com panelas e frascos
    P(c, rect(240, 100, 520, 106), "#7a4a24", ld=(0, -1), tones=3)
    for k in range(7):
        F(c, ell(260 + k * 40, 90, 12, 10), ["#8a8a96", "#c87a3a", "#5a5a6a"][k % 3]); F(c, rect(250 + k * 40, 98, 270 + k * 40, 100), "#2a2a30")
    P(c, rect(240, 190, 520, 196), "#7a4a24", ld=(0, -1), tones=3)
    for k in range(10):
        F(c, rect(252 + k * 26, 164, 262 + k * 26, 190), ["#d84a3a", "#f0c040", "#4aa850", "#e8e0d0"][k % 4])
    for x in (560, 600, 640, 680):
        F(c, line([(x, 0), (x, 90 + (x % 3) * 10)], 1), "#3a2a1c")
        F(c, ell(x, 100 + (x % 3) * 10, 9, 12), "#d8a848" if x % 2 else "#c0402a")
    arq.rodape(c, 322, 345, "#7a4a24")
    friso_topo(c, 0, 10, "#7a4a24", "#f0c040", dentes=False)
    lambril(c, 276, 345, "#8a5a2a", "ripado", topo="#e8b878", seed=3)
    espeto_carne(c, 560, 312, 56) if False else None
    chapeu_palha_prop(c, 400, 60, 24)
    quadro_moldura(c, 70, 190, 110, 230, "paisagem", "#c89a3a") if False else None
    luz_janela(c, 120, 150, 100, "#fff8d0", 0.4, prof=60)
    luz_janela(c, 650, 150, 100, "#fff8d0", 0.4, prof=60)


def m_chao(c):
    chaos.tabuas(c, "#b07a40", seed=6, tile=240)
    tapete_tema(c, 352, 436, 300, 740, "listras", "#d84a3a", "#f0e0c0", "#7a2a1a", franjas="#f0e0c0")
    desgaste_piso(c, "#3a2008", 0.2, seed=6)
    c.L.shade_add(ell(130, 412, 100, 20), (255, 150, 60), 0.2)
    sombra_chao(c, [(520, GY + 6, 360), (130, GY + 6, 100), (880, GY + 6, 60), (960, GY + 6, 40)])


def m_meio(c):
    L = c.L
    ty = mesa(c, 520, GY + 6, w=380, h=40, tampo="#c88a48", perna="#7a4a24", toalha="#f0e0c0")
    for x in (400, 470, 570, 640):
        prato(c, x, ty + 1, 18, "#c8803a", "#f8f0e0")
    assado(c, 520, ty + 1, 36)
    for x in (430, 610):
        jarra(c, x, ty, 16, "#5a8aa0")
    for x in (350, 440, 520, 600, 690):
        banco(c, x, GY + 8, 56, "#7a4a24") if False else None
    banco(c, 420, GY + 10, 110, "#7a4a24"); banco(c, 630, GY + 10, 110, "#7a4a24")
    forja(c, 130, GY + 6, 100, 84, "#7a6a58", "#ff8a2a", True)
    caldeirao(c, 250, GY + 6, 22, "#3a3a44", "#d8a040", fogo=True)
    barril(c, 860, GY + 6, 30, 40, "#a86a38"); barril(c, 900, GY + 6, 26, 32, "#8a5a30")
    caixote(c, 960, GY + 6, 34, 30, "#c88a48")
    espeto_carne(c, 340, GY + 8, 46); espeto_carne(c, 365, GY + 8, 40) if False else None
    miudeza(c, "caneca", 360, ty, "#e8d8b0") if False else None
    rede_frutas(c, 780, GY - 60, 40)
    miudeza(c, "garrafa", 730, GY + 8, "#2a8a4a", 1.0); miudeza(c, "pote", 760, GY + 8)
    laranjeira(c, 1000, GY + 8, 56) if False else None
    miudeza(c, "ovo", 500, ty - 0) if False else None
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_sol(c, 8)
    frente_particulas_luz(c, 10, "#fffbd0", seed=9, k=(0.1, 0.22))


_DIA = ("#3A98E0", "#C8ECFF")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_DIA, luz=("#FFF0B0", "#1A3A58"),
                    emissores=[emissor("BRILHO", 34, 0, 160, 1024, 300, "#FFFFFF", tam=1.5, periodo=6),
                               emissor("VENTO", 8, 0, 100, 1024, 300, "#FFFFFF", tam=1.4, periodo=7, alfa=0.5)],
                    vivos=[vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#FFFFFF", n=5, alfa=1.0, seed=4),
                           vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=5, periodo=50)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_DIA, luz=("#FFF0B0", "#1A3A58"),
                 emissores=[emissor("FOLHA", 12, 0, 0, 1024, 200, "#4AA850", "#8AD070", tam=2.0, periodo=10),
                            emissor("BRILHO", 40, 0, 200, 1024, 390, "#FFFFFF", tam=1.5, periodo=6),
                            emissor("VAGALUME", 8, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=110, cor="#FFFFFF", n=5, alfa=1.0, seed=3),
                        vivo("FEIXE", "FUNDO", 180, 0, a=80, b=320, cor="#FFF8C0", n=1, alfa=0.25, seed=2),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#FFFFFF", n=3, alfa=0.8, seed=6, periodo=50)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_DIA, luz=("#FFF0B0", "#3A2410"),
                emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFF0B0", tam=1.4, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 110, 90, a=60, b=250, cor="#FFF8C0", n=1, alfa=0.25, seed=3),
                       vivo("FEIXE", "FUNDO", 330, 90, a=60, b=250, cor="#FFF8C0", n=1, alfa=0.22, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_DIA, luz=("#FFF0B0", "#3A2410"),
                 emissores=[emissor("FAISCA", 12, 90, 270, 170, 340, "#FFC060", "#FF8030", tam=1.1, periodo=3.4),
                            emissor("BRILHO", 22, 0, 80, 1024, 370, "#FFF0B0", tam=1.3, periodo=6)],
                 vivos=[vivo("COLUNA", "MEIO", 250, 330, a=60, b=10, cor="#F0F0F0", n=5, alfa=0.2, seed=6, periodo=5),
                        vivo("FEIXE", "FUNDO", 120, 90, a=60, b=250, cor="#FFF8C0", n=1, alfa=0.22, seed=3)]),
}


from props_final import aplicar_final
import props_final_temas
aplicar_final(AMBIENTES, "pato_chapeu_palha")
