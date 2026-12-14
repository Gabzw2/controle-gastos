"""Tema GATO CORVO: vila ninja sob lua vermelha, corvos.  Trabalho = patio de treino com troncos e alvos; Lazer = encosta da floresta com ponte de corda, riacho e corvos;
Casa = casa de madeira com lareira central e pergaminhos; Comer = barraca de macarrao na rua da vila."""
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
NOME = "Gato Corvo"
PAL = dict(pedra="#3a2630", pedra_claro="#5a3a44", piso="#4a3224", madeira="#3a2418", metal="#8a8a98", ouro="#c8a060",
           luz="#ff9a70", luz2="#ff6a4a", tecido="#8a1a1a", neblina="#1a0a10", folha="#2a4a3a")


def _ceu(c, lx=330, ly=150, r=78, seed=3, vila=True):
    ceus.degrade(c, [(0, "#10040c"), (170, "#2a0a18"), (300, "#4a1424"), (448, "#3a1420")])
    ceus.estrelas(c, 70, 220, ("#ffd8d0", "#ffffff"), grandes=1, seed=seed)
    lua(c, lx, ly, r, "#a83a3a", halo="#ff4a3a", seed=seed)
    ceus.nuvens(c, [(100, 80, 100, 12, "#3a1020"), (430, 220, 110, 12, "#3a1020")], seed=seed)
    ceus.silhueta(c, 335, 46, 32, "#240a14", "#180610", haze=0.3, haze_cor="#8a2a3a", seed=seed + 4)
    ceus.arvores_silh(c, 400, "#0e0408", n=22, h=(70, 150), larg=(14, 26), tipo="pinheiro", seed=seed)
    if vila:
        telhados_curvos(c, 405, "#0a0306", seed=seed, n=5, x0=60, x1=480, janelas="#ff9a50")


def _corvos_frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (60, 1210):
        arvore_morta(c, x, 470, 360, "#0a0306", seed=int(x))
    for x in (400, 820):
        c.L.paint(poly([(x - 10, 0), (x, 60 + x % 40), (x + 10, 0)]), hx("#0a0306"), ld=(-0.5, -1), tones=3)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(3, 7), hx("#ff6a4a"), rng.uniform(.08, .2))


def _corvo(c, x, y, s=1.0, dir=1):
    col = (14, 10, 16)
    c.L.fill(ell(x, y, 8 * s, 4.5 * s), col); c.L.fill(ell(x + 8 * dir * s, y - 2 * s, 4 * s, 3.5 * s), col)
    c.L.fill(poly([(x + 11 * dir * s, y - 2 * s), (x + 17 * dir * s, y - 1 * s), (x + 11 * dir * s, y)]), (60, 50, 40))
    c.L.fill(poly([(x - 8 * dir * s, y), (x - 17 * dir * s, y + 4 * s), (x - 14 * dir * s, y - 1 * s)]), col)
    c.L.fill(ell(x + 9 * dir * s, y - 3 * s, 1, 1), (255, 80, 60))


# ---------------------------------------------------------------------------------------------- TRABALHO (patio de treino)
def t_longe(c): _ceu(c, 330, 150, 78, 3)
def t_fundo(c):
    ceus.silhueta(c, 300, 40, 40, "#240a14", "#180610", haze=0.3, haze_cor="#8a2a3a", seed=9)
    telhados_curvos(c, 340, "#12060c", seed=5, n=6, x0=0, x1=768, esc=1.5, janelas="#ff9a50")
    cerca(c, 0, 768, 346, 46, "#3a2418", 16)
    for x in (130, 640): lanterna_papel(c, x, 200, 10, "#ff7a40", fio=0, forca=0.4); c.L.fill(rect(x - 2, 200, x + 2, 346), hx("#2a1810"))
