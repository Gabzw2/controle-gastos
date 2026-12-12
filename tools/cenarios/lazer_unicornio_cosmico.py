#!/usr/bin/env python3
"""Lazer do Unicórnio Cósmico: ESPAÇO.

Chão de meteoro com crateras, rochas e cristais brilhantes; planeta de anéis girando (com luas), planetas, nebulosa
(muda de cor por período), galáxia em espiral, estrelas piscando, asteroides à deriva, satélite, antena de radar,
foguete pousado, telescópio, bandeira, mesa com holograma; eventos: estrelas cadentes, cometa e disco voador.

  /tmp/bvenv/bin/python tools/cenarios/lazer_unicornio_cosmico.py -o /tmp/cenarios/lazer_unicornio_cosmico.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _uni_comum import (brilho4, ciclo, estrela, estrela_cadente, estrela_pts, estrelas_ceu, exportar_leve,  # noqa: E402
                        pulso)

PALETA = {
    "reg": tons("A096C6", 0.20, 0.38, 0.12),
    "reg2": tons("C0B6DC", 0.18, 0.34, 0.15),
    "pedra": tons("57547F", 0.20, 0.38, 0.12),
    "cr_c": plano("5EF0FF"), "cr_m": plano("FF5FE0"), "cr_r": plano("B38BFF"),
    "p1a": tons("F2B25C", 0.16, 0.30, 0.25), "p1b": tons("DE7C4A", 0.18, 0.34, 0.2),
    "anel": tons("9AE6F5", 0.16, 0.30, 0.3),
    "p2": tons("E4575F", 0.18, 0.34, 0.25), "p3": tons("5EA8FF", 0.16, 0.30, 0.3),
    "metal": tons("C9CFE0", 0.20, 0.36, 0.3), "painel": tons("3F62B8", 0.20, 0.38, 0.3),
    "branco": tons("F4F5FA", 0.14, 0.28, 0.0),
    "vermelho_luz": plano("FF4D5E"), "amarelo_luz": plano("FFE066"), "branco_luz": plano("FFFFFF"),
    "ceu_dia": plano("17356A"), "ceu_dia2": plano("2A6A9A"),
    "ceu_tarde": plano("35195C"), "ceu_tarde2": plano("A02F78"),
    "ceu_noite": plano("08082A"), "ceu_noite2": plano("231656"),
    "neb_dia1": plano("2F8FB0"), "neb_dia2": plano("6BDCE0"),
    "neb_tarde1": plano("D4508C"), "neb_tarde2": plano("FFA070"),
    "neb_noite1": plano("5B3AA8"), "neb_noite2": plano("B864E8"),
}

PER = {"dia": ("ceu_dia", "ceu_dia2", "neb_dia1", "neb_dia2"),
       "tarde": ("ceu_tarde", "ceu_tarde2", "neb_tarde1", "neb_tarde2"),
       "noite": ("ceu_noite", "ceu_noite2", "neb_noite1", "neb_noite2")}


def blob(cx, cy, r, seed, n=18, ex=1.0, ey=0.7):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + 0.18 * math.sin(a * 3 + seed) + 0.1 * math.sin(a * 5 + seed * 2)
        pts.append((cx + r * ex * k * math.cos(a), cy + r * ey * k * math.sin(a)))
    return pts


def planeta_bandas(c, g, centro, r, cores, segs=12, cont=0.015):
    x, y, z = centro
    n = len(cores) + 1
    caminho, rs = [], []
    for i in range(n):
        t = -1 + 2 * i / (n - 1)
        caminho.append((x, y + r * t, z))
        rs.append(max(0.001, r * math.sqrt(1 - t * t)))
    c.peca(g, c.tubo(caminho, rs, segs=segs, linhas=cores), cont)


def ceu_espacial(c):
    for per, (top, bot, n1, n2) in PER.items():
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 11.0, -9.0), (70, 16, 0.1), top), 0, luz=True)
        c.peca(g, c.caixa((0, -3.0, -8.95), (70, 11.4, 0.1), bot), 0, luz=True)
        c.peca(g, c.caixa((0, 3.3, -8.97), (70, 1.6, 0.1), bot), 0, luz=True)
        for k, (cx, cy, r, sd) in enumerate(((-1.6, 1.4, 2.4, 0.3), (3.8, 2.8, 1.9, 1.7), (-6.0, 3.2, 1.8, 2.2), (6.8, 0.8, 1.8, 0.9))):
            c.peca(g, c.extrudar(blob(cx, cy, r, sd, ex=1.5, ey=0.8), 0.02, n1, origem=(0, 0, -8.85)), 0, luz=True)
            c.peca(g, c.extrudar(blob(cx + 0.3, cy + 0.15, r * 0.6, sd + 1, ex=1.4, ey=0.8), 0.02, n2, origem=(0, 0, -8.8)), 0, luz=True)
        # poeira de estrelas fixa (minúsculas)
        for k in range(46):
            x = -9 + (k * 37 % 90) / 5.0
            y = 0.6 + ((k * 53) % 41) / 10.0
            s = 0.04 + 0.03 * (k % 3)
            c.peca(g, c.extrudar([(0, s), (s * 0.3, s * 0.3), (s, 0), (s * 0.3, -s * 0.3), (0, -s), (-s * 0.3, -s * 0.3), (-s, 0),
                                  (-s * 0.3, s * 0.3)], 0.005, "branco_luz", origem=(x, y, -8.7)), 0, luz=True)


def galaxia(c):
    gx, gy, gz = -4.1, 2.9, -8.5
    g = c.grupo("galaxia", pivo=(gx, gy, gz))
    for arm in range(2):
        pts_out, pts_in = [], []
        for i in range(10):
            t = i / 9
            a = arm * math.pi + t * 3.2
            r = 0.15 + t * 1.1
            w = 0.18 * (1 - t * 0.5)
            pts_out.append((gx + r * math.cos(a) * 1.0, gy + r * math.sin(a) * 1.0))
            pts_in.append((gx + (r - w) * math.cos(a + 0.18), gy + (r - w) * math.sin(a + 0.18)))
        c.peca(g, c.extrudar(pts_out + pts_in[::-1], 0.02, "branco_luz", origem=(0, 0, gz)), 0, luz=True)
    c.peca(g, c.cilindro((gx, gy, gz), 0.02, 0.2, "amarelo_luz", eixo="z", segs=10), 0, luz=True)
    c.girar(g, "z", -1)


def planetas(c):
    # planeta grande com anéis que giram
    px, py, pz = 0.5, 2.25, -6.0
    g = c.grupo("planeta_g", pivo=(px, py, pz))
    planeta_bandas(c, g, (px, py, pz), 1.3, ["p1a", "p1b", "p1a", "p1a", "p1b", "p1a", "p1b", "p1a", "p1a", "p1b", "p1a"], segs=14)
    c.chaves_multi(g, {("rot", "x"): [(0, 58), (LOOP, 58)], ("rot", "z"): [(0, -14), (LOOP, -14)]})
    a = c.grupo("planeta_aneis", pivo=(px, py, pz), pai="planeta_g")
    ob = c.toro((px, py, pz), 2.1, 0.17, "anel", segs=26, segs_tubo=4)
    c.peca(a, ob, 0.012)
    c.peca(a, c.toro((px, py, pz), 1.7, 0.07, "p1a", segs=22, segs_tubo=4), 0.008)
    for k in range(10):
        ang = 2 * math.pi * k / 10
        c.peca(a, c.esfera((px + 2.1 * math.cos(ang), py, pz + 2.1 * math.sin(ang)), 0.1, "branco_luz" if k % 2 else "amarelo_luz",
                           segs=5, aneis=3), 0, luz=True)
    c.girar(a, "y", 1)
    # planeta vermelho com lua em órbita
    qx, qy, qz = -3.4, 1.9, -7.0
    g = c.grupo("planeta_v", pivo=(qx, qy, qz))
    planeta_bandas(c, g, (qx, qy, qz), 0.8, ["p2", "p2", "p2", "p2", "p2", "p2", "p2", "p2"], segs=12)
    for dx, dy in ((0.25, 0.25), (-0.3, -0.1), (0.1, -0.35)):
        c.peca(g, c.cilindro((qx + dx, qy + dy, qz + 0.78), 0.03, 0.11, "p1b", eixo="z", segs=8), 0.004)
    c.oscilar(g, "pos", "y", 0.1, ciclos=1)
    g = c.grupo("lua_orbita", pivo=(qx, qy, qz))
    c.peca(g, c.esfera((qx + 1.3, qy, qz), 0.2, "metal", segs=8, aneis=5), 0.008)
    c.peca(g, c.cilindro((qx + 1.3 - 0.07, qy + 0.05, qz + 0.18), 0.03, 0.05, "reg", eixo="z", segs=6), 0)
    ciclo(c, g, 240, 0, lambda f: {("pos", "x"): 1.3 * (math.cos(2 * math.pi * f) - 1), ("pos", "z"): 1.3 * math.sin(2 * math.pi * f),
                                  ("pos", "y"): 0.25 * math.sin(2 * math.pi * f)}, passo=8)
    # planeta azul distante
    rx, ry, rz = 3.9, 2.9, -8.0
    g = c.grupo("planeta_a", pivo=(rx, ry, rz))
    planeta_bandas(c, g, (rx, ry, rz), 0.7, ["p3", "branco", "p3", "p3", "branco", "p3", "p3"], segs=12)
    c.oscilar(g, "pos", "y", 0.12, ciclos=1, fase=0.4)


def corpos_espaciais(c):
    # asteroides à deriva
    for k, (x, y, z, r, volt, dy) in enumerate(((-2.2, 3.0, -4.5, 0.2, 1, 0.12), (2.9, 1.9, -3.5, 0.25, -1, 0.1), (-4.2, 1.5, -3.8, 0.22, 2, 0.14),
                                                  (3.7, 3.2, -4.8, 0.17, -2, 0.1))):
        g = c.grupo(f"asteroide{k}", pivo=(x, y, z))
        c.peca(g, c.esfera((x, y, z), r, "pedra", segs=6, aneis=4, escala=(1.2, 0.9, 1.0)), 0.01)
        c.peca(g, c.cilindro((x + r * 0.5, y + r * 0.35, z + r * 0.6), 0.02, r * 0.28, "reg", eixo="z", segs=5), 0)
        c.oscilar_multi(g, [("rot", "z", 40, 1, k * 0.2), ("rot", "y", 30, 2, k * 0.1), ("pos", "y", dy, 2, k * 0.25)])
    # satélite que atravessa
    sx, sy, sz = -4.8, 3.0, -4.0
    g = c.grupo("satelite", pivo=(sx, sy, sz))
    c.peca(g, c.caixa((sx, sy, sz), (0.22, 0.2, 0.2), "metal", chanfro=0.02), 0.01)
    for s in (-1, 1):
        c.peca(g, c.tubo([(sx + s * 0.11, sy, sz), (sx + s * 0.2, sy, sz)], 0.012, segs=4, linhas="metal"), 0)
        c.peca(g, c.caixa((sx + s * 0.45, sy, sz), (0.45, 0.2, 0.02), "painel"), 0.006)
    c.peca(g, c.tubo([(sx, sy + 0.1, sz), (sx, sy + 0.25, sz)], 0.01, segs=4, linhas="metal"), 0)
    c.peca(g, c.esfera((sx, sy + 0.27, sz), 0.03, "metal", segs=6, aneis=4), 0.004)
    ciclo(c, g, 240, 0, lambda f: {("pos", "x"): 9.6 * f, ("pos", "y"): 0.25 * math.sin(2 * math.pi * f * 2),
                                   ("rot", "z"): 12 * math.sin(2 * math.pi * f * 3), ("esc", "xyz"): pulso(f, 0.04)}, passo=6)
    g = c.grupo("satelite_luz", pivo=(sx, sy + 0.27, sz), pai="satelite")
    c.peca(g, c.esfera((sx, sy + 0.3, sz + 0.03), 0.03, "vermelho_luz", segs=5, aneis=3), 0, luz=True)
    c.piscar(g, [(a, a + 6) for a in range(0, LOOP, 24)])
    # disco voador (evento)
    ux, uy, uz = -4.5, 2.2, -3.2
    g = c.grupo("ovni", pivo=(ux, uy, uz))
    c.peca(g, c.esfera((ux, uy + 0.1, uz), 0.15, "branco", segs=8, aneis=5, escala=(1, 0.9, 1)), 0.007)
    c.peca(g, c.cilindro((ux, uy, uz), 0.05, 0.3, "metal", r_topo=0.15, segs=10), 0.008)
    c.peca(g, c.cilindro((ux, uy - 0.05, uz), 0.05, 0.15, "metal", r_topo=0.3, segs=10), 0.008)
    for k in range(5):
        a = 2 * math.pi * k / 5
        c.peca(g, c.esfera((ux + 0.24 * math.cos(a), uy + 0.02, uz + 0.24 * math.sin(a)), 0.03,
                           "amarelo_luz" if k % 2 else "cr_m", segs=5, aneis=3), 0, luz=True)
    c.peca(g, c.esfera((ux, uy + 0.12, uz + 0.1), 0.045, "cr_c", segs=5, aneis=3), 0, luz=True)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (150, 0), (240 - 10, 9.5), (LOOP, 9.5)],
                       ("pos", "y"): [(q, 0.15 * math.sin(q * 0.25)) for q in range(0, LOOP + 1, 8)],
                       ("rot", "z"): [(q, 6 * math.sin(q * 0.25 + 1)) for q in range(0, LOOP + 1, 8)],
                       ("vis", "xyz"): [(0, 0), (150, 1), (230, 0), (LOOP, 0)]}, interp="LINEAR")
    # cometa (evento)
    g = c.grupo("cometa", pivo=(3.6, 3.5, -6.5))
    hx, hy, hz = 3.6, 3.5, -6.5
    c.peca(g, c.esfera((hx, hy, hz), 0.17, "branco_luz", segs=8, aneis=5), 0, luz=True)
    c.peca(g, c.esfera((hx, hy, hz - 0.01), 0.26, "cr_c", segs=8, aneis=5), 0, luz=True)
    ang = math.atan2(-1.3, -3.0)
    ux_, uy_ = math.cos(ang), math.sin(ang)
    px_, py_ = -uy_, ux_
    L = 2.6
    tail = [(hx - px_ * 0.2, hy - py_ * 0.2, hz - 0.02), (hx + px_ * 0.2, hy + py_ * 0.2, hz - 0.02), (hx - ux_ * L, hy - uy_ * L, hz - 0.02)]
    c.peca(g, c.poligonos([tail], "cr_c"), 0, luz=True)
    tail2 = [(hx - px_ * 0.1, hy - py_ * 0.1, hz - 0.01), (hx + px_ * 0.1, hy + py_ * 0.1, hz - 0.01), (hx - ux_ * L * 0.7, hy - uy_ * L * 0.7, hz - 0.01)]
    c.peca(g, c.poligonos([tail2], "branco_luz"), 0, luz=True)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (120, 0), (225, -7.4), (LOOP, -7.4)],
                       ("pos", "y"): [(0, 0), (120, 0), (225, -3.2), (LOOP, -3.2)],
                       ("vis", "xyz"): [(0, 0), (120, 1), (225, 0), (LOOP, 0)]}, interp="LINEAR")
    estrela_cadente(c, "meteoro_a", (3.2, 3.2, -5.0), -4.2, -1.4, 26, 22, "branco_luz", "cr_c", 1.5)
    estrela_cadente(c, "meteoro_b", (-1.0, 3.3, -5.5), 4.4, -1.1, 88, 24, "amarelo_luz", "cr_m", 1.4)


def solo(c):
    f = c.grupo("fixo")
    c.peca(f, c.caixa((0, -0.2, -1.2), (13.5, 0.4, 7.6), "reg"), 0, plano=True)
    # cadeias de montanhas ao fundo
    for z, cor, h, ph in ((-5.2, "pedra", 1.2, 0.0), (-4.3, "reg2", 0.8, 1.3)):
        pts = [(-9, 0)]
        for i in range(0, 19):
            x = -9 + i
            pts.append((x, h * (0.45 + 0.55 * abs(math.sin(i * 1.3 + ph)))))
        pts.append((9, 0))
        c.peca(f, c.extrudar(pts[::-1], 0.3, cor, origem=(0, 0, z)), 0.012 if z > -5 else 0)
    # crateras
    for k, (x, z, r) in enumerate(((-1.6, -0.9, 0.55), (1.3, -1.5, 0.7), (-2.8, 0.5, 0.45), (3.0, 0.6, 0.5), (0.2, -2.6, 0.9), (-3.6, -2.0, 0.8))):
        ob = c.toro((x, 0.02, z), r, 0.05, "reg2", segs=12, segs_tubo=4)
        c.mover(ob, escala=(1, 0.7, 0.6), pivo=(x, 0.02, z))
        c.peca(f, ob, 0.006)
        c.peca(f, c.mover(c.cilindro((x, 0.005, z), 0.01, r * 0.92, "pedra", segs=12), escala=(1, 1, 0.6), pivo=(x, 0.0, z)), 0)
    # rochas
    for k, (x, z, r) in enumerate(((-1.2, -0.3, 0.17), (1.5, -0.3, 0.2), (-3.2, -0.3, 0.3), (3.5, -1.0, 0.35), (-0.8, -2.3, 0.3), (2.0, -2.5, 0.28),
                                   (0.9, 1.2, 0.1), (-1.7, 1.3, 0.12))):
        c.peca(f, c.esfera((x, r * 0.35, z), r, "pedra" if k % 2 else "reg2", segs=6, aneis=4, escala=(1.2, 0.8, 1.0)), 0.008)
    # foguete pousado
    fx, fz = -3.35, -1.65
    c.peca(f, c.cilindro((fx, 0.25, fz), 0.9, 0.2, "branco", r_topo=0.19, segs=10), 0.011)
    c.peca(f, c.cilindro((fx, 1.15, fz), 0.45, 0.19, "vermelho_luz", r_topo=0.001, segs=10), 0.011)
    c.peca(f, c.cilindro((fx, 0.45, fz + 0.18), 0.02, 0.09, "painel", eixo="z", segs=8), 0.005)
    c.peca(f, c.cilindro((fx, 0.45, fz + 0.2), 0.01, 0.06, "cr_c", eixo="z", segs=8), 0, luz=True)
    for a in (0, 120, 240):
        ar = math.radians(a)
        c.peca(f, c.extrudar([(0, 0), (0.2, -0.2), (0.22, -0.2), (0.0, 0.4)], 0.04, "vermelho_luz",
                             origem=(fx + 0.2 * math.sin(ar), 0.45, fz + 0.2 * math.cos(ar)), rot=(0, a, 0)), 0.006)
    c.peca(f, c.cilindro((fx, 0.05, fz), 0.2, 0.12, "metal", segs=8), 0.006)
    # telescópio
    tx, tz = -1.9, 0.5
    for a in (90, 210, 330):
        ar = math.radians(a)
        c.peca(f, c.tubo([(tx, 0.55, tz), (tx + 0.28 * math.cos(ar), 0.0, tz + 0.28 * math.sin(ar))], 0.017, segs=4, linhas="metal"), 0.004)
    g = c.grupo("telescopio", pivo=(tx, 0.58, tz))
    c.peca(g, c.cilindro((tx - 0.2, 0.58, tz), 0.55, 0.06, "metal", r_topo=0.08, eixo=(0.55, 0.7, -0.1), segs=8), 0.008)
    c.peca(g, c.cilindro((tx + 0.2, 0.89, tz - 0.05), 0.06, 0.1, "painel", eixo=(0.55, 0.7, -0.1), segs=8), 0.006)
    c.oscilar_multi(g, [("rot", "y", 12, 1, 0.0), ("rot", "z", 4, 2, 0.3)])
    # bandeira
    bx, bz = 1.5, -2.1
    c.peca(f, c.cilindro((bx, 0, bz), 1.3, 0.025, "metal", segs=5), 0.005)
    c.peca(f, c.esfera((bx, 1.33, bz), 0.04, "amarelo_luz", segs=5, aneis=3), 0)
    g = c.grupo("bandeira", pivo=(bx, 1.2, bz))
    c.peca(g, c.solidify(c.folha(lambda s, t: (bx + s * 0.55, 1.22 - t * 0.35, bz + 0.05 * math.sin(s * 8)), 8, 3, "vermelho_luz"), 0.012), 0.005, luz=True)
    c.peca(g, c.extrudar(estrela_pts(0.1), 0.02, "branco_luz", origem=(bx + 0.2, 1.05, bz + 0.03)), 0, luz=True)
    c.oscilar_multi(g, [("rot", "y", 12, 3, 0.0), ("rot", "z", 3, 2, 0.5)])
    # antena de radar
    ax, az = 3.15, -1.8
    c.peca(f, c.cilindro((ax, 0, az), 0.5, 0.05, "metal", segs=6), 0.006)
    c.peca(f, c.cilindro((ax, 0, az), 0.06, 0.16, "pedra", segs=8), 0.005)
    g = c.grupo("radar", pivo=(ax, 0.55, az))
    c.peca(g, c.esfera((ax, 0.62, az), 0.22, "branco", segs=8, aneis=5, escala=(1, 0.35, 1)), 0.008)
    c.peca(g, c.tubo([(ax, 0.62, az), (ax, 0.8, az)], 0.012, segs=4, linhas="metal"), 0)
    c.peca(g, c.esfera((ax, 0.82, az), 0.04, "vermelho_luz", segs=5, aneis=3), 0, luz=True)
    c.girar(g, "y", 1)
    # mesa com holograma
    mx, mz, my = 1.95, -0.6, 0.34
    c.peca(f, c.cilindro((mx, 0, mz), my, 0.22, "pedra", r_topo=0.28, segs=7), 0.01)
    c.peca(f, c.cilindro((mx, my, mz), 0.04, 0.3, "reg2", segs=8), 0.008)
    c.peca(f, c.cilindro((mx, my + 0.04, mz), 0.02, 0.1, "cr_c", segs=8), 0.004, luz=True)
    g = c.grupo("holograma", pivo=(mx, my + 0.22, mz))
    c.peca(g, c.esfera((mx, my + 0.22, mz), 0.1, "cr_c", segs=8, aneis=5), 0, luz=True)
    c.peca(g, c.toro((mx, my + 0.22, mz), 0.17, 0.008, "branco_luz", segs=14, segs_tubo=3, rot=(65, 0, 0)), 0, luz=True)
    c.peca(g, c.esfera((mx + 0.17, my + 0.22, mz), 0.025, "amarelo_luz", segs=5, aneis=3), 0, luz=True)
    c.girar(g, "y", 2)
    c.ancora("mesa", (mx, my + 0.04, mz), 0.4)
    return f


def cristais(c, f):
    cores = ["cr_c", "cr_m", "cr_r"]
    for gi, (x, z, e) in enumerate(((-2.4, -1.1, 1.0), (2.9, -0.2, 1.1), (-1.5, -2.9, 1.5), (3.6, -2.4, 0.9))):
        g = c.grupo(f"cristais{gi}", pivo=(x, 0.0, z))
        for k, (dx, dz, h, r, inc) in enumerate(((0, 0, 0.8, 0.12, 0), (0.22, 0.1, 0.5, 0.09, 12), (-0.2, 0.08, 0.6, 0.1, -14), (0.05, -0.15, 0.4, 0.08, 6))):
            ob = c.cilindro((0, 0, 0), h * e, r * e, cores[(gi + k) % 3], r_topo=0.001, segs=5)
            c.mover(ob, desloc=(x + dx * e, 0.0, z + dz * e), rot=(0, 0, inc))
            c.peca(g, ob, 0.009, luz=True)
        c.oscilar(g, "esc", "xyz", 0.05, ciclos=2 + gi % 2, fase=gi * 0.25)
    for k, (x, y, z) in enumerate(((-1.0, 0.9, 0.3), (1.2, 1.3, -0.1), (2.6, 0.7, 0.8))):
        g = c.grupo(f"orbe{k}", pivo=(x, y, z))
        c.peca(g, c.esfera((x, y, z), 0.06, ["cr_c", "cr_m", "cr_r"][k], segs=6, aneis=4), 0, luz=True)
        c.peca(g, c.esfera((x, y, z), 0.085, "branco_luz", segs=8, aneis=4, escala=(1, 1, 0.2)), 0, luz=True)
        c.oscilar_multi(g, [("pos", "y", 0.14, 2, k * 0.3), ("pos", "x", 0.12, 1, k * 0.3), ("esc", "xyz", 0.25, 4, k * 0.2)])
    for k, (x, z) in enumerate(((-0.9, 0.6), (0.7, 0.9), (3.0, 0.2))):
        g = c.grupo(f"brilho_solo{k}", pivo=(x, 0.2, z))
        brilho4(c, g, (x, 0.2, z), 0.05, "branco_luz")
        c.oscilar(g, "esc", "xyz", 0.8, ciclos=3 + k, fase=k * 0.3)


def vida_extra(c):
    # rover que anda de lá para cá
    rx, rz = -0.2, -1.95
    g = c.grupo("rover", pivo=(rx, 0.0, rz))
    c.peca(g, c.caixa((rx, 0.2, rz), (0.42, 0.12, 0.26), "branco", chanfro=0.02), 0.008)
    c.peca(g, c.caixa((rx + 0.06, 0.3, rz), (0.2, 0.1, 0.2), "painel", chanfro=0.02), 0.007)
    c.peca(g, c.tubo([(rx - 0.12, 0.26, rz), (rx - 0.12, 0.44, rz)], 0.01, segs=4, linhas="metal"), 0)
    c.peca(g, c.cilindro((rx - 0.12, 0.44, rz), 0.015, 0.07, "metal", eixo=(0.6, 0.4, 0.7), segs=8), 0.004)
    c.peca(g, c.esfera((rx + 0.22, 0.22, rz + 0.08), 0.025, "amarelo_luz", segs=5, aneis=3), 0, luz=True)
    c.oscilar(g, "pos", "x", 1.1, ciclos=1)
    for k, dx in enumerate((-0.14, 0.14)):
        gw = c.grupo(f"rover_roda{k}", pivo=(rx + dx, 0.08, rz), pai="rover")
        for dz in (-0.16, 0.16):
            c.peca(gw, c.cilindro((rx + dx, 0.08, rz + dz - 0.03), 0.06, 0.08, "pedra", eixo="z", segs=8), 0.006)
            c.peca(gw, c.caixa((rx + dx, 0.08, rz + dz + 0.04), (0.12, 0.02, 0.012), "metal"), 0)
        c.oscilar(gw, "rot", "z", 360, ciclos=1)
    # vórtice giratório
    vx, vy, vz = 4.5, 1.6, -8.4
    g = c.grupo("vortice", pivo=(vx, vy, vz))
    for arm in range(3):
        a0 = arm * 2 * math.pi / 3
        po, pi_ = [], []
        for i in range(8):
            t = i / 7
            a = a0 + t * 3.0
            r = 0.1 + t * 0.9
            po.append((vx + r * math.cos(a), vy + r * math.sin(a)))
            pi_.append((vx + (r - 0.16 * (1 - t * 0.6)) * math.cos(a + 0.25), vy + (r - 0.16 * (1 - t * 0.6)) * math.sin(a + 0.25)))
        c.peca(g, c.extrudar(po + pi_[::-1], 0.02, ["cr_r", "cr_m", "cr_c"][arm], origem=(0, 0, vz)), 0, luz=True)
    c.peca(g, c.cilindro((vx, vy, vz + 0.02), 0.02, 0.2, "preto", eixo="z", segs=10), 0)
    c.girar(g, "z", 2)
    # luz de alerta no foguete
    g = c.grupo("foguete_luz", pivo=(-3.35, 1.6, -1.65))
    c.peca(g, c.esfera((-3.35, 1.64, -1.65), 0.045, "vermelho_luz", segs=6, aneis=4), 0, luz=True)
    c.piscar(g, [(a, a + 8) for a in range(0, LOOP, 30)])
    # estrelinhas que piscam à frente
    for k, (x, y) in enumerate(((-3.6, 3.2), (2.3, 3.4), (4.2, 2.0))):
        g = c.grupo(f"ceu_estrela_x{k}", pivo=(x, y, -8.0))
        brilho4(c, g, (x, y, -8.0), 0.16, ["branco_luz", "cr_c", "cr_m"][k])
        c.oscilar(g, "esc", "xyz", 0.6, ciclos=3 + k, fase=k * 0.2)


def construir(c: Cena):
    ceu_espacial(c)
    estrelas_ceu(c, [(-2.6, 3.0), (-0.6, 3.6), (1.2, 3.2), (-5.4, 2.4), (5.0, 3.4), (0.2, 2.9), (2.9, 3.7), (-3.2, 3.9)],
                 ["branco_luz", "amarelo_luz", "cr_c"], periodo=None)
    galaxia(c)
    planetas(c)
    corpos_espaciais(c)
    f = solo(c)
    cristais(c, f)
    vida_extra(c)
    c.ancora("parede", (-2.0, 2.6, -3.0), 0.55)
    c.ancora("teto", (0.0, 2.9, -2.2), 3.4)
    c.ancora("chao_e", (-1.5, 0.0, -0.5), 0.85)
    c.ancora("chao_d", (3.0, 0.0, 0.6), 0.85)
    c.ancora("porta", (-3.35, 0.45, -1.4), 0.4)


def main():
    a = args_padrao("lazer_unicornio_cosmico")
    c = Cena("lazer_unicornio_cosmico", PALETA)
    construir(c)
    exportar_leve(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
