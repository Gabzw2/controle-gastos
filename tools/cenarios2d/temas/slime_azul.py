"""Tema SLIME AZUL: caverna de lagos e cachoeiras.  Trabalho = gruta-estudio com bancada de cristais e pequena queda d'agua; Lazer = grande lago subterraneo
com cachoeira, vitorias-regias e pedras de pulo; Casa = ninho de musgo ao lado de uma lagoa; Comer = mesa de pedra na beira do lago com peixes e cogumelos luminosos."""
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

NOME = "Slime Azul"
PAL = dict(pedra="#2a4a7a", pedra_claro="#4a78b0", piso="#2a4a78", madeira="#4a3a2a", metal="#7a9ac0", ouro="#c8e8ff",
           luz="#8ae0ff", luz2="#58d8ff", tecido="#2a6ab0", neblina="#0a1a38", folha="#3a9a6a")
AZ = "#58d8ff"


def _gruta_longe(c, seed=3, buraco=True):
    ceus.degrade(c, [(0, "#040a1e"), (160, "#0a1c48"), (300, "#14407a"), (448, "#2a7ab0")])
    ceus.silhueta(c, 300, 70, 44, "#1a3a78", "#10285a", haze=0.5, haze_cor="#4a9ad0", seed=seed + 80, rim="#6ac0f0", rim_k=0.3)
    ceus.silhueta(c, 360, 40, 30, "#14306a", "#0c2050", haze=0.3, haze_cor="#3a8ac0", seed=seed + 81)
    if buraco:
        c.L.glow(380, 40, 120, hx("#bfe8ff"), 0.4, ry=80)
    rng = np.random.default_rng(seed)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 512), rng.uniform(100, 380), rng.uniform(3, 9), hx(AZ), rng.uniform(0.15, 0.4))


def _teto(c, seed=1, n=16, cor="#1a3a6a"):
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = (k + rng.uniform(0, 1)) * pix.W / n
        estalactite(c, x, -4, rng.uniform(30, 110), rng.uniform(14, 30), cor=cor, seed=int(x))


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x, sgn in ((-20, 1), (1300, -1)):
        pts = [(x, 0), (x + sgn * 120, 0), (x + sgn * 100, 120), (x + sgn * 60, 260), (x + sgn * 70, 448), (x, 448)]
        c.L.paint(poly(pts), hx("#0e2048"), ld=(0.5 * sgn, -1), tones=4, grain=0.3, seed=seed)
    for k in range(9):
        x = 140 + k * 125 + rng.uniform(-30, 30)
        c.L.paint(poly([(x - 14, -4), (x, 40 + rng.uniform(0, 60)), (x + 14, -4)]), hx("#0e2a58"), ld=(-0.5, -0.8), tones=3)
    for x in (260, 1020):
        crystal(c.L, x, 470, 80, AZ, glow=0.7, tilt=0.1)
    for _ in range(36):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 6), hx(AZ), rng.uniform(0.1, 0.28))


# ------------------------------------------------------------------------------------------------ TRABALHO: gruta-estudio
def t_longe(c):
    _gruta_longe(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, cor="#2a4a7a", seed=5, estratos=12, brilho="#8ae0ff")
    _teto(c, 2, 12, "#1a3a6a")
    cachoeira(c, 560, 40, 345, 36, "#8cc8f0", True, "#2a78b8")
    for x, h in ((120, 100), (190, 70), (330, 90), (420, 60), (660, 80)):
        crystal(L, x, 345, h, AZ if x not in (190, 420) else "#c8a0ff", glow=0.7, tilt=-0.1 if x < 300 else 0.1)
    musgo_manchas(c, 0, 345, "#3a9a6a", 12, seed=3)
    raizes_pendentes(c, 0, 768, 10, "#2a6a4a", (50, 130), seed=2)
    lanterna_ambar(c, 250, 130, 10, 90); lanterna_ambar(c, 480, 110, 10, 90)
    corda_roupa(c, 40, 190, 200, ("#ffb860", "#e8f4ff"), caida=6)
    quadro_arte(c, 690, 70, 46, 34, "paisagem", "#4a3a2a", ("#0a1c48", "#2a88d0", "#58d8ff"), seed=2)
    prateleira(c, 600, 250, 90, ("#58d8ff", "#c8a0ff", "#ffb860"), "#4a3a2a", seed=3, tipo="frascos")
    luz_janela(c, 580, 80, "#8ae0ff", 200, 0.3)
    sombra_parede(c, 0, 345, 0.3, (4, 10, 30))
    arq.rodape(c, 322, 345, "#1a3a6a")