def t_chao(c): chaos.terreno(c, "#4a3226", "#2e1c16", "terra", seed=5, amp=8, rim="#8a3a2a"); chaos.pedras_caminho(c, 420, 60, 960, 90, "#5a4034", seed=4)
def t_meio(c):
    luz_sol(c, 330, 60, "#ff7a5a", 0.4)
    for x, h in ((120, 120), (190, 100), (260, 130)):   # troncos de treino
        c.L.paint(rect(x - 14, GY - h, x + 14, GY + 4), hx("#5a3a24"), ld=(-1, 0), tones=4, grain=0.4, seed=x)
        c.L.paint(ell(x, GY - h, 14, 5), hx("#7a5a3a"), ld=(0, -1), tones=3)
        c.L.fill(rect(x - 14, GY - h * 0.6, x + 14, GY - h * 0.6 + 3), (140, 40, 40))
    boneco_treino(c, 760, GY + 4, 100)
    c.L.fill(line([(900, GY - 40), (900, GY + 4)], 3), (60, 40, 24)); c.L.fill(line([(960, GY - 40), (960, GY + 4)], 3), (60, 40, 24))
    for cx_ in (900, 960):
        c.L.fill(ell(cx_, GY - 70, 18, 18), hx("#d8c8a0")); c.L.fill(ell(cx_, GY - 70, 12, 12), hx("#b02a2a")); c.L.fill(ell(cx_, GY - 70, 5, 5), hx("#d8c8a0"))
        c.L.fill(rect(cx_ - 2, GY - 52, cx_ + 2, GY - 40), (60, 40, 24))
    rack_armas(c, 1000, GY + 4, 80, 66)
    lanterna_pedra(c, 330, GY, 48, "#5a5a6a", "#ff9a60", 0.4)
    pix.outline(c.L, 0.3)
def t_frente(c): _corvos_frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (encosta e ponte)
def l_longe(c): _ceu(c, 200, 120, 90, 7, False)
def l_fundo(c):
    ceus.silhueta(c, 280, 50, 40, "#2a0e18", "#1a0810", haze=0.3, haze_cor="#8a2a3a", seed=14)
    ceus.arvores_silh(c, 345, "#10060a", n=26, h=(100, 220), larg=(16, 30), tipo="pinheiro", seed=6)
    for x, y in ((80, 100), (300, 70), (560, 120), (690, 60)): _corvo(c, x, y + 20, 1.0, 1 if x % 2 else -1)
    cachoeira(c, 600, 160, 346, 16, "#c8a8b8", True, "#5a2a40")
    for x in (180, 440): arvore_morta(c, x, 346, 210, "#0a0306", seed=x)
def l_chao(c):
    chaos.terreno(c, "#2e2430", "#1c121c", "rocha", seed=3, amp=18, rim="#a04a4a")
    chaos.poca(c, 700, 420, 240, 18, cor="#5a2030", brilho="#ff7a6a", seed=2)
def l_meio(c):
    luz_sol(c, 200, 60, "#ff6a5a", 0.35)
    ponte_arco(c, 60, 330, GY + 6, 14, "#3a2418", True, "#3a2418")
    for x in (80, 300): rock(c.L, x, GY + 6, 30, 26, hx("#3a3040")) if False else None
    arvore_morta(c, 920, GY + 6, 170, "#120a10", seed=7)
    for x in (480, 560): c.L.paint(ell(x, GY - 6, 26, 16), hx("#3a3040"), ld=(-0.5, -0.8), tones=4, grain=0.4, seed=x)
    _corvo(c, 480, GY - 24, 1.4, -1); _corvo(c, 930, GY - 130, 1.2, 1); _corvo(c, 130, GY - 18, 1.2, 1)
    lanterna_pedra(c, 400, GY, 40, "#5a5a6a", "#ff9a60", 0.4)
    cogumelo(c, 620, GY, 20, "#8a2a3a", "#ffd0c0")
    pix.outline(c.L, 0.3)
def l_frente(c): _corvos_frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (lareira central)
def c_longe(c): _ceu(c, 560, 140, 70, 9)
def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#3a2418", larg=22, seed=3)
    for x0 in (60, 520): arq.parede_shoji(c, x0, 90, x0 + 190, 290, "#2a1810", "#c8806a", 28, "#ff7a5a")
    for x in (30, 280, 500, 740): arq.pilastra(c, x, 0, 345, 16, cor="#2a1810")
    kakemono(c, 390, 80, 40, 130, "#d8c8a8", "#6a1a1a", "#1a1a1a")
    arq.viga_teto(c, h=18, cor="#1a0e08", passo=128, larg=12); arq.rodape(c, 322, 345, "#2a1810")
    lanterna_papel(c, 160, 54, 11, "#ff7a40", fio=54, forca=0.4); lanterna_papel(c, 640, 54, 11, "#ff7a40", fio=54, forca=0.4)
