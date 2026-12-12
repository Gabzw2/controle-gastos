#!/usr/bin/env python3
"""Lazer da Coruja Sábia (classico): BIBLIOTECA DENTRO DO TRONCO DE UMA ÁRVORE GIGANTE.

Estantes de livros curvadas na casca, escada de biblioteca que desliza, lampiões com chama e mariposas, mesa-toco
com livro gigante virando páginas e pena escrevendo, janela redonda com céu/folhas caindo, relógio cuco, globo
girando, ninho com filhote que espia, cipós balançando, poeira dourada, mobile de estrelas, livro que voa da estante.

  /tmp/bvenv/bin/python tools/cenarios/lazer_coruja_classico.py -o /tmp/cenarios/lazer_coruja_classico.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
import _coruja_comum as L  # noqa: E402

PALETA = {
    "casca": tons("7A5438", 0.18, 0.36, 0.10),
    "casca2": tons("5A3E2A", 0.20, 0.36, 0.08),
    "casca_l": tons("9A6E48", 0.16, 0.30, 0.12),
    "piso": tons("B07C45", 0.16, 0.30, 0.12),
    "madeira": tons("8A5A35", 0.20, 0.36, 0.16),
    "madeira_c": tons("C48B52", 0.16, 0.30, 0.18),
    "tapete": tons("2F7468", 0.18, 0.34, 0.16),
    "ouro": tons("F2BE3A", 0.18, 0.34, 0.35),
    "papel": tons("F6ECD2", 0.12, 0.24, 0.0),
    "lv_verm": tons("C8453B", 0.2, 0.36, 0.22),
    "lv_azul": tons("3F6FB5", 0.2, 0.36, 0.22),
    "lv_verde": tons("4E9A55", 0.2, 0.36, 0.22),
    "lv_roxo": tons("7C54A8", 0.2, 0.36, 0.22),
    "lv_laranja": tons("E08A33", 0.2, 0.36, 0.22),
    "folha": tons("4F9A4B", 0.20, 0.38, 0.22),
    "folha2": tons("7DB84C", 0.20, 0.38, 0.22),
    "folha_o": tons("D9822B", 0.18, 0.34, 0.22),
    "vidro": plano("FFD66B"),
    "fogo": plano("FF9A3A"),
    "fogo_in": plano("FFE98A"),
    "metal": tons("6F6A62", 0.2, 0.36, 0.3),
    "ceu_dia": plano("8CD3F5"),
    "ceu_tarde": plano("F59A5B"),
    "ceu_noite": plano("1E2A5A"),
    "sol": plano("FFE07A"),
    "lua": plano("FFF6CF"),
    "nuvem": plano("FFFFFF"),
    "poeira": plano("FFE9A8"),
    "vaga": plano("D8FF8A"),
    "mar": tons("3C7FBF", 0.2, 0.36, 0.2),
    "terra": tons("6FA34A", 0.2, 0.36, 0.2),
}

ZW = -2.30  # parede (casca) do fundo


def livros(c, g, x0, x1, y, z, seed, prof=0.30, alt=(0.32, 0.46), lacuna=0.0):
    rng = random.Random(seed)
    cores = ["lv_verm", "lv_azul", "lv_verde", "lv_roxo", "lv_laranja", "papel", "madeira_c", "lv_azul"]
    x = x0
    obs = []
    while x < x1 - 0.06:
        w = rng.uniform(0.10, 0.17)
        h = rng.uniform(*alt)
        if rng.random() < 0.04:
            x += w * 2.2  # vão
            continue
        inc = rng.choice([0] * 9 + [12])
        cor = rng.choice(cores)
        obs.append(c.caixa((x + w / 2, y + h / 2, z), (w, h, prof), cor, rot=(0, 0, -inc)))
        # faixa dourada na lombada
        obs.append(c.tinta([(x + 0.012, y + h * 0.78, z + prof / 2), (x + w - 0.012, y + h * 0.78, z + prof / 2)], 0.014,
                           linha="ouro", afasta=0.002))
        x += w + 0.004 + (h * 0.22 if inc else 0)
    c.peca(g, c.juntar_obs(obs), 0.004, plano=True, ratio=0.3)


def estante(c, g, x0, x1, ys, z=-2.07, prof=0.40):
    obs = []
    for y in ys:
        obs.append(c.caixa(((x0 + x1) / 2, y + 0.03, z), (x1 - x0, 0.06, prof), "madeira", chanfro=0.01))
    for x in (x0, x1):
        obs.append(c.caixa((x, (ys[0] + ys[-1] + 0.5) / 2, z), (0.07, ys[-1] - ys[0] + 0.56, prof), "madeira"))
    c.peca(g, c.juntar_obs(obs), 0.009, plano=True)


def lampiao(c, k, x, y_topo, comp, z, periodo_halo=True):
    """Lampião pendurado por corrente; balança. Retorna nome do grupo."""
    g = c.grupo(f"lamp{k}", pivo=(x, y_topo, z))
    c.peca(g, c.cilindro((x, y_topo - comp, z), comp, 0.008, "metal", segs=4), 0)
    yb = y_topo - comp
    c.peca(g, c.cilindro((x, yb - 0.02, z), 0.05, 0.12, "metal", r_topo=0.02, segs=10), 0.006)  # chapéu
    c.peca(g, c.cilindro((x, yb - 0.30, z), 0.28, 0.095, "vidro", r_topo=0.11, segs=10, tampa=False), 0.004, luz=True)
    for a in range(4):
        aa = math.pi / 2 * a + 0.78
        c.peca(g, c.cilindro((x + 0.1 * math.cos(aa), yb - 0.30, z + 0.1 * math.sin(aa)), 0.28, 0.008, "metal", segs=4),
               0)
    c.peca(g, c.cilindro((x, yb - 0.33, z), 0.03, 0.115, "metal", segs=10), 0.005)
    c.oscilar_multi(g, [("rot", "z", 3.5, 2, k * 0.2), ("rot", "x", 1.5, 1, k * 0.1)])
    f = L.chama(c, f"fogo_lamp{k}", g, x, yb - 0.28, z, 0.13, "fogo", "fogo_in", ciclos=4, fase=k * 0.3)
    return g


def construir(c: Cena):
    L.caixas_retas(c)
    # ------------------------------------------------ casca do tronco (paredes) e piso
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.06, -0.1), (11.6, 0.12, 5.2), "piso"), 0, plano=True)
    rng = random.Random(5)
    for i in range(-23, 24):  # tábuas
        x = i * 0.25
        c.peca("sala", c.tinta([(x, 0, -2.5), (x, 0, 2.3)], 0.009, normal=(0, 1, 0)), 0)
    for k, z in enumerate([-1.6, -0.9, -0.2, 0.5, 1.2, 1.9]):
        for i in range(-22, 22):
            if (i + k) % 3 == 0:
                x = i * 0.25 + 0.125 * (k % 2)
                c.peca("sala", c.tinta([(x, 0, z), (x + 0.25, 0, z)], 0.008, normal=(0, 1, 0)), 0)

    # parede de casca com furo redondo da janela
    wx, wy, wr, wh = 2.55, 1.55, 0.62, 1.0
    xa, xb = -5.4, 5.4
    c.peca("sala", c.caixa(((xa + wx - wh) / 2, 2.1, ZW), (wx - wh - xa, 4.2, 0.1), "casca"), 0, plano=True)
    c.peca("sala", c.caixa(((wx + wh + xb) / 2, 2.1, ZW), (xb - wx - wh, 4.2, 0.1), "casca"), 0, plano=True)
    c.peca("sala", c.caixa((wx, (wy + wh + 4.2) / 2, ZW), (2 * wh, 4.2 - wy - wh, 0.1), "casca"), 0, plano=True)
    c.peca("sala", c.caixa((wx, (wy - wh) / 2, ZW), (2 * wh, wy - wh, 0.1), "casca"), 0, plano=True)
    N = 24
    # reordena para normal +z (anti-horário visto da frente): p0 -> p1 -> q1 -> q0
    anel = []
    for i in range(N):
        a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
        p0 = (wx + wr * math.cos(a0), wy + wr * math.sin(a0))
        p1 = (wx + wr * math.cos(a1), wy + wr * math.sin(a1))

        def hit(a):
            ca, sa = math.cos(a), math.sin(a)
            t = wh / max(abs(ca), abs(sa))
            return (wx + t * ca, wy + t * sa)
        q0, q1 = hit(a0), hit(a1)
        anel.append([(p0[0], p0[1], ZW + 0.05), (q0[0], q0[1], ZW + 0.05), (q1[0], q1[1], ZW + 0.05),
                     (p1[0], p1[1], ZW + 0.05)])
    # a face ficaria para -z se p0->q0->q1->p1 for horário; inverte se necessário
    c.peca("sala", c.poligonos(anel, "casca"), 0, plano=True)
    # veios da casca (traços verticais ondulados) + nós
    for k in range(46):
        x = -5.2 + k * 0.23 + rng.uniform(-0.04, 0.04)
        if wx - wh - 0.05 < x < wx + wh + 0.05:
            continue
        y0, y1 = rng.uniform(0.0, 0.6), rng.uniform(2.6, 4.0)
        pts = [(x + 0.03 * math.sin(i * 0.8 + k), y0 + (y1 - y0) * i / 5, ZW + 0.052) for i in range(6)]
        c.peca("sala", c.tinta(pts, 0.012, linha="casca2"), 0)
    for (x, y) in ((-3.9, 2.55), (-0.9, 2.75), (0.75, 2.78), (4.2, 0.45), (-4.6, 0.9)):
        for r in (0.07, 0.04):
            pts = [(x + r * math.cos(a) * 1.4, y + r * math.sin(a), ZW + 0.053) for a in
                   [i * math.pi / 6 for i in range(12)]]
            c.peca("sala", c.tinta(pts, 0.012, linha="casca2", fechado=True), 0)

    # raízes grossas na base da parede
    for (x0, x1, esp) in ((-1.55, -1.95, 0.13), (1.55, 1.95, 0.13), (-4.5, -3.9, 0.15), (4.55, 3.95, 0.14),
                          (-0.0, 0.0, 0.0)):
        if esp == 0:
            continue
        cam = [(x0, 0.45, ZW + 0.1), (x0 + (x1 - x0) * 0.35, 0.12, ZW + 0.5), (x1, 0.02, ZW + 1.0)]
        c.peca("sala", c.tubo(cam, [esp * 0.6, esp, esp * 0.5], segs=7, linhas="casca_l"), 0.01)

    # ------------------------------------------------ estantes (alcova central, banco esquerdo, direito)
    c.grupo("estantes")
    estante(c, "estantes", -1.42, 1.42, [0.04, 0.62, 1.20, 1.78])
    estante(c, "estantes", -4.95, -1.78, [0.04, 0.62, 1.20])
    estante(c, "estantes", 3.55, 5.0, [0.04, 0.62])
    c.peca("estantes", c.caixa((-3.36, 1.70, -2.04), (3.3, 0.10, 0.48), "madeira", chanfro=0.015), 0.009)
    # arco de casca (a "porta" do tronco) em volta da alcova
    arco = [(1.62, 0.0, -2.0), (1.62, 0.7, -2.0)]
    for a in range(0, 181, 15):
        t = math.radians(a)
        arco.append((1.62 * math.cos(t), 1.2 + 1.35 * math.sin(t) if a not in (0, 180) else 0.9, -2.0))
    arco += [(-1.62, 0.7, -2.0), (-1.62, 0.0, -2.0)]
    arco = [(1.62, 0.0, -2.0), (1.62, 0.8, -2.0)] + [(1.62 * math.cos(math.radians(a)), 0.8 + 1.7 * math.sin(math.radians(a)), -2.0)
                                                      for a in range(15, 166, 15)] + [(-1.62, 0.8, -2.0), (-1.62, 0.0, -2.0)]
    c.peca("estantes", c.tubo(arco, 0.11, segs=7, linhas="casca_l"), 0.012)
    for x in (-1.45, 1.45):
        c.peca("estantes", c.caixa((x, 0.9, -1.98), (0.14, 1.8, 0.44), "madeira", chanfro=0.02), 0.009)
    seed = 1
    for (x0, x1, ys) in ((-1.36, 1.36, [0.07, 0.65, 1.23]), (-4.88, -1.84, [0.07, 0.65, 1.23]),
                         (3.62, 4.92, [0.07, 0.65])):
        for y in ys:
            livros(c, "estantes", x0, x1, y, -2.07, seed)
            seed += 1
    # objetinhos nas estantes: caveira de coruja? vaso, ampulheta, bússola
    c.peca("estantes", c.cilindro((-0.95, 1.81, -2.02), 0.20, 0.07, "madeira_c", r_topo=0.09, segs=8), 0.006)
    c.peca("estantes", c.esfera((-0.95, 2.04, -2.02), 0.09, "folha", segs=7, aneis=5), 0.005)
    c.peca("estantes", c.esfera((-0.88, 2.0, -2.0), 0.06, "folha2", segs=7, aneis=4), 0.005)
    # ninho de bolinhas? (placa de coruja entalhada acima da alcova)
    c.grupo("placa")
    py = 2.28
    c.peca("placa", c.cilindro((0, py, ZW + 0.05), 0.06, 0.30, "madeira_c", eixo="z", segs=18), 0.010)
    c.peca("placa", c.toro((0, py, ZW + 0.1), 0.30, 0.028, "ouro", segs=18, segs_tubo=4, rot=(90, 0, 0)), 0.005)
    for dx in (-0.105, 0.105):
        c.peca("placa", c.cilindro((dx, py + 0.03, ZW + 0.11), 0.02, 0.085, "papel", eixo="z", segs=12), 0.004)
        c.peca("placa", c.cilindro((dx, py + 0.03, ZW + 0.135), 0.015, 0.042, "preto", eixo="z", segs=8), 0)
    c.peca("placa", c.extrudar([(0, 0.04), (-0.05, -0.03), (0.05, -0.03)], 0.02, "lv_laranja",
                               origem=(0, py - 0.07, ZW + 0.12)), 0.004)
    c.peca("placa", c.tinta([(-0.19, py + 0.2, ZW + 0.115), (-0.1, py + 0.12, ZW + 0.115), (0, py + 0.16, ZW + 0.115),
                             (0.1, py + 0.12, ZW + 0.115), (0.19, py + 0.2, ZW + 0.115)], 0.018, linha="casca2"), 0)

    # ------------------------------------------------ janela redonda com céu (atrás da parede)
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((wx, wy, ZW - 0.5), (2.4, 2.4, 0.05), ceu), 0, luz=True)
        # copas de árvores vizinhas lá fora (silhueta)
        for k, (dx, r) in enumerate(((-0.55, 0.50), (0.05, 0.62), (0.62, 0.48))):
            c.peca(g, c.esfera((wx + dx, wy - 0.95, ZW - 0.45), r, "folha2" if per == "dia" else "folha", segs=8,
                               aneis=5), 0, luz=(per == "dia"))
    L.disco(c, "ceu_dia", wx + 0.30, wy + 0.32, ZW - 0.46, 0.17, "sol", segs=20)
    for k, (y, esc, fase) in enumerate(((0.35, 0.5, 0.0), (0.0, 0.35, 0.5))):
        L.nuvem_vaga(c, f"nuvem_j{k}", "ceu_dia", wy + y, ZW - 0.44, esc, "nuvem", wx - 1.5, wx + 1.5, fase)
    g = c.grupo("sol_tarde", pivo=(wx - 0.15, wy - 0.05, ZW - 0.46), pai="ceu_tarde")
    L.disco(c, g, wx - 0.15, wy - 0.05, ZW - 0.46, 0.26, "sol", segs=22)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    L.disco(c, "ceu_noite", wx - 0.30, wy + 0.30, ZW - 0.46, 0.20, "lua", segs=22)
    L.disco(c, "ceu_noite", wx - 0.22, wy + 0.34, ZW - 0.44, 0.17, "ceu_noite", segs=22)
    pts = [(wx + 0.4, wy + 0.35, 0.05), (wx + 0.1, wy + 0.08, 0.04), (wx - 0.5, wy - 0.15, 0.04),
           (wx + 0.55, wy - 0.1, 0.035), (wx + 0.2, wy + 0.55, 0.035), (wx - 0.25, wy + 0.6, 0.03), (wx + 0.62, wy + 0.55, 0.03)]
    L.estrelas_ceu(c, "ceu_noite", pts, ZW - 0.44, prefixo="estr_j", n_grupos=2, indiv=4)
    # moldura de madeira, travessas e peitoril
    c.peca("sala", c.toro((wx, wy, ZW + 0.08), wr + 0.07, 0.07, "madeira_c", segs=20, segs_tubo=5, rot=(90, 0, 0)), 0.009)
    c.peca("sala", c.caixa((wx, wy, ZW + 0.06), (2 * wr, 0.05, 0.05), "madeira_c"), 0.006)
    c.peca("sala", c.caixa((wx, wy, ZW + 0.06), (0.05, 2 * wr, 0.05), "madeira_c"), 0.006)
    c.peca("sala", c.caixa((wx, wy - wr - 0.12, ZW + 0.20), (1.5, 0.07, 0.34), "madeira_c", chanfro=0.015), 0.009)
    # vaso com plantinha no peitoril
    c.peca("sala", c.cilindro((wx - 0.45, wy - wr - 0.085, ZW + 0.22), 0.14, 0.07, "lv_laranja", r_topo=0.09, segs=10), 0.006)
    g = c.grupo("plantinha", pivo=(wx - 0.45, wy - wr + 0.06, ZW + 0.22))
    for k in range(4):
        a = -0.6 + k * 0.4
        c.peca(g, c.esfera((wx - 0.45 + math.sin(a) * 0.1, wy - wr + 0.15 + 0.03 * (k % 2), ZW + 0.22), 0.06, "folha2",
                           segs=7, aneis=5, escala=(1, 0.7, 0.6)), 0.004)
    c.oscilar(g, "rot", "z", 4, ciclos=2)
    # folhas outonais caindo do lado de fora, atrás do furo
    L.queda(c, "folhas_j", "ceu_dia", wx, 1.7, ZW - 0.42, wy + 1.4, 2.6, 1.3, 3, "folha", "folha_o", seed=4, tam=0.04,
            sway=0.12, ciclos_sway=2)
    L.queda(c, "folhas_t", "ceu_tarde", wx, 1.7, ZW - 0.42, wy + 1.4, 2.6, 1.3, 3, "folha", "folha_o", seed=9, tam=0.04)
    L.queda(c, "folhas_n", "ceu_noite", wx, 1.7, ZW - 0.42, wy + 1.4, 2.6, 1.3, 3, "folha", "folha_o", seed=2, tam=0.04)

    # ------------------------------------------------ galho de teto, cipós e lampiões
    c.peca("sala", c.tubo([(-5.2, 2.88, ZW + 0.3), (-2.5, 2.80, ZW + 0.2), (0.5, 2.88, ZW + 0.3), (5.2, 2.80, ZW + 0.3)],
                          [0.20, 0.17, 0.17, 0.2], segs=8, linhas="casca"), 0.012)
    folh = []
    for x in range(-5, 6):
        folh.append(c.esfera((x * 1.0 + 0.2 * math.sin(x), 2.88, ZW + 0.2), 0.34, "folha" if x % 2 else "folha2", segs=7,
                             aneis=4))
    c.peca("sala", c.juntar_obs(folh), 0.01)
    for k, (x, comp, ph) in enumerate(((-3.1, 0.55, 0.0), (0.7, 0.62, 0.2), (-1.85, 0.45, 0.4),
                                       (4.1, 0.5, 0.6))):
        yt = 2.74
        lampiao(c, k, x, yt, comp - 0.1, -1.55)
    # halos de luz à noite / tarde (atrás dos lampiões)
    for per in ("tarde", "noite"):
        g = c.grupo(f"halos_{per}", periodo=per)
        for k, (x, comp) in enumerate(((-3.1, 0.55), (0.7, 0.62), (-1.85, 0.45), (4.1, 0.5))):
            c.peca(g, c.cilindro((x, 2.74 - comp + 0.1 - 0.3, ZW + 0.056), 0.01, 0.42 if per == "noite" else 0.30, "poeira",
                                 eixo="z", segs=14), 0, luz=True)
    # cipós balançando
    for k, (x, comp) in enumerate(((-4.2, 0.8), (-2.45, 0.5), (1.7, 0.6), (3.5, 0.7), (-0.2, 0.35))):
        g = c.grupo(f"cipo{k}", pivo=(x, 2.82, -1.9))
        cam = [(x, 2.82, -1.9), (x + 0.04, 2.82 - comp * 0.5, -1.9), (x - 0.03, 2.82 - comp, -1.9)]
        c.peca(g, c.tubo(cam, [0.022, 0.018, 0.01], segs=5, linhas="folha"), 0.004)
        for j in range(4):
            yy = 2.78 - comp * (j + 1) / 4.4
            c.peca(g, c.esfera((x + 0.05 * (1 if j % 2 else -1), yy, -1.88), 0.055, "folha2" if j % 2 else "folha",
                               segs=6, aneis=4, escala=(1, 0.8, 0.5)), 0.004)
        c.oscilar_multi(g, [("rot", "z", 4, 1, k * 0.2), ("rot", "x", 2, 2, k * 0.15)])
    # mobile de estrelas girando
    g = c.grupo("mobile", pivo=(-0.85, 2.72, -1.55))
    c.peca(g, c.cilindro((-0.85, 2.30, -1.55), 0.42, 0.006, "metal", segs=4), 0)
    c.peca(g, c.cilindro((-0.85, 2.30, -1.55), 0.01, 0.28, "ouro", segs=12), 0.004)
    for k in range(3):
        a = 2 * math.pi * k / 3
        xx, zz = -0.85 + 0.26 * math.cos(a), -1.55 + 0.26 * math.sin(a)
        c.peca(g, c.cilindro((xx, 2.04, zz), 0.26, 0.004, "metal", segs=4), 0)
        c.peca(g, c.esfera((xx, 2.02, zz), 0.055, ["ouro", "lv_azul", "lv_verm"][k], segs=8, aneis=5), 0.005)
    c.girar(g, "y", 1)

    # ------------------------------------------------ escada de biblioteca deslizante (esquerda)
    ex, ez = -3.0, -1.80
    g = c.grupo("escada", pivo=(ex, 0.0, ez))
    c.peca("sala", c.caixa((-3.36, 1.78, -1.84), (3.2, 0.045, 0.045), "metal"), 0.004)  # trilho no alto
    for s in (-1, 1):
        c.peca(g, c.tubo([(ex + s * 0.24, 0.0, ez + 0.45), (ex + s * 0.24, 0.9, ez + 0.2), (ex + s * 0.24, 1.76, ez + 0.0)],
                         0.030, segs=6, linhas="madeira_c"), 0.007)
        c.peca(g, c.esfera((ex + s * 0.24, 1.78, ez + 0.0), 0.038, "metal", segs=6, aneis=4), 0.004)
    for k in range(7):
        t = (k + 0.7) / 7.6
        c.peca(g, c.cilindro((ex - 0.24, t * 1.74, ez + 0.45 - t * 0.45), 0.48, 0.022, "madeira", eixo="x", segs=6), 0.004)
    c.chaves(g, "pos", "x", [(0, 0), (30, 0), (90, 0.85), (130, 0.85), (200, -0.2), (LOOP, 0)])

    # ------------------------------------------------ globo girando e mesa-toco com livro gigante
    gx, gz = -3.55, -0.85
    c.peca("sala", c.tubo([(gx, 0, gz), (gx, 0.30, gz), (gx, 0.52, gz)], [0.16, 0.05, 0.04], segs=8, linhas="madeira"), 0.007)
    c.peca("sala", c.toro((gx, 0.88, gz), 0.36, 0.022, "ouro", segs=22, segs_tubo=5, rot=(0, 0, 25)), 0.004)
    g = c.grupo("globo", pivo=(gx, 0.88, gz))
    c.peca(g, c.esfera((gx, 0.88, gz), 0.30, "mar", segs=12, aneis=8), 0.008)
    for (dx, dy, dz, r) in ((0.2, 0.1, 0.2, 0.10), (-0.05, 0.12, 0.28, 0.09), (-0.24, -0.08, 0.14, 0.11),
                            (0.05, -0.22, 0.2, 0.07), (0.18, 0.2, -0.2, 0.09)):
        n = math.sqrt(dx * dx + dy * dy + dz * dz)
        c.peca(g, c.esfera((gx + dx / n * 0.29, 0.88 + dy / n * 0.29, gz + dz / n * 0.29), r, "terra", segs=7, aneis=5,
                           escala=(1, 1, 0.3)), 0)
    c.girar(g, "y", 1)
    c.peca("sala", c.cilindro((gx, 0.0, gz), 0.04, 0.2, "madeira", segs=12), 0.006)

    tx, tz, th = 2.45, -0.95, 0.46
    c.peca("sala", c.cilindro((tx, 0, tz), th, 0.50, "casca_l", r_topo=0.46, segs=18), 0.012)
    c.peca("sala", c.cilindro((tx, th, tz), 0.03, 0.52, "madeira_c", segs=20), 0.008)
    for k in range(3):
        a = k * 2.1
        c.peca("sala", c.tinta([(tx + 0.1 * math.cos(a), th + 0.032, tz + 0.1 * math.sin(a)),
                                (tx + 0.3 * math.cos(a), th + 0.032, tz + 0.3 * math.sin(a))], 0.01, normal=(0, 1, 0),
                               linha="casca2"), 0)
    # livro aberto gigante
    by = th + 0.05
    c.peca("sala", c.caixa((tx - 0.24, by - 0.01, tz), (0.50, 0.04, 0.56), "lv_verm", chanfro=0.01), 0.007)
    c.peca("sala", c.caixa((tx + 0.24, by - 0.01, tz), (0.50, 0.04, 0.56), "lv_verm", chanfro=0.01), 0.007)
    c.peca("sala", c.caixa((tx - 0.23, by + 0.025, tz), (0.46, 0.03, 0.52), "papel"), 0.004)
    c.peca("sala", c.caixa((tx + 0.23, by + 0.025, tz), (0.46, 0.03, 0.52), "papel"), 0.004)
    for r in range(6):
        for s in (-1, 1):
            c.peca("sala", c.tinta([(tx + s * 0.08, by + 0.042, tz - 0.21 + r * 0.075),
                                    (tx + s * (0.38 - 0.06 * (r % 3)), by + 0.042, tz - 0.21 + r * 0.075)], 0.012,
                                   normal=(0, 1, 0), linha="casca2"), 0)
    # páginas que viram (2 eventos)
    for k, (q0, cor) in enumerate(((36, "papel"), (150, "papel"))):
        g = c.grupo(f"pagina{k}", pivo=(tx, by + 0.045, tz))
        c.peca(g, c.caixa((tx + 0.22, by + 0.045, tz), (0.44, 0.006, 0.52), cor), 0.003)
        c.peca(g, c.tinta([(tx + 0.1, by + 0.049, tz - 0.1), (tx + 0.36, by + 0.049, tz - 0.1)], 0.012, normal=(0, 1, 0),
                          linha="casca2"), 0)
        c.chaves_multi(g, {("rot", "z"): [(0, 0), (q0, 0), (q0 + 16, 95), (q0 + 28, 178), (q0 + 29, 178), (q0 + 30, 0), (LOOP, 0)],
                           ("vis", "xyz"): [(0, 0), (q0, 1), (q0 + 29, 1), (q0 + 30, 0), (LOOP, 0)]}, interp="LINEAR")
    # tinteiro + pena escrevendo
    ix, iz = tx - 0.58, tz + 0.18
    c.peca("sala", c.cilindro((ix, th + 0.03, iz), 0.09, 0.055, "preto", r_topo=0.045, segs=10), 0.005)
    g = c.grupo("pena", pivo=(ix, th + 0.12, iz))
    c.peca(g, c.tubo([(ix, th + 0.1, iz), (ix + 0.03, th + 0.28, iz), (ix + 0.08, th + 0.45, iz)], [0.006, 0.006, 0.004],
                     segs=5, linhas="papel"), 0.003)
    c.peca(g, c.extrudar([(0, 0), (0.07, 0.13), (0.035, 0.30), (-0.04, 0.12)], 0.004, "papel",
                         origem=(ix + 0.05, th + 0.2, iz), rot=(0, 0, -12)), 0.004)
    c.oscilar_multi(g, [("rot", "z", 7, 4, 0.0), ("rot", "x", 5, 2, 0.2)])
    # xícara com vapor + vela
    cx_, cz_ = tx + 0.62, tz + 0.12
    c.peca("sala", c.cilindro((cx_, th + 0.03, cz_), 0.08, 0.055, "papel", r_topo=0.065, segs=12), 0.005)
    c.peca("sala", c.toro((cx_ + 0.075, th + 0.075, cz_), 0.025, 0.01, "papel", segs=10, segs_tubo=5, rot=(90, 0, 0)), 0.004)
    c.peca("sala", c.cilindro((cx_, th + 0.105, cz_), 0.006, 0.05, "madeira", segs=10), 0)
    L.fumaca(c, "vapor_cha", "sala", cx_, th + 0.14, cz_, lin="nuvem", n=3, altura=0.32, r=0.03, deriva=0.03)
    vx_, vz_ = tx + 0.15, tz - 0.42
    c.peca("sala", c.cilindro((vx_, th + 0.03, vz_), 0.03, 0.06, "metal", segs=10), 0.005)
    c.peca("sala", c.cilindro((vx_, th + 0.06, vz_), 0.16, 0.035, "papel", segs=10), 0.005)
    L.chama(c, "vela_mesa", "sala", vx_, th + 0.22, vz_, 0.10, "fogo", "fogo_in", ciclos=5, fase=0.3)
    # banquinho
    c.peca("sala", c.cilindro((tx - 1.0, 0, tz + 0.35), 0.24, 0.17, "madeira", r_topo=0.19, segs=10), 0.008)

    # ------------------------------------------------ pilha de livros com vela (esquerda frente)
    px, pz = -2.35, -0.7
    cores = ["lv_azul", "lv_verm", "lv_verde", "lv_roxo", "lv_laranja", "lv_azul"]
    for k in range(6):
        c.peca("sala", c.caixa((px + 0.03 * (k % 2) - 0.015, 0.045 + k * 0.085, pz), (0.42 - 0.02 * k, 0.08, 0.30),
                               cores[k], rot=(0, 7 * k - 12, 0)), 0.006, plano=True)
    c.peca("sala", c.cilindro((px, 0.52, pz), 0.14, 0.03, "papel", segs=8), 0.004)
    L.chama(c, "vela_pilha", "sala", px, 0.66, pz, 0.09, "fogo", "fogo_in", ciclos=6, fase=0.7)
    # frasco com vaga-lumes
    fx, fz = -1.75, -1.1
    c.peca("sala", c.cilindro((fx, 0, fz), 0.28, 0.10, "vidro", segs=10, tampa=False), 0.004, luz=True)
    c.peca("sala", c.cilindro((fx, 0.28, fz), 0.04, 0.11, "madeira", segs=10), 0.005)
    for k in range(3):
        L.vagalume(c, f"frasco{k}", "sala", fx, 0.13, fz, 0.05, 0.07, 0.04, k * 0.33, lin="vaga", kx=1, ky=2, kz=1,
                   tam=0.02)

    # ------------------------------------------------ relógio cuco (esquerda alto)
    kx, ky = -3.85, 2.12
    z0 = ZW + 0.05
    c.peca("sala", c.caixa((kx, ky, z0 + 0.08), (0.50, 0.46, 0.16), "madeira", chanfro=0.015), 0.009, plano=True)
    c.peca("sala", c.extrudar([(-0.30, 0), (0.30, 0), (0.0, 0.26)], 0.20, "madeira_c", origem=(kx, ky + 0.23, z0 + 0.08),
                              chanfro=0.01), 0.009)
    c.peca("sala", c.cilindro((kx, ky - 0.06, z0 + 0.165), 0.02, 0.15, "papel", eixo="z", segs=20), 0.004)
    for h in range(12):
        a = math.radians(h * 30)
        c.peca("sala", c.tinta([(kx + 0.115 * math.sin(a), ky - 0.06 + 0.115 * math.cos(a), z0 + 0.19),
                                (kx + 0.14 * math.sin(a), ky - 0.06 + 0.14 * math.cos(a), z0 + 0.19)], 0.01), 0)
    for nome, comp, larg, voltas in (("cuco_min", 0.11, 0.014, -2), ("cuco_hora", 0.075, 0.02, -1)):
        g = c.grupo(nome, pivo=(kx, ky - 0.06, z0 + 0.20))
        c.peca(g, c.caixa((kx, ky - 0.06 + comp / 2, z0 + 0.20), (larg, comp, 0.006), "preto"), 0)
        c.girar(g, "z", voltas)
    c.peca("sala", c.caixa((kx, ky + 0.16, z0 + 0.17), (0.13, 0.15, 0.02), "casca2"), 0.003)  # buraco da porta
    g = c.grupo("cuco_ave", pivo=(kx, ky + 0.16, z0 + 0.17))
    c.peca(g, c.esfera((kx, ky + 0.15, z0 + 0.17), 0.05, "lv_laranja", segs=8, aneis=5), 0.004)
    c.peca(g, c.extrudar([(0, 0), (0.04, 0.015), (0, 0.03)], 0.01, "ouro", origem=(kx, ky + 0.16, z0 + 0.22)), 0.003)
    c.chaves_multi(g, {("pos", "z"): [(0, -0.07), (120, -0.07), (126, 0.1), (146, 0.1), (152, -0.07), (LOOP, -0.07)],
                       ("rot", "x"): [(0, 0), (126, 0), (132, -8), (140, 8), (146, 0), (LOOP, 0)]}, interp="LINEAR")
    g = c.grupo("cuco_porta", pivo=(kx - 0.07, ky + 0.16, z0 + 0.19))
    c.peca(g, c.caixa((kx, ky + 0.16, z0 + 0.19), (0.14, 0.16, 0.015), "madeira_c"), 0.004)
    c.chaves(g, "rot", "y", [(0, 0), (118, 0), (124, -100), (148, -100), (154, 0), (LOOP, 0)])
    g = c.grupo("cuco_pendulo", pivo=(kx, ky - 0.22, z0 + 0.1))
    c.peca(g, c.cilindro((kx, ky - 0.62, z0 + 0.1), 0.4, 0.007, "metal", segs=4), 0)
    c.peca(g, c.cilindro((kx, ky - 0.68, z0 + 0.1), 0.03, 0.06, "ouro", eixo="z", segs=14), 0.005)
    c.oscilar(g, "rot", "z", 12, ciclos=5)
    for s, ph in ((-1, 0.0), (1, 0.5)):
        g = c.grupo(f"cuco_peso{0 if s < 0 else 1}", pivo=(kx + s * 0.17, ky - 0.2, z0 + 0.1))
        c.peca(g, c.cilindro((kx + s * 0.17, ky - 0.52, z0 + 0.1), 0.32, 0.005, "metal", segs=4), 0)
        c.peca(g, c.cilindro((kx + s * 0.17, ky - 0.66, z0 + 0.1), 0.14, 0.04, "madeira_c", r_topo=0.012, segs=8), 0.005)
        c.oscilar(g, "pos", "y", 0.03, ciclos=2, fase=ph)

    # ------------------------------------------------ ninho com filhote (galho à direita, alto)
    nx, ny, nz = 3.9, 1.55, -1.78
    c.peca("sala", c.tubo([(5.3, 1.95, -2.1), (4.7, 1.62, -1.9), (nx, ny - 0.06, nz), (3.4, ny - 0.1, nz)],
                          [0.12, 0.10, 0.09, 0.06], segs=8, linhas="casca"), 0.01)
    c.peca("sala", c.cilindro((nx, ny - 0.04, nz), 0.05, 0.36, "madeira", r_topo=0.38, segs=18), 0)
    ovos = [c.esfera((nx - 0.12, ny + 0.06, nz + 0.05), 0.065, "papel", segs=8, aneis=6, escala=(0.85, 1.1, 0.85)),
            c.esfera((nx + 0.16, ny + 0.06, nz + 0.05), 0.065, "papel", segs=8, aneis=6, escala=(0.85, 1.1, 0.85))]
    c.peca("sala", c.juntar_obs(ovos), 0.005)
    g = c.grupo("filhote", pivo=(nx, ny + 0.02, nz - 0.02))
    c.peca(g, c.esfera((nx, ny + 0.16, nz - 0.02), 0.14, "casca_l", segs=10, aneis=7), 0.008)
    for s in (-1, 1):
        c.peca(g, c.cilindro((nx + s * 0.055, ny + 0.20, nz + 0.1), 0.02, 0.05, "papel", eixo="z", segs=10), 0.003)
        c.peca(g, c.cilindro((nx + s * 0.055, ny + 0.20, nz + 0.122), 0.012, 0.025, "preto", eixo="z", segs=8), 0)
        c.peca(g, c.extrudar([(0, 0), (0.035 * s, 0.01), (0.01 * s, 0.07)], 0.02, "casca", origem=(nx + s * 0.08, ny + 0.27, nz - 0.02)), 0.004)
    c.peca(g, c.extrudar([(0, 0.02), (-0.03, -0.02), (0.03, -0.02)], 0.02, "lv_laranja", origem=(nx, ny + 0.14, nz + 0.13)), 0.003)
    c.chaves_multi(g, {("pos", "y"): [(0, -0.20), (140, -0.20), (160, 0.0), (210, 0.0), (225, -0.20), (LOOP, -0.20)],
                       ("rot", "z"): [(0, 0), (160, 0), (176, 14), (192, -14), (208, 0), (LOOP, 0)]}, interp="LINEAR")
    c.peca("sala", c.toro((nx, ny + 0.0, nz + 0.0), 0.36, 0.05, "madeira", segs=18, segs_tubo=5), 0.006)  # borda do ninho

    # ------------------------------------------------ livro voando da estante até a mesa (evento)
    g = c.grupo("livro_voa", pivo=(0.0, 0.0, 0.0))
    pts = [(-1.0, 1.28, -1.7), (-0.5, 1.7, -1.4), (0.2, 1.95, -1.3), (1.0, 1.7, -1.2), (1.8, 1.15, -1.1), (2.3, 0.64, -1.0)]
    c.peca(g, c.caixa((0, 0, 0), (0.18, 0.025, 0.24), "lv_azul"), 0.005)
    c.peca(g, c.caixa((0, 0.021, 0), (0.17, 0.016, 0.23), "papel"), 0.003)
    # asas de livro (capas) batendo: dois grupos filhos
    for s in (-1, 1):
        ga = c.grupo(f"livro_asa{0 if s < 0 else 1}", pivo=(s * 0.09, 0.0, 0.0), pai=g)
        c.peca(ga, c.caixa((s * 0.15, 0.0, 0.0), (0.12, 0.012, 0.22), "lv_azul"), 0.004)
        c.chaves(ga, "rot", "z", [(q, s * a) for q, a in ((0, 0), (70, 0), (74, 40), (78, -10), (82, 40), (86, -10), (90, 40),
                                                         (94, -10), (98, 40), (102, -10), (106, 40), (110, -10), (114, 40),
                                                         (118, 0), (LOOP, 0))], interp="LINEAR")
    tr_x, tr_y, tr_z, vis = [], [], [], []
    t0, t1 = 70, 124
    for q in range(0, LOOP + 1, 6):
        if q < t0 or q > t1:
            px_, py_, pz_ = pts[0] if q < t0 else pts[-1]
        else:
            u = (q - t0) / (t1 - t0) * (len(pts) - 1)
            i = min(int(u), len(pts) - 2)
            f = u - i
            f = f * f * (3 - 2 * f)
            px_ = lerp(pts[i][0], pts[i + 1][0], f)
            py_ = lerp(pts[i][1], pts[i + 1][1], f) + 0.04 * math.sin(q * 1.3)
            pz_ = lerp(pts[i][2], pts[i + 1][2], f)
        tr_x.append((q, px_)); tr_y.append((q, py_)); tr_z.append((q, pz_))
    c.chaves_multi(g, {("pos", "x"): tr_x, ("pos", "y"): tr_y, ("pos", "z"): tr_z,
                       ("vis", "xyz"): [(0, 0), (t0 - 2, 0), (t0, 1), (t1 + 6, 1), (t1 + 8, 0), (LOOP, 0)],
                       ("rot", "y"): [(0, 0), (t0, 0), (t1, -25), (LOOP, -25)]}, interp="LINEAR")

    # ------------------------------------------------ rolo de tapete, poeira dourada, mariposas
    tap = c.cilindro((0, 0.0, 0.0), 0.022, 1.18, "tapete", segs=28)
    c.mover(tap, escala=(1.0, 1.0, 0.62), pivo=(0, 0, 0))
    c.peca("sala", tap, 0.008)
    borda = c.toro((0, 0.024, 0.0), 1.0, 0.02, "ouro", segs=28, segs_tubo=4)
    c.mover(borda, escala=(1, 1, 0.62), pivo=(0, 0, 0))
    c.peca("sala", borda, 0)
    L.queda(c, "poeira1", "sala", 3.0, 2.6, -1.5, 3.0, 3.5, 3.5, 5, "flocos", "poeira", seed=11, tam=0.012, sway=0.3,
            ciclos_sway=1)
    L.queda(c, "poeira2", "sala", -2.2, 2.6, -1.4, 3.0, 3.5, 3.5, 5, "flocos", "poeira", seed=12, tam=0.012, sway=0.25,
            ciclos_sway=2)
    for k, (x, y) in enumerate(((-3.1, 1.65), (0.55, 1.6))):
        L.vagalume(c, f"traca{k}", "sala", x, y, -1.5, 0.28, 0.12, 0.1, k * 0.4, lin="poeira", kx=2, ky=3, kz=1, tam=0.03,
                   piscar=1)

    # ------------------------------------------------ âncoras sazonais
    c.ancora("parede", (-0.0, 2.28, ZW + 0.12), 0.5)
    c.ancora("teto", (0.0, 2.72, -1.75), 3.6)
    c.ancora("chao_e", (-1.7, 0.0, -0.3), 0.85)
    c.ancora("chao_d", (1.9, 0.0, 0.2), 0.85)
    c.ancora("mesa", (tx + 0.15, th + 0.06, tz + 0.3), 0.45)
    c.ancora("porta", (wx, wy, ZW + 0.13), 0.45)


def main():
    a = args_padrao("lazer_coruja_classico")
    c = Cena("lazer_coruja_classico", PALETA)
    construir(c)
    L.exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
