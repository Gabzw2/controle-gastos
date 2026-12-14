"""Tema UNICORNIO PRINCESA: castelo rosa de princesa.  Trabalho = sala de estudos real com escrivaninha e estante; Lazer = jardim real com roseiras, fonte e castelo ao fundo;
Casa = quarto de dossel rosa com penteadeira; Comer = salao de cha com mesa de doces e lustre."""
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
NOME = "Unicórnio Princesa"
PAL = dict(pedra="#e8a8c8", pedra_claro="#e8a0c0", piso="#f0c0d8", madeira="#c8788a", metal="#e8d0a0", ouro="#f0c860",
           luz="#fff0d0", luz2="#e8a8d0", tecido="#e84a8a", neblina="#f8d8e8", folha="#6ac88a")


def _castelo(c, x=380, base=360, esc=1.0, cor="#d880a8", tel="#a83a78"):
    torres = [(x - 110 * esc, 40 * esc, 120 * esc, "ponta"), (x - 60 * esc, 30 * esc, 170 * esc, "ponta"), (x - 10 * esc, 50 * esc, 210 * esc, "cupula"), (x + 50 * esc, 30 * esc, 160 * esc, "ponta"), (x + 90 * esc, 40 * esc, 110 * esc, "ameia")]
    torres = [tuple(int(v) if i < 3 else v for i, v in enumerate(t)) for t in torres]
    ceus.torres(c, torres, base, cor, tel, janelas="#fff0a0")


def _ceu(c, seed=3, castelo=True):
    ceus.degrade(c, [(0, "#7868d0"), (150, "#c870b8"), (290, "#e898a0"), (448, "#d8a0b8")])
    ceus.nuvens(c, [(90, 80, 80, 16, "#e0c0e0"), (330, 50, 80, 16, "#e0b8e0"), (440, 150, 70, 14, "#e0c0e0")], seed=seed)
    ceus.estrelas(c, 40, 100, ("#f0e0ea",), seed=seed)
    ceus.silhueta(c, 350, 24, 34, "#c078a8", "#a86090", haze=0.4, haze_cor="#e8b8d8", seed=seed + 2)
    if castelo:
        _castelo(c, 380, 384, 1.0)


def _frente(c, seed=3):
    rng = np.random.default_rng(seed)
    for x in (60, 1220):
        c.L.paint(rect(x - 24, 0, x + 24, 470), hx("#b0508a"), ld=(-1, 0), tones=3)
        c.L.paint(rect(x - 30, 380, x + 30, 470), hx("#c8689a"), ld=(0, -1), tones=3)
    for x in (300, 640, 980):
        c.L.fill(line([(x - 40, 0), (x, 36), (x + 40, 0)], 3), hx("#c8689a"))
        for k in (-30, 0, 30): c.L.fill(ell(x + k, 28 - abs(k) * 0.3, 7, 9), hx("#ff7ab0"))
    for _ in range(30):
        c.L.glow(rng.uniform(0, 1280), rng.uniform(30, 430), rng.uniform(3, 7), hx(["#fff0d0", "#e8a8d0"][int(rng.integers(0, 2))]), rng.uniform(.12, .28))


