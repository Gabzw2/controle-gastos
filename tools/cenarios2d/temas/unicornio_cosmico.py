"""Tema UNICORNIO COSMICO: prado estelar.  Trabalho = observatorio no prado com telescopio e mesa; Lazer = prado com riacho de estrelas e planeta gigante;
Casa = tenda estelar com almofadas e cama de nuvem; Comer = mesa de frutas astrais sob a arvore de cristal."""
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
NOME = "Unicórnio Cósmico"
PAL = dict(pedra="#2a2a6a", pedra_claro="#5a5aa0", piso="#2a3a7a", madeira="#4a3a8a", metal="#a0b0e8", ouro="#ffe08a",
           luz="#cfc0ff", luz2="#7ff0ff", tecido="#6a3aaa", neblina="#141040", folha="#4a9ad0")


def _ceu(c, seed=3, planeta=True):
    ceus.degrade(c, [(0, "#04021a"), (150, "#0e0a44"), (290, "#2a1a80"), (448, "#3a2a90")])
    ceus.nebulosa(c, ["#6a2ac0", "#2a8ae0", "#e04ab0"], 10, 330, seed=seed, forca=0.55, brilho=0.12)
    ceus.estrelas(c, 280, 330, ("#dfe8ff", "#ffe8ff", "#ffffff"), grandes=7, seed=seed)
    if planeta:
        ceus.astro(c, 130, 140, 70, "#d86ab0", bandas=((-0.5, 0.2, "#8a3a9a", 0.35), (0.1, 0.2, "#ffc0e0", 0.2), (0.55, 0.2, "#6a2a8a", 0.4)), anel=("#e8c0ff", 1.9, 0.38, 4), brilho=0.25, seed=2)
    ceus.astro(c, 400, 90, 18, "#8ad8ff", brilho=0.3, seed=4)
    ceus.silhueta(c, 372, 30, 40, "#1a1260", "#10083c", haze=0.35, haze_cor="#6a4ad0", seed=seed + 2)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (90, 1190):
        crystal(c.L, x, 470, 130, "#a08aff", glow=0.7, tilt=0.1 if x < 600 else -0.1)
    for x in (330, 640, 940):
        flor_alta(c, x, 470, rng.uniform(150, 230), ["#7ff0ff", "#ff9ad8", "#cfc0ff"][int(x) % 3], "#ffe08a", "#2a6a9a")
    for _ in range(44):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(2, 7), hx("#cfc0ff" if rng.random() < .6 else "#7ff0ff"), rng.uniform(.12, .32))


def _prado(c, seed=3, base="#2a4a8a", rim="#7ff0ff"):
    chaos.terreno(c, base, "#1a2a62", "grama", seed=seed, amp=12, rim=rim, tufos="#5a8ae0")
    rng = np.random.default_rng(seed)
    for _ in range(60):
        x = rng.uniform(0, 1024); y = rng.uniform(318, 440)
        cor = ["#7ff0ff", "#ff9ad8", "#ffe08a", "#cfc0ff"][int(rng.integers(0, 4))]
        c.L.fill(ell(x, y, 2.2, 2.2), hexa(cor)); c.L.glow(x, y, 7, hexa(cor), 0.25)


# ---------------------------------------------------------------------------------------------- TRABALHO (observatorio no prado)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    ceus.silhueta(c, 300, 30, 40, "#1a1260", "#10083c", haze=0.3, haze_cor="#6a4ad0", seed=9)
    constelacao(c, [(90, 70), (140, 110), (200, 80), (250, 130)], "#cfe8ff"); constelacao(c, [(520, 60), (580, 100), (640, 70), (700, 120)], "#ffe8c0")
    ceus.torres(c, [(560, 40, 120, "cupula")], 346, "#2a2a6a", janelas="#7ff0ff")
    arvore_cristal_fina(c, 90, 346, 190, "#7ff0ff", "#cfc0ff", "#3a3a7a", seed=2)
    for x in (260, 400): cristal_flutuante(c, x, 200 + (x % 50), 28, "#7ff0ff")
