"""Tema DRAGAO SAFIRA: palacio celestial azul e dourado sobre nuvens.  Trabalho = sala do trono-escritorio; Lazer = terraco nas nuvens com
fonte; Casa = camara real com janelao; Comer = salao de banquete dourado."""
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

NOME = "Dragão Safira"
PAL = dict(pedra="#2a4aa0", pedra_claro="#6a8ae0", piso="#8aaaf0", madeira="#3a3a7a", metal="#d8b04a", ouro="#d8b04a",
           luz="#cfe0ff", luz2="#ffe8a0", tecido="#1e3a9a", neblina="#a8c8ff", folha="#5a8ae0")
AZ = "#2a4aa0"; OU = "#d8b04a"


def _ceu(c, sol=True):
    ceus.degrade(c, [(0, "#0e2a78"), (150, "#2a5ac8"), (290, "#7aa8f0"), (380, "#ffe0a0"), (448, "#a8c8ff")])
    ceus.estrelas(c, 60, 140, ("#ffffff", "#cfe0ff"), grandes=2)
    if sol:
        c.L.glow(300, 340, 150, hexa("#fff0b0"), 0.5, ry=70)
    ceus.nuvens(c, [(80, 330, 120, 30, "#fff4e0"), (260, 360, 150, 34, "#ffffff"), (440, 320, 110, 28, "#fff4e0")], seed=2)
    ceus.torres(c, [(30, 20, 120, "cupula"), (80, 28, 160, "ponta"), (330, 24, 140, "cupula"), (390, 18, 110, "ponta"), (440, 30, 150, "cupula")], 396, "#a8c0f0", "#d8b04a", janelas="#fff0b0")
    ceus.nuvens(c, [(120, 410, 160, 36, "#ffffff"), (380, 420, 190, 40, "#f4f0ff")], seed=9)


def _nuv_frente(c, seed=4):
    rng = np.random.default_rng(seed)
    for x in (80, 380, 700, 980, 1220):
        ceus.nuvem(c, x, 450 + rng.uniform(-6, 10), rng.uniform(110, 180), 34, "#f4f0ff", seed=int(x))
    for x in (40, 1240):
        coluna_marmore(c, x, 0, 440, 40, "#dce8ff", OU)
    for _ in range(24):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(20, 430), rng.uniform(3, 7), hx("#fff0b0"), rng.uniform(0.12, 0.3))


def _sala_fundo(c, janelas=True):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2a4ab0", "#1a3088", seed=5, ruido=0.7, listras=8)
    for x in (30, 240, 450, 660):
        coluna_marmore(c, x, 0, 345, 26, "#dce8ff", OU)
    if janelas:
        for x in (110, 340, 560):
            arco_dourado(c, x, 345, 90, 250)
    arq.rodape(c, 322, 345, "#e8f0ff")
    for x in (95, 575):
        estandarte(c, x - 11, 22, 22, 90, "#1e3a9a", OU, "lua")


# ------------------------------------------------------------------------------------------------ TRABALHO
def t_longe(c): _ceu(c)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#2a4ab0", "#1a3088", seed=5, ruido=0.7, listras=8)
    for x in (30, 240, 450, 660):
        coluna_marmore(c, x, 0, 345, 26, "#dce8ff", OU)
    arq.janela(c, 60, 50, 290, 120, estilo="arco", cor="#d8b04a", vidro="#7aa8f0")
    arq.janela(c, 520, 50, 290, 120, estilo="arco", cor="#d8b04a", vidro="#7aa8f0")
    arco_dourado(c, 384, 345, 120, 270, interior="#2c56b4")
    _vista_arco(c, 384, 345, 120, 270)
    estandarte(c, 180, 22, 22, 90, "#1e3a9a", OU, "lua"); estandarte(c, 600, 22, 22, 90, "#1e3a9a", OU, "lua")
    arq.rodape(c, 322, 345, "#e8f0ff")


def t_chao(c):
    chaos.lajes(c, "#cfdcff", tile=92, seed=5, haze=("#8aaaf0", 0.4, 60))
    D2.tapete_tema(c, kind="nuvem", cor="#1e3a9a", borda="#d8b04a", faixa="#5a7ae0", losango=("#d8b04a", "#12288a"), franjas="#ffe8a0", brilho="#cfe0ff")


