#!/usr/bin/env python3
"""Lazer do PATO DETETIVE: sala de investigação noir.

Quadro de cortiça com fotos e barbante vermelho, lupa gigante balançando, mesa com abajur de banqueiro, máquina de
escrever (carro andando e papel subindo), caneca e cachimbo soltando fumaça, ventilador de teto girando, janela com
persiana e chuva escorrendo, cidade que muda por período (neon "?" e janelas acendendo à noite), cabideiro com chapéu
e sobretudo balançando, relógio de parede, poeira nas faixas de luz, porta de vidro fosco com silhueta que passa
(evento), gato preto que atravessa o parapeito da janela (evento) e raio que clareia a janela e faz o abajur piscar.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pato_detetive.py -o /tmp/cenarios/lazer_pato_detetive.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, args_padrao, plano, tons  # noqa: E402
from _pato_comum import (CenaLeve, cair, chuva, exportar, nuvem_deriva, parede_furo, pulso, subir)  # noqa: E402

PALETA = {
    "parede": tons("456466", 0.16, 0.32, 0.08),
    "listra": tons("507172", 0.16, 0.32, 0.0),
    "lambri": tons("5E3C27", 0.20, 0.36, 0.14),
    "piso": tons("7E5537", 0.18, 0.34, 0.12),
    "tapete": tons("8E3030", 0.20, 0.36, 0.18),
    "latao": tons("D0A040", 0.18, 0.34, 0.40),
    "papel": tons("F1E6C8", 0.12, 0.26, 0.0),
    "cortica": tons("C99A63", 0.16, 0.30, 0.15),
    "vermelho": tons("C93C3C", 0.18, 0.34, 0.22),
    "grafite": tons("3A3F4A", 0.20, 0.36, 0.20),
    "metal": tons("9AA4B0", 0.20, 0.36, 0.35),
    "verde": tons("2F7A52", 0.18, 0.34, 0.25),
    "luz": plano("FFD66B"),
    "luz_fria": plano("C9DCEB"),
    "luz_quente": plano("FFB066"),
    "ceu_dia": plano("A3B6C6"),
    "ceu_tarde": plano("E8985C"),
    "ceu_noite": plano("141A38"),
    "predio_a": tons("3F4961", 0.18, 0.34, 0.0),
    "predio_b": tons("5A6580", 0.18, 0.34, 0.0),
    "neon": plano("FF4F8B"),
    "branco": tons("F7F4EC", 0.10, 0.22, 0.0),
    "gato": tons("4A4458", 0.2, 0.4, 0.35),
    "olho": plano("C8FF4A"),
    "chuva": plano("BFD8F0"),
    "casaco": tons("C9A66B", 0.2, 0.36, 0.2),
    "chapeu": tons("6E4A2E", 0.2, 0.36, 0.2),
    "nuvem": plano("8E9FB0"),
    "azul": tons("3F7CC4", 0.18, 0.34, 0.22),
    "luz_noite": plano("55689A"),
    "couro": tons("7B3F2A", 0.2, 0.36, 0.25),
}

ZP = -1.60


def construir(c):
    # ------------------------------------------------ sala
    jx, jy, jw, jh = -2.55, 1.5, 1.5, 1.3
    g = "sala"
    c.grupo(g)
    c.peca(g, c.caixa((0, -0.05, 0.2), (8.0, 0.1, 3.8), "piso"), 0, plano=True)
    for i in range(-14, 15):
        c.peca(g, c.tinta([(i * 0.27, 0, ZP), (i * 0.27, 0, 2.1)], 0.01, normal=(0, 1, 0)), 0)
    parede_furo(c, g, -4.0, 4.0, 0.0, 3.9, ZP - 0.05, (jx, jy, jw, jh), "parede")
    c.peca(g, c.caixa((0, 0.38, ZP + 0.015), (8.0, 0.76, 0.05), "lambri"), 0, plano=True)
    c.peca(g, c.caixa((0, 0.78, ZP + 0.04), (8.0, 0.05, 0.08), "latao"), 0.006)
    c.peca(g, c.caixa((0, 0.08, ZP + 0.04), (8.0, 0.16, 0.08), "lambri"), 0.006)
    for i in range(-7, 8):
        x = i * 0.5
        if abs(x - jx) > 1.0:
            c.peca(g, c.tinta([(x, 0.82, ZP + 0.003), (x, 3.0, ZP + 0.003)], 0.05, linha="listra"), 0)
    for i in range(-7, 8):
        x = i * 0.5
        c.peca(g, c.tinta([(x, 0.10, ZP + 0.062), (x, 0.74, ZP + 0.062)], 0.010), 0)
    tap = c.cilindro((0.0, 0.0, 0.1), 0.02, 1.35, "tapete", segs=24)
    c.mover(tap, escala=(1.2, 1.0, 0.55), pivo=(0, 0, 0.1))
    c.peca(g, tap, 0.007)
    borda = c.toro((0, 0.022, 0.1), 1.1, 0.02, "latao", segs=24, segs_tubo=4)
    c.mover(borda, escala=(1.2, 1, 0.55), pivo=(0, 0, 0.1))
    c.peca(g, borda, 0)

    # ------------------------------------------------ janela: céu por período, cidade, chuva (atrás da parede)
    zc = ZP - 0.12
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        gg = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(gg, c.caixa((jx, jy, zc - 0.05), (jw + 0.4, jh + 0.4, 0.04), ceu), 0, luz=True)
        for k, (dx, h, w) in enumerate([(-0.62, 0.7, 0.3), (-0.3, 0.95, 0.28), (0.0, 0.6, 0.3), (0.3, 1.0, 0.3),
                                        (0.6, 0.75, 0.28)]):
            c.peca(gg, c.caixa((jx + dx, jy - jh / 2 + h / 2, zc - 0.02), (w, h, 0.03), "predio_a" if k % 2 else "predio_b"),
                   0, luz=True)
    for k, (y, esc, fase) in enumerate([(jy + 0.35, 0.5, 0.1), (jy + 0.1, 0.4, 0.6)]):
        nuvem_deriva(c, f"nuvem_d{k}", 0, y, zc - 0.03, esc, "nuvem", fase, largura=3.0, periodo="dia", vel=1)
    # janelas dos prédios acendem à noite + neon "?" piscando
    for k, (dx, h, w) in enumerate([(-0.62, 0.7, 0.3), (0.3, 1.0, 0.3)]):
        gg = c.grupo(f"jan_pred{k}", periodo="noite")
        obs = []
        for j in range(int(h / 0.17)):
            for ddx in (-0.07, 0.07):
                if (j + k + int(ddx > 0)) % 2 == 0:
                    obs.append(c.caixa((jx + dx + ddx, jy - jh / 2 + 0.12 + j * 0.17, zc + 0.0), (0.06, 0.07, 0.01), "luz"))
        c.peca(gg, c.juntar_obs(obs), 0, luz=True)
        a = 30 + k * 70
        c.piscar(gg, [(0, a), (a + 55, LOOP)])
    gg = c.grupo("neon_interro", periodo="noite")
    pts = []
    for t in range(0, 9):
        a = math.radians(200 - t * 40)
        pts.append((jx + 0.42 + 0.17 * math.cos(a), jy + 0.28 + 0.17 * math.sin(a), zc + 0.01))
    c.peca(gg, c.tinta(pts + [(jx + 0.42, jy + 0.0, zc + 0.01)], 0.045, linha="neon", afasta=0.0), 0, luz=True)
    c.peca(gg, c.cilindro((jx + 0.42, jy - 0.14, zc + 0.01), 0.01, 0.04, "neon", eixo="z", segs=8), 0, luz=True)
    c.piscar(gg, [(0, 90), (96, 110), (116, LOOP)])
    chuva(c, "chuva", jx - jw / 2, jx + jw / 2, jy + jh / 2 + 0.2, jy - jh / 2 - 0.2, zc + 0.04, 40, "chuva", inclina=0.12,
          comp=0.14, larg=0.006, passo_q=16)
    # raio (evento): clarão branco na janela
    gg = c.grupo("raio_janela", pivo=(jx, jy, zc + 0.08))
    c.peca(gg, c.caixa((jx, jy, zc + 0.08), (jw, jh, 0.01), "luz_fria"), 0, luz=True)
    c.piscar(gg, [(150, 153), (156, 160), (164, 166)])
    # gato no parapeito (evento): passa devagar
    gg = c.grupo("gato", pivo=(jx - 1.0, jy - jh / 2 + 0.02, zc + 0.12))
    gx, gy, gz = jx - 1.0, jy - jh / 2 + 0.02, zc + 0.12
    corpo = [c.esfera((gx, gy + 0.11, gz), 0.1, "gato", segs=8, aneis=5, escala=(1.7, 0.9, 0.8)),
             c.esfera((gx + 0.19, gy + 0.19, gz), 0.075, "gato", segs=7, aneis=5),
             c.extrudar([(0, 0), (0.03, 0.06), (0.06, 0)], 0.02, "gato", origem=(gx + 0.19 - 0.04, gy + 0.25, gz)),
             c.extrudar([(0, 0), (0.03, 0.06), (0.06, 0)], 0.02, "gato", origem=(gx + 0.19 + 0.0, gy + 0.25, gz)),
             c.tubo([(gx - 0.17, gy + 0.12, gz), (gx - 0.28, gy + 0.2, gz), (gx - 0.3, gy + 0.36, gz)], [0.022, 0.02, 0.012],
                    segs=5, linhas="gato")]
    for dx in (-0.1, 0.1):
        corpo.append(c.cilindro((gx + dx, gy, gz), 0.1, 0.022, "gato", segs=5))
    c.peca(gg, c.juntar_obs(corpo), 0.006)
    c.peca(gg, c.juntar_obs([c.esfera((gx + 0.24, gy + 0.2, gz + dz), 0.022, "olho", segs=5, aneis=3) for dz in (-0.03, 0.03)]),
           0, luz=True)
    c.chaves_multi(gg, {("pos", "x"): [(0, 0), (80, 0), (140, 1.7), (LOOP, 1.7)],
                        ("vis", "xyz"): [(0, 0), (82, 1), (138, 1), (141, 0), (LOOP, 0)]}, interp="LINEAR")
    # moldura, parapeito, persiana, cortina
    mold = [c.caixa((jx, jy + jh / 2 + 0.04, ZP + 0.04), (jw + 0.2, 0.09, 0.08), "lambri"),
            c.caixa((jx, jy - jh / 2 - 0.04, ZP + 0.04), (jw + 0.2, 0.09, 0.08), "lambri"),
            c.caixa((jx - jw / 2 - 0.04, jy, ZP + 0.04), (0.09, jh, 0.08), "lambri"),
            c.caixa((jx + jw / 2 + 0.04, jy, ZP + 0.04), (0.09, jh, 0.08), "lambri"),
            c.caixa((jx, jy, ZP + 0.04), (0.05, jh, 0.06), "lambri"), c.caixa((jx, jy, ZP + 0.04), (jw, 0.05, 0.06), "lambri")]
    c.peca(g, c.juntar_obs(mold), 0.008, plano=True)
    c.peca(g, c.caixa((jx, jy - jh / 2 - 0.12, ZP + 0.1), (jw + 0.4, 0.06, 0.2), "lambri"), 0.008)
    slats = [c.caixa((jx, jy + jh / 2 - 0.04 - k * 0.075, ZP + 0.06), (jw - 0.04, 0.05, 0.04), "papel") for k in range(6)]
    c.peca(g, c.juntar_obs(slats), 0.004, plano=True)
    gg = c.grupo("cordao_persiana", pivo=(jx + jw / 2 - 0.12, jy + jh / 2 - 0.4, ZP + 0.09))
    c.peca(gg, c.tubo([(jx + jw / 2 - 0.12, jy + jh / 2 - 0.4, ZP + 0.09), (jx + jw / 2 - 0.12, jy - 0.1, ZP + 0.09)], 0.008,
                      segs=4, linhas="papel"), 0.003)
    c.peca(gg, c.esfera((jx + jw / 2 - 0.12, jy - 0.12, ZP + 0.09), 0.03, "latao", segs=6, aneis=4), 0.003)
    c.oscilar(gg, "rot", "z", 4, ciclos=2)
    # faixas de luz no chão (dia e tarde)
    for per, lin in (("dia", "luz_fria"), ("tarde", "luz_quente")):
        gg = c.grupo(f"faixas_{per}", periodo=per)
        pol = []
        for k in range(5):
            x0 = jx + 0.7 + k * 0.2
            pol.append([(x0, 0.005, ZP + 0.15), (x0 + 0.08, 0.005, ZP + 0.15), (x0 + 0.95, 0.005, 0.5), (x0 + 0.87, 0.005, 0.5)][::-1])
        c.peca(gg, c.poligonos(pol, lin), 0, luz=True)
    # poeira nas faixas
    for k, (x, off) in enumerate([(-1.8, 0), (-1.3, 90)]):
        subir(c, f"poeira{k}", (x, 0.5, -0.9), "luz_fria", 0.018, 0.7, off=off, sway=0.15, luz=True, segs=5, periodo=None)

    # ------------------------------------------------ quadro de cortiça com fotos e barbante
    qx, qy = 0.0, 1.8
    c.peca(g, c.caixa((qx, qy, ZP + 0.035), (1.75, 1.0, 0.07), "lambri"), 0.01, plano=True)
    c.peca(g, c.caixa((qx, qy, ZP + 0.075), (1.62, 0.87, 0.01), "cortica"), 0, plano=True)
    fotos = [(-0.55, 0.2, -4), (-0.1, 0.22, 3), (0.42, 0.18, -2), (-0.35, -0.2, 5), (0.2, -0.2, -3), (0.6, -0.15, 6)]
    pins = []
    for k, (dx, dy, rot) in enumerate(fotos):
        c.peca(g, c.caixa((qx + dx, qy + dy, ZP + 0.085), (0.24, 0.3, 0.008), "papel", rot=(0, 0, rot)), 0.004, plano=True)
        c.peca(g, c.caixa((qx + dx, qy + dy + 0.02, ZP + 0.092), (0.19, 0.19, 0.004), "grafite" if k % 2 else "azul",
                          rot=(0, 0, rot)), 0, plano=True)
        c.peca(g, c.esfera((qx + dx, qy + dy + 0.045, ZP + 0.097), 0.04, "papel", segs=6, aneis=4, escala=(1, 1, 0.3)), 0)
        pins.append(c.esfera((qx + dx, qy + dy + 0.13, ZP + 0.1), 0.018, "vermelho", segs=5, aneis=3))
    c.peca(g, c.juntar_obs(pins), 0.003)
    pts = [(qx + d[0], qy + d[1] + 0.13, ZP + 0.1) for d in [fotos[0], fotos[1], fotos[3], fotos[4], fotos[2], fotos[5], fotos[1]]]
    c.peca(g, c.tinta(pts, 0.008, linha="vermelho", afasta=0.0), 0)
    c.peca(g, c.caixa((qx - 0.1, qy - 0.4, ZP + 0.085), (0.34, 0.1, 0.006), "papel"), 0.003)
    c.peca(g, c.tinta([(qx - 0.25, qy - 0.4, ZP + 0.09), (qx + 0.05, qy - 0.4, ZP + 0.09)], 0.012), 0)
    gg = c.grupo("foto_solta", pivo=(qx + 0.75, qy + 0.38, ZP + 0.1))
    c.peca(gg, c.caixa((qx + 0.75, qy + 0.26, ZP + 0.1), (0.2, 0.25, 0.006), "papel"), 0.004)
    c.peca(gg, c.caixa((qx + 0.75, qy + 0.28, ZP + 0.104), (0.15, 0.15, 0.003), "casaco"), 0)
    c.oscilar(gg, "rot", "z", 9, ciclos=2)
    # lupa gigante pendurada
    gg = c.grupo("lupa", pivo=(1.2, 2.55, ZP + 0.15))
    c.peca(gg, c.tubo([(1.2, 2.55, ZP + 0.15), (1.2, 2.1, ZP + 0.15)], 0.008, segs=4, linhas="grafite"), 0.003)
    c.peca(gg, c.toro((1.2, 1.88, ZP + 0.15), 0.2, 0.03, "latao", segs=16, segs_tubo=6, rot=(90, 0, 0)), 0.008)
    c.peca(gg, c.cilindro((1.2, 1.88, ZP + 0.14), 0.01, 0.19, "luz_fria", eixo="z", segs=16), 0, luz=True)
    c.peca(gg, c.tubo([(1.2, 1.68, ZP + 0.15), (1.2, 1.42, ZP + 0.15)], 0.03, segs=6, linhas="lambri"), 0.006)
    c.peca(gg, c.tinta([(1.1, 1.95, ZP + 0.155), (1.17, 2.02, ZP + 0.155)], 0.02, linha="branco", afasta=0.0), 0)
    c.oscilar(gg, "rot", "z", 6, ciclos=1)
    c.ancora("parede", (2.05, 2.15, ZP + 0.06), 0.5)

    # ------------------------------------------------ relógio, cartaz, porta
    rx, ry = 2.75, 2.3
    c.peca(g, c.cilindro((rx, ry, ZP + 0.0), 0.06, 0.27, "latao", eixo="z", segs=16), 0.01)
    c.peca(g, c.cilindro((rx, ry, ZP + 0.062), 0.01, 0.23, "papel", eixo="z", segs=16), 0)
    for h in range(4):
        a = math.radians(h * 90)
        c.peca(g, c.tinta([(rx + 0.15 * math.sin(a), ry + 0.15 * math.cos(a), ZP + 0.075),
                           (rx + 0.2 * math.sin(a), ry + 0.2 * math.cos(a), ZP + 0.075)], 0.015, afasta=0.0), 0)
    for nome, comp, larg, voltas in (("ponteiro_h", 0.12, 0.03, -1), ("ponteiro_m", 0.18, 0.02, -4)):
        gg = c.grupo(nome, pivo=(rx, ry, ZP + 0.085))
        c.peca(gg, c.caixa((rx, ry + comp / 2, ZP + 0.085), (larg, comp, 0.008), "grafite"), 0)
        c.girar(gg, "z", voltas)
    c.peca(g, c.caixa((2.0, 1.45, ZP + 0.03), (0.4, 0.55, 0.02), "papel"), 0.006, plano=True)
    c.peca(g, c.tinta([(1.85, 1.63, ZP + 0.045), (2.15, 1.63, ZP + 0.045)], 0.035, linha="vermelho", afasta=0.0), 0)
    c.peca(g, c.cilindro((2.0, 1.45, ZP + 0.045), 0.005, 0.09, "grafite", eixo="z", segs=8), 0)
    c.peca(g, c.tinta([(1.88, 1.25, ZP + 0.045), (2.12, 1.25, ZP + 0.045)], 0.02, afasta=0.0), 0)
    px = 3.1
    c.peca(g, c.caixa((px, 1.05, ZP + 0.03), (1.0, 2.1, 0.06), "lambri"), 0.01, plano=True)
    gg = c.grupo("vidro_porta", pivo=(px, 1.5, ZP + 0.07))
    c.peca(gg, c.caixa((px, 1.5, ZP + 0.065), (0.7, 1.0, 0.01), "luz"), 0.008, luz=True)
    c.peca(g, c.esfera((px - 0.4, 0.95, ZP + 0.09), 0.04, "latao", segs=6, aneis=4), 0.005)
    c.peca(g, c.tinta([(px - 0.25, 1.2, ZP + 0.075), (px + 0.25, 1.2, ZP + 0.075)], 0.02, afasta=0.0), 0)
    # silhueta passando pelo vidro (evento)
    sil = c.juntar_obs([c.esfera((px - 0.25, 1.65, ZP + 0.08), 0.07, "preto", segs=7, aneis=5),
                        c.cilindro((px - 0.25, 1.1, ZP + 0.08), 0.5, 0.11, "preto", segs=7, r_topo=0.07, eixo="y"),
                        c.cilindro((px - 0.25, 1.7, ZP + 0.08), 0.05, 0.12, "preto", segs=8, r_topo=0.12)])
    gg = c.grupo("silhueta", pivo=(px - 0.25, 1.5, ZP + 0.08))
    c.peca(gg, sil, 0, luz=True)
    c.chaves_multi(gg, {("pos", "x"): [(0, 0), (190, 0), (220, 0.5), (LOOP, 0.5)],
                        ("vis", "xyz"): [(0, 0), (190, 1), (219, 1), (221, 0), (LOOP, 0)]}, interp="LINEAR")
    c.ancora("porta", (px, 1.9, ZP + 0.09), 0.42)

    # ------------------------------------------------ mesa do detetive (direita)
    mx, mz, mh = 1.6, -0.85, 0.58
    c.peca(g, c.caixa((mx, mh - 0.03, mz), (1.5, 0.06, 0.74), "lambri"), 0.012, plano=True)
    for dx in (-0.66, 0.66):
        c.peca(g, c.caixa((mx + dx, (mh - 0.06) / 2, mz), (0.12, mh - 0.06, 0.66), "lambri"), 0.008, plano=True)
    c.peca(g, c.caixa((mx + 0.4, mh - 0.18, mz + 0.34), (0.4, 0.16, 0.02), "lambri"), 0.006)
    c.peca(g, c.esfera((mx + 0.4, mh - 0.18, mz + 0.36), 0.02, "latao", segs=5, aneis=3), 0)
    # abajur de banqueiro
    ax, az = mx - 0.55, mz - 0.18
    c.peca(g, c.cilindro((ax, mh, az), 0.03, 0.08, "latao", segs=8), 0.006)
    c.peca(g, c.cilindro((ax, mh + 0.03, az), 0.27, 0.014, "latao", segs=6), 0.004)
    c.peca(g, c.caixa((ax, mh + 0.32, az), (0.34, 0.07, 0.14), "verde"), 0.008, plano=True)
    gg = c.grupo("abajur_luz", pivo=(ax, mh + 0.28, az))
    c.peca(gg, c.caixa((ax, mh + 0.27, az), (0.3, 0.02, 0.1), "luz"), 0, luz=True)
    c.peca(gg, c.caixa((ax, mh + 0.01, az + 0.28), (0.5, 0.005, 0.5), "luz_quente"), 0, luz=True)
    c.piscar(gg, [(0, 150), (153, 157), (160, 163), (166, LOOP)])
    # máquina de escrever
    tx, tz = mx + 0.05, mz + 0.08
    c.peca(g, c.caixa((tx, mh + 0.045, tz), (0.42, 0.09, 0.3), "grafite"), 0.008, plano=True)
    c.peca(g, c.caixa((tx, mh + 0.11, tz - 0.1), (0.42, 0.06, 0.1), "metal"), 0.006, plano=True)
    teclas = [c.cilindro((tx - 0.15 + i * 0.05, mh + 0.092, tz + 0.04 + 0.04 * (r), ), 0.012, 0.014, "papel", segs=5)
              for r in range(2) for i in range(7)]
    c.peca(g, c.juntar_obs(teclas), 0)
    gg = c.grupo("maq_carro", pivo=(tx, mh + 0.16, tz - 0.1))
    c.peca(gg, c.caixa((tx, mh + 0.16, tz - 0.1), (0.44, 0.03, 0.05), "metal"), 0.005)
    c.peca(gg, c.caixa((tx, mh + 0.2, tz - 0.14), (0.24, 0.12, 0.004), "papel"), 0.003)
    c.chaves(gg, "pos", "x", [(0, -0.07), (40, 0.0), (45, -0.04), (90, 0.05), (95, 0.01), (140, 0.07), (145, 0.03), (200, 0.07),
                              (212, -0.07), (LOOP, -0.07)], interp="LINEAR")
    # papéis, caneca, cachimbo/cinzeiro
    for k in range(3):
        c.peca(g, c.caixa((mx + 0.42, mh + 0.01 + k * 0.012, mz - 0.1), (0.24, 0.01, 0.3), "papel", rot=(0, 8 * k - 8, 0)), 0.003)
    kx, kz = mx + 0.55, mz + 0.18
    c.peca(g, c.cilindro((kx, mh, kz), 0.1, 0.05, "azul", segs=8), 0.006)
    c.peca(g, c.toro((kx + 0.06, mh + 0.05, kz), 0.03, 0.01, "azul", segs=8, segs_tubo=4, rot=(90, 0, 0)), 0.004)
    for k in range(2):
        subir(c, f"vapor{k}", (kx, mh + 0.12, kz), "luz_fria", 0.03, 0.35, off=k * 120, sway=0.04, luz=True, segs=6)
    c.peca(g, c.cilindro((mx - 0.2, mh, mz + 0.28), 0.02, 0.07, "grafite", segs=8), 0.004)
    subir(c, "fumaca_cinzeiro", (mx - 0.2, mh + 0.05, mz + 0.28), "luz_fria", 0.022, 0.3, off=40, sway=0.05, luz=True, segs=6)
    c.peca(g, c.tubo([(mx - 0.15, mh + 0.04, mz + 0.3), (mx - 0.05, mh + 0.06, mz + 0.36)], 0.01, segs=5, linhas="lambri"), 0.003)
    c.ancora("mesa", (mx + 0.5, mh + 0.012, mz - 0.1), 0.4)
    # telefone antigo
    c.peca(g, c.caixa((mx + 0.02, mh + 0.04, mz - 0.25), (0.16, 0.08, 0.12), "grafite"), 0.006)
    c.peca(g, c.cilindro((mx + 0.02, mh + 0.08, mz - 0.25), 0.03, 0.05, "grafite", segs=8), 0.004)
    c.peca(g, c.tubo([(mx - 0.06, mh + 0.12, mz - 0.25), (mx + 0.02, mh + 0.15, mz - 0.25), (mx + 0.1, mh + 0.12, mz - 0.25)],
                     0.012, segs=5, linhas="preto"), 0.003)

    # ------------------------------------------------ ventilador de teto
    fx, fy, fz = -1.35, 2.05, -1.0
    c.peca(g, c.tubo([(fx, 2.8, fz), (fx, fy + 0.08, fz)], 0.015, segs=4, linhas="metal"), 0.004)
    c.peca(g, c.cilindro((fx, fy, fz), 0.08, 0.1, "latao", segs=8), 0.006)
    gg = c.grupo("ventilador_pas", pivo=(fx, fy, fz))
    pas = [c.caixa((fx + math.sin(math.radians(k * 90)) * 0.36, fy + 0.02, fz + math.cos(math.radians(k * 90)) * 0.36),
                   (0.18, 0.015, 0.5), "lambri", rot=(0, k * 90, 0)) for k in range(4)]
    c.peca(gg, c.juntar_obs(pas), 0.006)
    c.girar(gg, "y", -2)
    c.ancora("teto", (0.0, 2.75, ZP + 0.3), 3.4)

    # ------------------------------------------------ cabideiro com chapéu e sobretudo (esquerda)
    hx, hz = -1.2, -1.1
    c.peca(g, c.cilindro((hx, 0.0, hz), 0.04, 0.18, "lambri", segs=8, r_topo=0.1), 0.006)
    c.peca(g, c.cilindro((hx, 0.04, hz), 1.55, 0.03, "lambri", segs=6), 0.005)
    for k in range(3):
        a = math.radians(k * 120 + 30)
        c.peca(g, c.tubo([(hx, 1.5, hz), (hx + 0.12 * math.cos(a), 1.58, hz + 0.12 * math.sin(a))], 0.012, segs=4, linhas="latao"),
               0.003)
    c.peca(g, c.esfera((hx, 1.6, hz), 0.03, "latao", segs=5, aneis=3), 0.003)
    c.peca(g, c.cilindro((hx + 0.12, 1.57, hz + 0.02), 0.11, 0.07, "chapeu", segs=8), 0.006)
    c.peca(g, c.cilindro((hx + 0.12, 1.57, hz + 0.02), 0.02, 0.15, "chapeu", segs=8, r_topo=0.15), 0.006)
    gg = c.grupo("sobretudo", pivo=(hx - 0.13, 1.5, hz + 0.05))
    cas = c.extrudar([(-0.1, 0.0), (0.1, 0.0), (0.16, -0.75), (-0.16, -0.75)], 0.12, "casaco", origem=(hx - 0.13, 1.45, hz + 0.05))
    c.peca(gg, cas, 0.008)
    c.peca(gg, c.tinta([(hx - 0.13, 0.7, hz + 0.115), (hx - 0.13, 1.4, hz + 0.115)], 0.012, afasta=0.0), 0)
    c.peca(gg, c.juntar_obs([c.esfera((hx - 0.13, 1.2 - 0.17 * k, hz + 0.12), 0.015, "latao", segs=5, aneis=3) for k in range(3)]), 0)
    c.oscilar(gg, "rot", "z", 3.5, ciclos=1)
    c.ancora("chao_e", (-2.9, 0.0, 0.9), 0.85)

    # ------------------------------------------------ arquivo + livros à direita do mascote (chão)
    c.peca(g, c.caixa((0.5, 0.0, 0.0), (0.001, 0.001, 0.001), "preto"), 0) if False else None
    c.peca(g, c.caixa((-3.35, 0.55, -1.2), (0.6, 1.1, 0.45), "metal"), 0.01, plano=True)
    for k in range(3):
        c.peca(g, c.tinta([(-3.65, 0.2 + k * 0.33, -0.975), (-3.05, 0.2 + k * 0.33, -0.975)], 0.012, normal=(0, 0, 1)), 0)
        c.peca(g, c.caixa((-3.35, 0.2 + k * 0.33 + 0.1, -0.97), (0.14, 0.04, 0.02), "latao"), 0.003)
    c.peca(g, c.caixa((2.75, 0.2, 0.1), (0.5, 0.4, 0.4), "lambri"), 0.01, plano=True)
    c.peca(g, c.tinta([(2.5, 0.28, 0.301), (3.0, 0.28, 0.301)], 0.012, normal=(0, 0, 1)), 0)
    c.ancora("chao_d", (2.95, 0.0, 0.7), 0.85)

    # ------------------------------------------------ extras: poltrona, giz no chão, lixeira, guarda-chuva, papel
    ax_, az_ = -2.3, -0.1
    c.peca(g, c.caixa((ax_, 0.2, az_), (0.6, 0.18, 0.55), "couro", chanfro=0.04, seg=2), 0.008)
    c.peca(g, c.caixa((ax_, 0.55, az_ - 0.25), (0.6, 0.55, 0.12), "couro", chanfro=0.04, seg=2, rot=(-8, 0, 0)), 0.008)
    for dx in (-0.33, 0.33):
        c.peca(g, c.caixa((ax_ + dx, 0.33, az_), (0.1, 0.3, 0.55), "couro", chanfro=0.03), 0.007)
    c.peca(g, c.juntar_obs([c.cilindro((ax_ + dx, 0.0, az_ + dz), 0.08, 0.03, "preto", segs=5) for dx in (-0.25, 0.25)
                            for dz in (-0.22, 0.22)]), 0)
    c.peca(g, c.juntar_obs([c.esfera((ax_ + 0.0, 0.33, az_ + 0.0), 0.015 + 0.0, "latao", segs=4, aneis=3)]), 0)
    pol = []
    ox, oz = 1.55, 1.25
    for t in range(0, 25):
        a = 2 * math.pi * t / 24
        pol.append((ox + 0.28 * math.cos(a) * (1 + 0.1 * math.sin(2 * a)), 0.0, oz + 0.18 * math.sin(a)))
    c.peca(g, c.tinta(pol, 0.014, normal=(0, 1, 0), linha="branco"), 0)
    c.peca(g, c.tinta([(ox + 0.26, 0.0, oz - 0.05), (ox + 0.42, 0.0, oz - 0.12), (ox + 0.5, 0.0, oz - 0.2), (ox + 0.38, 0.0, oz - 0.24),
                       (ox + 0.28, 0.0, oz - 0.15)], 0.014, normal=(0, 1, 0), linha="branco"), 0)
    c.peca(g, c.tinta([(ox - 0.35, 0.0, oz + 0.02), (ox - 0.5, 0.0, oz - 0.05), (ox - 0.45, 0.0, oz + 0.08), (ox - 0.35, 0.0, oz + 0.05)],
                      0.014, normal=(0, 1, 0), linha="branco"), 0)
    # lixeira com bolinhas de papel
    c.peca(g, c.cilindro((2.55, 0.0, -0.25), 0.26, 0.13, "metal", r_topo=0.16, segs=8), 0.008)
    c.peca(g, c.juntar_obs([c.esfera((2.55 + dx, 0.27, -0.25 + dz), 0.055, "papel", segs=5, aneis=3)
                            for dx, dz in ((0, 0), (0.07, 0.04), (-0.06, 0.05))]), 0.004)
    c.peca(g, c.esfera((2.78, 0.04, -0.05), 0.05, "papel", segs=5, aneis=3), 0.004)
    # guarda-chuva pingando ao lado da porta
    ux, uz = 2.75, -1.25
    c.peca(g, c.cilindro((ux, 0.0, uz), 0.28, 0.1, "grafite", r_topo=0.12, segs=8), 0.008)
    c.peca(g, c.tubo([(ux - 0.02, 0.2, uz), (ux - 0.05, 0.5, uz), (ux - 0.12, 0.65, uz)], 0.012, segs=4, linhas="chapeu"), 0.004)
    c.peca(g, c.cilindro((ux + 0.04, 0.25, uz + 0.02), 0.28, 0.1, "vermelho", r_topo=0.01, segs=8), 0.006)
    cair(c, "pingo_guarda_chuva", (ux + 0.04, 0.26, uz + 0.1), "luz_fria", 0.014, 0.25, off=0, ciclo=30, luz=True, segs=5)
    # papel subindo na máquina de escrever
    gg = c.grupo("maq_papel", pivo=(tx, mh + 0.2, tz - 0.14))
    c.peca(gg, c.caixa((tx, mh + 0.22, tz - 0.14), (0.22, 0.14, 0.004), "papel"), 0.003)
    c.peca(gg, c.tinta([(tx - 0.07, mh + 0.2, tz - 0.136), (tx + 0.07, mh + 0.2, tz - 0.136)], 0.01, afasta=0.0), 0)
    c.chaves(gg, "pos", "y", [(0, 0), (40, 0.012), (90, 0.024), (140, 0.036), (200, 0.048), (212, 0.0), (LOOP, 0.0)], interp="LINEAR")
    # faixas de luz da noite (azuladas)
    gg = c.grupo("faixas_noite", periodo="noite")
    pol = []
    for k in range(5):
        x0 = jx + 0.7 + k * 0.2
        pol.append([(x0, 0.005, ZP + 0.15), (x0 + 0.08, 0.005, ZP + 0.15), (x0 + 0.95, 0.005, 0.5), (x0 + 0.87, 0.005, 0.5)][::-1])
    c.peca(gg, c.poligonos(pol, "luz_noite"), 0, luz=True)

    # rádio em cima do arquivo, com ondas pulsando
    rdx, rdy, rdz = -3.35, 1.1, -1.2
    c.peca(g, c.caixa((rdx, rdy + 0.1, rdz), (0.4, 0.2, 0.16), "latao"), 0.008, plano=True)
    c.peca(g, c.cilindro((rdx - 0.08, rdy + 0.1, rdz + 0.081), 0.01, 0.06, "grafite", eixo="z", segs=8), 0)
    c.peca(g, c.cilindro((rdx + 0.1, rdy + 0.12, rdz + 0.081), 0.01, 0.025, "luz_quente", eixo="z", segs=6), 0, luz=True)
    c.peca(g, c.tubo([(rdx + 0.15, rdy + 0.2, rdz), (rdx + 0.28, rdy + 0.45, rdz - 0.04)], 0.005, segs=4, linhas="metal"), 0.002)
    for k in range(2):
        gg = c.grupo(f"onda_radio{k}", pivo=(rdx, rdy + 0.35, rdz + 0.05))
        c.peca(gg, c.toro((rdx, rdy + 0.35, rdz + 0.05), 0.12, 0.008, "luz_fria", segs=14, segs_tubo=3, rot=(90, 0, 0)), 0, luz=True)
        c.chaves(gg, "esc", "xyz", [(0, 0.2), (60, 1.6), (61, 0.2), (120, 1.6), (121, 0.2), (180, 1.6), (181, 0.2), (LOOP, 0.2)]
                 if k == 0 else [(0, 0.9), (30, 1.6), (31, 0.2), (90, 1.6), (91, 0.2), (150, 1.6), (151, 0.2), (210, 1.6), (211, 0.2),
                                 (LOOP, 0.2)], interp="LINEAR")
    # mosquinha rondando o abajur
    gg = c.grupo("mosca", pivo=(ax, mh + 0.45, az))
    c.peca(gg, c.esfera((ax, mh + 0.45, az), 0.012, "preto", segs=5, aneis=3), 0)
    xs, ys, zs = [], [], []
    for q in range(0, LOOP + 1, 6):
        t = q / LOOP * 2 * math.pi * 3
        xs.append((q, 0.2 * math.cos(t))); ys.append((q, 0.07 * math.sin(2 * t))); zs.append((q, 0.15 * math.sin(t)))
    c.chaves_multi(gg, {("pos", "x"): xs, ("pos", "y"): ys, ("pos", "z"): zs}, interp="LINEAR")


def main():
    a = args_padrao("lazer_pato_detetive")
    c = CenaLeve("lazer_pato_detetive", PALETA)
    construir(c)
    exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
