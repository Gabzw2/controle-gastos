#!/usr/bin/env python3
"""Lazer do Dálmata Investidor: salão da bolsa de valores. Telão de cotações (candles que sobem/descem, setas
verde/vermelha alternando, linha de gráfico com ponto percorrendo, letreiro de cotações correndo), janela com
cidade por período, mesa de vidro com telefone que toca (evento), sino da bolsa (evento), touro dourado, moeda
girando, mesa de operadores com monitores, plantas balançando, pêndulos, relógio, papéis voando (evento).

  /tmp/bvenv/bin/python tools/cenarios/lazer_cachorro_dalmata.py -o /tmp/cenarios/lazer_cachorro_dalmata.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _cachorro_comum import (anim_f, ceu, janela_t, nuvem, poli_chao, raios_sol, retangulo, smooth,  # noqa: E402
                                   texto, estrelas)

PALETA = {
    "ceu_d1": plano("8FD0F5"), "ceu_d2": plano("CDEBFA"), "ceu_t1": plano("F59A62"), "ceu_t2": plano("FFD9A0"),
    "ceu_n1": plano("0A1030"), "ceu_n2": plano("1C2658"),
    "sol": plano("FFE98A"), "estrela": plano("FFF6D0"), "janela_luz": plano("FFD87A"),
    "predio": tons("55607A", 0.2, 0.36, 0.1), "predio2": tons("39435E", 0.2, 0.36, 0.1),
    "parede": tons("2B2F45", 0.2, 0.35, 0.1), "lambri": tons("6A3E2A", 0.2, 0.36, 0.2), "branco": tons("F6F4F0", 0.12, 0.24, 0.0),
    "marmore": tons("E9E6E0", 0.1, 0.2, 0.15), "marmore_e": tons("2A2A33", 0.2, 0.3, 0.2),
    "ouro": tons("E0B040", 0.18, 0.34, 0.4), "vermelho": tons("C8323C", 0.18, 0.34, 0.22), "verde": tons("3FA05A", 0.18, 0.34, 0.22),
    "telao": plano("0B1020"), "verde_luz": plano("3CE07A"), "vermelho_luz": plano("FF4B55"), "ambar": plano("FFC24A"),
    "vidro": tons("9FD6EC", 0.12, 0.24, 0.3), "metal": tons("A8B0BC", 0.2, 0.38, 0.35), "folha": tons("3E9A52", 0.2, 0.38, 0.15),
    "vaso": tons("B0583A", 0.2, 0.36, 0.1), "papel": tons("F2EBD8", 0.1, 0.22, 0.0), "grafite": tons("3A3F4C", 0.2, 0.35, 0.2),
}

W = -2.78  # plano da parede


def construir(c: Cena):
    rng = c.rng
    # ---------------------------------------------------------------- sala
    g = c.grupo("sala")
    c.peca(g, c.caixa((0, 1.6, W - 0.08), (14, 3.4, 0.1), "parede"), 0, plano=True)
    c.peca(g, c.caixa((0, 0.0 - 0.05, -0.5), (14, 0.1, 6.6), "marmore"), 0, plano=True)
    quad = []
    for i in range(-8, 8):
        for j in range(-6, 3):
            if (i + j) % 2 == 0:
                x0, z0 = i * 0.5, j * 0.5
                quad.append([(x0, 0.004, z0), (x0 + 0.5, 0.004, z0), (x0 + 0.5, 0.004, z0 + 0.5), (x0, 0.004, z0 + 0.5)])
    c.peca(g, poli_chao(c, quad, "marmore_e"), 0)
    c.peca(g, c.caixa((0, 0.46, W + 0.02), (14, 0.92, 0.06), "lambri"), 0.006)
    c.peca(g, c.caixa((0, 0.94, W + 0.04), (14, 0.05, 0.08), "ouro"), 0)
    c.peca(g, c.caixa((0, 0.05, W + 0.05), (14, 0.1, 0.08), "ouro"), 0)
    for x in range(-7, 8):
        c.peca(g, c.caixa((x * 0.9 + 0.45, 0.48, W + 0.06), (0.62, 0.62, 0.02), "lambri"), 0.004)
    # janela com cidade (por período)
    jx, jy, jw, jh = -2.55, 1.85, 1.35, 1.15
    c.peca(g, c.caixa((jx, jy, W + 0.03), (jw + 0.16, jh + 0.16, 0.05), "ouro"), 0.006)
    for per, l1, l2 in (("dia", "ceu_d1", "ceu_d2"), ("tarde", "ceu_t1", "ceu_t2"), ("noite", "ceu_n1", "ceu_n2")):
        gp = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(gp, c.caixa((jx, jy, W + 0.045), (jw, jh, 0.01), l1), 0, luz=True)
        c.peca(gp, c.caixa((jx, jy - 0.4, W + 0.05), (jw, 0.34, 0.01), l2), 0, luz=True)
    # sol/lua na janela
    gs = c.grupo("sol_dia", periodo="dia")
    c.peca(gs, c.cilindro((jx + 0.35, jy + 0.25, W + 0.05), 0.01, 0.13, "sol", eixo="z", segs=14), 0, luz=True)
    gs = c.grupo("sol_tarde", periodo="tarde")
    c.peca(gs, c.cilindro((jx - 0.25, jy - 0.2, W + 0.05), 0.01, 0.2, "sol", eixo="z", segs=14), 0, luz=True)
    gs = c.grupo("lua_noite", periodo="noite")
    c.peca(gs, c.cilindro((jx + 0.35, jy + 0.3, W + 0.05), 0.01, 0.1, "estrela", eixo="z", segs=14), 0, luz=True)
    for k, (dx, dy) in enumerate(((-0.4, 0.4), (0.1, 0.2), (-0.1, 0.45), (0.5, 0.0))):
        from _cachorro_comum import piscante
        piscante(c, "lua_noite", (jx + dx, jy + dy, W + 0.052), 0.05, "estrela", ciclos=k % 3 + 1, fase=k * 0.2, nome=f"est_jan{k}")
    pred = [(-0.58, 0.55, 0.22), (-0.34, 0.8, 0.26), (-0.05, 0.45, 0.2), (0.18, 0.7, 0.26), (0.47, 0.6, 0.2)]
    for i, (dx, h, w_) in enumerate(pred):
        c.peca(g, c.caixa((jx + dx, jy - jh / 2 + h / 2 + 0.0, W + 0.058), (w_, h * 0.9, 0.02), "predio" if i % 2 == 0 else "predio2"), 0)
    gl = c.grupo("jan_luzes", periodo="noite")
    wins = []
    for i, (dx, h, w_) in enumerate(pred):
        for r in range(int(h * 0.9 / 0.16)):
            if (i + r) % 2 == 0:
                wins.append((jx + dx - w_ * 0.2 + (r % 2) * 0.08, jy - jh / 2 + 0.1 + r * 0.14))
    c.peca(gl, c.poligonos([[(x - 0.025, y, W + 0.07), (x + 0.025, y, W + 0.07), (x + 0.025, y + 0.06, W + 0.07), (x - 0.025, y + 0.06, W + 0.07)]
                            for x, y in wins], "janela_luz"), 0, luz=True)
    gn = c.grupo("nuvem_jan", periodo="dia")
    c.peca(gn, c.esfera((jx - 0.5, jy + 0.35, W + 0.052), 0.1, "branco", segs=7, aneis=4, escala=(1.8, 0.6, 0.1)), 0, luz=True)
    from _cachorro_comum import anim_f as _a
    _a(c, gn, lambda q: {"px": 0.2 * math.sin(2 * math.pi * q / LOOP + 1.0)}, passo=8)
    c.peca(g, c.caixa((jx, jy, W + 0.06), (0.03, jh, 0.03), "ouro"), 0)
    c.peca(g, c.caixa((jx, jy, W + 0.06), (jw, 0.03, 0.03), "ouro"), 0)
    # ---------------------------------------------------------------- telão
    tx, ty, tw, th = 0.25, 2.12, 2.7, 1.22
    c.peca(g, c.caixa((tx, ty, W + 0.05), (tw + 0.2, th + 0.2, 0.08), "metal", chanfro=0.02), 0.01)
    c.peca(g, c.caixa((tx, ty, W + 0.1), (tw, th, 0.02), "telao"), 0.0, luz=True)
    c.peca(g, c.cilindro((tx - 1.0, 0.0, W + 0.04), 1.5, 0.04, "metal", segs=5), 0.004)
    c.peca(g, c.cilindro((tx + 1.0, 0.0, W + 0.04), 1.5, 0.04, "metal", segs=5), 0.004)
    zt = W + 0.125
    gt = c.grupo("tela_fixa")
    texto(c, gt, "BOLSA", (tx - 0.85, ty + 0.5, zt), 0.14, "ouro", traco=0.02)
    texto(c, gt, "DOG3", (tx + 0.95, ty + 0.5, zt), 0.14, "ambar", traco=0.02)
    c.peca(gt, c.tinta([(tx - 1.3, ty + 0.38, zt), (tx + 1.3, ty + 0.38, zt)], 0.008, linha="ouro"), 0, luz=True)
    c.peca(gt, c.tinta([(tx - 1.3, ty - 0.52, zt), (tx - 1.3, ty + 0.3, zt), (tx + 0.1, ty + 0.3, zt)][0:2], 0.008, linha="metal") if False else
           c.tinta([(tx - 1.25, ty - 0.45, zt), (tx - 1.25, ty + 0.3, zt)], 0.008, linha="metal"), 0, luz=True)
    c.peca(gt, c.tinta([(tx - 1.25, ty - 0.45, zt), (tx + 0.15, ty - 0.45, zt)], 0.008, linha="metal"), 0, luz=True)
    # linha do gráfico + ponto percorrendo
    pts = [(tx - 1.2, ty - 0.3), (tx - 0.95, ty - 0.12), (tx - 0.75, ty - 0.22), (tx - 0.5, ty + 0.05), (tx - 0.3, ty - 0.05),
           (tx - 0.05, ty + 0.22), (tx + 0.1, ty + 0.12)]
    c.peca(gt, c.tinta([(x, y, zt) for x, y in pts], 0.018, linha="verde_luz"), 0, luz=True)
    gp = c.grupo("ponto_grafico", pivo=(pts[0][0], pts[0][1], zt))
    c.peca(gp, c.esfera((pts[0][0], pts[0][1], zt + 0.01), 0.04, "ambar", segs=6, aneis=4), 0, luz=True)

    def f_pt(q):
        u = (q / LOOP) * (len(pts) - 1)
        i = min(int(u), len(pts) - 2)
        t = u - i
        return {"px": lerp(pts[i][0], pts[i + 1][0], t) - pts[0][0], "py": lerp(pts[i][1], pts[i + 1][1], t) - pts[0][1], "pz": 0.0}
    anim_f(c, gp, f_pt, passo=6)
    # candles
    for k in range(6):
        cx = tx + 0.45 + k * 0.2
        up = k % 2 == 0
        h = [0.34, 0.22, 0.4, 0.28, 0.36, 0.2][k]
        base_y = ty - 0.45
        gc = c.grupo(f"candle{k}", pivo=(cx, base_y, zt))
        col = "verde_luz" if up else "vermelho_luz"
        c.peca(gc, c.caixa((cx, base_y + h / 2, zt), (0.1, h, 0.012), col), 0, luz=True)
        c.peca(gc, c.caixa((cx, base_y + h / 2, zt), (0.014, h + 0.12, 0.012), col), 0, luz=True)
        c.oscilar(gc, "esc", "y", 0.35, ciclos=1 + (k % 2), fase=k * 0.17)
    # setas
    ax = tx + 1.12
    gup = c.grupo("seta_alta", pivo=(ax, ty - 0.1, zt))
    c.peca(gup, c.poligonos([[(ax - 0.09, ty - 0.02, zt), (ax + 0.09, ty - 0.02, zt), (ax, ty + 0.14, zt)],
                             [(ax - 0.035, ty - 0.2, zt), (ax + 0.035, ty - 0.2, zt), (ax + 0.035, ty - 0.02, zt), (ax - 0.035, ty - 0.02, zt)]],
                            "verde_luz"), 0, luz=True)
    c.piscar(gup, [(0, 60), (120, 180)])
    gdn = c.grupo("seta_baixa", pivo=(ax, ty - 0.2, zt))
    c.peca(gdn, c.poligonos([[(ax + 0.09, ty - 0.08, zt), (ax - 0.09, ty - 0.08, zt), (ax, ty - 0.26, zt)][::1],
                             [(ax + 0.035, ty + 0.1, zt), (ax - 0.035, ty + 0.1, zt), (ax - 0.035, ty - 0.08, zt), (ax + 0.035, ty - 0.08, zt)]],
                            "vermelho_luz"), 0, luz=True)
    c.piscar(gdn, [(60, 120), (180, 239)])
    # lâmpadas do telão (marquise)
    ba = c.grupo("marquise_a")
    bb = c.grupo("marquise_b")
    pa, pb = [], []
    n = 12
    for i in range(n + 1):
        xx = tx - tw / 2 - 0.05 + (tw + 0.1) * i / n
        (pa if i % 2 == 0 else pb).extend([(xx, ty + th / 2 + 0.1), (xx, ty - th / 2 - 0.1)])
    for gg, lst in ((ba, pa), (bb, pb)):
        for x_, y_ in lst:
            c.peca(gg, c.esfera((x_, y_, W + 0.1), 0.03, "ambar", segs=5, aneis=3), 0, luz=True)
    c.piscar(ba, [(a, a + 20) for a in range(0, LOOP, 40)])
    c.piscar(bb, [(a + 20, a + 40) for a in range(0, LOOP, 40)])
    # letreiro correndo
    ty2 = 1.2
    c.peca(g, c.caixa((0, ty2, W + 0.06), (14, 0.24, 0.05), "telao"), 0.0, luz=True)
    c.peca(g, c.caixa((0, ty2 + 0.14, W + 0.07), (14, 0.025, 0.05), "ouro"), 0)
    c.peca(g, c.caixa((0, ty2 - 0.14, W + 0.07), (14, 0.025, 0.05), "ouro"), 0)
    gl = c.grupo("letreiro")
    palavras = [("DOG3", "ambar"), ("+ 3%", "verde_luz"), ("VALE1", "ambar"), ("- 1%", "vermelho_luz"), ("OURO", "ambar"), ("+ 5%", "verde_luz")]
    unid = 0.0
    alt = 0.11
    larg_l = alt * 0.92
    cur = []
    for txt, col in palavras:
        cur.append((txt, col, unid + len(txt) * larg_l / 2))
        unid += len(txt) * larg_l + 0.35
    P = unid
    for rep in range(4):
        for txt, col, cx_ in cur:
            texto(c, gl, txt, (-3.8 + rep * P + cx_ - alt * 0.3 * len(txt) * 0.0, ty2, W + 0.09), alt, col, traco=0.014)
    anim_f(c, gl, lambda q: {"px": -P * q / LOOP}, passo=20)
    # relógio
    cx_, cy_ = 2.55, 2.55
    c.peca(g, c.cilindro((cx_, cy_, W + 0.04), 0.06, 0.28, "ouro", eixo="z", segs=18), 0.008)
    c.peca(g, c.cilindro((cx_, cy_, W + 0.095), 0.02, 0.25, "branco", eixo="z", segs=18), 0)
    for i in range(12):
        a = i * math.pi / 6
        c.peca(g, c.tinta([(cx_ + 0.2 * math.sin(a), cy_ + 0.2 * math.cos(a), W + 0.12), (cx_ + 0.23 * math.sin(a), cy_ + 0.23 * math.cos(a), W + 0.12)],
                          0.012, linha="preto"), 0)
    gm = c.grupo("rel_min", pivo=(cx_, cy_, W + 0.13))
    c.peca(gm, c.poligonos([[(cx_ - 0.012, cy_, W + 0.13), (cx_ + 0.012, cy_, W + 0.13), (cx_ + 0.008, cy_ + 0.19, W + 0.13), (cx_ - 0.008, cy_ + 0.19, W + 0.13)]],
                           "preto"), 0)
    c.girar(gm, "z", -1)
    gsec = c.grupo("rel_seg", pivo=(cx_, cy_, W + 0.14))
    c.peca(gsec, c.poligonos([[(cx_ - 0.005, cy_ - 0.05, W + 0.14), (cx_ + 0.005, cy_ - 0.05, W + 0.14), (cx_ + 0.004, cy_ + 0.21, W + 0.14),
                               (cx_ - 0.004, cy_ + 0.21, W + 0.14)]], "vermelho"), 0)
    c.girar(gsec, "z", -4)
    # ---------------------------------------------------------------- mesa de operadores (esq.)
    dx, dz = -1.85, -1.75
    g2 = c.grupo("mesa_op")
    c.peca(g2, c.caixa((dx, 0.68, dz), (1.7, 0.06, 0.7), "lambri", chanfro=0.015), 0.01)
    for sx_ in (-0.78, 0.78):
        c.peca(g2, c.caixa((dx + sx_, 0.33, dz), (0.06, 0.66, 0.6), "grafite"), 0.006)
    for k, mx in enumerate((-0.4, 0.4)):
        c.peca(g2, c.caixa((dx + mx, 0.96, dz - 0.1), (0.5, 0.32, 0.04), "grafite", chanfro=0.01), 0.008)
        c.peca(g2, c.caixa((dx + mx, 0.8, dz - 0.1), (0.06, 0.12, 0.05), "metal"), 0.003)
        c.peca(g2, c.caixa((dx + mx, 0.74, dz + 0.12), (0.34, 0.02, 0.12), "metal"), 0.003)
        c.peca(g2, retangulo(c, dx + mx, 0.96, dz - 0.075, 0.44, 0.26, "telao"), 0, luz=True)
        gmn = c.grupo(f"monitor{k}", pivo=(dx + mx, 0.84, dz - 0.07))
        cols = [(-0.15, 0.09, "verde_luz"), (-0.05, 0.04, "vermelho_luz"), (0.05, 0.12, "verde_luz"), (0.15, 0.07, "ambar")]
        for ox, hh, col in cols:
            c.peca(gmn, c.caixa((dx + mx + ox, 0.84 + hh / 2, dz - 0.07), (0.05, hh, 0.005), col), 0, luz=True)
        c.oscilar(gmn, "esc", "y", 0.3, ciclos=2 + k, fase=k * 0.3)
    # cadeira
    c.peca(g2, c.cilindro((dx - 0.1, 0.0, dz + 0.65), 0.45, 0.03, "metal", segs=5), 0.004)
    c.peca(g2, c.cilindro((dx - 0.1, 0.45, dz + 0.65), 0.07, 0.24, "vermelho", segs=8), 0.008)
    c.peca(g2, c.caixa((dx - 0.1, 0.78, dz + 0.9), (0.4, 0.4, 0.07), "vermelho", chanfro=0.02), 0.008)
    c.peca(g2, c.cilindro((dx - 0.1, 0.0, dz + 0.65), 0.03, 0.26, "metal", segs=6), 0.004)
    # ---------------------------------------------------------------- mesa de vidro + telefone + touro + moeda
    gx, gz = 1.95, -0.45
    g3 = c.grupo("mesa_vidro")
    c.peca(g3, c.cilindro((gx, 0.72, gz), 0.035, 0.62, "vidro", segs=18), 0.01)
    c.peca(g3, c.toro((gx, 0.74, gz), 0.62, 0.02, "ouro", segs=18, segs_tubo=4), 0.004)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        c.peca(g3, c.tubo([(gx + 0.45 * math.cos(a), 0.72, gz + 0.45 * math.sin(a)), (gx + 0.4 * math.cos(a), 0.0, gz + 0.4 * math.sin(a))],
                          0.03, segs=6, linhas="ouro"), 0.004)
    c.peca(g3, c.cilindro((gx, 0.0, gz), 0.03, 0.4, "ouro", segs=14), 0.004)
    # jornal
    c.peca(g3, c.caixa((gx - 0.28, 0.77, gz + 0.2), (0.32, 0.012, 0.24), "papel", rot=(0, 15, 0)), 0.004)
    c.peca(g3, c.tinta([(gx - 0.38, 0.79, gz + 0.22), (gx - 0.2, 0.79, gz + 0.16)], 0.02, linha="vermelho", normal=(0, 1, 0)), 0)
    # touro dourado (estatueta)
    bx_, bz_ = gx + 0.3, gz - 0.05
    c.peca(g3, c.caixa((bx_, 0.83, bz_), (0.24, 0.1, 0.1), "ouro", chanfro=0.015), 0.006)
    c.peca(g3, c.esfera((bx_ - 0.12, 0.88, bz_), 0.06, "ouro", segs=7, aneis=5), 0.004)
    c.peca(g3, c.tubo([(bx_ - 0.15, 0.9, bz_ - 0.03), (bx_ - 0.2, 0.96, bz_ - 0.06)], 0.01, segs=4, linhas="ouro"), 0.002)
    c.peca(g3, c.tubo([(bx_ - 0.15, 0.9, bz_ + 0.03), (bx_ - 0.2, 0.96, bz_ + 0.06)], 0.01, segs=4, linhas="ouro"), 0.002)
    for lx, lz in ((-0.08, -0.03), (-0.08, 0.03), (0.08, -0.03), (0.08, 0.03)):
        c.peca(g3, c.cilindro((bx_ + lx, 0.76, bz_ + lz), 0.06, 0.018, "ouro", segs=5), 0)
    # moeda girando
    gmo = c.grupo("moeda", pivo=(gx - 0.05, 0.9, gz - 0.2))
    c.peca(gmo, c.cilindro((gx - 0.05, 0.9, gz - 0.2), 0.012, 0.09, "ouro", eixo="z", segs=12), 0.004)
    c.peca(gmo, c.cilindro((gx - 0.05, 0.9, gz - 0.188), 0.004, 0.06, "ambar", eixo="z", segs=10), 0, luz=True)
    c.girar(gmo, "y", 1)
    c.oscilar(gmo, "pos", "y", 0.03, ciclos=2)
    # telefone
    px_, pz_ = gx + 0.0, gz + 0.1
    gph = c.grupo("telefone", pivo=(px_, 0.78, pz_))
    c.peca(gph, c.caixa((px_, 0.805, pz_), (0.26, 0.05, 0.2), "vermelho", chanfro=0.015), 0.008)
    c.peca(gph, c.caixa((px_, 0.86, pz_), (0.28, 0.05, 0.07), "vermelho", chanfro=0.015), 0.008)
    c.peca(gph, c.cilindro((px_ - 0.12, 0.85, pz_), 0.04, 0.035, "grafite", segs=6), 0.003)
    c.peca(gph, c.cilindro((px_ + 0.12, 0.85, pz_), 0.04, 0.035, "grafite", segs=6), 0.003)
    c.peca(gph, c.cilindro((px_, 0.83, pz_ + 0.03), 0.01, 0.045, "branco", segs=8), 0.002)

    def f_ring(q):
        for q0 in (40, 150):
            if q0 <= q < q0 + 34:
                return {"rz": 6 * math.sin((q - q0) * 1.9), "px": 0.01 * math.sin((q - q0) * 2.7)}
        return {"rz": 0.0, "px": 0.0}
    anim_f(c, gph, f_ring, passo=1)
    garc = c.grupo("ondas_tel", pivo=(px_, 0.95, pz_))
    for r in (0.12, 0.2):
        c.peca(garc, c.tinta([(px_ + r * math.cos(a), 0.95 + r * math.sin(a), pz_ + 0.12) for a in [0.3 + i * 0.35 for i in range(7)]], 0.012,
                             linha="ambar"), 0, luz=True)
    anim_f(c, garc, lambda q: {"s": 1.0 if any(q0 <= q < q0 + 34 and (q - q0) % 10 < 6 for q0 in (40, 150)) else 0.001}, passo=1)
    # ---------------------------------------------------------------- sino da bolsa
    sx_, sz_ = -1.0, -0.35
    gb = c.grupo("sino_base")
    c.peca(gb, c.cilindro((sx_, 0.0, sz_), 0.06, 0.2, "ouro", segs=10), 0.006)
    c.peca(gb, c.cilindro((sx_, 0.06, sz_), 0.7, 0.03, "metal", segs=6), 0.004)
    c.peca(gb, c.caixa((sx_, 0.78, sz_), (0.3, 0.03, 0.03), "metal"), 0.003)
    gs_ = c.grupo("sino", pivo=(sx_, 0.78, sz_))
    c.peca(gs_, c.esfera((sx_, 0.62, sz_), 0.17, "ouro", segs=10, aneis=6, escala=(1, 1.05, 1)), 0.008)
    c.peca(gs_, c.cilindro((sx_, 0.45, sz_), 0.04, 0.2, "ouro", segs=10), 0.004)
    c.peca(gs_, c.tubo([(sx_, 0.78, sz_), (sx_, 0.8, sz_)], 0.01, segs=4, linhas="ouro"), 0.002)
    c.peca(gs_, c.poligonos([[(sx_ - 0.05, 0.65, sz_ + 0.165), (sx_ + 0.05, 0.65, sz_ + 0.165), (sx_ + 0.03, 0.72, sz_ + 0.15)]], "ambar"), 0, luz=True)
    c.peca(gs_, c.esfera((sx_, 0.5, sz_), 0.035, "grafite", segs=5, aneis=3), 0.003)

    def f_sino(q):
        for q0 in (80, 180):
            if q0 <= q < q0 + 40:
                t = (q - q0) / 40.0
                return {"rz": 24 * (1 - t) * math.sin((q - q0) * 0.9)}
        return {"rz": 0.0}
    anim_f(c, gs_, f_sino, passo=1)
    gdi = c.grupo("ding", pivo=(sx_, 0.62, sz_))
    for r in (0.24, 0.32):
        c.peca(gdi, c.tinta([(sx_ + r * math.cos(a), 0.62 + r * math.sin(a), sz_ + 0.1) for a in [0.4 + i * 0.3 for i in range(5)]], 0.012,
                            linha="ambar"), 0, luz=True)
    anim_f(c, gdi, lambda q: {"s": 1.0 if any(q0 <= q < q0 + 30 and (q - q0) % 10 < 5 for q0 in (80, 180)) else 0.001}, passo=1)
    # ---------------------------------------------------------------- plantas
    for k, (x, z) in enumerate(((-3.1, -1.0), (3.0, -1.4))):
        c.peca("sala", c.cilindro((x, 0.0, z), 0.34, 0.24, "vaso", r_topo=0.19, segs=10), 0.008)
        c.peca("sala", c.toro((x, 0.34, z), 0.2, 0.02, "vaso", segs=10, segs_tubo=4), 0.003)
        gp_ = c.grupo(f"planta{k}", pivo=(x, 0.36, z))
        for i in range(7):
            a = 2 * math.pi * i / 7 + k
            ex, ez = x + 0.2 * math.cos(a), z + 0.2 * math.sin(a)
            c.peca(gp_, c.tubo([(x, 0.34, z), (x + 0.05 * math.cos(a), 0.8 + 0.1 * (i % 3), z + 0.05 * math.sin(a)), (ex, 1.0 + 0.12 * (i % 3), ez)],
                               0.012, segs=4, linhas="folha"), 0.003)
            c.peca(gp_, c.esfera((ex, 1.05 + 0.12 * (i % 3), ez), 0.15, "folha", segs=6, aneis=4, escala=(1.0, 0.35, 1.0)), 0.006)
        c.oscilar(gp_, "rot", "z", 2.2, ciclos=2, fase=k * 0.4)
    # ---------------------------------------------------------------- pêndulos
    for k, x in enumerate((-0.9, 1.75)):
        gl_ = c.grupo(f"pendente{k}", pivo=(x, 3.1, -1.3))
        c.peca(gl_, c.tubo([(x, 3.1, -1.3), (x, 2.55, -1.3)], 0.008, segs=4, linhas="metal"), 0)
        c.peca(gl_, c.cilindro((x, 2.35, -1.3), 0.2, 0.22, "verde", r_topo=0.06, segs=10), 0.008)
        c.peca(gl_, c.esfera((x, 2.3, -1.3), 0.06, "ambar", segs=6, aneis=4), 0, luz=True)
        c.oscilar(gl_, "rot", "z", 3.0, ciclos=1, fase=k * 0.5)
    # ---------------------------------------------------------------- papéis voando (evento)
    for k, (x0, q0) in enumerate(((-0.5, 20), (0.6, 70), (1.2, 140))):
        gpp = c.grupo(f"papel{k}", pivo=(x0, 3.0, -1.0))
        c.peca(gpp, c.caixa((x0, 3.0, -1.0), (0.16, 0.2, 0.006), "papel"), 0.0)
        c.peca(gpp, c.tinta([(x0 - 0.05, 3.03, -0.995), (x0 + 0.05, 3.03, -0.995)], 0.012, linha="vermelho"), 0)

        def f_pap(q, x0=x0, q0=q0, k=k):
            t = ((q - q0) % LOOP)
            if t < 90:
                u = t / 90.0
                return {"py": -3.0 * u, "px": 0.35 * math.sin(u * 7 + k), "rz": 40 * math.sin(u * 6 + k), "ry": 120 * u, "s": 1.0}
            return {"py": 0.0, "px": 0.0, "rz": 0.0, "ry": 0.0, "s": 0.001}
        anim_f(c, gpp, f_pap, passo=3)
    # ---------------------------------------------------------------- porta
    dxp = 3.5
    c.peca("sala", c.caixa((dxp, 1.0, W + 0.04), (1.0, 2.0, 0.07), "lambri", chanfro=0.02), 0.01)
    c.peca("sala", c.caixa((dxp, 1.0, W + 0.085), (0.38, 1.5, 0.02), "grafite"), 0.004)
    c.peca("sala", c.caixa((dxp - 0.22, 1.0, W + 0.085), (0.015, 1.7, 0.02), "ouro"), 0)
    c.peca("sala", c.esfera((dxp + 0.3, 1.0, W + 0.1), 0.04, "ouro", segs=6, aneis=4), 0.002)
    c.peca("sala", retangulo(c, dxp, 2.15, W + 0.085, 0.5, 0.1, "telao"), 0, luz=True)
    gsa = c.grupo("saida_luz")
    texto(c, gsa, "SAIDA", (dxp, 2.15, W + 0.09), 0.07, "verde_luz", traco=0.012)
    c.piscar(gsa, [(0, 200)])
    # âncoras
    c.ancora("parede", (-0.5, 2.3, W + 0.1), 0.6)
    c.ancora("teto", (0.0, 3.1, -1.5), 3.4)
    c.ancora("chao_e", (-2.0, 0.0, 0.8), 0.8)
    c.ancora("chao_d", (2.4, 0.0, 0.9), 0.8)
    c.ancora("mesa", (gx, 0.78, gz), 0.5)
    c.ancora("porta", (dxp, 1.0, W + 0.12), 0.5)


def main():
    a = args_padrao("lazer_cachorro_dalmata")
    c = Cena("lazer_cachorro_dalmata", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
