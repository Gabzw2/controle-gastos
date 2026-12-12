#!/usr/bin/env python3
"""Casa (cenário compartilhado por todos os mascotes): onde o mascote descansa.

Quarto/sala aconchegante em escala de mascote: caminha com cobertor, travesseiro e ursinho (Zzz à noite), lareira com
fogo crepitando, brasas e faíscas, poltrona com manta, abajur, janela com céu por período (nuvens e passarinho que
pousa no peitoril de dia; pôr do sol à tarde; lua, estrelas piscando e vaga-lumes à noite), cortinas balançando,
tapete felpudo, estante com porta-retratos e globo girando, aquário com peixinhos e bolhas, relógio cuco (a portinha
abre e o passarinho sai), chaleira soltando vapor, móbile de estrelas girando, planta, livros, chinelos, pote de
biscoitos e varal de luzinhas que pisca à noite.

  /tmp/bvenv/bin/python tools/cenarios/casa.py -o app/src/main/assets/cenarios/casa.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402

PALETA = {
    "parede": tons("F1D9B0", 0.10, 0.20, 0.08),
    "listra": tons("E3BF8C", 0.10, 0.20, 0.0),
    "lambri": tons("8C4A3A", 0.18, 0.32, 0.15),
    "rodape": tons("5A3427", 0.20, 0.35, 0.12),
    "piso": tons("BD7B41", 0.14, 0.28, 0.12),
    "tapete": tons("F4E6C8", 0.12, 0.24, 0.0),
    "terracota": tons("CF6A45", 0.18, 0.34, 0.20),
    "madeira": tons("A8703F", 0.20, 0.36, 0.18),
    "madeira_esc": tons("6B4128", 0.20, 0.36, 0.15),
    "tijolo": tons("B65A43", 0.16, 0.30, 0.15),
    "mostarda": tons("E5A93A", 0.18, 0.34, 0.25),
    "creme": tons("FBF1DC", 0.12, 0.24, 0.0),
    "vinho": tons("B04558", 0.18, 0.34, 0.20),
    "teal": tons("3F8A86", 0.18, 0.34, 0.22),
    "verde": tons("55A35A", 0.20, 0.38, 0.22),
    "ouro": tons("F2BE3A", 0.18, 0.34, 0.35),
    "cinza": tons("8E96A3", 0.20, 0.38, 0.30),
    "laranja_luz": plano("FF8A2A"),
    "amarelo_luz": plano("FFD863"),
    "ceu_dia": plano("8FD4F4"),
    "ceu_tarde": plano("F6A065"),
    "ceu_noite": plano("1F2B5C"),
    "nuvem": plano("FFFFFF"),
    "sol": plano("FFE27A"),
    "lua": plano("FFF6CF"),
    "col_dia": plano("6DBE6A"),
    "col_tarde": plano("B2653F"),
    "col_noite": plano("172046"),
    "agua": plano("63C4D8"),
    "brilho": plano("E9FBFF"),
}

ZP = -1.60
XE, XD = -3.70, 3.70
TETO = 2.95


_esfera0 = Cena.esfera


def _esfera_leve(self, centro, raio, linha, segs=16, aneis=10, escala=(1, 1, 1)):
    """Orçamento de KB: limita a resolução das esferas (peças pequenas pedem menos segmentos)."""
    pequena = raio < 0.05
    return _esfera0(self, centro, raio, linha, min(segs, 7 if pequena else 11), min(aneis, 4 if pequena else 7), escala)


Cena.esfera = _esfera_leve
_caixa0 = Cena.caixa


def _caixa_leve(self, centro, tam, linha, chanfro=0.0, seg=1, linhas_faces=None, rot=(0, 0, 0)):
    """Orçamento de KB: chanfros minúsculos não aparecem no jogo; só mantém nas peças grandes/macias."""
    if chanfro and ((chanfro <= 0.02 and min(tam) < 0.3) or min(tam) < 0.06):
        chanfro = 0.0
    return _caixa0(self, centro, tam, linha, chanfro, seg, linhas_faces, rot)


Cena.caixa = _caixa_leve


def estrela(r1, r2, n=5):
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + math.pi * i / n
        r = r1 if i % 2 == 0 else r2
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def trilha_subida(off, periodo, alt, balanco, passo=4, pico=1.0):
    """Partícula que sobe e some, repetindo a cada `periodo` quadros (fecha em LOOP). Retorna trilhas (pos y/x, esc)."""
    tr = {("pos", "y"): [], ("pos", "x"): [], ("esc", "xyz"): []}
    for q in range(0, LOOP + 1, passo):
        f = ((q + off) % periodo) / periodo
        tr[("pos", "y")].append((q, alt * f))
        tr[("pos", "x")].append((q, balanco * math.sin(f * 2 * math.pi * 1.5)))
        tr[("esc", "xyz")].append((q, max(0.001, pico * math.sin(math.pi * f) ** 2)))
    return tr


def construir(c: Cena):
    # =================================================== casca da sala
    c.grupo("sala")
    c.peca("sala", c.caixa((0, -0.05, 0.2), (2 * XD + 0.2, 0.1, 3.8), "piso"), 0, plano=True)
    for i in range(-10, 11):
        x = i * 0.36
        c.peca("sala", c.tinta([(x, 0, ZP), (x, 0, 2.1)], 0.010, normal=(0, 1, 0)), 0)
    for k, z in enumerate([-1.1, -0.45, 0.2, 0.85, 1.5]):
        for i in range(-14, 14):
            x = i * 0.27 + (0.135 if k % 2 else 0)
            if (i + k) % 3 == 0:
                c.peca("sala", c.tinta([(x, 0, z), (x + 0.27, 0, z)], 0.008, normal=(0, 1, 0)), 0)
    c.peca("sala", c.caixa((0, TETO / 2, ZP - 0.05), (2 * XD, TETO, 0.1), "parede"), 0, plano=True)
    # listras do papel de parede
    for i in range(-24, 25):
        x = i * 0.155
        if abs(x) < 3.68:
            c.peca("sala", c.tinta([(x, 0.82, ZP + 0.002), (x, 2.80, ZP + 0.002)], 0.045, linha="listra"), 0)
    for i in range(-24, 25):
        x = i * 0.155 + 0.078
        if abs(x) < 3.68:
            for y in (1.1, 1.7, 2.3):
                c.peca("sala", c.tinta([(x, y, ZP + 0.003), (x, y + 0.035, ZP + 0.003)], 0.02, linha="mostarda"), 0)
    c.peca("sala", c.caixa((0, 0.38, ZP + 0.01), (2 * XD, 0.76, 0.06), "lambri"), 0, plano=True)
    c.peca("sala", c.caixa((0, 0.78, ZP + 0.04), (2 * XD, 0.06, 0.08), "rodape", chanfro=0.01), 0.006)
    c.peca("sala", c.caixa((0, 0.06, ZP + 0.06), (2 * XD, 0.12, 0.08), "rodape", chanfro=0.01), 0.006)
    for i in range(-13, 14):
        x = i * 0.55
        c.peca("sala", c.tinta([(x, 0.15, ZP + 0.041), (x, 0.73, ZP + 0.041)], 0.010), 0)
    for x, s in ((XE, 1), (XD, -1)):
        c.peca("sala", c.caixa((x - 0.05 * s, TETO / 2, 0.0), (0.1, TETO, 3.4), "parede"), 0, plano=True)
        c.peca("sala", c.caixa((x + 0.02 * s, 0.38, 0.0), (0.04, 0.76, 3.4), "lambri"), 0, plano=True)
    # teto: forro, moldura e vigas
    c.peca("sala", c.caixa((0, TETO + 0.05, 0.0), (2 * XD + 0.2, 0.1, 3.6), "madeira_esc"), 0, plano=True)
    c.peca("sala", c.caixa((0, 2.86, ZP + 0.07), (2 * XD, 0.14, 0.14), "rodape", chanfro=0.015), 0.008, plano=True)
    for x in (-3.0, -1.0, 1.0, 3.0):
        c.peca("sala", c.caixa((x, 2.85, -0.7), (0.22, 0.16, 1.9), "madeira_esc", chanfro=0.015), 0.008, plano=True)

    # ---------------------------------------------- tapete felpudo oval
    tap = c.cilindro((0, 0.0, 0.25), 0.025, 1.45, "tapete", segs=48)
    c.mover(tap, escala=(1.0, 1.0, 0.50), pivo=(0, 0, 0.25))
    c.peca("sala", tap, 0.008)
    r1 = c.toro((0, 0.03, 0.25), 1.26, 0.022, "terracota", segs=36, segs_tubo=3)
    c.mover(r1, escala=(1, 1, 0.50), pivo=(0, 0, 0.25))
    c.peca("sala", r1, 0)
    r2 = c.toro((0, 0.03, 0.25), 1.0, 0.014, "mostarda", segs=36, segs_tubo=3)
    c.mover(r2, escala=(1, 1, 0.50), pivo=(0, 0, 0.25))
    c.peca("sala", r2, 0)
    pom = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        pom.append(c.esfera((1.45 * math.cos(a), 0.03, 0.25 + 0.725 * math.sin(a)), 0.04,
                            "terracota" if k % 2 else "mostarda", segs=6, aneis=4, escala=(1, 0.8, 1)))
    c.peca("sala", c.juntar_obs(pom), 0.0)
    for k in range(24):  # tufos
        a = 2 * math.pi * (k + 0.5) / 24
        r = 0.72 + 0.1 * (k % 2)
        c.peca("sala", c.tinta([(r * math.cos(a) - 0.04, 0.03, 0.25 + 0.5 * r * math.sin(a)),
                                (r * math.cos(a) + 0.04, 0.03, 0.25 + 0.5 * r * math.sin(a))], 0.012,
                               normal=(0, 1, 0), linha="listra"), 0)

    # =================================================== janela com céu por período (centro)
    jx, jy, jw, jh = 0.20, 1.86, 1.50, 1.10
    zj = ZP + 0.02
    for per, ceu, col in (("dia", "ceu_dia", "col_dia"), ("tarde", "ceu_tarde", "col_tarde"),
                          ("noite", "ceu_noite", "col_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((jx, jy, zj), (jw, jh, 0.02), ceu), 0, luz=True)
        for (dx, rr, hh) in ((-0.45, 0.62, 0.30), (0.40, 0.70, 0.36), (0.05, 0.50, 0.22)):
            xa, xb = max(-jw / 2, dx - rr), min(jw / 2, dx + rr)
            arco = [(xa + (xb - xa) * i / 14, hh * math.sqrt(max(0.0, 1 - ((xa + (xb - xa) * i / 14 - dx) / rr) ** 2)))
                    for i in range(15)]
            perf = [(jx + xb, jy - jh / 2), (jx + xb, jy - jh / 2 + arco[-1][1])] + \
                   [(jx + x, jy - jh / 2 + y) for x, y in arco[::-1][1:-1]] + \
                   [(jx + xa, jy - jh / 2 + arco[0][1]), (jx + xa, jy - jh / 2)]
            perf = [(jx + xa, jy - jh / 2), (jx + xb, jy - jh / 2)] + [(jx + x, jy - jh / 2 + y) for x, y in arco[::-1]]
            c.peca(g, c.extrudar(perf, 0.01, col, origem=(0, 0, zj + 0.015 + 0.002 * dx)), 0, luz=True)
    c.peca("ceu_dia", c.cilindro((jx + 0.42, jy + 0.30, zj + 0.012), 0.005, 0.13, "sol", eixo="z", segs=20), 0, luz=True)
    # nuvens atravessando a janela (somem/aparecem na borda por escala)
    ini, fim = -jw / 2 + 0.16, jw / 2 - 0.16
    for k, (y, esc) in enumerate(((0.28, 1.0), (0.08, 0.75), (0.36, 0.6))):
        g = c.grupo(f"nuvem{k}", pivo=(jx, jy + y, zj + 0.03), periodo="dia")
        bolas = [c.esfera((jx + dx * esc, jy + y + dy * esc, zj + 0.03), r * esc, "nuvem", segs=10, aneis=6,
                          escala=(1, 1, 0.15)) for dx, dy, r in ((0, 0, 0.09), (0.09, 0.02, 0.07), (-0.09, 0.0, 0.065),
                                                                 (0.04, 0.05, 0.07))]
        c.peca(g, c.juntar_obs(bolas), 0, luz=True)
        fase = k / 3.0
        qw = int(round(LOOP * (1 - fase)))
        qs = sorted(set(range(0, LOOP + 1, 12)) | ({qw, qw + 1} if 0 < qw < LOOP else set()))
        tx, te = [], []
        for q in qs:
            f = ((q / LOOP + fase) % 1.0)
            if 0 < qw < LOOP and q == qw:
                f = 1.0
            tx.append((q, lerp(ini, fim, f)))
            te.append((q, max(0.001, math.sin(math.pi * f) ** 0.6)))
        c.chaves_multi(g, {("pos", "x"): tx, ("esc", "xyz"): te}, interp="LINEAR")
    # passarinho que pousa no peitoril (evento)
    sy_ = jy - jh / 2 - 0.10 + 0.03  # topo do peitoril
    bz = ZP + 0.18
    bx0 = jx - 0.34
    g = c.grupo("passarinho", pivo=(bx0, sy_, bz), periodo="dia")
    ave = [c.esfera((bx0, sy_ + 0.055, bz), 0.052, "teal", segs=12, aneis=8, escala=(1.15, 1.0, 0.9)),
           c.esfera((bx0 + 0.05, sy_ + 0.095, bz), 0.034, "teal", segs=10, aneis=6),
           c.cilindro((bx0 + 0.075, sy_ + 0.095, bz), 0.035, 0.012, "ouro", eixo="x", r_topo=0.002, segs=6),
           c.extrudar([(0, 0), (-0.08, 0.03), (-0.08, -0.01)], 0.012, "madeira_esc", origem=(bx0 - 0.05, sy_ + 0.05, bz)),
           c.esfera((bx0 - 0.005, sy_ + 0.05, bz + 0.035), 0.03, "creme", segs=8, aneis=5, escala=(1.3, 0.8, 0.5))]
    c.peca(g, c.juntar_obs(ave), 0.005)
    c.peca(g, c.esfera((bx0 + 0.062, sy_ + 0.105, bz + 0.026), 0.008, "preto", segs=6, aneis=4), 0)
    for dx in (-0.015, 0.02):
        c.peca(g, c.cilindro((bx0 + dx, sy_, bz), 0.012, 0.004, "ouro", segs=4), 0)
    # voo de entrada (de cima/direita), pouso, pulinhos, voo de saída (para cima/esquerda)
    c.chaves_multi(g, {
        ("pos", "x"): [(0, 0.62), (30, 0.62), (36, 0.40), (52, 0.0), (58, 0.0), (130, 0.0), (140, -0.02),
                       (156, -0.12), (166, -0.40), (170, -0.60), (LOOP, -0.60)],
        ("pos", "y"): [(0, 0.55), (30, 0.55), (36, 0.62), (52, 0.04), (58, 0.0), (74, 0.0), (80, 0.04), (86, 0.0),
                       (92, 0.0), (98, 0.04), (104, 0.0), (130, 0.0), (140, 0.04), (156, 0.35), (166, 0.62),
                       (170, 0.66), (LOOP, 0.66)],
        ("rot", "z"): [(0, 0), (36, 18), (52, -10), (58, 0), (130, 0), (140, 10), (166, 20), (LOOP, 20)],
        ("esc", "xyz"): [(0, 0.001), (30, 0.001), (36, 1.0), (162, 1.0), (170, 0.001), (LOOP, 0.001)]},
        interp="LINEAR")
    # tarde: sol se pondo
    g = c.grupo("sol_tarde", pivo=(jx + 0.2, jy - 0.12, zj + 0.01), periodo="tarde")
    c.peca(g, c.cilindro((jx + 0.2, jy - 0.12, zj + 0.01), 0.004, 0.22, "sol", eixo="z", segs=24), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    for k, (dx, dy, e) in enumerate(((-0.35, 0.30, 0.8), (0.30, 0.38, 0.6))):
        g = c.grupo(f"nuvem_t{k}", pivo=(jx + dx, jy + dy, zj + 0.03), periodo="tarde")
        bolas = [c.esfera((jx + dx + a * e, jy + dy + b * e, zj + 0.03), r * e, "nuvem", segs=10, aneis=6,
                          escala=(1.2, 0.7, 0.15)) for a, b, r in ((0, 0, 0.09), (0.1, 0.01, 0.07), (-0.09, 0, 0.06))]
        c.peca(g, c.juntar_obs(bolas), 0, luz=True)
        c.oscilar(g, "pos", "x", 0.05, ciclos=1, fase=k * 0.5)
    # noite: lua, estrelas, vaga-lumes
    c.peca("ceu_noite", c.cilindro((jx - 0.40, jy + 0.30, zj + 0.012), 0.005, 0.13, "lua", eixo="z", segs=20), 0, luz=True)
    c.peca("ceu_noite", c.cilindro((jx - 0.35, jy + 0.34, zj + 0.016), 0.005, 0.11, "ceu_noite", eixo="z", segs=20), 0,
           luz=True)
    estrelas = [(-0.05, 0.40), (0.38, 0.42), (0.58, 0.30), (0.62, 0.05), (-0.65, 0.08)]
    for k, (x, y) in enumerate(estrelas):
        g = c.grupo(f"estrela{k}", pivo=(jx + x, jy + y, zj + 0.02), periodo="noite")
        pts = [(jx + x + a * 0.032, jy + y + b * 0.032, zj + 0.02) for a, b in estrela(1.0, 0.4)]
        c.peca(g, c.poligonos([pts], "lua"), 0, luz=True)
        c.oscilar(g, "esc", "xyz", 0.5, ciclos=[1, 2, 3, 2, 1][k], fase=k * 0.13)
    for k, (x, y, ph) in enumerate(((-0.45, -0.25, 0), (0.0, -0.30, 1), (0.50, -0.25, 2))):
        g = c.grupo(f"vagalume{k}", pivo=(jx + x, jy + y, zj + 0.04), periodo="noite")
        c.peca(g, c.esfera((jx + x, jy + y, zj + 0.04), 0.016, "amarelo_luz", segs=6, aneis=4), 0, luz=True)
        c.oscilar_multi(g, [("pos", "x", 0.10, 1 + ph % 2, ph * 0.2), ("pos", "y", 0.07, 2, ph * 0.13),
                            ("esc", "xyz", 0.45, 4 + ph % 3, ph * 0.31)])

    # moldura, peitoril, vaso
    mold = []
    t = 0.07
    for (cx, cy, w, h) in ((jx, jy + jh / 2 + t / 2, jw + 2 * t, t), (jx, jy - jh / 2 - t / 2, jw + 2 * t, t),
                           (jx - jw / 2 - t / 2, jy, t, jh), (jx + jw / 2 + t / 2, jy, t, jh),
                           (jx, jy, 0.04, jh), (jx, jy, jw, 0.04)):
        mold.append(c.caixa((cx, cy, ZP + 0.05), (w, h, 0.07), "creme", chanfro=0.012))
    c.peca("sala", c.juntar_obs(mold), 0.010, plano=True)
    c.peca("sala", c.caixa((jx, jy - jh / 2 - 0.10, ZP + 0.13), (jw + 0.3, 0.06, 0.24), "madeira", chanfro=0.015), 0.010)
    c.peca("sala", c.cilindro((jx + 0.52, jy - jh / 2 - 0.07, ZP + 0.14), 0.12, 0.06, "terracota", r_topo=0.075), 0.007)
    cac = c.tubo([(jx + 0.52, jy - jh / 2 + 0.04, ZP + 0.14), (jx + 0.52, jy - jh / 2 + 0.16, ZP + 0.14),
                  (jx + 0.52, jy - jh / 2 + 0.22, ZP + 0.14)], [0.045, 0.04, 0.01], segs=10, linhas="verde")
    c.peca("sala", c.subdiv(cac), 0.007)
    for dx in (-0.017, 0.017):  # florzinha no cacto
        c.peca("sala", c.esfera((jx + 0.52 + dx * 3, jy - jh / 2 + 0.17, ZP + 0.185), 0.016, "vinho", segs=6, aneis=4), 0)
    # cortinas
    for lado in (-1, 1):
        px_ = jx + lado * (jw / 2 + 0.16)
        g = c.grupo(f"cortina{'e' if lado < 0 else 'd'}", pivo=(px_, jy + jh / 2 + 0.16, ZP + 0.16))

        def ond(s, t, px_=px_, lado=lado):
            x = px_ + (s - 0.5) * 0.36
            z = ZP + 0.16 + 0.035 * math.sin(s * 5 * math.pi)
            y = jy + jh / 2 + 0.16 - t * (jh + 0.42)
            return (x + lado * 0.05 * t * t, y, z)
        cort = c.folha(ond, 7, 4, "vinho")
        c.peca(g, c.solidify(cort, 0.02), 0.008)
        c.oscilar_multi(g, [("rot", "z", 2.2 * lado, 1, 0.0), ("rot", "x", 2.5, 2, 0.25)])
    c.peca("sala", c.cilindro((jx - jw / 2 - 0.42, jy + jh / 2 + 0.18, ZP + 0.17), jw + 0.84, 0.02, "madeira_esc",
                              eixo="x", segs=8), 0.006)
    for x in (jx - jw / 2 - 0.44, jx + jw / 2 + 0.44):
        c.peca("sala", c.esfera((x, jy + jh / 2 + 0.18, ZP + 0.17), 0.04, "ouro", segs=10, aneis=6), 0.006)

    # =================================================== lareira (direita)
    fx = 1.70
    # blocos de tijolo / chaminé
    c.peca("sala", c.caixa((fx, 0.03, -1.30), (1.50, 0.06, 0.80), "cinza", chanfro=0.01), 0.008, plano=True)  # soleira
    for lado in (-1, 1):
        c.peca("sala", c.caixa((fx + lado * 0.44, 0.38, -1.45), (0.22, 0.64, 0.30), "tijolo", chanfro=0.01), 0.010,
               plano=True)
    c.peca("sala", c.caixa((fx, 0.74, -1.45), (1.10, 0.20, 0.30), "tijolo", chanfro=0.01), 0.010, plano=True)
    c.peca("sala", c.caixa((fx, 1.82, -1.50), (0.86, 1.90, 0.20), "tijolo", chanfro=0.01), 0.010, plano=True)
    c.peca("sala", c.caixa((fx, 0.38, -1.57), (0.66, 0.64, 0.04), "preto"), 0)
    c.peca("sala", c.caixa((fx, 0.06 + 0.02, -1.45), (0.66, 0.04, 0.30), "rodape"), 0)
    # tijolinhos
    for r in range(20):
        y = 0.92 + r * 0.095
        if y > 2.72:
            break
        c.peca("sala", c.tinta([(fx - 0.43, y, -1.399), (fx + 0.43, y, -1.399)], 0.008), 0)
        off = 0.0 if r % 2 else 0.11
        for k in range(-3, 4):
            x = fx + k * 0.22 + off
            if abs(x - fx) < 0.42:
                c.peca("sala", c.tinta([(x, y, -1.399), (x, y + 0.095, -1.399)], 0.008), 0)
    for r in range(6):
        y = 0.1 + r * 0.095
        for lado in (-1, 1):
            c.peca("sala", c.tinta([(fx + lado * 0.44 - 0.1, y, -1.299), (fx + lado * 0.44 + 0.1, y, -1.299)], 0.008), 0)
    # prateleira (consolo)
    c.peca("sala", c.caixa((fx, 0.90, -1.43), (1.34, 0.07, 0.36), "madeira_esc", chanfro=0.015), 0.010, plano=True)
    # lenha
    for (dx, dz, r_, rot) in ((-0.10, -1.47, 0.055, 0), (0.12, -1.47, 0.055, 0), (0.0, -1.46, 0.05, 0)):
        c.peca("sala", c.cilindro((fx + dx - 0.20, 0.10, dz), 0.40, r_, "madeira_esc", eixo="x", segs=8, linha_topo="madeira"),
               0.006)
    c.peca("sala", c.cilindro((fx - 0.12, 0.18, -1.52), 0.34, 0.05, "madeira", eixo="x", segs=8, linha_topo="madeira_esc"),
           0.006)
    # fogo (luz) : brasas + chamas
    g = c.grupo("brasas", pivo=(fx, 0.12, -1.47))
    for k in range(7):
        x = fx - 0.26 + k * 0.088
        c.peca(g, c.esfera((x, 0.11, -1.43 + 0.02 * (k % 2)), 0.032, "laranja_luz" if k % 2 else "amarelo_luz", segs=6,
                           aneis=4, escala=(1, 0.7, 1)), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.12, ciclos=6)
    flames = [(-0.16, 0.30, 0.17, 5, 0.0), (0.0, 0.42, 0.21, 6, 0.3), (0.16, 0.32, 0.17, 4, 0.6)]
    for k, (dx, h, w, ciclos, fase) in enumerate(flames):
        px_ = fx + dx
        g = c.grupo(f"chama{k}", pivo=(px_, 0.14, -1.44))
        perf = [(-w * 0.55, 0), (-w * 0.5, 0.25 * h), (-w * 0.25, 0.55 * h), (-0.04 * w, 0.82 * h), (0.0, h),
                (w * 0.18, 0.7 * h), (w * 0.45, 0.45 * h), (w * 0.55, 0.22 * h), (w * 0.5, 0)]
        c.peca(g, c.extrudar(perf, 0.03, "laranja_luz", origem=(px_, 0.14, -1.44)), 0, luz=True)
        perf2 = [(a * 0.55, b * 0.62) for a, b in perf]
        c.peca(g, c.extrudar(perf2, 0.03, "amarelo_luz", origem=(px_, 0.14, -1.415)), 0, luz=True)
        c.oscilar_multi(g, [("esc", "y", 0.16, ciclos, fase), ("esc", "x", 0.10, ciclos + 2, fase + 0.2),
                            ("rot", "z", 5, ciclos - 1 if ciclos > 4 else 3, fase)])
    for k, (per, alt, off) in enumerate(((60, 0.55, 0), (120, 0.75, 40))):
        g = c.grupo(f"faisca{k}", pivo=(fx - 0.10 + k * 0.10, 0.45, -1.44))
        c.peca(g, c.cilindro((fx - 0.10 + k * 0.10, 0.45, -1.44), 0.012, 0.014, "amarelo_luz", segs=4), 0, luz=True)
        c.chaves_multi(g, trilha_subida(off, per, alt, 0.05, passo=4, pico=1.0), interp="LINEAR")
    # consolo: velas, porta-retrato, relógio de mesa, vasinho
    for lado in (-1, 1):
        cx_ = fx + lado * 0.50
        c.peca("sala", c.cilindro((cx_, 0.935, -1.43), 0.16, 0.025, "creme", segs=10), 0.005)
        c.peca("sala", c.cilindro((cx_, 0.935, -1.43), 0.02, 0.05, "ouro", segs=10, r_topo=0.035), 0.004)
        g = c.grupo(f"vela{'e' if lado < 0 else 'd'}", pivo=(cx_, 1.10, -1.43))
        c.peca(g, c.extrudar([(-0.014, 0), (0, 0.06), (0.014, 0)], 0.01, "laranja_luz", origem=(cx_, 1.10, -1.43)), 0,
               luz=True)
        c.oscilar_multi(g, [("esc", "y", 0.2, 6, 0.0 if lado < 0 else 0.4), ("rot", "z", 8, 4, 0.2)])
    fr = c.caixa((fx - 0.12, 1.07, -1.43), (0.22, 0.26, 0.03), "madeira", chanfro=0.008, rot=(-8, 0, 0))
    c.peca("sala", fr, 0.006)
    c.peca("sala", c.caixa((fx - 0.12, 1.07, -1.414), (0.15, 0.19, 0.005), "mostarda", rot=(-8, 0, 0)), 0)
    c.peca("sala", c.esfera((fx - 0.12, 1.08, -1.411), 0.04, "teal", segs=8, aneis=5, escala=(1, 1, 0.1)), 0)
    c.peca("sala", c.cilindro((fx + 0.13, 0.935, -1.46), 0.10, 0.045, "teal", r_topo=0.06, segs=10), 0.006)
    for a in (-30, 0, 30):
        c.peca("sala", c.tubo([(fx + 0.13, 1.03, -1.46), (fx + 0.13 + 0.05 * math.sin(math.radians(a)), 1.12, -1.46)],
                              0.008, segs=4, linhas="verde"), 0)
        c.peca("sala", c.esfera((fx + 0.13 + 0.06 * math.sin(math.radians(a)), 1.14, -1.46), 0.025,
                                "vinho" if a else "mostarda", segs=6, aneis=4), 0.004)
    # prato decorativo na chaminé (âncora porta)
    c.peca("sala", c.cilindro((fx, 1.72, -1.405), 0.02, 0.21, "creme", eixo="z", segs=24), 0.008)
    c.peca("sala", c.cilindro((fx, 1.72, -1.39), 0.015, 0.16, "teal", eixo="z", segs=24), 0)
    c.peca("sala", c.cilindro((fx, 1.72, -1.375), 0.012, 0.09, "mostarda", eixo="z", segs=20), 0)
    c.peca("sala", c.cilindro((fx, 1.72, -1.365), 0.012, 0.04, "vinho", eixo="z", segs=12), 0)

    # =================================================== cama (esquerda)
    bx1, bx2 = -2.50, -1.20
    bzc = -1.06
    bw = 0.92
    c.peca("sala", c.caixa(((bx1 + bx2) / 2, 0.13, bzc), (bx2 - bx1, 0.18, bw), "madeira", chanfro=0.02), 0.010, plano=True)
    for x in (bx1 + 0.06, bx2 - 0.06):
        for z in (bzc - bw / 2 + 0.05, bzc + bw / 2 - 0.05):
            c.peca("sala", c.caixa((x, 0.03, z), (0.07, 0.06, 0.07), "madeira_esc"), 0.005)
    c.peca("sala", c.caixa(((bx1 + bx2) / 2, 0.27, bzc), (bx2 - bx1 - 0.05, 0.12, bw - 0.05), "creme", chanfro=0.035, seg=2),
           0.010)
    c.peca("sala", c.caixa((bx1 + 0.03, 0.46, bzc), (0.07, 0.66, bw + 0.04), "madeira_esc", chanfro=0.02), 0.010, plano=True)
    c.peca("sala", c.caixa((bx1 + 0.03, 0.82, bzc), (0.08, 0.10, bw + 0.08), "madeira", chanfro=0.03), 0.010)
    for z in (bzc - bw / 2 - 0.02, bzc + bw / 2 + 0.02):
        c.peca("sala", c.esfera((bx1 + 0.03, 0.89, z), 0.04, "ouro", segs=8, aneis=6), 0.005)
    c.peca("sala", c.caixa((bx2 - 0.02, 0.30, bzc), (0.06, 0.30, bw + 0.04), "madeira_esc", chanfro=0.02), 0.010, plano=True)
    # travesseiros
    c.peca("sala", c.esfera((bx1 + 0.28, 0.43, bzc - 0.02), 0.20, "creme", segs=14, aneis=8, escala=(0.9, 0.42, 1.55)),
           0.010)
    c.peca("sala", c.esfera((bx1 + 0.42, 0.50, bzc + 0.22), 0.13, "mostarda", segs=12, aneis=8, escala=(0.9, 0.55, 0.9)),
           0.008)
    # ursinho de pelúcia
    ux, uz = bx1 + 0.55, bzc + 0.05
    urso = [c.esfera((ux, 0.43, uz), 0.075, "madeira", segs=10, aneis=7, escala=(1, 1.05, 0.95)),
            c.esfera((ux, 0.545, uz + 0.01), 0.058, "madeira", segs=10, aneis=7),
            c.esfera((ux - 0.04, 0.595, uz + 0.01), 0.022, "madeira", segs=6, aneis=4),
            c.esfera((ux + 0.04, 0.595, uz + 0.01), 0.022, "madeira", segs=6, aneis=4),
            c.esfera((ux - 0.07, 0.43, uz + 0.04), 0.03, "madeira", segs=6, aneis=4),
            c.esfera((ux + 0.07, 0.43, uz + 0.04), 0.03, "madeira", segs=6, aneis=4),
            c.esfera((ux, 0.53, uz + 0.06), 0.025, "creme", segs=6, aneis=4)]
    c.peca("sala", c.juntar_obs(urso), 0.006)
    for dx in (-0.02, 0.02):
        c.peca("sala", c.esfera((ux + dx, 0.56, uz + 0.065), 0.008, "preto", segs=4, aneis=3), 0)
    c.peca("sala", c.esfera((ux, 0.535, uz + 0.082), 0.01, "preto", segs=4, aneis=3), 0)
    # cobertor "respirando"
    gx0, gx1 = bx1 + 0.62, bx2 - 0.02
    g = c.grupo("cobertor", pivo=(-2.9, 0.34, bzc))

    def cob(s, t):
        x = lerp(gx0, gx1, s)
        ond = 0.012 * math.sin(s * 9) * math.sin(t * math.pi)
        if t < 0.78:
            u = t / 0.78
            z = lerp(bzc - bw / 2 + 0.02, bzc + bw / 2 + 0.05, u)
            y = 0.345 + 0.035 * math.sin(math.pi * u) ** 0.7 + ond
        else:
            u = (t - 0.78) / 0.22
            z = bzc + bw / 2 + 0.05 + 0.015 * u
            y = 0.345 - 0.17 * u - 0.01 * math.sin(s * 14) * u
        return (x, y, z)
    c.peca(g, c.solidify(c.folha(cob, 12, 7, "mostarda"), 0.03), 0.010)
    c.peca(g, c.caixa((gx0 + 0.07, 0.385, bzc), (0.13, 0.02, bw + 0.02), "terracota", chanfro=0.008), 0.006)
    for k in range(5):
        c.peca(g, c.tinta([(gx0 + 0.20 + k * 0.20, 0.381, bzc - bw / 2 + 0.06), (gx0 + 0.20 + k * 0.20, 0.381, bzc + bw / 2 - 0.05)],
                          0.025, normal=(0, 1, 0), linha="terracota", afasta=0.02), 0)
    c.oscilar(g, "esc", "y", 0.05, ciclos=4)
    # Zzz à noite
    zpts = [(-0.5, 0.5), (0.5, 0.5), (0.5, 0.33), (-0.15, -0.33), (0.5, -0.33), (0.5, -0.5), (-0.5, -0.5), (-0.5, -0.33),
            (0.15, 0.33), (-0.5, 0.33)]
    for k, (sz_, off) in enumerate(((0.12, 0), (0.18, 40))):
        px_, py_ = bx1 + 0.40 + k * 0.06, 0.95 + k * 0.05
        g = c.grupo(f"zzz{k}", pivo=(px_, py_, bzc + 0.2), periodo="noite")
        c.peca(g, c.extrudar([(a * sz_, b * sz_) for a, b in zpts], 0.02, "lua", origem=(px_, py_, bzc + 0.2)), 0,
               luz=True)
        c.chaves_multi(g, trilha_subida(off, 80, 0.50, 0.06, passo=4, pico=1.0), interp="LINEAR")
    # cabeceira: quadros
    for (qx, qy, w, h, cor) in ((-2.20, 1.55, 0.34, 0.26, "teal"), (-1.78, 1.72, 0.24, 0.30, "vinho"),
                                (-1.50, 1.47, 0.20, 0.20, "mostarda")):
        c.peca("sala", c.caixa((qx, qy, ZP + 0.03), (w, h, 0.04), "madeira_esc", chanfro=0.008), 0.008)
        c.peca("sala", c.caixa((qx, qy, ZP + 0.052), (w - 0.06, h - 0.06, 0.006), cor), 0)
        c.peca("sala", c.tinta([(qx - w / 4, qy - h / 5, ZP + 0.056), (qx, qy + h / 6, ZP + 0.056),
                                (qx + w / 4, qy - h / 5, ZP + 0.056)], 0.014, linha="creme", afasta=0.0), 0)
    # móbile de estrelas
    mxx, mzz = -1.85, -1.05
    c.peca("sala", c.cilindro((mxx, 2.30, mzz), 0.60, 0.006, "rodape", segs=4), 0)
    g = c.grupo("mobile", pivo=(mxx, 2.30, mzz))
    c.peca(g, c.cilindro((mxx - 0.24, 2.30, mzz), 0.48, 0.012, "madeira", eixo="x", segs=6), 0.004)
    c.peca(g, c.cilindro((mxx, 2.30, mzz - 0.20), 0.40, 0.012, "madeira", eixo="z", segs=6), 0.004)
    cores = ["mostarda", "vinho", "teal", "terracota"]
    for k, (dx, dz) in enumerate(((-0.24, 0), (0.24, 0), (0, -0.20), (0, 0.20))):
        yy = 2.14 - 0.04 * (k % 2)
        c.peca(g, c.cilindro((mxx + dx, yy, mzz + dz), 0.16, 0.003, "rodape", segs=3), 0)
        c.peca(g, c.extrudar(estrela(0.06, 0.026), 0.025, cores[k], origem=(mxx + dx, yy - 0.01, mzz + dz)), 0.005)
    c.girar(g, "y", 1)

    # mesinha de cabeceira + abajur
    tx_, tz_ = -0.92, -1.28
    c.peca("sala", c.caixa((tx_, 0.37, tz_), (0.40, 0.04, 0.34), "madeira", chanfro=0.012), 0.008, plano=True)
    c.peca("sala", c.caixa((tx_, 0.19, tz_), (0.34, 0.34, 0.28), "madeira_esc", chanfro=0.01), 0.008, plano=True)
    c.peca("sala", c.caixa((tx_, 0.25, tz_ + 0.145), (0.28, 0.12, 0.01), "madeira"), 0)
    c.peca("sala", c.esfera((tx_, 0.25, tz_ + 0.16), 0.016, "ouro", segs=6, aneis=4), 0.004)
    c.peca("sala", c.caixa((tx_, 0.13, tz_ + 0.145), (0.28, 0.12, 0.01), "madeira"), 0)
    c.peca("sala", c.esfera((tx_, 0.13, tz_ + 0.16), 0.016, "ouro", segs=6, aneis=4), 0.004)
    c.peca("sala", c.cilindro((tx_, 0.39, tz_), 0.05, 0.075, "terracota", r_topo=0.05, segs=14), 0.006)
    c.peca("sala", c.cilindro((tx_, 0.44, tz_), 0.16, 0.018, "ouro", segs=8), 0.004)
    shade = c.cilindro((tx_, 0.58, tz_), 0.19, 0.12, "creme", r_topo=0.07, segs=16, tampa=False)
    c.peca("sala", c.solidify(shade, 0.012), 0.008)
    c.peca("sala", c.esfera((tx_, 0.59, tz_), 0.035, "amarelo_luz", segs=8, aneis=6), 0, luz=True)
    g = c.grupo("abajur_luz", pivo=(tx_, 0.58, tz_), periodo="noite")
    shade2 = c.cilindro((tx_, 0.575, tz_), 0.20, 0.135, "amarelo_luz", r_topo=0.082, segs=16, tampa=False)
    c.peca(g, c.solidify(shade2, 0.012), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.02, ciclos=3)
    # despertador / livro na mesinha
    c.peca("sala", c.caixa((tx_ + 0.12, 0.415, tz_ + 0.04), (0.10, 0.04, 0.13), "vinho", chanfro=0.006, rot=(0, 15, 0)), 0.005)
    c.peca("sala", c.caixa((tx_ + 0.12, 0.438, tz_ + 0.04), (0.09, 0.012, 0.115), "creme", rot=(0, 15, 0)), 0)
    # chinelos
    for k, dx in enumerate((-0.0, 0.20)):
        x, z = -2.25 + dx, -0.25 + 0.04 * k
        c.peca("sala", c.esfera((x, 0.035, z), 0.075, "tapete", segs=10, aneis=6, escala=(0.75, 0.45, 1.5)), 0.006)
        c.peca("sala", c.esfera((x, 0.058, z + 0.07), 0.062, "terracota", segs=10, aneis=6, escala=(0.9, 0.55, 0.9)), 0.006)
        c.peca("sala", c.esfera((x, 0.06, z + 0.04), 0.05, "vinho", segs=8, aneis=5, escala=(1, 0.5, 0.8)), 0)

    # =================================================== cuco (parede, esquerda da janela)
    kx, ky = -0.95, 2.25
    kz = ZP + 0.07
    c.peca("sala", c.caixa((kx, ky, kz), (0.34, 0.30, 0.12), "madeira", chanfro=0.012), 0.008, plano=True)
    c.peca("sala", c.extrudar([(-0.22, 0), (0, 0.17), (0.22, 0), ], 0.15, "madeira_esc", origem=(kx, ky + 0.15, kz)), 0.008)
    c.peca("sala", c.cilindro((kx, ky + 0.34, kz + 0.07), 0.02, 0.025, "ouro", segs=8), 0.004)
    c.peca("sala", c.cilindro((kx, ky - 0.03, kz + 0.062), 0.012, 0.075, "creme", eixo="z", segs=18), 0.004)
    # portinha da casinha (acima do mostrador)
    c.peca("sala", c.caixa((kx, ky + 0.115, kz + 0.062), (0.11, 0.11, 0.01), "preto"), 0)
    g = c.grupo("cuco_ave", pivo=(kx, ky + 0.115, kz + 0.06))
    ave = [c.esfera((kx, ky + 0.115, kz + 0.07), 0.026, "vinho", segs=8, aneis=6),
           c.esfera((kx, ky + 0.145, kz + 0.07), 0.018, "vinho", segs=8, aneis=5),
           c.cilindro((kx, ky + 0.145, kz + 0.085), 0.025, 0.008, "ouro", eixo="z", r_topo=0.001, segs=5)]
    c.peca(g, c.juntar_obs(ave), 0.004)
    evs = [(40, 72), (160, 192)]
    trz, tre = [(0, -0.03)], [(0, 0.001)]
    for a, b in evs:
        trz += [(a, -0.03), (a + 8, 0.0), (a + 14, 0.03), (b - 6, 0.03), (b, -0.03)]
        tre += [(a, 0.001), (a + 6, 1.0), (b - 4, 1.0), (b, 0.001)]
    trz.append((LOOP, -0.03)); tre.append((LOOP, 0.001))
    c.chaves_multi(g, {("pos", "z"): trz, ("esc", "xyz"): tre}, interp="LINEAR")
    g = c.grupo("cuco_porta", pivo=(kx - 0.055, ky + 0.115, kz + 0.07))
    c.peca(g, c.caixa((kx, ky + 0.115, kz + 0.07), (0.11, 0.11, 0.014), "madeira", chanfro=0.004), 0.004)
    c.peca(g, c.esfera((kx, ky + 0.115, kz + 0.082), 0.011, "ouro", segs=6, aneis=4), 0)
    pr = []
    for a, b in evs:
        pr += [(a - 8, 0), (a, 0), (a + 8, -95), (b - 6, -95), (b + 2, 0)]
    c.chaves(g, "rot", "y", [(0, 0)] + pr + [(LOOP, 0)])
    # ponteiros
    for nome, comp, lg, voltas in (("cuco_hora", 0.04, 0.012, -1), ("cuco_min", 0.062, 0.008, -4)):
        g = c.grupo(nome, pivo=(kx, ky - 0.03, kz + 0.07))
        c.peca(g, c.caixa((kx, ky - 0.03 + comp / 2, kz + 0.07), (lg, comp, 0.004), "preto"), 0)
        c.girar(g, "z", voltas)
    # pesos e pêndulo
    g = c.grupo("cuco_pendulo", pivo=(kx, ky - 0.15, kz + 0.02))
    c.peca(g, c.cilindro((kx, ky - 0.42, kz + 0.02), 0.27, 0.005, "ouro", segs=4), 0)
    c.peca(g, c.cilindro((kx, ky - 0.47, kz + 0.02), 0.025, 0.055, "ouro", segs=14, eixo="z"), 0.005)
    c.oscilar(g, "rot", "z", 14, ciclos=5)
    for dx, alt in ((-0.09, 0.0), (0.09, 0.05)):
        c.peca("sala", c.cilindro((kx + dx, ky - 0.15 - alt, kz + 0.0), 0.15 + alt, 0.003, "rodape", segs=3), 0)
        c.peca("sala", c.extrudar([(0, 0), (0.03, 0.05), (0.0, 0.07), (-0.03, 0.05)], 0.03, "madeira",
                                  origem=(kx + dx, ky - 0.31 - alt, kz + 0.0)), 0.005)

    # =================================================== aquário sobre armário (esquerda do centro)
    ax, az = -3.28, -1.30
    c.peca("sala", c.caixa((ax, 0.24, az), (0.70, 0.48, 0.36), "madeira_esc", chanfro=0.015), 0.010, plano=True)
    for lado in (-1, 1):
        c.peca("sala", c.caixa((ax + lado * 0.17, 0.24, az + 0.185), (0.30, 0.38, 0.01), "madeira"), 0)
        c.peca("sala", c.esfera((ax + lado * 0.17, 0.26, az + 0.20), 0.016, "ouro", segs=6, aneis=4), 0.004)
    c.peca("sala", c.caixa((ax, 0.49, az), (0.76, 0.03, 0.40), "madeira", chanfro=0.01), 0.008, plano=True)
    tw, th, tz0 = 0.60, 0.42, 0.51
    c.peca("sala", c.caixa((ax, tz0 + th / 2, az - 0.14), (tw, th, 0.02), "agua"), 0, luz=True)
    c.peca("sala", c.caixa((ax, tz0 + 0.03, az), (tw, 0.05, 0.30), "creme", chanfro=0.01), 0.006)
    for lado in (-1, 1):
        c.peca("sala", c.caixa((ax + lado * (tw / 2), tz0 + th / 2, az + 0.12), (0.025, th, 0.025), "brilho"), 0.004)
        c.peca("sala", c.caixa((ax + lado * (tw / 2), tz0 + th / 2, az - 0.12), (0.025, th, 0.025), "brilho"), 0.004)
    c.peca("sala", c.caixa((ax, tz0 + th, az + 0.12), (tw + 0.02, 0.025, 0.025), "brilho"), 0.004)
    c.peca("sala", c.caixa((ax, tz0 + th, az - 0.12), (tw + 0.02, 0.025, 0.025), "brilho"), 0.004)
    c.peca("sala", c.caixa((ax, tz0 + th + 0.015, az), (tw + 0.04, 0.03, 0.30), "madeira_esc", chanfro=0.01), 0.006)
    c.peca("sala", c.cilindro((ax + 0.12, tz0 + th + 0.03, az), 0.03, 0.02, "amarelo_luz", segs=8), 0, luz=True)
    c.peca("sala", c.cilindro((ax + 0.20, tz0 + 0.05, az - 0.02), 0.09, 0.055, "cinza", r_topo=0.001, segs=7), 0.005)
    c.peca("sala", c.esfera((ax - 0.18, tz0 + 0.07, az + 0.0), 0.05, "vinho", segs=8, aneis=6, escala=(1, 0.8, 1)), 0.005)
    g = c.grupo("algas", pivo=(ax - 0.24, tz0 + 0.05, az - 0.05))
    for k in range(3):
        x = ax - 0.26 + k * 0.05
        cam = [(x, tz0 + 0.05, az - 0.05), (x + 0.02, tz0 + 0.14 + 0.03 * k, az - 0.05), (x - 0.01, tz0 + 0.22 + 0.05 * k, az - 0.05)]
        c.peca(g, c.tubo(cam, 0.008, segs=5, linhas="verde"), 0.003)
        c.peca(g, c.esfera(cam[2], 0.022, "verde", segs=6, aneis=4, escala=(0.7, 1.5, 0.7)), 0.003)
    c.oscilar_multi(g, [("rot", "z", 7, 3, 0.0), ("esc", "x", 0.04, 3, 0.2)])
    # peixes
    for k, (cor, y0, sx, tam, off) in enumerate((("laranja_luz", 0.20, 0.20, 1.0, 0), ("amarelo_luz", 0.31, 0.19, 0.75, 60))):
        py = tz0 + y0
        g = c.grupo(f"peixe{k}", pivo=(ax, py, az + 0.02))
        corpo = [c.esfera((ax, py, az + 0.02), 0.045 * tam, cor, segs=10, aneis=6, escala=(1.35, 0.9, 0.55)),
                 c.extrudar([(0, 0), (-0.05 * tam, 0.04 * tam), (-0.05 * tam, -0.04 * tam)], 0.012, cor,
                            origem=(ax - 0.055 * tam, py, az + 0.02))]
        c.peca(g, c.juntar_obs(corpo), 0.0, luz=True)
        c.peca(g, c.esfera((ax + 0.05 * tam, py + 0.012 * tam, az + 0.04), 0.009 * tam, "preto", segs=4, aneis=3), 0, luz=True)
        c.peca(g, c.extrudar([(0, 0), (0.03 * tam, 0.035 * tam), (-0.02 * tam, 0.03 * tam)], 0.01, "vinho",
                             origem=(ax, py + 0.035 * tam, az + 0.02)), 0, luz=True)
        a0, a1 = 100 + off % 40, 112 + off % 40
        xs = [(0, -sx), (a0, sx), (a1, sx), (a0 + 120, -sx), (a1 + 120, -sx), (LOOP, -sx)]
        ys = [(q, 0.03 * math.sin(2 * math.pi * (q / 120.0) + k)) for q in range(0, LOOP + 1, 10)]
        rot = [(0, 0), (a0, 0), (a1, 180), (a0 + 120, 180), (a1 + 120, 360), (LOOP, 360)]
        c.chaves_multi(g, {("pos", "x"): xs, ("pos", "y"): ys, ("rot", "y"): rot}, interp="LINEAR")
    for k, (per, off, dx) in enumerate(((60, 0, 0.22),)):
        g = c.grupo(f"bolha{k}", pivo=(ax + dx - 0.32 + 0.1 * k, tz0 + 0.07, az + 0.0))
        c.peca(g, c.esfera((ax + dx - 0.32 + 0.1 * k, tz0 + 0.07, az + 0.0), 0.016 + 0.004 * k, "brilho", segs=6, aneis=4), 0.0, luz=True)
        c.chaves_multi(g, trilha_subida(off, per, 0.34, 0.02, passo=4, pico=1.0), interp="LINEAR")

    # =================================================== poltrona com manta (direita)
    ox, oz = 2.55, -0.45
    ch = [c.caixa((ox, 0.22, oz), (0.62, 0.20, 0.54), "teal", chanfro=0.05, seg=2),
          c.caixa((ox, 0.52, oz - 0.24), (0.66, 0.62, 0.14), "teal", chanfro=0.06, seg=2),
          c.caixa((ox - 0.33, 0.36, oz), (0.12, 0.34, 0.56), "teal", chanfro=0.04, seg=2),
          c.caixa((ox + 0.33, 0.36, oz), (0.12, 0.34, 0.56), "teal", chanfro=0.04, seg=2)]
    for dx in (-0.25, 0.25):
        for dz in (-0.20, 0.20):
            ch.append(c.cilindro((ox + dx, 0.0, oz + dz), 0.09, 0.03, "madeira_esc", r_topo=0.022, segs=8))
    chj = c.juntar_obs(ch)
    c.mover(chj, rot=(0, -22, 0), pivo=(ox, 0, oz))
    c.peca("sala", chj, 0.010)
    alm = c.esfera((ox, 0.40, oz - 0.06), 0.17, "mostarda", segs=12, aneis=8, escala=(1.3, 0.55, 1.0))
    c.mover(alm, rot=(0, -22, 0), pivo=(ox, 0, oz))
    c.peca("sala", alm, 0.008)
    g = c.grupo("manta", pivo=(ox + 0.33, 0.55, oz))

    def manta(s, t):
        rot_ = math.radians(-22)
        lx = 0.33 + (t - 0.5) * 0.0
        z_ = oz + (s - 0.5) * 0.46
        if t < 0.5:
            u = t / 0.5
            xx = 0.12 - 0.22 * u
            yy = 0.70 - 0.0 * u
            x_ = 0.33 - 0.0 + xx * 0.0 + (-0.12 + 0.24 * u)
            y_ = 0.54 + 0.0
            x_ = ox + 0.27 + 0.12 * u
            y_ = 0.55 + 0.02 * math.sin(s * 8) * 0.0
            y_ = 0.555
        else:
            u = (t - 0.5) / 0.5
            x_ = ox + 0.39 + 0.025 * u
            y_ = 0.555 - 0.32 * u + 0.012 * math.sin(s * 9)
        # gira junto com a poltrona
        dx, dz = x_ - ox, z_ - oz
        return (ox + dx * math.cos(rot_) + dz * math.sin(rot_), y_, oz - dx * math.sin(rot_) + dz * math.cos(rot_))
    c.peca(g, c.solidify(c.folha(manta, 8, 8, "terracota"), 0.025), 0.008)
    for k in range(4):
        pass
    c.oscilar(g, "rot", "x", 1.2, ciclos=2)

    # abajur de pé ao lado da poltrona / estante
    # =================================================== estante com porta-retratos (direita)
    ex, ew = 3.02, 0.82
    est = []
    for y in (0.0, 0.62, 1.16, 1.70):
        est.append(c.caixa((ex, y + 0.03, ZP + 0.20), (ew, 0.06, 0.34), "madeira", chanfro=0.01))
    for x in (ex - ew / 2, ex + ew / 2):
        est.append(c.caixa((x, 0.95, ZP + 0.20), (0.06, 1.9, 0.34), "madeira", chanfro=0.01))
    est.append(c.caixa((ex, 0.95, ZP + 0.04), (ew, 1.9, 0.03), "madeira_esc"))
    c.peca("sala", c.juntar_obs(est), 0.010, plano=True)
    cores_l = ["vinho", "teal", "mostarda", "terracota", "verde", "creme"]
    i = 0
    x = ex - 0.34
    while x < ex - 0.04:
        w = 0.05 + 0.025 * ((i * 7) % 3) / 2
        h = 0.34 + 0.1 * ((i * 5) % 4) / 3
        c.peca("sala", c.caixa((x + w / 2, 0.06 + h / 2, ZP + 0.21), (w, h, 0.24), cores_l[i % 6], chanfro=0.007,
                               rot=(0, 0, -(12 if i == 4 else 0))), 0.005, plano=True)
        c.peca("sala", c.tinta([(x + 0.008, 0.06 + h * 0.75, ZP + 0.331), (x + w - 0.008, 0.06 + h * 0.75, ZP + 0.331)],
                               0.012, linha="ouro", afasta=0.0), 0)
        x += w + 0.006
        i += 1
    # porta-retratos
    for (fx_, fy_, w, h, cor, rt) in ((ex - 0.28, 0.72, 0.14, 0.17, "mostarda", 6), (ex - 0.06, 0.72, 0.12, 0.14, "teal", -5),
                                      (ex + 0.22, 0.72, 0.16, 0.12, "vinho", 4),
                                      (ex - 0.22, 1.26, 0.16, 0.20, "terracota", -4), (ex + 0.08, 1.26, 0.13, 0.15, "verde", 5)):
        c.peca("sala", c.caixa((fx_, fy_ + h / 2, ZP + 0.22), (w, h, 0.025), "ouro", chanfro=0.007, rot=(-6, 0, rt)), 0.006)
        c.peca("sala", c.caixa((fx_, fy_ + h / 2, ZP + 0.235), (w - 0.036, h - 0.036, 0.005), cor, rot=(-6, 0, rt)), 0)
        c.peca("sala", c.esfera((fx_, fy_ + h / 2 + 0.01, ZP + 0.24), 0.018, "creme", segs=6, aneis=4, escala=(1, 1, 0.1)), 0)
    # topo: vasinho + planta, e livros deitados
    c.peca("sala", c.cilindro((ex - 0.25, 1.76, ZP + 0.2), 0.12, 0.06, "terracota", r_topo=0.075, segs=12), 0.007)
    for a in (-35, 0, 35):
        c.peca("sala", c.tubo([(ex - 0.25, 1.86, ZP + 0.2), (ex - 0.25 + 0.1 * math.sin(math.radians(a)), 2.05, ZP + 0.2)],
                              0.007, segs=4, linhas="verde"), 0)
        c.peca("sala", c.esfera((ex - 0.25 + 0.115 * math.sin(math.radians(a)), 2.07, ZP + 0.2), 0.04, "verde", segs=8, aneis=5,
                                escala=(1, 0.7, 0.4)), 0.005)
    for k, (cc, dy) in enumerate((("vinho", 0), ("teal", 0.05), ("mostarda", 0.10))):
        c.peca("sala", c.caixa((ex + 0.15, 1.76 + dy + 0.02, ZP + 0.2), (0.26 - 0.02 * k, 0.045, 0.19), cc, chanfro=0.006,
                               rot=(0, 5 * k - 5, 0)), 0.005)
    # globo girando
    g = c.grupo("globo", pivo=(ex + 0.22, 1.40, ZP + 0.2))
    c.peca(g, c.esfera((ex + 0.22, 1.40, ZP + 0.2), 0.075, "teal", segs=14, aneis=9), 0.006)
    for (a, b, r_) in ((0.04, 0.02, 0.03), (-0.04, -0.03, 0.025), (0.0, 0.06, 0.02)):
        c.peca(g, c.esfera((ex + 0.22 + a, 1.40 + b, ZP + 0.2 + 0.062), r_, "verde", segs=6, aneis=4, escala=(1, 1, 0.3)), 0)
    c.girar(g, "y", 1)
    c.peca("sala", c.cilindro((ex + 0.22, 1.16 + 0.06, ZP + 0.2), 0.12, 0.012, "ouro", segs=6), 0.003)
    c.peca("sala", c.cilindro((ex + 0.22, 1.16 + 0.06, ZP + 0.2), 0.02, 0.05, "ouro", segs=8), 0.003)
    c.peca("sala", c.toro((ex + 0.22, 1.40, ZP + 0.2), 0.092, 0.006, "ouro", segs=18, segs_tubo=4, rot=(0, 0, 80)), 0.003)

    # =================================================== mesinha com chaleira, vapor e potinho de biscoitos
    sx_, sz_ = 3.52, -0.98
    c.peca("sala", c.cilindro((sx_, 0.46, sz_), 0.04, 0.27, "madeira", segs=24), 0.010)
    c.peca("sala", c.cilindro((sx_, 0.0, sz_), 0.46, 0.025, "madeira_esc", r_topo=0.02, segs=8), 0.006)
    c.peca("sala", c.cilindro((sx_, 0.0, sz_), 0.03, 0.15, "madeira_esc", r_topo=0.09, segs=14), 0.006)
    c.peca("sala", c.cilindro((sx_, 0.50, sz_), 0.004, 0.22, "creme", segs=24), 0)
    c.peca("sala", c.toro((sx_, 0.505, sz_), 0.16, 0.006, "vinho", segs=24, segs_tubo=4), 0)
    kx_, kz_ = sx_ - 0.04, sz_ + 0.02
    kett = [c.esfera((kx_, 0.62, kz_), 0.10, "teal", segs=14, aneis=9, escala=(1, 0.85, 1)),
            c.cilindro((kx_, 0.50, kz_), 0.04, 0.09, "teal", segs=14),
            c.cilindro((kx_, 0.70, kz_), 0.03, 0.05, "teal", r_topo=0.03, segs=10)]
    c.peca("sala", c.juntar_obs(kett), 0.008)
    c.peca("sala", c.esfera((kx_, 0.745, kz_), 0.022, "ouro", segs=8, aneis=5), 0.004)
    c.peca("sala", c.tubo([(kx_ - 0.07, 0.58, kz_), (kx_ - 0.14, 0.64, kz_), (kx_ - 0.17, 0.72, kz_)], [0.025, 0.02, 0.014],
                          segs=8, linhas="teal"), 0.006)
    c.peca("sala", c.toro((kx_ + 0.10, 0.62, kz_), 0.05, 0.012, "madeira_esc", segs=12, segs_tubo=6, rot=(90, 0, 0)), 0.005)
    for k in range(2):
        g = c.grupo(f"vapor{k}", pivo=(kx_ - 0.17, 0.74, kz_))
        c.peca(g, c.esfera((kx_ - 0.17, 0.74, kz_), 0.032, "nuvem", segs=8, aneis=5), 0, luz=True)
        c.chaves_multi(g, trilha_subida(k * 120, 240, 0.40, 0.04, passo=8, pico=1.3), interp="LINEAR")
    jx2, jz2 = sx_ + 0.15, sz_ - 0.07
    c.peca("sala", c.cilindro((jx2, 0.505, jz2), 0.15, 0.065, "creme", r_topo=0.06, segs=14), 0.008)
    c.peca("sala", c.cilindro((jx2, 0.62, jz2), 0.05, 0.07, "vinho", r_topo=0.06, segs=14), 0.006)
    c.peca("sala", c.esfera((jx2, 0.69, jz2), 0.02, "ouro", segs=8, aneis=5), 0.004)
    c.peca("sala", c.cilindro((jx2, 0.54, jz2 + 0.062), 0.001, 0.025, "mostarda", eixo="z", segs=10), 0)
    for dx in (-0.01, 0.015):
        c.peca("sala", c.esfera((jx2 + dx, 0.545, jz2 + 0.066), 0.004, "madeira_esc", segs=4, aneis=3), 0)
    c.peca("sala", c.cilindro((sx_ - 0.10, 0.505, sz_ + 0.15), 0.06, 0.04, "mostarda", r_topo=0.045, segs=10), 0.005)
    c.peca("sala", c.toro((sx_ - 0.055, 0.54, sz_ + 0.15), 0.025, 0.007, "mostarda", segs=8, segs_tubo=4, rot=(90, 0, 0)), 0.003)

    # =================================================== planta grande + pilhas de livros
    vx, vz = -3.45, -0.30
    c.peca("sala", c.cilindro((vx, 0.0, vz), 0.34, 0.20, "terracota", r_topo=0.25, segs=16), 0.012)
    c.peca("sala", c.toro((vx, 0.34, vz), 0.25, 0.028, "terracota", segs=16, segs_tubo=6), 0.006)
    c.peca("sala", c.cilindro((vx, 0.32, vz), 0.02, 0.23, "madeira_esc", segs=16), 0)
    g = c.grupo("planta", pivo=(vx, 0.34, vz))
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        comp = 0.55 + 0.25 * ((k * 3) % 4) / 3
        caule = [(vx, 0.34, vz), (vx + 0.12 * comp * math.cos(a), 0.34 + 0.6 * comp, vz + 0.12 * comp * math.sin(a)),
                 (vx + 0.34 * comp * math.cos(a), 0.34 + 0.9 * comp, vz + 0.34 * comp * math.sin(a))]
        c.peca(g, c.tubo(caule, 0.012, segs=5, linhas="verde"), 0.004)
        tip = caule[-1]

        def folha_fn(s, t, tip=tip, a=a, comp=comp):
            L = 0.30 * comp
            w = 0.13 * comp * math.sin(math.pi * t)
            perp = (-math.sin(a), 0, math.cos(a))
            x = tip[0] + math.cos(a) * L * t + perp[0] * w * (s - 0.5) * 2
            y = tip[1] + 0.05 * math.sin(math.pi * t) - 0.12 * t * t - 0.03 * abs(s - 0.5) * 2
            z = tip[2] + math.sin(a) * L * t + perp[2] * w * (s - 0.5) * 2
            return (x, y, z)
        c.peca(g, c.solidify(c.folha(folha_fn, 3, 4, "verde"), 0.012), 0.006)
    c.oscilar_multi(g, [("rot", "z", 2.5, 1, 0.0), ("rot", "x", 1.5, 2, 0.3)])
    for k, (cc, w, d) in enumerate((("vinho", 0.30, 0.22), ("teal", 0.26, 0.20), ("mostarda", 0.22, 0.17), ("terracota", 0.18, 0.14))):
        c.peca("sala", c.caixa((0.95 + 0.012 * (k % 2), 0.02 + 0.045 * k + 0.0225, -0.98), (w, 0.045, d), cc, chanfro=0.007,
                               rot=(0, 8 * (k - 1), 0)), 0.006)
    xb = 3.15
    for k, (cc, w, d) in enumerate((("teal", 0.28, 0.2), ("mostarda", 0.24, 0.18))):
        c.peca("sala", c.caixa((xb, 0.02 + 0.045 * k + 0.0225, -0.15), (w, 0.045, d), cc, chanfro=0.007, rot=(0, 10 * k, 0)),
               0.006)
    # candelabro/chão: vaso de flores perto do fogo? (deixa livre p/ âncoras)

    # =================================================== varal de luzinhas (pisca à noite)
    pins = [-3.55 + 0.9 * i for i in range(9)]
    fios, lampadas = [], []
    for a, b in zip(pins, pins[1:]):
        pts = [(lerp(a, b, t / 8.0), 2.78 - 0.11 * math.sin(math.pi * t / 8.0), ZP + 0.30) for t in range(9)]
        fios.append(c.tubo(pts, 0.005, segs=4, linhas="rodape"))
        for t in (3, 5):
            x, y, z = pts[t]
            lampadas.append((x, y - 0.045, z, (t // 2 + int(a * 10)) % 2))
    c.peca("sala", c.juntar_obs(fios), 0)
    c.peca("sala", c.juntar_obs([c.esfera((x, 2.78, ZP + 0.30), 0.016, "ouro", segs=6, aneis=4) for x in pins]), 0)
    cor_l = ["vinho", "mostarda", "teal", "terracota"]
    bulbs = [c.esfera((x, y, z), 0.03, cor_l[(i) % 4], segs=6, aneis=4, escala=(0.8, 1.15, 0.8)) for i, (x, y, z, p) in enumerate(lampadas)]
    c.peca("sala", c.juntar_obs(bulbs), 0.004)
    for p in (0, 1):
        g = c.grupo(f"varal{p}", periodo="noite", pivo=(0, 2.7, ZP + 0.2))
        ob = [c.esfera((x, y, z), 0.038, ["laranja_luz", "amarelo_luz"][i % 2], segs=6, aneis=4, escala=(0.8, 1.15, 0.8))
              for i, (x, y, z, pp) in enumerate(lampadas) if pp == p]
        c.peca(g, c.juntar_obs(ob), 0, luz=True)
        c.piscar(g, [(a, a + 24) for a in range(p * 24, LOOP, 48)])

    # =================================================== relógio de pulso do dia: quadro grande acima do fogo? (não) / âncoras
    c.ancora("parede", (-3.20, 2.05, ZP + 0.06), 0.5)
    c.ancora("teto", (0.0, 2.78, ZP + 0.30), 3.4)
    c.ancora("chao_e", (-1.60, 0.0, -0.10), 0.85)
    c.ancora("chao_d", (1.60, 0.0, -0.20), 0.85)
    c.ancora("mesa", (fx, 0.935, -1.43), 0.45)
    c.ancora("porta", (fx, 1.72, -1.34), 0.45)


def main():
    a = args_padrao("casa")
    c = Cena("casa", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=1000, max_tris=60000)


if __name__ == "__main__":
    main()
