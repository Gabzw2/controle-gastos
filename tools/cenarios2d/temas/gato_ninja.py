"""Tema GATO NINJA: dojo noturno e telhados com lua.  Trabalho = salao do dojo (armas, boneco de treino); Lazer = telhados da vila sob a lua com ponte e lanternas;
Casa = quarto de tatame com biombo e janela redonda; Comer = casa de cha noturna com lanternas vermelhas."""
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

NOME = "Gato Ninja"
PAL = dict(pedra="#2a2c40", pedra_claro="#4a4c6a", piso="#5a4a36", madeira="#4a3220", metal="#8a90a8", ouro="#c8a850",
           luz="#ffd890", luz2="#ff9a5a", tecido="#a02a2a", neblina="#10122a", folha="#3a6a4a")


def _ceu(c, lx=300, ly=130, r=50, seed=3, vila=True):
    ceus.degrade(c, [(0, "#05071c"), (160, "#101a46"), (300, "#243468"), (448, "#2a3a6a")])
    ceus.estrelas(c, 160, 280, ("#dfe8ff", "#ffffff"), grandes=3, seed=seed)
    lua(c, lx, ly, r, "#8c9ac4", halo="#6a8ae0", k=0.14, seed=seed)
    ceus.nuvens(c, [(120, 90, 90, 14, "#2a3a78"), (420, 190, 100, 14, "#2a3a78")], seed=seed)
    ceus.silhueta(c, 330, 50, 34, "#162050", "#0e1438", haze=0.35, haze_cor="#4a6ab8", seed=seed + 5)
    if vila:
        telhados_curvos(c, 392, "#0c1030", seed=seed, n=7, janelas="#ffcf70")


def _frente(c, seed=3, bam=True):
    rng = np.random.default_rng(seed)
    for x in (50, 190, 1090, 1230):
        bambu(c, x, 470, rng.uniform(400, 520), "#0e2018", 18, True, seed=int(x))
    for x in (400, 820):
        moita(c, x, 456, 70, 40, "#0a1810", "#142a20", seed=int(x))
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(3, 6), hx("#8ab0ff"), rng.uniform(.1, .22))


def _tatame(c, y0=352, y1=432, x0=140, x1=880):
    chaos.tabuas(c, "#5a4a36", seed=3, tile=300)
    c.L.paint(rect(x0, y0, x1, y1), hx("#8a9a5a"), ld=(0, -1), tones=3, grain=0.3, seed=3)
    for x in range(x0, x1 + 1, 120): c.L.fill(rect(x, y0, x + 1, y1), hx("#2a3a1a"))
    c.L.fill(rect(x0, y0, x1, y0 + 1), hx("#2a3a1a")); c.L.fill(rect(x0, y1 - 1, x1, y1), hx("#2a3a1a"))


# ---------------------------------------------------------------------------------------------- TRABALHO (dojo)
def t_longe(c): _ceu(c, 330, 120, 46, 3)
def t_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#3a2a1c", larg=22, seed=3)
    for x0 in (60, 300, 540):
        arq.parede_shoji(c, x0, 80, x0 + 170, 300, "#2a1a10", "#6a7aa8", 28, "#8ab0ff")
    for x in (30, 270, 510, 740):
        arq.pilastra(c, x, 0, 345, 16, cor="#2a1a10")
    arq.viga_teto(c, h=18, cor="#1a1008", passo=128, larg=12)
    arq.rodape(c, 322, 345, "#2a1a10")
    for x in (180, 420, 650): lanterna_papel(c, x, 60, 10, "#ffcf70", fio=60, forca=0.4)
