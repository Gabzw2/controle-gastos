#!/usr/bin/env python3
"""Lazer do DRAGÃO VERDE (clássico): floresta encantada com o ninho de ovos.

Clareira de terra com grama, ninho de galhos com ovos (um balança, racha e o filhote espia: evento), arco de pedras
com runas verdes pulsando, árvore gigante com oco (lanterna acende à noite), cachoeira com lagoa (ondas, espuma, sapo
que pula entre vitórias-régias, peixe que salta), cogumelos que quicam, borboletas, folhas caindo, caracol no tronco,
raios de sol (dia/tarde), vaga-lumes, estrelas e lua (noite).

  /tmp/bvenv/bin/python tools/cenarios/lazer_dragao_classico.py -o /tmp/cenarios/lazer_dragao_classico.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, plano, tons  # noqa: E402
from _dragao_lib import (exportar, blob, brilho, ciclo, cone, chama, estrela4, halo, meia_esfera,  # noqa: E402,F401
                         particula)

PALETA = {
    "grama": tons("63B04A", 0.20, 0.36, 0.20),
    "grama2": tons("3F8A47", 0.20, 0.38, 0.15),
    "terra": tons("B07F4C", 0.16, 0.30, 0.15),
    "tronco": tons("7A5333", 0.20, 0.36, 0.15),
    "folha1": tons("46A64F", 0.20, 0.38, 0.22),
    "folha2": tons("2C7A48", 0.20, 0.36, 0.12),
    "folha3": tons("8ED45E", 0.16, 0.30, 0.25),
    "pedra": tons("9AA39C", 0.20, 0.36, 0.22),
    "musgo": tons("6FAE50", 0.18, 0.34, 0.15),
    "cogu": tons("DB4A40", 0.18, 0.34, 0.25),
    "branco": tons("F7F1DE", 0.12, 0.25, 0.0),
    "ovo": tons("F4E9C6", 0.14, 0.28, 0.0),
    "ovo_g": tons("9ED67A", 0.16, 0.30, 0.18),
    "ovo_a": tons("9CCFE8", 0.16, 0.30, 0.18),
    "agua": tons("49B6D8", 0.16, 0.30, 0.30),
    "espuma": plano("EAFAFF"),
    "ceu_dia": plano("8FD9F2"),
    "ceu_tarde": plano("F5A55E"),
    "ceu_noite": plano("141C4A"),
    "sol": plano("FFE27A"),
    "lua": plano("FFF6CF"),
    "nuvem": plano("FFFFFF"),
    "nuvem_t": plano("FFD2A0"),
    "runa": plano("66FFA3"),
    "vaga": plano("E8FF7A"),
    "raio": plano("FFF3A8"),
    "rosa": tons("F29BB5", 0.14, 0.28, 0.22),
    "amarelo": tons("FFD25A", 0.18, 0.34, 0.25),
    "laranja": tons("FF9A3C", 0.18, 0.34, 0.25),
    "azul_b": tons("5CA8F0", 0.18, 0.34, 0.25),
}

ZP = -2.0


def cogumelo(c, g, x, z, r, h, cor="cogu", pintas=True):
    ob = [c.cilindro((x, 0, z), h, r * 0.30, "branco", r_topo=r * 0.24, segs=8)]
    cap = meia_esfera(c, (x, h * 0.92, z), r, cor, esc=(1, 0.75, 1), segs=10, aneis=6)
    ob.append(cap)
    c.peca(g, c.juntar_obs(ob), 0.007)
    if pintas:
        for k in range(5):
            a = k * 2.4 + x
            rr = r * (0.35 + 0.3 * ((k * 5) % 3) / 2)
            px, pz = x + rr * math.cos(a), z + rr * math.sin(a) * 0.9
            py = h * 0.92 + math.sqrt(max(0.0, 1 - (rr / r) ** 2)) * r * 0.75 + 0.002
            c.peca(g, c.esfera((px, py, pz), r * 0.11, "branco", segs=6, aneis=4, escala=(1, 0.35, 1)), 0)


def capim(c, g, x, z, h=0.22, n=3, cor="grama2", seed=0):
    obs = []
    for k in range(n):
        a = 2 * math.pi * k / n + seed
        hh = h * (0.7 + 0.5 * ((k * 7 + int(seed * 10)) % 3) / 2)
        obs.append(cone(c, (x + 0.03 * math.cos(a), 0, z + 0.03 * math.sin(a)), hh, 0.028, cor, segs=3))
    c.peca(g, c.juntar_obs(obs), 0.0)


def flor(c, g, x, z, h, cor, cx="amarelo"):
    c.peca(g, c.tubo([(x, 0, z), (x, h * 0.5, z), (x, h, z)], 0.008, segs=3, linhas="folha2"), 0)
    pts = []
    for k in range(10):
        a = math.pi * k / 5 + math.pi / 2
        r = 0.075 if k % 2 == 0 else 0.036
        pts.append((x + r * math.cos(a), h + r * math.sin(a), z + 0.01))
    c.peca(g, c.poligonos([pts], cor), 0.0)
    c.peca(g, c.cilindro((x, h, z + 0.008), 0.012, 0.026, cx, eixo="z", segs=6), 0.0)


def arvore_fundo(c, g, x, z, h, r, lin_c="folha2"):
    c.peca(g, c.tubo([(x, 0, z), (x + 0.05, h * 0.5, z), (x, h * 0.8, z)], [r * 1.2, r, r * 0.8], segs=7,
                     linhas="tronco"), 0.012)
    for k, (dx, dy, rr) in enumerate(((0, 0.0, 0.75), (-0.5, -0.4, 0.55), (0.5, -0.35, 0.6))):
        pb(g, blob(c, (x + dx * h * 0.35, h * 0.85 + dy * h * 0.3, z), h * 0.3 * rr / 0.75, lin_c, seed=k + int(x * 7),
                       segs=6, aneis=4), 0.0)


ACUM = {}


def pb(g, ob, esp):
    """Acumula peças estáticas (mesmo grupo e contorno) para juntar numa malha só (contorno decimado)."""
    ACUM.setdefault((g, esp), []).append(ob)


def descarregar(c):
    for (g, esp), lst in ACUM.items():
        c.peca(g, c.juntar_obs(lst), esp, ratio=0.4)
    ACUM.clear()


def construir(c: Cena):
    # ================================================= céu (por período) e astros
    for per, ln in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 4.0, -9.5), (40, 20, 0.2), ln), 0, luz=True)
    # sol (dia) com raios girando
    g = c.grupo("sol_dia", periodo="dia")
    c.peca(g, c.cilindro((2.3, 3.3, -9.2), 0.05, 0.55, "sol", eixo="z", segs=24), 0, luz=True)
    g = c.grupo("sol_raios", pivo=(2.3, 3.3, -9.15), pai="sol_dia")
    for k in range(12):
        a = math.radians(k * 30)
        d = (math.sin(a), math.cos(a))
        c.peca(g, c.poligonos([[(2.3 + d[0] * 0.66 - d[1] * 0.07, 3.3 + d[1] * 0.66 + d[0] * 0.07, -9.15),
                                (2.3 + d[0] * 0.66 + d[1] * 0.07, 3.3 + d[1] * 0.66 - d[0] * 0.07, -9.15),
                                (2.3 + d[0] * 1.0, 3.3 + d[1] * 1.0, -9.15)]], "sol"), 0, luz=True)
    c.girar(g, "z", -1)
    g = c.grupo("sol_tarde", pivo=(1.6, 1.5, -9.2), periodo="tarde")
    c.peca(g, c.cilindro((1.6, 1.5, -9.2), 0.05, 0.9, "sol", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.06, ciclos=1)
    g = c.grupo("lua", periodo="noite")
    c.peca(g, c.cilindro((0.3, 3.2, -9.2), 0.05, 0.75, "lua", eixo="z", segs=24), 0, luz=True)
    c.peca(g, c.cilindro((0.55, 3.35, -9.15), 0.05, 0.62, "ceu_noite", eixo="z", segs=24), 0, luz=True)
    estrelas = [(-3.6, 3.9), (-1.8, 2.7), (-0.9, 3.8), (1.2, 3.7), (2.8, 3.0), (3.6, 4.0), (4.5, 2.4), (-4.6, 3.0)]
    for k, (x, y) in enumerate(estrelas):
        brilho(c, f"estrela{k}", x, y, -9.1, 0.11 + 0.03 * (k % 3), "lua", [20 + k * 19, 140 + k * 11], periodo="noite",
               dur=9)
    # nuvens (crescem, vagam e somem; dia e tarde)
    for k, (x, y, s) in enumerate(((-3.8, 3.4, 1.0), (-0.5, 2.7, 0.8), (3.0, 3.9, 1.1))):
        for per, ln in (("dia", "nuvem"), ("tarde", "nuvem_t")):
            if per == "tarde" and k > 1:
                continue
            g = c.grupo(f"nuvem{k}_{per}", pivo=(x, y, -9.0), periodo=per)
            bol = [c.esfera((x + dx * s, y + dy * s, -9.0), r * s, ln, segs=8, aneis=5, escala=(1, 0.8, 0.3))
                   for dx, dy, r in ((0, 0, 0.45), (0.5, -0.05, 0.36), (-0.5, -0.05, 0.34), (0.2, 0.2, 0.34),
                                     (-0.2, 0.15, 0.3))]
            c.peca(g, c.juntar_obs(bol), 0, luz=True)
            ciclo(c, g, T=240, off=k * 60, dx=2.6, modo="sino")

    # ================================================= colinas e floresta ao longe
    g = c.grupo("fundo")
    for z, lin, ys, n, seed in ((-8.0, "folha2", 1.3, 5, 3), (-6.0, "grama2", 1.0, 6, 5), (-4.2, "folha1", 0.75, 7, 11)):
        for i in range(n):
            x = -9 + i * 18.0 / (n - 1) + 0.6 * math.sin(i * 2.1)
            pb(g, c.esfera((x, -0.1, z), 2.3 + 0.5 * math.sin(i * 1.7 + z), lin, segs=8, aneis=5,
                           escala=(1.0, ys / 1.9 * 1.4, 0.6)), 0.0 if z < -5 else 0.02)
    for i, x in enumerate((-4.3, -1.9, 0.9, 3.0, 4.8)):
        arvore_fundo(c, g, x, -4.9 + 0.5 * math.sin(i * 1.3), 2.0 + 0.5 * math.sin(i * 2.3), 0.12,
                     "folha2" if i % 2 else "folha1")
    # chão geral
    c.peca(g, c.caixa((0, -0.1, -3.0), (28, 0.2, 12.0), "grama"), 0)
    # clareira de terra
    cl = c.cilindro((0, 0.0, 0.05), 0.04, 1.45, "terra", segs=36)
    c.mover(cl, escala=(1.15, 1.0, 0.72), pivo=(0, 0, 0.05))
    c.peca(g, cl, 0.008)
    cl2 = c.cilindro((0, 0.04, 0.05), 0.012, 1.0, "terra", segs=30, linha_topo="terra")
    c.mover(cl2, escala=(1.15, 1.0, 0.7), pivo=(0, 0, 0.05))
    c.peca(g, cl2, 0)
    # pedrinhas na borda da clareira
    for k in range(12):
        a = 2 * math.pi * k / 12 + 0.1
        x, z = 1.75 * math.cos(a), 0.05 + 1.02 * math.sin(a)
        pb(g, blob(c, (x, 0.04, z), 0.075 + 0.025 * (k % 3), "pedra" if k % 3 else "musgo", seed=k, segs=5, aneis=3,
                       esc=(1, 0.6, 0.9)), 0.0)
    # tufos estáticos de grama ao redor
    for k in range(15):
        a = 2 * math.pi * k / 15
        rx = 2.1 + 1.6 * ((k * 7) % 5) / 4
        x, z = rx * math.cos(a) * 1.15, 0.2 + 1.3 * math.sin(a)
        if z < -1.4 or (abs(x) < 0.9 and abs(z) < 0.9):
            continue
        capim(c, g, x, z, 0.16 + 0.05 * (k % 3), seed=k * 0.7, cor="grama2" if k % 2 else "folha1")

    # ================================================= árvore gigante à esquerda (com oco e lanterna)
    tx, tz = -1.65, -2.5
    g = c.grupo("arvore_g")
    c.peca(g, c.tubo([(tx, 0, tz), (tx - 0.05, 0.9, tz), (tx + 0.05, 2.1, tz - 0.05), (tx - 0.1, 3.4, tz - 0.1)],
                     [0.62, 0.46, 0.38, 0.30], segs=10, linhas="tronco"), 0.014)
    for k in range(5):  # raízes
        a = math.radians(-70 + k * 35)
        c.peca(g, c.tubo([(tx + 0.3 * math.sin(a), 0.22, tz + 0.3 * math.cos(a)),
                          (tx + 0.62 * math.sin(a), 0.07, tz + 0.62 * math.cos(a)),
                          (tx + 0.92 * math.sin(a), 0.0, tz + 0.92 * math.cos(a))], [0.12, 0.08, 0.03], segs=6,
                         linhas="tronco"), 0.008)
    # casca (riscos)
    for k in range(7):
        x = tx - 0.30 + k * 0.10
        c.peca(g, c.tinta([(x, 0.3 + 0.2 * (k % 2), tz + 0.43), (x + 0.02, 1.5 + 0.3 * ((k * 3) % 2), tz + 0.40)], 0.012,
                          linha="preto"), 0)
    # oco
    ox, oy = tx + 0.04, 0.9
    oco = [(ox + 0.20 * math.cos(a), oy + 0.30 * math.sin(a)) for a in [i * 2 * math.pi / 12 for i in range(12)]]
    c.peca(g, c.poligonos([[(x, y, tz + 0.40 + 0.0) for x, y in oco]], "preto"), 0.0)
    # galhos grossos para o dossel
    for sgn, ln in ((1, 3.0), (-1, 2.6)):
        c.peca(g, c.tubo([(tx, 2.4, tz), (tx + sgn * 0.5, 2.7, tz + 0.1), (tx + sgn * 1.1, 3.1, tz + 0.2)],
                         [0.17, 0.11, 0.06], segs=7, linhas="tronco"), 0.010)
    # dossel de folhas no topo (franja)
    g2 = c.grupo("dossel")
    for i in range(-5, 6):
        x = i * 0.78
        y = 3.05 + 0.18 * math.sin(i * 1.7) + (0.0 if abs(x) < 1.8 else 0.1)
        pb(g2, blob(c, (x, y, -2.1 + 0.15 * math.cos(i)), 0.55 + 0.12 * (i % 3), ["folha2", "folha1", "folha3"][i % 3],
                        seed=i + 40, segs=7, aneis=4), 0.012)
    # folhas penduradas que balançam
    for k, x in enumerate((-2.6, -0.4, 1.2)):
        g3 = c.grupo(f"cipo{k}", pivo=(x, 2.85, -1.9))
        c.peca(g3, c.tubo([(x, 2.85, -1.9), (x + 0.04, 2.45 - 0.1 * (k % 2), -1.9), (x - 0.03, 2.05 - 0.15 * (k % 3), -1.88)],
                          0.012, segs=5, linhas="folha2"), 0.004)
        for j, t in enumerate((0.3, 0.6, 1.0)):
            c.peca(g3, c.esfera((x + 0.05 * (1 if j % 2 else -1), 2.85 - t * (0.8 + 0.15 * (k % 3)), -1.88), 0.06,
                                "folha3", segs=6, aneis=4, escala=(1, 1.3, 0.4)), 0.004)
        c.oscilar_multi(g3, [("rot", "z", 5 + k % 3, 1, k * 0.2), ("rot", "x", 2, 2, k * 0.3)])
    c.oscilar(g2, "pos", "y", 0.03, ciclos=2)
    # lanterna no oco (noite) + vagalumes dentro
    g = c.grupo("lanterna_oco", pivo=(ox, oy, tz + 0.38), periodo="noite")
    c.peca(g, c.cilindro((ox, oy - 0.18, tz + 0.38), 0.12, 0.035, "amarelo", segs=8), 0.0, luz=True)
    c.peca(g, c.esfera((ox, oy - 0.08, tz + 0.38), 0.09, "vaga", segs=8, aneis=6), 0, luz=True)
    c.peca(g, c.cilindro((ox - 0.001, oy + 0.01, tz + 0.38), 0.03, 0.02, "tronco", segs=6), 0.0)
    c.oscilar(g, "esc", "xyz", 0.12, ciclos=4)
    halo(c, "halo_oco", (ox, oy - 0.07, tz + 0.37), 0.16, "ovo", ciclos=3, amp=0.10, periodo="noite")
    # porta/escadinha da árvore: tábua com corda
    c.peca("arvore_g", c.caixa((ox, 0.32, tz + 0.5), (0.34, 0.06, 0.16), "terra", chanfro=0.01), 0.006)

    # ================================================= arco de pedras com runas (centro, atrás do dragão)
    g = c.grupo("arco")
    for sgn in (-1, 1):
        x = 0.82 * sgn
        for j in range(3):
            pb(g, blob(c, (x + 0.02 * (j % 2), 0.28 + j * 0.45, -2.1), 0.28 - 0.02 * j, "pedra", seed=j + 7 * (sgn > 0),
                           esc=(1, 1.15, 0.8), segs=7, aneis=5, jit=0.12), 0.012)
        pb(g, blob(c, (x, 0.07, -2.1), 0.3, "musgo", seed=sgn + 5, esc=(1.1, 0.4, 0.8), segs=6, aneis=3), 0.0)
    for k in range(3):
        x = -0.6 + k * 0.6
        pb(g, blob(c, (x, 1.72 + 0.04 * math.sin(k * 3), -2.1), 0.36, "pedra", seed=k + 20, esc=(1.2, 0.7, 0.8),
                       segs=7, aneis=5, jit=0.12), 0.012)
    pb(g, blob(c, (-0.2, 1.88, -2.1), 0.2, "musgo", seed=3, esc=(1.7, 0.45, 0.9), segs=7, aneis=4), 0.008)
    pb(g, blob(c, (0.55, 1.9, -2.1), 0.15, "musgo", seed=9, esc=(1.4, 0.5, 0.9), segs=7, aneis=4), 0.008)
    # musgo escorrendo no arco
    for sgn in (-1, 1):
        pb(g, blob(c, (0.82 * sgn - 0.18 * sgn, 1.32, -1.88), 0.12, "musgo", seed=sgn + 12, esc=(0.7, 1.3, 0.5),
                       segs=6, aneis=4), 0.006)

    def glifo(kind, cx, cy, z, s, lin="runa"):
        if kind == 0:
            return [[(cx, cy - s), (cx, cy + s)], [(cx - s * 0.6, cy + s * 0.2), (cx, cy - s * 0.3), (cx + s * 0.6, cy + s * 0.2)]]
        if kind == 1:
            return [[(cx + s * math.cos(a), cy + s * math.sin(a)) for a in [i * 2 * math.pi / 12 for i in range(13)]],
                    [(cx, cy - s * 0.4), (cx, cy + s * 0.4)]]
        if kind == 2:
            return [[(cx - s * 0.7, cy + s), (cx + s * 0.5, cy + s * 0.3), (cx - s * 0.5, cy - s * 0.3),
                     (cx + s * 0.7, cy - s)]]
        return [[(cx - s * 0.7, cy - s), (cx, cy + s), (cx + s * 0.7, cy - s)], [(cx - s * 0.4, cy - s * 0.1), (cx + s * 0.4, cy - s * 0.1)]]
    for nome, base_x, cs in (("runas_e", -0.82, [(0, 0.35, 0), (1, 0.75, 1), (2, 1.15, 2), (3, 1.52, 3)]),
                             ("runas_d", 0.82, [(1, 0.4, 1), (3, 0.8, 0), (0, 1.2, 3), (2, 1.55, 2)])):
        g = c.grupo(nome, pivo=(base_x, 0.95, -1.86))
        for kind, y, _k in cs:
            for tr in glifo(kind, base_x, y, -1.85, 0.085):
                c.peca(g, c.tinta([(x, yy, -1.86) for x, yy in tr], 0.022, linha="runa", afasta=0.0), 0, luz=True)
        c.oscilar(g, "esc", "xyz", 0.07, ciclos=2, fase=0.0 if nome.endswith("e") else 0.5)
    g = c.grupo("runas_arco", pivo=(0, 1.72, -1.86))
    for k, kind in enumerate((0, 2, 1, 3, 0)):
        for tr in glifo(kind, -0.7 + k * 0.35, 1.72, -1.85, 0.085):
            c.peca(g, c.tinta([(x, yy, -1.86) for x, yy in tr], 0.022, linha="runa", afasta=0.0), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.06, ciclos=3, fase=0.25)
    # brilho mágico dentro do arco (noite): faixa de luz suave
    g = c.grupo("portal_brilho", pivo=(0, 1.0, -2.4), periodo="noite")
    c.peca(g, c.toro((0, 0.95, -2.45), 0.62, 0.02, "runa", segs=24, segs_tubo=4, rot=(90, 0, 0)), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.05, ciclos=2)
    c.girar(g, "z", 1)
    for k in range(3):  # faíscas mágicas sobem do arco
        particula(c, f"faisca{k}", (-0.4 + 0.4 * k, 0.4, -2.0), 0.022, "runa", dy=1.2, dx=0.05, off=k * 40, T=240,
                  onda=(0.08, 2), periodo="noite", forma="estrela")

    # ================================================= cachoeira à direita + lagoa
    g = c.grupo("penhasco")
    for k, (x, y, z, r, e) in enumerate(((2.55, 0.9, -3.0, 0.9, (1, 1.3, 0.9)), (3.35, 0.8, -2.9, 0.8, (1, 1.4, 0.9)),
                                         (2.0, 1.3, -3.1, 0.75, (0.9, 1.4, 0.9)), (2.85, 1.9, -3.0, 0.75, (1.1, 0.9, 0.9)),
                                         (1.55, 0.6, -3.0, 0.6, (1, 1.1, 0.9)), (3.9, 0.7, -2.6, 0.7, (1, 1.2, 0.9)),
                                         (2.4, 2.25, -3.0, 0.5, (1.3, 0.6, 0.8)))):
        pb(g, blob(c, (x, y, z), r, ["pedra", "musgo", "pedra", "folha2", "pedra", "musgo", "pedra"][k], seed=30 + k,
                       esc=e, segs=9, aneis=6), 0.015)
    # água caindo (placa)
    c.peca(g, c.caixa((1.95, 1.15, -2.38), (0.50, 2.2, 0.06), "agua", chanfro=0.02), 0.010)
    for k, x in enumerate((1.85, 2.05)):
        gg = c.grupo(f"veio{k}", pivo=(x, 1.15, -2.33))
        c.peca(gg, c.caixa((x, 1.15, -2.33), (0.035, 0.7, 0.01), "espuma"), 0, luz=True)
        ciclo(c, gg, T=80 if k != 1 else 60, off=k * 20, dy=-1.25, modo="sino")
    for k, x in enumerate((1.81, 2.09)):
        gg = c.grupo(f"veio_b{k}", pivo=(x, 1.55, -2.33))
        c.peca(gg, c.caixa((x, 1.55, -2.33), (0.03, 0.4, 0.01), "espuma"), 0, luz=True)
        ciclo(c, gg, T=48, off=k * 12, dy=-1.45, modo="sino")
    # lagoa
    lg = c.cilindro((1.75, 0.0, -1.35), 0.03, 1.0, "agua", segs=28)
    c.mover(lg, escala=(1.1, 1.0, 0.62), pivo=(1.75, 0, -1.35))
    c.peca("penhasco", lg, 0.012)
    for k in range(6):
        a = k * 2 * math.pi / 6 + 0.4
        x, z = 1.75 + 1.1 * 1.04 * math.cos(a), -1.35 + 0.62 * 1.04 * math.sin(a)
        pb("penhasco", blob(c, (x, 0.07, z), 0.10 + 0.03 * (k % 3), "pedra", seed=60 + k, segs=5, aneis=3,
                                esc=(1, 0.7, 1)), 0.0)
    # espuma na base
    for k, (dx, ph) in enumerate(((-0.1, 0.0), (0.1, 0.5))):
        gg = c.grupo(f"espuma{k}", pivo=(1.95 + dx, 0.07, -2.2))
        c.peca(gg, c.esfera((1.95 + dx, 0.07, -2.2), 0.12, "espuma", segs=8, aneis=5, escala=(1.1, 0.7, 0.8)), 0.005)
        c.oscilar(gg, "esc", "xyz", 0.22, ciclos=3, fase=ph)
    # ondas (anéis expandindo)
    for k, (x, z, off) in enumerate(((1.95, -1.9, 0), (1.5, -1.2, 80), (2.2, -1.0, 160))):
        gg = c.grupo(f"onda{k}", pivo=(x, 0.045, z))
        c.peca(gg, c.toro((x, 0.045, z), 0.2, 0.012, "espuma", segs=16, segs_tubo=4), 0, luz=True)
        ciclo(c, gg, T=80, off=off % 80, modo="anel")
    # vitórias-régias
    pads = [(1.45, -1.15, 0.17), (1.98, -1.45, 0.15), (1.2, -1.55, 0.13)]
    for k, (x, z, r) in enumerate(pads):
        gg = c.grupo(f"vitoria{k}", pivo=(x, 0.05, z))
        c.peca(gg, c.cilindro((x, 0.04, z), 0.02, r, "folha3", segs=12), 0.006)
        c.peca(gg, c.esfera((x, 0.065, z), 0.03, "rosa" if k % 2 == 0 else "branco", segs=6, aneis=4, escala=(1, 1.3, 1)), 0.004)
        c.oscilar_multi(gg, [("pos", "y", 0.008, 2, k * 0.2), ("rot", "z", 2, 1, k * 0.3)])
    # sapo que pula entre as folhas (evento)
    g = c.grupo("sapo", pivo=(1.45, 0.08, -1.15))
    sp = [c.esfera((1.45, 0.12, -1.15), 0.075, "folha1", segs=8, aneis=6, escala=(1.0, 0.8, 1.2)),
          c.esfera((1.43, 0.18, -1.11), 0.028, "folha3", segs=6, aneis=4), c.esfera((1.47, 0.18, -1.11), 0.028, "folha3", segs=6, aneis=4)]
    c.peca(g, c.juntar_obs(sp), 0.006)
    for dx in (-0.02, 0.02):
        c.peca(g, c.esfera((1.45 + dx - 0.0, 0.19, -1.09), 0.011, "preto", segs=5, aneis=3), 0)
    dxp, dzp = 1.98 - 1.45, -1.45 + 1.15
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (100, 0), (118, dxp), (190, dxp), (208, 0), (LOOP, 0)],
                       ("pos", "z"): [(0, 0), (100, 0), (118, dzp), (190, dzp), (208, 0), (LOOP, 0)],
                       ("pos", "y"): [(0, 0), (100, 0), (109, 0.22), (118, 0), (190, 0), (199, 0.22), (208, 0), (LOOP, 0)],
                       ("esc", "y"): [(0, 1), (96, 1), (100, 0.7), (104, 1.15), (118, 0.8), (124, 1), (186, 1), (190, 0.7),
                                      (194, 1.15), (208, 0.8), (214, 1), (LOOP, 1)]}, interp="LINEAR")
    # peixe que salta (evento)
    g = c.grupo("peixe", pivo=(1.3, 0.05, -1.0))
    pe = [c.esfera((1.3, 0.05, -1.0), 0.06, "laranja", segs=8, aneis=5, escala=(1.5, 0.8, 0.6)),
          c.extrudar([(0, 0), (-0.07, 0.05), (-0.07, -0.05)], 0.015, "laranja", origem=(1.2, 0.05, -1.0), rot=(0, 0, 0))]
    c.peca(g, c.juntar_obs(pe), 0.005)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (40, 0), (66, 0.55), (LOOP, 0.55)],
                       ("pos", "y"): [(0, -0.12), (40, -0.12), (53, 0.42), (66, -0.12), (LOOP, -0.12)],
                       ("rot", "z"): [(0, 70), (40, 70), (53, 0), (66, -70), (LOOP, -70)],
                       ("vis", "xyz"): [(0, 0), (40, 1), (66, 0), (LOOP, 0)]}, interp="LINEAR")
    g = c.grupo("respingo", pivo=(1.3, 0.05, -1.0))
    for k in range(5):
        a = k * 2 * math.pi / 5
        c.peca(g, c.esfera((1.3 + 0.1 * math.cos(a), 0.06, -1.0 + 0.06 * math.sin(a)), 0.02, "espuma", segs=5, aneis=3), 0, luz=True)
    c.chaves_multi(g, {("esc", "xyz"): [(0, 0.01), (40, 0.01), (44, 1.2), (60, 0.3), (68, 0.01), (LOOP, 0.01)],
                       ("pos", "y"): [(0, 0), (40, 0), (50, 0.12), (68, 0), (LOOP, 0)]}, interp="LINEAR")

    # ================================================= ninho com ovos (esquerda)
    nx, nz = -1.22, 0.05
    g = c.grupo("ninho")
    c.peca(g, c.toro((nx, 0.08, nz), 0.34, 0.075, "tronco", segs=14, segs_tubo=5), 0.010)
    ni = c.cilindro((nx, 0.02, nz), 0.1, 0.33, "terra", segs=16)
    c.peca(g, ni, 0.0)
    for k in range(9):
        a = 2 * math.pi * k / 9
        r0 = 0.30
        c.peca(g, c.tubo([(nx + r0 * math.cos(a), 0.07, nz + r0 * math.sin(a)),
                          (nx + (r0 + 0.1) * math.cos(a + 0.5), 0.12 + 0.03 * (k % 3), nz + (r0 + 0.1) * math.sin(a + 0.5)),
                          (nx + (r0 + 0.16) * math.cos(a + 0.9), 0.07, nz + (r0 + 0.16) * math.sin(a + 0.9))],
                         0.012, segs=4, linhas="tronco"), 0.0)
    for k, (dx, dz, ln) in enumerate(((0.12, 0.10, "ovo_g"), (-0.13, 0.08, "ovo_a"), (-0.05, -0.14, "ovo"), (0.15, -0.09, "ovo_g"))):
        gg = c.grupo(f"ovo{k}", pivo=(nx + dx, 0.10, nz + dz))
        c.peca(gg, c.esfera((nx + dx, 0.22, nz + dz), 0.105, ln, segs=10, aneis=7, escala=(0.85, 1.2, 0.85)), 0.007)
        for j in range(3):
            a = j * 2.1 + k
            c.peca(gg, c.esfera((nx + dx + 0.085 * math.cos(a) * 0.8, 0.22 + 0.06 * (j - 1), nz + dz + 0.085 * math.sin(a) * 0.8),
                                0.022, "ovo_a" if ln == "ovo_g" else "ovo_g", segs=5, aneis=3, escala=(1, 1, 0.5)), 0)
        if k < 1:
            c.chaves_multi(gg, {("rot", "z"): [(0, 0), (30 + k * 60, 0), (36 + k * 60, 6), (42 + k * 60, -5),
                                               (48 + k * 60, 4), (54 + k * 60, 0), (LOOP, 0)]})
    # ovo que racha: o ovo "centro" (frente) balança, racha, abre; filhote espia
    ex_, ez_ = nx - 0.02, nz + 0.28
    g = c.grupo("ovo_r", pivo=(ex_, 0.10, ez_))
    c.peca(g, c.esfera((ex_, 0.24, ez_), 0.12, "ovo", segs=10, aneis=7, escala=(0.85, 1.2, 0.85)), 0.007)
    for j in range(4):
        a = j * 1.7
        c.peca(g, c.esfera((ex_ + 0.10 * math.cos(a) * 0.85, 0.2 + 0.07 * (j % 2), ez_ + 0.10 * math.sin(a) * 0.85), 0.025,
                           "ovo_g", segs=5, aneis=3, escala=(1, 1, 0.5)), 0)
    c.peca(g, c.tinta([(ex_ - 0.07, 0.25, ez_ + 0.095), (ex_ - 0.03, 0.30, ez_ + 0.11), (ex_ - 0.01, 0.25, ez_ + 0.12),
                       (ex_ + 0.03, 0.31, ez_ + 0.115), (ex_ + 0.06, 0.26, ez_ + 0.10)], 0.012, normal=(0, 0, 1)), 0)
    c.chaves_multi(g, {("rot", "z"): [(0, 0), (90, 0), (96, 9), (102, -8), (108, 9), (114, -7), (120, 6), (126, -5),
                                      (132, 3), (138, 0), (150, 0), (156, 7), (162, -6), (168, 0), (LOOP, 0)],
                       ("vis", "xyz"): [(0, 1), (170, 0), (225, 1), (LOOP, 1)]}, interp="LINEAR")
    # casca aberta (metade de baixo) + tampa que voa + filhote
    g = c.grupo("casca_base", pivo=(ex_, 0.10, ez_))
    cb = meia_esfera(c, (ex_, 0.24, ez_), 0.12, "ovo", esc=(0.85, 1.2, 0.85), cima=False, corte=0.15)
    c.peca(g, cb, 0.007)
    c.chaves_multi(g, {("vis", "xyz"): [(0, 0), (170, 1), (225, 0), (LOOP, 0)]}, interp="LINEAR")
    g = c.grupo("casca_tampa", pivo=(ex_, 0.31, ez_))
    ct = meia_esfera(c, (ex_, 0.24, ez_), 0.122, "ovo", esc=(0.85, 1.2, 0.85), cima=True, corte=0.15)
    c.peca(g, ct, 0.007)
    c.chaves_multi(g, {("pos", "y"): [(0, 0), (168, 0), (172, 0.05), (182, 0.30), (194, 0.0), (LOOP, 0.0)],
                       ("pos", "x"): [(0, 0), (168, 0), (194, 0.18), (LOOP, 0.18)],
                       ("pos", "z"): [(0, 0), (168, 0), (194, 0.14), (LOOP, 0.14)],
                       ("rot", "z"): [(0, 0), (168, 0), (182, -50), (194, -95), (LOOP, -95)],
                       ("vis", "xyz"): [(0, 0), (170, 1), (225, 0), (LOOP, 0)]}, interp="LINEAR")
    g = c.grupo("filhote", pivo=(ex_, 0.20, ez_))
    fh = [c.esfera((ex_, 0.30, ez_), 0.095, "folha3", segs=10, aneis=7, escala=(1.05, 0.95, 1.0)),
          c.esfera((ex_, 0.285, ez_ + 0.075), 0.045, "folha3", segs=8, aneis=5, escala=(1.2, 0.8, 1.0)),
          cone(c, (ex_ - 0.05, 0.37, ez_), 0.05, 0.016, "branco", segs=5),
          cone(c, (ex_ + 0.05, 0.37, ez_), 0.05, 0.016, "branco", segs=5)]
    c.peca(g, c.juntar_obs(fh), 0.007)
    for dx in (-0.04, 0.04):
        c.peca(g, c.esfera((ex_ + dx, 0.32, ez_ + 0.083), 0.02, "branco", segs=6, aneis=4), 0.0)
        c.peca(g, c.esfera((ex_ + dx, 0.32, ez_ + 0.098), 0.011, "preto", segs=5, aneis=3), 0)
    c.peca(g, c.esfera((ex_ - 0.07, 0.27, ez_ + 0.06), 0.02, "rosa", segs=5, aneis=3), 0)
    c.peca(g, c.esfera((ex_ + 0.07, 0.27, ez_ + 0.06), 0.02, "rosa", segs=5, aneis=3), 0)
    c.chaves_multi(g, {("pos", "y"): [(0, -0.18), (172, -0.18), (186, 0.0), (198, -0.02), (204, 0.0), (214, -0.0), (226, -0.2), (LOOP, -0.18)],
                       ("rot", "z"): [(0, 0), (186, 0), (192, 8), (198, -8), (204, 6), (212, -6), (220, 0), (LOOP, 0)],
                       ("vis", "xyz"): [(0, 0), (171, 1), (226, 0), (LOOP, 0)]}, interp="LINEAR")
    # estrelinhas de nascimento
    for k, (dx, dy) in enumerate(((-0.2, 0.55), (0.18, 0.64))):
        brilho(c, f"nasc{k}", ex_ + dx, dy, ez_ + 0.1, 0.07, "amarelo", [186 + k * 6], dur=8)

    # ================================================= cogumelos que quicam (direita à frente e esquerda)
    for k, (x, z, r, h, cor) in enumerate(((1.15, 0.30, 0.30, 0.34, "cogu"), (1.55, 0.55, 0.19, 0.22, "laranja"),
                                          (0.98, 0.62, 0.13, 0.15, "rosa"), (-2.0, 0.55, 0.22, 0.26, "cogu"),
                                          (-1.8, 0.78, 0.13, 0.15, "azul_b"))):
        gg = c.grupo(f"cogu{k}", pivo=(x, 0, z))
        cogumelo(c, gg, x, z, r, h, cor, pintas=cor in ("cogu", "laranja"))
        c.chaves_multi(gg, {("esc", "y"): [(0, 1), (10 + k * 22, 1), (16 + k * 22, 0.82), (22 + k * 22, 1.14),
                                           (30 + k * 22, 0.97), (36 + k * 22, 1), (LOOP, 1)],
                            ("esc", "x"): [(0, 1), (10 + k * 22, 1), (16 + k * 22, 1.12), (22 + k * 22, 0.92),
                                           (30 + k * 22, 1.02), (36 + k * 22, 1), (LOOP, 1)]})
    # cogumelos brilhantes (noite)
    for k, (x, z) in enumerate(((-2.35, -0.35), (2.2, 0.3))):
        gg = c.grupo(f"cogu_luz{k}", pivo=(x, 0, z), periodo="noite")
        c.peca(gg, c.cilindro((x, 0, z), 0.12, 0.03, "branco", segs=6), 0.004)
        c.peca(gg, meia_esfera(c, (x, 0.11, z), 0.08, "runa", esc=(1, 0.8, 1), segs=8, aneis=5), 0, luz=True)
        c.oscilar(gg, "esc", "xyz", 0.12, ciclos=2, fase=k * 0.25)

    # ================================================= tronco caído, caracol, flores
    g = c.grupo("tronco_caido")
    c.peca(g, c.tubo([(-3.1, 0.2, -1.1), (-2.3, 0.2, -1.1), (-1.5, 0.19, -1.05)], [0.20, 0.20, 0.17], segs=10, linhas="tronco"), 0.012)
    c.peca(g, c.cilindro((-1.5, 0.19, -1.05), 0.02, 0.15, "terra", eixo="x", segs=10), 0)
    for k in range(5):
        pb(g, blob(c, (-2.9 + k * 0.38, 0.38, -1.1), 0.1, "musgo", seed=k + 70, esc=(1.2, 0.5, 1), segs=6, aneis=4), 0.005)
    gg = c.grupo("caracol", pivo=(-2.5, 0.43, -1.0))
    car = [c.esfera((-2.5, 0.50, -1.0), 0.06, "terra", segs=8, aneis=6, escala=(1, 1, 0.8)),
           c.esfera((-2.40, 0.455, -1.0), 0.05, "branco", segs=7, aneis=5, escala=(1.4, 0.7, 0.8))]
    c.peca(gg, c.juntar_obs(car), 0.005)
    c.peca(gg, c.tinta([(-2.5, 0.50, -0.94), (-2.47, 0.52, -0.94), (-2.5, 0.54, -0.94), (-2.53, 0.52, -0.94)], 0.01, fechado=True), 0)
    ciclo(c, gg, T=240, dx=0.7, modo="sino")
    rng_f = [(-1.75, 0.65, 0.20, "rosa"), (-2.4, 0.3, 0.17, "amarelo"), (1.85, 0.7, 0.18, "azul_b"), (2.6, 0.35, 0.22, "rosa"),
             (-1.45, 0.95, 0.16, "amarelo"), (2.25, 0.95, 0.18, "laranja"), (-2.9, 0.2, 0.2, "azul_b"), (0.9, 1.0, 0.15, "rosa"),
             (-0.95, 0.9, 0.17, "azul_b"), (1.5, 1.05, 0.16, "amarelo")]
    for k0 in range(5):
        gg = c.grupo(f"flor{k0}", pivo=(rng_f[2 * k0][0], 0, rng_f[2 * k0][1]))
        for x, z, h, cor in rng_f[2 * k0:2 * k0 + 2]:
            flor(c, gg, x, z, h, cor, "amarelo" if cor != "amarelo" else "laranja")
        c.oscilar(gg, "rot", "z", 6, ciclos=2 + k0 % 2, fase=k0 * 0.17)
    for k, (x, z) in enumerate(((-0.95, 1.1), (0.95, 1.2), (-0.1, 1.7))):
        gg = c.grupo(f"mato{k}", pivo=(x, 0, z))
        capim(c, gg, x, z, 0.26, n=7, cor="folha3" if k % 2 else "folha1", seed=k)
        c.oscilar(gg, "rot", "z", 5, ciclos=2, fase=k * 0.17)

    # ================================================= seres vivos: borboletas, pássaro, folhas, vaga-lumes
    for k, (x, y, z, ln, per) in enumerate(((0.6, 0.9, 0.4, "laranja", "dia"), (-0.4, 1.3, -0.4, "azul_b", "dia"),
                                           (1.3, 0.75, 0.5, "rosa", "tarde"))):
        gg = c.grupo(f"borboleta{k}", pivo=(x, y, z), periodo=per)
        asa = [c.esfera((x - 0.05, y + 0.01, z), 0.05, ln, segs=6, aneis=4, escala=(1, 1.2, 0.2)),
               c.esfera((x + 0.05, y + 0.01, z), 0.05, ln, segs=6, aneis=4, escala=(1, 1.2, 0.2)),
               c.esfera((x, y, z), 0.02, "preto", segs=5, aneis=4, escala=(0.5, 1.6, 0.5))]
        c.peca(gg, c.juntar_obs(asa), 0.003)
        c.oscilar_multi(gg, [("pos", "x", 0.45, 1, k * 0.25), ("pos", "y", 0.12, 2, k * 0.25), ("pos", "z", 0.25, 1, 0.25 + k * 0.25),
                             ("esc", "x", -0.55, 24, 0.0)])
    # pássaro cruzando o céu (evento)
    g = c.grupo("passaro", pivo=(-3.5, 3.0, -8.6), periodo="dia")
    c.peca(g, c.poligonos([[(-3.6, 3.0, -8.6), (-3.5, 2.92, -8.6), (-3.3, 3.04, -8.6), (-3.5, 3.0, -8.6)]], "preto"), 0, luz=True)
    c.peca(g, c.poligonos([[(-3.5, 3.0, -8.6), (-3.55, 3.1, -8.6), (-3.8, 3.14, -8.6), (-3.5, 2.98, -8.6)]], "preto"), 0, luz=True)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (30, 0), (110, 9.0), (LOOP, 9.0)], ("pos", "y"): [(0, 0), (30, 0), (70, 0.5), (110, 0.1), (LOOP, 0.1)],
                       ("esc", "y"): [(q, 1 if (q // 5) % 2 == 0 else 0.4) for q in range(30, 111, 5)] + [(LOOP, 1)],
                       ("vis", "xyz"): [(0, 0), (30, 1), (110, 0), (LOOP, 0)]}, interp="LINEAR")
    for k in range(4):
        ciclo_x = -2.4 + 1.6 * k
        particula(c, f"folha_caindo{k}", (ciclo_x, 2.8, -0.3 - 0.5 * (k % 3)), 0.05, ["folha3", "folha1", "laranja"][k % 3], dy=-2.7, dx=0.5 * (1 if k % 2 else -1),
                  off=k * 34, T=240, onda=(0.18, 2), periodo=None, luz=False, forma="flor", gira=360 * (1 if k % 2 else -1), modo="sino",
                  contorno=0.004)
    for k in range(6):
        x = -2.4 + k * 0.95
        particula(c, f"vaga{k}", (x, 0.35 + 0.15 * (k % 4), -0.3 + 0.35 * ((k * 3) % 5)), 0.03, "vaga", dy=0.5 * (1 if k % 2 else -0.4),
                  dx=0.3 * (1 if k % 3 else -1), off=k * 24, T=120 if k % 2 else 240, onda=(0.12, 3), periodo="noite", forma="esfera")
    # raios de sol entre as folhas (dia/tarde)
    for per in ("dia", "tarde"):
        for k, (x, w) in enumerate(((-0.45, 0.04), (0.55, 0.05))):
            gg = c.grupo(f"raio_{per}{k}", pivo=(x, 3.0, -3.3), periodo=per)
            c.peca(gg, c.poligonos([[(x - w, 3.0, -3.3), (x - w - 0.55, 0.0, -3.3), (x + w - 0.55 + 0.12, 0.0, -3.3), (x + w, 3.0, -3.3)]], "raio"),
                   0, luz=True)
            c.oscilar_multi(gg, [("esc", "x", 0.3, 1, k * 0.25), ("rot", "z", 2.0, 1, k * 0.25)])
    descarregar(c)
    c.ancora("parede", (0.0, 2.3, -1.9), 0.6)
    c.ancora("teto", (0.0, 2.85, -1.8), 3.8)
    c.ancora("chao_e", (-2.5, 0.0, 0.9), 0.8)
    c.ancora("chao_d", (2.7, 0.0, 0.6), 0.8)
    c.ancora("mesa", (-2.1, 0.40, -1.1), 0.45)
    c.ancora("porta", (-1.6, 1.55, -2.03), 0.45)


def main():
    a = args_padrao("lazer_dragao_classico")
    c = Cena("lazer_dragao_classico", PALETA)
    construir(c)
    exportar(c, a.saida)


if __name__ == "__main__":
    main()