def t_meio(c):
    ty = mesa(c, 270, GY, w=190, h=38, tampo="#d8dcf0", perna="#9aaad8", toalha="#1e3a9a")
    livro_aberto(c, 270, ty - 2, 44, luz="#ffe8a0", forca=0.4)
    pilha_livros(c, 210, ty + 2, 3, 24, seed=2)
    pergaminho(c, 330, ty - 2, 24)
    cadeira(c, 390, GY + 2, -1, "#d8b04a", 70)
    balanca(c, 560, GY, 70, "#d8b04a", "#d8b04a")
    orbe(c, 700, GY - 56, 12, "#7aa8ff", pedestal="#9aaad8", yb=GY)
    esfera_armilar(c, 820, GY, r=24, aneis="#d8b04a", nucleo="#7aa8ff", haste="#d8b04a")
    candelabro(c, 100, GY, 70, ouro="#d8b04a"); candelabro(c, 950, GY, 70, ouro="#d8b04a")
    pix.outline(c.L, 0.3)


def t_frente(c): _nuv_frente(c, 3)


# ------------------------------------------------------------------------------------------------ LAZER (terraco)
def l_longe(c): _ceu(c)


def l_fundo(c):
    for (x, y, r) in ((110, 260, 90), (330, 300, 120), (560, 270, 100), (700, 310, 80)):
        nuvem_prop(c, x, y, r, "#ffffff", "#9aaae0")
    for x in (200, 520):
        coluna_marmore(c, x, 160, 345, 22, "#dce8ff", OU)
    c.L.paint(rect(180, 140, 560, 162), hx("#dce8ff"), ld=(0, -1), tones=4)
    c.L.paint(rect(176, 134, 564, 142), hx("#d8b04a"), ld=(0, -1), tones=3)


def l_chao(c):
    chaos.piso_nuvem(c, "#d8e0ff", "#6a7ac8", seed=3, rim="#f4f0ff")


def l_meio(c):
    fonte_agua(c, 512, GY, 44, "#dce8ff", "#7fb8ff")
    for x in (240, 800):
        coluna_marmore(c, x, 180, GY + 6, 26, "#dce8ff", OU)
    banco(c, 380, GY, 80, "#dce8ff"); banco(c, 660, GY, 80, "#dce8ff")
    candelabro(c, 110, GY, 70, ouro="#d8b04a"); candelabro(c, 930, GY, 70, ouro="#d8b04a")
    estrela_chao(c, 600, GY + 18, 5, "#ffe8a0"); estrela_chao(c, 440, GY + 24, 4, "#ffe8a0")
    pix.outline(c.L, 0.3)


def l_frente(c): _nuv_frente(c, 4)


# ------------------------------------------------------------------------------------------------ CASA
def c_longe(c): _ceu(c)


def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#2a4ab0", "#1a3088", seed=6, ruido=0.7, listras=8)
    for x in (30, 360, 740):
        coluna_marmore(c, x, 0, 345, 26, "#dce8ff", OU)
    arq.janela(c, 130, 40, 290, 190, estilo="arco", cor="#d8b04a", vidro="#7aa8f0")
    arq.rodape(c, 322, 345, "#e8f0ff")
    lustre(c, 560, 36, 32, "#d8b04a", "#ffe8a0", 5, corrente_alt=36, forca=0.3)


def c_chao(c):
    chaos.lajes(c, "#cfdcff", tile=92, seed=7, haze=("#8aaaf0", 0.4, 60))
    D2.tapete_tema(c, kind="nuvem", y0=346, y1=420, x0=200, x1=830, cor="#1e3a9a", borda="#d8b04a", faixa="#5a7ae0", losango=("#d8b04a", "#12288a"), brilho="#cfe0ff")


def c_meio(c):
    cama(c, 220, GY + 4, 170, estrutura="#d8b04a", colcha="#2a4ab0", travesseiro="#f4f8ff", altura=46, dossel=True)
    bau(c, 520, GY + 2, 44, 28, cor="#2a4ab0", metal="#d8b04a")
    pedestal(c, 660, GY, 44, 26, cor="#cfdcff")
    orbe(c, 660, GY - 56, 10, "#7aa8ff")
    cristal_flutuante(c, 800, GY - 60, 34, "#7aa8ff")
    candelabro(c, 920, GY, 76, ouro="#d8b04a")
    pix.outline(c.L, 0.3)