def t_chao(c):
    chao_liso(c, "#3a6a9a", "#142c58", seed=4, amp=6, ruido=0.2, pontos=("#8ae0ff", 140), linhas=("#58a0e0", 22), y0=330)
    chaos.poca(c, 700, 404, 180, 16, cor="#1a68b0", brilho="#5ab0e8", seed=2)
    c.L.paint(ell(160, 406, 120, 16), hx("#2a8a6a"), ld=(0, -1), tones=4, grain=0.5, seed=5)      # tapete de musgo
    tapete_trancado(c, 380, 426, 80, 12, ("#c87a3a", "#e8d8b0", "#3a6aa0"), 3, seed=3)
    desgaste_piso(c, "#06122e", 50, 350, 440, seed=4, rachaduras=2, manchas="#3a9a6a")


def t_meio(c):
    L = c.L
    ty = bancada(c, 190, GY, 220, 48, "#6a8ab0", "#2a4a78")
    gota_cristal(c, 130, ty, 34, AZ, 2); gota_cristal(c, 180, ty, 24, "#a0b8ff", 3)
    frasco(c, 230, ty, 16, "#58ff9a"); microscopio(c, 262, ty, 36, "#4a5a78")
    pergaminho(c, 215, ty - 1, 20, "#d8ecff")
    gota_cristal(c, 400, GY, 60, AZ, 5)
    cogumelo(c, 470, GY, 26, "#58d8ff", "#e8faff", "#a8c8e8", brilho=AZ)
    cogumelo(c, 500, GY, 18, "#8a9aff", "#e8faff", "#a8c8e8", brilho="#8a9aff")
    rock(L, 780, GY + 8, 34, 16, "#3a5a8a", 4)
    gota_cristal(c, 880, GY, 70, "#8a9aff", 8)
    cogumelo(c, 960, GY, 30, "#58d8ff", "#e8faff", "#a8c8e8", brilho=AZ)
    estalagmite(c, 620, GY + 2, 54, 22, cor="#3a5a8a")
    cogumelo(c, 520, GY, 22, "#ff9a40", "#fff0d8", "#e8dcc0", brilho="#ff9a40")
    samambaia(c, 60, GY + 2, 44, "#3a9a5a", 2); samambaia(c, 1000, GY + 4, 36, "#3a9a5a", 3)
    caneca(c, 290, ty - 1, "#ffb860"); papeis(c, 160, ty - 1, 2, "#d8ecff", 3)
    caixa_suprimentos(c, 700, GY + 4, 32, 24, "#6a4a30", "#c8e8ff", 3)
    c.ilumina(330, GY - 52, 50, "#ffb860", 0.3, "PULSO", prof=30, tremor=0.3, glow=0.5)
    pix.outline(L, 0.3)


def t_frente(c):
    _frente(c, 5)


# ------------------------------------------------------------------------------------------------ LAZER: lago subterraneo
def l_longe(c):
    _gruta_longe(c, 7)


def l_fundo(c):
    L = c.L
    ceus.silhueta(c, 220, 50, 40, "#1e4a88", "#143868", haze=0.4, haze_cor="#4a9ad0", seed=88, y_end=300)
    mar(c, 250, 346, ("#58d8ff", "#2a88d0", "#0a3a78"), "#8ac0e8", seed=4)
    cachoeira(c, 200, 0, 270, 50, "#8cc8f0", True, "#2a78b8")
    cachoeira(c, 560, 30, 258, 26, "#8cc8f0", True, "#2a78b8")
    for x, h in ((380, 80), (440, 110), (640, 90)):
        crystal(L, x, 262, h, AZ if x != 440 else "#ff9ad0", glow=0.7)
    musgo_manchas(c, 0, 250, "#3a9a6a", 8, seed=4)
    raizes_pendentes(c, 0, 768, 8, "#2a6a4a", (50, 120), seed=3)
    pier(c, 0, 220, 330, 20, "#6a4a30")
    lanterna_ambar(c, 120, 300, 9, 0); lanterna_ambar(c, 40, 304, 8, 0)
    _teto(c, 4, 12, "#1a3a6a")


