"""Tema SLIME DOCE: confeitaria e reino de doces.  Trabalho = cozinha da confeitaria com forno, bancada e prateleiras de bolos; Lazer = campo de pirulitos e algodao-doce com rio de chocolate;
Casa = quarto dentro da casa de biscoito com cama de marshmallow; Comer = sorveteria com vitrine, mesinhas e sorvetes gigantes."""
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

NOME = "Slime Doce"
PAL = dict(pedra="#e8b0c8", pedra_claro="#eeb0c8", piso="#f0a0c0", madeira="#9a5a3a", metal="#e8e8f0", ouro="#ffd870",
           luz="#fff0d0", luz2="#ffb0d0", tecido="#ff7aa8", neblina="#ffe0ec", folha="#8ae0b0")
ROSA = "#ff7aa8"; MENTA = "#8ae0c8"; CHOC = "#6a3a22"


def _ceu_doce(c, seed=3):
    ceus.degrade(c, [(0, "#4a98e0"), (140, "#9078d8"), (280, "#e078b0"), (448, "#f0a878")])
    ceus.nuvens(c, [(90, 80, 70, 22, "#f4c0d6"), (330, 110, 90, 26, "#f6d0e2"), (470, 60, 40, 14, "#f4c0d6")], seed=seed)
    ceus.silhueta(c, 340, 56, 40, "#e8a0c8", "#d890b8", haze=0.5, haze_cor="#eeb0c8", seed=151)
    ceus.silhueta(c, 390, 30, 26, "#f4c8dc", "#e8b0cc", haze=0.2, haze_cor="#f6d0e2", seed=152)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (40, 1240):
        c.L.paint(rect(x - 30, 0, x + 30, 460), hx("#d8688a"), ld=(0.6, -0.3), tones=4)
        for yy in range(10, 440, 40):
            c.L.fill(poly([(x - 30, yy), (x + 30, yy + 14), (x + 30, yy + 24), (x - 30, yy + 10)]), hx("#f4c0d6"))
    for k in range(9):
        x = rng.uniform(100, 1180)
        c.L.paint(ell(x, rng.uniform(-6, 14), rng.uniform(26, 50), rng.uniform(14, 22)), hx("#f4c0d6"), ld=(0.1, -1), tones=3)
        c.L.paint(ell(x, rng.uniform(14, 28), 5, 14), hx(LIGA[k % len(LIGA)]), ld=(0, -1), tones=2)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hx(LIGA[int(rng.integers(0, 6))]), rng.uniform(0.1, 0.22))