def c_chao(c):
    chaos.tabuas(c, "#4a3224", seed=4, tile=260)
    c.L.paint(rect(120, 352, 900, 434), hx("#8a7a4a"), ld=(0, -1), tones=3, grain=0.3, seed=4)
    for x in range(120, 901, 130): c.L.fill(rect(x, 352, x + 1, 434), hx("#2a2010"))
    c.L.fill(rect(120, 352, 900, 353), hx("#2a2010")); c.L.fill(rect(120, 433, 900, 434), hx("#2a2010"))
def c_meio(c):
    fogueira(c, 780, GY + 14, 38, "#ff7a40", 0.7, 50)
    c.L.fill(line([(740, GY - 60), (820, GY - 60)], 2), (50, 40, 34)); c.L.fill(line([(780, GY - 60), (780, GY - 22)], 1), (50, 40, 34))
    caldeirao(c, 780, GY - 4, 16, "#2a2a34", "#c85a3a", fogo=False)
    futon(c, 220, GY + 6, 170, "#6a2a2a")
    ty = mesa(c, 140, GY - 40, w=1, h=1) if False else None
    estante(c, 60, GY + 4, 80, 140, "#3a2418", seed=7, itens=["#d8c8a8", "#8a2a2a", "#c8a060"])
    bau(c, 960, GY + 4, 50, 30, "#3a2418", "#8a8a98")
    pergaminho(c, 420, GY + 12, 30)
    pix.outline(c.L, 0.3)
def c_frente(c): _corvos_frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (barraca de macarrao)
def m_longe(c): _ceu(c, 700, 130, 64, 11)
def m_fundo(c):
    ceus.silhueta(c, 320, 40, 38, "#240a14", "#180610", haze=0.3, haze_cor="#8a2a3a", seed=19)
    telhados_curvos(c, 340, "#10060a", seed=11, n=7, x0=0, x1=768, esc=1.4, janelas="#ff9a50")
    ceus.arvores_silh(c, 346, "#0a0306", n=10, h=(110, 190), larg=(14, 22), tipo="pinheiro", seed=3)
    for x in (110, 330, 550, 700): lanterna_papel(c, x, 90 + (x % 3) * 12, 12, "#ff6a3a", fio=0, forca=0.4)
    c.L.fill(line([(0, 70), (384, 104), (768, 70)], 1), (40, 20, 20))
    c.L.paint(rect(0, 300, 768, 310), hx("#2a1810"), ld=(0, -1), tones=3)
def m_chao(c): chaos.terreno(c, "#3e2a22", "#26181a", "terra", seed=8, amp=6, rim="#8a3a2a"); chaos.pedras_caminho(c, 418, 30, 1000, 56, "#5a4034", seed=5)
def m_meio(c):
    luz_sol(c, 560, 60, "#ff7a5a", 0.35)
    # barraca: balcao + toldo noren
    c.L.paint(rect(90, GY - 150, 100, GY + 4), hx("#3a2418"), ld=(-1, 0), tones=3); c.L.paint(rect(300, GY - 150, 310, GY + 4), hx("#3a2418"), ld=(-1, 0), tones=3)
    c.L.paint(poly([(70, GY - 150), (330, GY - 150), (320, GY - 170), (80, GY - 170)]), hx("#6a1a1a"), ld=(0, -1), tones=3)
    for k in range(6): c.L.paint(rect(100 + k * 36, GY - 150, 100 + k * 36 + 32, GY - 104), hx("#e8d8b8" if k % 2 else "#a02a2a"), ld=(-0.4, -0.6), tones=3)
    balcao(c, 200, GY + 4, 230, 52, "#3a2418", "#5a3a28", "#c8a060")
    for x in (130, 190, 250): tigela(c, x, GY - 50, 18, "#f0e8e0", "#e8a050")
    caldeirao(c, 330, GY - 50, 14, "#2a2a34", "#e8b070", fogo=False)
    for x in (700, 860):
        ty = mesa(c, x, GY + 4, w=110, h=28, tampo="#5a3a28", perna="#2a1810")
        tigela(c, x - 20, ty, 16, "#f0e8e0", "#e8a050"); tigela(c, x + 20, ty, 16, "#f0e8e0", "#c88040"); jarra(c, x, ty, 12, "#5a6a8a")
        banco(c, x - 70, GY + 4, 40, "#3a2418"); banco(c, x + 70, GY + 4, 40, "#3a2418")
    _corvo(c, 960, GY - 12, 1.2, -1)
    pix.outline(c.L, 0.3)
def m_frente(c): _corvos_frente(c, 6)


