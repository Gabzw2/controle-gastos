#!/usr/bin/env python3
"""Lazer do Slime Azul: lago de cristal com cachoeira.

Cachoeira com faixas de água descendo sem parar, espuma e névoa, arco-íris no dia, lago com sombras de peixes
nadando em círculo, peixes que saltam (evento) e gotas que espirram com ondas (evento), bolhas de sabão subindo,
lótus que abrem e fecham, libélula em oito, brilhos na água, cristais que pulsam à noite, ondinhas na praia,
nuvens/sol/lua/estrelas e aurora.

  /tmp/bvenv/bin/python tools/cenarios/lazer_slime_azul.py -o /tmp/cenarios/lazer_slime_azul.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _slime_comum import estrela4, instalar_casco_leve, instalar_compactador  # noqa: E402

PALETA = {
    "agua": tons("3FA9D8", 0.18, 0.34, 0.25),
    "agua2": tons("7ED8F0", 0.14, 0.28, 0.30),
    "queda": tons("BDEBFF", 0.12, 0.26, 0.30),
    "espuma": tons("F4FBFF", 0.10, 0.20, 0.0),
    "rocha": tons("7C7FA3", 0.18, 0.34, 0.20),
    "rocha2": tons("A5A9C8", 0.16, 0.30, 0.22),
    "rocha3": tons("56597A", 0.18, 0.34, 0.15),
    "areia": tons("EAD7A4", 0.12, 0.24, 0.10),
    "grama": tons("4FA860", 0.18, 0.34, 0.22),
    "folha": tons("2F8A5A", 0.18, 0.34, 0.20),
    "crist_c": tons("5FE0F0", 0.16, 0.30, 0.45),
    "crist_r": tons("F28FD0", 0.16, 0.30, 0.40),
    "crist_p": tons("9C8CF0", 0.16, 0.30, 0.40),
    "lotus": tons("FF9EC4", 0.16, 0.30, 0.30),
    "peixe": tons("FFB347", 0.18, 0.34, 0.30),
    "sombra": tons("2C86B8", 0.0, 0.0, 0.0),
    "concha": tons("FFC4A8", 0.14, 0.28, 0.25),
    "luz_c": plano("8CF6FF"),
    "luz_r": plano("FFB0E8"),
    "arco1": plano("FF8A8A"),
    "arco2": plano("FFE27A"),
    "madeira": tons("B9814F", 0.20, 0.36, 0.18),
    "ceu_dia": plano("A6E3FF"),
    "ceu_dia2": plano("D9F4FF"),
    "ceu_tarde": plano("F6A5A0"),
    "ceu_tarde2": plano("FFD6A0"),
    "ceu_noite": plano("141E4A"),
    "ceu_noite2": plano("27407A"),
    "sol": plano("FFF2A0"),
    "lua": plano("F4F6FF"),
    "nuvem": plano("FFFFFF"),
}

XF, ZF = 0.35, -2.55  # cachoeira


def cristal(c, g, x, z, h, r, lin, incl=(0, 0), y0=0.0, luz=False, cont=0.008):
    tx, tz = incl
    P = [(x, y0, z), (x + tx * 0.7 * h, y0 + 0.7 * h, z + tz * 0.7 * h), (x + tx * h, y0 + h, z + tz * h)]
    c.peca(g, c.tubo(P, [r, r, 0.004], segs=6, linhas=lin), cont, luz=luz)


def construir(c: Cena):
    # ------------------------------------------------ céu por período
    for per, a, b in (("dia", "ceu_dia", "ceu_dia2"), ("tarde", "ceu_tarde", "ceu_tarde2"),
                      ("noite", "ceu_noite", "ceu_noite2")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 4.5, -9.5), (60, 16, 0.2), a), 0, luz=True)
        c.peca(g, c.caixa((0, 1.0, -9.4), (60, 3.0, 0.2), b), 0, luz=True)
    g = c.grupo("sol_dia", pivo=(2.4, 3.7, -9.2), pai="ceu_dia")
    c.peca(g, c.cilindro((2.4, 3.7, -9.2), 0.1, 0.85, "sol", eixo="z", segs=20), 0, luz=True)
    for k in range(8):
        a = k * math.pi / 4
        c.peca(g, c.extrudar([(-0.09, 1.0), (0.09, 1.0), (0, 1.45)], 0.05, "sol", origem=(2.4, 3.7, -9.1),
                             rot=(0, 0, -math.degrees(a))), 0, luz=True)
    c.girar(g, "z", 1)
    g = c.grupo("sol_tarde", pivo=(-1.2, 1.4, -9.2), pai="ceu_tarde")
    c.peca(g, c.cilindro((-1.2, 1.4, -9.2), 0.1, 1.25, "sol", eixo="z", segs=20), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.08, ciclos=1)
    g = c.grupo("lua", pivo=(-2.6, 3.8, -9.2), pai="ceu_noite")
    c.peca(g, c.cilindro((-2.6, 3.8, -9.2), 0.1, 0.95, "lua", eixo="z", segs=20), 0, luz=True)
    c.peca(g, c.cilindro((-2.3, 3.95, -9.08), 0.02, 0.8, "ceu_noite2", eixo="z", segs=20), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.06, ciclos=1)
    for k, (x, y) in enumerate([(-4.0, 4.2), (-0.8, 4.8), (1.2, 3.4), (3.4, 4.9), (4.4, 2.9), (-1.6, 2.6)]):
        g = c.grupo(f"estrela{k}", pivo=(x, y, -9.2), pai="ceu_noite")
        estrela4(c, g, x, y, -9.2, 0.22, "lua")
        c.oscilar(g, "esc", "xyz", 0.5, ciclos=[1, 2, 3, 2, 1, 3][k], fase=k * 0.15)
    # aurora (noite): faixas ondulando
    g = c.grupo("aurora", pivo=(0, 3.2, -9.1), pai="ceu_noite")
    for k, (lin, y, w) in enumerate((("luz_c", 3.4, 0.5), ("luz_r", 3.0, 0.28))):
        pts = [(x, y + 0.45 * math.sin(x * 0.5 + k), -9.1) for x in range(-12, 13, 2)]
        c.peca(g, c.tinta(pts, w, linha=lin, afasta=0.0), 0, luz=True)
    c.oscilar_multi(g, [("pos", "x", 0.8, 1, 0.0), ("pos", "y", 0.12, 2, 0.0)])
    for k, (x, y, e) in enumerate([(-3.8, 4.0, 1.0), (0.6, 4.7, 0.8), (3.6, 3.3, 1.1)]):
        g = c.grupo(f"nuvem{k}", pivo=(x, y, -9.0), pai="ceu_dia")
        bolas = [c.esfera((x + dx * e, y + dy * e, -9.0), r * e, "nuvem", segs=9, aneis=5, escala=(1, 1, 0.2))
                 for dx, dy, r in ((0, 0, 0.55), (0.55, -0.05, 0.42), (-0.5, -0.1, 0.4))]
        c.peca(g, c.juntar_obs(bolas), 0, luz=True)
        c.oscilar(g, "pos", "x", 0.9, ciclos=1, fase=k * 0.3)

    # ------------------------------------------------ água, praia, ilhas distantes
    c.grupo("terra")
    c.peca("terra", c.caixa((0, -0.3, -4.9), (60, 0.6, 8.8), "agua"), 0, plano=True)       # lago (y topo = 0)
    c.peca("terra", c.caixa((0, -0.28, 1.0), (11.0, 0.6, 2.6), "areia", chanfro=0.02), 0.0, plano=True)     # praia z -0.3..2.3
    c.peca("terra", c.cilindro((0, -0.02, -0.3), 0.04, 0.001, "areia", segs=3), 0)
    for k, (x, z, rx, rz) in enumerate(((-2.6, -1.7, 1.2, 0.5), (2.4, -1.6, 1.3, 0.45), (0.0, -1.3, 1.5, 0.35))):
        p = c.cilindro((x, 0.0, z), 0.01, 1.0, "agua2", segs=18)
        c.mover(p, escala=(rx, 1, rz), pivo=(x, 0, z))
        c.peca("terra", p, 0)
    for k in range(6):  # pedrinhas lisas na praia
        px, pz = -4.2 + (k * 1.37) % 8.4, -0.1 + (k * 0.43) % 0.6
        if abs(px) < 0.9 and pz < 1.0:
            continue
        c.peca("terra", c.esfera((px, 0.03, pz), 0.05 + 0.02 * (k % 3), "rocha2", segs=6, aneis=4, escala=(1.3, 0.6, 1)), 0.004)
    for k in range(9):  # ilhas e morros distantes
        x = -12 + k * 3.0
        z = -5.5 - (k % 3)
        h = 1.2 + 0.7 * ((k * 5) % 4) / 3
        c.peca("terra", c.esfera((x, 0, z), h, "grama" if k % 2 else "folha", segs=8, aneis=5, escala=(1.6, 0.8, 1.0)), 0)
        c.peca("terra", c.esfera((x + 0.2, h * 0.7, z + 0.1), h * 0.5, "rocha2", segs=6, aneis=4, escala=(1.0, 0.5, 0.8)), 0)

    # ------------------------------------------------ penhasco + cachoeira
    c.grupo("penhasco")
    topo = [(-6, 0), (6, 0), (6, 1.5), (4.6, 1.9), (3.4, 1.4), (2.2, 1.7), (1.3, 2.4), (-0.7, 2.4), (-1.6, 1.6),
            (-2.6, 1.9), (-3.8, 1.4), (-5.0, 1.7), (-6, 1.4)]
    c.peca("penhasco", c.extrudar(topo, 0.5, "rocha", origem=(0, 0, -3.1)), 0.012)
    for (x, y, w, h, lin) in ((-2.5, 0.55, 1.6, 1.1, "rocha2"), (-4.1, 0.45, 1.4, 0.9, "rocha3"), (3.5, 0.55, 1.7, 1.1, "rocha2"),
                              (4.9, 0.5, 1.3, 1.0, "rocha3"), (-0.78, 1.0, 0.7, 2.0, "rocha3"), (1.48, 0.95, 0.7, 1.9, "rocha3")):
        c.peca("penhasco", c.caixa((x, y, -2.75), (w, h, 0.5), lin, chanfro=0.07), 0.010, plano=True)
    for k, (x, y) in enumerate(((-2.6, 0.9), (-4.3, 0.7), (3.2, 0.9), (4.6, 0.7), (-0.8, 1.7))):  # rachaduras / musgo
        c.peca("penhasco", c.tinta([(x - 0.3, y, -2.49), (x - 0.1, y - 0.2, -2.49), (x + 0.1, y - 0.1, -2.49), (x + 0.3, y - 0.35, -2.49)],
                                   0.025, linha="rocha3", afasta=0.0), 0)
    # leito da cachoeira (fundo), borda e piscina
    c.peca("penhasco", c.caixa((XF, 1.1, -2.57), (1.5, 2.2, 0.06), "queda"), 0, plano=True)
    c.peca("penhasco", c.caixa((XF, 2.3, -2.4), (2.1, 0.6, 0.45), "rocha2", chanfro=0.1), 0.010, plano=True)
    for k in range(3):
        c.peca("penhasco", c.esfera((XF - 0.8 + k * 0.8, 2.62, -2.3), 0.22, "grama", segs=7, aneis=4, escala=(1.4, 0.8, 1)), 0.006)
    # faixas descendo (padrão periódico: o rolo desce 0.6 por ciclo, as de cima ficam atrás da borda)
    lanes = ((-0.62, 40, "espuma", 0.0), (-0.38, 60, "agua2", 0.25), (-0.14, 48, "espuma", 0.1), (0.14, 40, "agua2", 0.35),
             (0.38, 60, "espuma", 0.05), (0.62, 48, "agua2", 0.3))
    for k, (dx, passo_q, cor, off) in enumerate(lanes):
        g = c.grupo(f"queda{k}", pivo=(XF + dx, 1.5, -2.52))
        for j in range(5):
            yy = 2.3 - j * 0.6 - off
            c.peca(g, c.caixa((XF + dx, yy, -2.52), (0.07 + 0.03 * ((j + k) % 2), 0.30 + 0.1 * ((j + k) % 3), 0.02), cor), 0, plano=True)
        n = LOOP // passo_q
        ks = []
        for i in range(n):
            ks += [(i * passo_q, 0.0), ((i + 1) * passo_q - 0.01, -0.6)]
        ks[-1] = (LOOP, -0.6)
        c.chaves_multi(g, {("pos", "y"): sorted(set(ks))}, interp="LINEAR")
    # espuma na base + névoa
    g = c.grupo("espuma", pivo=(XF, 0.1, -2.35))
    for k, (dx, r) in enumerate(((-0.6, 0.22), (-0.25, 0.3), (0.2, 0.34), (0.6, 0.26), (0.95, 0.2))):
        c.peca(g, c.esfera((XF + dx, 0.12, -2.35), r, "espuma", segs=8, aneis=5, escala=(1.1, 0.7, 0.8)), 0.008)
    c.oscilar_multi(g, [("esc", "xyz", 0.06, 3, 0.0), ("pos", "y", 0.02, 6, 0.0)])
    for k, (dx, t0) in enumerate(((-0.3, 0), (0.4, 120))):
        g = c.grupo(f"nevoa{k}", pivo=(XF + dx, 0.3, -2.2))
        c.peca(g, c.esfera((XF + dx, 0.3, -2.2), 0.28, "espuma", segs=8, aneis=5, escala=(1.4, 0.8, 0.5)), 0, luz=False)
        ks = [(q, (((q + t0) % LOOP) / LOOP)) for q in range(0, LOOP + 1, 12)]
        c.chaves_multi(g, {("pos", "y"): [(q, 0.9 * f) for q, f in ks], ("pos", "x"): [(q, 0.15 * math.sin(f * 9)) for q, f in ks],
                           ("esc", "xyz"): [(q, max(0.02, math.sin(math.pi * f))) for q, f in ks]}, interp="LINEAR")
    # arco-íris (dia)
    g = c.grupo("arco", pivo=(-1.6, -0.2, -4.4), pai="ceu_dia")
    for k, (r, lin) in enumerate(((3.0, "arco1"), (2.85, "arco2"), (2.7, "luz_c"))):
        c.peca(g, c.toro((-1.6, -0.2, -4.4), r, 0.07, lin, segs=26, segs_tubo=4, rot=(90, 0, 0)), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.02, ciclos=1)

    # ------------------------------------------------ peixes (sombras nadando) e saltadores (eventos)
    peixe_pts = [(0.16, 0), (0.08, 0.05), (-0.06, 0.045), (-0.14, 0.01), (-0.2, 0.07), (-0.2, -0.07), (-0.14, -0.01),
                 (-0.06, -0.045), (0.08, -0.05)]
    for k, (cx, cz, R, voltas, esc_) in enumerate(((-2.6, -1.7, 0.7, 1, 1.0), (2.4, -1.6, 0.8, -1, 1.1), (0.0, -1.35, 0.6, 2, 0.8))):
        g = c.grupo(f"cardume{k}", pivo=(cx, 0.015, cz))
        for j in range(2 if k < 2 else 1):
            a = math.pi * j
            fx, fz = cx + R * math.cos(a), cz + R * math.sin(a) * 0.0 + 0.0
            fz = cz - R * math.sin(a)
            pts = [(x * esc_, y * esc_) for x, y in peixe_pts]
            c.peca(g, c.extrudar(pts, 0.01, "sombra", plano="xz", origem=(fx, 0.015, fz),
                                 rot=(0, (90 if voltas > 0 else -90) + 180 * j, 0)), 0)
        c.girar(g, "y", voltas)
    for k, (px, pz, t0, lin) in enumerate(((-1.9, -1.95, 30, "peixe"), (1.6, -1.95, 150, "crist_r"))):
        g = c.grupo(f"salto{k}", pivo=(px, 0.0, pz))
        pts = [(x * 1.2, y * 1.2) for x, y in peixe_pts]
        c.peca(g, c.extrudar(pts, 0.05, lin, plano="xy", origem=(px, 0.0, pz)), 0.006)
        c.peca(g, c.esfera((px + 0.12, 0.012, pz + 0.03), 0.015, "preto", segs=4, aneis=3), 0)
        ks_y, ks_r, ks_x = [(0, -0.3)], [(0, 0)], [(0, 0.0)]
        ks_y.append((t0, -0.3)); ks_r.append((t0, 55)); ks_x.append((t0, 0.0))
        for i in range(1, 9):
            u = i / 8
            ks_y.append((t0 + 24 * u, -0.3 + 0.9 * 4 * u * (1 - u))); ks_x.append((t0 + 24 * u, 0.5 * u))
            ks_r.append((t0 + 24 * u, lerp(55, -55, u)))
        ks_y.append((t0 + 26, -0.3)); ks_r.append((t0 + 26, -55)); ks_x.append((t0 + 26, 0.5))
        ks_y.append((LOOP, -0.3)); ks_r.append((LOOP, -55)); ks_x.append((LOOP, 0.5))
        c.chaves_multi(g, {("pos", "y"): ks_y, ("rot", "z"): ks_r, ("pos", "x"): ks_x}, interp="LINEAR")
        g2 = c.grupo(f"respingo{k}", pivo=(px + 0.25, 0.02, pz))
        c.peca(g2, c.toro((px + 0.25, 0.02, pz), 0.3, 0.02, "espuma", segs=14, segs_tubo=4), 0)
        q1 = t0 + 12
        for q_ in (q1,):
            c.chaves_multi(g2, {("esc", "x"): [(0, 0.01), (q1, 0.1), (q1 + 24, 1.6), (q1 + 25, 0.01), (LOOP, 0.01)],
                                ("esc", "z"): [(0, 0.01), (q1, 0.1), (q1 + 24, 1.6), (q1 + 25, 0.01), (LOOP, 0.01)]}, interp="LINEAR")
    # gotas que pulam da água (evento)
    for k, (px, pz, t0) in enumerate(((-0.9, -1.0, 90), (1.4, -1.05, 200))):
        g = c.grupo(f"gota{k}", pivo=(px, 0.0, pz))
        c.peca(g, c.esfera((px, 0.0, pz), 0.05, "agua2", segs=7, aneis=5, escala=(0.8, 1.2, 0.8)), 0.004)
        py, es = [(0, 0.0)], [(0, 0.01)]
        py.append((t0, 0.0)); es.append((t0, 0.01))
        for i in range(0, 9):
            u = i / 8
            py.append((t0 + 1 + 20 * u, 0.7 * 4 * u * (1 - u))); es.append((t0 + 1 + 20 * u, 1.0))
        py.append((t0 + 22, 0.0)); es.append((t0 + 22, 0.01))
        if t0 + 22 < LOOP:
            py.append((LOOP, 0.0)); es.append((LOOP, 0.01))
        c.chaves_multi(g, {("pos", "y"): sorted(set(py)), ("esc", "xyz"): sorted(set(es))}, interp="LINEAR")

    # ------------------------------------------------ lótus, brilhos, ondinhas, bolhas de sabão
    for k, (x, z) in enumerate(((-3.3, -1.2), (-1.5, -1.1), (3.0, -1.2), (4.1, -1.5))):
        g = c.grupo(f"lotus{k}", pivo=(x, 0.02, z))
        c.peca(g, c.cilindro((x, 0.01, z), 0.02, 0.22, "folha", segs=10), 0.005)
        for j in range(6):
            a = j * math.pi / 3
            c.peca(g, c.esfera((x + 0.07 * math.cos(a), 0.09, z + 0.07 * math.sin(a)), 0.07, "lotus", segs=5, aneis=4,
                               escala=(0.6, 1.2, 0.6)), 0.003)
        c.peca(g, c.esfera((x, 0.08, z), 0.045, "areia", segs=6, aneis=4), 0)
        c.oscilar_multi(g, [("pos", "y", 0.012, 2, k * 0.2), ("esc", "xyz", 0.05, 1, k * 0.25), ("rot", "z", 3, 1, k * 0.3)])
    for k, (x, z) in enumerate(((-1.6, -1.8), (1.0, -1.5), (3.4, -1.9), (-3.5, -2.0))):
        g = c.grupo(f"brilho{k}", pivo=(x, 0.03, z))
        s = 0.16
        c.peca(g, c.poligonos([[(x - s, 0.03, z), (x, 0.03, z + s * 0.5), (x + s, 0.03, z), (x, 0.03, z - s * 0.5)]], "luz_c"), 0, luz=True)
        c.oscilar(g, "esc", "xyz", 0.7, ciclos=[2, 3, 2, 4][k], fase=k * 0.2)
    g = c.grupo("ondinhas", pivo=(0, 0.02, -0.7))
    for k, x in enumerate((-3.0, -1.2, 0.8, 2.6)):
        e = c.esfera((x, 0.02, -0.7), 0.5, "espuma", segs=10, aneis=4, escala=(1.0, 0.04, 0.2))
        c.peca(g, e, 0)
    c.oscilar_multi(g, [("pos", "z", 0.1, 2, 0.0)])
    for k, (x, z, t0) in enumerate(((-1.45, 0.1, 0), (1.7, -0.15, 100), (-3.2, -0.1, 50))):
        g = c.grupo(f"bolha{k}", pivo=(x, 0.1, z))
        c.peca(g, c.esfera((x, 0.1, z), 0.08, "queda", segs=8, aneis=5), 0.006)
        ks = [(q, (((q + t0 * 2.4) % LOOP) / LOOP)) for q in range(0, LOOP + 1, 12)]
        c.chaves_multi(g, {("pos", "y"): [(q, 1.8 * f) for q, f in ks], ("pos", "x"): [(q, 0.2 * math.sin(f * 14)) for q, f in ks],
                           ("esc", "xyz"): [(q, max(0.01, min(1.0, f * 8) if f < 0.97 else 0.01)) for q, f in ks]}, interp="LINEAR")
    # libélula
    g = c.grupo("libelula", pivo=(-1.9, 1.2, -0.8))
    c.peca(g, c.tubo([(-2.0, 1.2, -0.8), (-1.8, 1.2, -0.8)], [0.012, 0.012], segs=5, linhas="crist_c"), 0.004)
    c.peca(g, c.esfera((-2.0, 1.2, -0.8), 0.025, "crist_c", segs=6, aneis=4), 0.003)
    for dz in (-1, 1):
        c.peca(g, c.extrudar([(0, 0), (0.05, 0.04), (0.12, 0.03), (0.06, -0.01)], 0.004, "espuma", plano="xz",
                             origem=(-1.95, 1.21, -0.8 + dz * 0.015), rot=(0, 0, 0)), 0)
    c.oscilar_multi(g, [("pos", "x", 1.1, 1, 0.0), ("pos", "z", 0.35, 2, 0.0), ("pos", "y", 0.15, 3, 0.0), ("rot", "z", 12, 6, 0.0)])

    # ------------------------------------------------ cristais (pulsam à noite) e pedra-mesa
    cr = [("c1", -2.2, -2.1, 0.9, 0.12, "crist_c", (-0.12, 0.0)), ("c2", -2.55, -2.0, 0.6, 0.09, "crist_p", (-0.3, 0.1)),
          ("c3", -1.85, -2.0, 0.5, 0.08, "crist_c", (0.2, 0.0)), ("c4", 2.9, -1.95, 1.1, 0.13, "crist_r", (0.1, 0.0)),
          ("c5", 3.3, -1.9, 0.7, 0.09, "crist_p", (0.25, 0.05)), ("c6", 2.55, -1.85, 0.5, 0.08, "crist_r", (-0.2, 0.0)),
          ("c7", -3.8, -1.6, 0.8, 0.1, "crist_p", (0.0, 0.0)), ("c8", 4.2, -1.5, 0.7, 0.09, "crist_c", (0.1, 0.0))]
    g = c.grupo("cristais")
    for nome, x, z, h, r, lin, inc in cr:
        c.peca(g, c.esfera((x, 0.03, z), 0.16, "rocha2", segs=6, aneis=4, escala=(1.2, 0.5, 1)), 0.005)
    for per in ("dia", "tarde"):
        gp = c.grupo(f"cristais_{per}", periodo=per)
        for nome, x, z, h, r, lin, inc in cr:
            cristal(c, gp, x, z, h, r, lin, inc)
    for k, (nome, x, z, h, r, lin, inc) in enumerate(cr):
        gg = c.grupo(f"cristal_brilho{k}", pivo=(x, 0.0, z), periodo="noite")
        cristal(c, gg, x, z, h, r, "luz_c" if lin != "crist_r" else "luz_r", inc, luz=True, cont=0.008)
        c.oscilar(gg, "esc", "xyz", 0.10, ciclos=[1, 2, 1, 3, 2, 1, 2, 1][k], fase=k * 0.13)
    c.peca("cristais", c.cilindro((2.1, 0.0, -0.1), 0.3, 0.3, "rocha2", r_topo=0.26, segs=10), 0.010)
    # arco natural de pedra (porta)
    c.peca("penhasco", c.toro((3.8, 0.0, -2.2), 0.6, 0.15, "rocha2", segs=14, segs_tubo=5, rot=(90, 0, 0)), 0.010)
    c.peca("penhasco", c.esfera((3.8, 1.2, -2.15), 0.1, "crist_c", segs=6, aneis=4), 0.004)
    # conchas e estrelas-do-mar na praia
    for k, (x, z, t) in enumerate(((-1.0, 0.25, 0), (1.0, 0.2, 1), (-3.0, 0.2, 0), (3.2, 0.3, 1), (0.5, 0.35, 0))):
        if t == 0:
            c.peca("terra", c.esfera((x, 0.04, z), 0.07, "concha", segs=7, aneis=4, escala=(1, 0.6, 0.8)), 0.004)
            c.peca("terra", c.tinta([(x - 0.04, 0.085, z), (x + 0.04, 0.085, z)], 0.008, normal=(0, 1, 0), linha="rocha3"), 0)
        else:
            pts = []
            for i in range(10):
                r = 0.1 if i % 2 == 0 else 0.04
                a = math.pi / 2 + i * math.pi / 5
                pts.append((r * math.cos(a), r * math.sin(a)))
            c.peca("terra", c.extrudar(pts, 0.015, "lotus", plano="xz", origem=(x, 0.02, z)), 0.004)
    # palmeirinhas/ juncos balançando
    for k, (x, z) in enumerate(((-3.8, -0.15), (4.2, -0.1), (-2.1, -0.2), (1.3, -0.2))):
        g = c.grupo(f"junco{k}", pivo=(x, 0, z))
        for j in range(3):
            dx = (j - 1) * 0.07
            c.peca(g, c.tubo([(x + dx, 0, z), (x + dx * 2.2, 0.45, z), (x + dx * 3.4, 0.8 + 0.1 * (j % 2), z)], [0.016, 0.012, 0.004],
                             segs=4, linhas="folha"), 0.004)
        c.oscilar_multi(g, [("rot", "z", 5.0, 1, k * 0.2), ("rot", "x", 2.0, 2, k * 0.3)])

    # ------------------------------------------------ píer, barquinho, lanterna
    c.grupo("pier")
    for i in range(8):
        c.peca("pier", c.caixa((3.4, 0.17, -0.35 - i * 0.2), (0.62, 0.03, 0.17), "madeira", chanfro=0.008), 0.005)
    for z in (-0.5, -1.3, -1.9):
        for dx in (-0.3, 0.3):
            c.peca("pier", c.cilindro((3.4 + dx, -0.2, z), 0.55, 0.035, "madeira", segs=6), 0.004)
    c.peca("pier", c.cilindro((3.1, 0.0, -1.95), 0.6, 0.02, "madeira", segs=5), 0)
    gl = c.grupo("lanterna", periodo="noite")
    c.peca(gl, c.esfera((3.1, 0.75, -1.95), 0.07, "sol", segs=7, aneis=5), 0, luz=True)
    c.peca("pier", c.tubo([(3.1, 0.38, -1.95), (3.1, 0.65, -1.95)], 0.018, segs=5, linhas="madeira"), 0.004)
    c.peca("pier", c.cilindro((3.1, 0.65, -1.95), 0.06, 0.05, "madeira", r_topo=0.07, segs=6, tampa=True), 0.004)
    c.oscilar(gl, "esc", "xyz", 0.12, ciclos=4)
    g = c.grupo("barco", pivo=(-2.3, 0.0, -1.35))
    c.peca(g, c.esfera((-2.3, 0.04, -1.35), 0.4, "madeira", segs=10, aneis=5, escala=(1, 0.3, 0.42)), 0.008)
    c.peca(g, c.caixa((-2.3, 0.13, -1.35), (0.05, 0.03, 0.35), "rocha3"), 0.003)
    c.peca(g, c.tubo([(-2.2, 0.15, -1.3), (-2.0, 0.3, -1.1), (-1.95, 0.3, -1.08)], 0.012, segs=4, linhas="rocha2"), 0.003)
    c.peca(g, c.esfera((-2.55, 0.12, -1.35), 0.07, "sol", segs=6, aneis=4), 0.0, luz=False)
    c.oscilar_multi(g, [("rot", "z", 4, 1, 0.0), ("rot", "x", 2, 2, 0.2), ("pos", "y", 0.02, 2, 0.1)])
    # ------------------------------------------------ praia: palmeira, castelo de areia, bola, caranguejo, gaivota
    g = c.grupo("palmeira", pivo=(-3.45, 1.4, -0.1))
    c.peca(g, c.tubo([(-3.5, 0, -0.1), (-3.45, 0.7, -0.1), (-3.3, 1.4, -0.1)], [0.1, 0.075, 0.06], segs=7, linhas="madeira"), 0.010)
    for k in range(6):
        a = k * math.pi / 3
        dx, dz = math.cos(a), math.sin(a)
        pts = [(0, 0), (0.45, 0.16), (0.9, 0.0), (0.45, -0.10)]
        c.peca(g, c.extrudar(pts, 0.012, "folha", plano="xz", origem=(-3.3, 1.42, -0.1), rot=(18 * (1 if k % 2 else 0.4), -math.degrees(a), 0)), 0.005)
    c.peca(g, c.esfera((-3.3, 1.35, -0.05), 0.06, "madeira", segs=6, aneis=4), 0.004)
    c.peca(g, c.esfera((-3.22, 1.33, -0.15), 0.06, "madeira", segs=6, aneis=4), 0.004)
    c.oscilar_multi(g, [("rot", "z", 2.5, 1, 0.0), ("rot", "x", 1.5, 2, 0.2)])
    c.grupo("castelo")
    c.peca("castelo", c.caixa((-1.55, 0.09, -0.1), (0.42, 0.18, 0.26), "areia", chanfro=0.02), 0.008)
    for dx in (-0.17, 0.17):
        c.peca("castelo", c.cilindro((-1.55 + dx, 0.0, -0.1), 0.3, 0.075, "areia", segs=8), 0.006)
        c.peca("castelo", c.cilindro((-1.55 + dx, 0.3, -0.1), 0.11, 0.09, "rocha2", r_topo=0.0, segs=8), 0.006)
    c.peca("castelo", c.tubo([(-1.38, 0.41, -0.1), (-1.38, 0.56, -0.1)], 0.005, segs=4, linhas="rocha3"), 0.0)
    gb = c.grupo("bandeirinha", pivo=(-1.38, 0.55, -0.1))
    c.peca(gb, c.extrudar([(0, 0), (0.12, 0.03), (0.0, 0.07)], 0.004, "arco1", origem=(-1.38, 0.5, -0.1)), 0)
    c.oscilar(gb, "rot", "y", 22, ciclos=3)
    g = c.grupo("bola", pivo=(1.5, 0.0, 0.12))
    c.peca(g, c.esfera((1.5, 0.13, 0.12), 0.13, "arco1", segs=10, aneis=7), 0.008)
    c.peca(g, c.toro((1.5, 0.13, 0.12), 0.131, 0.012, "espuma", segs=12, segs_tubo=3, rot=(90, 0, 0)), 0)
    c.peca(g, c.toro((1.5, 0.13, 0.12), 0.131, 0.012, "arco2", segs=12, segs_tubo=3, rot=(0, 0, 90)), 0)
    ks = [(0, 0.0), (70, 0.0)]
    for i in range(1, 11):
        u = i / 10
        ks.append((70 + 36 * u, 0.55 * 4 * u * (1 - u)))
    ks += [(110, 0.0), (118, 0.12), (126, 0.0), (132, 0.05), (138, 0.0), (LOOP, 0.0)]
    c.chaves_multi(g, {("pos", "y"): ks, ("rot", "z"): [(0, 0), (70, 0), (126, 360), (LOOP, 360)],
                       ("pos", "x"): [(0, 0), (70, 0), (126, 0.45), (LOOP, 0.45)]}, interp="LINEAR")
    g = c.grupo("caranguejo", pivo=(1.5, 0.0, 0.3))
    c.peca(g, c.esfera((1.5, 0.07, 0.3), 0.09, "peixe", segs=8, aneis=5, escala=(1.3, 0.7, 1)), 0.006)
    for dx in (-0.1, 0.1):
        c.peca(g, c.esfera((1.5 + dx * 1.4, 0.13, 0.35), 0.04, "peixe", segs=6, aneis=4), 0.004)
        c.peca(g, c.esfera((1.5 + dx * 0.4, 0.15, 0.37), 0.02, "espuma", segs=5, aneis=3), 0)
        c.peca(g, c.esfera((1.5 + dx * 0.4, 0.15, 0.39), 0.01, "preto", segs=4, aneis=3), 0)
    for dx in (-1, 1):
        for j in range(3):
            c.peca(g, c.tubo([(1.5 + dx * 0.1, 0.05, 0.3 + (j - 1) * 0.04), (1.5 + dx * 0.2, 0.08, 0.3 + (j - 1) * 0.05),
                              (1.5 + dx * 0.24, 0.0, 0.3 + (j - 1) * 0.05)], 0.008, segs=4, linhas="peixe"), 0)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (90, 0), (100, -0.25), (110, -0.25), (120, -0.5), (150, -0.5), (162, 0.2), (174, 0.2), (190, 0.0), (LOOP, 0.0)],
                       ("pos", "y"): [(0, 0), (100, 0), (104, 0.02), (108, 0), (120, 0), (156, 0.0), (160, 0.03), (164, 0), (LOOP, 0)],
                       ("rot", "y"): [(0, 0), (150, 0), (170, 20), (190, 0), (LOOP, 0)]}, interp="LINEAR")
    g = c.grupo("gaivota", pivo=(0, 3.6, -9.0), pai="ceu_dia")
    c.peca(g, c.extrudar([(-0.45, 0.0), (-0.2, 0.18), (0, 0.0), (0.2, 0.18), (0.45, 0.0), (0.2, 0.1), (0, -0.08), (-0.2, 0.1)], 0.02,
                         "espuma", origem=(0, 3.6, -9.0)), 0.0)
    tx, ty = [], []
    for q in range(0, LOOP + 1, 6):
        tx.append((q, -9 + 18 * q / LOOP))
        ty.append((q, 0.12 * math.sin(2 * math.pi * 6 * q / LOOP) + 0.5 * math.sin(2 * math.pi * q / LOOP)))
    c.chaves_multi(g, {("pos", "x"): tx, ("pos", "y"): ty, ("esc", "y"): [(q, 0.7 + 0.4 * math.sin(2 * math.pi * 10 * q / LOOP)) for q in range(0, LOOP + 1, 6)]}, interp="LINEAR")
    for k in range(5):
        x, y, z = -3.5 + k * 1.9, 0.5 + 0.3 * (k % 3), -0.2 - 0.5 * (k % 2)
        gv = c.grupo(f"vaga{k}", pivo=(x, y, z), periodo="noite")
        c.peca(gv, c.esfera((x, y, z), 0.035, "luz_c", segs=5, aneis=4), 0, luz=True)
        c.oscilar_multi(gv, [("pos", "x", 0.4, 1, k * 0.2), ("pos", "y", 0.15, 2, k * 0.3), ("pos", "z", 0.25, 1, k * 0.5), ("esc", "xyz", 0.4, 3, k * 0.2)])
    # ------------------------------------------------ âncoras
    c.ancora("parede", (-2.5, 1.3, -2.47), 0.55)
    c.ancora("teto", (0.0, 2.72, -1.9), 3.4)
    c.ancora("chao_e", (-2.35, 0.0, 0.5), 0.85)
    c.ancora("chao_d", (2.7, 0.0, 0.55), 0.85)
    c.ancora("mesa", (2.1, 0.31, -0.1), 0.45)
    c.ancora("porta", (3.8, 0.85, -2.0), 0.45)


def main():
    a = args_padrao("lazer_slime_azul")
    instalar_compactador(3)
    instalar_casco_leve()
    c = Cena("lazer_slime_azul", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
