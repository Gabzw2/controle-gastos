"""Rodada de capricho (cao/coruja): props de detalhe/historia, pisos e tapetes tematicos.  Mesma convencao do kit:
f(c, x, yb, ..., cor=None); `c` e o Ctx; cores via hexa(); luz via c.luz/c.fonte/c.ilumina.  Nada aqui mexe nos modulos comuns."""
from __future__ import annotations

import math

import numpy as np

import pix
from pix import ell, hx, line, noise, poly, rect, rrect
from kit import GY, hexa
from props_base import claro, escuro, K
from props_cao_coruja import bandeirolas


def _rng(seed):
    return np.random.default_rng(abs(int(seed)))


# =============================================================================================== desgaste / textura
def manchas(c, y0, y1, cor="#000000", n=8, seed=1, k=0.22, rx=(24, 70), ry=(8, 26), x0=0, x1=None):
    """Manchas suaves (umidade/sujeira/desgaste) sobre o que ja foi pintado."""
    L = c.L; r = _rng(seed); x1 = pix.W if x1 is None else x1
    solid = L.a > 128
    for _ in range(n):
        cx = r.uniform(x0, x1); cy = r.uniform(y0, y1)
        rxx = r.uniform(*rx); ryy = r.uniform(*ry)
        d = ((pix.XX - cx) / rxx) ** 2 + ((pix.YY - cy) / ryy) ** 2
        f = np.clip(1 - d, 0, 1) ** 1.5 * k * r.uniform(0.6, 1.2)
        m = solid & (f > 0.01)
        if m.any():
            L.shade_add(m, hexa(cor), f[m] if False else np.where(m, f, 0))
    return


def rachaduras(c, y0, y1, n=5, seed=1, cor="#10101a", x0=0, x1=None, comp=(14, 34)):
    L = c.L; r = _rng(seed); x1 = pix.W if x1 is None else x1
    for _ in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1)
        pts = [(x, y)]
        for _k in range(r.integers(3, 6)):
            x += r.uniform(-7, 7); y += r.uniform(4, comp[1] / 3)
            pts.append((x, y))
        L.fill(line(pts, 1) & (L.a > 128), hexa(cor))


def riscos_piso(c, y0=348, y1=446, n=50, seed=1, claro_="#ffffff", escuro_="#000000", k=0.14, x0=0, x1=None):
    """Riscos/arranhoes e poeira no piso (traços curtos claros e escuros)."""
    L = c.L; r = _rng(seed); x1 = pix.W if x1 is None else x1
    sol = L.a > 128
    for i in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1); w = r.uniform(5, 22)
        m = line([(x, y), (x + w, y + r.uniform(-1.5, 1.5))], 1) & sol
        L.shade_add(m, hexa(claro_ if i % 2 else escuro_), k * r.uniform(0.7, 1.6))
    return


def rodape_sombra(c, y=345, h=10, cor="#000000", k=0.35, x0=0, x1=None):
    """Sombra de contato da parede no piso / transicao (camada fundo ou chao)."""
    L = c.L; x1 = pix.W if x1 is None else x1
    for i in range(h):
        m = rect(x0, y + i, x1, y + i) & (L.a > 128)
        L.shade_add(m, hexa(cor), k * (1 - i / h) ** 1.6)


def pegadas(c, x0, x1, y, n=8, cor="#000000", k=0.28, seed=1, tam=3.4, zig=7):
    """Rastro de pegadas de cachorro (almofada + 4 dedos)."""
    L = c.L; sol = L.a > 128
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1); yy = y + (zig if i % 2 else -zig)
        m = ell(x, yy + 1, tam * 1.1, tam * 0.9)
        for dx, dy in ((-tam * 1.2, -tam * 1.2), (-tam * 0.4, -tam * 1.9), (tam * 0.4, -tam * 1.9), (tam * 1.2, -tam * 1.2)):
            m = m | ell(x + dx, yy + dy, tam * 0.42)
        L.shade_add(m & sol, hexa(cor), k)


def pegadas_pena(c, x0, x1, y, n=8, cor="#000000", k=0.25, zig=5):
    """Pegadas de ave (tres dedos em Y) - para coruja."""
    L = c.L; sol = L.a > 128
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1); yy = y + (zig if i % 2 else -zig)
        m = line([(x, yy), (x, yy - 5)], 1) | line([(x, yy), (x - 3, yy - 3)], 1) | line([(x, yy), (x + 3, yy - 3)], 1)
        L.shade_add(m & sol, hexa(cor), k)


# =============================================================================================== tapetes / pisos tematicos
def tapete_pegadas(c, y0=350, y1=420, x0=80, x1=944, cor="#2a3a6a", borda="#f08030", pata="#f4ecd8", faixa=None, passo=64, franjas=None, osso_=False):
    """Tapete com patinhas (e ossinhos) no lugar dos losangos genericos."""
    L = c.L
    L.paint(rect(x0, y0, x1, y1), hexa(cor), ld=(0, -1), tones=3, grain=0.25, seed=9)
    L.fill(rect(x0, y0, x1, y0 + 2), hexa(borda)); L.fill(rect(x0, y1 - 2, x1, y1), hexa(borda))
    if faixa:
        L.fill(rect(x0, y0 + 6, x1, y0 + 6), hexa(faixa)); L.fill(rect(x0, y1 - 7, x1, y1 - 7), hexa(faixa))
    cy = (y0 + y1) // 2
    pc = hexa(pata)
    for i, x in enumerate(range(x0 + 28, x1 - 14, passo)):
        if osso_ and i % 2:
            L.fill(line([(x - 9, cy), (x + 9, cy)], 3), pc)
            for sx in (-10, 10):
                L.fill(ell(x + sx, cy - 2, 3), pc); L.fill(ell(x + sx, cy + 2, 3), pc)
        else:
            yy = cy + (4 if i % 2 else -4)
            L.fill(ell(x, yy + 2, 6, 5), pc)
            for dx, dy in ((-7, -4), (-2.5, -8), (2.5, -8), (7, -4)):
                L.fill(ell(x + dx, yy + dy, 2.6), pc)
    if franjas:
        for x in range(x0, x1, 4):
            L.fill(rect(x, y0 - 4, x, y0 - 1), hexa(franjas)); L.fill(rect(x, y1 + 1, x, y1 + 4), hexa(franjas))


