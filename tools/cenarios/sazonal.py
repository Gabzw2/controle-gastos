#!/usr/bin/env python3
"""Pacotes de DECORAÇÃO SAZONAL 3D toon animados (um glb por evento) que o app pendura nas âncoras dos cenários.

Cada glb tem 6 grupos de nível superior, desenhados em "tamanho 1" e centrados na origem do próprio grupo:
deco_parede (~1,0x0,6, virado para +z), deco_teto (varal x=-1..+1 em y=0 caindo até -0,35), deco_chao_e/deco_chao_d
(raio 0,3, até 0,9 de altura), deco_mesa (raio 0,15, até 0,3) e deco_porta (enfeite redondo de ~0,4).

  /tmp/bvenv/bin/python tools/cenarios/sazonal.py -o /tmp/cenarios --evento natal|ano_novo|carnaval|pascoa|
        namorados|festa_junina|halloween|dia_das_criancas|todos
"""
import argparse
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, plano, tons  # noqa: E402

PAL = {
    "vermelho": tons("D9443A", 0.18, 0.34, 0.25), "verde": tons("49A85A", 0.20, 0.38, 0.25),
    "verde_esc": tons("2F7A45", 0.20, 0.38, 0.20), "azul": tons("3F7CC4", 0.18, 0.34, 0.25),
    "azul_esc": tons("26376B", 0.20, 0.38, 0.20), "amarelo": tons("FFD23F", 0.16, 0.32, 0.30),
    "laranja": tons("F58A2B", 0.18, 0.34, 0.25), "roxo": tons("8B4FC2", 0.18, 0.34, 0.25),
    "rosa": tons("F28AB2", 0.16, 0.30, 0.25), "rosa_claro": tons("FFC4D8", 0.12, 0.24, 0.20),
    "branco": tons("F7F4EC", 0.12, 0.26, 0.0), "ouro": tons("F2BE3A", 0.20, 0.38, 0.40),
    "prata": tons("C3CCD8", 0.20, 0.38, 0.40), "marrom": tons("7A4A2B", 0.20, 0.36, 0.20),
    "madeira": tons("B07A45", 0.20, 0.36, 0.22), "cinza": tons("6B7280", 0.20, 0.38, 0.20),
    "ciano": tons("45C6D8", 0.18, 0.34, 0.25), "creme": tons("F3E2B8", 0.14, 0.28, 0.15),
    "chocolate": tons("6A3A22", 0.20, 0.36, 0.30), "abobora": tons("F2701F", 0.20, 0.38, 0.28),
    "vinho": tons("8E1F3A", 0.20, 0.38, 0.25),
    "palha": tons("E8C26A", 0.18, 0.34, 0.25),
    "l_am": plano("FFD25A"), "l_ve": plano("4BE38A"), "l_ver": plano("FF5A4A"), "l_az": plano("5CC8FF"),
    "l_ro": plano("FF8AC8"), "l_fogo": plano("FF8A1E"), "l_fogo2": plano("FFE35A"), "l_neon": plano("7CFF5A"),
    "l_branco": plano("FFFFFF"),
}
CT = dict(parede=0.013, teto=0.007, chao=0.011, mesa=0.014, porta=0.012)


# ---------------------------------------------------------------- utilidades de modelagem
class D:
    """Contexto de uma deco (um grupo de nível superior deco_<x> e seus filhos)."""

    def __init__(self, c, nome, ct):
        self.c, self.n, self.ct = c, "deco_" + nome, ct
        c.grupo(self.n, pivo=(0, 0, 0))
        self.k = nome

    def g(self, nome, pivo=(0, 0, 0), pai=None):
        full = f"{self.k}_{nome}"
        pai = self.n if pai is None else f"{self.k}_{pai}"
        self.c.grupo(full, pivo=pivo, pai=pai)
        return full

    def p(self, g, ob, luz=False, ct=None, plano=False):
        self.c.peca(g, ob, self.ct if ct is None else ct, luz=luz, plano=plano)
        return ob

    def raiz(self, ob, luz=False, ct=None, plano=False):
        return self.p(self.n, ob, luz, ct, plano)


def ccw(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]


def poly(c, pts, prof, linha, origem=(0, 0, 0), rot=(0, 0, 0), chanfro=0.0, linha_lado=None):
    return c.extrudar(ccw(pts), prof, linha, "xy", origem, rot, chanfro, linha_lado)


def estrela_pts(R, r=None, n=5):
    r = R * 0.45 if r is None else r
    return [((R if i % 2 == 0 else r) * math.cos(math.pi / 2 + i * math.pi / n),
             (R if i % 2 == 0 else r) * math.sin(math.pi / 2 + i * math.pi / n)) for i in range(2 * n)]


def coracao_pts(w, n=26):
    k = w / 32.0
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.5
        pts.append((x * k, y * k))
    return pts


def estrela(c, centro, R, linha, prof=0.03, n=5, r=None, rot=(0, 0, 0)):
    return poly(c, estrela_pts(R, r, n), prof, linha, centro, rot)


def coracao(c, centro, w, linha, prof=0.04, rot=(0, 0, 0)):
    return poly(c, coracao_pts(w), prof, linha, centro, rot)


def esf(c, pos, r, linha, esc=(1, 1, 1), segs=10, aneis=7):
    return c.esfera(pos, r, linha, segs=segs, aneis=aneis, escala=esc)


def ovo(c, pos, r, linha, segs=12):
    return c.esfera(pos, r, linha, segs=segs, aneis=8, escala=(0.78, 1.0, 0.78))


def junto(c, obs):
    return c.juntar_obs(obs)


def folha_pts(w, h, cx=0, cy=0):
    """Folha/pétala em losango arredondado apontando para +y."""
    return [(cx, cy), (cx + w * 0.5, cy + h * 0.35), (cx + w * 0.3, cy + h * 0.8), (cx, cy + h),
            (cx - w * 0.3, cy + h * 0.8), (cx - w * 0.5, cy + h * 0.35)]


def losango_pts(w, h):
    return [(0, 0), (w * 0.5, h * 0.45), (0, h), (-w * 0.5, h * 0.45)]


def laco(c, centro, s, linha, prof=0.03, ponta=True):
    """Laço frontal: dois triângulos + nó (e pontas)."""
    cx, cy, cz = centro
    obs = [poly(c, [(0, 0), (-s, s * 0.7), (-s, -s * 0.7)], prof, linha, (cx, cy, cz)),
           poly(c, [(0, 0), (s, s * 0.7), (s, -s * 0.7)], prof, linha, (cx, cy, cz)),
           esf(c, (cx, cy, cz), s * 0.28, linha, segs=8, aneis=5)]
    if ponta:
        obs.append(poly(c, [(0, 0), (-s * 0.35, -s * 1.4), (-s * 0.05, -s * 1.3)], prof * 0.7, linha, (cx, cy, cz - 0.004)))
        obs.append(poly(c, [(0, 0), (s * 0.35, -s * 1.4), (s * 0.05, -s * 1.3)], prof * 0.7, linha, (cx, cy, cz - 0.004)))
    return c.juntar_obs(obs)


def chama(c, base, h, r, linha, curva=0.0, segs=7):
    x, y, z = base
    caminho = [(x, y, z), (x + curva * 0.2, y + h * 0.25, z), (x + curva * 0.6, y + h * 0.55, z),
               (x + curva * 0.9, y + h * 0.8, z), (x + curva, y + h, z)]
    return c.tubo(caminho, [r * 0.55, r, r * 0.8, r * 0.4, 0.002], segs=segs, linhas=linha, tampa0=True, tampa1=False)


def caminho_catenaria(x0, x1, fy, n=41):
    return [(x0 + (x1 - x0) * i / (n - 1), fy(x0 + (x1 - x0) * i / (n - 1)), 0) for i in range(n)]


def sag(x):
    return -0.17 * (1 - x * x)


def corda(c, d, cor="marrom", r=0.0065):
    d.p(d.n, c.tubo(caminho_catenaria(-1, 1, sag), r, segs=5, linhas=cor), ct=0)


def circ(r, n, z=0.0, y0=0.0, x0=0.0, a0=0.0):
    return [(x0 + r * math.cos(a0 + 2 * math.pi * i / n), y0 + r * math.sin(a0 + 2 * math.pi * i / n), z) for i in range(n)]


# ---------------------------------------------------------------- animação auxiliares
def balancar(c, g, amp=10.0, ciclos=1, fase=0.0, eixo="z"):
    c.oscilar(g, "rot", eixo, amp, ciclos, fase)


def pulsar(c, g, amp=0.2, ciclos=2, fase=0.0, eixo="xyz"):
    c.oscilar(g, "esc", eixo, amp, ciclos, fase)


