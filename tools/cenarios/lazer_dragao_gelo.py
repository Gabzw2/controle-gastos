#!/usr/bin/env python3
"""Lazer do DRAGÃO DE GELO: caverna de cristais.

Caverna azulada com a boca aberta para a nevasca (vento e flocos, aurora à noite), cristais pulsando em vários tons,
estalactites pingando (gotas caem e fazem ondas no chão), lago congelado com brilhos, pilar de gelo com peixe
congelado, baú preso no gelo que destrava (evento), fogueira azul, cachoeira congelada, cristal gigante flutuando com
estilhaços em órbita, névoa baixa rolando, flocos caindo. Noite: aurora, poças de luz nos cristais e estrelas.

  /tmp/bvenv/bin/python tools/cenarios/lazer_dragao_gelo.py -o /tmp/cenarios/lazer_dragao_gelo.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, plano, tons  # noqa: E402
from _dragao_lib import (blob, brilho, chama, ciclo, cone, cristal, descarregar, disco, exportar, halo,  # noqa: E402
                         meia_esfera, montanha, particula, pb)

PALETA = {
    "parede": tons("4C5FA3", 0.22, 0.40, 0.18),
    "parede2": tons("323F7C", 0.22, 0.40, 0.15),
    "chao": tons("8CCBEC", 0.18, 0.34, 0.22),
    "neve": tons("F1F9FF", 0.14, 0.28, 0.0),
    "gelo": tons("C3E9F8", 0.16, 0.30, 0.30),
    "cristal": tons("56B4F2", 0.22, 0.40, 0.30),
    "roxo": tons("9078EC", 0.22, 0.40, 0.30),
    "cl": plano("8FE6FF"),
    "cl2": plano("D4F7FF"),
    "rl": plano("BBA2FF"),
    "lago": tons("48A9E0", 0.18, 0.34, 0.35),
    "peixe": tons("FF9A48", 0.18, 0.34, 0.25),
    "madeira": tons("8A6A4A", 0.20, 0.36, 0.15),
    "ouro": tons("F5CC4A", 0.18, 0.34, 0.35),
    "ouro_l": plano("FFE27A"),
    "lenha": tons("6A4A36", 0.20, 0.36, 0.12),
    "pedra": tons("7E8FB8", 0.20, 0.36, 0.22),
    "aur1": plano("5CFFB5"),
    "aur2": plano("7AA8FF"),
    "aur3": plano("D58CFF"),
    "ceu_dia": plano("C6E2F2"),
    "ceu_tarde": plano("FFB48C"),
    "ceu_noite": plano("0B1238"),
    "sol": plano("FFF6D0"),
    "lua": plano("F4F6FF"),
    "fogo1": plano("2F8CFF"),
    "fogo2": plano("80D8FF"),
    "fogo3": plano("F4FFFF"),
    "floco": plano("FFFFFF"),
}

GX = 1.7   # centro da boca da caverna
ZW = -4.7   # parede do fundo


def construir(c: Cena):
    # ================================================= céu, astros e aurora (visíveis pela boca da caverna)
    for per, ln in (("dia", "ceu_dia"), ("tarde", "ceu_tarde"), ("noite", "ceu_noite")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 4.0, -10.0), (46, 20, 0.2), ln), 0, luz=True)
    g = c.grupo("sol_dia", periodo="dia")
    c.peca(g, c.cilindro((1.9, 3.0, -9.6), 0.05, 0.7, "sol", eixo="z", segs=24), 0, luz=True)
    g = c.grupo("sol_tarde", pivo=(1.2, 1.5, -9.6), periodo="tarde")
    c.peca(g, c.cilindro((1.2, 1.5, -9.6), 0.05, 0.9, "sol", eixo="z", segs=24), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    g = c.grupo("lua", periodo="noite")
    c.peca(g, c.cilindro((2.6, 3.3, -9.6), 0.05, 0.55, "lua", eixo="z", segs=22), 0, luz=True)
    c.peca(g, c.cilindro((2.8, 3.4, -9.55), 0.05, 0.47, "ceu_noite", eixo="z", segs=22), 0, luz=True)
    for k, (x, y) in enumerate(((0.2, 3.1), (0.9, 2.2), (2.2, 2.6), (3.1, 3.6), (-0.5, 3.9), (1.7, 3.9))):
        brilho(c, f"estrela{k}", x, y, -9.5, 0.12, "lua", [25 + k * 33, 140 + k * 21], periodo="noite", dur=9)
    for k, (ln, y0, amp, fase) in enumerate((("aur1", 1.0, 0.35, 0.0), ("aur2", 1.9, 0.30, 0.33), ("aur3", 2.8, 0.28, 0.66))):
        g = c.grupo(f"aurora{k}", pivo=(GX, y0, -9.4), periodo="noite")

        def faixa(s, t, y0=y0, amp=amp, k=k):
            x = GX - 5.2 + s * 10.4
            y = y0 + amp * math.sin(s * 5.5 + k * 1.7) + t * (0.9 + 0.3 * math.sin(s * 3 + k))
            return (x, y, -9.4 + 0.05 * k)
        c.peca(g, c.folha(faixa, 20, 2, ln), 0, luz=True)
        c.oscilar_multi(g, [("pos", "y", 0.18, 1, fase), ("esc", "y", 0.22, 2, fase), ("rot", "z", 1.5, 1, fase)])
    # montanhas nevadas e pinheiros lá fora
    g = c.grupo("fora")
    c.peca(g, c.caixa((GX, -0.1, -8.0), (30, 0.2, 7.0), "neve"), 0)
    for cx, z, lin, seed, alt in ((GX - 3.0, -8.4, "parede2", 4, 3.2), (GX + 4.5, -8.6, "parede2", 9, 3.6), (GX + 0.5, -9.0, "parede", 14, 3.0)):
        c.peca(g, montanha(c, cx, -0.2, 8.0, alt, z, lin, picos=4, seed=seed), 0)
        c.peca(g, montanha(c, cx, 1.5, 8.0, alt * 0.58, z + 0.02, "neve", picos=4, seed=seed), 0)
    for i, (x, z, h) in enumerate(((0.5, -6.3, 1.5), (1.2, -6.7, 1.9), (2.1, -6.2, 1.4), (2.8, -6.9, 2.0), (1.7, -7.5, 1.6), (0.0, -7.4, 1.8), (3.4, -6.3, 1.3))):
        c.peca(g, c.cilindro((x, 0, z), h * 0.18, 0.05, "lenha", segs=4), 0)
        for j in range(3):
            c.peca(g, cone(c, (x, h * (0.12 + 0.24 * j), z), h * 0.42, 0.5 * h * (0.34 - 0.08 * j), "parede2", segs=5), 0.0)
            c.peca(g, cone(c, (x, h * (0.12 + 0.24 * j) + h * 0.2, z + 0.01), h * 0.22, 0.5 * h * (0.2 - 0.05 * j), "neve", segs=5), 0)
    for i, (x, z, r) in enumerate(((-0.3, -5.6, 0.9), (1.1, -5.4, 0.8), (2.4, -5.5, 1.0), (3.4, -5.4, 0.8), (0.4, -5.2, 0.5))):
        pb(g, blob(c, (x, -0.1, z), r, "neve", seed=300 + i, esc=(1.5, 0.45, 1.0), segs=7, aneis=4), 0.0)
    # nevasca: flocos riscando a boca da caverna e rajadas de vento
    for k in range(7):
        particula(c, f"floco_vento{k}", (GX - 1.5 + 0.55 * k, 2.8 - 0.25 * (k % 4), -5.2 + 0.2 * (k % 3)), 0.035, "floco", dy=-2.0, dx=-1.4, off=(k * 37) % 240,
                  T=60 if k % 2 else 80, forma="estrela", gira=240)
    for k in range(3):
        gg = c.grupo(f"vento{k}", pivo=(GX + 0.6 - 0.9 * k, 1.2 + 0.7 * k, -5.0))
        x0, y0 = GX + 0.6 - 0.9 * k, 1.2 + 0.7 * k
        c.peca(gg, c.tinta([(x0, y0, -5.0), (x0 - 0.5, y0 - 0.06, -5.0), (x0 - 0.95, y0 + 0.03, -5.0), (x0 - 1.35, y0 - 0.05, -5.0)], 0.03, linha="floco", afasta=0.0), 0, luz=True)
        ciclo(c, gg, T=48, off=k * 16, dx=-1.7, modo="sino")

    # ================================================= paredes da caverna
    g = c.grupo("paredes")
    esq = [(-6.5, 0.4, ZW, 1.5), (-5.0, 1.5, ZW, 1.6), (-3.7, 0.5, ZW + 0.2, 1.4), (-3.5, 2.0, ZW + 0.2, 1.5), (-2.2, 1.2, ZW + 0.1, 1.5),
           (-1.9, 2.6, ZW, 1.3), (-1.0, 0.5, ZW, 0.9), (-0.7, 1.9, ZW, 0.9), (-0.3, 3.5, ZW, 1.0), (-4.4, 3.0, ZW + 0.3, 1.5), (-6.8, 2.8, ZW, 1.6)]
    for i, (x, y, z, r) in enumerate(esq):
        pb(g, blob(c, (x, y, z), r, "parede" if i % 3 else "parede2", seed=400 + i, esc=(1.1, 1.1, 0.9), segs=7, aneis=5), 0.02)
    dir_ = [(4.6, 0.6, ZW, 1.2), (4.7, 2.0, ZW, 1.3), (5.9, 1.2, ZW, 1.6), (7.3, 1.5, ZW, 1.6), (5.9, 3.0, ZW, 1.4), (7.8, 0.4, ZW, 1.3),
            (1.3, 3.7, ZW, 0.9), (2.5, 3.6, ZW, 0.9), (0.3, 3.5, ZW, 0.8), (3.6, 3.4, ZW, 0.9), (0.35, 2.7, ZW + 0.3, 0.55), (3.35, 2.65, ZW + 0.3, 0.55)]
    for i, (x, y, z, r) in enumerate(dir_):
        pb(g, blob(c, (x, y, z), r, "parede2" if i % 3 else "parede", seed=450 + i, esc=(1.1, 1.0, 0.9), segs=7, aneis=5), 0.02)
    # paredes laterais mais perto (fecham a caverna)
    for i, (x, y, z, r) in enumerate(((-4.3, 0.7, -2.9, 1.3), (-4.7, 2.0, -2.6, 1.5), (-5.0, 0.5, -1.2, 1.3), (-4.0, 3.2, -2.2, 1.4),
                                       (4.6, 0.8, -2.9, 1.3), (5.0, 2.0, -2.5, 1.5), (5.1, 0.5, -1.0, 1.3), (4.2, 3.2, -2.0, 1.4))):
        pb(g, blob(c, (x, y, z), r, "parede" if i % 2 else "parede2", seed=500 + i, esc=(1.0, 1.2, 1.0), segs=7, aneis=5), 0.02)
    # teto
    for i in range(8):
        x = -6.0 + i * 1.75
        pb(g, blob(c, (x, 3.85, -2.4 - 0.6 * (i % 2)), 1.1, "parede2" if i % 2 else "parede", seed=600 + i, esc=(1.4, 0.8, 1.6), segs=7, aneis=4), 0.0)
    # chão de gelo
    c.peca(g, c.caixa((0, -0.1, -1.3), (24, 0.2, 7.4), "chao"), 0.0)
    for i, (x, z, r) in enumerate(((-2.4, -2.9, 0.8), (-3.7, -1.3, 0.7), (3.7, -1.4, 0.6), (3.0, -3.3, 0.9), (0.2, -3.9, 0.7), (-1.3, -3.6, 0.6), (-3.2, 0.4, 0.4), (3.6, 0.6, 0.5))):
        pb(g, blob(c, (x, 0.0, z), r, "neve", seed=700 + i, esc=(1.4, 0.35, 1.0), segs=7, aneis=4), 0.0)
    # rachaduras/geada no chão
    g2 = c.grupo("geada")
    for pts in ([(-3.0, 0, -0.3), (-2.4, 0, 0.1), (-1.9, 0, -0.2), (-1.4, 0, 0.2)], [(3.1, 0, 0.1), (2.5, 0, 0.4), (2.0, 0, 0.1), (1.6, 0, 0.35)],
                [(-0.6, 0, 1.0), (-0.2, 0, 0.9), (0.3, 0, 1.0), (0.7, 0, 0.9)], [(-2.9, 0, -1.8), (-2.2, 0, -1.4), (-1.6, 0, -1.7)]):
        c.peca(g2, c.tinta(pts, 0.022, normal=(0, 1, 0), linha="neve"), 0)
    for k in range(5):  # flocos de geada em estrela no chão
        x, z = (-1.8, 1.9, -0.9, 0.9, 2.6)[k], (0.3, 0.2, 0.95, 0.85, -0.6)[k]
        for a in range(3):
            ang = a * math.pi / 3
            c.peca(g2, c.tinta([(x - 0.12 * math.cos(ang), 0, z - 0.12 * math.sin(ang)), (x + 0.12 * math.cos(ang), 0, z + 0.12 * math.sin(ang))], 0.018, normal=(0, 1, 0), linha="neve"), 0)

    g3 = c.grupo("estilhacos")
    for i, (x, z, h) in enumerate(((-0.8, 0.5, 0.25), (-1.0, 0.65, 0.15), (1.1, 0.8, 0.2), (1.25, 0.65, 0.12), (-2.2, 1.0, 0.18), (2.2, 0.55, 0.22), (0.0, -1.0, 0.16),
                                   (-0.45, -1.2, 0.2), (0.9, -1.1, 0.14), (-3.1, -1.6, 0.3), (3.4, 0.1, 0.25))):
        pb(g3, cristal(c, (x, 0, z), h, 0.05, "cristal" if i % 3 else "gelo", rot=(8 * (i % 3 - 1), 0, 14 * (i % 5 - 2)), segs=5), 0.006)
    for i, (x, z, r) in enumerate(((-1.7, -0.9, 0.09), (-0.3, -1.9, 0.12), (0.5, 0.9, 0.08), (2.0, -0.2, 0.1), (-2.9, 0.1, 0.12), (1.0, -1.9, 0.1))):
        pb(g3, blob(c, (x, 0.04, z), r, "pedra", seed=900 + i, esc=(1.2, 0.6, 1), segs=5, aneis=3), 0.0)
    for i, (x, z, rx, rz) in enumerate(((-2.8, -1.4, 0.5, 0.3), (-0.2, -3.1, 0.8, 0.35), (2.9, 0.4, 0.45, 0.25), (-1.5, 1.0, 0.6, 0.3), (0.2, -0.1, 0.0, 0.0))):
        if rx:
            ob = c.cilindro((x, 0.0, z), 0.012, rx, "lago", segs=14)
            c.mover(ob, escala=(1, 1, rz / rx), pivo=(x, 0, z))
            pb(g3, ob, 0.0)

    # ================================================= estalactites do teto
    g = c.grupo("estalactites")
    est = [(-4.0, -2.3, 1.1), (-3.2, -2.9, 0.8), (-2.5, -3.2, 1.3), (-1.6, -3.0, 0.9), (-0.8, -3.5, 1.2), (0.0, -3.3, 0.7), (0.8, -3.6, 0.9), (2.9, -3.2, 1.2), (3.6, -3.0, 0.8),
           (4.3, -2.2, 1.0), (-3.7, -1.4, 0.8), (3.9, -1.2, 0.9), (-1.0, -2.3, 0.6), (1.9, -2.4, 0.7), (2.5, -2.2, 0.5)]
    for i, (x, z, h) in enumerate(est):
        pb(g, cone(c, (x, 3.2, z), -h, 0.17 + 0.05 * (i % 3), "gelo", segs=5, eixo=(0, -1, 0)) if False else
           c.cilindro((x, 3.2 - h, z), h, 0.003, "gelo", r_topo=0.17 + 0.05 * (i % 3), segs=5), 0.010)
    for i, (x, z, h) in enumerate(((-2.0, -2.2, 0.9), (1.3, -3.0, 0.8), (3.3, -2.0, 0.75))):  # com gotas pingando
        gg = c.grupo(f"gota_est{i}", pivo=(x, 3.2 - h, z))
        c.peca(gg, c.cilindro((x, 3.2 - h, z), h, 0.003, "gelo", r_topo=0.2, segs=5), 0.010)
        particula(c, f"gota{i}", (x, 3.2 - h - 0.05, z + 0.02), 0.032, "cl2", dy=-(3.2 - h - 0.05), off=40 + 80 * i, T=240, forma="gota", modo="sai", base=1.0)
        gg2 = c.grupo(f"ondinha{i}", pivo=(x, 0.02, z + 0.02))
        c.peca(gg2, c.toro((x, 0.02, z + 0.02), 0.16, 0.012, "neve", segs=12, segs_tubo=3), 0, luz=True)
        # a ondinha aparece quando a gota chega ao chão (final do ciclo da gota)
        o0 = (40 + 80 * i + 240 - 1) % 240
        ks = [(0, 0.01), (LOOP, 0.01)]
        base_q = (240 - (40 + 80 * i)) % 240   # quadro em que f=1 (gota no chão)
        ks = [(0, 0.01), (max(1, base_q - 1), 0.01), (base_q + 2, 0.3), (base_q + 14, 1.0), (base_q + 18, 0.01), (LOOP, 0.01)]
        ks = [(q, v) for q, v in ks if q <= LOOP]
        ks = sorted(set(ks))
        c.chaves_multi(gg2, {("esc", "xyz"): ks}, interp="LINEAR")

    # ================================================= cristais (cada cluster: corpo + núcleo luminoso que pulsa)
    clusters = [
        ("A", [(-0.95, -2.5, 1.9, 0.20, (0, 0, 8)), (-0.55, -2.7, 1.3, 0.16, (0, 0, -12)), (-1.35, -2.3, 1.1, 0.15, (0, 0, 22)), (-0.2, -2.4, 0.85, 0.13, (10, 0, -25)), (-1.6, -2.7, 0.7, 0.12, (0, 0, 30))], "cristal", "cl", 0.0),
        ("B", [(2.9, -1.0, 1.0, 0.17, (0, 0, -8)), (3.3, -1.2, 1.5, 0.19, (0, 0, 10)), (3.65, -0.9, 0.75, 0.14, (0, 0, 24)), (2.55, -1.2, 0.6, 0.12, (0, 0, -28))], "cristal", "cl", 0.33),
        ("C", [(-3.0, -0.6, 1.2, 0.18, (0, 0, 6)), (-3.45, -0.8, 0.85, 0.15, (0, 0, 22)), (-2.65, -0.9, 0.65, 0.12, (0, 0, -18))], "roxo", "rl", 0.66),
        ("D", [(-2.0, -3.6, 1.6, 0.2, (0, 0, -6)), (-2.45, -3.7, 1.0, 0.15, (0, 0, -20)), (-1.7, -3.7, 0.9, 0.14, (0, 0, 16))], "roxo", "rl", 0.17),
        ("E", [(0.35, -3.8, 1.35, 0.17, (0, 0, 10)), (-0.1, -3.9, 0.9, 0.13, (0, 0, -14))], "cristal", "cl", 0.5),
    ]
    for nome, lst, corpo, nucleo, fase in clusters:
        g = c.grupo(f"cristais_{nome}")
        gl = c.grupo(f"cristais_luz_{nome}", pivo=(sum(p[0] for p in lst) / len(lst), 0.05, sum(p[1] for p in lst) / len(lst)))
        for x, z, h, r, rot in lst:
            pb(g, cristal(c, (x, 0, z), h, r, corpo, rot=rot, segs=6), 0.010)
            c.peca(gl, cristal(c, (x, 0.02, z + r * 0.42), h * 0.8, r * 0.58, nucleo, rot=rot, segs=5), 0, luz=True)
        pb(g, blob(c, (sum(p[0] for p in lst) / len(lst), 0.04, sum(p[1] for p in lst) / len(lst)), 0.45, "parede2", seed=ord(nome), esc=(1.8, 0.35, 1.1), segs=6, aneis=3), 0.0)
        c.oscilar(gl, "esc", "xyz", 0.07, ciclos=2 if fase < 0.5 else 3, fase=fase)
    # cristais pendurados no teto e brilho de gelo
    g = c.grupo("cristais_teto")
    for i, (x, z, h, ln) in enumerate(((-3.4, -1.9, 0.5, "cristal"), (-1.4, -3.2, 0.7, "roxo"), (2.3, -2.7, 0.6, "cristal"), (3.7, -2.2, 0.5, "roxo"), (0.5, -3.8, 0.55, "cristal"))):
        pb(g, cristal(c, (x, 3.3, z), h, 0.1, ln, rot=(0, 0, 180), segs=5), 0.008)
    brilho(c, "brilho_a", -0.55, 1.65, -2.4, 0.12, "cl2", [30, 150], dur=8)
    brilho(c, "brilho_b", 3.3, 1.3, -1.0, 0.11, "cl2", [80, 200], dur=8)
    brilho(c, "brilho_c", -3.1, 1.0, -0.6, 0.10, "cl2", [110, 220], dur=8)
    brilho(c, "brilho_d", -1.35, 1.3, -1.0, 0.10, "cl2", [10, 130], dur=8)
    # poças de luz no chão (noite) pulsando
    for k, (x, z, r, ln) in enumerate(((-0.9, -2.0, 0.9, "cl"), (3.0, -0.6, 0.6, "cl"), (-3.0, -0.2, 0.55, "rl"))):
        gg = c.grupo(f"poca_luz{k}", pivo=(x, 0.012, z), periodo="noite")
        ob = c.cilindro((x, 0.006, z), 0.01, r, ln, segs=16)
        c.mover(ob, escala=(1, 1, 0.55), pivo=(x, 0, z))
        c.peca(gg, ob, 0, luz=True)
        c.oscilar(gg, "esc", "xyz", 0.12, ciclos=2, fase=k * 0.3)

    # ================================================= lago congelado (direita)
    g = c.grupo("lago")
    lg = c.cilindro((2.0, 0.0, -1.9), 0.035, 1.25, "lago", segs=24)
    c.mover(lg, escala=(1.25, 1, 0.78), pivo=(2.0, 0, -1.9))
    c.peca(g, lg, 0.010)
    for pts in ([(1.0, 0.04, -1.9), (1.6, 0.04, -1.7), (2.0, 0.04, -2.0), (2.6, 0.04, -1.8)], [(1.4, 0.04, -2.3), (1.9, 0.04, -2.25), (2.3, 0.04, -2.55)],
                [(2.0, 0.04, -1.4), (2.2, 0.04, -1.7)]):
        c.peca(g, c.tinta(pts, 0.02, normal=(0, 1, 0), linha="neve"), 0)
    arco = [(2.0 + 1.05 * math.cos(a) * 1.2, 0.04, -1.9 + 0.62 * math.sin(a) * 1.0) for a in [0.2 + i * 0.28 for i in range(12)]]
    c.peca(g, c.tinta(arco, 0.014, normal=(0, 1, 0), linha="cl2"), 0, luz=True)   # rastro de patins
    for k, (x, z, q) in enumerate(((1.3, -1.6, [20, 150]), (2.5, -2.1, [70, 190]), (1.8, -2.4, [110, 230]))):
        brilho(c, f"brilho_lago{k}", x, 0.12, z, 0.10, "cl2", q, dur=8)
    # peixes presos sob o gelo (silhuetas escuras)
    for k, (x, z, rot) in enumerate(((1.4, -2.0, 10), (2.4, -1.7, -160), (1.9, -2.4, 200))):
        c.peca(g, c.extrudar([(0.14, 0), (0.0, 0.05), (-0.1, 0.0), (-0.2, 0.06), (-0.2, -0.06), (-0.1, 0.0), (0.0, -0.05)], 0.01, "cristal", plano="xz",
                             origem=(x, 0.045, z), rot=(0, rot, 0)), 0)

    # ================================================= pilar de gelo com peixe congelado (esquerda)
    px_, pz_ = -1.45, -1.1
    g = c.grupo("pilar")
    c.peca(g, c.tubo([(px_, 0, pz_), (px_, 0.9, pz_), (px_ + 0.02, 1.55, pz_), (px_ + 0.03, 1.8, pz_)], [0.50, 0.46, 0.40, 0.02], segs=6, linhas="gelo"), 0.014)
    c.peca(g, blob(c, (px_, 0.05, pz_), 0.7, "neve", seed=33, esc=(1.2, 0.3, 1.0), segs=6, aneis=3), 0.0)
    fz = pz_ + 0.40
    fish = [(px_ + 0.2, 1.0), (px_ + 0.09, 1.1), (px_ - 0.04, 1.08), (px_ - 0.15, 0.98), (px_ - 0.26, 1.06), (px_ - 0.26, 0.86), (px_ - 0.15, 0.94),
            (px_ - 0.04, 0.84), (px_ + 0.09, 0.88)]
    c.peca(g, c.poligonos([[(x, y, fz + 0.01) for x, y in fish]], "peixe"), 0.0)
    c.peca(g, c.cilindro((px_ + 0.12, 1.01, fz + 0.012), 0.008, 0.025, "preto", eixo="z", segs=6), 0)
    for k in range(3):
        c.peca(g, c.tinta([(px_ - 0.1 + 0.05 * k, 0.95, fz + 0.012), (px_ - 0.1 + 0.05 * k, 1.03, fz + 0.012)], 0.012, linha="preto", afasta=0.0), 0)
    # faixas de reflexo no pilar
    c.peca(g, c.tinta([(px_ - 0.3, 0.25, pz_ + 0.4), (px_ - 0.3, 0.65, pz_ + 0.4)], 0.03, linha="cl2", afasta=0.0), 0, luz=True)
    c.peca(g, c.tinta([(px_ + 0.28, 1.25, pz_ + 0.36), (px_ + 0.28, 1.5, pz_ + 0.36)], 0.025, linha="cl2", afasta=0.0), 0, luz=True)
    brilho(c, "brilho_pilar", px_ + 0.3, 1.55, pz_ + 0.4, 0.10, "cl2", [60, 140, 220], dur=8)

    # ================================================= fogueira azul (esquerda, à frente do pilar)
    fx, fz = -1.15, -0.1
    g = c.grupo("fogueira")
    for k in range(7):
        a = 2 * math.pi * k / 7
        pb(g, blob(c, (fx + 0.23 * math.cos(a), 0.05, fz + 0.2 * math.sin(a)), 0.07, "pedra", seed=800 + k, esc=(1, 0.7, 1), segs=5, aneis=3), 0.0)
    for k in range(3):
        a = k * 2.1 + 0.3
        c.peca(g, c.tubo([(fx - 0.22 * math.cos(a), 0.05, fz - 0.2 * math.sin(a)), (fx + 0.22 * math.cos(a), 0.12, fz + 0.2 * math.sin(a))], 0.04, segs=5, linhas="lenha"), 0.006)
    chama(c, "chama_azul", (fx, 0.1, fz), 0.46, 0.17, ("fogo1", "fogo2", "fogo3"), ciclos=8)
    for k in range(3):
        particula(c, f"fagulha_azul{k}", (fx + 0.05 * (k - 1), 0.5, fz), 0.022, "fogo2", dy=0.95, dx=0.12 * (k - 1), off=k * 60, T=120 if k else 240, onda=(0.06, 3), forma="estrela")

    # ================================================= baú preso no gelo (direita, à frente)
    bx, bz = 1.35, -0.55
    g = c.grupo("bau_base")
    c.peca(g, c.caixa((bx, 0.11, bz), (0.36, 0.22, 0.24), "madeira", chanfro=0.015), 0.009)
    c.peca(g, c.caixa((bx, 0.11, bz + 0.121), (0.38, 0.05, 0.02), "ouro"), 0.0)
    c.peca(g, c.caixa((bx, 0.12, bz + 0.125), (0.05, 0.08, 0.02), "ouro", chanfro=0.01), 0.004)
    for i, (dx, dz, h, a) in enumerate(((-0.24, 0.0, 0.55, 14), (-0.16, -0.14, 0.7, 6), (0.22, -0.08, 0.6, -12), (0.28, 0.1, 0.35, -22), (0.0, -0.18, 0.62, -3))):
        pb(g, cristal(c, (bx + dx, 0.0, bz + dz), h, 0.06, "gelo", rot=(0, 0, a), segs=5), 0.008)
    pb(g, blob(c, (bx, 0.04, bz), 0.35, "neve", seed=77, esc=(1.2, 0.35, 1.0), segs=6, aneis=3), 0.0)
    g = c.grupo("bau_tampa", pivo=(bx, 0.22, bz - 0.12))
    tampa = c.cilindro((bx - 0.18, 0.22, bz), 0.36, 0.12, "madeira", eixo="x", segs=10)
    c.mover(tampa, escala=(1, 0.8, 1.0), pivo=(bx, 0.22, bz))
    c.peca(g, tampa, 0.008)
    c.peca(g, c.caixa((bx, 0.22, bz), (0.37, 0.025, 0.25), "madeira"), 0.0)
    c.peca(g, c.caixa((bx, 0.285, bz + 0.1), (0.04, 0.1, 0.03), "ouro"), 0.0)
    c.chaves_multi(g, {("rot", "x"): [(0, 0), (110, 0), (122, -38), (160, -38), (172, 0), (LOOP, 0)]}, interp="LINEAR")
    g = c.grupo("bau_ouro", pivo=(bx, 0.2, bz), )
    c.peca(g, c.caixa((bx, 0.215, bz), (0.30, 0.025, 0.18), "ouro_l"), 0, luz=True)
    c.chaves_multi(g, {("vis", "xyz"): [(0, 0), (118, 1), (164, 0), (LOOP, 0)]}, interp="LINEAR")
    brilho(c, "brilho_bau0", bx - 0.08, 0.46, bz + 0.12, 0.10, "ouro_l", [126, 140, 152], dur=7)
    brilho(c, "brilho_bau1", bx + 0.1, 0.40, bz + 0.12, 0.08, "ouro_l", [132, 146], dur=7)

    # ================================================= cachoeira congelada (parede esquerda-fundo)
    g = c.grupo("cachoeira_gelo")
    for i in range(7):
        x = -4.0 + i * 0.26
        h = 1.6 + 0.8 * math.sin(i * 1.7) ** 2
        pb(g, c.cilindro((x, 3.0 - h, -3.2 + 0.05 * (i % 2)), h, 0.004, "gelo", r_topo=0.13, segs=5), 0.010)
    for i in range(7):
        pb(g, cone(c, (-3.9 + i * 0.26, 0.0, -3.0), 0.45 + 0.2 * (i % 3), 0.14, "gelo", segs=5), 0.008)
    brilho(c, "brilho_cachoeira", -3.4, 1.6, -3.0, 0.12, "cl2", [50, 170], dur=8)

    # ================================================= cristal gigante flutuando com estilhaços em órbita
    ox, oy, oz = 3.0, 1.75, -2.4
    g = c.grupo("orbita", pivo=(ox, oy, oz))
    c.peca(g, cristal(c, (ox, oy - 0.55, oz), 0.5, 0.2, "roxo", segs=6, ponta=0.5), 0.010)
    c.peca(g, cristal(c, (ox, oy + 0.55, oz), 0.5, 0.2, "roxo", rot=(0, 0, 180), segs=6, ponta=0.5), 0.010)
    c.peca(g, cristal(c, (ox, oy - 0.3, oz), 0.34, 0.09, "rl", segs=6, ponta=0.5), 0, luz=True)
    c.peca(g, cristal(c, (ox, oy + 0.3, oz), 0.34, 0.09, "rl", rot=(0, 0, 180), segs=6, ponta=0.5), 0, luz=True)
    for k in range(4):
        a = 2 * math.pi * k / 4
        c.peca(g, cristal(c, (ox + 0.62 * math.cos(a), oy + 0.12 * math.sin(a * 2), oz + 0.62 * math.sin(a)), 0.2, 0.05, "cristal", rot=(0, 0, 30 * (k % 2 * 2 - 1)), segs=4), 0.006)
    c.girar(g, "y", 1)
    gb = c.grupo("orbita_bob", pivo=(ox, oy, oz))
    c.peca(gb, c.toro((ox, oy, oz), 0.62, 0.012, "cl2", segs=24, segs_tubo=3), 0, luz=True)
    c.oscilar_multi(gb, [("pos", "y", 0.08, 1, 0.0), ("rot", "z", 6, 1, 0.0)])

    # ================================================= névoa baixa rolando + flocos caindo na caverna
    for k, (x, z, r) in enumerate(((-2.0, 0.6, 1.0), (1.2, -1.3, 1.2), (3.0, 0.3, 0.9))):
        gg = c.grupo(f"nevoa{k}", pivo=(x, 0.1, z))
        c.peca(gg, c.esfera((x, 0.08, z), r, "neve", segs=8, aneis=4, escala=(1.4, 0.16, 0.5)), 0.0)
        ciclo(c, gg, T=240, off=k * 80, dx=1.6 * (1 if k % 2 else -1), modo="sino")
    for k in range(6):
        particula(c, f"floco{k}", (-3.0 + 1.25 * k, 3.0, -1.0 - 0.3 * (k % 3)), 0.045, "floco", dy=-3.0, dx=0.35 * (1 if k % 2 else -1), off=k * 40, T=240, onda=(0.15, 3),
                  forma="estrela", gira=360)
    # estalagmites na frente (bordas)
    g = c.grupo("estalagmites")
    for i, (x, z, h) in enumerate(((-2.6, 0.5, 0.7), (-2.35, 0.7, 0.45), (-3.6, 0.2, 0.9), (2.6, 0.7, 0.6), (2.85, 0.5, 0.4), (3.8, 0.1, 0.8), (-2.2, -0.2, 0.35), (2.3, 0.1, 0.3))):
        pb(g, cone(c, (x, 0, z), h, 0.16, "gelo", segs=5), 0.010)
    pb(g, c.caixa((-0.55, 0.13, -1.5), (0.42, 0.26, 0.42), "gelo", chanfro=0.03), 0.010)
    descarregar(c)

    c.ancora("parede", (0.0, 2.1, ZW + 1.2), 0.6)
    c.ancora("teto", (0.0, 2.85, -2.0), 4.0)
    c.ancora("chao_e", (-2.6, 0.0, 0.9), 0.8)
    c.ancora("chao_d", (2.6, 0.0, 0.8), 0.8)
    c.ancora("mesa", (-0.55, 0.26, -1.5), 0.45)
    c.ancora("porta", (GX, 2.1, ZW + 0.5), 0.45)


def main():
    a = args_padrao("lazer_dragao_gelo")
    c = Cena("lazer_dragao_gelo", PALETA)
    construir(c)
    exportar(c, a.saida)


if __name__ == "__main__":
    main()
