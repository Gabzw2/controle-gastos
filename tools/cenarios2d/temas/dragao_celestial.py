"""Tema DRAGAO CELESTIAL: templo oriental nas nuvens (torii, pagodes, shoji, ponte, sino).  Trabalho = sala de estudo shoji;
Lazer = patio do templo com torii e ponte; Casa = quarto tatame; Comer = salao com mesa baixa e lanternas."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, book_rows, rock
from mundo import YH
import props_dragoes_2 as D2

NOME = "Dragão Celestial"
PAL = dict(pedra="#8a7a8a", pedra_claro="#c8b8c0", piso="#e8d0c0", madeira="#7a3a2a", metal="#c89a3a", ouro="#e0b050",
           luz="#ffd0a0", luz2="#ff9a7a", tecido="#b02a2a", neblina="#f8d8e0", folha="#e88aa0")
VERM = "#b02a2a"


def _ceu(c):
    ceus.degrade(c, [(0, "#4a3a8a"), (130, "#c06a9a"), (260, "#ffa07a"), (340, "#ffd890"), (448, "#f8c8b0")])
    c.L.glow(300, 330, 120, hexa("#fff0c0"), 0.5, ry=60)
    ceus.estrelas(c, 40, 100, ("#ffffff", "#ffe8f0"), grandes=1)
    ceus.silhueta(c, 370, 40, 40, "#c8809a", "#a86a8a", haze=0.5, haze_cor="#ffd8c0", seed=31)
    ceus.nuvens(c, [(80, 330, 120, 28, "#ffe8e0"), (280, 360, 160, 34, "#fff4ec"), (440, 340, 100, 26, "#ffe0d8")], seed=3)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1240):
        c.L.paint(rect(x - 16, 0, x + 16, 448), hexa(VERM), ld=(-0.8, 0), tones=4, grain=0.3, seed=int(x))
        c.L.paint(rect(x - 20, 0, x + 20, 14), hx("#20202a"), ld=(0, -1), tones=3)
    for x in (90, 300, 980, 1190):
        c.L.paint(ell(x, rng.uniform(-6, 18), rng.uniform(60, 100), rng.uniform(26, 40)), hx("#d8708f"), ld=(-0.3, -1), tones=4, grain=0.5, seed=int(x))
    for x in (320, 700, 1000):
        ceus.nuvem(c, x, 452, rng.uniform(100, 160), 32, "#fff0ec", seed=int(x))
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(20, 430), rng.uniform(3, 6), hx("#ffe0e8"), rng.uniform(0.12, 0.28))


def _interior(c, seed=4):
    arq.parede_tabuas(c, 0, 345, "#6a3a28", larg=26, seed=seed)
    for x0 in (60, 300, 540):
        arq.parede_shoji(c, x0, 60, x0 + 170, 322, "#4a2418", "#e0cfae", 28, None)
    for x in (30, 270, 510, 740):
        arq.pilastra(c, x, 0, 345, 14, cor="#9a2a2a")
    arq.rodape(c, 322, 345, "#4a2418")
    arq.viga_teto(c, h=16, cor="#3a1a14", passo=128, larg=10)


# ------------------------------------------------------------------------------------------------ TRABALHO
def t_longe(c): _ceu(c)


def t_fundo(c): _interior(c, 4)


def t_chao(c):
    chaos.tabuas(c, "#b08a58", seed=4, tile=300)
    D2.tapete_tema(c, kind="escama", cor="#8a1a2a", borda="#e0b050", faixa="#c04a4a", losango=("#e0b050", "#5a1018"), franjas="#e8c070", brilho="#ffd0a0")


def t_meio(c):
    ty = mesa(c, 290, GY, w=180, h=30, tampo="#6a3a28", perna="#4a2418")
    livro_aberto(c, 290, ty - 2, 44, luz="#ffd890", forca=0.4)
    pergaminho(c, 350, ty - 2, 26)
    pilha_livros(c, 230, ty + 2, 3, 24, seed=3)
    lanterna_pedra(c, 100, GY, 50, "#9a8a8a", "#ffd890", 0.4)
    bonsai = arvore(c, 470, GY, 60, "copa", "#4a3228", "#5a9a4a", "#7ac060", seed=3)
    sino_templo(c, 620, GY - 50, 16, "#e0b050")
    pedestal(c, 620, GY, 44, 22, "#8a7a8a")
    jarra(c, 740, GY - 30, 18, "#6a8aa0")
    banco(c, 820, GY, 76, "#6a3a28")
    lanterna_pedra(c, 950, GY, 50, "#9a8a8a", "#ffd890", 0.4)
    pix.outline(c.L, 0.3)


def t_frente(c): _frente(c, 3)


# ------------------------------------------------------------------------------------------------ LAZER (patio com torii)
def l_longe(c): _ceu(c)


def l_fundo(c):
    for x, w, a in ((120, 90, 4), (600, 100, 5)):
        pagode(c, x, 346, w, a, VERM, "#2a2a3a", "#e0b050", 40)
    arvore(c, 330, 346, 200, "cerejeira", "#4a3228", "#f0a0b8", "#ffc8d8", seed=5)
    torii(c, 440, 346, 120, 150, VERM, "#20202a")


def l_chao(c):
    chaos.piso_nuvem(c, "#f0d0d8", "#a8709a", seed=5, rim="#fff0ec")
    chaos.pedras_caminho(c, 410, 30, 990, 60, "#c8b8c0", seed=3)


def l_meio(c):
    torii(c, 512, GY + 4, 190, 210, VERM, "#20202a")
    ponte_arco(c, 640, 960, GY + 6, 26, VERM, True, "#6a3a28")
    arvore(c, 120, GY + 4, 260, "cerejeira", "#4a3228", "#f0a0b8", "#ffc8d8", seed=7)
    lanterna_pedra(c, 330, GY, 52, "#9a8a8a", "#ffd890", 0.45)
    lanterna_pedra(c, 700, GY, 52, "#9a8a8a", "#ffd890", 0.45)
    sino_templo(c, 880, GY - 90, 16, "#e0b050")
    pix.outline(c.L, 0.3)


def l_frente(c): _frente(c, 4)


# ------------------------------------------------------------------------------------------------ CASA (quarto tatame)
def c_longe(c): _ceu(c)


def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#4a2a20", larg=26, seed=9)
    arq.janela(c, 380, 60, 270, 150, estilo="redonda", cor="#7a3a28", vidro="#ffb890")
    for x in (30, 270, 740):
        arq.pilastra(c, x, 0, 345, 14, cor="#9a2a2a")
    arq.rodape(c, 322, 345, "#3a1a14")
    arq.viga_teto(c, h=16, cor="#3a1a14", passo=128, larg=10)
    lanterna_papel(c, 200, 70, 11, "#ffcf80", fio=70, forca=0.45)
    lanterna_papel(c, 650, 70, 11, "#ffcf80", fio=70, forca=0.45)


def c_chao(c):
    chaos.tabuas(c, "#c8b070", seed=6, tile=300)
    c.L.paint(rect(180, 372, 850, 436), hx("#a89458"), ld=(0, -1), tones=3, grain=0.3, seed=3)
    c.L.fill(rect(180, 372, 850, 374), hx("#8a1a2a")); c.L.fill(rect(180, 434, 850, 436), hx("#8a1a2a"))


def c_meio(c):
    cama(c, 240, GY + 4, 150, estrutura="#6a3a28", colcha="#c0404a", travesseiro="#fff0e0", altura=26, dossel=False)
    mesa(c, 560, GY, w=110, h=26, tampo="#6a3a28", perna="#4a2418")
    jarra(c, 560, GY - 26, 18, "#6a8aa0")
    pedestal(c, 760, GY, 44, 22, "#8a7a8a"); sino_templo(c, 760, GY - 52, 12, "#e0b050")
    bau(c, 880, GY + 2, 42, 26, cor="#6a3a28", metal="#e0b050")
    lanterna_pedra(c, 970, GY, 50, "#9a8a8a", "#ffd890", 0.4)
    arvore(c, 90, GY, 70, "copa", "#4a3228", "#5a9a4a", "#7ac060", seed=4)
    pix.outline(c.L, 0.3)


def c_frente(c): _frente(c, 5)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c): _ceu(c)


def m_fundo(c):
    for x, w, a in ((100, 100, 4), (560, 90, 3)):
        pagode(c, x, 346, w, a, VERM, "#2a2a3a", "#e0b050", 40)
    arvore(c, 340, 346, 190, "cerejeira", "#4a3228", "#f0a0b8", "#ffc8d8", seed=8)
    for x in (30, 270, 510, 740):
        c.L.paint(rect(x - 8, 0, x + 8, 345), hexa(VERM), ld=(-0.8, 0), tones=4, grain=0.3, seed=x)
    arq.viga_teto(c, h=22, cor="#3a1a14", passo=128, larg=10)
    arq.rodape(c, 322, 345, "#4a2418")
    estandarte(c, 140, 26, 22, 80, VERM, "#e0b050", "sol"); estandarte(c, 600, 26, 22, 80, VERM, "#e0b050", "sol")
    for x in (240, 520):
        lanterna_papel(c, x, 80, 12, "#ffcf80", fio=80, forca=0.45)


def m_chao(c):
    chaos.tabuas(c, "#b08a58", seed=7, tile=300)
    D2.tapete_tema(c, kind="escama", y0=346, y1=420, x0=210, x1=830, cor="#8a1a2a", borda="#e0b050", faixa="#c04a4a", losango=("#e0b050", "#5a1018"), brilho="#ffd0a0")


def m_meio(c):
    ty = mesa(c, 520, GY + 4, w=320, h=26, tampo="#6a3a28", perna="#4a2418", toalha="#8a1a2a")
    for x in (430, 490, 560, 620):
        tigela(c, x, ty + 1, 16, "#f0e8e0", "#e8c870")
    for x in (400, 460, 600, 650):
        jarra(c, x, ty + 2, 12, "#6a8aa0")
    assado(c, 520, ty + 1, 30, "#a85a2a", False)
    pao(c, 480, ty + 3, 12)
    lanterna_pedra(c, 330, GY, 50, "#9a8a8a", "#ffd890", 0.4); lanterna_pedra(c, 720, GY, 50, "#9a8a8a", "#ffd890", 0.4)
    barril(c, 90, GY + 2, 30, 40, "#6a3a28")
    arvore(c, 920, GY, 80, "copa", "#4a3228", "#5a9a4a", "#7ac060", seed=6)
    pix.outline(c.L, 0.3)


def m_frente(c): _frente(c, 6)


_CEU = ("#4A3A8A", "#F8C8B0")
def _pet(seed): return emissor("FOLHA", 16, 0, 0, 1024, 220, "#F0A0B8", "#FFC8D8", tam=2.0, periodo=10, frente=True)
# ------------------------------------------------------------------------------------------------ CAPRICHO (rodada 2)
_FU = dict(a="#e0b050", b="#7a1a1a", fundo="#4a1a14")
_OURO = "#e0b050"


def t_fundo_x(c):
    D2.friso(c, 20, 44, "escama", **_FU)
    for x in (170, 386, 626):
        lanterna_papel(c, x, 112, 12, "#ffcf70", fio=112)
    D2.tapecaria(c, 236, 80, 28, 130, cor="#7a1a1a", trim=_OURO, kind="nuvem")
    D2.tapecaria(c, 476, 80, 28, 130, cor="#7a1a1a", trim=_OURO, kind="sol")
    D2.tapecaria(c, 716, 80, 22, 120, cor="#7a1a1a", trim=_OURO, kind="escama")
    D2.manchar(c, 322, 345, "#1a0a08", 0.3, seed=3, lum_max=140)
    D2.pontos_luz(c, 24, 20, 330, "#ffe8c0", 0.25, seed=3)


def t_meio_x(c):
    D2.vaso_planta(c, 40, GY, 32, cor="#3a5a8a", folha="#3a7a2a", folha2="#6ab04a", flor="#ff9ac0")
    D2.item(c, "pena", 350, GY - 22); D2.caneca(c, 190, GY - 22, "#e8e0d0"); D2.papeis(c, 160, GY - 22, 2, seed=1)
    D2.item(c, "vaso", 450, GY, 1, cor="#3a5a8a")
    D2.caixote(c, 900, GY, 32, 22, cor="#6a3a28"); D2.saco(c, 936, GY, 22, 22, cor="#e8dcc0")
    D2.ferramenta(c, 986, GY, "espada")
    D2.moedas_soltas(c, 740, GY + 8, 4, 1)
    lanterna_pedra(c, 830, GY, 38, cor="#c8c0b0", luz_cor="#ffcf80", forca=0.35)


def t_chao_x(c):
    D2.desgaste_piso(c, cor="#2a1008", k=0.25, seed=3, pedrinhas="#c8b090", n_pedras=8, rach="#4a2418")


def t_frente_x(c):
    D2.moldura_frente(c, "galhos", seed=3, cor="#7a2a4a", cor2="#d8708f")


def l_fundo_x(c):
    ceus.torres(c, [(40, 26, 90, "ponta"), (110, 24, 60, "plana"), (640, 28, 100, "ponta"), (700, 24, 70, "plana")], 300, "#c8809a", "#a86a8a", janelas="#ffe0a0")
    D2.pontos_luz(c, 26, 80, 300, "#fff0d8", 0.3, seed=3)
    for x in (120, 360, 600):
        carpa_koi(c, x, 330, "#ff7a3a", 1)


def l_meio_x(c):
    D2.vaso_planta(c, 150, GY, 30, cor="#3a5a8a", folha="#3a7a2a", folha2="#6ab04a", flor="#ff9ac0")
    D2.flores_chao(c, 330, GY + 6, ("#ff9ac0", "#ffffff"), 6, seed=2); D2.flores_chao(c, 880, GY + 6, ("#ff9ac0", "#ffe0e8"), 6, seed=3)
    sino_templo(c, 960, GY - 60, 14); D2.pedras_soltas(c, 590, GY + 6, 3, "#c8c0b8", 2)
    lanterna_pedra(c, 220, GY, 40, cor="#c8c0b0", luz_cor="#ffcf80", forca=0.35)
    D2.item(c, "vaso", 770, GY, 2, cor="#3a5a8a"); D2.item(c, "caneca", 800, GY, 1, cor="#e8e0d0")
    D2.cesta(c, 90, GY, 24, 16, conteudo=["#ff9ac0", "#ffffff"])
    D2.tapete_redondo(c, 700, GY + 18, 56, 8, cor="#b02a2a", borda=_OURO)


def l_chao_x(c):
    rng = np.random.default_rng(5)
    for _ in range(30):
        x, y = rng.uniform(10, 1010), rng.uniform(YH + 12, 440)
        c.L.fill(ell(x, y, 2, 1), (255, 200, 216))


def l_frente_x(c):
    D2.moldura_frente(c, "galhos", seed=4, cor="#7a2a4a", cor2="#d8708f")


def c_fundo_x(c):
    D2.friso(c, 296, 312, "escama", **_FU)
    D2.tapecaria(c, 40, 60, 50, 150, cor="#7a1a1a", trim=_OURO, kind="nuvem")
    D2.quadro(c, 130, 70, 56, 44, moldura="#3a1a14", tela="#e8dcc0", kind="montanha", cor="#2a2a3a")
    D2.prateleira(c, 130, 160, 70, madeira="#3a1a14", itens=("vaso", "caneca", "livros"), seed=3)
    D2.tapecaria(c, 580, 50, 40, 130, cor="#7a1a1a", trim=_OURO, kind="sol")
    D2.quadro(c, 650, 80, 50, 40, moldura="#3a1a14", tela="#e8dcc0", kind="onda", cor="#2a4a6a")
    D2.prateleira(c, 640, 170, 70, madeira="#3a1a14", itens=("vela", "frasco", "pergaminho"), seed=6)
    D2.relogio_parede(c, 300, 40, 13, cor=_OURO)
    D2.manchar(c, 0, 345, "#1a0a08", 0.3, seed=5, lum_max=140)
    D2.pontos_luz(c, 24, 20, 330, "#ffe8c0", 0.25, seed=5)


def c_meio_x(c):
    D2.vaso_planta(c, 330, GY, 28, cor="#3a5a8a", folha="#3a7a2a", folha2="#6ab04a", flor="#ff9ac0")
    D2.item(c, "vela", 700, GY, 1); D2.caneca(c, 730, GY, "#e8e0d0")
    rack_armas(c, 820, GY, 70, 60)
    D2.saco(c, 960, GY, 24, 26, cor="#e8dcc0")
    D2.tapete_redondo(c, 560, GY + 20, 60, 8, cor="#7a1a1a", borda=_OURO)
    D2.pedras_soltas(c, 120, GY + 8, 2, "#c8c0b8", 3)
    D2.cesta(c, 420, GY, 24, 16, conteudo=["#e8dcc0", "#ff9ac0"])


def c_chao_x(c):
    D2.desgaste_piso(c, cor="#2a1008", k=0.25, seed=7, pedrinhas="#c8b090", n_pedras=6, rach="#4a2418")


def c_frente_x(c):
    D2.moldura_frente(c, "galhos", seed=5, cor="#7a2a4a", cor2="#d8708f")


def m_fundo_x(c):
    for x in (110, 300, 480, 650):
        lanterna_papel(c, x, 90 + (x % 3) * 12, 11, "#ffcf70", fio=90 + (x % 3) * 12)
    D2.friso(c, 8, 30, "nuvem", **_FU)
    D2.pontos_luz(c, 28, 20, 330, "#ffe8c0", 0.25, seed=8)


def m_meio_x(c):
    D2.vaso_planta(c, 90, GY, 30, cor="#3a5a8a", folha="#3a7a2a", folha2="#6ab04a", flor="#ff9ac0")
    D2.cesta(c, 860, GY, 26, 16, conteudo=["#e8dcc0", "#ff9ac0", "#e0b050"])
    D2.item(c, "vaso", 905, GY, 2, cor="#3a5a8a"); D2.saco(c, 950, GY, 22, 24, cor="#e8dcc0")
    D2.item(c, "caneca", 300, GY + 2, 1, cor="#e8e0d0"); D2.item(c, "vela", 740, GY + 2, 2)
    D2.pedras_soltas(c, 220, GY + 8, 2, "#c8c0b8", 4)
    D2.balde(c, 990, GY, 18, 16, cor="#8a5a3a", agua="#7fb8ff")


def m_chao_x(c):
    D2.desgaste_piso(c, cor="#2a1008", k=0.25, seed=9, pedrinhas="#c8b090", n_pedras=8, rach="#4a2418")


def m_frente_x(c):
    D2.moldura_frente(c, "galhos", seed=6, cor="#7a2a4a", cor2="#d8708f")


t_fundo = D2.mais(t_fundo, t_fundo_x); t_meio = D2.mais(t_meio, t_meio_x, outline=True); t_chao = D2.mais(t_chao, t_chao_x); t_frente = D2.mais(t_frente, t_frente_x)
l_fundo = D2.mais(l_fundo, l_fundo_x); l_meio = D2.mais(l_meio, l_meio_x, outline=True); l_chao = D2.mais(l_chao, l_chao_x); l_frente = D2.mais(l_frente, l_frente_x)
c_fundo = D2.mais(c_fundo, c_fundo_x); c_meio = D2.mais(c_meio, c_meio_x, outline=True); c_chao = D2.mais(c_chao, c_chao_x); c_frente = D2.mais(c_frente, c_frente_x)
m_fundo = D2.mais(m_fundo, m_fundo_x); m_meio = D2.mais(m_meio, m_meio_x, outline=True); m_chao = D2.mais(m_chao, m_chao_x); m_frente = D2.mais(m_frente, m_frente_x)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_CEU, luz=("#FFD0A0", "#2A1030"),
                    emissores=[emissor("BRILHO", 30, 0, 40, 1024, 370, "#FFE0C0", tam=1.4, periodo=5), _pet(1)],
                    vivos=[vivo("NUVENS", "LONGE", 0, 320, a=512, b=90, cor="#FFE8E0", n=4, alfa=0.8, seed=5, periodo=40)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_CEU, luz=("#FFD0A0", "#2A1030"),
                 emissores=[emissor("BRILHO", 40, 0, 40, 1024, 380, "#FFE0C0", tam=1.4, periodo=5), _pet(2),
                            emissor("FOLHA", 12, 0, 0, 1024, 300, "#F0A0B8", "#FFC8D8", tam=2.2, periodo=12)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 300, a=512, b=110, cor="#FFE8E0", n=5, alfa=0.85, seed=2, periodo=35),
                        vivo("PASSAROS", "LONGE", 0, 100, a=3.0, b=110, cor="#4A2A4A", n=4, alfa=1.0, seed=4),
                        vivo("SOBE", "MEIO", 0, 160, a=1024, b=240, cor="#FFD0A0", cor2="#FFFFFF", n=16, alfa=0.6, seed=5, periodo=8, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_CEU, luz=("#FFD0A0", "#2A1030"),
                emissores=[emissor("BRILHO", 26, 0, 40, 1024, 370, "#FFE0C0", tam=1.4, periodo=5), _pet(3)],
                vivos=[vivo("NUVENS", "LONGE", 0, 320, a=512, b=90, cor="#FFE8E0", n=3, alfa=0.8, seed=6, periodo=40)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_CEU, luz=("#FFD0A0", "#2A1030"),
                 emissores=[emissor("BRILHO", 26, 0, 40, 1024, 370, "#FFE0C0", tam=1.4, periodo=5), _pet(4)],
                 vivos=[vivo("COLUNA", "MEIO", 520, 330, a=70, b=10, cor="#FFF0E8", n=5, alfa=0.18, seed=6, periodo=4.8),
                        vivo("NUVENS", "LONGE", 0, 320, a=512, b=90, cor="#FFE8E0", n=3, alfa=0.8, seed=7, periodo=40)]),
}


# EXTRA_VIVOS (capricho): garante 3+ elementos vivos por ambiente
for _k, _a in AMBIENTES.items():
    _n = len(_a.vivos)
    if _n < 3:
        _a.vivos.append(vivo("SOBE", "MEIO", 0, 150, a=1024, b=230, cor="#FFF0C0", cor2="#FFFFFF", n=14, alfa=0.55, seed=31, periodo=9, plus=True))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("PASSAROS", "LONGE", 0, 90, a=3.0, b=110, cor="#303040", n=3, alfa=1.0, seed=41))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("FEIXE", "FUNDO", 380, 0, a=60, b=330, cor="#FFF0C0", n=1, alfa=0.2, seed=51))
