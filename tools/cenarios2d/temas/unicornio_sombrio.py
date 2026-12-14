"""Tema UNICORNIO SOMBRIO: floresta sombria e cogumelos roxos.  Trabalho = clareira com mesa de runas e circulo magico; Lazer = lago escuro com ponte de raizes e cogumelos gigantes;
Casa = toca em tronco oco com cama de musgo; Comer = roda de fadas com mesa de toco e frutas."""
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
NOME = "Unicórnio Sombrio"
PAL = dict(pedra="#2a2038", pedra_claro="#4a3a5a", piso="#2a2a3a", madeira="#3a2a30", metal="#8a8aa0", ouro="#b898d8",
           luz="#c080ff", luz2="#80ffc8", tecido="#5a2a7a", neblina="#14101e", folha="#3a5a4a")


def _ceu(c, seed=3, lua_=True):
    ceus.degrade(c, [(0, "#06040e"), (170, "#140c28"), (300, "#2a1a46"), (448, "#1c1430")])
    ceus.estrelas(c, 90, 240, ("#d8c8ff", "#ffffff"), grandes=2, seed=seed)
    if lua_:
        lua(c, 380, 130, 40, "#7a70a0", halo="#a070ff", seed=seed)
    ceus.nebulosa(c, ["#4a1a7a", "#1a4a6a"], 40, 300, seed=seed, forca=0.3, escala=90)
    ceus.silhueta(c, 340, 50, 34, "#1c1230", "#120a22", haze=0.35, haze_cor="#5a3a8a", seed=seed + 2)
    ceus.arvores_silh(c, 420, "#0a0614", n=24, h=(110, 220), larg=(18, 34), tipo="pinheiro", seed=seed)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (60, 1220):
        arvore_morta(c, x, 470, 400, "#080410", seed=int(x))
    for x in (180, 1110):
        planta_frente(c, x, 470, 130, "#0c0818", "#181030", 9, seed=int(x), brilho="#c080ff")
    for _ in range(40):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(3, 7), hx("#c080ff" if rng.random() < .6 else "#80ffc8"), rng.uniform(.1, .26))


def _mata(c, seed=3):
    chaos.terreno(c, "#2a3a3a", "#141e26", "musgo", seed=seed, amp=12, rim="#80ffc8")


# ---------------------------------------------------------------------------------------------- TRABALHO (clareira)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    ceus.silhueta(c, 300, 36, 40, "#1c1230", "#120a22", haze=0.35, haze_cor="#5a3a8a", seed=6)
    for x in (80, 250, 520, 700): arvore_morta(c, x, 346, 260 + (x % 60), "#0a0614", seed=x)
    for x, h in ((170, 40), (440, 54), (610, 36)): cogumelo_luz(c, x, 346, h, "#6a2aa0", "#c080ff")
    c.L.shaft([(330, 0), (400, 0), (500, 346), (260, 346)], hx("#a070ff"), 0.12)
def t_chao(c): _mata(c, 3); chaos.aneis_runicos(c, (512,), cor="#c080ff", cor2="#80ffc8", rx=140, ry=22)
def t_meio(c):
    ty = mesa(c, 780, GY + 4, w=170, h=38, tampo="#3a2a30", perna="#1a1218")
    pergaminho(c, 750, ty, 30); frasco(c, 800, ty, 20, "#80ffc8"); frasco(c, 830, ty, 16, "#c080ff"); livro_aberto(c, 720, ty - 2, 30, luz="#c080ff", forca=0.3)
    c.L.paint(ell(150, GY - 10, 40, 18), hx("#3a2a30"), ld=(-0.4, -1), tones=4, grain=0.4, seed=2); c.L.paint(rect(110, GY - 10, 190, GY + 4), hx("#2a1c22"), ld=(-1, 0), tones=3)  # toco
    cogumelo_luz(c, 230, GY + 4, 50, "#6a2aa0", "#c080ff"); cogumelo_luz(c, 260, GY + 6, 30, "#4a8a6a", "#80ffc8"); cogumelo_luz(c, 960, GY + 4, 64, "#6a2aa0", "#c080ff")
    pedestal(c, 560, GY + 2, 40, 28, "#3a2a50"); orbe(c, 560, GY - 48, 10, "#c080ff")
    caldeirao(c, 930, GY + 8, 20, "#2a2a38", "#80ffc8", fogo=True, forca=0.4)
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (lago e ponte de raizes)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    ceus.silhueta(c, 300, 30, 40, "#1c1230", "#120a22", haze=0.3, haze_cor="#5a3a8a", seed=11)
    agua(c, 290, 346, "#3a2a6a", "#14102e", "#c080ff", seed=3)
    for x in (60, 320, 700): arvore_morta(c, x, 300, 240, "#0a0614", seed=x)
    for x, h in ((200, 60), (520, 80), (640, 50)): cogumelo_luz(c, x, 300, h, "#6a2aa0", "#c080ff")
