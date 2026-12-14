"""Tema DRAGAO DO TESOURO: caverna do tesouro, montanhas de ouro, cofre antigo.  Trabalho = sala de contagem; Lazer = caverna ampla com
montanhas de ouro e cachoeira de moedas; Casa = covil com cama de ouro e cofre; Comer = banquete sobre ouro."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, coins_pile
from mundo import YH
import props_dragoes_2 as D2

NOME = "Dragão do Tesouro"
PAL = dict(pedra="#4a3a3a", pedra_claro="#8a6a4a", piso="#5a4030", madeira="#5a3a22", metal="#6a6a7a", ouro="#e0b050",
           luz="#ffd070", luz2="#ffb040", tecido="#8a1e2e", neblina="#2a1a10")
OURO = "#ffb040"


def _caverna_longe(c, variante=0):
    ceus.degrade(c, [(0, "#0e0806"), (150, "#2a1a10"), (300, "#6a3c1a"), (400, "#c8802a"), (448, "#ffb040")])
    c.L.glow(256, 400, 260, hx("#ffb040"), 0.5, ry=120)
    ceus.silhueta(c, 330, 70, 32, "#5a3a22", "#3a2414", haze=0.35, haze_cor="#ffb040", seed=91 + variante, rim="#ffd070", rim_k=0.4)
    ceus.silhueta(c, 390, 50, 26, "#3a2414", "#241408", haze=0.2, haze_cor="#ffb040", seed=92 + variante)
    for _ in range(26):
        x = np.random.default_rng(variante + _).uniform(0, 512)
        y = np.random.default_rng(variante + _ + 50).uniform(250, 420)
        c.L.glow(x, y, 6, hx("#ffd070"), 0.4)


def _frente_tesouro(c, seed=2):
    rng = np.random.default_rng(seed)
    for sgn, x0 in ((1, -10), (-1, 1290)):
        pts = [(x0, 320), (x0 + sgn * 60, 330), (x0 + sgn * 110, 380), (x0 + sgn * 140, 448), (x0, 448)]
        c.L.paint(poly(pts), hx("#2a1a10"), ld=(0.6 * sgn, -0.8), tones=4, grain=0.4, seed=sgn + 5)
    for x in (90, 380, 700, 1010, 1200):
        h = rng.uniform(40, 100)
        c.L.paint(poly([(x - 14, 0), (x - 2, h), (x + 14, 0)]), hx("#2a1a10"), ld=(-0.5, -1), tones=3)
    montanha_ouro(c, 90, 452, 190, 50, seed=3, gemas=False); montanha_ouro(c, 1190, 452, 180, 46, seed=4, gemas=False)
    for _ in range(36):
        x = rng.uniform(0, 1280); y = rng.uniform(40, 440)
        c.L.glow(x, y, rng.uniform(3, 8), hx("#ffd070"), rng.uniform(0.12, 0.3))


# ------------------------------------------------------------------------------------------------ TRABALHO (contagem)
def t_longe(c):
    _caverna_longe(c, 0)


def t_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, cor="#5a4030", seed=21, estratos=10, brilho="#ffd070")
    for x in (60, 330, 600):
        arq.arco(c, x + 70, 335, 110, 200, cor="#8a6a4a", interior="#2a1a10", espessura=16)
    for x in (30, 260, 500, 730):
        arq.pilastra(c, x, 0, 345, 14, cor="#6a4a32")
    # cofres de parede (grades) e ouro nos arcos
    for x in (130, 400, 670):
        L.glow(x, 300, 60, hx("#ffb040"), 0.25)
        coins_pile(L, x, 338, 38, 14, seed=int(x))
    for x in (230, 500):
        arq.tocha_parede(c, x, 170, "#ffb040", 0.55, 42)
    estandarte(c, 214, 30, 22, 66, "#8a1e2e", "#e0b050", "sol")
    estandarte(c, 484, 30, 22, 66, "#8a1e2e", "#e0b050", "sol")
    arq.rodape(c, 322, 345, "#5a3a24")
    arq.teto_escuro(c, 80, 0.6)
    arq.viga_teto(c, h=16, cor="#3a2214", passo=128, larg=12)


def t_chao(c):
    chaos.lajes(c, "#6a5038", tile=92, seed=4, haze=("#2a1a10", 0.5, 60))
    D2.tapete_tema(c, kind="moeda", cor="#6a1a24", borda="#e0b050", faixa="#c89a3a", losango=("#e0b050", "#4a1018"), franjas="#e8c870", brilho="#ffd070")


def t_meio(c):
    L = c.L
    ty = mesa(c, 200, GY, w=170, h=40, tampo="#6a4a2a", perna="#3a2214")
    abaco(c, 160, ty + 2); pilha_livros(c, 240, ty + 2, 3, 26, seed=3)
    coins_pile(L, 200, ty - 2, 20, 8, seed=2)
    balanca(c, 420, GY, 66)
    mesa_t = mesa(c, 600, GY, w=150, h=38, tampo="#6a4a2a", perna="#3a2214")
    for k, x in enumerate((560, 590, 620, 650)):
        coins_pile(L, x, mesa_t, 11, 8 - k % 2, seed=k)
    livro_aberto(c, 600, mesa_t - 12, 36)
    armadura(c, 760, GY, 88)
    bau(c, 850, GY + 2, 44, 28, aberto=True)
    bau(c, 920, GY + 2, 36, 24)
    lingotes(c, 990, GY + 2, 6)
    coins_pile(L, 60, GY + 4, 52, 22, seed=5)
    braseiro(c, 340, GY, h=60, cor_luz="#ffb040")
    braseiro(c, 690, GY, h=50, cor_luz="#ffb040")
    pix.outline(L, 0.3)


def t_frente(c):
    _frente_tesouro(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER (montanhas de ouro)
def l_longe(c):
    _caverna_longe(c, 1)
    ceus.nebulosa(c, ["#ffb040"], 200, 420, seed=4, forca=0.25, escala=90)


def l_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, cor="#4a3428", seed=31, estratos=8, brilho="#ffd070")
    arq.teto_escuro(c, 100, 0.7)
    for x in (60, 190, 330, 480, 610, 720):
        estalactite(c, x, 0, 40 + (x % 5) * 14, 26, cor="#3a2820", seed=int(x))
    cachoeira_moedas(c, 384, 40, 330, 40)
    for (x, w, h) in ((100, 220, 120), (560, 260, 140)):
        montanha_ouro(c, x, 346, w, h, seed=int(x))
    for x in (230, 680):
        crystal_cluster(L, x, 346, 1.0, "#ffb040", glow=0.6, seed=int(x))


def l_chao(c):
    chaos.terreno(c, "#6a4a2e", "#3a2a1c", "terra", seed=8, amp=16, rim="#ffd070", pontos=("#ffd070", 260))
    chaos.poca(c, 700, 410, 200, 20, cor="#c88a20", brilho="#ffe08a", seed=3)


def l_meio(c):
    L = c.L
    left = poly([(0, 90), (36, 104), (72, 150), (104, 210), (130, 280), (150, 372), (0, 372)])
    L.paint(left, hx("#5a4030"), ld=(0.8, -0.5), tones=5, grain=0.5, seed=3)
    right = poly([(1024, 70), (990, 86), (950, 130), (920, 200), (900, 270), (886, 372), (1024, 372)])
    L.paint(right, hx("#5a4030"), ld=(-0.5, -0.8), tones=5, grain=0.5, seed=4)
    montanha_ouro(c, 240, GY + 6, 200, 90, seed=3)
    montanha_ouro(c, 800, GY + 6, 240, 110, seed=5)
    cranio_dragao(c, 470, GY + 4, 50, "#d8c8a8")
    bau(c, 560, GY + 2, 40, 26, aberto=True)
    coins_pile(L, 640, GY + 6, 40, 16, seed=7)
    crystal_cluster(L, 920, GY + 4, 1.0, "#e03a5a", glow=0.7, seed=3)
    armadura(c, 130, GY, 80)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente_tesouro(c, 6)


# ------------------------------------------------------------------------------------------------ CASA (covil)
def c_longe(c):
    _caverna_longe(c, 2)


def c_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, cor="#4a3228", seed=41, estratos=12, brilho="#ffd070")
    cofre_porta(c, 384, 345, 64)
    for x in (30, 220, 560, 735):
        estalactite(c, x, 0, 50 + (x % 4) * 16, 28, cor="#3a2820", seed=int(x))
    arq.teto_escuro(c, 100, 0.7)
    for x in (180, 590):
        arq.tocha_parede(c, x, 190, "#ffb040", 0.55, 42)
    for x, w, h in ((90, 150, 56), (680, 160, 60)):
        montanha_ouro(c, x, 346, w, h, seed=int(x), brilho=0.2)


def c_chao(c):
    chaos.lajes(c, "#6a5038", tile=92, seed=9, haze=("#2a1a10", 0.5, 60))
    m = ell(512, 398, 200, 34)
    c.L.paint(m, hx("#8a1e2e"), ld=(0, -1), tones=4, grain=0.35, seed=4)
    c.L.fill(ell(512, 398, 200, 34) & ~ell(512, 398, 192, 30), hx("#e0b050"))
    for k in range(7):
        c.L.fill(poly([(330 + k * 56, 398), (344 + k * 56, 390), (358 + k * 56, 398), (344 + k * 56, 406)]), hx("#e0b050"))
    c.L.glow(512, 398, 200, hx("#ffb040"), 0.1, ry=36)


def c_meio(c):
    L = c.L
    montanha_ouro(c, 200, GY + 6, 280, 70, seed=11)
    cama(c, 200, GY - 16, 120, estrutura="#6a4a2a", colcha="#8a1e2e", travesseiro="#f0e6d0", altura=34, dossel=False)
    montanha_ouro(c, 850, GY + 6, 220, 70, seed=12)
    bau(c, 640, GY + 2, 44, 28, aberto=True)
    bau(c, 700, GY + 2, 36, 24)
    lingotes(c, 400, GY + 2, 6)
    armadura(c, 420, GY, 84); armadura(c, 610, GY, 84)
    cranio_dragao(c, 990, GY + 4, 54, "#d8c8a8")
    braseiro(c, 340, GY, h=60, cor_luz="#ffb040"); braseiro(c, 770, GY, h=54, cor_luz="#ffb040")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente_tesouro(c, 7)


# ------------------------------------------------------------------------------------------------ COMER
def m_longe(c):
    _caverna_longe(c, 3)


def m_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, cor="#4a3228", seed=51, estratos=10, brilho="#ffd070")
    lareira(c, 384, 345, w=200, h=170, cor_luz="#ff9030", pedra="#7a5a3a", tipo="BRASA")
    for x in (30, 250, 520, 735):
        arq.pilastra(c, x, 0, 345, 14, cor="#6a4a32")
    for x in (140, 640):
        arq.tocha_parede(c, x, 190, "#ffb040", 0.55, 42)
    estandarte(c, 120, 30, 22, 70, "#8a1e2e", "#e0b050", "sol")
    estandarte(c, 640, 30, 22, 70, "#8a1e2e", "#e0b050", "sol")
    lustre(c, 250, 36, 32, "#e0b050", "#ffd070", 5, corrente_alt=36, forca=0.3)
    lustre(c, 520, 36, 32, "#e0b050", "#ffd070", 5, corrente_alt=36, forca=0.3)
    arq.teto_escuro(c, 80, 0.6)
    arq.rodape(c, 322, 345, "#5a3a24")


def m_chao(c):
    chaos.lajes(c, "#6a5038", tile=92, seed=10, haze=("#2a1a10", 0.5, 60))
    D2.tapete_tema(c, kind="moeda", y0=346, y1=420, x0=210, x1=830, cor="#6a1a24", borda="#e0b050", faixa="#c89a3a", losango=("#e0b050", "#4a1018"), brilho="#ffd070")


def m_meio(c):
    L = c.L
    montanha_ouro(c, 140, GY + 6, 220, 80, seed=21)
    montanha_ouro(c, 910, GY + 6, 220, 80, seed=22)
    ty = mesa(c, 520, GY + 4, w=300, h=40, tampo="#6a4a2a", perna="#3a2214", toalha="#8a1e2e")
    assado(c, 520, ty - 1, 50, "#b0561e")
    for x in (420, 470, 580, 620):
        prato(c, x, ty + 1, 18, "#c8803a", "#e0b050")
    for x in (390, 450, 600, 650):
        calice(c, x, ty + 1, "#e0b050", "#8a1e2e")
    fruta(c, 540, ty + 3, 4, "#d03a2a"); fruta(c, 552, ty + 3, 4, "#e08a2a")
    candelabro(c, 360, ty + 2, 56); candelabro(c, 680, ty + 2, 56)
    cadeira(c, 330, GY + 4, 1, "#6a4a2a"); cadeira(c, 710, GY + 4, -1, "#6a4a2a")
    bau(c, 250, GY + 2, 40, 26, aberto=True)
    braseiro(c, 50, GY, h=58, cor_luz="#ffb040"); braseiro(c, 1000, GY, h=58, cor_luz="#ffb040")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente_tesouro(c, 8)


# ------------------------------------------------------------------------------------------------ CAPRICHO (rodada 2)
_FU = dict(a="#e0b050", b="#4a1018", fundo="#3a1a14")


def _alcova(c, x, yb, w=130):
    """Tesouro dentro de uma alcova escura da parede: pilha de ouro + prateleira de gemas."""
    montanha_ouro(c, x, yb, w, 46, seed=int(x), brilho=0.3, gemas=True)
    D2.prateleira(c, x - 40, 190, 80, madeira="#6a4a2a", itens=("moedas", "bola", "frasco"), seed=int(x))


def t_fundo_x(c):
    D2.friso(c, 292, 308, "moeda", **_FU)
    for x in (130, 400, 668):
        _alcova(c, x, 345)
    D2.quadro(c, 528, 64, 52, 40, moldura="#e0b050", tela="#3a1018", kind="moeda", cor="#ffe080")
    D2.quadro(c, 70, 252, 40, 30, moldura="#e0b050", tela="#2a1418", kind="montanha", cor="#ffd070")
    D2.tapecaria(c, 718, 100, 36, 90, cor="#6a1a24", trim="#e0b050", kind="moeda")
    D2.escudo_armas(c, 214, 70, cor="#6a1a24", aco="#cfd4e0", ouro="#e0b050", kind="moeda")
    D2.manchar(c, 0, 345, "#000000", 0.4, seed=3, lum_max=120)
    D2.pontos_luz(c, 28, 20, 330, "#ffd070", 0.3, seed=4)


def t_meio_x(c):
    D2.saco(c, 232, GY, 22, 24, cor="#c8b078"); D2.saco(c, 258, GY, 20, 20, cor="#c8b078")
    D2.caixote(c, 86, GY, 34, 24, cor="#6a4a2a", conteudo=["#e0b050", "#ff6a8a"])
    D2.moedas_soltas(c, 330, GY + 4, 6, 1); D2.moedas_soltas(c, 760, GY + 4, 6, 2)
    D2.item(c, "pergaminho", 700, GY - 36); D2.item(c, "caneca", 730, GY - 36, 1, cor="#e0b050")
    D2.vaso_planta(c, 930, GY, 30, cor="#e0b050", folha="#3a6a2a", folha2="#5a9a3a")
    D2.tocha_chao(c, 990, GY, 38, cor_luz="#ffc070", haste="#6a4a2a", forca=0.35)
    lingotes(c, 140, GY, 4, 24)


def t_chao_x(c):
    D2.desgaste_piso(c, cor="#2a0a10", k=0.3, seed=3, pedrinhas="#e0b050", n_pedras=12, rach="#2a0a10")


def t_frente_x(c):
    D2.moldura_frente(c, "cortina", seed=3, cor="#2a0a10", cor2="#5a1a24", extra="#e0b050")


def l_fundo_x(c):
    montanha_ouro(c, 60, 350, 150, 70, seed=4); montanha_ouro(c, 640, 350, 160, 80, seed=6)
    for x in (230, 560):
        arq.tocha_parede(c, x, 200, "#ffc070", 0.4, 40)
    D2.rachaduras(c, 8, 60, 320, "#2a1a10", seed=3)
    D2.pontos_luz(c, 34, 40, 340, "#ffd070", 0.3, seed=5)
    for k, (x, y) in enumerate(((300, 90), (420, 120), (140, 150))):
        crystal(c.L, x, y + 20, 26, "#ff6a8a" if k % 2 else "#7ad8ff", glow=0.6)


def l_meio_x(c):
    D2.caixote(c, 232, GY, 34, 24, cor="#6a4a2a", conteudo=["#e0b050"]); D2.saco(c, 270, GY, 24, 26, cor="#c8b078")
    D2.ferramenta(c, 330, GY, "picareta"); D2.ferramenta(c, 350, GY, "pa", cabo="#6a4a2a")
    D2.moedas_soltas(c, 780, GY + 6, 8, 4); D2.moedas_soltas(c, 330, GY + 8, 5, 7)
    D2.item(c, "bola", 880, GY, 1, cor="#ff6a8a"); D2.item(c, "bola", 905, GY, 2, cor="#7ad8ff")
    D2.pedras_soltas(c, 100, GY + 6, 3, "#6a5a4a", 2)
    D2.tocha_chao(c, 600, GY, 38, cor_luz="#ffc070", haste="#6a4a2a", forca=0.4)
    cranio_dragao(c, 960, GY, 40)


def l_chao_x(c):
    D2.desgaste_piso(c, cor="#1a0a04", k=0.3, seed=5, pedrinhas="#e0b050", n_pedras=24, rach="#2a1a10", n_rach=12)


def l_frente_x(c):
    D2.moldura_frente(c, "estalactites", seed=3, cor="#1a1008", cor2="#3a2616")


def c_fundo_x(c):
    D2.friso(c, 292, 308, "moeda", **_FU)
    D2.tapecaria(c, 130, 50, 52, 130, cor="#6a1a24", trim="#e0b050", kind="moeda")
    D2.tapecaria(c, 580, 60, 46, 110, cor="#6a1a24", trim="#e0b050", kind="estrela")
    D2.quadro(c, 60, 210, 46, 34, moldura="#e0b050", tela="#2a1418", kind="dragao", cor="#ffd070")
    D2.prateleira(c, 100, 190, 80, madeira="#6a4a2a", itens=("livros", "bola", "moedas"), seed=3)
    D2.prateleira(c, 560, 200, 90, madeira="#6a4a2a", itens=("cranio", "frasco", "moedas", "vela"), seed=5)
    D2.escudo_armas(c, 250, 100, cor="#6a1a24", aco="#cfd4e0", ouro="#e0b050", kind="moeda")
    D2.trofeu_chifres(c, 700, 120)
    D2.manchar(c, 0, 345, "#000000", 0.4, seed=5, lum_max=120)
    D2.pontos_luz(c, 24, 20, 330, "#ffd070", 0.3, seed=6)


def c_meio_x(c):
    D2.caixote(c, 960, GY, 36, 26, cor="#6a4a2a", conteudo=["#e0b050", "#ff6a8a"]); D2.saco(c, 920, GY, 24, 26, cor="#c8b078")
    D2.vaso_planta(c, 60, GY, 28, cor="#e0b050", folha="#3a6a2a", folha2="#5a9a3a")
    D2.item(c, "vela", 760, GY, 1); D2.caneca(c, 785, GY, "#e0b050"); D2.item(c, "livros", 810, GY, 3)
    D2.tapete_redondo(c, 880, GY + 20, 40, 7, cor="#6a1a24", borda="#e0b050")
    D2.moedas_soltas(c, 300, GY + 6, 5, 3)
    D2.ferramenta(c, 440, GY, "espada")


def c_chao_x(c):
    D2.desgaste_piso(c, cor="#1a0a04", k=0.3, seed=7, pedrinhas="#e0b050", n_pedras=14, rach="#2a1a10")


def c_frente_x(c):
    D2.moldura_frente(c, "estalactites", seed=4, cor="#1a1008", cor2="#3a2616")


def m_fundo_x(c):
    D2.friso(c, 292, 308, "moeda", **_FU)
    D2.tapecaria(c, 40, 60, 40, 110, cor="#6a1a24", trim="#e0b050", kind="moeda")
    D2.tapecaria(c, 690, 60, 40, 110, cor="#6a1a24", trim="#e0b050", kind="moeda")
    D2.escudo_armas(c, 130, 110, cor="#6a1a24", aco="#cfd4e0", ouro="#e0b050", kind="moeda")
    D2.escudo_armas(c, 620, 110, cor="#6a1a24", aco="#cfd4e0", ouro="#e0b050", kind="estrela")
    D2.prateleira(c, 70, 230, 90, madeira="#6a4a2a", itens=("garrafa", "caneca", "garrafa", "frasco"), seed=2)
    D2.prateleira(c, 580, 232, 90, madeira="#6a4a2a", itens=("garrafa", "garrafa", "caneca"), seed=4)
    D2.quadro(c, 220, 60, 46, 34, moldura="#e0b050", tela="#3a1018", kind="montanha", cor="#ffd070")
    D2.quadro(c, 506, 60, 46, 34, moldura="#e0b050", tela="#3a1018", kind="moeda", cor="#ffd070")
    D2.manchar(c, 0, 345, "#000000", 0.4, seed=8, lum_max=120)
    D2.pontos_luz(c, 24, 20, 330, "#ffd070", 0.3, seed=2)


def m_meio_x(c):
    barril(c, 66, GY, 28, 38, "#6a4a30"); barril(c, 104, GY, 28, 38, "#6a4a30")
    D2.cesta(c, 900, GY, 28, 18, conteudo=["#c03a2a", "#e0b050", "#7aa04a"])
    D2.item(c, "garrafa", 942, GY, 2, cor="#6a2a1e"); D2.item(c, "garrafa", 960, GY, 3, cor="#2a5a3a")
    D2.moedas_soltas(c, 790, GY + 8, 5, 1)
    D2.vaso_planta(c, 990, GY, 28, cor="#e0b050", folha="#3a6a2a", folha2="#5a9a3a")
    D2.item(c, "frasco", 330, GY - 32, 1); D2.papeis(c, 700, GY - 30, 2, seed=2)
    D2.tocha_chao(c, 260, GY, 38, cor_luz="#ffc070", haste="#6a4a2a", forca=0.35)


def m_chao_x(c):
    D2.desgaste_piso(c, cor="#1a0a04", k=0.3, seed=9, pedrinhas="#e0b050", n_pedras=10, rach="#2a1a10")


def m_frente_x(c):
    D2.moldura_frente(c, "cortina", seed=6, cor="#2a0a10", cor2="#5a1a24", extra="#e0b050")


t_fundo = D2.mais(t_fundo, t_fundo_x); t_meio = D2.mais(t_meio, t_meio_x, outline=True); t_chao = D2.mais(t_chao, t_chao_x); t_frente = D2.mais(t_frente, t_frente_x)
l_fundo = D2.mais(l_fundo, l_fundo_x); l_meio = D2.mais(l_meio, l_meio_x, outline=True); l_chao = D2.mais(l_chao, l_chao_x); l_frente = D2.mais(l_frente, l_frente_x)
c_fundo = D2.mais(c_fundo, c_fundo_x); c_meio = D2.mais(c_meio, c_meio_x, outline=True); c_chao = D2.mais(c_chao, c_chao_x); c_frente = D2.mais(c_frente, c_frente_x)
m_fundo = D2.mais(m_fundo, m_fundo_x); m_meio = D2.mais(m_meio, m_meio_x, outline=True); m_chao = D2.mais(m_chao, m_chao_x); m_frente = D2.mais(m_frente, m_frente_x)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=("#2A1A10", "#6A3C1A"), luz=("#FFC050", "#140A04"),
                    emissores=[emissor("BRILHO", 60, 0, 60, 1024, 380, "#FFD890", tam=1.3, periodo=5),
                               emissor("BRASA", 14, 330, 280, 350, 330, "#FFB050", "#FF8A20", tam=1.0, periodo=5),
                               emissor("BRILHO", 12, 0, 150, 1024, 448, "#FFC070", tam=4, periodo=8, frente=True, alfa=0.4)],
                    vivos=[vivo("CRISTAL", "MEIO", 40, 280, a=980, b=100, cor="#FFD070", cor2="#FFF4C0", n=16, alfa=1.0, seed=3, periodo=3.5),
                           vivo("CRISTAL", "FUNDO", 60, 280, a=640, b=60, cor="#FFD070", cor2="#FFF4C0", n=8, alfa=0.9, seed=5, periodo=4)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=("#2A1A10", "#C8802A"), luz=("#FFC050", "#140A04"),
                 emissores=[emissor("BRILHO", 70, 0, 80, 1024, 390, "#FFD890", tam=1.3, periodo=5),
                            emissor("VAGALUME", 16, 24, 150, 1000, 380, "#FFD070", "#FFB040", tam=1.3, periodo=12, frente=True)],
                 vivos=[vivo("CRISTAL", "MEIO", 40, 230, a=980, b=150, cor="#FFD070", cor2="#FFF4C0", n=24, alfa=1.0, seed=3, periodo=3.5),
                        vivo("COLUNA", "FUNDO", 384, 330, a=40, b=14, cor="#FFD890", n=6, alfa=0.25, seed=2, periodo=4, plus=True),
                        vivo("SOBE", "MEIO", 0, 140, a=1024, b=240, cor="#FFD070", cor2="#FFF4C0", n=20, alfa=0.7, seed=6, periodo=8, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=("#2A1A10", "#6A3C1A"), luz=("#FFC050", "#140A04"),
                emissores=[emissor("BRILHO", 60, 0, 80, 1024, 380, "#FFD890", tam=1.3, periodo=5),
                           emissor("BRASA", 14, 330, 280, 350, 330, "#FFB050", "#FF8A20", tam=1.0, periodo=5),
                           emissor("BRILHO", 12, 0, 150, 1024, 448, "#FFC070", tam=4, periodo=8, frente=True, alfa=0.4)],
                vivos=[vivo("CRISTAL", "MEIO", 40, 280, a=980, b=100, cor="#FFD070", cor2="#FFF4C0", n=18, alfa=1.0, seed=4, periodo=3.5),
                       vivo("FEIXE", "FUNDO", 384, 80, a=70, b=250, cor="#FFD070", cor2="#FFF4C0", n=10, alfa=0.7, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=("#2A1A10", "#6A3C1A"), luz=("#FFB050", "#140A04"),
                 emissores=[emissor("FAISCA", 18, 300, 150, 470, 330, "#FFC060", "#FF6A20", tam=1.1, periodo=3.5, plano="FUNDO"),
                            emissor("BRILHO", 50, 0, 80, 1024, 380, "#FFD890", tam=1.3, periodo=5),
                            emissor("BRILHO", 12, 0, 150, 1024, 448, "#FFC070", tam=4, periodo=8, frente=True, alfa=0.4)],
                 vivos=[vivo("COLUNA", "MEIO", 520, 330, a=70, b=10, cor="#FFF4E4", n=6, alfa=0.2, seed=6, periodo=4.8),
                        vivo("CRISTAL", "MEIO", 40, 280, a=980, b=100, cor="#FFD070", cor2="#FFF4C0", n=14, alfa=1.0, seed=3, periodo=3.5)]),
}


# EXTRA_VIVOS (capricho): garante 3+ elementos vivos por ambiente
for _k, _a in AMBIENTES.items():
    _n = len(_a.vivos)
    if _n < 3:
        _a.vivos.append(vivo("SOBE", "MEIO", 0, 150, a=1024, b=230, cor="#FFD060", cor2="#FFFFFF", n=14, alfa=0.55, seed=31, periodo=9, plus=True))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("PASSAROS", "LONGE", 0, 90, a=3.0, b=110, cor="#303040", n=3, alfa=1.0, seed=41))
    if len(_a.vivos) < 3:
        _a.vivos.append(vivo("FEIXE", "FUNDO", 380, 0, a=60, b=330, cor="#FFD060", n=1, alfa=0.2, seed=51))
