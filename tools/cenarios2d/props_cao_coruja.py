"""Props novos do grupo CAO/CORUJA (temas cachorro_* e coruja_*).  Convencao do kit: f(c, x, yb, ..., cor=None); `c` e o Ctx.
Cores via hexa(); luz via c.luz / c.fonte / c.ilumina.  Nada aqui mexe nos modulos comuns.
"""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import GY, hexa
from props_base import claro, escuro, K


def _p(c, cor, chave, padrao):
    return hexa(cor) if cor is not None else (c.p(chave) or hexa(padrao))


# =============================================================================================== telas / escritorio
def grafico(c, x0, y0, x1, y1, cor="#7affc0", seed=0, tipo="linha", subir=True, grade="#ffffff"):
    """Grafico dentro do retangulo (linha | velas | barras)."""
    L = c.L
    rng = np.random.default_rng(seed)
    col = hexa(cor)
    if grade:
        for yy in np.linspace(y0 + 2, y1 - 2, 4):
            L.shade_add(rect(int(x0 + 1), int(yy), int(x1 - 1), int(yy)), hexa(grade), 0.12)
    n = max(5, int((x1 - x0) / 5))
    t = np.linspace(0, 1, n)
    v = (t if subir else 1 - t) * 0.9 + np.cumsum(rng.normal(0, 0.09, n))
    v = (v - v.min()) / (np.ptp(v) + 1e-6)
    ys = y1 - 3 - v * (y1 - y0 - 6)
    xs = np.linspace(x0 + 2, x1 - 2, n)
    if tipo == "linha":
        pts = list(zip(xs, ys))
        area = poly(pts + [(x1 - 2, y1 - 2), (x0 + 2, y1 - 2)])
        L.shade_add(area, col, 0.18)
        L.fill(line(pts, 1), col)
        L.fill(ell(xs[-1], ys[-1], 1.6), (255, 255, 255))
    elif tipo == "velas":
        for i in range(0, n, 1):
            o = ys[i] + rng.uniform(-3, 3); cl = ys[i]
            up = cl < o
            cc = hexa("#4aff9a") if up else hexa("#ff5a6a")
            L.fill(line([(xs[i], min(o, cl) - 2), (xs[i], max(o, cl) + 2)], 1), cc)
            L.fill(rect(int(xs[i]) - 1, int(min(o, cl)), int(xs[i]) + 1, int(max(o, cl)) + 1), cc)
    else:
        for i in range(0, n, 2):
            hh = y1 - ys[i]
            L.fill(rect(int(xs[i]) - 1, int(ys[i]), int(xs[i]) + 1, int(y1 - 2)), col if i % 4 else claro(col, 1.3))


def monitor(c, x, yb, w=40, h=26, tela="#58d8ff", cor="#2a2e3a", graf=None, seed=0, forca=0.3, luz=True):
    """Monitor em pe sobre a mesa (yb = base do pe)."""
    L = c.L
    body = hexa(cor); t = hexa(tela)
    y1 = yb - 6; y0 = y1 - h
    L.paint(rect(x - 2, y1, x + 2, yb), body, ld=(-1, 0), tones=3)
    L.paint(rect(x - 9, yb - 2, x + 9, yb), escuro(body, 0.8), ld=(0, -1), tones=3)
    L.paint(rrect(x - w / 2, y0, x + w / 2, y1, 2), claro(body, 1.1), ld=(-0.4, -0.9), tones=3)
    scr = rect(x - w / 2 + 3, y0 + 3, x + w / 2 - 3, y1 - 3)
    L.paint_v(scr, claro(t, 0.9), escuro(t, 0.45), dither=False)
    if graf:
        grafico(c, int(x - w / 2 + 4), int(y0 + 4), int(x + w / 2 - 4), int(y1 - 4), cor=graf[0] if isinstance(graf, tuple) else graf,
                seed=seed, tipo=graf[1] if isinstance(graf, tuple) else "linha")
    else:
        for k in range(3):
            L.fill(rect(int(x - w / 2 + 6), int(y0 + 7 + k * 6), int(x + w / 2 - 6 - k * 5), int(y0 + 8 + k * 6)), claro(t, 1.3))
    L.glow(x, y0 + h / 2, w * 0.9, t, 0.28)
    if luz:
        c.ilumina(x, y0 + h / 2, w * 1.3, tela, forca, "PULSO", prof=30, tremor=0.15)


def telao(c, x0, y0, x1, y1, cor="#58d8ff", moldura="#1c2030", n=3, seed=0, forca=0.4, graf="#7affc0", tipo="linha"):
    """Tela grande na parede com varios paineis de grafico."""
    L = c.L
    mo = hexa(moldura); t = hexa(cor)
    L.paint(rrect(x0 - 5, y0 - 5, x1 + 5, y1 + 5, 3), mo, ld=(-0.4, -0.9), tones=3)
    L.paint_v(rect(x0, y0, x1, y1), escuro(t, 0.42), escuro(t, 0.2), dither=False)
    w = (x1 - x0) / n
    for i in range(n):
        a = int(x0 + i * w + 4); b = int(x0 + (i + 1) * w - 4)
        L.shade_add(rect(a, y0 + 5, b, y1 - 5), t, 0.10)
        grafico(c, a + 2, y0 + 8, b - 2, y1 - 8, cor=graf if i % 2 == 0 else "#ffd05a", seed=seed + i, tipo=tipo if i != 1 else "barras", subir=(i + seed) % 3 != 1)
    for k in range(4):
        L.fill(rect(int(x0 + 6), int(y0 + 2), int(x0 + 14 + k * 18), int(y0 + 3)), claro(t, 1.2))
    L.glow((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.7, t, 0.3, ry=(y1 - y0) * 1.1)
    c.ilumina((x0 + x1) / 2, (y0 + y1) / 2 + 20, (x1 - x0) * 0.9, cor, forca, "PULSO", prof=60, tremor=0.2)


def escrivaninha(c, x, yb=GY, w=130, h=40, tampo=None, corpo=None, gavetas=True):
    """Escrivaninha frontal com duas gavetas e vao central. Devolve o y do tampo."""
    L = c.L
    tp = _p(c, tampo, "madeira", "#6a4a30"); cp = _p(c, corpo, "madeira", "#4a3322")
    top = yb - h
    L.paint(rect(x - w / 2, top, x + w / 2, top + 5), claro(tp, 1.18), ld=(0, -1), tones=3, grain=0.2, seed=int(x))
    for sgn in (-1, 1):
        x0 = x + sgn * (w / 2 - 22) - 18 if sgn < 0 else x + (w / 2 - 22) - 18 + 14
        x0 = x - w / 2 + 3 if sgn < 0 else x + w / 2 - 3 - 36
        L.paint(rect(x0, top + 5, x0 + 36, yb), cp, ld=(-0.5, -0.8), tones=3, grain=0.25, seed=int(x0))
        if gavetas:
            for k in range(3):
                gy = top + 8 + k * ((yb - top - 10) // 3)
                L.fill(rect(int(x0 + 3), int(gy), int(x0 + 33), int(gy + 1)), escuro(cp, 0.55))
                L.fill(rect(int(x0 + 15), int(gy + 5), int(x0 + 21), int(gy + 6)), claro(hexa("#c8a85a"), 1.0))
    L.paint(rect(x - w / 2 + 40, top + 5, x + w / 2 - 40, top + 11), escuro(cp, 0.8), ld=(0, -1), tones=3)
    return top + 1


def arquivo(c, x, yb=GY, w=34, h=62, cor="#7a8a9a", gavetas=3):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), b, ld=(-0.6, -0.7), tones=4, grain=0.15, seed=int(x))
    gh = h / gavetas
    for k in range(gavetas):
        y0 = yb - h + k * gh
        L.fill(rect(int(x - w / 2 + 2), int(y0 + 2), int(x + w / 2 - 2), int(y0 + 3)), escuro(b, 0.5))
        L.fill(rect(int(x - 5), int(y0 + gh * 0.45), int(x + 5), int(y0 + gh * 0.45 + 2)), claro(b, 1.5))
        L.fill(rect(int(x - 8), int(y0 + 5), int(x + 8), int(y0 + 9)), claro(b, 1.15))


def planta(c, x, yb=GY, h=44, vaso="#a05a3a", folha="#3a8a4a", tipo="folhas", seed=0):
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    v = hexa(vaso); f = hexa(folha)
    vh = h * 0.32
    L.paint(poly([(x - h * 0.17, yb - vh), (x + h * 0.17, yb - vh), (x + h * 0.12, yb), (x - h * 0.12, yb)]), v, ld=(-0.7, -0.5), tones=3)
    L.paint(rect(x - h * 0.19, yb - vh - 2, x + h * 0.19, yb - vh + 2), claro(v, 1.2), ld=(0, -1), tones=3)
    n = 7 if tipo == "folhas" else 5
    for i in range(n):
        a = -math.pi / 2 + (i - (n - 1) / 2) * 0.42 + rng.uniform(-0.1, 0.1)
        ln = (h - vh) * rng.uniform(0.7, 1.0)
        mx = x + math.cos(a) * ln; my = yb - vh - 2 + math.sin(a) * ln
        wid = 4 if tipo == "folhas" else 2
        L.paint(poly([(x - 1, yb - vh), (mx - wid, my + 3), (mx, my), (mx + wid, my + 3), (x + 1, yb - vh)]), f if i % 2 else claro(f, 1.2), ld=(-0.5, -0.8), tones=3)


def quadro(c, x, y, w=40, h=30, moldura="#c8a85a", tipo="paisagem", cores=("#78b8e8", "#4a8a4a"), seed=0):
    """Quadro na parede (x,y = centro). tipo: paisagem | retrato | cartaz | diploma | mapa | cartum."""
    L = c.L
    mo = hexa(moldura)
    L.paint(rect(x - w / 2 - 3, y - h / 2 - 3, x + w / 2 + 3, y + h / 2 + 3), mo, ld=(-0.4, -0.9), tones=3)
    R = rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    c1, c2 = hexa(cores[0]), hexa(cores[1])
    if tipo == "paisagem":
        L.paint_v(R, c1, claro(c1, 1.2), dither=False)
        L.fill(ell(x - w * 0.15, y + h * 0.5, w * 0.55, h * 0.5) & R, c2)
        L.fill(ell(x + w * 0.25, y + h * 0.5, w * 0.4, h * 0.38) & R, escuro(c2, 0.8))
        L.fill(ell(x + w * 0.22, y - h * 0.22, h * 0.13), hexa("#fff0a0"))
    elif tipo == "retrato":
        L.fill(R, c1)
        L.fill(ell(x, y - h * 0.1, w * 0.22, h * 0.28) & R, c2)
        L.fill(ell(x, y + h * 0.5, w * 0.4, h * 0.3) & R, c2)
    elif tipo in ("cartaz", "diploma"):
        L.fill(R, c1)
        for k in range(int(h // 6)):
            L.fill(rect(int(x - w * 0.38), int(y - h / 2 + 5 + k * 5), int(x + w * 0.38 - (k % 3) * 6), int(y - h / 2 + 5 + k * 5)), c2)
        if tipo == "diploma":
            L.fill(ell(x, y + h * 0.28, 4), hexa("#d83a3a"))
    elif tipo == "mapa":
        L.fill(R, c1)
        rng = np.random.default_rng(seed + 3)
        pts = [(x - w / 2 + 3, y + rng.uniform(-h / 3, h / 3))]
        for k in range(6):
            pts.append((pts[-1][0] + w / 7, y + rng.uniform(-h / 3, h / 3)))
        L.fill(line(pts, 1) & R, c2)
        L.fill(ell(pts[-1][0], pts[-1][1], 2), hexa("#d83a3a"))
    else:
        L.fill(R, c1)
        L.fill(ell(x, y, w * 0.3, h * 0.35) & R, c2)
        L.fill(ell(x - 4, y - 2, 2), (20, 20, 20)); L.fill(ell(x + 4, y - 2, 2), (20, 20, 20))


def relogio(c, x, y, r=12, cor="#e8e0c8", aro="#3a2a22"):
    L = c.L
    L.paint(ell(x, y, r + 2), hexa(aro), ld=(-0.4, -0.9), tones=3)
    L.paint(ell(x, y, r), hexa(cor), ld=(-0.3, -0.9), tones=3)
    for k in range(12):
        a = k * math.pi / 6
        L.fill(rect(int(x + math.cos(a) * (r - 2)), int(y + math.sin(a) * (r - 2)), int(x + math.cos(a) * (r - 2)), int(y + math.sin(a) * (r - 2))), (30, 20, 20))
    L.fill(line([(x, y), (x + r * 0.5, y - r * 0.3)], 1), (30, 20, 20))
    L.fill(line([(x, y), (x - r * 0.2, y - r * 0.7)], 1), (30, 20, 20))


# =============================================================================================== rua / cidade
def poste(c, x, yb=GY, h=130, cor="#2e3440", luz_cor="#ffd890", forca=0.6, braco=18, raio=70):
    """Poste de rua com braco e cabeca de lampada (luz viva)."""
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - 2, yb - h, x + 2, yb), b, ld=(-1, 0), tones=3)
    L.paint(rect(x - 5, yb - 8, x + 5, yb), claro(b, 1.15), ld=(0, -1), tones=3)
    hx_ = x + braco
    L.fill(line([(x, yb - h + 3), (x + braco * 0.5, yb - h - 4), (hx_, yb - h)], 2), b)
    L.paint(poly([(hx_ - 9, yb - h), (hx_ + 9, yb - h), (hx_ + 6, yb - h + 6), (hx_ - 6, yb - h + 6)]), claro(b, 1.2), ld=(0, -1), tones=3)
    lc = hexa(luz_cor)
    L.fill(ell(hx_, yb - h + 6, 5, 2), lc)
    L.glow(hx_, yb - h + 8, raio * 0.6, lc, 0.6)
    c.ilumina(hx_, yb - h + 8, raio, luz_cor, forca, "PULSO", prof=50, tremor=0.15)


def casa_fachada(c, x, yb, w=130, h=90, parede="#e8c88a", telhado="#b8502a", porta="#3a6aa0", janela="#78b8e8", luz_jan=None, ondas=True, seed=0):
    """Casa de bairro (vista frontal): parede, telhado de telha, porta e janelas com grade/veneziana."""
    L = c.L
    pc = hexa(parede); tc = hexa(telhado)
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), pc, ld=(-0.4, -0.8), tones=4, grain=0.35, seed=seed or int(x))
    L.paint(rect(x - w / 2, yb - 6, x + w / 2, yb), escuro(pc, 0.7), ld=(0, -1), tones=3)
    rf = poly([(x - w / 2 - 8, yb - h + 2), (x - w / 2 + 14, yb - h - 22), (x + w / 2 - 14, yb - h - 22), (x + w / 2 + 8, yb - h + 2)])
    L.paint(rf, tc, ld=(0, -1), tones=4, grain=0.3, seed=int(x))
    if ondas:
        for k in range(1, 4):
            yy = yb - h - 22 + k * 6
            L.shade_add(rect(int(x - w / 2 - 6 + k * 3), int(yy), int(x + w / 2 + 6 - k * 3), int(yy)), (0, 0, 0), 0.25)
    L.fill(rect(int(x - w / 2 - 8), int(yb - h + 2), int(x + w / 2 + 8), int(yb - h + 5)), escuro(tc, 0.6))
    dx = x - w * 0.08
    L.paint(rrect(dx - 10, yb - 44, dx + 10, yb, 1), hexa(porta), ld=(-0.4, -0.9), tones=3)
    L.fill(ell(dx + 6, yb - 22, 1.5), (240, 220, 120))
    jx = x + w * 0.27
    jc = hexa(janela)
    L.paint(rect(jx - 14, yb - 66, jx + 14, yb - 30), escuro(pc, 0.6), ld=(0, -1), tones=3)
    L.paint_v(rect(jx - 11, yb - 63, jx + 11, yb - 33), claro(jc, 1.2) if not luz_jan else hexa(luz_jan), escuro(jc, 0.8) if not luz_jan else hexa(luz_jan), dither=False)
    L.fill(rect(int(jx), int(yb - 63), int(jx), int(yb - 33)), escuro(pc, 0.5)); L.fill(rect(int(jx - 11), int(yb - 48), int(jx + 11), int(yb - 48)), escuro(pc, 0.5))
    if luz_jan:
        L.glow(jx, yb - 48, 34, hexa(luz_jan), 0.4)
    jx2 = x - w * 0.34
    L.paint(rect(jx2 - 10, yb - 62, jx2 + 10, yb - 34), escuro(pc, 0.6), ld=(0, -1), tones=3)
    L.paint_v(rect(jx2 - 8, yb - 60, jx2 + 8, yb - 36), claro(jc, 1.2) if not luz_jan else hexa(luz_jan), escuro(jc, 0.8) if not luz_jan else hexa(luz_jan), dither=False)


def predio(c, x, yb, w=60, h=150, cor="#4a5a78", janela="#ffd890", acesas=0.4, seed=0, topo="plano", antena=False, passo=(11, 14)):
    """Predio com grade de janelas (algumas acesas)."""
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    b = hexa(cor)
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), b, ld=(-0.6, -0.5), tones=4, grain=0.2, seed=int(x))
    L.paint(rect(x - w / 2 - 2, yb - h - 3, x + w / 2 + 2, yb - h + 2), claro(b, 1.15), ld=(0, -1), tones=3)
    jc = hexa(janela)
    for yy in range(int(yb - h + 10), int(yb - 14), passo[1]):
        for xx in np.arange(x - w / 2 + 6, x + w / 2 - 6, passo[0]):
            if rng.random() < acesas:
                L.fill(rect(int(xx), yy, int(xx) + 5, yy + 6), jc)
                L.glow(xx + 2, yy + 3, 8, jc, 0.18)
            else:
                L.fill(rect(int(xx), yy, int(xx) + 5, yy + 6), escuro(b, 0.55))
    if antena:
        L.fill(rect(int(x), int(yb - h - 22), int(x), int(yb - h - 3)), escuro(b, 0.6))
        L.fill(rect(int(x - 1), int(yb - h - 24), int(x + 1), int(yb - h - 22)), (255, 80, 80))
        L.glow(x, yb - h - 23, 8, hx("#ff5050"), 0.5)


def cerca(c, x0, x1, yb=GY, h=28, cor="#e8e0d0", passo=11, tipo="estacas"):
    L = c.L
    b = hexa(cor)
    for xx in np.arange(x0, x1, passo):
        if tipo == "estacas":
            L.paint(poly([(xx, yb - h + 4), (xx + 3, yb - h), (xx + 6, yb - h + 4), (xx + 6, yb), (xx, yb)]), b, ld=(-1, -0.2), tones=3)
        else:
            L.paint(rect(xx, yb - h, xx + 3, yb), b, ld=(-1, 0), tones=3)
    for ry in (h * 0.7, h * 0.28):
        L.paint(rect(x0 - 2, yb - ry - 1, x1 + 6, yb - ry + 2), escuro(b, 0.85), ld=(0, -1), tones=3)


def muro(c, x0, x1, yb=GY, h=60, cor="#c8b898", topo="#a89878", seed=0):
    L = c.L
    L.paint(rect(x0, yb - h, x1, yb), hexa(cor), ld=(-0.3, -0.9), tones=4, grain=0.45, seed=seed or int(x0))
    L.paint(rect(x0 - 3, yb - h - 5, x1 + 3, yb - h + 2), hexa(topo), ld=(0, -1), tones=3)


def toldo(c, x0, x1, y, cores=("#d8402a", "#f4ecd8"), prof=22, larg=14):
    """Toldo listrado inclinado (camada fundo/meio)."""
    L = c.L
    k = 0
    for xx in np.arange(x0, x1, larg):
        col = hexa(cores[k % 2]); k += 1
        L.paint(poly([(xx, y), (xx + larg, y), (xx + larg + 2, y + prof), (xx - 2, y + prof)]), col, ld=(0, -1), tones=3)
        L.fill(ell(xx + larg / 2, y + prof, larg / 2, 3) & (pix.YY >= y + prof - 1), col)


def hidrante(c, x, yb=GY, h=26, cor="#d83a3a"):
    L = c.L; b = hexa(cor)
    L.paint(rrect(x - 6, yb - h * 0.7, x + 6, yb, 2), b, ld=(-0.6, -0.5), tones=3)
    L.paint(ell(x, yb - h * 0.72, 7, 5) & (pix.YY <= yb - h * 0.7), claro(b, 1.15), ld=(-0.3, -1), tones=3)
    L.fill(rect(int(x - 10), int(yb - h * 0.5), int(x + 10), int(yb - h * 0.4)), escuro(b, 0.8))
    L.fill(ell(x, yb - h * 0.95, 3, 3), claro(b, 1.2))


def placa(c, x, y, w=36, h=18, cor="#2a6aa0", borda="#f4ecd8", poste_h=0):
    """Placa (rua/loja). poste_h>0 desenha o poste ate o chao."""
    L = c.L
    if poste_h:
        L.paint(rect(x - 1, y, x + 1, y + poste_h), hx("#6a6a74"), ld=(-1, 0), tones=3)
    L.paint(rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 2), hexa(borda), ld=(-0.4, -0.9), tones=3)
    L.paint(rrect(x - w / 2 + 2, y - h / 2 + 2, x + w / 2 - 2, y + h / 2 - 2, 1), hexa(cor), ld=(-0.3, -0.9), tones=3)


