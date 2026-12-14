"""Tema RAPOSA DE NOVE CAUDAS: santuario com portais torii genericos e chamas.  Trabalho = patio do santuario com escadaria, altar e sino; Lazer = tunel de torii com fogo-fatuo azul;
Casa = salao interno de tatame com altar e biombos; Comer = casa de cha na varanda com cerejeira e doces."""
from __future__ import annotations

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect
from kit import Amb, emissor, vivo, GY, hexa
import ceus, arq, chaos
from props_base import *
from props_dragoes import *
from props import crystal, crystal_cluster, book_rows, rock
from props_cenas_gato_uni import *
from mundo import YH
NOME = "Raposa de Nove Caudas"
PAL = dict(pedra="#6a6a7a", pedra_claro="#9a9aaa", piso="#5a4030", madeira="#6a3a22", metal="#c8a050", ouro="#e8b850",
           luz="#ffb060", luz2="#6ad0ff", tecido="#b02a2a", neblina="#2a1a3a", folha="#c85a6a")


def _ceu(c, seed=3, montes=True):
    sol_ext(c, 256, 320, "#ffa860", 0.45, 130)
    ceus.degrade(c, [(0, "#2a1a5a"), (150, "#7a3a7a"), (270, "#e8704a"), (340, "#f8b060"), (448, "#5a2a4a")])
    ceus.nuvens(c, [(90, 90, 90, 12, "#c8607a"), (350, 140, 100, 14, "#e8806a"), (470, 60, 50, 10, "#c8607a")], seed=seed)
    ceus.estrelas(c, 50, 120, ("#ffe8f0", "#ffffff"), seed=seed)
    ceus.silhueta(c, 320, 56, 40, "#5a2a5a", "#3a1a48", haze=0.45, haze_cor="#f08a6a", seed=seed + 1)
    ceus.silhueta(c, 372, 34, 26, "#2a1238", "#1a0a28", haze=0.2, haze_cor="#a04a7a", seed=seed + 2)
    ceus.arvores_silh(c, 420, "#12081c", n=18, h=(80, 160), larg=(14, 24), tipo="pinheiro", seed=seed)
    if montes:
        pagode_silh(c, 400, 410, "#12081c", 3, 46, 22, "#ffb060")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (60, 1220):
        c.L.paint(rect(x - 20, 0, x + 20, 470), hx("#1a0a18"), ld=(-1, 0), tones=3)
    for x in (260, 560, 900):
        c.L.fill(line([(x, 0), (x + 30, 50), (x + 70, 20)], 2), (30, 14, 24))
        for k in range(5): c.L.fill(ell(x + 14 * k, 40 + (k * 13) % 20, 8, 5), hx("#e86a8a"))
    for _ in range(30):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(3, 7), hx("#6ad0ff" if rng.random() < .55 else "#ffb060"), rng.uniform(.1, .24))


# ---------------------------------------------------------------------------------------------- TRABALHO (patio do santuario)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    ceus.silhueta(c, 300, 40, 38, "#3a1a48", "#2a1238", haze=0.4, haze_cor="#f08a6a", seed=8)
    ceus.arvores_silh(c, 330, "#1a0c24", n=16, h=(120, 220), larg=(30, 50), tipo="copa", seed=5)
    # escadaria + torii grande
    for k in range(6): c.L.paint(rect(250 - k * 10, 346 - k * 8, 520 + k * 10, 346 - k * 8 + 8), hx("#7a7a8a"), ld=(0, -1), tones=3, grain=0.3, seed=k)
    torii(c, 384, 300, 220, 190, "#b02a2a", "#14101c", 16)
    for x in (110, 660): c.L.paint(rect(x, 200, x + 14, 346), hx("#3a1a22"), ld=(-1, 0), tones=3); c.L.paint(poly([(x - 20, 204), (x + 7, 176), (x + 34, 204)]), hx("#1a1020"), ld=(-0.5, -1), tones=3)
    for x in (110, 660): lanterna_papel(c, x + 7, 230, 9, "#ffb060", fio=0, forca=0.4)
