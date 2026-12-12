#!/usr/bin/env python3
"""Lazer do Vira-lata Caramelo: quintal de bairro brasileiro (muro com grafite, casinha de cachorro, varal, pipa,
mangueira, poste com fiação e tênis pendurado, carrinho de pipoca, hidrante, bola quicando, gato no muro).

  /tmp/bvenv/bin/python tools/cenarios/lazer_cachorro_caramelo.py -o /tmp/cenarios/lazer_cachorro_caramelo.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _cachorro_comum import (anim_f, bandeirola_fio, ceu, disco_chao, estrelas, fumaca, janela_t,  # noqa: E402
                                   nuvem, osso, pegada, raios_sol, retangulo, smooth, vagalumes)

PALETA = {
    "ceu_d1": plano("62BDF0"), "ceu_d2": plano("BDE8F8"),
    "ceu_t1": plano("8A5FA0"), "ceu_t2": plano("FFA866"),
    "ceu_n1": plano("141C4A"), "ceu_n2": plano("2C3A80"),
    "sol": plano("FFE27A"), "sol_raio": plano("FFC93C"), "lua": plano("FFF4C8"), "lua_c": plano("E6DDB0"),
    "nuvem_d": plano("FFFFFF"), "nuvem_t": plano("FFD6B0"), "nuvem_n": plano("55639F"),
    "luz": plano("FFE48A"),
    "muro": tons("EBCB7E", 0.12, 0.24, 0.10), "muro2": tons("5FA9CC", 0.16, 0.30, 0.12),
    "rosa": tons("E88FAA", 0.14, 0.28, 0.18), "verde2": tons("9ED56B", 0.16, 0.30, 0.15),
    "telha": tons("C65A32", 0.18, 0.34, 0.20), "calcada": tons("BDB8AA", 0.14, 0.28, 0.15),
    "grama": tons("5FAE4B", 0.18, 0.34, 0.15), "terra": tons("B98B59", 0.14, 0.28, 0.12),
    "madeira": tons("8E5C36", 0.20, 0.36, 0.18), "vermelho": tons("D9433A", 0.18, 0.34, 0.22),
    "amarelo": tons("F5C730", 0.16, 0.30, 0.22), "folha": tons("3F9040", 0.20, 0.38, 0.18),
    "tronco": tons("6E452A", 0.18, 0.34, 0.10), "branco": tons("F6F3EA", 0.10, 0.22, 0.0),
    "metal": tons("8F9AA8", 0.20, 0.38, 0.35), "grafite": tons("3C4250", 0.20, 0.35, 0.18),
    "vidro": tons("7DB9D8", 0.15, 0.28, 0.25),
}

ZM = -1.60  # muro
ZC = -2.40  # casas ao fundo
YM = 0.92   # altura do muro


def tufos(c, g, pts, s=0.07):
    polis = []
    for x, z in pts:
        for a in (-0.6, 0.0, 0.6):
            h = s * (1.4 if a == 0 else 1.0)
            polis.append([(x - s * .18 + a * s * .3, 0.0, z), (x + s * .18 + a * s * .3, 0.0, z), (x + a * s * .9, h, z)])
    c.peca(g, c.poligonos(polis, "grama"), 0)


def construir(c: Cena):
    rng = c.rng
    # ============================================================ céu (3 períodos)
    ceu(c, {"dia": [("ceu_d1", 3.0, 12.0), ("ceu_d2", -1.0, 3.0)],
            "tarde": [("ceu_t1", 3.4, 12.0), ("ceu_t2", -1.0, 3.4)],
            "noite": [("ceu_n1", 3.0, 12.0), ("ceu_n2", -1.0, 3.0)]})
    c.peca("ceu_dia", c.cilindro((-2.3, 3.3, -7.3), 0.02, 0.55, "sol", eixo="z", segs=20), 0, luz=True)
    raios_sol(c, "raios_dia", "ceu_dia", (-2.3, 3.3, -7.28), 0.66, 1.0, 12, "sol_raio")
    c.peca("ceu_tarde", c.cilindro((1.6, 2.3, -7.3), 0.02, 0.85, "sol", eixo="z", segs=24), 0, luz=True)
    raios_sol(c, "raios_tarde", "ceu_tarde", (1.6, 2.3, -7.28), 0.95, 1.4, 14, "sol_raio", voltas=-1)
    c.peca("ceu_noite", c.cilindro((2.0, 3.4, -7.3), 0.02, 0.7, "lua", eixo="z", segs=24), 0, luz=True)
    for dx, dy, r in ((-0.2, 0.15, 0.13), (0.22, -0.18, 0.10), (0.1, 0.30, 0.07)):
        c.peca("ceu_noite", c.cilindro((2.0 + dx, 3.4 + dy, -7.28), 0.01, r, "lua_c", eixo="z", segs=10), 0, luz=True)
    estrelas(c, "ceu_noite", [(-3.4, 3.6, .15), (-0.7, 3.5, .17), (0.5, 4.6, .13), (4.1, 4.2, .15), (3.3, 2.9, .12),
                              (-2.2, 4.4, .12), (-4.6, 2.8, .1), (-1.5, 2.6, .1), (0.0, 3.0, .09), (5.0, 3.4, .12),
                              (-5.6, 4.2, .12), (1.2, 3.7, .1)], "lua", n_anim=4)
    for k, (y, esc, fase) in enumerate(((3.6, 1.5, 0.1), (4.5, 1.0, 0.6))):
        nuvem(c, f"nuvem_d{k}", "ceu_dia", y, -6.5 - k * 0.2, esc, "nuvem_d", fase=fase, span=(-11, 11))
    nuvem(c, "nuvem_t0", "ceu_tarde", 3.0, -6.5, 1.6, "nuvem_t", fase=0.3, span=(-11, 11))
    nuvem(c, "nuvem_n0", "ceu_noite", 3.7, -6.5, 1.4, "nuvem_n", fase=0.2, span=(-11, 11))

    # ============================================================ prédios distantes + casas coloridas
    c.grupo("fundo")
    for x, w, h in ((-0.9, 0.75, 3.2), (3.7, 0.85, 3.0), (-4.3, 0.8, 2.9)):
        c.peca("fundo", c.caixa((x, h / 2, -4.0), (w, h, 0.5), "metal"), 0.01, plano=True)
        for r in range(int((h - 1.6) / 0.30)):
            for q in (-1, 0, 1):
                c.peca("fundo", retangulo(c, x + q * w * 0.27, 1.55 + r * 0.30, -3.74, 0.10, 0.15, "vidro"), 0)
    casas = [(-4.3, 1.4, 2.2, "rosa", "duas"), (-2.9, 1.3, 2.65, "muro2", "laje"), (-1.5, 1.3, 1.95, "verde2", "duas"),
             (-0.2, 1.2, 2.35, "muro", "laje"), (1.15, 1.3, 1.8, "branco", "duas"), (2.6, 1.5, 2.45, "rosa", "laje"),
             (4.1, 1.3, 2.05, "verde2", "duas")]
    jan = []
    for x, w, h, cor, tel in casas:
        c.peca("fundo", c.caixa((x, h / 2, ZC), (w, h, 0.2), cor), 0.008, plano=True)
        if tel == "duas":
            c.peca("fundo", c.extrudar([(-w / 2 - 0.08, 0), (w / 2 + 0.08, 0), (0, 0.38)], 0.34, "telha", origem=(x, h, ZC)),
                   0.008, plano=True)
        else:
            c.peca("fundo", c.caixa((x, h + 0.04, ZC), (w + 0.06, 0.08, 0.26), "branco"), 0.006, plano=True)
        jx, jy = x + (w * 0.18 if tel == "duas" else 0), h - 0.62
        c.peca("fundo", retangulo(c, jx, jy, ZC + 0.102, 0.42, 0.48, "branco"), 0)
        c.peca("fundo", retangulo(c, jx, jy, ZC + 0.104, 0.33, 0.39, "vidro"), 0)
        c.peca("fundo", c.tinta([(jx, jy - 0.195, ZC + 0.105), (jx, jy + 0.195, ZC + 0.105)], 0.016, linha="branco"), 0)
        c.peca("fundo", c.tinta([(jx - 0.165, jy, ZC + 0.105), (jx + 0.165, jy, ZC + 0.105)], 0.016, linha="branco"), 0)
        jan.append((jx, jy))
    c.peca("fundo", c.cilindro((-2.9, 2.75, ZC), 0.5, 0.30, "metal", segs=12), 0.008)
    c.peca("fundo", c.cilindro((-2.9, 3.25, ZC), 0.08, 0.32, "muro2", r_topo=0.0, segs=12), 0.008)
    c.peca("fundo", c.cilindro((2.6, 2.5, ZC), 0.7, 0.012, "grafite", segs=4), 0.0)
    for k in range(3):
        c.peca("fundo", c.tinta([(2.6 - 0.22 + 0.04 * k, 2.9 + 0.12 * k, ZC + 0.02),
                                 (2.6 + 0.22 - 0.04 * k, 2.9 + 0.12 * k, ZC + 0.02)], 0.014, linha="grafite"), 0)
    c.peca("fundo", c.esfera((-1.5, 2.2, ZC + 0.25), 0.2, "branco", segs=10, aneis=6, escala=(1, 1, 0.35)), 0.006)
    c.peca("fundo", c.cilindro((-1.5, 2.05, ZC + 0.1), 0.08, 0.015, "metal", segs=4), 0)
    c.peca("fundo", c.caixa((-0.2, 1.75, ZC + 0.18), (0.8, 0.07, 0.2), "branco"), 0.006)
    for k in range(5):
        c.peca("fundo", c.tinta([(-0.55 + k * 0.175, 1.78, ZC + 0.285), (-0.55 + k * 0.175, 2.02, ZC + 0.285)], 0.014,
                                linha="branco"), 0)
    for cx in (-0.45, 0.05):
        c.peca("fundo", c.cilindro((cx, 1.79, ZC + 0.2), 0.1, 0.07, "telha", r_topo=0.09, segs=8), 0.005)
        c.peca("fundo", c.esfera((cx, 1.95, ZC + 0.2), 0.1, "folha", segs=8, aneis=5), 0.005)
    # janelas acesas à noite
    for k in (1, 4, 5):
        g = c.grupo(f"janela_luz{k}", periodo="noite")
        j = jan[k]
        c.peca(g, retangulo(c, j[0], j[1], ZC + 0.108, 0.33, 0.39, "luz"), 0, luz=True)
        c.peca(g, c.tinta([(j[0], j[1] - 0.195, ZC + 0.11), (j[0], j[1] + 0.195, ZC + 0.11)], 0.016, linha="madeira"), 0,
               luz=True)
        a = 30 + 47 * k % 140
        c.piscar(g, [(0, a), (a + 50, LOOP)])
    gl = c.grupo("luzes_fixas", periodo="noite")
    for k in (0, 2, 3, 6):
        j = jan[k]
        c.peca(gl, retangulo(c, j[0], j[1], ZC + 0.108, 0.33, 0.39, "luz"), 0, luz=True)
        c.peca(gl, c.tinta([(j[0], j[1] - 0.195, ZC + 0.11), (j[0], j[1] + 0.195, ZC + 0.11)], 0.016, linha="madeira"), 0,
               luz=True)
    for x, w, h in ((-0.9, 0.75, 3.2), (3.7, 0.85, 3.0), (-4.3, 0.8, 2.9)):
        for r in range(int((h - 1.6) / 0.30)):
            for q in (-1, 0, 1):
                if (r + q) % 2 == 0:
                    c.peca(gl, retangulo(c, x + q * w * 0.27, 1.55 + r * 0.30, -3.73, 0.10, 0.15, "luz"), 0, luz=True)

    # ============================================================ chão
    g = c.grupo("chao")
    c.peca(g, c.caixa((0, -0.05, 0.4), (12.0, 0.1, 5.6), "terra"), 0, plano=True)
    c.peca(g, c.caixa((0, 0.015, -1.25), (11.6, 0.04, 0.62), "calcada"), 0, plano=True)
    for i in range(-14, 15):
        c.peca(g, c.tinta([(i * 0.4, 0.036, -1.56), (i * 0.4, 0.036, -0.94)], 0.012, normal=(0, 1, 0), linha="grafite"), 0)
    c.peca(g, c.tinta([(-5.8, 0.036, -1.25), (5.8, 0.036, -1.25)], 0.012, normal=(0, 1, 0), linha="grafite"), 0)
    manchas = []
    for k in range(16):
        x, z = rng.uniform(-5.2, 5.2), rng.uniform(-0.8, 2.2)
        if abs(x) < 0.85 and -0.7 < z < 0.9:
            continue
        manchas.append(disco_chao(c, x, z, rng.uniform(0.25, 0.6), "grama", n=8, esc_z=0.7, rot=rng.uniform(0, 45)))
    c.peca(g, c.juntar_obs(manchas), 0)
    tufos(c, g, [(rng.uniform(-5, 5), rng.uniform(-0.8, 2.2)) for _ in range(28)])
    for x, z, r in ((-0.9, 1.55, -20), (-0.62, 1.2, 15), (-1.05, 0.8, -10), (0.95, 1.65, 10), (1.2, 1.3, -15)):
        pegada(c, g, (x, 0.0, z), 0.09, "madeira", rot=r)
    for k in range(5):
        c.peca(g, c.esfera((rng.uniform(-5, 5), 0.012, rng.uniform(-0.6, 2.1)), rng.uniform(0.03, 0.05), "calcada", segs=5,
                           aneis=3, escala=(1, 0.6, 1)), 0.003)

    # ============================================================ muro com grafite e portão
    g = c.grupo("muro")
    for xa, xb in ((-5.0, -0.42), (1.12, 5.0)):
        cx, w = (xa + xb) / 2, xb - xa
        c.peca(g, c.caixa((cx, 0.21, ZM), (w, 0.42, 0.18), "muro2"), 0.008, plano=True)
        c.peca(g, c.caixa((cx, 0.67, ZM), (w, 0.50, 0.18), "muro"), 0.008, plano=True)
        c.peca(g, c.caixa((cx, YM + 0.04, ZM), (w, 0.08, 0.26), "calcada"), 0.008, plano=True)
        for yy in (0.18, 0.6):
            c.peca(g, c.tinta([(xa, yy, ZM + 0.092), (xb, yy, ZM + 0.092)], 0.007, linha="grafite"), 0)
    for px in (-0.42, 1.12):  # pilares
        c.peca(g, c.caixa((px, 0.62, ZM), (0.22, 1.24, 0.26), "muro"), 0.01, plano=True)
        c.peca(g, c.caixa((px, 1.27, ZM), (0.30, 0.07, 0.34), "calcada"), 0.008, plano=True)
        c.peca(g, c.esfera((px, 1.38, ZM), 0.075, "calcada", segs=8, aneis=4), 0.006)
    bx, by = -3.55, 0.62  # reboco caído mostrando tijolo
    c.peca(g, retangulo(c, bx, by, ZM + 0.093, 0.46, 0.26, "telha"), 0)
    for r in range(4):
        c.peca(g, c.tinta([(bx - 0.23, by - 0.11 + r * 0.075, ZM + 0.095), (bx + 0.23, by - 0.11 + r * 0.075, ZM + 0.095)],
                          0.006, linha="muro"), 0)
        for q in range(3):
            xx = bx - 0.17 + q * 0.17 + (0.085 if r % 2 else 0)
            c.peca(g, c.tinta([(xx, by - 0.11 + r * 0.075, ZM + 0.095), (xx, by - 0.036 + r * 0.075, ZM + 0.095)], 0.006,
                              linha="muro"), 0)
    zg = ZM + 0.097  # grafites
    hx, hy, hs = 1.62, 0.70, 0.17
    pts = [(hx + hs * 0.9 * math.sin(t) ** 3, hy + hs * (0.8 * math.cos(t) - 0.35 * math.cos(2 * t) - 0.12 * math.cos(3 * t)
                                                          - 0.05 * math.cos(4 * t)), zg) for t in
           [i * 2 * math.pi / 24 for i in range(24)]]
    c.peca(g, c.tinta(pts, 0.03, linha="vermelho", fechado=True), 0)
    sx, sy, sr = -2.40, 0.74, 0.12
    star = [(sx + (sr if i % 2 == 0 else sr * 0.45) * math.sin(i * math.pi / 5),
             sy + (sr if i % 2 == 0 else sr * 0.45) * math.cos(i * math.pi / 5), zg) for i in range(10)]
    c.peca(g, c.tinta(star, 0.025, linha="amarelo", fechado=True), 0)
    fx, fy = -3.0, 0.78  # cara de cachorro
    cab = [(fx + 0.15 * math.cos(t), fy + 0.13 * math.sin(t), zg) for t in [i * 2 * math.pi / 16 for i in range(16)]]
    c.peca(g, c.tinta(cab, 0.018, linha="grafite", fechado=True), 0)
    for s_ in (-1, 1):
        c.peca(g, c.tinta([(fx + s_ * 0.13, fy + 0.07, zg), (fx + s_ * 0.22, fy + 0.0, zg), (fx + s_ * 0.2, fy - 0.12, zg),
                           (fx + s_ * 0.13, fy - 0.04, zg)], 0.018, linha="grafite"), 0)
        c.peca(g, c.tinta([(fx + s_ * 0.06, fy + 0.03, zg), (fx + s_ * 0.06, fy + 0.05, zg)], 0.026, linha="grafite"), 0)
    c.peca(g, c.tinta([(fx - 0.03, fy - 0.03, zg), (fx + 0.03, fy - 0.03, zg), (fx, fy - 0.06, zg)], 0.02, linha="grafite",
                      fechado=True), 0)
    c.peca(g, c.tinta([(fx - 0.06, fy - 0.08, zg), (fx, fy - 0.11, zg), (fx + 0.06, fy - 0.08, zg)], 0.012,
                      linha="vermelho"), 0)
    for n in range(2):  # "AU AU"
        ox = 3.05 + n * 0.62
        c.peca(g, c.tinta([(ox, 0.52, zg), (ox + 0.11, 0.84, zg), (ox + 0.22, 0.52, zg)], 0.034, linha="vermelho"), 0)
        c.peca(g, c.tinta([(ox + 0.05, 0.64, zg), (ox + 0.17, 0.64, zg)], 0.03, linha="vermelho"), 0)
        ux = ox + 0.34
        c.peca(g, c.tinta([(ux, 0.84, zg), (ux, 0.60, zg), (ux + 0.05, 0.53, zg), (ux + 0.14, 0.53, zg), (ux + 0.19, 0.60, zg),
                           (ux + 0.19, 0.84, zg)], 0.034, linha="vermelho"), 0)
    c.peca(g, c.caixa((-0.52, 1.0, ZM + 0.18), (0.16, 0.2, 0.12), "amarelo"), 0.006)  # caixa de correio
    for x in (3.2, 4.1):  # vasos no muro
        c.peca(g, c.cilindro((x, YM + 0.08, ZM), 0.14, 0.09, "telha", r_topo=0.11, segs=8), 0.007)
        c.peca(g, c.esfera((x, YM + 0.32, ZM), 0.13, "folha", segs=8, aneis=5), 0.006)
    c.peca(g, c.cilindro((-1.0, YM + 0.08, ZM), 0.10, 0.045, "vermelho", segs=8), 0.005)  # carretel da pipa
    # portão de ferro (duas folhas; abrem no evento do gato)
    c.peca("muro", c.caixa((0.35, 0.05, ZM), (1.4, 0.10, 0.12), "grafite"), 0.006)
    gx0, gx1 = -0.30, 1.00
    for k in range(2):
        folha = c.grupo(f"portao_folha{k}", pivo=(gx0 if k == 0 else gx1, 0.0, ZM + 0.02))
        xa, xb = (gx0, 0.35) if k == 0 else (0.35, gx1)
        xm = (xa + xb) / 2
        for yy in (0.14, 0.60, 1.05):
            c.peca(folha, c.caixa((xm, yy, ZM + 0.02), (xb - xa - 0.02, 0.05, 0.05), "grafite"), 0.005)
        for i in range(5):
            x = lerp(xa + 0.04, xb - 0.04, i / 4)
            c.peca(folha, c.cilindro((x, 0.14, ZM + 0.02), 0.92, 0.014, "grafite", segs=4), 0.004)
            c.peca(folha, c.cilindro((x, 1.06, ZM + 0.02), 0.05, 0.02, "grafite", r_topo=0.0, segs=4), 0.003)
        if k == 0:
            c.peca(folha, c.esfera((xb - 0.07, 0.62, ZM + 0.06), 0.03, "amarelo", segs=6, aneis=4), 0.004)

    def f_folha(sinal):
        def f(q):
            t = janela_t(q, 118, 140) - janela_t(q, 170, 192)
            return {"ry": sinal * (3.0 * math.sin(2 * math.pi * q / 120) + 36 * smooth(t))}
        return f
    anim_f(c, "portao_folha0", f_folha(1), passo=2)
    anim_f(c, "portao_folha1", f_folha(-1), passo=2)

    # ============================================================ casinha de cachorro
    cx0, cz0 = -1.45, -0.92
    g = c.grupo("casinha")
    zf = cz0 + 0.38
    c.peca(g, c.caixa((cx0, 0.28, cz0), (0.86, 0.56, 0.76), "muro2"), 0.010, plano=True)
    c.peca(g, c.caixa((cx0, 0.03, cz0), (0.92, 0.06, 0.82), "madeira"), 0.007, plano=True)
    c.peca(g, c.extrudar([(-0.52, 0), (0.52, 0), (0, 0.34)], 0.92, "telha", origem=(cx0, 0.56, cz0)), 0.010, plano=True)
    for i in range(1, 8):
        c.peca(g, c.tinta([(cx0 - 0.43 + i * 0.107, 0.06, zf + 0.003), (cx0 - 0.43 + i * 0.107, 0.56, zf + 0.003)], 0.006,
                          linha="grafite"), 0)
    arco = [(cx0 + 0.15 * math.cos(math.pi * i / 8), 0.30 + 0.15 * math.sin(math.pi * i / 8), zf + 0.006) for i in range(9)]
    pol = [(cx0 + 0.15, 0.04, zf + 0.006)] + arco + [(cx0 - 0.15, 0.04, zf + 0.006)]
    c.peca(g, c.poligonos([pol], "preto"), 0)
    c.peca(g, c.tinta(pol, 0.02, afasta=0.004, linha="branco"), 0)
    c.peca(g, c.caixa((cx0, 0.50, zf + 0.025), (0.26, 0.10, 0.03), "madeira"), 0.006)
    c.peca(g, osso(c, (cx0, 0.50, zf + 0.045), 0.17, 0.045, "branco"), 0.004)
    c.peca(g, c.tinta([(cx0 - 0.5, 0.57, zf + 0.012), (cx0, 0.89, zf + 0.012), (cx0 + 0.5, 0.57, zf + 0.012)], 0.012,
                      linha="vermelho"), 0)
    c.peca(g, c.cilindro((cx0 + 0.62, 0.0, cz0 + 0.42), 0.07, 0.11, "vermelho", r_topo=0.13, segs=10), 0.007)
    c.peca(g, c.cilindro((cx0 + 0.62, 0.06, cz0 + 0.42), 0.012, 0.115, "madeira", segs=10), 0)
    for k in range(3):
        a = 2 * math.pi * k / 3
        c.peca(g, c.esfera((cx0 + 0.62 + 0.06 * math.cos(a), 0.085, cz0 + 0.42 + 0.06 * math.sin(a)), 0.03, "tronco", segs=5,
                           aneis=3), 0)
    c.peca(g, c.cilindro((cx0 + 0.92, 0.0, cz0 + 0.42), 0.07, 0.11, "muro2", r_topo=0.13, segs=10), 0.007)
    ag = c.grupo("agua_tigela", pivo=(cx0 + 0.92, 0.065, cz0 + 0.42))
    c.peca(ag, c.cilindro((cx0 + 0.92, 0.058, cz0 + 0.42), 0.006, 0.105, "vidro", segs=10), 0)
    c.peca(g, osso(c, (cx0 + 0.15, 0.04, cz0 + 0.95), 0.34, 0.08, "branco", rot=(0, 24, 0)), 0.006)
    c.peca(g, c.toro((cx0 - 0.38, 0.40, cz0 + 0.395), 0.06, 0.012, "vermelho", segs=10, segs_tubo=4, rot=(90, 0, 0)), 0.004)

    # ============================================================ poste de luz + fiação + tênis + pardal
    pxp, pzp = -3.3, -1.95
    g = c.grupo("poste")
    c.peca(g, c.cilindro((pxp, 0.0, pzp), 2.6, 0.075, "calcada", r_topo=0.05, segs=8), 0.01)
    c.peca(g, c.caixa((pxp, 2.3, pzp), (0.8, 0.06, 0.06), "madeira"), 0.006)
    for s_ in (-1, 1):
        c.peca(g, c.cilindro((pxp + s_ * 0.36, 2.34, pzp), 0.07, 0.015, "branco", segs=4), 0)
    c.peca(g, c.tubo([(pxp, 2.1, pzp), (pxp, 2.55, pzp), (pxp + 0.30, 2.67, pzp + 0.10), (pxp + 0.50, 2.55, pzp + 0.18)], 0.03,
                     segs=5, linhas="metal"), 0.006)
    c.peca(g, c.cilindro((pxp + 0.50, 2.5, pzp + 0.18), 0.07, 0.12, "metal", r_topo=0.07, segs=8), 0.007)
    gl = c.grupo("lampada_poste", periodo="noite")
    c.peca(gl, c.esfera((pxp + 0.50, 2.45, pzp + 0.18), 0.09, "luz", segs=8, aneis=5), 0, luz=True)
    gh = c.grupo("halo_poste", pivo=(pxp + 0.50, 2.45, pzp + 0.2), periodo="noite")
    c.peca(gh, c.cilindro((pxp + 0.50, 2.45, pzp + 0.30), 0.01, 0.55, "luz", eixo="z", segs=16), 0, luz=True)
    c.oscilar_multi(gh, [("esc", "xyz", 0.04, 8, 0.0), ("esc", "xyz", 0.03, 5, 0.3)])
    for off, base in ((0.0, 2.35), (0.03, 2.27)):
        c.peca(g, c.tubo([(lerp(pxp, 4.5, t / 16), base - 0.16 * 4 * (t / 16) * (1 - t / 16), pzp + off) for t in range(17)],
                         0.006, segs=4, linhas="grafite"), 0)

    def yfio(x):
        t = (x - pxp) / (4.5 - pxp)
        return 2.35 - 0.16 * 4 * t * (1 - t)
    tx = 0.95
    g = c.grupo("tenis", pivo=(tx, yfio(tx), pzp))
    c.peca(g, c.tubo([(tx, yfio(tx), pzp), (tx, yfio(tx) - 0.16, pzp)], 0.005, segs=4, linhas="branco"), 0)
    for s_ in (-1, 1):
        sx_ = tx + s_ * 0.045
        c.peca(g, c.esfera((sx_, yfio(tx) - 0.27, pzp), 0.07, "vermelho", segs=8, aneis=5, escala=(0.55, 1.0, 0.8)), 0.006)
        c.peca(g, c.caixa((sx_, yfio(tx) - 0.34, pzp + 0.01), (0.075, 0.03, 0.15), "branco"), 0.004)
    c.oscilar_multi(g, [("rot", "z", 6, 1, 0.0), ("rot", "x", 3, 2, 0.25)])
    bx = -0.55
    g = c.grupo("pardal", pivo=(bx, yfio(bx), pzp))
    c.peca(g, c.esfera((bx, yfio(bx) + 0.07, pzp), 0.065, "madeira", segs=8, aneis=5, escala=(1.2, 1, 1)), 0.006)
    c.peca(g, c.esfera((bx + 0.07, yfio(bx) + 0.13, pzp), 0.04, "madeira", segs=6, aneis=4), 0.005)
    c.peca(g, c.cilindro((bx + 0.105, yfio(bx) + 0.13, pzp), 0.04, 0.012, "amarelo", r_topo=0.0, eixo="x", segs=4), 0.002)
    c.peca(g, c.caixa((bx - 0.12, yfio(bx) + 0.07, pzp), (0.12, 0.025, 0.03), "tronco", rot=(0, 0, 14)), 0.003)
    c.chaves_multi(g, {("pos", "y"): [(0, 0), (30, 0), (34, 0.05), (38, 0), (110, 0), (113, 0.04), (116, 0), (122, 0.05),
                                      (126, 0), (LOOP, 0)],
                       ("rot", "y"): [(0, 0), (60, 0), (66, 25), (80, 25), (88, 0), (150, 0), (156, -20), (170, -20),
                                      (176, 0), (LOOP, 0)]})
    bandeirola_fio(c, "band", (pxp, 2.1, pzp + 0.35), (-1.9, 2.15, -1.15), 9, ["vermelho", "amarelo", "muro2", "verde2", "rosa"],
                   flecha=0.2, tam=0.2, rot_amp=7)

    # ============================================================ varal com roupas balançando
    g = c.grupo("varal")
    for s_ in (-1, 1):
        px = s_ * 1.95
        c.peca(g, c.cilindro((px, 0.0, -1.15), 2.12, 0.04, "madeira", r_topo=0.035, segs=5), 0.008)
        c.peca(g, c.tubo([(px - s_ * 0.10, 2.06, -1.15), (px, 1.92, -1.15), (px + s_ * 0.10, 2.06, -1.15)], 0.025, segs=4,
                         linhas="madeira"), 0.005)

    def yv(x):
        t = (x + 1.95) / 3.9
        return 2.05 - 0.11 * 4 * t * (1 - t)
    c.peca(g, c.tubo([(lerp(-1.95, 1.95, t / 12), yv(lerp(-1.95, 1.95, t / 12)), -1.15) for t in range(13)], 0.006, segs=4,
                     linhas="grafite"), 0)
    pecas = [(-1.45, "camiseta", "amarelo"), (-0.95, "short", "muro2"), (-0.50, "meia", "rosa"), (-0.12, "vestido", "vermelho"),
             (0.42, "toalha", "branco"), (0.98, "camiseta", "verde2")]
    formas = {
        "camiseta": [(-.07, 0), (-.16, -.05), (-.13, -.12), (-.09, -.09), (-.09, -.30), (.09, -.30), (.09, -.09), (.13, -.12),
                     (.16, -.05), (.07, 0)],
        "short": [(-.10, 0), (-.10, -.20), (-.02, -.20), (0, -.08), (.02, -.20), (.10, -.20), (.10, 0)],
        "meia": [(-.04, 0), (-.04, -.22), (.07, -.22), (.07, -.16), (.04, -.16), (.04, 0)],
        "vestido": [(-.06, 0), (-.15, -.34), (.15, -.34), (.06, 0)],
        "toalha": [(-.15, 0), (-.15, -.32), (.15, -.32), (.15, 0)],
    }
    for k, (x, tipo, cor) in enumerate(pecas):
        y = yv(x)
        gp = c.grupo(f"roupa{k}", pivo=(x, y, -1.15))
        c.peca(gp, c.extrudar(formas[tipo], 0.012, cor, origem=(x, y - 0.012, -1.15)), 0.006, plano=True)
        c.peca(gp, c.caixa((x, y, -1.15), (0.05, 0.05, 0.03), "madeira"), 0.003)
        if tipo == "toalha":
            for yy in (-0.10, -0.2):
                c.peca(gp, c.tinta([(x - 0.15, y + yy, -1.15 + 0.007), (x + 0.15, y + yy, -1.15 + 0.007)], 0.03,
                                   linha="vermelho"), 0)
        c.oscilar_multi(gp, [("rot", "z", 5.5 + (k % 3), 1 + (k % 2), k * 0.13), ("rot", "x", 7, 2, k * 0.21)])

    # ============================================================ pipa
    kx, ky, kz = -0.55, 2.40, -1.78
    g = c.grupo("pipa", pivo=(kx, ky, kz))
    L = 0.30
    c.peca(g, c.poligonos([[(kx - L * 0.7, ky, kz), (kx, ky - L * 1.05, kz), (kx + L * 0.7, ky, kz), (kx, ky + L, kz)]],
                          "vermelho"), 0.012, plano=True)
    c.peca(g, c.poligonos([[(kx - L * 0.7, ky, kz + 0.004), (kx, ky - L * 1.05, kz + 0.004), (kx, ky, kz + 0.004)],
                           [(kx + L * 0.7, ky, kz + 0.004), (kx, ky + L, kz + 0.004), (kx, ky, kz + 0.004)]], "amarelo"), 0,
           plano=True)
    c.peca(g, c.tinta([(kx, ky - L * 1.05, kz + 0.006), (kx, ky + L, kz + 0.006)], 0.012, linha="madeira"), 0)
    c.peca(g, c.tinta([(kx - L * 0.7, ky, kz + 0.006), (kx + L * 0.7, ky, kz + 0.006)], 0.012, linha="madeira"), 0)
    rabo = c.grupo("pipa_rabo", pivo=(kx, ky - L * 1.05, kz), pai="pipa")
    pts = [(kx + 0.08 * math.sin(i * 0.9), ky - L * 1.05 - i * 0.09, kz) for i in range(8)]
    c.peca(rabo, c.tubo(pts, 0.007, segs=4, linhas="madeira"), 0)
    for i in range(1, 8):
        p = pts[i]
        c.peca(rabo, c.poligonos([[(p[0] - 0.045, p[1] + 0.025, kz), (p[0], p[1] - 0.045, kz), (p[0] + 0.045, p[1] + 0.025, kz)]],
                                 ["vermelho", "amarelo", "muro2", "verde2"][i % 4]), 0.004)
    c.oscilar_multi(rabo, [("rot", "z", 14, 2, 0.0), ("rot", "x", 6, 1, 0.3)])
    c.oscilar_multi(g, [("rot", "z", 7, 1, 0.0), ("pos", "y", 0.08, 1, 0.25), ("pos", "x", 0.06, 1, 0.5)])
    c.peca("fundo", c.tubo([(kx, ky - L * 1.05, kz), (kx - 0.25, 1.75, -1.78), (kx - 0.45, 1.3, -1.7), (-1.0, YM + 0.12, ZM)], 0.004,
                           segs=4, linhas="grafite"), 0)

    # ============================================================ mangueira + mangas + sabiá
    tx0, tz0 = 2.25, -0.95
    c.peca("fundo", c.tubo([(tx0, 0.0, tz0), (tx0 - 0.04, 0.5, tz0), (tx0 + 0.05, 1.2, tz0 - 0.02), (tx0 + 0.0, 1.8, tz0)],
                           [0.17, 0.13, 0.11, 0.09], segs=8, linhas="tronco"), 0.012)
    c.peca("fundo", c.tubo([(tx0 + 0.02, 1.0, tz0), (tx0 - 0.4, 1.45, tz0 + 0.05), (tx0 - 0.75, 1.68, tz0 + 0.03)],
                           [0.06, 0.04, 0.03], segs=5, linhas="tronco"), 0.003)
    c.peca("fundo", c.tubo([(tx0 + 0.05, 1.2, tz0), (tx0 + 0.45, 1.55, tz0), (tx0 + 0.8, 1.8, tz0 - 0.05)], [0.05, 0.04, 0.03],
                           segs=5, linhas="tronco"), 0.003)
    g = c.grupo("copa", pivo=(tx0, 1.3, tz0))
    for dx, y, dz, r in ((0, 2.35, 0.0, 0.62), (-0.55, 2.0, 0.1, 0.5), (0.6, 2.05, -0.05, 0.52), (-0.2, 2.75, -0.1, 0.45),
                         (0.35, 2.7, 0.1, 0.42), (-0.85, 2.3, 0.0, 0.38), (0.95, 2.4, 0.0, 0.36), (0.0, 1.85, 0.25, 0.4)):
        c.peca(g, c.esfera((tx0 + dx, y, tz0 + dz), r, "folha", segs=8, aneis=5), 0.012, ratio=0.3)
    for dx, y, dz, r in ((-0.3, 2.45, 0.5, 0.17), (0.35, 2.2, 0.55, 0.2), (-0.7, 2.05, 0.4, 0.15), (0.1, 2.9, 0.3, 0.18)):
        c.peca(g, c.esfera((tx0 + dx, y, tz0 + dz), r, "verde2", segs=6, aneis=4), 0.006)
    for dx, dy, dz in ((-0.55, 1.62, 0.20), (-0.05, 1.55, 0.30)):  # mangas penduradas (estáticas)
        c.peca(g, c.esfera((tx0 + dx, dy, tz0 + dz), 0.075, "amarelo", segs=6, aneis=4, escala=(0.85, 1.1, 0.85)), 0.006)
    c.oscilar_multi(g, [("rot", "z", 1.4, 1, 0.0), ("rot", "x", 0.9, 2, 0.4)])
    dy, dxm, dzm = 1.7, 0.35, 0.26  # a manga que cai (evento)
    gm = c.grupo("manga_cai", pivo=(tx0 + dxm, dy, tz0 + dzm))
    c.peca(gm, c.tubo([(tx0 + dxm, dy + 0.12, tz0 + dzm), (tx0 + dxm, dy + 0.04, tz0 + dzm)], 0.006, segs=4, linhas="tronco"), 0)
    c.peca(gm, c.esfera((tx0 + dxm, dy, tz0 + dzm), 0.08, "telha", segs=8, aneis=5, escala=(0.85, 1.1, 0.85)), 0.006)

    def f_manga(q):
        topo = -(dy - 0.08)
        if q < 96:
            return {"py": 0.0, "rz": 0, "s": 1.0}
        if q < 120:
            t = janela_t(q, 96, 120)
            return {"py": topo * t * t, "rz": 300 * t, "s": 1.0}
        if q < 136:
            t = janela_t(q, 120, 136)
            return {"py": topo + 0.18 * math.sin(math.pi * t) * (1 - 0.4 * t), "rz": 300 + 40 * t, "s": 1.0}
        if q < 160:
            return {"py": topo, "rz": 340, "s": 1.0}
        if q < 180:
            return {"py": topo, "rz": 340, "s": lerp(1.0, 0.001, janela_t(q, 160, 180))}
        if q < 210:
            return {"py": 0.0, "rz": 0, "s": 0.001}
        return {"py": 0.0, "rz": 0, "s": lerp(0.001, 1.0, janela_t(q, 210, 226))}
    anim_f(c, gm, f_manga, passo=2)
    sbx, sby, sbz = 1.3, 0.46, 0.28  # sabiá pousado no hidrante
    g = c.grupo("sabia", pivo=(sbx, sby, sbz))
    c.peca(g, c.esfera((sbx, sby + 0.09, sbz), 0.085, "telha", segs=8, aneis=5, escala=(1.2, 1, 1)), 0.007)
    c.peca(g, c.esfera((sbx - 0.1, sby + 0.16, sbz), 0.05, "telha", segs=6, aneis=4), 0.006)
    c.peca(g, c.cilindro((sbx - 0.145, sby + 0.16, sbz), 0.05, 0.014, "amarelo", r_topo=0.0, eixo=(-1, 0, 0), segs=4), 0.003)
    c.peca(g, c.caixa((sbx + 0.15, sby + 0.1, sbz), (0.14, 0.03, 0.04), "tronco", rot=(0, 0, -12)), 0.004)
    c.peca(g, c.esfera((sbx - 0.12, sby + 0.185, sbz + 0.04), 0.011, "preto", segs=4, aneis=3), 0)
    c.chaves_multi(g, {("pos", "y"): [(0, 0), (50, 0), (55, 0.09), (60, 0), (64, 0.07), (68, 0), (170, 0), (174, 0.08),
                                      (178, 0), (LOOP, 0)],
                       ("rot", "y"): [(0, 0), (80, 0), (90, 40), (120, 40), (130, 0), (200, 0), (206, -35), (226, -35),
                                      (234, 0), (LOOP, 0)]})

    # ============================================================ girassóis
    for k, (x, h, z) in enumerate(((-3.1, 1.15, -1.05), (-2.8, 1.4, -1.1))):
        g = c.grupo(f"girassol{k}", pivo=(x, 0.0, z))
        c.peca(g, c.tubo([(x, 0.0, z), (x + 0.02, h * 0.5, z), (x, h, z)], 0.022, segs=5, linhas="folha"), 0.006)
        c.peca(g, c.extrudar([(0, 0), (0.12, 0.05), (0.2, 0.0), (0.12, -0.05)], 0.01, "folha", origem=(x + 0.02, h * 0.38, z + 0.01),
                             rot=(0, 0, 10)), 0.004)
        hz = z + 0.06
        pet = []
        for i in range(10):
            a = 2 * math.pi * i / 10
            pet.append([(x + math.cos(a - 0.22) * 0.07, h + math.sin(a - 0.22) * 0.07, hz),
                        (x + math.cos(a) * 0.19, h + math.sin(a) * 0.19, hz),
                        (x + math.cos(a + 0.22) * 0.07, h + math.sin(a + 0.22) * 0.07, hz)])
        c.peca(g, c.poligonos(pet, "amarelo"), 0.004)
        c.peca(g, c.cilindro((x, h, hz - 0.01), 0.03, 0.09, "tronco", eixo="z", segs=10), 0.005)
        c.oscilar_multi(g, [("rot", "z", 3.0, 1, k * 0.2), ("rot", "x", 2.0, 2, k * 0.1)])

    # ============================================================ hidrante, bola, osso
    hx, hz = 1.3, 0.28
    g = c.grupo("hidrante")
    c.peca(g, c.cilindro((hx, 0.0, hz), 0.34, 0.10, "vermelho", r_topo=0.085, segs=8), 0.009)
    c.peca(g, c.esfera((hx, 0.36, hz), 0.095, "vermelho", segs=8, aneis=5, escala=(1, 0.8, 1)), 0.008)
    c.peca(g, c.cilindro((hx, 0.0, hz), 0.04, 0.125, "grafite", segs=8), 0.005)
    c.peca(g, c.cilindro((hx, 0.43, hz), 0.03, 0.03, "grafite", segs=6), 0.003)
    for s_ in (-1, 1):
        c.peca(g, c.cilindro((hx + s_ * 0.09, 0.22, hz), 0.07, 0.04, "amarelo", eixo=(s_, 0, 0), segs=6), 0.005)
    c.peca(g, c.cilindro((hx, 0.24, hz + 0.08), 0.06, 0.035, "amarelo", eixo="z", segs=6), 0.005)
    c.peca(g, osso(c, (0.95, 0.045, 0.62), 0.30, 0.075, "branco", rot=(0, -20, 0)), 0.006)
    g = c.grupo("bola", pivo=(1.7, 0.11, 0.95))
    c.peca(g, c.esfera((1.7, 0.11, 0.95), 0.11, "branco", segs=8, aneis=6), 0.008)
    for v in ((0, 0.1, 0.05), (0.09, -0.02, 0.06), (-0.09, 0.0, 0.07), (0.03, -0.1, 0.05), (0.07, 0.07, -0.02)):
        n = math.sqrt(sum(a * a for a in v))
        c.peca(g, c.esfera((1.7 + v[0] / n * 0.108, 0.11 + v[1] / n * 0.108, 0.95 + v[2] / n * 0.108), 0.034, "grafite", segs=4,
                           aneis=3), 0)

    def f_bola(q):
        ph = 2 * math.pi * q / LOOP
        x = 0.9 * math.sin(ph)
        return {"px": x, "py": 0.30 * abs(math.sin(3 * ph)) ** 0.9, "pz": 0.1 * math.sin(2 * ph), "rz": -math.degrees(x / 0.11)}
    anim_f(c, g, f_bola, passo=2)

    # ============================================================ carrinho de pipoca
    px0, pz0 = -3.35, -0.15
    g = c.grupo("carrinho")
    c.peca(g, c.caixa((px0, 0.42, pz0), (0.75, 0.40, 0.5), "vermelho"), 0.010, plano=True)
    c.peca(g, c.caixa((px0, 0.64, pz0), (0.80, 0.04, 0.56), "amarelo"), 0.008, plano=True)
    for s_ in (-1, 1):
        c.peca(g, c.cilindro((px0 + s_ * 0.40, 0.14, pz0), 0.04, 0.14, "grafite", eixo="z", segs=10), 0.008)
        c.peca(g, c.caixa((px0 + s_ * 0.36, 0.30, pz0), (0.03, 0.16, 0.30), "grafite"), 0.004)
    c.peca(g, c.caixa((px0, 0.42, pz0 + 0.255), (0.52, 0.18, 0.012), "amarelo"), 0.003)
    c.peca(g, osso(c, (px0, 0.42, pz0 + 0.265), 0.26, 0.05, "vermelho"), 0)
    c.peca(g, c.caixa((px0, 0.88, pz0), (0.66, 0.42, 0.44), "vidro"), 0.008, plano=True)
    for s_ in (-0.33, 0.33):
        for t_ in (-0.22, 0.22):
            c.peca(g, c.cilindro((px0 + s_, 0.66, pz0 + t_), 0.42, 0.012, "grafite", segs=4), 0)
    c.peca(g, c.caixa((px0, 1.10, pz0), (0.74, 0.04, 0.52), "amarelo"), 0.007)
    for k in range(10):
        x = px0 - 0.27 + (k % 5) * 0.135
        z = pz0 - 0.1 + (k // 5) * 0.18
        c.peca(g, c.esfera((x, 0.73 + 0.02 * (k % 3), z), 0.055, "branco", segs=5, aneis=3), 0.0)
    um = c.grupo("guarda_sol", pivo=(px0 + 0.28, 1.12, pz0), pai="carrinho")
    c.peca(um, c.cilindro((px0 + 0.28, 1.1, pz0), 0.72, 0.016, "metal", segs=4), 0.005)
    c.peca(um, c.cilindro((px0 + 0.28, 1.74, pz0), 0.14, 0.52, "vermelho", r_topo=0.02, segs=10), 0.01)
    c.peca(um, c.poligonos([[(px0 + 0.28, 1.88, pz0), (px0 + 0.28 + 0.5 * math.cos(a - 0.5), 1.74, pz0 + 0.5 * math.sin(a - 0.5)),
                             (px0 + 0.28 + 0.5 * math.cos(a + 0.5), 1.74, pz0 + 0.5 * math.sin(a + 0.5))]
                            for a in (math.pi * 2 * k / 6 for k in (1, 3, 5))], "branco"), 0, plano=True)
    c.oscilar(um, "rot", "z", 1.5, ciclos=2)
    for k in range(3):  # pipocas que pulam (evento cíclico)
        gk = c.grupo(f"pipoca{k}", pivo=(px0 - 0.12 + 0.12 * k, 1.0, pz0))
        c.peca(gk, c.esfera((px0 - 0.12 + 0.12 * k, 1.0, pz0), 0.05, "branco", segs=6, aneis=4), 0.004)
        off = 30 + k * 75

        def f(q, off=off, k=k):
            t = ((q - off) % LOOP) / 48.0
            if t > 1:
                return {"py": -0.3, "s": 0.001, "px": 0}
            return {"py": -0.28 + 0.50 * math.sin(math.pi * t), "px": 0.18 * (t - 0.5) * (1 if k % 2 else -1), "s": 1.0}
        anim_f(c, gk, f, passo=2)
    fumaca(c, "vapor_pipoca", (px0 - 0.30, 1.02, pz0 + 0.1), "branco", n=2, alt=0.35, raio=0.045)
    gg = c.grupo("lampadinhas", periodo="noite")
    for k in range(6):
        c.peca(gg, c.esfera((px0 - 0.30 + k * 0.12, 1.04, pz0 + 0.27), 0.022, "luz", segs=5, aneis=3), 0, luz=True)
    c.piscar(gg, [(a, a + 24) for a in range(0, LOOP, 48)])
    gg2 = c.grupo("lampadinhas2", periodo="noite")
    for k in range(6):
        c.peca(gg2, c.esfera((px0 - 0.24 + k * 0.12, 1.10, pz0 + 0.27), 0.022, "vermelho", segs=5, aneis=3), 0, luz=True)
    c.piscar(gg2, [(a, a + 24) for a in range(24, LOOP, 48)])

    # ============================================================ gato no muro (evento)
    g = c.grupo("gato", pivo=(0, YM + 0.08, ZM))
    cy = YM + 0.08 + 0.13
    k_ = 1.45
    c.peca(g, c.esfera((0, cy, ZM), 0.13 * k_, "metal", segs=8, aneis=5, escala=(1.35, 0.8, 0.8)), 0.009)
    c.peca(g, c.esfera((0.19 * k_, cy + 0.07 * k_, ZM), 0.08 * k_, "metal", segs=8, aneis=5), 0.008)
    c.peca(g, c.esfera((0.19 * k_ + 0.06, cy + 0.04 * k_, ZM), 0.04 * k_, "branco", segs=6, aneis=4), 0)
    for s_ in (-1, 1):
        c.peca(g, c.extrudar([(0, 0), (0.035 * k_, 0.0), (0.01 * k_, 0.06 * k_)], 0.012, "metal",
                             origem=(0.19 * k_ + s_ * 0.045 * k_, cy + 0.115 * k_, ZM)), 0.005)
        for dx in (-0.12, 0.12):
            c.peca(g, c.cilindro((dx * k_, YM + 0.08, ZM + s_ * 0.05 * k_), 0.1, 0.025 * k_, "metal", segs=4), 0.004)
        c.peca(g, c.esfera((0.25 * k_ + 0.02, cy + 0.075 * k_, ZM + s_ * 0.035 * k_), 0.014 * k_, "verde2", segs=4, aneis=3), 0,
               luz=True)
    for dx in (-0.06, 0.02, 0.1):
        c.peca(g, c.tinta([(dx * k_, cy + 0.07 * k_, ZM + 0.103), (dx * k_ + 0.02, cy - 0.05 * k_, ZM + 0.103)], 0.014,
                          linha="grafite"), 0)
    gt = c.grupo("gato_rabo", pivo=(-0.16 * k_, cy, ZM), pai="gato")
    c.peca(gt, c.tubo([(-0.16 * k_, cy, ZM), (-0.28 * k_, cy + 0.08, ZM), (-0.33 * k_, cy + 0.22 * k_, ZM),
                       (-0.28 * k_, cy + 0.32 * k_, ZM)], [0.03, 0.027, 0.025, 0.02], segs=5, linhas="metal"), 0.006)
    c.oscilar(gt, "rot", "z", 22, ciclos=3)

    def f_gato(q):
        if q < 40:
            x = -5.0
        elif q < 100:
            x = lerp(-5.0, 1.75, janela_t(q, 40, 100))
        elif q < 140:
            x = 1.75
        else:
            x = lerp(1.75, 5.0, janela_t(q, 140, 215))
        andando = (40 <= q < 100) or q >= 140
        return {"px": x, "py": 0.014 * abs(math.sin(q * 0.5)) if andando else 0.0}
    anim_f(c, g, f_gato, passo=2)

    # ============================================================ pássaros cruzando (evento)
    for k, (y, tam) in enumerate(((2.65, 1.0), (2.45, 0.8))):
        g = c.grupo(f"voo{k}", pivo=(0, y, -3.2))
        c.peca(g, c.esfera((0, y, -3.2), 0.07 * tam, "grafite", segs=6, aneis=4, escala=(1.4, 0.8, 0.8)), 0.006)
        c.peca(g, c.cilindro((0.09 * tam, y, -3.2), 0.04, 0.02 * tam, "amarelo", r_topo=0.0, eixo="x", segs=4), 0)
        asa = c.grupo(f"voo{k}_asa", pivo=(0, y + 0.02, -3.2), pai=g)
        c.peca(asa, c.poligonos([[(-0.12 * tam, y + 0.02, -3.2), (0.0, y + 0.02, -3.2), (-0.1 * tam, y + 0.2 * tam, -3.2)],
                                 [(0.0, y + 0.02, -3.2), (0.08 * tam, y + 0.02, -3.2), (-0.02 * tam, y + 0.2 * tam, -3.2)]],
                                "grafite"), 0.005)
        anim_f(c, asa, lambda q: {"sy": math.cos(2 * math.pi * 24 * q / LOOP) * 0.9}, passo=1)
        q0, q1 = 168 + k * 8, 232 + k * 4

        def f_voo(q, q0=q0, q1=q1):
            t = janela_t(q, q0, q1)
            return {"px": lerp(-6.5, 6.5, t), "py": 0.12 * math.sin(2 * math.pi * 3 * t)}
        anim_f(c, g, f_voo, passo=2)

    # ============================================================ borboleta (dia) e vaga-lumes (noite)
    g = c.grupo("borboleta", pivo=(1.5, 1.05, 0.5), periodo="dia")
    c.peca(g, c.esfera((1.5, 1.05, 0.5), 0.025, "grafite", segs=5, aneis=3, escala=(0.5, 1.4, 0.5)), 0.003)
    wing = c.grupo("borboleta_asas", pivo=(1.5, 1.05, 0.5), pai="borboleta")
    c.peca(wing, c.poligonos([[(1.5, 1.05, 0.5), (1.66, 1.17, 0.5), (1.65, 0.98, 0.5)],
                              [(1.5, 1.05, 0.5), (1.35, 0.98, 0.5), (1.34, 1.17, 0.5)]], "amarelo"), 0.005)
    anim_f(c, wing, lambda q: {"sx": math.cos(2 * math.pi * 12 * q / LOOP) * 0.9}, passo=1)
    anim_f(c, g, lambda q: {"px": 0.55 * math.sin(2 * math.pi * q / 120.0), "py": 0.18 * math.sin(2 * math.pi * q / 60.0),
                            "pz": 0.1 * math.sin(2 * math.pi * q / 120.0)}, passo=2)
    vagalumes(c, [(-1.0, 0.9, 0.8), (1.6, 0.8, 0.3), (-2.2, 0.7, 0.4)])

    # ============================================================ caixote de feira (âncora mesa)
    cxm, czm = 2.55, 0.15
    g = c.grupo("caixote")
    c.peca(g, c.caixa((cxm, 0.15, czm), (0.52, 0.30, 0.40), "madeira"), 0.009, plano=True)
    for yy in (0.08, 0.20):
        c.peca(g, c.tinta([(cxm - 0.26, yy, czm + 0.2005), (cxm + 0.26, yy, czm + 0.2005)], 0.008, linha="tronco"), 0)
    c.peca(g, c.caixa((cxm, 0.30, czm), (0.46, 0.02, 0.34), "tronco"), 0)
    for k, cor in enumerate(("amarelo", "telha", "verde2", "amarelo")):
        c.peca(g, c.esfera((cxm - 0.14 + 0.09 * k, 0.34, czm - 0.07 + 0.09 * (k % 2)), 0.055, cor, segs=6, aneis=3), 0.004)
    c.peca(g, c.cilindro((cxm - 0.1, 0.31, czm + 0.08), 0.10, 0.07, "amarelo", r_topo=0.06, segs=6), 0.006)
    c.peca(g, c.poligonos([[(cxm - 0.1, 0.41, czm + 0.08),
                            (cxm - 0.1 + 0.07 * math.cos(a), 0.52, czm + 0.08 + 0.07 * math.sin(a)),
                            (cxm - 0.085, 0.41, czm + 0.08)] for a in (0.3, 1.9, 3.4, 4.8)], "folha"), 0)

    # ============================================================ âncoras
    c.ancora("parede", (-2.9, 1.55, ZC + 0.13), 0.5)
    c.ancora("teto", (0.0, 2.62, pzp + 0.1), 3.4)
    c.ancora("chao_e", (-2.2, 0.0, 0.95), 0.85)
    c.ancora("chao_d", (3.3, 0.0, 0.85), 0.85)
    c.ancora("mesa", (cxm, 0.32, czm), 0.4)
    c.ancora("porta", (0.35, 0.78, ZM + 0.07), 0.45)


def main():
    a = args_padrao("lazer_cachorro_caramelo")
    c = Cena("lazer_cachorro_caramelo", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
