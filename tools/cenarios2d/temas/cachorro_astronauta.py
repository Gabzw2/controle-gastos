"""Tema CAO ASTRONAUTA: Trabalho = sala de controle da missao; Lazer = superficie de Marte com foguete e rover;
Casa = cabine da estacao com casulos de dormir; Comer = cupula-refeitorio com horta hidroponica."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props import crystal, crystal_cluster, book_rows, rock
from props_cao_coruja import *
from mundo import YH

NOME = "Cão Astronauta"
PAL = dict(pedra="#a8b4c8", pedra_claro="#dfe6f0", piso="#8a96aa", madeira="#8a7a68", metal="#c8d0dc", ouro="#f08030",
           luz="#eaf4ff", luz2="#ffb050", tecido="#2a4a8a", neblina="#4a5468")


def _ceu_foguete(c):
    ceus.degrade(c, [(0, "#1c2c5c"), (150, "#4a6aa8"), (280, "#f0a878"), (360, "#f8d0a0"), (448, "#c88858")])
    ceus.estrelas(c, 60, 140, ("#ffffff", "#dff0ff"), seed=3)
    ceus.nuvens(c, [(120, 300, 80, 10, "#f8c8a0"), (380, 280, 90, 12, "#f8c8a0")], seed=3)
    ceus.silhueta(c, 372, 22, 40, "#5a4a5a", "#3a3040", haze=0.2, haze_cor="#f0a878", seed=5)
    # plataforma de lancamento com foguete (alinhado com a janela do lado esquerdo)
    L = c.L
    ox = -235
    L.paint(rect(300 + ox, 180, 316 + ox, 380), hx("#3a3a48"), ld=(-1, 0), tones=3)
    for k in range(6):
        L.fill(rect(300 + ox, 190 + k * 30, 330 + ox, 192 + k * 30), hx("#3a3a48"))
    L.paint(poly([(340 + ox, 380), (336 + ox, 130), (346 + ox, 100), (356 + ox, 130), (352 + ox, 380)]), hx("#f4f0e8"), ld=(-0.8, -0.3), tones=4)
    L.fill(poly([(336 + ox, 130), (346 + ox, 100), (356 + ox, 130)]), hx("#d83a3a"))
    L.fill(rect(336 + ox, 200, 352 + ox, 204), hx("#d83a3a"))
    L.glow(346 + ox, 380, 60, hx("#ffb050"), 0.25)


def _ceu_marte(c):
    ceus.degrade(c, [(0, "#3a2a4a"), (110, "#7a4a5a"), (230, "#d88a68"), (340, "#f0b080"), (448, "#d88a5a")])
    ceus.estrelas(c, 50, 110, ("#ffffff", "#ffe8d0"), seed=5)
    ceus.astro(c, 90, 70, 10, "#b8a898", brilho=0.3)
    ceus.astro(c, 400, 50, 6, "#c8b8a8", brilho=0.2)
    ceus.astro(c, 300, 40, 3, "#f8e8d8", brilho=0.5)
    ceus.silhueta(c, 335, 46, 44, "#a85a40", "#7a3a30", haze=0.45, haze_cor="#f0b080", seed=14, rim="#f8d0a0", rim_k=0.35)
    ceus.silhueta(c, 385, 28, 30, "#8a4a38", "#5a2a28", haze=0.2, haze_cor="#f0a878", seed=15)


def _ceu_espaco(c, terra=(380, 120, 60)):
    ceus.degrade(c, [(0, "#04061a"), (200, "#0a1236"), (448, "#18285a")])
    ceus.estrelas(c, 170, 400, ("#dff0ff", "#ffffff", "#ffe8b0"), grandes=5, seed=6)
    ceus.nebulosa(c, ["#2a3a8a", "#6a2a6a"], 20, 300, seed=8, escala=80, forca=0.35)
    terra_astro(c, terra[0], terra[1], terra[2], seed=4)


def _frente(c, seed=3, tipo="canos"):
    frente_bordas(c, tipo, seed=seed, cor="#1a2030", cor2="#2a3448", n_glow=10, glow="#bfe0ff")


# ------------------------------------------------------------------------------------------------ TRABALHO: controle da missao
def t_longe(c):
    _ceu_foguete(c)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#c8d2e2", base="#98a6bc", seed=5, ruido=0.25, listras=48)
    arq.janela(c, 36, 20, 150, 230, estilo="retangular", cor="#7a8aa8", vidro=None, grade=False, peitoril=False)
    L.paint(rect(24, 150, 280, 158), hx("#5a6a88"), ld=(0, -1), tones=3)
    telao(c, 300, 30, 700, 170, cor="#58a8ff", n=4, seed=7, graf="#7affc0", forca=0.45)
    L.paint(rect(300, 190, 700, 196), hx("#7a8aa8"), ld=(0, -1), tones=3)
    for k, x in enumerate((330, 440, 550, 660)):
        L.paint(rrect(x - 18, 198, x + 18, 214, 2), hx("#10141c"), ld=(0, -1), tones=3)
        for j, d in enumerate("1432"[:3]):
            L.fill(rect(x - 12 + j * 9, 202, x - 8 + j * 9, 210), hx("#ff7a3a"))
    relogio(c, 740, 60, 12, "#f4ecd8", "#2a3040")
    for x in (260, 720):
        arq.pilastra(c, x, 0, 345, 10, cor="#7a8aa8")
    for x in (60, 330, 600):
        L.paint(rect(x, 4, x + 90, 12), hx("#ffffff"), ld=(0, -1), tones=3)
        L.glow(x + 45, 12, 60, hx("#eaf4ff"), 0.3, ry=22)
    c.luz(300, 10, 160, hx("#eaf4ff"), 0.3, "PULSO"); c.luz(620, 10, 160, hx("#eaf4ff"), 0.3, "PULSO")
    escudo_distintivo(c, 740, 140, 0.8, "#f08030", "#2a3a6a")
    arq.rodape(c, 322, 345, "#6a7a98")


def t_chao(c):
    chaos.lajes(c, "#8a96aa", tile=96, seed=6, haze=("#4a5468", 0.5, 60))
    chaos.tapete(c, y0=350, y1=420, x0=80, x1=944, cor="#2a3a6a", borda="#f08030", faixa="#4a5a9a", losango=None, franjas=None)


def t_meio(c):
    L = c.L
    ty = escrivaninha(c, 210, GY + 3, w=230, h=46, tampo="#dfe6f0", corpo="#6a7a98")
    monitor(c, 150, ty, 50, 34, tela="#58d8ff", graf=("#7affc0", "linha"), seed=3)
    monitor(c, 215, ty, 50, 34, tela="#ffb050", graf=("#ffd05a", "velas"), seed=4)
    monitor(c, 275, ty, 40, 28, tela="#58ffb0", seed=5)
    xicara(c, 112, ty, 5, "#f4ecd8", "#6a3a22")
    cadeira(c, 330, GY + 2, -1, "#2a4a8a", 58)
    ty2 = escrivaninha(c, 830, GY + 3, w=230, h=46, tampo="#dfe6f0", corpo="#6a7a98")
    monitor(c, 775, ty2, 50, 34, tela="#7aa8ff", graf=("#ffd05a", "linha"), seed=6)
    monitor(c, 840, ty2, 50, 34, tela="#58d8ff", graf=("#7affc0", "barras"), seed=7)
    monitor(c, 898, ty2, 40, 28, tela="#ff9a5a", seed=8)
    cadeira(c, 730, GY + 2, 1, "#2a4a8a", 58)
    foguete(c, 600, GY + 3, 86, "#f4f0e8", "#d83a3a", "#d83a3a", "#58d8ff", pernas=False)
    L.paint(rect(578, GY - 10, 622, GY + 2), hx("#6a7a98"), ld=(0, -1), tones=3)
    planta(c, 60, GY + 2, 46, "#8a96aa", "#3a9a4a", seed=3)
    tigela_cao(c, 460, GY + 7, 20, "#f08030", osso_=True)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5, "canos")


# ------------------------------------------------------------------------------------------------ LAZER: Marte
def l_longe(c):
    _ceu_marte(c)


def l_fundo(c):
    L = c.L
    ceus.silhueta(c, 322, 50, 36, "#b0603e", "#7a3a2c", haze=0.3, haze_cor="#f0b080", seed=24, rim="#f8d0a0", rim_k=0.4)
    for px, py, w in ((130, 230, 70), (560, 210, 90), (700, 250, 60)):
        ceus.pico(c, px, py, w, 350, "#9a4a32", None, seed=px, haze=0.15, haze_cor="#f0a878")
    domo_vidro(c, 330, 352, 150, 70, "#ffd8b0", "#d8d0e0", 60)
    modulo(c, 420, 352, 80, 44, "#e8e0d8", "#ffb050")
    antena_parab(c, 250, 352, 76, "#e8e0d8", 22)
    for x in (30, 480, 640):
        L.fill(rect(x, 322, x + 1, 350), hx("#aab0bc")); L.fill(ell(x, 321, 2), hx("#ff5050"))


def l_chao(c):
    chaos.terreno(c, "#c0623e", "#8a4a32", "rocha", seed=13, amp=12, rim="#f0b080", pontos=("#e8a070", 100))
    for cx, cy, rx, ry in ((200, 424, 70, 10), (820, 414, 60, 9)):
        cratera_chao(c, cx, cy, rx, ry, "#8a4a38", "#e8a070")


def l_meio(c):
    L = c.L
    rover(c, 180, GY + 4, 100, "#f4f0e8", "#2a4a8a")
    bandeira(c, 330, GY + 4, 110, 50, "#f4f0e8", "#2a4a8a")
    painel_solar(c, 700, GY + 4, 90, 44)
    foguete(c, 850, GY + 4, 190, "#f4f0e8", "#d83a3a", "#d83a3a", "#58d8ff")
    caixas = [(570, 30, 26), (604, 24, 20)]
    for x, w, h in caixas:
        L.paint(rect(x - w / 2, GY + 4 - h, x + w / 2, GY + 4), hx("#e8e0d8"), ld=(-0.5, -0.8), tones=4)
        L.fill(rect(int(x - w / 2), int(GY + 4 - h / 2), int(x + w / 2), int(GY + 4 - h / 2) + 1), hx("#f08030"))
    rock(L, 460, GY + 12, 24, 11, "#9a5a40", 3)
    rock(L, 960, GY + 10, 30, 14, "#8a4a38", 6)
    osso(c, 490, GY + 10, 14, ang=0.15)
    c.ilumina(880, 90, 210, "#FFC890", 0.42, "PULSO", prof=60, tremor=0.12, solar=True)   # sol baixo de Marte
    c.ilumina(850, 330, 90, "#58D8FF", 0.3, "PULSO", prof=30, tremor=0.2)                  # motor do foguete
    pix.outline(L, 0.3)


def l_frente(c):
    frente_bordas(c, "pedras", seed=6, cor="#3a1c1c", cor2="#5a2a24", n_glow=14, glow="#ffd0a0")


# ------------------------------------------------------------------------------------------------ CASA: cabine da estacao
def c_longe(c):
    _ceu_espaco(c, (130, 180, 80))


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, topo="#b8c2d4", base="#8a96ac", seed=6, ruido=0.25, listras=64)
    arq.janela(c, 60, 50, 230, 150, estilo="redonda", cor="#e8eef6", vidro=None, grade=False)
    arq.janela(c, 480, 50, 230, 150, estilo="redonda", cor="#e8eef6", vidro=None, grade=False)
    L.fill(ell(135, 140, 84) & ~ell(135, 140, 76), hx("#f08030"))
    L.fill(ell(555, 140, 84) & ~ell(555, 140, 76), hx("#f08030"))
    escotilha(c, 330, 175, 52)
    corrimao(c, 0, 767, 280, "#f08030", 18)
    for x in (260, 400, 700):
        L.paint(rect(x, 20, x + 4, 270), hx("#5a6a88"), ld=(-1, 0), tones=3)
    for k, x in enumerate((20, 250, 420, 620)):
        L.fill(line([(x, 6), (x + 30, 40), (x + 70, 36)], 2), hx("#2a3040"))
    quadro(c, 700, 90, 34, 26, "#f08030", "paisagem", ("#2a4a8a", "#3a8a5a"))
    for x in (60, 330, 600):
        L.paint(rect(x, 4, x + 80, 10), hx("#ffffff"), ld=(0, -1), tones=3)
        L.glow(x + 40, 10, 50, hx("#eaf4ff"), 0.25, ry=18)
    c.luz(400, 10, 160, hx("#eaf4ff"), 0.25, "PULSO")


def c_chao(c):
    chaos.lajes(c, "#5a667c", tile=60, seed=7, haze=("#2a3040", 0.5, 60), joint=0.5)
    chaos.tapete(c, y0=346, y1=420, x0=320, x1=700, cor="#4a5468", borda="#f08030", faixa="#6a7a98", losango=None, franjas=None)


def c_meio(c):
    L = c.L
    casulo_dormir(c, 120, GY + 4, 118, 42, "#f08030")
    casulo_dormir(c, 190, GY + 4, 104, 40, "#2a4a8a")
    cama_cao(c, 280, GY + 8, 70, "#f08030", "#dfe6f0")
    armario_locker(c, 700, GY + 3, 70, 106, "#c8d0dc", 2)
    armario_locker(c, 780, GY + 3, 36, 94, "#dfe6f0", 1)
    ty = escrivaninha(c, 900, GY + 3, w=110, h=44, tampo="#dfe6f0", corpo="#6a7a98")
    monitor(c, 890, ty, 40, 28, tela="#58d8ff", seed=2)
    planta(c, 480, GY + 3, 50, "#c8d0dc", "#58c858", seed=4)
    tigela_cao(c, 430, GY + 7, 18, "#f08030", osso_=True)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7, "canos")


# ------------------------------------------------------------------------------------------------ COMER: cupula-refeitorio
def m_longe(c):
    _ceu_espaco(c, (110, 130, 70))


def m_fundo(c):
    L = c.L
    L.paint(rect(0, 230, 767, 345), hx("#8a96ac"), ld=(0, -1), tones=4)
    for x in range(0, 768, 64):
        L.fill(rect(x, 230, x + 1, 345), hx("#5a6a88"))
    L.fill(rect(0, 226, 767, 232), hx("#f08030"))
    # cupula: vidros altos
    L.fill(rect(0, 0, 767, 226), hx("#9aa6bc"), 255)
    for k in range(5):
        x0 = 20 + k * 150
        arq.janela(c, x0, 40, 226, 110, estilo="arco", cor="#c8d0dc", vidro=None, grade=True)
    for x in (10, 160, 310, 460, 610, 760):
        L.paint(rect(x - 4, 0, x + 4, 232), hx("#dfe6f0"), ld=(-1, 0), tones=3)
    L.paint(rect(0, 0, 767, 18), hx("#dfe6f0"), ld=(0, 1), tones=3)
    for x in (120, 460, 640):
        L.paint(rect(x, 4, x + 70, 10), hx("#ffffff"), ld=(0, -1), tones=3)
        L.glow(x + 35, 12, 40, hx("#eaf4ff"), 0.25, ry=16)
    c.luz(400, 10, 160, hx("#eaf4ff"), 0.25, "PULSO")


def m_chao(c):
    chaos.lajes(c, "#6a768c", tile=70, seed=9, haze=("#2a3040", 0.5, 60), joint=0.55)


def m_meio(c):
    L = c.L
    estante_hidro(c, 130, GY + 4, 170, 150)
    estante_hidro(c, 900, GY + 4, 150, 140)
    ty = mesa(c, 520, GY + 4, w=220, h=40, tampo="#dfe6f0", perna="#6a7a98")
    for x in (450, 520, 590):
        bandeja(c, x, ty + 2, 36)
    xicara(c, 480, ty - 4, 5, "#f4ecd8", "#6a3a22")
    xicara(c, 560, ty - 4, 5, "#f4ecd8", "#6a3a22")
    for x in (420, 520, 620):
        banco(c, x, GY + 15, 66, "#2a4a8a")
    tigela_cao(c, 330, GY + 7, 20, "#f08030", osso_=True)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8, "canos")


_ESP = ("#04061A", "#18285A")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#1C2C5C", "#8A96AA"), luz=("#EAF4FF", "#10182A"),
                    emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#BFE0FF", tam=1.3, periodo=6)],
                    vivos=[vivo("NUVENS", "LONGE", 0, 220, a=512, b=100, cor="#F8C8A0", n=2, alfa=0.5, seed=5, periodo=60),
                           vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=140, cor="#FFFFFF", n=14, alfa=0.8, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=("#7A4A5A", "#D88A5A"), luz=("#FFC890", "#3A1A1A"),
                 emissores=[emissor("VENTO", 26, 0, 260, 1024, 400, "#E8A070", "#F0C090", tam=1.6, periodo=7, alfa=0.7),
                            emissor("BRILHO", 22, 0, 60, 1024, 380, "#FFD0A0", tam=1.3, periodo=6)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=130, cor="#FFFFFF", n=16, alfa=0.8, seed=3),
                        vivo("NUVENS", "LONGE", 0, 220, a=512, b=100, cor="#F8C8A0", n=3, alfa=0.45, seed=6, periodo=50)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_ESP, luz=("#EAF4FF", "#10182A"),
                emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#BFE0FF", tam=1.3, periodo=6)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFF0FF", n=26, alfa=0.9, seed=4),
                       vivo("COMETA", "LONGE", 60, 40, a=220, b=80, cor="#BFE8FF", alfa=0.8, seed=2, periodo=14)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_ESP, luz=("#EAF4FF", "#10182A"),
                 emissores=[emissor("BRILHO", 20, 0, 60, 1024, 370, "#FFB0E8", tam=1.3, periodo=6)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#DFF0FF", n=26, alfa=0.9, seed=5),
                        vivo("COMETA", "LONGE", 200, 30, a=240, b=90, cor="#FFFFFF", alfa=0.8, seed=3, periodo=12),
                        vivo("SOBE", "MEIO", 60, 220, a=240, b=140, cor="#9AFF9A", n=10, alfa=0.35, seed=4, periodo=7, plus=True)]),
}