def t_chao(c): chaos.terreno(c, "#6a5a5a", "#3a2a3a", "rocha", seed=4, amp=6, rim="#e8804a"); chaos.pedras_caminho(c, 418, 60, 980, 70, "#9a8a8a", seed=2)
def t_meio(c):
    luz_sol(c, 380, 80, "#ffa060", 0.4)
    estatua_raposa(c, 160, GY + 4, 76, "#9a9aa8", "#c02a2a", "#6ad0ff", 1); estatua_raposa(c, 870, GY + 4, 76, "#9a9aa8", "#c02a2a", "#6ad0ff", -1)
    lanterna_pedra(c, 260, GY + 2, 56, "#8a8a9a", "#ffb060", 0.45); lanterna_pedra(c, 770, GY + 2, 56, "#8a8a9a", "#ffb060", 0.45)
    altar(c, 790, GY + 4, 100, 56, "#6a3a22", "#e8b850", "#6ad0ff")
    sino_templo(c, 970, GY - 100, 16, "#c8a050"); c.L.fill(rect(940, GY - 118, 1000, GY - 114), hx("#6a3a22")); c.L.fill(rect(942, GY - 118, 946, GY + 4), hx("#6a3a22")); c.L.fill(rect(996, GY - 118, 1000, GY + 4), hx("#6a3a22"))
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (tunel de torii)
def l_longe(c): _ceu(c, 7, False)
def l_fundo(c):
    ceus.silhueta(c, 300, 36, 38, "#3a1a48", "#2a1238", haze=0.4, haze_cor="#f08a6a", seed=12)
    ceus.arvores_silh(c, 346, "#12081c", n=14, h=(160, 260), larg=(30, 50), tipo="copa", seed=6)
    torii_fila(c, 120, 420, 346, 9, 300, "#b02a2a", "#14101c", 250, 0.34)
    torii_fila(c, 700, 560, 346, 5, 200, "#b02a2a", "#14101c", 180, 0.5)
    for x, y in ((250, 220), (360, 250), (520, 230), (610, 200), (150, 270)): chama_azul(c, x, y, 9, "#6ad0ff")
def l_chao(c): chaos.terreno(c, "#4a3a4a", "#2a1a30", "terra", seed=6, amp=6, rim="#6ad0ff"); chaos.pedras_caminho(c, 416, 40, 1000, 54, "#8a7a8a", seed=3)
def l_meio(c):
    torii(c, 90, GY + 6, 180, 200, "#b02a2a", "#14101c", 14)
    torii(c, 940, GY + 6, 180, 200, "#b02a2a", "#14101c", 14)
    estatua_raposa(c, 250, GY + 4, 64, "#9a9aa8", "#c02a2a", "#6ad0ff", 1); estatua_raposa(c, 800, GY + 4, 64, "#9a9aa8", "#c02a2a", "#6ad0ff", -1)
    for x in (330, 700): chama_azul(c, x, GY - 40, 12, "#6ad0ff")
    lanterna_pedra(c, 480, GY + 2, 44, "#8a8a9a", "#6ad0ff", 0.4)
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (salao interno)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#4a2a1a", larg=24, seed=4)
    for x0 in (50, 250, 450, 650): arq.parede_shoji(c, x0, 80, x0 + 100, 290, "#2a1208", "#e8b880", 25, "#ffb060")
    for x in (30, 230, 430, 630, 740): arq.pilastra(c, x, 0, 345, 16, cor="#2a1208")
    kakemono(c, 190, 90, 36, 120, "#e8d8b8", "#8a1a1a", "#8a1a1a"); kakemono(c, 590, 90, 36, 120, "#e8d8b8", "#8a1a1a", "#2a2a2a")
    arq.viga_teto(c, h=18, cor="#1a0c08", passo=128, larg=12); arq.rodape(c, 322, 345, "#2a1208")
    for x in (130, 520): lanterna_papel(c, x, 60, 11, "#ffb060", fio=60, forca=0.4)
