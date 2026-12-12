#!/usr/bin/env python3
"""Lazer do Rei Slime: sala do trono gelatinosa.

Trono de geleia sobre degraus com tapete real, súditos slimes quicando (e comemorando num evento), bobo da corte
fazendo malabarismo, confete que estoura (evento), lustre balançando com velas tremeluzindo, rosácea de vitral
girando, estandartes ao vento, fonte de geleia esguichando, coroa reserva brilhando na almofada, cetro com orbe
pulsando, janelas arqueadas com céu (nuvens/sol/lua/estrelas) por período.

  /tmp/bvenv/bin/python tools/cenarios/lazer_slime_rei.py -o /tmp/cenarios/lazer_slime_rei.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _slime_comum import estrela4, instalar_casco_leve, instalar_compactador  # noqa: E402

PALETA = {
    "piso_a": tons("E9D2F5", 0.12, 0.26, 0.10),
    "piso_b": tons("B58AD9", 0.16, 0.30, 0.15),
    "parede": tons("6B4A9E", 0.18, 0.34, 0.15),
    "parede2": tons("8662BD", 0.16, 0.30, 0.18),
    "ouro": tons("F5C23E", 0.20, 0.36, 0.40),
    "verm": tons("D43A55", 0.20, 0.36, 0.25),
    "verm2": tons("A82445", 0.20, 0.36, 0.15),
    "g_rosa": tons("F062A8", 0.18, 0.34, 0.40),
    "g_cian": tons("52D8EA", 0.18, 0.34, 0.40),
    "g_verde": tons("7CE57E", 0.18, 0.34, 0.40),
    "g_amar": tons("FFDF4A", 0.18, 0.34, 0.40),
    "g_roxa": tons("A56DEB", 0.18, 0.34, 0.40),
    "marmore": tons("F1E8F8", 0.14, 0.28, 0.0),
    "azul": tons("3F6CD0", 0.20, 0.36, 0.25),
    "branco": tons("FFFFFF", 0.10, 0.20, 0.0),
    "chama": plano("FFC24A"),
    "v_rosa": plano("FF7FBF"),
    "v_cian": plano("6FE0FF"),
    "v_amar": plano("FFE86A"),
    "ceu_dia": plano("9FDCFF"),
    "ceu_tarde": plano("F7A068"),
    "ceu_noite": plano("1A1F55"),
    "sol": plano("FFF2A0"),
    "lua": plano("F4F6FF"),
    "nuvem": plano("FFFFFF"),
    "madeira": tons("8A5A3A", 0.20, 0.36, 0.15),
}
ZP = -2.0


def arco_pts(w, h0, n=10):
    pts = [(-w, 0), (w, 0), (w, h0)]
    for i in range(1, n):
        a = math.pi * i / n
        pts.append((w * math.cos(a), h0 + w * math.sin(a)))
    pts.append((-w, h0))
    return pts


def sub(c, g, x, z, r, lin, acc=None, base=0.0):
    c.peca(g, c.esfera((x, base + r * 0.82, z), r, lin, segs=10, aneis=6, escala=(1, 0.82, 1)), 0.008)
    for dx in (-0.35, 0.35):
        c.peca(g, c.esfera((x + dx * r, base + r * 0.95, z + r * 0.85), r * 0.14, "branco", segs=5, aneis=4), 0)
        c.peca(g, c.esfera((x + dx * r, base + r * 0.95, z + r * 0.98), r * 0.07, "preto", segs=4, aneis=3), 0)
    c.peca(g, c.tinta([(x - r * 0.15, base + r * 0.7, z + r * 0.94), (x, base + r * 0.64, z + r * 0.96), (x + r * 0.15, base + r * 0.7, z + r * 0.94)],
                      0.008, normal=(0, 0, 1), afasta=0.0), 0)
    if acc == "coroa":
        c.peca(g, c.cilindro((x, base + r * 1.55, z), r * 0.22, r * 0.34, "ouro", r_topo=r * 0.4, segs=6), 0.005)
    elif acc == "cartola":
        c.peca(g, c.cilindro((x, base + r * 1.55, z), r * 0.5, r * 0.34, "preto", segs=8), 0.0)
        c.peca(g, c.cilindro((x, base + r * 1.5, z), r * 0.05, r * 0.55, "preto", segs=8), 0.0)
        c.peca(g, c.tinta([(x - r * 0.33, base + r * 1.62, z + r * 0.34), (x + r * 0.33, base + r * 1.62, z + r * 0.34)], 0.02,
                          normal=(0, 0, 1), afasta=0.0, linha="verm"), 0)
    elif acc == "laco":
        c.peca(g, c.esfera((x + r * 0.55, base + r * 1.35, z + r * 0.3), r * 0.16, "verm", segs=5, aneis=4), 0.004)
        c.peca(g, c.esfera((x + r * 0.85, base + r * 1.25, z + r * 0.3), r * 0.16, "verm", segs=5, aneis=4), 0.004)
    elif acc == "elmo":
        c.peca(g, c.esfera((x, base + r * 1.2, z), r * 0.6, "marmore", segs=8, aneis=4, escala=(1, 0.7, 1)), 0.005)
        c.peca(g, c.tubo([(x, base + r * 1.65, z), (x, base + r * 1.95, z)], r * 0.06, segs=4, linhas="verm"), 0)


def construir(c: Cena):
    # ------------------------------------------------ sala (piso xadrez, parede, colunas)
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.05, -0.1), (12.4, 0.1, 4.6), "piso_a"), 0, plano=True)
    for i in range(-8, 8):
        for j in range(-3, 1):
            if (i + j) % 2:
                c.peca("sala", c.caixa((i * 0.6 + 0.3, 0.002, j * 0.6 + 0.3), (0.6, 0.004, 0.6), "piso_b"), 0)
    c.peca("sala", c.caixa((0, 1.85, ZP - 0.05), (12.4, 3.7, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.38, ZP + 0.03), (12.4, 0.76, 0.06), "parede2"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.78, ZP + 0.06), (12.4, 0.06, 0.1), "ouro", chanfro=0.015), 0.006)
    for i in range(-10, 11):  # losangos no lambri
        x = i * 0.6
        c.peca("sala", c.tinta([(x, 0.1, ZP + 0.062), (x + 0.3, 0.4, ZP + 0.062), (x, 0.7, ZP + 0.062), (x - 0.3, 0.4, ZP + 0.062)],
                               0.014, fechado=True, linha="ouro"), 0)
    for k in range(-10, 11):  # papel de parede: coroinhas
        x = k * 0.62
        for y in (1.2, 1.9, 2.6):
            yy = y + (0.3 if k % 2 else 0)
            if abs(x) < 1.0 and y > 1.0:
                continue
            c.peca("sala", c.poligonos([[(x - 0.07, yy - 0.04, ZP + 0.01), (x + 0.07, yy - 0.04, ZP + 0.01), (x + 0.07, yy + 0.02, ZP + 0.01),
                                         (x + 0.04, yy + 0.00, ZP + 0.01), (x + 0.0, yy + 0.06, ZP + 0.01), (x - 0.04, yy + 0.0, ZP + 0.01),
                                         (x - 0.07, yy + 0.02, ZP + 0.01)]], "ouro"), 0)
    # colunas de mármore
    for x in (-1.95, 1.95, -3.5, 3.5):
        c.peca("sala", c.cilindro((x, 0, ZP + 0.45), 0.12, 0.27, "marmore", segs=8), 0.008)
        c.peca("sala", c.cilindro((x, 0.12, ZP + 0.45), 2.9, 0.17, "marmore", segs=8), 0.008)
        c.peca("sala", c.cilindro((x, 3.02, ZP + 0.45), 0.14, 0.26, "marmore", segs=8), 0.008)
        c.peca("sala", c.toro((x, 0.2, ZP + 0.45), 0.18, 0.025, "ouro", segs=8, segs_tubo=3), 0)
        c.peca("sala", c.toro((x, 2.9, ZP + 0.45), 0.18, 0.025, "ouro", segs=8, segs_tubo=3), 0)
    c.peca("sala", c.caixa((0, 3.3, ZP + 0.3), (12.4, 0.3, 0.5), "ouro", chanfro=0.03), 0.01)
    # tapete real
    c.peca("sala", c.caixa((0, 0.01, 0.3), (1.2, 0.02, 4.6), "verm"), 0, plano=True)
    for dx in (-0.5, 0.5):
        c.peca("sala", c.tinta([(dx, 0.022, -2.0), (dx, 0.022, 2.4)], 0.05, normal=(0, 1, 0), linha="ouro", afasta=0.0), 0)
    for k in range(10):
        c.peca("sala", c.tinta([(-0.28, 0.022, -1.5 + k * 0.4), (0.0, 0.022, -1.3 + k * 0.4), (0.28, 0.022, -1.5 + k * 0.4)], 0.025,
                               normal=(0, 1, 0), linha="verm2", afasta=0.0), 0)
    # degraus + trono de geleia
    c.peca("sala", c.caixa((0, 0.08, ZP + 0.55), (3.0, 0.16, 1.1), "marmore", chanfro=0.02), 0.01, plano=True)
    c.peca("sala", c.caixa((0, 0.24, ZP + 0.4), (2.2, 0.16, 0.8), "marmore", chanfro=0.02), 0.01, plano=True)
    c.peca("sala", c.caixa((0, 0.172, ZP + 0.85), (1.2, 0.015, 0.24), "verm"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.012, ZP + 1.4), (1.2, 0.005, 0.01), "ouro"), 0)
    arc = arco_pts(0.55, 1.1, n=10)
    c.peca("sala", c.extrudar(arc, 0.22, "ouro", origem=(0, 0.32, ZP + 0.35), chanfro=0.02), 0.012)
    c.grupo("trono")
    c.peca("trono", c.extrudar([(x * 0.9, y * 0.95 + 0.02) for x, y in arc], 0.26, "g_rosa", origem=(0, 0.34, ZP + 0.4), chanfro=0.06), 0.012)
    c.peca("sala", c.caixa((0, 0.55, ZP + 0.62), (0.8, 0.22, 0.55), "g_rosa", chanfro=0.07, seg=2), 0.012)
    c.peca("sala", c.caixa((0, 0.68, ZP + 0.66), (0.7, 0.07, 0.48), "azul", chanfro=0.03), 0.008)
    for dx in (-0.45, 0.45):
        c.peca("sala", c.caixa((dx, 0.66, ZP + 0.62), (0.14, 0.34, 0.55), "g_rosa", chanfro=0.06, seg=2), 0.01)
        c.peca("sala", c.esfera((dx, 0.86, ZP + 0.84), 0.07, "ouro", segs=7, aneis=5), 0.005)
    c.peca("sala", c.cilindro((0, 1.6, ZP + 0.52), 0.18, 0.1, "ouro", r_topo=0.15, segs=6), 0.006)
    for dx in (-0.1, 0, 0.1):
        c.peca("sala", c.esfera((dx, 1.78, ZP + 0.52), 0.035, "g_cian" if dx else "verm", segs=5, aneis=4), 0.003)
    for dx in (-0.2, 0.2):  # gotas de geleia decorando o trono
        c.peca("sala", c.esfera((dx, 1.45, ZP + 0.53), 0.08, "g_amar", segs=7, aneis=5, escala=(0.9, 1.2, 0.5)), 0.005)
    # janelas arqueadas (céu por período)
    for sx in (-2.75, 2.75):
        for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
            g = c.grupo(f"janela_{per}_{'e' if sx < 0 else 'd'}", periodo=per)
            c.peca(g, c.extrudar(arco_pts(0.42, 1.2), 0.02, ceu, origem=(sx, 0.95, ZP + 0.03)), 0, luz=True)
        c.peca("sala", c.extrudar(arco_pts(0.52, 1.2), 0.06, "ouro", origem=(sx, 0.88, ZP + 0.0), chanfro=0.0), 0.01)
        c.peca("sala", c.caixa((sx, 1.55, ZP + 0.06), (0.04, 2.0, 0.03), "ouro"), 0.004)
        c.peca("sala", c.caixa((sx, 1.7, ZP + 0.06), (0.84, 0.04, 0.03), "ouro"), 0.004)
    g = c.grupo("sol_janela", pivo=(2.9, 2.35, ZP + 0.045), pai="janela_dia_d")
    c.peca(g, c.cilindro((2.9, 2.35, ZP + 0.045), 0.01, 0.1, "sol", eixo="z", segs=12), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    g = c.grupo("nuvem_janela", pivo=(-2.75, 2.1, ZP + 0.05), pai="janela_dia_e")
    c.peca(g, c.juntar_obs([c.esfera((-2.75 + dx, 2.1, ZP + 0.05), r, "nuvem", segs=7, aneis=4, escala=(1, 0.8, 0.2))
                            for dx, r in ((0, 0.1), (0.1, 0.07), (-0.1, 0.07))]), 0, luz=True)
    c.oscilar(g, "pos", "x", 0.22, ciclos=1)
    g = c.grupo("lua_janela", pivo=(-2.9, 2.3, ZP + 0.05), pai="janela_noite_e")
    c.peca(g, c.cilindro((-2.9, 2.3, ZP + 0.05), 0.005, 0.1, "lua", eixo="z", segs=12), 0, luz=True)
    for k, (x, y) in enumerate(((2.65, 2.3), (2.9, 1.9), (-2.6, 1.75), (2.75, 2.55))):
        pai = "janela_noite_d" if x > 0 else "janela_noite_e"
        g = c.grupo(f"est{k}", pivo=(x, y, ZP + 0.05), pai=pai)
        estrela4(c, g, x, y, ZP + 0.05, 0.06, "lua")
        c.oscilar(g, "esc", "xyz", 0.5, ciclos=[2, 3, 2, 1][k], fase=k * 0.2)
    # rosácea (vitral girando) sobre o trono
    g = c.grupo("rosacea", pivo=(0, 2.5, ZP + 0.04))
    cores = ["v_rosa", "v_cian", "v_amar"]
    for k in range(8):
        a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4
        c.peca(g, c.poligonos([[(0, 2.5, ZP + 0.04), (0.34 * math.cos(a0), 2.5 + 0.34 * math.sin(a0), ZP + 0.04),
                                (0.34 * math.cos(a1), 2.5 + 0.34 * math.sin(a1), ZP + 0.04)]], cores[k % 3]), 0, luz=True)
    c.girar(g, "z", 1)
    c.peca("sala", c.toro((0, 2.5, ZP + 0.05), 0.36, 0.04, "ouro", segs=16, segs_tubo=4, rot=(90, 0, 0)), 0.006)

    # ------------------------------------------------ estandartes
    for k, x in enumerate((-1.2, 1.2, -4.0, 4.0)):
        g = c.grupo(f"estandarte{k}", pivo=(x, 3.0, ZP + 0.12))
        c.peca(g, c.extrudar([(-0.22, 0.0), (0.22, 0.0), (0.22, -1.1), (0.0, -0.95), (-0.22, -1.1)], 0.015, "verm", origem=(x, 3.0, ZP + 0.1)), 0.008)
        c.peca(g, c.tinta([(x - 0.18, 2.97, ZP + 0.11), (x + 0.18, 2.97, ZP + 0.11)], 0.04, linha="ouro", afasta=0.0), 0)
        c.peca(g, c.poligonos([[(x - 0.1, 2.3, ZP + 0.112), (x + 0.1, 2.3, ZP + 0.112), (x + 0.1, 2.42, ZP + 0.112), (x + 0.05, 2.38, ZP + 0.112),
                                (x, 2.47, ZP + 0.112), (x - 0.05, 2.38, ZP + 0.112), (x - 0.1, 2.42, ZP + 0.112)]], "ouro"), 0)
        c.oscilar_multi(g, [("rot", "z", 3.0, 1, k * 0.15), ("rot", "x", 2.0, 2, k * 0.2)])

    # ------------------------------------------------ lustres (dois, nas laterais do trono)
    for li, lx in enumerate((-1.45, 1.45)):
        nome = f"lustre{li}"
        lz, ly, R = -0.9, 2.15, 0.3
        g = c.grupo(nome, pivo=(lx, 3.4, lz))
        c.peca(g, c.tubo([(lx, 3.4, lz), (lx, ly + 0.1, lz)], 0.012, segs=4, linhas="ouro"), 0.003)
        c.peca(g, c.toro((lx, ly, lz), R, 0.028, "ouro", segs=12, segs_tubo=4), 0.005)
        c.peca(g, c.cilindro((lx, ly - 0.3, lz), 0.3, 0.045, "ouro", r_topo=0.02, segs=6), 0.005)
        for k in range(5):
            a = k * 2 * math.pi / 5
            x, z = lx + R * math.cos(a), lz + R * math.sin(a)
            c.peca(g, c.cilindro((x, ly + 0.03, z), 0.1, 0.028, "branco", segs=5), 0.003)
            c.peca(g, c.esfera((x, ly - 0.07, z), 0.028, "g_cian" if k % 2 else "g_rosa", segs=5, aneis=4, escala=(0.7, 1.3, 0.7)), 0.002)
            gl = c.grupo(f"vela{li}_{k}", pivo=(x, ly + 0.16, z), pai=nome)
            c.peca(gl, c.esfera((x, ly + 0.16, z), 0.03, "chama", segs=5, aneis=4, escala=(0.8, 1.4, 0.8)), 0, luz=True)
            c.oscilar_multi(gl, [("esc", "y", 0.25, 5, k * 0.2 + li * 0.1), ("esc", "x", 0.12, 7, k * 0.15)])
        c.oscilar_multi(g, [("rot", "z", 2.0, 1, li * 0.5), ("rot", "x", 1.5, 1, 0.25 + li * 0.5)])

    # ------------------------------------------------ súditos, bobo da corte
    subs = [("s0", -1.45, -0.35, 0.22, "g_cian", "cartola", 0), ("s1", -2.3, 0.05, 0.19, "g_verde", "laco", 40), ("s2", -3.1, -0.55, 0.24, "g_amar", "elmo", 80),
            ("s3", 1.5, -0.4, 0.2, "g_amar", "coroa", 20), ("s4", 2.3, 0.1, 0.22, "g_cian", None, 60), ("s5", 3.2, -0.6, 0.18, "g_verde", "laco", 100),
            ("s6", -3.7, 0.2, 0.17, "g_roxa", None, 30)]
    for nome, x, z, r, lin, acc, t0 in subs:
        g = c.grupo(nome, pivo=(x, 0.0, z))
        sub(c, g, x, z, r, lin, acc)
        ks_y, ks_s, ks_x = [(0, 0.0)], [(0, 1.0)], [(0, 1.0)]
        for rep_ in range(2):
            b = (t0 + rep_ * 120) % LOOP
            if b + 30 > LOOP:
                continue
            ks_y += [(b, 0.0), (b + 6, 0.0), (b + 15, 0.22), (b + 24, 0.0)]
            ks_s += [(b, 1.0), (b + 6, 0.85), (b + 15, 1.12), (b + 24, 0.88), (b + 30, 1.0)]
            ks_x += [(b, 1.0), (b + 6, 1.1), (b + 15, 0.92), (b + 24, 1.08), (b + 30, 1.0)]
        # celebração (evento): todos pulam juntos ~q 150
        b = 150 + (t0 % 30) // 3
        ks_y += [(b, 0.0), (b + 8, 0.35), (b + 16, 0.0), (b + 22, 0.0), (b + 30, 0.35), (b + 38, 0.0)]
        ks_s += [(b, 0.85), (b + 8, 1.15), (b + 16, 0.85), (b + 22, 0.85), (b + 30, 1.15), (b + 38, 1.0)]
        ks_x += [(b, 1.1), (b + 8, 0.9), (b + 16, 1.1), (b + 22, 1.1), (b + 30, 0.9), (b + 38, 1.0)]
        ks_y.append((LOOP, 0.0)); ks_s.append((LOOP, 1.0)); ks_x.append((LOOP, 1.0))
        d = lambda l: sorted({q: v for q, v in l}.items())
        c.chaves_multi(g, {("pos", "y"): d(ks_y), ("esc", "y"): d(ks_s), ("esc", "x"): d(ks_x), ("esc", "z"): d(ks_x)}, interp="LINEAR")
    # bobo da corte com malabares
    jx, jz = -0.95, 0.1
    g = c.grupo("bobo", pivo=(jx, 0.0, jz))
    sub(c, g, jx, jz, 0.2, "g_rosa", None)
    for dx, lin in ((-0.14, "verm"), (0.14, "azul")):
        c.peca(g, c.cilindro((jx + dx, 0.3, jz), 0.22, 0.08, lin, r_topo=0.0, segs=6, eixo=(dx * 1.3, 1, 0)), 0.005)
        c.peca(g, c.esfera((jx + dx * 2.2, 0.5, jz), 0.03, "ouro", segs=5, aneis=4), 0)
    c.oscilar_multi(g, [("rot", "z", 4, 2, 0.0), ("pos", "y", 0.02, 4, 0.0)])
    for k, lin in enumerate(("verm", "g_amar", "azul")):
        gb = c.grupo(f"bola{k}", pivo=(jx, 0.78, jz + 0.05))
        c.peca(gb, c.esfera((jx, 0.78, jz + 0.05), 0.045, lin, segs=6, aneis=5), 0.004)
        c.oscilar_multi(gb, [("pos", "x", 0.2, 1, k / 3 + 0.25), ("pos", "y", 0.14, 1, k / 3)])
    # fonte de geleia (esquerda)
    fx, fz = -3.0, -1.2
    c.grupo("fonte")
    c.peca("fonte", c.cilindro((fx, 0, fz), 0.18, 0.45, "marmore", r_topo=0.4, segs=12), 0.010)
    c.peca("fonte", c.cilindro((fx, 0.18, fz), 0.35, 0.1, "marmore", r_topo=0.07, segs=8), 0.008)
    c.peca("fonte", c.cilindro((fx, 0.5, fz), 0.08, 0.28, "marmore", r_topo=0.3, segs=10), 0.008)
    gb = c.grupo("fonte_geleia", pivo=(fx, 0.23, fz))
    c.peca(gb, c.cilindro((fx, 0.17, fz), 0.03, 0.4, "g_rosa", segs=12), 0.0)
    c.peca(gb, c.cilindro((fx, 0.57, fz), 0.03, 0.27, "g_rosa", segs=10), 0.0)
    c.oscilar(gb, "esc", "y", 0.8, ciclos=3)
    for k in range(4):
        gd = c.grupo(f"jato{k}", pivo=(fx, 0.7, fz))
        c.peca(gd, c.esfera((fx, 0.7, fz), 0.045, "g_rosa", segs=6, aneis=5), 0.004)
        ks_y, ks_x = [], []
        for q in range(0, LOOP + 1, 6):
            u = ((q + k * 15) % 60) / 60.0
            ks_y.append((q, 0.55 * 4 * u * (1 - u) + 0.0))
            ks_x.append((q, (0.22 * u) * math.cos(k * math.pi / 2)))
        c.chaves_multi(gd, {("pos", "y"): ks_y, ("pos", "x"): ks_x}, interp="LINEAR")
    # almofada com coroa reserva (mesa) e cetro
    c.grupo("almofada")
    c.peca("almofada", c.cilindro((2.35, 0, -0.5), 0.34, 0.2, "marmore", r_topo=0.16, segs=8), 0.010)
    c.peca("almofada", c.cilindro((2.35, 0.34, -0.5), 0.04, 0.2, "ouro", segs=8), 0.004)
    c.peca("almofada", c.caixa((2.35, 0.40, -0.5), (0.3, 0.06, 0.3), "azul", chanfro=0.025, seg=2), 0.006)
    gc = c.grupo("coroa_reserva", pivo=(2.35, 0.43, -0.5))
    c.peca(gc, c.cilindro((2.35, 0.43, -0.5), 0.1, 0.09, "ouro", r_topo=0.11, segs=8), 0.005)
    for k in range(5):
        a = k * 2 * math.pi / 5
        c.peca(gc, c.cilindro((2.35 + 0.1 * math.cos(a), 0.53, -0.5 + 0.1 * math.sin(a)), 0.05, 0.022, "ouro", r_topo=0.0, segs=4), 0.003)
    c.peca(gc, c.esfera((2.35, 0.48, -0.41), 0.022, "verm", segs=5, aneis=4), 0.0)
    c.oscilar(gc, "pos", "y", 0.012, ciclos=2)
    gs = c.grupo("brilho_coroa", pivo=(2.5, 0.68, -0.4))
    estrela4(c, gs, 2.5, 0.68, -0.4, 0.07, "branco")
    c.oscilar(gs, "esc", "xyz", 0.9, ciclos=3)
    gs = c.grupo("cetro", pivo=(1.15, 0.0, ZP + 0.9))
    c.peca(gs, c.tubo([(1.15, 0.0, ZP + 0.9), (1.3, 1.2, ZP + 0.85)], 0.018, segs=6, linhas="ouro"), 0.004)
    c.peca(gs, c.esfera((1.3, 1.27, ZP + 0.85), 0.07, "g_cian", segs=8, aneis=6), 0.006)
    c.oscilar(gs, "esc", "xyz", 0.0, ciclos=1)
    go = c.grupo("orbe", pivo=(1.3, 1.27, ZP + 0.85))
    c.peca(go, c.toro((1.3, 1.27, ZP + 0.85), 0.1, 0.012, "ouro", segs=12, segs_tubo=3, rot=(60, 0, 0)), 0)
    c.girar(go, "y", 2)

    # ------------------------------------------------ confete (evento) e fanfarra
    cores = ("verm", "g_amar", "g_cian", "g_verde")
    for k, lin in enumerate(cores):
        g = c.grupo(f"confete{k}", pivo=(0, 1.8, ZP + 0.8))
        for j in range(9):
            a = (j / 9) * 2 * math.pi + k * 0.7
            r = 0.4 + 0.3 * ((j * 3 + k) % 4) / 3
            x, y = r * math.cos(a), 1.8 + r * math.sin(a) * 0.8
            c.peca(g, c.poligonos([[(x - 0.03, y - 0.03, ZP + 0.8), (x + 0.03, y - 0.03, ZP + 0.8), (x + 0.03, y + 0.03, ZP + 0.8), (x - 0.03, y + 0.03, ZP + 0.8)]], lin), 0)
        t0 = 150 + k * 4
        c.chaves_multi(g, {("esc", "xyz"): [(0, 0.01), (t0, 0.01), (t0 + 3, 0.3), (t0 + 24, 1.7), (t0 + 60, 2.0), (t0 + 61, 0.01), (LOOP, 0.01)],
                           ("pos", "y"): [(0, 0), (t0, 0), (t0 + 24, -0.2), (t0 + 60, -1.6), (LOOP, -1.6)]}, interp="LINEAR")
    # vela/tochas nas colunas
    for k, x in enumerate((-1.95, 1.95)):
        g = c.grupo(f"tocha{k}", pivo=(x, 1.6, ZP + 0.65))
        c.peca("sala", c.caixa((x, 1.45, ZP + 0.65), (0.05, 0.22, 0.05), "ouro"), 0.004)
        c.peca(g, c.esfera((x, 1.66, ZP + 0.65), 0.06, "chama", segs=6, aneis=5, escala=(0.8, 1.4, 0.8)), 0, luz=True)
        c.oscilar_multi(g, [("esc", "y", 0.2, 6, k * 0.4), ("esc", "x", 0.1, 8, k * 0.2)])

    # ------------------------------------------------ âncoras
    c.ancora("parede", (-1.2, 2.0, ZP + 0.07), 0.5)
    c.ancora("teto", (0.0, 2.85, ZP + 0.3), 3.4)
    c.ancora("chao_e", (-2.3, 0.0, 0.55), 0.85)
    c.ancora("chao_d", (2.9, 0.0, 0.55), 0.85)
    c.ancora("mesa", (2.35, 0.43, -0.5), 0.45)
    c.ancora("porta", (0.0, 3.2, ZP + 0.6), 0.45)


def main():
    a = args_padrao("lazer_slime_rei")
    instalar_compactador(3)
    instalar_casco_leve()
    c = Cena("lazer_slime_rei", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