def l_chao(c):
    chaos.terreno(c, "#2a3a3a", "#141e26", "musgo", seed=5, amp=10, rim="#80ffc8")
    chaos.poca(c, 540, 424, 330, 20, cor="#2a1a5a", brilho="#c080ff", seed=2)
def l_meio(c):
    ponte_arco(c, 600, 960, GY + 6, 16, "#3a2a30", True, "#2a1c22")
    for x in (150, 250): c.L.paint(ell(x, GY - 4, 34, 18), hx("#3a3040"), ld=(-0.5, -0.8), tones=4, grain=0.4, seed=x)
    arvore_morta(c, 70, GY + 6, 200, "#120a1c", seed=3)
    cogumelo_luz(c, 330, GY + 6, 90, "#6a2aa0", "#c080ff"); cogumelo_luz(c, 400, GY + 8, 44, "#4a8a6a", "#80ffc8")
    lanterna_pedra(c, 1000, GY + 2, 50, "#4a3a5a", "#c080ff", 0.4)
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (toca no tronco)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_rocha(c, 0, 345, "#3a2a30", seed=4, estratos=18)
    c.L.paint(rect(0, 0, 768, 40), hx("#1a1218"), ld=(0, -1), tones=3)
    for x in (60, 380, 700): c.L.paint(rect(x - 12, 0, x + 12, 345), hx("#2a1c22"), ld=(-1, 0), tones=4, grain=0.4, seed=x)
    arq.janela(c, 450, 70, 260, 80, estilo="redonda", cor="#3a2a30", vidro=None)
    for x, y in ((150, 120), (260, 200), (600, 90), (690, 220)): cogumelo_luz(c, x, y + 30, 36, "#6a2aa0", "#c080ff") if False else (c.L.glow(x, y, 26, hx("#c080ff"), 0.4), c.L.fill(ell(x, y, 3, 3), hx("#e8d0ff")))
    estante(c, 150, 345, 90, 140, "#3a2a30", seed=9, itens=["#4a1a7a", "#1a5a4a", "#7a3a8a", "#b898d8"])
    arq.rodape(c, 322, 345, "#1a1218")
def c_chao(c): chaos.terreno(c, "#2a3a3a", "#141e26", "musgo", seed=8, amp=6, rim="#6a4a8a")
def c_meio(c):
    cama(c, 740, GY + 4, 170, estrutura="#3a2a30", colcha="#3a5a4a", travesseiro="#c8b8e8", altura=30)
    cogumelo_luz(c, 220, GY + 6, 70, "#6a2aa0", "#c080ff"); cogumelo_luz(c, 300, GY + 6, 40, "#4a8a6a", "#80ffc8")
    bau(c, 520, GY + 4, 48, 30, "#3a2a30", "#b898d8")
    pilha_livros(c, 100, GY + 4, 4, 26, seed=5); novelo(c, 440, GY + 10, 8, "#c080ff")
    c.L.paint(ell(960, GY - 4, 36, 14), hx("#2a1c22"), ld=(0, -1), tones=3)
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (roda de fadas)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    ceus.silhueta(c, 300, 30, 40, "#1c1230", "#120a22", haze=0.3, haze_cor="#5a3a8a", seed=17)
    for x in (110, 400, 690): arvore_morta(c, x, 346, 280, "#0a0614", seed=x)
    for x in range(60, 768, 90): cogumelo_luz(c, x, 346, 24 + (x * 5) % 30, "#6a2aa0" if x % 2 else "#4a8a6a", "#c080ff" if x % 2 else "#80ffc8")
    for x in (180, 560): lanterna_papel(c, x, 120, 10, "#c080ff", fio=120, forca=0.35)