def l_chao(c):
    chao_liso(c, "#3a6a9a", "#142c58", seed=7, amp=14, rim="#58a8e0", ruido=0.2, pontos=("#8ae0ff", 120), linhas=("#58a0e0", 22), y0=340)
    chaos.poca(c, 512, 424, 460, 18, cor="#1a68b0", brilho="#5ab0e8", seed=3)
    for x, y in ((80, 370), (240, 380), (860, 372)):
        c.L.paint(ell(x, y, 60, 9), hx("#2a8a6a"), ld=(0, -1), tones=4, grain=0.5, seed=int(x))
    for _ in range(18):
        c.L.fill(ell(c.rng.uniform(0, 1024), c.rng.uniform(350, 440), 1.6, 1.6), hx(("#58ffa8", "#ff9ad0", "#ffb860")[int(c.rng.integers(0, 3))]))


def l_meio(c):
    L = c.L
    for x, r in ((120, 40), (230, 26), (300, 20)):
        rock(L, x, GY + 8, r, r * 0.5, "#3a5a8a", int(x))
    vitoria_regia(c, 700, GY + 14, 28, "#3a9a8a", "#58d8ff"); vitoria_regia(c, 790, GY + 22, 22, "#3a9a8a", "#a0b8ff")
    junco(c, 880, GY, 70, "#3a9a8a", 6, 2); junco(c, 960, GY, 56, "#3a9a8a", 5, 4)
    gota_cristal(c, 560, GY, 54, AZ, 6)
    cogumelo(c, 430, GY, 28, "#58d8ff", "#e8faff", "#a8c8e8", brilho=AZ)
    estalagmite(c, 40, GY + 2, 90, 34, cor="#2a4a7a")
    passarela_madeira(c, 600, 800, GY + 6, 18)
    cogumelo(c, 360, GY, 20, "#ff9a40", "#fff0d8", "#e8dcc0", brilho="#ff9a40")
    samambaia(c, 190, GY + 2, 40, "#3a9a5a", 2); samambaia(c, 1000, GY + 4, 34, "#3a9a5a", 3)
    caixa_suprimentos(c, 650, GY - 12, 30, 22, "#6a4a30", "#c8e8ff", 2)
    c.ilumina(650, GY - 50, 50, "#ffb860", 0.3, "PULSO", prof=30, tremor=0.3, glow=0.5)
    pix.outline(L, 0.3)


def l_frente(c):
    _frente(c, 6)


# ------------------------------------------------------------------------------------------------ CASA: ninho de musgo
def c_longe(c):
    _gruta_longe(c, 11, buraco=False)


def c_fundo(c):
    L = c.L
    arq.parede_rocha(c, 0, 345, cor="#2a4a6a", seed=9, estratos=10, brilho="#8ae0ff")
    _teto(c, 5, 14, "#1a3a5a")
    arq.arco(c, 384, 345, 200, 220, cor="#4a78b0", interior="#0a2a5a", espessura=12)
    cachoeira(c, 90, 20, 345, 28, "#8cc8f0", True, "#2a78b8")
    for x in (180, 600, 690):
        cogumelo_gigante(c, x, 346, 110 if x != 600 else 140, "#3a6ad8", "#bfe8ff", "#a8c8e8", brilho=AZ)
    musgo_manchas(c, 0, 345, "#3a9a6a", 14, seed=5)
    raizes_pendentes(c, 0, 768, 10, "#2a6a4a", (50, 130), seed=4)
    lanterna_ambar(c, 250, 120, 10, 70); lanterna_ambar(c, 530, 130, 10, 80)
    quadro_arte(c, 40, 160, 44, 34, "estrelas", "#4a3a2a", ("#0a1c48", "#2a88d0", "#ffd878"), seed=3)
    prateleira(c, 640, 240, 100, ("#58d8ff", "#c8a0ff", "#ffb860"), "#4a3a2a", seed=4, tipo="frascos")
    prateleira(c, 640, 272, 100, ("#e8d8b0", "#6a4a30"), "#4a3a2a", seed=5, tipo="caixas")
    cabides(c, 270, 190, 2, 20, ("#c87a3a", "#3a6aa0"), "#4a3a2a")
    luz_janela(c, 384, 90, "#8ae0ff", 180, 0.3)
    sombra_parede(c, 0, 345, 0.3, (4, 10, 30))
    arq.rodape(c, 322, 345, "#1a3a5a")


