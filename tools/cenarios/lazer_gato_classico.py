#!/usr/bin/env python3
"""Lazer do GATO CLÁSSICO (laranja): a sala do gato.

Sofá com almofadas debaixo da janela (cortinas balançando, passarinho que pousa no peitoril, sol/lua/estrelas por
período, estrela cadente à noite), mancha de sol na sala com poeirinhas, aquário com peixes/bolhas/algas, torre
arranhador com bolinha pendurada, caixa de papelão com olhos que piscam, novelo que rola, ratinho de corda que
passa, relógio de gato com rabo-pêndulo e olhos que se mexem, cama de gato, tigelas, samambaia, abajur que acende
à noite, porta com portinhola de gato.

  /tmp/bvenv/bin/python tools/cenarios/lazer_gato_classico.py -o /tmp/cenarios/lazer_gato_classico.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _gato_comum import (diamante, estrela4, estrelas_piscando, nuvem, pisca_intervalos,  # noqa: E402
                             fumaca, vaga_lume, economizar, exportar)

PALETA = {
    "parede": tons("A5D8CE", 0.10, 0.22, 0.10),
    "lambri": tons("F6EBD2", 0.10, 0.22, 0.0),
    "rodape": tons("6B4B36", 0.20, 0.35, 0.15),
    "piso": tons("D29A5E", 0.14, 0.28, 0.12),
    "tapete": tons("F1E3C0", 0.12, 0.26, 0.0),
    "azul": tons("4C9CB8", 0.18, 0.34, 0.22),
    "madeira": tons("A8703E", 0.20, 0.36, 0.18),
    "sofa": tons("A56FB0", 0.18, 0.34, 0.20),
    "almof_a": tons("F2C23C", 0.16, 0.30, 0.22),
    "almof_b": tons("E2604F", 0.18, 0.34, 0.22),
    "metal": tons("9BA6B4", 0.20, 0.38, 0.35),
    "grafite": tons("424857", 0.20, 0.35, 0.18),
    "branco": tons("FAF6EE", 0.10, 0.22, 0.0),
    "ouro": tons("F4B93A", 0.18, 0.34, 0.35),
    "rosa": tons("F3A0B8", 0.14, 0.28, 0.22),
    "cafe": tons("6B3E26", 0.15, 0.30, 0.0),
    "planta": tons("4FAA5E", 0.20, 0.38, 0.22),
    "vaso": tons("DD7B4C", 0.18, 0.34, 0.20),
    "papelao": tons("C99A62", 0.16, 0.30, 0.16),
    "sisal": tons("D9BE86", 0.18, 0.32, 0.12),
    "agua": plano("56C3E6"),
    "areia": tons("EAD8A0", 0.14, 0.26, 0.0),
    "peixe": tons("FF8A2B", 0.16, 0.30, 0.25),
    "ceu_dia": plano("8CD3F5"),
    "nuvem": plano("FFFFFF"),
    "ceu_tarde": plano("F59A5B"),
    "ceu_noite": plano("1E2A5A"),
    "luz_amarela": plano("FFE27A"),
    "lua": plano("FFF6CF"),
    "mancha": plano("FFE58A"),
    "mancha_t": plano("FFB561"),
}

ZP = -1.60
JX, JY, JW, JH = -0.25, 1.78, 1.50, 1.08   # janela


def poli_chao(c, pts, y, linha):
    """Polígono horizontal virado para cima (pts = [(x,z)...])."""
    P = [(x, y, z) for x, z in pts]
    (ax, _, az), (bx, _, bz), (cx_, _, cz) = P[0], P[1], P[2]
    if (bz - az) * (cx_ - ax) - (bx - ax) * (cz - az) < 0:
        P = P[::-1]
    return c.poligonos([P], linha)


def peixe(c, nome, cx, cy, cz, t, linha, a, per=None):
    """Peixinho de perfil virado para +x. a = amplitude do passeio. Nada de rotações exóticas: vira 180 nas pontas."""
    g = c.grupo(nome, pivo=(cx, cy, cz), periodo=per)
    corpo = c.esfera((cx, cy, cz), t, linha, segs=10, aneis=6, escala=(1.5, 0.95, 0.55))
    cauda = c.extrudar([(0, 0), (-0.9 * t, 0.7 * t), (-0.7 * t, 0), (-0.9 * t, -0.7 * t)], 0.02, linha,
                       origem=(cx - 1.35 * t, cy, cz))
    dorsal = c.extrudar([(0, 0), (-0.7 * t, 0.7 * t), (-1.0 * t, 0)], 0.015, linha, origem=(cx + 0.2 * t, cy + 0.8 * t, cz))
    c.peca(g, c.juntar_obs([corpo, cauda, dorsal]), 0.004)
    c.peca(g, c.esfera((cx + 0.85 * t, cy + 0.2 * t, cz + 0.3 * t), 0.18 * t, "preto", segs=6, aneis=4), 0)
    c.peca(g, c.caixa((cx + 0.2 * t, cy, cz + 0.30 * t), (0.14 * t, 1.5 * t, 0.01), "branco"), 0)
    tr_x, tr_y, tr_r = [], [], []
    keys = [(0, -a, 0), (96, a, 0), (120, a, 180), (216, -a, 180), (LOOP, -a, 360)]
    for q, x, r in keys:
        tr_x.append((q, x)); tr_r.append((q, r))
    for q in range(0, LOOP + 1, 12):
        tr_y.append((q, 0.03 * math.sin(2 * math.pi * 2 * q / LOOP)))
    c.chaves_multi(g, {("pos", "x"): tr_x, ("rot", "y"): tr_r, ("pos", "y"): tr_y}, interp="BEZIER")
    return g


def passaro(c, per, ph):
    """Evento: passarinho chega voando, pousa no peitoril, bica o parapeito, e voa embora."""
    px, py, pz = JX - 0.10, JY - JH / 2 + 0.07, ZP + 0.21   # em cima do peitoril
    nome = f"passaro_{per}"
    g = c.grupo(nome, pivo=(px, py, pz), periodo=per)
    cor, barriga = "azul", "branco"
    c.peca(g, c.esfera((px, py + 0.08, pz), 0.075, cor, segs=10, aneis=6, escala=(1.15, 1.0, 0.9)), 0.005)
    c.peca(g, c.esfera((px - 0.02, py + 0.06, pz + 0.02), 0.055, barriga, segs=8, aneis=5, escala=(1.0, 0.9, 0.8)), 0)
    c.peca(g, c.esfera((px - 0.07, py + 0.15, pz), 0.05, cor, segs=8, aneis=5), 0.005)
    c.peca(g, c.cilindro((px - 0.115, py + 0.15, pz), 0.04, 0.018, "ouro", r_topo=0.002, eixo=(-1, -0.2, 0), segs=6), 0.003)
    c.peca(g, c.esfera((px - 0.09, py + 0.165, pz + 0.04), 0.011, "preto", segs=6, aneis=4), 0)
    c.peca(g, c.extrudar([(0, 0), (0.09, 0.015), (0.09, -0.02)], 0.012, cor, origem=(px + 0.07, py + 0.08, pz)), 0.004)
    for dx in (-0.015, 0.015):
        c.peca(g, c.cilindro((px + dx, py, pz), 0.025, 0.006, "ouro", segs=5), 0)
    # asa (filho) que bate
    ga = c.grupo(nome + "_asa", pivo=(px + 0.01, py + 0.11, pz + 0.045), pai=nome, periodo=per)
    asa = c.extrudar([(0, 0), (0.13, 0.05), (0.17, -0.01), (0.12, -0.05), (0.02, -0.04)], 0.012, "azul",
                     origem=(px + 0.01, py + 0.11, pz + 0.05))
    c.peca(ga, asa, 0.004)
    bat = []
    for q in range(30, 60, 4):
        bat += [(q, 55), (q + 2, -35)]
    for q in range(124, 152, 4):
        bat += [(q, 55), (q + 2, -35)]
    c.chaves(ga, "rot", "z", [(0, -8)] + [(q, v) for q, v in bat] + [(LOOP, -8)], interp="LINEAR")
    x0, y0 = 1.25, 0.55   # origem fora de cena (direita-cima)
    x1, y1 = -1.40, 0.75
    c.chaves_multi(g, {
        ("pos", "x"): [(0, x0), (30, x0), (60, 0), (120, 0), (150, x1), (LOOP, x1)],
        ("pos", "y"): [(0, y0), (30, y0), (48, 0.14), (60, 0), (70, 0.035), (76, 0), (120, 0), (132, 0.15), (150, y1),
                       (LOOP, y1)],
        ("rot", "x"): [(0, 0), (80, 0), (88, -28), (94, 0), (100, -28), (106, 0), (112, -28), (118, 0), (LOOP, 0)],
        ("vis", "xyz"): [(0, 0), (30, 1), (151, 0), (LOOP, 0)],
    }, interp="LINEAR")
    return g


def construir(c: Cena):
    # =================================================== sala (estática)
    g = c.grupo("sala")
    P = lambda ob, ct=0.0, **k: c.peca("sala", ob, ct, **k)  # noqa: E731
    P(c.caixa((0, -0.05, 0.3), (9.4, 0.1, 4.2), "piso"), plano=True)
    for i in range(-15, 16):
        P(c.tinta([(i * 0.3, 0, ZP), (i * 0.3, 0, 2.1)], 0.010, normal=(0, 1, 0)))
    for k, z in enumerate([-1.2, -0.6, 0.0, 0.6, 1.2, 1.8]):
        for i in range(-15, 15):
            if (i + k) % 3 == 0:
                x = i * 0.3 + (0.15 if k % 2 else 0)
                P(c.tinta([(x, 0, z), (x + 0.3, 0, z)], 0.008, normal=(0, 1, 0)))
    P(c.caixa((0, 1.95, ZP - 0.05), (9.4, 3.9, 0.1), "parede"), plano=True)
    for i in range(-9, 10):    # listras do papel de parede
        x = i * 0.5
        P(c.tinta([(x, 0.80, ZP + 0.003), (x, 3.7, ZP + 0.003)], 0.05, linha="lambri", afasta=0.003))
        for j in range(6):    # peixinhos estampados
            P(diamante(c, x + 0.25, 1.1 + j * 0.45, ZP + 0.006, 0.035, "lambri", 0.02))
    P(c.caixa((0, 0.36, ZP + 0.012), (9.4, 0.72, 0.05), "lambri"), plano=True)
    P(c.caixa((0, 0.745, ZP + 0.035), (9.4, 0.05, 0.08), "rodape", chanfro=0.01), 0.006)
    P(c.caixa((0, 0.05, ZP + 0.05), (9.4, 0.10, 0.07), "rodape", chanfro=0.01), 0.006)
    for i in range(-9, 10):
        x = i * 0.5 + 0.25
        P(c.tinta([(x - 0.18, 0.16, ZP + 0.04), (x + 0.18, 0.16, ZP + 0.04), (x + 0.18, 0.68, ZP + 0.04),
                   (x - 0.18, 0.68, ZP + 0.04)], 0.008, fechado=True, linha="metal"))
    for x, s in ((-4.5, 1), (4.5, -1)):
        P(c.caixa((x - 0.05 * s, 1.95, 0.3), (0.1, 3.9, 3.8), "parede"), plano=True)
        P(c.caixa((x + 0.02 * s, 0.36, 0.3), (0.04, 0.72, 3.8), "lambri"), plano=True)
    # tapete oval com patinhas
    tap = c.cilindro((0, 0.0, 0.05), 0.022, 1.32, "tapete", segs=44)
    c.mover(tap, escala=(1.0, 1.0, 0.62), pivo=(0, 0, 0.05))
    P(tap, 0.008)
    borda = c.toro((0, 0.024, 0.05), 1.18, 0.022, "azul", segs=44, segs_tubo=4)
    c.mover(borda, escala=(1, 1, 0.62), pivo=(0, 0, 0.05))
    P(borda)
    for sx in (-1, 1):
        px_, pz_ = sx * 0.98, 0.42
        P(c.cilindro((px_, 0.024, pz_), 0.004, 0.065, "azul", segs=12, eixo="y"))
        for dx, dz in ((-0.07, -0.08), (-0.025, -0.115), (0.025, -0.115), (0.07, -0.08)):
            P(c.cilindro((px_ + dx, 0.024, pz_ + dz), 0.004, 0.027, "azul", segs=8))

    # =================================================== sofá (centro, fundo)
    sx_, sz_ = 0.0, -1.12
    S = []
    S.append(c.caixa((sx_, 0.20, sz_), (1.82, 0.22, 0.62), "sofa", chanfro=0.04))
    S.append(c.caixa((sx_, 0.52, sz_ - 0.27), (1.82, 0.56, 0.14), "sofa", chanfro=0.05))
    for sg in (-1, 1):
        S.append(c.caixa((sg * 0.92, 0.32, sz_), (0.16, 0.42, 0.64), "sofa", chanfro=0.05))
    P(c.juntar_obs(S), 0.010)
    for sg in (-1, 1):
        P(c.caixa((sg * 0.43, 0.345, sz_ + 0.02), (0.84, 0.12, 0.52), "sofa", chanfro=0.045), 0.008)
        P(c.tinta([(sg * 0.43 - 0.3, 0.41, sz_ + 0.285), (sg * 0.43 + 0.3, 0.41, sz_ + 0.285)], 0.008,
                  linha="preto", normal=(0, 0, 1)))
    for k in range(-3, 4):  # botões do encosto
        for yy in (0.46,):
            P(c.esfera((k * 0.25 + (0.12 if yy > 0.5 else 0), yy, sz_ - 0.195), 0.018, "cafe", segs=4, aneis=3))
    for x in (-0.82, 0.82):
        for z in (sz_ - 0.25, sz_ + 0.25):
            P(c.cilindro((x, 0.0, z), 0.09, 0.035, "madeira", r_topo=0.025, segs=8), 0.005)
    P(c.caixa((-0.6, 0.485, sz_ + 0.02), (0.30, 0.25, 0.10), "almof_a", chanfro=0.04, rot=(-6, 0, 12)), 0.008)
    P(c.caixa((0.62, 0.48, sz_ + 0.03), (0.28, 0.25, 0.10), "almof_b", chanfro=0.04, rot=(-6, 0, -14)), 0.008)
    P(c.caixa((0.30, 0.46, sz_ + 0.06), (0.24, 0.20, 0.09), "azul", chanfro=0.04, rot=(-4, 0, 8)), 0.008)
    # manta listrada sobre o braço direito
    P(c.caixa((0.93, 0.545, sz_ + 0.02), (0.20, 0.03, 0.52), "azul", chanfro=0.01), 0.005)
    for k in range(4):
        P(c.tinta([(0.84, 0.562, sz_ - 0.20 + k * 0.13), (1.03, 0.562, sz_ - 0.20 + k * 0.13)], 0.025, linha="rosa",
                  normal=(0, 1, 0)))

    # =================================================== janela (céu por período)
    zj = ZP + 0.02
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        gg = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(gg, c.caixa((JX, JY, zj), (JW, JH, 0.02), ceu), 0, luz=True)
        # prédios/casas ao longe
        for x, w, h in ((-0.62, 0.20, 0.34), (-0.36, 0.26, 0.22), (-0.08, 0.18, 0.40), (0.15, 0.28, 0.26),
                        (0.40, 0.18, 0.36), (0.62, 0.22, 0.24)):
            c.peca(gg, c.caixa((JX + x, JY - JH / 2 + h / 2, zj + 0.012), (w, h, 0.01), "metal" if per == "dia" else
                                "grafite"), 0, luz=True)
    gs = c.grupo("sol", pivo=(JX + 0.45, JY + 0.22, zj + 0.02), periodo="dia")
    c.peca(gs, c.cilindro((JX + 0.45, JY + 0.22, zj + 0.02), 0.005, 0.11, "luz_amarela", eixo="z", segs=20), 0, luz=True)
    for k in range(12):
        a = 2 * math.pi * k / 12
        c.peca(gs, c.extrudar([(0.14, -0.025), (0.22, 0), (0.14, 0.025)], 0.006, "luz_amarela",
                              origem=(JX + 0.45, JY + 0.22, zj + 0.02), rot=(0, 0, math.degrees(a))), 0, luz=True)
    c.girar(gs, "z", -1)
    gst = c.grupo("sol_tarde", pivo=(JX - 0.15, JY - 0.30, zj + 0.02), periodo="tarde")
    c.peca(gst, c.cilindro((JX - 0.15, JY - 0.30, zj + 0.02), 0.005, 0.20, "luz_amarela", eixo="z", segs=22), 0, luz=True)
    c.oscilar(gst, "pos", "y", 0.05, ciclos=1)
    nuvem(c, "nuv_a", JX - 0.35, JY + 0.28, zj + 0.03, 0.30, "nuvem", per="dia", deriva=0.25, ciclos=1)
    nuvem(c, "nuv_b", JX + 0.20, JY + 0.05, zj + 0.03, 0.22, "nuvem", per="dia", deriva=0.2, ciclos=1, fase=0.4)
    nuvem(c, "nuv_c", JX + 0.30, JY + 0.30, zj + 0.03, 0.22, "nuvem", per="tarde", deriva=0.2, ciclos=1, fase=0.2)
    gl = c.grupo("lua", pivo=(JX + 0.40, JY + 0.22, zj + 0.02), periodo="noite")
    c.peca(gl, c.cilindro((JX + 0.40, JY + 0.22, zj + 0.02), 0.005, 0.12, "lua", eixo="z", segs=20), 0, luz=True)
    c.peca(gl, c.cilindro((JX + 0.45, JY + 0.25, zj + 0.026), 0.005, 0.10, "ceu_noite", eixo="z", segs=20), 0, luz=True)
    c.oscilar(gl, "pos", "y", 0.02, ciclos=1)
    estrelas_piscando(c, [(JX - 0.6, JY + 0.4), (JX - 0.4, JY + 0.15), (JX - 0.15, JY + 0.38), (JX + 0.05, JY + 0.25),
                          (JX + 0.1, JY + 0.45), (JX - 0.55, JY + 0.0), (JX + 0.65, JY + 0.42), (JX - 0.3, JY + 0.28)],
                      zj + 0.02, "luz_amarela", ngrupos=3, s=0.018, prefixo="estr_jan")
    gc = c.grupo("cadente", pivo=(JX + 0.35, JY + 0.45, zj + 0.025), periodo="noite")
    c.peca(gc, c.extrudar([(0, 0), (-0.18, 0.012), (-0.18, -0.012)], 0.004, "luz_amarela",
                          origem=(JX + 0.35, JY + 0.45, zj + 0.025), rot=(0, 0, 25)), 0, luz=True)
    c.chaves_multi(gc, {("pos", "x"): [(0, 0.2), (170, 0.2), (190, -0.9), (LOOP, -0.9)],
                        ("pos", "y"): [(0, 0.1), (170, 0.1), (190, -0.4), (LOOP, -0.4)],
                        ("vis", "xyz"): [(0, 0), (170, 1), (190, 0), (LOOP, 0)]}, interp="LINEAR")
    # casas ao longe com janelas acendendo (noite)
    for k, (x, y) in enumerate([(-0.62, -0.25), (-0.08, -0.18), (0.40, -0.20), (0.62, -0.28)]):
        gj = c.grupo(f"jan_longe{k}", periodo="noite")
        c.peca(gj, c.caixa((JX + x, JY + y, zj + 0.02), (0.045, 0.05, 0.004), "luz_amarela"), 0, luz=True)
        c.piscar(gj, pisca_intervalos(120, 90, off=k * 31))
    # moldura / peitoril / cortinas
    mold = []
    t = 0.07
    for (cx, cy, w, h) in ((JX, JY + JH / 2 + t / 2, JW + 2 * t, t), (JX, JY - JH / 2 - t / 2, JW + 2 * t, t),
                           (JX - JW / 2 - t / 2, JY, t, JH), (JX + JW / 2 + t / 2, JY, t, JH),
                           (JX, JY, 0.04, JH), (JX, JY, JW, 0.04)):
        mold.append(c.caixa((cx, cy, ZP + 0.05), (w, h, 0.07), "branco", chanfro=0.012))
    P(c.juntar_obs(mold), 0.010, plano=True)
    P(c.caixa((JX, JY - JH / 2 - 0.095, ZP + 0.14), (JW + 0.3, 0.05, 0.26), "branco", chanfro=0.015), 0.010)
    P(c.cilindro((JX - JW / 2 - 0.55, JY + JH / 2 + 0.22, ZP + 0.17), JW + 1.10, 0.018, "madeira", eixo="x", segs=8), 0.006)
    for x in (JX - JW / 2 - 0.57, JX + JW / 2 + 0.57):
        P(c.esfera((x, JY + JH / 2 + 0.22, ZP + 0.17), 0.04, "ouro", segs=8, aneis=4), 0.006)
    for lado in (-1, 1):
        px_ = JX + lado * (JW / 2 + 0.26)
        gn = c.grupo(f"cortina{'e' if lado < 0 else 'd'}", pivo=(px_, JY + JH / 2 + 0.2, ZP + 0.17))

        def ond(s, tt, px_=px_, lado=lado):
            return (px_ + (s - 0.5) * 0.40 + lado * 0.05 * tt * tt,
                    JY + JH / 2 + 0.2 - tt * (JH + 0.55), ZP + 0.17 + 0.035 * math.sin(s * 5 * math.pi))
        P_ = c.solidify(c.folha(ond, 10, 4, "rosa"), 0.02)
        c.peca(gn, P_, 0.008)
        c.peca(gn, c.esfera((px_ + lado * 0.15, JY - JH / 2 - 0.06, ZP + 0.2), 0.03, "ouro", segs=8, aneis=5), 0.004)
        c.oscilar_multi(gn, [("rot", "z", 2.0 * lado, 1, 0.0), ("rot", "x", 2.5, 2, 0.25)])
    passaro(c, "dia", 0)
    passaro(c, "tarde", 0.0)
    # vasinho no peitoril
    P(c.cilindro((JX + 0.55, JY - JH / 2 - 0.07, ZP + 0.14), 0.10, 0.05, "vaso", r_topo=0.065, segs=10), 0.006)
    cac = c.tubo([(JX + 0.55, JY - JH / 2 + 0.03, ZP + 0.14), (JX + 0.55, JY - JH / 2 + 0.13, ZP + 0.14),
                  (JX + 0.55, JY - JH / 2 + 0.17, ZP + 0.14)], [0.04, 0.035, 0.008], segs=10, linhas="planta")
    P(cac, 0.006)

    # =================================================== mancha de sol no chão (+ janela projetada)
    for per, lin, esc in (("dia", "mancha", 1.0), ("tarde", "mancha_t", 1.35)):
        gm = c.grupo(f"mancha_{per}", periodo=per)
        O = (-0.35, -0.95)
        U = (0.55 * esc, 0.08)
        Vv = (0.75 * esc, 1.05 * esc)
        for i in range(2):
            for j in range(2):
                u0, u1 = i * 0.5 + 0.04, (i + 1) * 0.5 - 0.04
                v0, v1 = j * 0.5 + 0.04, (j + 1) * 0.5 - 0.04
                pts = [(O[0] + U[0] * u + Vv[0] * v, O[1] + U[1] * u + Vv[1] * v) for u, v in
                       ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
                c.peca(gm, poli_chao(c, pts, 0.027, lin), 0, luz=True)
    gl2 = c.grupo("poca_abajur", periodo="noite")
    c.peca(gl2, poli_chao(c, [(-2.35 + 0.95 * math.cos(k * math.pi / 8), -0.70 + 0.5 * math.sin(k * math.pi / 8)) for k in range(16)], 0.027, "mancha_t"), 0, luz=True)
    # poeirinhas na luz
    for k, (x, y, z) in enumerate([(1.1, 0.7, 0.1), (1.5, 0.5, 0.4), (1.3, 0.9, 0.6), (1.9, 0.6, 0.2), (1.0, 0.4, 0.7)]):
        vaga_lume(c, f"poeira{k}", (x, y, z), 0.09, "mancha", per=None, ciclos=1, fase=k * 0.2, s=0.014)

    # =================================================== aquário
    tx, tz = -1.55, -0.78
    P(c.caixa((tx, 0.43, tz), (1.0, 0.05, 0.46), "madeira", chanfro=0.01), 0.008, plano=True)
    for dx in (-0.44, 0.44):
        for dz in (-0.18, 0.18):
            P(c.caixa((tx + dx, 0.2, tz + dz), (0.06, 0.40, 0.06), "madeira"), 0.006, plano=True)
    P(c.caixa((tx, 0.30, tz + 0.2), (0.86, 0.05, 0.02), "rodape"), 0.004)
    aw, ah, ad = 0.82, 0.50, 0.38
    by = 0.455
    ay = by + ah / 2
    c.peca("sala", c.caixa((tx, ay, tz - ad / 2 + 0.005), (aw, ah, 0.01), "agua"), 0, luz=True)
    c.peca("sala", c.caixa((tx - aw / 2 + 0.005, ay, tz), (0.01, ah, ad), "agua"), 0, luz=True)
    c.peca("sala", c.caixa((tx + aw / 2 - 0.005, ay, tz), (0.01, ah, ad), "agua"), 0, luz=True)
    P(c.caixa((tx, by + 0.03, tz), (aw - 0.02, 0.06, ad - 0.02), "areia"), 0.004, plano=True)
    for sx_ in (-1, 1):   # montantes e aro
        P(c.caixa((tx + sx_ * aw / 2, ay, tz + ad / 2), (0.03, ah, 0.03), "metal"), 0.005)
        P(c.caixa((tx + sx_ * aw / 2, ay, tz - ad / 2), (0.03, ah, 0.03), "metal"), 0.005)
    P(c.caixa((tx, by + 0.005, tz + ad / 2), (aw + 0.03, 0.03, 0.03), "metal"), 0.005)
    P(c.caixa((tx, by + ah - 0.02, tz + ad / 2), (aw + 0.03, 0.03, 0.03), "metal"), 0.005)
    P(c.caixa((tx, by + ah + 0.03, tz), (aw + 0.05, 0.06, ad + 0.05), "grafite", chanfro=0.015), 0.008)
    c.peca("sala", c.caixa((tx, by + ah - 0.012, tz + ad / 2 - 0.03), (aw - 0.1, 0.02, 0.02), "luz_amarela"), 0, luz=True)
    P(c.esfera((tx - 0.22, by + 0.09, tz - 0.06), 0.075, "grafite", segs=8, aneis=5, escala=(1.2, 0.8, 1)), 0.005)
    P(c.esfera((tx + 0.30, by + 0.08, tz - 0.08), 0.06, "metal", segs=8, aneis=5, escala=(1.2, 0.8, 1)), 0.005)
    castelo = [c.caixa((tx + 0.05, by + 0.14, tz - 0.1), (0.16, 0.16, 0.08), "rosa"),
               c.cilindro((tx - 0.06, by + 0.06, tz - 0.1), 0.26, 0.04, "rosa", segs=8),
               c.cilindro((tx + 0.16, by + 0.06, tz - 0.1), 0.26, 0.04, "rosa", segs=8),
               c.cilindro((tx - 0.06, by + 0.32, tz - 0.1), 0.07, 0.05, "almof_b", r_topo=0.003, segs=8),
               c.cilindro((tx + 0.16, by + 0.32, tz - 0.1), 0.07, 0.05, "almof_b", r_topo=0.003, segs=8)]
    P(c.juntar_obs(castelo), 0.005)
    P(c.caixa((tx + 0.05, by + 0.10, tz - 0.058), (0.05, 0.08, 0.01), "preto"))
    for k, (dx, h) in enumerate(((-0.34, 0.30), (0.12, 0.24))):
        ga = c.grupo(f"alga{k}", pivo=(tx + dx, by + 0.06, tz - 0.05))
        cam = [(tx + dx + 0.03 * math.sin(i * 1.3), by + 0.06 + h * i / 4, tz - 0.05) for i in range(5)]
        c.peca(ga, c.tubo(cam, [0.022, 0.02, 0.018, 0.012, 0.004], 0.008, segs=5, linhas="planta"), 0.003)
        c.oscilar(ga, "rot", "z", 8, ciclos=2 + k, fase=0.2 * k)
    peixe(c, "peixe_laranja", tx, by + 0.30, tz + 0.02, 0.05, "peixe", 0.25)
    peixe(c, "peixe_azul", tx + 0.05, by + 0.17, tz - 0.03, 0.035, "azul", 0.24)
    fumaca(c, "bolha_a", (tx + 0.30, by + 0.10, tz - 0.0), 0.34, 0.016, "agua", n=3, deriva=0.012, luz=True, segs=6)
    fumaca(c, "bolha_b", (tx - 0.30, by + 0.10, tz - 0.02), 0.34, 0.012, "nuvem", n=2, deriva=0.01, luz=True, segs=6)
    # laço pendurado com peixinho de brinquedo pendurado na estante? (abajur à noite abaixo)

    # =================================================== torre arranhador (direita)
    kx, kz = 1.48, -0.78
    P(c.caixa((kx + 0.05, 0.035, kz), (0.92, 0.07, 0.72), "tapete", chanfro=0.015), 0.008, plano=True)
    casa = [c.caixa((kx - 0.10, 0.31, kz), (0.46, 0.46, 0.44), "madeira", chanfro=0.015)]
    P(c.juntar_obs(casa), 0.008, plano=True)
    P(c.cilindro((kx - 0.10, 0.20, kz + 0.222), 0.004, 0.12, "preto", segs=16, eixo="z"))
    P(c.toro((kx - 0.10, 0.26, kz + 0.226), 0.12, 0.015, "tapete", segs=16, segs_tubo=5, rot=(90, 0, 0)), 0.003)
    P(c.cilindro((kx + 0.28, 0.07, kz), 1.30, 0.075, "sisal", segs=14), 0.008)
    for k in range(9):
        P(c.toro((kx + 0.28, 0.14 + k * 0.14, kz), 0.077, 0.010, "cafe", segs=10, segs_tubo=3), 0)
    P(c.caixa((kx - 0.10, 0.57, kz), (0.60, 0.06, 0.58), "azul", chanfro=0.02), 0.008, plano=True)
    P(c.caixa((kx - 0.10, 0.545, kz), (0.62, 0.015, 0.60), "tapete"), 0.004, plano=True)
    plat = c.cilindro((kx + 0.28, 1.08, kz), 0.06, 0.30, "azul", segs=20)
    P(plat, 0.008)
    P(c.cilindro((kx + 0.28, 1.04, kz), 0.025, 0.315, "tapete", segs=20), 0.004)
    P(c.caixa((kx + 0.02, 0.50, kz + 0.0), (0.05, 0.09, 0.05), "sisal"), 0.003)
    # almofada de bolinha em cima
    P(c.esfera((kx + 0.28, 1.17, kz), 0.12, "almof_a", segs=12, aneis=7, escala=(1.2, 0.55, 1.2)), 0.006)
    gb = c.grupo("bolinha_pendurada", pivo=(kx + 0.50, 1.10, kz + 0.1))
    c.peca(gb, c.tubo([(kx + 0.50, 1.10, kz + 0.1), (kx + 0.50, 0.82, kz + 0.1)], 0.004, segs=4, linhas="preto"), 0)
    c.peca(gb, c.esfera((kx + 0.50, 0.77, kz + 0.1), 0.055, "almof_b", segs=10, aneis=6), 0.005)
    c.peca(gb, c.extrudar([(0, 0), (0.05, 0.04), (0.07, 0.01), (0.04, -0.04)], 0.008, "ouro",
                          origem=(kx + 0.50, 0.72, kz + 0.1), rot=(0, 0, -100)), 0.003)
    c.oscilar_multi(gb, [("rot", "z", 12, 2, 0.0), ("rot", "x", 5, 2, 0.25)])

    # =================================================== caixa de papelão com olhos
    bx, bz = 2.85, -0.15
    cai = [c.caixa((bx, 0.04, bz), (0.74, 0.04, 0.62), "papelao"),
           c.caixa((bx - 0.35, 0.28, bz), (0.04, 0.48, 0.62), "papelao"),
           c.caixa((bx + 0.35, 0.28, bz), (0.04, 0.48, 0.62), "papelao"),
           c.caixa((bx, 0.28, bz - 0.29), (0.74, 0.48, 0.04), "papelao"),
           c.caixa((bx - 0.215, 0.20, bz + 0.29), (0.31, 0.32, 0.04), "papelao"),
           c.caixa((bx + 0.215, 0.20, bz + 0.29), (0.31, 0.32, 0.04), "papelao"),
           c.caixa((bx, 0.42, bz + 0.29), (0.74, 0.20, 0.04), "papelao")]
    P(c.juntar_obs(cai), 0.009, plano=True)
    P(c.caixa((bx, 0.2, bz - 0.265), (0.20, 0.32, 0.01), "preto"))
    P(c.caixa((bx - 0.19, 0.55, bz - 0.16), (0.36, 0.03, 0.30), "papelao", rot=(0, 0, 38)), 0.006, plano=True)
    P(c.caixa((bx + 0.21, 0.54, bz + 0.18), (0.34, 0.03, 0.26), "papelao", rot=(-30, 0, -22)), 0.006, plano=True)
    P(c.caixa((bx, 0.52, bz + 0.0), (0.16, 0.02, 0.62), "ouro", rot=(0, 0, 0)), 0.003)
    P(c.tinta([(bx - 0.3, 0.33, bz + 0.312), (bx - 0.18, 0.33, bz + 0.312)], 0.02, linha="cafe"))
    ge = c.grupo("olhos_caixa", pivo=(bx, 0.22, bz - 0.25))
    for dx in (-0.045, 0.045):
        c.peca(ge, c.cilindro((bx + dx, 0.22, bz - 0.255), 0.006, 0.028, "luz_amarela", eixo="z", segs=8), 0, luz=True)
        c.peca(ge, c.caixa((bx + dx, 0.22, bz - 0.248), (0.008, 0.04, 0.004), "preto"), 0, luz=True)
    c.chaves(ge, "esc", "y", [(0, 1), (30, 1), (34, 0.1), (38, 1), (110, 1), (114, 0.1), (118, 1), (LOOP, 1)], interp="LINEAR")
    c.chaves_multi(ge, {("pos", "x"): [(0, 0), (60, 0), (70, 0.06), (100, 0.06), (110, 0), (LOOP, 0)]})
    c.peca("sala", c.caixa((bx + 0.0, 0.62, bz - 0.20), (0.40, 0.18, 0.30), "papelao", chanfro=0.01, rot=(0, 12, 0)), 0.008,
           plano=True)
    P(c.tinta([(bx - 0.1, 0.62, bz - 0.04), (bx + 0.1, 0.62, bz - 0.04)], 0.02, linha="cafe", normal=(0, 0, 1)))

    # =================================================== novelo que rola e fio
    nx, nz = 1.25, 0.95
    gn = c.grupo("novelo", pivo=(nx, 0.10, nz))
    c.peca(gn, c.esfera((nx, 0.10, nz), 0.10, "almof_b", segs=12, aneis=8), 0.006)
    for k in range(3):
        c.peca(gn, c.toro((nx, 0.10, nz), 0.101, 0.011, "rosa", segs=14, segs_tubo=4, rot=(60 * k, 40 * k, 20 * k)), 0)
    c.peca(gn, c.tubo([(nx + 0.09, 0.07, nz + 0.05), (nx + 0.22, 0.02, nz + 0.12)], 0.007, segs=4, linhas="almof_b"), 0)
    roll = -(1.05 / 0.10) * 180 / math.pi
    c.chaves_multi(gn, {("pos", "x"): [(0, 0), (24, 0), (96, 1.05), (130, 1.05), (200, 0), (LOOP, 0)],
                        ("rot", "z"): [(0, 0), (24, 0), (96, roll), (130, roll), (200, 0), (LOOP, 0)]}, interp="BEZIER")

    # =================================================== ratinho de corda (evento)
    mx, mz = -1.18, 0.12
    gm = c.grupo("ratinho", pivo=(mx, 0.0, mz))
    rt = [c.esfera((mx, 0.07, mz), 0.065, "metal", segs=10, aneis=6, escala=(1.45, 0.9, 0.85)),
          c.esfera((mx - 0.09, 0.075, mz), 0.04, "metal", segs=8, aneis=5, escala=(1.1, 0.9, 0.8))]
    c.peca(gm, c.juntar_obs(rt), 0.006)
    c.peca(gm, c.esfera((mx - 0.13, 0.08, mz), 0.012, "rosa", segs=6, aneis=4), 0)
    for dz in (-0.04, 0.04):
        c.peca(gm, c.cilindro((mx - 0.06, 0.10, mz + dz), 0.006, 0.03, "rosa", segs=8, eixo="z"), 0.004)
    c.peca(gm, c.tubo([(mx + 0.09, 0.07, mz), (mx + 0.16, 0.05, mz + 0.03), (mx + 0.22, 0.07, mz + 0.0)], 0.005, segs=4,
                      linhas="rosa"), 0)
    for dx in (-0.04, 0.05):
        c.peca(gm, c.cilindro((mx + dx, 0.0, mz + 0.05), 0.04, 0.02, "grafite", segs=8, eixo="z"), 0.003)
    gk = c.grupo("chave_ratinho", pivo=(mx + 0.02, 0.15, mz), pai="ratinho")
    c.peca(gk, c.extrudar([(0, 0), (0.04, 0.02), (0.04, -0.02)], 0.008, "ouro", origem=(mx + 0.02, 0.15, mz)), 0.003)
    c.peca(gk, c.extrudar([(0, 0), (-0.04, 0.02), (-0.04, -0.02)], 0.008, "ouro", origem=(mx + 0.02, 0.15, mz)), 0.003)
    c.peca(gk, c.cilindro((mx + 0.02, 0.10, mz), 0.05, 0.007, "ouro", segs=6), 0.002)
    c.girar(gk, "z", 6)
    c.chaves_multi(gm, {("pos", "x"): [(0, 0), (150, 0), (170, -0.5), (176, -0.5), (200, -1.1), (214, -1.1), (LOOP, 0)],
                        ("rot", "y"): [(0, 0), (172, 0), (178, 0), (202, 0), (LOOP, 0)],
                        ("pos", "y"): [(q, 0.012 * (1 if (q // 4) % 2 else 0) * (150 <= q <= 214)) for q in range(0, LOOP + 1, 4)]},
                interp="LINEAR")

    # =================================================== cama de gato + peixe de pelúcia
    cx_, cz_ = -2.35, 0.78
    cama = c.cilindro((cx_, 0.0, cz_), 0.14, 0.46, "rosa", segs=20, r_topo=0.46)
    P(cama, 0.010)
    P(c.toro((cx_, 0.15, cz_), 0.40, 0.085, "rosa", segs=20, segs_tubo=6), 0.008)
    P(c.cilindro((cx_, 0.12, cz_), 0.02, 0.38, "tapete", segs=20), 0.004)
    for k in range(6):
        a = 2 * math.pi * k / 6
        P(c.tinta([(cx_ + 0.10 * math.cos(a), 0.141, cz_ + 0.10 * math.sin(a)),
                   (cx_ + 0.26 * math.cos(a), 0.141, cz_ + 0.26 * math.sin(a))], 0.015, normal=(0, 1, 0), linha="rosa"))
    gpl = c.grupo("peixe_pelucia", pivo=(cx_ + 0.02, 0.18, cz_ + 0.02))
    px0, py0, pz0 = cx_ + 0.02, 0.19, cz_ + 0.02
    c.peca(gpl, c.esfera((px0, py0, pz0), 0.07, "peixe", segs=10, aneis=6, escala=(1.8, 0.8, 0.8), ), 0.005)
    c.peca(gpl, c.extrudar([(0, 0), (-0.07, 0.06), (-0.05, 0), (-0.07, -0.06)], 0.02, "peixe", origem=(px0 - 0.13, py0, pz0)), 0.004)
    c.peca(gpl, c.esfera((px0 + 0.09, py0 + 0.02, pz0 + 0.04), 0.012, "preto", segs=6, aneis=4), 0)
    c.chaves_multi(gpl, {("rot", "z"): [(0, 0), (60, 0), (66, 8), (72, -6), (78, 5), (84, 0), (LOOP, 0)]})

    # =================================================== tigelas (frente-direita)
    wx, wz = 2.15, 1.0
    P(c.caixa((wx, 0.012, wz), (0.84, 0.024, 0.40), "azul", chanfro=0.01), 0.006, plano=True)
    for k, (dx, lin) in enumerate(((-0.2, "branco"), (0.2, "branco"))):
        P(c.cilindro((wx + dx, 0.024, wz), 0.09, 0.14, lin, r_topo=0.17, segs=18), 0.007)
    P(c.cilindro((wx - 0.2, 0.108, wz), 0.01, 0.15, "cafe", segs=18), 0)
    for k in range(9):
        a = k * 2.4
        P(c.esfera((wx - 0.2 + 0.07 * math.cos(a) * (k % 3) / 2, 0.14, wz + 0.07 * math.sin(a) * (k % 3) / 2), 0.022,
                   "cafe", segs=6, aneis=4), 0.0)
    c.peca("sala", c.cilindro((wx + 0.2, 0.108, wz), 0.008, 0.15, "agua", segs=18), 0, luz=True)
    P(c.tinta([(wx - 0.27, 0.07, wz + 0.15), (wx - 0.13, 0.07, wz + 0.155)], 0.012, normal=(0, 0, 1)))
    P(c.poligonos([[(wx - 0.18, 0.085, wz + 0.158), (wx - 0.22, 0.07, wz + 0.158), (wx - 0.18, 0.055, wz + 0.158)]],
                  "preto"))

    # =================================================== estante (esquerda), samambaia, abajur
    ex, ew = -3.3, 0.95
    est = [c.caixa((ex, y + 0.03, ZP + 0.24), (ew, 0.06, 0.42), "madeira", chanfro=0.01) for y in (0.0, 0.62, 1.22, 1.80)]
    est += [c.caixa((x, 0.93, ZP + 0.24), (0.06, 1.86, 0.42), "madeira", chanfro=0.01) for x in (ex - ew / 2, ex + ew / 2)]
    est.append(c.caixa((ex, 0.93, ZP + 0.04), (ew, 1.86, 0.03), "rodape"))
    P(c.juntar_obs(est), 0.010, plano=True)
    cores = ["almof_b", "azul", "ouro", "planta", "rosa", "grafite", "vaso"]
    i = 0
    for y0 in (0.06, 0.68, 1.28):
        x = ex - 0.43
        while x < ex + 0.30:
            w = 0.05 + 0.03 * ((i * 7) % 3) / 2
            h = 0.30 + 0.12 * ((i * 5) % 4) / 3
            P(c.caixa((x + w / 2, y0 + h / 2, ZP + 0.26), (w, h, 0.28), cores[i % len(cores)],
                      rot=(0, 0, -(12 if i % 6 == 5 else 0))), 0.006, plano=True)
            x += w + 0.008
            i += 1
    # gatinhos de cerâmica na estante
    for k, (xx, yy, lin) in enumerate(((ex + 0.34, 0.06, "branco"), (ex + 0.30, 1.28, "ouro"), (ex - 0.32, 1.86, "rosa"))):
        P(c.esfera((xx, yy + 0.09, ZP + 0.26), 0.07, lin, segs=10, aneis=6, escala=(0.9, 1.1, 0.9)), 0.005)
        P(c.esfera((xx, yy + 0.19, ZP + 0.26), 0.05, lin, segs=8, aneis=5), 0.005)
        for sx_ in (-1, 1):
            P(c.extrudar([(0, 0), (0.025, 0.045), (0.045, 0.0)], 0.01, lin, origem=(xx + sx_ * 0.03 - 0.02 * (sx_ < 0), yy + 0.22,
                                                                                ZP + 0.26)), 0.003)
    P(c.cilindro((ex, 1.86, ZP + 0.26), 0.15, 0.09, "vaso", r_topo=0.11, segs=12), 0.007)
    gh = c.grupo("hera", pivo=(ex, 2.0, ZP + 0.30))
    for k in range(3):
        ang = -30 + k * 30
        cam = [(ex + math.sin(math.radians(ang)) * 0.22 * t, 2.0 - 0.32 * t * t * (1 + k % 2), ZP + 0.34 + 0.08 * t)
               for t in (0, 0.33, 0.66, 1.0)]
        c.peca(gh, c.tubo(cam, 0.008, segs=5, linhas="planta"), 0)
        for j in (1, 2, 3):
            c.peca(gh, c.esfera(cam[j], 0.045, "planta", segs=6, aneis=3, escala=(1, 0.7, 0.4)), 0.004)
    c.oscilar(gh, "rot", "z", 3.0, ciclos=2)
    # samambaia no chão (esquerda)
    vx, vz = -2.55, -0.05
    P(c.cilindro((vx, 0.0, vz), 0.30, 0.18, "vaso", r_topo=0.23, segs=16), 0.010)
    P(c.toro((vx, 0.30, vz), 0.23, 0.03, "vaso", segs=16, segs_tubo=6), 0.005)
    P(c.cilindro((vx, 0.29, vz), 0.02, 0.21, "cafe", segs=16), 0)
    gp = c.grupo("samambaia", pivo=(vx, 0.32, vz))
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.2
        comp = 0.55 + 0.25 * ((k * 3) % 4) / 3
        caule = [(vx, 0.32, vz), (vx + 0.14 * comp * math.cos(a), 0.32 + 0.45 * comp, vz + 0.14 * comp * math.sin(a)),
                 (vx + 0.42 * comp * math.cos(a), 0.32 + 0.62 * comp, vz + 0.42 * comp * math.sin(a))]
        c.peca(gp, c.tubo(caule, 0.01, segs=5, linhas="planta"), 0.004)
        tip = caule[-1]

        def folha_fn(s, t, tip=tip, a=a, comp=comp):
            L = 0.34 * comp
            w = 0.12 * comp * math.sin(math.pi * t)
            perp = (-math.sin(a), 0, math.cos(a))
            return (tip[0] + math.cos(a) * L * t + perp[0] * w * (s - 0.5) * 2,
                    tip[1] + 0.05 * math.sin(math.pi * t) - 0.16 * t * t - 0.03 * abs(s - 0.5) * 2,
                    tip[2] + math.sin(a) * L * t + perp[2] * w * (s - 0.5) * 2)
        c.peca(gp, c.solidify(c.folha(folha_fn, 2, 4, "planta"), 0.012), 0.005)
    c.oscilar_multi(gp, [("rot", "z", 2.5, 1, 0.0), ("rot", "x", 1.5, 2, 0.3)])
    # abajur de pé
    lx, lz = -2.35, -1.05
    P(c.cilindro((lx, 0.0, lz), 0.04, 0.13, "grafite", segs=14), 0.007)
    P(c.cilindro((lx, 0.04, lz), 1.05, 0.015, "ouro", segs=8), 0.003)
    P(c.solidify(c.cilindro((lx, 1.05, lz), 0.26, 0.20, "almof_a", r_topo=0.11, segs=16, tampa=False), 0.012), 0.008)
    gab = c.grupo("lampada_abajur", pivo=(lx, 1.12, lz), periodo="noite")
    c.peca(gab, c.esfera((lx, 1.12, lz), 0.07, "luz_amarela", segs=10, aneis=6), 0, luz=True)
    c.peca(gab, c.cilindro((lx, 0.90, lz), 0.01, 0.18, "mancha_t", segs=14, eixo="y"), 0, luz=True)
    c.peca(gab, c.cilindro((lx, 0.9, lz - 0.20), 0.004, 0.55, "mancha_t", segs=20, eixo="z"), 0, luz=True)
    c.oscilar(gab, "esc", "xyz", 0.03, ciclos=5)
    # mariposa girando em volta do abajur
    gmar = c.grupo("mariposa", pivo=(lx, 1.2, lz), periodo="noite")
    c.peca(gmar, c.extrudar([(0, 0), (0.03, 0.025), (0.05, 0.0), (0.03, -0.025)], 0.004, "branco",
                            origem=(lx + 0.28, 1.25, lz)), 0.002)
    c.peca(gmar, c.extrudar([(0, 0), (-0.03, 0.025), (-0.05, 0.0), (-0.03, -0.025)], 0.004, "branco",
                            origem=(lx + 0.28, 1.25, lz)), 0.002)
    c.girar(gmar, "y", 2)

    # =================================================== relógio de gato (parede)
    ckx, cky = 1.22, 2.30
    zc = ZP + 0.05
    P(c.cilindro((ckx, cky, zc - 0.02), 0.07, 0.30, "ouro", eixo="z", segs=28), 0.012)
    for sx_ in (-1, 1):
        P(c.extrudar([(0, 0), (0.12 * sx_, 0.0), (0.10 * sx_, 0.20)], 0.07, "ouro", origem=(ckx + 0.16 * sx_, cky + 0.18, zc - 0.02)), 0.010)
        P(c.extrudar([(0, 0), (0.07 * sx_, 0.0), (0.06 * sx_, 0.12)], 0.01, "rosa", origem=(ckx + 0.17 * sx_, cky + 0.19, zc + 0.02)), 0)
    P(c.cilindro((ckx, cky, zc + 0.05), 0.01, 0.26, "branco", eixo="z", segs=28), 0)
    for sx_ in (-1, 1):
        P(c.cilindro((ckx + 0.10 * sx_, cky + 0.07, zc + 0.062), 0.008, 0.062, "branco", eixo="z", segs=12), 0)
        P(c.tinta([(ckx + 0.20 * sx_, cky - 0.06, zc + 0.062), (ckx + 0.31 * sx_, cky - 0.04, zc + 0.062)], 0.008), 0)
        P(c.tinta([(ckx + 0.20 * sx_, cky - 0.10, zc + 0.062), (ckx + 0.31 * sx_, cky - 0.12, zc + 0.062)], 0.008), 0)
    for h in range(12):
        a = math.radians(h * 30)
        r0, r1 = (0.15, 0.19)
        if h % 3 == 0:
            P(c.tinta([(ckx + r0 * math.sin(a), cky - 0.02 + r0 * math.cos(a) * 0.8, zc + 0.062),
                       (ckx + r1 * math.sin(a), cky - 0.02 + r1 * math.cos(a) * 0.8, zc + 0.062)], 0.012))
    P(c.poligonos([[(ckx - 0.025, cky - 0.07, zc + 0.062), (ckx + 0.025, cky - 0.07, zc + 0.062), (ckx, cky - 0.04, zc + 0.062)]],
                  "rosa"))
    P(c.tinta([(ckx, cky - 0.07, zc + 0.062), (ckx - 0.04, cky - 0.10, zc + 0.062)], 0.008))
    P(c.tinta([(ckx, cky - 0.07, zc + 0.062), (ckx + 0.04, cky - 0.10, zc + 0.062)], 0.008))
    gop = c.grupo("olhos_relogio", pivo=(ckx, cky + 0.07, zc + 0.07))
    for sx_ in (-1, 1):
        c.peca(gop, c.cilindro((ckx + 0.10 * sx_, cky + 0.07, zc + 0.068), 0.006, 0.035, "preto", eixo="z", segs=10), 0)
    c.oscilar(gop, "pos", "x", 0.022, ciclos=2)
    for nome, comp, larg, voltas in (("ponteiro_min_c", 0.11, 0.014, -4), ("ponteiro_hora_c", 0.07, 0.02, -1)):
        gpn = c.grupo(nome, pivo=(ckx, cky - 0.02, zc + 0.07))
        c.peca(gpn, c.caixa((ckx, cky - 0.02 + comp / 2 - 0.01, zc + 0.07), (larg, comp, 0.006), "grafite"), 0)
        c.girar(gpn, "z", voltas)
    gpe = c.grupo("rabo_pendulo", pivo=(ckx, cky - 0.27, zc - 0.02))
    c.peca(gpe, c.tubo([(ckx, cky - 0.27, zc - 0.02), (ckx, cky - 0.50, zc - 0.02)], 0.012, segs=5, linhas="ouro"), 0.006)
    c.peca(gpe, c.esfera((ckx, cky - 0.54, zc - 0.02), 0.06, "almof_b", segs=10, aneis=6, escala=(1, 1, 0.5)), 0.008)
    c.oscilar(gpe, "rot", "z", 14, ciclos=5)
    # quadros
    for (qx, qy, w, h, lin) in ((-2.05, 2.15, 0.62, 0.48, "rosa"), (-1.15, 2.55, 0.34, 0.34, "almof_a")):
        P(c.caixa((qx, qy, ZP + 0.03), (w + 0.1, h + 0.1, 0.05), "madeira", chanfro=0.012), 0.009)
        P(c.caixa((qx, qy, ZP + 0.058), (w, h, 0.01), lin), 0)
    P(c.tinta([(-2.25, 2.0, ZP + 0.07), (-2.1, 2.2, ZP + 0.07), (-1.95, 2.0, ZP + 0.07), (-1.80, 2.2, ZP + 0.07)], 0.016,
              linha="preto"))
    P(c.esfera((-2.05, 2.16, ZP + 0.068), 0.07, "peixe", segs=10, aneis=6, escala=(1.4, 0.9, 0.2)), 0.003)
    P(c.cilindro((-1.15, 2.55, ZP + 0.07), 0.01, 0.075, "branco", eixo="z", segs=12), 0)
    for dx, dz_ in ((-0.045, 0.045), (0.0, 0.07), (0.045, 0.045)):
        P(c.cilindro((-1.15 + dx, 2.55 + dz_, ZP + 0.07), 0.01, 0.022, "branco", eixo="z", segs=8), 0)

    # =================================================== porta (direita) com portinhola
    dx_ = 3.55
    P(c.caixa((dx_, 1.0, ZP + 0.03), (0.98, 2.0, 0.05), "madeira", chanfro=0.01), 0.010, plano=True)
    for y0, y1 in ((0.30, 0.90), (1.10, 1.85)):
        P(c.tinta([(dx_ - 0.33, y0, ZP + 0.056), (dx_ + 0.33, y0, ZP + 0.056), (dx_ + 0.33, y1, ZP + 0.056),
                   (dx_ - 0.33, y1, ZP + 0.056)], 0.014, fechado=True))
    P(c.esfera((dx_ - 0.38, 1.0, ZP + 0.09), 0.04, "ouro", segs=10, aneis=6), 0.005)
    bat = [c.caixa((dx_, 2.04, ZP + 0.06), (1.12, 0.08, 0.08), "branco", chanfro=0.01),
           c.caixa((dx_ - 0.53, 1.0, ZP + 0.06), (0.07, 2.0, 0.08), "branco"),
           c.caixa((dx_ + 0.53, 1.0, ZP + 0.06), (0.07, 2.0, 0.08), "branco")]
    P(c.juntar_obs(bat), 0.008, plano=True)
    P(c.caixa((dx_, 0.17, ZP + 0.06), (0.30, 0.30, 0.03), "grafite", chanfro=0.01), 0.007)
    P(c.caixa((dx_, 0.17, ZP + 0.078), (0.22, 0.22, 0.01), "preto"), 0)
    gfl = c.grupo("portinhola", pivo=(dx_, 0.28, ZP + 0.09))
    c.peca(gfl, c.caixa((dx_, 0.17, ZP + 0.09), (0.21, 0.22, 0.012), "azul"), 0.004)
    c.peca(gfl, c.tinta([(dx_ - 0.07, 0.17, ZP + 0.0965), (dx_ + 0.07, 0.17, ZP + 0.0965)], 0.01, linha="branco"), 0)
    c.chaves(gfl, "rot", "x", [(0, 0), (92, 0), (96, 35), (102, -22), (108, 14), (114, -6), (120, 0), (LOOP, 0)])

    # =================================================== âncoras
    c.ancora("parede", (JX + 1.80, 2.20, ZP + 0.06), 0.5)
    c.ancora("teto", (0.0, 2.78, ZP + 0.25), 3.2)
    c.ancora("chao_e", (-1.75, 0.0, 0.25), 0.8)
    c.ancora("chao_d", (1.75, 0.0, 0.55), 0.8)
    c.ancora("mesa", (tx, by + ah + 0.06, tz), 0.4)
    c.ancora("porta", (dx_, 1.45, ZP + 0.07), 0.45)


def main():
    a = args_padrao("lazer_gato_classico")
    c = Cena("lazer_gato_classico", PALETA)
    economizar(c)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
