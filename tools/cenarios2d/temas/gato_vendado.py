"""Tema GATO VENDADO: escola de feiticaria e cidade noturna.  Trabalho = sala de aula arcana com lousa e carteiras; Lazer = patio da academia com fonte e torre do relogio;
Casa = dormitorio com beliche e janela para a cidade; Comer = refeitorio com mesas longas e lustres."""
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
NOME = "Gato Vendado"
PAL = dict(pedra="#2a3458", pedra_claro="#5a6a9a", piso="#3a4472", madeira="#4a3a2e", metal="#b0c0e0", ouro="#e8e0b0",
           luz="#bfe4ff", luz2="#6ab8ff", tecido="#2a4a8a", neblina="#10163a", folha="#4a8aa0")


def _ceu(c, seed=3, torre=True):
    ceus.degrade(c, [(0, "#060a24"), (170, "#0e1a52"), (300, "#243a84"), (448, "#2a4a8a")])
    ceus.estrelas(c, 140, 260, ("#dfe8ff", "#ffffff"), grandes=3, seed=seed)
    lua(c, 120, 100, 36, "#8aa0c8", halo="#6ab8ff", seed=seed)
    lua_ext(c, 120, 100, "#a8c8ff", 0.45, 110)
    ceus.nuvens(c, [(300, 110, 100, 12, "#2a3a80"), (60, 200, 80, 10, "#2a3a80")], seed=seed)
    cidade_silh(c, 400, "#0a1030", seed=seed + 2, h=(60, 180), w=(22, 44), janelas="#bfe4ff", telhado="plana")
    if torre:
        ceus.torres(c, [(330, 24, 190, "ponta"), (358, 18, 140, "ameia"), (300, 16, 120, "ponta")], 404, "#080c28", "#0c1236", janelas="#bfe4ff")


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (60, 1210):
        c.L.paint(rect(x - 24, 0, x + 24, 470), hx("#080c24"), ld=(-1, 0), tones=3)
    for x in (300, 520, 760, 1000):
        c.L.fill(line([(x, 0), (x, 36 + x % 30)], 1), (20, 30, 60)); c.L.fill(ell(x, 40 + x % 30, 6, 6), hx("#1a2a5a"))
    for _ in range(30):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(2, 6), hx("#6ab8ff" if rng.random() < .6 else "#bfe4ff"), rng.uniform(.1, .26))


# ---------------------------------------------------------------------------------------------- TRABALHO (sala de aula)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    arq.parede_pedra(c, 0, 345, cor="#2a3458", bloco=15, seed=3, escurece_topo=0.5)
    for x0 in (50, 520): arq.janela(c, x0, 40, 270, 64, estilo="arco", cor="#5a6a9a", vidro=None)
    lousa(c, 384, 80, 230, 120, "#10283a", "#6a5a4a", "#bfe4ff")
    constelacao(c, [(60, 180), (110, 150), (160, 190)], "#6ab8ff"); constelacao(c, [(620, 200), (670, 160), (720, 200)], "#bfe4ff")
    for x in (24, 270, 500, 744): arq.pilastra(c, x, 0, 345, 12, cor="#4a5a8a")
    arq.tocha_parede(c, 250, 160, "#6ab8ff", 0.45, 34, ouro="#b0c0e0"); arq.tocha_parede(c, 520, 160, "#6ab8ff", 0.45, 34, ouro="#b0c0e0")
    arq.rodape(c, 322, 345, "#2a3458"); arq.teto_escuro(c, 60, 0.5)