def m_chao(c): _mata(c, 7); chaos.aneis_runicos(c, (700,), cor="#80ffc8", cor2="#c080ff", rx=200, ry=26)
def m_meio(c):
    c.L.paint(ell(720, GY - 12, 120, 16), hx("#3a2a30"), ld=(-0.4, -1), tones=4, grain=0.3, seed=3); c.L.paint(rect(620, GY - 12, 820, GY + 4), hx("#2a1c22"), ld=(-1, 0), tones=3)
    for dx, f in ((-60, "#e03a6a"), (-20, "#a070ff"), (20, "#80ffc8")): fruta(c, 720 + dx, GY - 22, 6, f)
    tigela(c, 760, GY - 22, 16, "#c8b8e8", "#c080ff"); jarra(c, 800, GY - 22, 14, "#3a5a4a")
    for x in (610, 830): c.L.paint(ell(x, GY - 2, 20, 10), hx("#3a2a30"), ld=(0, -1), tones=3); c.L.paint(rect(x - 20, GY - 2, x + 20, GY + 4), hx("#2a1c22"), ld=(-1, 0), tones=3)
    for x, h, cc, b in ((200, 70, "#6a2aa0", "#c080ff"), (260, 40, "#4a8a6a", "#80ffc8"), (950, 80, "#6a2aa0", "#c080ff"), (990, 44, "#4a8a6a", "#80ffc8")): cogumelo_luz(c, x, GY + 6, h, cc, b)
    arvore_morta(c, 90, GY + 6, 180, "#120a1c", seed=9)
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_NOITE = ("#06040E", "#2A1A46")
def _br(n=26): return emissor("BRILHO", n, 0, 60, 1024, 380, "#C080FF", tam=1.4, periodo=6)
def _vg(n=14): return emissor("VAGALUME", n, 24, 120, 1000, 390, "#80FFC8", "#C080FF", tam=1.5, periodo=11, frente=True)
def _neb(): return vivo("NUVENS", "FUNDO", 0, 200, a=768, b=140, cor="#5A3A8A", n=3, alfa=0.25, seed=3, periodo=50)
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_NOITE, luz=("#C080FF", "#0A0614"),
                    emissores=[_br(), _vg(), emissor("RUNA", 10, 400, 330, 640, 392, "#80FFC8", tam=1.3, periodo=7)], vivos=[_neb(), vivo("FEIXE", "FUNDO", 330, 0, a=80, b=340, cor="#A070FF", n=1, alfa=0.14, seed=2)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#C080FF", "#0A0614"),
                 emissores=[_br(30), _vg(18)], vivos=[_neb(), vivo("COLUNA", "MEIO", 540, 400, a=90, b=60, cor="#8A7AC0", n=5, alfa=0.2, seed=4, periodo=6), vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#0A0614", n=3, seed=3)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOITE, luz=("#C080FF", "#0A0614"),
                emissores=[_br(22), _vg(8)], vivos=[vivo("FEIXE", "FUNDO", 460, 60, a=100, b=280, cor="#A070FF", n=1, alfa=0.14, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_NOITE, luz=("#C080FF", "#0A0614"),
                 emissores=[_br(), _vg(16), emissor("RUNA", 10, 540, 340, 880, 392, "#80FFC8", tam=1.3, periodo=7)], vivos=[_neb()]),
}

# ====== CAPRICHO (rodada 2)
def X_t_fundo(c):
    cipos_pendentes(c, [30, 140, 330, 480, 600, 740], 0, (50, 150), "#1a2a22", "#80ffc8", 3)
    for x, k in ((250, "#c080ff"), (560, "#80ffc8")): c.L.glow(x, 320, 80, hx(k), 0.14, ry=30)
    luz_prop(c, 384, 200, 140, "#a070ff", 0.4, "PULSO", glow=0.0)
def X_t_meio(c):
    lapide(c, 40, GY + 4, 26, 40, "#4a4a5a") if False else None
    c.L.paint(rect(350, GY - 20, 366, GY + 4), hx("#3a2a50"), ld=(-0.7, -0.4), tones=3) if False else None
    teia_canto(c, 1000, GY - 140, 50, -1) if False else None
    for x in (1005,): lapide(c, x, GY + 4, 24, 36, "#4a4a5a")
def X_t_chao(c): pass
def X_t_frente(c): pass

def X_l_fundo(c):
    cipos_pendentes(c, [100, 270, 450, 620, 720], 0, (60, 160), "#1a2a22", "#c080ff", 4)
    for x in (140, 460, 700): c.L.glow(x, 296, 70, hx("#c080ff"), 0.16, ry=22)
    luz_prop(c, 384, 300, 160, "#c080ff", 0.35, "PULSO", glow=0.0)
def X_l_meio(c):
    for x in (460, 520, 20): cogumelo_luz(c, x, GY + 8, 30, "#6a2aa0", "#c080ff", luz=(x != 20)) if x != 20 else None
    lapide(c, 800, GY + 4, 26, 38, "#4a4a5a") if False else None
def X_l_chao(c): respingos(c, 400, 440, 200, 880, 14, "#c080ff", 3)
def X_l_frente(c): pass

def X_c_fundo(c):
    cipos_pendentes(c, [30, 200, 340, 420, 600, 740], 0, (40, 120), "#1a2a22", "#80ffc8", 5)
    teia_canto(c, 0, 0, 90, 1); teia_canto(c, 768, 0, 90, -1)
    prateleira(c, 280, 200, 120, "frascos", "#2a1c22", seed=2); prateleira(c, 560, 210, 110, "velas", "#2a1c22", seed=3)
    velas_flutuantes(c, [(300, 90), (390, 60), (500, 100), (560, 70)], "#c080ff", 0.28)
    quadro_pequeno(c, 600, 90, 36, 48, "#2a1c22", "#5a3a8a", "estrela") if False else None
    luz_prop(c, 480, 160, 110, "#c080ff", 0.4, "PULSO", glow=0.0)
    for x, y in ((80, 180), (700, 250)): cogumelo_luz(c, x, y + 20, 22, "#6a2aa0", "#c080ff")
def X_c_meio(c):
    velas_flutuantes(c, [(620, GY - 90), (660, GY - 120)], "#80ffc8", 0.25)
    cama_gato(c, 560, GY + 8, 50, "#3a5a4a", "#c8b8e8") if False else None
def X_c_chao(c): pass
def X_c_frente(c): pass

def X_m_fundo(c):
    guirlanda(c, 0, 768, 90, ("#c080ff", "#80ffc8"), 16, 20, luz=True, seed=2)
    velas_flutuantes(c, [(250, 130), (330, 100), (450, 120), (600, 100)], "#c080ff", 0.25)
    cipos_pendentes(c, [60, 300, 520, 740], 0, (40, 110), "#1a2a22", "#80ffc8", 6)
def X_m_meio(c):
    lapide(c, 1010, GY + 4, 24, 34, "#4a4a5a") if False else None
    for x in (480, 540): cogumelo_luz(c, x, GY + 8, 26, "#4a8a6a", "#80ffc8")
def X_m_chao(c): pass
def X_m_frente(c): pass

AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], fundo=X_t_fundo, meio=X_t_meio,
                     vivos=[vivo("SOBE", "MEIO", 0, 150, a=1024, b=240, cor="#C080FF", n=10, alfa=0.7, seed=3, periodo=9, plus=True)]),
    "lazer": mais(_AMB_BASE["lazer"], longe=lambda c: lua_ext(c, 380, 130, "#a070ff", 0.45, 120), fundo=X_l_fundo, meio=X_l_meio, chao=X_l_chao,
                  vivos=[vivo("SOBE", "MEIO", 0, 150, a=1024, b=240, cor="#80FFC8", n=10, alfa=0.7, seed=4, periodo=9, plus=True)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio,
                 vivos=[vivo("SOBE", "MEIO", 100, 100, a=800, b=260, cor="#C080FF", n=10, alfa=0.7, seed=5, periodo=9, plus=True)]),
    "comer": mais(_AMB_BASE["comer"], longe=lambda c: lua_ext(c, 380, 130, "#a070ff", 0.45, 120), fundo=X_m_fundo, meio=X_m_meio,
                  vivos=[vivo("SOBE", "MEIO", 0, 150, a=1024, b=240, cor="#C080FF", n=8, alfa=0.7, seed=6, periodo=9, plus=True)]),
}


from props_final import aplicar_final
import props_final_temas
aplicar_final(AMBIENTES, "unicornio_sombrio")
