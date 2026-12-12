#!/usr/bin/env python3
"""Lazer do Pinguim Nerd: QUARTO GAMER / LABORATÓRIO.

Setup com 3 monitores (código rolando, gráfico de barras com conquista que desce, chuva de dados), luzes RGB correndo
em fitas e hexágonos, PC com ventoinhas girando, teclado piscando, cadeira gamer, estante de quadrinhos com foguete
de brinquedo que decola (evento), telescópio na janela com estrela cadente (evento), robozinho patrulhando, tubo de
ensaio borbulhando, pôster de átomo com elétrons, neon piscando, caneca fumegando. Janela com céu por período.

  /tmp/bvenv/bin/python tools/cenarios/lazer_pinguim_nerd.py -o /tmp/cenarios/lazer_pinguim_nerd.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, plano, tons  # noqa: E402
from _pinguim_comum import estrela4, serie_sawtooth  # noqa: E402

PALETA = {
    "parede": tons("4B4F94", 0.14, 0.28, 0.10),
    "parede2": tons("34386F", 0.16, 0.30, 0.10),
    "piso": tons("46406E", 0.14, 0.28, 0.08),
    "tapete": tons("6A3FA0", 0.18, 0.34, 0.2),
    "hex": tons("2B2E5E", 0.16, 0.30, 0.18),
    "mesa": tons("3B3F58", 0.20, 0.36, 0.25),
    "metal": tons("9AA6B8", 0.20, 0.38, 0.35),
    "grafite": tons("2A2C3A", 0.20, 0.36, 0.25),
    "branco": tons("F2F2EE", 0.12, 0.26, 0.0),
    "madeira": tons("8A6048", 0.20, 0.36, 0.18),
    "cadeira": tons("D9443A", 0.20, 0.36, 0.25),
    "azul": tons("3F7CC4", 0.18, 0.34, 0.22),
    "laranja": tons("F58A2B", 0.18, 0.34, 0.25),
    "poster": tons("1C2A66", 0.16, 0.30, 0.15),
    "vidro": tons("BDEBFF", 0.15, 0.30, 0.3),
    "tela": plano("10223A"),
    "verde_luz": plano("4BE38A"), "ciano_luz": plano("5CE0FF"), "magenta_luz": plano("FF4FD8"),
    "amarelo_luz": plano("FFD25A"), "vermelho_luz": plano("FF5B5B"), "azul_luz": plano("5B7BFF"),
    "ceu_dia": plano("8CD3F5"), "ceu_tarde": plano("F59A5B"), "ceu_noite": plano("141C48"),
    "sol": plano("FFE07A"), "lua": plano("FFF6CF"), "nuvem": plano("FFFFFF"),
}

ZP = -1.60
RGB = ("magenta_luz", "ciano_luz", "verde_luz", "amarelo_luz")


def sala(c):
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.25, 0.3), (9.4, 0.5, 4.2), "piso"), 0, plano=True)
    c.peca("sala", c.caixa((0, 1.9, ZP - 0.05), (9.4, 3.8, 0.1), "parede"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.40, ZP + 0.01), (9.4, 0.8, 0.06), "parede2"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.82, ZP + 0.04), (9.4, 0.05, 0.08), "grafite", chanfro=0.01), 0.005)
    c.peca("sala", c.caixa((0, 0.06, ZP + 0.05), (9.4, 0.12, 0.09), "grafite", chanfro=0.01), 0.005)
    for s in (-1, 1):
        c.peca("sala", c.caixa((s * 4.75, 1.9, 0.3), (0.1, 3.8, 4.2), "parede"), 0, plano=True)
        c.peca("sala", c.caixa((s * 4.68, 0.4, 0.3), (0.06, 0.8, 4.2), "parede2"), 0, plano=True)
    # tapete roxo com listras de néon
    tap = c.cilindro((0, 0.0, 0.05), 0.02, 1.9, "tapete", segs=36)
    c.mover(tap, escala=(1.0, 1.0, 0.62), pivo=(0, 0, 0.05))
    c.peca("sala", tap, 0.006)
    for r in (1.55, 1.2):
        t = c.toro((0, 0.022, 0.05), r, 0.016, "azul" if r > 1.4 else "magenta_luz", segs=36, segs_tubo=3)
        c.mover(t, escala=(1.0, 1.0, 0.62), pivo=(0, 0, 0.05))
        c.peca("sala", t, 0, luz=(r < 1.4))
    # hexágonos acústicos na parede (painel em favo)
    hexs = []
    for i in range(-9, 10):
        for j in range(5):
            x = i * 0.47 + (0.235 if j % 2 else 0)
            y = 1.15 + j * 0.405
            if abs(x) < 1.45 and y < 2.05:
                continue            # atrás dos monitores
            if 1.2 < y < 1.9 and 2.5 < abs(x) < 3.5:
                continue            # janela / pôsteres
            hexs.append((x, y))
    def hexa(x, y, r, z):
        return [(x + r * math.cos(math.radians(60 * k)), y + r * math.sin(math.radians(60 * k)), z) for k in range(6)]
    c.peca("sala", c.poligonos([hexa(x, y, 0.205, ZP + 0.006) for (x, y) in hexs], "hex"), 0)
    # fitas de LED na parede (RGB correndo): 4 grupos acendem em sequência
    cores_hex = []
    for i, lin in enumerate(RGB):
        g = c.grupo(f"led{i}", pivo=(0, 1.0, ZP))
        for k in range(i, 22, 4):
            x0 = -4.2 + 0.4 * k
            c.peca(g, c.caixa((x0 + 0.17, 2.62, ZP + 0.03), (0.30, 0.04, 0.02), lin), 0, luz=True)
            c.peca(g, c.caixa((x0 + 0.17, 0.90, ZP + 0.03), (0.30, 0.025, 0.02), lin), 0, luz=True)
        for n, (x, y) in enumerate(hexs):
            if (n * 7) % 11 % 4 == i and n % 3 == 0:
                c.peca(g, c.poligonos([hexa(x, y, 0.17, ZP + 0.012)], lin), 0, luz=True)
        ints = [(r * 60 + i * 15, r * 60 + i * 15 + 15) for r in range(4)]
        c.piscar(g, ints)
    # janela (à direita) com céu por período
    jx, jy, jw, jh = 3.05, 1.65, 1.0, 1.1
    for per, ceu in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((jx, jy, ZP + 0.02), (jw, jh, 0.02), ceu), 0, luz=True)
        for x, h in zip((-0.4, -0.2, 0.0, 0.2, 0.38), (0.35, 0.5, 0.3, 0.45, 0.28)):
            c.peca(g, c.caixa((jx + x, jy - jh / 2 + h / 2, ZP + 0.035), (0.17, h, 0.01), "poster" if per != "dia" else "parede2"), 0, luz=True)
    c.peca("ceu_dia", c.cilindro((jx + 0.25, jy + 0.28, ZP + 0.032), 0.005, 0.11, "sol", eixo="z", segs=16), 0, luz=True)
    c.peca("ceu_tarde", c.cilindro((jx - 0.2, jy - 0.05, ZP + 0.032), 0.005, 0.2, "sol", eixo="z", segs=16), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((jx - 0.25, jy + 0.30, ZP + 0.032), 0.005, 0.10, "lua", eixo="z", segs=16), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((jx - 0.21, jy + 0.33, ZP + 0.036), 0.005, 0.085, "ceu_noite", eixo="z", segs=16), 0, luz=True)
    c.grupo("nuvem_j", pivo=(jx, jy + 0.25, ZP + 0.04), periodo="dia")
    c.peca("nuvem_j", c.juntar_obs([c.esfera((jx - 0.1 + dx, jy + 0.22 + dy, ZP + 0.04), r, "nuvem", segs=8, aneis=4, escala=(1, 1, 0.2))
                                   for dx, dy, r in ((0, 0, 0.07), (0.08, 0.0, 0.055), (-0.07, -0.01, 0.05))]), 0, luz=True)
    c.oscilar(c.grupos and "nuvem_j", "pos", "x", 0.14, ciclos=1)
    rng = random.Random(8)
    for k in range(2):
        g = c.grupo(f"estrelas_j{k}", pivo=(jx, jy, ZP + 0.04), periodo="noite")
        for _ in range(4):
            estrela4(c, g, jx + rng.uniform(-0.4, 0.4), jy + rng.uniform(-0.2, 0.45), ZP + 0.04, rng.uniform(0.025, 0.045), "lua")
        c.oscilar(g, "esc", "xyz", 0.4, ciclos=[2, 3][k], fase=k * 0.4)
    # EVENTO (noite): estrela cadente na janela
    g = c.grupo("estrela_cadente", pivo=(jx + 0.4, jy + 0.4, ZP + 0.045), periodo="noite")
    estrela4(c, g, jx + 0.4, jy + 0.4, ZP + 0.045, 0.05, "lua")
    c.peca(g, c.poligonos([[(jx + 0.4, jy + 0.395, ZP + 0.045), (jx + 0.65, jy + 0.50, ZP + 0.045), (jx + 0.4, jy + 0.405, ZP + 0.045)]], "lua"), 0, luz=True) if False else None
    c.chaves_multi(g, {("pos", "x"): [(0, 0.0), (60, 0.0), (86, -0.75), (LOOP, -0.75)],
                       ("pos", "y"): [(0, 0.0), (60, 0.0), (86, -0.45), (LOOP, -0.45)],
                       ("esc", "xyz"): [(0, 0.001), (58, 0.001), (60, 1.0), (82, 1.0), (86, 0.001), (LOOP, 0.001)]}, interp="LINEAR")
    # moldura
    t = 0.07
    for (cx, cy, w, h) in ((jx, jy + jh / 2 + t / 2, jw + 2 * t, t), (jx, jy - jh / 2 - t / 2, jw + 2 * t, t),
                           (jx - jw / 2 - t / 2, jy, t, jh), (jx + jw / 2 + t / 2, jy, t, jh), (jx, jy, 0.03, jh), (jx, jy, jw, 0.03)):
        c.peca("sala", c.caixa((cx, cy, ZP + 0.05), (w, h, 0.07), "branco", chanfro=0.01), 0.008, plano=True)


def monitor(c, cx, cy, cz, w, h, yaw):
    """Corpo do monitor (moldura + base + braço). Retorna função M(ob) que aplica a rotação do monitor."""
    def M(ob):
        c.mover(ob, rot=(0, yaw, 0), pivo=(cx, cy, cz))
        return ob
    c.peca("setup", M(c.caixa((cx, cy, cz - 0.02), (w + 0.07, h + 0.07, 0.05), "grafite", chanfro=0.015)), 0.010)
    c.peca("setup", M(c.caixa((cx, cy, cz + 0.008), (w, h, 0.01), "tela")), 0, luz=True)
    c.peca("setup", M(c.cilindro((cx, cy - h / 2 - 0.3, cz - 0.07), 0.3, 0.018, "metal", segs=6)), 0.004)
    return M


def conteudo_monitores(c):
    c.grupo("setup")
    zc = -1.40
    mons = (("e", -1.02, 1.47, zc + 0.05, 0.86, 0.50, 20), ("c", 0.0, 1.52, zc, 1.0, 0.56, 0), ("d", 1.02, 1.47, zc + 0.05, 0.86, 0.50, -20))
    Ms = {}
    for nome, cx, cy, cz, w, h, yaw in mons:
        Ms[nome] = (monitor(c, cx, cy, cz, w, h, yaw), cx, cy, cz, w, h)
    # --- monitor esquerdo: código rolando
    M, cx, cy, cz, w, h = Ms["e"]
    barra = 0.095
    zs = cz + 0.014
    esp = 0.03
    nlin = int((h - 2 * barra) / esp) + 4
    g = c.grupo("codigo", pivo=(cx, cy, zs))
    cores = ["verde_luz", "ciano_luz", "magenta_luz", "amarelo_luz", "azul_luz"]
    rng = random.Random(2)
    polis, lins = [], []
    y0 = cy - h / 2 + barra - 3 * esp
    for r in range(nlin + 3):
        y = y0 + r * esp
        indent = (0, 0.07, 0.14, 0.07)[r % 4]
        x = cx - w / 2 + 0.05 + indent
        pat = r % 3                       # período 3 linhas (o rolo fecha de 3 em 3)
        for seg in range(2 + (pat == 1)):
            L = (0.18, 0.28, 0.12, 0.34, 0.22)[(pat * 2 + seg) % 5]
            polis.append([(x, y - 0.009, zs), (x + L, y - 0.009, zs), (x + L, y + 0.009, zs), (x, y + 0.009, zs)])
            lins.append(cores[(pat * 3 + seg) % 5])
            x += L + 0.03
    obj = c.poligonos(polis, lins)
    c.peca(g, M(obj), 0, luz=True)
    c.chaves(g, "pos", "y", serie_sawtooth(30, lambda t: 3 * esp * t), interp="LINEAR")
    # barras (frente do conteúdo) topo e rodapé
    c.peca("setup", M(c.caixa((cx, cy + h / 2 - barra / 2, zs + 0.006), (w, barra, 0.004), "azul")), 0, luz=True)
    c.peca("setup", M(c.caixa((cx, cy - h / 2 + barra / 2, zs + 0.006), (w, barra, 0.004), "grafite")), 0, luz=True)
    for k, lin in enumerate(("vermelho_luz", "amarelo_luz", "verde_luz")):
        c.peca("setup", M(c.cilindro((cx - w / 2 + 0.06 + 0.05 * k, cy + h / 2 - 0.045, zs + 0.009), 0.003, 0.014, lin, eixo="z", segs=6)), 0, luz=True)
    # --- monitor direito: chuva de dados
    M, cx, cy, cz, w, h = Ms["d"]
    zs = cz + 0.014
    g = c.grupo("chuva", pivo=(cx, cy, zs))
    polis, lins = [], []
    ncol = 11
    P = 4 * esp
    for i in range(ncol):
        x = cx - w / 2 + 0.07 + i * (w - 0.14) / (ncol - 1)
        off = (i * 37 % 4) * esp
        for r in range(int((h - 2 * barra) / P) + 3):
            y = cy - h / 2 + barra - P + r * P + off
            polis.append([(x - 0.007, y, zs), (x + 0.007, y, zs), (x + 0.007, y + 2.2 * esp, zs), (x - 0.007, y + 2.2 * esp, zs)])
            lins.append("verde_luz" if (i + r) % 5 else "ciano_luz")
    c.peca(g, M(c.poligonos(polis, lins)), 0, luz=True)
    c.chaves(g, "pos", "y", serie_sawtooth(24, lambda t: -P * t), interp="LINEAR")
    c.peca("setup", M(c.caixa((cx, cy + h / 2 - barra / 2, zs + 0.006), (w, barra, 0.004), "grafite")), 0, luz=True)
    c.peca("setup", M(c.caixa((cx, cy - h / 2 + barra / 2, zs + 0.006), (w, barra, 0.004), "grafite")), 0, luz=True)
    c.peca("setup", M(c.caixa((cx - w / 2 + 0.2, cy + h / 2 - 0.045, zs + 0.009), (0.3, 0.025, 0.004), "verde_luz")), 0, luz=True)
    # --- monitor central: gráfico + conquista
    M, cx, cy, cz, w, h = Ms["c"]
    zs = cz + 0.014
    c.peca("setup", M(c.caixa((cx, cy + h / 2 - barra / 2, zs + 0.006), (w, barra, 0.004), "poster")), 0, luz=True)
    c.peca("setup", M(c.caixa((cx, cy - h / 2 + barra / 2, zs + 0.006), (w, barra, 0.004), "grafite")), 0, luz=True)
    c.peca("setup", M(c.caixa((cx - w / 2 + 0.25, cy + h / 2 - 0.045, zs + 0.009), (0.4, 0.025, 0.004), "ciano_luz")), 0, luz=True)
    base = cy - h / 2 + barra + 0.01
    for k in range(5):  # linhas de grade
        c.peca("setup", M(c.caixa((cx, base + 0.08 * k + 0.0, zs + 0.002), (w - 0.12, 0.004, 0.002), "poster")), 0, luz=True)
    alturas = [0.14, 0.22, 0.17, 0.30, 0.25, 0.20, 0.32, 0.27]
    fases = [0.0, 0.35, 0.7, 0.2, 0.55, 0.9, 0.4, 0.75]
    for k in range(3):   # 3 grupos de barras (alturas pulsando em ritmos diferentes)
        g = c.grupo(f"barras{k}", pivo=(cx, base, zs))
        for i in range(k, 8, 3):
            bx = cx - w / 2 + 0.11 + i * 0.105
            c.peca(g, M(c.caixa((bx, base + alturas[i] / 2, zs + 0.003), (0.07, alturas[i], 0.004), RGB[i % 4])), 0, luz=True)
        c.oscilar(g, "esc", "y", 0.28, ciclos=[2, 3, 4][k], fase=k * 0.25)
    # EVENTO: janela de conquista que desce do topo (fica escondida atrás da barra de título)
    g = c.grupo("conquista", pivo=(cx + 0.2, cy + h / 2 - barra, zs))
    c.peca(g, M(c.caixa((cx + 0.2, cy + h / 2 - barra - 0.045, zs + 0.004), (0.34, 0.07, 0.004), "amarelo_luz")), 0, luz=True)
    c.peca(g, M(c.caixa((cx + 0.2, cy + h / 2 - barra - 0.045, zs + 0.0065), (0.30, 0.045, 0.002), "grafite")), 0, luz=True)
    for k in range(3):
        c.peca(g, M(c.esfera((cx + 0.09 + 0.05 * k, cy + h / 2 - barra - 0.045, zs + 0.009), 0.012, "amarelo_luz", segs=5, aneis=3)), 0, luz=True)
    c.chaves(g, "pos", "y", [(0, 0.12), (88, 0.12), (100, 0.0), (150, 0.0), (162, 0.12), (LOOP, 0.12)])
    # luzinha de status
    g = c.grupo("status_led", pivo=(cx, cy - h / 2 - 0.02, zs))
    c.peca(g, M(c.caixa((cx, cy - h / 2 - 0.036, cz + 0.02), (0.05, 0.012, 0.004), "verde_luz")), 0, luz=True)
    c.piscar(g, [(0, 120)])


def mesa_e_perifericos(c):
    c.grupo("mesa")
    dz = -1.28
    c.peca("mesa", c.caixa((0, 0.62, dz), (3.1, 0.05, 0.62), "mesa", chanfro=0.015), 0.010, plano=True)
    for s in (-1, 1):
        c.peca("mesa", c.caixa((s * 1.5, 0.30, dz), (0.06, 0.6, 0.58), "grafite", chanfro=0.01), 0.008, plano=True)
    c.peca("mesa", c.caixa((-1.0, 0.30, dz - 0.02), (0.5, 0.56, 0.5), "grafite", chanfro=0.015), 0.008, plano=True)
    for k in range(2):
        c.peca("mesa", c.caixa((-1.0, 0.18 + 0.26 * k, dz + 0.24), (0.42, 0.20, 0.01), "mesa"), 0.004)
        c.peca("mesa", c.cilindro((-1.0, 0.18 + 0.26 * k, dz + 0.255), 0.01, 0.025, "metal", eixo="z", segs=6), 0)
    # tapete de mouse + teclado + mouse
    c.peca("mesa", c.caixa((0.05, 0.652, dz + 0.1), (1.2, 0.006, 0.34), "grafite"), 0.004)
    c.peca("mesa", c.caixa((0.0, 0.672, dz + 0.1), (0.48, 0.03, 0.15), "mesa", chanfro=0.01, rot=(-4, 0, 0)), 0.006)
    g = c.grupo("teclado_rgb", pivo=(0, 0.69, dz + 0.1))
    for i in range(12):
        c.peca(g, c.caixa((-0.2 + 0.036 * i, 0.689, dz + 0.1 + 0.03 * ((i * 3) % 3 - 1) * 0.3), (0.03, 0.006, 0.026), RGB[i % 4]), 0, luz=True)
    c.chaves(g, "esc", "y", [(i, 1.0 if (i // 12) % 2 else 0.35) for i in range(0, LOOP + 1, 12)], interp="CONSTANT")
    c.peca("mesa", c.esfera((0.5, 0.68, dz + 0.12), 0.035, "grafite", segs=8, aneis=5, escala=(0.8, 0.6, 1.2)), 0.005)
    c.peca("mesa", c.caixa((0.5, 0.70, dz + 0.1), (0.008, 0.004, 0.03), "magenta_luz"), 0, luz=True)
    # PC torre com vidro (ventoinhas giram)
    tx, tz = 1.12, dz - 0.02
    c.peca("mesa", c.caixa((tx, 0.92, tz), (0.50, 0.56, 0.28), "grafite", chanfro=0.015), 0.010, plano=True)
    c.peca("mesa", c.caixa((tx, 0.92, tz + 0.145), (0.44, 0.50, 0.01), "tela"), 0, luz=True)
    for k, ytf in enumerate((1.04, 0.80)):
        g = c.grupo(f"ventoinha{k}", pivo=(tx - 0.08 + 0.15 * k, ytf, tz + 0.152))
        fx = tx - 0.08 + 0.15 * k
        c.peca(g, c.toro((fx, ytf, tz + 0.152), 0.085, 0.010, RGB[k * 2], segs=16, segs_tubo=3, rot=(90, 0, 0)), 0, luz=True)
        for b in range(5):
            a = 2 * math.pi * b / 5
            c.peca(g, c.poligonos([[(fx, ytf, tz + 0.155), (fx + 0.075 * math.cos(a - 0.35), ytf + 0.075 * math.sin(a - 0.35), tz + 0.155),
                                    (fx + 0.075 * math.cos(a + 0.2), ytf + 0.075 * math.sin(a + 0.2), tz + 0.155)]], "ciano_luz"), 0, luz=True)
        c.girar(g, "z", -5 if k == 0 else 6)
    c.peca("mesa", c.caixa((tx + 0.13, 0.80, tz + 0.15), (0.14, 0.02, 0.006), "magenta_luz"), 0, luz=True)
    # fone de ouvido no suporte
    hx = -0.62
    c.peca("mesa", c.cilindro((hx, 0.645, dz - 0.15), 0.28, 0.012, "metal", segs=6), 0.004)
    c.peca("mesa", c.cilindro((hx, 0.645, dz - 0.15), 0.015, 0.06, "metal", segs=10), 0.004)
    c.peca("mesa", c.toro((hx, 0.88, dz - 0.15), 0.09, 0.014, "grafite", segs=14, segs_tubo=4, rot=(90, 0, 0)), 0.005)
    for s in (-1, 1):
        c.peca("mesa", c.cilindro((hx + s * 0.09, 0.85, dz - 0.15), 0.04, 0.04, "cadeira", segs=8, eixo="z"), 0.005)
    # caneca fumegando
    mx = -0.35
    c.peca("mesa", c.cilindro((mx, 0.645, dz + 0.17), 0.09, 0.04, "branco", segs=10), 0.006)
    c.peca("mesa", c.toro((mx + 0.045, 0.69, dz + 0.17), 0.026, 0.008, "branco", segs=8, segs_tubo=4, rot=(90, 0, 0)), 0.003)
    for k in range(2):
        g = c.grupo(f"vapor{k}", pivo=(mx, 0.74, dz + 0.17))
        c.peca(g, c.esfera((mx + 0.012 * (k - 0.5), 0.76, dz + 0.17), 0.018, "nuvem", segs=6, aneis=4), 0, luz=True)
        c.chaves_multi(g, {("pos", "y"): [(q, 0.16 * (((q + 60 * k) % 120) / 120)) for q in range(0, LOOP + 1, 6)],
                           ("esc", "xyz"): [(q, max(0.05, math.sin(math.pi * (((q + 60 * k) % 120) / 120)) * 1.0)) for q in range(0, LOOP + 1, 6)]},
                       interp="LINEAR")
    # lata de energético e bonequinho
    c.peca("mesa", c.cilindro((0.75, 0.645, dz + 0.2), 0.12, 0.03, "azul", segs=8), 0.005)
    c.peca("mesa", c.cilindro((0.75, 0.765, dz + 0.2), 0.01, 0.026, "metal", segs=8), 0.003)
    c.peca("mesa", c.esfera((-1.35, 0.72, dz + 0.1), 0.06, "laranja", segs=8, aneis=5), 0.006)
    c.peca("mesa", c.cilindro((-1.35, 0.646, dz + 0.1), 0.02, 0.05, "grafite", segs=8), 0.004)
    # luz de LED sob a mesa (azulada)
    c.peca("mesa", c.caixa((0, 0.585, dz + 0.31), (3.0, 0.015, 0.01), "ciano_luz"), 0, luz=True)
    # cadeira gamer (gira)
    chx, chz = 1.45, -0.35
    c.peca("mesa", c.cilindro((chx, 0.05, chz), 0.22, 0.025, "grafite", segs=6), 0.004)
    for k in range(5):
        a = 2 * math.pi * k / 5
        c.peca("mesa", c.caixa((chx + 0.12 * math.sin(a), 0.05, chz + 0.12 * math.cos(a)), (0.045, 0.03, 0.24), "grafite", rot=(0, math.degrees(a), 0)), 0.004)
        c.peca("mesa", c.esfera((chx + 0.23 * math.sin(a), 0.03, chz + 0.23 * math.cos(a)), 0.03, "preto", segs=6, aneis=4), 0)
    g = c.grupo("cadeira", pivo=(chx, 0.0, chz))
    c.peca(g, c.caixa((chx, 0.30, chz), (0.46, 0.09, 0.44), "cadeira", chanfro=0.03, seg=2), 0.008)
    c.peca(g, c.caixa((chx, 0.66, chz - 0.20), (0.40, 0.70, 0.08), "cadeira", chanfro=0.04, seg=2, rot=(-6, 0, 0)), 0.008)
    c.peca(g, c.caixa((chx, 0.74, chz - 0.155), (0.12, 0.50, 0.02), "grafite"), 0.004)
    c.peca(g, c.cilindro((chx, 0.98, chz - 0.205), 0.12, 0.10, "cadeira", segs=8, eixo="z", r_topo=0.09), 0.006)
    for s in (-1, 1):
        c.peca(g, c.caixa((chx + s * 0.25, 0.42, chz), (0.04, 0.04, 0.34), "grafite"), 0.004)
        c.peca(g, c.cilindro((chx, 0.1, chz), 0.2, 0.025, "grafite", segs=6), 0.003) if s == 1 else None
    c.oscilar(g, "rot", "y", 14, ciclos=1)


def decoracao(c):
    # pôster átomo (esquerda)
    px, py = -2.35, 1.72
    c.grupo("poster_atomo")
    c.peca("poster_atomo", c.caixa((px, py, ZP + 0.03), (0.78, 0.9, 0.03), "poster", chanfro=0.01), 0.008)
    c.peca("poster_atomo", c.caixa((px, py + 0.34, ZP + 0.048), (0.6, 0.04, 0.004), "ciano_luz"), 0, luz=True)
    cy_ = py - 0.05
    for r, rotz in ((0.28, 0), (0.28, 60), (0.28, 120)):
        t = c.toro((px, cy_, ZP + 0.05), r, 0.008, "azul_luz", segs=22, segs_tubo=3, rot=(90, 0, 0))
        t2 = t
        c.mover(t2, escala=(1.0, 1.0, 0.35), pivo=(px, cy_, ZP + 0.05))
        c.mover(t2, rot=(0, 0, rotz), pivo=(px, cy_, ZP + 0.05))
        c.peca("poster_atomo", t2, 0, luz=True)
    g = c.grupo("atomo_nucleo", pivo=(px, cy_, ZP + 0.06))
    c.peca(g, c.esfera((px, cy_, ZP + 0.06), 0.05, "magenta_luz", segs=8, aneis=5), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.2, ciclos=4)
    for k, (voltas, rr) in enumerate(((1, 0.28), (-2, 0.2))):
        g = c.grupo(f"eletron{k}", pivo=(px, cy_, ZP + 0.07))
        for n in range(2 if k == 0 else 1):
            a = math.pi * n + k
            c.peca(g, c.esfera((px + rr * math.cos(a), cy_ + rr * 0.55 * math.sin(a), ZP + 0.07), 0.028, "amarelo_luz", segs=6, aneis=4), 0, luz=True)
        c.girar(g, "z", voltas)
    # neon (raio) piscando
    g = c.grupo("neon_raio", pivo=(-3.6, 1.6, ZP + 0.04))
    bolt = [(-3.65, 2.0), (-3.82, 1.55), (-3.68, 1.55), (-3.85, 1.1), (-3.5, 1.65), (-3.64, 1.65), (-3.5, 2.0)]
    bolt = [(x + 0.55, y) for x, y in bolt]
    c.peca("poster_atomo", c.extrudar(bolt, 0.02, "grafite", plano="xy", origem=(0, 0, ZP + 0.03)), 0.006)
    c.peca(g, c.tinta([(x, y, ZP + 0.05) for x, y in bolt], 0.022, linha="amarelo_luz", fechado=True), 0, luz=True)
    c.piscar(g, [(0, 40), (46, 50), (56, 120), (126, 130), (136, 200), (204, 208), (212, LOOP)])
    # pôster de pixel-art (direita)
    qx, qy = 1.95, 1.72
    c.peca("poster_atomo", c.caixa((qx, qy, ZP + 0.03), (0.6, 0.72, 0.03), "poster", chanfro=0.01), 0.008)
    pix = ["..XXXX..", ".XXXXXX.", "XX.XX.XX", "XXXXXXXX", ".X.XX.X.", "X......X", ".X....X.", "..X..X.."]
    for r, linha in enumerate(pix):
        for k, ch in enumerate(linha):
            if ch == "X":
                c.peca("poster_atomo", c.caixa((qx - 0.21 + k * 0.06, qy + 0.24 - r * 0.06, ZP + 0.05), (0.052, 0.052, 0.004),
                                               "verde_luz" if r < 4 else "ciano_luz"), 0, luz=True)


def estante_e_foguete(c):
    ex, ew = -3.4, 1.05
    c.grupo("estante")
    for y in (0.0, 0.58, 1.14, 1.70):
        c.peca("estante", c.caixa((ex, y + 0.03, ZP + 0.22), (ew, 0.06, 0.38), "madeira"), 0.008)
    for x in (ex - ew / 2, ex + ew / 2):
        c.peca("estante", c.caixa((x, 0.88, ZP + 0.22), (0.06, 1.76, 0.38), "madeira"), 0.008)
    cores = ["cadeira", "azul", "laranja", "verde_luz", "madeira", "magenta_luz", "ciano_luz"]
    i = 0
    for y0, x0, x1 in ((0.06, ex - 0.45, ex + 0.45), (0.64, ex - 0.45, ex + 0.1), (1.20, ex - 0.45, ex + 0.45)):
        x = x0
        while x < x1:
            w = 0.045 + 0.02 * ((i * 7) % 3)
            h = 0.32 + 0.12 * ((i * 5) % 3) / 2
            lin = cores[i % len(cores)]
            c.peca("estante", c.caixa((x + w / 2, y0 + h / 2, ZP + 0.24), (w, h, 0.24), lin if "luz" not in lin else "azul"), 0.004, plano=True)
            x += w + 0.004
            i += 1
    # bonecos e robozinho decorativo no topo
    c.peca("estante", c.cilindro((ex - 0.3, 0.64 + 0.0, ZP + 0.24), 0.0, 0.001, "metal", segs=4), 0) if False else None
    c.peca("estante", c.esfera((ex + 0.25, 0.64 + 0.14, ZP + 0.24), 0.07, "branco", segs=8, aneis=5), 0.006)
    c.peca("estante", c.cilindro((ex + 0.25, 0.64, ZP + 0.24), 0.08, 0.05, "azul", segs=8), 0.005)
    # foguete de brinquedo na plataforma ao lado (decola: EVENTO)
    rx, rz = -1.42, -0.95
    c.peca("estante", c.cilindro((rx, 0, rz), 0.05, 0.14, "grafite", segs=8, r_topo=0.11), 0.006)
    for k in range(3):
        a = 2 * math.pi * k / 3
        c.peca("estante", c.cilindro((rx + 0.09 * math.cos(a), 0.0, rz + 0.09 * math.sin(a)), 0.22, 0.012, "metal", segs=4), 0.003)
    g = c.grupo("foguete", pivo=(rx, 0.05, rz))
    c.peca(g, c.cilindro((rx, 0.05, rz), 0.30, 0.075, "branco", segs=10, r_topo=0.06), 0.008)
    c.peca(g, c.cilindro((rx, 0.35, rz), 0.14, 0.06, "cadeira", segs=10, r_topo=0.004), 0.007)
    c.peca(g, c.cilindro((rx, 0.2, rz + 0.06), 0.02, 0.032, "ciano_luz", segs=8, eixo="z"), 0.004, luz=True)
    for k in range(3):
        a = 2 * math.pi * k / 3 + math.pi / 2
        c.peca(g, c.poligonos([[(rx + 0.06 * math.cos(a), 0.05, rz + 0.06 * math.sin(a)), (rx + 0.15 * math.cos(a), 0.0, rz + 0.15 * math.sin(a)),
                                (rx + 0.06 * math.cos(a), 0.19, rz + 0.06 * math.sin(a))]], "cadeira") if False else
               c.caixa((rx + 0.085 * math.cos(a), 0.10, rz + 0.085 * math.sin(a)), (0.012, 0.14, 0.05), "cadeira"), 0.004)
    g2 = c.grupo("chama_foguete", pivo=(rx, 0.05, rz), pai="foguete")
    c.peca(g2, c.cilindro((rx, -0.07, rz), 0.12, 0.012, "amarelo_luz", segs=6, r_topo=0.045, eixo=(0, -1, 0)) if False else
           c.cilindro((rx, -0.08, rz), 0.13, 0.002, "amarelo_luz", segs=6, r_topo=0.05), 0, luz=True)
    c.peca(g2, c.cilindro((rx, -0.02, rz), 0.07, 0.002, "vermelho_luz", segs=6, r_topo=0.03), 0, luz=True)
    # sobe em 168-215 (fora do quadro) e volta já na plataforma (escala 0 durante a volta)
    c.chaves_multi("foguete", {("pos", "y"): [(0, 0.0), (160, 0.0), (172, 0.02), (215, 2.4), (216, 2.4), (222, 0.0), (LOOP, 0.0)],
                               ("esc", "xyz"): [(0, 1), (214, 1), (216, 0.001), (222, 0.001), (230, 1), (LOOP, 1)]}, interp="BEZIER")
    c.chaves_multi("chama_foguete", {("esc", "xyz"): [(0, 0.001), (162, 0.001), (166, 0.8), (172, 1.2), (180, 0.9), (190, 1.3), (200, 1.0), (214, 1.2), (216, 0.001), (LOOP, 0.001)]},
                   interp="LINEAR")


def laboratorio(c):
    # bancada pequena com tubos de ensaio
    bx, bz = 2.2, -0.9
    c.grupo("bancada")
    c.peca("bancada", c.caixa((bx, 0.32, bz), (1.0, 0.04, 0.5), "madeira", chanfro=0.01), 0.008)
    for s in (-1, 1):
        for t in (-1, 1):
            c.peca("bancada", c.cilindro((bx + s * 0.44, 0, bz + t * 0.2), 0.30, 0.025, "grafite", segs=6), 0.004)
    c.peca("bancada", c.caixa((bx - 0.1, 0.36, bz), (0.5, 0.02, 0.12), "grafite", chanfro=0.005), 0.005)
    liquid = ("verde_luz", "magenta_luz", "ciano_luz")
    for k in range(3):
        x = bx - 0.28 + 0.15 * k
        c.peca("bancada", c.cilindro((x, 0.37, bz), 0.24, 0.032, "vidro", segs=8), 0.005)
        c.peca("bancada", c.cilindro((x, 0.375, bz + 0.0), 0.14, 0.026, liquid[k], segs=8), 0, luz=True)
        g = c.grupo(f"bolhas{k}", pivo=(x, 0.4, bz))
        for n, (dy, dx) in enumerate(((0.02, 0.008), (0.07, -0.008), (0.11, 0.006))):
            c.peca(g, c.esfera((x + dx, 0.39 + dy, bz + 0.022), 0.011, "branco", segs=5, aneis=3), 0, luz=True)
        P = 0.04
        c.chaves_multi(g, {("pos", "y"): [(q, 0.0 + 0.04 * (((q + 13 * k) % 30) / 30)) for q in range(0, LOOP + 1, 3)],
                           ("esc", "xyz"): [(q, max(0.1, math.sin(math.pi * (((q + 13 * k) % 30) / 30)))) for q in range(0, LOOP + 1, 3)]},
                       interp="LINEAR")
    # frasco erlenmeyer + microscópio simples
    c.peca("bancada", c.cilindro((bx + 0.25, 0.34, bz + 0.05), 0.13, 0.07, "vidro", segs=10, r_topo=0.018), 0.006)
    c.peca("bancada", c.cilindro((bx + 0.25, 0.345, bz + 0.05), 0.05, 0.055, "amarelo_luz", segs=10, r_topo=0.04), 0, luz=True)
    c.peca("bancada", c.cilindro((bx + 0.42, 0.34, bz - 0.05), 0.22, 0.02, "metal", segs=6), 0.004)
    c.peca("bancada", c.cilindro((bx + 0.42, 0.5, bz - 0.0), 0.12, 0.03, "grafite", segs=8, eixo=(0, 0.5, 1)), 0.005)
    # telescópio na janela (gira devagar)
    tx_, tz_ = 3.05, -1.05
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        c.peca("bancada", c.tubo([(tx_, 0.62, tz_), (tx_ + 0.2 * math.cos(a), 0.0, tz_ + 0.2 * math.sin(a))], 0.012, segs=5, linhas="madeira"), 0.004)
    g = c.grupo("telescopio", pivo=(tx_, 0.64, tz_))
    c.peca(g, c.tubo([(tx_ - 0.1, 0.55, tz_ + 0.22), (tx_ + 0.12, 0.80, tz_ - 0.24)], [0.04, 0.055], segs=8, linhas="branco"), 0.007)
    c.peca(g, c.tubo([(tx_ + 0.10, 0.775, tz_ - 0.20), (tx_ + 0.14, 0.82, tz_ - 0.28)], [0.058, 0.058], segs=8, linhas="metal"), 0.005)
    c.peca(g, c.esfera((tx_, 0.64, tz_), 0.045, "metal", segs=8, aneis=5), 0.005)
    c.chaves_multi(g, {("rot", "y"): [(0, 0), (60, 10), (120, 0), (180, -10), (LOOP, 0)], ("rot", "x"): [(0, 0), (80, 4), (160, -4), (LOOP, 0)]})


def robo(c):
    rz = -0.72
    x0 = -2.4
    g = c.grupo("robo", pivo=(x0, 0, rz))
    c.peca(g, c.caixa((x0, 0.22, rz), (0.20, 0.17, 0.15), "metal", chanfro=0.03, seg=2), 0.008)
    c.peca(g, c.caixa((x0, 0.35, rz), (0.17, 0.12, 0.14), "branco", chanfro=0.03, seg=2), 0.008)
    c.peca(g, c.caixa((x0, 0.35, rz + 0.072), (0.12, 0.07, 0.006), "tela"), 0, luz=True)
    for s in (-1, 1):
        c.peca(g, c.cilindro((x0 + s * 0.035, 0.35, rz + 0.078), 0.004, 0.017, "ciano_luz", eixo="z", segs=6), 0, luz=True)
        c.peca(g, c.cilindro((x0 + s * 0.12, 0.2, rz), 0.1, 0.02, "metal", segs=6, eixo=(s * 0.4, -1, 0)), 0.004)
        c.peca(g, c.esfera((x0 + s * 0.16, 0.12, rz), 0.03, "grafite", segs=6, aneis=4), 0.004)
    c.peca(g, c.cilindro((x0, 0.41, rz), 0.06, 0.008, "grafite", segs=5), 0.0)
    c.peca(g, c.esfera((x0, 0.485, rz), 0.022, "vermelho_luz", segs=6, aneis=4), 0, luz=True)
    # pernas (grupos filhos balançam)
    for k, s in enumerate((-1, 1)):
        gl = c.grupo(f"robo_perna{k}", pivo=(x0 + s * 0.05, 0.14, rz), pai="robo")
        c.peca(gl, c.cilindro((x0 + s * 0.05, 0.0, rz), 0.14, 0.025, "grafite", segs=6), 0.004)
        c.peca(gl, c.caixa((x0 + s * 0.05, 0.015, rz + 0.025), (0.06, 0.03, 0.09), "metal", chanfro=0.008), 0.004)
        c.oscilar(gl, "rot", "x", 28, ciclos=10, fase=0.5 * k)
    # vai e volta
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (100, 4.8), (120, 4.8), (220, 0), (LOOP, 0)],
                       ("pos", "y"): [(q, 0.012 * abs(math.sin(q * 0.52))) for q in range(0, LOOP + 1, 3)],
                       ("rot", "y"): [(0, -35), (100, -35), (112, 35), (120, 35), (216, 35), (226, -35), (LOOP, -35)]})


def extras(c):
    dz = -1.28
    # post-its nos monitores
    for (x, y, lin, rot) in ((-1.44, 1.72, "amarelo_luz", 8), (1.50, 1.70, "magenta_luz", -6), (0.55, 1.84, "verde_luz", 4)):
        c.peca("setup", c.caixa((x, y, -1.39), (0.07, 0.07, 0.006), lin, rot=(0, 0, rot)), 0, luz=True)
    # suculenta e cubo mágico na mesa
    c.peca("mesa", c.cilindro((-1.0, 0.645, dz + 0.17), 0.05, 0.035, "laranja", segs=8, r_topo=0.04), 0.004)
    for k in range(5):
        a = 2 * math.pi * k / 5
        c.peca("mesa", c.cilindro((-1.0 + 0.02 * math.cos(a), 0.695, dz + 0.17 + 0.02 * math.sin(a)), 0.07, 0.012, "verde_luz" if False else "azul", segs=4, r_topo=0.002,
                                  eixo=(0.5 * math.cos(a), 1, 0.5 * math.sin(a))), 0.003)
    cub = c.caixa((0.95, 0.68, dz + 0.22), (0.055, 0.055, 0.055), "cadeira", rot=(0, 25, 0),
                  linhas_faces={"cima": "amarelo_luz", "esq": "azul", "dir": "verde_luz", "baixo": "branco", "tras": "laranja"})
    c.peca("mesa", cub, 0.004, plano=True)
    # pufe com controle de videogame
    px, pz = -1.55, 0.05
    c.peca("mesa", c.esfera((px, 0.17, pz), 0.28, "azul", segs=12, aneis=7, escala=(1.0, 0.75, 1.0)), 0.010)
    c.peca("mesa", c.cilindro((px, 0.38, pz), 0.012, 0.09, "branco", segs=8), 0.0)
    c.peca("mesa", c.caixa((px + 0.25, 0.02, pz + 0.42), (0.17, 0.04, 0.10), "grafite", chanfro=0.015), 0.005)
    c.peca("mesa", c.cilindro((px + 0.20, 0.045, pz + 0.42), 0.006, 0.018, "cadeira", segs=6), 0)
    c.peca("mesa", c.cilindro((px + 0.30, 0.045, pz + 0.42), 0.006, 0.014, "verde_luz", segs=6), 0, luz=True)
    # letreiro de LED com texto rolando (barras cobrem as pontas)
    lx, ly, lw, lh = 0.0, 2.38, 1.5, 0.16
    c.peca("setup", c.caixa((lx, ly, ZP + 0.04), (lw + 0.08, lh + 0.05, 0.04), "grafite", chanfro=0.008), 0.008)
    g = c.grupo("letreiro", pivo=(lx, ly, ZP + 0.062))
    rng = random.Random(9)
    PAT = [[False, False, False], [False, False, False]] + [[rng.random() > 0.35 for _ in range(3)] for _ in range(4)]
    polis, lins = [], []
    col = 0.05
    P = 6 * col
    for i in range(int((lw + 2 * P) / col)):
        x = lx - lw / 2 - P + i * col
        for r in range(3):
            if not PAT[i % 6][r]:
                continue
            y = ly + (r - 1) * 0.045
            polis.append([(x, y - 0.017, ZP + 0.062), (x + 0.036, y - 0.017, ZP + 0.062), (x + 0.036, y + 0.017, ZP + 0.062),
                          (x, y + 0.017, ZP + 0.062)])
            lins.append(("amarelo_luz", "magenta_luz", "ciano_luz")[(i % 6 + r) % 3])
    # padrão periódico: repete bloco de 6 colunas
    bloco = [p for p in zip(polis, lins)]
    c.peca(g, c.poligonos([p for p, _ in bloco], [l for _, l in bloco]), 0, luz=True)
    c.chaves(g, "pos", "x", serie_sawtooth(40, lambda t: -P * t) if False else serie_sawtooth(40, lambda t: -col * 6 * t), interp="LINEAR")
    for sx in (-1, 1):
        c.peca("setup", c.caixa((lx + sx * (lw / 2 + 0.12), ly, ZP + 0.075), (0.2, lh + 0.05, 0.02), "grafite"), 0.0)


def construir(c: Cena):
    sala(c)
    conteudo_monitores(c)
    mesa_e_perifericos(c)
    decoracao(c)
    estante_e_foguete(c)
    laboratorio(c)
    robo(c)
    extras(c)
    c.ancora("parede", (-2.35, 2.45, ZP + 0.08), 0.55)
    c.ancora("teto", (0.0, 2.80, ZP + 0.3), 3.4)
    c.ancora("chao_e", (-1.7, 0.0, -0.1), 0.85)
    c.ancora("chao_d", (2.35, 0.0, 0.25), 0.85)
    c.ancora("mesa", (0.95, 0.65, -1.28), 0.45)
    c.ancora("porta", (-2.35, 1.72, ZP + 0.06), 0.45)


def main():
    a = args_padrao("lazer_pinguim_nerd")
    c = Cena("lazer_pinguim_nerd", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