def c_chao(c):
    chaos.tabuas(c, "#6a4a30", seed=5, tile=300)
    c.L.paint(rect(100, 352, 920, 434), hx("#a89a68"), ld=(0, -1), tones=3, grain=0.3, seed=5)
    for x in range(100, 921, 136): c.L.fill(rect(x, 352, x + 1, 434), hx("#3a3018"))
    c.L.fill(rect(100, 352, 920, 353), hx("#3a3018")); c.L.fill(rect(100, 433, 920, 434), hx("#3a3018"))
def c_meio(c):
    altar(c, 220, GY + 4, 130, 70, "#6a3a22", "#e8b850", "#6ad0ff")
    estatua_raposa(c, 120, GY + 4, 56, "#9a9aa8", "#c02a2a", None, 1)
    biombo(c, 800, GY + 2, 180, 120, "#e8d8b8", "#6a3a22", "#c85a6a")
    futon(c, 560, GY + 8, 140, "#b02a2a") if False else None
    chama_azul(c, 420, GY - 50, 10, "#6ad0ff"); chama_azul(c, 700, GY - 70, 8, "#6ad0ff")
    lanterna_pedra(c, 960, GY + 2, 44, "#8a8a9a", "#ffb060", 0.4)
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (casa de cha)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    ceus.silhueta(c, 310, 36, 38, "#3a1a48", "#2a1238", haze=0.4, haze_cor="#f08a6a", seed=16)
    cerejeira(c, 90, 346, 210, "#3a2020", ("#f8c0d0", "#f08aaa", "#c85a7a"), seed=2); cerejeira(c, 690, 346, 190, "#3a2020", ("#f8c0d0", "#f08aaa", "#c85a7a"), seed=5)
    sol_ext(c, 300, 60, "#ffb870", 0.45, 120) if False else None
    pagode_silh(c, 420, 346, "#1a0c24", 3, 54, 24, "#ffb060")
    c.L.paint(rect(0, 0, 768, 30), hx("#2a1208"), ld=(0, -1), tones=3)
    for x in (30, 384, 740): c.L.paint(rect(x - 8, 20, x + 8, 345), hx("#3a1a0e"), ld=(-1, 0), tones=3)
    for x in (150, 560): lanterna_papel(c, x, 66, 12, "#ff7a50", fio=36, forca=0.45)
    c.L.paint(rect(0, 306, 768, 314), hx("#3a1a0e"), ld=(0, -1), tones=3)