def osso(c, x, y, w=18, cor="#f4ecd8", ang=0.0):
    """Osso de cachorro (decoracao/prop)."""
    L = c.L
    b = hexa(cor); dx = math.cos(ang) * w / 2; dy = math.sin(ang) * w / 2
    L.paint(line([(x - dx, y - dy), (x + dx, y + dy)], max(2, int(w * 0.22))), b, ld=(0, -1), tones=3)
    for sgn in (-1, 1):
        ex, ey = x + sgn * dx, y + sgn * dy
        L.paint(ell(ex, ey - w * 0.1, w * 0.17), b, ld=(-0.3, -0.8), tones=3)
        L.paint(ell(ex, ey + w * 0.1, w * 0.17), b, ld=(-0.3, -0.8), tones=3)


def tigela_cao(c, x, yb=GY, w=22, cor="#d84a4a", racao="#a8683a", osso_=False):
    L = c.L
    b = hexa(cor)
    L.paint(poly([(x - w / 2, yb - w * 0.4), (x + w / 2, yb - w * 0.4), (x + w * 0.38, yb), (x - w * 0.38, yb)]), b, ld=(-0.6, -0.4), tones=3)
    L.paint(ell(x, yb - w * 0.4, w / 2, w * 0.16), claro(b, 1.25), ld=(0, -1), tones=3)
    L.fill(ell(x, yb - w * 0.46, w * 0.4, w * 0.1), hexa(racao))
    for k in range(-2, 3):
        L.fill(ell(x + k * w * 0.14, yb - w * 0.52, 2, 1.5), claro(hexa(racao), 1.2))
    if osso_:
        osso(c, x, yb - w * 0.52, w * 0.9, ang=-0.3)


def cama_cao(c, x, yb=GY, w=70, cor="#c8503a", almofada="#f4e8d0", forma="redonda"):
    """Caminha de cachorro (cesto com almofada)."""
    L = c.L
    b = hexa(cor)
    if forma == "redonda":
        L.paint(ell(x, yb - 8, w / 2, 11), escuro(b, 0.75), ld=(0, -1), tones=3)
        L.paint(ell(x, yb - 12, w * 0.42, 7), hexa(almofada), ld=(0, -1), tones=4, grain=0.3, seed=int(x))
        L.paint(ell(x, yb - 6, w / 2, 9) & (pix.YY >= yb - 6), b, ld=(0, -1), tones=3)
        L.paint(ell(x - w * 0.34, yb - 14, 8, 6), claro(b, 1.1), ld=(-0.3, -1), tones=3)
        L.paint(ell(x + w * 0.34, yb - 14, 8, 6), claro(b, 1.1), ld=(-0.3, -1), tones=3)
    else:
        L.paint(rrect(x - w / 2, yb - 16, x + w / 2, yb, 4), b, ld=(-0.3, -0.9), tones=3)
        L.paint(rrect(x - w / 2 + 5, yb - 20, x + w / 2 - 5, yb - 8, 4), hexa(almofada), ld=(0, -1), tones=4)


def bola(c, x, yb=GY, r=8, cor="#f4f0e8", gomos="#2a2a2a"):
    L = c.L
    L.paint(ell(x, yb - r, r), hexa(cor), ld=(-0.6, -0.8), tones=4)
    for a in range(0, 360, 72):
        px = x + math.cos(math.radians(a)) * r * 0.55; py = yb - r + math.sin(math.radians(a)) * r * 0.55
        L.fill(ell(px, py, r * 0.22), hexa(gomos))
    L.fill(ell(x, yb - r, r * 0.25), hexa(gomos))


# =============================================================================================== parque / esportes
def balanco(c, x, yb=GY, w=90, h=70, cor="#c85a3a", assento="#f0c040", corrente="#9aa0aa"):
    L = c.L
    b = hexa(cor)
    for sgn in (-1, 1):
        L.paint(line([(x + sgn * w / 2, yb), (x + sgn * w * 0.28, yb - h)], 4), b, ld=(-1, 0), tones=3)
        L.paint(line([(x + sgn * w / 2 - sgn * 6, yb), (x + sgn * w * 0.28 + sgn * 4, yb - h + 4)], 3), escuro(b, 0.75), ld=(-1, 0), tones=3)
    L.paint(rect(x - w * 0.3, yb - h - 3, x + w * 0.3, yb - h + 2), claro(b, 1.1), ld=(0, -1), tones=3)
    for sx in (-w * 0.14, w * 0.14):
        for dx in (-5, 5):
            L.fill(line([(x + sx + dx, yb - h + 2), (x + sx + dx * 0.9, yb - 20)], 1), hexa(corrente))
        L.paint(rrect(x + sx - 8, yb - 21, x + sx + 8, yb - 17, 1), hexa(assento), ld=(0, -1), tones=3)


def gangorra(c, x, yb=GY, w=110, cor="#4a8ad8", apoio="#8a8a96", inclina=0.18):
    L = c.L
    L.paint(poly([(x - 10, yb), (x, yb - 22), (x + 10, yb)]), hexa(apoio), ld=(-0.5, -0.8), tones=3)
    dy = w / 2 * inclina * 2
    L.paint(poly([(x - w / 2, yb - 24 + dy * 0.5), (x + w / 2, yb - 24 - dy * 0.5), (x + w / 2, yb - 19 - dy * 0.5), (x - w / 2, yb - 19 + dy * 0.5)]), hexa(cor), ld=(0, -1), tones=3)
    for sgn in (-1, 1):
        px = x + sgn * w / 2; py = yb - 24 + sgn * -dy * 0.5
        L.paint(rect(px - 2, py - 8, px + 2, py), hx("#2a2a30"), ld=(-1, 0), tones=3)


def escorregador(c, x, yb=GY, h=70, comp=70, cor="#e8a030", escada="#8a8a96"):
    L = c.L
    b = hexa(cor)
    L.paint(poly([(x + 10, yb - h), (x + 10 + comp, yb - 4), (x + 10 + comp + 6, yb - 6), (x + 14, yb - h - 4)]), b, ld=(0, -1), tones=3)
    L.paint(rect(x - 12, yb - h, x + 12, yb - h + 5), claro(b, 1.1), ld=(0, -1), tones=3)
    for dx in (-10, 10):
        L.paint(rect(x + dx - 1, yb - h, x + dx + 1, yb), hexa(escada), ld=(-1, 0), tones=3)
    for k in range(1, int(h // 12)):
        L.fill(rect(int(x - 10), int(yb - k * 12), int(x + 10), int(yb - k * 12 + 1)), hexa(escada))


def trave_gol(c, x, yb=GY, w=100, h=54, cor="#f4f0e8", rede="#ffffff"):
    L = c.L
    b = hexa(cor)
    for xx in np.arange(x - w / 2 + 4, x + w / 2, 6):
        L.shade_add(rect(int(xx), int(yb - h), int(xx), int(yb)), hexa(rede), 0.22)
    for yy in np.arange(yb - h + 4, yb, 6):
        L.shade_add(rect(int(x - w / 2), int(yy), int(x + w / 2), int(yy)), hexa(rede), 0.22)
    for sx in (x - w / 2, x + w / 2):
        L.paint(rect(sx - 2, yb - h, sx + 2, yb), b, ld=(-1, 0), tones=3)
    L.paint(rect(x - w / 2 - 2, yb - h - 2, x + w / 2 + 2, yb - h + 2), b, ld=(0, -1), tones=3)


# =============================================================================================== espaco / tecnologia
def foguete(c, x, yb=GY, h=150, cor="#e8ecf4", ponta="#d83a3a", aleta="#d83a3a", janela="#58d8ff", pernas=True, listras=True):
    L = c.L
    b = hexa(cor); w = h * 0.2
    body = poly([(x - w, yb - 14), (x - w, yb - h * 0.62), (x - w * 0.75, yb - h * 0.82), (x, yb - h), (x + w * 0.75, yb - h * 0.82), (x + w, yb - h * 0.62), (x + w, yb - 14)])
    body |= ell(x, yb - h * 0.62, w, h * 0.22) & (pix.YY < yb - h * 0.55)
    L.paint(body, b, ld=(-0.8, -0.3), tones=5, spread=1.2)
    L.paint(poly([(x - w * 0.76, yb - h * 0.8), (x, yb - h), (x + w * 0.76, yb - h * 0.8)]) & body, hexa(ponta), ld=(-0.8, -0.3), tones=4)
    if listras:
        L.fill(rect(int(x - w), int(yb - h * 0.5), int(x + w), int(yb - h * 0.46)), hexa(ponta))
        L.fill(rect(int(x - w), int(yb - h * 0.3), int(x + w), int(yb - h * 0.28)), hexa(ponta))
    jr = w * 0.5
    L.paint(ell(x, yb - h * 0.68, jr + 3), escuro(b, 0.55), ld=(0, -1), tones=3)
    L.paint_v(ell(x, yb - h * 0.68, jr), claro(hexa(janela), 1.1), escuro(hexa(janela), 0.5), dither=False)
    L.fill(ell(x - jr * 0.3, yb - h * 0.72, jr * 0.2), (255, 255, 255))
    for sgn in (-1, 1):
        L.paint(poly([(x + sgn * w, yb - h * 0.3), (x + sgn * (w + h * 0.14), yb - 4), (x + sgn * w, yb - h * 0.12)]), hexa(aleta), ld=(-sgn * 0.5, -0.8), tones=3)
    L.paint(rect(x - w * 0.55, yb - 16, x + w * 0.55, yb - 6), hx("#4a4a58"), ld=(0, -1), tones=3)
    if pernas:
        for sgn in (-1, 1):
            L.fill(line([(x + sgn * w * 0.7, yb - 10), (x + sgn * (w + 12), yb)], 2), hx("#5a5a68"))


def rover(c, x, yb=GY, w=70, cor="#e8e0d0", painel="#2a4a8a"):
    L = c.L
    b = hexa(cor)
    L.paint(rrect(x - w / 2, yb - 30, x + w / 2, yb - 14, 3), b, ld=(-0.5, -0.8), tones=4)
    L.paint(rect(x - w * 0.2, yb - 42, x + w * 0.2, yb - 30), claro(b, 1.1), ld=(-0.4, -0.9), tones=3)
    L.fill(rect(int(x - w * 0.14), int(yb - 39), int(x + w * 0.14), int(yb - 32)), hx("#58d8ff"))
    L.fill(line([(x + w * 0.3, yb - 30), (x + w * 0.38, yb - 56)], 1), hx("#8a8a96"))
    L.paint(ell(x + w * 0.38, yb - 58, 6, 3), hexa(painel), ld=(0, -1), tones=3)
    for dx in (-w * 0.36, 0, w * 0.36):
        L.paint(ell(x + dx, yb - 8, 9), hx("#2a2a32"), ld=(-0.4, -0.8), tones=3)
        L.fill(ell(x + dx, yb - 8, 3), hx("#9a9aa6"))


def painel_solar(c, x, yb=GY, w=70, h=34, cor="#2a4a9a", suporte="#8a8a96"):
    L = c.L
    L.paint(rect(x - 2, yb - h * 0.6, x + 2, yb), hexa(suporte), ld=(-1, 0), tones=3)
    p = poly([(x - w / 2, yb - h * 0.5), (x + w / 2 - 8, yb - h * 0.95), (x + w / 2, yb - h * 0.45), (x - w / 2 + 8, yb - h * 0.05)])
    L.paint(p, hexa(cor), ld=(-0.5, -0.8), tones=4)
    for k in range(1, 6):
        t = k / 6
        ax = x - w / 2 + (w - 8) * t + 8 * (1 - t) * 0
        L.fill(line([(x - w / 2 + 8 * t + (w - 16) * t, yb - h * 0.05 - h * 0.9 * t + h * 0.45 * 0), (x - w / 2 + (w - 8) * t, yb - h * 0.5 - h * 0.45 * t + 0)], 1) & p, claro(hexa(cor), 1.6))


def antena_parab(c, x, yb=GY, h=60, cor="#e8e8f0", r=22, ang=-0.6):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - 2, yb - h, x + 2, yb), escuro(b, 0.7), ld=(-1, 0), tones=3)
    cx, cy = x, yb - h
    L.paint(poly([(cx - r * 0.8, cy - r * 0.5), (cx + r * 0.3, cy - r * 0.95), (cx + r * 0.55, cy + r * 0.1), (cx - r * 0.55, cy + r * 0.45)]), b, ld=(-0.5, -0.8), tones=4)
    L.fill(line([(cx - r * 0.1, cy - r * 0.2), (cx + r * 0.7, cy - r * 1.05)], 1), escuro(b, 0.6))
    L.fill(ell(cx + r * 0.7, cy - r * 1.05, 2), hx("#ff5050"))


def domo_vidro(c, x, yb, w=200, h=120, cor="#aee8ff", aro="#c8d0dc", alfa=60):
    """Domo de vidro translucido (camada fundo/meio)."""
    L = c.L
    m = ell(x, yb, w / 2, h) & (pix.YY <= yb)
    L.fill(m, hexa(cor), alfa)
    ring = m & ~ell(x, yb, w / 2 - 3, h - 3)
    L.fill(ring, hexa(aro))
    for k in (-0.55, -0.2, 0.2, 0.55):
        L.fill(line([(x, yb - h), (x + k * w / 2, yb)], 1) & m, hexa(aro))
    L.fill(rect(int(x - w / 2), int(yb - 5), int(x + w / 2), int(yb)), hexa(aro))


def modulo(c, x, yb=GY, w=120, h=70, cor="#dde2ea", janela="#58d8ff", porta=True):
    """Modulo habitacional cilindrico."""
    L = c.L
    b = hexa(cor)
    m = rrect(x - w / 2, yb - h, x + w / 2, yb, 12)
    L.paint(m, b, ld=(-0.3, -1), tones=5, spread=1.2)
    for k in range(1, 4):
        L.shade_add(rect(int(x - w / 2 + k * w / 4), int(yb - h), int(x - w / 2 + k * w / 4), int(yb)) & m, (0, 0, 0), 0.22)
    jc = hexa(janela)
    for k in (0.28, 0.72):
        L.paint_v(rrect(x - w / 2 + w * k - 10, yb - h * 0.72, x - w / 2 + w * k + 10, yb - h * 0.4, 6), claro(jc, 1.1), escuro(jc, 0.5), dither=False)
    if porta:
        L.paint(rrect(x - 7, yb - h * 0.55, x + 7, yb, 3), escuro(b, 0.65), ld=(0, -1), tones=3)
    L.paint(rect(x - w * 0.2, yb - h - 10, x + w * 0.2, yb - h + 2), claro(b, 1.1), ld=(0, -1), tones=3)


def lua_cratera(c, x, y, r, cor="#b8bcc8", seed=0):
    """Esfera lunar com crateras."""
    L = c.L
    L.glow(x, y, r * 2, hexa(cor), 0.25)
    m = ell(x, y, r)
    L.paint(m, hexa(cor), ld=(-0.7, -0.6), tones=5, grain=0.3, seed=seed)
    rng = np.random.default_rng(seed + 5)
    for _ in range(int(r / 3)):
        a = rng.uniform(0, 6.28); d = rng.uniform(0, r * 0.75); rr = rng.uniform(r * 0.06, r * 0.18)
        L.shade_add(ell(x + math.cos(a) * d, y + math.sin(a) * d, rr) & m, (0, 0, 0), 0.22)
        L.shade_add(ell(x + math.cos(a) * d - rr * 0.25, y + math.sin(a) * d - rr * 0.25, rr * 0.7) & m, (255, 255, 255), 0.1)


def terra_astro(c, x, y, r, seed=0):
    """Planeta Terra (azul com continentes e nuvens)."""
    L = c.L
    L.glow(x, y, r * 1.8, hx("#58a8ff"), 0.4)
    m = ell(x, y, r)
    L.paint(m, hx("#2a6ad0"), ld=(-0.7, -0.5), tones=5, grain=0.2, seed=seed)
    rng = np.random.default_rng(seed + 3)
    for _ in range(9):
        a = rng.uniform(0, 6.28); d = rng.uniform(0, r * 0.7)
        cx, cy = x + math.cos(a) * d, y + math.sin(a) * d
        L.shade_add(ell(cx, cy, rng.uniform(r * 0.12, r * 0.3), rng.uniform(r * 0.08, r * 0.2)) & m, hx("#3a9a4a"), 0.8)
    for _ in range(10):
        a = rng.uniform(0, 6.28); d = rng.uniform(0, r * 0.85)
        L.shade_add(ell(x + math.cos(a) * d, y + math.sin(a) * d, rng.uniform(r * 0.15, r * 0.35), rng.uniform(r * 0.04, r * 0.08)) & m, (255, 255, 255), 0.55)
    L.shade_add(m & (pix.XX > x + r * 0.35) , (0, 10, 40), 0.35)


def cratera_chao(c, cx, cy, rx, ry, cor="#6a7084", aro="#9aa0b4"):
    """Cratera rasa no piso (camada chao)."""
    L = c.L
    L.paint(ell(cx, cy, rx, ry), escuro(hexa(cor), 0.7), ld=(0, 1), tones=3)
    L.paint(ell(cx, cy + ry * 0.12, rx * 0.86, ry * 0.8), escuro(hexa(cor), 0.5), ld=(0, 1), tones=3)
    L.fill(ell(cx, cy, rx, ry) & ~ell(cx, cy + 2, rx - 2, ry - 1) & (pix.YY < cy), hexa(aro))


def tubos_teto(c, y=14, cor="#6a7288", n=3, seed=0, larg=None):
    """Canos/dutos horizontais no teto (fundo)."""
    L = c.L
    larg = larg or pix.W
    for k in range(n):
        yy = y + k * 11
        L.paint(rect(0, yy, larg, yy + 7), hexa(cor), ld=(0, -1), tones=4)
        for xx in range(30 + k * 40, larg, 140):
            L.paint(rect(xx, yy - 2, xx + 6, yy + 9), escuro(hexa(cor), 0.7), ld=(-1, 0), tones=3)


# =============================================================================================== cozinha
def fogao_ind(c, x, yb=GY, w=100, h=48, cor="#b8c0cc", chama="#ff9a40"):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), b, ld=(-0.5, -0.8), tones=5, spread=1.2)
    L.paint(rect(x - w / 2 - 2, yb - h - 3, x + w / 2 + 2, yb - h + 3), claro(b, 1.15), ld=(0, -1), tones=3)
    L.paint(rect(x - w * 0.4, yb - h * 0.62, x + w * 0.4, yb - 6), escuro(b, 0.55), ld=(0, -1), tones=3)
    L.paint_v(rect(x - w * 0.34, yb - h * 0.54, x + w * 0.34, yb - 12), hx("#3a2a28"), hx("#1a1214"), dither=False)
    for k in range(5):
        L.fill(ell(x - w * 0.4 + (k + 0.5) * w * 0.16, yb - h * 0.78, 2.2), hx("#2a2a32"))
    for kx in (-0.3, 0, 0.3):
        px = x + kx * w
        L.fill(rect(int(px - 12), int(yb - h - 1), int(px + 12), int(yb - h)), hx("#2a2a32"))
        L.fill(poly([(px - 4, yb - h - 1), (px, yb - h - 6), (px + 4, yb - h - 1)]), hexa(chama))
        L.fill(poly([(px - 2, yb - h - 1), (px, yb - h - 4), (px + 2, yb - h - 1)]), claro(hexa(chama), 1.4))
        c.luz(px, yb - h - 3, 18, hexa(chama), 0.22, "CHAMA")
    c.fonte(x, yb - h, hexa(chama), 0.5, 220, prof=40, tremor=0.6)


def panela(c, x, yb, r=14, h=None, cor="#9aa2ae", tampa=True, fumaca=False):
    L = c.L
    h = h or r
    b = hexa(cor)
    L.paint(rect(x - r, yb - h, x + r, yb), b, ld=(-0.8, -0.3), tones=4)
    L.paint(ell(x, yb - h, r, r * 0.28), claro(b, 1.2), ld=(0, -1), tones=3)
    L.fill(rect(int(x + r), int(yb - h + 2), int(x + r + 8), int(yb - h + 4)), escuro(b, 0.6))
    L.fill(rect(int(x - r - 8), int(yb - h + 2), int(x - r), int(yb - h + 4)), escuro(b, 0.6))
    if tampa:
        L.paint(ell(x, yb - h - 1, r * 0.95, r * 0.3), claro(b, 1.1), ld=(0, -1), tones=3)
        L.fill(ell(x, yb - h - 4, 2.5), escuro(b, 0.5))


def coifa(c, x, y, w=120, h=34, cor="#aab2be"):
    L = c.L
    b = hexa(cor)
    L.paint(poly([(x - w * 0.28, y - h), (x + w * 0.28, y - h), (x + w / 2, y), (x - w / 2, y)]), b, ld=(-0.4, -0.9), tones=5)
    L.paint(rect(x - w * 0.16, y - h - 40, x + w * 0.16, y - h), escuro(b, 0.85), ld=(-1, 0), tones=3)
    L.paint(rect(x - w / 2, y - 2, x + w / 2, y + 4), claro(b, 1.2), ld=(0, -1), tones=3)


