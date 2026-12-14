"""Tema GATO DA SORTE: loja oriental com lanternas e moedas.  Trabalho = loja com balcao, abaco e gato dourado; Lazer = rua de feira noturna com barracas e fogos;
Casa = quarto sobre a loja com janela redonda e bau de moedas; Comer = casa de dumplings com vapor e mesa redonda."""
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
NOME = "Gato da Sorte"
PAL = dict(pedra="#5a1a1e", pedra_claro="#8a2a2a", piso="#6a3a22", madeira="#6a3a1e", metal="#c8a850", ouro="#f0c850",
           luz="#ffd070", luz2="#ff8a40", tecido="#c02a2a", neblina="#2a0a10", folha="#3a8a4a")


def _ceu(c, seed=3, fogos=False):
    ceus.degrade(c, [(0, "#10061e"), (170, "#2a0e3a"), (300, "#5a1a3a"), (448, "#6a2a2a")])
    ceus.estrelas(c, 90, 220, ("#ffe8d0", "#ffffff"), grandes=2, seed=seed)
    lua(c, 380, 110, 34, "#e8d0b0", halo="#ff9a5a", k=0.1, seed=seed)
    ceus.silhueta(c, 340, 40, 36, "#2a0e30", "#1a0820", haze=0.3, haze_cor="#8a2a4a", seed=seed + 3)
    telhados_curvos(c, 392, "#16061a", seed=seed, n=8, janelas="#ffb050")
    pagode_silh(c, 130, 392, "#0e0414", 5, 60, 30, "#ffb050")
    if fogos:
        for (x, y, col) in ((200, 90, "#ffd070"), (340, 60, "#ff6a6a"), (420, 120, "#7affc8")):
            for k in range(14):
                a = k / 14 * 6.283
                c.L.fill(line([(x, y), (x + np.cos(a) * 26, y + np.sin(a) * 26)], 1), hexa(col)); c.L.glow(x + np.cos(a) * 26, y + np.sin(a) * 26, 4, hexa(col), 0.4)
            c.L.glow(x, y, 40, hexa(col), 0.3)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (80, 1190):
        c.L.paint(rect(x - 22, 0, x + 22, 470), hx("#1a0610"), ld=(-1, 0), tones=3)
    for x in (260, 560, 860, 1100):
        lanterna_vermelha(c, x, 60 + (x % 5) * 8, 22, "#a01a1a", fio=70, luz=False)
    for _ in range(26):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(2, 6), hx("#ffb050"), rng.uniform(.1, .26))


def _parede_vermelha(c, seed=3):
    arq.parede_lisa(c, 0, 345, "#7a2020", "#4a1014", seed=seed, ruido=0.6)
    for x in range(20, 768, 60):   # padrao de ondas douradas
        for y in (40, 100, 160):
            c.L.fill(ell(x, y, 8, 8) & ~ell(x, y, 6, 6) & (pix.YY >= y), hx("#8a6a30"))
    arq.rodape(c, 316, 345, "#3a1410")


# ---------------------------------------------------------------------------------------------- TRABALHO (loja)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    _parede_vermelha(c, 3)
    for x in (30, 360, 740): arq.pilastra(c, x, 0, 345, 16, cor="#2a0a08")
    prateleira_frascos(c, 170, 110, 230, 3, 4, ("#f0c850", "#3aa87a", "#e8e0c0", "#c02a2a"))
    prateleira_frascos(c, 580, 110, 230, 3, 5, ("#f0c850", "#3aa87a", "#e8e0c0", "#c02a2a"))
    for x in (100, 260, 430, 600, 700): lanterna_vermelha(c, x, 60 + (x % 3) * 14, 14, "#e03a2a", fio=40)
    c.L.paint(rect(330, 20, 440, 40), hx("#2a0a08"), ld=(0, -1), tones=3); c.L.fill(rect(340, 26, 430, 34), hx("#f0c850"))