def c_frente(c): _nuv_frente(c, 5)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c): _ceu(c)


def m_fundo(c):
    _sala_fundo(c)
    lustre(c, 250, 36, 32, "#d8b04a", "#ffe8a0", 5, corrente_alt=36, forca=0.3)
    lustre(c, 520, 36, 32, "#d8b04a", "#ffe8a0", 5, corrente_alt=36, forca=0.3)


def m_chao(c):
    chaos.lajes(c, "#cfdcff", tile=92, seed=9, haze=("#8aaaf0", 0.4, 60))
    D2.tapete_tema(c, kind="nuvem", y0=346, y1=420, x0=210, x1=830, cor="#1e3a9a", borda="#d8b04a", faixa="#5a7ae0", losango=("#d8b04a", "#12288a"), brilho="#cfe0ff")


def m_meio(c):
    ty = mesa(c, 520, GY + 4, w=320, h=40, tampo="#e8f0ff", perna="#9aaad8", toalha="#1e3a9a")
    for x in (430, 490, 560, 620):
        prato(c, x, ty + 1, 18, "#e8c060", "#f4f8ff")
    for x in (400, 460, 600, 650):
        calice(c, x, ty + 1, "#d8b04a", "#4a6ae0")
    for x in (450, 540, 590):
        fruta(c, x, ty + 3, 4, "#7ab8ff", "#4a8a6a")
    candelabro(c, 520, ty + 2, 52, ouro="#d8b04a"); candelabro(c, 360, ty + 2, 52, ouro="#d8b04a"); candelabro(c, 680, ty + 2, 52, ouro="#d8b04a")
    cadeira(c, 330, GY + 4, 1, "#d8b04a"); cadeira(c, 710, GY + 4, -1, "#d8b04a")
    barril(c, 90, GY + 2, 30, 40, "#9aaad8")
    pedestal(c, 900, GY, 44, 26, cor="#cfdcff"); orbe(c, 900, GY - 56, 10, "#7aa8ff")
    pix.outline(c.L, 0.3)


def m_frente(c): _nuv_frente(c, 6)


# ------------------------------------------------------------------------------------------------ CAPRICHO (rodada 2)
def _vista_arco(c, x, yb, w, h):
    """Vista noturna dentro do arco: ceu fundo, estrelas, nuvens e torre distante (arco central menos claro)."""
    L = c.L
    hole = rect(x - w / 2 + 12, yb - h + w / 2, x + w / 2 - 12, yb) | ell(x, yb - h + w / 2, w / 2 - 12, w / 2 - 12)
    L.paint_v(hole, hx("#0e2a78"), hx("#4a7ad0"), y0=int(yb - h), y1=int(yb))
    rng = np.random.default_rng(7)
    for _ in range(16):
        px, py = x + rng.uniform(-40, 40), yb - h + 30 + rng.uniform(0, h * 0.55)
        L.fill(rect(px, py, px + 1, py + 1) & hole, hx("#ffffff"))
    for (dx, dy, rw) in ((-20, 70, 34), (18, 40, 28), (0, 14, 44)):
        L.fill(ell(x + dx, yb - dy, rw, 9) & hole, hx("#d8e6ff"))
    L.fill(poly([(x - 6, yb - 40), (x - 6, yb - 70), (x, yb - 84), (x + 6, yb - 70), (x + 6, yb - 40)]) & hole, hx("#3a5aa8"))
    L.glow(x, yb - 130, 70, hx("#7aa8ff"), 0.18, ry=100)


def _az_frisos(c, y=300):
    D2.friso(c, y, y + 16, "estrela", a="#d8b04a", b="#1e3a9a", fundo="#14287a")


def t_fundo_x(c):
    _az_frisos(c, 292)
    D2.quadro(c, 262, 70, 50, 38, moldura="#d8b04a", tela="#14287a", kind="estrela", cor="#ffe8a0")
    D2.quadro(c, 466, 62, 44, 56, moldura="#d8b04a", tela="#1a3490", kind="lua", cor="#fff0b0")
    D2.escudo_armas(c, 212, 130, cor="#1e3a9a", aco="#cfdcff", ouro="#d8b04a", kind="lua")
    D2.tapecaria(c, 690, 40, 58, 120, cor="#1e3a9a", trim="#d8b04a", kind="estrela")
    D2.relogio_parede(c, 212, 44, 14, cor="#d8b04a")
    D2.prateleira(c, 262, 190, 56, madeira="#cfdcff", itens=("livros", "frasco", "ampulheta"), seed=3)
    D2.prateleira(c, 468, 200, 46, madeira="#cfdcff", itens=("pergaminho", "bola"), seed=5)
    D2.manchar(c, 0, 345, "#0a1448", 0.35, seed=3, lum_max=120)
    D2.pontos_luz(c, 26, 20, 330, "#fff0b0", 0.25, seed=4)