def t_chao(c): _prado(c, 3)
def t_meio(c):
    telescopio(c, 150, GY + 2, -55, 130, cor="#8a9ae0", ouro="#ffe08a")
    ty = mesa(c, 770, GY + 4, w=170, h=38, tampo="#4a3a8a", perna="#2a1a6a", toalha="#2a2a7a")
    planetario(c, 770, ty - 4, 20) if False else None
    pergaminho(c, 730, ty, 28); orbe(c, 800, ty - 10, 9, "#7ff0ff"); livro_aberto(c, 850, ty - 2, 34, luz="#cfc0ff", forca=0.3)
    esfera_armilar(c, 940, GY + 4, 24, "#ffe08a", "#7ff0ff")
    pedestal(c, 290, GY + 2, 40, 28, "#4a4aa0"); cristal_flutuante(c, 290, GY - 56, 26, "#ff9ad8")
    flor_alta(c, 560, GY + 8, 50, "#7ff0ff", "#ffe08a"); flor_alta(c, 600, GY + 10, 40, "#ff9ad8", "#ffe08a")
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (riacho de estrelas)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    ceus.silhueta(c, 300, 40, 40, "#1a1260", "#10083c", haze=0.3, haze_cor="#6a4ad0", seed=15)
    ceus.astro(c, 560, 120, 80, "#5ad0ff", bandas=((0.0, 0.3, "#2a7ac0", 0.35),), anel=("#cfe8ff", 1.7, 0.3, 3), brilho=0.25, seed=6)
    ceus.ilhas(c, [(150, 160, 50), (390, 90, 36)], cor="#3a3a8a", topo="#5a9ad0", cascata="#7ff0ff")
    for x, h in ((80, 70), (330, 90), (680, 60)): crystal(c.L, x, 346, h, "#a08aff" if x % 2 else "#7ff0ff", glow=0.6)
def l_chao(c):
    _prado(c, 6)
    # riacho de estrelas
    pts = [(x, 392 + 26 * np.sin(x / 120.0) + 20) for x in range(-20, 1050, 20)]
    c.L.paint(line(pts, 28) & (pix.YY >= 330), hx("#4a8ae0"), ld=(0, -1), tones=3)
    rng = np.random.default_rng(3)
    for (x, y) in pts[::1]:
        c.L.glow(x, y, 20, hx("#7ff0ff"), 0.1)
    for _ in range(36):
        x = rng.uniform(0, 1024); y = 392 + 26 * np.sin(x / 120.0) + 20 + rng.uniform(-8, 8)
        c.L.fill(ell(x, y, 1.6, 1.6), hx("#ffffff"))
def l_meio(c):
    ponte_arco(c, 120, 330, GY + 6, 20, "#a08aff", True, "#4a3a8a")
    cristal_flutuante(c, 600, GY - 110, 32, "#7ff0ff"); cristal_flutuante(c, 800, GY - 150, 26, "#ff9ad8")
    arvore_cristal_fina(c, 960, GY + 6, 170, "#7ff0ff", "#cfc0ff", "#3a3a7a", seed=4)
    for x in (450, 520): flor_alta(c, x, GY + 8, 44, "#ff9ad8", "#ffe08a")
    estrela_chao(c, 700, GY + 12, 5, "#fff2a0"); cometa(c, 700, GY - 120, 50, "#7ff0ff", -0.4)
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (tenda estelar)
def c_longe(c): _ceu(c, 9, False)
def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#2a2a7a", "#1a1a5a", seed=3, ruido=0.6)
    # tecido da tenda: faixas inclinadas convergindo no topo
    for k in range(-6, 7):
        c.L.fill(poly([(384 + k * 16, 0), (384 + k * 16 + 8, 0), (384 + k * 70 + 36, 345), (384 + k * 70, 345)]), hx("#3a3a9a" if k % 2 else "#2a2a7a"))
    rng = np.random.default_rng(4)
    for _ in range(70):
        x = rng.uniform(0, 768); y = rng.uniform(0, 330); c.L.fill(rect(x, y, x + 1, y + 1), hx("#ffe8a0"))
    c.L.cut(poly([(300, 345), (384, 120), (468, 345)])); c.L.fill(poly([(300, 345), (384, 120), (468, 345)]), hx("#10083c")); c.L.cut(poly([(310, 345), (384, 140), (458, 345)]))
    c.L.paint(poly([(290, 345), (384, 100), (478, 345), (462, 345), (384, 128), (306, 345)]), hx("#6a3aaa"), ld=(-0.5, -0.8), tones=3)
    for x in (90, 680): lanterna_papel(c, x, 90, 11, "#cfc0ff", fio=90, forca=0.4)
    arq.rodape(c, 330, 345, "#1a1a5a")