def t_chao(c): chaos.tabuas(c, "#4a3a2e", seed=3, tile=260); chaos.tapete(c, y0=354, y1=430, x0=240, x1=800, cor="#1e3a6a", borda="#e8e0b0", faixa="#6ab8ff", losango=("#e8e0b0", "#1a2a5a"), brilho="#bfe4ff")
def t_meio(c):
    for x, y in ((130, GY + 4), (230, GY + 4)): carteira(c, x, y, 70, "#8a6a40"); pergaminho(c, x, y - 30, 20)
    for x in (800, 900): carteira(c, x, GY + 4, 70, "#8a6a40")
    livro_aberto(c, 800, GY - 32, 30, luz="#bfe4ff", forca=0.3)
    ty = mesa(c, 640, GY + 4, w=130, h=40, tampo="#6a5a4a", perna="#2a1a10")
    orbe(c, 640, ty - 10, 9, "#6ab8ff"); pilha_livros(c, 600, ty, 3, 24, seed=3)
    estante(c, 990, GY + 4, 70, 170, "#4a3a2e", seed=4, itens=["#2a4a8a", "#6ab8ff", "#e8e0b0", "#8a2a4a"])
    pedestal(c, 340, GY + 2, 40, 28, "#4a5a8a"); cristal_flutuante(c, 340, GY - 60, 26, "#6ab8ff")
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (patio)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    ceus.silhueta(c, 310, 30, 40, "#10186a", "#0a1040", haze=0.3, haze_cor="#4a6ab8", seed=21)
    ceus.torres(c, [(60, 40, 180, "ameia"), (120, 30, 240, "ponta"), (560, 46, 200, "ameia"), (630, 30, 260, "ponta"), (680, 40, 170, "cupula")], 346, "#0c1238", "#121a4a", janelas="#bfe4ff")
    # torre do relogio
    c.L.paint(rect(330, 90, 420, 346), hx("#1a2258"), ld=(-0.5, -0.5), tones=4, grain=0.2, seed=3)
    c.L.paint(poly([(322, 90), (375, 30), (428, 90)]), hx("#121a48"), ld=(-0.5, -0.8), tones=3)
    c.L.paint(ell(375, 140, 28, 28), hx("#5a7ab0"), ld=(-0.5, -0.5), tones=3); c.L.fill(ell(375, 140, 24, 24), hx("#8aa8d0")); c.L.fill(line([(375, 140), (375, 122)], 2), (30, 40, 80)); c.L.fill(line([(375, 140), (388, 146)], 2), (30, 40, 80))
    c.L.glow(375, 140, 50, hx("#6ab8ff"), 0.25)
    cerejeira(c, 200, 346, 190, "#2a2036", ("#9ad8ff", "#4a9ac8", "#2a5a98"), seed=3, folhas_chao=False, luz_k=0.1)
    cerejeira(c, 570, 346, 170, "#2a2036", ("#bfe4ff", "#5aaad8", "#2a6aa8"), seed=8, folhas_chao=False, luz_k=0.1)
    sol_ext(c, 120, 100, "#bfe4ff", 0.3, 100) if False else None
def l_chao(c):
    chaos.terreno(c, "#2a4468", "#1a2850", "grama", seed=4, amp=6, rim="#6ab8ff")
    chaos.pedras_caminho(c, 408, 100, 900, 52, "#7a8ab0", seed=2)
def l_meio(c):
    fonte_agua(c, 700, GY + 6, 46, "#7a8ab0", "#6ab8ff")
    poste(c, 130, GY + 2, 130, "#2a3a5a", "#bfe4ff", 0.55, 70); poste(c, 960, GY + 2, 130, "#2a3a5a", "#bfe4ff", 0.55, 70)
    banco(c, 240, GY + 4, 80, "#4a3a2e"); banco(c, 440, GY + 4, 80, "#4a3a2e") if False else None
    moita_flor(c, 330, GY + 4, 56, 30, "#2a6a6a", "#bfe4ff", seed=3); moita_flor(c, 860, GY + 4, 56, 30, "#2a6a6a", "#6ab8ff", seed=5)
    cesta(c, 560, GY + 8, 30, 20, "#8a7a5a")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (dormitorio)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#2a3a6a", "#1c2650", seed=4, ruido=0.7)
    janela_quadro(c, 300, 60, 560, 250, ceu=None, moldura="#4a3a2e", cruz=True)
    c.L.cut(rect(304, 64, 556, 246))
    arq.rodape(c, 316, 345, "#1a2248")
    espelho_ou_quadro(c, 120, 90, 70, 90, "#4a3a2e", "#3a5a9a"); espelho_ou_quadro(c, 660, 100, 60, 70, "#4a3a2e", "#4a6aa0")
    for x in (24, 744): arq.pilastra(c, x, 0, 345, 12, cor="#3a4a7a")
    lanterna_papel(c, 190, 60, 10, "#bfe4ff", fio=60, forca=0.35)