# ---------------------------------------------------------------------------------------------- TRABALHO (sala de estudos real)
def t_longe(c): _ceu(c, 3)
def t_fundo(c):
    arq.parede_lisa(c, 0, 345, "#e088b4", "#c06890", seed=3, ruido=0.4)
    for y in range(40, 330, 60):
        for x in range(30 + (y // 60 % 2) * 30, 768, 60): c.L.fill(poly([(x, y), (x + 6, y + 8), (x, y + 16), (x - 6, y + 8)]), hx("#d878a8"))
    for x0 in (60, 560): arq.janela(c, x0, 60, 280, 100, estilo="arco", cor="#d8b878", vidro=None)
    c.L.cut(rect(0, 0, 0, 0))
    estandarte(c, 360, 24, 36, 160, "#c8408a", "#f0c860", "estrela")
    for x in (24, 270, 500, 744): arq.pilastra(c, x, 0, 345, 14, cor="#e8b0cc")
    arq.rodape(c, 316, 345, "#d880a8"); arq.viga_teto(c, h=16, cor="#c8788a", passo=128, larg=10)
    lustre(c, 190, 60, 24, "#e8d0a0", "#fff0b0", 4, 40, "CHAMA", 0.3); lustre(c, 580, 60, 24, "#e8d0a0", "#fff0b0", 4, 40, "CHAMA", 0.3)
def t_chao(c): chaos.lajes(c, "#d088b0", tile=88, seed=3, haze=("#e0a0c8", 0.3, 60)); chaos.tapete(c, y0=354, y1=430, x0=300, x1=820, cor="#c8408a", borda="#f0c860", faixa="#ff90c0", losango=("#f0c860", "#8a2a5a"), brilho="#fff0b0")
def t_meio(c):
    ty = mesa(c, 780, GY + 4, w=200, h=42, tampo="#d088a8", perna="#c8788a", toalha=None)
    pergaminho(c, 740, ty, 30); livro_aberto(c, 800, ty - 2, 40, luz="#fff0d0", forca=0.3); calice(c, 850, ty, "#f0c860", "#e84a8a")
    cadeira(c, 700, GY + 4, 1, "#d088a8", 52)
    estante(c, 110, GY + 4, 110, 200, "#c8788a", seed=6, itens=["#e84a8a", "#f0c860", "#8a6ac8", "#6ac8c8", "#f0e0ea"])
    esfera_armilar(c, 260, GY + 4, 24, "#f0c860", "#ff90c0")
    pedestal(c, 970, GY + 2, 44, 30, "#e8a0c0"); orbe(c, 970, GY - 52, 10, "#ff90c0")
    pix.outline(c.L, 0.3)
def t_frente(c): _frente(c, 3)

# ---------------------------------------------------------------------------------------------- LAZER (jardim real)
def l_longe(c): _ceu(c, 7)
def l_fundo(c):
    ceus.silhueta(c, 300, 24, 40, "#c078a8", "#a86090", haze=0.3, haze_cor="#e8b8d8", seed=13)
    _castelo(c, 384, 346, 1.5, "#d888b0", "#a83a78")
    for x in (80, 690): arvore(c, x, 346, 190, "cerejeira", "#8a4a5a", "#ff8ab8", "#ffb8d4")
    c.L.paint(rect(0, 316, 768, 346), hx("#4aa878"), ld=(0, -1), tones=3, grain=0.2, seed=3)
    for x in range(10, 768, 34): moita_flor(c, x, 346, 30, 20, "#4ab880", ["#ff7ab0", "#fff0a0", "#f0e0ea"][x % 3], seed=x)
def l_chao(c): chaos.terreno(c, "#4aa878", "#388860", "grama", seed=4, amp=8, rim="#e8ffd0"); chaos.pedras_caminho(c, 414, 60, 1000, 58, "#d8a0b8", seed=3)
def l_meio(c):
    luz_sol(c, 380, 40, "#fff0d0", 0.5)
    fonte_agua(c, 800, GY + 6, 48, "#d8a0b8", "#9ad8ff")
    arco_dourado(c, 160, GY + 4, 110, 170, "#f0c860", "#ff8ab8") if False else None
    for x in (120, 250): moita_flor(c, x, GY + 6, 64, 56, "#4ab880", "#ff4a8a", seed=x); moita_flor(c, x, GY + 6, 50, 34, "#3aa070", "#ff7ab0", seed=x + 1)
    banco(c, 460, GY + 4, 80, "#d8a0b8") if False else None
    poste(c, 560, GY + 2, 120, "#e8d0a0", "#fff0b0", 0.45, 60)
    coluna_marmore(c, 960, GY - 120, GY + 4, 22, "#e8a0c0", "#f0c860")
    flor_alta(c, 380, GY + 8, 46, "#ff4a8a", "#fff0a0"); flor_alta(c, 420, GY + 8, 36, "#f0e0ea", "#f0c860")
    pix.outline(c.L, 0.3)
def l_frente(c): _frente(c, 4)

# ---------------------------------------------------------------------------------------------- CASA (quarto da princesa)
def c_longe(c): _ceu(c, 9)
def c_fundo(c):
    arq.parede_lisa(c, 0, 345, "#e090bc", "#c0688c", seed=4, ruido=0.4, listras=34)
    arq.janela(c, 280, 60, 260, 90, estilo="arco", cor="#d8b878", vidro=None)
    for x0 in (30, 640): estandarte(c, x0, 20, 30, 140, "#c8408a", "#f0c860", "lua" if x0 < 300 else "sol")
    arq.rodape(c, 316, 345, "#d880a8")
    for x in (24, 744): arq.pilastra(c, x, 0, 345, 12, cor="#e8b0cc")
    lustre(c, 380, 50, 22, "#e8d0a0", "#fff0b0", 4, 30, "CHAMA", 0.3)
def c_chao(c): chaos.tabuas(c, "#d088b0", seed=4, tile=260); tapete_redondo(c, 400, 410, 240, 24, "#c8408a", "#f0c860")
def c_meio(c):
    cama(c, 760, GY + 4, 190, estrutura="#e8b0cc", colcha="#e84a8a", travesseiro="#f0e0ea", altura=40, dossel=True)
    c.L.paint(poly([(630, GY - 90), (900, GY - 90), (880, GY - 44), (650, GY - 44)]), hx("#e090bc"), ld=(0, -1), tones=3)   # cortinado
    ty = mesa(c, 130, GY + 4, w=120, h=36, tampo="#e8a0c0", perna="#c8788a")
    espelho_ou_quadro(c, 130, GY - 140, 70, 90, "#f0c860", "#bfe4ff"); calice(c, 100, ty, "#f0c860", "#e84a8a"); frasco(c, 150, ty, 16, "#ff90c0", False)
    banco(c, 130, GY + 6, 60, "#d088a8"); novelo(c, 400, GY + 12, 8, "#ff7ab0")
    bau(c, 320, GY + 4, 50, 30, "#d088a8", "#f0c860")
    pix.outline(c.L, 0.3)
def c_frente(c): _frente(c, 5)

# ---------------------------------------------------------------------------------------------- COMER (salao de cha)
def m_longe(c): _ceu(c, 11)
def m_fundo(c):
    arq.parede_lisa(c, 0, 345, "#e49cc0", "#c474a0", seed=6, ruido=0.4)
    for x0 in (60, 300, 540): arq.janela(c, x0, 50, 270, 80, estilo="arco", cor="#d8b878", vidro=None)
    for x in (24, 264, 504, 744): arq.pilastra(c, x, 0, 345, 14, cor="#e8b0cc")
    arq.rodape(c, 316, 345, "#d880a8"); arq.viga_teto(c, h=16, cor="#c8788a", passo=128, larg=10)
    lustre(c, 190, 60, 28, "#e8d0a0", "#fff0b0", 5, 50, "CHAMA", 0.3); lustre(c, 570, 60, 28, "#e8d0a0", "#fff0b0", 5, 50, "CHAMA", 0.3)
def m_chao(c): chaos.lajes(c, "#d898b8", tile=84, seed=6, haze=("#e0a0c8", 0.3, 60))
def m_meio(c):
    ty = mesa(c, 790, GY + 4, w=250, h=42, tampo="#e8a0c0", perna="#c8788a", toalha="#f0e0ea")
    for x in (700, 760, 820): xicara(c, x, ty, 11, "#f0e0ea")
    c.L.paint(ell(790, ty - 6, 22, 8), hx("#ff90c0"), ld=(-0.3, -1), tones=3); c.L.paint(ell(790, ty - 16, 16, 8), hx("#fff0f8"), ld=(-0.3, -1), tones=3); c.L.fill(ell(790, ty - 25, 3, 3), hx("#e84a3a"))   # bolo
    jarra(c, 870, ty, 16, "#9ad8ff"); prato(c, 730, ty - 4, 14, "#e8a8d0")
    cadeira(c, 680, GY + 4, 1, "#d088a8"); cadeira(c, 900, GY + 4, -1, "#d088a8")
    ty2 = mesa(c, 160, GY + 4, w=110, h=34, tampo="#e8a0c0", perna="#c8788a", toalha="#ff90c0"); xicara(c, 140, ty2, 10, "#f0e0ea"); fruta(c, 180, ty2, 6, "#e84a3a")
    cadeira(c, 90, GY + 4, 1, "#d088a8")
    pedestal(c, 340, GY + 2, 44, 30, "#e8a0c0"); orbe(c, 340, GY - 52, 10, "#ff90c0")
    pix.outline(c.L, 0.3)
def m_frente(c): _frente(c, 6)


_ROSA = ("#A8A0F0", "#F8E0E8")
def _br(n=28): return emissor("BRILHO", n, 0, 60, 1024, 380, "#FFF0D0", "#FFD0E8", tam=1.5, periodo=6)
def _pet(): return emissor("FOLHA", 12, 0, 0, 1024, 220, "#FF8AB8", "#FFB8D4", tam=2.0, periodo=10, frente=True)
AMBIENTES = {
    "trabalho": Amb(t_longe, t_fundo, t_chao, t_meio, t_frente, post="int", reserva=_ROSA, luz=("#FFF0D0", "#8A2A5A"),
                    emissores=[_br(24)], vivos=[vivo("FEIXE", "FUNDO", 60, 60, a=100, b=280, cor="#FFF0C0", n=1, alfa=0.18, seed=2), vivo("FEIXE", "FUNDO", 560, 60, a=100, b=280, cor="#FFF0C0", n=1, alfa=0.18, seed=3)]),
    "lazer": Amb(l_longe, l_fundo, l_chao, l_meio, l_frente, post="ext", reserva=_ROSA, luz=("#FFF0D0", "#8A2A5A"),
                 emissores=[_br(36), _pet(), emissor("VAGALUME", 10, 24, 160, 1000, 390, "#FFF0A0", "#FF9AC8", tam=1.5, periodo=11, frente=True)],
                 vivos=[vivo("NUVENS", "LONGE", 0, 50, a=512, b=100, cor="#FFF0F8", n=4, alfa=0.8, seed=3, periodo=40), vivo("PASSAROS", "LONGE", 0, 70, a=3.0, b=100, cor="#8A4A8A", n=4, seed=4), vivo("SOBE", "MEIO", 760, 290, a=80, b=70, cor="#BFE4FF", n=8, alfa=0.6, seed=5, plus=True)]),
    "casa": Amb(c_longe, c_fundo, c_chao, c_meio, c_frente, post="int", reserva=_ROSA, luz=("#FFF0D0", "#8A2A5A"),
                emissores=[_br(24)], vivos=[vivo("FEIXE", "FUNDO", 290, 60, a=110, b=280, cor="#FFF0C0", n=1, alfa=0.18, seed=4)]),
    "comer": Amb(m_longe, m_fundo, m_chao, m_meio, m_frente, post="int", reserva=_ROSA, luz=("#FFF0D0", "#8A2A5A"),
                 emissores=[_br(24)], vivos=[vivo("COLUNA", "MEIO", 760, 330, a=50, b=12, cor="#FFFFFF", n=3, alfa=0.15, seed=3, periodo=5), vivo("FEIXE", "FUNDO", 320, 60, a=110, b=280, cor="#FFF0C0", n=1, alfa=0.16, seed=5)]),
}