def c_chao(c): chaos.tabuas(c, "#3a3a8a", seed=3, tile=260); tapete_redondo(c, 512, 410, 280, 24, "#4a2a9a", "#ffe08a")
def c_meio(c):
    cama(c, 760, GY + 4, 170, estrutura="#4a3a8a", colcha="#6a3aaa", travesseiro="#e8e0ff", altura=32)
    nuvem_prop(c, 150, GY - 6, 60, "#9a8ae0", "#4a3a8a"); nuvem_prop(c, 230, GY + 4, 48, "#9a8ae0", "#4a3a8a")
    pedestal(c, 330, GY + 4, 40, 28, "#4a4aa0"); orbe(c, 330, GY - 50, 10, "#7ff0ff")
    cristal_flutuante(c, 920, GY - 110, 28, "#ff9ad8")
    novelo(c, 500, GY + 10, 8, "#7ff0ff"); estrela_chao(c, 580, GY + 12, 4, "#fff2a0")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (frutas astrais)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    ceus.silhueta(c, 310, 30, 40, "#1a1260", "#10083c", haze=0.3, haze_cor="#6a4ad0", seed=21)
    arvore_cristal_fina(c, 70, 346, 210, "#7ff0ff", "#cfc0ff", "#3a3a7a", seed=5); arvore_cristal_fina(c, 700, 346, 190, "#ff9ad8", "#cfc0ff", "#4a2a6a", seed=7)
    for x, y in ((260, 150), (420, 90), (530, 200)): cristal_flutuante(c, x, y, 24, "#cfc0ff")
    for x in (60, 330, 460, 700): lanterna_papel(c, x, 60 + (x % 5) * 8, 10, "#7ff0ff", fio=0, forca=0.35)
