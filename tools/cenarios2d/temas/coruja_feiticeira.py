"""Tema CORUJA FEITICEIRA: torre da bruxa.  Trabalho = laboratorio de alquimia na torre; Lazer = terraco com circulo magico sob a lua;
Casa = quarto sob a copa com cama dossel e velas; Comer = cozinha da bruxa com caldeirao e ervas penduradas."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props import book_rows, crystal
from props_cao_coruja import *
from props_cao_coruja_2 import *

NOME = "Coruja Feiticeira"
PAL = dict(pedra="#3a2e4a", pedra_claro="#7a68a0", piso="#4a3a5a", madeira="#3a2a22", metal="#a08ac8", ouro="#e8c060",
           luz="#c8a0ff", luz2="#80ffb0", tecido="#5a2a7a", neblina="#150e24", folha="#3a6a4a")
_ESP = ("#0A0614", "#2A1A44")
ROXO = "#c8a0ff"; VERDE = "#80ffb0"; OURO = "#e8c060"


def _ceu(c, seed=3, lua=True):
    ceus.degrade(c, [(0, "#0a0620"), (180, "#1c1040"), (340, "#3a2058"), (448, "#4a2a60")])
    ceus.estrelas(c, 180, 330, ("#e8e0ff", "#ffffff"), grandes=5, seed=seed)
    if lua:
        ceus.astro(c, 330, 120, 46, "#f0e8ff", brilho=0.8, seed=2)
    ceus.nuvens(c, [(120, 200, 70, 12, "#3a2a5a"), (400, 160, 90, 14, "#3a2a5a")], seed=seed)
    ceus.torres(c, [(20, 40, 90, "ponta"), (110, 34, 120, "ponta"), (410, 46, 100, "ponta"), (470, 30, 140, "ponta")], 392, "#1a1030", janelas="#ffd870")


def _fr(c, tipo, seed, cor="#0a0414", cor2="#1c0e30", glow=ROXO):
    frente_bordas(c, tipo, seed=seed, cor=cor, cor2=cor2, n_glow=14, glow=glow)


# ---------------------------------------------------------------- TRABALHO: laboratorio de alquimia
def t_longe(c):
    _ceu(c, 3)


def t_fundo(c):
    L = c.L
    arq.parede_pedra(c, 0, 345, "#3a2e4a", 13, seed=4)
    arq.teto_escuro(c, 100, 0.6)
    arq.janela(c, 520, 70, 250, w=90, estilo="gotica", vidro="#4a2a7a")
    L.glow(565, 160, 80, hx("#c8a0ff"), 0.25)
    for x in (60, 300):
        estante_hidro(c, x, 330, 150, 160, "#c8a0ff", "#58c858", "#6a4a8a") if False else None
    prateleira(c, 100, 140, 190, "#2a1a30", "potes", seed=3)
    prateleira(c, 100, 205, 190, "#2a1a30", "potes", seed=4)
    prateleira(c, 100, 270, 190, "#2a1a30", "potes", seed=5)
    quadro(c, 380, 120, 50, 60, "#6a4a8a", "mapa", ("#c8a0ff", "#4a2a7a"), seed=3)
    lustre(c, 384, 40, 24, "#a08ac8", "#c8a0ff", 4)
    arq.rodape(c, 322, 345, "#1a1030")


def t_chao(c):
    chaos.lajes(c, "#4a3a5a", tile=92, seed=5, haze=("#150e24", 0.5, 60))
    chaos.aneis_runicos(c, (512,), cor=ROXO, cor2=VERDE, rx=130, ry=22, y=406)


def t_meio(c):
    L = c.L
    caldeirao(c, 220, GY + 4, 28, "#2a2a34", "#80ffb0", True, 0.5)
    ty = mesa(c, 760, GY + 4, w=160, h=42, tampo="#4a3a30", perna="#1a1210")
    livro_aberto(c, 730, ty - 2, 40, luz="#c8a0ff", forca=0.3)
    orbe(c, 800, ty - 12, 11, "#c8a0ff", None, 0.5, True, ty)
    for x, col in ((690, "#80ffb0"), (840, "#ff7ad0")):
        L.paint(rect(x - 4, ty - 18, x + 4, ty), hexa(col), ld=(-1, 0), tones=3)
        L.paint(rect(x - 2, ty - 24, x + 2, ty - 18), hx("#c8c8d8"), ld=(-1, 0), tones=3)
    esfera_armilar(c, 940, GY + 4, 24, "#e8c060", "#c8a0ff", "#8a6a30")
    vassoura(c, 80, GY + 4, 90)
    pilha_livros(c, 420, GY + 4, 5, 34, seed=3)
    pix.outline(L, 0.3)


def t_frente(c):
    _fr(c, "moveis", 3)


# ---------------------------------------------------------------- LAZER: terraco da torre com circulo magico
def l_longe(c):
    _ceu(c, 5)


def l_fundo(c):
    L = c.L
    ceus.torres(c, [(60, 60, 170, "ponta"), (640, 50, 200, "ponta"), (700, 40, 120, "ponta")], 350, "#2a1a44", janelas="#ffd870")
    for x in range(0, 767, 22):
        L.paint(rect(x, 300, x + 14, 332), hx("#2a1a44"), ld=(-1, 0), tones=3)
    L.paint(rect(0, 330, 767, 352), hx("#3a2a58"), ld=(0, -1), tones=3)


def l_chao(c):
    chaos.lajes(c, "#4a3a62", tile=92, seed=7, haze=("#150e24", 0.5, 60))
    chaos.aneis_runicos(c, (512,), cor=ROXO, cor2=OURO, rx=160, ry=26, y=408)


def l_meio(c):
    L = c.L
    circulo_magico(c, 512, GY + 22, 150, 24, ROXO, OURO, 0.16, 12)
    arvore(c, 70, GY + 8, 200, "copa", "#1a1020", "#2a3a4a", "#3a5a4a", seed=5) if False else None
    for x in (140, 880):
        lanterna_pedra(c, x, GY + 4, 52, None, "#c8a0ff", 0.45)
    vassoura(c, 260, GY + 4, 96, "#4a3a2c", "#c8a85a", 0.2)
    caldeirao(c, 800, GY + 4, 22, "#2a2a34", "#80ffb0", False, 0.4)
    for x, col in ((330, VERDE), (360, ROXO), (700, VERDE), (730, ROXO)):
        flor_luz(c, x, GY + 8, 22, col)
    cristal = crystal  # noqa
    pix.outline(L, 0.3)


def l_frente(c):
    _fr(c, "galhos", 4)


# ---------------------------------------------------------------- CASA: quarto sob a copa
def c_longe(c):
    _ceu(c, 7)


def c_fundo(c):
    L = c.L
    parede_casca(c, 0, 345, "#3a2a48", "#c8a0ff", seed=8, veias=1)
    arq.teto_escuro(c, 90, 0.5)
    arq.janela(c, 330, 70, 250, w=80, estilo="gotica", vidro="#3a1a6a")
    L.glow(370, 160, 70, hx("#c8a0ff"), 0.25)
    for x, y, fio in ((140, 60, 60), (200, 70, 80), (560, 60, 70), (620, 80, 90)):
        lanterna_papel(c, x, y + fio * 0.2, 9, "#c8a0ff", fio=y, luz=True, forca=0.3)
    quadro(c, 130, 150, 40, 50, "#6a4a8a", "retrato", seed=4)
    arq.rodape(c, 322, 345, "#1a1030")


def c_chao(c):
    chaos.tabuas(c, "#3a2a48", seed=3, tile=300, haze=("#150e24", 0.5, 60))
    tapete_motivos(c, "lua", y0=350, y1=428, x0=380, x1=900, cor="#4a1a6a", borda=OURO, motivo_cor=OURO, motivo_cor2="#2a0a4a", faixa="#8a4ab0", passo=50, franjas=OURO)


def c_meio(c):
    L = c.L
    cama(c, 220, GY + 4, 160, "#2a1a30", "#6a2a9a", "#e8d8f8", 36, True)
    for x in (110, 330):
        vela(c, x, GY + 4, 22, "#f0e8d8", 0.35)
    estante_pergaminhos(c, 790, GY + 4, 120, 110, "#2a1a30", "#e8dcb8")
    caldeirao(c, 700, GY + 4, 18, "#2a2a34", "#80ffb0", False, 0.4)
    pilha_livros(c, 900, GY + 4, 5, 34, seed=5)
    planta(c, 960, GY + 4, 52, "#4a3a5a", "#58c8a0", seed=4)
    pix.outline(L, 0.3)


def c_frente(c):
    _fr(c, "cortina", 5, "#14061e", "#2a0e40", OURO)


# ---------------------------------------------------------------- COMER: cozinha da bruxa
def m_longe(c):
    _ceu(c, 9)


def m_fundo(c):
    L = c.L
    arq.parede_tabuas(c, 0, 345, "#3a2a28", 16, seed=9)
    arq.teto_escuro(c, 90, 0.6)
    lareira(c, 384, 345, 190, 170, "#80ffb0", "#3a3248", "BRASA", 0.8)
    panelas_penduradas(c, 130, 90, 140, 5, "#8a80a0", seed=3)
    panelas_penduradas(c, 620, 90, 140, 5, "#8a80a0", seed=4)
    prateleira(c, 40, 190, 140, "#2a1a14", "potes", seed=3)
    prateleira(c, 600, 190, 140, "#2a1a14", "potes", seed=4)
    arq.rodape(c, 322, 345, "#1a1010")


def m_chao(c):
    chaos.lajes(c, "#4a3a52", tile=92, seed=9, haze=("#150e24", 0.5, 60))


def m_meio(c):
    L = c.L
    caldeirao(c, 200, GY + 4, 32, "#2a2a34", "#80ffb0", True, 0.6)
    ty = mesa(c, 740, GY + 4, w=190, h=42, tampo="#5a4030", perna="#2a1810")
    prato(c, 700, ty + 4, 16, "#a8c850", "#c8b8d8"); prato(c, 770, ty + 4, 16, "#c85a3a", "#c8b8d8")
    bule_cha(c, 820, ty - 6, 8, "#a08ac8")
    xicara(c, 660, ty, 5, "#e8e0f0", "#4a8a5a")
    banco(c, 640, GY + 4, 60, "#3a2a22"); banco(c, 840, GY + 4, 60, "#3a2a22")
    vassoura(c, 420, GY + 4, 84, "#4a3a2c", "#c8a85a", 0.16)
    barril(c, 930, GY + 4, 30, 40)
    pix.outline(L, 0.3)


def m_frente(c):
    _fr(c, "moveis", 8, "#0a0412", "#1c0e28", VERDE)


AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_ESP, luz=("#C8A0FF", "#0A0614"),
                    emissores=[emissor("RUNA", 12, 380, 340, 640, 400, "#C8A0FF", "#80FFB0", tam=1.2, periodo=6),
                               emissor("BRILHO", 22, 0, 60, 1024, 370, "#C8A0FF", tam=1.4, periodo=6)],
                    vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#E8E0FF", n=26, alfa=0.9, seed=3),
                           vivo("COLUNA", "MEIO", 220, 340, a=60, b=10, cor="#80FFB0", n=4, alfa=0.25, seed=4, periodo=4)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_ESP, luz=("#C8A0FF", "#0A0614"),
                 emissores=[emissor("RUNA", 16, 360, 340, 660, 400, "#C8A0FF", "#E8C060", tam=1.3, periodo=6),
                            emissor("VAGALUME", 10, 24, 150, 1000, 390, "#80FFB0", "#C8A0FF", tam=1.4, periodo=12, frente=True)],
                 vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#E8E0FF", n=30, alfa=0.9, seed=5),
                        vivo("PASSAROS", "LONGE", 0, 90, a=3.0, b=90, cor="#0A0614", n=3, alfa=1.0, seed=6),
                        vivo("COMETA", "LONGE", 200, 30, a=220, b=80, cor="#FFFFFF", alfa=0.9, seed=3, periodo=13)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_ESP, luz=("#E8C8FF", "#14061E"),
                emissores=[emissor("BRILHO", 22, 0, 60, 1024, 370, "#E8C060", tam=1.4, periodo=6)],
                vivos=[vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#E8E0FF", n=24, alfa=0.9, seed=7),
                       vivo("CHAMA", "MEIO", 105, 320, a=8, b=14, cor="#FFD870", alfa=0.9, seed=2)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_ESP, luz=("#80FFB0", "#0A0412"),
                 emissores=[emissor("VAPOR", 8, 170, 280, 260, 340, "#80FFB0", tam=1.8, periodo=5),
                            emissor("FAISCA", 10, 340, 320, 430, 360, "#80FFB0", "#FFD870", tam=1.2, periodo=4)],
                 vivos=[vivo("COLUNA", "MEIO", 200, 340, a=80, b=12, cor="#80FFB0", n=4, alfa=0.2, seed=8, periodo=4)]),
}


# ================================================================================================ CAPRICHO (extras por camada)
def x_t_fundo(c):
    L = c.L
    ervas_penduradas(c, 310, 40, 5, seed=2)
    ervas_penduradas(c, 600, 50, 4, seed=3)
    cartaz(c, 20, 100, 34, 44, "#d8c8e8", "estrela", "#5a2a7a")
    cartaz(c, 440, 230, 30, 40, "#d8c8e8", "pata", "#5a2a7a")
    quadro_fotos(c, 440, 130, 2, "#6a4a8a", seed=3, tema="coruja")
    post_its(c, 330, 290, 4, 2, ("#c8a0ff", "#80ffb0", "#e8c060"))
    for x in (110, 150, 200, 250):
        frasco_pocao(c, x, 140, ("#80ffb0", "#c8a0ff", "#ff7ad0", "#e8c060")[x % 4], 18, True)
    teia_canto(c, 4, 4, 1, 40); teia_canto(c, 764, 4, -1, 40)
    manchas(c, 20, 330, "#08040e", 10, seed=2, k=0.3)
    rachaduras(c, 40, 320, 5, seed=4, cor="#08040e")
    rodape_sombra(c, 330, 14, "#08040e", 0.4)
    c.ilumina(565, 160, 140, "#C8A0FF", 0.35, "PULSO", prof=50, tremor=0.2, glow=0.15)
    c.ilumina(195, 140, 120, "#80FFB0", 0.25, "PULSO", prof=40, tremor=0.5)
    c.ilumina(384, 60, 120, "#A08AC8", 0.25, "CHAMA", prof=50, tremor=0.5)


def x_t_chao(c):
    riscos_piso(c, 348, 446, 40, seed=3, claro_="#a08ac8", escuro_="#08040e", k=0.2)
    manchas(c, 350, 446, "#08040e", 6, seed=4, k=0.3)
    pegadas_pena(c, 60, 300, 436, 6, "#08040e", 0.4)
    pegadas_pena(c, 720, 960, 438, 6, "#08040e", 0.4)


def x_t_meio(c):
    ty = GY + 4 - 42
    grimorio(c, 700, ty, 34, 9); frasco_pocao(c, 870, ty, "#e8c060", 20)
    pena(c, 460, GY + 14, 0.2, 16, "#5a2a7a", "#c8a0ff")
    frasco_pocao(c, 330, GY + 6, "#80ffb0", 24); frasco_pocao(c, 350, GY + 6, "#ff7ad0", 20)
    livros_chao(c, 540, GY + 8, 3, seed=2, cores=("#5a2a7a", "#2a4a3a", "#6a3a22"))
    cogumelos_grupo(c, 130, GY + 6, 3, 14, "#7a3aaa", "#c8a0ff", seed=2)
    caixa_papelao(c, 1000, GY + 4, 24, 18, "#4a3a5a", "#e8c060")


def x_t_frente(c):
    frente_pendentes(c, "estrelas", seed=3, cor="#0a0414", cor2="#2a0e40", luz="#c8a0ff", n=4)


def x_l_fundo(c):
    L = c.L
    nevoa_faixa(c, 330, "#8a6ab8", 0.18, n=6, ry=14, seed=3)
    for x, y in ((90, 270), (700, 250)):
        L.fill(ell(x, y, 2), hx("#ffd870")); L.glow(x, y, 12, hx("#ffd870"), 0.4)
    for x in (200, 300, 470, 560):
        L.fill(ell(x, 312, 1.8), hx("#80ffb0")); L.glow(x, 312, 12, hx("#80ffb0"), 0.35)
    c.ilumina(330, 120, 220, "#E8E0FF", 0.4, "PULSO", prof=70, tremor=0.05, glow=0.3)
    c.ilumina(90, 270, 90, "#FFD870", 0.25, "PULSO", prof=50, tremor=0.3)
    c.ilumina(700, 250, 90, "#FFD870", 0.25, "PULSO", prof=50, tremor=0.3)


def x_l_chao(c):
    riscos_piso(c, 348, 446, 40, seed=5, claro_="#a08ac8", escuro_="#08040e", k=0.2)
    manchas(c, 350, 446, "#08040e", 6, seed=6, k=0.25)
    pegadas_pena(c, 60, 300, 436, 6, "#08040e", 0.4)
    pegadas_pena(c, 740, 960, 438, 6, "#08040e", 0.4)


def x_l_meio(c):
    frasco_pocao(c, 400, GY + 8, "#80ffb0", 22); frasco_pocao(c, 620, GY + 8, "#c8a0ff", 20)
    cogumelos_grupo(c, 940, GY + 6, 3, 14, "#7a3aaa", "#c8a0ff", seed=3)
    pena(c, 440, GY + 16, 0.2, 14, "#5a2a7a", "#c8a0ff")
    grimorio(c, 560, GY + 8, 30, 8)
    caneca(c, 40, GY + 3, "#7a3aaa", r=4)


def x_l_frente(c):
    frente_pendentes(c, "estrelas", seed=4, cor="#0a0414", cor2="#2a0e40", luz="#c8a0ff", n=5)


def x_c_fundo(c):
    L = c.L
    ervas_penduradas(c, 180, 30, 4, seed=4)
    cartaz(c, 20, 200, 30, 40, "#d8c8e8", "estrela", "#5a2a7a")
    quadro_fotos(c, 560, 140, 2, "#6a4a8a", seed=4, tema="coruja")
    post_its(c, 250, 260, 3, 2, ("#c8a0ff", "#80ffb0", "#e8c060"))
    teia_canto(c, 4, 4, 1, 34)
    manchas(c, 20, 330, "#08040e", 9, seed=2, k=0.3)
    rodape_sombra(c, 330, 14, "#08040e", 0.4)
    c.ilumina(370, 160, 150, "#C8A0FF", 0.35, "PULSO", prof=50, tremor=0.2, glow=0.2)


def x_c_chao(c):
    riscos_piso(c, 348, 446, 40, seed=8, claro_="#a08ac8", escuro_="#08040e", k=0.18)
    manchas(c, 350, 446, "#08040e", 6, seed=9, k=0.3)
    pegadas_pena(c, 520, 700, 436, 5, "#08040e", 0.35)


def x_c_meio(c):
    frasco_pocao(c, 520, GY + 8, "#80ffb0", 22); frasco_pocao(c, 560, GY + 8, "#ff7ad0", 18)
    grimorio(c, 460, GY + 8, 30, 8)
    pena(c, 620, GY + 14, 0.2, 14, "#5a2a7a", "#c8a0ff")
    cogumelos_grupo(c, 60, GY + 6, 2, 14, "#7a3aaa", "#c8a0ff", seed=2)
    caneca(c, 880, GY - 36, "#7a3aaa")


def x_c_frente(c):
    frente_pendentes(c, "estrelas", seed=5, cor="#14061e", cor2="#2a0e40", luz="#e8c060", n=4)


def x_m_fundo(c):
    L = c.L
    ervas_penduradas(c, 60, 40, 4, seed=5)
    ervas_penduradas(c, 660, 44, 4, seed=6)
    cartaz(c, 20, 250, 30, 40, "#d8c8e8", "texto", "#5a2a7a")
    manchas(c, 20, 330, "#08040e", 9, seed=2, k=0.3)
    rodape_sombra(c, 330, 14, "#08040e", 0.4)
    c.ilumina(384, 270, 180, "#80FFB0", 0.4, "BRASA", prof=60, tremor=0.5, glow=0.2)
    c.ilumina(130, 110, 80, "#A08AC8", 0.2, "PULSO", prof=40)
    c.ilumina(690, 110, 80, "#A08AC8", 0.2, "PULSO", prof=40)


def x_m_chao(c):
    riscos_piso(c, 348, 446, 40, seed=3, claro_="#a08ac8", escuro_="#08040e", k=0.2)
    manchas(c, 350, 446, "#08040e", 6, seed=4, k=0.3)
    pegadas_pena(c, 60, 300, 436, 6, "#08040e", 0.4)


def x_m_meio(c):
    frasco_pocao(c, 330, GY + 8, "#e8c060", 20)
    cogumelos_grupo(c, 480, GY + 6, 3, 14, "#7a3aaa", "#c8a0ff", seed=3)
    pena(c, 600, GY + 16, 0.2, 14, "#5a2a7a", "#c8a0ff")
    lata(c, 40, GY + 6, 10, "#80ffb0")
    grimorio(c, 520, GY + 8, 30, 8)


def x_m_frente(c):
    frente_pendentes(c, "estrelas", seed=8, cor="#0a0412", cor2="#2a0e40", luz="#80ffb0", n=4)


aplicar(AMBIENTES, {
    "trabalho": dict(fundo=x_t_fundo, chao=x_t_chao, meio=x_t_meio, frente=x_t_frente),
    "lazer": dict(fundo=x_l_fundo, chao=x_l_chao, meio=x_l_meio, frente=x_l_frente),
    "casa": dict(fundo=x_c_fundo, chao=x_c_chao, meio=x_c_meio, frente=x_c_frente),
    "comer": dict(fundo=x_m_fundo, chao=x_m_chao, meio=x_m_meio, frente=x_m_frente),
})


from props_final import aplicar_final
import props_final_temas
aplicar_final(AMBIENTES, "coruja_feiticeira")