def c_chao(c):
    chao_liso(c, "#2e5a78", "#102a4a", seed=6, amp=6, ruido=0.18, pontos=("#8ae0ff", 100), y0=330)
    c.L.paint(ell(200, 400, 150, 28), hx("#2a8a6a"), ld=(0, -1), tones=4, grain=0.5, seed=3)       # ninho de musgo
    tapete_trancado(c, 512, 404, 170, 20, ("#c87a3a", "#e8d8b0", "#3a6aa0", "#e8d8b0"), 5, seed=4)
    desgaste_piso(c, "#06122e", 50, 350, 440, seed=6, rachaduras=2, manchas="#3a9a6a")


def c_meio(c):
    L = c.L
    L.paint(ell(200, GY - 6, 110, 26), hx("#2a9a78"), ld=(-0.3, -1), tones=5, grain=0.5, seed=4)
    L.paint(ell(160, GY - 22, 32, 10), hx("#d8f4ff"), ld=(0, -1), tones=3)
    for k in range(7):
        L.fill(ell(110 + k * 22, GY - 12 + (k % 2) * 4, 3, 3), hx("#58ffa8"))
    lanterna_papel(c, 420, 150, 9, AZ, fio=150, forca=0.4)
    cogumelo(c, 700, GY, 34, "#58d8ff", "#e8faff", "#a8c8e8", brilho=AZ)
    cogumelo(c, 740, GY, 22, "#a0b8ff", "#e8faff", "#a8c8e8", brilho="#a0b8ff")
    bau(c, 840, GY + 2, 44, 28, cor="#3a4a6a", metal="#8ae0ff")
    gota_cristal(c, 950, GY, 64, AZ, 9)
    pilha_livros(c, 560, GY, 3, 24, seed=2)
    abajur(c, 300, GY - 2, 26, "#ffb860", "#4a3a2a", 0.4)
    samambaia(c, 40, GY + 2, 44, "#3a9a5a", 2); samambaia(c, 1000, GY + 4, 38, "#3a9a5a", 4)
    cogumelo(c, 640, GY, 18, "#ff9a40", "#fff0d8", "#e8dcc0", brilho="#ff9a40")
    caneca(c, 600, GY - 2, "#ffb860")
    pix.outline(L, 0.3)


def c_frente(c):
    _frente(c, 7)


# ------------------------------------------------------------------------------------------------ COMER: mesa na beira do lago
def m_longe(c):
    _gruta_longe(c, 13)


def m_fundo(c):
    L = c.L
    mar(c, 235, 346, ("#58d8ff", "#2a88d0", "#0a3a78"), "#8ac0e8", seed=8)
    ceus.silhueta(c, 238, 30, 34, "#1e4a88", "#143868", haze=0.4, haze_cor="#4a9ad0", seed=90, y_end=246)
    ponte_arco(c, 120, 360, 340, 26, "#4a78b0", True, "#3a5a8a")
    cachoeira(c, 620, 10, 240, 40, "#8cc8f0", True, "#2a78b8")
    musgo_manchas(c, 0, 240, "#3a9a6a", 8, seed=6)
    raizes_pendentes(c, 0, 768, 8, "#2a6a4a", (50, 110), seed=5)
    for x in (60, 700):
        crystal(L, x, 262, 80, "#ff9ad0", glow=0.7)
    lanterna_ambar(c, 200, 150, 10, 100); lanterna_ambar(c, 480, 130, 10, 80)
    luzinhas(c, 100, 420, 80, 18, ("#ffb860", "#ffd890", "#58d8ff"), 14, 0.12)
    _teto(c, 7, 12, "#1a3a6a")


def m_chao(c):
    chao_liso(c, "#3a6a9a", "#142c58", seed=9, amp=12, rim="#58a8e0", ruido=0.2, pontos=("#8ae0ff", 120), linhas=("#58a0e0", 22), y0=340)
    chaos.poca(c, 300, 428, 260, 12, cor="#1a68b0", brilho="#5ab0e8", seed=4)
    tapete_listras(c, 396, 436, 640, 940, ("#c87a3a", "#e8d8b0", "#3a6aa0", "#e8d8b0"), 14, "#e8d8b0", seed=2)
    for x, y in ((120, 372), (900, 380)):
        c.L.paint(ell(x, y, 70, 9), hx("#2a8a6a"), ld=(0, -1), tones=4, grain=0.5, seed=int(x))