def t_chao(c): chaos.tabuas(c, "#5a3418", seed=3, tile=260); chaos.tapete(c, y0=352, y1=432, x0=160, x1=870, cor="#8a1a1a", borda="#f0c850", faixa="#c8503a", losango=("#f0c850", "#5a0a0a"), brilho="#ffd070")
def t_meio(c):
    balcao(c, 250, GY + 4, 300, 70, "#4a2414", "#6a3418", "#f0c850")
    abaco(c, 190, GY - 66, 56, 34)
    gato_dourado(c, 320, GY - 70, 54)
    moedas_pilha(c, 250, GY - 66, 6); lingotes(c, 110, GY - 66, 3, 22)
    lingotes(c, 880, GY + 4, 5, 28); moedas_pilha(c, 930, GY + 4, 8)
    pedestal(c, 960, GY + 2, 50, 30, "#6a3418"); moedas_pilha(c, 960, GY - 52, 5)
    bau(c, 760, GY + 4, 50, 30, "#5a2a14", "#f0c850", ouro=True, aberto=True)
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (rua de feira)
def l_longe(c): _ceu(c, 7, True)
def l_fundo(c):
    telhados_curvos(c, 320, "#2a0e30", seed=4, n=7, x0=0, x1=768, esc=1.3, janelas="#ffb050")
    for k in range(3):   # fios de lanternas atravessando a rua
        pts = [(x, 60 + k * 34 + 14 * np.sin(x / 70 + k)) for x in range(0, 769, 24)]
        c.L.fill(line(pts, 1), (40, 24, 20))
        for (x, y) in pts[::3]: lanterna_vermelha(c, x, y + 12, 9, "#e03a2a" if (x // 24) % 2 else "#f0a030", fio=0, borla="#f0c850")
    for x in (80, 330, 600):   # barracas ao fundo
        tenda_listrada(c, x, 232, 130, 30, "#f0e0c0", "#c02a2a", 6)
        c.L.paint(rect(x + 6, 262, x + 124, 345), hx("#4a2414"), ld=(0, -1), tones=3)
def l_chao(c): chaos.terreno(c, "#6a4a30", "#4a2a1a", "terra", seed=6, amp=6, rim="#c8803a"); chaos.pedras_caminho(c, 420, 40, 1000, 70, "#8a6a4a", seed=2)
def l_meio(c):
    for x, cor2 in ((180, "#c02a2a"), (760, "#3a8a4a")):
        tenda_listrada(c, x - 60, GY - 120, 120, 26, "#f0e0c0", cor2, 6)
        c.L.paint(rect(x - 58, GY - 94, x - 52, GY + 4), hx("#5a3418"), ld=(-1, 0), tones=3); c.L.paint(rect(x + 52, GY - 94, x + 58, GY + 4), hx("#5a3418"), ld=(-1, 0), tones=3)
        ty = mesa(c, x, GY + 4, w=110, h=36, tampo="#6a3a1e", perna="#3a1a0a")
        fruta(c, x - 30, ty, 6, "#e03a3a"); fruta(c, x - 10, ty, 6, "#f0a030"); tigela(c, x + 20, ty, 16, "#f0e8e0", "#f0c850"); pao(c, x + 40, ty, 12)
    poste(c, 480, GY + 2, 120, "#2a1a10", "#ff9a5a", 0.5, 60)
    gato_dourado(c, 700, GY + 4, 46); barril(c, 930, GY + 4, 30, 40, "#5a3418"); cesta(c, 340, GY + 6, 34, 22, "#b08848")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (quarto sobre a loja)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_tabuas(c, 0, 345, "#5a2418", larg=20, seed=4)
    arq.parede_lisa(c, 0, 90, "#7a2020", "#5a1418", seed=2, ruido=0.4)
    c.L.fill(ell(560, 170, 92, 92) & ~ell(560, 170, 80, 80), hx("#b08a38")); c.L.cut(ell(560, 170, 80, 80))
    for dx in (-80, 0, 80):
        pass
    c.L.fill(line([(480, 170), (640, 170)], 3) & ell(560, 170, 92, 92), hx("#b08a38")); c.L.fill(line([(560, 90), (560, 250)], 3) & ell(560, 170, 92, 92), hx("#b08a38"))
    for x in (30, 380, 740): arq.pilastra(c, x, 0, 345, 14, cor="#2a0a08")
    kakemono(c, 150, 70, 44, 150, "#e8d8b0", "#7a1a1a", "#7a1a1a"); kakemono(c, 280, 90, 36, 120, "#e8d8b0", "#7a1a1a", "#2a2a2a")
    for x in (80, 440): lanterna_vermelha(c, x, 70, 13, "#e03a2a", fio=50)
    arq.rodape(c, 322, 345, "#2a0a08"); arq.viga_teto(c, h=16, cor="#2a0a08", passo=128, larg=10)
def c_chao(c): chaos.tabuas(c, "#5a3418", seed=5, tile=260); tapete_redondo(c, 500, 410, 200, 22, "#8a1a1a", "#f0c850")
def c_meio(c):
    cama(c, 220, GY + 4, 170, estrutura="#5a2a14", colcha="#c02a2a", travesseiro="#f0e8d0", altura=30, dossel=True)
    bau(c, 760, GY + 4, 56, 34, "#5a2a14", "#f0c850", ouro=True, aberto=True)
    gato_dourado(c, 860, GY + 4, 48); moedas_pilha(c, 920, GY + 4, 7)
    cesta(c, 520, GY + 6, 36, 22, "#b08848")
    pilha_livros(c, 100, GY + 4, 3, 26, seed=2)
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (casa de dumplings)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    _parede_vermelha(c, 7)
    arq.janela(c, 330, 70, 240, 100, estilo="retangular", cor="#2a0a08", vidro=None)
    c.L.paint(rect(40, 70, 270, 220), hx("#2a0a08"), ld=(0, -1), tones=3)   # passa-pratos da cozinha
    c.L.fill(rect(50, 80, 260, 210), hx("#b06a30")); c.L.glow(155, 145, 90, hx("#ffb050"), 0.2)
    for x in range(60, 250, 40): c.L.fill(rect(x, 80, x + 3, 210), hx("#2a0a08"))
    for x in (60, 440, 620): lanterna_vermelha(c, x + 40, 60 + (x % 4) * 10, 14, "#e03a2a", fio=50)
    tenda_listrada(c, 440, 0, 300, 34, "#f0e0c0", "#c02a2a", 10)
def m_chao(c): chaos.lajes(c, "#7a5a3a", tile=76, seed=4, haze=("#2a0a10", 0.3, 60)); chaos.tapete(c, y0=356, y1=432, x0=600, x1=980, cor="#8a1a1a", borda="#f0c850", faixa="#c8503a", losango=None)
def m_meio(c):
    balcao(c, 160, GY + 4, 230, 58, "#4a2414", "#6a3418", "#f0c850")
    for x in (110, 170): caldeirao(c, x, GY - 56, 22, "#c8a850", "#f0e8e0", fogo=False)
    ty = mesa(c, 790, GY + 6, w=150, h=34, tampo="#6a3a1e", perna="#3a1a0a", toalha="#c02a2a")
    for x in (750, 790, 830): tigela(c, x, ty, 16, "#f0e8e0", "#e8c070")
    jarra(c, 870, ty, 14, "#3a8a4a")
    banco(c, 700, GY + 6, 46, "#4a2414"); banco(c, 880, GY + 6, 46, "#4a2414")
    gato_dourado(c, 400, GY + 4, 46); barril(c, 980, GY + 4, 28, 36, "#5a3418")
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_NOITE = ("#10061E", "#6A2A2A")
def _br(n=30): return emissor("BRILHO", n, 0, 60, 1024, 380, "#FFB050", tam=1.4, periodo=6)
_AMB_BASE = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_NOITE, luz=("#FFD070", "#2A0A10"),
                    emissores=[_br(26), emissor("BRILHO", 10, 700, 280, 820, 340, "#F0C850", tam=1.6, periodo=3)], vivos=[vivo("CRISTAL", "MEIO", 700, 280, a=130, b=90, cor="#FFE890", n=10, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_NOITE, luz=("#FF9A5A", "#2A0A10"),
                 emissores=[_br(36), emissor("FAISCA", 14, 100, 100, 900, 300, "#FFD070", "#FF6A6A", tam=1.5, periodo=4)],
                 vivos=[vivo("SOBE", "LONGE", 60, 60, a=400, b=240, cor="#FFD070", n=10, alfa=0.8, seed=5, plus=True), vivo("PASSAROS", "LONGE", 0, 60, a=3.0, b=100, cor="#16061A", n=3, seed=4)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_NOITE, luz=("#FFB050", "#2A0A10"),
                emissores=[_br(24)], vivos=[vivo("FEIXE", "FUNDO", 500, 60, a=110, b=280, cor="#FFD890", n=1, alfa=0.16, seed=3)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_NOITE, luz=("#FFB050", "#2A0A10"),
                 emissores=[_br(24), emissor("FAISCA", 6, 60, 200, 250, 280, "#FFB050", tam=1.2, periodo=3)],
                 vivos=[vivo("COLUNA", "MEIO", 140, 300, a=110, b=26, cor="#FFFFFF", n=7, alfa=0.3, seed=2, periodo=4.2), vivo("COLUNA", "MEIO", 790, 340, a=70, b=18, cor="#FFFFFF", n=5, alfa=0.2, seed=3, periodo=4.8)]),
}

# ====== CAPRICHO (rodada 2)
def X_t_fundo(c):
    envelopes_pendentes(c, [(150, 40), (200, 56), (415, 36), (470, 56), (540, 40), (720, 60)])
    tiras_papel(c, 20, 160, 260, 7, seed=1); tiras_papel(c, 590, 740, 250, 7, seed=2)
    quadro_pequeno(c, 420, 190, 50, 40, "#c8a850", "#a02a2a", "peixe") if False else None
    relogio_parede(c, 310, 70, 14, "#f0e0c0", "#c8a850")
    c.L.glow(384, 30, 90, hx("#ffd070"), 0.25, ry=30)
    luz_prop(c, 385, 34, 110, "#ffd070", 0.4, glow=0.0)
def X_t_meio(c):
    bule_cha(c, 380, GY - 66); cesto_vapor(c, 140, GY - 66, 3, 16)
    cesta(c, 1000, GY + 6, 34, 22, "#b08848") if False else None
    for x in (30, 1000): gato_dourado(c, x, GY + 4, 36) if False else None
    c.L.paint(rect(30, GY - 28, 70, GY + 4), hx("#5a2a14"), ld=(-0.7, -0.4), tones=3); c.L.fill(rect(34, GY - 24, 66, GY - 20), hx("#f0c850"))
def X_t_chao(c): tapete_estilo(c, "moedas", 352, 432, 160, 870, "#8a1a1a", "#c8503a", "#f0c850", cor3="#f0c850")
def X_t_frente(c): cortina_frente(c, 1, "#6a0a0a", "#f0c850", 100, 280, 1); cortina_frente(c, -1, "#6a0a0a", "#f0c850", 100, 280, 2)

def X_l_fundo(c):
    tiras_papel(c, 20, 300, 200, 12, seed=4)
    for x in (250, 500): c.L.glow(x, 250, 90, hx("#ffb050"), 0.18, ry=50)
    envelopes_pendentes(c, [(60, 100), (200, 120), (410, 110), (560, 100), (700, 120)])
def X_l_meio(c):
    cesto_vapor(c, 60, GY + 4, 4, 18); cesto_vapor(c, 100, GY + 4, 3, 16)
    c.L.paint(rect(980, GY - 30, 1010, GY + 4), hx("#5a2a14"), ld=(-0.7, -0.4), tones=3)
    for x in (990, 1000): garrafa_sake(c, x, GY - 30, 18, "#f0e8d0", "#c02a2a")
    bule_cha(c, 700 + 50, GY + 4) if False else None
def X_l_chao(c):
    pegadas_gato(c, 370, 640, 412, 8, "#2a1408", 90, 3)
    for x, y in ((120, 405), (880, 410), (560, 430)): c.L.fill(ell(x, y, 4, 2.6), hx("#f0c850")); c.L.fill(ell(x, y, 2, 1.2), hx("#8a6a20"))
def X_l_frente(c): cortina_frente(c, 1, "#6a0a0a", "#f0c850", 70, 150, 3) if False else None

def X_c_fundo(c):
    prateleira(c, 40, 230, 80, "bonecas", "#4a2414", seed=1) if False else None
    prateleira(c, 330, 120, 100, "vasos", "#4a2414", seed=2); prateleira(c, 700, 120, 60, "livros", "#4a2414", seed=3)
    tiras_papel(c, 20, 140, 250, 5, seed=3)
    envelopes_pendentes(c, [(230, 40), (480, 36), (690, 50)])
    quadro_pequeno(c, 330, 250, 40, 30, "#c8a850", "#7a1a1a", "pata")
    luz_prop(c, 560, 170, 100, "#ffd070", 0.3, glow=0.0)
def X_c_meio(c):
    bule_cha(c, 500, GY + 4)
    c.L.paint(rect(960, GY - 30, 1000, GY + 4), hx("#5a2a14"), ld=(-0.7, -0.4), tones=3); c.L.fill(rect(964, GY - 26, 996, GY - 22), hx("#f0c850"))
    cama_gato(c, 600, GY + 8, 50, "#c02a2a", "#f0c850")
def X_c_chao(c): pegadas_gato(c, 380, 640, 418, 7, "#2a1408", 80, 5)
def X_c_frente(c): cortina_frente(c, -1, "#6a0a0a", "#f0c850", 90, 240, 4)

def X_m_fundo(c):
    c.L.fill(rect(40, 66, 270, 70), hx("#2a0a08"))
    for x in (70, 120, 170, 230): c.L.fill(line([(x, 70), (x, 80)], 1), hx("#c8a850")); c.L.fill(ell(x, 90, 8, 10), hx("#c8503a")) if x % 100 else c.L.fill(ell(x, 90, 8, 10), hx("#c8a850"))
    prateleira(c, 590, 210, 120, "frascos", "#4a2414", seed=3); prateleira(c, 590, 260, 120, "xicaras", "#4a2414", seed=4)
    envelopes_pendentes(c, [(320, 60), (420, 40), (580, 50)])
    luz_prop(c, 155, 145, 120, "#ffb050", 0.5, "CHAMA", glow=0.0)
def X_m_meio(c):
    cesto_vapor(c, 260, GY - 56, 3, 16); bule_cha(c, 300, GY - 56)
    c.L.paint(rect(900, GY - 20, 930, GY + 4), hx("#5a2a14"), ld=(-0.7, -0.4), tones=3)
def X_m_chao(c): tapete_estilo(c, "ondas", 356, 432, 600, 980, "#8a1a1a", "#c8503a", "#f0c850")
def X_m_frente(c): cortina_frente(c, 1, "#6a0a0a", "#f0c850", 90, 240, 6)

AMBIENTES = {
    "trabalho": mais(_AMB_BASE["trabalho"], fundo=X_t_fundo, meio=X_t_meio, chao=X_t_chao, frente=X_t_frente,
                     vivos=[vivo("COLUNA", "MEIO", 140, 300, a=50, b=14, cor="#FFFFFF", n=4, alfa=0.22, seed=3, periodo=4.5)]),
    "lazer": mais(_AMB_BASE["lazer"], longe=lambda c: lua_ext(c, 380, 110, "#ffd8b0", 0.4, 100), fundo=X_l_fundo, meio=X_l_meio, chao=X_l_chao,
                  vivos=[vivo("COLUNA", "MEIO", 60, 330, a=60, b=16, cor="#FFFFFF", n=4, alfa=0.25, seed=3, periodo=4.2), vivo("PASSAROS", "FUNDO", 0, 40, a=3.0, b=100, cor="#16061A", n=2, seed=3)]),
    "casa": mais(_AMB_BASE["casa"], fundo=X_c_fundo, meio=X_c_meio, chao=X_c_chao, frente=X_c_frente,
                 vivos=[vivo("COLUNA", "MEIO", 500, 340, a=40, b=10, cor="#FFFFFF", n=3, alfa=0.18, seed=3, periodo=5), vivo("SOBE", "MEIO", 100, 100, a=800, b=260, cor="#FFD070", n=8, alfa=0.7, seed=4, periodo=9, plus=True)]),
    "comer": mais(_AMB_BASE["comer"], fundo=X_m_fundo, meio=X_m_meio, chao=X_m_chao, frente=X_m_frente,
                  vivos=[vivo("COLUNA", "MEIO", 260, 310, a=50, b=14, cor="#FFFFFF", n=4, alfa=0.22, seed=5, periodo=4.5), vivo("SOBE", "MEIO", 100, 100, a=800, b=260, cor="#FFD070", n=8, alfa=0.7, seed=6, periodo=9, plus=True)]),
}
