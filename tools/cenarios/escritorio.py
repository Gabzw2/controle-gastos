#!/usr/bin/env python3
"""Escritório (cenário compartilhado por todos os mascotes): onde o mascote trabalha.

Mesa com computador (gráficos animados na tela, cursor piscando, texto sendo digitado), cadeira girando de leve,
caneca com vapor, impressora soltando folha, luminária, janela com céu por período (nuvens andando de dia, sol se
pondo à tarde, lua e estrelas piscando à noite, prédios com janelas acendendo), relógio com ponteiros, estante com
livros e cofrinho que pula e solta moeda, quadro de gráfico, calendário que vira a folha, planta balançando,
luminária pendente balançando.

  /tmp/bvenv/bin/python tools/cenarios/escritorio.py -o app/src/main/assets/cenarios/escritorio.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402

PALETA = {
    "parede": tons("E9DCC0", 0.10, 0.20, 0.08),
    "lambri": tons("7FA38E", 0.16, 0.30, 0.15),
    "rodape": tons("5B4636", 0.20, 0.35, 0.15),
    "piso": tons("C0874F", 0.14, 0.28, 0.12),
    "tapete": tons("C2584B", 0.18, 0.32, 0.18),
    "madeira": tons("9A6440", 0.20, 0.36, 0.18),
    "metal": tons("8E9AA8", 0.20, 0.38, 0.35),
    "grafite": tons("3E4452", 0.20, 0.35, 0.18),
    "tela": plano("16324A"),
    "verde_luz": plano("4BE38A"),
    "amarelo_luz": plano("FFD25A"),
    "azul_luz": plano("5CC8FF"),
    "ceu_dia": plano("8CD3F5"),
    "nuvem": plano("FFFFFF"),
    "ceu_tarde": plano("F59A5B"),
    "sol": plano("FFE07A"),
    "ceu_noite": plano("1E2A5A"),
    "lua": plano("FFF6CF"),
    "predio": tons("56607A", 0.15, 0.30, 0.0),
    "cortina": tons("E7B04A", 0.18, 0.32, 0.20),
    "planta": tons("4FA35A", 0.20, 0.38, 0.22),
    "vaso": tons("D9774A", 0.18, 0.34, 0.20),
    "branco": tons("F7F4EC", 0.10, 0.22, 0.0),
    "vermelho": tons("D9443A", 0.18, 0.34, 0.22),
    "azul": tons("3F7CC4", 0.18, 0.34, 0.22),
    "ouro": tons("F2BE3A", 0.18, 0.34, 0.35),
    "rosa": tons("F29BB5", 0.14, 0.28, 0.22),
    "cafe": tons("6B3E26", 0.15, 0.30, 0.0),
    "vapor": plano("FFFFFF"),
}

ZP = -1.60   # parede do fundo
XE, XD = -3.70, 3.70  # paredes laterais


def construir(c: Cena):
    # ------------------------------------------------ sala (estática)
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.05, 0.2), (2 * XD + 0.2, 0.1, 3.8), "piso"), 0, plano=True)
    for i in range(-14, 15):  # tábuas
        x = i * 0.27
        c.peca("sala", c.tinta([(x, 0, ZP), (x, 0, 2.1)], 0.010, normal=(0, 1, 0)), 0)
    for k, z in enumerate([-1.1, -0.45, 0.2, 0.85, 1.5]):
        for i in range(-14, 14):
            x = i * 0.27 + (0.135 if k % 2 else 0)
            if (i + k) % 3 == 0:
                c.peca("sala", c.tinta([(x, 0, z), (x + 0.27, 0, z)], 0.008, normal=(0, 1, 0)), 0)
    c.peca("sala", c.caixa((0, 1.95, ZP - 0.05), (2 * XD, 3.9, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.36, ZP + 0.01), (2 * XD, 0.72, 0.06), "lambri"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.74, ZP + 0.04), (2 * XD, 0.05, 0.08), "rodape", chanfro=0.01), 0.006)
    c.peca("sala", c.caixa((0, 0.06, ZP + 0.06), (2 * XD, 0.12, 0.08), "rodape", chanfro=0.01), 0.006)
    for i in range(-13, 14):
        x = i * 0.55
        c.peca("sala", c.tinta([(x, 0.14, ZP + 0.045), (x, 0.70, ZP + 0.045)], 0.010), 0)
    for x, s in ((XE, 1), (XD, -1)):
        c.peca("sala", c.caixa((x - 0.05 * s, 1.95, 0.0), (0.1, 3.9, 3.4), "parede"), 0, plano=True)
        c.peca("sala", c.caixa((x + 0.02 * s, 0.36, 0.0), (0.04, 0.72, 3.4), "lambri"), 0, plano=True)
        c.peca("sala", c.caixa((x + 0.03 * s, 0.74, 0.0), (0.06, 0.05, 3.4), "rodape"), 0.005)
    tap = c.cilindro((0, 0.0, 0.05), 0.02, 1.05, "tapete", segs=40)
    c.mover(tap, escala=(1.0, 1.0, 0.62), pivo=(0, 0, 0.05))
    c.peca("sala", tap, 0.008)
    borda = c.toro((0, 0.022, 0.05), 0.86, 0.02, "ouro", segs=40, segs_tubo=4)
    c.mover(borda, escala=(1, 1, 0.62), pivo=(0, 0, 0.05))
    c.peca("sala", borda, 0)

    # ------------------------------------------------ janela com céu por período
    jx, jy, jw, jh = -1.75, 1.72, 1.55, 1.15
    zj = ZP + 0.02
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((jx, jy, zj), (jw, jh, 0.02), ceu), 0, luz=True)
        xs = [-0.74, -0.52, -0.33, -0.12, 0.10, 0.30, 0.52, 0.70]
        hs = [0.38, 0.55, 0.30, 0.62, 0.42, 0.50, 0.33, 0.45]
        for x, h in zip(xs, hs):
            c.peca(g, c.caixa((jx + x, jy - jh / 2 + h / 2, zj + 0.015), (0.19, h, 0.01), "predio"), 0, luz=True)
    c.peca("ceu_dia", c.cilindro((jx + 0.48, jy + 0.30, zj + 0.012), 0.005, 0.13, "sol", eixo="z", segs=20), 0, luz=True)
    for k, (y, esc) in enumerate(((0.32, 1.0), (0.12, 0.75), (0.40, 0.6))):
        g = c.grupo(f"nuvem{k}", pivo=(jx, jy + y, zj + 0.02), pai="ceu_dia")
        bolas = [c.esfera((jx + dx * esc, jy + y + dy * esc, zj + 0.03), r * esc, "nuvem", segs=10, aneis=6,
                          escala=(1, 1, 0.15)) for dx, dy, r in ((0, 0, 0.09), (0.09, 0.02, 0.07), (-0.09, 0.0, 0.065),
                                                                 (0.04, 0.05, 0.07))]
        c.peca(g, c.juntar_obs(bolas), 0, luz=True)
        # atravessa a janela (a moldura esconde a entrada/saída)
        ini, fim = -jw / 2 + 0.12, jw / 2 - 0.12
        fase = (k * 0.37) % 1.0
        q0 = int(LOOP * (1 - fase))
        xa = lerp(ini, fim, fase)
        trilha = [(0, xa), (q0 - 1, fim), (q0, ini), (LOOP, xa)] if 0 < q0 < LOOP else [(0, ini), (LOOP, fim)]
        vis = [(0, 1), (q0 - 2, 0), (q0 + 2, 1), (LOOP, 1)] if 0 < q0 < LOOP else [(0, 1), (LOOP, 1)]
        c.chaves_multi(g, {("pos", "x"): trilha}, interp="LINEAR")
    g = c.grupo("sol_tarde", pivo=(jx + 0.25, jy - 0.05, zj + 0.008), pai="ceu_tarde")
    c.peca(g, c.cilindro((jx + 0.25, jy - 0.05, zj + 0.008), 0.004, 0.22, "sol", eixo="z", segs=24), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.06, ciclos=1)
    c.peca("ceu_noite", c.cilindro((jx - 0.45, jy + 0.33, zj + 0.012), 0.005, 0.12, "lua", eixo="z", segs=20), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((jx - 0.40, jy + 0.36, zj + 0.016), 0.005, 0.10, "ceu_noite", eixo="z", segs=20), 0,
           luz=True)
    estrelas = [(-0.2, 0.42), (0.05, 0.30), (0.28, 0.45), (0.55, 0.36), (0.66, 0.15), (-0.62, 0.05), (0.40, 0.20)]
    for k, (x, y) in enumerate(estrelas):
        g = c.grupo(f"estrela{k}", pivo=(jx + x, jy + y, zj + 0.02), pai="ceu_noite")
        s = 0.022
        c.peca(g, c.poligonos([[(jx + x - s, jy + y, zj + 0.02), (jx + x, jy + y - s, zj + 0.02),
                                 (jx + x + s, jy + y, zj + 0.02), (jx + x, jy + y + s, zj + 0.02)]], "lua"), 0, luz=True)
        c.oscilar(g, "esc", "xyz", 0.45, ciclos=[1, 2, 3, 2, 1, 3, 2][k], fase=k * 0.13)
    for k, (x, h) in enumerate(zip([-0.74, -0.52, -0.12, 0.10, 0.30, 0.70], [0.38, 0.55, 0.62, 0.42, 0.50, 0.45])):
        for j in range(int(h / 0.13)):
            yy = jy - jh / 2 + 0.08 + j * 0.12
            g = c.grupo(f"janela_pred{k}_{j}", pivo=(jx + x, yy, zj + 0.03), pai="ceu_noite")
            for dx in (-0.045, 0.045):
                c.peca(g, c.caixa((jx + x + dx, yy, zj + 0.03), (0.04, 0.05, 0.005), "amarelo_luz"), 0, luz=True)
            if (k + j) % 3 == 0:
                a = 10 + (37 * k + 53 * j) % 150
                c.piscar(g, [(0, a), (a + 60, LOOP)])
    mold = []
    t = 0.07
    for (cx, cy, w, h) in ((jx, jy + jh / 2 + t / 2, jw + 2 * t, t), (jx, jy - jh / 2 - t / 2, jw + 2 * t, t),
                           (jx - jw / 2 - t / 2, jy, t, jh), (jx + jw / 2 + t / 2, jy, t, jh),
                           (jx, jy, 0.04, jh), (jx, jy, jw, 0.04)):
        mold.append(c.caixa((cx, cy, ZP + 0.05), (w, h, 0.07), "branco", chanfro=0.012))
    c.peca("sala", c.juntar_obs(mold), 0.010, plano=True)
    c.peca("sala", c.caixa((jx, jy - jh / 2 - 0.10, ZP + 0.13), (jw + 0.3, 0.06, 0.24), "branco", chanfro=0.015), 0.010)
    c.peca("sala", c.cilindro((jx + 0.5, jy - jh / 2 - 0.07, ZP + 0.14), 0.12, 0.06, "vaso", r_topo=0.075), 0.007)
    cac = c.tubo([(jx + 0.5, jy - jh / 2 + 0.04, ZP + 0.14), (jx + 0.5, jy - jh / 2 + 0.16, ZP + 0.14),
                  (jx + 0.5, jy - jh / 2 + 0.21, ZP + 0.14)], [0.045, 0.04, 0.01], segs=10, linhas="planta")
    c.peca("sala", c.subdiv(cac), 0.007)
    for lado in (-1, 1):
        px_ = jx + lado * (jw / 2 + 0.16)
        g = c.grupo(f"cortina{'e' if lado < 0 else 'd'}", pivo=(px_, jy + jh / 2 + 0.16, ZP + 0.16))

        def ond(s, t, px_=px_, lado=lado):
            x = px_ + (s - 0.5) * 0.36
            z = ZP + 0.16 + 0.035 * math.sin(s * 5 * math.pi)
            y = jy + jh / 2 + 0.16 - t * (jh + 0.42)
            return (x + lado * 0.04 * t * t, y, z)
        cort = c.folha(ond, 16, 6, "cortina")
        c.peca(g, c.solidify(cort, 0.02), 0.008)
        c.oscilar_multi(g, [("rot", "z", 2.0 * lado, 1, 0.0), ("rot", "x", 2.5, 2, 0.25)])
    c.peca("sala", c.cilindro((jx - jw / 2 - 0.42, jy + jh / 2 + 0.18, ZP + 0.17), jw + 0.84, 0.02, "madeira", eixo="x",
                              segs=8), 0.006)
    for x in (jx - jw / 2 - 0.44, jx + jw / 2 + 0.44):
        c.peca("sala", c.esfera((x, jy + jh / 2 + 0.18, ZP + 0.17), 0.04, "ouro", segs=10, aneis=6), 0.006)

    # ------------------------------------------------ relógio de parede (ponteiros animados)
    rx, ry, rz = 0.30, 2.36, ZP + 0.06
    c.peca("sala", c.cilindro((rx, ry, rz - 0.04), 0.06, 0.30, "madeira", eixo="z", segs=32), 0.012)
    c.peca("sala", c.cilindro((rx, ry, rz + 0.02), 0.01, 0.26, "branco", eixo="z", segs=32), 0)
    for h in range(12):
        a = math.radians(h * 30)
        r0, r1 = (0.19, 0.235) if h % 3 else (0.17, 0.235)
        c.peca("sala", c.tinta([(rx + r0 * math.sin(a), ry + r0 * math.cos(a), rz + 0.03),
                                (rx + r1 * math.sin(a), ry + r1 * math.cos(a), rz + 0.03)],
                               0.018 if h % 3 == 0 else 0.010), 0)
    for nome, comp, larg, voltas, z in (("ponteiro_hora", 0.13, 0.030, -1, 0.045), ("ponteiro_min", 0.20, 0.020, -4, 0.055),
                                         ("ponteiro_seg", 0.21, 0.008, -10, 0.065)):
        g = c.grupo(nome, pivo=(rx, ry, rz + z))
        lin = "vermelho" if nome.endswith("seg") else "grafite"
        c.peca(g, c.caixa((rx, ry + comp / 2 - 0.03, rz + z), (larg, comp, 0.008), lin), 0)
        c.girar(g, "z", voltas)
    c.peca("sala", c.cilindro((rx, ry, rz + 0.07), 0.012, 0.022, "ouro", eixo="z", segs=12), 0)

    # ------------------------------------------------ estante (livros, cofrinho, troféu)
    ex, ew = -3.05, 0.95
    est = []
    for y in (0.0, 0.62, 1.22, 1.80):
        est.append(c.caixa((ex, y + 0.03, ZP + 0.24), (ew, 0.06, 0.42), "madeira", chanfro=0.01))
    for x in (ex - ew / 2, ex + ew / 2):
        est.append(c.caixa((x, 0.93, ZP + 0.24), (0.06, 1.86, 0.42), "madeira", chanfro=0.01))
    est.append(c.caixa((ex, 0.93, ZP + 0.04), (ew, 1.86, 0.03), "rodape"))
    c.peca("sala", c.juntar_obs(est), 0.010, plano=True)
    cores = ["vermelho", "azul", "ouro", "lambri", "rosa", "grafite", "vaso"]
    i = 0
    for y0, x0, x1 in ((0.06, ex - 0.43, ex + 0.05), (0.68, ex - 0.43, ex + 0.40), (1.28, ex - 0.02, ex + 0.40)):
        x = x0
        while x < x1:
            w = 0.055 + 0.03 * ((i * 7) % 3) / 2
            h = 0.36 + 0.12 * ((i * 5) % 4) / 3
            incl = 0 if (i % 6) != 5 else 14
            b = c.caixa((x + w / 2, y0 + h / 2, ZP + 0.26), (w, h, 0.30), cores[i % len(cores)], chanfro=0.008,
                        rot=(0, 0, -incl))
            c.peca("sala", b, 0.006, plano=True)
            c.peca("sala", c.tinta([(x + 0.01, y0 + h * 0.75, ZP + 0.411), (x + w - 0.01, y0 + h * 0.75, ZP + 0.411)],
                                   0.012, linha="ouro", afasta=0.003), 0)
            x += w + 0.008
            i += 1
    g = c.grupo("cofrinho", pivo=(ex + 0.26, 0.06, ZP + 0.26))
    porco = [c.esfera((ex + 0.26, 0.22, ZP + 0.26), 0.15, "rosa", segs=16, aneis=10, escala=(1.15, 0.95, 0.9))]
    porco.append(c.cilindro((ex + 0.26 + 0.16, 0.22, ZP + 0.26), 0.05, 0.05, "rosa", eixo="x", segs=12))
    for dx in (-0.09, 0.09):
        for dz in (-0.07, 0.07):
            porco.append(c.cilindro((ex + 0.26 + dx, 0.06, ZP + 0.26 + dz), 0.05, 0.03, "rosa", segs=8))
    porco.append(c.extrudar([(0, 0), (0.05, 0), (0.02, 0.06)], 0.02, "rosa", origem=(ex + 0.30, 0.34, ZP + 0.30)))
    c.peca(g, c.juntar_obs(porco), 0.008)
    c.peca(g, c.caixa((ex + 0.24, 0.37, ZP + 0.26), (0.08, 0.012, 0.03), "preto"), 0)
    c.peca(g, c.esfera((ex + 0.36, 0.27, ZP + 0.37), 0.014, "preto", segs=8, aneis=4), 0)
    c.chaves_multi(g, {("pos", "y"): [(0, 0), (150, 0), (158, 0.07), (166, 0), (172, 0.03), (178, 0), (LOOP, 0)],
                       ("rot", "z"): [(0, 0), (150, 0), (158, -8), (166, 4), (178, 0), (LOOP, 0)]})
    g = c.grupo("moeda_pulo", pivo=(ex + 0.24, 0.38, ZP + 0.26))
    c.peca(g, c.cilindro((ex + 0.24, 0.38, ZP + 0.25), 0.02, 0.045, "ouro", eixo="z", segs=14), 0.005)
    c.chaves_multi(g, {("pos", "y"): [(0, -0.05), (154, -0.05), (166, 0.25), (180, -0.05), (LOOP, -0.05)],
                       ("rot", "y"): [(0, 0), (154, 0), (180, 720), (LOOP, 720)],
                       ("vis", "xyz"): [(0, 0), (154, 1), (180, 0), (LOOP, 0)]}, interp="LINEAR")
    tro = [c.cilindro((ex - 0.25, 1.28, ZP + 0.26), 0.06, 0.10, "madeira", segs=12),
           c.cilindro((ex - 0.25, 1.34, ZP + 0.26), 0.10, 0.02, "ouro", segs=10),
           c.cilindro((ex - 0.25, 1.44, ZP + 0.26), 0.16, 0.05, "ouro", r_topo=0.11, segs=16)]
    c.peca("sala", c.juntar_obs(tro), 0.008)
    for lado in (-1, 1):
        c.peca("sala", c.toro((ex - 0.25 + lado * 0.11, 1.53, ZP + 0.26), 0.045, 0.012, "ouro", segs=12, segs_tubo=6,
                              rot=(90, 0, 0)), 0.004)
    c.peca("sala", c.cilindro((ex + 0.25, 1.86, ZP + 0.26), 0.16, 0.10, "vaso", r_topo=0.12, segs=14), 0.008)
    g = c.grupo("hera", pivo=(ex + 0.25, 2.0, ZP + 0.30))
    for k in range(5):
        ang = -40 + k * 22
        cam = [(ex + 0.25 + math.sin(math.radians(ang)) * 0.22 * t, 2.0 - 0.32 * t * t * (1 + k % 2),
                ZP + 0.34 + 0.08 * t) for t in (0, 0.33, 0.66, 1.0)]
        c.peca(g, c.tubo(cam, 0.008, segs=5, linhas="planta"), 0)
        for j in (1, 2, 3):
            c.peca(g, c.esfera(cam[j], 0.045, "planta", segs=8, aneis=5, escala=(1, 0.7, 0.4)), 0.005)
    c.oscilar(g, "rot", "z", 3.0, ciclos=2)

    # ------------------------------------------------ quadro de gráfico e calendário
    qx, qy = 1.55, 2.08
    c.peca("sala", c.caixa((qx, qy, ZP + 0.03), (0.95, 0.66, 0.05), "madeira", chanfro=0.012), 0.010)
    c.peca("sala", c.caixa((qx, qy, ZP + 0.058), (0.83, 0.54, 0.01), "branco"), 0)
    pts = [(qx - 0.34, qy - 0.18), (qx - 0.16, qy - 0.06), (qx - 0.02, qy - 0.12), (qx + 0.14, qy + 0.04),
           (qx + 0.32, qy + 0.18)]
    c.peca("sala", c.tinta([(x, y, ZP + 0.065) for x, y in pts], 0.03, linha="lambri"), 0)
    c.peca("sala", c.extrudar([(0, 0.05), (-0.05, -0.02), (0.05, -0.02)], 0.01, "lambri",
                              origem=(qx + 0.33, qy + 0.19, ZP + 0.068), rot=(0, 0, -40)), 0)
    for k, h in enumerate((0.10, 0.16, 0.22, 0.30)):
        c.peca("sala", c.caixa((qx - 0.30 + k * 0.08, qy - 0.25 + h / 2, ZP + 0.064), (0.05, h, 0.006),
                               ["azul", "ouro", "vermelho", "lambri"][k]), 0)
    cx, cy = 0.95, 1.30
    c.peca("sala", c.caixa((cx, cy, ZP + 0.03), (0.38, 0.46, 0.02), "branco"), 0.007, plano=True)
    c.peca("sala", c.caixa((cx, cy + 0.17, ZP + 0.045), (0.38, 0.12, 0.01), "vermelho"), 0)
    for r in range(4):
        for k in range(5):
            c.peca("sala", c.caixa((cx - 0.14 + k * 0.07, cy + 0.04 - r * 0.07, ZP + 0.045), (0.04, 0.035, 0.004),
                                   "vermelho" if (r, k) == (2, 3) else "grafite"), 0)
    c.peca("sala", c.cilindro((cx, cy + 0.26, ZP + 0.04), 0.01, 0.025, "grafite", eixo="z", segs=8), 0)
    g = c.grupo("calendario_folha", pivo=(cx, cy + 0.23, ZP + 0.055))
    c.peca(g, c.caixa((cx, cy + 0.03, ZP + 0.055), (0.36, 0.40, 0.004), "branco"), 0.004)
    c.peca(g, c.caixa((cx, cy + 0.03, ZP + 0.058), (0.10, 0.12, 0.002), "grafite"), 0)
    c.chaves_multi(g, {("rot", "x"): [(0, 0), (200, 0), (214, -170), (222, -170), (LOOP, 0)],
                       ("vis", "xyz"): [(0, 1), (222, 0), (232, 1), (LOOP, 1)]}, interp="LINEAR")

    # ------------------------------------------------ porta (à direita, ao fundo)
    px = 3.15
    c.peca("sala", c.caixa((px, 1.0, ZP + 0.03), (0.98, 2.0, 0.05), "madeira", chanfro=0.01), 0.010, plano=True)
    for y0, y1 in ((0.15, 0.85), (1.05, 1.85)):
        c.peca("sala", c.tinta([(px - 0.33, y0, ZP + 0.056), (px + 0.33, y0, ZP + 0.056), (px + 0.33, y1, ZP + 0.056),
                                (px - 0.33, y1, ZP + 0.056)], 0.014, fechado=True), 0)
    c.peca("sala", c.esfera((px - 0.38, 0.98, ZP + 0.09), 0.04, "ouro", segs=10, aneis=6), 0.005)
    bat = [c.caixa((px, 2.04, ZP + 0.06), (1.12, 0.08, 0.08), "branco", chanfro=0.01),
           c.caixa((px - 0.53, 1.0, ZP + 0.06), (0.07, 2.0, 0.08), "branco"),
           c.caixa((px + 0.53, 1.0, ZP + 0.06), (0.07, 2.0, 0.08), "branco")]
    c.peca("sala", c.juntar_obs(bat), 0.008, plano=True)

    # ------------------------------------------------ mesa com computador (à direita)
    mx, mz, mh = 1.85, -0.55, 0.58
    c.peca("sala", c.caixa((mx, mh - 0.03, mz), (1.55, 0.06, 0.78), "madeira", chanfro=0.015), 0.012, plano=True)
    c.peca("sala", c.caixa((mx + 0.52, (mh - 0.06) / 2, mz), (0.48, mh - 0.06, 0.70), "madeira", chanfro=0.01), 0.010,
           plano=True)
    for k in range(3):
        y = 0.10 + k * 0.165
        c.peca("sala", c.tinta([(mx + 0.29, y + 0.075, mz + 0.351), (mx + 0.75, y + 0.075, mz + 0.351)], 0.010), 0)
        c.peca("sala", c.caixa((mx + 0.52, y, mz + 0.37), (0.10, 0.025, 0.03), "ouro", chanfro=0.006), 0.004)
    c.peca("sala", c.caixa((mx - 0.72, (mh - 0.06) / 2, mz), (0.07, mh - 0.06, 0.70), "madeira"), 0.008, plano=True)
    sx, sy, sz = mx - 0.15, mh + 0.38, mz - 0.18
    c.peca("sala", c.caixa((sx, mh + 0.01, sz), (0.30, 0.02, 0.20), "grafite", chanfro=0.008), 0.006)
    c.peca("sala", c.caixa((sx, mh + 0.12, sz - 0.02), (0.07, 0.22, 0.04), "grafite"), 0.006)
    c.peca("sala", c.caixa((sx, sy, sz), (0.86, 0.54, 0.05), "grafite", chanfro=0.02), 0.012)
    tz = sz + 0.03
    c.peca("sala", c.caixa((sx, sy, tz), (0.78, 0.46, 0.006), "tela"), 0, luz=True)
    c.peca("sala", c.caixa((sx, sy + 0.20, tz + 0.004), (0.76, 0.05, 0.004), "azul_luz"), 0, luz=True)
    for k in range(3):
        c.peca("sala", c.cilindro((sx - 0.34 + k * 0.035, sy + 0.20, tz + 0.006), 0.002, 0.011,
                                  ["vermelho", "ouro", "verde_luz"][k], eixo="z", segs=8), 0, luz=True)
    for k, h in enumerate([0.12, 0.20, 0.15, 0.26, 0.30]):
        bx = sx - 0.30 + k * 0.075
        base_y = sy - 0.18
        g = c.grupo(f"barra{k}", pivo=(bx, base_y, tz + 0.006))
        c.peca(g, c.caixa((bx, base_y + h / 2, tz + 0.006), (0.05, h, 0.004),
                          "verde_luz" if k % 2 == 0 else "amarelo_luz"), 0, luz=True)
        q0 = 12 + k * 14
        c.chaves(g, "esc", "y", [(0, 0.05), (q0, 0.05), (q0 + 14, 1.08), (q0 + 20, 1.0), (200, 1.0), (215, 0.05),
                                 (LOOP, 0.05)])
    lpts = [(sx + 0.08, sy - 0.12), (sx + 0.15, sy - 0.04), (sx + 0.21, sy - 0.08), (sx + 0.28, sy + 0.05),
            (sx + 0.34, sy + 0.10)]
    c.peca("sala", c.tinta([(x, y, tz + 0.004) for x, y in lpts], 0.012, linha="azul_luz", afasta=0.002), 0, luz=True)
    g = c.grupo("ponto_saldo", pivo=(sx + 0.34, sy + 0.10, tz + 0.008))
    c.peca(g, c.cilindro((sx + 0.34, sy + 0.10, tz + 0.006), 0.003, 0.018, "amarelo_luz", eixo="z", segs=10), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.35, ciclos=5)
    g = c.grupo("cursor", pivo=(sx + 0.05, sy + 0.12, tz + 0.008))
    c.peca(g, c.caixa((sx + 0.05, sy + 0.12, tz + 0.008), (0.012, 0.05, 0.003), "verde_luz"), 0, luz=True)
    c.piscar(g, [(a, a + 12) for a in range(0, LOOP, 24)])
    for k in range(4):
        w = [0.30, 0.22, 0.26, 0.16][k]
        y = sy + 0.12 - k * 0.04
        g = c.grupo(f"texto{k}", pivo=(sx - 0.33, y, tz + 0.006))
        c.peca(g, c.caixa((sx - 0.33 + w / 2, y, tz + 0.006), (w, 0.015, 0.003), "nuvem"), 0, luz=True)
        if k:
            q0 = 40 * k
            c.chaves(g, "esc", "x", [(0, 0.02), (q0, 0.02), (q0 + 30, 1.0), (225, 1.0), (232, 0.02), (LOOP, 0.02)],
                     interp="LINEAR")
    c.peca("sala", c.caixa((sx, mh + 0.015, mz + 0.18), (0.56, 0.03, 0.18), "branco", chanfro=0.01), 0.006, plano=True)
    for r in range(3):
        for k in range(10):
            c.peca("sala", c.caixa((sx - 0.24 + k * 0.053, mh + 0.034, mz + 0.12 + r * 0.05), (0.04, 0.01, 0.035),
                                   "metal"), 0)
    g = c.grupo("mouse", pivo=(sx + 0.42, mh, mz + 0.20))
    c.peca(g, c.esfera((sx + 0.42, mh + 0.02, mz + 0.20), 0.05, "branco", segs=12, aneis=6, escala=(0.8, 0.45, 1.1)),
           0.005)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (40, 0.03), (60, -0.02), (100, 0.01), (150, 0.04), (190, -0.01),
                                       (LOOP, 0)],
                       ("pos", "z"): [(0, 0), (40, -0.02), (60, 0.02), (100, 0.0), (150, 0.02), (190, -0.02),
                                      (LOOP, 0)]})
    kx, kz = mx + 0.48, mz + 0.05
    c.peca("sala", c.cilindro((kx, mh, kz), 0.14, 0.065, "vermelho", segs=16), 0.007)
    c.peca("sala", c.cilindro((kx, mh + 0.125, kz), 0.012, 0.055, "cafe", segs=16), 0)
    c.peca("sala", c.toro((kx + 0.075, mh + 0.07, kz), 0.035, 0.012, "vermelho", segs=12, segs_tubo=6, rot=(90, 0, 0)),
           0.005)
    for k in range(3):
        g = c.grupo(f"vapor{k}", pivo=(kx, mh + 0.17, kz))
        c.peca(g, c.esfera((kx, mh + 0.17, kz), 0.035, "vapor", segs=10, aneis=6), 0, luz=True)
        off = k * 80
        trilhas = {("pos", "y"): [], ("pos", "x"): [], ("esc", "xyz"): []}
        for q in range(0, LOOP + 1, 10):
            fase = ((q + off) % 240) / 240.0
            trilhas[("pos", "y")].append((q, 0.42 * fase))
            trilhas[("pos", "x")].append((q, 0.04 * math.sin(fase * 2 * math.pi * 2)))
            trilhas[("esc", "xyz")].append((q, max(0.02, math.sin(math.pi * fase) * 1.25)))
        c.chaves_multi(g, trilhas, interp="LINEAR")
    lx = mx - 0.66
    c.peca("sala", c.cilindro((lx, mh, mz - 0.20), 0.03, 0.09, "ouro", segs=14), 0.006)
    c.peca("sala", c.tubo([(lx, mh + 0.03, mz - 0.20), (lx - 0.02, mh + 0.30, mz - 0.24), (lx - 0.10, mh + 0.42, mz - 0.10)],
                          0.012, segs=6, linhas="ouro"), 0.004)
    cup = c.cilindro((lx - 0.10, mh + 0.43, mz - 0.10), 0.12, 0.05, "ouro", r_topo=0.11, segs=14,
                     eixo=(-0.30, -1, 0.25), tampa=False)
    c.peca("sala", c.solidify(cup, 0.008), 0.006)
    c.peca("sala", c.esfera((lx - 0.14, mh + 0.32, mz - 0.07), 0.035, "amarelo_luz", segs=8, aneis=6), 0, luz=True)
    for k in range(4):
        c.peca("sala", c.caixa((mx + 0.18, mh + 0.005 + k * 0.006, mz + 0.22), (0.22, 0.006, 0.28), "branco",
                               rot=(0, 6 * k - 8, 0)), 0.003)
    c.peca("sala", c.caixa((mx - 0.50, mh + 0.015, mz + 0.22), (0.14, 0.03, 0.20), "grafite", chanfro=0.008,
                           rot=(0, 12, 0)), 0.005)
    c.peca("sala", c.caixa((mx - 0.50, mh + 0.032, mz + 0.18), (0.10, 0.006, 0.05), "verde_luz", rot=(0, 12, 0)), 0,
           luz=True)
    chx, chz = mx - 0.20, mz + 0.62
    g = c.grupo("cadeira", pivo=(chx, 0.0, chz))
    c.peca("sala", c.cilindro((chx, 0.05, chz), 0.25, 0.03, "grafite", segs=10), 0.005)
    for k in range(5):
        a = 2 * math.pi * k / 5
        c.peca("sala", c.caixa((chx + 0.13 * math.sin(a), 0.05, chz + 0.13 * math.cos(a)), (0.05, 0.035, 0.26), "grafite",
                               rot=(0, math.degrees(a), 0)), 0.005)
        c.peca("sala", c.esfera((chx + 0.25 * math.sin(a), 0.03, chz + 0.25 * math.cos(a)), 0.03, "preto", segs=8,
                                aneis=5), 0)
    c.peca(g, c.caixa((chx, 0.33, chz), (0.46, 0.08, 0.44), "azul", chanfro=0.03, seg=2), 0.008)
    c.peca(g, c.caixa((chx, 0.62, chz + 0.20), (0.44, 0.46, 0.07), "azul", chanfro=0.03, seg=2, rot=(-8, 0, 0)), 0.008)
    c.peca(g, c.caixa((chx, 0.45, chz + 0.22), (0.06, 0.18, 0.04), "grafite"), 0.004)
    c.oscilar(g, "rot", "y", 10, ciclos=1)
    ix, iz = 2.95, -0.95
    c.peca("sala", c.caixa((ix, 0.22, iz), (0.62, 0.44, 0.50), "branco", chanfro=0.015), 0.010, plano=True)
    c.peca("sala", c.caixa((ix, 0.46, iz - 0.02), (0.58, 0.06, 0.44), "metal", chanfro=0.01), 0.008, plano=True)
    c.peca("sala", c.caixa((ix + 0.20, 0.36, iz + 0.252), (0.08, 0.03, 0.004), "verde_luz"), 0, luz=True)
    c.peca("sala", c.caixa((ix, 0.30, iz + 0.25), (0.40, 0.03, 0.01), "grafite"), 0)
    g = c.grupo("folha_impressa", pivo=(ix, 0.30, iz + 0.24))
    c.peca(g, c.caixa((ix, 0.30, iz + 0.10), (0.34, 0.005, 0.30), "branco"), 0.003)
    c.chaves_multi(g, {("pos", "z"): [(0, -0.28), (60, -0.28), (110, 0.0), (190, 0.0), (LOOP, -0.28)],
                       ("rot", "x"): [(0, 0), (110, 0), (130, 12), (180, 12), (LOOP, 0)],
                       ("vis", "xyz"): [(0, 0), (60, 1), (190, 0), (LOOP, 0)]}, interp="LINEAR")
    g = c.grupo("luz_impressora", pivo=(ix - 0.20, 0.36, iz + 0.252))
    c.peca(g, c.caixa((ix - 0.20, 0.36, iz + 0.252), (0.04, 0.03, 0.004), "amarelo_luz"), 0, luz=True)
    c.piscar(g, [(a, a + 6) for a in range(60, 110, 12)])

    # ------------------------------------------------ planta grande (esquerda, frente) balançando
    vx, vz = -2.55, 0.65
    c.peca("sala", c.cilindro((vx, 0.0, vz), 0.36, 0.22, "vaso", r_topo=0.27, segs=18), 0.012)
    c.peca("sala", c.toro((vx, 0.36, vz), 0.27, 0.03, "vaso", segs=18, segs_tubo=6), 0.006)
    c.peca("sala", c.cilindro((vx, 0.34, vz), 0.02, 0.25, "cafe", segs=18), 0)
    g = c.grupo("planta", pivo=(vx, 0.36, vz))
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        comp = 0.55 + 0.25 * ((k * 3) % 4) / 3
        caule = [(vx, 0.36, vz), (vx + 0.12 * comp * math.cos(a), 0.36 + 0.6 * comp, vz + 0.12 * comp * math.sin(a)),
                 (vx + 0.35 * comp * math.cos(a), 0.36 + 0.9 * comp, vz + 0.35 * comp * math.sin(a))]
        c.peca(g, c.tubo(caule, 0.012, segs=5, linhas="planta"), 0.004)
        tip = caule[-1]

        def folha_fn(s, t, tip=tip, a=a, comp=comp):
            L = 0.32 * comp
            w = 0.14 * comp * math.sin(math.pi * t)
            perp = (-math.sin(a), 0, math.cos(a))
            x = tip[0] + math.cos(a) * L * t + perp[0] * w * (s - 0.5) * 2
            y = tip[1] + 0.05 * math.sin(math.pi * t) - 0.12 * t * t - 0.03 * abs(s - 0.5) * 2
            z = tip[2] + math.sin(a) * L * t + perp[2] * w * (s - 0.5) * 2
            return (x, y, z)
        c.peca(g, c.solidify(c.folha(folha_fn, 4, 6, "planta"), 0.012), 0.006)
    c.oscilar_multi(g, [("rot", "z", 2.5, 1, 0.0), ("rot", "x", 1.5, 2, 0.3)])

    # ------------------------------------------------ luminária pendente (balança)
    px_p, pz_p = -0.80, -1.05
    g = c.grupo("pendente", pivo=(px_p, 3.2, pz_p))
    c.peca(g, c.cilindro((px_p, 2.32, pz_p), 0.9, 0.008, "grafite", segs=5), 0)
    cup = c.cilindro((px_p, 2.12, pz_p), 0.20, 0.22, "lambri", r_topo=0.05, segs=20, tampa=False)
    c.peca(g, c.solidify(cup, 0.012), 0.010)
    c.peca(g, c.esfera((px_p, 2.13, pz_p), 0.06, "amarelo_luz", segs=10, aneis=6), 0, luz=True)
    c.oscilar(g, "rot", "z", 2.2, ciclos=2)

    # ------------------------------------------------ âncoras de decoração sazonal
    c.ancora("parede", (jx, 2.68, ZP + 0.06), 0.55)
    c.ancora("teto", (0.0, 2.80, ZP + 0.25), 3.4)
    c.ancora("chao_e", (-1.55, 0.0, -0.95), 0.85)
    c.ancora("chao_d", (3.05, 0.0, 0.35), 0.85)
    c.ancora("mesa", (mx + 0.25, mh, mz - 0.18), 0.45)
    c.ancora("porta", (px, 1.45, ZP + 0.07), 0.45)


def main():
    a = args_padrao("escritorio")
    c = Cena("escritorio", PALETA)
    construir(c)
    c.exportar(a.saida)


if __name__ == "__main__":
    main()