def suave(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def ciclo(c, g, periodo, fase=0, dx=0.0, dy=0.0, dz=0.0, escala=1.0, ondas=0.0, amp_x=0.0, passo=4, borda=0.12):
    """Sobe/cai em loop a cada `periodo` quadros (divisor de 240) nascendo/sumindo (escala 0 nas pontas)."""
    tr = {("pos", "x"): [], ("pos", "y"): [], ("pos", "z"): [], ("esc", "xyz"): []}
    for q in range(0, LOOP + 1, passo):
        u = ((q + fase) % periodo) / periodo
        s = escala * min(suave(u / borda), suave((1 - u) / borda))
        tr[("pos", "x")].append((q, dx * u + amp_x * math.sin(2 * math.pi * ondas * u)))
        tr[("pos", "y")].append((q, dy * u))
        tr[("pos", "z")].append((q, dz * u))
        tr[("esc", "xyz")].append((q, max(1e-4, s)))
    c.chaves_multi(g, tr, interp="LINEAR")


def tremer(c, g, eixo, amp, janelas, periodo=6, tipo="rot"):
    pts = []
    for q in range(0, LOOP + 1):
        v = 0.0
        for a, b in janelas:
            if a <= q <= b:
                v = amp * math.sin(math.pi * (q - a) / (b - a)) * math.sin(2 * math.pi * q / periodo)
        pts.append((q, v))
    c.chaves(g, tipo, eixo, pts, interp="LINEAR")


def aparecer(c, g, a, b, s0=0.0):
    """Escala 0 -> 1 entre os quadros a e b, e some de novo no fim do loop."""
    c.chaves(g, "esc", "xyz", [(0, 1e-4), (a, 1e-4), (b, 1.0), (LOOP - 20, 1.0), (LOOP, 1e-4)])


def varal(c, d, n, fn, cor_corda="marrom", amp=9.0, grupo=3, x_margem=0.1, nome="i", r=0.0065):
    """Penduricalhos num varal, em grupos de `grupo` vizinhos que balançam juntos (pivô no ponto médio de fixação).
    fn(i, x, y, d, g) desenha o item i no grupo g (coordenadas da deco)."""
    corda(c, d, cor_corda, r)
    xs = [-1 + x_margem + (2 - 2 * x_margem) * i / (n - 1) for i in range(n)]
    for k, i0 in enumerate(range(0, n, grupo)):
        idx = list(range(i0, min(n, i0 + grupo)))
        xm = sum(xs[i] for i in idx) / len(idx)
        g = d.g(f"{nome}{k}", pivo=(xm, sag(xm), 0))
        for i in idx:
            fn(i, xs[i], sag(xs[i]), d, g)
        balancar(c, g, amp, ciclos=1 + k % 2, fase=(k * 0.21) % 1.0)


def explodir(c, g, ini, dur=62):
    c.chaves(g, "esc", "xyz", [(0, 1e-4), (ini, 1e-4), (ini + 18, 1.0), (ini + dur - 12, 1.18), (ini + dur, 1e-4), (LOOP, 1e-4)])


def luz_pisca_seq(c, g, k, n, periodo=60, aceso=0.5):
    """Grupo k de n, acende em sequência (varredura) a cada `periodo` quadros."""
    ini = periodo * k / n
    dur = periodo * aceso
    iv = []
    for rep in range(LOOP // periodo):
        a = rep * periodo + ini
        b = a + dur
        if b <= LOOP:
            iv.append((int(a), int(b)))
        else:
            iv.append((int(a), LOOP))
            iv.append((0, int(b - LOOP)))
    c.piscar(g, iv)


# ================================================================ NATAL
def natal_teto(c):
    d = D(c, "teto", CT["teto"])
    corda(c, d, "verde_esc", 0.009)
    cores = [("vermelho", "l_ver"), ("amarelo", "l_am"), ("verde", "l_ve"), ("azul", "l_az")]
    n = 15
    seq = [[] for _ in range(3)]
    for i in range(n):
        x = -0.95 + 1.9 * i / (n - 1)
        y = sag(x) - 0.04
        sol, luzc = cores[i % 4]
        d.raiz(esf(c, (x, y - 0.012, 0), 0.026, sol, esc=(0.85, 1.15, 0.85), segs=5, aneis=3), ct=0)
        seq[i % 3].append(esf(c, (x, y - 0.012, 0), 0.032, luzc, esc=(0.88, 1.18, 0.88), segs=5, aneis=3))
    for k in range(3):
        g = d.g(f"luz{k}")
        d.p(g, junto(c, seq[k]), luz=True, ct=0)
        luz_pisca_seq(c, g, k, 3, periodo=60, aceso=0.45)
    for sx in (-1, 1):  # azevinho nas pontas
        for j, (dx, dy, a) in enumerate(((0.0, 0.0, 20), (0.06, -0.01, -50))):
            f = poly(c, losango_pts(0.07, 0.15), 0.012, "verde_esc", (sx * 0.93 + dx * sx, -0.02 + dy, 0.01), rot=(0, 0, a * sx + 90 * sx))
            d.raiz(f, ct=0.004)
        for dx in (-0.02, 0.02):
            d.raiz(esf(c, (sx * 0.93 + dx, -0.05, 0.02), 0.022, "vermelho", segs=5, aneis=3), ct=0.004)
    g = d.g("estr", pivo=(0, 0, 0))
    for x in (-0.5, 0.5):
        y = sag(x)
        d.p(g, c.tubo([(x, y, 0), (x, y - 0.09, 0)], 0.004, segs=4, linhas="marrom"), ct=0)
        d.p(g, estrela(c, (x, y - 0.17, 0), 0.075, "ouro", prof=0.03), ct=0.006)
        d.p(g, estrela(c, (x, y - 0.17, 0.02), 0.037, "l_am", prof=0.02), luz=True, ct=0)
    balancar(c, g, 5, ciclos=1)


def natal_parede(c):
    d = D(c, "parede", CT["parede"])
    # prego/gancho + fita
    d.raiz(esf(c, (0, 0.285, 0.02), 0.025, "ouro", segs=6, aneis=4))
    for sx in (-1, 1):  # ramos de azevinho laterais
        for j in range(5):
            x = sx * (0.18 + 0.07 * j)
            y = 0.16 - 0.015 * j + (0.03 if j % 2 else -0.02)
            d.raiz(poly(c, losango_pts(0.09, 0.2), 0.015, "verde" if j % 2 else "verde_esc", (x, y, 0.02), rot=(0, 0, -sx * 70 + (j % 2) * 40 * sx)), ct=0.007)
        for j in range(3):
            d.raiz(esf(c, (sx * (0.2 + 0.05 * j), 0.1 + 0.02 * (j % 2), 0.045), 0.03, "vermelho", segs=8, aneis=6), ct=0.006)
    g = d.g("meia", pivo=(0, 0.27, 0))
    d.p(g, poly(c, [(-0.09, 0.0), (-0.09, -0.30), (-0.07, -0.40), (0.0, -0.43), (0.10, -0.43), (0.17, -0.38), (0.17, -0.30),
                   (0.12, -0.26), (0.05, -0.27), (0.09, -0.20), (0.09, 0.0)], 0.07, "vermelho", (0, 0.27, 0.0), chanfro=0.0), ct=0.011)
    d.p(g, poly(c, [(-0.105, 0.0), (-0.105, -0.075), (0.105, -0.075), (0.105, 0.0)], 0.09, "branco", (0, 0.27, 0.0)), ct=0.010)
    d.p(g, poly(c, [(-0.09, -0.32), (-0.07, -0.40), (0.0, -0.43), (0.02, -0.34)], 0.08, "branco", (0, 0.27, 0.0)), ct=0.008)
    d.p(g, poly(c, [(0.10, -0.43), (0.17, -0.38), (0.17, -0.30), (0.12, -0.28)], 0.08, "branco", (0, 0.27, 0.0)), ct=0.008)
    d.p(g, esf(c, (0.0, 0.22, 0.04), 0.014, "ouro", segs=5, aneis=3), ct=0.004)
    for k in range(3):  # listras no cano
        d.p(g, poly(c, [(-0.09, -0.12 - k * 0.055), (0.09, -0.12 - k * 0.055), (0.09, -0.14 - k * 0.055), (-0.09, -0.14 - k * 0.055)],
                    0.075, "verde", (0, 0.27, 0.0)), ct=0.003)
    balancar(c, g, 5, ciclos=1)
    gi = d.g("itens", pivo=(0.02, 0.28, 0), pai="meia")  # presentinho e bengala saindo da meia
    d.p(gi, c.caixa((-0.03, 0.31, 0.0), (0.06, 0.06, 0.06), "azul", chanfro=0.006), ct=0.007)
    d.p(gi, c.caixa((-0.03, 0.31, 0.032), (0.012, 0.06, 0.004), "ouro"), ct=0)
    d.p(gi, c.tubo([(0.04, 0.27, 0), (0.04, 0.36, 0), (0.06, 0.40, 0), (0.09, 0.40, 0), (0.11, 0.37, 0)], 0.011, segs=6, linhas=["vermelho", "branco", "vermelho", "branco"]), ct=0.004)
    for sx, nome in ((-1, "sino_e"), (1, "sino_d")):
        gs = d.g(nome, pivo=(sx * 0.4, 0.22, 0)) if sx > 0 else d.n
        d.p(gs, c.tubo([(sx * 0.4, 0.22, 0), (sx * 0.4, 0.1, 0)], 0.004, segs=4, linhas="marrom"), ct=0)
        d.p(gs, c.cilindro((sx * 0.4, 0.04, 0), 0.07, 0.07, "ouro", segs=8, r_topo=0.035), ct=0.007)
        d.p(gs, laco(c, (sx * 0.4, 0.14, 0.02), 0.04, "vermelho", ponta=False), ct=0.004)
        if sx > 0:
            balancar(c, gs, 16, ciclos=2)
    d.raiz(junto(c, [estrela(c, (-0.42, -0.1, 0.03), 0.07, "l_am", prof=0.02), estrela(c, (0.42, -0.1, 0.03), 0.07, "l_am", prof=0.02)]), luz=True, ct=0)
    d.raiz(junto(c, [estrela(c, (x, y, 0.02), 0.03, "branco", prof=0.015, n=5) for x, y in ((-0.32, -0.22), (0.3, -0.24))]), ct=0.004)


def natal_chao_e(c):
    d = D(c, "chao_e", CT["chao"])
    d.raiz(c.cilindro((0, 0.0, 0), 0.08, 0.055, "marrom", segs=10))
    tiers = [(0.06, 0.34, 0.31), (0.26, 0.30, 0.24), (0.46, 0.27, 0.17)]
    for k, (y0, h, r) in enumerate(tiers):
        d.raiz(c.cilindro((0, y0, 0), h, r, "verde" if k % 2 else "verde_esc", r_topo=0.02, segs=8), plano=False)
    g = d.g("topo", pivo=(0, 0.83, 0))
    d.p(g, estrela(c, (0, 0.83, 0), 0.10, "ouro", prof=0.045), ct=0.008)
    d.p(g, estrela(c, (0, 0.83, 0.0), 0.05, "l_am", prof=0.06), luz=True, ct=0)
    c.girar(g, "y", 1)

    def raio(y, y0, h, r):
        return r * (1 - (y - y0) / h) + 0.02 * ((y - y0) / h)

    cores = ["vermelho", "ouro", "azul", "rosa", "roxo"]
    bolas = []
    luzes = [[], []]
    n = 0
    for k, (y0, h, r) in enumerate(tiers):
        for j in range(5 + (2 - k)):
            a = 2 * math.pi * (j + 0.5 * k) / (5 + 2 - k) + k
            yy = y0 + h * (0.22 + 0.10 * (j % 3))
            rr = raio(yy, y0, h, r) * 0.97
            p = (rr * math.cos(a), yy, rr * math.sin(a))
            bolas.append(esf(c, p, 0.034, cores[n % 5], segs=5, aneis=3))
            luzes[(n + 1) % 2].append(esf(c, (p[0] * 1.02, p[1] + 0.05, p[2] * 1.02), 0.018, ["l_am", "l_ver", "l_az", "l_ro", "l_ve"][n % 5], segs=5, aneis=3))
            n += 1
    d.raiz(junto(c, bolas), ct=0.005)
    d.raiz(junto(c, luzes[0]), luz=True, ct=0)
    g = d.g("luzes", pivo=(0, 0.4, 0))
    d.p(g, junto(c, luzes[1]), luz=True, ct=0)
    c.piscar(g, [(a, a + 30) for a in range(0, LOOP, 60)])
    # presentinho aos pés e neve no pé
    d.raiz(c.caixa((0.2, 0.05, 0.2), (0.12, 0.1, 0.12), "vermelho", chanfro=0.008, rot=(0, 25, 0)), ct=0.008)
    d.raiz(c.caixa((0.2, 0.05, 0.2), (0.02, 0.102, 0.125), "ouro", rot=(0, 25, 0)), ct=0)
    d.raiz(c.cilindro((0, 0.0, 0), 0.02, 0.2, "branco", segs=12), ct=0.005)


def natal_chao_d(c):
    d = D(c, "chao_d", CT["chao"])
    d.raiz(c.caixa((0, 0.12, 0), (0.42, 0.24, 0.34), "vermelho", chanfro=0.012), ct=0.010)
    d.raiz(c.caixa((0, 0.12, 0.0), (0.06, 0.245, 0.345), "ouro"), ct=0.003)
    d.raiz(c.caixa((0, 0.12, 0.0), (0.425, 0.245, 0.06), "ouro"), ct=0.003)
    d.raiz(c.caixa((0.02, 0.33, 0), (0.30, 0.18, 0.26), "verde", chanfro=0.012, rot=(0, 12, 0)), ct=0.010)
    d.raiz(c.caixa((0.02, 0.33, 0), (0.30, 0.185, 0.04), "branco", rot=(0, 12, 0)), ct=0)
    d.raiz(c.caixa((0.02, 0.33, 0), (0.04, 0.185, 0.265), "branco", rot=(0, 12, 0)), ct=0)
    g = d.g("laco_g", pivo=(0, 0.42, 0.0))
    d.p(g, laco(c, (0, 0.44, 0.0), 0.075, "ouro", prof=0.035), ct=0.007)
    balancar(c, g, 8, ciclos=2)
    g = d.g("pulo", pivo=(-0.01, 0.42, 0))
    d.p(g, c.caixa((-0.01, 0.51, 0), (0.17, 0.17, 0.17), "azul", chanfro=0.010), ct=0.009)
    d.p(g, c.caixa((-0.01, 0.51, 0), (0.025, 0.172, 0.172), "amarelo"), ct=0)
    d.p(g, c.caixa((-0.01, 0.51, 0), (0.172, 0.172, 0.025), "amarelo"), ct=0)
    d.p(g, laco(c, (-0.01, 0.605, 0), 0.05, "amarelo", prof=0.03), ct=0.006)

    def hop(t0):
        return [(t0 - 6, 0.0, 0.88), (t0, 0.0, 0.9), (t0 + 8, 0.2, 1.1), (t0 + 20, 0.32, 1.05), (t0 + 32, 0.0, 0.8), (t0 + 36, 0.0, 1.0)]
    py, ey, rz = [(0, 0.0)], [(0, 1.0)], [(0, 0.0)]
    for t0 in (60, 150):
        for q, y, e in hop(t0):
            py.append((q, y)); ey.append((q, e))
        rz += [(t0 + 8, 0), (t0 + 16, 14), (t0 + 28, -10), (t0 + 36, 0)]
    py.append((LOOP, 0.0)); ey.append((LOOP, 1.0)); rz.append((LOOP, 0))
    c.chaves_multi(g, {("pos", "y"): sorted(set(py)), ("esc", "y"): sorted(set(ey)), ("rot", "z"): sorted(set(rz))}, interp="LINEAR")
    # bengala de doce
    d.raiz(c.tubo([(0.27, 0, 0.1), (0.27, 0.3, 0.1), (0.29, 0.38, 0.1), (0.35, 0.4, 0.1), (0.4, 0.35, 0.1)], 0.022, segs=8,
                  linhas=["vermelho", "branco", "vermelho", "branco"]), ct=0.006)
    d.raiz(estrela(c, (-0.27, 0.45, 0.1), 0.07, "l_am", prof=0.02, n=4, r=0.015), luz=True, ct=0)


def natal_mesa(c):
    d = D(c, "mesa", CT["mesa"])
    d.raiz(c.cilindro((0, 0, 0), 0.02, 0.14, "ouro", segs=12, r_topo=0.125))
    for k in range(7):
        a = 2 * math.pi * k / 7
        d.raiz(poly(c, losango_pts(0.06, 0.12), 0.012, "verde" if k % 2 else "verde_esc", (0.095 * math.cos(a), 0.03, 0.095 * math.sin(a)),
                    rot=(-90, 0, 0)), ct=0.004)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        d.raiz(esf(c, (0.07 * math.cos(a), 0.04, 0.07 * math.sin(a)), 0.017, "vermelho", segs=5, aneis=3), ct=0.003)
    d.raiz(c.cilindro((0, 0.02, 0), 0.17, 0.045, "vermelho", segs=10), ct=0.005)
    for ang, h in ((20, 0.04), (140, 0.065), (260, 0.03)):
        a = math.radians(ang)
        d.raiz(c.cilindro((0.04 * math.cos(a), 0.19 - h, 0.04 * math.sin(a)), h, 0.011, "branco", segs=6, r_topo=0.009), ct=0.002)
    d.raiz(c.cilindro((0, 0.17, 0), 0.025, 0.04, "branco", segs=10, r_topo=0.045), ct=0.003)
    d.raiz(c.cilindro((0, 0.19, 0), 0.02, 0.003, "preto", segs=4), ct=0)
    g = d.g("chama", pivo=(0, 0.205, 0))
    d.p(g, chama(c, (0, 0.205, 0), 0.075, 0.025, "l_fogo2", curva=0.008), luz=True, ct=0)
    c.oscilar_multi(g, [("esc", "y", 0.18, 3, 0.0), ("rot", "z", 8, 2, 0.3), ("esc", "x", 0.08, 4, 0.1)])
    g = d.g("floco", pivo=(0.1, 0.25, 0.04))
    arms = [c.caixa((0.1, 0.25, 0.04), (0.07, 0.008, 0.004), "l_branco", rot=(0, 0, a)) for a in (0, 60, 120)]
    d.p(g, junto(c, arms), luz=True, ct=0)
    c.girar(g, "z", 1)


def natal_porta(c):
    d = D(c, "porta", CT["porta"])
    d.raiz(c.toro((0, 0, 0), 0.15, 0.045, "verde_esc", segs=20, segs_tubo=6, rot=(90, 0, 0)))
    folhas = []
    for k in range(10):
        a = 2 * math.pi * k / 10
        folhas.append(poly(c, losango_pts(0.06, 0.12), 0.02, "verde" if k % 2 else "verde_esc", (0.15 * math.cos(a), 0.15 * math.sin(a), 0.03),
                           rot=(0, 0, math.degrees(a) - 90 + (25 if k % 2 else -25))))
    d.raiz(junto(c, folhas), ct=0.0)
    bs = []
    for k in range(10):
        a = 2 * math.pi * (k + 0.5) / 10 + 0.3
        bs.append(esf(c, (0.15 * math.cos(a), 0.15 * math.sin(a), 0.055), 0.022, "vermelho" if k % 2 == 0 else "ouro", segs=5, aneis=3))
    d.raiz(junto(c, bs), ct=0.004)
    luz = [[], []]
    for k in range(12):
        a = 2 * math.pi * (k + 0.25) / 12
        luz[k % 2].append(esf(c, (0.17 * math.cos(a), 0.17 * math.sin(a), 0.06), 0.015, ["l_am", "l_ver", "l_az"][k % 3], segs=5, aneis=3))
    d.raiz(junto(c, luz[0]), luz=True, ct=0)
    g = d.g("luz")
    d.p(g, junto(c, luz[1]), luz=True, ct=0)
    c.piscar(g, [(a, a + 24) for a in range(0, LOOP, 48)])
    d.raiz(laco(c, (0, -0.15, 0.07), 0.075, "vermelho", prof=0.03), ct=0.006)
    g = d.g("sino", pivo=(0, -0.2, 0.07))
    d.p(g, c.cilindro((0, -0.26, 0.07), 0.055, 0.04, "ouro", r_topo=0.012, segs=10), ct=0.005)
    d.p(g, esf(c, (0, -0.265, 0.07), 0.012, "marrom", segs=5, aneis=3), ct=0.002)
    balancar(c, g, 20, ciclos=3)
    d.raiz(estrela(c, (0, 0.0, 0.065), 0.05, "ouro", prof=0.025), ct=0.005)


def ev_natal(c):
    for f in (natal_parede, natal_teto, natal_chao_e, natal_chao_d, natal_mesa, natal_porta):
        f(c)


# ================================================================ ANO NOVO
def an_teto(c):
    d = D(c, "teto", CT["teto"])

    def bandeira(i, x, y, d, g):
        cor = "ouro" if i % 2 == 0 else "prata"
        d.p(g, poly(c, [(-0.075, 0), (0.075, 0), (0, -0.2)], 0.012, cor, (x, y - 0.01, 0)), ct=0.005)
        d.p(g, poly(c, [(-0.03, -0.045), (0.03, -0.045), (0, -0.1)], 0.015, "prata" if i % 2 == 0 else "ouro", (x, y - 0.01, 0.002)), ct=0)
    varal(c, d, 11, bandeira, "marrom", amp=10, grupo=3)
    g = d.g("brilho", pivo=(0, -0.1, 0))
    for x in (-0.6, 0.0, 0.6):
        y = sag(x)
        d.p(g, c.tubo([(x, y, 0), (x, y - 0.05, 0)], 0.003, segs=4, linhas="marrom"), ct=0)
        d.p(g, estrela(c, (x, y - 0.1, 0.01), 0.04, "l_branco", prof=0.015, n=4, r=0.01), luz=True, ct=0)
        d.p(g, estrela(c, (x, y - 0.1, 0.0), 0.055, "l_am", prof=0.012, n=4, r=0.014), luz=True, ct=0)
    pulsar(c, g, 0.3, ciclos=4)


def an_parede(c):
    d = D(c, "parede", CT["parede"])
    d.raiz(c.cilindro((0, 0, -0.01), 0.04, 0.27, "creme", eixo="z", segs=20), ct=0.01)
    d.raiz(c.toro((0, 0, 0.03), 0.27, 0.03, "ouro", segs=20, segs_tubo=6, rot=(90, 0, 0)), ct=0.008)
    ticks = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        r0, r1 = (0.19, 0.245) if k % 3 == 0 else (0.22, 0.245)
        ticks.append(c.caixa(((r0 + r1) / 2 * math.sin(a), (r0 + r1) / 2 * math.cos(a), 0.035),
                             (0.022 if k % 3 == 0 else 0.012, r1 - r0, 0.01), "azul_esc", rot=(0, 0, -math.degrees(a))))
    d.raiz(junto(c, ticks), ct=0)
    d.raiz(poly(c, [(-0.018, 0), (0.018, 0), (0.012, 0.13), (-0.012, 0.13)], 0.012, "azul_esc", (0, 0, 0.045), rot=(0, 0, 20)), ct=0.003)
    d.raiz(poly(c, [(-0.012, 0), (0.012, 0), (0.008, 0.19), (-0.008, 0.19)], 0.012, "azul_esc", (0, 0, 0.055), rot=(0, 0, -3)), ct=0.003)
    g = d.g("seg", pivo=(0, 0, 0.065))
    d.p(g, poly(c, [(-0.005, -0.05), (0.005, -0.05), (0.004, 0.22), (-0.004, 0.22)], 0.008, "vermelho", (0, 0, 0.065)), ct=0)
    d.p(g, esf(c, (0, 0, 0.065), 0.02, "vermelho", segs=8, aneis=5), ct=0.003)
    c.girar(g, "z", -4)
    for sx in (-1, 1):  # serpentinas
        d.raiz(c.tubo([(sx * 0.32, 0.26, 0.0), (sx * 0.38, 0.1, 0.0), (sx * 0.30, -0.05, 0.0), (sx * 0.4, -0.2, 0.0), (sx * 0.34, -0.3, 0.0)],
                      0.01, 0.003, segs=4, linhas="prata"), ct=0)
    g = d.g("faiscas", pivo=(0, 0, 0.05))
    pts = [(-0.46, 0.2, 0.05, 0.07), (0.46, 0.22, 0.05, 0.08), (-0.5, -0.12, 0.05, 0.06), (0.5, -0.1, 0.05, 0.07), (0, 0.33, 0.05, 0.06)]
    d.p(g, junto(c, [estrela(c, (x, y, z), r, "l_am", prof=0.015, n=4, r=r * 0.2) for x, y, z, r in pts]), luz=True, ct=0)
    pulsar(c, g, 0.35, ciclos=4)
    d.raiz(junto(c, [estrela(c, (-0.3, 0.3, 0.02), 0.04, "prata", prof=0.015), estrela(c, (0.32, -0.28, 0.02), 0.04, "ouro", prof=0.015),
                     estrela(c, (-0.28, -0.3, 0.02), 0.035, "ouro", prof=0.015)]), ct=0.004)


def balao(c, d, g, x, yc, r, cor, base, esc=(0.86, 1.12, 0.86), estrela_cor=None):
    d.p(g, esf(c, (x, yc, 0), r, cor, esc=esc, segs=10, aneis=7), ct=0.009)
    d.p(g, c.cilindro((x, yc - r * esc[1] - 0.025, 0), 0.03, 0.014, cor, r_topo=0.004, segs=6), ct=0.003)
    d.p(g, c.tubo([(x, yc - r * esc[1] - 0.025, 0), (x - 0.02, (yc + base[1]) / 2 - 0.1, 0), (base[0], base[1], base[2])],
                  0.0035, segs=4, linhas="prata"), ct=0)
    if estrela_cor:
        d.p(g, estrela(c, (x, yc + 0.02, r * 0.86), r * 0.45, estrela_cor, prof=0.015), ct=0.003)


def an_chao_e(c):
    d = D(c, "chao_e", CT["chao"])
    d.raiz(esf(c, (0, 0.07, 0), 0.1, "azul_esc", esc=(1.2, 0.8, 1.0), segs=10, aneis=6), ct=0.008)
    d.raiz(laco(c, (0, 0.1, 0.1), 0.05, "ouro", prof=0.02, ponta=False), ct=0.004)
    g = d.g("bal_a", pivo=(0, 0.12, 0))
    balao(c, d, g, -0.1, 0.62, 0.15, "ouro", (0, 0.12, 0), estrela_cor="prata")
    balao(c, d, g, 0.14, 0.76, 0.14, "prata", (0, 0.12, 0), estrela_cor="ouro")
    balancar(c, g, 5, ciclos=1)
    g = d.g("bal_b", pivo=(0, 0.12, 0))
    balao(c, d, g, 0.02, 0.5, 0.12, "ouro", (0, 0.12, 0), estrela_cor="vermelho")
    balancar(c, g, 6, ciclos=2, fase=0.3, eixo="x")


def an_chao_d(c):
    d = D(c, "chao_d", CT["chao"])
    d.raiz(c.cilindro((0, 0, 0), 0.04, 0.13, "azul_esc", segs=10, r_topo=0.11), ct=0.008)
    d.raiz(c.cilindro((0, 0.04, 0), 0.22, 0.05, "vermelho", segs=8), ct=0.008)
    for yy in (0.08, 0.2):
        d.raiz(c.cilindro((0, yy, 0), 0.025, 0.054, "ouro", segs=8), ct=0.003)
    d.raiz(c.cilindro((0, 0.26, 0), 0.05, 0.05, "prata", r_topo=0.008, segs=8), ct=0.005)
    d.raiz(c.cilindro((0, 0.31, 0), 0.04, 0.008, "marrom", segs=4), ct=0)
    for k, (x, y, cor, s0, lcor) in enumerate(((-0.16, 0.62, "l_am", 20, 0), (0.15, 0.72, "l_ro", 90, 1), (0.0, 0.5, "l_az", 160, 2))):
        g = d.g(f"fogo{k}", pivo=(x, y, 0))
        raios = []
        for j in range(10):
            a = 2 * math.pi * j / 10
            L = 0.17 if j % 2 == 0 else 0.11
            raios.append(poly(c, [(0, -0.012), (L, -0.004), (L, 0.004), (0, 0.012)], 0.01, cor,
                              (x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), 0.0), rot=(0, 0, math.degrees(a))))
            raios.append(esf(c, (x + (L + 0.035) * math.cos(a), y + (L + 0.035) * math.sin(a), 0), 0.017, "l_branco", segs=5, aneis=3))
        d.p(g, junto(c, raios), luz=True, ct=0)
        explodir(c, g, s0)
    g = d.g("foguete", pivo=(0, 0.3, 0))
    d.p(g, c.cilindro((0, 0.3, 0), 0.07, 0.015, "vermelho", segs=6, r_topo=0.0), ct=0.003)
    d.p(g, esf(c, (0, 0.28, 0), 0.015, "l_fogo2", segs=5, aneis=3), luz=True, ct=0)
    kx = [(0, 0)]
    ky = [(0, 0), (4, 0)]
    esc = [(0, 1e-4)]
    for s0, x1, y1 in ((20, -0.16, 0.3), (90, 0.15, 0.4), (160, 0.0, 0.2)):
        esc += [(s0 - 22, 1e-4), (s0 - 21, 1.0), (s0 - 1, 1.0), (s0, 1e-4)]
        kx += [(s0 - 22, 0), (s0, x1)]
        ky += [(s0 - 22, 0), (s0, y1)]
    kx += [(LOOP, 0)]; ky += [(LOOP, 0)]; esc += [(LOOP, 1e-4)]
    c.chaves_multi(g, {("pos", "x"): sorted(set(kx)), ("pos", "y"): sorted(set(ky)), ("esc", "xyz"): sorted(set(esc))}, interp="LINEAR")


def an_mesa(c):
    d = D(c, "mesa", CT["mesa"])
    d.raiz(c.cilindro((0, 0, 0), 0.02, 0.11, "prata", segs=12, r_topo=0.1), ct=0.007)
    d.raiz(c.cilindro((0, 0.02, 0), 0.13, 0.04, "verde_esc", segs=10, r_topo=0.036), ct=0.006)
    d.raiz(c.cilindro((0, 0.15, 0), 0.05, 0.036, "verde_esc", segs=10, r_topo=0.016), ct=0.005)
    d.raiz(c.cilindro((0, 0.2, 0), 0.045, 0.016, "verde_esc", segs=8), ct=0.004)
    d.raiz(c.cilindro((0, 0.215, 0), 0.04, 0.0185, "ouro", segs=8), ct=0.004)
    d.raiz(c.cilindro((0, 0.045, 0.0), 0.06, 0.0405, "creme", segs=10), ct=0.003)
    d.raiz(estrela(c, (0, 0.075, 0.042), 0.022, "ouro", prof=0.006), ct=0)
    for sx in (-1, 1):  # taças
        x = sx * 0.1
        d.raiz(c.cilindro((x, 0.02, 0.06), 0.005, 0.03, "prata", segs=8), ct=0.003)
        d.raiz(c.cilindro((x, 0.025, 0.06), 0.06, 0.005, "prata", segs=5), ct=0.0)
        d.raiz(c.cilindro((x, 0.085, 0.06), 0.07, 0.015, "branco", r_topo=0.032, segs=8), ct=0.004)
        d.raiz(c.cilindro((x, 0.1, 0.06), 0.005, 0.021, "l_am", segs=8), luz=True, ct=0)
    g = d.g("rolha", pivo=(0, 0.26, 0))
    d.p(g, c.cilindro((0, 0.255, 0), 0.04, 0.014, "madeira", segs=6), ct=0.004)
    d.p(g, c.cilindro((0, 0.255, 0), 0.012, 0.0185, "ouro", segs=6), ct=0.003)
    py = [(0, 0), (100, 0), (106, 0.04), (118, 0.30), (132, 0.45), (150, 0.2), (166, -0.1), (210, -0.1), (211, 0), (LOOP, 0)]
    c.chaves_multi(g, {("pos", "y"): py, ("pos", "x"): [(0, 0), (100, 0), (150, 0.08), (166, 0.12), (210, 0.12), (211, 0), (LOOP, 0)],
                       ("rot", "z"): [(0, 0), (100, 0), (130, 300), (166, 700), (210, 700), (211, 0), (LOOP, 0)],
                       ("esc", "xyz"): [(0, 1), (165, 1), (166, 1e-4), (210, 1e-4), (211, 1.0), (LOOP, 1.0)]}, interp="LINEAR")
    # a rolha reaparece assentada: volta ao repouso no fim (pos/rot zeradas pelo salto de escala invisível)
    g = d.g("espuma", pivo=(0, 0.26, 0))
    d.p(g, junto(c, [esf(c, (0, 0.27, 0), 0.03, "l_branco", esc=(1, 0.8, 1), segs=7, aneis=5), esf(c, (0.02, 0.3, 0.01), 0.022, "l_branco", segs=6, aneis=4),
                     esf(c, (-0.02, 0.32, 0), 0.018, "l_branco", segs=6, aneis=4)]), luz=True, ct=0)
    c.chaves_multi(g, {("esc", "xyz"): [(0, 1e-4), (104, 1e-4), (112, 1.0), (140, 1.3), (165, 0.6), (180, 1e-4), (LOOP, 1e-4)],
                       ("pos", "y"): [(0, 0), (104, 0), (150, 0.0), (180, -0.05), (LOOP, -0.05)]}, interp="LINEAR")
    g = d.g("bolhas", pivo=(0, 0.1, 0.06))
    d.p(g, junto(c, [esf(c, (-0.1, 0.1, 0.06), 0.008, "l_branco", segs=5, aneis=3), esf(c, (-0.095, 0.12, 0.062), 0.006, "l_branco", segs=5, aneis=3),
                     esf(c, (0.1, 0.1, 0.06), 0.008, "l_branco", segs=5, aneis=3), esf(c, (0.104, 0.12, 0.062), 0.006, "l_branco", segs=5, aneis=3)]), luz=True, ct=0)
    ciclo(c, g, 60, 0, dx=0.0, dy=0.12, escala=1.0, ondas=2, amp_x=0.008)


def an_porta(c):
    d = D(c, "porta", CT["porta"])
    d.raiz(c.toro((0, 0, 0), 0.15, 0.035, "ouro", segs=22, segs_tubo=6, rot=(90, 0, 0)), ct=0.007)
    d.raiz(c.toro((0, 0, 0.0), 0.115, 0.012, "prata", segs=22, segs_tubo=4, rot=(90, 0, 0)), ct=0.003)
    for sx in (-1, 1):
        d.raiz(c.tubo([(sx * 0.06, -0.14, 0.04), (sx * 0.1, -0.22, 0.04), (sx * 0.05, -0.3, 0.04), (sx * 0.1, -0.38, 0.04)],
                      0.013, 0.003, segs=4, linhas="prata" if sx < 0 else "ouro"), ct=0)
    g = d.g("estrelas", pivo=(0, 0, 0.05))
    sts = []
    for k in range(8):
        a = 2 * math.pi * k / 8
        sts.append(estrela(c, (0.15 * math.cos(a), 0.15 * math.sin(a), 0.045), 0.05 if k % 2 == 0 else 0.038, "prata" if k % 2 else "ouro", prof=0.02))
    d.p(g, junto(c, sts), ct=0.005)
    c.girar(g, "z", 1)
    d.raiz(estrela(c, (0, 0, 0.03), 0.07, "l_am", prof=0.02, n=4, r=0.018), luz=True, ct=0)
    d.raiz(c.cilindro((0, 0, -0.01), 0.02, 0.115, "azul_esc", eixo="z", segs=16), ct=0.004)


def ev_ano_novo(c):
    for f in (an_parede, an_teto, an_chao_e, an_chao_d, an_mesa, an_porta):
        f(c)
# ---------------------------------------------------------------- mais utilidades
def ovo_bandas(c, pos, r, h, linhas, segs=8, n=7):
    """Ovo em pé (base em pos) feito de anéis; `linhas` (n-1 nomes) dá as faixas coloridas."""
    x, y, z = pos
    caminho = [(x, y + h * i / (n - 1), z) for i in range(n)]
    rad = [max(0.004, r * math.sin(math.pi * i / (n - 1)) ** 0.5 * (1.12 - 0.25 * i / (n - 1))) for i in range(n)]
    return c.tubo(caminho, rad, segs=segs, linhas=linhas)


def margarida(c, pos, r, cor, centro="amarelo", n=6):
    x, y, z = pos
    obs = [poly(c, [(0, 0), (r * 0.36, r * 0.55), (0, r), (-r * 0.36, r * 0.55)], 0.012, cor, (x, y, z), rot=(0, 0, 360 * k / n)) for k in range(n)]
    obs.append(esf(c, (x, y, z + 0.008), r * 0.3, centro, esc=(1, 1, 0.6), segs=5, aneis=3))
    return c.juntar_obs(obs)


def tulipa(c, pos, r, cor):
    x, y, z = pos
    obs = [esf(c, (x, y, z), r, cor, esc=(0.85, 1.1, 0.85), segs=7, aneis=5)]
    for dx in (-0.6, 0.0, 0.6):
        obs.append(poly(c, [(-r * 0.3, 0), (r * 0.3, 0), (0, r * 0.75)], 0.012, cor, (x + dx * r * 0.7, y + r * 0.7, z + 0.01)))
    return c.juntar_obs(obs)


def asas_borboleta(c, pos, s, cor, cor2):
    x, y, z = pos
    obs = []
    for sx in (-1, 1):
        obs.append(poly(c, [(0, 0), (sx * s, s * 0.9), (sx * s * 1.1, s * 0.1)], 0.01, cor, (x, y, z)))
        obs.append(poly(c, [(0, 0), (sx * s * 0.8, -s * 0.8), (sx * s * 0.2, -s * 0.5)], 0.01, cor2, (x, y, z)))
    return c.juntar_obs(obs)


def gomos_guardachuva(c, centro, r, altura, cores, n=8):
    """Copa de guarda-chuva (cone aberto) com gomos coloridos."""
    from mathutils import Vector
    cx, cy, cz = centro
    apex = Vector((cx, cy + altura, cz))
    polis, lin = [], []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        am = (a0 + a1) / 2
        p0 = Vector((cx + r * math.cos(a0), cy, cz + r * math.sin(a0)))
        p1 = Vector((cx + r * math.cos(a1), cy, cz + r * math.sin(a1)))
        pm = Vector((cx + r * 0.92 * math.cos(am), cy + 0.012, cz + r * 0.92 * math.sin(am)))
        pts = [apex, p0, pm, p1]
        nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        ref = Vector((math.cos(am), 0.6, math.sin(am)))
        if nrm.dot(ref) < 0:
            pts = pts[::-1]
        polis.append([tuple(p) for p in pts])
        lin.append(cores[k % len(cores)])
    return c.poligonos(polis, lin)


def serpentina(c, x, y, comp, cor, fase=0.0, n=9, ond=0.028):
    return c.tubo([(x + ond * math.sin(i * 1.3 + fase), y - comp * i / (n - 1), 0) for i in range(n)], 0.011, 0.0035, segs=4, linhas=cor)


# ================================================================ CARNAVAL
def ca_teto(c):
    d = D(c, "teto", CT["teto"])
    cores = ["roxo", "ouro", "verde", "rosa", "azul", "laranja", "vermelho", "ciano", "amarelo"]

    def serp(i, x, y, d, g):
        d.p(g, serpentina(c, x, y, 0.2 + 0.06 * (i % 3), cores[i % 9], fase=i), ct=0.0035)
        d.p(g, esf(c, (x, y, 0), 0.016, cores[(i + 3) % 9], segs=5, aneis=3), ct=0)
    varal(c, d, 9, serp, "roxo", amp=9, grupo=3)
    g = d.g("confete", pivo=(0, -0.05, 0))
    ps = []
    for k, (x, dy) in enumerate(((-0.8, -0.02), (-0.45, -0.1), (-0.1, 0.0), (0.3, -0.06), (0.65, -0.01), (0.9, -0.08))):
        ps.append(poly(c, [(-0.018, -0.018), (0.018, -0.018), (0.018, 0.018), (-0.018, 0.018)], 0.006, cores[k], (x, sag(x) - 0.1 + dy, 0.01), rot=(0, 0, 20 * k)))
    d.p(g, junto(c, ps), ct=0)
    ciclo(c, g, 120, 0, dy=-0.22, ondas=2, amp_x=0.02, escala=1.0)


def ca_parede(c):
    d = D(c, "parede", CT["parede"])
    contorno = [(-0.32, 0.02), (-0.26, 0.14), (-0.12, 0.15), (0, 0.10), (0.12, 0.15), (0.26, 0.14), (0.32, 0.02), (0.28, -0.08),
                (0.14, -0.14), (0.05, -0.06), (0, -0.04), (-0.05, -0.06), (-0.14, -0.14), (-0.28, -0.08)]
    d.raiz(poly(c, [(x * 1.1, y * 1.12 + 0.005) for x, y in contorno], 0.03, "ouro", (0, 0, -0.005)), ct=0.008)
    d.raiz(poly(c, contorno, 0.04, "roxo", (0, 0, 0.003), chanfro=0.006), ct=0.006)
    for sx in (-1, 1):
        olho = [(sx * 0.15 + 0.075 * math.cos(t), 0.0 + 0.04 * math.sin(t) + 0.012 * math.cos(t) * sx) for t in [2 * math.pi * k / 10 for k in range(10)]]
        d.raiz(poly(c, olho, 0.01, "preto", (0, 0, 0.026)), ct=0)
        d.raiz(estrela(c, (sx * 0.22, 0.09, 0.026), 0.03, "ouro", prof=0.008), ct=0)
        d.raiz(esf(c, (sx * 0.03, 0.05, 0.026), 0.012, "ciano", segs=5, aneis=3), ct=0)
    d.raiz(c.tubo([(0.28, -0.08, 0.0), (0.33, -0.3, 0.0)], 0.012, segs=5, linhas="madeira"), ct=0.004)
    plumas = [("rosa", 62, 0.30), ("azul", 38, 0.34), ("ouro", 15, 0.30), ("verde", 85, 0.24)]
    for sx, nome in ((1, "plumas_d"), (-1, "plumas_e")):
        g = d.g(nome, pivo=(sx * 0.27, 0.12, 0.0))
        for cor, ang, L in plumas:
            ang_r = (ang if sx > 0 else 180 - ang)
            ar = math.radians(ang_r)
            p0 = (sx * 0.27, 0.12, 0.0)
            cam = [(p0[0] + L * t * math.cos(ar) + sx * 0.03 * t * t, p0[1] + L * t * math.sin(ar) - 0.02 * t * t * 0, 0.0 - 0.004 * k) for k, t in enumerate((0.0, 0.3, 0.6, 0.85, 1.0))]
            d.p(g, c.tubo(cam, [0.004, 0.026, 0.03, 0.02, 0.003], 0.007, segs=5, linhas=cor), ct=0.004)
        balancar(c, g, 6, ciclos=2, fase=0.0 if sx > 0 else 0.4)
    g = d.g("gema", pivo=(0, 0.06, 0.03))
    d.p(g, estrela(c, (0, 0.085, 0.03), 0.04, "l_ro", prof=0.012, n=4, r=0.01), luz=True, ct=0)
    pulsar(c, g, 0.35, ciclos=4)
    d.raiz(junto(c, [poly(c, [(-0.02, -0.02), (0.02, -0.02), (0.02, 0.02), (-0.02, 0.02)], 0.008, cor, (x, y, 0.01), rot=(0, 0, a))
                     for (x, y, cor, a) in ((-0.1, 0.27, "verde", 20), (0.15, 0.25, "laranja", 50), (-0.45, -0.2, "rosa", 15), (0.45, 0.2, "azul", 70),
                                            (0.05, -0.27, "amarelo", 30), (-0.5, 0.12, "ouro", 40))]), ct=0)


def ca_chao_e(c):
    d = D(c, "chao_e", CT["chao"])
    for gx, gz in ((-0.22, -0.18), (0.22, -0.18), (0.0, -0.3)):
        d.raiz(c.tubo([(gx, 0.0, gz), (gx * 0.3, 0.4, -0.06)], 0.016, segs=5, linhas="madeira"), ct=0.005)
    g = d.g("pandeiro", pivo=(0, 0.5, 0))
    d.p(g, c.cilindro((0, 0.5, -0.04), 0.1, 0.29, "madeira", eixo="z", segs=18), ct=0.010)
    d.p(g, c.cilindro((0, 0.5, 0.055), 0.012, 0.25, "creme", eixo="z", segs=18), ct=0.004)
    d.p(g, estrela(c, (0, 0.5, 0.075), 0.1, "vermelho", prof=0.01), ct=0)
    d.p(g, esf(c, (0, 0.5, 0.08), 0.03, "ouro", esc=(1, 1, 0.5), segs=7, aneis=4), ct=0)
    tremer(c, g, "z", 3, [(30, 90), (150, 210)], periodo=6)
    g2 = d.g("platinelas", pivo=(0, 0.5, 0.0), pai="pandeiro")
    pl = []
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        pl.append(c.cilindro((0.29 * math.cos(a), 0.5 + 0.29 * math.sin(a), -0.02), 0.012, 0.045, "prata", eixo="z", segs=8))
        pl.append(c.cilindro((0.29 * math.cos(a), 0.5 + 0.29 * math.sin(a), 0.016), 0.012, 0.045, "ouro", eixo="z", segs=8))
    d.p(g2, junto(c, pl), ct=0.003)
    tremer(c, g2, "z", 8, [(30, 90), (150, 210)], periodo=4)
    g3 = d.g("fitas", pivo=(0.2, 0.7, 0.05), pai="pandeiro")
    for k, (cor, off) in enumerate((("rosa", 0.0), ("azul", 0.05), ("verde", 0.1))):
        d.p(g3, c.tubo([(0.2 + off, 0.7 - off, 0.06), (0.28 + off, 0.62 - off, 0.06), (0.3 + off, 0.5 - off, 0.06), (0.36 + off, 0.4 - off, 0.06)], 0.012, 0.004, segs=4, linhas=cor), ct=0.003)
    balancar(c, g3, 10, ciclos=2)


def ca_chao_d(c):
    d = D(c, "chao_d", CT["chao"])
    d.raiz(c.cilindro((0, 0, 0), 0.24, 0.14, "roxo", segs=12, r_topo=0.12), ct=0.009)
    for yy in (0.04, 0.17):
        d.raiz(c.cilindro((0, yy, 0), 0.03, 0.142 - yy * 0.1, "ouro", segs=12), ct=0.003)
    d.raiz(c.cilindro((0, 0.24, 0), 0.02, 0.15, "vermelho", segs=12), ct=0.006)
    g = d.g("chapeu", pivo=(0, 0.26, 0))
    d.p(g, c.cilindro((0, 0.26, 0), 0.06, 0.1, "ouro", segs=12, r_topo=0.09), ct=0.007)
    d.p(g, esf(c, (0, 0.32, 0), 0.09, "vermelho", esc=(1, 0.8, 1), segs=10, aneis=5), ct=0.007)
    bells = []
    for sx, c1, c2, tip in ((-1, "vermelho", "amarelo", (-0.37, 0.24)), (1, "azul", "verde", (0.37, 0.24)), (0, "verde", "roxo", (0.15, 0.62))):
        if sx == 0:
            cam = [(0, 0.34, 0), (0, 0.47, 0), (0.06, 0.57, 0), (0.15, 0.62, 0)]
            rad = [0.075, 0.055, 0.035, 0.02]
        else:
            cam = [(sx * 0.07, 0.33, 0), (sx * 0.2, 0.41, 0), (sx * 0.31, 0.38, 0), (sx * 0.37, 0.29, 0)]
            rad = [0.075, 0.055, 0.035, 0.02]
        d.p(g, c.tubo(cam, rad, segs=7, linhas=[c1, c2, c1]), ct=0.006)
        bells.append(esf(c, (cam[-1][0], cam[-1][1] - 0.02, 0), 0.03, "ouro", segs=7, aneis=5))
    g2 = d.g("sinos", pivo=(0, 0.4, 0), pai="chapeu")
    d.p(g2, junto(c, bells), ct=0.004)
    tremer(c, g2, "y", 0.012, [(30, 100), (150, 220)], periodo=5, tipo="pos")
    balancar(c, g, 5, ciclos=1)


def ca_mesa(c):
    d = D(c, "mesa", CT["mesa"])
    d.raiz(c.cilindro((0, 0, 0), 0.015, 0.1, "roxo", segs=12, r_topo=0.09), ct=0.006)
    g = d.g("guarda", pivo=(0, 0.1, 0))
    d.p(g, c.cilindro((0, 0.015, 0), 0.19, 0.008, "madeira", segs=5), ct=0.003)
    d.p(g, gomos_guardachuva(c, (0, 0.17, 0), 0.15, 0.09, ["vermelho", "amarelo", "verde", "azul", "rosa", "laranja", "roxo", "ciano"]), ct=0.006)
    d.p(g, esf(c, (0, 0.265, 0), 0.016, "ouro", segs=6, aneis=4), ct=0.003)
    d.p(g, c.tubo([(0, 0.0, 0), (0, 0.03, 0)], 0.01, segs=5, linhas="madeira"), ct=0)
    c.girar(g, "y", 2)
    g = d.g("confete", pivo=(0, 0.3, 0))
    cores = ["rosa", "amarelo", "azul", "verde", "laranja", "roxo"]
    ps = [poly(c, [(-0.012, -0.012), (0.012, -0.012), (0.012, 0.012), (-0.012, 0.012)], 0.005, cores[k], (0.11 * math.cos(2.1 * k), 0.3 - 0.015 * k, 0.11 * math.sin(2.1 * k)), rot=(20 * k, 30 * k, 50 * k)) for k in range(6)]
    d.p(g, junto(c, ps), ct=0)
    ciclo(c, g, 80, 0, dy=-0.3, ondas=2, amp_x=0.02, escala=1.0)


def ca_porta(c):
    d = D(c, "porta", CT["porta"])
    d.raiz(c.toro((0, 0, 0), 0.1, 0.025, "ouro", segs=20, segs_tubo=6, rot=(90, 0, 0)), ct=0.006)
    g = d.g("plumas", pivo=(0, 0, 0.0))
    cores = ["rosa", "azul", "laranja", "verde", "roxo", "amarelo"]
    for k in range(12):
        a = 360 * k / 12
        d.p(g, poly(c, folha_pts(0.085, 0.2), 0.012, cores[k % 6], (0.1 * math.cos(math.radians(a + 90)), 0.1 * math.sin(math.radians(a + 90)), 0.0), rot=(0, 0, a)), ct=0.005)
    c.girar(g, "z", 1)
    g = d.g("gema", pivo=(0, 0, 0.03))
    d.p(g, c.cilindro((0, 0, 0.0), 0.03, 0.065, "roxo", eixo="z", segs=12), ct=0.005)
    d.p(g, estrela(c, (0, 0, 0.04), 0.06, "l_am", prof=0.012, n=5), luz=True, ct=0)
    pulsar(c, g, 0.2, ciclos=4)


def ev_carnaval(c):
    for f in (ca_parede, ca_teto, ca_chao_e, ca_chao_d, ca_mesa, ca_porta):
        f(c)


# ================================================================ PÁSCOA
def pa_teto(c):
    d = D(c, "teto", CT["teto"])
    pares = [("rosa", "branco"), ("ciano", "amarelo"), ("verde", "branco"), ("amarelo", "rosa"), ("rosa_claro", "azul"), ("verde", "rosa"),
             ("ciano", "branco"), ("amarelo", "verde"), ("rosa", "amarelo")]

    def ovo_i(i, x, y, d, g):
        c1, c2 = pares[i % 9]
        d.p(g, c.tubo([(x, y, 0), (x, y - 0.05, 0)], 0.003, segs=4, linhas="marrom"), ct=0)
        d.p(g, ovo_bandas(c, (x, y - 0.17, 0), 0.058, 0.12, [c1, c2, c2, c1, c1, c1], segs=8, n=7), ct=0.006)
    varal(c, d, 9, ovo_i, "verde_esc", amp=8, grupo=3)
    ls = []
    for k in range(7):
        x = -0.9 + 0.3 * k
        ls.append(poly(c, folha_pts(0.05, 0.1), 0.01, "verde", (x, sag(x) + 0.0, 0.0), rot=(0, 0, 60 if k % 2 else -60)))
    d.raiz(junto(c, ls), ct=0.003)


def pa_parede(c):
    d = D(c, "parede", CT["parede"])
    for sx, nome, cores in ((-1, "flores_e", ("rosa", "vermelho", "amarelo")), (1, "flores_d", ("amarelo", "roxo", "rosa"))):
        g = d.g(nome, pivo=(sx * 0.46, 0.15, 0.0))
        cam = [(sx * (0.46 - 0.115 * i), 0.15 - 0.06 * math.sin(math.pi * i / 4) * 1.2 - 0.03 * i, 0.0) for i in range(5)]
        d.p(g, c.tubo(cam, 0.012, segs=5, linhas="verde_esc"), ct=0.003)
        for i in range(1, 5):
            x, y, _ = cam[i]
            d.p(g, poly(c, [(0, 0), (0.025, 0.06), (0, 0.13), (-0.025, 0.06)], 0.01, "verde", (x, y, 0.01), rot=(0, 0, -sx * (60 + 15 * i))), ct=0.0)
        fl = [margarida(c, (cam[1][0], cam[1][1] + 0.05, 0.03), 0.09, "branco"), margarida(c, (cam[3][0], cam[3][1] + 0.06, 0.03), 0.075, cores[0])]
        d.p(g, junto(c, fl), ct=0.0)
        d.p(g, tulipa(c, (cam[2][0], cam[2][1] + 0.08, 0.03), 0.055, cores[1]), ct=0.0)
        d.p(g, c.tubo([(cam[2][0], cam[2][1], 0), (cam[2][0], cam[2][1] + 0.06, 0.03)], 0.008, segs=4, linhas="verde_esc"), ct=0)
        d.p(g, tulipa(c, (cam[4][0], cam[4][1] + 0.1, 0.03), 0.05, cores[2]), ct=0.0)
        balancar(c, g, 4, ciclos=1, fase=0.0 if sx < 0 else 0.5)
    # ovo central pendurado com fita
    d.raiz(c.tubo([(0, 0.3, 0), (0, 0.15, 0)], 0.004, segs=4, linhas="marrom"), ct=0)
    d.raiz(ovo_bandas(c, (0, -0.12, 0.02), 0.09, 0.26 * 0.8, ["rosa", "branco", "ciano", "ciano", "rosa", "rosa"], segs=10, n=7), ct=0.008)
    d.raiz(laco(c, (0, 0.12, 0.02), 0.05, "amarelo", prof=0.02, ponta=True), ct=0.005)
    g = d.g("borboleta", pivo=(0, 0.1, 0.04))
    d.p(g, c.cilindro((0, 0.07, 0.04), 0.06, 0.008, "preto", segs=4), ct=0)
    c.oscilar_multi(g, [("pos", "x", 0.2, 1, 0.0), ("pos", "y", 0.05, 2, 0.25), ("rot", "z", 12, 1, 0.25)])
    g2 = d.g("asas", pivo=(0, 0.1, 0.04), pai="borboleta")
    d.p(g2, asas_borboleta(c, (0, 0.1, 0.045), 0.06, "laranja", "amarelo"), ct=0.003)
    c.oscilar(g2, "esc", "x", 0.65, ciclos=20)


def pa_chao_e(c):
    d = D(c, "chao_e", CT["chao"])
    d.raiz(c.cilindro((0, 0, 0), 0.2, 0.2, "madeira", segs=12, r_topo=0.27), ct=0.009)
    for yy, r in ((0.06, 0.223), (0.13, 0.245)):
        d.raiz(c.toro((0, yy, 0), r, 0.012, "marrom", segs=12, segs_tubo=4), ct=0)
    d.raiz(c.toro((0, 0.2, 0), 0.27, 0.02, "marrom", segs=12, segs_tubo=4), ct=0.0)
    arco = [(0.26 * math.cos(math.radians(a)), 0.2 + 0.26 * math.sin(math.radians(a)), 0) for a in range(0, 181, 30)]
    d.raiz(c.tubo(arco, 0.016, segs=5, linhas="marrom"), ct=0.004)
    gr = [poly(c, [(-0.02, 0), (0.02, 0), (0.0, 0.12)], 0.01, "verde" if k % 2 else "verde_esc", (0.2 * math.cos(2 * math.pi * k / 9), 0.2, 0.2 * math.sin(2 * math.pi * k / 9)),
               rot=(0, 90 - 40 * k, 0)) for k in range(9)]
    d.raiz(junto(c, gr), ct=0.003)
    cor_e = ["rosa", "ciano", "amarelo", "verde", "rosa_claro", "roxo"]
    es = [ovo(c, (0.14 * math.cos(1.0 + k), 0.27, 0.14 * math.sin(1.0 + k) + 0.04), 0.06, cor_e[k % 6], segs=8) for k in range(5) if k != 0]
    d.raiz(junto(c, es), ct=0.005)
    g = d.g("ovo", pivo=(0, 0.2, 0.1))
    d.p(g, c.tubo([(0, 0.2, 0.1), (0, 0.23, 0.1), (0, 0.27, 0.1), (0, 0.31, 0.1)], [0.01, 0.055, 0.075, 0.08], segs=10, linhas=["branco", "rosa", "branco"]), ct=0.007)
    keys = [(0, 0), (30, 0), (38, -8), (46, 8), (54, -12), (62, 12), (70, -14), (78, 14), (86, -6), (94, 0), (LOOP, 0)]
    c.chaves(g, "rot", "z", keys, interp="BEZIER")
    g2 = d.g("casca", pivo=(0, 0.31, 0.1), pai="ovo")
    d.p(g2, c.tubo([(0, 0.31, 0.1), (0, 0.35, 0.1), (0, 0.39, 0.1), (0, 0.42, 0.1)], [0.08, 0.075, 0.055, 0.01], segs=10, linhas=["rosa", "branco", "rosa"]), ct=0.007)
    d.p(g2, junto(c, [poly(c, [(-0.025, 0), (0.025, 0), (0, 0.04)], 0.012, "rosa", (0.07 * math.cos(2 * math.pi * k / 5), 0.3, 0.1 + 0.07 * math.sin(2 * math.pi * k / 5)), rot=(0, 90 - 72 * k, 0)) for k in range(5)]), ct=0)
    c.chaves_multi(g2, {("pos", "y"): [(0, 0), (100, 0), (112, 0.12), (130, 0.1), (212, 0.1), (232, 0), (LOOP, 0)],
                        ("pos", "x"): [(0, 0), (100, 0), (118, 0.1), (130, 0.12), (212, 0.12), (232, 0), (LOOP, 0)],
                        ("rot", "z"): [(0, 0), (100, 0), (124, -55), (212, -55), (232, 0), (LOOP, 0)]})
    g3 = d.g("pintinho", pivo=(0, 0.28, 0.1), pai="ovo")
    d.p(g3, esf(c, (0, 0.33, 0.1), 0.058, "amarelo", segs=8, aneis=6), ct=0.006)
    d.p(g3, esf(c, (0, 0.41, 0.105), 0.044, "amarelo", segs=8, aneis=6), ct=0.006)
    d.p(g3, c.cilindro((0, 0.405, 0.145), 0.03, 0.014, "laranja", eixo="z", r_topo=0.0, segs=4), ct=0.003)
    d.p(g3, junto(c, [esf(c, (-0.02, 0.425, 0.142), 0.008, "preto", segs=4, aneis=3), esf(c, (0.02, 0.425, 0.142), 0.008, "preto", segs=4, aneis=3)]), ct=0)
    d.p(g3, junto(c, [poly(c, [(0, 0), (-0.05, -0.01), (-0.03, -0.05)], 0.01, "amarelo", (-0.05, 0.34, 0.1)), poly(c, [(0, 0), (0.05, -0.01), (0.03, -0.05)], 0.01, "amarelo", (0.05, 0.34, 0.1))]), ct=0.003)
    c.chaves_multi(g3, {("esc", "xyz"): [(0, 1e-4), (104, 1e-4), (124, 1.0), (200, 1.0), (222, 1e-4), (LOOP, 1e-4)],
                        ("pos", "y"): [(0, 0), (124, 0), (140, 0.03), (156, 0), (172, 0.03), (188, 0), (LOOP, 0)]})


def pa_chao_d(c):
    d = D(c, "chao_d", CT["chao"])
    d.raiz(esf(c, (0, 0.2, 0), 0.2, "chocolate", esc=(1.0, 1.1, 0.9), segs=10, aneis=7), ct=0.009)
    d.raiz(esf(c, (0, 0.53, 0.02), 0.15, "chocolate", esc=(1, 0.95, 0.95), segs=10, aneis=7), ct=0.009)
    d.raiz(junto(c, [esf(c, (sx * 0.1, 0.04, 0.12), 0.09, "chocolate", esc=(1, 0.5, 1.2), segs=8, aneis=5) for sx in (-1, 1)]), ct=0.007)
    d.raiz(esf(c, (0, 0.18, -0.2), 0.07, "branco", segs=7, aneis=5), ct=0.006)
    d.raiz(junto(c, [esf(c, (sx * 0.06, 0.55, 0.15), 0.02, "preto", segs=5, aneis=4) for sx in (-1, 1)]), ct=0)
    d.raiz(esf(c, (0, 0.5, 0.165), 0.028, "rosa", esc=(1.2, 0.8, 0.8), segs=6, aneis=4), ct=0.003)
    d.raiz(c.toro((0, 0.37, 0.0), 0.12, 0.018, "ouro", segs=12, segs_tubo=4), ct=0.0)
    d.raiz(laco(c, (0, 0.36, 0.13), 0.07, "ouro", prof=0.03, ponta=True), ct=0.006)
    d.raiz(esf(c, (0, 0.29, 0.14), 0.03, "amarelo", segs=7, aneis=5), ct=0.004)
    d.raiz(coracao(c, (0, 0.2, 0.19), 0.12, "ouro", prof=0.02), ct=0.004)
    for sx, nome, f in ((-1, "orelha_e", 0.0), (1, "orelha_d", 0.5)):
        g = d.g(nome, pivo=(sx * 0.07, 0.64, 0.0))
        d.p(g, esf(c, (sx * 0.07, 0.8, 0.0), 0.12, "chocolate", esc=(0.36, 1.0, 0.25), segs=8, aneis=6), ct=0.007)
        d.p(g, esf(c, (sx * 0.07, 0.8, 0.03), 0.09, "rosa", esc=(0.28, 1.0, 0.1), segs=7, aneis=5), ct=0)
        ini = 40 if sx < 0 else 150
        c.chaves(g, "rot", "z", [(0, 0), (ini, 0), (ini + 6, -sx * 25), (ini + 14, sx * 8), (ini + 22, -sx * 20), (ini + 32, 0), (LOOP, 0)])


def pa_mesa(c):
    d = D(c, "mesa", CT["mesa"])
    d.raiz(c.cilindro((0, 0, 0), 0.015, 0.11, "branco", segs=12), ct=0.005)
    g = d.g("ovo", pivo=(0, 0.015, 0))
    d.p(g, ovo_bandas(c, (0, 0.015, 0), 0.1, 0.22, ["roxo", "ouro", "ouro", "roxo", "roxo", "ouro"], segs=10, n=7), ct=0.008)
    d.p(g, c.toro((0, 0.1, 0), 0.098, 0.012, "rosa", segs=12, segs_tubo=4), ct=0.003)
    d.p(g, c.cilindro((0, 0.225, 0), 0.04, 0.025, "ouro", segs=6, r_topo=0.045), ct=0.004)
    d.p(g, laco(c, (0, 0.215, 0.05), 0.045, "rosa", prof=0.02, ponta=False), ct=0.004)
    balancar(c, g, 3, ciclos=2)
    g = d.g("brilho", pivo=(0.06, 0.2, 0.1))
    d.p(g, junto(c, [estrela(c, (0.07, 0.2, 0.1), 0.035, "l_branco", prof=0.01, n=4, r=0.008), estrela(c, (-0.08, 0.1, 0.1), 0.025, "l_am", prof=0.01, n=4, r=0.006)]), luz=True, ct=0)
    pulsar(c, g, 0.4, ciclos=3)


def pa_porta(c):
    d = D(c, "porta", CT["porta"])
    d.raiz(c.toro((0, 0, 0), 0.14, 0.035, "verde", segs=18, segs_tubo=5, rot=(90, 0, 0)), ct=0.007)
    cores = ["rosa", "amarelo", "branco", "roxo", "ciano", "vermelho"]
    fs = []
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.4
        fs.append(margarida(c, (0.14 * math.cos(a), 0.14 * math.sin(a), 0.045), 0.05, cores[k % 6], n=5))
    d.raiz(junto(c, fs), ct=0.0)
    d.raiz(junto(c, [c.esfera((0.14 * math.cos(a), 0.14 * math.sin(a), 0.05), 0.03, col, segs=6, aneis=4, escala=(0.8, 1, 0.8)) for a, col in ((2.9, "rosa"), (3.5, "ciano"), (4.1, "amarelo"))]), ct=0.0)
    g = d.g("laco_g", pivo=(0, -0.14, 0.05))
    d.p(g, laco(c, (0, -0.14, 0.06), 0.07, "amarelo", prof=0.025), ct=0.006)
    balancar(c, g, 6, ciclos=2)
    g = d.g("borboleta", pivo=(0, 0, 0.06))
    d.p(g, asas_borboleta(c, (0, 0.2, 0.06), 0.045, "laranja", "amarelo"), ct=0.003)
    d.p(g, c.cilindro((0, 0.17, 0.06), 0.06, 0.007, "preto", segs=4), ct=0)
    c.girar(g, "z", -1)


def ev_pascoa(c):
    for f in (pa_parede, pa_teto, pa_chao_e, pa_chao_d, pa_mesa, pa_porta):
        f(c)


def rosa_flor(c, pos, r, cor="vermelho", cor2="vinho"):
    x, y, z = pos
    return c.juntar_obs([esf(c, (x, y, z), r, cor2, esc=(1, 0.75, 1), segs=7, aneis=4),
                         esf(c, (x, y + r * 0.35, z), r * 0.62, cor, esc=(1, 0.8, 1), segs=6, aneis=4),
                         esf(c, (x, y + r * 0.62, z), r * 0.3, cor2, segs=5, aneis=3)])


def abobora(c, centro, r, linha, lobos=7, achat=0.78, nu=14, nv=7):
    cx, cy, cz = centro

    def fn(s, t):
        th, ph = 2 * math.pi * s, math.pi * t
        rho = r * (1 + 0.09 * math.cos(lobos * th))
        return (cx + rho * math.sin(ph) * math.cos(th), cy + r * achat * math.cos(ph), cz + rho * math.sin(ph) * math.sin(th))
    ob = c.folha(fn, nu, nv, linha)
    return c.aplicar(ob)


def coracao_deitado(c, centro, w, linha, prof=0.05):
    return c.extrudar(ccw(coracao_pts(w)), prof, linha, "xz", centro)


# ================================================================ NAMORADOS
def na_teto(c):
    d = D(c, "teto", CT["teto"])
    cores = ["vermelho", "rosa", "vinho", "rosa_claro", "vermelho"]

    def cor_i(i, x, y, d, g):
        d.p(g, c.tubo([(x, y, 0), (x, y - 0.04, 0)], 0.003, segs=4, linhas="branco"), ct=0)
        d.p(g, coracao(c, (x, y - 0.1, 0), 0.115, cores[i % 5], prof=0.03), ct=0.006)
    varal(c, d, 9, cor_i, "rosa", amp=9, grupo=3)
    g = d.g("brilho", pivo=(0, -0.1, 0))
    d.p(g, junto(c, [coracao(c, (x, sag(x) - 0.1 + dy, 0.02), 0.05, "l_ro", prof=0.01) for x, dy in ((-0.62, 0.0), (0.0, -0.02), (0.65, 0.0))]), luz=True, ct=0)
    pulsar(c, g, 0.25, ciclos=5)


def na_parede(c):
    d = D(c, "parede", CT["parede"])
    d.raiz(c.caixa((0, -0.05, 0), (0.58, 0.38, 0.03), "creme", chanfro=0.006), ct=0.008)
    g = d.g("carta", pivo=(0, 0.0, 0))
    d.p(g, c.caixa((0, 0.1, -0.006), (0.46, 0.3, 0.012), "branco"), ct=0.005)
    for k in range(3):
        d.p(g, poly(c, [(-0.17, 0.12 + 0.045 * k), (0.17, 0.12 + 0.045 * k), (0.17, 0.125 + 0.045 * k), (-0.17, 0.125 + 0.045 * k)], 0.005, "rosa", (0, 0, 0.002)), ct=0)
    c.chaves(g, "pos", "y", [(0, 0), (30, 0), (60, 0.07), (150, 0.07), (180, 0), (LOOP, 0)])
    d.raiz(poly(c, [(-0.29, 0.14), (0.29, 0.14), (0.0, -0.1)], 0.02, "rosa", (0, -0.05, 0.02)), ct=0.007)
    g = d.g("selo", pivo=(0, -0.05, 0.05))
    d.p(g, coracao(c, (0, -0.02, 0.05), 0.12, "vermelho", prof=0.03), ct=0.006)
    pulsar(c, g, 0.12, ciclos=5)
    g = d.g("coracoes", pivo=(0, 0.15, 0.04))
    d.p(g, junto(c, [coracao(c, (-0.12, 0.2, 0.04), 0.06, "rosa", prof=0.015), coracao(c, (0.1, 0.24, 0.04), 0.045, "vermelho", prof=0.015)]), ct=0.003)
    ciclo(c, g, 120, 0, dx=0.03, dy=0.18, escala=1.0, ondas=1, amp_x=0.03)
    d.raiz(junto(c, [coracao(c, (x, y, 0.02), w, col, prof=0.015) for x, y, w, col in ((-0.42, 0.2, 0.07, "rosa"), (0.43, 0.22, 0.06, "vermelho"), (-0.4, -0.2, 0.05, "vermelho"), (0.42, -0.18, 0.07, "rosa"))]), ct=0.003)


def na_chao_e(c):
    d = D(c, "chao_e", CT["chao"])
    d.raiz(c.cilindro((0, 0, 0), 0.24, 0.1, "rosa_claro", segs=10, r_topo=0.13), ct=0.008)
    d.raiz(c.cilindro((0, 0.12, 0), 0.04, 0.115, "vermelho", segs=10), ct=0.004)
    g = d.g("buque", pivo=(0, 0.24, 0))
    pos = [(-0.12, 0.5), (0.0, 0.56), (0.12, 0.5), (-0.06, 0.43), (0.07, 0.42)]
    for k, (x, y) in enumerate(pos):
        d.p(g, c.tubo([(x * 0.2, 0.24, 0), (x, y - 0.03, 0.02 * (k % 2))], 0.009, segs=4, linhas="verde_esc"), ct=0.003)
        d.p(g, rosa_flor(c, (x, y, 0.02 * (k % 2)), 0.06, "vermelho" if k % 2 == 0 else "rosa", "vinho" if k % 2 == 0 else "vermelho"), ct=0.0)
    d.p(g, junto(c, [poly(c, folha_pts(0.07, 0.15), 0.01, "verde", (sx * 0.07, 0.3, 0.03), rot=(0, 0, -sx * 55)) for sx in (-1, 1)]), ct=0.003)
    balancar(c, g, 3, ciclos=1)
    for nome, per, fase, (x, y, w) in (("cor_a", 120, 0, (-0.08, 0.6, 0.1)), ("cor_b", 240, 60, (0.1, 0.62, 0.13))):
        g = d.g(nome, pivo=(x, y, 0.05))
        d.p(g, coracao(c, (x, y, 0.05), w, "vermelho" if per == 240 else "rosa", prof=0.03), ct=0.005)
        ciclo(c, g, per, fase, dx=0.03, dy=0.3, escala=1.0, ondas=2, amp_x=0.05)


def na_chao_d(c):
    d = D(c, "chao_d", CT["chao"])
    marrom = "madeira"
    d.raiz(junto(c, [esf(c, (sx * 0.1, 0.05, 0.1), 0.085, marrom, esc=(0.9, 0.6, 1.2), segs=8, aneis=5) for sx in (-1, 1)]), ct=0.007)
    d.raiz(esf(c, (0, 0.24, 0), 0.19, marrom, esc=(1, 1.1, 0.9), segs=10, aneis=7), ct=0.009)
    d.raiz(esf(c, (0, 0.23, 0.12), 0.12, "creme", esc=(1, 1.1, 0.5), segs=8, aneis=6), ct=0.0)
    for sx in (-1, 1):
        d.raiz(esf(c, (sx * 0.2, 0.26, 0.1), 0.07, marrom, esc=(0.8, 1.2, 0.9), segs=7, aneis=5), ct=0.006)
    d.raiz(esf(c, (0, 0.34, 0.0), 0.035, marrom, segs=6, aneis=4), ct=0)
    g = d.g("cabeca", pivo=(0, 0.4, 0))
    d.p(g, esf(c, (0, 0.55, 0.01), 0.15, marrom, esc=(1.05, 0.95, 0.95), segs=10, aneis=7), ct=0.008)
    for sx in (-1, 1):
        d.p(g, esf(c, (sx * 0.12, 0.67, 0.0), 0.06, marrom, segs=7, aneis=5), ct=0.006)
        d.p(g, esf(c, (sx * 0.12, 0.67, 0.03), 0.035, "rosa", esc=(1, 1, 0.5), segs=6, aneis=4), ct=0)
    d.p(g, esf(c, (0, 0.52, 0.12), 0.065, "creme", esc=(1.1, 0.85, 0.9), segs=8, aneis=5), ct=0.004)
    d.p(g, esf(c, (0, 0.545, 0.18), 0.022, "preto", esc=(1.2, 0.8, 0.8), segs=5, aneis=3), ct=0)
    d.p(g, junto(c, [esf(c, (sx * 0.06, 0.58, 0.135), 0.017, "preto", segs=5, aneis=4) for sx in (-1, 1)]), ct=0)
    d.p(g, junto(c, [esf(c, (sx * 0.095, 0.53, 0.12), 0.025, "rosa", esc=(1, 0.7, 0.4), segs=5, aneis=3) for sx in (-1, 1)]), ct=0)
    d.p(g, laco(c, (0, 0.4, 0.1), 0.065, "vermelho", prof=0.03, ponta=False), ct=0.005)
    c.oscilar_multi(g, [("rot", "z", 5, 1, 0.0), ("rot", "y", 4, 1, 0.25)])
    g = d.g("coracao", pivo=(0, 0.22, 0.2))
    d.p(g, coracao(c, (0, 0.22, 0.2), 0.24, "vermelho", prof=0.06), ct=0.008)
    d.p(g, coracao(c, (-0.03, 0.26, 0.235), 0.06, "rosa_claro", prof=0.01), ct=0)
    pulsar(c, g, 0.1, ciclos=5)


def na_mesa(c):
    d = D(c, "mesa", CT["mesa"])
    d.raiz(coracao_deitado(c, (0, 0.03, 0.0), 0.28, "vinho", prof=0.06), ct=0.007)
    d.raiz(coracao_deitado(c, (0, 0.065, 0.0), 0.23, "creme", prof=0.01), ct=0.0)
    d.raiz(junto(c, [esf(c, (x, 0.08, z), 0.032, "chocolate", esc=(1, 0.8, 1), segs=6, aneis=4) for x, z in ((-0.05, -0.03), (0.05, -0.03), (0.0, 0.04), (-0.08, 0.0), (0.08, 0.0))]), ct=0.0)
    d.raiz(junto(c, [estrela(c, (x, 0.095, z), 0.012, "rosa_claro", prof=0.004, rot=(-90, 0, 0)) for x, z in ((-0.05, -0.03), (0.05, -0.03), (0.0, 0.04))]), ct=0)
    g = d.g("tampa", pivo=(0, 0.06, -0.12))
    d.p(g, c.extrudar(ccw(coracao_pts(0.29)), 0.04, "vermelho", "xz", (0, 0.085, 0.0)), ct=0.007)
    d.p(g, c.caixa((0, 0.108, 0.0), (0.035, 0.008, 0.2), "rosa_claro"), ct=0)
    c.chaves(g, "rot", "x", [(0, 0), (40, 0), (70, -105), (160, -105), (192, 0), (LOOP, 0)])
    g = d.g("coracao_up", pivo=(0, 0.1, 0.0))
    d.p(g, coracao(c, (0, 0.2, 0.0), 0.1, "l_ro", prof=0.03), luz=True, ct=0)
    c.chaves_multi(g, {("esc", "xyz"): [(0, 1e-4), (68, 1e-4), (84, 1.0), (140, 1.0), (158, 1e-4), (LOOP, 1e-4)],
                       ("pos", "y"): [(0, -0.1), (68, -0.1), (110, 0.0), (158, 0.06), (LOOP, 0.06)]}, interp="LINEAR")


def na_porta(c):
    d = D(c, "porta", CT["porta"])
    d.raiz(c.toro((0, 0, 0), 0.15, 0.035, "verde_esc", segs=18, segs_tubo=5, rot=(90, 0, 0)), ct=0.007)
    rs = []
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        rs.append(rosa_flor(c, (0.15 * math.cos(a), 0.15 * math.sin(a), 0.05), 0.05, "vermelho" if k % 2 == 0 else "rosa", "vinho" if k % 2 == 0 else "vermelho"))
    d.raiz(junto(c, rs), ct=0.0)
    d.raiz(junto(c, [poly(c, folha_pts(0.04, 0.09), 0.01, "verde", (0.15 * math.cos(a), 0.15 * math.sin(a), 0.03), rot=(0, 0, math.degrees(a) - 90 + 40)) for a in [2 * math.pi * (k + 0.5) / 8 + 0.2 for k in range(8)]]), ct=0.0)
    g = d.g("coracao", pivo=(0, 0, 0.04))
    d.p(g, coracao(c, (0, 0, 0.03), 0.14, "vermelho", prof=0.04), ct=0.007)
    d.p(g, coracao(c, (-0.02, 0.02, 0.055), 0.04, "rosa_claro", prof=0.008), ct=0)
    pulsar(c, g, 0.12, ciclos=5)
    g = d.g("laco_g", pivo=(0, -0.15, 0.06))
    d.p(g, laco(c, (0, -0.15, 0.08), 0.065, "rosa", prof=0.025), ct=0.005)
    balancar(c, g, 6, ciclos=2)


def ev_namorados(c):
    for f in (na_parede, na_teto, na_chao_e, na_chao_d, na_mesa, na_porta):
        f(c)


# ================================================================ FESTA JUNINA
def fj_teto(c):
    d = D(c, "teto", CT["teto"])
    cores = ["vermelho", "amarelo", "azul", "verde", "laranja", "rosa", "roxo"]

    def bandeira(i, x, y, d, g):
        cor = cores[i % 7]
        d.p(g, poly(c, [(-0.06, 0), (0.06, 0), (0.06, -0.14), (0, -0.09), (-0.06, -0.14)], 0.012, cor, (x, y - 0.005, 0)), ct=0.005)
        d.p(g, poly(c, [(-0.025, -0.02), (0.025, -0.02), (0.025, -0.05), (-0.025, -0.05)], 0.014, "branco" if i % 2 else "amarelo", (x, y - 0.005, 0)), ct=0)
    varal(c, d, 14, bandeira, "marrom", amp=11, grupo=5, x_margem=0.06)


def fj_parede(c):
    d = D(c, "parede", CT["parede"])
    d.raiz(esf(c, (0, 0.31, 0.0), 0.02, "ouro", segs=6, aneis=4), ct=0.004)
    g = d.g("chapeu", pivo=(0, 0.3, 0))
    d.p(g, c.cilindro((0, 0, -0.03), 0.03, 0.3, "palha", eixo="z", segs=18), ct=0.009)
    for r in (0.12, 0.22):
        d.p(g, c.toro((0, 0, 0.012), r, 0.007, "madeira", segs=18, segs_tubo=3, rot=(90, 0, 0)), ct=0)
    d.p(g, esf(c, (0, 0, 0.02), 0.17, "palha", esc=(1, 1, 0.75), segs=12, aneis=6), ct=0.008)
    d.p(g, c.toro((0, 0, 0.04), 0.14, 0.028, "vermelho", segs=16, segs_tubo=5, rot=(90, 0, 0)), ct=0.005)
    d.p(g, junto(c, [margarida(c, (-0.14, 0.14, 0.15), 0.07, "branco"), margarida(c, (-0.09, 0.07, 0.16), 0.05, "rosa")]), ct=0.0)
    d.p(g, junto(c, [poly(c, [(-0.03, 0), (0.03, 0), (0, 0.08)], 0.01, "verde", (-0.2, 0.08, 0.13), rot=(0, 0, 40 * k)) for k in range(3)]), ct=0.0)
    balancar(c, g, 3, ciclos=1)
    g2 = d.g("fitas", pivo=(0.14, 0.0, 0.1), pai="chapeu")
    for k, cor in enumerate(("vermelho", "amarelo", "azul")):
        d.p(g2, c.tubo([(0.12 + 0.02 * k, -0.01, 0.12), (0.17 + 0.025 * k, -0.1, 0.12), (0.15 + 0.03 * k, -0.2, 0.12), (0.2 + 0.03 * k, -0.28, 0.12)], 0.011, 0.003, segs=4, linhas=cor), ct=0.003)
    balancar(c, g2, 9, ciclos=2, fase=0.3)
    d.raiz(esf(c, (0, 0.31, 0.0), 0.02, "ouro", segs=6, aneis=4), ct=0.004)


def fj_chao_e(c):
    d = D(c, "chao_e", CT["chao"])
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        x, z = 0.2 * math.cos(a), 0.2 * math.sin(a)
        d.raiz(c.cilindro((x, 0.035, z), 0.3, 0.032, "madeira" if k % 2 else "marrom", segs=6, eixo=(-x, 0.55, -z)), ct=0.005)
    d.raiz(junto(c, [esf(c, (0.3 * math.cos(2 * math.pi * k / 8), 0.035, 0.3 * math.sin(2 * math.pi * k / 8)), 0.05, "cinza", esc=(1, 0.8, 1), segs=6, aneis=4) for k in range(8)]), ct=0.005)
    g = d.g("chama_c", pivo=(0, 0.1, 0))
    d.p(g, chama(c, (0, 0.1, 0), 0.52, 0.085, "l_fogo", curva=0.03, segs=8), luz=True, ct=0)
    d.p(g, chama(c, (-0.07, 0.1, 0.01), 0.36, 0.06, "l_fogo", curva=-0.07, segs=6), luz=True, ct=0)
    d.p(g, chama(c, (0.07, 0.1, 0.01), 0.4, 0.06, "l_fogo", curva=0.08, segs=6), luz=True, ct=0)
    d.p(g, chama(c, (0, 0.1, 0.03), 0.3, 0.05, "l_fogo2", curva=0.0, segs=6), luz=True, ct=0)
    c.oscilar_multi(g, [("esc", "y", 0.12, 4, 0.0), ("rot", "z", 3, 2, 0.2), ("esc", "x", 0.06, 6, 0.1)])
    g = d.g("chama_l", pivo=(0, 0.1, 0))
    d.p(g, chama(c, (-0.1, 0.1, 0.03), 0.28, 0.07, "l_fogo", curva=-0.04, segs=6), luz=True, ct=0)
    d.p(g, chama(c, (0.1, 0.1, 0.03), 0.22, 0.06, "l_fogo2", curva=0.04, segs=6), luz=True, ct=0)
    c.oscilar_multi(g, [("esc", "y", 0.2, 6, 0.3), ("rot", "z", 4, 3, 0.0)])
    g = d.g("brasas", pivo=(0, 0.05, 0))
    d.p(g, junto(c, [esf(c, (0.12 * math.cos(a), 0.07, 0.12 * math.sin(a)), 0.02, "l_ver", segs=5, aneis=3) for a in (0.5, 1.8, 3.0, 4.2, 5.4)]), luz=True, ct=0)
    c.piscar(g, [(a, a + 14) for a in range(0, LOOP, 30)])
    g = d.g("fagulhas", pivo=(0, 0.4, 0))
    d.p(g, junto(c, [esf(c, (-0.04, 0.4, 0.02), 0.012, "l_fogo2", segs=4, aneis=3), esf(c, (0.05, 0.45, -0.02), 0.01, "l_fogo", segs=4, aneis=3), esf(c, (0.0, 0.5, 0.04), 0.009, "l_fogo2", segs=4, aneis=3)]), luz=True, ct=0)
    ciclo(c, g, 80, 0, dy=0.32, dx=0.03, ondas=2, amp_x=0.05)


def fj_chao_d(c):
    d = D(c, "chao_d", CT["chao"])
    d.raiz(c.cilindro((0.22, 0, 0.12), 0.1, 0.025, "madeira", segs=5), ct=0.004)
    g = d.g("balao", pivo=(0, 0.0, 0))
    rad = [0.075, 0.13, 0.19, 0.225, 0.23, 0.2, 0.14, 0.07, 0.008]
    ys = [0.4, 0.46, 0.53, 0.62, 0.7, 0.77, 0.83, 0.87, 0.89]
    cores = ["vermelho", "amarelo", "azul", "verde", "vermelho", "amarelo", "azul", "verde"]
    d.p(g, c.tubo([(0, y, 0) for y in ys], rad, segs=10, linhas=cores, tampa0=False), ct=0.008)
    d.p(g, c.toro((0, 0.4, 0), 0.075, 0.01, "ouro", segs=10, segs_tubo=4), ct=0)
    d.p(g, c.caixa((0, 0.2, 0), (0.11, 0.08, 0.11), "madeira", chanfro=0.008), ct=0.006)
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        d.p(g, c.tubo([(sx * 0.05, 0.24, sz * 0.05), (sx * 0.06, 0.4, sz * 0.06)], 0.004, segs=3, linhas="marrom"), ct=0)
    d.p(g, c.tubo([(0.04, 0.17, 0.04), (0.14, 0.1, 0.09), (0.22, 0.1, 0.12)], 0.004, segs=3, linhas="marrom"), ct=0)
    d.p(g, estrela(c, (0, 0.65, 0.225), 0.06, "ouro", prof=0.01), ct=0)
    c.oscilar_multi(g, [("rot", "z", 3.5, 1, 0.0), ("rot", "x", 2.5, 1, 0.25)])
    g2 = d.g("fogo", pivo=(0, 0.3, 0), pai="balao")
    d.p(g2, chama(c, (0, 0.27, 0), 0.14, 0.04, "l_fogo2", segs=6), luz=True, ct=0)
    c.oscilar_multi(g2, [("esc", "y", 0.25, 6, 0.0), ("esc", "x", 0.1, 8, 0.2)])


def fj_mesa(c):
    d = D(c, "mesa", CT["mesa"])
    d.raiz(c.tubo([(0, 0, 0), (0, 0.03, 0), (0, 0.07, 0), (0, 0.11, 0), (0, 0.14, 0)], [0.06, 0.068, 0.075, 0.082, 0.088], segs=10,
                  linhas=["vermelho", "branco", "vermelho", "branco"], tampa1=False), ct=0.006)
    d.raiz(junto(c, [esf(c, (0.05 * math.cos(a), 0.15 + 0.02 * (k % 2), 0.05 * math.sin(a)), 0.032, "creme", segs=6, aneis=4) for k, a in enumerate((0, 1.2, 2.4, 3.6, 4.8))] + [esf(c, (0, 0.18, 0), 0.04, "branco", segs=6, aneis=4)]), ct=0.0)
    d.raiz(c.tubo([(-0.14, 0.03, 0.08), (-0.06, 0.035, 0.1)], [0.025, 0.02], segs=6, linhas="amarelo"), ct=0.004)
    d.raiz(junto(c, [poly(c, folha_pts(0.04, 0.12), 0.008, "verde", (-0.11, 0.03, 0.1), rot=(-90, 0, a)) for a in (30, -30)]), ct=0.0)
    for nome, ox, ini in (("pip1", -0.015, 20), ("pip2", 0.025, 70)):
        g = d.g(nome, pivo=(ox, 0.17, 0))
        d.p(g, junto(c, [esf(c, (ox, 0.17, 0.0), 0.028, "branco", segs=6, aneis=4), esf(c, (ox + 0.025, 0.18, 0.01), 0.02, "creme", segs=5, aneis=3)]), ct=0.0)
        hop = []
        for t0 in range(ini, LOOP, 80):
            hop += [(t0, 0), (t0 + 10, 0.1), (t0 + 20, 0.18), (t0 + 30, 0.1), (t0 + 38, 0)]
        ks = sorted(set([(0, 0)] + hop + [(LOOP, 0)]))
        c.chaves_multi(g, {("pos", "y"): ks, ("rot", "z"): [(q, 0 if y == 0 else 120 * y / 0.18 * (1 if nome == "pip1" else -1)) for q, y in ks]}, interp="LINEAR")


def fj_porta(c):
    d = D(c, "porta", CT["porta"])
    d.raiz(c.caixa((-0.17, 0.0, 0.0), (0.09, 0.22, 0.12), "vermelho", chanfro=0.012), ct=0.007)
    d.raiz(junto(c, [c.caixa((-0.2, y, 0.062), (0.025, 0.02, 0.006), "branco") for y in (-0.07, -0.03, 0.01, 0.05)]), ct=0)
    d.raiz(esf(c, (-0.14, 0.0, 0.062), 0.016, "ouro", segs=6, aneis=4), ct=0)
    g = d.g("fole", pivo=(-0.125, 0.0, 0))
    n = 9
    topo = [(-0.125 + 0.25 * i / n, 0.05 + (0.022 if i % 2 else 0.0)) for i in range(n + 1)]
    base = [(-0.125 + 0.25 * i / n, -0.05 - (0.022 if i % 2 else 0.0)) for i in range(n, -1, -1)]
    d.p(g, c.extrudar(ccw(topo + base), 0.19, "azul", "xz", (0, 0, 0)), ct=0.007, plano=True)
    c.oscilar(g, "esc", "x", 0.28, ciclos=3)
    g = d.g("dir", pivo=(0.125, 0.0, 0))
    d.p(g, c.caixa((0.17, 0.0, 0.0), (0.09, 0.22, 0.12), "vermelho", chanfro=0.012), ct=0.007)
    d.p(g, junto(c, [esf(c, (0.17, y, 0.065), 0.012, "branco", segs=5, aneis=3) for y in (-0.07, -0.03, 0.01, 0.05)]), ct=0)
    c.oscilar(g, "pos", "x", 0.28 * 0.25, ciclos=3)
    g = d.g("notas", pivo=(0, 0.14, 0.0))
    nt = []
    for dx, k in ((-0.06, 0), (0.07, 1)):
        nt.append(esf(c, (dx, 0.14, 0.03), 0.018, "l_am", esc=(1.2, 0.8, 0.6), segs=6, aneis=4))
        nt.append(c.caixa((dx + 0.016, 0.17, 0.03), (0.007, 0.05, 0.005), "l_am"))
        nt.append(poly(c, [(0, 0), (0.03, -0.015), (0, -0.03)], 0.005, "l_am", (dx + 0.018, 0.195, 0.03)))
    d.p(g, junto(c, nt), luz=True, ct=0)
    ciclo(c, g, 120, 0, dy=0.18, dx=0.04, ondas=2, amp_x=0.03)


def ev_festa_junina(c):
    for f in (fj_parede, fj_teto, fj_chao_e, fj_chao_d, fj_mesa, fj_porta):
        f(c)


# ================================================================ HALLOWEEN
def morcego_corpo(c, x, y, cor="azul_esc"):
    obs = [esf(c, (x, y, 0), 0.03, cor, esc=(0.9, 1.2, 0.8), segs=7, aneis=5),
           esf(c, (x, y + 0.04, 0.005), 0.024, cor, segs=6, aneis=4),
           poly(c, [(0, 0), (0.014, 0.03), (-0.01, 0.028)], 0.01, cor, (x + 0.012, y + 0.055, 0)),
           poly(c, [(0, 0), (-0.014, 0.03), (0.01, 0.028)], 0.01, cor, (x - 0.012, y + 0.055, 0))]
    return c.juntar_obs(obs)


def ha_teto(c):
    d = D(c, "teto", CT["teto"])
    corda(c, d, "roxo", 0.0065)
    xs = (-0.7, -0.25, 0.25, 0.7)
    g = d.g("bandos", pivo=(0, 0, 0))
    for k, x in enumerate(xs):
        y = sag(x) - 0.1
        d.p(g, c.tubo([(x, sag(x), 0), (x, y + 0.03, 0)], 0.003, segs=3, linhas="cinza"), ct=0)
        d.p(g, morcego_corpo(c, x, y), ct=0.005)
        d.p(g, junto(c, [esf(c, (x - 0.01, y + 0.043, 0.02), 0.007, "l_am", segs=4, aneis=3), esf(c, (x + 0.01, y + 0.043, 0.02), 0.007, "l_am", segs=4, aneis=3)]), luz=True, ct=0)
        gw = d.g(f"asas{k}", pivo=(x, y, 0), pai="bandos")
        for sx in (-1, 1):
            d.p(gw, poly(c, [(0, 0.02), (sx * 0.06, 0.07), (sx * 0.1, 0.055), (sx * 0.12, 0.0), (sx * 0.095, 0.02), (sx * 0.075, -0.02),
                             (sx * 0.05, 0.0), (sx * 0.03, -0.035)], 0.008, "azul_esc", (x, y, 0)), ct=0.0045)
        c.oscilar(gw, "esc", "y", 0.55, ciclos=12 if k % 2 == 0 else 8, fase=0.1 * k)
    balancar(c, g, 3, ciclos=1)
    d.raiz(junto(c, [abobora(c, (x, sag(x) - 0.04, 0), 0.035, "abobora", nu=8, nv=5) for x in (-0.95, 0.95)]), ct=0.0)


def ha_parede(c):
    d = D(c, "parede", CT["parede"])
    cx, cy = 0.0, -0.0
    for k in range(8):
        a = 2 * math.pi * k / 8
        d.raiz(c.tinta([(cx, cy, 0), (cx + 0.34 * math.cos(a), cy + 0.34 * math.sin(a), 0)], 0.014, linha="branco", afasta=0.004), ct=0)
    for r in (0.1, 0.19, 0.28):
        pts = [(cx + r * math.cos(2 * math.pi * k / 8 + 0.0) * (1 - 0.1 * math.sin(k * 2.1)), cy + r * math.sin(2 * math.pi * k / 8) * (1 - 0.1 * math.sin(k * 2.1)), 0) for k in range(8)]
        d.raiz(c.tinta(pts, 0.012, linha="branco", afasta=0.004, fechado=True), ct=0)
    # canto da teia + fios soltos
    for sx in (-1, 1):
        d.raiz(c.tinta([(sx * 0.34, 0.0, 0), (sx * 0.46, 0.12, 0), (sx * 0.5, 0.28, 0)], 0.012, linha="branco", afasta=0.004), ct=0)
    d.raiz(c.tubo([(0.0, 0.3, 0), (0.0, 0.3, 0.001)], 0.012, segs=4, linhas="branco"), ct=0)
    g = d.g("fio", pivo=(0.12, 0.3, 0.02))
    d.p(g, c.tubo([(0.12, 0.3, 0.02), (0.12, -0.2, 0.02)], 0.004, segs=3, linhas="branco"), ct=0)
    g2 = d.g("aranha", pivo=(0.12, -0.2, 0.02))
    d.p(g2, esf(c, (0.12, -0.2, 0.02), 0.045, "preto", esc=(1, 1.1, 0.9), segs=8, aneis=5), ct=0.006)
    d.p(g2, esf(c, (0.12, -0.14, 0.03), 0.03, "preto", segs=6, aneis=4), ct=0.005)
    d.p(g2, junto(c, [esf(c, (0.108, -0.13, 0.055), 0.008, "l_ver", segs=4, aneis=3), esf(c, (0.132, -0.13, 0.055), 0.008, "l_ver", segs=4, aneis=3)]), luz=True, ct=0)
    d.p(g2, junto(c, [c.tubo([(0.12 + sx * 0.03, -0.19 + 0.01 * k, 0.02), (0.12 + sx * 0.08, -0.15 + 0.045 * k - 0.0, 0.02), (0.12 + sx * 0.1, -0.2 - 0.03 * (k - 1.5) - 0.05 * k, 0.02)], 0.005, segs=3, linhas="preto")
                      for sx in (-1, 1) for k in range(4)]), ct=0)
    ks = [(0, 1.0), (50, 1.0), (110, 0.25), (140, 0.25), (200, 1.0), (LOOP, 1.0)]
    c.chaves(g, "esc", "y", ks)
    c.chaves(g2, "pos", "y", [(q, 0.5 * (1 - v)) for q, v in ks])


def ha_chao_e(c):
    d = D(c, "chao_e", CT["chao"])
    for (x, z, r, cor_f) in ((0.02, -0.12, 0.27, 0), (-0.29, 0.1, 0.17, 1), (0.28, 0.12, 0.14, 1)):
        yc = r * 0.78
        d.raiz(abobora(c, (x, yc, z), r, "abobora", nu=12, nv=7), ct=0.009)
        d.raiz(c.tubo([(x, yc + r * 0.7, z), (x + 0.01, yc + r * 0.85, z), (x + 0.04, yc + r * 1.0, z)], [r * 0.1, r * 0.08, r * 0.06], segs=5, linhas="verde_esc"), ct=0.004)
    d.raiz(c.tubo([(0.1, 0.42, -0.12), (0.14, 0.47, -0.1), (0.19, 0.44, -0.12), (0.18, 0.39, -0.12)], 0.006, segs=3, linhas="verde"), ct=0)

    def rosto(g, x, yc, z, r, s):
        zf = z + r + 0.008
        ps = [poly(c, [(-0.3 * r, 0), (-0.1 * r, 0), (-0.2 * r, 0.22 * r)], 0.01, "l_fogo2", (x, yc + 0.1 * r, zf)),
              poly(c, [(0.1 * r, 0), (0.3 * r, 0), (0.2 * r, 0.22 * r)], 0.01, "l_fogo2", (x, yc + 0.1 * r, zf)),
              poly(c, [(-0.07 * r, 0), (0.07 * r, 0), (0, -0.14 * r)], 0.01, "l_fogo2", (x, yc - 0.0, zf)),
              poly(c, [(-0.38 * r, 0), (-0.2 * r, -0.08 * r), (-0.1 * r, 0), (0.0, -0.08 * r), (0.1 * r, 0), (0.2 * r, -0.08 * r), (0.38 * r, 0),
                       (0.3 * r, -0.2 * r), (0.0, -0.28 * r), (-0.3 * r, -0.2 * r)], 0.01, "l_fogo2", (x, yc - 0.18 * r, zf))]
        d.p(g, junto(c, ps), luz=True, ct=0)
    g = d.g("rosto_a", pivo=(0.02, 0.21, 0.15))
    rosto(g, 0.02, 0.21, -0.12, 0.27, 1)
    c.oscilar_multi(g, [("esc", "xyz", 0.06, 6, 0.0), ("esc", "y", 0.04, 10, 0.3)])
    g = d.g("rosto_b", pivo=(0, 0.1, 0.2))
    rosto(g, -0.29, 0.133, 0.1, 0.17, 1)
    rosto(g, 0.28, 0.109, 0.12, 0.14, 1)
    c.piscar(g, [(0, 40), (46, 100), (108, 150), (156, 210), (216, LOOP)])


def ha_chao_d(c):
    d = D(c, "chao_d", CT["chao"])
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        d.raiz(c.cilindro((0.16 * math.cos(a), 0.0, 0.16 * math.sin(a)), 0.1, 0.035, "cinza", r_topo=0.02, segs=5), ct=0.004)
    d.raiz(c.tubo([(0, 0.08, 0), (0, 0.14, 0), (0, 0.24, 0), (0, 0.34, 0), (0, 0.42, 0), (0, 0.46, 0)], [0.12, 0.2, 0.25, 0.26, 0.22, 0.2], segs=12, linhas="preto", tampa1=False), ct=0.008)
    d.raiz(c.toro((0, 0.47, 0), 0.22, 0.03, "cinza", segs=14, segs_tubo=5), ct=0.005)
    d.raiz(c.cilindro((0, 0.45, 0), 0.01, 0.205, "l_neon", segs=14), luz=True, ct=0)
    for sx in (-1, 1):
        d.raiz(esf(c, (sx * 0.27, 0.37, 0), 0.03, "cinza", segs=6, aneis=4), ct=0.003)
    d.raiz(junto(c, [estrela(c, (0, 0.28, 0.262), 0.045, "creme", prof=0.008, n=4, r=0.012)]), ct=0)
    g = d.g("chama", pivo=(0, 0.1, 0))
    d.p(g, junto(c, [chama(c, (sx * 0.15, 0.03, 0.12), 0.14, 0.04, "l_fogo", curva=sx * 0.02, segs=5) for sx in (-1, 1)] + [chama(c, (0, 0.03, 0.16), 0.12, 0.035, "l_fogo2", segs=5)]), luz=True, ct=0)
    c.oscilar_multi(g, [("esc", "y", 0.25, 6, 0.0)])
    g = d.g("bolhas", pivo=(0, 0.47, 0))
    d.p(g, junto(c, [esf(c, (-0.08, 0.47, 0.03), 0.026, "l_neon", segs=5, aneis=4), esf(c, (0.06, 0.47, -0.05), 0.02, "l_neon", segs=5, aneis=4), esf(c, (0.1, 0.47, 0.08), 0.016, "l_neon", segs=5, aneis=3)]), luz=True, ct=0)
    ciclo(c, g, 60, 0, dy=0.1, dx=0.0, escala=1.0, ondas=2, amp_x=0.02)
    g = d.g("fumaca", pivo=(0, 0.5, 0))
    d.p(g, junto(c, [esf(c, (0.0, 0.52, 0.0), 0.07, "l_neon", segs=7, aneis=5), esf(c, (0.05, 0.6, 0.02), 0.05, "l_neon", segs=6, aneis=4), esf(c, (-0.04, 0.68, 0.0), 0.04, "l_neon", segs=6, aneis=4)]), luz=True, ct=0)
    ciclo(c, g, 120, 0, dy=0.3, dx=0.06, escala=1.2, ondas=1, amp_x=0.06)
    g = d.g("colher", pivo=(0, 0.46, 0))
    d.p(g, c.tubo([(0.0, 0.7, 0.0), (0.0, 0.46, 0.0), (0.0, 0.36, 0.0)], 0.014, segs=5, linhas="madeira"), ct=0.004)
    d.p(g, esf(c, (0.0, 0.34, 0.0), 0.04, "madeira", esc=(1, 0.6, 1), segs=6, aneis=4), ct=0.003)
    c.oscilar_multi(g, [("rot", "x", 9, 2, 0.0), ("rot", "z", 9, 2, 0.25)])


def ha_mesa(c):
    d = D(c, "mesa", CT["mesa"])
    d.raiz(c.cilindro((0, 0, 0), 0.02, 0.14, "ouro", segs=12, r_topo=0.12), ct=0.006)
    d.raiz(c.cilindro((0, 0.02, 0), 0.2, 0.05, "roxo", segs=10), ct=0.006)
    d.raiz(junto(c, [esf(c, (0.05 * math.cos(a), 0.2, 0.05 * math.sin(a)), 0.014, "roxo", segs=5, aneis=3) for a in (0.0, 2.1, 4.2)] +
                [c.cilindro((0.051 * math.cos(a), 0.14, 0.051 * math.sin(a)), 0.06, 0.009, "roxo", segs=4) for a in (0.0, 2.1, 4.2)]), ct=0.0)
    d.raiz(c.cilindro((0, 0.22, 0), 0.02, 0.004, "preto", segs=3), ct=0)
    d.raiz(junto(c, [abobora(c, (-0.1, 0.035, 0.07), 0.04, "abobora", nu=8, nv=5), esf(c, (0.1, 0.03, 0.06), 0.022, "branco", esc=(1.1, 0.8, 1), segs=6, aneis=4)]), ct=0.0)
    g = d.g("chama", pivo=(0, 0.23, 0))
    d.p(g, chama(c, (0, 0.23, 0), 0.08, 0.025, "l_fogo2", curva=0.006, segs=6), luz=True, ct=0)
    c.oscilar_multi(g, [("esc", "y", 0.2, 4, 0.0), ("rot", "z", 8, 2, 0.3)])
    g = d.g("halo", pivo=(0, 0.27, 0.0))
    d.p(g, c.cilindro((0, 0.265, -0.03), 0.002, 0.065, "l_fogo", eixo="z", segs=12), luz=True, ct=0)
    pulsar(c, g, 0.15, ciclos=4)


def ha_porta(c):
    d = D(c, "porta", CT["porta"])
    g = d.g("fantasma", pivo=(0, 0, 0))
    d.p(g, c.tubo([(0, -0.17, 0), (0, -0.14, 0), (0, -0.05, 0), (0, 0.06, 0), (0, 0.14, 0), (0, 0.2, 0)], [0.13, 0.14, 0.135, 0.13, 0.1, 0.01], 0.1, segs=10, linhas="branco"), ct=0.008)
    d.p(g, junto(c, [esf(c, (x * 0.07, -0.17, 0), 0.05, "branco", esc=(1, 0.8, 0.9), segs=6, aneis=4) for x in (-1.6, -0.5, 0.5, 1.6)]), ct=0.004)
    d.p(g, junto(c, [esf(c, (sx * 0.045, 0.06, 0.1), 0.022, "preto", esc=(0.8, 1.3, 0.5), segs=6, aneis=4) for sx in (-1, 1)]), ct=0)
    d.p(g, esf(c, (0.0, -0.01, 0.105), 0.022, "preto", esc=(1, 1.3, 0.5), segs=6, aneis=4), ct=0)
    d.p(g, junto(c, [esf(c, (sx * 0.08, 0.0, 0.095), 0.016, "rosa", esc=(1.2, 0.7, 0.4), segs=5, aneis=3) for sx in (-1, 1)]), ct=0)
    c.oscilar_multi(g, [("pos", "y", 0.03, 1, 0.0), ("rot", "z", 5, 1, 0.25)])
    g2 = d.g("bracos", pivo=(0, -0.02, 0.02), pai="fantasma")
    for sx in (-1, 1):
        d.p(g2, esf(c, (sx * 0.15, -0.03, 0.02), 0.04, "branco", esc=(1.4, 0.7, 0.8), segs=6, aneis=4), ct=0.005)
    c.oscilar(g2, "rot", "z", 22, ciclos=2)
    d.raiz(c.toro((0, 0, -0.03), 0.19, 0.012, "abobora", segs=20, segs_tubo=4, rot=(90, 0, 0)), ct=0.003)
    d.raiz(junto(c, [estrela(c, (0.19 * math.cos(a), 0.19 * math.sin(a), -0.02), 0.03, "ouro", prof=0.01, n=4, r=0.008) for a in (0.5, 2.2, 4.0)]), ct=0)


def ev_halloween(c):
    for f in (ha_parede, ha_teto, ha_chao_e, ha_chao_d, ha_mesa, ha_porta):
        f(c)


# ================================================================ DIA DAS CRIANÇAS
def dc_teto(c):
    d = D(c, "teto", CT["teto"])
    cores = ["vermelho", "azul", "amarelo", "verde", "rosa", "laranja", "roxo", "ciano"]

    def bal(i, x, y, d, g):
        dy = 0.1 + 0.05 * (i % 3)
        d.p(g, c.tubo([(x, y, 0), (x, y - dy, 0)], 0.003, segs=3, linhas="branco"), ct=0)
        d.p(g, esf(c, (x, y - dy - 0.065, 0), 0.058, cores[i % 8], esc=(0.88, 1.12, 0.88), segs=8, aneis=5), ct=0.006)
        d.p(g, poly(c, [(-0.01, 0), (0.01, 0), (0, -0.015)], 0.01, cores[i % 8], (x, y - dy - 0.13, 0)), ct=0)
    varal(c, d, 8, bal, "azul", amp=10, grupo=3, x_margem=0.1)
    g = d.g("brilho", pivo=(0, -0.2, 0))
    d.p(g, junto(c, [estrela(c, (x, sag(x) - 0.26, 0.02), 0.025, "l_branco", prof=0.008, n=4, r=0.006) for x in (-0.7, -0.2, 0.35, 0.8)]), luz=True, ct=0)
    pulsar(c, g, 0.4, ciclos=4)


def dc_parede(c):
    d = D(c, "parede", CT["parede"])
    d.raiz(junto(c, [esf(c, (-0.38, 0.22, -0.01), 0.07, "branco", esc=(1.4, 0.8, 0.3), segs=7, aneis=4), esf(c, (-0.3, 0.25, -0.01), 0.06, "branco", esc=(1.3, 0.9, 0.3), segs=7, aneis=4),
                     esf(c, (0.4, -0.2, -0.01), 0.06, "branco", esc=(1.5, 0.8, 0.3), segs=7, aneis=4)]), ct=0.0)
    g = d.g("pipa", pivo=(-0.1, 0.0, 0.02))
    pts = [(-0.1, 0.27), (-0.26, 0.05), (-0.1, -0.17), (0.06, 0.05)]
    cx, cy = -0.1, 0.05
    for k, cor in enumerate(("vermelho", "amarelo", "azul", "verde")):
        p0, p1 = pts[k], pts[(k + 1) % 4]
        d.p(g, poly(c, [(cx, cy), p0, p1], 0.02, cor, (0, 0, 0.02)), ct=0.007)
    d.p(g, c.tubo([(-0.1, 0.27, 0.04), (-0.1, -0.17, 0.04)], 0.008, segs=4, linhas="madeira"), ct=0.002)
    d.p(g, c.tubo([(-0.26, 0.05, 0.04), (0.06, 0.05, 0.04)], 0.008, segs=4, linhas="madeira"), ct=0.002)
    d.p(g, estrela(c, (cx, cy, 0.045), 0.05, "branco", prof=0.008), ct=0)
    c.oscilar_multi(g, [("rot", "z", 5, 1, 0.0)])
    g2 = d.g("rabiola", pivo=(-0.1, -0.17, 0.03), pai="pipa")
    cam = [(-0.1 + 0.07 * math.sin(i * 1.2), -0.17 - 0.06 * i, 0.03) for i in range(6)]
    d.p(g2, c.tubo(cam, 0.005, segs=3, linhas="branco"), ct=0)
    for i in (1, 2, 3, 4):
        d.p(g2, laco(c, (cam[i][0], cam[i][1], 0.035), 0.035, ["vermelho", "azul", "amarelo", "verde"][i - 1], prof=0.012, ponta=False), ct=0.003)
    c.oscilar_multi(g2, [("rot", "z", 10, 2, 0.1)])
    g3 = d.g("nuvem", pivo=(0.35, 0.2, 0.0))
    d.p(g3, junto(c, [esf(c, (0.34, 0.2, 0.0), 0.06, "branco", esc=(1.4, 0.8, 0.4), segs=7, aneis=4), esf(c, (0.41, 0.23, 0.0), 0.05, "branco", esc=(1.2, 0.9, 0.4), segs=7, aneis=4)]), ct=0.0)
    c.oscilar(g3, "pos", "x", 0.05, ciclos=1)


def dc_chao_e(c):
    d = D(c, "chao_e", CT["chao"])
    cores = ["vermelho", "amarelo", "azul", "verde", "vermelho", "amarelo"]
    ys = [0.0, 0.06, 0.16, 0.26, 0.34, 0.4, 0.44]
    rd = [0.004, 0.07, 0.17, 0.22, 0.2, 0.12, 0.1]
    g = d.g("piao", pivo=(0, 0, 0))
    d.p(g, c.tubo([(0, y, 0) for y in ys], rd, segs=12, linhas=cores), ct=0.009)
    d.p(g, c.cilindro((0, 0.44, 0), 0.1, 0.03, "madeira", segs=8, r_topo=0.045), ct=0.005)
    d.p(g, esf(c, (0, 0.55, 0), 0.04, "ouro", segs=6, aneis=4), ct=0.004)
    d.p(g, junto(c, [estrela(c, (0.215 * math.cos(a), 0.26, 0.215 * math.sin(a)), 0.05, "branco", prof=0.01, rot=(0, -math.degrees(a) + 90, 0)) for a in (0.0, 1.57, 3.14, 4.71)]), ct=0)
    c.girar(g, "y", 6)
    g = d.g("anel", pivo=(0, 0.15, 0))
    d.p(g, c.toro((0, 0.15, 0), 0.27, 0.008, "l_branco", segs=22, segs_tubo=3), luz=True, ct=0)
    d.p(g, junto(c, [esf(c, (0.27 * math.cos(a), 0.15, 0.27 * math.sin(a)), 0.015, "l_am", segs=4, aneis=3) for a in (0.0, 2.1, 4.2)]), luz=True, ct=0)
    c.girar(g, "y", -3)
    g = d.g("faisca", pivo=(0, 0.05, 0))
    d.p(g, junto(c, [estrela(c, (0.12, 0.08, 0.2), 0.03, "l_am", prof=0.01, n=4, r=0.008), estrela(c, (-0.16, 0.06, 0.18), 0.025, "l_branco", prof=0.01, n=4, r=0.006)]), luz=True, ct=0)
    ciclo(c, g, 60, 0, dy=0.2, escala=1.0)
    d.raiz(c.tubo([(0.2, 0.01, 0.25), (0.34, 0.012, 0.18), (0.3, 0.012, 0.08), (0.4, 0.012, 0.02)], 0.01, segs=4, linhas="branco"), ct=0)


def dc_chao_d(c):
    d = D(c, "chao_d", CT["chao"])
    d.raiz(c.cilindro((0, 0, 0), 0.04, 0.12, "verde", segs=10, r_topo=0.09), ct=0.007)
    d.raiz(c.tubo([(0, 0.03, 0), (0, 0.64, 0)], 0.016, segs=6, linhas="madeira"), ct=0.005)
    cores = ("vermelho", "amarelo", "azul", "verde")
    for nome, (px, py, R, voltas) in (("cata", (0, 0.66, 0.17, -3)), ("cata2", (-0.17, 0.4, 0.1, 4))):
        g = d.g(nome, pivo=(px, py, 0.05))
        for k, cor in enumerate(cores):
            d.p(g, poly(c, [(0, 0), (R, 0), (R, R)], 0.012, cor, (px, py, 0.05), rot=(0, 0, 90 * k)), ct=0.006)
            d.p(g, poly(c, [(0, 0), (R * 0.6, R * 0.6), (R * 0.02, R * 0.7)], 0.01, "branco", (px, py, 0.065), rot=(0, 0, 90 * k)), ct=0.0)
        d.p(g, esf(c, (px, py, 0.075), 0.03 if R > 0.12 else 0.02, "ouro", segs=6, aneis=4), ct=0.003)
        c.girar(g, "z", voltas)
    d.raiz(c.tubo([(0, 0.35, 0), (-0.17, 0.4, 0.0)], 0.01, segs=4, linhas="madeira"), ct=0.003)
    d.raiz(c.tubo([(0, 0.66, 0), (0, 0.66, 0.05)], 0.012, segs=4, linhas="madeira"), ct=0)


def dc_mesa(c):
    d = D(c, "mesa", CT["mesa"])
    d.raiz(c.cilindro((-0.04, 0, 0), 0.26, 0.012, "madeira", segs=6), ct=0.004)
    d.raiz(c.cilindro((-0.04, 0, 0), 0.015, 0.06, "madeira", segs=8), ct=0.004)
    d.raiz(c.tubo([(-0.04, 0.26, 0), (0.0, 0.29, 0), (0.07, 0.29, 0)], 0.01, segs=5, linhas="madeira"), ct=0.003)
    d.raiz(c.caixa((-0.12, 0.025, 0.08), (0.05, 0.05, 0.05), "vermelho", chanfro=0.004, rot=(0, 15, 0)), ct=0.005)
    d.raiz(c.caixa((-0.1, 0.075, 0.08), (0.045, 0.045, 0.045), "azul", chanfro=0.004, rot=(0, -10, 0)), ct=0.005)
    d.raiz(c.caixa((0.12, 0.025, 0.07), (0.05, 0.05, 0.05), "amarelo", chanfro=0.004, rot=(0, 30, 0)), ct=0.005)
    g = d.g("fio", pivo=(0.07, 0.28, 0))
    d.p(g, c.tubo([(0.07, 0.28, 0), (0.07, 0.07, 0)], 0.003, segs=3, linhas="branco"), ct=0)
    g2 = d.g("ioio", pivo=(0.07, 0.07, 0))
    d.p(g2, c.cilindro((0.07, 0.07, -0.018), 0.012, 0.05, "vermelho", eixo="z", segs=12), ct=0.005)
    d.p(g2, c.cilindro((0.07, 0.07, 0.006), 0.012, 0.05, "vermelho", eixo="z", segs=12), ct=0.005)
    d.p(g2, c.cilindro((0.07, 0.07, -0.01), 0.02, 0.014, "azul", eixo="z", segs=6), ct=0.003)
    g3 = d.g("giro", pivo=(0.07, 0.07, 0.0), pai="ioio")
    d.p(g3, estrela(c, (0.07, 0.07, 0.02), 0.03, "amarelo", prof=0.004), ct=0)
    c.girar(g3, "z", -8)
    ks = [(0, 1.0), (50, 1.0), (85, 0.35), (115, 0.35), (150, 1.0), (LOOP, 1.0)]
    c.chaves(g, "esc", "y", ks)
    c.chaves(g2, "pos", "y", [(q, 0.21 * (1 - s)) for q, s in ks])


def dc_porta(c):
    d = D(c, "porta", CT["porta"])
    d.raiz(c.toro((0, 0, 0), 0.14, 0.022, "laranja", segs=22, segs_tubo=5, rot=(90, 0, 0)), ct=0.006)
    d.raiz(junto(c, [c.caixa((0.14 * math.cos(a), 0.14 * math.sin(a), 0.0), (0.012, 0.045, 0.05), "branco", rot=(0, 0, math.degrees(a))) for a in [2 * math.pi * k / 10 for k in range(10)]]), ct=0)
    g = d.g("carro", pivo=(0, 0, 0))
    d.p(g, c.caixa((0, 0.185, 0), (0.15, 0.05, 0.075), "vermelho", chanfro=0.01), ct=0.006)
    d.p(g, c.caixa((-0.01, 0.225, 0), (0.07, 0.04, 0.065), "azul", chanfro=0.008), ct=0.005)
    d.p(g, junto(c, [c.cilindro((wx, 0.165, wz), 0.02, 0.026, "preto", eixo="z", segs=6) for wx in (-0.045, 0.045) for wz in (0.025, -0.045)]), ct=0.0)
    d.p(g, esf(c, (0.075, 0.19, 0.0), 0.013, "l_am", segs=4, aneis=3), luz=True, ct=0)
    c.girar(g, "z", -1)
    g = d.g("estrela", pivo=(0, 0, 0.0))
    d.p(g, estrela(c, (0, 0, 0.0), 0.085, "amarelo", prof=0.03), ct=0.006)
    d.p(g, estrela(c, (0, 0, 0.0), 0.04, "l_branco", prof=0.04), luz=True, ct=0)
    c.girar(g, "z", 2)


def ev_dia_das_criancas(c):
    for f in (dc_parede, dc_teto, dc_chao_e, dc_chao_d, dc_mesa, dc_porta):
        f(c)


# ================================================================ principal
EVENTOS = {"natal": ev_natal, "ano_novo": ev_ano_novo, "carnaval": ev_carnaval, "pascoa": ev_pascoa, "namorados": ev_namorados, "festa_junina": ev_festa_junina, "halloween": ev_halloween, "dia_das_criancas": ev_dia_das_criancas}


def gerar(evento, pasta):
    c = Cena(f"sazonal_{evento}", PAL)
    EVENTOS[evento](c)
    for k in ("parede", "teto", "chao_e", "chao_d", "mesa", "porta"):
        if not c.grupos.get(f"deco_{k}", {}).get("pecas"):
            raise SystemExit(f"{evento}: deco_{k} sem peças (os filhos ficariam soltos)")
    saida = pathlib.Path(pasta) / f"sazonal_{evento}.glb"
    return c.exportar(saida, max_kb=int(__import__("os").environ.get("MAXKB", 350)), max_tris=20000, exigir_ancoras=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", default="/tmp/cenarios")
    ap.add_argument("--evento", default="todos")
    a = ap.parse_args()
    if a.evento != "todos" and a.evento not in EVENTOS:
        ap.error(f"evento desconhecido: {a.evento} (use {list(EVENTOS)} ou todos)")
    for ev in (EVENTOS if a.evento == "todos" else [a.evento]):
        gerar(ev, a.saida)


if __name__ == "__main__":
    main()