def t_meio_x(c):
    D2.caneca(c, 236, GY - 38, "#d8b04a")
    D2.papeis(c, 322, GY - 38, 3, seed=2)
    D2.vaso_planta(c, 168, GY, 30, cor="#cfdcff", folha="#3a7ac8", folha2="#7ab8ff", flor="#ffe8a0")
    D2.caixote(c, 880, GY, 34, 24, cor="#8a9ad0", conteudo=["#e8f0ff"])
    D2.item(c, "pergaminho", 872, GY - 24)
    D2.vaso_planta(c, 990, GY, 28, cor="#cfdcff", folha="#3a7ac8", folha2="#7ab8ff")
    D2.tocha_chao(c, 440, GY, 36, cor_luz="#ffe8a0", haste="#d8b04a", forca=0.4)
    D2.moedas_soltas(c, 760, GY + 2, 5, seed=2)


def t_chao_x(c):
    D2.desgaste_piso(c, cor="#1a2a70", k=0.25, seed=5, pedrinhas="#9aaad8", n_pedras=10, rach="#6a7ac0")


def t_frente_x(c):
    D2.moldura_frente(c, "cortina", seed=3, cor="#0e1c5a", cor2="#2a4ab0", extra="#d8b04a")


def l_fundo_x(c):
    L = c.L
    nuvem_prop(c, 70, 120, 50, "#ffffff", "#9aaae0"); nuvem_prop(c, 690, 90, 56, "#ffffff", "#9aaae0")
    for x, h in ((70, 70), (120, 100), (610, 90), (690, 60)):
        c.L.paint(poly([(x - 14, 300), (x - 14, 300 - h), (x, 300 - h - 20), (x + 14, 300 - h), (x + 14, 300)]), hx("#cfdcff"), ld=(-0.7, -0.4), tones=3)
        L.fill(ell(x, 300 - h - 20, 3, 8), hx("#d8b04a"))
    D2.friso(c, 150, 162, "nuvem", a="#d8b04a", b="#dce8ff", fundo="#cfdcff", x0=180, x1=590, passo=30)
    for x in (230, 330, 430, 530):
        D2.item(c, "vaso", x, 140, 3 + x)
    c.ilumina(384, 100, 80, "#fff0b0", 0.3, "PULSO", glow=0.2)


def l_meio_x(c):
    D2.vaso_planta(c, 150, GY, 30, cor="#cfdcff", folha="#3a9ac8", folha2="#8adcff", flor="#ffe8a0")
    D2.vaso_planta(c, 870, GY, 30, cor="#cfdcff", folha="#3a9ac8", folha2="#8adcff", flor="#ff9ac0")
    D2.item(c, "pergaminho", 300, GY - 8); D2.caneca(c, 740, GY - 8, "#d8b04a")
    D2.pedras_soltas(c, 600, GY + 6, 3, "#cfdcff", 2)
    for x in (320, 700):
        D2.item(c, "vela", x, GY + 2, 1)
    D2.moedas_soltas(c, 540, GY + 14, 4, 5)


def l_chao_x(c):
    D2.tapete_redondo(c, 512, 410, 150, 14, cor="#1e3a9a", borda="#d8b04a")
    for x in (420, 512, 604):
        D2.motivo(c, "estrela", x, 410, 7, "#ffe8a0", "#1e3a9a")
    D2.desgaste_piso(c, cor="#4a5ab0", k=0.18, seed=3, pedrinhas="#ffffff", n_pedras=6, rach="#8a9ad8", n_rach=4)


def l_frente_x(c):
    D2.moldura_frente(c, "estrelas", seed=4, cor="#cfdcff", cor2="#9ab0e8", extra="#ffe8a0")