def panelas_penduradas(c, x, y, w=140, n=5, cor="#9aa2ae", seed=0):
    """Barra com panelas/utensilios pendurados."""
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    L.paint(rect(x - w / 2, y, x + w / 2, y + 3), hx("#6a6a74"), ld=(0, -1), tones=3)
    for i in range(n):
        px = x - w / 2 + (i + 0.5) * w / n
        t = i % 3
        if t == 0:
            L.fill(line([(px, y + 3), (px, y + 12)], 1), hx("#4a4a54"))
            L.paint(ell(px, y + 22, 9), hexa(cor), ld=(-0.5, -0.8), tones=4)
            L.fill(ell(px, y + 22, 6), escuro(hexa(cor), 0.5))
        elif t == 1:
            L.fill(line([(px, y + 3), (px, y + 10)], 1), hx("#4a4a54"))
            L.paint(rect(px - 5, y + 10, px + 5, y + 34), hx("#5a3c28"), ld=(-1, 0), tones=3)
            L.paint(ell(px, y + 40, 8, 8), escuro(hexa(cor), 0.8), ld=(-0.5, -0.8), tones=3)
        else:
            L.fill(line([(px, y + 3), (px, y + 8)], 1), hx("#4a4a54"))
            L.paint(rect(px - 2, y + 8, px + 2, y + 32), hexa(cor), ld=(-1, 0), tones=3)
            L.paint(poly([(px - 6, y + 32), (px + 6, y + 32), (px + 4, y + 42), (px - 4, y + 42)]), claro(hexa(cor), 1.1), ld=(-0.5, -0.8), tones=3)


def bancada(c, x, yb=GY, w=140, h=44, tampo="#c8d0d8", corpo="#8a94a2", portas=3):
    """Bancada/balcao de inox (ou madeira) com portas. Devolve y do tampo."""
    L = c.L
    t = hexa(tampo); b = hexa(corpo)
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb - 4), b, ld=(-0.4, -0.9), tones=4)
    L.paint(rect(x - w / 2 - 3, yb - h - 5, x + w / 2 + 3, yb - h + 3), claro(t, 1.1), ld=(0, -1), tones=3)
    pw = w / portas
    for k in range(portas):
        px = x - w / 2 + k * pw
        L.fill(rect(int(px), int(yb - h + 5), int(px + 1), int(yb - 5)), escuro(b, 0.5))
        L.fill(rect(int(px + pw / 2 - 1), int(yb - h * 0.6), int(px + pw / 2 + 1), int(yb - h * 0.45)), claro(b, 1.5))
    L.paint(rect(x - w / 2, yb - 5, x + w / 2, yb), escuro(b, 0.5), ld=(0, -1), tones=3)
    return yb - h - 2


def geladeira(c, x, yb=GY, w=48, h=100, cor="#c8d0d8"):
    L = c.L
    b = hexa(cor)
    L.paint(rrect(x - w / 2, yb - h, x + w / 2, yb, 3), b, ld=(-0.6, -0.5), tones=5, spread=1.2)
    L.fill(rect(int(x - w / 2 + 2), int(yb - h * 0.62), int(x + w / 2 - 2), int(yb - h * 0.62) + 1), escuro(b, 0.5))
    L.fill(rect(int(x + w * 0.28), int(yb - h * 0.9), int(x + w * 0.28) + 2, int(yb - h * 0.7)), escuro(b, 0.5))
    L.fill(rect(int(x + w * 0.28), int(yb - h * 0.5), int(x + w * 0.28) + 2, int(yb - h * 0.3)), escuro(b, 0.5))


def prateleira(c, x, y, w=100, cor="#6a4a30", itens="potes", seed=0):
    """Prateleira de parede com itens (potes | livros | garrafas | latas)."""
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    L.paint(rect(x - w / 2, y, x + w / 2, y + 4), hexa(cor), ld=(0, -1), tones=3)
    for xx in (x - w / 2 + 6, x + w / 2 - 10):
        L.fill(line([(xx, y + 4), (xx + 4, y + 10)], 1), escuro(hexa(cor), 0.7))
    cols = ["#d8503a", "#e8c050", "#58a868", "#4a88c8", "#c8c0b0", "#a8683a", "#8a58c8"]
    xx = x - w / 2 + 4
    while xx < x + w / 2 - 8:
        ww = rng.integers(7, 12); hh = rng.integers(10, 20)
        col = hexa(cols[int(rng.integers(0, len(cols)))])
        if itens == "livros":
            L.paint(rect(xx, y - hh - 4, xx + ww // 2 + 2, y), col, ld=(-1, 0), tones=3)
            xx += ww // 2 + 3
        elif itens == "garrafas":
            L.paint(rect(xx + 2, y - hh - 4, xx + ww - 2, y), col, ld=(-1, 0), tones=3)
            L.fill(rect(int(xx + 3), int(y - hh - 8), int(xx + ww - 3), int(y - hh - 4)), col)
            xx += ww + 2
        else:
            L.paint(rrect(xx, y - hh, xx + ww, y, 2), col, ld=(-0.7, -0.6), tones=3)
            L.fill(rect(int(xx), int(y - hh - 2), int(xx + ww), int(y - hh)), claro(col, 1.3))
            xx += ww + 2


# =============================================================================================== ninja / japones
def alvo_treino(c, x, yb=GY, h=60, r=15):
    L = c.L
    L.paint(rect(x - 2, yb - h, x + 2, yb), hx("#5a3c28"), ld=(-1, 0), tones=3)
    L.paint(rect(x - 12, yb - 6, x + 12, yb), hx("#4a3220"), ld=(0, -1), tones=3)
    cy = yb - h - r + 6
    for rr, col in ((r, "#e8e0c8"), (r * 0.72, "#c83a3a"), (r * 0.46, "#e8e0c8"), (r * 0.2, "#c83a3a")):
        L.paint(ell(x, cy, rr), hexa(col), ld=(-0.4, -0.8), tones=3)
    L.fill(line([(x - 4, cy - 3), (x + 4, cy + 2)], 1), hx("#2a2a30"))


def boneco_treino(c, x, yb=GY, h=70, cor="#c8a068"):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - 3, yb - h, x + 3, yb), hx("#5a3c28"), ld=(-1, 0), tones=3)
    L.paint(rect(x - 14, yb - h * 0.78, x + 14, yb - h * 0.7), b, ld=(0, -1), tones=3)
    L.paint(rrect(x - 8, yb - h * 0.92, x + 8, yb - h * 0.45, 4), b, ld=(-0.7, -0.4), tones=4, grain=0.3, seed=int(x))
    L.fill(rect(int(x - 8), int(yb - h * 0.62), int(x + 8), int(yb - h * 0.6)), hx("#8a6a40"))
    L.paint(rect(x - 12, yb - 6, x + 12, yb), hx("#4a3220"), ld=(0, -1), tones=3)
    L.fill(ell(x, yb - h * 0.97, 1.6), hx("#d83a3a"))


def tronco_treino(c, x, yb=GY, h=60, r=8, cor="#6a4a2c"):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - r, yb - h, x + r, yb), b, ld=(-1, -0.1), tones=4, grain=0.4, seed=int(x))
    L.paint(ell(x, yb - h, r, r * 0.35), claro(b, 1.35), ld=(0, -1), tones=3)
    L.fill(line([(x - r, yb - h * 0.5), (x + r, yb - h * 0.45)], 1), escuro(b, 0.5))
    L.fill(line([(x - r, yb - h * 0.8), (x + r, yb - h * 0.76)], 1), escuro(b, 0.5))


def futon(c, x, yb=GY, w=110, colcha="#3a5a8a", travesseiro="#f0e8d8"):
    L = c.L
    L.paint(rrect(x - w / 2, yb - 14, x + w / 2, yb, 4), hexa(colcha), ld=(0, -1), tones=3, grain=0.3, seed=int(x))
    L.paint(rrect(x - w / 2, yb - 16, x - w / 2 + 30, yb - 6, 4), hexa(travesseiro), ld=(0, -1), tones=4)
    L.fill(rect(int(x - w / 2 + 40), int(yb - 13), int(x + w / 2 - 4), int(yb - 13)), claro(hexa(colcha), 1.4))


def mesa_baixa(c, x, yb=GY, w=100, h=22, tampo="#7a5a3a", perna="#4a3220"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb - h + 5), hexa(tampo), ld=(0, -1), tones=3, grain=0.25, seed=int(x))
    for dx in (-w / 2 + 6, w / 2 - 10):
        L.paint(rect(x + dx, yb - h + 5, x + dx + 4, yb), hexa(perna), ld=(-1, 0), tones=3)
    return yb - h + 1


def pergaminhos_pilha(c, x, yb, n=4, w=40, cor="#e8dcb8", fita="#c83a3a"):
    L = c.L
    for k in range(n):
        y = yb - 6 - k * 8
        L.paint(rrect(x - w / 2, y - 3, x + w / 2, y + 3, 3), hexa(cor), ld=(0, -1), tones=3)
        L.fill(ell(x - w / 2, y, 3), claro(hexa(cor), 0.85)); L.fill(ell(x + w / 2, y, 3), claro(hexa(cor), 0.85))
        L.fill(rect(int(x - 3), int(y - 3), int(x + 3), int(y + 3)), hexa(fita))


def rolo_parede(c, x, y, w=30, h=90, cor="#f0e4c8", ponta="#4a3220", fita="#8a2a2a"):
    """Pergaminho pendurado (kakejiku generico) com um simbolo de pinceladas."""
    L = c.L
    L.paint(rect(x - w / 2 - 3, y, x + w / 2 + 3, y + h), hexa(fita), ld=(-0.4, -0.9), tones=3)
    L.paint(rect(x - w / 2, y + 6, x + w / 2, y + h - 6), hexa(cor), ld=(-0.2, -1), tones=3, grain=0.2, seed=int(x))
    L.fill(rect(int(x - w / 2 - 5), int(y - 3), int(x + w / 2 + 5), int(y + 1)), hexa(ponta))
    L.fill(rect(int(x - w / 2 - 5), int(y + h), int(x + w / 2 + 5), int(y + h + 4)), hexa(ponta))
    rng = np.random.default_rng(int(x))
    for k in range(4):
        yy = y + 16 + k * (h - 40) / 3
        L.fill(line([(x - w * 0.3, yy), (x + w * 0.1 + rng.uniform(-2, 6), yy + rng.uniform(-4, 4)), (x + w * 0.3, yy + rng.uniform(-3, 3))], 2), hx("#2a2a30"))