def m_chao(c): chaos.tabuas(c, "#6a4a30", seed=7, tile=240); chaos.tapete(c, y0=354, y1=430, x0=560, x1=1000, cor="#8a1a2a", borda="#e8b850", faixa="#c85a6a", losango=None, franjas="#e8b850")
def m_meio(c):
    ty = mesa(c, 800, GY + 4, w=240, h=28, tampo="#6a3a22", perna="#3a1a0e")
    for x in (720, 770, 820): prato(c, x, ty, 16, "#f4a0b8"); 
    for x in (740, 790, 840): c.L.fill(line([(x, ty - 6), (x, ty - 22)], 1), (200, 170, 120)); c.L.fill(ell(x, ty - 24, 3, 3), hx("#e87a9a")); c.L.fill(ell(x, ty - 30, 3, 3), hx("#f0f0e0")); c.L.fill(ell(x, ty - 36, 3, 3), hx("#8ac870"))
    jarra(c, 870, ty, 16, "#6a8aa0"); tigela(c, 690, ty, 16, "#f0e8e0", "#8ac870")
    banco(c, 740, GY + 4, 50, "#4a2a18"); banco(c, 860, GY + 4, 50, "#4a2a18")
    estatua_raposa(c, 130, GY + 4, 62, "#9a9aa8", "#c02a2a", None, 1)
    lanterna_pedra(c, 270, GY + 2, 50, "#8a8a9a", "#ffb060", 0.4); lanterna_pedra(c, 990, GY + 2, 50, "#8a8a9a", "#ffb060", 0.4)
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_POR = ("#2A1A5A", "#5A2A4A")
def _br(n=28): return emissor("BRILHO", n, 0, 60, 1024, 380, "#FFB060", tam=1.4, periodo=6)
def _fogo(n=10): return emissor("VAGALUME", n, 24, 200, 1000, 390, "#6AD0FF", "#BFEFFF", tam=1.6, periodo=10, frente=True)
def _pet(): return emissor("FOLHA", 12, 0, 0, 1024, 220, "#E87A9A", "#F4A0B8", tam=2.0, periodo=10, frente=True)
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_POR, luz=("#FFB060", "#1A0A18"),
                    emissores=[_br(30), _pet()], vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#C8607A", n=3, alfa=0.6, seed=3, periodo=45), vivo("PASSAROS", "LONGE", 0, 80, a=3.0, b=110, cor="#1A0A18", n=4, seed=4),
                                                        vivo("CHAMA", "MEIO", 548, 300, a=22, b=28, cor="#6AD0FF", cor2="#FFFFFF", n=1, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_POR, luz=("#6AD0FF", "#1A0A18"),
                 emissores=[_br(26), _fogo(14)],
                 vivos=[vivo("CHAMA", "FUNDO", 241, 240, a=24, b=34, cor="#6AD0FF", cor2="#FFFFFF", n=1, seed=2), vivo("CHAMA", "FUNDO", 351, 270, a=24, b=34, cor="#6AD0FF", cor2="#FFFFFF", n=1, seed=3),
                        vivo("CHAMA", "MEIO", 318, 300, a=26, b=36, cor="#6AD0FF", cor2="#FFFFFF", n=1, seed=4), vivo("CHAMA", "MEIO", 688, 300, a=26, b=36, cor="#6AD0FF", cor2="#FFFFFF", n=1, seed=5),
                        vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#C8607A", n=3, alfa=0.6, seed=3, periodo=45)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_POR, luz=("#FFB060", "#1A0A18"),
                emissores=[_br(22), _fogo(8)], vivos=[vivo("CHAMA", "MEIO", 410, 310, a=22, b=30, cor="#6AD0FF", cor2="#FFFFFF", n=1, seed=2), vivo("CHAMA", "MEIO", 692, 290, a=18, b=26, cor="#6AD0FF", cor2="#FFFFFF", n=1, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_POR, luz=("#FFB060", "#1A0A18"),
                 emissores=[_br(26), _pet()], vivos=[vivo("NUVENS", "LONGE", 0, 60, a=512, b=100, cor="#C8607A", n=3, alfa=0.6, seed=3, periodo=45), vivo("COLUNA", "MEIO", 800, 330, a=60, b=12, cor="#F0F0F0", n=3, alfa=0.15, seed=3, periodo=5)]),
}

# ====== CAPRICHO (rodada 2)
def X_t_fundo(c):
    shimenawa(c, 270, 500, 118, 10) if False else None
    nobori(c, 200, 120, 130, "#b02a2a", "#e8d8b8"); nobori(c, 560, 120, 130, "#b02a2a", "#e8d8b8")
    for x in (170, 600): c.L.glow(x, 250, 70, hx("#ffb060"), 0.15, ry=50)
    luz_prop(c, 384, 200, 140, "#ffa060", 0.45, "PULSO", glow=0.0, solar=True)
def X_t_meio(c):
    ema_rack(c, 440, GY + 4, 90, 66); chozuya(c, 60, GY + 4, 66)
    for x in (610, 640): barril(c, x, GY + 4, 24, 28, "#7a5a3a") if False else None
    for x in (1000,): barril(c, x, GY + 4, 28, 36, "#7a5a3a"); barril(c, x - 34, GY + 4, 26, 32, "#8a6a4a")
    mascara_raposa(c, 540, GY - 110, 1.2) if False else None
def X_t_chao(c):
    rng = np.random.default_rng(4)
    for _ in range(60):
        x, y = rng.uniform(0, 1024), rng.uniform(YH + 40, 440); c.L.fill(ell(x, y, 3, 1.4), hexa(("#e87a9a", "#f4a0b8", "#c85a7a")[int(rng.integers(0, 3))]))
def X_t_frente(c): galho_frente(c, 1, "#1a0a18", ("#f4a0b8", "#e87a9a"), seed=3, comp=250, n_flor=24)

def X_l_fundo(c):
    for x in (60, 330, 620, 700): mascara_raposa(c, x, 120 + (x % 50), 1.1)
    shimenawa(c, 20, 260, 60, 12)
    luz_prop(c, 384, 250, 150, "#6ad0ff", 0.4, "PULSO", glow=0.0)
def X_l_meio(c):
    ema_rack(c, 20 + 40, GY + 4, 80, 60) if False else None
    chozuya(c, 640, GY + 4, 60) if False else None
    for x in (400, 640): estatua_raposa(c, x, GY + 4, 40, "#9a9aa8", "#c02a2a", None, 1 if x < 500 else -1) if False else None
    ema_rack(c, 400, GY + 4, 70, 56) if False else None
def X_l_chao(c): pegadas_gato(c, 380, 640, 412, 9, "#1a0a18", 80, 3)
def X_l_frente(c): galho_frente(c, -1, "#1a0a18", ("#f4a0b8", "#e87a9a"), seed=5, comp=240, n_flor=22)

def X_c_fundo(c):
    nove_caudas_emblema(c, 384, 150, 54)
    for x in (150, 470, 640): mascara_raposa(c, x, 70 + (x % 30), 0.9) if x != 470 else None
    prateleira(c, 30, 130, 90, "velas", "#2a1208", seed=1)
    luz_prop(c, 384, 160, 120, "#ffb060", 0.4, glow=0.0)
def X_c_meio(c):
    ema_rack(c, 460, GY + 4, 80, 56) if False else None
    chozuya(c, 1000, GY + 4, 50) if False else None
    zabuton(c, 560, GY + 10, 36, "#a02a2a"); zabuton(c, 610, GY + 10, 36, "#a02a2a")
def X_c_chao(c): pegadas_gato(c, 300, 700, 420, 9, "#3a3018", 80, 4)
def X_c_frente(c): pass

def X_m_fundo(c):
    guirlanda(c, 0, 768, 40, ("#ffb060", "#ff7a50"), 16, 14, luz=True, seed=2)
    mascara_raposa(c, 290, 110, 1.0); mascara_raposa(c, 500, 130, 0.9)
    prateleira(c, 560, 220, 100, "xicaras", "#3a1a0e", seed=2) if False else None
def X_m_meio(c):
    for x in (360, 420): c.L.paint(rect(x - 12, GY - 24, x + 12, GY + 4), hx("#7a5a3a"), ld=(-0.7, -0.4), tones=3) if False else None
    ema_rack(c, 380, GY + 4, 70, 56)
def X_m_chao(c): pass
def X_m_frente(c): pass

AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], fundo=X_t_fundo, meio=X_t_meio, chao=X_t_chao, frente=X_t_frente,
                     vivos=[vivo("SOBE", "MEIO", 0, 200, a=1024, b=190, cor="#FFB060", n=10, alfa=0.6, seed=3, periodo=9, plus=True)]),
    "lazer": mais(_AMB_BASE["lazer"], fundo=X_l_fundo, meio=X_l_meio, chao=X_l_chao, frente=X_l_frente,
                  vivos=[vivo("SOBE", "MEIO", 0, 200, a=1024, b=190, cor="#6AD0FF", n=12, alfa=0.7, seed=4, periodo=9, plus=True)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio, chao=X_c_chao,
                 vivos=[vivo("SOBE", "MEIO", 100, 100, a=800, b=260, cor="#FFB060", n=8, alfa=0.6, seed=5, periodo=9, plus=True)]),
    "comer": mais(_AMB_BASE["comer"], fundo=X_m_fundo, meio=X_m_meio,
                  vivos=[vivo("SOBE", "MEIO", 0, 200, a=1024, b=190, cor="#FFB060", n=8, alfa=0.6, seed=6, periodo=9, plus=True)]),
}