def m_meio(c):
    L = c.L
    ty = mesa(c, 790, GY + 4, w=240, h=40, tampo="#6a8ab0", perna="#3a5a88")
    for x in (720, 780, 840):
        prato(c, x, ty + 1, 18, "#e8a070", "#cfe4f8")
    peixe_gelo(c, 780, ty - 4, 26, "#ffb090")
    for x in (740, 820):
        calice(c, x, ty + 1, "#8ae0ff", "#58d8ff")
    banco(c, 700, GY + 14, 64, "#4a78b0"); banco(c, 880, GY + 14, 64, "#4a78b0")
    cogumelo(c, 170, GY, 34, "#58d8ff", "#e8faff", "#a8c8e8", brilho=AZ)
    cogumelo(c, 215, GY, 24, "#a0b8ff", "#e8faff", "#a8c8e8", brilho="#a0b8ff")
    peixe_espeto(c, 100, GY, 40)
    brasa_fria(c, 300, GY, h=46, cor="#58d8ff", forca=0.5, raio=36)
    gota_cristal(c, 970, GY, 50, AZ, 3)
    samambaia(c, 40, GY + 2, 40, "#3a9a5a", 2)
    cogumelo(c, 640, GY, 20, "#ff9a40", "#fff0d8", "#e8dcc0", brilho="#ff9a40")
    barril(c, 420, GY + 4, 28, 36, "#4a3a2a"); caneca(c, 830, ty - 1, "#ffb860")
    peixe_balde(c, 360, GY + 6, 20, "#4a3a2a")
    c.ilumina(790, GY - 60, 60, "#ffb860", 0.35, "PULSO", prof=40, tremor=0.3, glow=0.5)
    pix.outline(L, 0.3)


def m_frente(c):
    _frente(c, 8)


_G = ("#040A1E", "#2A7AB0")
_LZ = ("#8AE0FF", "#06122E")
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_G, luz=_LZ,
                    emissores=[emissor("VAGALUME", 18, 20, 120, 1000, 380, "#8AE0FF", "#CFF4FF", tam=1.4, periodo=10),
                               emissor("VAPOR", 8, 520, 300, 600, 345, "#CFF4FF", "#FFFFFF", tam=1.4, periodo=4, alfa=0.35)],
                    vivos=[vivo("CRISTAL", "FUNDO", 100, 240, a=360, b=100, cor="#8AE0FF", n=12, alfa=0.9, seed=3),
                           vivo("COLUNA", "FUNDO", 560, 330, a=60, b=30, cor="#CFF4FF", n=5, alfa=0.25, seed=4, periodo=4)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="int", reserva=_G, luz=_LZ,
                 emissores=[emissor("VAGALUME", 24, 20, 100, 1000, 390, "#8AE0FF", "#CFF4FF", tam=1.4, periodo=10),
                            emissor("BRILHO", 30, 0, 200, 1024, 400, "#CFF4FF", tam=1.4, periodo=6)],
                 vivos=[vivo("CRISTAL", "FUNDO", 330, 160, a=320, b=100, cor="#8AE0FF", n=12, alfa=0.9, seed=5),
                        vivo("COLUNA", "FUNDO", 200, 250, a=80, b=40, cor="#CFF4FF", n=6, alfa=0.3, seed=6, periodo=4),
                        vivo("COLUNA", "FUNDO", 560, 250, a=60, b=30, cor="#CFF4FF", n=5, alfa=0.3, seed=7, periodo=4),
                        vivo("FEIXE", "FUNDO", 320, 0, a=90, b=330, cor="#BFE8FF", n=1, alfa=0.22, seed=4)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_G, luz=_LZ,
                emissores=[emissor("VAGALUME", 18, 20, 120, 1000, 380, "#58FFA8", "#CFF4FF", tam=1.4, periodo=10)],
                vivos=[vivo("CRISTAL", "FUNDO", 500, 200, a=260, b=120, cor="#8AE0FF", n=10, alfa=0.9, seed=3),
                       vivo("COLUNA", "FUNDO", 90, 330, a=60, b=30, cor="#CFF4FF", n=5, alfa=0.25, seed=4, periodo=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_G, luz=_LZ,
                 emissores=[emissor("VAGALUME", 18, 20, 120, 1000, 380, "#8AE0FF", "#CFF4FF", tam=1.4, periodo=10),
                            emissor("VAPOR", 6, 290, 330, 330, 345, "#CFF4FF", "#FFFFFF", tam=1.0, periodo=4, alfa=0.3)],
                 vivos=[vivo("COLUNA", "FUNDO", 620, 235, a=70, b=36, cor="#CFF4FF", n=6, alfa=0.3, seed=6, periodo=4),
                        vivo("CRISTAL", "FUNDO", 80, 240, a=600, b=100, cor="#8AE0FF", n=14, alfa=0.9, seed=7)]),
}
