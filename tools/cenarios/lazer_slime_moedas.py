#!/usr/bin/env python3
"""Lazer do Slime Cofrinho: banco de brinquedo.

Porta de cofre redonda com volante girando, máquina de moedas cuspindo moedas que voam em arco até a boca do
porquinho gigante (evento), torre de moedas que cresce e desmorona, gráfico de barras subindo com seta, calculadora
gigante com teclas apertadas e visor piscando, sininho do balcão (evento), relógio, janela com céu por período,
notas empilhadas, luzes da máquina piscando, moedas girando.

  /tmp/bvenv/bin/python tools/cenarios/lazer_slime_moedas.py -o /tmp/cenarios/lazer_slime_moedas.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _slime_comum import estrela4, instalar_casco_leve, instalar_compactador  # noqa: E402

PALETA = {
    "piso_a": tons("F6EFD6", 0.12, 0.24, 0.10),
    "piso_b": tons("A9DCC6", 0.14, 0.28, 0.12),
    "parede": tons("6CC9AE", 0.18, 0.34, 0.15),
    "parede2": tons("4CAE92", 0.18, 0.34, 0.15),
    "madeira": tons("A8683A", 0.20, 0.36, 0.18),
    "ouro": tons("FFD23E", 0.20, 0.36, 0.40),
    "ouro_e": tons("E0A91F", 0.20, 0.36, 0.20),
    "metal": tons("BAC7D4", 0.20, 0.38, 0.40),
    "metal_e": tons("6A788A", 0.20, 0.38, 0.25),
    "rosa": tons("FF9DBB", 0.16, 0.30, 0.35),
    "rosa2": tons("E8668F", 0.18, 0.34, 0.25),
    "verde_n": tons("8FD27A", 0.18, 0.34, 0.25),
    "verm": tons("E5453F", 0.20, 0.36, 0.28),
    "azul": tons("4B8BE8", 0.20, 0.36, 0.28),
    "branco": tons("FFFFFF", 0.10, 0.20, 0.0),
    "carvao": tons("2E3340", 0.15, 0.30, 0.15),
    "luz_v": plano("6BFF9A"),
    "luz_r": plano("FF6A6A"),
    "luz_a": plano("FFE870"),
    "ceu_dia": plano("9FDCFF"),
    "ceu_tarde": plano("F7A068"),
    "ceu_noite": plano("1A2455"),
    "sol": plano("FFF2A0"),
    "lua": plano("F4F6FF"),
    "nuvem": plano("FFFFFF"),
}
ZP = -2.0


def moeda(c, g, x, y, z, r, eixo="z", cont=0.007):
    c.peca(g, c.cilindro((x, y, z), r * 0.22, r, "ouro", eixo=eixo, segs=12), cont)
    if eixo == "z":
        c.peca(g, c.cilindro((x, y, z + r * 0.22), r * 0.03, r * 0.68, "ouro_e", eixo="z", segs=10), 0)
        c.peca(g, c.cilindro((x, y, z - r * 0.25), r * 0.03, r * 0.68, "ouro_e", eixo="z", segs=10), 0)
        c.peca(g, c.caixa((x, y, z + r * 0.26), (r * 0.12, r * 0.7, r * 0.02), "ouro"), 0)
    else:
        c.peca(g, c.cilindro((x, y + r * 0.22, z), r * 0.03, r * 0.68, "ouro_e", segs=10), 0)


def arco_pts(w, h0, n=10):
    pts = [(-w, 0), (w, 0), (w, h0)]
    for i in range(1, n):
        a = math.pi * i / n
        pts.append((w * math.cos(a), h0 + w * math.sin(a)))
    pts.append((-w, h0))
    return pts


def construir(c: Cena):
    # ------------------------------------------------ salão do banco
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.05, -0.1), (12.4, 0.1, 4.6), "piso_a"), 0, plano=True)
    for i in range(-8, 8):
        for j in range(-3, 1):
            if (i + j) % 2:
                c.peca("sala", c.caixa((i * 0.6 + 0.3, 0.002, j * 0.6 + 0.3), (0.6, 0.004, 0.6), "piso_b"), 0)
    c.peca("sala", c.caixa((0, 1.9, ZP - 0.05), (12.4, 3.8, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.45, ZP + 0.03), (12.4, 0.9, 0.06), "parede2"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.92, ZP + 0.06), (12.4, 0.06, 0.1), "ouro", chanfro=0.015), 0.006)
    for i in range(-11, 12):
        x = i * 0.56
        c.peca("sala", c.tinta([(x, 0.08, ZP + 0.062), (x, 0.86, ZP + 0.062)], 0.012, linha="parede", afasta=0.0), 0)
    for k in range(-10, 11):  # papel de parede com moedinhas
        x = k * 0.62
        for y in (1.3, 2.0, 2.7):
            yy = y + (0.3 if k % 2 else 0)
            if abs(x) < 1.1 and 0.5 < yy < 2.6:
                continue
            c.peca("sala", c.cilindro((x, yy, ZP + 0.005), 0.005, 0.07, "ouro", eixo="z", segs=8), 0)
    for x in (-1.45, 1.45, -3.7, 3.7):  # pilastras
        c.peca("sala", c.caixa((x, 1.8, ZP + 0.12), (0.26, 3.6, 0.2), "marmore" if False else "branco", chanfro=0.02), 0.010)
        c.peca("sala", c.caixa((x, 0.1, ZP + 0.14), (0.34, 0.2, 0.26), "metal"), 0.008)
        c.peca("sala", c.caixa((x, 3.5, ZP + 0.14), (0.34, 0.2, 0.26), "metal"), 0.008)
    c.peca("sala", c.caixa((0, 3.55, ZP + 0.2), (12.4, 0.25, 0.4), "ouro_e", chanfro=0.03), 0.010)
    # ------------------------------------------------ cofre redondo
    vx, vy, vz = 0.0, 1.55, ZP + 0.05
    c.peca("sala", c.cilindro((vx, vy, vz), 0.12, 1.08, "metal_e", eixo="z", segs=22, chanfro=0.0), 0.012)
    c.peca("sala", c.cilindro((vx, vy, vz + 0.12), 0.06, 0.95, "metal", eixo="z", segs=22), 0.010)
    for k in range(12):
        a = k * math.pi / 6
        c.peca("sala", c.cilindro((vx + 0.8 * math.cos(a), vy + 0.8 * math.sin(a), vz + 0.18), 0.03, 0.045, "metal_e", eixo="z", segs=6), 0.003)
    c.peca("sala", c.cilindro((vx, vy, vz + 0.18), 0.04, 0.5, "metal_e", eixo="z", segs=18), 0.006)
    g = c.grupo("volante", pivo=(vx, vy, vz + 0.22))
    c.peca(g, c.cilindro((vx, vy, vz + 0.22), 0.06, 0.1, "ouro", eixo="z", segs=10), 0.006)
    for k in range(6):
        a = k * math.pi / 3
        c.peca(g, c.caixa((vx + 0.2 * math.cos(a), vy + 0.2 * math.sin(a), vz + 0.24), (0.4, 0.05, 0.05), "ouro", rot=(0, 0, math.degrees(a))), 0.004)
        c.peca(g, c.esfera((vx + 0.42 * math.cos(a), vy + 0.42 * math.sin(a), vz + 0.24), 0.045, "verm", segs=6, aneis=4), 0.004)
    c.girar(g, "z", -1)
    gm = c.grupo("mostrador_cofre", pivo=(vx + 0.62, vy - 0.4, vz + 0.2))
    c.peca(gm, c.cilindro((vx + 0.62, vy - 0.4, vz + 0.19), 0.02, 0.1, "branco", eixo="z", segs=12), 0.004)
    c.peca(gm, c.caixa((vx + 0.62, vy - 0.37, vz + 0.215), (0.015, 0.07, 0.004), "verm"), 0)
    c.chaves(gm, "rot", "z", [(0, 0), (60, 40), (120, -30), (180, 70), (LOOP, 0)])
    # ------------------------------------------------ relógio
    g = c.grupo("rel_h", pivo=(0, 2.95, ZP + 0.11))
    c.peca("sala", c.cilindro((0, 2.95, ZP + 0.04), 0.05, 0.27, "ouro_e", eixo="z", segs=18), 0.008)
    c.peca("sala", c.cilindro((0, 2.95, ZP + 0.09), 0.01, 0.22, "branco", eixo="z", segs=18), 0)
    for h in range(4):
        a = h * math.pi / 2
        c.peca("sala", c.tinta([(0.17 * math.sin(a), 2.95 + 0.17 * math.cos(a), ZP + 0.105), (0.2 * math.sin(a), 2.95 + 0.2 * math.cos(a), ZP + 0.105)], 0.015), 0)
    c.peca(g, c.caixa((0, 2.995, ZP + 0.115), (0.025, 0.12, 0.008), "carvao"), 0)
    c.girar(g, "z", -1)
    g = c.grupo("rel_m", pivo=(0, 2.95, ZP + 0.12))
    c.peca(g, c.caixa((0, 3.02, ZP + 0.125), (0.016, 0.18, 0.008), "verm"), 0)
    c.girar(g, "z", -6)
    # ------------------------------------------------ janela (céu por período)
    wx = -3.1
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"janela_{per}", periodo=per)
        c.peca(g, c.extrudar(arco_pts(0.42, 1.2), 0.02, ceu, origem=(wx, 1.15, ZP + 0.03)), 0, luz=True)
    c.peca("sala", c.extrudar(arco_pts(0.52, 1.2), 0.06, "ouro_e", origem=(wx, 1.08, ZP + 0.0)), 0.010)
    c.peca("sala", c.caixa((wx, 1.85, ZP + 0.06), (0.04, 2.0, 0.03), "ouro_e"), 0.004)
    c.peca("sala", c.caixa((wx, 2.0, ZP + 0.06), (0.84, 0.04, 0.03), "ouro_e"), 0.004)
    g = c.grupo("sol_j", pivo=(wx + 0.18, 2.55, ZP + 0.045), pai="janela_dia")
    c.peca(g, c.cilindro((wx + 0.18, 2.55, ZP + 0.045), 0.01, 0.1, "sol", eixo="z", segs=12), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.04, ciclos=1)
    g = c.grupo("nuvem_j", pivo=(wx, 2.2, ZP + 0.05), pai="janela_dia")
    c.peca(g, c.juntar_obs([c.esfera((wx + dx, 2.2, ZP + 0.05), r, "nuvem", segs=7, aneis=4, escala=(1, 0.8, 0.2))
                            for dx, r in ((0, 0.1), (0.1, 0.07), (-0.1, 0.07))]), 0, luz=True)
    c.oscilar(g, "pos", "x", 0.2, ciclos=1)
    g = c.grupo("lua_j", pivo=(wx - 0.1, 2.5, ZP + 0.05), pai="janela_noite")
    c.peca(g, c.cilindro((wx - 0.1, 2.5, ZP + 0.05), 0.005, 0.1, "lua", eixo="z", segs=12), 0, luz=True)
    for k, (dx, y) in enumerate(((0.18, 2.35), (-0.15, 2.0), (0.1, 1.7))):
        g = c.grupo(f"est{k}", pivo=(wx + dx, y, ZP + 0.05), pai="janela_noite")
        estrela4(c, g, wx + dx, y, ZP + 0.05, 0.06, "lua")
        c.oscilar(g, "esc", "xyz", 0.5, ciclos=[2, 3, 2][k], fase=k * 0.2)

    # ------------------------------------------------ gráfico na parede (barras sobem + seta)
    gx, gy = 2.75, 2.1
    c.peca("sala", c.caixa((gx, gy, ZP + 0.04), (1.5, 1.1, 0.06), "madeira", chanfro=0.02), 0.010)
    c.peca("sala", c.caixa((gx, gy, ZP + 0.075), (1.36, 0.96, 0.01), "branco"), 0)
    for k in range(4):
        c.peca("sala", c.tinta([(gx - 0.62, gy - 0.4 + k * 0.25, ZP + 0.082), (gx + 0.62, gy - 0.4 + k * 0.25, ZP + 0.082)], 0.006, linha="metal", afasta=0.0), 0)
    c.peca("sala", c.tinta([(gx - 0.62, gy - 0.44, ZP + 0.085), (gx - 0.62, gy + 0.44, ZP + 0.085)], 0.014, afasta=0.0), 0)
    hs = (0.18, 0.3, 0.26, 0.48, 0.7)
    for k, h in enumerate(hs):
        bx = gx - 0.46 + k * 0.23
        g = c.grupo(f"barra{k}", pivo=(bx, gy - 0.42, ZP + 0.09))
        c.peca(g, c.caixa((bx, gy - 0.42 + h / 2, ZP + 0.09), (0.15, h, 0.02), ["azul", "verde_n", "ouro", "rosa2", "verm"][k]), 0.004)
        q0 = 20 + k * 16
        c.chaves(g, "esc", "y", [(0, 0.05), (q0, 0.05), (q0 + 22, 1.08), (q0 + 30, 1.0), (205, 1.0), (222, 0.05), (LOOP, 0.05)])
    pts = [(gx - 0.46, gy - 0.3), (gx - 0.23, gy - 0.12), (gx, gy - 0.2), (gx + 0.23, gy + 0.1), (gx + 0.46, gy + 0.36)]
    c.peca("sala", c.tinta([(x, y, ZP + 0.1) for x, y in pts], 0.025, linha="verm", afasta=0.0), 0)
    g = c.grupo("seta", pivo=(pts[0][0], pts[0][1], ZP + 0.105))
    c.peca(g, c.extrudar([(0.07, 0), (-0.05, 0.05), (-0.05, -0.05)], 0.01, "verm", origem=(pts[0][0], pts[0][1], ZP + 0.105), rot=(0, 0, 0)), 0.004)
    tr = [(q, pts[min(4, int(q / 48))][0] - pts[0][0]) for q in range(0, 241, 48)]
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (48, 0.23), (96, 0.46), (144, 0.69), (192, 0.92), (LOOP, 0.92)],
                       ("pos", "y"): [(0, 0), (48, 0.18), (96, 0.1), (144, 0.4), (192, 0.66), (LOOP, 0.66)],
                       ("vis", "xyz"): [(0, 1), (200, 1), (206, 0), (LOOP, 0)]}, interp="LINEAR") if False else None
    # seta: percorre a linha (ida) e reaparece no início
    kx = [(0, 0.0), (36, 0.23), (72, 0.46), (108, 0.69), (144, 0.92), (200, 0.92), (201, 0.0), (LOOP, 0.0)]
    ky = [(0, 0.0), (36, 0.18), (72, 0.1), (108, 0.4), (144, 0.66), (200, 0.66), (201, 0.0), (LOOP, 0.0)]
    c.chaves_multi(g, {("pos", "x"): kx, ("pos", "y"): ky, ("rot", "z"): [(0, 30), (36, 20), (72, -10), (108, 50), (144, 50), (LOOP, 30)]}, interp="LINEAR")

    # ------------------------------------------------ máquina de moedas (esquerda) + moedas voadoras (evento)
    mx, mz = -2.2, -1.25
    c.grupo("maquina")
    c.peca("maquina", c.caixa((mx, 0.75, mz), (0.8, 1.5, 0.55), "verm", chanfro=0.06), 0.012, plano=True)
    c.peca("maquina", c.caixa((mx, 1.6, mz), (0.95, 0.2, 0.7), "ouro_e", chanfro=0.04), 0.010)
    c.peca("maquina", c.cilindro((mx, 1.7, mz), 0.3, 0.42, "metal", r_topo=0.16, segs=10), 0.010)
    c.peca("maquina", c.caixa((mx, 1.1, mz + 0.28), (0.56, 0.3, 0.02), "carvao"), 0.004)
    c.peca("maquina", c.caixa((mx, 0.42, mz + 0.29), (0.34, 0.05, 0.06), "carvao"), 0.004)
    c.peca("maquina", c.caixa((mx, 0.25, mz + 0.35), (0.5, 0.06, 0.3), "metal", chanfro=0.02), 0.006)
    c.peca("maquina", c.caixa((mx, 0.32, mz + 0.35), (0.46, 0.06, 0.02), "metal_e"), 0)
    for k in range(3):
        lin = ("luz_r", "luz_a", "luz_v")[k]
        g = c.grupo(f"lampada{k}", pivo=(mx - 0.2 + k * 0.2, 0.7, mz + 0.285))
        c.peca(g, c.cilindro((mx - 0.2 + k * 0.2, 0.7, mz + 0.275), 0.02, 0.055, lin, eixo="z", segs=8), 0.003, luz=True)
        c.piscar(g, [(a, a + 12) for a in range(k * 12, LOOP, 36)])
    g = c.grupo("tela_maq", pivo=(mx, 1.1, mz + 0.29))
    for k in range(4):
        c.peca(g, c.caixa((mx - 0.18 + k * 0.12, 1.1, mz + 0.295), (0.07, 0.14, 0.006), "luz_v"), 0, luz=True)
    c.oscilar(g, "esc", "y", 0.0, ciclos=1)
    for t0, nome in ((82, "voa0"), (182, "voa1")):
        g = c.grupo(nome, pivo=(mx, 0.45, mz + 0.3))
        moeda(c, g, mx, 0.45, mz + 0.3, 0.1)
        dx, dy = 1.85 - mx, 1.1 - 0.45
        kx, ky, kr, kv = [(0, 0.0)], [(0, 0.0)], [(0, 0)], [(0, 0)]
        dur = 36
        for i in range(0, 13):
            u = i / 12
            q = t0 + dur * u
            kx.append((q, dx * u)); ky.append((q, dy * u + 1.5 * 4 * u * (1 - u))); kr.append((q, 720 * u)); kv.append((q, 1))
        kv.append((t0 + dur + 1, 0)); kx.append((t0 + dur + 1, dx)); ky.append((t0 + dur + 1, dy)); kr.append((t0 + dur + 1, 720))
        if t0 + dur + 2 < LOOP:
            kx.append((LOOP, dx)); ky.append((LOOP, dy)); kr.append((LOOP, 720)); kv.append((LOOP, 0))
        kv.insert(1, (t0 - 1, 0))
        d = lambda l: sorted({q: v for q, v in l}.items())
        c.chaves_multi(g, {("pos", "x"): d(kx), ("pos", "y"): d(ky), ("rot", "y"): d(kr), ("vis", "xyz"): d(kv)}, interp="LINEAR")
    # ------------------------------------------------ porquinho gigante (direita) com boca que abre
    px, pz, py = 1.9, -0.95, 0.55
    g = c.grupo("porquinho", pivo=(px, 0.0, pz))
    c.peca(g, c.esfera((px, py, pz), 0.55, "rosa", segs=14, aneis=8, escala=(1.15, 0.95, 1.0)), 0.012)
    for dx in (-0.3, 0.3):
        for dz in (-0.25, 0.25):
            c.peca(g, c.cilindro((px + dx, 0.0, pz + dz), 0.2, 0.1, "rosa2", segs=7), 0.006)
    c.peca(g, c.cilindro((px, py - 0.02, pz + 0.48), 0.14, 0.17, "rosa2", eixo="z", segs=10), 0.008)
    for dx in (-0.06, 0.06):
        c.peca(g, c.esfera((px + dx, py + 0.03, pz + 0.64), 0.022, "carvao", segs=5, aneis=4), 0)
    for dx in (-0.2, 0.2):
        c.peca(g, c.esfera((px + dx, py + 0.22, pz + 0.44), 0.075, "branco", segs=7, aneis=5), 0.004)
        c.peca(g, c.esfera((px + dx, py + 0.22, pz + 0.51), 0.04, "preto", segs=5, aneis=4), 0)
        c.peca(g, c.extrudar([(-0.1, 0), (0.1, 0), (0.0, 0.2)], 0.03, "rosa2", origem=(px + dx * 1.4, py + 0.42, pz + 0.25), rot=(0, 0, 20 * (1 if dx > 0 else -1) * -1)), 0.006)
    c.peca(g, c.caixa((px, py + 0.52, pz), (0.26, 0.012, 0.05), "carvao"), 0)
    c.peca(g, c.tubo([(px - 0.6, py + 0.1, pz - 0.1), (px - 0.75, py + 0.25, pz - 0.1), (px - 0.65, py + 0.38, pz - 0.1), (px - 0.55, py + 0.3, pz - 0.1)], 0.018, segs=5, linhas="rosa2"), 0.004)
    c.peca(g, c.tinta([(px - 0.15, py + 0.12, pz + 0.545), (px + 0.15, py + 0.12, pz + 0.545)], 0.01, normal=(0, 0, 1), afasta=0.0), 0)
    # recebe a moedinha: aperta
    sq = [(0, 1.0), (116, 1.0), (122, 0.92), (130, 1.06), (138, 1.0), (216, 1.0), (222, 0.92), (230, 1.06), (238, 1.0), (LOOP, 1.0)]
    c.chaves_multi(g, {("esc", "y"): sq, ("esc", "x"): [(q, 1.0 + (1.0 - v) * 0.5) for q, v in sq], ("esc", "z"): [(q, 1.0 + (1.0 - v) * 0.5) for q, v in sq]})
    gj = c.grupo("mandibula", pivo=(px, py - 0.14, pz + 0.38), pai="porquinho")
    c.peca(gj, c.caixa((px, py - 0.17, pz + 0.5), (0.24, 0.05, 0.22), "rosa2", chanfro=0.015), 0.005)
    c.peca(gj, c.caixa((px, py - 0.145, pz + 0.5), (0.2, 0.01, 0.18), "verm"), 0)
    c.chaves(gj, "rot", "x", [(0, 0), (108, 0), (116, 30), (132, 30), (140, 0), (208, 0), (216, 30), (232, 30), (240, 0)] if False else [(0, 0), (108, 0), (116, 30), (132, 0), (208, 0), (216, 30), (232, 0), (LOOP, 0)])
    ge = c.grupo("orelha_pig", pivo=(px + 0.28, py + 0.45, pz + 0.25), pai="porquinho")
    c.peca(ge, c.extrudar([(-0.04, 0), (0.04, 0), (0.0, 0.08)], 0.02, "rosa", origem=(px + 0.28, py + 0.5, pz + 0.25)), 0)
    c.oscilar(ge, "rot", "z", 12, ciclos=4)
    # ------------------------------------------------ calculadora gigante (extrema direita)
    cx_, cz_ = 3.45, -1.0
    c.grupo("calc")
    c.peca("calc", c.caixa((cx_, 0.8, cz_), (0.95, 1.6, 0.18), "carvao", chanfro=0.06, rot=(-12, 0, 0)), 0.012)
    c.peca("calc", c.caixa((cx_, 1.35, cz_ + 0.115), (0.78, 0.3, 0.02), "luz_v" if False else "branco", rot=(-12, 0, 0)), 0.004)
    gd = c.grupo("visor", pivo=(cx_, 1.35, cz_ + 0.13))
    for k in range(4):
        c.peca(gd, c.caixa((cx_ - 0.24 + k * 0.17, 1.35, cz_ + 0.13), (0.08, 0.2, 0.01), "luz_v", rot=(-12, 0, 0)), 0, luz=True)
    c.oscilar(gd, "esc", "x", 0.04, ciclos=6)
    for r in range(4):
        for k in range(3):
            gk = c.grupo(f"tecla{r}{k}", pivo=(cx_ - 0.26 + k * 0.26, 1.0 - r * 0.22, cz_ + 0.11)) if (r, k) in ((0, 1), (1, 2), (2, 0)) else "calc"
            c.peca(gk, c.caixa((cx_ - 0.26 + k * 0.26, 1.0 - r * 0.2, cz_ + 0.1 + (0.02 if r else 0.0)), (0.2, 0.14, 0.05), ("ouro", "azul", "verm", "verde_n")[r], chanfro=0.015, rot=(-12, 0, 0)), 0.006)
            if (r, k) in ((0, 1), (1, 2), (2, 0)):
                t0 = {(0, 1): 30, (1, 2): 90, (2, 0): 150}[(r, k)]
                c.chaves(gk, "pos", "z", [(0, 0), (t0, 0), (t0 + 4, -0.04), (t0 + 12, -0.04), (t0 + 16, 0), (LOOP, 0)], interp="LINEAR")
    # ------------------------------------------------ balcão com sininho, notas, torre de moedas
    c.grupo("balcao")
    c.peca("balcao", c.caixa((-1.0, 0.45, -0.35), (0.95, 0.08, 0.5), "madeira", chanfro=0.02), 0.010)
    c.peca("balcao", c.caixa((-1.0, 0.2, -0.35), (0.85, 0.4, 0.42), "madeira", chanfro=0.02), 0.010)
    c.peca("balcao", c.tinta([(-1.4, 0.27, -0.138), (-0.6, 0.27, -0.138)], 0.012, linha="ouro_e", afasta=0.0), 0)
    gb = c.grupo("sino", pivo=(-0.75, 0.55, -0.35))
    c.peca(gb, c.cilindro((-0.75, 0.49, -0.35), 0.09, 0.07, "ouro", r_topo=0.04, segs=10), 0.006)
    c.peca(gb, c.esfera((-0.75, 0.6, -0.35), 0.022, "ouro", segs=6, aneis=4), 0.003)
    c.chaves_multi(gb, {("rot", "z"): [(0, 0), (60, 0), (64, 18), (68, -14), (72, 10), (76, -6), (80, 0), (LOOP, 0)],
                        ("pos", "y"): [(0, 0), (60, 0), (64, 0.02), (72, 0.01), (80, 0), (LOOP, 0)]}, interp="LINEAR")
    for k in range(3):  # pilha de notas
        c.peca("balcao", c.caixa((-1.25, 0.52 + k * 0.045, -0.3), (0.26, 0.04, 0.14), "verde_n", rot=(0, 5 * k, 0)), 0.004)
    c.peca("balcao", c.tinta([(-1.37, 0.62, -0.3), (-1.13, 0.62, -0.3)], 0.01, linha="branco", normal=(0, 1, 0), afasta=0.0), 0)
    # torre de moedas crescendo (7 moedas empilhadas, aparecem em sequência, desmoronam no fim)
    tx, tz = -2.75, -0.05
    for k in range(7):
        g = c.grupo(f"torre{k}", pivo=(tx, 0.05 + k * 0.045, tz))
        moeda(c, g, tx + 0.01 * (k % 2), 0.025 + k * 0.045, tz, 0.17, eixo="y", cont=0.006) if False else None
        c.peca(g, c.cilindro((tx + 0.012 * ((k * 3) % 3 - 1), k * 0.05, tz), 0.045, 0.16, "ouro", segs=12), 0.006)
        c.peca(g, c.cilindro((tx + 0.012 * ((k * 3) % 3 - 1), k * 0.05 + 0.047, tz), 0.004, 0.11, "ouro_e", segs=10), 0)
        t_i = 20 + k * 26
        c.chaves_multi(g, {("pos", "y"): [(0, 0.6), (t_i - 7, 0.6), (t_i, 0.0), (LOOP, 0.0)],
                           ("vis", "xyz"): [(0, 0), (t_i - 7, 1), (222 if k else 224, 0), (LOOP, 0)]}, interp="LINEAR")
    # pilha de moedas e notas na frente-direita + moedas girando soltas
    c.grupo("pilhas")
    for k, (x, z, n) in enumerate(((1.25, -0.25, 5), (1.0, -0.4, 3), (1.45, -0.35, 4))):
        for j in range(n):
            c.peca("pilhas", c.cilindro((x + 0.01 * ((j * 7) % 3), j * 0.045, z), 0.045, 0.14, "ouro", segs=10), 0.005)
    for j in range(4):
        c.peca("pilhas", c.caixa((3.0, 0.04 + j * 0.07, -0.2), (0.4, 0.07, 0.22), "verde_n", rot=(0, 6 * j - 8, 0)), 0.005)
        c.peca("pilhas", c.tinta([(2.8, 0.04 + j * 0.07 + 0.036, -0.2 + 0.12), (3.2, 0.04 + j * 0.07 + 0.036, -0.2 + 0.12)], 0.01, linha="branco", normal=(0, 1, 0), afasta=0.0), 0) if False else None
    for k, (x, y, z) in enumerate(((-1.5, 1.9, -1.0), (1.1, 2.3, -1.2), (3.2, 1.0, -0.6))):
        g = c.grupo(f"moeda_flut{k}", pivo=(x, y, z))
        moeda(c, g, x, y, z, 0.12)
        c.girar(g, "y", 2 if k != 1 else -1)
        gs = c.grupo(f"brilho{k}", pivo=(x + 0.14, y + 0.14, z + 0.05))
        estrela4(c, gs, x + 0.14, y + 0.14, z + 0.05, 0.07, "branco")
        c.oscilar(gs, "esc", "xyz", 0.9, ciclos=3, fase=k * 0.3)
        c.oscilar(g, "pos", "y", 0.06, ciclos=2, fase=k * 0.2) if False else None
    # plantas
    for x in (-3.9, 4.35):
        c.peca("sala", c.cilindro((x, 0, -1.0), 0.3, 0.2, "madeira", r_topo=0.25, segs=8), 0.008)
    for k, x in enumerate((-3.9, 4.35)):
        g = c.grupo(f"planta{k}", pivo=(x, 0.3, -1.0))
        for j in range(5):
            a = j * 2 * math.pi / 5
            c.peca(g, c.esfera((x + 0.18 * math.cos(a), 0.55 + 0.08 * (j % 2), -1.0 + 0.18 * math.sin(a)), 0.13, "verde_n", segs=6, aneis=4, escala=(1, 1.4, 0.5)), 0.004)
        c.oscilar_multi(g, [("rot", "z", 3, 1, k * 0.3), ("rot", "x", 2, 2, 0.1)])

    # ------------------------------------------------ âncoras
    c.ancora("parede", (-1.2, 2.2, ZP + 0.06), 0.5)
    c.ancora("teto", (0.0, 2.85, ZP + 0.3), 3.4)
    c.ancora("chao_e", (-2.3, 0.0, 0.55), 0.85)
    c.ancora("chao_d", (2.9, 0.0, 0.55), 0.85)
    c.ancora("mesa", (-1.0, 0.49, -0.35), 0.45)
    c.ancora("porta", (0.0, 2.35, ZP + 0.2), 0.45) if False else c.ancora("porta", (0.0, 1.55, ZP + 0.3), 0.45)


def main():
    a = args_padrao("lazer_slime_moedas")
    instalar_compactador(3)
    instalar_casco_leve()
    c = Cena("lazer_slime_moedas", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