_NOITE = ("#10040C", "#4A1424")
def _br(n=28): return emissor("BRILHO", n, 0, 60, 1024, 380, "#FF6A4A", tam=1.3, periodo=6)
def _pas(): return vivo("PASSAROS", "LONGE", 0, 60, a=3.5, b=120, cor="#0A0306", n=6, seed=3)
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="ext", reserva=_NOITE, luz=("#FF7A5A", "#12060C"),
                    emissores=[_br(30), emissor("FOLHA", 8, 0, 0, 1024, 220, "#5A2A2A", "#8A3A2A", tam=1.8, periodo=10, frente=True)],
                    vivos=[_pas(), vivo("NUVENS", "LONGE", 0, 80, a=512, b=120, cor="#3A1020", n=3, alfa=0.6, seed=3, periodo=45)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#FF6A5A", "#12060C"),
                 emissores=[_br(34), emissor("VAGALUME", 8, 24, 200, 1000, 390, "#FF9A6A", "#FF6A4A", tam=1.4, periodo=12, frente=True)],
                 vivos=[_pas(), vivo("NUVENS", "LONGE", 0, 80, a=512, b=120, cor="#3A1020", n=3, alfa=0.6, seed=3, periodo=45), vivo("COLUNA", "FUNDO", 600, 330, a=120, b=40, cor="#C8A8B8", n=6, alfa=0.2, seed=4, periodo=5)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOITE, luz=("#FF7A40", "#12060C"),
                emissores=[_br(22), emissor("BRASA", 10, 740, 250, 820, 340, "#FF9A40", tam=1.2, periodo=3)],
                vivos=[vivo("CHAMA", "MEIO", 764, 330, a=34, b=44, cor="#FF6A30", cor2="#FFD070", n=1, seed=2), vivo("COLUNA", "MEIO", 780, 300, a=90, b=30, cor="#888888", n=4, alfa=0.2, seed=5, periodo=6)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="ext", reserva=_NOITE, luz=("#FF8A50", "#12060C"),
                 emissores=[_br(26), emissor("FAISCA", 6, 300, 280, 360, 340, "#FFB060", tam=1.2, periodo=3)],
                 vivos=[_pas(), vivo("COLUNA", "MEIO", 330, 320, a=80, b=18, cor="#F0F0F0", n=6, alfa=0.25, seed=6, periodo=4.5)]),
}

# ====== CAPRICHO (rodada 2)
def X_t_fundo(c):
    for x, y in ((60, 296), (330, 294), (520, 298), (700, 296)): _corvo(c, x, y, 1.0, 1 if x % 2 else -1)
    for x in (240, 440): nobori(c, x, 130, 120)
    c.L.glow(384, 330, 300, hx("#8a2a3a"), 0.12, ry=26)
    luz_prop(c, 130, 200, 60, "#ff7a40", 0.3, glow=0.0); luz_prop(c, 640, 200, 60, "#ff7a40", 0.3, glow=0.0)
def X_t_meio(c):
    poco_pedra(c, 40, GY + 4, 22)
    sacos(c, 620 + 60, GY + 4, 2, "#8a7a5a", 26, 30) if False else None
    for x in (1000, 1018): higanbana(c, x, GY + 6, 38, n=2)
    higanbana(c, 400 - 120, GY + 8, 36, n=2)
    ofuda(c, 400, GY - 60) if False else None
def X_t_chao(c):
    rng = np.random.default_rng(3)
    for _ in range(70):
        x, y = rng.uniform(0, 1024), rng.uniform(YH + 30, 440)
        c.L.fill(ell(x, y, 3, 1.4), hexa(("#8a2a2a", "#5a2a1a", "#a0402a")[int(rng.integers(0, 3))]))
def X_t_frente(c): pass

def X_l_fundo(c):
    for x in (250, 380, 520): _corvo(c, x, 230 + (x % 40), 1.0, -1)
    for x in range(40, 740, 80): higanbana(c, x + (x * 7) % 30, 346, 28, n=2)
    c.L.glow(384, 340, 300, hx("#8a2a3a"), 0.14, ry=24)
def X_l_meio(c):
    for x in range(120, 300, 30): higanbana(c, x, GY + 8, 34, n=2)
    for x in (560, 600, 640, 960, 1000): higanbana(c, x, GY + 8, 32, n=2)
    lapide(c, 760, GY + 4, 34, 52) if False else None
    ofuda(c, 100, GY - 70)
    for x in (200, 700): c.L.paint(rect(x - 8, GY - 44, x + 8, GY + 4), hx("#4a3a44"), ld=(-0.7, -0.4), tones=3); c.L.fill(rect(x - 6, GY - 40, x + 6, GY - 38), hx("#2a1a20"))
def X_l_chao(c):
    rng = np.random.default_rng(4)
    for _ in range(60):
        x, y = rng.uniform(0, 1024), rng.uniform(YH + 40, 440); c.L.fill(ell(x, y, 3, 1.3), hexa(("#a02a2a", "#e03a3a", "#5a2a2a")[int(rng.integers(0, 3))]))
def X_l_frente(c): pass

def X_c_fundo(c):
    katana_rack(c, 320, 90, 70) if False else None
    for i, x in enumerate((20, 250, 420, 740)): ofuda(c, x + 10, 160 + (i % 2) * 10)
    prateleira(c, 280, 250, 90, "pergaminhos", "#2a1810", seed=2); prateleira(c, 420, 250, 80, "xicaras", "#2a1810", seed=3)
    for x, y in ((120, 70), (680, 60)): _corvo(c, x, y + 8, 1.0, 1)
    luz_prop(c, 150, 190, 90, "#ff7a5a", 0.4, glow=0.0, solar=True); luz_prop(c, 610, 190, 90, "#ff7a5a", 0.4, glow=0.0, solar=True)
def X_c_meio(c):
    andon(c, 400, GY + 6, 60, "#2a1810", "#ffb890", 0.4); zabuton(c, 640, GY + 10, 34)
    zabuton(c, 700, GY + 10, 34) if False else None
    katana_rack(c, 920, GY - 60, 60) if False else None
    c.L.paint(rect(980, GY - 32, 1018, GY + 4), hx("#3a2418"), ld=(-0.7, -0.4), tones=3)
    for x in (990, 1005): higanbana(c, x, GY - 32, 26, n=1)
def X_c_chao(c): pegadas_gato(c, 300, 640, 420, 8, "#2a2010", 90, 7)
def X_c_frente(c): pass

def X_m_fundo(c):
    for x, y in ((60, 280), (300, 270), (690, 280)): _corvo(c, x, y, 1.0, -1)
    for x in (30, 720): nobori(c, x, 150, 110)
    guirlanda(c, 0, 768, 70, ("#ff6a3a", "#ffb060"), 16, 14, luz=True, seed=4)
    c.L.glow(384, 330, 300, hx("#8a2a3a"), 0.12, ry=26)
def X_m_meio(c):
    sacos(c, 560, GY + 4, 2, "#8a7a5a", 26, 30) if False else None
    for x in (400, 1000): higanbana(c, x, GY + 8, 34, n=2)
    for x in (470, 480): garrafa_sake(c, x, GY + 4, 22, "#c8a060", "#a02a2a") if False else None
def X_m_chao(c): pass
def X_m_frente(c): pass

AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], longe=lambda c: lua_ext(c, 330, 150, "#ff6a5a", 0.5, 130), fundo=X_t_fundo, meio=X_t_meio, chao=X_t_chao,
                     vivos=[vivo("SOBE", "MEIO", 0, 250, a=1024, b=150, cor="#FF6A4A", n=10, alfa=0.6, seed=3, periodo=8, plus=True)]),
    "lazer": mais(_AMB_BASE["lazer"], longe=lambda c: lua_ext(c, 200, 120, "#ff6a5a", 0.5, 130), fundo=X_l_fundo, meio=X_l_meio, chao=X_l_chao,
                  vivos=[vivo("SOBE", "MEIO", 0, 250, a=1024, b=150, cor="#FF6A4A", n=10, alfa=0.6, seed=4, periodo=8, plus=True)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio, chao=X_c_chao,
                 vivos=[vivo("SOBE", "MEIO", 100, 100, a=800, b=260, cor="#FF9A5A", n=8, alfa=0.6, seed=5, periodo=9, plus=True)]),
    "comer": mais(_AMB_BASE["comer"], longe=lambda c: lua_ext(c, 400, 130, "#ff6a5a", 0.45, 110), fundo=X_m_fundo, meio=X_m_meio,
                  vivos=[vivo("SOBE", "MEIO", 0, 250, a=1024, b=150, cor="#FF6A4A", n=8, alfa=0.6, seed=6, periodo=8, plus=True)]),
}