def tatame(c, x0, x1, y0=330, y1=440, cor="#b8c080", borda="#3a4a2a", passo=96):
    """Piso de tatame (camada chao): esteiras com bordas."""
    L = c.L
    rng = np.random.default_rng(3)
    for k, xx in enumerate(range(x0, x1, passo)):
        for j, (ya, yb_) in enumerate(((y0, (y0 + y1) // 2), ((y0 + y1) // 2, y1))):
            tone = claro(hexa(cor), 0.92 + 0.12 * rng.random())
            L.paint(rect(xx, ya, xx + passo - 2, yb_ - 2), tone, ld=(0, -1), tones=3, grain=0.25, seed=k * 3 + j)
            L.fill(rect(xx, ya, xx + passo - 2, ya + 1), escuro(hexa(borda), 1.0))
            L.fill(rect(xx, ya, xx + 1, yb_ - 2), escuro(hexa(borda), 1.0))


# =============================================================================================== natureza / selvagem
def galho(c, pts, w=10, cor="#5a3c28", folhas=None, seed=0):
    """Galho grosso por polilinha (taper simples); folhas=(cor1,cor2) espalha folhagem."""
    L = c.L
    b = hexa(cor)
    n = len(pts) - 1
    for i in range(n):
        ww = max(2, int(w * (1 - 0.7 * i / max(1, n))))
        L.paint(line([pts[i], pts[i + 1]], ww), b, ld=(-0.3, -1), tones=4, grain=0.4, seed=seed + i)
    if folhas:
        rng = np.random.default_rng(seed + 11)
        f1, f2 = hexa(folhas[0]), hexa(folhas[1])
        for (px, py) in pts[1:]:
            for _ in range(3):
                L.paint(ell(px + rng.uniform(-14, 14), py + rng.uniform(-10, 8), rng.uniform(7, 13), rng.uniform(4, 8)), f1 if rng.random() < 0.6 else f2, ld=(-0.4, -0.9), tones=3, grain=0.3, seed=int(px))


def ninho(c, x, yb=GY, w=70, h=24, cor="#8a6a3a", ovos="#f0e8d0", cama="#d8c8a0"):
    L = c.L
    b = hexa(cor)
    L.paint(ell(x, yb - h * 0.45, w / 2, h * 0.55) & (pix.YY <= yb), b, ld=(-0.4, -1), tones=4, grain=0.5, seed=int(x))
    rng = np.random.default_rng(int(x) + 1)
    for _ in range(int(w / 3)):
        px = x + rng.uniform(-w * 0.46, w * 0.46); py = yb - rng.uniform(1, h * 0.9)
        if ((px - x) / (w / 2)) ** 2 + ((py - (yb - h * 0.45)) / (h * 0.55)) ** 2 < 1:
            L.fill(line([(px - 5, py), (px + 5, py + rng.uniform(-2, 2))], 1), escuro(b, 0.55) if rng.random() < 0.5 else claro(b, 1.3))
    L.paint(ell(x, yb - h * 0.72, w * 0.36, h * 0.26), hexa(cama), ld=(0, -1), tones=3)
    if ovos:
        for dx in (-w * 0.12, w * 0.1):
            L.paint(ell(x + dx, yb - h * 0.78, 5, 6), hexa(ovos), ld=(-0.4, -0.8), tones=3)


def cranio_javali(c, x, y, s=1.0, cor="#e8e0cc"):
    L = c.L
    b = hexa(cor)
    L.paint(ell(x, y, 14 * s, 10 * s), b, ld=(-0.4, -0.9), tones=4)
    L.paint(poly([(x + 8 * s, y - 3 * s), (x + 24 * s, y + 1 * s), (x + 24 * s, y + 7 * s), (x + 8 * s, y + 8 * s)]), claro(b, 0.95), ld=(-0.2, -1), tones=3)
    L.fill(ell(x - 3 * s, y - 1 * s, 3.2 * s), (30, 24, 24)); L.fill(ell(x + 4 * s, y - 1 * s, 2.4 * s), (30, 24, 24))
    L.paint(poly([(x + 18 * s, y + 6 * s), (x + 26 * s, y - 6 * s), (x + 22 * s, y + 7 * s)]), claro(b, 1.1), ld=(-0.2, -1), tones=3)
    for sgn in (-1,):
        L.paint(poly([(x - 8 * s, y - 6 * s), (x - 18 * s, y - 14 * s), (x - 12 * s, y - 2 * s)]), b, ld=(-0.2, -1), tones=3)


def pele(c, x, y, w=44, h=60, cor="#8a5a38", pintas="#4a2e1c", seed=0):
    """Pele pendurada (parede)."""
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    b = hexa(cor)
    m = poly([(x - w * 0.3, y), (x + w * 0.3, y), (x + w * 0.5, y + h * 0.25), (x + w * 0.35, y + h * 0.5), (x + w * 0.5, y + h * 0.85), (x + w * 0.2, y + h), (x, y + h * 0.82), (x - w * 0.2, y + h), (x - w * 0.5, y + h * 0.8), (x - w * 0.35, y + h * 0.5), (x - w * 0.5, y + h * 0.25)])
    L.paint(m, b, ld=(-0.4, -0.9), tones=4, grain=0.5, seed=int(x))
    for _ in range(9):
        L.fill(ell(x + rng.uniform(-w * 0.3, w * 0.3), y + rng.uniform(h * 0.1, h * 0.8), rng.uniform(2, 4), rng.uniform(1.5, 3)) & m, hexa(pintas))


def tenda(c, x, yb=GY, w=130, h=84, cor="#c8a068", cor2="#a07a48", aberta=True):
    L = c.L
    b = hexa(cor)
    L.paint(poly([(x - w / 2, yb), (x, yb - h), (x + w / 2, yb)]), b, ld=(-0.8, -0.5), tones=4, grain=0.3, seed=int(x))
    L.paint(poly([(x - 2, yb - h), (x + w / 2, yb), (x + w * 0.1, yb)]), escuro(hexa(cor2), 0.8), ld=(-0.6, -0.5), tones=3)
    if aberta:
        L.paint(poly([(x - w * 0.13, yb), (x + w * 0.02, yb - h * 0.55), (x + w * 0.17, yb)]), hx("#2a1c14"), ld=(0, -1), tones=3)
    L.fill(line([(x, yb - h), (x, yb - h - 12)], 2), hx("#5a3c28"))
    L.fill(poly([(x, yb - h - 12), (x + 14, yb - h - 8), (x, yb - h - 4)]), hx("#d83a3a"))


def espeto_assado(c, x, yb=GY, w=70, h=34, carne="#a85a2a"):
    """Espeto sobre duas forquilhas com pecas de carne."""
    L = c.L
    for dx in (-w / 2, w / 2):
        L.paint(rect(x + dx - 1, yb - h, x + dx + 1, yb), hx("#4a3220"), ld=(-1, 0), tones=3)
        L.fill(poly([(x + dx - 4, yb - h - 3), (x + dx, yb - h + 3), (x + dx + 4, yb - h - 3)]), hx("#4a3220"))
    L.fill(line([(x - w / 2 - 6, yb - h), (x + w / 2 + 6, yb - h)], 2), hx("#9a9aa6"))
    for k in range(4):
        L.paint(ell(x - w * 0.3 + k * w * 0.2, yb - h, 7, 6), hexa(carne) if k % 2 else claro(hexa(carne), 1.2), ld=(-0.4, -0.9), tones=3)


# =============================================================================================== magia / neve / mesa
def circulo_magico(c, cx, cy, rx=70, ry=16, cor="#b07aff", cor2="#ffd86a", luz=0.14, runas=10):
    """Circulo magico no piso (camada chao/meio): aneis, runas e estrela."""
    L = c.L
    for rr, rv, w, col in ((rx, ry, 2, cor), (rx * 0.8, ry * 0.8, 1, cor2), (rx * 0.5, ry * 0.5, 1, cor)):
        ring = ell(cx, cy, rr, rv) & ~ell(cx, cy, rr - w, rv - 1)
        L.fill(ring, hexa(col))
    pts = [(cx + math.cos(-math.pi / 2 + k * 4 * math.pi / 5) * rx * 0.8, cy + math.sin(-math.pi / 2 + k * 4 * math.pi / 5) * ry * 0.8) for k in range(6)]
    L.fill(line(pts, 1), hexa(cor2))
    for i in range(runas):
        a = i / runas * 2 * math.pi
        px, py = cx + math.cos(a) * rx * 0.9, cy + math.sin(a) * ry * 0.9
        L.fill(rect(int(px) - 1, int(py) - 1, int(px) + 1, int(py) + 1), hexa(cor2))
    L.glow(cx, cy, rx, hexa(cor), luz, ry=ry * 1.6)


def vassoura(c, x, yb=GY, h=70, cor="#6a4a2c", palha="#c8a85a", ang=0.14):
    L = c.L
    dx = h * ang
    L.paint(line([(x - dx, yb), (x + dx, yb - h)], 3), hexa(cor), ld=(-1, 0), tones=3)
    L.paint(poly([(x - dx - 8, yb + 1), (x - dx + 8, yb + 1), (x - dx + 5, yb - 18), (x - dx - 5, yb - 18)]), hexa(palha), ld=(-1, 0), tones=3, grain=0.3, seed=int(x))
    L.fill(rect(int(x - dx - 6), int(yb - 18), int(x - dx + 6), int(yb - 16)), escuro(hexa(palha), 0.6))


def iglu(c, x, yb=GY, r=60, cor="#e8f0fa", sombra="#9ab4d8", porta=True, luz=None):
    L = c.L
    m = ell(x, yb, r, r * 0.78) & (pix.YY <= yb)
    L.paint(m, hexa(cor), ld=(-0.6, -0.8), tones=5, spread=1.2)
    for k in range(1, 5):
        L.fill(ell(x, yb, r, r * 0.78) & ~ell(x, yb, r - 1, r * 0.78 - 1) & (pix.YY < yb - k * r * 0.18) & (pix.YY >= yb - k * r * 0.18 - 1), hexa(sombra))
    for k in range(1, 5):
        yy = yb - k * r * 0.17
        L.shade_add(rect(int(x - r), int(yy), int(x + r), int(yy)) & m, hexa(sombra), 0.5)
    if porta:
        L.paint(ell(x + r * 0.05, yb, r * 0.26, r * 0.3) & (pix.YY <= yb), hx("#1c2a44") if not luz else hexa(luz), ld=(0, -1), tones=3)
        if luz:
            L.glow(x + r * 0.05, yb - 6, r * 0.8, hexa(luz), 0.35)


def trenó(c, x, yb=GY, w=70, cor="#a8502a", patins="#6a6a74"):
    L = c.L
    L.paint(poly([(x - w / 2, yb - 18), (x + w / 2, yb - 18), (x + w / 2 - 4, yb - 8), (x - w / 2 + 4, yb - 8)]), hexa(cor), ld=(0, -1), tones=3)
    L.paint(line([(x - w / 2 - 6, yb - 24), (x - w / 2 - 6, yb - 4), (x + w / 2 + 8, yb - 4), (x + w / 2 + 12, yb - 8)], 3), hexa(patins), ld=(0, -1), tones=3)
    for dx in (-w / 3, w / 3):
        L.fill(line([(x + dx, yb - 8), (x + dx, yb - 4)], 2), hexa(patins))


def cabana(c, x, yb, w=150, h=100, parede="#7a5230", telhado="#e8f0fa", jan="#ffcf70", porta="#4a2e1c", fumaca=True):
    """Cabana de toras com telhado nevado e janela acesa."""
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(parede), ld=(-0.4, -0.8), tones=4, grain=0.3, seed=int(x))
    for k in range(1, int(h // 10)):
        L.shade_add(rect(int(x - w / 2), int(yb - k * 10), int(x + w / 2), int(yb - k * 10)), (0, 0, 0), 0.28)
    rf = poly([(x - w / 2 - 12, yb - h + 4), (x, yb - h - 44), (x + w / 2 + 12, yb - h + 4)])
    L.paint(rf, hexa(telhado), ld=(-0.4, -1), tones=4, grain=0.2, seed=int(x))
    L.fill(rect(int(x - w / 2 - 12), int(yb - h + 2), int(x + w / 2 + 12), int(yb - h + 6)), escuro(hexa(telhado), 0.75))
    L.paint(rect(x + w * 0.18, yb - h - 34, x + w * 0.3, yb - h - 8), hx("#6a5a56"), ld=(-1, 0), tones=3)
    L.paint(rect(x + w * 0.16, yb - h - 38, x + w * 0.32, yb - h - 33), hexa(telhado), ld=(0, -1), tones=3)
    L.paint(rrect(x - w * 0.34, yb - 46, x - w * 0.12, yb, 2), hexa(porta), ld=(-0.4, -0.9), tones=3)
    jc = hexa(jan)
    L.paint(rect(x + w * 0.1, yb - 64, x + w * 0.36, yb - 34), escuro(hexa(parede), 0.6), ld=(0, -1), tones=3)
    L.fill(rect(int(x + w * 0.12), int(yb - 62), int(x + w * 0.34), int(yb - 36)), jc)
    L.fill(rect(int(x + w * 0.23), int(yb - 62), int(x + w * 0.23), int(yb - 36)), escuro(hexa(parede), 0.6))
    L.glow(x + w * 0.23, yb - 49, 50, jc, 0.5)
    c.ilumina(x + w * 0.23, yb - 49, 60, jan, 0.45, "PULSO", prof=40, tremor=0.3)


def bule_cha(c, x, y, r=8, cor="#a8d0e8", vapor=False):
    L = c.L
    b = hexa(cor)
    L.paint(ell(x, y, r, r * 0.85), b, ld=(-0.5, -0.8), tones=4)
    L.paint(ell(x, y - r * 0.8, r * 0.5, r * 0.25), claro(b, 1.2), ld=(0, -1), tones=3)
    L.fill(ell(x, y - r * 1.1, 2), claro(b, 1.3))
    L.fill(poly([(x + r * 0.8, y - 2), (x + r * 1.6, y - r), (x + r * 1.4, y - r * 0.2), (x + r * 0.8, y + 3)]), b)
    L.fill(line([(x - r * 0.8, y - r * 0.5), (x - r * 1.5, y), (x - r * 0.8, y + r * 0.5)], 1), b)


def xicara(c, x, y, r=5, cor="#f0e8d8", liquido="#6a3a22"):
    L = c.L
    L.paint(poly([(x - r, y - r * 0.8), (x + r, y - r * 0.8), (x + r * 0.7, y + r * 0.4), (x - r * 0.7, y + r * 0.4)]), hexa(cor), ld=(-0.6, -0.4), tones=3)
    L.fill(ell(x, y - r * 0.8, r * 0.85, r * 0.25), hexa(liquido))
    L.fill(line([(x + r, y - r * 0.5), (x + r * 1.5, y - r * 0.2), (x + r, y)], 1), hexa(cor))


# =============================================================================================== frente (primeiro plano)
def frente_bordas(c, tipo="folhas", seed=3, cor="#10181c", cor2="#1c2a30", n_glow=18, glow="#ffffff"):
    """Moldura de primeiro plano esparsa (largura 1280). tipo: folhas | pedras | canos | cortina | galhos | moveis | cristais | neve."""
    L = c.L
    rng = np.random.default_rng(seed)
    a = hexa(cor); b = hexa(cor2)
    if tipo == "folhas":
        for sgn, x0 in ((1, 0), (-1, 1280)):
            for _ in range(9):
                px = x0 + sgn * rng.uniform(0, 110); py = rng.uniform(-10, 330)
                ang = rng.uniform(0, 3.14)
                L.paint(ell(px, py, rng.uniform(16, 34), rng.uniform(6, 12)), a if rng.random() < 0.6 else b, ld=(-0.3, -1), tones=3)
        for _ in range(7):
            px = rng.uniform(60, 1220); py = rng.uniform(-8, 24)
            L.paint(ell(px, py, rng.uniform(24, 50), rng.uniform(10, 22)), a, ld=(0, 1), tones=3)
    elif tipo == "pedras":
        for sgn, x0 in ((1, -10), (-1, 1290)):
            pts = [(x0, 300), (x0 + sgn * 40, 330), (x0 + sgn * 90, 380), (x0 + sgn * 130, 448), (x0, 448)]
            L.paint(poly(pts), a, ld=(0.5 * sgn, -1), tones=3, grain=0.3, seed=3)
        for x in (330, 760, 1010):
            L.paint(ell(x, 450, rng.uniform(40, 70), rng.uniform(14, 24)), b, ld=(0, -1), tones=3)
    elif tipo == "canos":
        for x in (30, 1250):
            L.paint(rect(x - 16, -4, x + 16, 448), a, ld=(-1, 0), tones=3)
            for yy in range(40, 448, 90):
                L.paint(rect(x - 20, yy, x + 20, yy + 10), b, ld=(0, -1), tones=3)
        L.paint(rect(0, -4, 1280, 12), a, ld=(0, 1), tones=3)
        for _ in range(2):
            x0 = rng.uniform(200, 1000)
            pts = [(x0, 10)] + [(x0 + dx, 10 + 40 * abs(math.sin(dx / 60))) for dx in range(10, 160, 20)]
            L.fill(line(pts, 2), b)
    elif tipo == "cortina":
        for sgn, x0 in ((1, 0), (-1, 1280)):
            for k in range(6):
                px = x0 + sgn * k * 18
                L.paint(poly([(px - 9, -4), (px + 9, -4), (px + 12 * sgn, 448), (px - 6 * sgn, 448)]), a if k % 2 == 0 else b, ld=(-sgn, 0), tones=3)
        L.paint(rect(0, -4, 1280, 16), a, ld=(0, 1), tones=3)
    elif tipo == "galhos":
        for sgn, x0 in ((1, -10), (-1, 1290)):
            pts = [(x0, 20 + rng.uniform(0, 50)), (x0 + sgn * 90, 40 + rng.uniform(0, 30)), (x0 + sgn * 190, 30 + rng.uniform(0, 40)), (x0 + sgn * 300, 70 + rng.uniform(0, 20))]
            galho(c, pts, w=18, cor=cor, folhas=(cor, cor2), seed=seed + int(sgn))
        for _ in range(8):
            px = rng.uniform(0, 1280); py = rng.uniform(380, 460)
            L.paint(ell(px, py, rng.uniform(20, 46), rng.uniform(8, 16)), a, ld=(0, -1), tones=3)
    elif tipo == "moveis":
        for sgn, x0 in ((1, 0), (-1, 1280)):
            L.paint(rect(x0 + sgn * 0 - (0 if sgn > 0 else 70), 330, x0 + (70 if sgn > 0 else 0), 448), a, ld=(-sgn, -0.3), tones=3)
            L.paint(ell(x0 + sgn * 36, 316, 40, 24), b, ld=(0, -1), tones=3)
            for k in range(6):
                ang = -math.pi / 2 + (k - 2.5) * 0.4
                L.paint(poly([(x0 + sgn * 36, 320), (x0 + sgn * 36 + math.cos(ang) * 60, 320 + math.sin(ang) * 80), (x0 + sgn * 36 + math.cos(ang) * 20 + 8, 320)]), b, ld=(0, -1), tones=3)
        L.paint(rect(0, -4, 1280, 14), a, ld=(0, 1), tones=3)
    elif tipo == "cristais":
        for x in (40, 150, 1120, 1240):
            h = rng.uniform(70, 150)
            L.paint(poly([(x - 14, 448), (x - 4, 448 - h), (x + 14, 448)]), a, ld=(-0.6, -0.7), tones=3)
        for x in (90, 1190):
            L.paint(poly([(x - 20, -4), (x, rng.uniform(50, 100)), (x + 20, -4)]), b, ld=(-0.6, -0.7), tones=3)
    elif tipo == "neve":
        for sgn, x0 in ((1, -10), (-1, 1290)):
            pts = [(x0, 330), (x0 + sgn * 50, 350), (x0 + sgn * 110, 400), (x0 + sgn * 140, 448), (x0, 448)]
            L.paint(poly(pts), a, ld=(0.5 * sgn, -1), tones=3, grain=0.15, seed=4)
        for x0 in (60, 1220):
            pts = [(x0, -4), (x0 + rng.uniform(-20, 20), 70), (x0 + rng.uniform(-60, 60), 130)]
            for k in range(5):
                yy = 20 + k * 22
                L.paint(poly([(x0 - 40 + k * 4, yy + 20), (x0, yy - 10), (x0 + 40 - k * 4, yy + 20)]), b, ld=(0, -1), tones=3)
    for _ in range(n_glow):
        L.glow(rng.uniform(0, 1280), rng.uniform(30, 440), rng.uniform(3, 7), hexa(glow), rng.uniform(0.1, 0.3))


# =============================================================================================== extras (parque / festa)
def roda_gigante(c, x, yb, r=70, cor="#e8c050", cabines=("#d84a4a", "#4a8ad8", "#58c878", "#e8a030"), luzes=True):
    L = c.L
    cy = yb - r - 10
    b = hexa(cor)
    L.fill(line([(x - r * 0.5, yb), (x, cy), (x + r * 0.5, yb)], 3), escuro(b, 0.7))
    ring = ell(x, cy, r) & ~ell(x, cy, r - 3)
    L.paint(ring, b, ld=(-0.4, -0.9), tones=3)
    ring2 = ell(x, cy, r * 0.5) & ~ell(x, cy, r * 0.5 - 2)
    L.fill(ring2, escuro(b, 0.8))
    for k in range(12):
        a = k * math.pi / 6
        L.fill(line([(x, cy), (x + math.cos(a) * r, cy + math.sin(a) * r)], 1), escuro(b, 0.85))
        px, py = x + math.cos(a) * r, cy + math.sin(a) * r
        L.paint(rrect(px - 5, py, px + 5, py + 9, 2), hexa(cabines[k % len(cabines)]), ld=(-0.4, -0.9), tones=3)
        L.fill(line([(px, py - 2), (px, py)], 1), escuro(b, 0.7))
        if luzes:
            L.glow(px, py - 1, 7, hx("#fff0a0"), 0.3)
    L.paint(ell(x, cy, 6), claro(b, 1.1), ld=(-0.4, -0.9), tones=3)


def bandeira(c, x, yb=GY, h=80, w=40, cor="#e8e8f0", emblema="#d83a3a", mastro="#aab0bc"):
    L = c.L
    L.paint(rect(x - 1, yb - h, x + 1, yb), hexa(mastro), ld=(-1, 0), tones=3)
    L.fill(ell(x, yb - h - 1, 2.5), hx("#f0c040"))
    f = poly([(x + 1, yb - h + 2), (x + w, yb - h + 6), (x + w - 4, yb - h + w * 0.35), (x + w, yb - h + w * 0.6), (x + 1, yb - h + w * 0.55)])
    L.paint(f, hexa(cor), ld=(-0.2, -1), tones=3)
    L.fill(ell(x + w * 0.4, yb - h + w * 0.3, 5) & f, hexa(emblema))
    for dx in (-4, 0, 4):
        L.fill(ell(x + w * 0.4 + dx, yb - h + w * 0.3 - 7, 2) & f, hexa(emblema))
    L.paint(ell(x, yb, 8, 3), hx("#5a5a64"), ld=(0, -1), tones=3)


def estatua_osso(c, x, yb=GY, h=80, cor="#e8e0d0", base="#7a7a8a"):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - 20, yb - 14, x + 20, yb), hexa(base), ld=(-0.4, -0.9), tones=4)
    L.paint(rect(x - 14, yb - 22, x + 14, yb - 14), claro(hexa(base), 1.1), ld=(0, -1), tones=3)
    L.paint(rect(x - 6, yb - h, x + 6, yb - 22), b, ld=(-1, 0), tones=4)
    for sgn in (-1, 1):
        L.paint(ell(x + sgn * 8, yb - h - 2, 8), b, ld=(-0.4, -0.9), tones=3)
        L.paint(ell(x + sgn * 8, yb - 22 + 2, 8) & (pix.YY < yb - 14), b, ld=(-0.4, -0.9), tones=3)
    L.glow(x, yb - h / 2, 40, hx("#bfe8ff"), 0.15)


def festao(c, x0, x1, y, queda=14, n=14, cores=("#ffd86a", "#ff7a7a", "#7ad8ff", "#9aff8a"), luz=True, forca=0.3):
    """Fio de luzinhas pendurado (curva de catenaria simples)."""
    L = c.L
    xs = np.linspace(x0, x1, 40)
    ys = y + queda * (1 - ((xs - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
    L.fill(line(list(zip(xs, ys)), 1), hx("#2a2a30"))
    for k in range(n):
        t = (k + 0.5) / n
        px = x0 + (x1 - x0) * t
        py = y + queda * (1 - ((px - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2) + 3
        col = hexa(cores[k % len(cores)])
        L.fill(ell(px, py, 2.2), col)
        L.glow(px, py, 9, col, 0.4)
        if luz and k % 3 == 1:
            c.luz(px, py, 28, col, forca, "PULSO")
    if luz:
        c.fonte((x0 + x1) / 2, y + queda, hexa(cores[0]), 0.4, 240, prof=40, tremor=0.2)


def mesa_piquenique(c, x, yb=GY, w=150, h=34, toalha=("#d84a4a", "#f4ecd8"), madeira="#7a5230"):
    """Mesa de piquenique com toalha xadrez e bancos laterais. Devolve y do tampo."""
    L = c.L
    mad = hexa(madeira)
    top = yb - h
    for sgn in (-1, 1):
        bx = x + sgn * (w / 2 - 6)
        L.fill(line([(bx - sgn * 10, top + 6), (bx + sgn * 6, yb)], 3), escuro(mad, 0.8))
        L.fill(line([(bx + sgn * 10, top + 6), (bx - sgn * 6, yb)], 3), escuro(mad, 0.8))
    L.paint(rect(x - w / 2 - 14, yb - 14, x + w / 2 + 14, yb - 9), mad, ld=(0, -1), tones=3)
    tp = poly([(x - w / 2 + 6, top - 4), (x + w / 2 - 6, top - 4), (x + w / 2 + 4, top + 8), (x - w / 2 - 4, top + 8)])
    L.paint(tp, hexa(toalha[1]), ld=(-0.2, -1), tones=3)
    for k, xx in enumerate(np.arange(x - w / 2, x + w / 2, 10)):
        if k % 2 == 0:
            L.fill(poly([(xx, top - 4), (xx + 10, top - 4), (xx + 11, top + 8), (xx - 1, top + 8)]) & tp, hexa(toalha[0]))
    L.paint(poly([(x - w / 2 - 4, top + 8), (x + w / 2 + 4, top + 8), (x + w / 2 - 2, top + 18), (x - w / 2 + 2, top + 18)]), escuro(hexa(toalha[1]), 0.8), ld=(0, -1), tones=3)
    for k, xx in enumerate(np.arange(x - w / 2 - 2, x + w / 2 + 2, 10)):
        if k % 2 == 0:
            L.fill(rect(int(xx), top + 8, int(xx) + 6, top + 17), escuro(hexa(toalha[0]), 0.85))
    return top - 2


# =============================================================================================== bairro / comercio
def caixote_frutas(c, x, yb=GY, w=44, h=26, fruta="#e8a030", madeira="#b88a4a", folha=None, seed=0):
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    f = hexa(fruta)
    L.paint(rect(x - w / 2, yb - h * 0.7, x + w / 2, yb), hexa(madeira), ld=(-0.4, -0.9), tones=3, grain=0.3, seed=int(x))
    for k in (0.33, 0.66):
        L.fill(rect(int(x - w / 2), int(yb - h * 0.7 * k) - 1, int(x + w / 2), int(yb - h * 0.7 * k)), escuro(hexa(madeira), 0.6))
    for xx in np.arange(x - w / 2 + 4, x + w / 2 - 2, 8):
        L.paint(ell(xx, yb - h * 0.72 - rng.uniform(0, 5), 5.2), f if rng.random() < 0.8 else claro(f, 1.2), ld=(-0.4, -0.9), tones=3)
        if folha:
            L.fill(ell(xx + 1, yb - h * 0.72 - 6, 2, 1.4), hexa(folha))


def caixa_registradora(c, x, yb, w=34, cor="#d8c8a0", tela="#7affc0"):
    L = c.L
    b = hexa(cor)
    L.paint(rrect(x - w / 2, yb - 18, x + w / 2, yb, 2), b, ld=(-0.5, -0.8), tones=3)
    L.paint(poly([(x - w / 2 + 3, yb - 18), (x + w / 2 - 3, yb - 18), (x + w / 2 - 6, yb - 30), (x - w / 2 + 6, yb - 30)]), escuro(b, 0.85), ld=(0, -1), tones=3)
    L.fill(rect(int(x - w / 2 + 8), int(yb - 28), int(x + w / 2 - 8), int(yb - 22)), hexa(tela))
    for k in range(4):
        L.fill(rect(int(x - w / 2 + 5 + k * 6), int(yb - 14), int(x - w / 2 + 8 + k * 6), int(yb - 11)), escuro(b, 0.5))
    L.glow(x, yb - 25, 14, hexa(tela), 0.25)


def balanca_loja(c, x, yb, w=30, cor="#c8c8d0"):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - 3, yb - 14, x + 3, yb), escuro(b, 0.8), ld=(-1, 0), tones=3)
    L.paint(ell(x, yb - 15, 5, 3), b, ld=(0, -1), tones=3)
    L.paint(ell(x, yb - 24, w / 2, 3), claro(b, 1.15), ld=(0, -1), tones=3)
    L.fill(line([(x - w / 2, yb - 24), (x - 4, yb - 16)], 1), b); L.fill(line([(x + w / 2, yb - 24), (x + 4, yb - 16)], 1), b)


def bicicleta(c, x, yb=GY, w=70, cor="#3a8ad8", cesta=True):
    L = c.L
    b = hexa(cor)
    r = w * 0.27
    for dx in (-w * 0.32, w * 0.32):
        ring = ell(x + dx, yb - r, r) & ~ell(x + dx, yb - r, r - 2)
        L.fill(ring, hx("#2a2a32"))
        for k in range(6):
            a = k * math.pi / 3
            L.fill(line([(x + dx, yb - r), (x + dx + math.cos(a) * r, yb - r + math.sin(a) * r)], 1), hx("#9a9aa6"))
    pts = [(x - w * 0.32, yb - r), (x - w * 0.05, yb - r * 1.9), (x + w * 0.32, yb - r)]
    L.fill(line(pts, 2), b)
    L.fill(line([(x - w * 0.05, yb - r * 1.9), (x + w * 0.2, yb - r * 2.0), (x + w * 0.32, yb - r)], 2), b)
    L.fill(line([(x - w * 0.05, yb - r * 1.9), (x - w * 0.12, yb - r * 2.3)], 2), hx("#2a2a32"))
    L.fill(rect(int(x - w * 0.2), int(yb - r * 2.4), int(x - w * 0.05), int(yb - r * 2.3)), hx("#2a2a32"))
    L.fill(line([(x + w * 0.2, yb - r * 2.0), (x + w * 0.27, yb - r * 2.5)], 2), hx("#2a2a32"))
    if cesta:
        L.paint(rect(x + w * 0.3, yb - r * 2.7, x + w * 0.52, yb - r * 2.1), hexa("#b88a4a"), ld=(-0.4, -0.9), tones=3)


def coreto(c, x, yb, w=150, h=120, cor="#f4ecd8", telhado="#4a8a8a", piso="#c8b898"):
    """Coreto de praca (gazebo octogonal)."""
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - w / 2, yb - 22, x + w / 2, yb), hexa(piso), ld=(0, -1), tones=3)
    for k in range(5):
        L.fill(rect(int(x - w / 2 + k * w / 4), int(yb - 22), int(x - w / 2 + k * w / 4) + 1, int(yb)), escuro(hexa(piso), 0.6))
    L.paint(rect(x - w / 2 - 4, yb - 26, x + w / 2 + 4, yb - 20), claro(hexa(piso), 1.1), ld=(0, -1), tones=3)
    for dx in (-w * 0.46, -w * 0.16, w * 0.16, w * 0.46):
        L.paint(rect(x + dx - 3, yb - h + 14, x + dx + 3, yb - 26), b, ld=(-1, 0), tones=3)
    L.paint(rect(x - w * 0.48, yb - 52, x + w * 0.48, yb - 46), b, ld=(0, -1), tones=3)
    for xx in np.arange(x - w * 0.46, x + w * 0.48, 8):
        L.fill(rect(int(xx), int(yb - 46), int(xx) + 2, int(yb - 27)), escuro(b, 0.85))
    rf = poly([(x - w / 2 - 14, yb - h + 18), (x, yb - h - 18), (x + w / 2 + 14, yb - h + 18)])
    L.paint(rf, hexa(telhado), ld=(-0.3, -1), tones=4, grain=0.3, seed=int(x))
    L.fill(rect(int(x - w / 2 - 14), int(yb - h + 16), int(x + w / 2 + 14), int(yb - h + 20)), escuro(hexa(telhado), 0.7))
    L.fill(line([(x, yb - h - 18), (x, yb - h - 32)], 2), b)
    L.fill(ell(x, yb - h - 33, 3), hx("#f0c040"))
    for dx in (-w * 0.3, 0, w * 0.3):
        lanterna_pedra_ = None
        L.fill(ell(x + dx, yb - h + 26, 2.5), hx("#ffe8a0")); L.glow(x + dx, yb - h + 26, 10, hx("#ffe8a0"), 0.4)


def rede_descanso(c, x0, x1, y, queda=26, cor="#e8503a", cor2="#f4ecd8", poste_cor="#7a5230", yb=GY + 4):
    """Rede de descanso presa em dois postes."""
    L = c.L
    for xx in (x0, x1):
        L.paint(rect(xx - 3, y - 6, xx + 3, yb), hexa(poste_cor), ld=(-1, 0), tones=3)
    xs = np.linspace(x0, x1, 30)
    ys = y + queda * (1 - ((xs - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2) * 1.0
    body = poly(list(zip(xs, ys)) + [(x1, y + 2), (x0, y + 2)][::-1] + [])
    top = list(zip(xs, ys))
    bot = [(px, py + 8 + 8 * (1 - abs((px - (x0 + x1) / 2) / ((x1 - x0) / 2)))) for px, py in top]
    m = poly(top + bot[::-1])
    L.paint(m, hexa(cor), ld=(0, -1), tones=3)
    for k in range(0, len(xs), 4):
        L.fill(line([top[k], bot[k]], 1), hexa(cor2))
    L.fill(line(top, 1), claro(hexa(cor), 1.3))
    for xx in (x0, x1):
        L.fill(line([(xx, y - 2), (xx + (6 if xx == x0 else -6), y + 4)], 1), hexa(cor2))


def varal(c, x0, x1, y, queda=10, seed=0, cores=("#e84a4a", "#f0d040", "#4a9ae8", "#58c878", "#f4ecd8")):
    L = c.L
    rng = np.random.default_rng(seed or int(x0))
    xs = np.linspace(x0, x1, 40)
    ys = y + queda * (1 - ((xs - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
    L.fill(line(list(zip(xs, ys)), 1), hx("#8a8a96"))
    px = x0 + 14
    while px < x1 - 18:
        w = rng.uniform(12, 20); h = rng.uniform(16, 28)
        py = y + queda * (1 - ((px - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
        col = hexa(cores[int(rng.integers(0, len(cores)))])
        L.paint(poly([(px, py), (px + w, py), (px + w - 2, py + h), (px + 2, py + h)]), col, ld=(-0.3, -1), tones=3)
        L.fill(rect(int(px + 2), int(py - 1), int(px + 4), int(py + 2)), hx("#8a5a2a")); L.fill(rect(int(px + w - 4), int(py - 1), int(px + w - 2), int(py + 2)), hx("#8a5a2a"))
        px += w + rng.uniform(8, 18)


def mesa_redonda(c, x, yb=GY, r=26, h=34, tampo="#f4ecd8", pe="#3a3a44"):
    """Mesinha de cafe redonda. Devolve y do tampo."""
    L = c.L
    L.paint(rect(x - 2, yb - h, x + 2, yb), hexa(pe), ld=(-1, 0), tones=3)
    L.paint(ell(x, yb, r * 0.4, 3), hexa(pe), ld=(0, -1), tones=3)
    L.paint(ell(x, yb - h, r, r * 0.3), hexa(tampo), ld=(-0.2, -1), tones=4)
    L.paint(ell(x, yb - h + 3, r, r * 0.3) & (pix.YY > yb - h + 2), escuro(hexa(tampo), 0.7), ld=(0, -1), tones=3)
    return yb - h


def balcao_vitrine(c, x, yb=GY, w=150, h=62, corpo="#c85a3a", vidro="#bfe8ff", itens="#d8a050", luz="#ffe8b0"):
    """Balcao de padaria com vitrine de vidro e paes."""
    L = c.L
    b = hexa(corpo)
    L.paint(rect(x - w / 2, yb - h * 0.45, x + w / 2, yb), b, ld=(-0.4, -0.9), tones=4)
    L.paint(rect(x - w / 2 - 3, yb - h * 0.45 - 4, x + w / 2 + 3, yb - h * 0.45 + 2), claro(b, 1.25), ld=(0, -1), tones=3)
    vh = h * 0.55
    L.fill(rect(int(x - w / 2), int(yb - h), int(x + w / 2), int(yb - h * 0.45)), hexa(vidro), 70)
    L.fill(rect(int(x - w / 2), int(yb - h), int(x + w / 2), int(yb - h) + 1), hx("#d8e8f0"))
    L.fill(rect(int(x - w / 2), int(yb - h), int(x - w / 2) + 1, int(yb - h * 0.45)), hx("#d8e8f0"))
    L.fill(rect(int(x + w / 2) - 1, int(yb - h), int(x + w / 2), int(yb - h * 0.45)), hx("#d8e8f0"))
    rng = np.random.default_rng(int(x))
    for k, xx in enumerate(np.arange(x - w / 2 + 8, x + w / 2 - 6, 14)):
        col = hexa(itens) if k % 3 else claro(hexa(itens), 1.25)
        L.paint(ell(xx, yb - h * 0.45 - 6, 6, 4), col, ld=(-0.4, -0.9), tones=3)
        L.paint(ell(xx + 3, yb - h * 0.45 - 14 - rng.uniform(0, 4), 5, 3.5), escuro(col, 0.9), ld=(-0.4, -0.9), tones=3)
    L.glow(x, yb - h * 0.7, w * 0.5, hexa(luz), 0.3, ry=h * 0.5)
    c.ilumina(x, yb - h * 0.7, w * 0.7, luz, 0.35, "PULSO", prof=40, tremor=0.15)


def quadro_negro(c, x, y, w=40, h=54, moldura="#8a5a2a", giz="#f4ecd8", pe=True, seed=0):
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    if pe:
        L.fill(line([(x - w * 0.4, y + h / 2), (x - w * 0.55, y + h / 2 + 18)], 2), hexa(moldura)); L.fill(line([(x + w * 0.4, y + h / 2), (x + w * 0.55, y + h / 2 + 18)], 2), hexa(moldura))
    L.paint(rect(x - w / 2 - 3, y - h / 2 - 3, x + w / 2 + 3, y + h / 2 + 3), hexa(moldura), ld=(-0.4, -0.9), tones=3)
    L.paint(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), hx("#26322c"), ld=(0, -1), tones=3)
    for k in range(int(h // 9)):
        ww = rng.uniform(w * 0.4, w * 0.8)
        L.fill(rect(int(x - w / 2 + 4), int(y - h / 2 + 6 + k * 8), int(x - w / 2 + 4 + ww), int(y - h / 2 + 6 + k * 8)), hexa(giz))
    L.fill(ell(x + w * 0.25, y + h * 0.3, 4), hexa(giz))


def vitrine_loja(c, x0, y0, x1, y1, moldura="#3a2a22", vidro="#bfe8ff", luz="#ffe8b0", alfa=70):
    """Vitrine/janelao de loja (rect com moldura e reflexo)."""
    L = c.L
    L.paint(rect(x0 - 4, y0 - 4, x1 + 4, y1 + 4), hexa(moldura), ld=(-0.4, -0.9), tones=3)
    L.paint_v(rect(x0, y0, x1, y1), claro(hexa(luz), 0.9), escuro(hexa(luz), 0.55), dither=False)
    L.fill(poly([(x0 + 6, y0), (x0 + 26, y0), (x0 + 10, y1), (x0 - 8, y1)]) & rect(x0, y0, x1, y1), hexa(vidro), 60)
    L.glow((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.7, hexa(luz), 0.3, ry=(y1 - y0) * 0.9)


def pipa(c, x, y, r=12, cor="#e84a4a", cor2="#f0d040", cauda=34):
    L = c.L
    L.paint(poly([(x, y - r * 1.2), (x + r, y), (x, y + r * 1.2), (x - r, y)]), hexa(cor), ld=(-0.3, -1), tones=3)
    L.fill(poly([(x, y - r * 1.2), (x + r, y), (x, y)]), hexa(cor2))
    L.fill(poly([(x, y + r * 1.2), (x - r, y), (x, y)]), hexa(cor2))
    L.fill(line([(x, y + r * 1.2), (x + 4, y + r * 1.2 + cauda * 0.4), (x - 3, y + r * 1.2 + cauda * 0.7), (x + 2, y + r * 1.2 + cauda)], 1), hx("#f4ecd8"))
    for k in range(3):
        L.fill(ell(x + (2 if k % 2 else -2), y + r * 1.4 + k * cauda * 0.3, 2), hexa(cor2))


def casinha_cao(c, x, yb=GY, w=86, h=78, parede="#d8503a", telhado="#6a4a30", boca="#2a1a18", osso_=True):
    L = c.L
    L.paint(rect(x - w / 2, yb - h * 0.68, x + w / 2, yb), hexa(parede), ld=(-0.5, -0.8), tones=4, grain=0.3, seed=int(x))
    for xx in np.arange(x - w / 2 + 8, x + w / 2, 10):
        L.shade_add(rect(int(xx), int(yb - h * 0.68), int(xx), int(yb)), (0, 0, 0), 0.2)
    L.paint(poly([(x - w / 2 - 8, yb - h * 0.62), (x, yb - h), (x + w / 2 + 8, yb - h * 0.62)]), hexa(telhado), ld=(-0.4, -1), tones=4, grain=0.3, seed=int(x))
    L.paint(ell(x, yb - 1, w * 0.2, w * 0.32) & (pix.YY < yb), hexa(boca), ld=(0, -1), tones=3)
    L.paint(rect(x - w * 0.2, yb - 2, x + w * 0.2, yb), escuro(hexa(parede), 0.5), ld=(0, -1), tones=3)
    if osso_:
        osso(c, x, yb - h * 0.8 + 6, 16, "#f4ecd8", 0.0)


def cadeira_balanco(c, x, yb=GY, cor="#8a5a2a", almofada="#e8503a"):
    L = c.L
    b = hexa(cor)
    L.paint(poly([(x - 18, yb - 4), (x + 18, yb - 4), (x + 22, yb), (x - 22, yb)]), escuro(b, 0.8), ld=(0, -1), tones=3)
    L.paint(rect(x - 14, yb - 20, x + 14, yb - 14), b, ld=(0, -1), tones=3)
    L.paint(rect(x - 14, yb - 54, x - 9, yb - 14), b, ld=(-1, 0), tones=3)
    L.paint(rect(x - 14, yb - 54, x + 4, yb - 48), claro(b, 1.15), ld=(0, -1), tones=3)
    L.paint(rect(x - 11, yb - 30, x + 12, yb - 20), hexa(almofada), ld=(0, -1), tones=3)
    L.fill(line([(x + 12, yb - 20), (x + 16, yb - 4)], 2), escuro(b, 0.8))
    L.fill(line([(x + 6, yb - 36), (x + 14, yb - 22)], 2), b)


# =============================================================================================== delegacia / treino / lanchonete
def viatura(c, x, yb=GY, w=150, cor="#1c2a4a", faixa="#f4ecd8", sirene=True):
    """Viatura (vista lateral): carro azul-escuro com faixa e giroflex."""
    L = c.L
    b = hexa(cor)
    L.paint(rrect(x - w / 2, yb - 36, x + w / 2, yb - 12, 6), b, ld=(-0.3, -0.9), tones=4)
    L.paint(poly([(x - w * 0.27, yb - 36), (x - w * 0.17, yb - 58), (x + w * 0.2, yb - 58), (x + w * 0.31, yb - 36)]), claro(b, 1.05), ld=(-0.3, -0.9), tones=4)
    L.paint(poly([(x - w * 0.24, yb - 37), (x - w * 0.16, yb - 55), (x - 2, yb - 55), (x - 2, yb - 37)]), hx("#8ac0e0"), ld=(-0.5, -0.8), tones=3)
    L.paint(poly([(x + 2, yb - 37), (x + 2, yb - 55), (x + w * 0.18, yb - 55), (x + w * 0.28, yb - 37)]), hx("#8ac0e0"), ld=(-0.5, -0.8), tones=3)
    L.fill(rect(int(x - w / 2), int(yb - 26), int(x + w / 2), int(yb - 21)), hexa(faixa))
    L.fill(rect(int(x - w * 0.12), int(yb - 33), int(x + w * 0.12), int(yb - 28)), hx("#e8c040"))
    for dx in (-w * 0.3, w * 0.3):
        L.paint(ell(x + dx, yb - 10, 12), hx("#1a1a22"), ld=(-0.4, -0.8), tones=3)
        L.fill(ell(x + dx, yb - 10, 5), hx("#9a9aa6"))
    L.fill(rect(int(x + w / 2 - 6), int(yb - 30), int(x + w / 2 + 1), int(yb - 25)), hx("#ffe8a0"))
    L.glow(x + w / 2 + 2, yb - 28, 14, hx("#ffe8a0"), 0.4)
    if sirene:
        L.fill(rect(int(x - 14), int(yb - 63), int(x - 2), int(yb - 58)), hx("#e83a3a"))
        L.fill(rect(int(x + 2), int(yb - 63), int(x + 14), int(yb - 58)), hx("#3a6ae8"))
        c.luz(x - 8, yb - 62, 40, hx("#ff3a3a"), 0.35, "PULSO")
        c.luz(x + 8, yb - 62, 40, hx("#3a6aff"), 0.35, "PULSO")
        c.fonte(x, yb - 62, hx("#ff5a5a"), 0.4, 240, prof=40, tremor=0.8)


def barra_salto(c, x, yb=GY, w=90, h=46, cores=("#d83a3a", "#f4ecd8")):
    L = c.L
    for sx in (x - w / 2, x + w / 2):
        L.paint(rect(sx - 3, yb - h - 8, sx + 3, yb), hx("#e8e0d0"), ld=(-1, 0), tones=3)
        L.paint(rect(sx - 6, yb - 3, sx + 6, yb), hx("#9a9aa6"), ld=(0, -1), tones=3)
    for k in range(6):
        xx = x - w / 2 + k * w / 6
        L.fill(rect(int(xx), int(yb - h - 1), int(xx + w / 6), int(yb - h + 3)), hexa(cores[k % 2]))
    L.fill(rect(int(x - w / 2), int(yb - h * 0.55), int(x + w / 2), int(yb - h * 0.55) + 3), hexa(cores[0]))


def tunel_treino(c, x, yb=GY, w=120, h=56, cor="#e8a030", cor2="#5a4a30"):
    L = c.L
    m = ell(x, yb, w / 2, h) & (pix.YY <= yb)
    L.paint(m, hexa(cor), ld=(-0.5, -0.9), tones=4, grain=0.2, seed=int(x))
    for k in range(1, 5):
        L.shade_add(ell(x, yb, w / 2 * (1 - k * 0.04), h) & m & (pix.XX > x - w / 2 + k * w / 5 - 1) & (pix.XX < x - w / 2 + k * w / 5 + 1), (0, 0, 0), 0.3)
    L.paint(ell(x + w * 0.22, yb, w * 0.2, h * 0.7) & (pix.YY <= yb), hexa(cor2) if False else hx("#1c1410"), ld=(0, -1), tones=3)


def rampa_a(c, x, yb=GY, w=130, h=84, cor="#4a8ad8", ripa="#f4ecd8"):
    L = c.L
    L.paint(poly([(x - w / 2, yb), (x, yb - h), (x + w / 2, yb), (x + w / 2 - 8, yb), (x, yb - h + 14), (x - w / 2 + 8, yb)]), hexa(cor), ld=(-0.2, -1), tones=3)
    L.paint(poly([(x - w / 2, yb), (x, yb - h), (x + w / 2, yb)]) & ~poly([(x - w / 2 + 12, yb), (x, yb - h + 18), (x + w / 2 - 12, yb)]), hexa(cor), ld=(-0.4, -0.9), tones=4)
    for k in range(1, 6):
        t = k / 6
        yy = yb - h * t * 0.95
        hw = (w / 2) * (1 - t * 0.95)
        L.fill(line([(x - hw, yy), (x - hw + 8, yy)], 2), hexa(ripa)); L.fill(line([(x + hw - 8, yy), (x + hw, yy)], 2), hexa(ripa))
    L.fill(rect(int(x - 3), int(yb - h - 3), int(x + 3), int(yb - h + 2)), hx("#d8d8e0"))


def cone(c, x, yb=GY, h=22, cor="#f07a2a"):
    L = c.L
    L.paint(poly([(x - h * 0.33, yb), (x, yb - h), (x + h * 0.33, yb)]), hexa(cor), ld=(-0.5, -0.8), tones=3)
    L.fill(rect(int(x - h * 0.2), int(yb - h * 0.55), int(x + h * 0.2), int(yb - h * 0.4)), hx("#f4ecd8"))
    L.paint(rect(x - h * 0.45, yb - 3, x + h * 0.45, yb), escuro(hexa(cor), 0.8), ld=(0, -1), tones=3)


def beliche(c, x, yb=GY, w=140, h=120, estrutura="#6a5a48", colcha="#3a5a8a", colcha2="#8a3a3a"):
    L = c.L
    e = hexa(estrutura)
    for sx in (x - w / 2, x + w / 2 - 6):
        L.paint(rect(sx, yb - h, sx + 6, yb), e, ld=(-1, 0), tones=3)
    for yy, col in ((yb - 22, colcha), (yb - h * 0.62, colcha2)):
        L.paint(rect(x - w / 2, yy, x + w / 2, yy + 8), escuro(e, 0.85), ld=(0, -1), tones=3)
        L.paint(rrect(x - w / 2 + 6, yy - 12, x + w / 2 - 6, yy, 3), hexa(col), ld=(0, -1), tones=3, grain=0.25, seed=int(yy))
        L.paint(rrect(x - w / 2 + 8, yy - 18, x - w / 2 + 34, yy - 6, 4), hx("#f0e8d8"), ld=(0, -1), tones=4)
    L.fill(line([(x + w / 2 - 3, yb - h * 0.62), (x + w / 2 - 3, yb - 22)], 2), e)
    for k in range(5):
        L.fill(rect(int(x + w / 2 - 6), int(yb - h * 0.62 + 8 + k * 7), int(x + w / 2), int(yb - h * 0.62 + 9 + k * 7)), claro(e, 1.2))
    L.paint(rect(x - w / 2 - 2, yb - h - 3, x + w / 2 + 2, yb - h + 2), claro(e, 1.1), ld=(0, -1), tones=3)


def armario_locker(c, x, yb=GY, w=34, h=92, cor="#6a7a8a", n=2):
    L = c.L
    b = hexa(cor)
    pw = w / n
    for k in range(n):
        px = x - w / 2 + k * pw
        L.paint(rect(px, yb - h, px + pw - 1, yb), b if k % 2 == 0 else claro(b, 1.08), ld=(-0.5, -0.8), tones=4)
        for j in range(3):
            L.fill(rect(int(px + 5), int(yb - h + 8 + j * 3), int(px + pw - 6), int(yb - h + 8 + j * 3)), escuro(b, 0.5))
        L.fill(rect(int(px + pw - 8), int(yb - h * 0.5), int(px + pw - 5), int(yb - h * 0.5) + 6), hx("#d8d8e0"))
        L.fill(rect(int(px + 6), int(yb - h * 0.75), int(px + pw - 6), int(yb - h * 0.75) + 8), hx("#f4ecd8"))
    L.paint(rect(x - w / 2 - 1, yb - h - 3, x + w / 2 + 1, yb - h), claro(b, 1.2), ld=(0, -1), tones=3)


def banqueta(c, x, yb=GY, h=32, cor="#d83a3a", pe="#aab0bc"):
    L = c.L
    L.fill(rect(int(x - 1), int(yb - h + 6), int(x + 1), int(yb - 3)), hexa(pe))
    L.paint(ell(x, yb - 2, 9, 3), hexa(pe), ld=(0, -1), tones=3)
    L.paint(ell(x, yb - h + 4, 11, 5), hexa(cor), ld=(-0.3, -1), tones=3)
    L.paint(rect(x - 11, yb - h + 4, x + 11, yb - h + 9), escuro(hexa(cor), 0.8), ld=(0, -1), tones=3)


def neon(c, x, y, w=120, h=40, cor="#ff4a9a", moldura="#1a1420", forma="rosquinha", forca=0.55):
    """Placa neon luminosa (forma: rosquinha | barra | seta | estrela)."""
    L = c.L
    col = hexa(cor)
    L.paint(rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 5), hexa(moldura), ld=(-0.3, -0.9), tones=3)
    if forma == "rosquinha":
        r = h * 0.36
        for dx, rr in ((-w * 0.22, r),):
            ring = ell(x + dx, y, rr) & ~ell(x + dx, y, rr - 3)
            L.fill(ring, col); L.fill(ell(x + dx, y, rr * 0.35), hexa(moldura))
        for k in range(5):
            L.fill(line([(x - w * 0.02 + k * w * 0.1, y - h * 0.18), (x + w * 0.02 + k * w * 0.1, y + h * 0.18)], 2), col)
    elif forma == "estrela":
        pts = []
        for k in range(10):
            a = -math.pi / 2 + k * math.pi / 5; rr = h * 0.4 if k % 2 == 0 else h * 0.18
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
        L.fill(line(pts + [pts[0]], 2), col)
    else:
        L.fill(line([(x - w * 0.4, y), (x + w * 0.4, y)], 3), col)
        L.fill(line([(x - w * 0.4, y - h * 0.25), (x + w * 0.1, y - h * 0.25)], 2), col)
        L.fill(line([(x - w * 0.4, y + h * 0.25), (x + w * 0.1, y + h * 0.25)], 2), col)
    L.glow(x, y, w * 0.8, col, 0.5, ry=h * 1.1)
    c.ilumina(x, y, w * 1.3, cor, forca, "PULSO", prof=50, tremor=0.5)


def rosquinha(c, x, y, r=6, massa="#d8a050", cobertura="#ff7ab0"):
    L = c.L
    L.paint(ell(x, y, r, r * 0.75), hexa(massa), ld=(-0.4, -0.9), tones=3)
    L.paint(ell(x, y - 1, r * 0.9, r * 0.6), hexa(cobertura), ld=(-0.4, -0.9), tones=3)
    L.fill(ell(x, y - 1, r * 0.28, r * 0.2), escuro(hexa(massa), 0.4))
    for dx, dy in ((-0.4, -0.3), (0.3, -0.5), (0.5, 0.1), (-0.1, 0.35)):
        L.fill(rect(int(x + dx * r), int(y + dy * r), int(x + dx * r) + 1, int(y + dy * r)), hx("#fff0a0"))


def piso_xadrez(c, c1="#e8e0d0", c2="#2a2a34", y0=None, nrows=7, tile=70, haze=None):
    """Piso xadrez em perspectiva simples (camada chao)."""
    L = c.L
    y0 = YH_ if y0 is None else y0
    ys = [y0 + (pix.H - y0) * (k / nrows) ** 1.5 for k in range(nrows + 1)]
    for k in range(nrows):
        ya, yb_ = int(round(ys[k])), int(round(ys[k + 1]))
        tw = tile * (0.55 + 0.95 * (k + 0.5) / nrows)
        for i, xx in enumerate(np.arange(-tw, pix.W + tw, tw)):
            col = hexa(c1) if (i + k) % 2 == 0 else hexa(c2)
            L.paint(rect(xx, ya, xx + tw, yb_ - 1), col, ld=(0, -1), tones=3)
    if haze:
        d = np.clip(1 - (pix.YY - y0) / 60.0, 0, 1) ** 1.4
        kk = (d * 0.5)[..., None]
        m = (pix.YY >= y0)
        L.rgb = np.where(m[..., None], L.rgb * (1 - kk) + np.array(hexa(haze), np.float32) * kk, L.rgb)


YH_ = 300


def quadro_procurados(c, x, y, w=120, h=84, cortica="#a8784a", moldura="#5a3c28", seed=0):
    """Mural de cortica com varios cartazes e alfinetes (fotos genericas, sem texto)."""
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    L.paint(rect(x - w / 2 - 4, y - h / 2 - 4, x + w / 2 + 4, y + h / 2 + 4), hexa(moldura), ld=(-0.4, -0.9), tones=3)
    L.paint(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), hexa(cortica), ld=(0, -1), tones=3, grain=0.5, seed=int(x))
    for k in range(6):
        px = x - w / 2 + 8 + (k % 3) * (w - 16) / 3; py = y - h / 2 + 8 + (k // 3) * (h - 16) / 2
        pw, ph = (w - 24) / 3, (h - 20) / 2
        L.paint(rect(px, py, px + pw, py + ph), hx("#f0e8d0") if k % 2 else hx("#e8dcb8"), ld=(0, -1), tones=3)
        L.fill(ell(px + pw / 2, py + ph * 0.38, ph * 0.2), hx("#6a5a4a")); L.fill(rect(int(px + pw * 0.25), int(py + ph * 0.62), int(px + pw * 0.75), int(py + ph * 0.9)), hx("#6a5a4a"))
        L.fill(ell(px + pw / 2, py + 2, 1.8), hx("#d83a3a"))


def sirene(c, x, y, cor="#ff3a3a", forca=0.5, raio=60):
    L = c.L
    L.paint(rect(x - 8, y + 6, x + 8, y + 10), hx("#4a4a54"), ld=(0, -1), tones=3)
    L.paint(poly([(x - 8, y + 6), (x - 6, y - 8), (x + 6, y - 8), (x + 8, y + 6)]), hexa(cor), ld=(-0.4, -0.9), tones=3)
    L.fill(rect(int(x - 3), int(y - 5), int(x - 1), int(y + 3)), claro(hexa(cor), 1.5))
    L.glow(x, y, raio * 0.6, hexa(cor), 0.5)
    c.ilumina(x, y, raio, cor, forca, "PULSO", prof=40, tremor=0.8)


def jukebox(c, x, yb=GY, w=56, h=84, cor="#d83a6a", luz="#ffd05a"):
    L = c.L
    b = hexa(cor)
    m = rect(x - w / 2, yb - h * 0.7, x + w / 2, yb) | ell(x, yb - h * 0.7, w / 2, h * 0.3)
    L.paint(m, b, ld=(-0.5, -0.8), tones=4)
    L.paint_v(rect(x - w * 0.34, yb - h * 0.82, x + w * 0.34, yb - h * 0.48) | ell(x, yb - h * 0.82, w * 0.34, h * 0.16), hexa(luz), escuro(hexa(luz), 0.55), dither=False)
    L.fill(ell(x, yb - h * 0.65, w * 0.14), escuro(b, 0.5))
    for k in range(3):
        L.fill(rect(int(x - w * 0.34), int(yb - h * 0.4 + k * 5), int(x + w * 0.34), int(yb - h * 0.4 + k * 5 + 2)), hexa(luz) if k % 2 == 0 else claro(b, 1.4))
    L.fill(rect(int(x - w / 2), int(yb - 5), int(x + w / 2), int(yb)), escuro(b, 0.6))
    L.glow(x, yb - h * 0.62, w * 1.2, hexa(luz), 0.4)
    c.ilumina(x, yb - h * 0.62, w * 1.8, luz, 0.4, "PULSO", prof=40, tremor=0.3)


def cafeteira(c, x, yb, w=22, h=30, cor="#3a3a44"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(cor), ld=(-0.5, -0.8), tones=3)
    L.paint(rect(x - w / 2 - 2, yb - h - 4, x + w / 2 + 2, yb - h), claro(hexa(cor), 1.3), ld=(0, -1), tones=3)
    L.paint(rect(x - w * 0.3, yb - 8, x + w * 0.3, yb), hx("#d8d8e0"), ld=(0, -1), tones=3)
    L.paint(ell(x, yb - h * 0.55, 6), hx("#a8d0e8"), ld=(-0.3, -0.9), tones=3)
    L.fill(rect(int(x + 4), int(yb - h * 0.8), int(x + 7), int(yb - h * 0.8) + 2), hx("#ff5050"))


# =============================================================================================== horta / cozinha / adega
def canteiro(c, x, yb=GY, w=100, h=20, terra="#5a3a22", planta_="#3a9a4a", fruto=None, seed=0):
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    L.paint(poly([(x - w / 2, yb - h * 0.5), (x + w / 2, yb - h * 0.5), (x + w / 2 + 6, yb), (x - w / 2 - 6, yb)]), hexa(terra), ld=(0, -1), tones=4, grain=0.4, seed=int(x))
    L.paint(rect(x - w / 2 - 6, yb - 6, x + w / 2 + 6, yb), hx("#8a6a40"), ld=(0, -1), tones=3)
    pf = hexa(planta_)
    for xx in np.arange(x - w / 2 + 8, x + w / 2 - 4, 12):
        hh = rng.uniform(h * 0.8, h * 1.7)
        for a in (-0.5, 0, 0.5):
            L.paint(poly([(xx, yb - h * 0.5), (xx + math.sin(a) * hh * 0.7 - 3, yb - h * 0.5 - hh * math.cos(a) * 0.9), (xx + math.sin(a) * hh * 0.7 + 3, yb - h * 0.5 - hh * math.cos(a) * 0.9 + 3)]), pf if a == 0 else claro(pf, 1.2), ld=(-0.3, -0.9), tones=3)
        if fruto:
            L.fill(ell(xx + 3, yb - h * 0.5 - hh * 0.45, 2.6), hexa(fruto))


def estufa(c, x, yb=GY, w=140, h=100, estrutura="#e8e0d0", vidro="#bfe8d0", planta_="#3a9a4a"):
    L = c.L
    e = hexa(estrutura)
    for k in range(3):
        px = x - w / 2 + 14 + k * 28
        L.paint(ell(px, yb - 10, 14, 16), hexa(planta_), ld=(-0.3, -0.9), tones=3, grain=0.3, seed=k)
    m = rect(x - w / 2, yb - h * 0.62, x + w / 2, yb) | poly([(x - w / 2, yb - h * 0.62), (x - w * 0.3, yb - h), (x + w * 0.3, yb - h), (x + w / 2, yb - h * 0.62)])
    L.fill(m, hexa(vidro), 70)
    ring = m & ~(rect(x - w / 2 + 3, yb - h * 0.62, x + w / 2 - 3, yb - 3) | poly([(x - w / 2 + 3, yb - h * 0.62), (x - w * 0.3 + 2, yb - h + 3), (x + w * 0.3 - 2, yb - h + 3), (x + w / 2 - 3, yb - h * 0.62)]))
    L.fill(ring, e)
    for k in range(1, 5):
        L.fill(line([(x - w / 2 + k * w / 5, yb - h * 0.62), (x - w / 2 + k * w / 5, yb)], 1), e)
    L.fill(line([(x - w * 0.3, yb - h), (x - w * 0.3, yb - h * 0.62)], 1), e); L.fill(line([(x + w * 0.3, yb - h), (x + w * 0.3, yb - h * 0.62)], 1), e)
    L.paint(rect(x - w / 2 - 2, yb - 4, x + w / 2 + 2, yb), escuro(e, 0.7), ld=(0, -1), tones=3)


def espantalho(c, x, yb=GY, h=92, chapeu="#f4f0e8", camisa="#d84a3a"):
    L = c.L
    L.paint(rect(x - 2, yb - h * 0.8, x + 2, yb), hx("#5a3c28"), ld=(-1, 0), tones=3)
    L.paint(rect(x - 26, yb - h * 0.62, x + 26, yb - h * 0.56), hx("#5a3c28"), ld=(0, -1), tones=3)
    L.paint(poly([(x - 14, yb - h * 0.62), (x + 14, yb - h * 0.62), (x + 12, yb - h * 0.3), (x - 12, yb - h * 0.3)]), hexa(camisa), ld=(-0.4, -0.9), tones=3)
    for k in range(-1, 2):
        L.fill(rect(int(x + k * 8), int(yb - h * 0.6), int(x + k * 8), int(yb - h * 0.32)), claro(hexa(camisa), 1.3))
    L.paint(ell(x, yb - h * 0.76, 8), hx("#d8b878"), ld=(-0.4, -0.9), tones=3)
    L.paint(rect(x - 8, yb - h * 0.95, x + 8, yb - h * 0.82), hexa(chapeu), ld=(-0.4, -0.9), tones=3)
    L.paint(ell(x, yb - h * 0.95, 10, 4), claro(hexa(chapeu), 1.05), ld=(0, -1), tones=3)
    for dx in (-26, 26):
        for k in range(3):
            L.fill(line([(x + dx, yb - h * 0.59), (x + dx + (k - 1) * 4, yb - h * 0.5)], 1), hx("#d8c060"))


def rack_vinho(c, x, y, w=120, h=90, madeira="#5a3a22", garrafa="#3a2a3a"):
    """Estante de vinhos na parede (vista frontal: fundos das garrafas)."""
    L = c.L
    L.paint(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), hexa(madeira), ld=(-0.3, -0.9), tones=3, grain=0.3, seed=int(x))
    n = int(w // 16); m = int(h // 16)
    rng = np.random.default_rng(int(x))
    for j in range(m):
        for i in range(n):
            px = x - w / 2 + 9 + i * 16 + (8 if j % 2 else 0); py = y - h / 2 + 9 + j * 16
            if px > x + w / 2 - 6:
                continue
            if rng.random() < 0.15:
                continue
            L.paint(ell(px, py, 6), hexa(garrafa), ld=(-0.4, -0.9), tones=3)
            L.fill(ell(px, py, 3), claro(hexa(garrafa), 1.8) if rng.random() < 0.5 else hx("#c8a850"))


def tabua_corte(c, x, y, w=36, tipo="legumes"):
    L = c.L
    L.paint(rrect(x - w / 2, y - 4, x + w / 2, y, 2), hx("#c8a068"), ld=(0, -1), tones=3)
    cols = ["#d83a3a", "#58b858", "#f0a030", "#f4ecd8"]
    for k in range(4):
        L.paint(ell(x - w * 0.3 + k * w * 0.2, y - 7, 4, 3.5), hexa(cols[k]), ld=(-0.4, -0.9), tones=3)
    L.fill(rect(int(x + w * 0.2), int(y - 9), int(x + w * 0.5), int(y - 7)), hx("#c8d0d8"))
    L.fill(rect(int(x + w * 0.44), int(y - 10), int(x + w * 0.5) + 6, int(y - 8)), hx("#3a2a22"))


def regador(c, x, yb=GY, cor="#4a8ad8"):
    L = c.L
    L.paint(poly([(x - 9, yb - 20), (x + 9, yb - 20), (x + 8, yb), (x - 8, yb)]), hexa(cor), ld=(-0.5, -0.8), tones=3)
    L.fill(line([(x + 8, yb - 14), (x + 24, yb - 26)], 3), hexa(cor)); L.fill(ell(x + 25, yb - 27, 4, 2), claro(hexa(cor), 1.2))
    L.fill(line([(x - 8, yb - 18), (x - 14, yb - 12), (x - 8, yb - 4)], 1), claro(hexa(cor), 1.2))


def chapeu_chef(c, x, y, s=1.0, cor="#f4f0e8"):
    L = c.L
    L.paint(ell(x, y - 8 * s, 10 * s, 8 * s) | ell(x - 7 * s, y - 5 * s, 6 * s, 6 * s) | ell(x + 7 * s, y - 5 * s, 6 * s, 6 * s), hexa(cor), ld=(-0.4, -0.9), tones=3)
    L.paint(rect(x - 8 * s, y - 4 * s, x + 8 * s, y + 6 * s), hexa(cor), ld=(-0.4, -0.9), tones=3)


def escudo_distintivo(c, x, y, s=1.0, cor="#e8c040", fundo="#2a4a8a"):
    """Brasao/distintivo em forma de escudo com estrela (generico)."""
    L = c.L
    w = 34 * s; h = 44 * s
    sh = poly([(x - w, y - h * 0.8), (x + w, y - h * 0.8), (x + w, y + h * 0.1), (x, y + h), (x - w, y + h * 0.1)])
    L.paint(sh, hexa(cor), ld=(-0.4, -0.9), tones=4)
    inner = poly([(x - w * 0.8, y - h * 0.65), (x + w * 0.8, y - h * 0.65), (x + w * 0.8, y + h * 0.05), (x, y + h * 0.75), (x - w * 0.8, y + h * 0.05)])
    L.paint(inner, hexa(fundo), ld=(-0.3, -0.9), tones=3)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = 15 * s if k % 2 == 0 else 6.5 * s
        pts.append((x + math.cos(a) * rr, y - 4 * s + math.sin(a) * rr))
    L.fill(poly(pts), hexa(cor))
    L.glow(x, y, 50 * s, hexa(cor), 0.12)


def cela_grades(c, x0, y0, x1, y1, cor="#6a7280", fundo="#14181e", banco_=True):
    """Cela com grades verticais (parede de fundo)."""
    L = c.L
    L.paint_v(rect(x0, y0, x1, y1), hexa(fundo), escuro(hexa(fundo), 0.6), dither=False)
    if banco_:
        L.paint(rect(x0 + 8, y1 - 40, x1 - 8, y1 - 34), hx("#5a4a38"), ld=(0, -1), tones=3)
        L.paint(rect(x0 + 8, y1 - 34, x0 + 14, y1), hx("#4a3a28"), ld=(-1, 0), tones=3)
    for xx in np.arange(x0, x1 + 1, 12):
        L.paint(rect(xx, y0 - 4, xx + 3, y1), hexa(cor), ld=(-1, 0), tones=3)
    for yy in (y0 - 4, y0 + (y1 - y0) // 2, y1 - 4):
        L.paint(rect(x0 - 4, yy, x1 + 4, yy + 4), claro(hexa(cor), 1.15), ld=(0, -1), tones=3)


# =============================================================================================== estacao espacial
def casulo_dormir(c, x, yb=GY, h=100, w=38, cor="#f08030", fita="#dfe6f0"):
    """Saco de dormir vertical preso a parede."""
    L = c.L
    b = hexa(cor)
    m = rrect(x - w / 2, yb - h, x + w / 2, yb - 6, 14)
    L.paint(m, b, ld=(-0.6, -0.5), tones=4, grain=0.2, seed=int(x))
    for k in range(1, 5):
        L.shade_add(rect(int(x - w / 2), int(yb - h + k * h / 5), int(x + w / 2), int(yb - h + k * h / 5)) & m, (0, 0, 0), 0.2)
    L.fill(rect(int(x - 2), int(yb - h + 10), int(x + 2), int(yb - 12)) & m, hexa(fita))
    for yy in (yb - h + 4, yb - 12):
        L.fill(rect(int(x - w / 2 - 4), int(yy), int(x + w / 2 + 4), int(yy) + 2), hexa(fita))


def corrimao(c, x0, x1, y, cor="#f0a030", postes=4):
    L = c.L
    L.paint(rect(x0, y, x1, y + 4), hexa(cor), ld=(0, -1), tones=3)
    for xx in np.linspace(x0 + 6, x1 - 6, postes):
        L.paint(rect(xx - 1, y + 4, xx + 1, y + 12), escuro(hexa(cor), 0.7), ld=(-1, 0), tones=3)


def bandeja(c, x, y, w=30, cor="#aab4c4"):
    L = c.L
    L.paint(rrect(x - w / 2, y - 3, x + w / 2, y + 1, 1), hexa(cor), ld=(0, -1), tones=3)
    for k, col in enumerate(("#d85a3a", "#58b858", "#f0c040")):
        L.paint(rrect(x - w * 0.4 + k * w * 0.27, y - 8, x - w * 0.4 + k * w * 0.27 + w * 0.22, y - 3, 1), hexa(col), ld=(-0.3, -0.9), tones=3)


def estante_hidro(c, x, yb=GY, w=130, h=130, luz="#ff7ad8", planta_="#58c858", metal="#aab4c4"):
    """Estante de cultivo hidroponico com fitas de luz rosa."""
    L = c.L
    m = hexa(metal)
    for sx in (x - w / 2, x + w / 2 - 4):
        L.paint(rect(sx, yb - h, sx + 4, yb), m, ld=(-1, 0), tones=3)
    rng = np.random.default_rng(int(x))
    for k in range(3):
        yy = yb - h + 16 + k * (h - 24) / 3
        L.paint(rect(x - w / 2, yy + 22, x + w / 2, yy + 26), claro(m, 1.1), ld=(0, -1), tones=3)
        L.fill(rect(int(x - w / 2 + 6), int(yy), int(x + w / 2 - 6), int(yy) + 2), hexa(luz))
        L.glow(x, yy + 12, w * 0.6, hexa(luz), 0.28, ry=18)
        for xx in np.arange(x - w / 2 + 12, x + w / 2 - 8, 14):
            hh = rng.uniform(10, 18)
            L.paint(ell(xx, yy + 22 - hh * 0.5, 6, hh * 0.55), hexa(planta_) if rng.random() < 0.7 else claro(hexa(planta_), 1.2), ld=(-0.3, -0.9), tones=3)
    c.luz(x, yb - h * 0.5, w * 0.8, hexa(luz), 0.3, "PULSO")
    c.fonte(x, yb - h * 0.5, hexa(luz), 0.35, 200, prof=40, tremor=0.15)


def escotilha(c, x, y, r=32, cor="#c8d0dc", aro="#f08030"):
    L = c.L
    L.paint(ell(x, y, r + 6), hexa(aro), ld=(-0.4, -0.9), tones=3)
    L.paint(ell(x, y, r), hexa(cor), ld=(-0.4, -0.9), tones=4)
    L.fill(ell(x, y, r * 0.2), escuro(hexa(cor), 0.5))
    for a in range(0, 360, 60):
        L.fill(line([(x, y), (x + math.cos(math.radians(a)) * r * 0.85, y + math.sin(math.radians(a)) * r * 0.85)], 2), escuro(hexa(cor), 0.7))
    for a in range(0, 360, 45):
        L.fill(ell(x + math.cos(math.radians(a)) * (r + 3), y + math.sin(math.radians(a)) * (r + 3), 1.6), escuro(hexa(aro), 0.6))


# =============================================================================================== bolsa / luxo / golfe
def faixa_ticker(c, x0, x1, y, h=12, fundo="#0a0e14", seed=0):
    """Faixa de cotacoes (retangulos verdes/vermelhos com setinhas)."""
    L = c.L
    rng = np.random.default_rng(seed or int(x0))
    L.paint(rect(x0, y, x1, y + h), hexa(fundo), ld=(0, -1), tones=3)
    xx = x0 + 4
    while xx < x1 - 24:
        w = rng.integers(14, 26)
        up = rng.random() < 0.55
        col = hx("#4aff9a") if up else hx("#ff5a6a")
        L.fill(rect(int(xx), y + 4, int(xx + w * 0.55), y + h - 4), hx("#c8d0dc"))
        L.fill(poly([(xx + w * 0.62, y + h - 4 if up else y + 3), (xx + w * 0.8, y + 3 if up else y + h - 4), (xx + w, y + h - 4 if up else y + 3)]), col)
        xx += w + 6
    L.glow((x0 + x1) / 2, y + h / 2, (x1 - x0) * 0.4, hx("#4aff9a"), 0.12, ry=h)


def sofa(c, x, yb=GY, w=140, h=48, cor="#2a2a34", almofada="#d8c090"):
    L = c.L
    b = hexa(cor)
    L.paint(rrect(x - w / 2, yb - h, x + w / 2, yb - 12, 8), b, ld=(-0.3, -0.9), tones=4)
    for sgn in (-1, 1):
        L.paint(rrect(x + sgn * (w / 2 - 8) - 9, yb - h * 0.7, x + sgn * (w / 2 - 8) + 9, yb - 4, 6), claro(b, 1.1), ld=(-0.4, -0.9), tones=3)
    L.paint(rrect(x - w / 2 + 14, yb - h * 0.55, x + w / 2 - 14, yb - 4, 6), claro(b, 1.15), ld=(0, -1), tones=3)
    L.fill(line([(x, yb - h * 0.55), (x, yb - 8)], 1), escuro(b, 0.6))
    for dx in (-w * 0.26, w * 0.26):
        L.paint(rrect(x + dx - 9, yb - h * 0.8, x + dx + 9, yb - h * 0.4, 4), hexa(almofada), ld=(-0.4, -0.9), tones=3)
    for dx in (-w / 2 + 6, w / 2 - 10):
        L.fill(rect(int(x + dx), int(yb - 4), int(x + dx + 4), int(yb)), hx("#c8a850"))


def trofeu(c, x, yb=GY, h=34, cor="#e8c040"):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - 8, yb - 5, x + 8, yb), hx("#3a2a22"), ld=(0, -1), tones=3)
    L.paint(rect(x - 2, yb - h * 0.45, x + 2, yb - 5), b, ld=(-1, 0), tones=3)
    L.paint(poly([(x - 10, yb - h), (x + 10, yb - h), (x + 6, yb - h * 0.5), (x - 6, yb - h * 0.5)]), b, ld=(-0.5, -0.8), tones=4)
    for sgn in (-1, 1):
        L.fill(line([(x + sgn * 10, yb - h + 3), (x + sgn * 15, yb - h * 0.8), (x + sgn * 7, yb - h * 0.6)], 1), b)
    L.glow(x, yb - h * 0.7, 14, b, 0.2)


def abajur(c, x, yb=GY, h=60, cor="#d8c090", luz="#ffd890", forca=0.45):
    L = c.L
    L.paint(rect(x - 1, yb - h * 0.7, x + 1, yb), hx("#c8a850"), ld=(-1, 0), tones=3)
    L.paint(ell(x, yb - 1, 9, 3), hx("#c8a850"), ld=(0, -1), tones=3)
    L.paint(poly([(x - 14, yb - h * 0.48), (x + 14, yb - h * 0.48), (x + 9, yb - h), (x - 9, yb - h)]), hexa(luz), ld=(-0.3, -0.9), tones=3)
    L.glow(x, yb - h * 0.7, h * 1.0, hexa(luz), 0.45)
    c.ilumina(x, yb - h * 0.7, h * 1.4, luz, forca, "PULSO", prof=40, tremor=0.1)


def carrinho_golfe(c, x, yb=GY, w=80, cor="#f4f0e8"):
    L = c.L
    b = hexa(cor)
    L.paint(rrect(x - w / 2, yb - 22, x + w / 2, yb - 8, 4), b, ld=(-0.3, -0.9), tones=4)
    L.paint(rect(x - w * 0.36, yb - 52, x + w * 0.2, yb - 48), hx("#3a8a4a"), ld=(0, -1), tones=3)
    for dx in (-w * 0.34, w * 0.2):
        L.fill(rect(int(x + dx), int(yb - 50), int(x + dx + 2), int(yb - 22)), hx("#3a3a44"))
    L.paint(rect(x - w * 0.3, yb - 30, x + w * 0.1, yb - 22), hx("#3a8a4a"), ld=(0, -1), tones=3)
    for dx in (-w * 0.3, w * 0.3):
        L.paint(ell(x + dx, yb - 7, 8), hx("#1a1a22"), ld=(-0.4, -0.8), tones=3)
        L.fill(ell(x + dx, yb - 7, 3), hx("#9a9aa6"))
    L.paint(rect(x + w * 0.3, yb - 30, x + w * 0.5, yb - 18), hx("#8ac0e0"), ld=(-0.4, -0.9), tones=3)


def bandeira_golfe(c, x, yb=GY, h=70, cor="#d83a3a"):
    L = c.L
    L.fill(ell(x, yb + 1, 7, 2), hx("#1a1a22"))
    L.paint(rect(x - 1, yb - h, x + 1, yb), hx("#f4f0e8"), ld=(-1, 0), tones=3)
    L.paint(poly([(x + 1, yb - h), (x + 24, yb - h + 8), (x + 1, yb - h + 16)]), hexa(cor), ld=(-0.3, -0.9), tones=3)


def mesa_alta(c, x, yb=GY, r=22, h=56, tampo="#2a2a34", pe="#c8a850"):
    L = c.L
    L.paint(rect(x - 2, yb - h, x + 2, yb), hexa(pe), ld=(-1, 0), tones=3)
    L.paint(ell(x, yb - 1, r * 0.5, 3), hexa(pe), ld=(0, -1), tones=3)
    L.paint(ell(x, yb - h, r, r * 0.3), hexa(tampo), ld=(-0.2, -1), tones=4)
    L.fill(ell(x, yb - h - 1, r, r * 0.3) & ~ell(x, yb - h - 1, r - 2, r * 0.3 - 1) & (pix.YY < yb - h), hexa(pe))
    return yb - h


def moldura_vidro(c, x0, y0, x1, y1, esquadria="#1c1c24", n=3):
    """Vidracaria piso-a-teto: fura a camada e coloca esquadrias finas."""
    L = c.L
    hole = rect(x0, y0, x1, y1)
    L.cut(hole)
    for k in range(n + 1):
        xx = x0 + k * (x1 - x0) / n
        L.paint(rect(xx - 3, y0 - 4, xx + 3, y1 + 4), hexa(esquadria), ld=(-1, 0), tones=3)
    for yy in (y0 - 4, y1):
        L.paint(rect(x0 - 3, yy, x1 + 3, yy + 6), hexa(esquadria), ld=(0, -1), tones=3)
    L.fill(poly([(x0 + 20, y0), (x0 + 50, y0), (x0 + 20, y1), (x0 - 10, y1)]) & hole, (255, 255, 255), 24)
    return hole


# =============================================================================================== vila generica de ninjas / oriental
def noren(c, x, y, w=90, h=34, cor="#c83a3a", fenda="#1a1414", n=3):
    """Cortina de entrada de barraca/loja (tiras com fenda)."""
    L = c.L
    L.paint(rect(x - w / 2 - 4, y - 5, x + w / 2 + 4, y - 1), hx("#4a3220"), ld=(0, -1), tones=3)
    sw = w / n
    for k in range(n):
        px = x - w / 2 + k * sw
        L.paint(rect(px + 1, y, px + sw - 1, y + h), hexa(cor), ld=(-0.2, -1), tones=3)
        L.fill(rect(int(px + sw / 2 - 1), int(y + h * 0.3), int(px + sw / 2 + 1), int(y + h * 0.7)), (245, 235, 215))
        L.fill(rect(int(px + sw / 2 - 3), int(y + h * 0.5), int(px + sw / 2 + 3), int(y + h * 0.5) + 1), (245, 235, 215))


def yatai(c, x, yb=GY, w=150, h=100, madeira="#6a4a2a", cor="#c83a3a"):
    """Barraca de comida de rua com toldo, balcao e panelas (generica)."""
    L = c.L
    m = hexa(madeira)
    for sx in (x - w / 2 + 4, x + w / 2 - 8):
        L.paint(rect(sx, yb - h, sx + 5, yb), m, ld=(-1, 0), tones=3)
    L.paint(poly([(x - w / 2 - 10, yb - h + 6), (x - w / 2 + 6, yb - h - 14), (x + w / 2 - 6, yb - h - 14), (x + w / 2 + 10, yb - h + 6)]), hx("#3a2a1c"), ld=(0, -1), tones=3)
    L.paint(rect(x - w / 2 - 10, yb - h + 4, x + w / 2 + 10, yb - h + 12), escuro(hexa(cor), 0.9), ld=(0, -1), tones=3)
    L.paint(rect(x - w / 2 + 2, yb - 34, x + w / 2 - 2, yb), m, ld=(-0.3, -0.9), tones=4, grain=0.3, seed=int(x))
    L.paint(rect(x - w / 2 - 4, yb - 40, x + w / 2 + 4, yb - 34), claro(m, 1.25), ld=(0, -1), tones=3)
    L.paint_v(rect(x - w / 2 + 8, yb - h + 14, x + w / 2 - 8, yb - 44), hx("#3a2214"), hx("#6a3a1c"), dither=False)
    L.paint(ell(x - w * 0.18, yb - 52, 15, 11) & (pix.YY < yb - 44), hx("#6a6a74"), ld=(-0.4, -0.9), tones=3)
    L.fill(ell(x - w * 0.18, yb - 52, 12, 3), hx("#e8c880"))
    for xx in (x - w * 0.18 - 4, x - w * 0.18 + 4):
        L.fill(line([(xx, yb - 56), (xx - 2, yb - 70), (xx + 2, yb - 84)], 1), hx("#f4ecd8"))
    L.paint(ell(x + w * 0.16, yb - 49, 11, 8) & (pix.YY < yb - 44), hx("#4a4a54"), ld=(-0.4, -0.9), tones=3)
    L.glow(x, yb - 62, w * 0.6, hx("#ffa050"), 0.3, ry=40)
    c.ilumina(x, yb - 60, w * 0.9, "#ffa050", 0.4, "CHAMA", prof=30, tremor=0.5)


def tigela_lamen(c, x, y, r=7, cor="#f4ecd8", caldo="#c88a3a"):
    L = c.L
    L.paint(poly([(x - r, y - r * 0.5), (x + r, y - r * 0.5), (x + r * 0.6, y + r * 0.5), (x - r * 0.6, y + r * 0.5)]), hexa(cor), ld=(-0.5, -0.5), tones=3)
    L.fill(ell(x, y - r * 0.5, r * 0.9, r * 0.25), hexa(caldo))
    L.fill(ell(x - 2, y - r * 0.55, 2, 1.2), hx("#f4ecd8")); L.fill(ell(x + 2, y - r * 0.5, 1.5, 1), hx("#58a858"))
    L.fill(line([(x - r * 0.4, y - r * 0.5), (x + r * 0.8, y - r * 1.5)], 1), hx("#6a4a2c"))


def casa_vila(c, x, yb, w=130, h=70, parede="#d8c8a0", viga="#4a3220", telhado="#5a4a58", luz_jan="#ffcf70", andar2=True):
    """Casa de madeira de vila (generica): telhado curvo de 2 aguas, janelas de papel acesas."""
    L = c.L
    pc = hexa(parede)
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), pc, ld=(-0.3, -0.9), tones=4, grain=0.3, seed=int(x))
    for xx in np.linspace(x - w / 2, x + w / 2, 6):
        L.paint(rect(xx - 2, yb - h, xx + 2, yb), hexa(viga), ld=(-1, 0), tones=3)
    L.paint(rect(x - w / 2, yb - h * 0.5, x + w / 2, yb - h * 0.5 + 3), hexa(viga), ld=(0, -1), tones=3)
    jc = hexa(luz_jan)
    for k in (1, 3):
        px = x - w / 2 + k * w / 6 + w / 12
        L.fill(rect(int(px - 8), int(yb - h * 0.9), int(px + 8), int(yb - h * 0.58)), jc)
        L.fill(rect(int(px), int(yb - h * 0.9), int(px), int(yb - h * 0.58)), hexa(viga))
        L.glow(px, yb - h * 0.74, 22, jc, 0.3)
    L.paint(rect(x + w * 0.1, yb - h * 0.45, x + w * 0.3, yb), hx("#3a2214"), ld=(0, -1), tones=3)
    rf = poly([(x - w / 2 - 14, yb - h + 2), (x - w * 0.3, yb - h - 18), (x + w * 0.3, yb - h - 18), (x + w / 2 + 14, yb - h + 2)])
    L.paint(rf, hexa(telhado), ld=(-0.2, -1), tones=4, grain=0.3, seed=int(x))
    L.fill(line([(x - w / 2 - 14, yb - h + 3), (x + w / 2 + 14, yb - h + 3)], 2), escuro(hexa(telhado), 0.6))
    if andar2:
        L.paint(rect(x - w * 0.3, yb - h - 36, x + w * 0.3, yb - h - 14), pc, ld=(-0.3, -0.9), tones=3)
        L.paint(poly([(x - w * 0.36, yb - h - 34), (x, yb - h - 56), (x + w * 0.36, yb - h - 34)]), hexa(telhado), ld=(-0.2, -1), tones=4)
        L.fill(rect(int(x - 8), int(yb - h - 32), int(x + 8), int(yb - h - 18)), jc)


def cerca_bambu(c, x0, x1, yb=GY, h=40, cor="#8aa04a"):
    L = c.L
    for xx in np.arange(x0, x1, 8):
        hh = h + ((int(xx) * 7) % 9)
        L.paint(rect(xx, yb - hh, xx + 5, yb), hexa(cor), ld=(-1, 0), tones=3)
        L.fill(rect(int(xx), int(yb - hh * 0.5), int(xx + 5), int(yb - hh * 0.5) + 1), escuro(hexa(cor), 0.55))
    L.paint(rect(x0 - 2, yb - h * 0.7, x1 + 2, yb - h * 0.7 + 3), hx("#5a3c28"), ld=(0, -1), tones=3)
    L.paint(rect(x0 - 2, yb - h * 0.25, x1 + 2, yb - h * 0.25 + 3), hx("#5a3c28"), ld=(0, -1), tones=3)


def vaso_ikebana(c, x, yb=GY, h=36, vaso="#3a4a6a", galho_="#4a3220", flor="#e87a9a"):
    L = c.L
    L.paint(poly([(x - 7, yb - 12), (x + 7, yb - 12), (x + 5, yb), (x - 5, yb)]), hexa(vaso), ld=(-0.5, -0.8), tones=3)
    L.fill(line([(x, yb - 12), (x + 6, yb - h * 0.6), (x + 2, yb - h)], 2), hexa(galho_))
    L.fill(line([(x + 4, yb - h * 0.55), (x - 8, yb - h * 0.8)], 1), hexa(galho_))
    for dx, dy in ((2, 0), (8, 8), (-8, 4), (-4, -6)):
        L.fill(ell(x + dx, yb - h + dy, 3.2), hexa(flor))


def estante_pergaminhos(c, x, yb=GY, w=150, h=120, madeira="#5a3a22", cor_rolo="#e8dcb8"):
    """Estante de nichos com pergaminhos enrolados (vista das pontas)."""
    L = c.L
    mad = hexa(madeira)
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), escuro(mad, 0.55), ld=(0, -1), tones=3)
    nx = int(w // 30); ny = int(h // 30)
    rng = np.random.default_rng(int(x))
    for j in range(ny):
        for i in range(nx):
            cx = x - w / 2 + 15 + i * 30 + (w - nx * 30) / 2; cy = yb - h + 15 + j * 30
            for k in range(int(rng.integers(2, 5))):
                px = cx + rng.uniform(-8, 8); py = cy + rng.uniform(-6, 6)
                L.paint(ell(px, py, 4.5), hexa(cor_rolo) if rng.random() < 0.7 else claro(hexa(cor_rolo), 0.85), ld=(-0.4, -0.9), tones=3)
                L.fill(ell(px, py, 1.8), escuro(hexa(cor_rolo), 0.5))
            if rng.random() < 0.4:
                L.fill(rect(int(cx - 8), int(cy + 4), int(cx + 8), int(cy + 6)), hx("#c83a3a"))
    for j in range(ny + 1):
        L.paint(rect(x - w / 2 - 2, yb - h + j * 30 - 2, x + w / 2 + 2, yb - h + j * 30 + 2), mad, ld=(0, -1), tones=3)
    for i in range(nx + 1):
        L.paint(rect(x - w / 2 + i * 30 - 2 + (w - nx * 30) / 2, yb - h, x - w / 2 + i * 30 + 2 + (w - nx * 30) / 2, yb), mad, ld=(-1, 0), tones=3)


def almofada(c, x, yb=GY, w=34, cor="#8a2a3a", borda="#d8b050"):
    L = c.L
    L.paint(ell(x, yb - 5, w / 2, 6), hexa(cor), ld=(-0.3, -1), tones=4)
    L.paint(ell(x, yb - 7, w / 2 - 3, 4), claro(hexa(cor), 1.2), ld=(0, -1), tones=3)
    L.fill(ell(x, yb - 5, w / 2, 6) & ~ell(x, yb - 5, w / 2 - 1, 5) & (pix.YY > yb - 5), hexa(borda))


def vela(c, x, yb, h=14, cor="#f4ecd8", forca=0.3):
    L = c.L
    L.paint(rect(x - 2, yb - h, x + 2, yb), hexa(cor), ld=(-1, 0), tones=3)
    L.fill(poly([(x, yb - h - 7), (x + 2, yb - h - 2), (x, yb - h), (x - 2, yb - h - 2)]), hx("#ffd070"))
    L.glow(x, yb - h - 3, 18, hx("#ffd070"), 0.5)
    c.luz(x, yb - h - 3, 24, hx("#ffa850"), forca, "CHAMA")
    c.fonte(x, yb - h - 3, hx("#ffa850"), 0.3, 160, prof=30, tremor=0.7)


# =============================================================================================== floresta selvagem
def tronco_caido(c, x, yb=GY, w=130, r=11, cor="#5a3c28", musgo="#4a7a3a"):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - w / 2, yb - r * 2, x + w / 2, yb), b, ld=(0, -1), tones=4, grain=0.5, seed=int(x))
    L.paint(ell(x + w / 2, yb - r, r * 0.5, r), claro(b, 1.35), ld=(-0.3, -0.9), tones=3)
    L.fill(ell(x + w / 2, yb - r, r * 0.25, r * 0.5), escuro(b, 0.7))
    for k in range(4):
        L.fill(line([(x - w / 2 + 6, yb - r * 2 + 4 + k * 5), (x + w / 2 - 8, yb - r * 2 + 4 + k * 5 + (k % 2))], 1), escuro(b, 0.6))
    L.paint(ell(x - w * 0.15, yb - r * 2, w * 0.18, 4), hexa(musgo), ld=(0, -1), tones=3, grain=0.4, seed=3)
    L.paint(ell(x + w * 0.22, yb - r * 2, w * 0.1, 3), hexa(musgo), ld=(0, -1), tones=3)


def lenha_pilha(c, x, yb=GY, w=70, h=38, cor="#6a4a2c"):
    L = c.L
    b = hexa(cor)
    rows = int(h // 12)
    for j in range(rows):
        n = int((w - j * 8) // 14)
        for i in range(n):
            px = x - (n * 14) / 2 + i * 14 + 7; py = yb - 6 - j * 12
            L.paint(ell(px, py, 7), b if (i + j) % 2 else claro(b, 1.15), ld=(-0.4, -0.9), tones=3)
            L.fill(ell(px, py, 3), claro(b, 1.5))


def corda_rolo(c, x, yb=GY, r=10, cor="#b89858"):
    L = c.L
    L.paint(ell(x, yb - r * 0.7, r, r * 0.7), hexa(cor), ld=(-0.3, -1), tones=3)
    for k in range(1, 4):
        L.fill(ell(x, yb - r * 0.7, r * (1 - k * 0.25), r * 0.7 * (1 - k * 0.25)) & ~ell(x, yb - r * 0.7, r * (1 - k * 0.25) - 1, r * 0.7 * (1 - k * 0.25) - 1), escuro(hexa(cor), 0.6))


def machado_tronco(c, x, yb=GY, h=34, tora="#6a4a2c"):
    L = c.L
    L.paint(rect(x - 12, yb - 22, x + 12, yb), hexa(tora), ld=(-0.5, -0.8), tones=3, grain=0.4, seed=int(x))
    L.paint(ell(x, yb - 22, 12, 4), claro(hexa(tora), 1.4), ld=(0, -1), tones=3)
    L.fill(line([(x - 2, yb - 22), (x + 12, yb - 22 - h)], 3), hx("#7a5230"))
    L.fill(poly([(x - 4, yb - 22 - 6), (x + 10, yb - 22 - h + 8), (x + 22, yb - 22 - h + 14), (x + 6, yb - 22 - 2)]), hx("#9aa2ae"))


def poca_lama(c, cx, cy, rx, ry, cor="#6a4a32", brilho="#8a6a4a", seed=0):
    chaos_poca = None
    L = c.L
    m = ell(cx, cy, rx, ry)
    L.paint_v(m, hexa(brilho), hexa(cor), y0=int(cy - ry), y1=int(cy + ry))
    rng = np.random.default_rng(seed)
    for _ in range(int(rx / 8)):
        L.fill(line([(cx + rng.uniform(-rx * 0.7, rx * 0.7) - 4, cy + rng.uniform(-ry * 0.6, ry * 0.6)), (cx + rng.uniform(-rx * 0.7, rx * 0.7) + 4, cy + rng.uniform(-ry * 0.6, ry * 0.6))], 1) & m, claro(hexa(brilho), 1.3))
    L.fill(ell(cx, cy, rx + 2, ry + 1) & ~m, escuro(hexa(cor), 0.55))


def samambaia(c, x, yb=GY, h=40, cor="#3a8a4a"):
    L = c.L
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.38
        ln = h * (0.7 + 0.3 * (k % 2))
        mx = x + math.cos(a) * ln; my = yb + math.sin(a) * ln
        L.fill(line([(x, yb), (mx, my)], 1), escuro(hexa(cor), 0.8))
        for t in np.linspace(0.3, 1.0, 5):
            px = x + (mx - x) * t; py = yb + (my - yb) * t
            L.fill(line([(px, py), (px - 4 * (1 - t * 0.5), py + 2)], 1), hexa(cor)); L.fill(line([(px, py), (px + 4 * (1 - t * 0.5), py + 2)], 1), claro(hexa(cor), 1.2))


# =============================================================================================== arvore-mundo / corujas
def parede_casca(c, y0=0, y1=345, cor="#3a2a58", veia="#7fe8ff", seed=3, veias=9, estria=1.0):
    """Parede de casca de arvore gigante com veias luminosas (interior de tronco)."""
    L = c.L
    m = rect(0, y0, pix.W - 1, y1)
    base = hexa(cor)
    L.paint_v(m, claro(base, 1.25), escuro(base, 0.7), y0=y0, y1=y1)
    nz = noise(seed, 5, 3)
    vert = noise(seed + 3, 6, 2)[0]
    k = np.clip((vert[None, :] - 0.5) * 1.2 + (nz - 0.5) * 0.4, -0.4, 0.5) * estria
    L.shade_add(m, (0, 0, 0), np.clip(k + 0.1, 0, 0.55))
    rng = np.random.default_rng(seed)
    for _ in range(veias):
        x = rng.uniform(0, pix.W); y = y0 + rng.uniform(0, 40)
        pts = [(x, y)]
        while y < y1 - 10:
            x += rng.uniform(-14, 14); y += rng.uniform(16, 34); pts.append((x, y))
        L.fill(line(pts, 1) & m, hexa(veia))
        L.shade_add(line(pts, 3) & m, hexa(veia), 0.16)
        for (px, py) in pts[1::2]:
            L.glow(px, py, 12, hexa(veia), 0.12)


def fruto_estelar(c, x, y, r=9, cor="#ff7ad0", fio=0, luz=True, forca=0.35):
    """Fruto luminoso pendurado (ou apoiado se fio=0)."""
    L = c.L
    col = hexa(cor)
    if fio:
        L.fill(line([(x, y - fio), (x, y - r)], 1), hx("#3a2a4a"))
    L.glow(x, y, r * 2.6, col, 0.5)
    L.paint(ell(x, y, r), claro(col, 0.9), ld=(-0.4, -0.8), tones=4)
    L.fill(ell(x - r * 0.3, y - r * 0.35, r * 0.28), claro(col, 1.8))
    L.fill(poly([(x - 2, y - r), (x + 4, y - r - 4), (x + 1, y - r + 1)]), hx("#58c878"))
    if luz:
        c.ilumina(x, y, r * 4, cor, forca, "PULSO", prof=40, tremor=0.3)


def mobile_estrelas(c, x, y, n=3, cor="#ffd878", comp=60):
    L = c.L
    L.fill(line([(x, y - 20), (x, y)], 1), hx("#c8b8e0"))
    L.fill(line([(x - 34, y), (x + 34, y)], 1), hx("#c8b8e0"))
    for k, dx in enumerate((-34, 0, 34)[:n]):
        ln = comp * (0.5 + 0.25 * (k % 2))
        L.fill(line([(x + dx, y), (x + dx, y + ln)], 1), hx("#c8b8e0"))
        pts = []
        for j in range(10):
            a = -math.pi / 2 + j * math.pi / 5; rr = 8 if j % 2 == 0 else 3.4
            pts.append((x + dx + math.cos(a) * rr, y + ln + 8 + math.sin(a) * rr))
        L.fill(poly(pts), hexa(cor))
        L.glow(x + dx, y + ln + 8, 14, hexa(cor), 0.35)


def lampada_lua(c, x, y, r=18, cor="#ffe8a0", fio=40, forca=0.45):
    L = c.L
    L.fill(line([(x, y - fio), (x, y - r)], 1), hx("#c8b8e0"))
    m = ell(x, y, r) & ~ell(x + r * 0.45, y - r * 0.1, r * 0.82)
    L.paint(m, hexa(cor), ld=(-0.5, -0.8), tones=3)
    L.glow(x, y, r * 2.4, hexa(cor), 0.5)
    c.ilumina(x, y, r * 4, cor, forca, "PULSO", prof=40, tremor=0.2)


def chao_casca(c, base="#4a3a6a", veia="#7fe8ff", seed=3, amp=8, rim="#a890e0"):
    """Chao de galho gigante: casca com veios, musgo luminoso e borda irregular."""
    from chaos import terreno
    m = terreno(c, base=base, longe_=tuple(v * 0.6 for v in hexa(base)), textura="rocha", seed=seed, amp=amp, rim=rim)
    L = c.L
    rng = np.random.default_rng(seed)
    for _ in range(26):
        x = rng.uniform(0, pix.W); y = rng.uniform(YH_ + 14, 440)
        L.fill(line([(x - 26, y), (x + 26, y + rng.uniform(-2, 2))], 1) & m, escuro(hexa(base), 0.55))
    for _ in range(40):
        x = rng.uniform(0, pix.W); y = rng.uniform(YH_ + 10, 444)
        L.fill(ell(x, y, 1.6, 1.2) & m, hexa(veia))
        L.glow(x, y, 7, hexa(veia), 0.12)
    return m


def flor_luz(c, x, yb=GY, h=26, cor="#ff9ad8", haste="#58c878", luz=True):
    L = c.L
    L.fill(line([(x, yb), (x + 2, yb - h)], 1), hexa(haste))
    for k in range(5):
        a = k * math.pi * 2 / 5
        L.fill(ell(x + 2 + math.cos(a) * 4, yb - h + math.sin(a) * 4, 3), hexa(cor))
    L.fill(ell(x + 2, yb - h, 2), hx("#fff0a0"))
    L.glow(x + 2, yb - h, 16, hexa(cor), 0.4)
    if luz:
        c.luz(x + 2, yb - h, 24, hexa(cor), 0.22, "PULSO")


# =============================================================================================== biblioteca / escritorio / casa
def carrinho_livros(c, x, yb=GY, w=60, h=54, madeira="#6a4a30", seed=0):
    L = c.L
    rng = np.random.default_rng(seed or int(x))
    m = hexa(madeira)
    for sx in (x - w / 2 + 3, x + w / 2 - 6):
        L.paint(rect(sx, yb - h, sx + 3, yb - 8), m, ld=(-1, 0), tones=3)
    for yy in (yb - h * 0.9, yb - h * 0.5, yb - 14):
        L.paint(rect(x - w / 2, yy, x + w / 2, yy + 4), claro(m, 1.1), ld=(0, -1), tones=3)
        xx = x - w / 2 + 3
        cols = ["#8a2a3a", "#2a4a8a", "#2a6a4a", "#c89a3a", "#6a3a7a"]
        while xx < x + w / 2 - 6:
            ww = int(rng.integers(3, 7)); hh = int(rng.integers(9, 15))
            L.paint(rect(xx, yy - hh, xx + ww, yy), hexa(cols[int(rng.integers(0, 5))]), ld=(-1, 0), tones=3)
            xx += ww + 1
    for dx in (-w / 2 + 6, w / 2 - 6):
        L.paint(ell(x + dx, yb - 4, 4), hx("#2a2a30"), ld=(-0.4, -0.8), tones=3)


def globo(c, x, yb=GY, r=18, cor="#4a8ad8", haste="#c8a850", terra="#58a858"):
    L = c.L
    L.paint(rect(x - 1, yb - r * 1.6, x + 1, yb - 4), hexa(haste), ld=(-1, 0), tones=3)
    L.paint(ell(x, yb - 2, r * 0.6, 3), hexa(haste), ld=(0, -1), tones=3)
    cy = yb - r * 1.9
    m = ell(x, cy, r)
    L.paint(m, hexa(cor), ld=(-0.6, -0.7), tones=4)
    rng = np.random.default_rng(int(x))
    for _ in range(5):
        L.shade_add(ell(x + rng.uniform(-r * 0.6, r * 0.6), cy + rng.uniform(-r * 0.6, r * 0.6), rng.uniform(r * 0.2, r * 0.4), rng.uniform(r * 0.15, r * 0.3)) & m, hexa(terra), 0.8)
    L.fill(ell(x, cy, r + 2) & ~ell(x, cy, r) & (pix.XX < x - r * 0.5), hexa(haste))


def escada_biblioteca(c, x, yb=GY, h=130, w=34, cor="#6a4a30", inclina=0.22):
    L = c.L
    m = hexa(cor)
    dx = h * inclina
    L.paint(line([(x - w / 2, yb), (x - w / 2 + dx, yb - h)], 4), m, ld=(-1, 0), tones=3)
    L.paint(line([(x + w / 2, yb), (x + w / 2 + dx, yb - h)], 4), escuro(m, 0.85), ld=(-1, 0), tones=3)
    for k in range(1, int(h // 18)):
        t = k * 18 / h
        L.paint(rect(x - w / 2 + dx * t - 1, yb - h * t, x + w / 2 + dx * t + 1, yb - h * t + 3), claro(m, 1.2), ld=(0, -1), tones=3)


def bolo_prato(c, x, yb, w=34, cor="#f4a8b8", base="#e8e0d0"):
    L = c.L
    L.paint(rect(x - 2, yb - 12, x + 2, yb), hexa(base), ld=(-1, 0), tones=3)
    L.paint(ell(x, yb - 12, w / 2, 4), hexa(base), ld=(0, -1), tones=3)
    L.paint(rect(x - w * 0.36, yb - 26, x + w * 0.36, yb - 13), hx("#f0d8a8"), ld=(-0.5, -0.8), tones=3)
    L.paint(ell(x, yb - 26, w * 0.36, 4), hexa(cor), ld=(0, -1), tones=3)
    L.fill(rect(int(x - w * 0.36), int(yb - 22), int(x + w * 0.36), int(yb - 20)), hexa(cor))
    L.fill(ell(x, yb - 30, 3), hx("#d83a3a"))


def pergola(c, x, yb, w=200, h=130, cor="#7a5a3a", folha="#3a8a4a", flores="#f08ab8"):
    """Caramanchao de madeira coberto de trepadeira."""
    L = c.L
    m = hexa(cor)
    for sx in (x - w / 2, x + w / 2 - 8):
        L.paint(rect(sx, yb - h, sx + 8, yb), m, ld=(-1, 0), tones=4, grain=0.3, seed=int(sx))
    for k in range(7):
        px = x - w / 2 - 6 + k * (w + 12) / 6
        L.paint(rect(px, yb - h - 8, px + 6, yb - h + 6), claro(m, 1.1), ld=(0, -1), tones=3)
    L.paint(rect(x - w / 2 - 10, yb - h + 4, x + w / 2 + 10, yb - h + 12), escuro(m, 0.85), ld=(0, -1), tones=3)
    rng = np.random.default_rng(int(x))
    for _ in range(int(w / 3)):
        px = x + rng.uniform(-w / 2, w / 2); py = yb - h + rng.uniform(-8, 20)
        L.paint(ell(px, py, rng.uniform(5, 9), rng.uniform(4, 7)), hexa(folha) if rng.random() < 0.6 else claro(hexa(folha), 1.25), ld=(-0.4, -0.9), tones=3)
    for _ in range(int(w / 12)):
        L.fill(ell(x + rng.uniform(-w / 2, w / 2), yb - h + rng.uniform(0, 20), 2.4), hexa(flores))
    for sx in (x - w / 2 + 4, x + w / 2 - 4):
        for k in range(8):
            L.paint(ell(sx + rng.uniform(-6, 6), yb - h + 20 + k * h / 9 + rng.uniform(-4, 4), rng.uniform(4, 7), rng.uniform(3, 5)), hexa(folha), ld=(-0.4, -0.9), tones=3)


def bandeirolas(c, x0, x1, y, queda=16, n=12, cores=("#e84a4a", "#f0d040", "#4a9ae8", "#58c878", "#f08ab8")):
    L = c.L
    xs = np.linspace(x0, x1, 40)
    ys = y + queda * (1 - ((xs - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
    L.fill(line(list(zip(xs, ys)), 1), hx("#5a4a3a"))
    for k in range(n):
        px = x0 + (x1 - x0) * (k + 0.5) / n
        py = y + queda * (1 - ((px - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
        L.paint(poly([(px - 6, py), (px + 6, py), (px, py + 13)]), hexa(cores[k % len(cores)]), ld=(-0.3, -1), tones=3)


def candeeiro_verde(c, x, yb, h=22, luz="#ffe8a0", cor="#2a7a4a"):
    L = c.L
    L.paint(ell(x, yb - 2, 8, 2.5), hx("#c8a850"), ld=(0, -1), tones=3)
    L.fill(line([(x, yb - 2), (x + 2, yb - h * 0.7)], 2), hx("#c8a850"))
    L.paint(poly([(x - 2, yb - h * 0.75), (x + 14, yb - h * 0.9), (x + 12, yb - h * 0.55), (x - 4, yb - h * 0.5)]), hexa(cor), ld=(-0.4, -0.9), tones=3)
    L.glow(x + 8, yb - h * 0.45, 28, hexa(luz), 0.45)
    c.ilumina(x + 8, yb - h * 0.5, 40, luz, 0.4, "PULSO", prof=30, tremor=0.1)


def poltrona(c, x, yb=GY, w=64, h=60, cor="#6a2a3a", madeira="#3a2418"):
    L = c.L
    b = hexa(cor)
    L.paint(rrect(x - w / 2, yb - h, x + w / 2, yb - 14, 10), b, ld=(-0.3, -0.9), tones=4)
    L.paint(rrect(x - w / 2 - 6, yb - h * 0.55, x - w / 2 + 12, yb - 6, 6), claro(b, 1.1), ld=(-0.5, -0.8), tones=3)
    L.paint(rrect(x + w / 2 - 12, yb - h * 0.55, x + w / 2 + 6, yb - 6, 6), claro(b, 1.1), ld=(-0.5, -0.8), tones=3)
    L.paint(rrect(x - w / 2 + 8, yb - h * 0.5, x + w / 2 - 8, yb - 6, 6), claro(b, 1.18), ld=(0, -1), tones=3)
    for dx in (-w / 2, w / 2 - 4):
        L.fill(rect(int(x + dx), int(yb - 6), int(x + dx + 4), int(yb)), hexa(madeira))
    for dx in (-8, 8):
        L.fill(ell(x + dx, yb - h * 0.72, 1.6), escuro(b, 0.5))


def calculadora_gigante(c, x, yb, w=44, h=54, cor="#3a3a44", tela="#9ae8b0"):
    L = c.L
    b = hexa(cor)
    L.paint(rrect(x - w / 2, yb - h, x + w / 2, yb, 4), b, ld=(-0.4, -0.9), tones=4)
    L.paint(rect(x - w / 2 + 4, yb - h + 4, x + w / 2 - 4, yb - h + 14), hexa(tela), ld=(0, -1), tones=3)
    L.fill(rect(int(x + w / 2 - 20), int(yb - h + 7), int(x + w / 2 - 8), int(yb - h + 9)), (30, 50, 40))
    cols = ["#e8e0d0", "#e8e0d0", "#e8a030"]
    for j in range(4):
        for i in range(3):
            L.paint(rect(x - w / 2 + 5 + i * (w - 10) / 3, yb - h + 18 + j * 8, x - w / 2 + 5 + i * (w - 10) / 3 + (w - 14) / 3, yb - h + 23 + j * 8), hexa(cols[i if i < 2 else 2] if j < 3 else "#d8503a"), ld=(0, -1), tones=3)
    L.glow(x, yb - h + 9, 18, hexa(tela), 0.2)


def calendario(c, x, y, w=36, h=48, cor="#f4ecd8", topo="#d83a3a"):
    L = c.L
    L.paint(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), hexa(cor), ld=(0, -1), tones=3)
    L.paint(rect(x - w / 2, y - h / 2, x + w / 2, y - h / 2 + 10), hexa(topo), ld=(0, -1), tones=3)
    for j in range(4):
        for i in range(5):
            L.fill(rect(int(x - w / 2 + 4 + i * 6), int(y - h / 2 + 15 + j * 7), int(x - w / 2 + 6 + i * 6), int(y - h / 2 + 17 + j * 7)), hx("#4a4a54"))
    L.fill(rect(int(x - w / 2 + 16), int(y - h / 2 + 22), int(x - w / 2 + 22), int(y - h / 2 + 24)), hx("#d83a3a"))


def bebedouro(c, x, yb=GY, h=60, cor="#d8e0e8", garrafao="#8ac8f0"):
    L = c.L
    L.paint(rrect(x - 12, yb - h * 0.62, x + 12, yb, 3), hexa(cor), ld=(-0.5, -0.8), tones=4)
    L.fill(rect(int(x - 5), int(yb - h * 0.45), int(x + 5), int(yb - h * 0.42)), hx("#4a4a54"))
    L.fill(rect(int(x - 6), int(yb - h * 0.38), int(x - 3), int(yb - h * 0.34)), hx("#3a6ad8")); L.fill(rect(int(x + 3), int(yb - h * 0.38), int(x + 6), int(yb - h * 0.34)), hx("#d83a3a"))
    L.paint(rrect(x - 10, yb - h, x + 10, yb - h * 0.62, 6), hexa(garrafao), ld=(-0.5, -0.8), tones=3)
    L.fill(rect(int(x - 5), int(yb - h * 0.95), int(x - 3), int(yb - h * 0.7)), hx("#e8f8ff"))


def maquina_venda(c, x, yb=GY, w=56, h=96, cor="#d83a3a", luz="#bfe8ff"):
    L = c.L
    b = hexa(cor)
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), b, ld=(-0.5, -0.8), tones=4)
    L.paint_v(rect(x - w / 2 + 4, yb - h + 6, x + w / 2 - 14, yb - 22), hexa(luz), escuro(hexa(luz), 0.6), dither=False)
    cols = ["#e8a030", "#58b858", "#4a8ad8", "#d83a8a", "#f4ecd8"]
    for j in range(5):
        for i in range(3):
            L.fill(rect(int(x - w / 2 + 6 + i * 11), int(yb - h + 10 + j * 13), int(x - w / 2 + 13 + i * 11), int(yb - h + 17 + j * 13)), hexa(cols[(i + j) % 5]))
    L.fill(rect(int(x + w / 2 - 10), int(yb - h + 10), int(x + w / 2 - 5), int(yb - h * 0.5)), hx("#2a2a34"))
    L.fill(rect(int(x - w / 2 + 6), int(yb - 18), int(x + w / 2 - 14), int(yb - 8)), hx("#1a1a22"))
    L.glow(x - 4, yb - h * 0.6, w * 0.8, hexa(luz), 0.3)
    c.ilumina(x - 4, yb - h * 0.6, w * 1.4, luz, 0.3, "PULSO", prof=40, tremor=0.2)


def microondas(c, x, yb, w=34, h=20, cor="#c8c8d0"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(cor), ld=(-0.4, -0.9), tones=3)
    L.paint(rect(x - w / 2 + 3, yb - h + 3, x + w / 2 - 12, yb - 3), hx("#2a2a34"), ld=(0, -1), tones=3)
    L.fill(rect(int(x + w / 2 - 8), int(yb - h + 4), int(x + w / 2 - 4), int(yb - h + 7)), hx("#58ff9a"))


def tabuleiro_xadrez(c, x, yb, w=150, h=26, c1="#e8e0d0", c2="#4a3a2a", n=8):
    """Tabuleiro gigante no piso (camada chao/meio)."""
    L = c.L
    cw = w / n; ch = h / 4
    for j in range(4):
        for i in range(n):
            col = hexa(c1) if (i + j) % 2 == 0 else hexa(c2)
            xa = x - w / 2 + i * cw; ya = yb - h + j * ch
            L.paint(rect(xa, ya, xa + cw, ya + ch), col, ld=(0, -1), tones=3)


def peca_xadrez(c, x, yb, h=46, cor="#e8e0d0", tipo="rei"):
    L = c.L
    b = hexa(cor)
    L.paint(ell(x, yb - 2, h * 0.28, 3), b, ld=(0, -1), tones=3)
    L.paint(poly([(x - h * 0.2, yb - 2), (x - h * 0.1, yb - h * 0.6), (x + h * 0.1, yb - h * 0.6), (x + h * 0.2, yb - 2)]), b, ld=(-0.8, -0.3), tones=4)
    L.paint(ell(x, yb - h * 0.68, h * 0.17), b, ld=(-0.4, -0.8), tones=4)
    if tipo == "rei":
        L.fill(rect(int(x - 1), int(yb - h), int(x + 1), int(yb - h * 0.82)), b); L.fill(rect(int(x - 4), int(yb - h * 0.93), int(x + 4), int(yb - h * 0.91)), b)
    elif tipo == "torre":
        L.paint(rect(x - h * 0.2, yb - h * 0.9, x + h * 0.2, yb - h * 0.62), b, ld=(-0.8, -0.3), tones=3)
        for dx in (-0.2, 0, 0.2):
            L.fill(rect(int(x + dx * h - 2), int(yb - h * 0.98), int(x + dx * h + 2), int(yb - h * 0.9)), b)


def pilha_papeis(c, x, yb, n=5, w=30, cor="#f4ecd8"):
    L = c.L
    for k in range(n):
        L.paint(rect(x - w / 2 + (k % 2) * 2, yb - (k + 1) * 3, x + w / 2 - (k % 3), yb - k * 3), hexa(cor) if k % 2 else claro(hexa(cor), 0.92), ld=(0, -1), tones=3)
    L.fill(rect(int(x - w / 2), int(yb - n * 3), int(x + w / 2), int(yb - n * 3)), hx("#9a9aa0"))
