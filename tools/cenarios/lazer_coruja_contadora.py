#!/usr/bin/env python3
"""Lazer da Coruja Contadora (contadora): ESCRITÓRIO DE CONTABILIDADE ANTIGO.

Ábaco gigante na parede com contas que deslizam, relógio de pêndulo, cofre redondo que gira a roda e abre (evento),
mesa com livro-razão, calculadora soltando fita, carimbo que carimba (evento), pena no tinteiro, ventilador de mesa,
arquivo de aço com gaveta que abre soltando papéis (evento), cortinas de veludo, janela com a cidade (nuvens, pôr do
sol, lua, prédios com janelas que acendem), luminárias de banqueiro balançando, samambaia, pilha de moedas crescendo.

  /tmp/bvenv/bin/python tools/cenarios/lazer_coruja_contadora.py -o /tmp/cenarios/lazer_coruja_contadora.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
import _coruja_comum as L  # noqa: E402

PALETA = {
    "parede": tons("2F6150", 0.18, 0.34, 0.08),
    "lambri": tons("6E3B2A", 0.20, 0.38, 0.14),
    "madeira": tons("8C5A3A", 0.20, 0.36, 0.16),
    "madeira_c": tons("C28A52", 0.16, 0.30, 0.18),
    "piso_c": tons("EADFC4", 0.12, 0.26, 0.05),
    "piso_e": tons("3B3B48", 0.18, 0.32, 0.12),
    "tapete": tons("8E2F3A", 0.18, 0.34, 0.16),
    "ouro": tons("F2BE3A", 0.18, 0.34, 0.35),
    "papel": tons("F6ECD2", 0.12, 0.24, 0.0),
    "cortina": tons("B3323B", 0.20, 0.36, 0.18),
    "vidro_v": plano("43C98A"),
    "luz_am": plano("FFD66B"),
    "metal": tons("8A939E", 0.20, 0.38, 0.35),
    "grafite": tons("3E4452", 0.20, 0.35, 0.18),
    "tela": plano("A8F0C0"),
    "verm": tons("D9443A", 0.18, 0.34, 0.22),
    "azul": tons("3F6FB5", 0.18, 0.34, 0.22),
    "verde": tons("4E9A55", 0.18, 0.34, 0.22),
    "ceu_dia": plano("8CD3F5"),
    "ceu_tarde": plano("F59A5B"),
    "ceu_noite": plano("1E2A5A"),
    "sol": plano("FFE07A"),
    "lua": plano("FFF6CF"),
    "nuvem": plano("FFFFFF"),
    "predio": tons("56607A", 0.15, 0.30, 0.0),
    "predio2": tons("7B6A8C", 0.15, 0.30, 0.0),
    "planta": tons("4FA35A", 0.20, 0.38, 0.22),
    "vaso": tons("D9774A", 0.18, 0.34, 0.20),
    "cofre": tons("4F6B78", 0.20, 0.38, 0.35),
    "cofre_d": tons("2B3A44", 0.15, 0.30, 0.0),
}

ZW = -2.0


def construir(c: Cena):
    L.caixas_retas(c)
    # ------------------------------------------------ piso xadrez, tapete, parede com papel e lambri
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.06, -0.1), (11.6, 0.12, 5.0), "piso_c"), 0, plano=True)
    quads = []
    for i in range(-14, 14):
        for k in range(-4, 5):
            if (i + k) % 2 == 0:
                x, z = i * 0.42, k * 0.42 - 0.1
                quads.append([(x, 0.003, z + 0.42), (x + 0.42, 0.003, z + 0.42), (x + 0.42, 0.003, z), (x, 0.003, z)])
    c.peca("sala", c.poligonos(quads, "piso_e"), 0, plano=True)
    wx, wy, ww, wh = -2.35, 1.72, 1.25, 1.35  # janela (furo retangular)
    x0, x1 = -5.6, 5.6
    c.peca("sala", c.caixa(((x0 + wx - ww / 2) / 2, 2.2, ZW), (wx - ww / 2 - x0, 4.4, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa(((wx + ww / 2 + x1) / 2, 2.2, ZW), (x1 - wx - ww / 2, 4.4, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa((wx, (wy + wh / 2 + 4.4) / 2, ZW), (ww, 4.4 - wy - wh / 2, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa((wx, (wy - wh / 2) / 2, ZW), (ww, wy - wh / 2, 0.1), "parede"), 0, plano=True)
    for i in range(-14, 15):  # listras douradas do papel de parede
        x = i * 0.40
        if abs(x - wx) < ww / 2 + 0.1:
            continue
        c.peca("sala", c.tinta([(x, 0.95, ZW + 0.052), (x, 2.9, ZW + 0.052)], 0.012, linha="ouro"), 0)
    c.peca("sala", c.caixa((0, 0.42, ZW + 0.04), (11.2, 0.84, 0.08), "lambri"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.87, ZW + 0.06), (11.2, 0.06, 0.12), "madeira_c"), 0.006)
    c.peca("sala", c.caixa((0, 0.06, ZW + 0.08), (11.2, 0.12, 0.1), "madeira"), 0.006)
    for i in range(-12, 13):
        x = i * 0.46
        c.peca("sala", c.tinta([(x - 0.17, 0.2, ZW + 0.082), (x + 0.17, 0.2, ZW + 0.082), (x + 0.17, 0.72, ZW + 0.082),
                                (x - 0.17, 0.72, ZW + 0.082)], 0.010, fechado=True), 0)
    c.peca("sala", c.caixa((0, 2.9, ZW + 0.1), (11.2, 0.12, 0.2), "madeira_c"), 0.006)
    tap = c.cilindro((0, 0.0, 0.0), 0.02, 1.2, "tapete", segs=28)
    c.mover(tap, escala=(1.0, 1.0, 0.62))
    c.peca("sala", tap, 0.008)
    br = c.toro((0, 0.022, 0.0), 1.02, 0.02, "ouro", segs=28, segs_tubo=4)
    c.mover(br, escala=(1, 1, 0.62))
    c.peca("sala", br, 0)

    # ------------------------------------------------ janela com a cidade por período
    zc = ZW - 0.5
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((wx, wy, zc), (2.0, 2.0, 0.05), ceu), 0, luz=True)
        xs = [-0.55, -0.3, -0.05, 0.2, 0.45, 0.62]
        hs = [0.55, 0.85, 0.5, 0.95, 0.62, 0.45]
        for k, (dx, h) in enumerate(zip(xs, hs)):
            c.peca(g, c.caixa((wx + dx, wy - wh / 2 + h / 2 - 0.05, zc + 0.04), (0.22, h, 0.04),
                              "predio" if k % 2 == 0 else "predio2"), 0, luz=(per == "dia"))
    L.disco(c, "ceu_dia", wx + 0.3, wy + 0.42, zc + 0.03, 0.14, "sol", segs=16)
    L.nuvem_vaga(c, "nuvem_c0", "ceu_dia", wy + 0.28, zc + 0.03, 0.34, "nuvem", wx - 1.1, wx + 1.1, 0.0)
    L.nuvem_vaga(c, "nuvem_c1", "ceu_dia", wy + 0.05, zc + 0.03, 0.25, "nuvem", wx - 1.1, wx + 1.1, 0.55)
    g = c.grupo("sol_poente", pivo=(wx - 0.05, wy - 0.18, zc + 0.03), pai="ceu_tarde")
    L.disco(c, g, wx - 0.05, wy - 0.18, zc + 0.03, 0.24, "sol", segs=18)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    L.disco(c, "ceu_noite", wx - 0.28, wy + 0.4, zc + 0.03, 0.15, "lua", segs=18)
    L.disco(c, "ceu_noite", wx - 0.21, wy + 0.43, zc + 0.035, 0.13, "ceu_noite", segs=18)
    L.estrelas_ceu(c, "ceu_noite", [(wx + 0.3, wy + 0.5, 0.045), (wx + 0.55, wy + 0.2, 0.035), (wx - 0.5, wy + 0.1, 0.035),
                                    (wx + 0.05, wy + 0.3, 0.03), (wx - 0.1, wy + 0.55, 0.03)], zc + 0.03,
                   prefixo="estr_c", n_grupos=1, indiv=3)
    for k, per in enumerate(("noite", "tarde")):
        g = c.grupo(f"jan_pred_{per}", pai=f"ceu_{per}")
        for dx, h, dy in ((-0.3, 0.85, 0.15), (0.2, 0.95, 0.3), (-0.55, 0.55, 0.1), (0.45, 0.62, 0.2)):
            for r in range(int(h / 0.2)):
                for cx_ in (-0.05, 0.05):
                    c.peca(g, c.caixa((wx + dx + cx_, wy - wh / 2 + 0.12 + r * 0.2 + dy * 0, zc + 0.065), (0.05, 0.07, 0.01),
                                      "luz_am"), 0, luz=True)
        c.piscar(g, [(0, 90), (104, 170), (182, LOOP)])
    # moldura, travessas, peitoril
    for (cx_, cy_, w_, h_) in ((wx, wy + wh / 2 + 0.04, ww + 0.2, 0.08), (wx, wy - wh / 2 - 0.04, ww + 0.2, 0.08),
                               (wx - ww / 2 - 0.04, wy, 0.08, wh), (wx + ww / 2 + 0.04, wy, 0.08, wh),
                               (wx, wy, 0.05, wh), (wx, wy, ww, 0.05)):
        c.peca("sala", c.caixa((cx_, cy_, ZW + 0.06), (w_, h_, 0.09), "madeira_c"), 0.007)
    c.peca("sala", c.caixa((wx, wy - wh / 2 - 0.1, ZW + 0.18), (ww + 0.4, 0.06, 0.3), "madeira_c"), 0.007)
    for lado in (-1, 1):  # cortinas de veludo
        px_ = wx + lado * (ww / 2 + 0.22)
        g = c.grupo(f"cortina{0 if lado < 0 else 1}", pivo=(px_, wy + wh / 2 + 0.2, ZW + 0.2))

        def ond(s, t, px_=px_, lado=lado):
            return (px_ + (s - 0.5) * 0.38 + lado * 0.03 * t * t, wy + wh / 2 + 0.2 - t * (wh + 0.5),
                    ZW + 0.2 + 0.035 * math.sin(s * 5 * math.pi))
        c.peca(g, c.solidify(c.folha(ond, 8, 3, "cortina"), 0.02), 0.007)
        c.oscilar_multi(g, [("rot", "z", 2.0 * lado, 1, 0.0), ("rot", "x", 2.0, 2, lado * 0.2)])
    c.peca("sala", c.cilindro((wx - ww / 2 - 0.45, wy + wh / 2 + 0.22, ZW + 0.2), ww + 0.9, 0.02, "ouro", eixo="x", segs=6),
           0.005)

    # ------------------------------------------------ ábaco gigante na parede
    ax, ay, aw, ah = 0.0, 1.78, 2.2, 1.12
    ab = [c.caixa((ax, ay + ah / 2, ZW + 0.1), (aw, 0.09, 0.12), "madeira"), c.caixa((ax, ay - ah / 2, ZW + 0.1), (aw, 0.09, 0.12), "madeira"),
          c.caixa((ax - aw / 2, ay, ZW + 0.1), (0.09, ah, 0.12), "madeira"), c.caixa((ax + aw / 2, ay, ZW + 0.1), (0.09, ah, 0.12), "madeira")]
    c.peca("sala", c.juntar_obs(ab), 0.009, plano=True)
    cores_b = ["verm", "azul", "ouro", "verde", "verm"]
    for k in range(5):
        y = ay - 0.40 + k * 0.20
        c.peca("sala", c.cilindro((ax - aw / 2 + 0.05, y, ZW + 0.1), aw - 0.1, 0.012, "ouro", eixo="x", segs=4), 0)
        fixas = [c.cilindro((ax - aw / 2 + 0.07 + j * 0.075, y, ZW + 0.1), 0.07, 0.085, cores_b[k], eixo="x", segs=8,
                            r_topo=0.07) for j in range(3)]
        c.peca("sala", c.juntar_obs(fixas), 0.005)
        g = c.grupo(f"conta{k}", pivo=(ax + 0.5, y, ZW + 0.1))
        movem = [c.cilindro((ax + aw / 2 - 0.30 + j * 0.075, y, ZW + 0.1), 0.07, 0.085, cores_b[k], eixo="x", segs=8,
                            r_topo=0.07) for j in range(3)]
        c.peca(g, c.juntar_obs(movem), 0.005)
        t0 = 6 + k * 9
        tr = []
        for off in (0, 120):
            tr += [(off + t0 - 0 if off else t0, 0)]
        tr = [(0, 0), (t0, 0), (t0 + 22, -1.05), (t0 + 62, -1.05), (t0 + 84, 0), (120, 0),
              (120 + t0, 0), (120 + t0 + 22, -1.05), (120 + t0 + 62, -1.05), (120 + t0 + 84, 0), (LOOP, 0)]
        c.chaves(g, "pos", "x", tr)

    # ------------------------------------------------ relógio de pêndulo (direita do centro)
    kx = 1.42
    c.peca("sala", c.caixa((kx, 0.78, ZW + 0.28), (0.62, 1.56, 0.34), "madeira", chanfro=0.03), 0.010)
    c.peca("sala", c.caixa((kx, 1.68, ZW + 0.28), (0.74, 0.12, 0.40), "madeira_c", chanfro=0.03), 0.009)
    c.peca("sala", c.extrudar([(-0.36, 0), (0.36, 0), (0.0, 0.24)], 0.34, "madeira", origem=(kx, 1.74, ZW + 0.28)), 0.009)
    c.peca("sala", c.cilindro((kx, 1.42, ZW + 0.455), 0.02, 0.19, "papel", eixo="z", segs=20), 0.006)
    for h in range(12):
        a = math.radians(h * 30)
        c.peca("sala", c.tinta([(kx + 0.14 * math.sin(a), 1.42 + 0.14 * math.cos(a), ZW + 0.48),
                                (kx + 0.17 * math.sin(a), 1.42 + 0.17 * math.cos(a), ZW + 0.48)], 0.012), 0)
    for nome, comp, larg, voltas in (("rel_min", 0.15, 0.016, -3), ("rel_hora", 0.10, 0.024, -1)):
        g = c.grupo(nome, pivo=(kx, 1.42, ZW + 0.49))
        c.peca(g, c.caixa((kx, 1.42 + comp / 2, ZW + 0.49), (larg, comp, 0.008), "preto"), 0)
        c.girar(g, "z", voltas)
    c.peca("sala", c.caixa((kx, 0.72, ZW + 0.455), (0.40, 0.84, 0.02), "cofre_d"), 0.004)
    g = c.grupo("pendulo", pivo=(kx, 1.10, ZW + 0.47))
    c.peca(g, c.cilindro((kx, 0.45, ZW + 0.47), 0.65, 0.008, "ouro", segs=4), 0)
    c.peca(g, c.cilindro((kx, 0.42, ZW + 0.47), 0.03, 0.09, "ouro", eixo="z", segs=14), 0.005)
    c.oscilar(g, "rot", "z", 14, ciclos=5)
    g = c.grupo("peso_rel", pivo=(kx, 1.0, ZW + 0.47))
    c.peca(g, c.cilindro((kx + 0.16, 0.3, ZW + 0.47), 0.1, 0.03, "ouro", segs=8), 0.004)
    c.oscilar(g, "pos", "y", 0.02, ciclos=2)

    # ------------------------------------------------ cofre redondo (evento: gira a roda e abre)
    vx, vz = 2.78, -1.55
    c.peca("sala", c.caixa((vx, 0.62, vz), (1.1, 1.24, 0.7), "cofre", chanfro=0.05), 0.012, plano=True)
    for sx in (-0.45, 0.45):
        c.peca("sala", c.caixa((vx + sx, 0.04, vz + 0.1), (0.12, 0.08, 0.5), "cofre_d"), 0.005)
    zf = vz + 0.36
    c.peca("sala", c.cilindro((vx, 0.6, zf), 0.01, 0.40, "cofre_d", eixo="z", segs=20), 0.006)
    c.peca("sala", c.juntar_obs([c.caixa((vx - 0.1 + 0.0, 0.17, zf + 0.05), (0.3, 0.07, 0.1), "ouro"),
                                 c.caixa((vx + 0.1, 0.25, zf + 0.05), (0.3, 0.07, 0.1), "ouro"),
                                 c.caixa((vx - 0.05, 0.33, zf + 0.05), (0.3, 0.07, 0.1), "ouro")]), 0.004)
    g = c.grupo("cofre_porta", pivo=(vx - 0.40, 0.6, zf))
    c.peca(g, c.cilindro((vx, 0.6, zf + 0.0), 0.09, 0.38, "metal", eixo="z", segs=20), 0.010)
    c.peca(g, c.toro((vx, 0.6, zf + 0.09), 0.30, 0.02, "cofre_d", segs=20, segs_tubo=4, rot=(90, 0, 0)), 0.004)
    c.chaves(g, "rot", "y", [(0, 0), (150, 0), (172, -88), (212, -88), (232, 0), (LOOP, 0)])
    g = c.grupo("cofre_roda", pivo=(vx, 0.6, zf + 0.13), pai="cofre_porta")
    c.peca(g, c.cilindro((vx, 0.6, zf + 0.09), 0.05, 0.065, "ouro", eixo="z", segs=10), 0.005)
    for k in range(4):
        a = math.pi / 2 * k
        c.peca(g, c.cilindro((vx, 0.6, zf + 0.115), 0.025, 0.018, "ouro", eixo="z", segs=5), 0) if k == 0 else None
        c.peca(g, c.caixa((vx + 0.12 * math.cos(a), 0.6 + 0.12 * math.sin(a), zf + 0.12), (0.24 if k % 2 == 0 else 0.03, 0.03 if k % 2 == 0 else 0.24, 0.025), "ouro"), 0.004) if k < 2 else None
    for k in range(4):
        a = math.pi / 2 * k
        c.peca(g, c.esfera((vx + 0.25 * math.cos(a), 0.6 + 0.25 * math.sin(a), zf + 0.12), 0.035, "ouro", segs=6, aneis=4), 0.004)
    c.chaves(g, "rot", "z", [(0, 0), (130, 0), (150, -360), (LOOP, -360)], interp="BEZIER")
    g = c.grupo("cofre_mostrador", pivo=(vx, 0.82, zf + 0.1), pai="cofre_porta")
    c.peca(g, c.cilindro((vx, 0.82, zf + 0.09), 0.03, 0.07, "papel", eixo="z", segs=12), 0.004)
    c.peca(g, c.caixa((vx, 0.84, zf + 0.125), (0.012, 0.05, 0.006), "verm"), 0)
    c.oscilar(g, "rot", "z", 90, ciclos=1)
    for k, (dx, q0) in enumerate(((-0.28, 176), (0.0, 182), (0.3, 188))):  # brilhos que saem do cofre aberto
        g = c.grupo(f"cofre_brilho{k}", pivo=(vx + dx, 0.95, zf + 0.35))
        L.estrela4(c, g, vx + dx, 0.95, zf + 0.35, 0.09, "luz_am")
        c.chaves_multi(g, {("esc", "xyz"): [(0, 0.01), (q0, 0.01), (q0 + 8, 1.2), (q0 + 18, 0.5), (q0 + 28, 1.1), (q0 + 38, 0.01), (LOOP, 0.01)],
                           ("pos", "y"): [(0, 0), (q0, 0), (q0 + 38, 0.35), (LOOP, 0.35)],
                           ("rot", "z"): [(0, 0), (q0, 0), (q0 + 38, 120), (LOOP, 120)]}, interp="LINEAR")

    # ------------------------------------------------ arquivo de aço com gaveta (evento)
    fx, fz = -0.95, -1.62
    c.peca("sala", c.caixa((fx, 0.55, fz), (0.62, 1.1, 0.5), "metal", chanfro=0.03), 0.010)
    for k in range(3):
        y = 0.22 + k * 0.33
        if k < 2:
            c.peca("sala", c.caixa((fx, y, fz + 0.255), (0.54, 0.28, 0.02), "metal"), 0.006)
            c.peca("sala", c.caixa((fx, y + 0.07, fz + 0.28), (0.20, 0.04, 0.03), "ouro"), 0.004)
            c.peca("sala", c.caixa((fx, y - 0.04, fz + 0.265), (0.12, 0.07, 0.01), "papel"), 0)
    g = c.grupo("gaveta", pivo=(fx, 0.88, fz))
    c.peca(g, c.caixa((fx, 0.88, fz + 0.255), (0.54, 0.28, 0.02), "metal"), 0.006)
    c.peca(g, c.caixa((fx, 0.95, fz + 0.28), (0.20, 0.04, 0.03), "ouro"), 0.004)
    c.peca(g, c.caixa((fx, 0.80, fz + 0.12), (0.5, 0.04, 0.4), "metal"), 0.005)
    c.chaves(g, "pos", "z", [(0, 0), (98, 0), (116, 0.30), (170, 0.30), (190, 0), (LOOP, 0)])
    g = c.grupo("papeis_gaveta", pivo=(fx, 0.95, fz + 0.25))
    for k in range(3):
        c.peca(g, c.caixa((fx - 0.12 + 0.12 * k, 0.95, fz + 0.2 + 0.04 * k), (0.16, 0.003, 0.2), "papel", rot=(0, 10 * k - 10, 6 * k - 6)), 0.003)
    c.chaves_multi(g, {("pos", "y"): [(0, -0.1), (120, -0.1), (140, 0.25), (160, 0.28), (180, 0.0), (LOOP, 0.0)],
                       ("pos", "z"): [(0, 0), (120, 0), (170, 0.2), (190, 0.3), (LOOP, 0.3)],
                       ("rot", "x"): [(0, 0), (120, 0), (190, 40), (LOOP, 40)],
                       ("vis", "xyz"): [(0, 0), (120, 1), (192, 1), (194, 0), (LOOP, 0)]}, interp="LINEAR")
    # vaso com samambaia em cima
    c.peca("sala", c.cilindro((fx + 0.12, 1.1, fz), 0.16, 0.08, "vaso", r_topo=0.1, segs=8), 0.006)
    g = c.grupo("samambaia", pivo=(fx + 0.12, 1.26, fz))
    for k in range(5):
        a = -1.0 + k * 0.5
        cam = [(fx + 0.12, 1.26, fz), (fx + 0.12 + 0.18 * math.sin(a), 1.5, fz + 0.04), (fx + 0.12 + 0.4 * math.sin(a), 1.58 - 0.08 * abs(a), fz + 0.08)]
        c.peca(g, c.tubo(cam, [0.015, 0.012, 0.004], segs=4, linhas="planta"), 0.004)
        c.peca(g, c.esfera(cam[-1], 0.07, "planta", segs=6, aneis=4, escala=(1.6, 0.4, 0.8)), 0.004)
    c.oscilar_multi(g, [("rot", "z", 3, 1, 0.0), ("rot", "x", 2, 2, 0.2)])

    # ------------------------------------------------ mesa de trabalho (esquerda) com tudo em cima
    dx_, dz_, dh = -2.55, -1.1, 0.60
    c.peca("sala", c.caixa((dx_, dh - 0.04, dz_), (1.7, 0.08, 0.8), "madeira", chanfro=0.03), 0.012, plano=True)
    for sx in (-0.75, 0.75):
        c.peca("sala", c.caixa((dx_ + sx, (dh - 0.08) / 2, dz_), (0.14, dh - 0.08, 0.72), "madeira"), 0.008)
    c.peca("sala", c.caixa((dx_ + 0.52, (dh - 0.08) / 2, dz_), (0.5, dh - 0.08, 0.7), "madeira_c", chanfro=0.03), 0.008)
    for k in range(3):
        c.peca("sala", c.caixa((dx_ + 0.52, 0.11 + k * 0.17, dz_ + 0.355), (0.12, 0.03, 0.02), "ouro"), 0.004)
    # livro-razão aberto
    lx, lz = dx_ - 0.15, dz_ + 0.12
    c.peca("sala", c.caixa((lx, dh + 0.015, lz), (0.62, 0.03, 0.40), "verde"), 0.006)
    c.peca("sala", c.caixa((lx - 0.15, dh + 0.04, lz), (0.28, 0.02, 0.36), "papel"), 0.004)
    c.peca("sala", c.caixa((lx + 0.15, dh + 0.04, lz), (0.28, 0.02, 0.36), "papel"), 0.004)
    for r in range(6):
        for s_ in (-1, 1):
            c.peca("sala", c.tinta([(lx + s_ * 0.03, dh + 0.052, lz - 0.14 + r * 0.055), (lx + s_ * 0.27, dh + 0.052, lz - 0.14 + r * 0.055)], 0.008, normal=(0, 1, 0), linha="azul"), 0)
    # calculadora com fita
    cx_, cz_ = dx_ + 0.52, dz_ + 0.02
    c.peca("sala", c.caixa((cx_ - 0.05, dh + 0.04, cz_), (0.26, 0.08, 0.34), "grafite", chanfro=0.0), 0.007)
    c.peca("sala", c.caixa((cx_ - 0.05, dh + 0.083, cz_ - 0.11), (0.2, 0.006, 0.07), "tela"), 0, luz=True)
    for r in range(3):
        for k in range(3):
            c.peca("sala", c.caixa((cx_ - 0.1 + k * 0.05, dh + 0.085, cz_ - 0.01 + r * 0.06), (0.035, 0.008, 0.04), "papel"), 0)
    g = c.grupo("fita_calc", pivo=(cx_ - 0.05, dh + 0.09, cz_ + 0.15))
    c.peca(g, c.caixa((cx_ - 0.05, dh + 0.19, cz_ + 0.17), (0.06, 0.2, 0.004), "papel"), 0.003)
    for j in range(4):
        c.peca(g, c.tinta([(cx_ - 0.07, dh + 0.12 + j * 0.045, cz_ + 0.172), (cx_ - 0.03, dh + 0.12 + j * 0.045, cz_ + 0.172)], 0.008, linha="grafite"), 0)
    tr = []
    for p in range(4):
        tr += [(p * 60, 0), (p * 60 + 52, 0.07), (p * 60 + 53, 0)]
    c.chaves(g, "pos", "y", tr + [(LOOP, 0)], interp="LINEAR")
    # tinteiro e pena
    ix, iz = dx_ - 0.62, dz_ - 0.1
    c.peca("sala", c.cilindro((ix, dh, iz), 0.07, 0.05, "preto", r_topo=0.04, segs=8), 0.005)
    g = c.grupo("pena", pivo=(ix, dh + 0.08, iz))
    c.peca(g, c.tubo([(ix, dh + 0.06, iz), (ix + 0.03, dh + 0.2, iz), (ix + 0.07, dh + 0.34, iz)], [0.006, 0.006, 0.004], segs=4, linhas="papel"), 0.003)
    c.peca(g, c.extrudar([(0, 0), (0.06, 0.1), (0.03, 0.24), (-0.03, 0.1)], 0.004, "papel", origem=(ix + 0.045, dh + 0.17, iz), rot=(0, 0, -12)), 0.004)
    c.oscilar_multi(g, [("rot", "z", 7, 3, 0.0), ("rot", "x", 5, 2, 0.2)])
    # carimbo + marca (evento) e almofada
    sx_, sz_ = dx_ + 0.2, dz_ - 0.22
    c.peca("sala", c.caixa((sx_ + 0.35, dh + 0.012, sz_), (0.16, 0.025, 0.12), "azul"), 0.004)
    c.peca("sala", c.caixa((sx_ - 0.05, dh + 0.004, sz_), (0.24, 0.008, 0.18), "papel"), 0.003)
    g = c.grupo("marca_carimbo", pivo=(sx_ - 0.05, dh + 0.01, sz_))
    c.peca(g, c.caixa((sx_ - 0.05, dh + 0.011, sz_), (0.13, 0.002, 0.07), "verm"), 0)
    c.chaves(g, "vis", "xyz", [(0, 0), (66, 1), (212, 0), (LOOP, 0)], interp="CONSTANT")
    g = c.grupo("carimbo", pivo=(sx_ - 0.05, dh + 0.01, sz_))
    c.peca(g, c.cilindro((sx_ - 0.05, dh + 0.03, sz_), 0.03, 0.06, "madeira_c", segs=8), 0.005)
    c.peca(g, c.cilindro((sx_ - 0.05, dh + 0.06, sz_), 0.1, 0.025, "madeira", segs=8), 0.005)
    c.peca(g, c.esfera((sx_ - 0.05, dh + 0.17, sz_), 0.04, "madeira_c", segs=8, aneis=5), 0.005)
    c.chaves_multi(g, {("pos", "y"): [(0, 0.22), (40, 0.22), (60, 0.0), (68, 0.0), (86, 0.22), (LOOP, 0.22)],
                       ("pos", "x"): [(0, 0.1), (40, 0.0), (86, 0.0), (110, 0.1), (LOOP, 0.1)]})
    # abajur de banqueiro
    lx_ = dx_ - 0.68
    c.peca("sala", c.cilindro((lx_, dh, dz_ + 0.2), 0.03, 0.08, "ouro", segs=8), 0.005)
    c.peca("sala", c.tubo([(lx_, dh + 0.03, dz_ + 0.2), (lx_, dh + 0.22, dz_ + 0.2), (lx_ + 0.05, dh + 0.3, dz_ + 0.2)], 0.012, segs=5, linhas="ouro"), 0.004)
    c.peca("sala", c.caixa((lx_ + 0.03, dh + 0.33, dz_ + 0.2), (0.22, 0.1, 0.2), "vidro_v"), 0.006, luz=True)
    # ventilador de mesa
    fvx, fvz = dx_ - 0.35, dz_ - 0.25
    c.peca("sala", c.cilindro((fvx, dh, fvz), 0.03, 0.08, "grafite", segs=8), 0.005)
    c.peca("sala", c.cilindro((fvx, dh + 0.03, fvz), 0.2, 0.014, "grafite", segs=5), 0.004)
    c.peca("sala", c.cilindro((fvx, dh + 0.22, fvz - 0.02), 0.07, 0.04, "grafite", eixo="z", segs=8), 0.004)
    g = c.grupo("helice", pivo=(fvx, dh + 0.25, fvz + 0.05))
    for k in range(3):
        a = 2 * math.pi * k / 3
        c.peca(g, c.extrudar([(0, 0), (0.035, 0.12), (-0.035, 0.12)], 0.01, "metal", origem=(fvx, dh + 0.25, fvz + 0.05), rot=(0, 0, -math.degrees(a))), 0.003)
    c.peca(g, c.cilindro((fvx, dh + 0.25, fvz + 0.04), 0.03, 0.03, "ouro", eixo="z", segs=8), 0.003)
    c.girar(g, "z", 8)
    # pilha de moedas que cresce
    mx_, mz_ = dx_ + 0.1, dz_ + 0.3
    c.peca("sala", c.cilindro((mx_, dh, mz_), 0.05, 0.05, "ouro", segs=10), 0.004)
    g = c.grupo("moedas_pilha", pivo=(mx_, dh + 0.05, mz_))
    c.peca(g, c.cilindro((mx_, dh + 0.05, mz_), 0.07, 0.05, "ouro", segs=10), 0.004)
    c.peca(g, c.cilindro((mx_ + 0.001, dh + 0.12, mz_), 0.04, 0.05, "ouro", segs=10), 0.004)
    c.chaves(g, "esc", "y", [(0, 0.15), (40, 0.15), (60, 1.0), (140, 1.0), (160, 0.55), (200, 0.55), (220, 1.0), (LOOP, 0.15)])

    # ------------------------------------------------ luminárias pendentes de banqueiro (balançam)
    for k, px_ in enumerate((-1.75, 2.1)):
        g = c.grupo(f"pendente{k}", pivo=(px_, 2.9, -1.4))
        c.peca(g, c.cilindro((px_, 2.35, -1.4), 0.55, 0.008, "ouro", segs=4), 0)
        c.peca(g, c.cilindro((px_, 2.22, -1.4), 0.14, 0.2, "vidro_v", r_topo=0.05, segs=12), 0.008, luz=True)
        c.peca(g, c.cilindro((px_, 2.36, -1.4), 0.03, 0.07, "ouro", segs=8), 0.004)
        c.peca(g, c.cilindro((px_, 2.20, -1.4), 0.02, 0.2, "ouro", segs=12), 0.004)
        c.oscilar_multi(g, [("rot", "z", 3.0, 2, k * 0.3), ("rot", "x", 1.5, 1, k * 0.2)])

    # ------------------------------------------------ calendário de parede e quadro, samambaia grande, âncoras
    cal_x, cal_y = 2.78, 2.0
    c.peca("sala", c.caixa((cal_x, cal_y, ZW + 0.06), (0.4, 0.52, 0.03), "papel"), 0.007)
    c.peca("sala", c.caixa((cal_x, cal_y + 0.17, ZW + 0.08), (0.4, 0.12, 0.02), "verm"), 0.004)
    for r in range(3):
        for k in range(4):
            c.peca("sala", c.caixa((cal_x - 0.12 + k * 0.08, cal_y - 0.01 - r * 0.07, ZW + 0.08), (0.05, 0.04, 0.006), "grafite"), 0)
    g = c.grupo("pagina_cal", pivo=(cal_x, cal_y + 0.25, ZW + 0.09))
    c.peca(g, c.caixa((cal_x, cal_y - 0.03, ZW + 0.095), (0.38, 0.46, 0.004), "papel"), 0.003)
    c.peca(g, c.cilindro((cal_x, cal_y - 0.05, ZW + 0.1), 0.004, 0.07, "verm", eixo="z", segs=8), 0)
    c.chaves_multi(g, {("rot", "x"): [(0, 0), (190, 0), (206, -160), (214, -160), (LOOP, 0)],
                       ("vis", "xyz"): [(0, 1), (214, 0), (224, 1), (LOOP, 1)]}, interp="LINEAR")
    # estatueta/troféu e sacos de dinheiro
    for k, (sx2, sz2) in enumerate(((1.95, -0.75), (2.35, -0.62))):
        c.peca("sala", c.esfera((sx2, 0.2, sz2), 0.2, "madeira_c", segs=8, aneis=6, escala=(1, 1.1, 1)), 0.008)
        c.peca("sala", c.cilindro((sx2, 0.38, sz2), 0.07, 0.07, "madeira_c", r_topo=0.035, segs=7), 0.005)
        c.peca("sala", c.toro((sx2, 0.4, sz2), 0.05, 0.012, "verm", segs=8, segs_tubo=4), 0.003)
        c.peca("sala", c.cilindro((sx2, 0.2, sz2 + 0.19), 0.02, 0.07, "ouro", eixo="z", segs=10), 0.004)

    # ------------------------------------------------ extras: quadro de gráfico, cabideiro, lixeira, ticker, notas caindo
    qx, qy = 1.42, 2.28
    c.peca("sala", c.caixa((qx, qy, ZW + 0.05), (0.78, 0.5, 0.04), "madeira_c", chanfro=0.0), 0.008)
    c.peca("sala", c.caixa((qx, qy, ZW + 0.075), (0.68, 0.4, 0.01), "papel"), 0)
    pts = [(qx - 0.28, qy - 0.13), (qx - 0.12, qy - 0.04), (qx, qy - 0.08), (qx + 0.14, qy + 0.05), (qx + 0.28, qy + 0.14)]
    c.peca("sala", c.tinta([(x, y, ZW + 0.082) for x, y in pts], 0.026, linha="verde"), 0)
    g = c.grupo("seta_graf", pivo=(qx + 0.29, qy + 0.15, ZW + 0.09))
    c.peca(g, c.extrudar([(0, 0.06), (-0.05, -0.03), (0.05, -0.03)], 0.01, "verde", origem=(qx + 0.29, qy + 0.15, ZW + 0.09), rot=(0, 0, -35)), 0.004)
    c.oscilar(g, "esc", "xyz", 0.25, ciclos=4)
    for k, h in enumerate((0.07, 0.11, 0.16)):
        c.peca("sala", c.caixa((qx - 0.27 + k * 0.07, qy - 0.17 + h / 2, ZW + 0.082), (0.04, h, 0.004), ["azul", "ouro", "verm"][k]), 0)
    # cabideiro com chapéu-coco e guarda-chuva
    hx, hz = -4.0, -1.45
    c.peca("sala", c.cilindro((hx, 0, hz), 0.05, 0.16, "madeira", segs=8), 0.006)
    c.peca("sala", c.cilindro((hx, 0.05, hz), 1.6, 0.025, "madeira", segs=6), 0.006)
    for k in range(4):
        a = math.pi / 2 * k + 0.4
        c.peca("sala", c.tubo([(hx, 1.5, hz), (hx + 0.12 * math.cos(a), 1.55, hz + 0.12 * math.sin(a)), (hx + 0.2 * math.cos(a), 1.65, hz + 0.2 * math.sin(a))],
                              0.012, segs=4, linhas="ouro"), 0.003)
    g = c.grupo("chapeu_coco", pivo=(hx + 0.2 * math.cos(0.4), 1.62, hz + 0.2 * math.sin(0.4)))
    hcx, hcz = hx + 0.2 * math.cos(0.4), hz + 0.2 * math.sin(0.4)
    c.peca(g, c.esfera((hcx, 1.5, hcz), 0.12, "grafite", segs=8, aneis=5, escala=(1, 0.8, 1)), 0.007)
    c.peca(g, c.cilindro((hcx, 1.4, hcz), 0.015, 0.2, "grafite", segs=12), 0.005)
    c.peca(g, c.cilindro((hcx, 1.41, hcz), 0.05, 0.125, "verm", segs=10), 0)
    c.oscilar(g, "rot", "z", 3, ciclos=2)
    c.peca("sala", c.cilindro((hx - 0.22, 0.02, hz + 0.1), 0.9, 0.012, "grafite", segs=4), 0.004)
    c.peca("sala", c.cilindro((hx - 0.22, 0.9, hz + 0.1), 0.35, 0.2, "azul", r_topo=0.01, segs=8), 0.006)
    # lixeira + bolinha de papel que é arremessada (evento)
    bx, bz = -1.55, -0.55
    c.peca("sala", c.cilindro((bx, 0, bz), 0.3, 0.12, "metal", r_topo=0.15, segs=10, tampa=False), 0.006)
    c.peca("sala", c.cilindro((bx, 0.01, bz), 0.01, 0.12, "cofre_d", segs=10), 0)
    for (dx2, dz2) in ((0.04, 0.0), (-0.05, 0.04)):
        c.peca("sala", c.esfera((bx + dx2, 0.3, bz + dz2), 0.05, "papel", segs=6, aneis=4), 0.003)
    g = c.grupo("bolinha", pivo=(dx_ + 0.5, dh + 0.1, dz_ + 0.3))
    c.peca(g, c.esfera((dx_ + 0.5, dh + 0.1, dz_ + 0.3), 0.045, "papel", segs=6, aneis=4), 0.003)
    tx_, ty_, tz_ = bx - (dx_ + 0.5), 0.34 - (dh + 0.1), bz - (dz_ + 0.3)
    xs, ys, zs = [], [], []
    for q in range(0, LOOP + 1, 6):
        u = min(1.0, max(0.0, (q - 170) / 28.0))
        xs.append((q, tx_ * u)); zs.append((q, tz_ * u)); ys.append((q, ty_ * u + 0.55 * 4 * u * (1 - u)))
    c.chaves_multi(g, {("pos", "x"): xs, ("pos", "y"): ys, ("pos", "z"): zs,
                       ("rot", "z"): [(0, 0), (170, 0), (198, 540), (LOOP, 540)],
                       ("vis", "xyz"): [(0, 0), (168, 0), (169, 1), (199, 0), (LOOP, 0)]}, interp="LINEAR")
    # ticker (fita de cotações) numa mesinha, com a fita balançando
    tkx, tkz = 1.08, -0.95
    c.peca("sala", c.cilindro((tkx, 0, tkz), 0.5, 0.025, "ouro", segs=6), 0.005)
    c.peca("sala", c.cilindro((tkx, 0, tkz), 0.03, 0.14, "ouro", segs=8), 0.005)
    c.peca("sala", c.cilindro((tkx, 0.5, tkz), 0.06, 0.12, "grafite", segs=10), 0.006)
    c.peca("sala", c.esfera((tkx, 0.56, tkz), 0.115, "tela", segs=10, aneis=6, escala=(1, 0.9, 1)), 0.007, luz=True)
    g = c.grupo("fita_ticker", pivo=(tkx + 0.1, 0.52, tkz))
    c.peca(g, c.tubo([(tkx + 0.1, 0.52, tkz + 0.02), (tkx + 0.22, 0.42, tkz + 0.06), (tkx + 0.26, 0.28, tkz + 0.12), (tkx + 0.3, 0.14, tkz + 0.14), (tkx + 0.38, 0.05, tkz + 0.2)],
                     [0.02, 0.02, 0.02, 0.02, 0.02], [0.004] * 5, segs=4, linhas="papel"), 0.002)
    c.oscilar_multi(g, [("rot", "z", 7, 2, 0.0), ("rot", "x", 4, 3, 0.3)])
    # notas de dinheiro caindo devagar
    L.queda(c, "notas1", "sala", 0.3, 3.4, -1.2, 3.0, 3.2, 1.6, 2, "folha", "verde", seed=21, tam=0.05, sway=0.25, ciclos_sway=2, luz=False, contorno=0.003)
    # palmeira em vaso (esquerda, na frente), torre de livros-razão, moeda girando, pombo no peitoril
    px0, pz0 = -3.55, -0.3
    c.peca("sala", c.cilindro((px0, 0, pz0), 0.34, 0.2, "vaso", r_topo=0.26, segs=10), 0.010)
    g = c.grupo("palmeira", pivo=(px0, 0.34, pz0))
    for k in range(6):
        a = 2 * math.pi * k / 6
        cam = [(px0, 0.34, pz0), (px0 + 0.16 * math.cos(a), 0.9, pz0 + 0.16 * math.sin(a)), (px0 + 0.46 * math.cos(a), 1.1 - 0.12 * (k % 2), pz0 + 0.46 * math.sin(a))]
        c.peca(g, c.tubo(cam, [0.018, 0.012, 0.006], segs=4, linhas="planta"), 0.004)
        tip = cam[-1]
        c.peca(g, c.esfera(tip, 0.14, "planta", segs=6, aneis=4, escala=(1.4, 0.25, 0.7)), 0.005)
    c.oscilar_multi(g, [("rot", "z", 2.5, 1, 0.0), ("rot", "x", 2.0, 2, 0.3)])
    cores_l = ["verde", "azul", "verm", "ouro", "azul", "verde"]
    for k in range(6):
        c.peca("sala", c.caixa((-2.75 + 0.01 * (k % 2), 0.05 + k * 0.1, 0.25), (0.42 - 0.01 * k, 0.09, 0.3), cores_l[k], rot=(0, 8 * k - 14, 0)), 0.005, plano=True)
    c.peca("sala", c.cilindro((dx_ - 0.05, dh, dz_ + 0.32), 0.1, 0.03, "madeira", segs=6), 0.004)
    g = c.grupo("moeda_giro", pivo=(dx_ - 0.05, dh + 0.17, dz_ + 0.32))
    c.peca(g, c.cilindro((dx_ - 0.05, dh + 0.17, dz_ + 0.30), 0.03, 0.07, "ouro", eixo="z", segs=12), 0.005)
    c.peca(g, c.cilindro((dx_ - 0.05, dh + 0.17, dz_ + 0.335), 0.01, 0.04, "luz_am", eixo="z", segs=8), 0)
    c.girar(g, "y", 2)
    pxp, pyp, pzp = wx + 0.32, wy - wh / 2 - 0.07, ZW + 0.2
    g = c.grupo("pombo", pivo=(pxp, pyp, pzp))
    c.peca(g, c.esfera((pxp, pyp + 0.08, pzp), 0.085, "metal", segs=8, aneis=5, escala=(1.3, 1, 1)), 0.006)
    c.peca(g, c.esfera((pxp + 0.09, pyp + 0.16, pzp), 0.048, "metal", segs=7, aneis=5), 0.005)
    c.peca(g, c.extrudar([(0, 0), (0.035, 0.008), (0, 0.02)], 0.012, "ouro", origem=(pxp + 0.14, pyp + 0.16, pzp)), 0.003)
    c.peca(g, c.extrudar([(0, 0), (-0.1, 0.0), (-0.16, 0.05), (-0.04, 0.09)], 0.01, "grafite", origem=(pxp - 0.04, pyp + 0.1, pzp + 0.06)), 0.003)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (24, 0.02), (30, 0), (96, 0), (102, 0.03), (108, 0), (LOOP, 0)],
                       ("rot", "z"): [(0, 0), (24, -4), (30, 0), (96, 0), (102, -5), (108, 0), (LOOP, 0)]}, interp="LINEAR")
    c.ancora("parede", (0.0, 2.80, ZW + 0.14), 0.45)
    c.ancora("teto", (0.0, 2.80, -1.7), 3.6)
    c.ancora("chao_e", (-1.65, 0.0, 0.1), 0.85)
    c.ancora("chao_d", (1.9, 0.0, 0.1), 0.85)
    c.ancora("mesa", (dx_ + 0.2, dh, dz_ + 0.2), 0.45)
    c.ancora("porta", (vx, 1.35, vz + 0.38), 0.45)


def main():
    a = args_padrao("lazer_coruja_contadora")
    c = Cena("lazer_coruja_contadora", PALETA)
    construir(c)
    L.exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