def c_chao(c): chaos.tabuas(c, "#4a3a2e", seed=5, tile=240); tapete_redondo(c, 560, 410, 160, 20, "#1e3a6a", "#bfe4ff")
def c_meio(c):
    cama(c, 160, GY + 4, 150, estrutura="#4a3a2e", colcha="#2a4a8a", travesseiro="#e8f0ff", altura=30)
    cama(c, 160, GY - 52, 150, estrutura="#4a3a2e", colcha="#3a5a9a", travesseiro="#e8f0ff", altura=30) if False else None
    ty = mesa(c, 800, GY + 4, w=150, h=38, tampo="#6a5a4a", perna="#2a1a10")
    pilha_livros(c, 760, ty, 4, 28, seed=2); livro_aberto(c, 830, ty - 2, 36, luz="#bfe4ff", forca=0.3); lanterna_papel(c, 870, ty - 28, 8, "#bfe4ff", fio=0, forca=0.3)
    cadeira(c, 730, GY + 4, 1, "#4a3a2e")
    bau(c, 960, GY + 4, 50, 30, "#4a3a2e", "#b0c0e0"); novelo(c, 300, GY + 6, 8, "#6ab8ff")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (refeitorio)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    arq.parede_pedra(c, 0, 345, cor="#2e3a62", bloco=16, seed=7, escurece_topo=0.5)
    for x0 in (100, 340, 580): arq.janela(c, x0, 50, 260, 70, estilo="gotica", cor="#5a6a9a", vidro=None)
    for x in (24, 290, 530, 744): arq.pilastra(c, x, 0, 345, 14, cor="#4a5a8a")
    estandarte(c, 60, 20, 26, 110, "#2a4a8a", "#e8e0b0", "estrela"); estandarte(c, 700, 20, 26, 110, "#2a4a8a", "#e8e0b0", "lua")
    arq.rodape(c, 322, 345, "#2a3458"); arq.viga_teto(c, h=16, cor="#1a2248", passo=128, larg=10)
    lustre(c, 190, 50, 28, "#6a7aa0", "#bfe4ff", 5, 30, "CHAMA", 0.3); lustre(c, 570, 50, 28, "#6a7aa0", "#bfe4ff", 5, 30, "CHAMA", 0.3)
