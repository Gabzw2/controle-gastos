#!/usr/bin/env python3
"""Lazer do Cão Fiscal (policial): posto de fiscalização. Balcão com carimbo batendo, pilhas de papéis, lupa, máquina de
somar com fita, rádio com LEDs, arquivos de aço com gaveta que abre, cofre com disco girando, placa FISCAL, relógio,
mural de avisos, monitores de câmera com varredura, giroflex girando, viatura passando na janela (evento) e folha
que voa (evento).

  /tmp/bvenv/bin/python tools/cenarios/lazer_cachorro_policial.py -o /tmp/cenarios/lazer_cachorro_policial.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _cachorro_comum import anim_f, janela_t, osso, piscante, retangulo, smooth, texto  # noqa: E402

PALETA = {
    "ceu_d": plano("8CD3F5"), "ceu_t": plano("F59A5B"), "ceu_n": plano("1E2A5A"),
    "sol": plano("FFE07A"), "lua": plano("FFF6CF"), "nuvem": plano("FFFFFF"), "nuvem_t": plano("FFD9B8"),
    "predio_d": plano("7B88A6"), "predio_t": plano("8A5E7A"), "predio_n": plano("2A3358"),
    "luz": plano("FFD25A"),
    "parede": tons("E8DDC4", 0.10, 0.20, 0.08), "lambri": tons("2F4A7E", 0.18, 0.34, 0.20),
    "piso": tons("8C98A8", 0.14, 0.28, 0.12), "tapete": tons("2B3F72", 0.18, 0.34, 0.15),
    "madeira": tons("A06A42", 0.20, 0.36, 0.18), "metal": tons("9AA6B4", 0.20, 0.38, 0.35),
    "aco": tons("6E8C94", 0.20, 0.38, 0.25), "vermelho": tons("D9443A", 0.18, 0.34, 0.22),
    "azul": tons("3F6CC8", 0.18, 0.34, 0.22), "ouro": tons("F2BE3A", 0.18, 0.34, 0.35),
    "branco": tons("F7F4EC", 0.10, 0.22, 0.0), "grafite": tons("3E4452", 0.20, 0.35, 0.18),
    "vidro": tons("A9DDF0", 0.12, 0.24, 0.3), "verde": tons("4FA35A", 0.20, 0.38, 0.22),
    "laranja": tons("F2802F", 0.18, 0.34, 0.22),
    "verde_luz": plano("4BE38A"), "vermelho_luz": plano("FF4A4A"), "azul_luz": plano("5CC8FF"), "tela": plano("16324A"),
}

ZP = -1.60


def estrela(cx, cy, z, r, n=5, f=0.45):
    return [(cx + (r if i % 2 == 0 else r * f) * math.sin(i * math.pi / n), cy + (r if i % 2 == 0 else r * f) * math.cos(i * math.pi / n), z)
            for i in reversed(range(2 * n))]


def construir(c: Cena):
    # ============================================================ sala
    g = c.grupo("sala")
    c.peca(g, c.caixa((0, -0.05, 0.3), (9.6, 0.1, 3.8), "piso"), 0, plano=True)
    for i in range(-9, 10):
        c.peca(g, c.tinta([(i * 0.5, 0.0, ZP), (i * 0.5, 0.0, 2.1)], 0.008, normal=(0, 1, 0), linha="grafite"), 0)
    for z in (-1.1, -0.6, -0.1, 0.4, 0.9, 1.4, 1.9):
        c.peca(g, c.tinta([(-4.6, 0.0, z), (4.6, 0.0, z)], 0.008, normal=(0, 1, 0), linha="grafite"), 0)
    c.peca(g, c.caixa((0, 1.95, ZP - 0.05), (9.4, 3.9, 0.1), "parede"), 0, plano=True)
    c.peca(g, c.caixa((0, 0.40, ZP + 0.01), (9.4, 0.80, 0.06), "lambri"), 0, plano=True)
    c.peca(g, c.caixa((0, 0.82, ZP + 0.04), (9.4, 0.05, 0.08), "ouro"), 0.006)
    c.peca(g, c.caixa((0, 0.05, ZP + 0.05), (9.4, 0.10, 0.06), "grafite"), 0.006)
    for i in range(-8, 9):
        c.peca(g, c.tinta([(i * 0.55, 0.12, ZP + 0.045), (i * 0.55, 0.78, ZP + 0.045)], 0.010), 0)
    c.peca(g, c.caixa((0, 0.01, 0.1), (2.6, 0.02, 1.7), "tapete"), 0.006, plano=True)
    c.peca(g, c.tinta([(-1.2, 0.025, -0.7), (1.2, 0.025, -0.7), (1.2, 0.025, 0.9), (-1.2, 0.025, 0.9)], 0.04, normal=(0, 1, 0),
                      linha="ouro", fechado=True), 0)

    # ============================================================ janela com a cidade (3 períodos) e viatura
    jx, jy, jw, jh = -1.95, 1.62, 1.5, 1.05
    zj = ZP + 0.02
    for per, ceu, pre in (("dia", "ceu_d", "predio_d"), ("tarde", "ceu_t", "predio_t"), ("noite", "ceu_n", "predio_n")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((jx, jy, zj), (jw, jh, 0.02), ceu), 0, luz=True)
        xs = [-0.68, -0.48, -0.28, -0.06, 0.16, 0.36, 0.56, 0.70]
        hs = [0.40, 0.58, 0.32, 0.66, 0.44, 0.52, 0.34, 0.46]
        for x, h in zip(xs, hs):
            c.peca(g, c.caixa((jx + x, jy - jh / 2 + 0.12 + h / 2, zj + 0.015), (0.18, h, 0.01), pre), 0, luz=True)
        c.peca(g, c.caixa((jx, jy - jh / 2 + 0.06, zj + 0.018), (jw, 0.12, 0.01), "grafite"), 0, luz=True)  # rua
        c.peca(g, c.tinta([(jx - 0.7, jy - jh / 2 + 0.06, zj + 0.025), (jx + 0.7, jy - jh / 2 + 0.06, zj + 0.025)], 0.01,
                          linha="ouro"), 0, luz=True)
    c.peca("ceu_dia", c.cilindro((jx + 0.52, jy + 0.30, zj + 0.012), 0.005, 0.12, "sol", eixo="z", segs=16), 0, luz=True)
    c.peca("ceu_tarde", c.cilindro((jx + 0.15, jy - 0.12, zj + 0.012), 0.005, 0.22, "sol", eixo="z", segs=18), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((jx - 0.45, jy + 0.30, zj + 0.012), 0.005, 0.11, "lua", eixo="z", segs=16), 0, luz=True)
    for k, (x, y) in enumerate(((-0.2, 0.40), (0.1, 0.30), (0.35, 0.42), (0.62, 0.34))):
        piscante(c, "ceu_noite", (jx + x, jy + y, zj + 0.02), 0.025, "lua", ciclos=[1, 2, 3, 2][k], fase=k * 0.2, nome=f"estrela{k}",
                 amp=0.5) if k < 3 else None
    for k, (y, per, lin) in enumerate(((0.28, "ceu_dia", "nuvem"), (0.20, "ceu_tarde", "nuvem_t"))):
        g = c.grupo(f"nuvem_j{k}", pivo=(jx, jy + y, zj + 0.03), pai=per)
        bolas = [c.esfera((jx + dx, jy + y + dy, zj + 0.03), r, lin, segs=8, aneis=4, escala=(1, 0.8, 0.15))
                 for dx, dy, r in ((0, 0, 0.09), (0.10, -0.01, 0.07), (-0.09, -0.01, 0.065), (0.03, 0.05, 0.07))]
        c.peca(g, c.juntar_obs(bolas), 0, luz=True)
        lim = jw / 2 - 0.1
        anim_f(c, g, lambda q, k=k: {"px": lerp(-lim, lim, ((q / LOOP) + k * 0.4) % 1.0),
                                     "s": max(0.001, min(1.0, 5 * min(((q / LOOP) + k * 0.4) % 1.0, 1 - ((q / LOOP) + k * 0.4) % 1.0)))},
               passo=4)
    # luzes dos prédios à noite
    gl = c.grupo("predios_luz", periodo="noite")
    xs = [-0.68, -0.48, -0.28, -0.06, 0.16, 0.36, 0.56, 0.70]
    hs = [0.40, 0.58, 0.32, 0.66, 0.44, 0.52, 0.34, 0.46]
    for k, (x, h) in enumerate(zip(xs, hs)):
        for j in range(int(h / 0.14)):
            if (k + j) % 2 == 0:
                c.peca(gl, retangulo(c, jx + x, jy - jh / 2 + 0.2 + j * 0.13, zj + 0.025, 0.05, 0.06, "luz"), 0, luz=True)
    # viatura que passa pela rua da janela (evento)
    carx, cary = jx, jy - jh / 2 + 0.115
    g = c.grupo("viatura", pivo=(carx, cary, zj + 0.04))
    c.peca(g, c.caixa((carx, cary + 0.03, zj + 0.04), (0.26, 0.07, 0.04), "branco", chanfro=0.01), 0.004)
    c.peca(g, c.caixa((carx, cary + 0.085, zj + 0.04), (0.14, 0.05, 0.04), "branco", chanfro=0.01), 0.004)
    c.peca(g, c.caixa((carx, cary + 0.085, zj + 0.062), (0.11, 0.035, 0.004), "azul"), 0)
    c.peca(g, c.caixa((carx, cary + 0.045, zj + 0.062), (0.26, 0.02, 0.004), "azul"), 0)
    for dx in (-0.08, 0.08):
        c.peca(g, c.cilindro((carx + dx, cary, zj + 0.062), 0.008, 0.028, "grafite", eixo="z", segs=8), 0.003)
    gv = c.grupo("viatura_luz_v", pivo=(carx - 0.03, cary + 0.125, zj + 0.04), pai="viatura")
    c.peca(gv, c.caixa((carx - 0.03, cary + 0.125, zj + 0.04), (0.04, 0.025, 0.03), "vermelho_luz"), 0, luz=True)
    c.piscar(gv, [(a, a + 6) for a in range(0, LOOP, 12)])
    ga = c.grupo("viatura_luz_a", pivo=(carx + 0.03, cary + 0.125, zj + 0.04), pai="viatura")
    c.peca(ga, c.caixa((carx + 0.03, cary + 0.125, zj + 0.04), (0.04, 0.025, 0.03), "azul_luz"), 0, luz=True)
    c.piscar(ga, [(a + 6, a + 12) for a in range(0, LOOP, 12)])

    def f_viatura(q):
        t = janela_t(q, 70, 135)
        x = lerp(-0.62, 0.62, t)
        s = 1.0 if 70 < q < 135 else 0.001
        return {"px": x, "s": s}
    anim_f(c, "viatura", f_viatura, passo=1)
    # moldura, peitoril, persiana
    mold = []
    t = 0.07
    for (cx, cy, w, h) in ((jx, jy + jh / 2 + t / 2, jw + 2 * t, t), (jx, jy - jh / 2 - t / 2, jw + 2 * t, t),
                           (jx - jw / 2 - t / 2, jy, t, jh), (jx + jw / 2 + t / 2, jy, t, jh), (jx, jy, 0.035, jh), (jx, jy, jw, 0.035)):
        mold.append(c.caixa((cx, cy, ZP + 0.05), (w, h, 0.07), "branco"))
    c.peca("sala", c.juntar_obs(mold), 0.010, plano=True)
    c.peca("sala", c.caixa((jx, jy - jh / 2 - 0.10, ZP + 0.13), (jw + 0.3, 0.06, 0.24), "branco"), 0.010)
    for k in range(4):
        c.peca("sala", c.tinta([(jx - jw / 2, jy + jh / 2 - 0.03 - k * 0.04, ZP + 0.095), (jx + jw / 2, jy + jh / 2 - 0.03 - k * 0.04, ZP + 0.095)],
                               0.022, linha="metal"), 0)
    c.peca("sala", c.caixa((jx, jy + jh / 2 + 0.16, ZP + 0.1), (jw + 0.2, 0.05, 0.06), "grafite"), 0.006)

    # ============================================================ placa FISCAL, relógio, giroflex
    sx, sy = 0.35, 2.22
    g = c.grupo("placa")
    c.peca(g, c.caixa((sx, sy, ZP + 0.04), (1.75, 0.5, 0.06), "lambri"), 0.010, plano=True)
    c.peca(g, c.tinta([(sx - 0.82, sy - 0.2, ZP + 0.075), (sx + 0.82, sy - 0.2, ZP + 0.075), (sx + 0.82, sy + 0.2, ZP + 0.075),
                       (sx - 0.82, sy + 0.2, ZP + 0.075)], 0.018, linha="ouro", fechado=True), 0)
    texto(c, g, "FISCAL", (sx + 0.12, sy, ZP + 0.077), 0.26, "branco", traco=0.034)
    c.peca(g, c.cilindro((sx - 0.66, sy, ZP + 0.07), 0.015, 0.17, "ouro", eixo="z", segs=14), 0.006)
    c.peca(g, c.poligonos([estrela(sx - 0.66, sy, ZP + 0.09, 0.13)], "lambri"), 0)
    for dx in (-0.4, 0.55):
        c.peca(g, c.poligonos([estrela(sx + dx, sy + 0.31, ZP + 0.07, 0.04)], "ouro"), 0.004)
    for dx in (-0.7, 0.7):
        c.peca(g, c.tubo([(sx + dx, sy + 0.25, ZP + 0.04), (sx + dx * 1.0, 2.9, ZP + 0.04)], 0.008, segs=4, linhas="grafite"), 0)
    # relógio
    rx, ry, rz = 1.95, 2.18, ZP + 0.06
    c.peca("sala", c.cilindro((rx, ry, rz - 0.04), 0.06, 0.30, "lambri", eixo="z", segs=24), 0.012)
    c.peca("sala", c.cilindro((rx, ry, rz + 0.02), 0.01, 0.26, "branco", eixo="z", segs=24), 0)
    for h in range(12):
        a = math.radians(h * 30)
        r0 = 0.17 if h % 3 == 0 else 0.20
        c.peca("sala", c.tinta([(rx + r0 * math.sin(a), ry + r0 * math.cos(a), rz + 0.03),
                                (rx + 0.235 * math.sin(a), ry + 0.235 * math.cos(a), rz + 0.03)], 0.016 if h % 3 == 0 else 0.010), 0)
    c.peca("sala", c.caixa((rx + 0.04, ry + 0.03, rz + 0.045), (0.03, 0.12, 0.008), "grafite", rot=(0, 0, -35)), 0)
    for nome, comp, larg, voltas, z in (("ponteiro_min", 0.20, 0.02, -4, 0.055), ("ponteiro_seg", 0.21, 0.008, -10, 0.065)):
        g = c.grupo(nome, pivo=(rx, ry, rz + z))
        c.peca(g, c.caixa((rx, ry + comp / 2 - 0.03, rz + z), (larg, comp, 0.008), "vermelho" if "seg" in nome else "grafite"), 0)
        c.girar(g, "z", voltas)
    c.peca("sala", c.cilindro((rx, ry, rz + 0.07), 0.012, 0.022, "ouro", eixo="z", segs=8), 0)
    # giroflex na parede (luz giratória)
    bx, by = 1.38, 2.0
    c.peca("sala", c.cilindro((bx, by, ZP + 0.0), 0.18, 0.0, "grafite", segs=4) if False else
           c.caixa((bx, by - 0.02, ZP + 0.06), (0.22, 0.1, 0.1), "grafite"), 0.007)
    c.peca("sala", c.cilindro((bx, by + 0.03, ZP + 0.12), 0.05, 0.10, "metal", segs=10), 0.006)
    g = c.grupo("giroflex_cupula", pivo=(bx, by + 0.12, ZP + 0.12))
    c.peca(g, c.esfera((bx, by + 0.14, ZP + 0.12), 0.095, "vermelho_luz", segs=10, aneis=5, escala=(1, 0.85, 1)), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.08, ciclos=10)
    g = c.grupo("giroflex_facho", pivo=(bx, by + 0.14, ZP + 0.12))
    c.peca(g, c.poligonos([[(bx - 0.3, by + 0.14, ZP + 0.12), (bx, by + 0.12, ZP + 0.12), (bx, by + 0.16, ZP + 0.12)],
                           [(bx + 0.3, by + 0.14, ZP + 0.12), (bx, by + 0.16, ZP + 0.12), (bx, by + 0.12, ZP + 0.12)]], "luz"),
           0, luz=True)
    c.girar(g, "y", 2)
    # pennant / bandeirola azul com estrela ao lado
    g = c.grupo("flamula", pivo=(2.9, 2.55, ZP + 0.06))
    c.peca(g, c.cilindro((2.55, 2.75, ZP + 0.06), 0.0, 0.0, "grafite") if False else
           c.tubo([(2.75, 2.55, ZP + 0.06), (3.35, 2.55, ZP + 0.06)], 0.012, segs=4, linhas="grafite"), 0)
    c.peca(g, c.poligonos([[(2.8, 2.54, ZP + 0.07), (2.8, 2.20, ZP + 0.07), (3.13, 2.20, ZP + 0.07), (3.13, 2.54, ZP + 0.07)]],
                          "azul"), 0.008)
    c.peca(g, c.poligonos([estrela(2.965, 2.37, ZP + 0.075, 0.09)], "ouro"), 0)
    c.oscilar_multi(g, [("rot", "z", 2.5, 2, 0.0), ("rot", "y", 5, 1, 0.3)])

    # ============================================================ balcão + itens
    cx, cz, ch = 1.5, -0.85, 0.62
    g = c.grupo("balcao")
    c.peca(g, c.caixa((cx, 0.30, cz), (2.3, 0.60, 0.62), "lambri"), 0.012, plano=True)
    c.peca(g, c.caixa((cx, ch - 0.02, cz + 0.02), (2.44, 0.05, 0.74), "madeira"), 0.012, plano=True)
    for i in range(5):
        c.peca(g, c.tinta([(cx - 1.0 + i * 0.5, 0.06, cz + 0.312), (cx - 1.0 + i * 0.5, 0.52, cz + 0.312)], 0.012, linha="ouro"), 0)
    c.peca(g, c.tinta([(cx - 1.12, 0.52, cz + 0.312), (cx + 1.12, 0.52, cz + 0.312)], 0.016, linha="ouro"), 0)
    # pilhas de papel
    for k, (dx, n) in enumerate(((0.98, 6), (0.80, 3))):
        for j in range(n):
            c.peca(g, c.caixa((cx + dx + 0.01 * (j % 2), ch + 0.015 + j * 0.022, cz - 0.15 + k * 0.02), (0.20, 0.018, 0.27), "branco",
                              rot=(0, 5 * (j % 3) - 4, 0)), 0.003)
    # bandeja com carimbos
    c.peca(g, c.caixa((cx + 0.1, ch + 0.012, cz - 0.1), (0.44, 0.025, 0.22), "grafite"), 0.005)
    c.peca(g, c.caixa((cx - 0.02, ch + 0.035, cz - 0.1), (0.14, 0.02, 0.12), "azul"), 0.004)   # almofada de tinta
    c.peca(g, c.cilindro((cx + 0.2, ch + 0.025, cz - 0.1), 0.06, 0.04, "madeira", segs=8), 0.004)
    c.peca(g, c.esfera((cx + 0.2, ch + 0.10, cz - 0.1), 0.03, "madeira", segs=6, aneis=4), 0.004)
    # carimbo que bate (evento repetido)
    gx, gz = cx - 0.78, cz + 0.05
    g2 = c.grupo("carimbo", pivo=(gx, ch + 0.2, gz))
    c.peca(g2, c.cilindro((gx, ch + 0.06, gz), 0.10, 0.05, "madeira", segs=8), 0.006)
    c.peca(g2, c.esfera((gx, ch + 0.20, gz), 0.045, "madeira", segs=8, aneis=5), 0.006)
    c.peca(g2, c.cilindro((gx, ch + 0.03, gz), 0.035, 0.065, "vermelho", segs=8), 0.005)
    ts = (30, 110, 190)

    def f_car(q):
        d = 0.0
        for t0 in ts:
            if t0 <= q < t0 + 6:
                d = -0.045 * janela_t(q, t0, t0 + 6)
            elif t0 + 6 <= q < t0 + 14:
                d = -0.045 * (1 - janela_t(q, t0 + 6, t0 + 14))
            elif t0 - 12 <= q < t0:
                d = 0.07 * smooth(janela_t(q, t0 - 12, t0))
        # levanta antes de bater
        up = 0.0
        for t0 in ts:
            if t0 - 12 <= q < t0:
                up = 0.07 * math.sin(math.pi * janela_t(q, t0 - 12, t0)) * 0 + 0.07 * smooth(janela_t(q, t0 - 12, t0))
            elif t0 <= q < t0 + 14:
                up = 0.07 * (1 - smooth(janela_t(q, t0, t0 + 14)))
        return {"py": up + (-0.04 if any(t0 + 4 <= q < t0 + 8 for t0 in ts) else 0.0)}
    anim_f(c, g2, f_car, passo=1)
    # folha carimbada + marca
    c.peca(g, c.caixa((gx, ch + 0.012, gz + 0.03), (0.30, 0.012, 0.22), "branco", rot=(0, 4, 0)), 0.004)
    for yy in (-0.05, 0.0, 0.05):
        c.peca(g, c.tinta([(gx - 0.12, ch + 0.0185, gz + 0.03 + yy), (gx + 0.04, ch + 0.0185, gz + 0.03 + yy)], 0.008, normal=(0, 1, 0),
                          linha="grafite"), 0)
    gm = c.grupo("marca_carimbo", pivo=(gx, ch + 0.022, gz))
    marca = []
    for i in range(14):
        a0 = 2 * math.pi * i / 14
        marca.append((gx + 0.045 * math.cos(a0), ch + 0.022, gz - 0.045 * math.sin(a0)))
    c.peca(gm, c.tinta(marca, 0.012, normal=(0, 1, 0), linha="vermelho", fechado=True), 0)
    c.peca(gm, c.tinta([(gx - 0.025, ch + 0.022, gz), (gx + 0.025, ch + 0.022, gz)], 0.012, normal=(0, 1, 0), linha="vermelho"), 0)

    def f_marca(q):
        for t0 in ts:
            if t0 + 5 <= q < t0 + 80:
                return {"s": 1.0 if q < t0 + 70 else lerp(1.0, 0.001, janela_t(q, t0 + 70, t0 + 80))}
        return {"s": 0.001}
    anim_f(c, gm, f_marca, passo=2)
    # lupa em suporte (brilho pisca)
    lx, lz = cx - 0.25, cz + 0.12
    c.peca("balcao", c.cilindro((lx, ch, lz), 0.02, 0.07, "grafite", segs=8), 0.004)
    c.peca("balcao", c.tubo([(lx, ch + 0.02, lz), (lx, ch + 0.16, lz), (lx + 0.04, ch + 0.26, lz + 0.02)], 0.012, segs=5,
                            linhas="madeira"), 0.004)
    c.peca("balcao", c.toro((lx + 0.06, ch + 0.34, lz + 0.03), 0.075, 0.012, "ouro", segs=14, segs_tubo=5, rot=(90, 0, 0)), 0.005)
    c.peca("balcao", c.cilindro((lx + 0.06, ch + 0.34, lz + 0.025), 0.01, 0.07, "vidro", eixo="z", segs=14), 0)
    g2 = c.grupo("lupa_brilho", pivo=(lx + 0.03, ch + 0.37, lz + 0.05))
    c.peca(g2, c.poligonos([[(lx + 0.02, ch + 0.37, lz + 0.05), (lx + 0.035, ch + 0.355, lz + 0.05), (lx + 0.05, ch + 0.37, lz + 0.05),
                             (lx + 0.035, ch + 0.385, lz + 0.05)]], "branco"), 0, luz=True)
    c.oscilar(g2, "esc", "xyz", 0.7, ciclos=3)
    # máquina de somar com fita saindo
    mx, mz = cx + 0.78, cz + 0.12
    c.peca("balcao", c.caixa((mx, ch + 0.045, mz), (0.26, 0.07, 0.20), "grafite", chanfro=0.01), 0.006)
    c.peca("balcao", c.caixa((mx, ch + 0.09, mz - 0.07), (0.24, 0.05, 0.06), "tela"), 0, luz=True) if False else None
    c.peca("balcao", c.caixa((mx, ch + 0.098, mz - 0.06), (0.20, 0.028, 0.012), "verde_luz"), 0, luz=True)
    for r in range(3):
        for k in range(4):
            c.peca("balcao", c.caixa((mx - 0.08 + k * 0.053, ch + 0.083, mz + 0.0 + r * 0.04), (0.035, 0.012, 0.028), "metal"), 0)
    c.peca("balcao", c.cilindro((mx - 0.08, ch + 0.07, mz - 0.1), 0.05, 0.035, "branco", eixo="x", segs=8), 0.004)
    g2 = c.grupo("fita", pivo=(mx + 0.02, ch + 0.17, mz - 0.1))
    c.peca(g2, c.caixa((mx + 0.02, ch + 0.17, mz - 0.1), (0.09, 0.22, 0.004), "branco"), 0.003)
    for k in range(3):
        c.peca(g2, c.tinta([(mx - 0.015, ch + 0.115 + k * 0.05, mz - 0.097), (mx + 0.055, ch + 0.115 + k * 0.05, mz - 0.097)], 0.01,
                           linha="grafite"), 0)
    c.chaves(g2, "esc", "y", [(0, 0.15), (20, 0.15), (45, 1.0), (170, 1.0), (185, 0.15), (LOOP, 0.15)])
    # rádio com LEDs
    rx0, rz0 = cx + 0.22, cz + 0.20
    c.peca("balcao", c.caixa((rx0, ch + 0.06, rz0), (0.26, 0.10, 0.12), "grafite", chanfro=0.01), 0.006)
    c.peca("balcao", c.cilindro((rx0 - 0.08, ch + 0.11, rz0), 0.0, 0.0, "metal") if False else
           c.tubo([(rx0 + 0.10, ch + 0.11, rz0), (rx0 + 0.10, ch + 0.30, rz0)], 0.006, segs=4, linhas="metal"), 0.003)
    for k in range(3):
        c.peca("balcao", c.caixa((rx0 - 0.09 + k * 0.025, ch + 0.07, rz0 + 0.061), (0.015, 0.05, 0.004), "metal"), 0)
    for k, (lin, per) in enumerate((("verde_luz", 0), ("vermelho_luz", 1), ("verde_luz", 2))):
        gled = c.grupo(f"led{k}", pivo=(rx0 + 0.02 + k * 0.035, ch + 0.09, rz0 + 0.062))
        c.peca(gled, c.caixa((rx0 + 0.02 + k * 0.035, ch + 0.09, rz0 + 0.062), (0.022, 0.022, 0.006), lin), 0, luz=True)
        c.piscar(gled, [(a + k * 8, a + k * 8 + 10) for a in range(0, LOOP, 24)])
    g2 = c.grupo("antena", pivo=(rx0 + 0.10, ch + 0.11, rz0))
    c.peca(g2, c.cilindro((rx0 + 0.10, ch + 0.30, rz0), 0.02, 0.012, "vermelho_luz", segs=6), 0, luz=True)
    c.oscilar(g2, "rot", "z", 2.5, ciclos=4)
    # sininho de balcão
    g2 = c.grupo("sino", pivo=(cx - 0.45, ch, cz + 0.2))
    c.peca(g2, c.esfera((cx - 0.45, ch + 0.045, cz + 0.2), 0.05, "ouro", segs=8, aneis=4, escala=(1, 0.6, 1)), 0.005)
    c.peca(g2, c.cilindro((cx - 0.45, ch + 0.08, cz + 0.2), 0.02, 0.008, "metal", segs=4), 0)
    for dx in (-0.09, 0.09):
        c.peca(g2, c.tinta([(cx - 0.45 + dx, ch + 0.10, cz + 0.2), (cx - 0.45 + dx * 1.5, ch + 0.15, cz + 0.2)], 0.008, linha="ouro"), 0)
    anim_f(c, g2, lambda q: {"py": 0.03 * abs(math.sin(math.pi * janela_t(q, 126, 138) * 3)) if 126 <= q < 138 else 0.0,
                             "s": 1.0 if 126 <= q < 140 else 0.999}, passo=1)

    # folha que voa (evento)
    g2 = c.grupo("folha_voa", pivo=(cx + 0.9, ch + 0.20, cz - 0.15))
    c.peca(g2, c.caixa((cx + 0.9, ch + 0.20, cz - 0.15), (0.20, 0.008, 0.27), "branco"), 0.003)
    c.peca(g2, c.tinta([(cx + 0.83, ch + 0.2045, cz - 0.15 - 0.04), (cx + 0.97, ch + 0.2045, cz - 0.15 - 0.04)], 0.01, normal=(0, 1, 0),
                       linha="grafite"), 0)

    def f_folha(q):
        t = janela_t(q, 150, 215)
        if q < 150:
            return {"px": 0, "py": 0, "pz": 0, "rx": 0, "rz": 0, "s": 1.0}
        if t >= 1.0:
            return {"px": -2.9, "py": -0.78, "pz": 1.1, "rx": 0, "rz": 0, "s": lerp(1.0, 0.001, janela_t(q, 215, 235)) if q < 235 else 0.001}
        if q > 240:
            return {"px": 0, "py": 0, "pz": 0, "rx": 0, "rz": 0, "s": 1.0}
        x = -2.9 * t
        y = 0.55 * math.sin(math.pi * min(1, t * 1.6)) - 0.78 * t ** 1.8
        z = 1.1 * t + 0.1 * math.sin(t * 9)
        return {"px": x, "py": y, "pz": z, "rx": 50 * math.sin(t * 14), "rz": 70 * math.sin(t * 10), "s": 1.0}
    anim_f(c, g2, f_folha, passo=1)

    # ============================================================ arquivos de aço, cofre, monitores
    for k, ax in enumerate((-2.55, -3.05)):
        g = c.grupo(f"arquivo{k}")
        c.peca(g, c.caixa((ax, 0.60, -1.25), (0.46, 1.2, 0.48), "aco", chanfro=0.01), 0.011, plano=True)
        for j in range(4):
            y = 0.16 + j * 0.28
            if not (k == 0 and j == 2):
                c.peca(g, c.tinta([(ax - 0.21, y + 0.13, -1.0), (ax + 0.21, y + 0.13, -1.0), (ax + 0.21, y - 0.13, -1.0),
                                   (ax - 0.21, y - 0.13, -1.0)], 0.008, fechado=True), 0)
                c.peca(g, c.caixa((ax, y + 0.03, -0.995), (0.16, 0.035, 0.02), "metal"), 0.004)
                c.peca(g, c.caixa((ax, y - 0.05, -0.999), (0.12, 0.05, 0.004), "branco"), 0)
        c.peca(g, c.caixa((ax, 1.23, -1.25), (0.48, 0.04, 0.5), "grafite"), 0.006)
    gg = c.grupo("gaveta", pivo=(-2.55, 0.72, -1.0))
    c.peca(gg, c.caixa((-2.55, 0.72, -1.01), (0.42, 0.24, 0.03), "aco"), 0.008)
    c.peca(gg, c.caixa((-2.55, 0.75, -0.985), (0.16, 0.035, 0.02), "metal"), 0.004)
    c.peca(gg, c.caixa((-2.55, 0.72, -1.14), (0.38, 0.14, 0.24), "grafite"), 0.004)
    for j in range(4):
        c.peca(gg, c.caixa((-2.55 - 0.12 + j * 0.08, 0.80, -1.13), (0.06, 0.12, 0.2), ["branco", "vermelho", "ouro", "branco"][j]), 0.003)
    anim_f(c, gg, lambda q: {"pz": 0.32 * (smooth(janela_t(q, 60, 80)) - smooth(janela_t(q, 140, 160)))}, passo=2)
    c.peca("arquivo0", c.cilindro((-2.55, 1.25, -1.25), 0.1, 0.07, "vaso" if False else "ouro", r_topo=0.1, segs=8), 0.005) if False else None
    c.peca("arquivo1", c.cilindro((-3.05, 1.25, -1.25), 0.12, 0.08, "laranja", r_topo=0.1, segs=8), 0.006)
    c.peca("arquivo1", c.esfera((-3.05, 1.43, -1.25), 0.1, "verde", segs=8, aneis=5), 0.006)
    # cofre (disco e roda giram)
    ofx, ofz = -0.85, -1.22
    g = c.grupo("cofre")
    c.peca(g, c.caixa((ofx, 0.37, ofz), (0.78, 0.74, 0.55), "aco", chanfro=0.03, seg=2), 0.012)
    c.peca(g, c.caixa((ofx, 0.37, ofz + 0.28), (0.62, 0.58, 0.03), "metal", chanfro=0.015), 0.008)
    for dy in (-0.2, 0.2):
        c.peca(g, c.cilindro((ofx - 0.32, 0.37 + dy, ofz + 0.0), 0.04, 0.03, "grafite", eixo="z", segs=6), 0.004)
    for dx in (-0.3, 0.3):
        c.peca(g, c.caixa((ofx + dx, 0.03, ofz + 0.2), (0.1, 0.06, 0.12), "grafite"), 0.004)
    gd = c.grupo("cofre_disco", pivo=(ofx - 0.1, 0.45, ofz + 0.31))
    c.peca(gd, c.cilindro((ofx - 0.1, 0.45, ofz + 0.30), 0.03, 0.10, "grafite", eixo="z", segs=14), 0.006)
    for i in range(8):
        a = 2 * math.pi * i / 8
        c.peca(gd, c.tinta([(ofx - 0.1 + 0.07 * math.cos(a), 0.45 + 0.07 * math.sin(a), ofz + 0.335),
                            (ofx - 0.1 + 0.09 * math.cos(a), 0.45 + 0.09 * math.sin(a), ofz + 0.335)], 0.012, linha="branco"), 0)
    c.peca(gd, c.cilindro((ofx - 0.1, 0.45, ofz + 0.335), 0.01, 0.035, "ouro", eixo="z", segs=8), 0)
    anim_f(c, gd, lambda q: {"rz": -360 * 0.5 * (smooth(janela_t(q, 20, 70)) - smooth(janela_t(q, 120, 170))) * 1.0
                             + 30 * math.sin(2 * math.pi * q / 120)}, passo=2)
    gr = c.grupo("cofre_roda", pivo=(ofx + 0.16, 0.30, ofz + 0.31))
    c.peca(gr, c.toro((ofx + 0.16, 0.30, ofz + 0.31), 0.07, 0.012, "ouro", segs=14, segs_tubo=4, rot=(90, 0, 0)), 0.004)
    for i in range(3):
        a = math.pi * i / 3
        c.peca(gr, c.tinta([(ofx + 0.16 - 0.07 * math.cos(a), 0.30 - 0.07 * math.sin(a), ofz + 0.325),
                            (ofx + 0.16 + 0.07 * math.cos(a), 0.30 + 0.07 * math.sin(a), ofz + 0.325)], 0.014, linha="ouro"), 0)
    anim_f(c, gr, lambda q: {"rz": 90 * (smooth(janela_t(q, 90, 110)) - smooth(janela_t(q, 170, 190)))}, passo=2)
    # monitores de câmera
    for k, mxx in enumerate((-3.6, -3.1)):
        c.peca("sala", c.caixa((mxx, 1.85, ZP + 0.07), (0.42, 0.32, 0.07), "grafite", chanfro=0.015), 0.008)
        c.peca("sala", c.caixa((mxx, 1.85, ZP + 0.108), (0.36, 0.26, 0.006), "tela"), 0, luz=True)
        c.peca("sala", c.tinta([(mxx - 0.16, 1.77, ZP + 0.113), (mxx - 0.05, 1.83, ZP + 0.113), (mxx + 0.05, 1.79, ZP + 0.113),
                                (mxx + 0.16, 1.90, ZP + 0.113)], 0.012, linha="verde_luz"), 0, luz=True)
        gs = c.grupo(f"scan{k}", pivo=(mxx, 1.85, ZP + 0.115))
        c.peca(gs, c.caixa((mxx, 1.85, ZP + 0.115), (0.35, 0.018, 0.004), "verde_luz"), 0, luz=True)
        anim_f(c, gs, lambda q, k=k: {"py": 0.115 * math.sin(2 * math.pi * ((q / 60.0) + k * 0.3))}, passo=2)
    

    # câmera de segurança que varre a sala
    kx, ky = -0.80, 2.50
    c.peca("sala", c.caixa((kx, ky + 0.05, ZP + 0.05), (0.10, 0.10, 0.06), "grafite"), 0.006)
    g = c.grupo("camera_cctv", pivo=(kx, ky, ZP + 0.1))
    c.peca(g, c.caixa((kx + 0.05, ky - 0.0, ZP + 0.2), (0.30, 0.12, 0.12), "branco", chanfro=0.02), 0.008)
    c.peca(g, c.cilindro((kx + 0.2, ky, ZP + 0.2), 0.04, 0.045, "grafite", eixo="x", segs=8), 0.005)
    c.peca(g, c.cilindro((kx + 0.24, ky, ZP + 0.2), 0.004, 0.025, "azul_luz", eixo="x", segs=6), 0, luz=True)
    c.peca(g, c.esfera((kx - 0.07, ky + 0.07, ZP + 0.2), 0.018, "vermelho_luz", segs=5, aneis=3), 0, luz=True)
    c.oscilar(g, "rot", "y", 35, ciclos=1)

    # ============================================================ mural de avisos
    mx0, my0 = 2.45, 1.55
    c.peca("sala", c.caixa((mx0, my0, ZP + 0.035), (0.95, 0.68, 0.05), "madeira", chanfro=0.01), 0.010)
    c.peca("sala", c.caixa((mx0, my0, ZP + 0.065), (0.85, 0.58, 0.01), "ouro"), 0, plano=True)
    for (dx, dy, w, h, lin, rt) in ((-0.28, 0.12, 0.2, 0.26, "branco", 4), (0.0, 0.1, 0.22, 0.2, "azul", -3), (0.26, 0.14, 0.2, 0.24, "branco", 6),
                                    (-0.22, -0.16, 0.24, 0.18, "branco", -5), (0.14, -0.15, 0.2, 0.2, "vermelho", 3)):
        c.peca("sala", c.caixa((mx0 + dx, my0 + dy, ZP + 0.075), (w, h, 0.006), lin, rot=(0, 0, rt)), 0.003)
        c.peca("sala", c.esfera((mx0 + dx, my0 + dy + h / 2 - 0.02, ZP + 0.085), 0.012, "vermelho", segs=5, aneis=3), 0)
    g = c.grupo("mural_nota", pivo=(mx0 + 0.36, my0 - 0.2, ZP + 0.08))
    c.peca(g, c.caixa((mx0 + 0.36, my0 - 0.27, ZP + 0.085), (0.12, 0.14, 0.005), "ouro"), 0.003)
    c.oscilar(g, "rot", "z", 8, ciclos=2)
    c.peca("sala", c.tinta([(mx0 - 0.28, my0 + 0.1, ZP + 0.082), (mx0 + 0.0, my0 + 0.1, ZP + 0.082), (mx0 + 0.14, my0 - 0.15, ZP + 0.082)],
                           0.006, linha="vermelho"), 0)

    # ============================================================ porta, plantas, cones
    px = 3.5
    c.peca("sala", c.caixa((px, 1.0, ZP + 0.03), (0.98, 2.0, 0.05), "lambri", chanfro=0.01), 0.010, plano=True)
    c.peca("sala", c.caixa((px, 1.55, ZP + 0.06), (0.62, 0.62, 0.012), "vidro"), 0.006)
    c.peca("sala", c.tinta([(px - 0.3, 0.2, ZP + 0.06), (px + 0.3, 0.2, ZP + 0.06), (px + 0.3, 0.9, ZP + 0.06), (px - 0.3, 0.9, ZP + 0.06)],
                           0.014, linha="ouro", fechado=True), 0)
    c.peca("sala", c.esfera((px - 0.38, 0.98, ZP + 0.09), 0.04, "ouro", segs=8, aneis=5), 0.005)
    bat = [c.caixa((px, 2.04, ZP + 0.06), (1.12, 0.08, 0.08), "branco"), c.caixa((px - 0.53, 1.0, ZP + 0.06), (0.07, 2.0, 0.08), "branco"),
           c.caixa((px + 0.53, 1.0, ZP + 0.06), (0.07, 2.0, 0.08), "branco")]
    c.peca("sala", c.juntar_obs(bat), 0.008, plano=True)
    for k, (x, z) in enumerate(((-2.2, 0.75), (-2.65, 0.45))):
        c.peca("sala", c.caixa((x, 0.02, z), (0.24, 0.04, 0.24), "grafite"), 0.004)
        c.peca("sala", c.cilindro((x, 0.04, z), 0.34, 0.10, "laranja", r_topo=0.03, segs=8), 0.006)
        for yy in (0.13, 0.22):
            c.peca("sala", c.cilindro((x, yy, z), 0.04, 0.10 - (yy - 0.04) * 0.2, "branco", r_topo=0.10 - (yy + 0.04 - 0.04) * 0.2, segs=8), 0.002)
    vx, vz = 3.0, 0.25
    c.peca("sala", c.cilindro((vx, 0.0, vz), 0.30, 0.18, "aco", r_topo=0.22, segs=10), 0.010)
    c.peca("sala", c.cilindro((vx, 0.28, vz), 0.02, 0.2, "madeira", segs=10), 0)
    g = c.grupo("planta", pivo=(vx, 0.3, vz))
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        comp = 0.5 + 0.2 * ((k * 3) % 3) / 2
        tip = (vx + 0.3 * comp * math.cos(a), 0.3 + 0.8 * comp, vz + 0.3 * comp * math.sin(a))
        c.peca(g, c.tubo([(vx, 0.3, vz), (vx + 0.12 * comp * math.cos(a), 0.3 + 0.5 * comp, vz + 0.12 * comp * math.sin(a)), tip], 0.01,
                         segs=4, linhas="verde"), 0.004)
        c.peca(g, c.esfera(tip, 0.10, "verde", segs=6, aneis=4, escala=(1, 0.5, 1)), 0.006)
    c.oscilar_multi(g, [("rot", "z", 2.5, 1, 0.0), ("rot", "x", 1.5, 2, 0.3)])

    # estante de pastas e troféu (abaixo da placa)
    ex = -0.40
    for y in (1.30, 1.72):
        c.peca("sala", c.caixa((ex, y, ZP + 0.14), (0.95, 0.04, 0.26), "madeira", chanfro=0.008), 0.008)
        for sx_ in (-0.44, 0.44):
            c.peca("sala", c.caixa((ex + sx_, y - 0.07, ZP + 0.10), (0.03, 0.10, 0.16), "grafite"), 0.004)
    for k in range(7):
        c.peca("sala", c.caixa((ex - 0.38 + k * 0.058, 1.30 + 0.02 + 0.13, ZP + 0.14), (0.05, 0.26 - 0.02 * (k % 3), 0.2),
                               ["azul", "vermelho", "ouro", "verde", "azul", "branco", "vermelho"][k]), 0.004, plano=True)
    c.peca("sala", c.cilindro((ex + 0.18, 1.74, ZP + 0.14), 0.05, 0.07, "madeira", segs=8), 0.005)
    c.peca("sala", c.cilindro((ex + 0.18, 1.79, ZP + 0.14), 0.10, 0.04, "ouro", r_topo=0.075, segs=8), 0.005)
    c.peca("sala", c.cilindro((ex + 0.18, 1.89, ZP + 0.14), 0.05, 0.075, "ouro", r_topo=0.1, segs=10), 0.005)
    c.peca("sala", c.caixa((ex - 0.2, 1.80, ZP + 0.14), (0.20, 0.07, 0.14), "branco"), 0.004)
    for k, dx in enumerate((0.9, 1.35)):
        c.peca("sala", c.caixa((dx, 1.45, ZP + 0.035), (0.34, 0.42, 0.03), "madeira"), 0.007)
        c.peca("sala", c.caixa((dx, 1.45, ZP + 0.055), (0.27, 0.35, 0.006), "branco"), 0)
        c.peca("sala", c.poligonos([estrela(dx, 1.48, ZP + 0.06, 0.075)], "ouro" if k == 0 else "azul"), 0)
        c.peca("sala", c.tinta([(dx - 0.1, 1.34, ZP + 0.06), (dx + 0.1, 1.34, ZP + 0.06)], 0.014, linha="grafite"), 0)

    # ============================================================ âncoras
    c.ancora("parede", (jx, 2.62, ZP + 0.06), 0.5)
    c.ancora("teto", (0.0, 2.80, ZP + 0.25), 3.4)
    c.ancora("chao_e", (-1.7, 0.0, 0.95), 0.85)
    c.ancora("chao_d", (2.7, 0.0, 0.95), 0.85)
    c.ancora("mesa", (cx + 0.55, ch + 0.01, cz - 0.20), 0.4)
    c.ancora("porta", (px, 1.45, ZP + 0.08), 0.45)


def main():
    a = args_padrao("lazer_cachorro_policial")
    c = Cena("lazer_cachorro_policial", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