# ------------------------------------------------------------------------------------------------ TRABALHO: cozinha da confeitaria
def t_longe(c):
    _ceu_doce(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#d890b0", "#e8b0c8", seed=3, ruido=0.1)
    for yy in range(0, 345, 30):
        L.shade_add(line([(0, yy), (768, yy)], 1), (230, 150, 180), 0.25)
    for xx in range(0, 768, 30):
        L.shade_add(line([(xx, 0), (xx, 345)], 1), (230, 150, 180), 0.2)
    arq.janela(c, 330, 50, 200, 100, "arco", cor="#ff7aa8", vidro=None)
    for x in (40, 560):                   # prateleiras de bolos
        for k, yy in enumerate((100, 190, 270)):
            L.paint(rect(x, yy, x + 170, yy + 6), hx("#9a5a3a"), ld=(0, -1), tones=3)
            for j in range(3):
                if (j + k) % 2 == 0:
                    cupcake(c, x + 30 + j * 55, yy, 26, "#d8a060", LIGA[(j + k) % 6])
                else:
                    bolo(c, x + 30 + j * 55, yy, 40, 2, (LIGA[(j * 2 + k) % 6], "#f4c0d6", CHOC), False)
    lustre(c, 384, 60, 22, "#ffd870", "#fff0a0", 3, 60, "CHAMA")
    friso(c, 16, 24, "#d8688a", "#fff0d0", 20, "onda")
    relogio_parede(c, 270, 70, 13, "#fff4f8", "#d8688a")
    quadro_arte(c, 470, 60, 56, 40, "abstrato", "#d8688a", ("#fff0f4", "#ff7aa8", "#8ae0c8"), seed=3)
    pegboard(c, 240, 230, 330, 300, "#e8a0c0", ("martelo", "chave", "pa"), seed=3)
    cabides(c, 450, 210, 3, 20, ("#fff4f8", "#ff7aa8", "#8ae0c8"), "#9a5a3a")
    luzinhas(c, 10, 760, 32, 18, ("#ffd890", "#ffb0d0", "#fff0c0"), 20, 0.12)
    luz_janela(c, 380, 110, "#fff0d0", 170, 0.45)
    sombra_parede(c, 0, 345, 0.2, (80, 20, 50))
    arq.rodape(c, 322, 345, "#d8688a")


def t_chao(c):
    chaos.lajes(c, "#d888aa", tile=76, seed=4, haze=("#b05880", 0.3, 50), hi=0.7)
    tapete_xadrez(c, 396, 436, 330, 690, ("#d06a98", "#8a3a62"), 12, "#e8a0c0", seed=3)
    desgaste_piso(c, "#7a2a4a", 60, 350, 440, seed=4, rachaduras=2, manchas="#fff0c0")
    for k in range(40):
        x = c.rng.uniform(20, 1000); y = c.rng.uniform(356, 444)
        c.L.fill(rect(x, y, x + 2, y + 1), hx(LIGA[k % 6]))        # granulado no chao


def t_meio(c):
    L = c.L
    ty = bancada(c, 160, GY, 230, 48, "#f4c0d6", "#d8688a")
    bolo(c, 130, ty, 46, 3, (ROSA, "#f4c0d6", CHOC), True)
    rosquinha(c, 200, ty - 3, 14, "#d8a060", "#ff7ac0"); rosquinha(c, 232, ty - 3, 12, "#d8a060", "#8ae0c8")
    # forno
    L.paint(rect(560, GY - 100, 700, GY), hx("#e8e8f0"), ld=(-0.4, -1), tones=4)
    L.paint(rect(574, GY - 80, 686, GY - 22), hx("#3a2a2a"), ld=(0, -1), tones=3)
    L.fill(rect(580, GY - 74, 680, GY - 28), hx("#ff9a4a")); L.glow(630, GY - 50, 70, hx("#ffb060"), 0.45, ry=40)
    c.luz(630, GY - 50, 90, hx("#ffb060"), 0.4, "BRASA"); c.fonte(630, GY - 50, hx("#ffb060"), 0.7, 400, prof=40, tremor=0.5)
    for k in range(3):
        L.fill(ell(590 + k * 50, GY - 92, 7, 3), hx("#ff7aa8"))
    L.fill(line([(600, GY - 20), (660, GY - 20)], 2), hx("#9a9aaa"))
    cupcake(c, 790, GY, 38, "#d8a060", "#ff8ac0"); cupcake(c, 840, GY, 30, "#d8a060", "#8ae0c8")
    barril(c, 930, GY + 2, 34, 44, "#f4c0d6", "#ff7aa8")
    bolo(c, 990, GY + 2, 40, 2, (LIGA[2], "#f4c0d6", CHOC), False)
    caneca(c, 270, ty - 1, "#fff4f8"); papeis(c, 100, ty - 1, 2, "#fff0f4", 2)
    caixa_suprimentos(c, 450, GY + 4, 34, 24, "#f4c0d6", "#ff7aa8", 2)
    pilha_livros(c, 500, GY + 2, 3, 24, seed=3)
    vaso_planta(c, 40, GY + 4, 28, "#f4c0d6", "#8ae0b0", "flor", 3)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: campo de pirulitos
def l_longe(c):
    _ceu_doce(c, 5)


def l_fundo(c):
    L = c.L
    ceus.silhueta(c, 306, 28, 30, "#f4a8d0", "#e898c0", haze=0.3, haze_cor="#eeb0c8", seed=153, y_end=330)
    casa_biscoito(c, 560, 312, 130, 110, "#c08a4a", "#f4f0ec", ROSA)
    for x, h, col in ((90, 130, ("#ff5a8a", "#f4c0d6")), (180, 100, ("#58b8ff", "#f4c0d6")), (330, 120, ("#8aff7a", "#f4c0d6")), (700, 110, ("#c07aff", "#f4c0d6"))):
        pirulito(c, x, 312, h, 22, col)
    algodao_doce(c, 450, 312, 90, "#ffa8d8", "#a8e0ff")
    bandeirola(c, 0, 768, 130, 22, tuple(LIGA), 22)
    for x in (30, 250, 640, 740):
        cupcake(c, x, 330, 40, "#d8a060", LIGA[int(x) % 6])
    for x, y in ((120, 40), (400, 30), (680, 50)):
        rosquinha(c, x, y, 22, "#d8a060", LIGA[int(x) % 6])
    luz_janela(c, 380, 150, "#fff0d0", 220, 0.3)


def l_chao(c):
    chao_liso(c, "#e890b4", "#c8689a", seed=7, amp=12, rim="#f8c8dc", ruido=0.1, pontos=("#ffe04a", 120), linhas=("#d86a9a", 24))
    # rio de chocolate
    m = ell(512, 424, 470, 16)
    c.L.paint_v(m, hx("#8a5a3a"), hx("#4a2a14"), y0=406, y1=442)
    c.L.fill(line([(120, 420), (200, 418), (320, 422)], 1) & m, hx("#c8905a"))
    c.L.fill(line([(560, 428), (700, 426), (860, 430)], 1) & m, hx("#c8905a"))
    desgaste_piso(c, "#7a2a4a", 30, 350, 440, seed=4, rachaduras=2, manchas="#fff0c0")
    for k in range(60):
        x = c.rng.uniform(20, 1000); y = c.rng.uniform(350, 400)
        c.L.fill(rect(x, y, x + 2, y + 1), hx(LIGA[k % 6]))
    chaos.pedras_caminho(c, 392, 40, 980, 60, "#f4c0d6", seed=2)


def l_meio(c):
    L = c.L
    sol_fonte(c, 620, -40, "#fff0d0", 0.5)
    pirulito(c, 70, GY + 4, 170, 32, ("#ff5a8a", "#f4c0d6"))
    algodao_doce(c, 190, GY + 2, 110, "#ffa8d8", "#a8e0ff")
    cupcake(c, 300, GY + 2, 40, "#d8a060", "#ff8ac0")
    rosquinha(c, 480, GY - 6, 24, "#d8a060", "#8ae0c8")
    pirulito(c, 740, GY + 4, 150, 28, ("#58b8ff", "#f4c0d6"))
    pirulito(c, 800, GY + 4, 110, 22, ("#ffe04a", "#f4c0d6"))
    bolo(c, 920, GY + 2, 70, 3, (ROSA, "#f4c0d6", CHOC), True)
    L.fill(poly([(600, GY - 4), (640, GY - 4), (620, GY - 30)]), hx("#ff5a8a"))
    rosquinha(c, 40, GY - 4, 18, "#d8a060", "#ffe04a"); cupcake(c, 380, GY + 2, 28, "#d8a060", "#8ae0c8")
    sorvete(c, 640, GY + 2, 50, (LIGA[1], "#fff0c0", LIGA[4]))
    placa_madeira(c, 540, GY + 4, 40, 34, "#f4c0d6", "#ff7aa8")
    borboleta(c, 500, GY - 100, "#ffe04a"); borboleta(c, 270, GY - 110, "#8ae0c8")
    c.ilumina(70, GY - 100, 50, "#ffe0f0", 0.25, "PULSO", prof=30, tremor=0.2, glow=0.5)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: casa de biscoito (interior)
def c_longe(c):
    _ceu_doce(c, 7)


def c_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#d09860", "#b07a44", seed=3, ruido=0.2)
    for yy in range(26, 345, 52):
        for xx in range((yy // 52 % 2) * 26, 768, 52):
            L.fill(ell(xx, yy, 5, 5), hx(LIGA[(xx + yy) // 26 % 6]))
    for x in (70, 640):
        arq.janela(c, x, 80, 230, 60, "redonda", cor="#ff7aa8", vidro=None)
    arq.janela(c, 330, 70, 230, 100, "arco", cor="#f4c0d6", vidro=None)
    L.paint(poly([(0, 0), (768, 0), (768, 22), (0, 22)]), hx("#f4c0d6"), ld=(0, -1), tones=3)
    for x in range(10, 768, 38):
        L.fill(ell(x, 24, 10, 14), hx("#f4c0d6"))
    for x in (200, 540):
        lanterna_papel(c, x, 120, 10, "#f0a0c0", fio=100, forca=0.4)
    quadro_arte(c, 150, 190, 50, 40, "abstrato", "#f4c0d6", ("#fff0f4", "#ff7aa8", "#8ae0c8"), seed=3)
    quadro_arte(c, 600, 190, 44, 52, "retrato", "#f4c0d6", ("#fff0f4", "#e8c8a0", "#6a3a22"), seed=4)
    relogio_parede(c, 440, 190, 13, "#fff4f8", "#d8688a")
    prateleira(c, 30, 262, 110, ("#ff7aa8", "#8ae0c8", "#ffd870"), "#f4c0d6", seed=3, tipo="frascos")
    prateleira(c, 640, 262, 100, ("#fff4f8", "#ff7aa8"), "#f4c0d6", seed=4, tipo="caixas")
    luzinhas(c, 10, 760, 40, 16, ("#ffb0d0", "#fff0c0", "#8ae0c8"), 22, 0.12)
    luz_janela(c, 380, 130, "#fff0d0", 150, 0.4)
    sombra_parede(c, 0, 345, 0.2, (80, 40, 20))
    arq.rodape(c, 322, 345, "#f4c0d6")


def c_chao(c):
    chaos.tabuas(c, "#c08a4a", seed=6, tile=300)
    tapete_borda_tema(c, 384, 428, 300, 724, "#c0508a", "#7a2a50", "doces", "#ffc0d8", 46, seed=3, franja="#e8a0c0")
    desgaste_piso(c, "#5a2a14", 60, 350, 440, seed=6, rachaduras=2, manchas="#ff8ac0")


def c_meio(c):
    L = c.L
    cama(c, 170, GY + 4, 160, estrutura="#f4c0d6", colcha="#ff9ac8", travesseiro="#f6d0e2", altura=44, dossel=False)
    for k in range(5):
        L.paint(ell(100 + k * 26, GY - 38, 10, 7), hx("#f4c0d6"), ld=(0, -1), tones=3)
    bolo(c, 440, GY + 2, 54, 2, ("#8ae0c8", "#f4c0d6", CHOC), True)
    pirulito(c, 600, GY + 4, 100, 22, ("#c07aff", "#f4c0d6"))
    ty = mesa(c, 760, GY, w=100, h=32, tampo="#f4c0d6", perna="#d8688a")
    rosquinha(c, 750, ty - 2, 12, "#d8a060", "#ff7ac0"); cupcake(c, 785, ty + 2, 24, "#d8a060", "#8ae0c8")
    cadeira(c, 850, GY + 2, -1, "#ff7aa8", 52)
    cupcake(c, 940, GY + 2, 42, "#d8a060", "#ffe04a")
    abajur(c, 340, GY - 2, 28, "#ffd0e0", "#f4c0d6", 0.4)
    vaso_planta(c, 540, GY + 2, 28, "#f4c0d6", "#8ae0b0", "flor", 3)
    caneca(c, 720, ty - 1, "#fff4f8"); livro_solto(c, 380, GY + 6, "#ff7aa8")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: sorveteria
def m_longe(c):
    _ceu_doce(c, 9)


def m_fundo(c):
    L = c.L
    arq.parede_lisa(c, 0, 345, "#58b8a8", "#3c9488", seed=5, ruido=0.12)
    for xx in range(0, 768, 48):
        L.shade_add(rect(xx, 0, xx + 24, 345), (255, 255, 255), 0.14)
    arq.janela(c, 60, 70, 230, 130, "retangular", cor="#f4c0d6", vidro=None)
    arq.janela(c, 580, 70, 230, 130, "retangular", cor="#f4c0d6", vidro=None)
    # placa de sorvete
    L.paint(rect(300, 50, 470, 100), hx("#f4c0d6"), ld=(0, -1), tones=3)
    L.paint(rect(300, 50, 470, 56), hx("#ff7aa8"), ld=(0, -1), tones=3)
    sorvete(c, 385, 98, 40, ("#ff9ac8", "#fff0c0", "#8ae0c8"))
    L.paint(rect(0, 0, 768, 18), hx("#ff7aa8"), ld=(0, -1), tones=3)
    for x in range(0, 768, 48):
        L.fill(rect(x, 0, x + 24, 18), hx("#f4c0d6"))
    friso(c, 22, 28, "#ff7aa8", "#fff0f4", 20, "ponto")
    neon_tira(c, 300, 112, 470, 112, "#ff5a9a", 0.4, 3, 3)
    lanterna_papel(c, 200, 100, 12, "#ffb0d0", fio=80, forca=0.5); lanterna_papel(c, 330, 150, 12, "#8ae0c8", fio=130, forca=0.5)
    lanterna_papel(c, 440, 150, 12, "#ffe08a", fio=130, forca=0.5); lanterna_papel(c, 540, 100, 12, "#ffb0d0", fio=80, forca=0.5)
    quadro_negro(c, 310, 170, 470, 260, "#fff0f4", "#3a2030", "#ff7aa8", True, 4)
    relogio_parede(c, 130, 270, 13, "#fff4f8", "#ff7aa8")
    prateleira(c, 580, 262, 130, ("#ff7aa8", "#8ae0c8", "#ffd870", "#fff4f8"), "#f4c0d6", seed=3, tipo="frascos")
    prateleira(c, 40, 262, 120, ("#fff4f8", "#ff7aa8"), "#f4c0d6", seed=4, tipo="caixas")
    luz_janela(c, 175, 150, "#fff4e0", 170, 0.45); luz_janela(c, 695, 150, "#fff4e0", 170, 0.45)
    sombra_parede(c, 0, 345, 0.15, (20, 80, 70))
    arq.rodape(c, 322, 345, "#ff7aa8")


def m_chao(c):
    chaos.lajes(c, "#e8a0c0", tile=70, seed=9, haze=("#b05880", 0.3, 50), hi=0.7)
    tapete_xadrez(c, 396, 436, 390, 650, ("#58b8a0", "#2a7a68"), 12, "#8ae0c8", seed=4)
    desgaste_piso(c, "#7a2a4a", 60, 350, 440, seed=8, rachaduras=2, manchas="#ff7aa8")
    for k in range(40):
        x = c.rng.uniform(20, 1000); y = c.rng.uniform(356, 444)
        c.L.fill(rect(x, y, x + 2, y + 1), hx(LIGA[k % 6]))


def m_meio(c):
    L = c.L
    vidro_doces(c, 190, GY + 2, 170, 86)
    for x in (570, 700, 830):
        ty = mesa(c, x, GY + 2, w=90, h=34, tampo="#f4c0d6", perna="#ff7aa8")
        sorvete(c, x - 14, ty + 2, 30, (LIGA[(x // 7) % 6], "#fff0c0", "#8ae0c8"))
        rosquinha(c, x + 18, ty - 1, 9, "#d8a060", "#ff7ac0")
    for x in (540, 610, 670, 740, 800, 870):
        L.paint(ell(x, GY + 8, 9, 4), hx("#ff7aa8"), ld=(0, -1), tones=2)
        L.paint(rect(x - 1, GY + 8, x + 1, GY + 24), hx("#f4c0d6"), ld=(-1, 0), tones=2)
    sorvete(c, 360, GY + 2, 90, (LIGA[0], "#fff0c0", LIGA[3]))
    cupcake(c, 960, GY + 2, 40, "#d8a060", "#ff8ac0")
    caneca(c, 130, GY - 86, "#fff4f8"); caixa_suprimentos(c, 40, GY + 4, 30, 22, "#f4c0d6", "#ff7aa8", 2)
    vaso_planta(c, 470, GY + 2, 30, "#f4c0d6", "#8ae0b0", "flor", 4)
    rosquinha(c, 270, GY - 88, 10, "#d8a060", "#8ae0c8")
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_D = ("#8AD0FF", "#FFE8C8")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_D, luz=("#FFF0D0", "#6A2A4A"),
                    emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFE0F0", "#FFFFFF", tam=1.4, periodo=6),
                               emissor("FAISCA", 8, 580, 290, 680, 340, "#FFC060", "#FF9040", tam=1.0, periodo=3.4)],
                    vivos=[vivo("COLUNA", "MEIO", 630, 300, a=50, b=10, cor="#FFFFFF", n=4, alfa=0.18, seed=3, periodo=5),
                           vivo("FEIXE", "FUNDO", 330, 50, a=100, b=290, cor="#FFF4D0", n=1, alfa=0.25, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_D, luz=("#FFF0D0", "#6A2A4A"),
                 emissores=[emissor("BRILHO", 40, 0, 80, 1024, 390, "#FFFFFF", "#FFE0F0", tam=1.6, periodo=5),
                            emissor("FOLHA", 10, 0, 0, 1024, 200, "#FF7AA8", "#FFE04A", tam=2.0, periodo=10)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFF4F8", n=4, alfa=0.85, seed=5, periodo=40),
                        vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=100, cor="#C07AA0", n=3, alfa=1.0, seed=6),
                        vivo("SOBE", "FUNDO", 40, 200, a=700, b=110, cor="#FFFFFF", n=14, alfa=0.7, seed=7, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_D, luz=("#FFE0D0", "#6A2A4A"),
                emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#FFE0F0", tam=1.4, periodo=6)],
                vivos=[vivo("FEIXE", "FUNDO", 330, 70, a=100, b=270, cor="#FFF4D0", n=1, alfa=0.25, seed=3),
                       vivo("NUVENS", "LONGE", 0, 40, a=512, b=100, cor="#FFF4F8", n=3, alfa=0.85, seed=8, periodo=40)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_D, luz=("#FFF4E0", "#2A5A5A"),
                 emissores=[emissor("BRILHO", 26, 0, 60, 1024, 370, "#FFFFFF", "#FFE0F0", tam=1.4, periodo=6),
                            emissor("VAPOR", 6, 120, 280, 260, 320, "#E8FFFF", "#FFFFFF", tam=1.0, periodo=4, alfa=0.3)],
                 vivos=[vivo("FEIXE", "FUNDO", 60, 70, a=100, b=280, cor="#FFF4D0", n=1, alfa=0.22, seed=3),
                        vivo("FEIXE", "FUNDO", 580, 70, a=100, b=280, cor="#FFF4D0", n=1, alfa=0.22, seed=4)]),
}
