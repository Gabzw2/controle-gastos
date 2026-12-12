#!/usr/bin/env python3
"""Lazer do Dragão Sombrio: RUÍNAS SOMBRIAS sob uma lua roxa.

Portal de runas girando entre colunas quebradas, gárgulas de olhos brilhantes, cristais escuros pulsando, tochas de
fogo roxo, círculo ritual girando no chão, névoa violeta, morcegos, fantasma que passa (evento), clarão de
relâmpago ao fundo (evento), clarão do portal (evento), pedras flutuantes, árvore morta, correntes e estandartes
rasgados balançando, castelo e montanhas ao longe, olhos no escuro, estrelas piscando (noite).

  /tmp/bvenv/bin/python tools/cenarios/lazer_dragao_sombrio.py -o /tmp/cenarios/lazer_dragao_sombrio.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
import _dragao_comum as dc  # noqa: E402

PALETA = {
    "chao": tons("3B3450", 0.18, 0.34, 0.06),
    "laje": tons("55496E", 0.18, 0.34, 0.12),
    "pedra": tons("7A6E92", 0.20, 0.38, 0.18),
    "pedra_esc": tons("4A4062", 0.20, 0.36, 0.10),
    "musgo": tons("4C6A5E", 0.20, 0.36, 0.10),
    "ferro": tons("2F2B3A", 0.20, 0.36, 0.28),
    "osso": tons("D8CFB8", 0.18, 0.34, 0.20),
    "gargula": tons("5C566E", 0.20, 0.38, 0.18),
    "morcego": tons("231A33", 0.20, 0.36, 0.10),
    "cris": tons("4E2A8A", 0.25, 0.45, 0.30),
    "cris2": tons("7A44C8", 0.22, 0.40, 0.30),
    "castelo": tons("3A2F5A", 0.20, 0.36, 0.0),
    "nuvem_esc": tons("46386A", 0.18, 0.32, 0.10),
    "nevoa": tons("8F72C0", 0.15, 0.28, 0.20),
    "fantasma": tons("CFC8EE", 0.15, 0.30, 0.25),
    "tecido": tons("5A2E6E", 0.20, 0.38, 0.20),
    "tecido_borda": tons("B7893A", 0.20, 0.38, 0.30),
    "ceu_dia": plano("6C5C9E"),
    "ceu_tarde": plano("B04C84"),
    "ceu_noite": plano("150C2C"),
    "lua_dia": plano("CDBBEF"),
    "lua_tarde": plano("F2A0B8"),
    "lua_noite": plano("E6D2FF"),
    "lua_mancha": plano("B79BE8"),
    "roxo_luz": plano("C58BFF"),
    "chama_ext": plano("9A4DFF"),
    "chama_int": plano("EBCFFF"),
    "portal_luz": plano("5B2BC8"),
    "portal_luz2": plano("B080FF"),
    "olho_luz": plano("FF6AD8"),
}

ZW = -2.40     # face frontal da muralha do portal
PX, PY = 0.0, 1.18   # centro do portal


def construir(c: Cena):
    rnd = random.Random(21)
    c.grupo("fundo")
    c.grupo("chao_g")
    # ------------------------------------------------ céu, lua, montanhas, castelo (ao fundo)
    dc.ceus(c, {"dia": "ceu_dia", "tarde": "ceu_tarde", "noite": "ceu_noite"})
    lx, ly = -1.85, 3.0
    for per, r in (("dia", 0.5), ("tarde", 0.75), ("noite", 0.68)):
        g = f"ceu_{per}"
        dc.disco(c, g, lx, ly - (0.45 if per == "tarde" else 0), -7.2, r, f"lua_{per}", segs=20)
        yy = ly - (0.45 if per == "tarde" else 0)
        for dx, dy, rr in ((-0.25, 0.2, 0.18), (0.28, -0.15, 0.13), (-0.2, -0.3, 0.10)):
            dc.disco(c, g, lx + dx * r, yy + dy * r, -7.15, rr * r, "lua_mancha", segs=8)
    dc.estrelas(c, "estrela", "noite", 4, "chama_int", -4.5, 4.5, 1.6, 4.4, -7.1, seed=5, tam=0.06)
    mont = []
    for i, (x, h) in enumerate(((-6.5, 1.6), (-4.2, 2.2), (-2.2, 1.5), (1.5, 1.9), (3.8, 2.3), (6.2, 1.6), (8.5, 2.1))):
        mont.append([(x - 2.0, 0.0, -6.9), (x + 2.0, 0.0, -6.9), (x + 0.4, h, -6.9), (x - 0.7, h * 0.8, -6.9)])
    c.peca("fundo", c.poligonos(mont, "castelo"), 0, plano=True)
    # castelo ao longe (silhueta com janelas que acendem de noite)
    cx0 = 2.1
    cast = [c.caixa((cx0, 0.7, -6.5), (2.4, 1.4, 0.4), "castelo"), c.caixa((cx0 - 1.0, 1.4, -6.5), (0.5, 2.8, 0.5), "castelo"),
            c.caixa((cx0 + 1.0, 1.2, -6.5), (0.5, 2.4, 0.5), "castelo"), c.caixa((cx0, 1.9, -6.5), (0.6, 1.2, 0.5), "castelo")]
    for x, y, r, h in ((cx0 - 1.0, 2.8, 0.38, 0.9), (cx0 + 1.0, 2.4, 0.38, 0.9), (cx0, 2.5, 0.42, 1.1)):
        cast.append(c.cilindro((x, y, -6.5), h, r, "castelo", r_topo=0.0, segs=6))
    for k in range(6):
        cast.append(c.caixa((cx0 - 0.9 + k * 0.36, 1.46, -6.5), (0.18, 0.18, 0.42), "castelo"))
    c.peca("fundo", c.juntar_obs(cast), 0, plano=True)
    gj = c.grupo("castelo_janelas", periodo="noite")
    for x, y in ((cx0 - 1.0, 1.9), (cx0 + 1.0, 1.5), (cx0, 2.0), (cx0 - 0.4, 0.8), (cx0 + 0.5, 0.8), (cx0 - 1.0, 2.4)):
        c.peca(gj, c.caixa((x, y, -6.27), (0.10, 0.2, 0.02), "roxo_luz"), 0, luz=True)
    # nuvens escuras que cruzam a lua
    for k, (x, y, e) in enumerate(((lx - 0.6, ly + 0.5, 1.2), (lx + 1.2, ly - 0.4, 1.0))):
        g = c.grupo(f"nuvem{k}", pivo=(x, y, -7.0))
        bolas = [c.esfera((x + dx * e, y + dy * e, -7.0), r * e, "nuvem_esc", segs=8, aneis=5, escala=(1, 0.6, 0.2))
                 for dx, dy, r in ((0, 0, 0.34), (0.35, 0.03, 0.26), (-0.35, 0.0, 0.26))]
        c.peca(g, c.juntar_obs(bolas), 0, plano=True)
        c.oscilar(g, "pos", "x", 1.3 + 0.4 * k, ciclos=1, fase=k * 0.31)
    # relâmpago ao fundo (evento)
    g = c.grupo("raio_fundo")
    c.peca(g, c.caixa((0, 3.0, -7.0), (30, 6.0, 0.02), "chama_int"), 0, luz=True)
    c.peca(g, c.poligonos([[(-3.2, 4.6, -6.98), (-2.7, 4.6, -6.98), (-2.9, 3.3, -6.98), (-2.45, 3.3, -6.98),
                            (-3.4, 0.5, -6.98), (-3.0, 2.7, -6.98), (-3.45, 2.7, -6.98)]], "chama_ext"), 0, luz=True)
    c.piscar(g, [(150, 152), (156, 159)])

    # ------------------------------------------------ chão
    c.peca("chao_g", c.caixa((0, -0.5, -3), (28, 1.0, 10.2), "chao"), 0, plano=True)
    # lajes (caminho até o portal) em dois tons
    for iz, z in enumerate([2.0, 1.45, 0.9, 0.35, -0.2, -0.75, -1.3, -1.85]):
        for ix, x in enumerate([-1.1, -0.55, 0.0, 0.55, 1.1]):
            if abs(x) > 0.6 and iz > 3 and (ix + iz) % 3 == 0:
                continue
            lin = "laje" if (ix + iz) % 2 == 0 else "laje"
            j = rnd.uniform(-0.012, 0.012)
            c.peca("chao_g", c.caixa((x + j, 0.012, z), (0.52, 0.024, 0.52), lin, rot=(0, rnd.uniform(-3, 3), 0)),
                   0, plano=True)
    for k in range(26):  # rachaduras
        x, z = rnd.uniform(-3.6, 3.6), rnd.uniform(-2.2, 1.8)
        a = rnd.uniform(0, 6.28)
        pts = [(x, 0.03, z)]
        for _ in range(3):
            a += rnd.uniform(-0.8, 0.8)
            pts.append((pts[-1][0] + 0.12 * math.cos(a), 0.03, pts[-1][2] + 0.12 * math.sin(a)))
        c.peca("chao_g", c.tinta(pts, 0.012, normal=(0, 1, 0)), 0)
    # tufos de mato seco e ossinhos
    for k in range(22):
        x, z = rnd.choice((-1, 1)) * rnd.uniform(0.95, 4.4), rnd.uniform(-2.0, 1.9)
        for j in range(2):
            c.peca("chao_g", c.cilindro((x + 0.04 * j, 0.0, z + 0.02 * j), rnd.uniform(0.10, 0.22), 0.018, "morcego", r_topo=0.0,
                                        segs=3, tampa=False, eixo=(0.15 * (j - 1), 1, 0.1)), 0)
    # entulho
    for k in range(12):
        x = rnd.choice((-1, 1)) * rnd.uniform(1.2, 4.2)
        z = rnd.uniform(-2.0, 1.6)
        s = rnd.uniform(0.10, 0.26)
        c.peca("chao_g", c.caixa((x, s / 2 - 0.01, z), (s * 1.3, s, s), rnd.choice(("pedra", "pedra_esc")),
                                 rot=(rnd.uniform(-8, 8), rnd.uniform(0, 90), rnd.uniform(-8, 8))), 0.007, plano=True)

    # ------------------------------------------------ muralha do portal (quebrada) + colunas + viga
    segs_m = [(-2.5, -1.6, 1.4), (-1.6, -1.0, 1.9), (-1.0, 1.0, 1.7), (1.0, 1.7, 1.9), (1.7, 2.5, 1.35)]
    for x0, x1, h in segs_m:
        c.peca("fundo", c.caixa(((x0 + x1) / 2, h / 2, -2.55), (x1 - x0, h, 0.3), "pedra_esc"), 0.008, plano=True)
        c.peca("fundo", c.caixa(((x0 + x1) / 2, h + 0.04, -2.55), (x1 - x0 + 0.03, 0.08, 0.34), "pedra"), 0.007,
               plano=True)
    # dentes quebrados no topo
    for x, h, w in ((-2.2, 1.45, 0.22), (1.95, 1.4, 0.2), (2.3, 1.43, 0.16)):
        c.peca("fundo", c.caixa((x, h, -2.55), (w, 0.14, 0.28), "pedra_esc", rot=(0, 0, rnd.uniform(-12, 12))),
               0.006)
    # tijolos (tinta)
    for row in range(9):
        y = 0.18 * (row + 1)
        c.peca("fundo", c.tinta([(-2.5, y, ZW), (2.5, y, ZW)], 0.010), 0)
        for x in range(-13, 14, 1 if row < 4 else 2):
            xx = x * 0.38 + (0.19 if row % 2 else 0)
            if abs(xx) < 2.5 and not (abs(xx) < 0.98 and 0.3 < y < 2.2) and y < (1.9 if abs(xx) < 1.6 else 1.35):
                c.peca("fundo", c.tinta([(xx, y - 0.18, ZW), (xx, y, ZW)], 0.009), 0)
    # musgo escorrendo
    for x, w in ((-2.1, 0.5), (-1.3, 0.4), (1.5, 0.45), (2.2, 0.35)):
        c.peca("fundo", c.caixa((x, 0.18, ZW + 0.005), (w, 0.36, 0.012), "musgo"), 0, plano=True)
        for j in range(3):
            c.peca("fundo", c.caixa((x - w / 2 + 0.1 + j * w / 3, 0.36 - 0.06, ZW + 0.005), (0.07, 0.14, 0.012), "musgo"), 0)
    # janelas/arcos tapados na muralha (nichos) laterais
    for x in (-2.15,):
        c.peca("fundo", c.caixa((x, 0.6, ZW + 0.01), (0.34, 0.5, 0.02), "preto"), 0)
        c.peca("fundo", c.cilindro((x, 0.85, ZW + 0.0), 0.02, 0.17, "preto", eixo="z", segs=10), 0)
    # colunas flanqueando (uma inteira, uma quebrada) + viga
    for x, q in ((-1.75, 0.0), (1.75, 0.0)):
        dc.pilar(c, "fundo", x, -2.0, 2.78, 0.17, "pedra", "pedra_esc", quebrado=q)
    for x0, x1 in ((-1.95, -0.75), (0.95, 1.95)):  # vigas quebradas, sobra uma corda caída entre elas
        c.peca("fundo", c.caixa(((x0 + x1) / 2, 2.78, -2.0), (x1 - x0, 0.20, 0.34), "pedra"), 0.009, plano=True)
        for k in range(int((x1 - x0) / 0.3)):
            c.peca("fundo", c.tinta([(x0 + 0.15 + k * 0.3, 2.69, -1.829), (x0 + 0.15 + k * 0.3, 2.87, -1.829)], 0.010), 0)
    c.peca("fundo", c.caixa((-0.70, 2.72, -2.0), (0.18, 0.12, 0.30), "pedra_esc", rot=(0, 0, 14)), 0.007)
    c.peca("fundo", c.tubo([(-0.75, 2.74, -1.9), (-0.35, 2.60, -1.9), (0.1, 2.56, -1.9), (0.55, 2.60, -1.9), (0.95, 2.74, -1.9)],
                           0.013, segs=5, linhas="ferro"), 0.004)
    # colunas extras mais ao fundo/fora
    dc.pilar(c, "fundo", -3.1, -2.9, 2.4, 0.18, "pedra", "pedra_esc", quebrado=0.35)
    dc.pilar(c, "fundo", 3.2, -2.6, 2.6, 0.18, "pedra", "pedra_esc", quebrado=0.0)
    dc.pilar(c, "fundo", -4.1, -2.0, 1.7, 0.17, "pedra", "pedra_esc", quebrado=0.4)
    dc.pilar(c, "fundo", 4.3, -2.2, 1.5, 0.17, "pedra", "pedra_esc", quebrado=0.5)
    # muralhas distantes com arcos
    for x0, x1, h in ((-5.6, -3.4, 1.9), (3.6, 5.8, 1.7)):
        c.peca("fundo", c.caixa(((x0 + x1) / 2, h / 2, -3.7), (x1 - x0, h, 0.4), "pedra_esc"), 0.008, plano=True)
        for x in (x0 + 0.6, (x0 + x1) / 2, x1 - 0.6):
            c.peca("fundo", c.caixa((x, 0.7, -3.49), (0.36, 0.7, 0.02), "preto"), 0)
            c.peca("fundo", c.cilindro((x, 1.05, -3.49), 0.02, 0.18, "preto", eixo="z", segs=12), 0)
    gj = c.grupo("janelas_ruina", periodo="noite")
    for x in (-5.0, -4.5, 4.2, 5.2):
        c.peca(gj, c.caixa((x, 0.72, -3.47), (0.2, 0.55, 0.02), "roxo_luz"), 0, luz=True)

    # ------------------------------------------------ portal de runas
    c.peca("fundo", c.toro((PX, PY, -2.30), 0.82, 0.10, "pedra", segs=28, segs_tubo=6, rot=(90, 0, 0)), 0.009)
    for k in range(10):  # blocos do arco
        a = math.radians(k * 36 + 18)
        bx, by = PX + 0.82 * math.cos(a), PY + 0.82 * math.sin(a)
        c.peca("fundo", c.caixa((bx, by, -2.30), (0.22, 0.26, 0.20), "pedra" if k % 2 else "pedra_esc",
                                rot=(0, 0, math.degrees(a) - 90)), 0.007, plano=True)
    c.peca("fundo", c.caixa((PX, PY + 0.95, -2.30), (0.24, 0.20, 0.24), "pedra"), 0.008, plano=True)
    for sx in (-1, 1):
        c.peca("fundo", c.caixa((sx * 0.55, 0.12, -2.28), (0.5, 0.24, 0.34), "pedra_esc", rot=(0, 0, -sx * 12)),
               0.008, plano=True)
    g = c.grupo("portal_fundo", pivo=(PX, PY, -2.36))
    c.peca(g, c.cilindro((PX, PY, -2.375), 0.03, 0.78, "portal_luz", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.04, ciclos=4)
    g = c.grupo("portal_espiral", pivo=(PX, PY, -2.34))
    for arm in range(3):
        pts = []
        for i in range(14):
            t = i / 13
            a = arm * 2.094 + t * 3.6
            pts.append((PX + 0.72 * t * math.cos(a), PY + 0.72 * t * math.sin(a), -2.34))
        c.peca(g, c.tinta(pts, 0.07, linha="portal_luz2", afasta=0.0), 0, luz=True)
    c.girar(g, "z", -2)
    g = c.grupo("portal_runas", pivo=(PX, PY, -2.28))
    dc.espiral_runas(c, g, PX, PY, -2.28, 1.0, 16, "roxo_luz", larg=0.09, alt=0.12)
    c.girar(g, "z", 1)
    g = c.grupo("portal_runas_int", pivo=(PX, PY, -2.30))
    dc.espiral_runas(c, g, PX, PY, -2.30, 0.66, 10, "chama_int", larg=0.06, alt=0.08)
    c.girar(g, "z", -1)
    g = c.grupo("portal_clarao", pivo=(PX, PY, -2.30))  # evento: onda de energia
    c.peca(g, c.toro((PX, PY, -2.28), 0.8, 0.035, "chama_int", segs=28, segs_tubo=4, rot=(90, 0, 0)), 0, luz=True)
    es = [(0, 0.001), (98, 0.001), (100, 0.9)] + [(100 + 3 * i, 0.9 + 0.7 * (i / 10) ** 0.7) for i in range(1, 11)] + \
         [(131, 0.001), (LOOP, 0.001)]
    c.chaves(g, "esc", "xyz", es, interp="LINEAR")

    # ------------------------------------------------ círculo ritual no chão (gira devagar)
    g = c.grupo("circulo_ritual", pivo=(0, 0, 0.15))
    cz = 0.15
    c.peca(g, c.toro((0, 0.02, cz), 1.28, 0.012, "roxo_luz", segs=32, segs_tubo=3), 0, luz=True)
    c.peca(g, c.toro((0, 0.02, cz), 1.10, 0.010, "roxo_luz", segs=32, segs_tubo=3), 0, luz=True)
    estrela = [(1.02 * math.sin(math.radians(k * 144)), 0.025, cz - 1.02 * math.cos(math.radians(k * 144))) for k in range(5)]
    c.peca(g, c.tinta(estrela, 0.02, normal=(0, 1, 0), linha="roxo_luz", fechado=True), 0, luz=True)
    for k in range(16):
        a = math.radians(k * 22.5)
        r0, r1 = 1.12, 1.26
        if k % 2:
            c.peca(g, c.tinta([(r0 * math.cos(a), 0.025, cz + r0 * math.sin(a)), (r1 * math.cos(a), 0.025, cz + r1 * math.sin(a))],
                              0.018, normal=(0, 1, 0), linha="roxo_luz"), 0, luz=True)
        else:
            c.peca(g, c.esfera((1.19 * math.cos(a), 0.03, cz + 1.19 * math.sin(a)), 0.03, "chama_int", segs=6, aneis=4,
                               escala=(1, 0.3, 1)), 0, luz=True)
    c.girar(g, "y", -1)

    # ------------------------------------------------ tochas de fogo roxo
    for k, (x, z) in enumerate(((-1.65, -1.0), (1.65, -1.0), (-3.0, -3.0), (3.0, -3.0))):
        c.peca("fundo", c.cilindro((x, 0.0, z), 0.62, 0.035, "ferro", r_topo=0.025, segs=6), 0.006)
        c.peca("fundo", c.cilindro((x, 0.55, z), 0.14, 0.06, "ferro", r_topo=0.11, segs=10), 0.007)
        c.peca("fundo", c.toro((x, 0.12, z), 0.08, 0.015, "ferro", segs=8, segs_tubo=4), 0.004)
        dc.chama(c, f"tocha{k}", x, 0.68, z, "chama_ext", "chama_int", alt=0.26, r=0.085, fase=k * 0.23)
        if k < 2:
            dc.brasas(c, f"fagulha{k}_", 1, x - 0.05, x + 0.05, 0.75, 0.9, z - 0.03, z + 0.03, "roxo_luz", seed=k + 40, tam=0.018)

    # ------------------------------------------------ gárgulas em pedestais
    def gargula(nome, x, lado, evento):
        z = -1.85
        c.peca("fundo", c.caixa((x, 0.35, z), (0.50, 0.70, 0.50), "pedra_esc"), 0.008, plano=True)
        c.peca("fundo", c.caixa((x, 0.72, z), (0.60, 0.07, 0.60), "pedra"), 0.008, plano=True)
        g = c.grupo(nome, pivo=(x, 0.76, z))
        c.peca(g, c.esfera((x, 0.98, z - 0.02), 0.19, "gargula", segs=12, aneis=8, escala=(1, 1.15, 0.9)), 0.008)
        for dx in (-0.14, 0.14):  # patas
            c.peca(g, c.caixa((x + dx, 0.84, z + 0.13), (0.09, 0.2, 0.09), "gargula"), 0.006)
            c.peca(g, c.caixa((x + dx * 1.1, 0.78, z + 0.18), (0.11, 0.05, 0.12), "gargula"), 0.005)
        for s in (-1, 1):  # asas dobradas
            asa = c.extrudar([(0, 0), (0.30 * s, 0.10), (0.34 * s, 0.34), (0.18 * s, 0.26), (0.08 * s, 0.40)][::s],
                             0.03, "gargula", origem=(x + 0.10 * s, 0.98, z - 0.16), rot=(0, 18 * s, 0))
            c.peca(g, asa, 0.006)
        c.peca(g, c.tubo([(x, 0.84, z - 0.12), (x + 0.18 * lado, 0.78, z - 0.28), (x + 0.30 * lado, 0.86, z - 0.30)], 0.03,
                         segs=6, linhas="gargula"), 0.005)
        gc = c.grupo(nome + "_cabeca", pivo=(x, 1.16, z + 0.02), pai=nome)
        c.peca(gc, c.esfera((x, 1.2, z + 0.05), 0.13, "gargula", segs=12, aneis=8, escala=(1.05, 0.95, 1)), 0.007)
        c.peca(gc, c.caixa((x, 1.15, z + 0.17), (0.12, 0.07, 0.08), "gargula"), 0.006)
        for s in (-1, 1):
            c.peca(gc, c.cilindro((x + 0.08 * s, 1.28, z + 0.04), 0.14, 0.035, "osso", r_topo=0.003, segs=6,
                                  eixo=(0.5 * s, 1, -0.3)), 0.005)
            c.peca(gc, c.esfera((x + 0.055 * s, 1.22, z + 0.165), 0.027, "olho_luz", segs=8, aneis=5), 0, luz=True)
        if evento:  # vira a cabeça (evento) e depois volta
            c.chaves(gc, "rot", "y", [(0, 0), (60, 0), (75, 32), (100, 32), (115, -22), (130, -22), (150, 0), (LOOP, 0)])
        else:
            c.oscilar_multi(gc, [("rot", "x", 3, 2, 0.1), ("rot", "y", 6, 1, 0.0)])
        if lado > 0:  # olhos que piscam (evento): grupo extra de luz
            ge = c.grupo(nome + "_brilho", pivo=(x, 1.22, z + 0.17), pai=nome)
            for s in (-1, 1):
                c.peca(ge, c.esfera((x + 0.055 * s, 1.22, z + 0.18), 0.045, "chama_int", segs=6, aneis=4), 0, luz=True)
            c.piscar(ge, [(190, 194), (200, 204), (210, 214)])
    gargula("gargula_e", -1.3, -1, True)
    gargula("gargula_d", 1.3, 1, False)

    # ------------------------------------------------ cristais escuros pulsando
    for nome, x, z, esc in (("cristais_e", -2.8, -1.35, 1.0), ("cristais_d", 2.75, -1.1, 1.15)):
        g = c.grupo(nome, pivo=(x, 0.0, z))
        for dx, dz, h, r, inc in ((0, 0, 1.15, 0.13, (0, 0, 6)), (0.28, 0.08, 0.80, 0.10, (4, 0, -14)),
                                  (-0.26, -0.04, 0.65, 0.10, (-5, 0, 18)), (0.1, 0.25, 0.48, 0.08, (14, 0, -4)),
                                  (-0.12, 0.2, 0.38, 0.07, (12, 0, 8))):
            dc.cristal(c, g, x + dx * esc, 0.0, z + dz * esc, h * esc, r * esc, "cris", incl=inc)
        gl = c.grupo(nome + "_brilho", pivo=(x, 0.5, z), pai=nome)
        for dx, h, r in ((0, 1.15, 0.045), (0.28, 0.80, 0.035), (-0.26, 0.65, 0.035)):
            c.peca(gl, c.cilindro((x + dx * esc, h * esc * 0.35, z + 0.10), h * esc * 0.45, r * esc, "cris2", r_topo=0.003, segs=5),
                   0, luz=True)
        c.oscilar(gl, "esc", "xyz", 0.12, ciclos=2, fase=0.15 * (1 if x < 0 else 3))
        dc.brasas(c, nome + "_p", 1, x - 0.25, x + 0.25, 0.4, 1.1, z - 0.1, z + 0.2, "roxo_luz", seed=int(abs(x) * 10), tam=0.022)

    # ------------------------------------------------ pedras flutuantes
    for k, (x, y, z, s) in enumerate(((-0.95, 2.0, -1.75, 0.20), (1.08, 1.62, -1.65, 0.17), (-1.62, 1.05, -1.3, 0.14))):
        g = c.grupo(f"pedra_voa{k}", pivo=(x, y, z))
        c.peca(g, c.caixa((x, y, z), (s * 1.4, s, s * 1.1), "pedra", rot=(15, 30, 10)), 0.007, plano=True)
        c.peca(g, c.cilindro((x, y - s * 0.9, z), s * 0.7, s * 0.35, "cris2", r_topo=0.0, segs=5, eixo=(0, -1, 0)), 0, luz=True)
        c.oscilar_multi(g, [("pos", "y", 0.07, 1, k * 0.33)] + ([("rot", "y", 25, 1, 0.0)] if k == 0 else []))

    # ------------------------------------------------ correntes com lanterna roxa e estandartes rasgados
    for k, x in enumerate((-0.62, 0.62)):
        g = c.grupo(f"corrente{k}", pivo=(x, 2.68, -1.82))
        for j in range(6):
            c.peca(g, c.toro((x, 2.60 - j * 0.095, -1.82), 0.034, 0.010, "ferro", segs=6, segs_tubo=3,
                             rot=(90, 0, 0) if j % 2 else (90, 90, 0)), 0)
        c.peca(g, c.cilindro((x, 1.92, -1.82), 0.04, 0.08, "ferro", r_topo=0.05, segs=6), 0.005)
        for a in range(2):
            aa = a * math.pi + math.pi / 4
            c.peca(g, c.cilindro((x + 0.065 * math.cos(aa), 1.68, -1.82 + 0.065 * math.sin(aa)), 0.25, 0.008, "ferro", segs=4), 0)
        c.peca(g, c.cilindro((x, 1.66, -1.82), 0.03, 0.075, "ferro", segs=6), 0.004)
        c.peca(g, c.esfera((x, 1.80, -1.82), 0.065, "chama_ext", segs=8, aneis=6, escala=(1, 1.3, 1)), 0, luz=True)
        c.peca(g, c.esfera((x, 1.78, -1.82), 0.03, "chama_int", segs=6, aneis=4), 0, luz=True)
        c.oscilar(g, "rot", "z", 4.0, ciclos=1, fase=k * 0.5)

    def olho_dragao(g, cx, cy, zf):
        c.peca(g, c.esfera((cx, cy, zf), 0.11, "roxo_luz", segs=10, aneis=6, escala=(1, 0.55, 0.15)), 0, luz=True)
        c.peca(g, c.caixa((cx, cy, zf + 0.012), (0.025, 0.09, 0.006), "preto"), 0)
    dc.bandeira(c, "estandarte_e", -1.38, 2.64, -1.88, 0.40, 0.95, "tecido", "tecido_borda", olho_dragao, fase=0.0)
    dc.bandeira(c, "estandarte_d", 1.38, 2.64, -1.88, 0.40, 0.80, "tecido", "tecido_borda", olho_dragao, fase=0.5, dir_=-1)

    # ------------------------------------------------ árvore morta e mato
    for nome, x, z, esc, fase in (("arvore_d", 3.7, -1.6, 1.0, 0.0), ("arvore_e", -3.9, -1.5, 1.15, 0.5)):
        g = c.grupo(nome, pivo=(x, 0.0, z))
        tronco = [(x, 0.0, z), (x + 0.10 * esc, 0.8 * esc, z), (x - 0.08 * esc, 1.5 * esc, z), (x + 0.06 * esc, 2.2 * esc, z)]
        c.peca(g, c.tubo(tronco, [0.17 * esc, 0.12 * esc, 0.08 * esc, 0.03 * esc], segs=7, linhas="morcego"), 0.008)
        for b, (t, dx, dy, comp) in enumerate(((0.45, 0.6, 0.5, 0.7), (0.62, -0.7, 0.5, 0.7), (0.8, 0.5, 0.6, 0.5))):
            p0 = tronco[1] if t < 0.6 else tronco[2]
            p1 = (p0[0] + dx * esc, p0[1] + dy * esc, p0[2] + 0.05)
            p2 = (p1[0] + dx * 0.6 * esc, p1[1] + 0.35 * esc, p1[2])
            c.peca(g, c.tubo([p0, p1, p2], [0.045 * esc, 0.03 * esc, 0.008], segs=5, linhas="morcego"), 0.005)
            c.peca(g, c.tubo([p1, (p1[0] + dx * 0.3 * esc, p1[1] + 0.05, p1[2] + 0.1), (p1[0] + dx * 0.5 * esc, p1[1] + 0.15,
                                                                                    p1[2] + 0.2)], [0.02 * esc, 0.012 * esc, 0.004],
                             segs=4, linhas="morcego"), 0.004)
        c.oscilar(g, "rot", "z", 1.4, ciclos=1, fase=fase)
    # corvo/morcego dormindo no galho? olhos na escuridão (noite)
    for k, pares in enumerate((((-4.4, 0.55, -2.4), (-3.4, 0.35, -1.0)), ((4.7, 0.4, -2.6), (3.9, 0.6, -0.4)))):
        g = c.grupo(f"olhos{k}", pivo=pares[0], periodo="noite")
        for (x, y, z) in pares:
            for dx in (-0.06, 0.06):
                c.peca(g, c.esfera((x + dx, y, z), 0.03, "olho_luz", segs=6, aneis=4, escala=(1, 0.7, 0.4)), 0, luz=True)
        c.piscar(g, [(0, 40 + 50 * k), (46 + 50 * k, 150 + 30 * k), (156 + 30 * k, LOOP)])

    # ------------------------------------------------ altar com caveira e vela roxa, osso no chão
    c.peca("fundo", c.cilindro((-1.12, 0.0, -0.45), 0.30, 0.22, "pedra_esc", r_topo=0.19, segs=10), 0.008)
    c.peca("fundo", c.cilindro((-1.12, 0.30, -0.45), 0.04, 0.24, "pedra", segs=10), 0.007)
    c.peca("fundo", c.esfera((-1.18, 0.43, -0.42), 0.085, "osso", segs=10, aneis=7), 0.006)
    c.peca("fundo", c.caixa((-1.18, 0.35, -0.37), (0.07, 0.04, 0.05), "osso"), 0.004)
    for dx in (-0.032, 0.032):
        c.peca("fundo", c.esfera((-1.18 + dx, 0.44, -0.345), 0.022, "preto", segs=6, aneis=4), 0)
        c.peca("fundo", c.esfera((-1.18 + dx, 0.44, -0.34), 0.012, "olho_luz", segs=6, aneis=4), 0, luz=True)
    c.peca("fundo", c.cilindro((-1.03, 0.34, -0.5), 0.14, 0.03, "osso", segs=8), 0.004)
    dc.chama(c, "vela", -1.03, 0.48, -0.5, "chama_ext", "chama_int", alt=0.09, r=0.022, fase=0.4)
    for k, (x, z, a) in enumerate(((1.15, -0.5, 25), (1.35, -0.2, -40))):
        c.peca("fundo", c.cilindro((x, 0.03, z), 0.34, 0.022, "osso", segs=6, eixo="x"), 0.004)
        c.peca("fundo", c.esfera((x - 0.01, 0.03, z), 0.04, "osso", segs=6, aneis=4), 0.003)
    c.peca("fundo", c.cilindro((1.0, 0.0, -0.9), 0.20, 0.17, "pedra", segs=8), 0.007)  # tambor de coluna caído
    c.peca("fundo", c.cilindro((1.0, 0.20, -0.9), 0.03, 0.19, "pedra_esc", segs=8), 0.006)

    # ------------------------------------------------ névoa violeta rasteira
    dc.nevoa(c, "nevoa", 3, "nevoa", -4.0, 4.0, -2.2, -0.9, 0.12, 0.8, seed=8, deriva=0.5)
    dc.nevoa(c, "nevoa_f", 2, "nevoa", -3.8, 3.8, 1.2, 2.0, 0.07, 0.6, seed=12, deriva=0.4)

    # ------------------------------------------------ morcegos
    dc.morcego(c, "morcego0", -0.6, 2.9, -3.0, 1.5, 0.35, 0.0, "morcego", esc=1.5, ciclos=1)
    dc.morcego(c, "morcego1", 1.2, 3.2, -4.0, 1.9, 0.30, 0.33, "morcego", esc=1.3, ciclos=1)
    dc.morcego(c, "morcego2", -2.2, 2.2, -3.5, 1.2, 0.30, 0.66, "morcego", esc=1.2, ciclos=2)

    # ------------------------------------------------ fantasma que atravessa (evento)
    g = dc.fantasma(c, "fantasma", 0.0, 0.0, -1.2, "fantasma", "olho_luz", esc=1.2)
    tx = [(q, -4.4 + 8.8 * (q - 130) / 90) for q in range(130, 221, 6)]
    ty = [(q, 1.55 + 0.18 * math.sin((q - 130) / 90 * 6 * math.pi)) for q in range(130, 221, 6)]
    es = [(0, 0.001), (128, 0.001)] + [(q, 1.0) for q in (132, 216)] + [(222, 0.001), (LOOP, 0.001)]
    c.chaves_multi(g, {("pos", "x"): [(0, -4.4)] + tx + [(LOOP, 4.4)], ("pos", "y"): [(0, 1.55)] + ty + [(LOOP, 1.55)],
                       ("esc", "xyz"): es}, interp="LINEAR")

    # ------------------------------------------------ âncoras
    c.ancora("parede", (2.12, 0.95, ZW + 0.03), 0.5)
    c.ancora("teto", (0.0, 2.74, -1.75), 1.9)
    c.ancora("chao_e", (-1.95, 0.0, -0.45), 0.85)
    c.ancora("chao_d", (1.95, 0.0, -0.45), 0.85)
    c.ancora("mesa", (-1.12, 0.34, -0.45), 0.45)
    c.ancora("porta", (PX, PY + 0.95, -2.16), 0.45)


def main():
    a = args_padrao("lazer_dragao_sombrio")
    c = Cena("lazer_dragao_sombrio", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