def tapete_trilho(c, y0=352, y1=412, x0=60, x1=964, cor="#3a2a22", listra="#c8a05a", listra2="#8a2a2a", passo=48, franjas="#c8b88a", centro=False):
    """Passadeira listrada (corredor de repartição/escritorio): listras longas e barra."""
    L = c.L
    L.paint(rect(x0, y0, x1, y1), hexa(cor), ld=(0, -1), tones=3, grain=0.3, seed=11)
    for dy, col in ((4, listra), (9, listra2), (y1 - y0 - 10, listra2), (y1 - y0 - 5, listra)):
        L.fill(rect(x0, y0 + dy, x1, y0 + dy + 1), hexa(col))
    cy = (y0 + y1) // 2
    if centro:
        for x in range(x0 + 10, x1 - 10, passo):
            L.fill(rect(x, cy - 1, x + passo // 2, cy + 1), hexa(listra2))
    if franjas:
        for x in range(x0, x1, 4):
            L.fill(rect(x, y0 - 3, x, y0 - 1), hexa(franjas)); L.fill(rect(x, y1 + 1, x, y1 + 3), hexa(franjas))


def tapete_xadrez(c, y0=352, y1=420, x0=60, x1=964, c1="#a83a3a", c2="#f4ecd8", tile=16):
    """Toalha/tapete xadrez de piquenique."""
    L = c.L
    L.fill(rect(x0, y0, x1, y1), hexa(c1))
    for iy, y in enumerate(range(y0, y1, tile)):
        for ix, x in enumerate(range(x0, x1, tile)):
            if (ix + iy) % 2:
                L.fill(rect(x, y, min(x + tile, x1), min(y + tile, y1)), hexa(c2))
    L.fill(rect(x0, y0, x1, y0 + 1), escuro(hexa(c1), 0.6)); L.fill(rect(x0, y1 - 1, x1, y1), escuro(hexa(c1), 0.6))


def tapete_circuito(c, y0=350, y1=420, x0=80, x1=944, cor="#1c2438", trilha="#58d8ff", borda="#f08030", seed=1):
    """Tapete/faixa de piso com trilhas de circuito luminosas (sci-fi)."""
    L = c.L; r = _rng(seed)
    L.paint(rect(x0, y0, x1, y1), hexa(cor), ld=(0, -1), tones=3)
    L.fill(rect(x0, y0, x1, y0 + 1), hexa(borda)); L.fill(rect(x0, y1 - 1, x1, y1), hexa(borda))
    for _ in range(14):
        x = r.uniform(x0 + 10, x1 - 60); y = r.uniform(y0 + 8, y1 - 8)
        pts = [(x, y), (x + r.uniform(14, 40), y), (x + r.uniform(40, 70), y + r.choice([-6, 6]))]
        L.fill(line(pts, 1), hexa(trilha)); L.fill(ell(pts[-1][0], pts[-1][1], 2), hexa(trilha))
        L.glow(pts[-1][0], pts[-1][1], 8, hexa(trilha), 0.12)


def piso_xadrez_gasto(c, y0=350, c1="#e8e0d0", c2="#4a4a54", tile=44, haze=None):
    """Piso xadrez baixo (so um faixa) com desgaste."""
    L = c.L
    for iy, y in enumerate(range(y0, 448, 16)):
        for ix, x in enumerate(range(-tile if iy % 2 else 0, pix.W, tile)):
            L.fill(rect(x, y, x + tile, y + 16), hexa(c1) if (ix + iy) % 2 else hexa(c2))


# =============================================================================================== parede: cartazes, avisos, fios
def cartaz(c, x, y, w=30, h=40, cor="#f4ecd8", tipo="texto", acento="#d83a3a", seed=0):
    """Cartaz/aviso na parede: texto (linhas), grafico, pata, estrela, listras."""
    L = c.L; r = _rng(seed + int(x))
    L.paint(rect(x, y, x + w, y + h), hexa(cor), ld=(-0.4, -0.9), tones=3)
    L.fill(rect(x, y, x + w, y), escuro(hexa(cor), 0.6)); L.fill(rect(x, y + h, x + w, y + h), escuro(hexa(cor), 0.6))
    L.fill(ell(x + w / 2, y + 2, 1.4), hexa(acento))   # tachinha
    t = escuro(hexa(cor), 0.5)
    if tipo == "texto":
        L.fill(rect(x + 4, y + 7, x + w - 4, y + 9), hexa(acento))
        for i in range(int((h - 16) / 4)):
            L.fill(rect(x + 4, y + 13 + i * 4, x + 4 + int(r.uniform(w * 0.4, w - 8)), y + 13 + i * 4), t)
    elif tipo == "grafico":
        for i in range(5):
            hh = int(r.uniform(4, h * 0.5)); L.fill(rect(x + 4 + i * 5, y + h - 5 - hh, x + 6 + i * 5, y + h - 5), hexa(acento))
        L.fill(line([(x + 3, y + h - 5), (x + w - 3, y + h - 5)], 1), t)
    elif tipo == "pata":
        L.fill(ell(x + w / 2, y + h / 2 + 4, 7, 6), hexa(acento))
        for dx, dy in ((-8, -3), (-3, -8), (3, -8), (8, -3)):
            L.fill(ell(x + w / 2 + dx, y + h / 2 + dy, 2.7), hexa(acento))
    elif tipo == "estrela":
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5; rr = 9 if i % 2 == 0 else 4
            pts.append((x + w / 2 + math.cos(a) * rr, y + h / 2 + math.sin(a) * rr))
        L.fill(poly(pts), hexa(acento))
    elif tipo == "listras":
        for i in range(4):
            L.fill(rect(x + 3, y + 6 + i * 7, x + w - 3, y + 9 + i * 7), hexa(acento) if i % 2 == 0 else t)


def post_its(c, x, y, n=5, seed=0, cores=("#ffe45a", "#ff9ac8", "#8ae8ff", "#a8ff8a"), w=9):
    L = c.L; r = _rng(seed + int(x))
    for i in range(n):
        px = x + (i % 3) * (w + 3) + r.uniform(-1, 1); py = y + (i // 3) * (w + 3) + r.uniform(-1, 1)
        L.paint(rect(px, py, px + w, py + w), hexa(cores[i % len(cores)]), ld=(-0.3, -1), tones=2)
        L.fill(rect(int(px) + 2, int(py) + 3, int(px) + w - 2, int(py) + 3), hx("#6a5a3a"))
        L.fill(rect(int(px) + 2, int(py) + 6, int(px) + w - 4, int(py) + 6), hx("#6a5a3a"))


def fiacao(c, x0, x1, y, queda=14, cor="#1c2030", espessura=2, n=1, seed=0):
    L = c.L; r = _rng(seed)
    for j in range(n):
        xa = x0 + r.uniform(-6, 6); xb = x1 + r.uniform(-6, 6); q = queda * r.uniform(0.7, 1.3)
        pts = [(xa + (xb - xa) * t / 16, y + j * 5 + q * math.sin(math.pi * t / 16)) for t in range(17)]
        L.fill(line(pts, espessura), hexa(cor))


def tubo_horizontal(c, y, x0=0, x1=None, esp=8, cor="#6a7288", junta=90):
    L = c.L; x1 = pix.W if x1 is None else x1
    L.paint(rect(x0, y, x1, y + esp), hexa(cor), ld=(0, -1), tones=4)
    for x in range(int(x0) + 30, int(x1), junta):
        L.paint(rect(x, y - 2, x + 6, y + esp + 2), claro(hexa(cor), 0.85), ld=(-1, 0), tones=3)


def placa_nome(c, x, y, w=60, h=14, cor="#c8a85a", texto="#2a1a10", seed=0):
    L = c.L
    L.paint(rect(x, y, x + w, y + h), hexa(cor), ld=(0, -1), tones=3)
    r = _rng(seed + int(x))
    xx = x + 4
    while xx < x + w - 6:
        ww = int(r.uniform(3, 8)); L.fill(rect(xx, y + h // 2 - 1, xx + ww, y + h // 2 + (1 if h < 10 else h // 2 - 4)), hexa(texto)); xx += ww + 3


def quadro_fotos(c, x, y, n=3, cor="#6a4a30", seed=0, tema="cao"):
    """Galeria de retratos pequenos (cachorro/coruja) alinhada."""
    L = c.L; r = _rng(seed + int(x))
    for i in range(n):
        w = int(r.uniform(18, 28)); h = int(r.uniform(20, 30)); px = x + i * 34; py = y + int(r.uniform(-4, 6))
        L.paint(rect(px, py, px + w, py + h), hexa(cor), ld=(-0.4, -0.9), tones=3)
        L.fill(rect(px + 2, py + 2, px + w - 2, py + h - 2), hexa(("#c8b090", "#90b0c8", "#b0c890")[i % 3]))
        L.fill(ell(px + w / 2, py + h * 0.55, w * 0.22, h * 0.24), hexa("#4a3a2a"))
        if tema == "cao":
            L.fill(poly([(px + w / 2 - 5, py + h * 0.5), (px + w / 2 - 7, py + h * 0.2), (px + w / 2 - 2, py + h * 0.4)]), hexa("#4a3a2a"))
            L.fill(poly([(px + w / 2 + 5, py + h * 0.5), (px + w / 2 + 7, py + h * 0.2), (px + w / 2 + 2, py + h * 0.4)]), hexa("#4a3a2a"))
        else:
            L.fill(ell(px + w / 2 - 3, py + h * 0.5, 2), hexa("#ffe08a")); L.fill(ell(px + w / 2 + 3, py + h * 0.5, 2), hexa("#ffe08a"))


# =============================================================================================== objetos pequenos de historia (meio)
def caneca(c, x, yb, cor="#d8503a", vapor=False, r=5):
    L = c.L; b = hexa(cor)
    L.paint(rect(x - r, yb - r * 1.5, x + r, yb), b, ld=(-0.7, -0.4), tones=3)
    L.fill(ell(x + r + 2, yb - r * 0.75, 3, 3.6) & ~ell(x + r + 2, yb - r * 0.75, 1.6, 2.2), b)
    L.fill(rect(x - r + 1, yb - r * 1.5, x + r - 1, yb - r * 1.5 + 1), hx("#4a2a18"))


def caixa_papelao(c, x, yb, w=34, h=24, cor="#b8905a", fita="#e8d8a8", seed=0):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(cor), ld=(-0.5, -0.7), tones=4, grain=0.2, seed=seed + int(x))
    L.fill(rect(int(x - 3), int(yb - h), int(x + 3), int(yb)), hexa(fita))
    L.fill(rect(int(x - w / 2), int(yb - h), int(x + w / 2), int(yb - h)), claro(hexa(cor), 1.3))


def pilha_caixas(c, x, yb, n=3, w=36, h=22, cor="#b8905a", seed=0):
    for i in range(n):
        ww = w - i * 4 + (i % 2) * 3
        caixa_papelao(c, x + ((i * 5) % 7) - 3, yb - i * h, ww, h, cor if i % 2 == 0 else "#a07a48", seed=seed + i)


def lata(c, x, yb, h=12, cor="#c83a3a", r=4):
    L = c.L
    L.paint(rect(x - r, yb - h, x + r, yb), hexa(cor), ld=(-1, 0), tones=3)
    L.fill(rect(int(x - r), int(yb - h * 0.6), int(x + r), int(yb - h * 0.4)), hx("#f4ecd8"))
    L.fill(ell(x, yb - h, r, 1.5), hx("#c8ccd4"))


def moedas_chao(c, x, yb, n=6, seed=0, cor="#e8c040"):
    L = c.L; r = _rng(seed + int(x))
    for i in range(n):
        px = x + r.uniform(-14, 14); py = yb + r.uniform(-2, 3)
        L.fill(ell(px, py, 3, 1.5), hexa(cor)); L.fill(ell(px, py - 0.5, 1.6, 0.8), claro(hexa(cor), 1.4))


def livros_chao(c, x, yb, n=3, seed=0, cores=("#8a2a2a", "#2a5a8a", "#3a7a4a", "#8a6a2a")):
    L = c.L; r = _rng(seed + int(x)); yy = yb
    for i in range(n):
        w = int(r.uniform(18, 28)); h = int(r.uniform(4, 6))
        L.paint(rect(x - w / 2 + r.uniform(-3, 3), yy - h, x + w / 2, yy), hexa(cores[i % len(cores)]), ld=(0, -1), tones=3)
        L.fill(rect(int(x - w / 2 + 2), int(yy - h + 1), int(x + w / 2 - 1), int(yy - h + 1)), hx("#f4ecd8"))
        yy -= h


def bola_ten(c, x, yb, r=5, cor="#c8e84a"):
    L = c.L
    L.paint(ell(x, yb - r, r), hexa(cor), ld=(-0.5, -0.8), tones=3)
    L.fill(line([(x - r * 0.6, yb - r * 1.4), (x, yb - r * 0.6), (x + r * 0.6, yb - r * 1.4)], 1), hx("#f4f4e8"))


def corda_brinquedo(c, x, yb, w=26, cor="#e8503a", cor2="#f4ecd8"):
    L = c.L
    for i in range(6):
        L.fill(line([(x - w / 2 + i * w / 6, yb - 2), (x - w / 2 + (i + 1) * w / 6, yb - 3 - (i % 2) * 2)], 3), hexa(cor if i % 2 == 0 else cor2))
    for sx in (-1, 1):
        L.fill(ell(x + sx * (w / 2 + 3), yb - 3, 3.4), hexa(cor2))


def chinelo(c, x, yb, cor="#6a8ad8", ang=0):
    L = c.L
    L.paint(ell(x, yb - 2, 9, 3), hexa(cor), ld=(0, -1), tones=3)
    L.fill(ell(x - 2, yb - 4, 4, 2.4), claro(hexa(cor), 1.3))


def pote_comida_cao(c, x, yb, cor="#c83a3a"):
    L = c.L
    L.paint(poly([(x - 9, yb - 7), (x + 9, yb - 7), (x + 7, yb), (x - 7, yb)]), hexa(cor), ld=(-0.5, -0.5), tones=3)
    L.fill(ell(x, yb - 7, 8, 2), hx("#a8683a"))


def colar_pendurado(c, x, y, cor="#d83a3a", ouro="#e8c040"):
    L = c.L
    pts = [(x - 10 + t, y + 8 * math.sin(math.pi * t / 20)) for t in range(0, 21, 2)]
    L.fill(line(pts, 2), hexa(cor))
    L.fill(ell(x, y + 10, 3.5), hexa(ouro))


def vaso_flor_pequeno(c, x, yb, h=16, vaso="#c8703a", flor="#ff7aa8", haste="#3a8a4a"):
    L = c.L
    L.paint(poly([(x - 5, yb - 8), (x + 5, yb - 8), (x + 3, yb), (x - 3, yb)]), hexa(vaso), ld=(-0.6, -0.5), tones=3)
    L.fill(line([(x, yb - 8), (x, yb - h)], 1), hexa(haste))
    L.fill(ell(x, yb - h, 3), hexa(flor)); L.fill(ell(x, yb - h, 1.2), hx("#ffe85a"))


def teia_canto(c, x, y, lado=1, tam=26, cor="#d8d8e8", k=0.4):
    L = c.L
    pts = [(x + lado * i * tam / 3, y) for i in range(4)] + [(x, y + i * tam / 3) for i in range(4)]
    for p in pts:
        L.fill(line([(x, y), p], 1), hexa(cor), 150)
    for rr in (0.4, 0.7, 1.0):
        L.fill(line([(x + lado * tam * rr, y), (x + lado * tam * rr * 0.45, y + tam * rr * 0.45), (x, y + tam * rr)], 1), hexa(cor), 130)


def pena(c, x, y, ang=0.4, w=18, cor="#b89868", cor2="#f4ecd8"):
    L = c.L
    dx = math.cos(ang) * w; dy = math.sin(ang) * w
    L.fill(line([(x, y), (x + dx, y + dy)], 1), hexa(cor2))
    L.fill(poly([(x, y), (x + dx * 0.5 - dy * 0.22, y + dy * 0.5 + dx * 0.22), (x + dx, y + dy), (x + dx * 0.5 + dy * 0.22, y + dy * 0.5 - dx * 0.22)]), hexa(cor))


def tinteiro_pena(c, x, yb, cor="#2a2a4a"):
    L = c.L
    L.paint(poly([(x - 5, yb - 7), (x + 5, yb - 7), (x + 6, yb), (x - 6, yb)]), hexa(cor), ld=(-0.6, -0.5), tones=3)
    pena(c, x + 2, yb - 8, ang=-1.15, w=22, cor="#e8e0d0", cor2="#a89878")


def lampada_pendente(c, x, y0, y, cor="#ffe8b0", abajur="#3a6a4a", raio=90, forca=0.45, fio="#1c1c24", tipo="PULSO"):
    """Lampada pendente com fio, abajur e luz registrada (luz + fonte)."""
    L = c.L
    L.fill(rect(int(x), int(y0), int(x), int(y)), hexa(fio))
    L.paint(poly([(x - 4, y), (x + 4, y), (x + 15, y + 12), (x - 15, y + 12)]), hexa(abajur), ld=(-0.4, -0.9), tones=3)
    L.fill(ell(x, y + 12, 8, 2), hexa(cor))
    c.ilumina(x, y + 14, raio, cor, forca, tipo, prof=40, glow=0.35)


def janela_luz_chao(c, x, y, w=46, h=70, cor="#ffe8b0", k=0.22):
    """Retangulo de luz projetado no piso (alem da janela) - para chao/meio."""
    L = c.L
    pts = [(x, y), (x + w, y), (x + w + 20, y + h), (x - 10, y + h)]
    L.shaft(pts, hexa(cor), k=k, soft=2)


def feixe_janela(c, x0, y0, x1, y1, bx, by, cor="#fff0c0", k=0.2):
    """Feixe inclinado saindo de uma janela (fundo)."""
    c.L.shaft([(x0, y0), (x1, y0), (bx + (x1 - x0), by), (bx, by)], hexa(cor), k=k, soft=4)


def poeira_luz(c, x, y, w, h, n=18, seed=0, cor="#fff4d0"):
    """Graos de poeira assados na luz (pontos pequenos)."""
    L = c.L; r = _rng(seed + int(x))
    for _ in range(n):
        px = x + r.uniform(0, w); py = y + r.uniform(0, h)
        L.glow(px, py, 2.6, hexa(cor), r.uniform(0.25, 0.6))


# =============================================================================================== aplicacao dos extras por ambiente
def aplicar(ambientes, extras):
    """extras: {amb: dict(fundo=f, chao=f, meio=f, frente=f, longe=f)}.  fundo/chao/frente/longe rodam DEPOIS da camada original;
    meio roda ANTES (o contorno final da camada original tambem pega os extras)."""
    for nome, d in extras.items():
        a = ambientes[nome]
        for camada, f in d.items():
            orig = getattr(a, camada)
            if camada == "meio":
                setattr(a, camada, (lambda o, g: (lambda c: (g(c), o(c))[1]))(orig, f))
            else:
                setattr(a, camada, (lambda o, g: (lambda c: (o(c), g(c))[1]))(orig, f))


# =============================================================================================== moldura de frente extra (camada frente 1280; fora de x ~300..724 -> em mundo 224..966 nao cobre)
def frente_pendentes(c, kind="cabos", seed=1, cor="#0c1020", cor2="#1a2238", luz="#58d8ff", n=6, lados=True):
    """Itens pendurados nos cantos superiores (cabos, vinhas, estrelas, bandeirolas, lampioes, cristais) e touceiras nos cantos baixos."""
    L = c.L; r = _rng(seed); a = hexa(cor); b = hexa(cor2)
    xs = list(r.uniform(10, 230, n // 2)) + list(r.uniform(1050, 1270, n - n // 2)) if lados else list(r.uniform(20, 1260, n))
    for x in xs:
        comp = r.uniform(40, 130)
        if kind == "cabos":
            pts = [(x + 5 * math.sin(i / 3.0), -4 + i * comp / 12) for i in range(13)]
            L.fill(line(pts, 3), a)
            L.paint(rect(x - 4, comp - 2, x + 4, comp + 8), b, ld=(-1, 0), tones=3)
            L.glow(x, comp + 9, 4, hexa(luz), 0.35)
        elif kind == "vinhas":
            pts = [(x + 6 * math.sin(i / 2.5), -4 + i * comp / 12) for i in range(13)]
            L.fill(line(pts, 2), a)
            for i in range(2, 13, 2):
                px, py = pts[i]
                L.paint(ell(px + (8 if i % 4 else -8), py, 9, 4), a if i % 4 else b, ld=(0, -1), tones=3)
        elif kind == "estrelas":
            L.fill(line([(x, -4), (x, comp)], 1), a)
            pts = []
            for i in range(10):
                ang = -math.pi / 2 + i * math.pi / 5; rr = 11 if i % 2 == 0 else 5
                pts.append((x + math.cos(ang) * rr, comp + 10 + math.sin(ang) * rr))
            L.paint(poly(pts), b, ld=(-0.4, -0.8), tones=3)
            L.glow(x, comp + 10, 9, hexa(luz), 0.3)
        elif kind == "lampioes":
            L.fill(line([(x, -4), (x, comp * 0.7)], 1), a)
            L.paint(ell(x, comp * 0.7 + 14, 11, 15), b, ld=(-0.4, -0.8), tones=3)
            L.glow(x, comp * 0.7 + 14, 12, hexa(luz), 0.35)
        elif kind == "bandeirolas":
            xe = x + r.uniform(60, 140)
            for i in range(7):
                px = x + (xe - x) * i / 6; py = 4 + 16 * math.sin(math.pi * i / 6) + 6
                L.paint(poly([(px - 7, py), (px + 7, py), (px, py + 16)]), a if i % 2 else b, ld=(0, -1), tones=3)
        elif kind == "cristais":
            L.paint(poly([(x - 12, -4), (x, comp), (x + 12, -4)]), b, ld=(-0.6, -0.7), tones=3)
            L.glow(x, comp * 0.6, 14, hexa(luz), 0.25)
        elif kind == "estalactites":
            L.paint(poly([(x - 14, -4), (x, comp * 0.9), (x + 14, -4)]), a, ld=(-0.6, -0.7), tones=3)
    # touceiras nos cantos baixos
    ta = a if kind in ("vinhas", "estalactites", "cristais") else escuro(a, 0.28)
    for x0, sgn in ((0, 1), (1280, -1)):
        for _ in range(4):
            px = x0 + sgn * r.uniform(0, 120); py = r.uniform(424, 458)
            L.paint(ell(px, py, r.uniform(18, 40), r.uniform(8, 18)), ta, ld=(0, -1), tones=3)


# =============================================================================================== bairro brasileiro (caramelo)
def poste_fios(c, x, yb, h=150, cor="#6a5a48", fios_a=None, fios_b=None, trafo=True):
    """Poste de concreto/madeira com cruzeta, isoladores, transformador e fios caindo para os lados."""
    L = c.L
    L.paint(rect(x - 3, yb - h, x + 3, yb), hexa(cor), ld=(-1, 0), tones=3)
    L.paint(rect(x - 22, yb - h + 8, x + 22, yb - h + 12), hexa(cor), ld=(0, -1), tones=3)
    L.paint(rect(x - 16, yb - h + 24, x + 16, yb - h + 27), hexa(cor), ld=(0, -1), tones=3)
    for dx in (-18, -8, 8, 18):
        L.fill(rect(int(x + dx - 1), int(yb - h + 3), int(x + dx + 1), int(yb - h + 8)), hx("#8a9aa8"))
    if trafo:
        L.paint(rrect(x + 4, yb - h + 34, x + 18, yb - h + 56, 2), hx("#7a8a98"), ld=(-0.6, -0.5), tones=3)
    for (xa, ya, xb, yb2) in (fios_a or []):
        pts = [(xa + (xb - xa) * t / 14, ya + (yb2 - ya) * t / 14 + 8 * math.sin(math.pi * t / 14)) for t in range(15)]
        L.fill(line(pts, 1), hx("#14141c"))
    return


def mural_grafite(c, x0, y0, x1, y1, seed=1, cores=("#e8503a", "#f0c040", "#3a9ad8", "#5ac878", "#f08ab8", "#ffffff")):
    """Muro com grafite colorido (formas geometricas / patinhas / estrela)."""
    L = c.L; r = _rng(seed)
    for _ in range(9):
        cx = r.uniform(x0 + 14, x1 - 14); cy = r.uniform(y0 + 10, y1 - 10); col = hexa(cores[int(r.integers(0, len(cores)))])
        k = r.integers(0, 3)
        rr = r.uniform(7, 16)
        if k == 0:
            L.fill(ell(cx, cy, rr, rr * 0.7), col)
        elif k == 1:
            L.fill(poly([(cx - rr, cy + rr * 0.7), (cx, cy - rr), (cx + rr, cy + rr * 0.7)]), col)
        else:
            L.fill(line([(cx - rr, cy), (cx, cy - rr * 0.4), (cx + rr, cy)], 3), col)
    # patinha grande
    px, py = (x0 + x1) / 2, (y0 + y1) / 2 + 4
    L.fill(ell(px, py + 4, 10, 8), hx("#2a1c28"))
    for dx, dy in ((-11, -5), (-4, -12), (4, -12), (11, -5)):
        L.fill(ell(px + dx, py + dy, 3.6), hx("#2a1c28"))


def carrinho_picole(c, x, yb, w=70, h=70, cor="#f4ecd8", guarda="#e8503a"):
    """Carrinho de picole/pipoca com guarda-sol listrado."""
    L = c.L
    L.paint(rrect(x - w / 2, yb - 34, x + w / 2, yb - 8, 3), hexa(cor), ld=(-0.4, -0.9), tones=3)
    L.fill(rect(int(x - w / 2), int(yb - 22), int(x + w / 2), int(yb - 20)), hexa(guarda))
    for sx in (-w / 3, w / 3):
        L.paint(ell(x + sx, yb - 5, 6), hx("#2a2a30"), ld=(-0.4, -0.8), tones=3)
        L.fill(ell(x + sx, yb - 5, 2), hx("#aab0bc"))
    L.fill(line([(x - w / 2, yb - 22), (x - w / 2 - 12, yb - 30)], 2), hx("#6a5a48"))
    L.fill(rect(int(x - 1), int(yb - h), int(x + 1), int(yb - 34)), hx("#6a5a48"))
    for i in range(8):
        a0 = math.pi + i * math.pi / 8; a1 = a0 + math.pi / 8
        L.paint(poly([(x, yb - h - 4), (x + math.cos(a0) * w * 0.7, yb - h + 12 + math.sin(a0) * 18), (x + math.cos(a1) * w * 0.7, yb - h + 12 + math.sin(a1) * 18)]),
                hexa(guarda) if i % 2 else hx("#f4ecd8"), ld=(0, -1), tones=3)
    for i, col in enumerate(("#ff7ab0", "#ffd05a", "#5ad8ff")):
        L.fill(rect(int(x - 18 + i * 14), int(yb - 40), int(x - 14 + i * 14), int(yb - 34)), hexa(col))


def sacos_graos(c, x, yb, n=3, w=26, h=30, cor="#d8c8a0", cor2="#a88a58"):
    L = c.L
    for i in range(n):
        px = x + i * (w - 4) - (n - 1) * (w - 4) / 2
        L.paint(rrect(px - w / 2, yb - h, px + w / 2, yb, 5), hexa(cor if i % 2 == 0 else cor2), ld=(-0.5, -0.6), tones=3, grain=0.2, seed=int(px))
        L.fill(rect(int(px - 5), int(yb - h * 0.7), int(px + 5), int(yb - h * 0.45)), hx("#d83a3a"))
        L.fill(line([(px - w / 2 + 3, yb - h + 1), (px + w / 2 - 3, yb - h + 1)], 2), claro(hexa(cor), 0.85))


def festa_junina(c, x0, x1, y, queda=20, seed=0):
    """Bandeirolas coloridas (estilo festa junina) em duas fileiras."""
    bandeirolas(c, x0, x1, y, queda, 16)
    bandeirolas(c, x0 + 20, x1 - 20, y + 10, queda - 6, 13)


def tufos(c, y0, y1, n=40, cor="#2a6a2a", flor=None, seed=1, x0=0, x1=None, h=(4, 9), evitar=None):
    """Tufos de grama/ervas (e flores opcionais) espalhados; evitar=(xa, xb) deixa uma faixa livre."""
    L = c.L; r = _rng(seed); x1 = pix.W if x1 is None else x1
    for _ in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1)
        if evitar and evitar[0] < x < evitar[1]:
            continue
        hh = r.uniform(*h)
        for dx in (-2, 0, 2):
            L.fill(line([(x + dx * 0.6, y), (x + dx * 1.6, y - hh * (0.7 if dx else 1.0))], 1), hexa(cor) if dx else claro(hexa(cor), 1.25))
        if flor and r.random() < 0.35:
            L.fill(ell(x + 3, y - hh, 1.8), hexa(flor[int(r.integers(0, len(flor)))]))




# =============================================================================================== delegacia / fiscalizacao
def fita_isolamento(c, x0, x1, y, queda=6, esp=5):
    """Fita zebrada amarela/preta esticada entre dois pontos."""
    L = c.L
    pts = [(x0 + (x1 - x0) * t / 20, y + queda * math.sin(math.pi * t / 20)) for t in range(21)]
    L.fill(line(pts, esp), hx("#f0c030"))
    for i in range(0, 20, 2):
        a = pts[i]; b = pts[i + 1]
        L.fill(line([(a[0] - 2, a[1] + esp / 2), (b[0] + 2, b[1] - esp / 2)], 2), hx("#1c1c24"))


def algemas(c, x, yb, cor="#aab0bc"):
    L = c.L
    for sx in (-6, 6):
        L.fill(ell(x + sx, yb - 5, 5, 5) & ~ell(x + sx, yb - 5, 3, 3), hexa(cor))
    L.fill(line([(x - 2, yb - 5), (x + 2, yb - 5)], 1), hexa(cor))


def quepe(c, x, yb, cor="#1c2a4a", dourado="#f0c040"):
    L = c.L
    L.paint(ell(x, yb - 6, 12, 5), hexa(cor), ld=(-0.3, -0.9), tones=3)
    L.paint(rect(x - 11, yb - 8, x + 11, yb - 4), hexa(cor), ld=(0, -1), tones=3)
    L.fill(rect(int(x - 11), int(yb - 6), int(x + 11), int(yb - 5)), hexa(dourado))
    L.fill(ell(x, yb - 6, 2.2), hexa(dourado))


def megafone(c, x, yb, cor="#e8e8ee"):
    L = c.L
    L.paint(poly([(x - 10, yb - 10), (x + 8, yb - 16), (x + 8, yb - 2), (x - 10, yb - 6)]), hexa(cor), ld=(-0.4, -0.9), tones=3)
    L.fill(rect(int(x - 14), int(yb - 11), int(x - 9), int(yb - 5)), hx("#d83a3a"))


def pneus(c, x, yb, n=3, r=11, cor="#26262e"):
    L = c.L
    for i in range(n):
        px = x + (i - (n - 1) / 2) * (r * 1.9)
        L.paint(ell(px, yb - r, r, r) & ~ell(px, yb - r, r * 0.45, r * 0.45), hexa(cor), ld=(-0.5, -0.8), tones=3)
        L.fill(ell(px, yb - r, r * 0.45, r * 0.45), hx("#0a0a10"))


# =============================================================================================== cozinha / restaurante
def faca_bloco(c, x, yb, cor="#6a4a2c"):
    L = c.L
    L.paint(poly([(x - 8, yb), (x + 8, yb), (x + 8, yb - 18), (x - 8, yb - 24)]), hexa(cor), ld=(-0.4, -0.7), tones=3)
    for dx in (-4, 0, 4):
        L.fill(rect(int(x + dx - 1), int(yb - 26), int(x + dx + 1), int(yb - 20)), hx("#2a1a10"))


def pote_tempero(c, x, yb, cor="#d8503a", tampa="#f4ecd8", h=14):
    L = c.L
    L.paint(rrect(x - 5, yb - h, x + 5, yb, 2), hexa(cor), ld=(-0.6, -0.5), tones=3)
    L.fill(rect(int(x - 5), int(yb - h - 3), int(x + 5), int(yb - h)), hexa(tampa))
    L.fill(rect(int(x - 3), int(yb - h * 0.6), int(x + 3), int(yb - h * 0.35)), hx("#f4ecd8"))


def trapos_pendurados(c, x, y, w=60, cores=("#f4ecd8", "#d83a3a", "#3a78b8")):
    L = c.L
    L.fill(line([(x, y), (x + w, y)], 2), hx("#aab0bc"))
    for i, col in enumerate(cores):
        px = x + 8 + i * (w - 16) / max(1, len(cores) - 1)
        L.paint(rect(px - 6, y, px + 6, y + 22), hexa(col), ld=(-0.5, -0.9), tones=3)
        L.fill(rect(int(px - 6), int(y + 8), int(px + 6), int(y + 10)), hx("#ffffff"))


def tabua_pao_cesta(c, x, yb, w=34, cor="#a8783a"):
    L = c.L
    L.paint(poly([(x - w / 2, yb - 12), (x + w / 2, yb - 12), (x + w / 2 - 4, yb), (x - w / 2 + 4, yb)]), hexa(cor), ld=(-0.4, -0.7), tones=3, grain=0.3, seed=int(x))
    for k in range(3):
        L.paint(ell(x - 8 + k * 8, yb - 14, 6, 4), hx("#e0b070"), ld=(-0.4, -0.9), tones=3)


# =============================================================================================== bolsa / golfe
def estatua_touro(c, x, yb, s=1.0, cor="#d8b050", base="#3a3a44"):
    """Touro de bronze (mercado em alta) sobre base."""
    L = c.L; b = hexa(cor)
    L.paint(rect(x - 34 * s, yb - 10 * s, x + 34 * s, yb), hexa(base), ld=(0, -1), tones=3)
    L.paint(ell(x, yb - 30 * s, 26 * s, 14 * s), b, ld=(-0.5, -0.8), tones=4)
    L.paint(ell(x - 24 * s, yb - 36 * s, 11 * s, 10 * s), b, ld=(-0.5, -0.8), tones=4)
    L.fill(poly([(x - 30 * s, yb - 44 * s), (x - 38 * s, yb - 54 * s), (x - 27 * s, yb - 46 * s)]), claro(b, 1.3))
    L.fill(poly([(x - 20 * s, yb - 44 * s), (x - 12 * s, yb - 54 * s), (x - 17 * s, yb - 44 * s)]), claro(b, 1.3))
    for dx in (-16, -8, 10, 20):
        L.paint(rect(x + (dx - 3) * s, yb - 24 * s, x + (dx + 3) * s, yb - 10 * s), escuro(b, 0.85), ld=(-1, 0), tones=3)
    L.fill(line([(x + 26 * s, yb - 34 * s), (x + 36 * s, yb - 22 * s)], 2), escuro(b, 0.8))


def saco_golfe(c, x, yb, cor="#2a4a8a"):
    L = c.L
    L.paint(rrect(x - 7, yb - 34, x + 7, yb, 3), hexa(cor), ld=(-0.6, -0.4), tones=3)
    L.fill(rect(int(x - 7), int(yb - 20), int(x + 7), int(yb - 18)), hx("#f4ecd8"))
    for i, dx in enumerate((-4, 0, 4)):
        L.fill(line([(x + dx, yb - 34), (x + dx * 1.6, yb - 52)], 1), hx("#aab0bc"))
        L.fill(ell(x + dx * 1.6, yb - 52, 2.4), hexa(("#d83a3a", "#f0c040", "#3a8ad8")[i]))


def buraco_golfe(c, x, y, rx=9, ry=3):
    L = c.L
    L.fill(ell(x, y, rx + 2, ry + 1), hx("#5a8a3a")); L.fill(ell(x, y, rx, ry), hx("#10180c"))


def cachoeira_larga(c, x, y0, y1, w=84, cor="#e8f8ff", cor2="#4a9ad0", pedra="#4a4a58", degraus=3, seed=1):
    """Cachoeira larga em degraus: paredao de pedra nas laterais, cortinas de agua, espuma e nevoa na base."""
    L = c.L; r = _rng(seed)
    # paredao de rocha atras
    L.paint(poly([(x - w * 0.9, y1), (x - w * 0.6, y0 - 6), (x + w * 0.6, y0 - 6), (x + w * 0.9, y1)]), hexa(pedra), ld=(-0.5, -0.8), tones=4, grain=0.4, seed=seed + 3)
    h = (y1 - y0) / degraus
    for i in range(degraus):
        ya = y0 + i * h; yb = ya + h
        ww = w * (0.55 + 0.17 * i)
        m = rect(x - ww / 2, ya, x + ww / 2, yb)
        L.paint_v(m, hexa(cor2), hexa(cor), y0=int(ya), y1=int(yb))
        for k in range(int(ww / 3)):
            xx = x - ww / 2 + 2 + k * 3
            L.fill(line([(xx, ya + r.integers(0, 8)), (xx, yb - r.integers(0, 6))], 1), (255, 255, 255))
        # borda de pedra (degrau)
        L.paint(rect(x - ww / 2 - 6, yb - 2, x + ww / 2 + 6, yb + 4), hexa(pedra), ld=(0, -1), tones=3)
        for k in range(6):
            L.fill(ell(x + r.uniform(-ww * 0.5, ww * 0.5), yb + 1, r.uniform(4, 9), 2.6), (244, 252, 255))
        L.glow(x, yb, ww * 0.9, hexa(cor), 0.12, ry=10)
    L.glow(x, y1, w * 1.4, hexa(cor), 0.28, ry=18)
    for k in range(10):
        L.fill(ell(x + r.uniform(-w * 0.8, w * 0.8), y1 + r.uniform(-3, 4), r.uniform(5, 11), 3), (240, 250, 255))


# =============================================================================================== terrenos limpos (sem ruido de grao)
def terreno_suave(c, topo="#6a5aa0", base="#2a1e5a", seed=6, amp=8, rim=None, escala=26, y0=None, haze=None):
    """Superficie com degrade vertical em bandas (sem ruido de grao) e borda suave; devolve (mascara, borda)."""
    import chaos
    from mundo import YH
    L = c.L
    E = chaos._edge(seed, amp, escala)[None, :].repeat(pix.H, 0)
    m = pix.YY >= E
    L.paint_v(m, hexa(topo), hexa(base), y0=YH, y1=448)
    if rim:
        r = m & (pix.YY < E + 2)
        L.rgb[r] = np.array(hexa(rim), np.float32)
    return m, E


def chao_galho(c, topo="#6a5aa8", base="#2a1e5a", rim="#d0b8ff", veio="#7fe8ff", seed=7, amp=7):
    """Galho-chao cosmico limpo: faixas de casca longas, veios luminosos finos e tufos de musgo brilhante (sem ruido)."""
    from mundo import YH
    m, E = terreno_suave(c, topo, base, seed, amp, rim, 30)
    L = c.L; r = _rng(seed)
    # sulcos longos da casca (curvas suaves)
    for i in range(9):
        y = YH + 18 + i * 15 + r.uniform(-3, 3)
        ph = r.uniform(0, 6.28); a = r.uniform(1.5, 4)
        pts = [(x, y + a * math.sin(x / 90 + ph) + (i * 0.35)) for x in range(-10, pix.W + 40, 40)]
        L.fill(line(pts, 1) & m, escuro(hexa(base), 0.55))
        pts2 = [(x, py + 2) for (x, py) in pts]
        L.shade_add(line(pts2, 1) & m, hexa(topo), 0.18)
    # veios luminosos
    for i in range(7):
        x = r.uniform(0, pix.W); y = r.uniform(YH + 24, 436)
        pts = [(x + k * 14, y + 3 * math.sin(k * 0.8 + i)) for k in range(0, 7)]
        L.fill(line(pts, 1) & m, hexa(veio)); L.glow(x + 42, y, 22, hexa(veio), 0.1, ry=5)
    # tufos de musgo luminoso
    for i in range(16):
        x = r.uniform(10, pix.W - 10); y = r.uniform(YH + 12, 440)
        col = ("#7fe8ff", "#ff7ad0", "#ffd878")[i % 3]
        L.fill(ell(x, y, 5, 1.8) & m, escuro(hexa(base), 0.7))
        for k in (-3, 0, 3):
            L.fill(line([(x + k, y), (x + k * 1.2, y - 4 - (k == 0) * 2)], 1) & m, hexa("#58c8a0"))
            L.fill(ell(x + k * 1.2, y - 5 - (k == 0) * 2, 1.3), hexa(col))
        L.glow(x, y - 4, 9, hexa(col), 0.14)
    return m


def neve_suave(c, topo="#e8f0fc", base="#9ab0d8", seed=5, amp=8, rim="#ffffff", sombra="#6a82b0"):
    """Neve limpa: degrade vertical em bandas, dunas largas e suaves, poucos brilhos e rastros (sem ruido)."""
    from mundo import YH
    m, E = terreno_suave(c, topo, base, seed, amp, rim, 40)
    L = c.L; r = _rng(seed)
    manchas(c, YH + 10, 440, sombra, 9, seed=seed + 1, k=0.22, rx=(60, 160), ry=(8, 20))
    manchas(c, YH + 6, 436, "#ffffff", 8, seed=seed + 2, k=0.32, rx=(50, 140), ry=(6, 14))
    # ondulacao longa das dunas
    for i in range(6):
        y = YH + 30 + i * 21; ph = r.uniform(0, 6.28)
        pts = [(x, y + 3 * math.sin(x / 120 + ph)) for x in range(-10, pix.W + 40, 40)]
        L.shade_add(line(pts, 1) & m, hexa(sombra), 0.25)
    for i in range(28):
        x = r.uniform(0, pix.W); y = r.uniform(YH + 12, 444)
        L.fill(rect(int(x), int(y), int(x) + 1, int(y)) & m, (255, 255, 255))
        if i % 3 == 0:
            L.glow(x, y, 4, (255, 255, 255), 0.18)
    return m


# =============================================================================================== tapete com motivo do tema
def _motivo(L, motivo, x, y, cor, cor2, s=1.0):
    a = hexa(cor); b = hexa(cor2)
    if motivo == "estrela":
        L.fill(poly([(x, y - 12 * s), (x + 3 * s, y - 3 * s), (x + 12 * s, y), (x + 3 * s, y + 3 * s), (x, y + 12 * s), (x - 3 * s, y + 3 * s), (x - 12 * s, y), (x - 3 * s, y - 3 * s)]), a)
        L.fill(ell(x, y, 2 * s), b)
    elif motivo == "lua":
        L.fill(ell(x, y, 9 * s) & ~ell(x + 4 * s, y - 2 * s, 8 * s), a)
        L.fill(ell(x + 14 * s, y + 4 * s, 1.6 * s), a)
    elif motivo == "folha":
        L.fill(ell(x, y, 11 * s, 5 * s), a)
        L.fill(line([(x - 10 * s, y), (x + 10 * s, y)], 1), b)
        for k in (-5, 0, 5):
            L.fill(line([(x + k * s, y), (x + (k + 3) * s, y - 3 * s)], 1), b)
    elif motivo == "livro":
        L.fill(rect(x - 10 * s, y - 7 * s, x + 10 * s, y + 7 * s), a)
        L.fill(rect(x - 1, y - 7 * s, x + 1, y + 7 * s), b)
        L.fill(rect(x - 8 * s, y - 4 * s, x - 3 * s, y - 4 * s), b); L.fill(rect(x + 3 * s, y - 4 * s, x + 8 * s, y - 4 * s), b)
    elif motivo == "runa":
        L.fill(ell(x, y, 10 * s) & ~ell(x, y, 8 * s), a)
        L.fill(line([(x, y - 5 * s), (x, y + 5 * s)], 1), a); L.fill(line([(x - 4 * s, y - 2 * s), (x + 4 * s, y + 3 * s)], 1), a)
    elif motivo == "floco":
        for ang in (0, 1.047, 2.094):
            dx = math.cos(ang) * 11 * s; dy = math.sin(ang) * 11 * s
            L.fill(line([(x - dx, y - dy), (x + dx, y + dy)], 1), a)
        L.fill(ell(x, y, 2 * s), b)
    elif motivo == "coluna":
        L.fill(rect(x - 3 * s, y - 10 * s, x + 3 * s, y + 10 * s), a)
        L.fill(rect(x - 6 * s, y - 11 * s, x + 6 * s, y - 9 * s), a); L.fill(rect(x - 6 * s, y + 9 * s, x + 6 * s, y + 11 * s), a)
    elif motivo == "moeda":
        L.fill(ell(x, y, 8 * s), a); L.fill(ell(x, y, 5.5 * s), b); L.fill(rect(x - 1, y - 3 * s, x + 1, y + 3 * s), a)


def tapete_motivos(c, motivo="estrela", y0=350, y1=420, x0=80, x1=944, cor="#3a2a6a", borda="#ffd878", motivo_cor="#ffd878", motivo_cor2="#3a2a6a",
                   passo=52, franjas=None, faixa=None):
    """Tapete retangular com repeticao de um motivo (estrela, lua, folha, livro, runa, floco, coluna, moeda)."""
    L = c.L
    L.paint(rect(x0, y0, x1, y1), hexa(cor), ld=(0, -1), tones=3, grain=0.2, seed=9)
    L.fill(rect(x0, y0, x1, y0 + 2), hexa(borda)); L.fill(rect(x0, y1 - 2, x1, y1), hexa(borda))
    if faixa:
        L.fill(rect(x0, y0 + 6, x1, y0 + 6), hexa(faixa)); L.fill(rect(x0, y1 - 7, x1, y1 - 7), hexa(faixa))
    cy = (y0 + y1) // 2
    for i, x in enumerate(range(x0 + 28, x1 - 14, passo)):
        _motivo(L, motivo, x, cy + (3 if i % 2 else -3), motivo_cor, motivo_cor2, 0.9 if i % 2 else 1.1)
    if franjas:
        for x in range(x0, x1, 4):
            L.fill(rect(x, y0 - 4, x, y0 - 1), hexa(franjas)); L.fill(rect(x, y1 + 1, x, y1 + 4), hexa(franjas))


# =============================================================================================== escritorio de contabilidade
def prateleira_pastas(c, x, y, w=150, h=44, seed=0, cores=("#3a6a9a", "#c8503a", "#3a8a5a", "#d8b858", "#7a5aa8", "#aab4c0")):
    """Estante de parede com pastas/fichararios coloridos em fila e etiquetas."""
    L = c.L; r = _rng(seed + int(x))
    L.paint(rect(x, y + h, x + w, y + h + 5), hx("#5a4a38"), ld=(0, -1), tones=3)
    xx = x + 3
    while xx < x + w - 8:
        ww = int(r.uniform(6, 11)); hh = int(r.uniform(h * 0.7, h))
        col = hexa(cores[int(r.integers(0, len(cores)))])
        L.paint(rect(xx, y + h - hh, xx + ww, y + h), col, ld=(-0.8, -0.2), tones=3)
        L.fill(rect(int(xx + 1), int(y + h - hh + 5), int(xx + ww - 1), int(y + h - hh + 9)), hx("#f4ecd8"))
        xx += ww + 1


def livro_caixa(c, x, yb, w=70, h=54, cor="#2a4a6a", ouro="#d8b858"):
    """Livro-caixa gigante em um suporte (assinatura da contadora)."""
    L = c.L
    L.paint(poly([(x - 4, yb - 20), (x + 4, yb - 20), (x + 14, yb), (x - 14, yb)]), hx("#3a3a44"), ld=(-0.5, -0.4), tones=3)
    L.paint(rrect(x - w / 2, yb - 20 - h, x + w / 2, yb - 20, 3), hexa(cor), ld=(-0.4, -0.8), tones=4)
    L.fill(rect(int(x - w / 2 + 4), int(yb - 20 - h + 4), int(x + w / 2 - 4), int(yb - 20 - h + 6)), hexa(ouro))
    for i in range(6):
        L.fill(rect(int(x - w / 2 + 8), int(yb - 20 - h + 14 + i * 6), int(x + w / 2 - 8 - (i % 3) * 8), int(yb - 20 - h + 14 + i * 6)), hexa(ouro))
    L.fill(ell(x, yb - 20 - h * 0.15, 4, 4), hexa(ouro))


def carimbo(c, x, yb, cor="#c83a3a"):
    L = c.L
    L.paint(rect(x - 8, yb - 4, x + 8, yb), hx("#3a3a44"), ld=(0, -1), tones=3)
    L.paint(rect(x - 3, yb - 14, x + 3, yb - 4), hx("#8a5a3a"), ld=(-1, 0), tones=3)
    L.fill(ell(x, yb - 15, 4, 2.4), hx("#5a3a22"))
    L.fill(rect(int(x + 10), int(yb - 2), int(x + 22), int(yb)), hexa(cor))


def quadro_metas(c, x, y, w=120, h=84, seed=0):
    """Quadro branco de metas com grafico de barras, setas e notas coloridas."""
    L = c.L; r = _rng(seed + int(x))
    L.paint(rect(x - 3, y - 3, x + w + 3, y + h + 3), hx("#8a8a92"), ld=(0, -1), tones=3)
    L.paint(rect(x, y, x + w, y + h), hx("#f4f4f0"), ld=(-0.3, -0.8), tones=2)
    for i in range(6):
        hh = int(8 + i * 7 + r.uniform(-3, 4))
        L.fill(rect(x + 10 + i * 16, y + h - 10 - hh, x + 20 + i * 16, y + h - 10), hexa(("#3a8a5a", "#3a6a9a")[i % 2]))
    L.fill(line([(x + 8, y + h - 8), (x + w - 8, y + h - 8)], 1), hx("#2a2a34"))
    L.fill(line([(x + 12, y + 34), (x + 40, y + 28), (x + 70, y + 20), (x + 104, y + 10)], 1), hx("#c83a3a"))
    for i, col in enumerate(("#ffe45a", "#ff9ac8", "#8ae8ff")):
        L.paint(rect(x + 6 + i * 14, y + 5, x + 16 + i * 14, y + 15), hexa(col), ld=(-0.3, -1), tones=2)


def nevoa_faixa(c, y, cor="#9ab8d8", k=0.18, x0=0, x1=None, n=6, ry=14, seed=1):
    """Faixas de nevoa/bruma assadas na camada (brilho aditivo, elipses largas)."""
    r = _rng(seed); x1 = pix.W if x1 is None else x1
    for i in range(n):
        x = x0 + (x1 - x0) * (i + r.uniform(0.2, 0.8)) / n
        c.L.glow(x, y + r.uniform(-6, 6), (x1 - x0) / n * 1.1, hexa(cor), k * r.uniform(0.6, 1.1), ry=ry)


def cogumelos_grupo(c, x, yb, n=3, h=20, cor="#2a6a8a", luz="#8affd8", seed=1):
    r = _rng(seed + int(x))
    from props_base import cogumelo
    for i in range(n):
        cogumelo(c, x + (i - (n - 1) / 2) * h * 0.9 + r.uniform(-3, 3), yb + r.uniform(-1, 2), h * r.uniform(0.6, 1.1), cor, luz, "#c8e8e0", brilho=luz)


def pedra_musgo(c, x, yb, w=40, h=22, cor="#4a4a5a", musgo="#3a8a5a", seed=1):
    L = c.L
    L.paint(poly([(x - w / 2, yb), (x - w * 0.38, yb - h * 0.8), (x - w * 0.1, yb - h), (x + w * 0.3, yb - h * 0.85), (x + w / 2, yb)]), hexa(cor), ld=(-0.5, -0.8), tones=4, grain=0.2, seed=seed + int(x))
    L.fill(ell(x - w * 0.05, yb - h * 0.95, w * 0.3, h * 0.12), hexa(musgo)); L.fill(ell(x + w * 0.3, yb - h * 0.8, w * 0.15, h * 0.1), hexa(musgo))


def nenufar(c, x, y, r=10, cor="#2a6a4a", flor="#ff9ad8"):
    L = c.L
    L.paint(ell(x, y, r, r * 0.35), hexa(cor), ld=(0, -1), tones=3)
    if flor:
        L.fill(ell(x, y - 2, 2.4, 3), hexa(flor)); L.glow(x, y - 2, 8, hexa(flor), 0.2)


# =============================================================================================== feiticaria
def ervas_penduradas(c, x, y, n=4, cor="#58a85a", cor2="#a8c850", seed=1, comp=34):
    """Feixes de ervas secando de cabeca para baixo em uma corda."""
    L = c.L; r = _rng(seed + int(x))
    L.fill(line([(x - 4, y), (x + n * 12 + 4, y + 2)], 1), hx("#6a5a48"))
    for i in range(n):
        px = x + i * 12 + 4; h = comp * r.uniform(0.7, 1.1)
        L.fill(line([(px, y + 1), (px, y + 6)], 1), hx("#8a6a48"))
        for k in range(5):
            ang = -0.5 + k * 0.25
            L.fill(line([(px, y + 6), (px + math.sin(ang) * h * 0.4, y + 6 + h * math.cos(ang) * 0.9)], 1), hexa(cor if k % 2 else cor2))
        L.fill(ell(px, y + 6, 2.2), hx("#c8a060"))


def frasco_pocao(c, x, yb, cor="#80ffb0", h=18, luz=True):
    L = c.L
    L.paint(ell(x, yb - 6, 7, 6), hexa(cor), ld=(-0.5, -0.8), tones=3)
    L.paint(rect(x - 2, yb - 14, x + 2, yb - 9), hx("#aab0c8"), ld=(-1, 0), tones=2)
    L.fill(rect(int(x - 3), int(yb - h), int(x + 3), int(yb - 14)), hx("#8a6a48"))
    L.fill(ell(x - 2, yb - 7, 1.6), (255, 255, 255))
    if luz:
        L.glow(x, yb - 6, 12, hexa(cor), 0.25)


def grimorio(c, x, yb, w=30, h=8, cor="#5a2a7a", ouro="#e8c060"):
    L = c.L
    L.paint(rect(x - w / 2, yb - h, x + w / 2, yb), hexa(cor), ld=(0, -1), tones=3)
    L.fill(rect(int(x - w / 2 + 2), int(yb - h + 2), int(x + w / 2 - 2), int(yb - h + 2)), hexa(ouro))
    L.fill(ell(x, yb - h / 2, 2), hexa(ouro))
