#!/usr/bin/env python3
"""Lazer do Cão Astronauta: base na Lua. Terra girando no céu (cheia de dia, meia à tarde, escura com luzes de cidades à
noite), sol/estrelas piscando, satélite cruzando, meteoros (evento), foguete na plataforma, foguete distante que
decola (evento), módulo lunar com antena girando, módulo-base com janelas, eclusa com sinalizadores, painéis solares
inclinando, radar girando, bandeira, rover rodando pela frente, jardim lunar numa bolha com broto crescendo,
crateras e pegadas de pata.

  /tmp/bvenv/bin/python tools/cenarios/lazer_cachorro_astronauta.py -o /tmp/cenarios/lazer_cachorro_astronauta.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _cachorro_comum import (anim_f, ceu, chama, deslizar, disco_chao, estrelas, fumaca, janela_t, pegada,  # noqa: E402
                                   piscante, poli_chao, raios_sol, retangulo, smooth)

PALETA = {
    "ceu_d1": plano("070B26"), "ceu_d2": plano("1B2A6A"),
    "ceu_t1": plano("150C34"), "ceu_t2": plano("7A2F6E"),
    "ceu_n1": plano("02030F"), "ceu_n2": plano("0B1235"),
    "estrela": plano("FFF6D0"), "sol": plano("FFF4B0"), "sol_raio": plano("FFE070"),
    "terra_a": plano("3C7BE0"), "terra_b": plano("4CBF6A"), "terra_c": plano("F2F6FF"), "terra_n": plano("0E1838"),
    "luz": plano("FFE08A"), "verde_luz": plano("4BE38A"), "vermelho_luz": plano("FF5050"), "azul_luz": plano("5CC8FF"),
    "reg": tons("A9ABB8", 0.14, 0.28, 0.12), "reg_e": tons("80829A", 0.16, 0.30, 0.0), "rocha": tons("6D6F86", 0.18, 0.34, 0.10),
    "branco": tons("F4F4F8", 0.12, 0.24, 0.0), "metal": tons("9AA6B4", 0.20, 0.38, 0.35), "vermelho": tons("D9443A", 0.18, 0.34, 0.22),
    "azul": tons("3F6CC8", 0.18, 0.34, 0.22), "laranja": tons("F2802F", 0.18, 0.34, 0.22), "ouro": tons("E0B040", 0.18, 0.34, 0.38),
    "vidro": tons("8FD0F0", 0.14, 0.26, 0.3), "grafite": tons("3E4452", 0.20, 0.35, 0.18), "painel": tons("23407A", 0.18, 0.34, 0.35),
    "verde": tons("4FA35A", 0.20, 0.38, 0.22),
}


def estr(cx, cy, z, r, n=5, f=0.45):
    return [(cx + (r if i % 2 == 0 else r * f) * math.sin(i * math.pi / n), cy + (r if i % 2 == 0 else r * f) * math.cos(i * math.pi / n), z)
            for i in reversed(range(2 * n))]


def construir(c: Cena):
    rng = c.rng
    # ============================================================ céu e astros
    ceu(c, {"dia": [("ceu_d1", 3.2, 12.0), ("ceu_d2", -1.0, 3.2)],
            "tarde": [("ceu_t1", 3.2, 12.0), ("ceu_t2", -1.0, 3.2)],
            "noite": [("ceu_n1", 3.2, 12.0), ("ceu_n2", -1.0, 3.2)]}, z=-7.8)
    ests = []
    for k in range(34):
        ests.append((rng.uniform(-8, 8), rng.uniform(0.9, 6.2), 0.05 + 0.05 * rng.random()))
    for per in ("dia", "tarde", "noite"):
        n = {"dia": 14, "tarde": 22, "noite": 34}[per]
        g = c.grupo(f"estrelas_{per}", periodo=per)
        polis = []
        for x, y, s in ests[:n]:
            z = -7.7
            polis.append([(x - s, y, z), (x, y - s * .3, z), (x + s, y, z), (x, y + s * .3, z)])
            polis.append([(x - s * .3, y, z), (x, y - s, z), (x + s * .3, y, z), (x, y + s, z)])
        c.peca(g, c.poligonos(polis, "estrela"), 0, luz=True)
    for per, ks in (("dia", ((-3.5, 4.4), (3.9, 2.6))), ("tarde", ((-3.5, 4.4), (3.9, 2.6), (0.8, 4.6))),
                    ("noite", ((-3.5, 4.4), (3.9, 2.6), (0.8, 4.6), (-0.5, 3.0), (5.0, 4.8)))):
        for k, (x, y) in enumerate(ks):
            piscante(c, f"estrelas_{per}", (x, y, -7.6), 0.14, "estrela", ciclos=[1, 2, 3, 2, 1][k], fase=k * 0.17, nome=f"pisca_{per}{k}")
    # Terra: cheia (dia), meia (tarde), escura com luzes (noite)
    ex, ey, ez, er = -1.9, 3.35, -7.5, 0.95
    ang = [i * 2 * math.pi / 28 for i in range(28)]
    disco = [(ex + er * math.cos(a), ey + er * math.sin(a), ez) for a in ang]
    cont = [[(ex - 0.45, ey + 0.25, ez + 0.01), (ex - 0.1, ey + 0.55, ez + 0.01), (ex + 0.1, ey + 0.35, ez + 0.01), (ex - 0.05, ey + 0.05, ez + 0.01),
             (ex - 0.3, ey - 0.1, ez + 0.01)],
            [(ex + 0.2, ey - 0.15, ez + 0.01), (ex + 0.5, ey - 0.05, ez + 0.01), (ex + 0.45, ey - 0.45, ez + 0.01), (ex + 0.25, ey - 0.6, ez + 0.01)],
            [(ex - 0.55, ey - 0.35, ez + 0.01), (ex - 0.3, ey - 0.3, ez + 0.01), (ex - 0.35, ey - 0.6, ez + 0.01)]]
    g = c.grupo("terra_dia", periodo="dia")
    c.peca(g, c.poligonos([disco], "terra_a"), 0, luz=True)
    gc = c.grupo("terra_continentes", pivo=(ex, ey, ez), pai="terra_dia")
    c.peca(gc, c.poligonos([q[::-1] for q in cont], "terra_b"), 0, luz=True)
    c.peca(gc, c.poligonos([[(ex - 0.2, ey + 0.65, ez + 0.012), (ex + 0.15, ey + 0.7, ez + 0.012), (ex + 0.3, ey + 0.55, ez + 0.012),
                             (ex - 0.1, ey + 0.5, ez + 0.012)][::-1],
                            [(ex + 0.1, ey - 0.3, ez + 0.012), (ex + 0.4, ey + 0.25, ez + 0.012), (ex + 0.3, ey + 0.28, ez + 0.012),
                             (ex + 0.05, ey - 0.2, ez + 0.012)][::-1]], "terra_c"), 0, luz=True)
    c.girar(gc, "z", -1)
    g = c.grupo("terra_tarde", periodo="tarde")
    c.peca(g, c.poligonos([disco], "terra_n"), 0, luz=True)
    meia = [(ex + er * math.cos(a), ey + er * math.sin(a), ez + 0.012) for a in [-math.pi / 2 + i * math.pi / 14 for i in range(15)]]
    c.peca(g, c.poligonos([meia], "terra_a"), 0, luz=True)
    c.peca(g, c.poligonos([[(ex + 0.1, ey + 0.4, ez + 0.02), (ex + 0.5, ey + 0.35, ez + 0.02), (ex + 0.55, ey - 0.1, ez + 0.02), (ex + 0.25, ey - 0.35, ez + 0.02)][::-1]],
                          "terra_b"), 0, luz=True)
    g = c.grupo("terra_noite", periodo="noite")
    c.peca(g, c.poligonos([disco], "terra_n"), 0, luz=True)
    c.peca(g, c.tinta(disco, 0.03, linha="terra_a", fechado=True, afasta=0.01), 0, luz=True)
    pts_c = [(-0.4, 0.3), (-0.2, 0.5), (0.1, 0.4), (0.3, 0.1), (0.2, -0.3), (-0.3, -0.2), (-0.5, -0.45), (0.45, -0.5)]
    gcid = c.grupo("cidades_terra", pivo=(ex, ey, ez), pai="terra_noite")
    c.peca(gcid, c.poligonos([[(ex + x - 0.02, ey + y, ez + 0.02), (ex + x, ey + y - 0.02, ez + 0.02), (ex + x + 0.02, ey + y, ez + 0.02),
                               (ex + x, ey + y + 0.02, ez + 0.02)] for x, y in pts_c], "luz"), 0, luz=True)
    c.oscilar(gcid, "esc", "xyz", 0.08, ciclos=4)
    # sol (dia: alto e brilhante com raios; tarde: baixo atrás das montanhas, laranja)
    c.peca("ceu_dia", c.cilindro((3.3, 3.7, -7.6), 0.02, 0.5, "sol", eixo="z", segs=20), 0, luz=True)
    raios_sol(c, "raios_dia", "ceu_dia", (3.3, 3.7, -7.58), 0.62, 1.05, 14, "sol_raio")
    c.peca("ceu_tarde", c.cilindro((3.0, 1.5, -7.6), 0.02, 0.8, "sol_raio", eixo="z", segs=22), 0, luz=True)
    raios_sol(c, "raios_tarde", "ceu_tarde", (3.0, 1.5, -7.58), 0.9, 1.3, 12, "sol", voltas=-1)
    # planeta com anel (só noite/tarde) e satélite cruzando
    for per in ("tarde", "noite"):
        g = c.grupo(f"planeta_{per}", periodo=per)
        c.peca(g, c.cilindro((4.0, 3.9, -7.5), 0.02, 0.33, "laranja", eixo="z", segs=16), 0, luz=True)
        c.peca(g, c.tinta([(4.0 + 0.62 * math.cos(a), 3.9 + 0.16 * math.sin(a) + 0.1 * math.cos(a), -7.45) for a in ang], 0.035,
                          linha="estrela", fechado=True), 0, luz=True)
    gs = c.grupo("satelite", pivo=(0, 4.3, -6.8))
    c.peca(gs, c.caixa((0, 4.3, -6.8), (0.14, 0.1, 0.1), "ouro"), 0.006)
    c.peca(gs, c.caixa((-0.17, 4.3, -6.8), (0.2, 0.08, 0.01), "painel"), 0.004)
    c.peca(gs, c.caixa((0.17, 4.3, -6.8), (0.2, 0.08, 0.01), "painel"), 0.004)
    c.peca(gs, c.cilindro((0, 4.35, -6.8), 0.1, 0.012, "metal", segs=4), 0.003)
    deslizar(c, gs, -9.0, 9.0, fase=0.35)
    gsl = c.grupo("satelite_luz", pivo=(0, 4.38, -6.78), pai="satelite")
    c.peca(gsl, c.esfera((0, 4.4, -6.78), 0.025, "vermelho_luz", segs=5, aneis=3), 0, luz=True)
    c.piscar(gsl, [(a, a + 8) for a in range(0, LOOP, 24)])
    # meteoros (evento)
    for k, (x0, y0, x1, y1, q0) in enumerate(((3.6, 4.6, 0.9, 2.6, 60), (-0.2, 4.7, -3.4, 2.8, 176))):
        g = c.grupo(f"meteoro{k}", pivo=(x0, y0, -7.4))
        dx, dy = x1 - x0, y1 - y0
        n_ = math.hypot(dx, dy)
        ux, uy = dx / n_, dy / n_
        c.peca(g, c.poligonos([[(x0 - uy * 0.04, y0 + ux * 0.04, -7.4), (x0 + ux * 0.0 - ux * 0.7, y0 - uy * 0.7, -7.4),
                                (x0 + uy * 0.04, y0 - ux * 0.04, -7.4)][::-1]], "estrela"), 0, luz=True)
        c.peca(g, c.esfera((x0, y0, -7.4), 0.045, "estrela", segs=6, aneis=4), 0, luz=True)

        def f_met(q, dx=dx, dy=dy, q0=q0):
            if q0 <= q < q0 + 26:
                u = janela_t(q, q0, q0 + 26)
                return {"px": dx * u, "py": dy * u, "s": max(0.001, math.sin(math.pi * min(1, u * 1.15)))}
            return {"px": 0, "py": 0, "s": 0.001}
        anim_f(c, g, f_met, passo=1)

    # ============================================================ chão lunar
    g = c.grupo("chao")
    c.peca(g, c.caixa((0, -0.05, -2.5), (22, 0.1, 9.8), "reg"), 0, plano=True)
    # montanhas ao fundo
    for x, h, w in ((-6.0, 1.2, 1.6), (-4.1, 1.8, 2.0), (-2.2, 0.9, 1.4), (-0.3, 1.5, 1.8), (1.8, 1.0, 1.5), (3.6, 1.9, 2.1), (5.6, 1.3, 1.7),
                    (7.2, 1.0, 1.4)):
        c.peca(g, c.cilindro((x, 0.0, -5.2 - 0.4 * (x % 2)), h, w, "rocha", r_topo=w * 0.12, segs=7), 0.008)
        c.peca(g, c.cilindro((x, h * 0.55, -5.2 - 0.4 * (x % 2) + w * 0.3), h * 0.45, w * 0.40, "reg", r_topo=w * 0.1, segs=7) if False else
               c.cilindro((x + 0.0, h * 0.62, -5.2 - 0.4 * (x % 2)), h * 0.38, w * 0.42, "reg", r_topo=w * 0.1, segs=7), 0)
    # crateras (decal + borda levantada)
    crat = [(-0.9, 1.6, 0.55), (1.5, 1.1, 0.4), (-3.2, 0.6, 0.7), (3.3, 0.5, 0.6), (0.4, -1.9, 0.5), (-4.4, -0.5, 0.45), (4.6, -0.6, 0.5), (0.6, 1.9, 0.3)]
    dec = []
    for x, z, r in crat:
        dec.append(disco_chao(c, x, z, r, "reg_e", n=12, esc_z=0.55, y=0.004))
        dec.append(disco_chao(c, x + r * 0.08, z + r * 0.05, r * 0.7, "rocha", n=10, esc_z=0.55, y=0.006))
        rim = c.toro((x, 0.012, z), r * 1.0, 0.035, "reg", segs=14, segs_tubo=4)
        c.mover(rim, escala=(1, 1, 0.55), pivo=(x, 0.0, z))
        c.peca(g, rim, 0.0)
    c.peca(g, c.juntar_obs(dec), 0)
    # pedras
    for k in range(18):
        x, z = rng.uniform(-5.5, 5.5), rng.uniform(-3.5, 2.0)
        if abs(x) < 0.9 and -0.7 < z < 0.9:
            continue
        r = rng.uniform(0.04, 0.12)
        c.peca(g, c.esfera((x, r * 0.3, z), r, "rocha", segs=5, aneis=3, escala=(1.2, 0.7, 1.0)), 0.004)
    # pegadas de pata
    for k, (x, z, r) in enumerate(((-0.55, 1.25, 10), (-0.35, 0.95, -12), (-0.6, 0.7, 8), (0.9, 1.0, -15), (1.1, 0.7, 12), (0.9, 0.4, -8))):
        pegada(c, g, (x, 0.0, z), 0.085, "reg_e", rot=r)

    # ============================================================ módulo-base (centro, ao fundo)
    bx, bz = -0.3, -2.35
    g = c.grupo("base")
    c.peca(g, c.cilindro((bx - 1.1, 0.62, bz), 2.0, 0.55, "branco", eixo="x", segs=14), 0.012)
    for xx in (-1.1, 0.9):
        c.peca(g, c.toro((bx + xx, 0.62, bz), 0.55, 0.04, "metal", segs=14, segs_tubo=4, rot=(0, 0, 90)), 0.005) if False else None
    c.peca(g, c.cilindro((bx + 0.9, 0.62, bz), 0.12, 0.58, "metal", eixo="x", segs=14), 0.008)
    c.peca(g, c.cilindro((bx - 1.22, 0.62, bz), 0.12, 0.58, "metal", eixo="x", segs=14), 0.008)
    c.peca(g, c.esfera((bx + 1.35, 0.7, bz), 0.62, "vidro", segs=12, aneis=8, escala=(1, 0.85, 1)), 0.012)
    c.peca(g, c.cilindro((bx + 1.35, 0.0, bz), 0.1, 0.7, "metal", segs=12), 0.008)
    for k in range(3):
        c.peca(g, c.tinta([(bx + 0.95 + 0.0, 0.2 + k * 0.28, bz + 0.6), (bx + 1.7, 0.2 + k * 0.28, bz + 0.6)], 0.012, linha="metal") if False else
               c.tinta([(bx + 1.35 + 0.6 * math.cos(a), 0.4 + 0.3 * k, bz + 0.0) for a in (0, 1)], 0.0001), 0) if False else None
    # janelas (dia: vidro azul; noite: luz amarela)
    zj = bz + 0.552
    for k in range(5):
        c.peca(g, c.caixa((bx - 0.9 + k * 0.38, 0.66, zj), (0.2, 0.2, 0.012), "vidro"), 0.005)
    gl = c.grupo("base_janelas_luz", periodo="noite")
    for k in range(5):
        c.peca(gl, retangulo(c, bx - 0.9 + k * 0.38, 0.66, zj + 0.012, 0.17, 0.17, "luz"), 0, luz=True)
    c.peca(g, c.tinta([(bx - 1.1, 0.35, zj - 0.02), (bx + 0.9, 0.35, zj - 0.02)], 0.012, linha="azul"), 0)
    c.peca(g, c.tinta([(bx - 1.1, 0.88, zj - 0.02), (bx + 0.9, 0.88, zj - 0.02)], 0.012, linha="vermelho"), 0)
    # eclusa (airlock) + beacons
    ax = bx - 0.1
    c.peca(g, c.caixa((ax, 0.42, bz + 0.78), (0.75, 0.84, 0.36), "metal", chanfro=0.03), 0.012)
    c.peca(g, c.caixa((ax, 0.40, bz + 0.97), (0.46, 0.66, 0.02), "grafite"), 0.006)
    c.peca(g, c.cilindro((ax, 0.55, bz + 0.985), 0.01, 0.10, "vidro", eixo="z", segs=12), 0.005)
    c.peca(g, c.toro((ax, 0.55, bz + 0.99), 0.10, 0.012, "ouro", segs=12, segs_tubo=4, rot=(90, 0, 0)), 0.003)
    c.peca(g, c.tinta([(ax - 0.25, 0.04, bz + 0.99), (ax - 0.25, 0.7, bz + 0.99)], 0.01, linha="ouro") if False else
           c.caixa((ax, 0.86, bz + 0.97), (0.5, 0.06, 0.04), "laranja"), 0.006)
    gb1 = c.grupo("beacon_a", pivo=(ax - 0.2, 0.93, bz + 0.97))
    c.peca(gb1, c.esfera((ax - 0.2, 0.93, bz + 0.97), 0.045, "vermelho_luz", segs=7, aneis=5), 0, luz=True)
    c.piscar(gb1, [(a, a + 12) for a in range(0, LOOP, 24)])
    gb2 = c.grupo("beacon_b", pivo=(ax + 0.2, 0.93, bz + 0.97))
    c.peca(gb2, c.esfera((ax + 0.2, 0.93, bz + 0.97), 0.045, "verde_luz", segs=7, aneis=5), 0, luz=True)
    c.piscar(gb2, [(a + 12, a + 24) for a in range(0, LOOP, 24)])
    # painéis solares (inclinam devagar) e radar giratório
    for k, px_ in enumerate((bx - 1.75, bx + 2.35)):
        gp = c.grupo(f"painel{k}", pivo=(px_, 0.9, bz + 0.2))
        c.peca("base", c.cilindro((px_, 0.0, bz + 0.2), 0.9, 0.035, "metal", segs=5), 0.006)
        c.peca(gp, c.caixa((px_, 1.0, bz + 0.2), (0.72, 0.5, 0.03), "painel", rot=(-8, 0, 0)), 0.008)
        for i in range(1, 4):
            c.peca(gp, c.tinta([(px_ - 0.36 + i * 0.18, 0.76, bz + 0.23), (px_ - 0.36 + i * 0.18, 1.24, bz + 0.16)], 0.008, linha="vidro"), 0)
        c.peca(gp, c.tinta([(px_ - 0.36, 1.0, bz + 0.2 + 0.02), (px_ + 0.36, 1.0, bz + 0.2 + 0.02)], 0.008, linha="vidro"), 0)
        c.oscilar(gp, "rot", "z", 6, ciclos=1, fase=k * 0.5)
    c.peca("base", c.cilindro((bx - 0.55, 1.15, bz), 0.28, 0.035, "metal", segs=5), 0.005)
    gr = c.grupo("radar", pivo=(bx - 0.55, 1.43, bz))
    c.peca(gr, c.toro((bx - 0.55, 1.45, bz), 0.22, 0.012, "metal", segs=14, segs_tubo=4, rot=(90, 0, 0)), 0.004)
    c.peca(gr, c.esfera((bx - 0.55, 1.47, bz), 0.21, "branco", segs=10, aneis=5, escala=(1, 0.3, 1)) if False else
           c.cilindro((bx - 0.55, 1.43, bz - 0.01), 0.03, 0.21, "branco", r_topo=0.1, eixo="z", segs=12), 0.007)
    c.peca(gr, c.cilindro((bx - 0.55, 1.43, bz + 0.03), 0.18, 0.012, "grafite", eixo=(0.15, 0, 1), segs=4), 0.004)
    c.girar(gr, "y", 1)

    # ============================================================ foguete na plataforma + torre
    rx, rz = 2.65, -1.25
    g = c.grupo("foguete")
    c.peca(g, c.cilindro((rx, 0.0, rz), 0.12, 0.62, "metal", segs=12), 0.010)
    c.peca(g, c.cilindro((rx, 0.12, rz), 1.25, 0.28, "branco", r_topo=0.26, segs=14), 0.012)
    c.peca(g, c.cilindro((rx, 1.37, rz), 0.5, 0.26, "vermelho", r_topo=0.0, segs=14), 0.012)
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        c.peca(g, c.extrudar([(0, 0), (0.28, -0.1), (0.28, -0.35), (0, -0.55)][::-1] if False else [(0, 0), (0.30, -0.12), (0.30, -0.45), (0, -0.62)],
                             0.04, "azul", plano="xy", origem=(rx + 0.0, 0.62, rz), rot=(0, math.degrees(a) - 90, 0)) if False else
               c.extrudar([(0.24, 0.65), (0.5, 0.2), (0.5, 0.0), (0.24, 0.0)], 0.035, "azul", plano="xy",
                          origem=(0, 0.12, 0), rot=(0, 0, 0)), 0) if False else None
    for s_ in (-1, 1):
        c.peca(g, c.extrudar([(0.24, 0.65), (0.50, 0.12), (0.50, -0.12), (0.24, -0.12)][::-1] if False else
                             [(0.0, 0.7), (0.28, 0.2), (0.28, 0.0), (0.0, 0.0)], 0.04, "azul", origem=(rx + s_ * 0.24, 0.12, rz) if s_ > 0 else
                             (rx - 0.24 - 0.0, 0.12, rz), rot=(0, 0, 0) if s_ > 0 else (0, 180, 0)), 0.010)
    c.peca(g, c.extrudar([(0.0, 0.7), (0.26, 0.2), (0.26, 0.0), (0.0, 0.0)], 0.04, "azul", plano="zy", origem=(rx, 0.12, rz + 0.26)) if False else
           c.caixa((rx, 0.35, rz + 0.30), (0.04, 0.5, 0.18), "azul"), 0.008)
    for yy, r in ((1.0, 0.075), (0.72, 0.06)):
        c.peca(g, c.cilindro((rx, yy, rz + 0.25), 0.03, r, "vidro", eixo="z", segs=12), 0.006)
        c.peca(g, c.toro((rx, yy, rz + 0.278), r, 0.012, "metal", segs=12, segs_tubo=4, rot=(90, 0, 0)), 0.003)
    c.peca(g, c.tinta([(rx - 0.28, 0.5, rz + 0.1), (rx + 0.28, 0.5, rz + 0.1)], 0.04, linha="azul") if False else
           c.caixa((rx, 0.5, rz), (0.585, 0.05, 0.585), "azul", rot=(0, 45, 0)) if False else
           c.cilindro((rx, 0.48, rz), 0.05, 0.283, "azul", r_topo=0.282, segs=14), 0.003)
    c.peca(g, c.poligonos([estr(rx, 1.3, rz + 0.265, 0.07)], "ouro"), 0)
    # torre de lançamento
    tx = rx - 0.65
    c.peca(g, c.caixa((tx, 0.9, rz - 0.05), (0.08, 1.8, 0.08), "grafite"), 0.006)
    c.peca(g, c.caixa((tx + 0.22, 0.9, rz - 0.05), (0.04, 1.8, 0.04), "grafite"), 0.004)
    for k in range(7):
        c.peca(g, c.tinta([(tx, 0.1 + k * 0.26, rz - 0.0), (tx + 0.22, 0.1 + (k + 1) * 0.26 * 0.0 + (0.26 if k % 2 == 0 else 0) + k * 0.26 - k * 0.26 * 0, rz - 0.0)],
                          0.012, linha="grafite") if False else
               c.tinta([(tx, 0.1 + k * 0.25, rz - 0.02), (tx + 0.22, 0.1 + (k + 1) * 0.25, rz - 0.02)], 0.012, linha="laranja"), 0)
    c.peca(g, c.caixa((tx + 0.28, 1.35, rz), (0.45, 0.05, 0.05), "laranja"), 0.005)
    gbc = c.grupo("beacon_foguete", pivo=(tx, 1.86, rz - 0.05))
    c.peca(gbc, c.esfera((tx, 1.87, rz - 0.05), 0.05, "vermelho_luz", segs=7, aneis=5), 0, luz=True)
    c.piscar(gbc, [(a, a + 20) for a in range(0, LOOP, 40)])
    fumaca(c, "vapor_foguete", (rx + 0.3, 0.14, rz + 0.1), "branco", n=3, alt=0.6, raio=0.07, deriva=0.08)

    # ============================================================ módulo lunar (esquerda)
    lx, lz = -2.7, -1.3
    g = c.grupo("lander")
    c.peca(g, c.cilindro((lx, 0.34, lz), 0.38, 0.42, "ouro", r_topo=0.38, segs=8), 0.012)
    c.peca(g, c.cilindro((lx, 0.72, lz), 0.26, 0.30, "branco", r_topo=0.2, segs=8), 0.010)
    c.peca(g, c.cilindro((lx, 0.3, lz), 0.06, 0.3, "ouro", segs=8) if False else c.cilindro((lx, 0.28, lz), 0.05, 0.43, "metal", segs=8), 0.005)
    c.peca(g, c.poligonos([[(lx - 0.13, 0.78, lz + 0.255), (lx + 0.13, 0.78, lz + 0.255), (lx, 0.95, lz + 0.18)][::-1]], "grafite") if False else
           c.poligonos([[(lx - 0.1, 0.80, lz + 0.205), (lx + 0.1, 0.80, lz + 0.205), (lx + 0.0, 0.92, lz + 0.185)]][::1], "vidro"), 0.005)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        foot = (lx + 0.62 * math.cos(a), 0.0, lz + 0.62 * math.sin(a))
        top = (lx + 0.30 * math.cos(a), 0.42, lz + 0.30 * math.sin(a))
        c.peca(g, c.tubo([top, foot], 0.025, segs=5, linhas="metal"), 0.006)
        c.peca(g, c.cilindro((foot[0], 0.0, foot[2]), 0.025, 0.09, "ouro", segs=8), 0.005)
    c.peca(g, c.tubo([(lx - 0.07, 0.04, lz + 0.62 * 0.7071 + 0.02), (lx - 0.07, 0.34, lz + 0.4)], 0.012, segs=4, linhas="metal"), 0.003) if False else None
    for k in range(5):  # escada
        c.peca(g, c.tinta([(lx - 0.1, 0.06 + k * 0.07, lz + 0.46 - k * 0.012), (lx + 0.1, 0.06 + k * 0.07, lz + 0.46 - k * 0.012)], 0.012, linha="grafite")
               if False else c.caixa((lx, 0.07 + k * 0.065, lz + 0.50 - k * 0.025), (0.2, 0.014, 0.025), "metal"), 0.003)
    gad = c.grupo("lander_antena", pivo=(lx + 0.0, 0.98, lz))
    c.peca(gad, c.tubo([(lx, 0.95, lz), (lx, 1.08, lz)], 0.012, segs=4, linhas="metal"), 0.003)
    c.peca(gad, c.cilindro((lx, 1.08, lz + 0.0), 0.04, 0.17, "branco", r_topo=0.02, segs=10, eixo=(0.3, 0.3, 1)), 0.006)
    c.oscilar_multi(gad, [("rot", "y", 40, 1, 0.0)])
    gbl = c.grupo("lander_luz", pivo=(lx, 1.0, lz))
    c.peca(gbl, c.esfera((lx + 0.1, 0.99, lz - 0.1), 0.035, "azul_luz", segs=6, aneis=4), 0, luz=True)
    c.piscar(gbl, [(a, a + 6) for a in range(0, LOOP, 30)])

    # ============================================================ bandeira
    fx, fz = 1.25, -0.85
    c.peca("chao", c.cilindro((fx, 0.0, fz), 1.7, 0.018, "metal", segs=5), 0.005)
    c.peca("chao", c.esfera((fx, 1.72, fz), 0.03, "ouro", segs=6, aneis=4), 0.004)
    c.peca("chao", c.cilindro((fx, 0.0, fz), 0.05, 0.05, "reg_e", segs=8), 0.004)
    g = c.grupo("bandeira", pivo=(fx, 1.55, fz))
    pts = [(fx, 1.62, fz), (fx + 0.62, 1.62, fz), (fx + 0.62, 1.20, fz), (fx, 1.20, fz)]
    flag = c.folha(lambda s, t: (fx + 0.02 + 0.62 * s, 1.62 - 0.42 * t, fz + 0.03 * math.sin(s * 4)), 8, 3, "azul")
    c.peca(g, c.solidify(flag, 0.012), 0.008)
    c.peca(g, c.poligonos([estr(fx + 0.32, 1.42, fz + 0.04, 0.1)], "ouro"), 0)
    c.peca(g, c.cilindro((fx + 0.05, 1.28, fz + 0.035), 0.004, 0.04, "branco", eixo="z", segs=8), 0)
    for dx_ in (-0.045, 0.0, 0.045):
        c.peca(g, c.cilindro((fx + 0.12 + dx_ * 0 + dx_, 1.30, fz + 0.035), 0.004, 0.014, "branco", eixo="z", segs=6), 0)
    c.oscilar_multi(g, [("rot", "y", 8, 1, 0.0), ("rot", "z", 2.5, 2, 0.3)])

    # ============================================================ jardim lunar na bolha
    gx, gz = 1.75, 0.45
    c.peca("chao", c.cilindro((gx, 0.0, gz), 0.08, 0.30, "metal", segs=14), 0.008)
    c.peca("chao", c.cilindro((gx, 0.08, gz), 0.02, 0.27, "rocha", segs=14), 0)
    c.peca("chao", c.esfera((gx, 0.09, gz), 0.27, "vidro", segs=12, aneis=6, escala=(1, 1.0, 1)), 0.008)
    gpl = c.grupo("broto", pivo=(gx, 0.1, gz))
    c.peca(gpl, c.tubo([(gx, 0.1, gz), (gx + 0.02, 0.2, gz), (gx, 0.3, gz)], 0.012, segs=5, linhas="verde"), 0.004)
    for s_ in (-1, 1):
        c.peca(gpl, c.esfera((gx + s_ * 0.07, 0.22, gz), 0.055, "verde", segs=6, aneis=4, escala=(1, 0.4, 0.8)), 0.004)
    c.chaves(gpl, "esc", "y", [(0, 0.7), (110, 1.12), (170, 1.12), (LOOP, 0.7)])
    gfl = c.grupo("flor_lunar", pivo=(gx, 0.31, gz))
    for i in range(6):
        a = 2 * math.pi * i / 6
        c.peca(gfl, c.esfera((gx + 0.04 * math.cos(a), 0.32, gz + 0.04 * math.sin(a)), 0.03, "laranja", segs=5, aneis=3), 0.003)
    c.peca(gfl, c.esfera((gx, 0.32, gz), 0.03, "ouro", segs=5, aneis=3), 0.003)
    anim_f(c, gfl, lambda q: {"py": 0.0 + 0.04 * (1 - math.cos(2 * math.pi * min(1, janela_t(q, 0, 110)))) * 0 +
                              (lerp(-0.075, 0.0, smooth(janela_t(q, 0, 110))) if q < 170 else lerp(0.0, -0.075, smooth(janela_t(q, 170, LOOP))))
                              + 0.075 * 0,
                              "s": 1.0}, passo=2)

    # ============================================================ equipamentos: caixa de amostras, tripé com câmera, tanques
    sx_, sz_ = -1.55, -0.35
    g = c.grupo("equip")
    c.peca(g, c.caixa((sx_, 0.14, sz_), (0.44, 0.28, 0.30), "grafite", chanfro=0.02), 0.010)
    c.peca(g, c.caixa((sx_, 0.29, sz_), (0.46, 0.03, 0.32), "laranja"), 0.005)
    c.peca(g, c.tinta([(sx_ - 0.1, 0.18, sz_ + 0.151), (sx_ + 0.1, 0.18, sz_ + 0.151)], 0.02, linha="laranja"), 0)
    c.peca(g, c.cilindro((sx_ + 0.42, 0.0, sz_ + 0.05), 0.46, 0.08, "branco", segs=8), 0.008)
    c.peca(g, c.cilindro((sx_ + 0.55, 0.0, sz_ - 0.04), 0.42, 0.075, "azul", segs=8), 0.008)
    c.peca(g, c.cilindro((sx_ + 0.42, 0.44, sz_ + 0.05), 0.06, 0.035, "metal", segs=6), 0.004)
    gl1 = c.grupo("led_caixa", pivo=(sx_ + 0.15, 0.31, sz_ + 0.1))
    c.peca(gl1, c.esfera((sx_ + 0.15, 0.315, sz_ + 0.1), 0.02, "verde_luz", segs=5, aneis=3), 0, luz=True)
    c.piscar(gl1, [(a, a + 20) for a in range(0, LOOP, 40)])
    tx2, tz2 = 0.95, 0.15
    for k in range(3):
        a = 2 * math.pi * k / 3
        c.peca(g, c.tubo([(tx2, 0.5, tz2), (tx2 + 0.2 * math.cos(a), 0.0, tz2 + 0.2 * math.sin(a))], 0.012, segs=4, linhas="grafite"), 0.003)
    c.peca(g, c.caixa((tx2, 0.56, tz2), (0.16, 0.12, 0.12), "branco", chanfro=0.015), 0.007)
    c.peca(g, c.cilindro((tx2 + 0.08, 0.56, tz2), 0.07, 0.045, "grafite", eixo="x", segs=8), 0.004)
    gl2 = c.grupo("led_camera", pivo=(tx2 - 0.05, 0.63, tz2 + 0.06))
    c.peca(gl2, c.esfera((tx2 - 0.05, 0.63, tz2 + 0.06), 0.018, "vermelho_luz", segs=5, aneis=3), 0, luz=True)
    c.piscar(gl2, [(a, a + 12) for a in range(0, LOOP, 48)])

    # ============================================================ rover que cruza na frente
    rv_y = 0.0
    g = c.grupo("rover", pivo=(0, 0, 1.4))
    c.peca(g, c.caixa((0, 0.16, 1.4), (0.46, 0.09, 0.26), "branco", chanfro=0.02), 0.008)
    c.peca(g, c.caixa((-0.05, 0.26, 1.4), (0.24, 0.12, 0.2), "ouro", chanfro=0.02), 0.007)
    c.peca(g, c.tubo([(0.18, 0.2, 1.4), (0.24, 0.45, 1.4), (0.25, 0.62, 1.4)], 0.012, segs=4, linhas="metal"), 0.004)
    c.peca(g, c.cilindro((0.25, 0.60, 1.4), 0.03, 0.07, "branco", r_topo=0.02, segs=8, eixo=(0.3, 0.1, 1)), 0.005)
    c.peca(g, c.caixa((-0.2, 0.34, 1.4), (0.13, 0.04, 0.12), "painel"), 0.005)
    c.peca(g, c.esfera((-0.2, 0.37, 1.34), 0.014, "vermelho_luz", segs=4, aneis=3), 0, luz=True)
    for ax_, nm in ((-0.17, "rover_rodas_t"), (0.17, "rover_rodas_f")):
        gw = c.grupo(nm, pivo=(ax_, 0.09, 1.4), pai="rover")
        for zz in (-0.16, 0.16):
            c.peca(gw, c.cilindro((ax_, 0.09, 1.4 + zz - 0.03), 0.06, 0.09, "grafite", eixo="z", segs=10), 0.007)
            c.peca(gw, c.cilindro((ax_, 0.09, 1.4 + zz + (0.032 if zz > 0 else -0.032)), 0.004, 0.055, "metal", eixo="z", segs=6), 0)
        c.peca("rover", c.tubo([(ax_, 0.09, 1.24), (ax_, 0.09, 1.56)], 0.01, segs=4, linhas="metal"), 0.003)
        c.girar(gw, "z", -14)
    deslizar(c, g, -3.6, 3.6, fase=0.55)

    # ============================================================ foguete distante que decola (evento)
    dx0, dz0 = -4.1, -3.2
    g = c.grupo("foguete_dist", pivo=(dx0, 0.0, dz0))
    c.peca(g, c.cilindro((dx0, 0.0, dz0), 0.7, 0.12, "branco", r_topo=0.1, segs=10), 0.008)
    c.peca(g, c.cilindro((dx0, 0.7, dz0), 0.22, 0.1, "laranja", r_topo=0.0, segs=10), 0.008)
    for s_ in (-1, 1):
        c.peca(g, c.extrudar([(0, 0), (0.12, -0.0), (0, 0.22)], 0.03, "laranja", origem=(dx0 + s_ * 0.1, 0.02, dz0)) if s_ > 0 else
               c.extrudar([(0, 0), (-0.12, 0.0), (0, 0.22)][::-1], 0.03, "laranja", origem=(dx0 - 0.1, 0.02, dz0)), 0.006)
    c.peca(g, c.cilindro((dx0, 0.45, dz0 + 0.1), 0.02, 0.035, "vidro", eixo="z", segs=8), 0.004)
    gfl = c.grupo("foguete_dist_chama", pivo=(dx0, 0.0, dz0), pai="foguete_dist")
    c.peca(gfl, c.cilindro((dx0, -0.4, dz0), 0.4, 0.0, "sol_raio", r_topo=0.08, segs=8) if False else
           c.cilindro((dx0, -0.38, dz0), 0.4, 0.001, "sol_raio", r_topo=0.085, segs=8), 0, luz=True)
    c.peca(gfl, c.cilindro((dx0, -0.2, dz0), 0.22, 0.001, "vermelho_luz", r_topo=0.05, segs=8), 0, luz=True)
    c.peca("chao", c.cilindro((dx0, 0.0, dz0), 0.05, 0.3, "rocha", segs=10), 0.006)

    def f_decola(q):
        if q < 120:
            return {"py": 0.0, "px": 0.0, "s": 1.0}
        if q < 150:
            u = janela_t(q, 120, 150)
            return {"py": 0.01 * math.sin(q * 3.0), "px": 0.006 * math.sin(q * 5.0), "s": 1.0}
        if q < 215:
            u = janela_t(q, 150, 215)
            return {"py": 8.0 * u * u, "px": 0.4 * u, "s": lerp(1.0, 0.45, u)}
        return {"py": 0.0, "px": 0.0, "s": 0.001 if q < 232 else lerp(0.001, 1.0, janela_t(q, 232, 238)) if q < 238 else 1.0}
    anim_f(c, g, f_decola, passo=1)
    anim_f(c, gfl, lambda q: {"sy": 0.001 if (q < 128 or q > 218) else (0.5 + 0.5 * abs(math.sin(q * 2.0)) if q >= 150 else 0.25 + 0.2 * math.sin(q * 3.0)),
                              "sx": 1.0, "sz": 1.0}, passo=1)
    fumaca(c, "fumaca_decolagem", (dx0, 0.1, dz0 + 0.1), "branco", n=2, alt=0.5, raio=0.12, deriva=0.1)

    # ============================================================ âncoras
    c.ancora("parede", (-1.9, 2.5, bz + 0.2), 0.5) if False else c.ancora("parede", (bx + 0.2, 1.75, bz + 0.1), 0.55)
    c.ancora("teto", (0.0, 2.7, -3.0), 3.4)
    c.ancora("chao_e", (-2.0, 0.0, 0.95), 0.85)
    c.ancora("chao_d", (2.6, 0.0, 0.7), 0.85)
    c.ancora("mesa", (sx_, 0.31, sz_), 0.4)
    c.ancora("porta", (ax, 0.55, bz + 1.03), 0.4)


def main():
    a = args_padrao("lazer_cachorro_astronauta")
    c = Cena("lazer_cachorro_astronauta", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