def t_chao(c): _tatame(c)
def t_meio(c):
    rack_armas(c, 120, GY + 2, 100, 74)
    boneco_treino(c, 820, GY + 2, 96); boneco_treino(c, 930, GY + 2, 84)
    kakemono(c, 330, 90, 40, 120, "#e8e0c0", "#7a1a1a")
    kakemono(c, 700, 90, 40, 120, "#e8e0c0", "#7a1a1a", "#2a2a2a")
    ty = mesa(c, 250, GY + 2, w=90, h=22, tampo="#4a3220", perna="#2a1a10")
    pergaminho(c, 240, ty, 22); jarra(c, 270, ty, 12, "#5a6a8a")
    lanterna_pedra(c, 540, GY, 46, "#6a6a7a", "#ffd890", 0.4)
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (telhados)
def l_longe(c): _ceu(c, 160, 130, 70, 5, vila=False)
def l_fundo(c):
    ceus.silhueta(c, 300, 40, 34, "#162050", "#0e1438", haze=0.35, haze_cor="#4a6ab8", seed=15)
    telhados_curvos(c, 300, "#101840", seed=3, n=7, x0=0, x1=768, esc=1.2, janelas="#ffcf70")
    pagode_silh(c, 560, 336, "#080c28", 5, 70, 28, "#ffcf70")
    telhados_curvos(c, 344, "#080c28", seed=6, n=6, x0=0, x1=768, esc=1.5, janelas="#ffcf70")
    for x in (120, 700): lanterna_papel(c, x, 90, 9, "#ff8a4a", fio=30, forca=0.3)
def l_chao(c):
    chaos.terreno(c, "#2e3458", "#1c2040", "rocha", seed=7, amp=6, rim="#6a8ae0")
    for r in range(0, 6):
        y = 312 + r * 20
        for x in range(-10 + (r % 2) * 16, 1030, 32):
            c.L.fill(ell(x, y + 6, 16, 8) & ~ell(x, y + 2, 16, 8) & (pix.YY >= 304), hx("#141838"))
def l_meio(c):
    lanterna_pedra(c, 110, GY + 2, 56, "#6a6a7a", "#ffd890", 0.45)
    ponte_arco(c, 360, 700, GY + 6, 30, "#8a2a2a", True, "#3a2a22")
    torii(c, 880, GY + 4, 150, 150, "#a02a2a", "#14141c", 12)
    bambu(c, 960, GY + 4, 170, "#3a6a4a", 7, True, seed=4)
    moita(c, 250, GY + 2, 50, 26, "#1e4a3a", "#2e6a4a", seed=2)
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (quarto de tatame)
def c_longe(c): _ceu(c, 250, 140, 56, 8)
def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#6a5a48", "#4a3a2c", seed=3, ruido=0.6)
    for x in (30, 360, 740): arq.pilastra(c, x, 0, 345, 16, cor="#2a1a10")
    janela_quadro(c, 120, 70, 300, 240, ceu=None, moldura="#2a1a10", cruz=True)
    c.L.cut(ell(520, 160, 80, 80)); c.L.fill(ell(520, 160, 92, 92) & ~ell(520, 160, 80, 80), hx("#2a1a10")); c.L.cut(ell(520, 160, 80, 80))
    c.L.fill(line([(440, 160), (600, 160)], 2) & ell(520, 160, 92, 92), hx("#2a1a10")); c.L.fill(line([(520, 80), (520, 240)], 2) & ell(520, 160, 92, 92), hx("#2a1a10"))
    c.L.cut(rect(124, 74, 296, 236))
    arq.viga_teto(c, h=16, cor="#1a1008", passo=128, larg=10); arq.rodape(c, 322, 345, "#2a1a10")
    lanterna_papel(c, 400, 50, 10, "#ffcf70", fio=50, forca=0.4)
def c_chao(c): _tatame(c, 350, 436, 100, 920)
def c_meio(c):
    futon(c, 250, GY + 6, 170, "#3a4a8a")
    biombo(c, 800, GY + 2, 170, 120, "#e0d8b8", "#4a3220", "#6a8a5a")
    ty = mesa(c, 640, GY + 2, w=90, h=24, tampo="#4a3220", perna="#2a1a10")
    pergaminho(c, 630, ty, 24); lanterna_pedra(c, 664, ty - 8, 26, "#6a6a7a", "#ffd890", 0.3)
    bau(c, 80, GY + 2, 50, 30, "#4a3220", "#8a90a8")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (casa de cha)
def m_longe(c): _ceu(c, 700, 120, 48, 11)
def m_fundo(c):
    ceus.silhueta(c, 320, 40, 34, "#162050", "#0e1438", haze=0.35, haze_cor="#4a6ab8", seed=19)
    telhados_curvos(c, 338, "#0c1030", seed=9, n=7, x0=0, x1=768, janelas="#ffcf70")
    c.L.paint(rect(0, 0, 768, 28), hx("#2a1a10"), ld=(0, -1), tones=3)
    for x in (40, 384, 728): c.L.paint(rect(x - 8, 20, x + 8, 345), hx("#3a2410"), ld=(-1, 0), tones=3)
    for x0 in (130, 480):   # cortinas noren
        for k in range(5):
            c.L.paint(rect(x0 + k * 30, 24, x0 + k * 30 + 27, 110), hx("#a02a2a" if k % 2 == 0 else "#e8e0c0"), ld=(-0.5, -0.5), tones=3)
    for x in (110, 250, 400, 550, 660): lanterna_vermelha(c, x, 150 if x != 400 else 120, 13, "#e03a2a", fio=100 if x != 400 else 70)
    c.L.paint(rect(0, 300, 768, 308), hx("#3a2410"), ld=(0, -1), tones=3)