def c_fundo_x(c):
    _az_frisos(c, 292)
    D2.quadro(c, 40, 80, 56, 44, moldura="#d8b04a", tela="#14287a", kind="lua", cor="#fff0b0")
    D2.tapecaria(c, 560, 36, 60, 130, cor="#1e3a9a", trim="#d8b04a", kind="lua")
    D2.tapecaria(c, 690, 50, 50, 110, cor="#2a4ab0", trim="#d8b04a", kind="estrela")
    D2.prateleira(c, 410, 150, 90, madeira="#cfdcff", itens=("livros", "vaso", "vela", "frasco"), seed=7)
    D2.prateleira(c, 420, 230, 80, madeira="#cfdcff", itens=("ampulheta", "livros", "caneca"), seed=9)
    D2.manchar(c, 0, 345, "#0a1448", 0.3, seed=6, lum_max=120)
    D2.pontos_luz(c, 26, 20, 330, "#fff0b0", 0.25, seed=8)
    c.ilumina(215, 130, 120, "#cfe0ff", 0.4, "PULSO", prof=60, solar=True, glow=0.25)


def c_meio_x(c):
    D2.vaso_planta(c, 80, GY, 32, cor="#cfdcff", folha="#3a7ac8", folha2="#7ab8ff", flor="#ffe8a0")
    D2.item(c, "livros", 470, GY - 2, 4); D2.item(c, "frasco", 490, GY - 2, 3)
    D2.tapete_redondo(c, 600, GY + 18, 36, 7, cor="#2a4ab0", borda="#d8b04a")
    D2.tocha_chao(c, 740, GY, 36, cor_luz="#ffe8a0", haste="#d8b04a", forca=0.35)
    D2.caneca(c, 160, GY - 30, "#d8b04a"); D2.item(c, "vela", 190, GY - 30)
    D2.saco(c, 990, GY, 24, 26, cor="#e8dcb8")


def c_chao_x(c):
    D2.desgaste_piso(c, cor="#1a2a70", k=0.25, seed=6, pedrinhas="#9aaad8", n_pedras=8, rach="#6a7ac0")


def c_frente_x(c):
    D2.moldura_frente(c, "cortina", seed=5, cor="#0e1c5a", cor2="#2a4ab0", extra="#d8b04a")


def m_fundo_x(c):
    _az_frisos(c, 292)
    D2.escudo_armas(c, 192, 170, cor="#1e3a9a", aco="#cfdcff", ouro="#d8b04a", kind="estrela")
    D2.escudo_armas(c, 718, 170, cor="#1e3a9a", aco="#cfdcff", ouro="#d8b04a", kind="lua")
    D2.tapecaria(c, 394, 40, 40, 110, cor="#2a4ab0", trim="#d8b04a", kind="estrela")
    D2.prateleira(c, 676, 250, 70, madeira="#cfdcff", itens=("garrafa", "caneca", "vela"), seed=4)
    D2.quadro(c, 470, 150, 40, 30, moldura="#d8b04a", tela="#14287a", kind="onda", cor="#9ab8ff")
    D2.manchar(c, 0, 345, "#0a1448", 0.3, seed=8, lum_max=120)
    D2.pontos_luz(c, 24, 20, 330, "#fff0b0", 0.25, seed=9)


def m_meio_x(c):
    D2.item(c, "garrafa", 372, GY - 38, 2, cor="#2a5a9a"); D2.item(c, "garrafa", 660, GY - 38, 4, cor="#6a2a4a")
    D2.vaso_planta(c, 130, GY, 30, cor="#cfdcff", folha="#3a7ac8", folha2="#7ab8ff", flor="#ffe8a0")
    D2.cesta(c, 830, GY, 28, 18, conteudo=["#ff7a5a", "#7ab8ff", "#ffe060"])
    D2.balde(c, 960, GY, 20, 16, cor="#cfdcff", agua="#7fb8ff")
    D2.papeis(c, 250, GY + 6, 2, seed=3)


def m_chao_x(c):
    D2.desgaste_piso(c, cor="#1a2a70", k=0.22, seed=9, pedrinhas="#9aaad8", n_pedras=8, rach="#6a7ac0")


def m_frente_x(c):
    D2.moldura_frente(c, "cortina", seed=6, cor="#0e1c5a", cor2="#2a4ab0", extra="#d8b04a")


