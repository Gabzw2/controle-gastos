#!/usr/bin/env python3
"""Lazer do PATO PIRATA: convés de um navio pirata em alto-mar.

Mastro com vela inflando e cordame, bandeira de caveira tremulando, timão girando, baú do tesouro que abre e solta
brilhos (evento), canhão que dispara com recuo, fumaça e clarão (evento), papagaio no corrimão, gaivotas, mar com
ondas e o horizonte balançando com o navio, ilha com palmeira, navio fantasma/mercante cruzando ao longe, lampião
balançando, barris, âncora, bússola e garrafas. Dia, pôr do sol e noite de lua cheia.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pato_pirata.py -o /tmp/cenarios/lazer_pato_pirata.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, args_padrao, lerp, plano, tons  # noqa: E402
from _pato_comum import (CenaLeve, bandeira, brilho_estrela, estrela, estrelas_piscando, exportar,  # noqa: E402
                              nuvem_deriva, pisca_estrela, pulso, subir)

PALETA = {
    "madeira": tons("B57C46", 0.18, 0.34, 0.15),
    "madeira_esc": tons("6E4527", 0.2, 0.36, 0.10),
    "madeira_claro": tons("D6A56A", 0.16, 0.30, 0.20),
    "corda": tons("DCC48C", 0.18, 0.34, 0.15),
    "vela": tons("F3E7C6", 0.14, 0.28, 0.0),
    "remendo": tons("C99E66", 0.16, 0.3, 0.0),
    "mar": tons("2E8EC4", 0.14, 0.28, 0.25),
    "mar_esc": tons("236F9E", 0.14, 0.28, 0.0),
    "espuma": tons("F4FBFF", 0.1, 0.2, 0.0),
    "ceu_dia": plano("8ED2F7"),
    "ceu_tarde": plano("F59C5C"),
    "ceu_tarde2": plano("FFD48A"),
    "ceu_noite": plano("111B4A"),
    "sol": plano("FFE27A"),
    "sol_t": plano("FF8F45"),
    "lua": plano("FFF6D2"),
    "nuvem": plano("FFFFFF"),
    "nuvem_t": plano("FFD7B3"),
    "ouro": tons("F4C23C", 0.18, 0.34, 0.45),
    "preta": tons("2A2833", 0.2, 0.4, 0.2),
    "osso": tons("F5F0DC", 0.1, 0.22, 0.0),
    "metal": tons("4E5565", 0.2, 0.36, 0.35),
    "vermelho": tons("CB3A40", 0.18, 0.34, 0.25),
    "azul": tons("3F7CC4", 0.18, 0.34, 0.22),
    "verde": tons("45AD5E", 0.18, 0.34, 0.25),
    "amarelo": tons("FFD43A", 0.16, 0.3, 0.3),
    "ilha": tons("EAD28C", 0.14, 0.28, 0.1),
    "branco": tons("F5F8FF", 0.1, 0.2, 0.0),
}

ZR = -1.55  # corrimão do fundo


def construir(c):
    rnd = random.Random(8)
    # ================================================== céu (3 períodos)
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 5.0, -11.0), (50, 16, 0.2), ceu), 0, luz=True)
    c.peca("ceu_tarde", c.caixa((0, 1.4, -10.85), (50, 2.6, 0.2), "ceu_tarde2"), 0, luz=True)
    c.peca("ceu_tarde", c.caixa((0, 2.4, -10.8), (50, 0.9, 0.2), "ceu_tarde2"), 0, luz=True)
    g = c.grupo("sol_dia", pivo=(2.4, 3.6, -10.5), periodo="dia")
    c.peca(g, c.cilindro((2.4, 3.6, -10.55), 0.1, 0.8, "sol", eixo="z", segs=24), 0, luz=True)
    g = c.grupo("raios_dia", pivo=(2.4, 3.6, -10.45), pai="sol_dia")
    raios = [c.extrudar([(-0.08, 0), (0.08, 0), (0.0, 0.34)], 0.04, "sol", origem=(2.4 + math.sin(math.radians(k * 30)) * 1.1,
                                                                                    3.6 + math.cos(math.radians(k * 30)) * 1.1, -10.45),
                        rot=(0, 0, -k * 30)) for k in range(12)]
    c.peca(g, c.juntar_obs(raios), 0, luz=True)
    c.girar(g, "z", -1)
    g = c.grupo("sol_tarde", pivo=(-1.2, 1.5, -10.5), periodo="tarde")
    c.peca(g, c.cilindro((-1.2, 1.5, -10.55), 0.1, 1.2, "sol_t", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.06, ciclos=1)
    c.peca("ceu_noite", c.cilindro((-2.2, 4.0, -10.5), 0.1, 0.7, "lua", eixo="z", segs=24), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((-1.95, 4.15, -10.4), 0.1, 0.58, "ceu_noite", eixo="z", segs=24), 0, luz=True)
    pts = [(rnd.uniform(-11, 11), rnd.uniform(2.0, 7.0)) for _ in range(34)]
    estrelas_piscando(c, "est", pts, -10.6, "lua", s=0.08, periodo="noite", grupos=3)
    for k, (y, esc, fase, per, lin) in enumerate([(4.2, 1.2, 0.05, "dia", "nuvem"), (3.2, 1.4, 0.55, "dia", "nuvem"),
                                                  (4.8, 1.0, 0.8, "dia", "nuvem"), (3.6, 1.2, 0.2, "tarde", "nuvem_t"),
                                                  (2.8, 1.5, 0.65, "tarde", "nuvem_t")]):
        nuvem_deriva(c, f"nuvem_{per}{k}", 0, y, -10.0, esc, lin, fase, largura=26, periodo=per)
    # gaivotas cruzando (dia e tarde)
    for k, (y, fase) in enumerate([(3.0, 0.2), (3.5, 0.28)]):
        for per in ("dia", "tarde"):
            gb = c.grupo(f"gaivota{k}_{per}", pivo=(0, y, -6.0), periodo=per)
            c.peca(gb, c.esfera((0, y, -6.0), 0.09, "branco", segs=6, aneis=4, escala=(1.4, 0.8, 0.8)), 0, luz=True)
            for lado in (-1, 1):
                ga = c.grupo(f"gaivota{k}_{per}_a{lado}", pivo=(0, y, -6.0), pai=gb)
                p_ = [(lado * 0.03, y, -6.0), (lado * 0.2, y + 0.08, -6.0), (lado * 0.42, y - 0.02, -6.0), (lado * 0.12, y - 0.07, -6.0)]
                c.peca(ga, c.poligonos([p_ if lado > 0 else p_[::-1]], "branco"), 0, luz=True)
                c.oscilar(ga, "rot", "z", 24 * lado, ciclos=8, fase=k * 0.2)
            xa = lerp(-9, 9, fase)
            q0 = int(round(LOOP * (1 - fase)))
            c.chaves_multi(gb, {("pos", "x"): [(0, xa), (q0 - 1, 9), (q0, -9), (LOOP, xa)],
                                ("pos", "y"): [(0, 0), (60, 0.25), (120, 0), (180, 0.25), (LOOP, 0)]}, interp="LINEAR")

    # ================================================== mar (balança com o navio) + ilha + navio distante
    g = c.grupo("mar", pivo=(0, 0.2, -4.0))
    c.peca(g, c.caixa((0, -0.3, -6.5), (60, 0.6, 9.5), "mar"), 0, plano=True)
    c.peca(g, c.caixa((0, -0.25, -3.0), (60, 0.5, 3.0), "mar_esc"), 0, plano=True)
    c.oscilar(g, "rot", "z", 1.4, ciclos=1)
    for r, (z, n, ph, lin) in enumerate([(-2.3, 8, 0.0, "espuma"), (-3.2, 9, 0.3, "espuma"), (-4.6, 10, 0.6, "espuma"),
                                          (-6.5, 10, 0.1, "espuma")]):
        gg = c.grupo(f"ondas{r}", pivo=(0, -0.0, z), pai="mar")
        polis = []
        for i in range(n):
            x = -8.0 + (i + 0.5) * 16.0 / n
            w = 0.38 + 0.05 * r
            polis.append([(x + w, -0.0, z), (x + w * 0.5, 0.0, z + 0.08), (x - w * 0.5, 0.0, z + 0.08), (x - w, 0.0, z),
                          (x - w * 0.5, 0.0, z - 0.03), (x + w * 0.5, 0.0, z - 0.03)])
        c.peca(gg, c.poligonos(polis, lin), 0)
        c.oscilar(gg, "pos", "x", 0.25, ciclos=1, fase=ph)
    # ilha com palmeira
    ix, iz = 3.3, -6.5
    gg = c.grupo("ilha", pivo=(ix, 0, iz), pai="mar")
    c.peca(gg, c.cilindro((ix, -0.1, iz), 0.4, 1.3, "ilha", r_topo=0.6, segs=10), 0.01)
    for k, (dx, h) in enumerate(((-0.15, 1.3), (0.25, 1.0))):
        c.peca(gg, c.tubo([(ix + dx, 0.3, iz), (ix + dx + 0.12, 0.3 + h * 0.5, iz), (ix + dx + 0.05, 0.3 + h, iz)], [0.06, 0.05, 0.035],
                          segs=5, linhas="madeira_esc"), 0.008)
        fol = [c.esfera((ix + dx + 0.05 + math.cos(a) * 0.35, 0.3 + h - 0.03 * (j % 2), iz + math.sin(a) * 0.3), 0.2, "verde", segs=5, aneis=3,
                        escala=(1.6, 0.3, 0.7)) for j, a in enumerate([0.2, 1.4, 2.6, 3.8, 5.0])]
        c.peca(gg, c.juntar_obs(fol), 0.006)
    # navio ao longe cruzando
    gg = c.grupo("navio_longe", pivo=(0, 0.0, -8.0), pai="mar")
    casco = c.extrudar([(-0.5, 0.0), (0.5, 0.0), (0.62, 0.22), (-0.62, 0.22)], 0.2, "madeira_esc", origem=(0, 0.0, -8.0))
    c.peca(gg, casco, 0.01)
    c.peca(gg, c.cilindro((0.0, 0.2, -8.0), 0.9, 0.03, "madeira_esc", segs=4), 0.004)
    c.peca(gg, c.poligonos([[(-0.3, 0.45, -7.88), (0.3, 0.45, -7.88), (0.3, 1.0, -7.88), (-0.3, 1.0, -7.88)][::-1]], "vela"), 0.0)
    c.peca(gg, c.poligonos([[(-0.3, 0.45, -7.88), (0.3, 0.45, -7.88), (0.3, 1.0, -7.88), (-0.3, 1.0, -7.88)]], "vela"), 0.0)
    c.chaves(gg, "pos", "x", [(0, -6.0), (LOOP, 2.0)], interp="LINEAR")

    # ================================================== convés e corrimão
    g = c.grupo("conves")
    c.peca(g, c.caixa((0, -0.05, 0.3), (8.8, 0.1, 3.8), "madeira"), 0, plano=True)
    for i in range(-16, 17):
        x = i * 0.27
        c.peca(g, c.tinta([(x, 0.0, ZR), (x, 0.0, 2.2)], 0.012, normal=(0, 1, 0), linha="madeira_esc"), 0)
    for k, z in enumerate([-1.1, -0.45, 0.2, 0.85, 1.5]):
        for i in range(-16, 16):
            x = i * 0.27 + (0.135 if k % 2 else 0)
            if (i * 5 + k * 3) % 7 == 0:
                c.peca(g, c.tinta([(x, 0.0, z), (x + 0.27, 0.0, z)], 0.010, normal=(0, 1, 0), linha="madeira_esc"), 0)
    # escotilha com grade
    c.peca(g, c.caixa((-0.2, 0.025, 1.7), (0.7, 0.05, 0.45), "madeira_claro"), 0.007, plano=True)
    for k in range(5):
        c.peca(g, c.tinta([(-0.5 + k * 0.15, 0.052, 1.5), (-0.5 + k * 0.15, 0.052, 1.9)], 0.02, normal=(0, 1, 0), linha="madeira_esc"), 0)
    # corrimão de trás
    c.peca(g, c.caixa((0, 0.27, ZR), (8.8, 0.5, 0.1), "madeira_claro"), 0.01, plano=True)
    c.peca(g, c.caixa((0, 0.56, ZR), (8.8, 0.07, 0.18), "madeira_esc"), 0.008, plano=True)
    for i in range(-8, 9):
        c.peca(g, c.tinta([(i * 0.55, 0.05, ZR + 0.052), (i * 0.55, 0.5, ZR + 0.052)], 0.012, linha="madeira_esc"), 0)
    c.peca(g, c.juntar_obs([c.cilindro((x, 0.0, ZR + 0.08), 0.8, 0.05, "madeira_esc", segs=5) for x in (-3.6, -1.8, 0.0, 1.8, 3.6)]), 0.007)
    c.peca(g, c.tubo([(x, 0.73 - (0.05 if k % 2 else 0.0), ZR + 0.08) for k, x in enumerate([-3.6, -2.7, -1.8, -0.9, 0.0, 0.9, 1.8, 2.7, 3.6])],
                     0.014, segs=4, linhas="corda"), 0.003)
    c.ancora("teto", (0.0, 2.75, ZR - 0.3), 3.4)

    # ================================================== mastro, vela inflando, cordame
    mx_, mz_ = -2.05, -0.85
    g = c.grupo("mastro")
    c.peca(g, c.cilindro((mx_, 0.0, mz_), 3.6, 0.13, "madeira_esc", segs=8, r_topo=0.1), 0.012)
    c.peca(g, c.cilindro((mx_, 0.0, mz_), 0.18, 0.22, "madeira_claro", segs=8), 0.008)
    c.peca(g, c.cilindro((mx_ - 1.55, 2.6, mz_), 3.1, 0.06, "madeira_esc", segs=6, eixo="x"), 0.008)
    for sx in (-1.55, 1.55):
        c.peca(g, c.esfera((mx_ + sx, 2.6, mz_), 0.07, "madeira_esc", segs=5, aneis=3), 0.004)
    # enxárcias (cordas até o corrimão) + degraus de corda
    for sx in (-1.2, 1.0):
        c.peca(g, c.tubo([(mx_, 2.3, mz_), (mx_ + sx, 0.58, ZR + 0.02)], 0.012, segs=4, linhas="corda"), 0.003)
        for t in (0.15, 0.3, 0.45, 0.6, 0.75):
            xa = lerp(mx_, mx_ + sx, t)
            c.peca(g, c.tubo([(xa - 0.1, lerp(2.3, 0.58, t), lerp(mz_, ZR, t)), (xa + 0.1, lerp(2.3, 0.58, t), lerp(mz_, ZR, t))], 0.008,
                             segs=3, linhas="corda"), 0.0)
    c.peca(g, c.tubo([(mx_, 2.5, mz_), (mx_ + 3.2, 0.7, ZR + 0.5), (mx_ + 3.9, 0.6, ZR + 0.4)][:2], 0.012, segs=4, linhas="corda"), 0.003)
    # vela (folha curva) em grupo próprio: infla
    gv = c.grupo("vela", pivo=(mx_, 2.55, mz_ + 0.05))
    larg, alto = 2.5, 1.45

    def vela_fn(s, t):
        x = mx_ + (s - 0.5) * larg
        y = 2.55 - t * alto
        z = mz_ + 0.12 + 0.34 * math.sin(math.pi * s) * math.sin(math.pi * (0.15 + 0.85 * t) * 0.9) + 0.0
        return (x, y + 0.08 * math.sin(math.pi * s) * t, z)
    c.peca(gv, c.solidify(c.folha(vela_fn, 8, 6, "vela"), 0.02), 0.01)
    gp = [c.caixa((mx_ - 0.5, 1.9, mz_ + 0.43), (0.5, 0.45, 0.01), "remendo", rot=(0, 0, 6)),
          c.caixa((mx_ + 0.6, 1.5, mz_ + 0.46), (0.4, 0.35, 0.01), "remendo", rot=(0, 0, -5))]
    c.peca(gv, c.juntar_obs(gp), 0.0)
    c.chaves(gv, "esc", "z", [(0, 0.8), (60, 1.15), (120, 0.85), (180, 1.2), (LOOP, 0.8)])
    # lampião pendurado balançando
    gg = c.grupo("lampiao", pivo=(mx_ + 0.9, 1.9, mz_ + 0.1))
    c.peca(gg, c.tubo([(mx_ + 0.9, 1.9, mz_ + 0.1), (mx_ + 0.9, 1.62, mz_ + 0.1)], 0.008, segs=3, linhas="corda"), 0.0)
    c.peca(gg, c.cilindro((mx_ + 0.9, 1.45, mz_ + 0.1), 0.18, 0.07, "metal", segs=6), 0.006)
    c.peca(gg, c.esfera((mx_ + 0.9, 1.54, mz_ + 0.1), 0.055, "sol", segs=6, aneis=4), 0, luz=True)
    c.oscilar(gg, "rot", "z", 7, ciclos=1)

    # ================================================== timão (direita)
    wx, wz = 2.15, -0.75
    g = c.grupo("timao_base")
    c.peca(g, c.caixa((wx, 0.3, wz), (0.5, 0.6, 0.4), "madeira_esc"), 0.01, plano=True)
    c.peca(g, c.caixa((wx, 0.62, wz), (0.58, 0.05, 0.48), "madeira_claro"), 0.007)
    gw = c.grupo("timao", pivo=(wx, 1.0, wz + 0.26))
    c.peca(gw, c.toro((wx, 1.0, wz + 0.26), 0.36, 0.035, "madeira_claro", segs=18, segs_tubo=5, rot=(90, 0, 0)), 0.008)
    c.peca(gw, c.toro((wx, 1.0, wz + 0.26), 0.2, 0.02, "madeira_esc", segs=14, segs_tubo=4, rot=(90, 0, 0)), 0.004)
    rad = [c.cilindro((wx, 1.0, wz + 0.26), 0.8 * 0.0 + 0.72, 0.02, "madeira_esc", segs=4, eixo=(math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
           for a in range(0, 180, 45)]
    c.peca(gw, c.juntar_obs(rad), 0.0)
    for a in range(0, 360, 45):
        c.peca(gw, c.cilindro((wx + 0.36 * math.sin(math.radians(a)), 1.0 + 0.36 * math.cos(math.radians(a)), wz + 0.26), 0.12, 0.03,
                              "madeira_claro", segs=5, eixo=(math.sin(math.radians(a)), math.cos(math.radians(a)), 0)), 0.0)
    c.peca(gw, c.cilindro((wx, 1.0, wz + 0.2), 0.1, 0.06, "ouro", segs=8, eixo="z"), 0.005)
    c.chaves(gw, "rot", "z", [(0, 0), (50, 60), (110, -40), (170, 70), (LOOP, 0)])
    c.peca(g, c.cilindro((wx, 0.9, wz + 0.1), 0.2, 0.05, "madeira_esc", segs=6, eixo="z"), 0.005)
    c.ancora("chao_d", (2.9, 0.0, 0.8), 0.85)

    # ================================================== bandeira jolly roger (esquerda do mastro? direita, no corrimão)
    fx_, fz_ = 3.35, -1.45
    c.peca("conves", c.cilindro((fx_, 0.0, fz_), 2.5, 0.045, "madeira_esc", segs=6), 0.008)
    c.peca("conves", c.esfera((fx_, 2.52, fz_), 0.06, "ouro", segs=6, aneis=4), 0.004)
    ult = bandeira(c, "bandeira", (fx_, 2.1, fz_), 1.2, 0.66, "preta", None, segs=3, direcao=-1, amp=14, ciclos=2)
    # caveira e ossos na seção do meio (grupo bandeira1)
    skx, sky, skz = fx_ - 0.6, 2.1, fz_ + 0.02
    cav = [c.cilindro((skx, sky + 0.05, skz), 0.01, 0.1, "osso", segs=10, eixo="z"),
           c.caixa((skx, sky - 0.09, skz + 0.005), (0.11, 0.07, 0.01), "osso")]
    c.peca("bandeira1", c.juntar_obs(cav), 0.0)
    c.peca("bandeira1", c.juntar_obs([c.cilindro((skx + dx, sky + 0.06, skz + 0.012), 0.008, 0.025, "preta", segs=6, eixo="z") for dx in (-0.04, 0.04)]), 0)
    c.peca("bandeira1", c.tinta([(skx - 0.04, sky - 0.1, skz + 0.012), (skx - 0.04, sky - 0.14, skz + 0.012), (skx + 0.04, sky - 0.14, skz + 0.012),
                                  (skx + 0.04, sky - 0.1, skz + 0.012)], 0.01, linha="preta", afasta=0.0), 0)
    for sg in (-1, 1):
        c.peca("bandeira1", c.caixa((skx, sky - 0.1, skz - 0.002), (0.32, 0.035, 0.008), "osso", rot=(0, 0, sg * 28)), 0.0)

    # ================================================== canhão que dispara (evento)
    cnx, cnz, cy = -0.95, -1.0, 0.64
    g = c.grupo("canhao_base")

    def carro(x):
        c.peca(g, c.caixa((x, 0.27, cnz + 0.05), (0.34, 0.34, 0.66), "madeira_esc"), 0.01, plano=True)
        for sx in (-1, 1):
            for zz in (0.15, -0.15):
                c.peca(g, c.cilindro((x + sx * 0.2, 0.11, cnz + 0.05 + zz), 0.05, 0.11, "madeira_esc", segs=8, eixo="x"), 0.006)
    carro(cnx)
    carro(1.55)
    gc = c.grupo("canhao", pivo=(cnx, cy, cnz))
    c.peca(gc, c.cilindro((cnx, cy, cnz + 0.4), 0.95, 0.12, "metal", r_topo=0.09, segs=10, eixo=(0, 0, -1)), 0.01)
    c.peca(gc, c.cilindro((cnx, cy, cnz - 0.55), 0.05, 0.11, "metal", segs=10, eixo=(0, 0, -1)), 0.006)
    c.peca(gc, c.esfera((cnx, cy, cnz + 0.45), 0.07, "metal", segs=7, aneis=5), 0.006)
    c.chaves(gc, "pos", "z", [(0, 0), (200, 0), (205, 0.2), (LOOP, 0.0)])
    c.peca(g, c.cilindro((1.55, 0.64, cnz + 0.4), 0.95, 0.12, "metal", r_topo=0.09, segs=10, eixo=(0, 0, -1)), 0.01)
    gg = c.grupo("fumaca_canhao", pivo=(cnx, cy, cnz - 0.65))
    c.peca(gg, c.juntar_obs([c.esfera((cnx + dx, cy + dy, cnz - 0.67), r, "branco", segs=6, aneis=4)
                             for dx, dy, r in ((0, 0, 0.14), (0.12, 0.05, 0.1), (-0.1, 0.08, 0.11))]), 0.0)
    c.chaves_multi(gg, {("esc", "xyz"): [(0, 0.01), (201, 0.01), (203, 0.6), (216, 1.8), (230, 2.4), (232, 0.01), (LOOP, 0.01)],
                        ("pos", "y"): [(0, 0), (201, 0), (232, 0.5), (LOOP, 0.5)],
                        ("pos", "z"): [(0, 0), (201, 0), (232, -0.5), (LOOP, -0.5)]}, interp="LINEAR")
    brilho_estrela(c, "clarao_canhao", (cnx, cy, cnz - 0.68), 0.3, "sol", 200, dur=8, rot=45)
    c.peca(g, c.juntar_obs([c.esfera((cnx + 0.55 + dx, 0.07 + dy, cnz + 0.55 + dz), 0.065, "metal", segs=6, aneis=4)
                            for dx, dy, dz in ((0, 0, 0), (0.14, 0, 0), (0.07, 0.12, 0.03), (0.07, 0, 0.12))]), 0.005)

    # ================================================== baú do tesouro (frente, direita): abre e brilha (evento)
    def bau(bx, bz, ry, e):
        g = c.grupo("bau")
        c.peca(g, c.caixa((bx, 0.17 * e, bz), (0.62 * e, 0.34 * e, 0.4 * e), "madeira", rot=(0, ry, 0)), 0.012, plano=True)
        cr, sr = math.cos(math.radians(ry)), math.sin(math.radians(ry))
        for dx in (-0.2, 0.2):
            c.peca(g, c.caixa((bx + dx * e * cr, 0.17 * e, bz - dx * e * sr), (0.06 * e, 0.36 * e, 0.42 * e), "ouro", rot=(0, ry, 0)), 0.005, plano=True)
        gold = [c.esfera((bx + dx * e * cr, 0.35 * e + dy, bz - dx * e * sr), 0.06 * e, "ouro", segs=6, aneis=4, escala=(1, 0.5, 1))
                for dx, dy in ((-0.15, 0.0), (0.0, 0.03), (0.15, 0.0), (-0.05, 0.05), (0.1, 0.05))]
        c.peca(g, c.juntar_obs(gold), 0.0)
        gl = c.grupo("bau_tampa", pivo=(bx, 0.34 * e, bz - 0.19 * e))
        tampa = c.cilindro((bx - 0.31 * e, 0.34 * e, bz), 0.62 * e, 0.2 * e, "madeira", segs=10, eixo="x")
        c.mover(tampa, rot=(0, ry, 0), pivo=(bx, 0.34 * e, bz))
        c.peca(gl, tampa, 0.012)
        c.peca(gl, c.caixa((bx - 0.19 * e * sr, 0.34 * e, bz + 0.19 * e * cr), (0.1 * e, 0.1 * e, 0.03), "ouro", rot=(0, ry, 0)), 0.005)
        c.chaves(gl, "rot", "x", [(0, 0), (60, 0), (80, -110), (150, -110), (170, 0), (LOOP, 0)])
        gg = c.grupo("bau_brilho", pivo=(bx, 0.4 * e, bz))
        c.peca(gg, c.cilindro((bx, 0.37 * e, bz), 0.008, 0.2 * e, "sol", segs=10), 0, luz=True)
        c.chaves(gg, "esc", "xyz", [(0, 0.01), (78, 0.01), (86, 1.0), (150, 1.0), (160, 0.01), (LOOP, 0.01)], interp="LINEAR")
        for j, (dx, off) in enumerate(((-0.1, 84), (0.12, 96), (0.0, 108), (0.2, 120))):
            brilho_estrela(c, f"bau_estrela{j}", (bx + dx * e, 0.55 * e + 0.1 * (j % 2), bz + 0.1), 0.1 + 0.02 * e, "sol", off, dur=22, rot=90)
        gm = c.grupo("bau_moeda", pivo=(bx, 0.4 * e, bz))
        c.peca(gm, c.cilindro((bx, 0.4 * e, bz - 0.02), 0.025, 0.06, "ouro", segs=10, eixo="z"), 0.005)
        c.chaves_multi(gm, {("pos", "y"): [(0, -0.1), (90, -0.1), (100, 0.6), (110, 0.0), (112, -0.1), (LOOP, -0.1)],
                            ("pos", "x"): [(0, 0), (90, 0), (110, 0.3), (LOOP, 0.3)],
                            ("rot", "y"): [(0, 0), (90, 0), (110, 540), (LOOP, 540)],
                            ("vis", "xyz"): [(0, 0), (90, 1), (111, 1), (113, 0), (LOOP, 0)]}, interp="LINEAR")
    bau(1.15, 0.05, -14, 0.55)

    # ================================================== papagaio no corrimão
    ppx, ppy, ppz = 1.15, 0.6, ZR + 0.02
    gg = c.grupo("papagaio", pivo=(ppx, ppy, ppz))
    pa = [c.esfera((ppx, ppy + 0.2, ppz), 0.1, "vermelho", segs=8, aneis=6, escala=(0.9, 1.3, 0.8)),
          c.esfera((ppx + 0.03, ppy + 0.42, ppz + 0.02), 0.075, "vermelho", segs=7, aneis=5),
          c.extrudar([(0, 0), (0.1, -0.12), (-0.1, -0.12)], 0.03, "azul", origem=(ppx, ppy + 0.0, ppz - 0.06), rot=(0, 0, 180)),
          c.esfera((ppx - 0.09, ppy + 0.22, ppz), 0.06, "azul", segs=6, aneis=4, escala=(0.5, 1.4, 0.7)),
          c.cilindro((ppx + 0.08, ppy + 0.4, ppz + 0.04), 0.07, 0.025, "amarelo", r_topo=0.003, segs=5, eixo=(1, -0.5, 0.3))]
    c.peca(gg, c.juntar_obs(pa), 0.007)
    c.peca(gg, c.juntar_obs([c.esfera((ppx + 0.05, ppy + 0.44, ppz + 0.075), 0.014, "branco", segs=5, aneis=3)]), 0)
    c.peca(gg, c.esfera((ppx + 0.055, ppy + 0.44, ppz + 0.088), 0.007, "preto", segs=4, aneis=3), 0)
    c.chaves_multi(gg, {("rot", "z"): [(0, 0), (40, 6), (80, -4), (120, 5), (160, -5), (200, 4), (LOOP, 0)],
                        ("rot", "y"): [(0, 0), (130, 0), (140, 30), (170, 30), (180, 0), (LOOP, 0)]})

    # ================================================== barris, caixotes, âncora, garrafas, bússola (esquerda/direita)
    g = c.grupo("tralhas")
    for k, (x, z, h) in enumerate(((-3.1, -0.2, 0.5), (-2.65, 0.05, 0.5), (-2.9, -0.2, 0.5))):
        yb = 0.0 if k < 2 else 0.5
        c.peca(g, c.cilindro((x, yb, z), h, 0.2, "madeira_claro", r_topo=0.2, segs=9), 0.01)
        c.peca(g, c.toro((x, yb + 0.12, z), 0.2, 0.014, "metal", segs=9, segs_tubo=3), 0.0)
        c.peca(g, c.toro((x, yb + h - 0.12, z), 0.2, 0.014, "metal", segs=9, segs_tubo=3), 0.0)
    c.peca(g, c.caixa((-3.4, 0.17, 0.7), (0.4, 0.34, 0.4), "madeira", rot=(0, 25, 0)), 0.01, plano=True)
    c.peca(g, c.tubo([(-3.0, 0.02, 0.9), (-3.0, 0.1, 1.0), (-3.1, 0.14, 0.95), (-3.15, 0.06, 0.85)], 0.025, segs=5, linhas="corda"), 0.004)
    c.ancora("chao_e", (-2.6, 0.0, 1.0), 0.85)
    c.ancora("mesa", (-2.9, 1.0, -0.2), 0.4)
    # âncora encostada no corrimão
    ax_ = 3.45
    c.peca(g, c.tubo([(ax_, 0.05, -1.0), (ax_, 0.6, -1.05)], 0.03, segs=5, linhas="metal"), 0.006)
    c.peca(g, c.toro((ax_, 0.7, -1.05), 0.07, 0.02, "metal", segs=8, segs_tubo=4, rot=(90, 0, 0)), 0.004)
    c.peca(g, c.tubo([(ax_ - 0.2, 0.18, -1.0), (ax_, 0.06, -1.0), (ax_ + 0.2, 0.18, -1.0)], 0.028, segs=5, linhas="metal"), 0.005)
    c.peca(g, c.caixa((ax_, 0.5, -1.05), (0.28, 0.035, 0.035), "metal"), 0.004)
    # garrafa com mensagem sobre o barril e luneta
    c.peca(g, c.cilindro((-3.1, 0.5, -0.2), 0.0, 0.0, "branco", segs=3) if False else
           c.cilindro((-3.1, 1.0, -0.2), 0.2, 0.05, "verde", segs=7, r_topo=0.03), 0.004)
    c.peca(g, c.tubo([(-2.75, 0.5, 0.05), (-2.6, 0.55, 0.12)], [0.035, 0.05], segs=6, linhas="ouro"), 0.004)
    # bússola/corda no chão
    c.peca(g, c.toro((0.15, 0.03, 1.9), 0.18, 0.03, "corda", segs=12, segs_tubo=4), 0.005)
    c.peca(g, c.toro((0.15, 0.06, 1.9), 0.12, 0.03, "corda", segs=10, segs_tubo=4), 0.004)
    c.ancora("parede", (0.0, 2.0, ZR - 0.2), 0.6) if False else c.ancora("parede", (-0.1, 2.2, mz_ + 0.5), 0.5)
    c.ancora("porta", (-2.05, 1.5, mz_ + 0.2), 0.4)


def main():
    a = args_padrao("lazer_pato_pirata")
    c = CenaLeve("lazer_pato_pirata", PALETA)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