def m_chao(c): chaos.tabuas(c, "#4a3624", seed=6, tile=220)
def m_meio(c):
    balcao(c, 190, GY + 4, 260, 56, "#5a3a20", "#7a4a28", "#c8a850")
    for x in (110, 190, 270): tigela(c, x, GY - 52, 18, "#f0e8e0", "#e8c070")
    caldeirao(c, 330, GY - 56, 16, "#3a3a44", "#c8803a", fogo=False)
    for x in (560, 760):
        ty = mesa(c, x, GY + 4, w=130, h=28, tampo="#5a3a20", perna="#2a1a10", toalha="#a02a2a" if x > 600 else None)
        tigela(c, x - 28, ty, 16, "#f0e8e0", "#e8c070"); tigela(c, x + 26, ty, 16, "#f0e8e0", "#c8803a"); jarra(c, x, ty, 12, "#5a6a8a")
        banco(c, x - 60, GY + 4, 40, "#4a3220"); banco(c, x + 60, GY + 4, 40, "#4a3220")
    barril(c, 960, GY + 4, 30, 40, "#5a3a20")
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_NOITE = ("#05071C", "#2A3A6A")
def _brilho(n=30): return emissor("BRILHO", n, 0, 60, 1024, 380, "#8AB0FF", tam=1.3, periodo=6)
def _nuv(): return vivo("NUVENS", "LONGE", 0, 80, a=512, b=120, cor="#2A3A78", n=3, alfa=0.6, seed=3, periodo=45)
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_NOITE, luz=("#FFD890", "#0A0C20"),
                    emissores=[_brilho(24)], vivos=[vivo("FEIXE", "FUNDO", 100, 70, a=80, b=270, cor="#8AB0FF", n=1, alfa=0.18, seed=2), vivo("FEIXE", "FUNDO", 580, 70, a=80, b=270, cor="#8AB0FF", n=1, alfa=0.16, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#8AB0FF", "#0A0C20"),
                 emissores=[_brilho(36), emissor("VAGALUME", 10, 24, 200, 1000, 390, "#FFF0A0", "#C8FF90", tam=1.4, periodo=12, frente=True)],
                 vivos=[_nuv(), vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#0A0C20", n=3, seed=4), vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=250, cor="#FFFFFF", n=26, alfa=0.9, seed=5, periodo=4)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOITE, luz=("#FFD890", "#0A0C20"),
                emissores=[_brilho(22)], vivos=[vivo("FEIXE", "FUNDO", 470, 70, a=100, b=270, cor="#8AB0FF", n=1, alfa=0.2, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_NOITE, luz=("#FF9A5A", "#0A0C20"),
                 emissores=[_brilho(26), emissor("FAISCA", 8, 180, 300, 340, 360, "#FFB060", tam=1.2, periodo=3)],
                 vivos=[_nuv(), vivo("COLUNA", "MEIO", 330, 320, a=70, b=14, cor="#F0F0F0", n=5, alfa=0.2, seed=6, periodo=4.5)]),
}

# ====== CAPRICHO (rodada 2)
def X_t_fundo(c):
    c.L.paint(rect(330, 18, 440, 52), hx("#4a2e1a"), ld=(0, -1), tones=3); c.L.fill(rect(338, 26, 432, 44), hx("#e8dcc0"))
    for i in range(5): c.L.fill(rect(346 + i * 18, 30, 354 + i * 18, 40), hx("#2a1a10"))
    alvo_arco(c, 270, 175, 0, 0) if False else None
    quadro_pequeno(c, 6, 120, 0, 0) if False else None
    for x in (255, 485):
        c.L.paint(rect(x - 20, 100, x + 20, 220), hx("#4a3220"), ld=(-0.6, -0.4), tones=3)
        alvo_arco(c, x, 160, 16, "#e8dcc0", "#a02a2a", 2)
    luz_prop(c, 215, 150, 90, "#8ab0ff", 0.35, glow=0.0); luz_prop(c, 515, 150, 90, "#8ab0ff", 0.3, glow=0.0)
    guirlanda(c, 60, 700, 36, ("#fff0b0", "#ffcf70"), 14, 10, luz=True, seed=2)
def X_t_meio(c):
    taiko(c, 60, GY + 4, 26)
    for x in (700, 740): zabuton(c, x, GY + 8)
    sandalias(c, 36, GY + 10) if False else None
    incensario(c, 640, GY + 6); andon(c, 1000, GY + 4, 70)
    sandalias(c, 1000, GY + 14, "#6a4a2a")
def X_t_chao(c):
    c.L.fill(rect(140, 372, 880, 372), hx("#2a3a1a"))
def X_t_frente(c):
    galho_frente(c, -1, "#06100a", ("#0e2018", "#0e2018"), seed=4, comp=220, folha="#0e2018", n_flor=14)

def X_l_fundo(c):
    guirlanda(c, 0, 380, 160, ("#ff8a4a", "#ffd890", "#ff5a4a"), 8, 20, luz=True, seed=1)
    guirlanda(c, 380, 768, 180, ("#ffd890", "#ff8a4a"), 8, 20, luz=True, seed=2)
    for x, y in ((90, 220), (330, 236), (640, 230)): furin(c, x, y)
    c.L.glow(560, 280, 120, hx("#ffcf70"), 0.15, ry=60)
def X_l_meio(c):
    hokora(c, 220, GY + 4, 60); furin(c, 260, GY - 50) if False else None
    sacos(c, 1000, GY + 4, 2, "#8a7a5a", 26, 30)
    for x in (30, 60): barril(c, x, GY + 4, 24, 30, "#5a3a20")
    c.L.paint(poly([(740, GY + 4), (740, GY - 18), (800, GY - 18), (800, GY + 4)]), hx("#3a2a22"), ld=(-0.5, -0.5), tones=3)
    for i in range(4): c.L.fill(rect(744 + i * 14, GY - 22 - (i % 2) * 3, 754 + i * 14, GY - 18), hx("#2a2a3a"))
def X_l_chao(c): pegadas_gato(c, 380, 640, 410, 9, "#0a0e22", 100, 8)
def X_l_frente(c): galho_frente(c, 1, "#06100a", ("#0e2018", "#0e2018"), seed=6, comp=240, folha="#0e2018", n_flor=16)

def X_c_fundo(c):
    c.L.paint(rect(620, 100, 740, 300), hx("#3a2a1c"), ld=(-0.6, -0.4), tones=3)
    c.L.fill(rect(630, 110, 730, 290), hx("#8a7a58"))
    c.L.paint(rect(636, 116, 684, 220), hx("#e8e0c0"), ld=(0, -1), tones=3); c.L.fill(rect(655, 130, 665, 200), hx("#2a2a2a"))
    c.L.paint(rect(620, 296, 740, 312), hx("#2a1a10"), ld=(0, -1), tones=3)
    c.L.fill(rect(700, 270, 704, 296), hx("#3a6a4a")); c.L.fill(ell(702, 262, 8, 12), hx("#e87a9a")); c.L.fill(ell(698, 258, 5, 7), hx("#ffc0d0"))
    katana_rack(c, 322, 120, 90)
    c.L.paint(ell(360, 190, 20, 24), hx("#e8dcc0"), ld=(-0.5, -0.8), tones=3); c.L.fill(rect(350, 186, 356, 188), hx("#2a1a10")); c.L.fill(rect(364, 186, 370, 188), hx("#2a1a10")); c.L.fill(ell(360, 198, 6, 2), hx("#a02a2a"))
    luz_prop(c, 210, 150, 100, "#8ab0ff", 0.35, glow=0.0); luz_prop(c, 520, 160, 90, "#8ab0ff", 0.3, glow=0.0)
    luz_prop(c, 670, 200, 70, "#ffd890", 0.3, glow=0.2)
def X_c_meio(c):
    andon(c, 360, GY + 6, 56, "#3a2210", "#ffe0a0", 0.45)
    incensario(c, 720, GY + 6) if False else None
    zabuton(c, 600, GY + 10, 34)
    c.L.paint(rect(940, GY - 40, 990, GY + 4), hx("#4a3220"), ld=(-0.8, -0.3), tones=3); c.L.fill(rect(944, GY - 36, 986, GY - 30), hx("#2a1a10"))
def X_c_chao(c): pass
def X_c_frente(c): pass

def X_m_fundo(c):
    for i, x in enumerate((60, 230, 540)):
        c.L.paint(rect(x, 170, x + 44, 270), hx("#e8dcc0"), ld=(-0.4, -0.6), tones=3); c.L.fill(rect(x, 170, x + 44, 173), hx("#4a2e1a")); c.L.fill(rect(x, 267, x + 44, 270), hx("#4a2e1a"))
        for r in range(5): c.L.fill(rect(x + 8, 184 + r * 15, x + 36 - (r * 7) % 14, 187 + r * 15), hx("#2a1a10"))
    prateleira(c, 640, 215, 110, "frascos", "#4a2e1a", seed=2)
    for x in (680, 720): c.L.fill(line([(x, 28), (x, 60)], 1), hx("#e8e0c0")); c.L.fill(ell(x, 68, 5, 9), hx("#c8503a"))
    for x in (130, 480): luz_prop(c, x + 70, 100, 80, "#ff5a3a", 0.3, glow=0.0)
    guirlanda(c, 20, 740, 118, ("#ffd890", "#ff9a5a"), 18, 14, luz=True, seed=3)
def X_m_meio(c):
    for x in (110, 150, 230, 270): garrafa_sake(c, x, GY - 52, 22, ("#e8e0d0", "#c8a060", "#a8c8a0", "#e8e0d0")[x % 4])
    dango(c, 300, GY - 52); 
    for x in (60, 100, 150): c.L.paint(rect(x - 8, GY - 22, x + 8, GY + 4), hx("#4a3220"), ld=(-0.8, 0), tones=3) if False else None
    for x in (140, 220): banco(c, x, GY + 4, 34, "#4a3220")
    lanterna_pedra(c, 1000, GY + 4, 48, "#6a6a7a", "#ffd890", 0.4)
def X_m_chao(c): pegadas_gato(c, 400, 640, 414, 8, "#2a1a0a", 90, 5)
def X_m_frente(c): galho_frente(c, 1, "#06100a", ("#0e2018", "#0e2018"), seed=8, comp=240, folha="#0e2018", n_flor=16)

AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], fundo=X_t_fundo, meio=X_t_meio, chao=X_t_chao, frente=X_t_frente,
                     vivos=[vivo("COLUNA", "MEIO", 640, 340, a=60, b=10, cor="#E8E8F0", n=4, alfa=0.2, seed=2, periodo=5), vivo("SOBE", "MEIO", 100, 120, a=800, b=240, cor="#8AB0FF", n=8, alfa=0.5, seed=4, periodo=10, plus=True)]),
    "lazer": mais(_AMB_BASE["lazer"], longe=lambda c: lua_ext(c, 160, 130, "#a8c0ff", 0.45, 120), fundo=X_l_fundo, meio=X_l_meio, chao=X_l_chao, frente=X_l_frente,
                  vivos=[vivo("CHAMA", "MEIO", 214, 330, a=8, b=12, cor="#FFD890", cor2="#FF8A4A", n=1, alfa=0.0, seed=1) if False else vivo("SOBE", "MEIO", 0, 200, a=1024, b=190, cor="#FFD890", n=8, alfa=0.6, seed=5, periodo=9, plus=True)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio, chao=X_c_chao,
                 vivos=[vivo("COLUNA", "MEIO", 360, 330, a=50, b=10, cor="#E8E8F0", n=3, alfa=0.18, seed=7, periodo=5), vivo("SOBE", "MEIO", 100, 100, a=800, b=260, cor="#8AB0FF", n=8, alfa=0.5, seed=6, periodo=10, plus=True)]),
    "comer": mais(_AMB_BASE["comer"], longe=lambda c: lua_ext(c, 400, 110, "#a8c0ff", 0.4, 120), fundo=X_m_fundo, meio=X_m_meio, chao=X_m_chao, frente=X_m_frente,
                  vivos=[vivo("SOBE", "MEIO", 80, 200, a=300, b=140, cor="#FFB060", n=8, alfa=0.7, seed=3, periodo=6, plus=True)]),
}