t_fundo = D2.mais(t_fundo, t_fundo_x); t_meio = D2.mais(t_meio, t_meio_x, outline=True); t_chao = D2.mais(t_chao, t_chao_x); t_frente = D2.mais(t_frente, t_frente_x)
l_fundo = D2.mais(l_fundo, l_fundo_x); l_meio = D2.mais(l_meio, l_meio_x, outline=True); l_chao = D2.mais(l_chao, l_chao_x); l_frente = D2.mais(l_frente, l_frente_x)
c_fundo = D2.mais(c_fundo, c_fundo_x); c_meio = D2.mais(c_meio, c_meio_x, outline=True); c_chao = D2.mais(c_chao, c_chao_x); c_frente = D2.mais(c_frente, c_frente_x)
m_fundo = D2.mais(m_fundo, m_fundo_x); m_meio = D2.mais(m_meio, m_meio_x, outline=True); m_chao = D2.mais(m_chao, m_chao_x); m_frente = D2.mais(m_frente, m_frente_x)


_CEU = ("#0E2A78", "#7AA8F0")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_CEU, luz=("#FFE8A0", "#0A1A50"),
                    emissores=[emissor("BRILHO", 50, 0, 40, 1024, 370, "#FFF0B0", tam=1.5, periodo=5),
                               emissor("BRILHO", 12, 0, 150, 1024, 448, "#CFE0FF", tam=4, periodo=8, frente=True, alfa=0.4)],
                    vivos=[vivo("NUVENS", "LONGE", 0, 330, a=512, b=100, cor="#FFFFFF", n=4, alfa=0.8, seed=5, periodo=40),
                           vivo("FEIXE", "FUNDO", 120, 50, a=60, b=290, cor="#FFF0B0", n=1, alfa=0.25, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_CEU, luz=("#FFE8A0", "#0A1A50"),
                 emissores=[emissor("BRILHO", 50, 0, 40, 1024, 380, "#FFF0B0", tam=1.5, periodo=5),
                            emissor("VAGALUME", 14, 24, 150, 1000, 380, "#FFF0B0", "#CFE0FF", tam=1.4, periodo=12, frente=True),
                            emissor("NUVEM", 6, -60, 380, 1100, 440, "#FFFFFF", "#CFE0FF", tam=1.0, periodo=26, alfa=0.35)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 300, a=512, b=120, cor="#FFFFFF", n=5, alfa=0.85, seed=2, periodo=35),
                        vivo("PASSAROS", "LONGE", 0, 100, a=3.0, b=120, cor="#FFFFFF", n=4, alfa=1.0, seed=4),
                        vivo("SOBE", "MEIO", 0, 160, a=1024, b=240, cor="#FFE8A0", cor2="#FFFFFF", n=20, alfa=0.7, seed=5, periodo=8, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_CEU, luz=("#FFE8A0", "#0A1A50"),
                emissores=[emissor("BRILHO", 40, 0, 40, 1024, 370, "#FFF0B0", tam=1.4, periodo=5)],
                vivos=[vivo("NUVENS", "LONGE", 0, 330, a=512, b=100, cor="#FFFFFF", n=4, alfa=0.8, seed=6, periodo=40),
                       vivo("CRISTAL", "MEIO", 760, 230, a=80, b=100, cor="#7AA8FF", cor2="#FFFFFF", n=5, alfa=1.0, seed=4, periodo=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_CEU, luz=("#FFE8A0", "#0A1A50"),
                 emissores=[emissor("BRILHO", 40, 0, 40, 1024, 370, "#FFF0B0", tam=1.4, periodo=5)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 330, a=512, b=100, cor="#FFFFFF", n=4, alfa=0.8, seed=7, periodo=40),
                        vivo("COLUNA", "MEIO", 520, 330, a=70, b=10, cor="#FFFFFF", n=5, alfa=0.16, seed=6, periodo=5)]),
}


# EXTRA_VIVOS (capricho): garante 3+ elementos vivos por ambiente
for _k, _a in AMBIENTES.items():
    _n = len(_a.vivos)
    if _n < 3:
        _a.vivos.append(vivo("SOBE", "MEIO", 0, 150, a=1024, b=230, cor="#A0C8FF", cor2="#FFFFFF", n=14, alfa=0.55, seed=31, periodo=9, plus=True))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("PASSAROS", "LONGE", 0, 90, a=3.0, b=110, cor="#303040", n=3, alfa=1.0, seed=41))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("FEIXE", "FUNDO", 380, 0, a=60, b=330, cor="#A0C8FF", n=1, alfa=0.2, seed=51))