def m_chao(c): _prado(c, 8, "#2a3a8a", "#ff9ad8")
def m_meio(c):
    ty = mesa(c, 780, GY + 4, w=260, h=38, tampo="#4a3a8a", perna="#2a1a6a", toalha="#3a2a8a")
    for x, cc in ((700, "#7ff0ff"), (750, "#ff9ad8"), (800, "#ffe08a"), (850, "#cfc0ff")): fruta(c, x, ty, 7, cc, "#4a9ad0"); c.L.glow(x, ty - 6, 16, hexa(cc), 0.3)
    tigela(c, 730, ty, 18, "#cfc0ff", "#7ff0ff"); jarra(c, 880, ty, 16, "#4a8ae0"); calice(c, 820, ty, "#a0b0e8", "#ff9ad8")
    banco(c, 700, GY + 6, 56, "#4a3a8a"); banco(c, 860, GY + 6, 56, "#4a3a8a")
    flor_alta(c, 140, GY + 8, 60, "#7ff0ff", "#ffe08a"); flor_alta(c, 190, GY + 10, 46, "#ff9ad8", "#ffe08a")
    cristal_flutuante(c, 300, GY - 80, 28, "#7ff0ff")
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_NOITE = ("#04021A", "#3A2A90")
def _br(n=34): return emissor("BRILHO", n, 0, 60, 1024, 380, "#CFC0FF", "#7FF0FF", tam=1.5, periodo=6)
def _vg(n=12): return emissor("VAGALUME", n, 24, 120, 1000, 390, "#7FF0FF", "#FF9AD8", tam=1.5, periodo=11, frente=True)
def _est(): return vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=300, cor="#FFFFFF", n=40, alfa=0.9, seed=3, periodo=4)
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_NOITE, luz=("#CFC0FF", "#0E0A34"),
                    emissores=[_br(), _vg()], vivos=[_est(), vivo("COMETA", "LONGE", 60, 30, a=240, b=100, cor="#7FF0FF", n=1, alfa=0.9, seed=2, periodo=9), vivo("CRISTAL", "FUNDO", 240, 180, a=200, b=100, cor="#FFFFFF", n=10, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#7FF0FF", "#0E0A34"),
                 emissores=[_br(40), _vg(18)], vivos=[_est(), vivo("COMETA", "LONGE", 160, 30, a=240, b=110, cor="#FFD8FF", n=1, alfa=0.9, seed=4, periodo=7), vivo("SOBE", "MEIO", 0, 330, a=1024, b=80, cor="#7FF0FF", n=14, alfa=0.6, seed=5, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOITE, luz=("#CFC0FF", "#0E0A34"),
                emissores=[_br(24)], vivos=[vivo("ESTRELAS", "FUNDO", 0, 0, a=768, b=330, cor="#FFE8A0", n=26, alfa=0.8, seed=3, periodo=5)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_NOITE, luz=("#CFC0FF", "#0E0A34"),
                 emissores=[_br(), _vg()], vivos=[_est(), vivo("CRISTAL", "FUNDO", 100, 100, a=560, b=200, cor="#FFFFFF", n=12, seed=4)]),
}

# ====== CAPRICHO (rodada 2)
def X_t_fundo(c):
    mobile_planetas(c, 200, 190) if False else None
    for x in (40, 700): cristal_flutuante(c, x, 240, 22, "#ff9ad8")
    c.L.glow(384, 330, 260, hx("#7ff0ff"), 0.12, ry=24)
    luz_prop(c, 560, 200, 120, "#7ff0ff", 0.3, "PULSO", glow=0.0)
def X_t_meio(c):
    chifre_cristal(c, 1000, GY + 4, 80); jarro_estrelas(c, 400, GY + 4, 22, "#cfc0ff") if False else None
    mapa_estelar(c, 460, GY - 60, 0) if False else None
    jarro_estrelas(c, 60, GY + 4, 24, "#7ff0ff")
def X_t_chao(c): pass
def X_t_frente(c): pass

def X_l_fundo(c):
    for x, y in ((240, 200), (500, 220), (640, 180)): borboleta(c, x, y, 0.9, "#7ff0ff", "#ff9ad8")
    c.L.glow(384, 340, 260, hx("#7ff0ff"), 0.14, ry=22)
def X_l_meio(c):
    chifre_cristal(c, 40, GY + 4, 84, "#7ff0ff", "#cfc0ff", "#3a3a8a") if False else None
    jarro_estrelas(c, 700, GY + 4, 22, "#ffe08a"); jarro_estrelas(c, 740, GY + 4, 18, "#7ff0ff")
def X_l_chao(c): pass
def X_l_frente(c): pass

def X_c_fundo(c):
    mobile_planetas(c, 180, 40, ("#ff9ad8", "#7ff0ff", "#ffe08a")); mobile_planetas(c, 600, 50, ("#7ff0ff", "#ffe08a", "#ff9ad8"))
    mapa_estelar(c, 100, 200, 30); mapa_estelar(c, 670, 190, 30)
    prateleira(c, 120, 270, 90, "frascos", "#4a3a8a", seed=2) if False else None
    luz_prop(c, 384, 200, 140, "#cfc0ff", 0.4, "PULSO", glow=0.0)
def X_c_meio(c):
    chifre_cristal(c, 560, GY + 4, 70, "#cfc0ff", "#ff9ad8", "#3a3a8a") if False else None
    jarro_estrelas(c, 460, GY + 4, 22, "#ffe08a"); chifre_cristal(c, 40, GY + 4, 84)
def X_c_chao(c): pass
def X_c_frente(c): cortina_frente(c, 1, "#2a1a6a", "#ffe08a", 90, 240, 3)

def X_m_fundo(c):
    guirlanda(c, 0, 768, 40, ("#7ff0ff", "#ff9ad8", "#ffe08a"), 18, 16, luz=True, seed=3)
    for x, y in ((130, 240), (480, 250)): c.L.glow(x, y, 60, hx("#cfc0ff"), 0.1, ry=30)
def X_m_meio(c):
    chifre_cristal(c, 40, GY + 4, 84) if False else None
    jarro_estrelas(c, 410, GY + 4, 22, "#ffe08a"); chifre_cristal(c, 1000, GY + 4, 76, "#ff9ad8", "#cfc0ff")
def X_m_chao(c): pass
def X_m_frente(c): pass

AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], longe=lambda c: lua_ext(c, 400, 90, "#cfe8ff", 0.45, 110), fundo=X_t_fundo, meio=X_t_meio,
                     vivos=[vivo("SOBE", "MEIO", 0, 150, a=1024, b=240, cor="#7FF0FF", n=10, alfa=0.7, seed=3, periodo=9, plus=True)]),
    "lazer": mais(_AMB_BASE["lazer"], longe=lambda c: lua_ext(c, 400, 90, "#cfe8ff", 0.45, 110), fundo=X_l_fundo, meio=X_l_meio,
                  vivos=[vivo("SOBE", "MEIO", 0, 150, a=1024, b=240, cor="#CFC0FF", n=10, alfa=0.7, seed=4, periodo=9, plus=True)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio, frente=X_c_frente,
                 vivos=[vivo("SOBE", "MEIO", 100, 100, a=800, b=260, cor="#CFC0FF", n=8, alfa=0.7, seed=5, periodo=9, plus=True)]),
    "comer": mais(_AMB_BASE["comer"], longe=lambda c: lua_ext(c, 400, 90, "#cfe8ff", 0.45, 110), fundo=X_m_fundo, meio=X_m_meio,
                  vivos=[vivo("SOBE", "MEIO", 0, 150, a=1024, b=240, cor="#FFE08A", n=8, alfa=0.7, seed=6, periodo=9, plus=True)]),
}
