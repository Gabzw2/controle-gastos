"""Tema SLIME COFRINHO: cofre de banco e pilhas de moedas.  Trabalho = sala dos cofres com porta redonda, parede de cofrinhos e guiche; Lazer = camara do tesouro com
montanhas e cachoeira de moedas; Casa = quarto-cofre com cama de moedas e porquinho; Comer = cantina do banco com balcao, caixa registradora e mesinhas."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props_cenas_ping_slime import *
from props import crystal, crystal_cluster, book_rows, rock
from mundo import YH

NOME = "Slime Cofrinho"
PAL = dict(pedra="#5a6478", pedra_claro="#8a96ac", piso="#4a5468", madeira="#6a4a30", metal="#aab4c8", ouro="#f0c040",
           luz="#ffe8a0", luz2="#ffd060", tecido="#2a5a3a", neblina="#1a2030", folha="#5ab060")
OURO = "#f0c040"; VERDE = "#2a6a3a"


def _noite_cidade(c, seed=3):
    ceus.degrade(c, [(0, "#0a1228"), (170, "#1a2a50"), (320, "#3a4a78"), (448, "#5a6a98")])
    ceus.estrelas(c, 100, 200, ("#ffffff", "#ffe8b0"), grandes=3, seed=seed)
    ceus.astro(c, 90, 80, 20, "#fff4d0", brilho=0.5, seed=2)
    ceus.torres(c, [(150, 36, 150, "plana"), (200, 44, 110, "plana"), (260, 30, 190, "plana"), (320, 40, 130, "plana"), (380, 34, 170, "plana"), (440, 30, 100, "plana")], 372, "#1a2240", None, janelas="#ffd870")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1240):
        c.L.paint(rect(x - 30, 0, x + 30, 460), hx("#20283a"), ld=(0.6, -0.3), tones=4)
        for yy in range(40, 440, 60):
            c.L.fill(ell(x, yy, 4, 4), hx("#7a86a0"))
    for k in range(6):
        x = rng.uniform(150, 1130); y = rng.uniform(10, 50)
        c.L.paint(ell(x, y, 12, 12), hx("#d8a830"), ld=(-0.5, -0.8), tones=4)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx("#ffd870"), rng.uniform(0.1, 0.26))


# ------------------------------------------------------------------------------------------------ TRABALHO: sala dos cofres
def t_longe(c):
    _noite_cidade(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#5a6478", "#3a4458", seed=3, ruido=0.18)
    cofres_parede(c, 20, 40, 270, 300, "#8a96ac", 8, 6, 3)
    cofre_porta(c, 480, 345, 100, "#7a869c", "#a87a20")
    cofres_parede(c, 620, 40, 760, 300, "#8a96ac", 4, 6, 4)
    lustre(c, 350, 60, 20, "#aab4c8", "#ffe090", 3, 60, "CHAMA")
    arq.rodape(c, 322, 345, "#2a3040")
    arq.viga_teto(c, h=14, cor="#2a3040", passo=110, larg=8)


def t_chao(c):
    chaos.lajes(c, "#4a5468", tile=92, seed=4, haze=("#1a2030", 0.45, 60))
    chaos.tapete(c, 346, 438, 300, 740, cor="#1e5a34", borda=OURO, faixa="#3a8a52", losango=(OURO, "#164a28"), franjas="#e8d890", brilho=None)


def t_meio(c):
    L = c.L
    ty = mesa(c, 150, GY, w=210, h=42, tampo="#8a6a48", perna="#4a3220")
    grade(c, 60, 200, GY - 110, GY - 40, "#aab4c8", 16, 3)         # grade do guiche
    caixa_registradora(c, 100, ty - 1)
    pilha_moedas(c, 190, ty + 2, 7, 10)
    notas(c, 230, ty + 2, 30, 14)
    balanca(c, 640, GY, 66, "#aab4c8", OURO)
    abaco(c, 760, GY - 2, 56, 36, "#6a4a30")
    saco_dinheiro(c, 860, GY + 2, 44); saco_dinheiro(c, 900, GY + 2, 36)
    lingotes(c, 970, GY + 2, 5, 26)
    pilha_moedas(c, 330, GY + 2, 9, 12)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: camara do tesouro
def l_longe(c):
    ceus.degrade(c, [(0, "#1a1008"), (170, "#4a3010"), (320, "#8a5a1a"), (448, "#d8a030")])
    ceus.silhueta(c, 320, 70, 44, "#5a3a10", "#3a2408", haze=0.5, haze_cor="#e8b040", seed=111, rim="#ffd870", rim_k=0.4)
    rng = np.random.default_rng(3)
    for _ in range(50):
        c.L.glow(rng.uniform(0, 512), rng.uniform(100, 400), rng.uniform(2, 6), hx("#ffe080"), rng.uniform(0.2, 0.5))


def l_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 300, cor="#5a3a14", seed=7, estratos=10, brilho="#ffd870")
    montanha_ouro(c, 140, 312, 360, 210, seed=3, brilho=0.15, gemas=True)
    montanha_ouro(c, 600, 312, 320, 170, seed=5, brilho=0.15, gemas=True)
    cachoeira_moedas(c, 380, 20, 304, 34)
    for x in (30, 740):
        L.paint(rect(x - 10, 0, x + 10, 300), hx("#6a4a1a"), ld=(-1, 0), tones=3)


def l_chao(c):
    chao_liso(c, "#b88a30", "#6a4a14", seed=7, amp=12, rim="#ffe080", ruido=0.2, pontos=("#ffe080", 240), linhas=("#8a6a20", 30), y0=320)


def l_meio(c):
    L = c.L
    pilha_moedas(c, 80, GY + 2, 10, 20, seed=2); pilha_moedas(c, 130, GY + 2, 7, 14, seed=3)
    bau(c, 240, GY + 2, 54, 34, cor="#6a4a1a", metal=OURO, ouro=True, aberto=True)
    lingotes(c, 330, GY + 2, 6, 28)
    cranio_dragao(c, 700, GY + 2, 56, "#d8c8a8")
    bau(c, 800, GY + 2, 50, 32, cor="#6a4a1a", metal=OURO, ouro=True)
    saco_dinheiro(c, 890, GY + 2, 46); saco_dinheiro(c, 930, GY + 2, 38)
    pilha_moedas(c, 990, GY + 2, 12, 18, seed=6)
    pix.outline(L, 0.3)


def l_frente(c):
    rng = np.random.default_rng(6)
    for x in (30, 1250):
        c.L.paint(poly([(x - 60, 0), (x + 60, 0), (x + 40, 300), (x + 30, 460), (x - 30, 460), (x - 40, 300)]), hx("#3a2410"), ld=(0.6, -0.3), tones=4, grain=0.3, seed=int(x))
    for k in range(10):
        x = rng.uniform(100, 1180)
        c.L.paint(ell(x, rng.uniform(430, 460), rng.uniform(10, 18), 9), hx("#d8a830"), ld=(-0.5, -0.8), tones=4)
    for _ in range(36):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 6), hx("#ffe080"), rng.uniform(0.12, 0.3))


# ------------------------------------------------------------------------------------------------ CASA: quarto-cofre
def c_longe(c):
    _noite_cidade(c, 7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#4a5870", "#2e3a52", seed=5, ruido=0.18)
    for yy in range(20, 345, 56):
        L.fill(line([(0, yy), (768, yy)], 2), hx("#2a3248"))
    for x in range(40, 768, 130):
        for yy in (40, 100, 160, 220, 280):
            L.fill(ell(x, yy, 2, 2), hx("#8a96ac"))
    arq.janela(c, 330, 70, 220, 90, "redonda", cor="#aab4c8", vidro=None)
    lanterna_papel(c, 200, 110, 9, "#ffd870", fio=110, forca=0.4)
    arq.rodape(c, 322, 345, "#2a3248")


def c_chao(c):
    chaos.lajes(c, "#475068", tile=96, seed=6, haze=("#1a2030", 0.4, 60))
    c.L.paint(ell(512, 402, 220, 26), hx("#2a6a3a"), ld=(0, -1), tones=3, grain=0.2, seed=3)


def c_meio(c):
    L = c.L
    # cama de moedas
    L.paint(rect(60, GY - 20, 330, GY + 2), hx("#6a4a30"), ld=(0, -1), tones=3)
    L.paint(poly([(70, GY - 20), (320, GY - 20), (300, GY - 46), (110, GY - 50)]), hx("#d8a830"), ld=(-0.3, -1), tones=5, grain=0.5, seed=3)
    for k in range(16):
        L.fill(ell(90 + k * 15, GY - 34 + (k % 3) * 3, 4, 2.4), hx("#ffe080"))
    L.paint(ell(110, GY - 52, 22, 8), hx("#f0f0e0"), ld=(0, -1), tones=3)
    porquinho(c, 720, GY + 2, 80)
    pilha_moedas(c, 380, GY + 2, 8, 12, seed=4)
    bau(c, 820, GY + 2, 50, 32, cor="#4a5468", metal=OURO, ouro=True)
    notas(c, 900, GY + 2, 34, 16); notas(c, 900, GY - 14, 30, 14)
    saco_dinheiro(c, 970, GY + 2, 46)
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: cantina do banco
def m_longe(c):
    _noite_cidade(c, 9)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#5a6a80", "#3e4a60", seed=3, ruido=0.18)
    arq.janela(c, 70, 50, 250, 170, "retangular", cor="#aab4c8", vidro=None)
    arq.janela(c, 520, 50, 250, 170, "retangular", cor="#aab4c8", vidro=None)
    # cardapio
    L.paint(rect(300, 60, 460, 170), hx("#22302a"), ld=(0, -1), tones=3)
    L.paint(rect(296, 56, 464, 60), hx("#8a6a48"), ld=(0, -1), tones=2)
    for k in range(5):
        L.fill(line([(312, 78 + k * 18), (360 + k * 6, 78 + k * 18)], 2), hx("#f0e8c0"))
        L.fill(ell(430, 78 + k * 18, 4, 4), hx(OURO))
    for x in (200, 600):
        lustre(c, x, 40, 20, "#aab4c8", "#ffe090", 3, 40, "CHAMA")
    arq.rodape(c, 322, 345, "#2a3248")


def m_chao(c):
    chaos.lajes(c, "#8a8a96", tile=76, seed=9, haze=("#3a3e4a", 0.3, 50), hi=0.9)


def m_meio(c):
    L = c.L
    balcao_bar(c, 790, GY + 4, 290, 66, "#6a4a30", "#8a6a48", "#aab4c8")
    caixa_registradora(c, 700, GY - 64)
    for x in (770, 820, 870, 920):
        L.paint(ell(x, GY - 72, 8, 3), hx("#5a3a20"), ld=(0, -1), tones=2)         # moedas de chocolate
        L.fill(ell(x, GY - 73, 5, 1.6), hx(OURO))
    pilha_moedas(c, 750, GY - 66, 5, 8)
    for x in (680, 770, 860, 950):
        L.paint(rect(x - 10, GY + 6, x + 10, GY + 10), hx("#8a6a48"), ld=(0, -1), tones=2)
        L.paint(rect(x - 2, GY + 10, x + 2, GY + 24), hx("#4a3220"), ld=(-1, 0), tones=2)
    ty = mesa(c, 150, GY, w=100, h=34, tampo="#aab4c8", perna="#5a6478")
    tigela(c, 130, ty, 14, "#5ab060", "#f0e8c0"); calice(c, 170, ty + 1, OURO, "#c07a3a")
    cadeira(c, 90, GY + 2, 1, "#4a5468", 50); cadeira(c, 210, GY + 2, -1, "#4a5468", 50)
    porquinho(c, 330, GY + 2, 54)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_C = ("#0A1228", "#5A6A98")
_O = ("#1A1008", "#D8A030")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_C, luz=("#FFE8A0", "#101624"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFE8A0", tam=1.4, periodo=6),
                               emissor("RUNA", 6, 280, 330, 760, 392, "#FFD870", "#FFFFFF", tam=1.2, periodo=5)],
                    vivos=[vivo("CRISTAL", "FUNDO", 390, 270, a=180, b=60, cor="#FFE090", n=8, alfa=0.9, seed=3),
                           vivo("FEIXE", "FUNDO", 300, 40, a=80, b=300, cor="#FFE8A0", n=1, alfa=0.18, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="int", reserva=_O, luz=("#FFD060", "#2A1808"),
                 emissores=[emissor("BRILHO", 50, 0, 60, 1024, 390, "#FFE080", "#FFFFFF", tam=1.5, periodo=5),
                            emissor("SOBE", 14, 40, 330, 1000, 400, "#FFE080", "#FFD060", tam=1.2, periodo=6, alfa=0.8)],
                 vivos=[vivo("CRISTAL", "FUNDO", 30, 100, a=700, b=210, cor="#FFE080", n=26, alfa=0.9, seed=3),
                        vivo("COLUNA", "FUNDO", 380, 300, a=40, b=30, cor="#FFE8A0", n=5, alfa=0.25, seed=4, periodo=4, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_C, luz=("#FFD870", "#101624"),
                emissores=[emissor("BRILHO", 24, 0, 60, 1024, 370, "#FFE8A0", tam=1.3, periodo=6)],
                vivos=[vivo("CRISTAL", "MEIO", 70, 250, a=260, b=60, cor="#FFE080", n=10, alfa=0.9, seed=3),
                       vivo("ESTRELAS", "FUNDO", 330, 80, a=100, b=100, cor="#FFFFFF", n=8, alfa=0.9, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_C, luz=("#FFE8B0", "#101624"),
                 emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFE8A0", tam=1.3, periodo=6),
                            emissor("VAPOR", 6, 700, 270, 780, 300, "#FFFFFF", "#E8E0D0", tam=1.1, periodo=4, alfa=0.3)],
                 vivos=[vivo("ESTRELAS", "FUNDO", 70, 60, a=700, b=170, cor="#FFE8B0", n=14, alfa=0.8, seed=5),
                        vivo("FEIXE", "FUNDO", 70, 50, a=110, b=290, cor="#FFE8B0", n=1, alfa=0.18, seed=6)]),
}