def m_chao(c): chaos.lajes(c, "#3a4a7a", tile=90, seed=6, haze=("#10163a", 0.4, 60))
def m_meio(c):
    balcao(c, 140, GY + 4, 230, 56, "#3a2e2a", "#5a4a3e", "#b0c0e0")
    for x in (80, 140, 200): prato(c, x, GY - 58, 14, "#e8c070")
    caldeirao(c, 240, GY - 58, 12, "#4a4a5a", "#c8a050", fogo=False)
    for x in (680, 880):
        ty = mesa(c, x, GY + 4, w=190, h=32, tampo="#5a4a3e", perna="#2a1a10")
        for dx in (-60, -20, 20, 60): prato(c, x + dx, ty, 14, "#c8803a"); 
        calice(c, x - 78, ty, "#b0c0e0", "#6ab8ff"); jarra(c, x + 80, ty, 14, "#6a9ac8")
        banco(c, x - 40, GY + 8, 70, "#3a2e2a") if False else None
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_NOITE = ("#060A24", "#2A4A8A")
def _br(n=28): return emissor("BRILHO", n, 0, 60, 1024, 380, "#6AB8FF", tam=1.3, periodo=6)
def _est(): return vivo("ESTRELAS", "LONGE", 0, 0, a=512, b=260, cor="#FFFFFF", n=28, alfa=0.9, seed=3, periodo=4)
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_NOITE, luz=("#BFE4FF", "#080C24"),
                    emissores=[_br(24), emissor("RUNA", 12, 250, 270, 800, 380, "#6AB8FF", tam=1.3, periodo=7)],
                    vivos=[vivo("CRISTAL", "MEIO", 300, 280, a=100, b=100, cor="#BFE4FF", n=10, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#BFE4FF", "#080C24"),
                 emissores=[_br(36), emissor("VAGALUME", 10, 24, 200, 1000, 390, "#BFE4FF", "#6AB8FF", tam=1.4, periodo=12, frente=True)],
                 vivos=[_est(), vivo("NUVENS", "LONGE", 0, 100, a=512, b=120, cor="#2A3A80", n=3, alfa=0.5, seed=3, periodo=45), vivo("COLUNA", "MEIO", 700, 330, a=70, b=26, cor="#BFE4FF", n=5, alfa=0.2, seed=4, periodo=3.5)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOITE, luz=("#BFE4FF", "#080C24"),
                emissores=[_br(22)], vivos=[vivo("ESTRELAS", "FUNDO", 310, 70, a=240, b=170, cor="#FFFFFF", n=14, seed=5, periodo=4), vivo("FEIXE", "FUNDO", 320, 60, a=200, b=280, cor="#6AB8FF", n=1, alfa=0.12, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_NOITE, luz=("#BFE4FF", "#080C24"),
                 emissores=[_br(22)], vivos=[vivo("COLUNA", "MEIO", 240, 320, a=60, b=14, cor="#F0F0F0", n=4, alfa=0.2, seed=6, periodo=4.5)]),
}

# ====== CAPRICHO (rodada 2)
def X_t_fundo(c):
    for yy, k in ((96, "#bfe4ff"),): pass
    quadro_pequeno(c, 30, 280, 0, 0) if False else None
    mapa_estelar(c, 150, 290, 30) if False else None
    relogio_parede(c, 140, 40, 14, "#c8d8f0", "#4a3a2e") if False else None
    prateleira(c, 120, 250, 110, "livros", "#4a3a2e", seed=2) if False else None
    velas_flutuantes(c, [(90, 80), (220, 60), (300, 110), (470, 70), (560, 90), (700, 70), (650, 130)], "#bfe4ff", 0.25)
    livros_voando(c, [(200, 150), (330, 190), (640, 190)], ("#2a4a8a", "#6ab8ff", "#8a2a4a", "#4a8aa0"))
    c.L.fill(rect(300, 230, 340, 232), hx("#e8e0b0")) if False else None
    mapa_estelar(c, 330, 250, 0) if False else None
    quadros_fila(c, [(28, 190, 36, 46, "#4a3a2e", "#3a5a9a", "retrato"), (70, 206, 28, 30, "#4a3a2e", "#4a6aa0", "estrela")]) if False else None
    luz_prop(c, 150, 160, 100, "#6ab8ff", 0.3, glow=0.0); luz_prop(c, 620, 160, 100, "#6ab8ff", 0.3, glow=0.0)
def X_t_meio(c):
    livros_voando(c, [(420, GY - 110), (470, GY - 140), (570, GY - 120)], ("#2a4a8a", "#6ab8ff", "#8a2a4a"))
    bola_cristal(c, 40, GY + 4, 11, "#6ab8ff") if False else None
    cajado(c, 40, GY + 4, 120, "#4a3a2e", "#6ab8ff")
    c.L.paint(poly([(1000, GY + 4), (1004, GY - 30), (1016, GY - 30), (1020, GY + 4)]), hx("#4a5a8a"), ld=(-0.6, -0.4), tones=3)
def X_t_chao(c): tapete_estilo(c, "estrelas", 354, 430, 240, 800, "#1e3a6a", "#e8e0b0", "#e8e0b0", cor3="#6ab8ff")
def X_t_frente(c): cortina_frente(c, 1, "#1e2a5a", "#b0c0e0", 100, 260, 1); cortina_frente(c, -1, "#1e2a5a", "#b0c0e0", 100, 260, 2)

def X_l_fundo(c):
    velas_flutuantes(c, [(70, 200), (160, 170), (260, 230), (470, 190), (640, 180), (720, 220)], "#bfe4ff", 0.2)
    for x in (100, 480): c.L.glow(x, 300, 80, hx("#6ab8ff"), 0.12, ry=40)
def X_l_meio(c):
    cajado(c, 1000, GY + 4, 100, "#4a3a2e", "#6ab8ff") if False else None
    banco(c, 410, GY + 4, 80, "#4a3a2e") if False else None
    for x in (30, 1000): c.L.paint(rect(x - 10, GY - 20, x + 10, GY + 4), hx("#5a6a9a"), ld=(-0.6, -0.4), tones=3)
    cesta(c, 800, GY + 8, 30, 20, "#8a7a5a") if False else None
    livros_voando(c, [(580, GY - 90)], ("#2a4a8a",))
def X_l_chao(c):
    rng = np.random.default_rng(6)
    for _ in range(60):
        x, y = rng.uniform(0, 1024), rng.uniform(YH + 40, 440); c.L.fill(ell(x, y, 1.6, 1.2), hx("#bfe4ff")); c.L.glow(x, y, 4, hx("#6ab8ff"), 0.15)
def X_l_frente(c): galho_frente(c, 1, "#0a1030", ("#2a5a98", "#2a5a98"), seed=3, comp=240, folha="#1a3a68", n_flor=14)

def X_c_fundo(c):
    prateleira(c, 40, 190, 100, "livros", "#3a2e24", seed=2); prateleira(c, 40, 240, 100, "frascos", "#3a2e24", seed=3)
    relogio_parede(c, 250, 90, 15, "#c8d8f0", "#4a3a2e")
    quadro_pequeno(c, 600, 200, 40, 50, "#4a3a2e", "#3a5a9a", "estrela"); quadro_pequeno(c, 700, 200, 34, 40, "#4a3a2e", "#4a6aa0", "retrato")
    velas_flutuantes(c, [(80, 90), (610, 70), (700, 110)], "#bfe4ff", 0.2)
    luz_prop(c, 430, 150, 130, "#6ab8ff", 0.4, glow=0.0, solar=True)
def X_c_meio(c):
    cajado(c, 960 + 40, GY + 4, 110, "#4a3a2e", "#6ab8ff") if False else None
    cama_gato(c, 330, GY + 8, 50, "#2a4a8a", "#bfe4ff")
    planta_vaso(c, 1000, GY + 4, 80, "#4a8aa0", "#4a5a8a")
def X_c_chao(c): pegadas_gato(c, 300, 780, 420, 10, "#10163a", 80, 4)
def X_c_frente(c): cortina_frente(c, -1, "#1e2a5a", "#b0c0e0", 90, 230, 3)

def X_m_fundo(c):
    mapa_estelar(c, 250, 290, 0) if False else None
    for x in (180, 440, 690): c.L.fill(rect(x, 290, x + 34, 292), hx("#4a3a2e"))
    velas_flutuantes(c, [(90, 150), (150, 190), (430, 150), (500, 190), (680, 150), (730, 190)], "#bfe4ff", 0.2)
    luz_prop(c, 190, 150, 90, "#6ab8ff", 0.3, glow=0.0); luz_prop(c, 430, 150, 90, "#6ab8ff", 0.3, glow=0.0)
def X_m_meio(c):
    cajado(c, 40, GY + 4, 100, "#4a3a2e", "#6ab8ff") if False else None
    sacos(c, 1000, GY + 4, 2, "#8a7a5a", 26, 30)
    for x in (360, 400): c.L.paint(rect(x - 9, GY - 22, x + 9, GY + 4), hx("#5a6a9a"), ld=(-0.6, -0.4), tones=3)
def X_m_chao(c): pegadas_gato(c, 330, 620, 414, 8, "#10163a", 80, 5)
def X_m_frente(c): pass

AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], fundo=X_t_fundo, meio=X_t_meio, chao=X_t_chao, frente=X_t_frente,
                     vivos=[vivo("SOBE", "FUNDO", 60, 50, a=640, b=180, cor="#BFE4FF", n=8, alfa=0.7, seed=9, periodo=9, plus=True)]),
    "lazer": mais(_AMB_BASE["lazer"], fundo=X_l_fundo, meio=X_l_meio, chao=X_l_chao, frente=X_l_frente,
                  vivos=[vivo("SOBE", "MEIO", 0, 200, a=1024, b=190, cor="#6AB8FF", n=10, alfa=0.7, seed=9, periodo=9, plus=True)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio, chao=X_c_chao, frente=X_c_frente,
                 vivos=[vivo("SOBE", "MEIO", 100, 100, a=800, b=260, cor="#BFE4FF", n=8, alfa=0.6, seed=9, periodo=9, plus=True)]),
    "comer": mais(_AMB_BASE["comer"], fundo=X_m_fundo, meio=X_m_meio, chao=X_m_chao,
                  vivos=[vivo("SOBE", "FUNDO", 60, 130, a=640, b=100, cor="#BFE4FF", n=8, alfa=0.7, seed=9, periodo=9, plus=True), vivo("COLUNA", "MEIO", 140, 320, a=50, b=12, cor="#F0F0F0", n=3, alfa=0.2, seed=2, periodo=5)]),
}
