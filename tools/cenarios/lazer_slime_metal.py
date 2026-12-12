#!/usr/bin/env python3
"""Lazer do Slime de Metal: forja na masmorra.

Martelo mecânico (de balanço) batendo na bigorna com faíscas e clarão (evento), forja com fogo tremulante e
rajada de chamas (evento), engrenagens encaixadas girando, esmeril soltando faíscas, fole bombeando, correntes
balançando, canos soltando vapor (evento), tochas, barras de metal brilhando e janela gradeada com céu por período.

  /tmp/bvenv/bin/python tools/cenarios/lazer_slime_metal.py -o /tmp/cenarios/lazer_slime_metal.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _slime_comum import estrela4, instalar_casco_leve, instalar_compactador  # noqa: E402

PALETA = {
    "pedra": tons("5C6379", 0.20, 0.36, 0.12),
    "pedra2": tons("7A839C", 0.18, 0.34, 0.15),
    "tijolo": tons("8A5A55", 0.20, 0.36, 0.12),
    "metal": tons("A8B4C6", 0.22, 0.40, 0.40),
    "metal_e": tons("4F5868", 0.20, 0.38, 0.30),
    "cobre": tons("C9763A", 0.20, 0.36, 0.35),
    "bronze": tons("E0B040", 0.20, 0.36, 0.40),
    "madeira": tons("80553A", 0.20, 0.36, 0.15),
    "carvao": tons("2E2B35", 0.15, 0.30, 0.15),
    "azul": tons("3C6FA8", 0.20, 0.36, 0.30),
    "branco": tons("F4F4F8", 0.10, 0.22, 0.0),
    "fogo": plano("FF8A2A"),
    "fogo2": plano("FFD24A"),
    "brasa": plano("FF4A2A"),
    "quente": plano("FF7A3A"),
    "ceu_dia": plano("9BD8F5"),
    "ceu_tarde": plano("F59A5B"),
    "ceu_noite": plano("1B2450"),
    "lua": plano("F4F6FF"),
}
ZP = -2.0


def engrenagem(c, g, cx, cy, z, r, n, lin="metal_e", furo="preto", espessura=0.12):
    pecas = [c.cilindro((cx, cy, z - espessura / 2), espessura, r * 0.88, lin, eixo="z", segs=max(12, n))]
    for k in range(n):
        a = 2 * math.pi * k / n
        pecas.append(c.caixa((cx + r * 0.98 * math.cos(a), cy + r * 0.98 * math.sin(a), z), (r * 0.22, max(0.04, math.pi * r / n), espessura), lin,
                             rot=(0, 0, math.degrees(a))))
    c.peca(g, c.juntar_obs(pecas), 0.010, ratio=1.0)
    c.peca(g, c.cilindro((cx, cy, z + espessura / 2), 0.012, r * 0.55, "metal", eixo="z", segs=max(10, n // 2)), 0.004)
    c.peca(g, c.cilindro((cx, cy, z + espessura / 2 + 0.01), 0.012, r * 0.16, "metal_e", eixo="z", segs=8), 0.003)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        c.peca(g, c.cilindro((cx + r * 0.3 * math.cos(a), cy + r * 0.3 * math.sin(a), z + espessura / 2 + 0.003), 0.01, r * 0.1,
                             "carvao", eixo="z", segs=6), 0)


def construir(c: Cena):
    # ------------------------------------------------ masmorra: piso, paredes de pedra, vigas
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.05, -0.1), (12.4, 0.1, 4.6), "pedra2"), 0, plano=True)
    for i in range(-8, 9):
        c.peca("sala", c.tinta([(i * 0.75, 0.0, -2.0), (i * 0.75, 0.0, 2.3)], 0.02, normal=(0, 1, 0), linha="pedra", afasta=0.0), 0)
    for j in range(7):
        c.peca("sala", c.tinta([(-6, 0.0, -1.9 + j * 0.65), (6, 0.0, -1.9 + j * 0.65)], 0.02, normal=(0, 1, 0), linha="pedra", afasta=0.0), 0)
    c.peca("sala", c.caixa((0, 1.9, ZP - 0.05), (12.4, 3.8, 0.1), "pedra"), 0, plano=True)
    for r in range(13):
        y = 0.12 + r * 0.25
        c.peca("sala", c.tinta([(-6.2, y, ZP + 0.005), (6.2, y, ZP + 0.005)], 0.018, linha="carvao", afasta=0.0), 0)
        for i in range(-12, 13):
            x = i * 0.5 + (0.25 if r % 2 else 0)
            c.peca("sala", c.tinta([(x, y, ZP + 0.005), (x, y + 0.25, ZP + 0.005)], 0.016, linha="carvao", afasta=0.0), 0)
    for k, (x, y) in enumerate(((-1.0, 1.1), (1.8, 0.7), (3.1, 2.6), (-3.6, 2.3), (0.5, 0.4), (-2.2, 2.8), (4.0, 1.5))):
        c.peca("sala", c.caixa((x, y, ZP + 0.015), (0.42, 0.22, 0.03), "pedra2" if k % 2 else "tijolo"), 0.0, plano=True)
    for x in (-4.5, -1.5, 1.5, 4.5):
        c.peca("sala", c.caixa((x, 3.15, ZP + 0.35), (0.28, 0.32, 0.7), "madeira", chanfro=0.02), 0.010)
    c.peca("sala", c.caixa((0, 3.15, 0.0), (12.4, 0.26, 0.3), "madeira", chanfro=0.02), 0.010)
    c.peca("sala", c.caixa((0, 3.05, ZP + 0.35), (12.4, 0.22, 0.28), "madeira", chanfro=0.02), 0.010)

    # ------------------------------------------------ janela gradeada com céu
    wx, wy = 3.3, 2.0
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((wx, wy, ZP + 0.03), (0.6, 0.8, 0.02), ceu), 0, luz=True)
        c.peca(g, c.cilindro((wx, wy + 0.4, ZP + 0.03), 0.02, 0.3, ceu, eixo="z", segs=10), 0, luz=True)
    c.peca("sala", c.cilindro((wx + 0.12, wy + 0.2, ZP + 0.045), 0.006, 0.1, "branco", eixo="z", segs=10), 0, luz=True) if False else None
    g = c.grupo("lua", pivo=(wx - 0.1, wy + 0.25, ZP + 0.05), pai="ceu_noite")
    c.peca(g, c.cilindro((wx - 0.1, wy + 0.25, ZP + 0.045), 0.006, 0.1, "lua", eixo="z", segs=12), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.02, ciclos=1)
    for k, (dx, dy) in enumerate(((0.12, 0.45), (0.1, 0.0), (-0.15, -0.1))):
        g = c.grupo(f"est{k}", pivo=(wx + dx, wy + dy, ZP + 0.05), pai="ceu_noite")
        estrela4(c, g, wx + dx, wy + dy, ZP + 0.05, 0.05, "lua")
        c.oscilar(g, "esc", "xyz", 0.5, ciclos=[2, 3, 2][k], fase=k * 0.2)
    for dx in (-0.2, 0.0, 0.2):
        c.peca("sala", c.cilindro((wx + dx, wy - 0.4, ZP + 0.06), 1.0, 0.018, "metal_e", segs=5), 0.003)
    c.peca("sala", c.caixa((wx, wy + 0.1, ZP + 0.06), (0.62, 0.04, 0.04), "metal_e"), 0.003)
    c.peca("sala", c.extrudar([(-0.38, 0), (0.38, 0), (0.38, 0.88), (0, 1.22), (-0.38, 0.88)], 0.06, "pedra2", origem=(wx, wy - 0.45, ZP + 0.0)) , 0.010) if False else None

    # ------------------------------------------------ engrenagens encaixadas (A-B-C-D)
    gz = ZP + 0.12
    eng = [("engA", -1.70, 1.88, 0.45, 15, 2), ("engB", -0.96, 2.01, 0.30, 10, -3), ("engC", 0.20, 1.70, 0.90, 30, 1),
           ("engD", 1.50, 2.05, 0.45, 15, -2)]
    for nome, cx, cy, r, n, v in eng:
        g = c.grupo(nome, pivo=(cx, cy, gz))
        engrenagem(c, g, cx, cy, gz, r, n, {"engA": "metal_e", "engB": "cobre", "engC": "bronze", "engD": "metal_e"}[nome])
        c.girar(g, "z", -v)
    # canos com válvula e vapor (evento)
    c.grupo("canos")
    c.peca("canos", c.tubo([(-3.55, 0.95, ZP + 0.1), (3.0, 0.95, ZP + 0.1)], 0.07, segs=8, linhas="cobre"), 0.008)
    for x in (-3.0, -1.5, -0.2, 1.1, 2.4):
        c.peca("canos", c.cilindro((x, 0.9, ZP + 0.1), 0.1, 0.09, "metal_e", eixo="x", segs=8), 0.005) if False else None
        c.peca("canos", c.toro((x, 0.95, ZP + 0.1), 0.085, 0.02, "metal_e", segs=8, segs_tubo=3, rot=(0, 0, 90)), 0.004)
    c.peca("canos", c.tubo([(1.1, 0.95, ZP + 0.1), (1.1, 1.25, ZP + 0.1)], 0.045, segs=6, linhas="cobre"), 0.006)
    c.peca("canos", c.cilindro((1.05, 1.25, ZP + 0.1), 0.12, 0.05, "metal_e", eixo="x", segs=6), 0.004)
    c.peca("canos", c.tubo([(-3.55, 0.95, ZP + 0.1), (-3.55, 2.9, ZP + 0.1)], 0.06, segs=8, linhas="cobre"), 0.008)
    gv = c.grupo("valvula", pivo=(1.1, 1.35, ZP + 0.1))
    c.peca(gv, c.cilindro((1.1, 1.3, ZP + 0.1), 0.05, 0.02, "metal_e", segs=6), 0.003)
    c.peca(gv, c.toro((1.1, 1.38, ZP + 0.1), 0.08, 0.015, "brasa", segs=10, segs_tubo=3), 0.003)
    c.chaves(gv, "rot", "y", [(0, 0), (95, 0), (100, 90), (125, 90), (130, 0), (215, 0), (220, 90), (245, 90), (LOOP, 0)] if False else [(0, 0), (95, 0), (100, 90), (125, 90), (130, 0), (LOOP, 0)])
    for k in range(4):
        t0 = 100 + k * 6
        gp = c.grupo(f"vapor{k}", pivo=(1.1, 1.0, ZP + 0.4))
        c.peca(gp, c.esfera((1.1, 1.0, ZP + 0.4), 0.07, "branco", segs=7, aneis=5), 0)
        c.chaves_multi(gp, {("esc", "xyz"): [(0, 0.01), (t0, 0.01), (t0 + 3, 0.4), (t0 + 18, 1.6), (t0 + 19, 0.01), (LOOP, 0.01)],
                            ("pos", "y"): [(0, 0), (t0, 0), (t0 + 19, 0.8), (LOOP, 0.8)],
                            ("pos", "x"): [(0, 0), (t0, 0), (t0 + 19, 0.12 * (k - 1.5)), (LOOP, 0.12 * (k - 1.5))]}, interp="LINEAR")

    # ------------------------------------------------ forja (esquerda)
    fx, fz = -2.55, -1.35
    c.grupo("forja")
    c.peca("forja", c.caixa((fx, 0.55, fz), (1.7, 1.1, 1.0), "pedra2", chanfro=0.05), 0.012, plano=True)
    c.peca("forja", c.caixa((fx, 1.25, fz - 0.1), (1.3, 0.5, 0.7), "pedra", chanfro=0.05), 0.012, plano=True)
    c.peca("forja", c.caixa((fx, 2.2, fz - 0.2), (0.6, 1.8, 0.5), "pedra2", chanfro=0.04), 0.012, plano=True)
    c.peca("forja", c.extrudar([(-0.4, 0), (0.4, 0), (0.4, 0.4), (0.3, 0.55), (0.0, 0.62), (-0.3, 0.55), (-0.4, 0.4)], 0.05, "carvao", origem=(fx, 0.2, fz + 0.51)), 0.008)
    c.peca("forja", c.extrudar([(-0.5, 0), (0.5, 0), (0.5, 0.5), (0.4, 0.66), (0.0, 0.76), (-0.4, 0.66), (-0.5, 0.5)], 0.03, "metal_e", origem=(fx, 0.17, fz + 0.49)), 0.008)
    gf = c.grupo("fogo_forja", pivo=(fx, 0.22, fz + 0.5))
    for k, (dx, h, lin) in enumerate(((-0.22, 0.3, "brasa"), (0.0, 0.46, "fogo"), (0.2, 0.34, "brasa"), (0.0, 0.28, "fogo2"))):
        c.peca(gf, c.extrudar([(-0.12, 0), (0.12, 0), (0.07, h * 0.6), (0.0, h), (-0.07, h * 0.6)], 0.02, lin, origem=(fx + dx, 0.22, fz + 0.535 + k * 0.004)), 0, luz=True)
    c.oscilar_multi(gf, [("esc", "y", 0.12, 6, 0.0), ("esc", "x", 0.08, 8, 0.2)])
    gl = c.grupo("fogo_rajada", pivo=(fx, 0.22, fz + 0.5))
    c.peca(gl, c.extrudar([(-0.4, 0), (0.4, 0), (0.28, 0.5), (0.0, 0.85), (-0.28, 0.5)], 0.02, "fogo2", origem=(fx, 0.2, fz + 0.545)), 0, luz=True)
    c.chaves_multi(gl, {("esc", "xyz"): [(0, 0.01), (180, 0.01), (186, 1.0), (200, 1.15), (212, 0.01), (LOOP, 0.01)]}, interp="LINEAR")
    for k in range(3):  # brasas voando (luz)
        gb = c.grupo(f"fagulha{k}", pivo=(fx, 0.5, fz + 0.6))
        c.peca(gb, c.esfera((fx, 0.5, fz + 0.6), 0.02, "fogo2", segs=4, aneis=3), 0, luz=True)
        ks = [(q, ((q + k * 80) % 240) / 240) for q in range(0, LOOP + 1, 12)]
        c.chaves_multi(gb, {("pos", "y"): [(q, 1.0 * f) for q, f in ks], ("pos", "x"): [(q, 0.25 * math.sin(f * 8 + k)) for q, f in ks],
                            ("esc", "xyz"): [(q, max(0.01, math.sin(math.pi * f))) for q, f in ks]}, interp="LINEAR")
    # fole
    gfo = c.grupo("fole", pivo=(fx + 1.15, 0.4, fz + 0.4))
    c.peca(gfo, c.caixa((fx + 1.15, 0.4, fz + 0.4), (0.5, 0.35, 0.3), "madeira", chanfro=0.03), 0.010)
    c.peca(gfo, c.caixa((fx + 1.15, 0.4, fz + 0.4), (0.44, 0.28, 0.34), "carvao"), 0.0)
    c.peca("forja", c.tubo([(fx + 0.9, 0.4, fz + 0.4), (fx + 0.5, 0.25, fz + 0.5)], 0.04, segs=6, linhas="metal_e"), 0.005)
    c.chaves_multi(gfo, {("esc", "y"): [(0, 1.0), (30, 0.7), (60, 1.0), (90, 0.7), (120, 1.0), (150, 0.7), (180, 1.0), (210, 0.7), (LOOP, 1.0)]})
    # ------------------------------------------------ bigorna + martelo mecânico (evento)
    ax, az = 2.13, -0.7
    c.grupo("bigorna")
    c.peca("bigorna", c.cilindro((ax, 0, az), 0.2, 0.2, "madeira", r_topo=0.18, segs=10), 0.010)
    c.peca("bigorna", c.caixa((ax, 0.24, az), (0.52, 0.08, 0.3), "metal_e", chanfro=0.015), 0.008)
    c.peca("bigorna", c.caixa((ax, 0.34, az), (0.24, 0.14, 0.2), "metal_e", chanfro=0.015), 0.008)
    c.peca("bigorna", c.caixa((ax, 0.44, az), (0.62, 0.08, 0.28), "metal", chanfro=0.015), 0.008)
    c.peca("bigorna", c.cilindro((ax - 0.31, 0.48, az), 0.26, 0.07, "metal", r_topo=0.01, eixo="x", segs=8) if False else c.cilindro((ax + 0.31, 0.48, az), 0.2, 0.07, "metal", r_topo=0.01, eixo="x", segs=8), 0.006)
    c.peca("bigorna", c.caixa((ax, 0.50, az), (0.34, 0.02, 0.05), "quente"), 0, luz=True)
    gq = c.grupo("barra_quente", pivo=(ax, 0.51, az))
    c.peca(gq, c.caixa((ax - 0.02, 0.515, az), (0.42, 0.025, 0.06), "brasa"), 0.0, luz=True)
    c.oscilar(gq, "esc", "xyz", 0.03, ciclos=4)
    px_, py_ = 3.0, 1.25
    c.peca("bigorna", c.caixa((px_ + 0.1, 0.65, az), (0.16, 1.3, 0.16), "madeira", chanfro=0.02), 0.010)
    c.peca("bigorna", c.caixa((px_ + 0.1, 0.1, az), (0.5, 0.2, 0.3), "pedra", chanfro=0.02), 0.010)
    gm = c.grupo("martelo", pivo=(px_, py_, az))
    c.peca(gm, c.caixa((px_ - 0.5, py_, az), (1.1, 0.1, 0.1), "madeira", chanfro=0.015), 0.008)
    c.peca(gm, c.caixa((px_ - 1.0, py_ - 0.17, az), (0.3, 0.22, 0.2), "metal_e", chanfro=0.02), 0.010)
    c.peca(gm, c.caixa((px_ - 1.0, py_ - 0.31, az), (0.26, 0.06, 0.16), "metal", chanfro=0.01), 0.006)
    c.peca(gm, c.cilindro((px_, py_, az - 0.1), 0.2, 0.06, "metal_e", eixo="z", segs=8), 0.004)
    strikes = [40, 62, 84, 150, 172]
    ks = [(0, -34)]
    for sk in strikes:
        ks += [(sk - 12, -34), (sk, 29), (sk + 4, 29), (sk + 12, -34)]
    ks.append((LOOP, -34))
    c.chaves(gm, "rot", "z", sorted({q: v for q, v in ks}.items()), interp="LINEAR")
    for k in range(2):
        gs = c.grupo(f"faisca{k}", pivo=(ax + 0.1, 0.52, az))
        for j in range(6):
            a = (j / 6) * math.pi + 0.2 + k * 0.3
            c.peca(gs, c.esfera((ax + 0.1 + 0.22 * math.cos(a), 0.52 + 0.2 * math.sin(a), az + 0.1 * (j % 3 - 1)), 0.022, "fogo2" if j % 2 else "fogo", segs=4, aneis=3), 0, luz=True)
        kk = {("esc", "xyz"): [(0, 0.01)], ("pos", "y"): [(0, 0)]}
        for sk in strikes:
            kk[("esc", "xyz")] += [(sk, 0.01), (sk + 1, 0.3), (sk + 12, 1.5 + 0.3 * k), (sk + 13, 0.01)]
            kk[("pos", "y")] += [(sk, 0), (sk + 6, 0.15), (sk + 13, -0.12)]
        kk[("esc", "xyz")].append((LOOP, 0.01)); kk[("pos", "y")].append((LOOP, 0))
        c.chaves_multi(gs, {t: sorted({q: v for q, v in l}.items()) for t, l in kk.items()}, interp="LINEAR")
    gfl = c.grupo("clarao", pivo=(ax, 0.55, az + 0.2))
    estrela4(c, gfl, ax, 0.55, az + 0.2, 0.28, "fogo2")
    kk = [(0, 0.01)]
    for sk in strikes:
        kk += [(sk, 0.01), (sk + 1, 1.0), (sk + 5, 0.01)]
    kk.append((LOOP, 0.01))
    c.chaves(gfl, "esc", "xyz", sorted({q: v for q, v in kk}.items()), interp="LINEAR")

    # ------------------------------------------------ esmeril com faíscas
    sx, sz = -3.35, -0.2
    c.grupo("esmeril")
    c.peca("esmeril", c.caixa((sx, 0.4, sz), (0.55, 0.08, 0.4), "madeira", chanfro=0.02), 0.008)
    for dx in (-0.22, 0.22):
        for dz in (-0.15, 0.15):
            c.peca("esmeril", c.cilindro((sx + dx, 0, sz + dz), 0.38, 0.03, "madeira", segs=5), 0.004)
    c.peca("esmeril", c.caixa((sx - 0.15, 0.62, sz), (0.05, 0.3, 0.08), "metal_e"), 0.004)
    c.peca("esmeril", c.caixa((sx + 0.15, 0.62, sz), (0.05, 0.3, 0.08), "metal_e"), 0.004)
    g = c.grupo("pedra_esmeril", pivo=(sx, 0.7, sz))
    c.peca(g, c.cilindro((sx - 0.06, 0.7, sz), 0.12, 0.22, "pedra2", eixo="x", segs=14), 0.008)
    for k in range(4):
        a = k * math.pi / 2
        c.peca(g, c.caixa((sx, 0.7 + 0.12 * math.cos(a), sz + 0.12 * math.sin(a)), (0.13, 0.03, 0.03), "carvao"), 0)
    c.girar(g, "x", 3)
    for k in range(3):
        gs = c.grupo(f"faisca_e{k}", pivo=(sx + 0.05, 0.62, sz + 0.22))
        c.peca(gs, c.esfera((sx + 0.05, 0.62, sz + 0.22), 0.02, "fogo2", segs=4, aneis=3), 0, luz=True)
        ks = [(q, ((q + k * 8) % 24) / 24) for q in range(0, LOOP + 1, 3)]
        c.chaves_multi(gs, {("pos", "z"): [(q, 0.3 * f) for q, f in ks], ("pos", "y"): [(q, 0.1 * f - 0.35 * f * f) for q, f in ks],
                            ("esc", "xyz"): [(q, max(0.01, 1 - f)) for q, f in ks]}, interp="LINEAR")

    # ------------------------------------------------ bancada (mesa) com ferramentas, barris, armadura, barras
    c.grupo("itens")
    c.peca("itens", c.caixa((-1.1, 0.46, -0.45), (0.9, 0.08, 0.5), "madeira", chanfro=0.02), 0.010)
    for dx in (-0.4, 0.4):
        for dz in (-0.2, 0.2):
            c.peca("itens", c.caixa((-1.1 + dx, 0.21, -0.45 + dz), (0.07, 0.42, 0.07), "madeira"), 0.005)
    c.peca("itens", c.caixa((-1.4, 0.54, -0.42), (0.2, 0.04, 0.12), "metal"), 0.004)
    c.peca("itens", c.caixa((-1.4, 0.60, -0.42), (0.1, 0.08, 0.08), "metal_e"), 0.004)
    c.peca("itens", c.tubo([(-0.8, 0.52, -0.4), (-0.6, 0.52, -0.45)], 0.015, segs=5, linhas="metal_e"), 0.004)
    c.peca("itens", c.tubo([(-0.8, 0.52, -0.45), (-0.6, 0.52, -0.4)], 0.015, segs=5, linhas="metal_e"), 0.004)
    # barris (água) e armadura
    c.peca("itens", c.cilindro((3.9, 0, -0.5), 0.5, 0.25, "madeira", r_topo=0.25, segs=10), 0.010)
    c.peca("itens", c.cilindro((3.9, 0.5, -0.5), 0.01, 0.22, "azul", segs=10), 0)
    for y in (0.12, 0.38):
        c.peca("itens", c.toro((3.9, y, -0.5), 0.255, 0.014, "metal_e", segs=10, segs_tubo=3), 0)
    c.peca("itens", c.cilindro((-4.0, 0, -1.0), 0.4, 0.25, "madeira", r_topo=0.25, segs=10), 0.010)
    c.peca("itens", c.cilindro((-4.0, 0.4, -1.0), 0.01, 0.22, "carvao", segs=10), 0)
    # armadura em pedestal (à direita da janela)
    arx, arz = 4.2, -1.3
    c.peca("itens", c.cilindro((arx, 0, arz), 0.1, 0.28, "pedra", segs=8), 0.008)
    c.peca("itens", c.caixa((arx, 0.55, arz), (0.34, 0.62, 0.2), "metal", chanfro=0.04), 0.008)
    c.peca("itens", c.esfera((arx, 1.05, arz), 0.15, "metal", segs=8, aneis=6), 0.008)
    c.peca("itens", c.caixa((arx, 1.05, arz + 0.12), (0.2, 0.04, 0.05), "preto"), 0)
    c.peca("itens", c.tubo([(arx - 0.2, 0.7, arz), (arx - 0.35, 0.3, arz + 0.05)], 0.05, segs=6, linhas="metal"), 0.005)
    c.peca("itens", c.tubo([(arx + 0.2, 0.7, arz), (arx + 0.4, 0.3, arz + 0.05)], 0.05, segs=6, linhas="metal"), 0.005)
    # barras de metal brilhando (pilha)
    for i in range(3):
        for j in range(3 - i):
            c.peca("itens", c.caixa((-3.45 + j * 0.34 + i * 0.17, 0.08 + i * 0.16, -0.05), (0.32, 0.14, 0.18), "metal", chanfro=0.02), 0.006)
    for k, (x, y) in enumerate(((-3.45, 0.2), (-3.1, 0.2), (-3.28, 0.36))):
        g = c.grupo(f"brilho{k}", pivo=(x, y, 0.1))
        estrela4(c, g, x, y, 0.1, 0.12, "branco" if False else "lua")
        c.oscilar(g, "esc", "xyz", 0.9, ciclos=3, fase=k * 0.33)
    # espadas na parede
    for k, x in enumerate((3.5, 3.85)):
        c.peca("itens", c.caixa((x, 1.0, ZP + 0.05), (0.07, 0.9, 0.02), "metal", chanfro=0.005), 0.004)
        c.peca("itens", c.caixa((x, 0.52, ZP + 0.05), (0.26, 0.05, 0.04), "cobre"), 0.004)
        c.peca("itens", c.caixa((x, 0.42, ZP + 0.05), (0.04, 0.16, 0.04), "madeira"), 0.003)

    # ------------------------------------------------ correntes e tochas
    for k, x in enumerate((-0.2, 1.1, -3.9)):
        g = c.grupo(f"corrente{k}", pivo=(x, 3.0, -1.3 + 0.15 * k))
        for j in range(9):
            yy = 2.95 - j * 0.1
            c.peca(g, c.caixa((x, yy, -1.3 + 0.15 * k), (0.05, 0.1, 0.02) if j % 2 else (0.02, 0.1, 0.05), "metal_e"), 0.004)
        c.peca(g, c.cilindro((x, 1.95, -1.3 + 0.15 * k), 0.12, 0.07, "cobre", r_topo=0.0, segs=5, eixo=(0, -1, 0)), 0.004)
        c.oscilar_multi(g, [("rot", "z", 5.0, 1, k * 0.25), ("rot", "x", 3.0, 2, k * 0.17)])
    for k, x in enumerate((-0.55, 1.1)):
        g = c.grupo(f"tocha{k}", pivo=(x, 1.2 + 0.0, ZP + 0.15))
        c.peca("itens", c.cilindro((x, 0.85, ZP + 0.1), 0.35, 0.03, "madeira", r_topo=0.045, segs=6, eixo=(0, 1, 0.3)) if False else c.cilindro((x, 0.85, ZP + 0.08), 0.32, 0.035, "madeira", segs=6), 0.005)
        c.peca("itens", c.cilindro((x, 1.12, ZP + 0.08), 0.06, 0.06, "metal_e", r_topo=0.07, segs=6), 0.004)
        c.peca(g, c.extrudar([(-0.07, 0), (0.07, 0), (0.04, 0.12), (0.0, 0.22), (-0.04, 0.12)], 0.02, "fogo", origem=(x, 1.2, ZP + 0.09)), 0, luz=True)
        c.peca(g, c.extrudar([(-0.04, 0), (0.04, 0), (0.0, 0.14)], 0.02, "fogo2", origem=(x, 1.2, ZP + 0.1)), 0, luz=True)
        c.oscilar_multi(g, [("esc", "y", 0.2, 6, k * 0.3), ("esc", "x", 0.1, 8, k * 0.2)])
    # lanterna a óleo (noite brilha)
    g = c.grupo("lampiao", pivo=(0.5, 3.0, -0.9))
    c.peca(g, c.tubo([(0.5, 3.0, -0.9), (0.5, 2.55, -0.9)], 0.01, segs=4, linhas="metal_e"), 0.002)
    c.peca(g, c.cilindro((0.5, 2.3, -0.9), 0.22, 0.09, "metal_e", r_topo=0.07, segs=6), 0.005)
    c.peca(g, c.esfera((0.5, 2.4, -0.9), 0.06, "fogo2", segs=6, aneis=5), 0, luz=True)
    c.oscilar_multi(g, [("rot", "z", 3.0, 1, 0.0), ("esc", "xyz", 0.0, 1, 0.0)])

    # ------------------------------------------------ âncoras
    c.ancora("parede", (-0.4, 0.55, ZP + 0.06), 0.45) if False else c.ancora("parede", (-0.35, 0.95, ZP + 0.06), 0.45)
    c.ancora("teto", (0.0, 2.85, ZP + 0.45), 3.4)
    c.ancora("chao_e", (-2.4, 0.0, 0.55), 0.85)
    c.ancora("chao_d", (2.9, 0.0, 0.55), 0.85)
    c.ancora("mesa", (-1.1, 0.5, -0.45), 0.45)
    c.ancora("porta", (3.3, 1.6, ZP + 0.07), 0.45) if False else c.ancora("porta", (-1.5, 2.7, ZP + 0.07), 0.45)


def main():
    a = args_padrao("lazer_slime_metal")
    instalar_compactador(3)
    instalar_casco_leve()
    c = Cena("lazer_slime_metal", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
