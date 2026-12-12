#!/usr/bin/env python3
"""Lazer do Slime Verde: pântano de cogumelos gigantes.

Cogumelos que quicam (squash/stretch), bolhas que sobem do lodo e estouram, sapo que salta de vitória-régia em
vitória-régia (evento), gotas que pendem dos cipós e caem criando ondas na água (evento), vaga-lumes à noite,
cogumelos que brilham, bebês slime pulando ao fundo, cipós balançando, taboas, esporos subindo, nuvens/sol/lua.

  /tmp/bvenv/bin/python tools/cenarios/lazer_slime_classico.py -o /tmp/cenarios/lazer_slime_classico.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _slime_comum import estrela4, instalar_casco_leve, instalar_compactador  # noqa: E402

PALETA = {
    "chao": tons("45633A", 0.16, 0.30, 0.0),
    "musgo": tons("7FB04A", 0.18, 0.34, 0.22),
    "agua": tons("3B8C84", 0.18, 0.34, 0.25),
    "agua_clara": tons("63BDB0", 0.15, 0.30, 0.3),
    "tronco": tons("6B4A32", 0.20, 0.36, 0.15),
    "tronco_esc": tons("4A3324", 0.20, 0.36, 0.10),
    "folha": tons("3E8A4A", 0.20, 0.38, 0.25),
    "folha_esc": tons("2B6B3E", 0.20, 0.38, 0.18),
    "longe1": tons("5E8E6B", 0.14, 0.26, 0.0),
    "longe2": tons("7FAF84", 0.12, 0.22, 0.0),
    "verm": tons("D9443A", 0.20, 0.36, 0.25),
    "roxo": tons("9B5FC2", 0.20, 0.36, 0.25),
    "laranja": tons("F08A3C", 0.20, 0.36, 0.25),
    "turq": tons("4FB8B0", 0.20, 0.36, 0.25),
    "pinta": tons("FFF1D6", 0.14, 0.26, 0.0),
    "caule": tons("F0E2BE", 0.18, 0.34, 0.1),
    "slime": tons("78D94B", 0.20, 0.38, 0.35),
    "sapo": tons("2FA36B", 0.20, 0.38, 0.30),
    "bolha": tons("BDF3D8", 0.15, 0.30, 0.4),
    "flor": tons("F29BB5", 0.15, 0.30, 0.25),
    "vaga": plano("E8FF6A"),
    "luz_cogu": plano("7DFFC8"),
    "ceu_dia": plano("C9EDB0"),
    "ceu_dia2": plano("E6F7C4"),
    "ceu_tarde": plano("F2A55E"),
    "ceu_tarde2": plano("F8CF8A"),
    "ceu_noite": plano("14243C"),
    "ceu_noite2": plano("1F3A55"),
    "sol": plano("FFF3A0"),
    "lua": plano("F4F6D8"),
    "nuvem": plano("FFFFFF"),
}

ZP = -1.6


def cogu(c, g, x, z, h, R, cap, caule="caule", lamela="tronco", pintas="pinta", n_pintas=6, y0=0.0, luz=False):
    """Cogumelo (caule + chapéu em casca + pintas) no grupo g."""
    r = R * 0.26
    c.peca(g, c.tubo([(x, y0, z), (x, y0 + h * 0.5, z), (x, y0 + h, z)], [r * 1.3, r * 0.85, r * 0.95], segs=10 if R > 0.3 else 7,
                     linhas=caule), 0.010 if R > 0.3 else 0.007)
    ys = [-0.02, 0.0, 0.2 * R, 0.45 * R, 0.62 * R, 0.70 * R]
    rs = [R * 0.92, R, R * 0.9, R * 0.62, R * 0.28, 0.02]
    ring = [(x, y0 + h + ys[i], z) for i in range(6)]
    c.peca(g, c.tubo(ring, rs, segs=16 if R > 0.3 else 9, linhas=[lamela, cap, cap, cap, cap]), 0.011 if R > 0.3 else 0.007, luz=luz)
    for k in range(n_pintas):
        a = k * 2.399 + x
        t = 0.28 + 0.5 * ((k * 5) % 7) / 7
        rr = R * (0.30 + 0.55 * t)
        # altura da casca na distância rr
        yy = 0.2 * R
        for i in range(1, 5):
            if rs[i + 1] <= rr <= rs[i]:
                u = (rs[i] - rr) / (rs[i] - rs[i + 1])
                yy = lerp(ys[i], ys[i + 1], u)
        c.peca(g, c.esfera((x + rr * math.cos(a), y0 + h + yy + 0.012, z + rr * math.sin(a)), R * (0.07 + 0.03 * (k % 3)),
                           pintas, segs=6, aneis=3, escala=(1, 0.35, 1)), 0)


def bebe(c, g, x, z, s=1.0):
    c.peca(g, c.esfera((x, 0.15 * s, z), 0.17 * s, "slime", segs=10, aneis=6, escala=(1, 0.78, 1)), 0.008)
    for dx in (-0.06, 0.06):
        c.peca(g, c.esfera((x + dx * s, 0.19 * s, z + 0.14 * s), 0.035 * s, "pinta", segs=6, aneis=4), 0)
        c.peca(g, c.esfera((x + dx * s, 0.19 * s, z + 0.17 * s), 0.018 * s, "preto", segs=5, aneis=3), 0)


def construir(c: Cena):
    # ------------------------------------------------ chão, lodo e céu por período
    c.grupo("terra")
    c.peca("terra", c.caixa((0, -0.30, -3.5), (60, 0.6, 12.0), "chao"), 0, plano=True)   # terra ao fundo até z=-9.5
    c.peca("terra", c.caixa((0, -0.05, 0.4), (10.2, 0.1, 3.7), "chao"), 0, plano=True)
    for (px, pz, rx, rz) in ((-2.7, -1.15, 1.45, 0.75), (3.0, -0.95, 1.25, 0.6), (-0.4, -2.3, 1.2, 0.5)):
        p = c.cilindro((px, 0.0, pz), 0.012, 1.0, "agua", segs=20)
        c.mover(p, escala=(rx, 1, rz), pivo=(px, 0, pz))
        c.peca("terra", p, 0)
        b = c.toro((px, 0.012, pz), 1.0, 0.025, "tronco_esc", segs=20, segs_tubo=4)
        c.mover(b, escala=(rx, 1, rz), pivo=(px, 0, pz))
        c.peca("terra", b, 0)
        q = c.cilindro((px + 0.1 * rx, 0.012, pz - 0.15 * rz), 0.004, 0.55, "agua_clara", segs=18)
        c.mover(q, escala=(rx * 0.6, 1, rz * 0.35), pivo=(px, 0, pz))
        c.peca("terra", q, 0)
    for k in range(9):  # manchas de musgo
        px, pz = -4.2 + (k * 1.37) % 8.4, -0.4 + (k * 0.93) % 2.4
        if abs(px) < 0.9 and pz < 0.9:
            continue
        m = c.cilindro((px, 0.0, pz), 0.012, 0.2 + 0.05 * (k % 3), "musgo", segs=12)
        c.mover(m, escala=(1.5, 1, 0.8), pivo=(px, 0, pz))
        c.peca("terra", m, 0)
    for k in range(3):  # pedrinhas
        px, pz = -4.0 + (k * 0.97) % 8.2, 0.3 + (k * 1.31) % 1.8
        if abs(px) < 0.9 and pz < 0.9:
            continue
        c.peca("terra", c.esfera((px, 0.03, pz), 0.06 + 0.02 * (k % 3), "longe1", segs=6, aneis=4, escala=(1, 0.6, 0.9)),
               0.005)
    # céu
    for per, a, b in (("dia", "ceu_dia", "ceu_dia2"), ("tarde", "ceu_tarde", "ceu_tarde2"),
                      ("noite", "ceu_noite", "ceu_noite2")):
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 4.5, -9.5), (60, 16, 0.2), a), 0, luz=True)
        c.peca(g, c.caixa((0, 1.0, -9.4), (60, 3.2, 0.2), b), 0, luz=True)
    g = c.grupo("sol_dia", pivo=(-2.2, 3.6, -9.2), pai="ceu_dia")
    c.peca(g, c.cilindro((-2.2, 3.6, -9.2), 0.1, 0.9, "sol", eixo="z", segs=24), 0, luz=True)
    for k in range(10):
        a = k * math.pi / 5
        c.peca(g, c.extrudar([(-0.1, 1.05), (0.1, 1.05), (0, 1.55)], 0.05, "sol", origem=(-2.2, 3.6, -9.1), rot=(0, 0, -math.degrees(a))), 0, luz=True)
    c.girar(g, "z", -1)
    g = c.grupo("sol_tarde", pivo=(1.8, 1.6, -9.2), pai="ceu_tarde")
    c.peca(g, c.cilindro((1.8, 1.6, -9.2), 0.1, 1.3, "sol", eixo="z", segs=24), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.08, ciclos=1)
    g = c.grupo("lua", pivo=(2.4, 3.8, -9.2), pai="ceu_noite")
    c.peca(g, c.cilindro((2.4, 3.8, -9.2), 0.1, 0.95, "lua", eixo="z", segs=24), 0, luz=True)
    for dx, dy, r in ((-0.3, 0.2, 0.18), (0.25, -0.2, 0.12), (0.2, 0.35, 0.09)):
        c.peca(g, c.cilindro((2.4 + dx, 3.8 + dy, -9.08), 0.02, r, "ceu_noite2", eixo="z", segs=12), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.06, ciclos=1)
    for k, (x, y) in enumerate([(-3.4, 3.4), (-1.2, 4.6), (0.4, 3.3), (-2.6, 5.4), (4.3, 5.0), (3.6, 2.7), (-0.6, 2.4)]):
        g = c.grupo(f"estrela{k}", pivo=(x, y, -9.2), pai="ceu_noite")
        estrela4(c, g, x, y, -9.2, 0.22, "lua")
        c.oscilar(g, "esc", "xyz", 0.5, ciclos=[1, 2, 3, 2, 1, 3, 2][k], fase=k * 0.11)
    for k, (x, y, e) in enumerate([(-3.5, 4.0, 1.0), (1.0, 4.6, 0.8), (3.8, 3.2, 1.2)]):
        g = c.grupo(f"nuvem{k}", pivo=(x, y, -9.0), pai="ceu_dia")
        bolas = [c.esfera((x + dx * e, y + dy * e, -9.0), r * e, "nuvem", segs=10, aneis=6, escala=(1, 1, 0.2))
                 for dx, dy, r in ((0, 0, 0.55), (0.55, -0.05, 0.42), (-0.5, -0.1, 0.4))]
        c.peca(g, c.juntar_obs(bolas), 0, luz=True)
        c.oscilar(g, "pos", "x", 0.9, ciclos=1, fase=k * 0.3)
    # colinas / árvores distantes (escurecem com o período)
    c.grupo("longe")
    for k in range(13):
        x = -12 + k * 2.0
        z = -6.5 if k % 2 else -5.0
        h = 1.8 + 0.8 * ((k * 5) % 4) / 3
        lin = "longe1" if k % 2 else "longe2"
        c.peca("longe", c.esfera((x, h * 0.3, z), h * 0.75, lin, segs=8, aneis=5, escala=(0.9, 1.0, 0.9)), 0)
        c.peca("longe", c.cilindro((x, 0, z), h * 0.4, 0.13, "tronco_esc", segs=5, tampa=False), 0)
    c.grupo("longe_cogu")
    for k, x in enumerate((-5.5, -3.2, 2.6, 5.2, 0.8)):
        zc = -4.0
        c.peca("longe_cogu", c.cilindro((x, 0, zc), 0.9 + 0.2 * k % 3, 0.13, "caule", segs=8), 0.0)
        c.peca("longe_cogu", c.esfera((x, 1.0 + 0.2 * (k % 3), zc), 0.55, ["verm", "roxo", "laranja", "turq", "verm"][k],
                                       segs=9, aneis=5, escala=(1, 0.55, 1)), 0)

    # ------------------------------------------------ árvores grandes e canopy
    for k, (x, z, r, h) in enumerate(((0.95, -2.25, 0.46, 3.6), (-2.7, -2.4, 0.36, 3.4), (3.2, -2.5, 0.42, 3.4),
                                      (-4.4, -2.3, 0.4, 3.4), (4.9, -2.0, 0.34, 3.2))):
        g = "arvores"
        c.peca(g, c.tubo([(x, 0, z), (x, 0.4, z), (x + 0.05, 1.8, z), (x - 0.03, h, z)], [r * 1.6, r * 1.05, r * 0.85, r * 0.8],
                         segs=8, linhas="tronco"), 0.012)
        for dx in (-1, 1):  # raízes
            c.peca(g, c.tubo([(x + dx * r * 0.9, 0.04, z), (x + dx * r * 1.7, 0.02, z + 0.25 * dx)], [r * 0.4, r * 0.18],
                             segs=6, linhas="tronco_esc"), 0.006)
        for j in range(5):  # veios de casca
            yy = 0.5 + j * 0.55
            c.peca(g, c.tinta([(x - r * 0.55, yy, z + r * 0.84), (x - r * 0.4, yy + 0.25, z + r * 0.9)], 0.02,
                              linha="tronco_esc", normal=(0, 0, 1), afasta=0.0), 0)
        c.peca(g, c.esfera((x, h + 0.2, z - 0.1), 1.3, "folha_esc", segs=8, aneis=5, escala=(1.6, 0.55, 1.2)), 0.010, ratio=0.5)
        c.peca(g, c.esfera((x + 0.5, h - 0.2, z + 0.05), 0.7, "folha", segs=8, aneis=5, escala=(1.4, 0.6, 1.0)), 0.006)
    # toca na árvore principal (porta)
    c.peca("arvores", c.caixa((0.95, 0.45, -1.78), (0.52, 0.9, 0.05), "preto", chanfro=0.0), 0)
    c.peca("arvores", c.cilindro((0.95, 0.9, -1.80), 0.06, 0.26, "preto", eixo="z", segs=16), 0)
    c.peca("arvores", c.toro((0.95, 0.9, -1.77), 0.27, 0.035, "tronco_esc", segs=16, segs_tubo=5, rot=(90, 0, 0)), 0.004)
    c.peca("arvores", c.tubo([(0.69, 0.0, -1.76), (0.69, 0.9, -1.76)], 0.035, segs=6, linhas="tronco_esc"), 0.004)
    c.peca("arvores", c.tubo([(1.21, 0.0, -1.76), (1.21, 0.9, -1.76)], 0.035, segs=6, linhas="tronco_esc"), 0.004)
    g = c.grupo("luz_toca", periodo="noite")
    arc = [(-0.2, 0), (0.2, 0), (0.2, 0.55)] + [(0.2 * math.cos(math.pi * i / 8), 0.55 + 0.2 * math.sin(math.pi * i / 8)) for i in range(1, 8)] + [(-0.2, 0.55)]
    c.peca(g, c.extrudar(arc, 0.004, "vaga", origem=(0.95, 0.0, -1.752)), 0, luz=True)
    c.oscilar(g, "esc", "y", 0.04, ciclos=4)

    # ------------------------------------------------ cipós e gotas (evento)
    for k, x in enumerate((-3.2, -1.9, -0.3, 1.9, 3.7, 0.2)):
        g = c.grupo(f"cipo{k}", pivo=(x, 3.0, -1.9 + 0.1 * (k % 2)))
        comp = 1.1 + 0.5 * (k % 3)
        zc = -1.9 + 0.1 * (k % 2)
        cam = [(x, 3.0, zc), (x + 0.05, 3.0 - comp * 0.4, zc), (x - 0.04, 3.0 - comp * 0.75, zc), (x, 3.0 - comp, zc)]
        c.peca(g, c.tubo(cam, [0.025, 0.02, 0.016, 0.01], segs=6, linhas="folha_esc"), 0.006)
        for j in range(1, 4):
            for s in (-1, 1):
                c.peca(g, c.esfera((cam[j][0] + s * 0.07, cam[j][1] - 0.03, zc + 0.02), 0.06, "folha", segs=6, aneis=4,
                                   escala=(1, 0.5, 0.7)), 0)
        c.oscilar_multi(g, [("rot", "z", 3.0, 1, k * 0.17), ("rot", "x", 1.6, 2, k * 0.31)])
    ondas = [(-2.35, -0.85, -0.6), (3.0, -0.8, 0.5)]  # ondas e gotas
    for k, (px, pz, t0) in enumerate((( -3.1, -0.9, 20), (2.6, -0.75, 95), (-2.0, -1.5, 170))):
        topo = 2.15
        g = c.grupo(f"gota{k}", pivo=(px, topo, pz))
        c.peca(g, c.esfera((px, topo, pz), 0.045, "bolha", segs=8, aneis=6, escala=(0.8, 1.25, 0.8)), 0.004)
        pos, esc = [(0, 0.0)], [(0, 0.01)]
        pos.append((t0, 0.0)); esc.append((t0, 0.01))
        esc.append((t0 + 18, 1.0)); pos.append((t0 + 18, 0.0))
        for i in range(1, 9):
            u = i / 8
            q = t0 + 18 + 14 * u
            pos.append((q, -(topo - 0.03) * u * u)); esc.append((q, 1.0))
        pos.append((t0 + 33, -(topo - 0.03))); esc.append((t0 + 33, 0.01))
        pos.append((LOOP, -(topo - 0.03))); esc.append((LOOP, 0.01))
        pos.append((LOOP, 0.0)) if False else None
        c.chaves_multi(g, {("pos", "y"): sorted(set(pos)), ("esc", "xyz"): sorted(set(esc))}, interp="LINEAR")
        g2 = c.grupo(f"onda{k}", pivo=(px, 0.03, pz))
        for i, (rr, w) in enumerate(((0.3, 0.018),)):
            c.peca(g2, c.toro((px, 0.03, pz), rr, w, "agua_clara", segs=20, segs_tubo=4), 0)
        q1 = t0 + 32
        c.chaves_multi(g2, {("esc", "x"): [(0, 0.01), (q1, 0.2), (q1 + 30, 1.5), (q1 + 31, 0.01), (LOOP, 0.01)],
                            ("esc", "z"): [(0, 0.01), (q1, 0.2), (q1 + 30, 1.5), (q1 + 31, 0.01), (LOOP, 0.01)]},
                       interp="LINEAR")

    # ------------------------------------------------ cogumelos gigantes que quicam
    cogs = [("m_verm", -1.55, -1.05, 1.15, 0.62, "verm", 0.0), ("m_roxo", 1.75, -1.15, 0.95, 0.55, "roxo", 0.2),
            ("m_laranja", 3.55, -1.55, 1.55, 0.78, "laranja", 0.4), ("m_turq", -3.6, -1.6, 1.4, 0.7, "turq", 0.6),
            ("m_peq1", -0.55, -1.5, 0.45, 0.27, "verm", 0.8), ("m_peq2", 0.15, -1.45, 0.34, 0.2, "roxo", 0.1),
            ("m_peq3", 2.95, 0.15, 0.30, 0.2, "laranja", 0.5), ("m_peq4", -2.15, 0.65, 0.32, 0.2, "turq", 0.35)]
    for nome, x, z, h, R, cap, fase in cogs:
        g = c.grupo(nome, pivo=(x, 0.0, z))
        cogu(c, g, x, z, h, R, cap, n_pintas=5 if R > 0.3 else 0)
        # quica: aperta, estica, solta
        q = lambda a: (int(a * 0 + (a + fase * 240)) % 240)
        t = (fase * 240) % 120
        ks = [(0, 1.0), (t, 1.0), (t + 10, 0.86), (t + 20, 1.12), (t + 32, 0.97), (t + 42, 1.0), (120, 1.0)]
        ks = sorted(set(ks + [(q_ + 120, v) for q_, v in ks if q_ + 120 <= LOOP]))
        ks = [(a, v) for a, v in ks if a <= LOOP]
        if ks[-1][0] != LOOP:
            ks.append((LOOP, ks[0][1]))
        ks[0] = (0, ks[0][1])
        ksx = [(a, 1.0 + (1.0 - v) * 0.6) for a, v in ks]
        c.chaves_multi(g, {("esc", "y"): ks, ("esc", "x"): ksx, ("esc", "z"): ksx})
    # cogumelo-mesa (toco) e toras
    c.grupo("tocos")
    c.peca("tocos", c.cilindro((2.35, 0, -0.6), 0.42, 0.3, "tronco", r_topo=0.26, segs=14), 0.010)
    c.peca("tocos", c.cilindro((2.35, 0.42, -0.6), 0.02, 0.26, "tronco", segs=14), 0)
    for k in range(2):
        c.peca("tocos", c.toro((2.35, 0.42, -0.6), 0.09 + 0.09 * k, 0.006, "tronco", segs=12, segs_tubo=3), 0)
    c.peca("tocos", c.tubo([(-4.05, 0.2, -0.2), (-2.95, 0.2, -0.2)], 0.22, segs=12, linhas="tronco"), 0.010)
    c.peca("tocos", c.cilindro((-2.95, 0.2, -0.2), 0.02, 0.2, "tronco", eixo="x", segs=12), 0)
    c.peca("tocos", c.esfera((-3.6, 0.37, -0.2), 0.2, "musgo", segs=10, aneis=6, escala=(1.8, 0.5, 0.9)), 0.006)
    for x_, h_, cap in ((-3.3, 0.2, "verm"),):
        c.peca("tocos", c.cilindro((x_, 0.38, -0.2), h_, 0.025, "caule", segs=6), 0.003)
        c.peca("tocos", c.esfera((x_, 0.38 + h_, -0.2), 0.07, cap, segs=8, aneis=5, escala=(1, 0.6, 1)), 0.004)

    # ------------------------------------------------ vegetação (taboas balançando, grama, flores)
    for k, (x, z) in enumerate(((-1.3, -1.45), (-3.65, -0.6), (3.7, -0.55), (1.9, -2.0), (-4.2, 0.2))):
        g = c.grupo(f"taboa{k}", pivo=(x, 0, z))
        for j in range(4):
            dx = (j - 1.5) * 0.09
            h = 0.9 + 0.2 * ((j + k) % 3)
            c.peca(g, c.tubo([(x + dx, 0, z), (x + dx * 1.5, h * 0.6, z), (x + dx * 2.0, h, z)], [0.02, 0.014, 0.008],
                             segs=4, linhas="folha"), 0.004)
            if j % 2 == 0:
                c.peca(g, c.tubo([(x + dx * 2.0, h * 0.7, z), (x + dx * 2.0, h + 0.18, z)], [0.04, 0.035], segs=8,
                                 linhas="tronco"), 0.005)
        c.oscilar_multi(g, [("rot", "z", 4.0, 1, k * 0.2), ("rot", "x", 2.0, 2, k * 0.13)])
    c.grupo("grama")
    for k in range(10):
        x = -4.6 + (k * 1.43) % 9.2
        z = -0.5 + (k * 1.31) % 2.6
        if abs(x) < 0.85 and z < 1.0:
            continue
        for j in range(2):
            a = (j - 0.5) * 0.2
            c.peca("grama", c.tubo([(x, 0, z), (x + a * 0.5, 0.1, z), (x + a, 0.2 + 0.05 * (k % 3), z)], [0.016, 0.01, 0.002],
                                   segs=4, linhas="folha", tampa0=False, tampa1=False), 0)
    for k, (x, z) in enumerate(((-1.4, 0.9), (1.6, 0.8), (3.2, 1.1), (-3.0, 1.3), (-4.0, 0.8))):
        c.peca("grama", c.tubo([(x, 0, z), (x, 0.12, z)], 0.008, segs=4, linhas="folha"), 0)
        c.peca("grama", c.esfera((x, 0.14, z), 0.035, "flor", segs=8, aneis=5), 0.003)
        c.peca("grama", c.esfera((x, 0.15, z + 0.03), 0.014, "pinta", segs=6, aneis=4), 0)

    # ------------------------------------------------ vitórias-régias, sapo (evento) e bolhas
    pads = [(-3.3, -1.2), (-2.5, -1.0), (-2.0, -1.55), (-3.0, -0.65)]
    for k, (x, z) in enumerate(pads):
        g = c.grupo(f"vitoria{k}", pivo=(x, 0.03, z))
        c.peca(g, c.cilindro((x, 0.02, z), 0.02, 0.2, "folha", segs=14), 0.005)
        c.peca(g, c.tinta([(x, 0.045, z), (x + 0.18, 0.045, z + 0.06)], 0.02, linha="agua", normal=(0, 1, 0), afasta=0.0), 0)
        if k == 2:
            c.peca(g, c.esfera((x - 0.03, 0.08, z - 0.02), 0.06, "flor", segs=8, aneis=5, escala=(1, 0.9, 1)), 0.004)
            c.peca(g, c.esfera((x - 0.03, 0.12, z - 0.02), 0.03, "pinta", segs=6, aneis=4), 0)
        c.oscilar_multi(g, [("pos", "y", 0.012, 2, k * 0.2), ("rot", "x", 2.5, 1, k * 0.25), ("rot", "z", 2.0, 1, k * 0.4)])
    (x1, z1), (x2, z2) = pads[0], pads[1]
    g = c.grupo("sapo", pivo=(x1, 0.06, z1))
    c.peca(g, c.esfera((x1, 0.14, z1), 0.11, "sapo", segs=10, aneis=6, escala=(1, 0.75, 1.15)), 0.007)
    for dx in (-0.06, 0.06):
        c.peca(g, c.esfera((x1 + dx, 0.24, z1 + 0.07), 0.04, "sapo", segs=6, aneis=4), 0.003)
        c.peca(g, c.esfera((x1 + dx, 0.25, z1 + 0.10), 0.02, "pinta", segs=5, aneis=3), 0)
        c.peca(g, c.esfera((x1 + dx, 0.25, z1 + 0.115), 0.01, "preto", segs=4, aneis=3), 0)
        c.peca(g, c.esfera((x1 + dx * 1.7, 0.07, z1 - 0.05), 0.045, "sapo", segs=6, aneis=4, escala=(0.6, 0.8, 1.4)), 0.003)
    c.peca(g, c.tinta([(x1 - 0.05, 0.145, z1 + 0.108), (x1 + 0.05, 0.145, z1 + 0.108)], 0.01, normal=(0, 0, 1)), 0)
    dx, dz = x2 - x1, z2 - z1
    ks = {"x": [(0, 0)], "y": [(0, 0)], "z": [(0, 0)]}
    def seg(q0, dur, ax, az, bx, bz):
        for i in range(0, 13):
            u = i / 12
            q = q0 + dur * u
            ks["x"].append((q, lerp(ax, bx, u))); ks["z"].append((q, lerp(az, bz, u)))
            ks["y"].append((q, 0.55 * 4 * u * (1 - u)))
    ks["x"].append((60, 0)); ks["y"].append((60, 0)); ks["z"].append((60, 0))
    seg(60, 22, 0, 0, dx, dz)
    for kk in "xyz":
        v = {"x": dx, "y": 0, "z": dz}[kk]
        ks[kk].append((150, v))
    seg(150, 22, dx, dz, 0, 0)
    for kk in "xyz":
        ks[kk].append((LOOP, 0))
    c.chaves_multi(g, {("pos", kk): sorted(set(v)) for kk, v in ks.items()}, interp="LINEAR")
    g = c.grupo("sapo_papo", pivo=(x1, 0.12, z1 + 0.1), pai="sapo")
    c.peca(g, c.esfera((x1, 0.12, z1 + 0.1), 0.045, "pinta", segs=8, aneis=5), 0.003)
    c.oscilar(g, "esc", "xyz", 0.35, ciclos=6)
    for k, (bx, bz, t0) in enumerate(((-2.7, -1.35, 10), (-3.5, -0.9, 70), (2.85, -0.9, 120), (3.3, -1.1, 190),
                                      (-0.5, -2.3, 40), (0.2, -2.25, 150))):
        g = c.grupo(f"bolha{k}", pivo=(bx, 0.02, bz))
        c.peca(g, c.esfera((bx, 0.04, bz), 0.06, "bolha", segs=8, aneis=6), 0.004)
        esc = [(0, 0.01), (t0, 0.01), (t0 + 40, 1.0), (t0 + 52, 1.3), (t0 + 53, 0.01), (LOOP, 0.01)]
        pos = [(0, 0.0), (t0, 0.0), (t0 + 40, 0.12), (t0 + 52, 0.18), (t0 + 53, 0.0), (LOOP, 0.0)]
        if t0 + 53 > LOOP:
            esc = [(0, 0.01), (LOOP, 0.01)]
        c.chaves_multi(g, {("esc", "xyz"): esc, ("pos", "y"): pos}, interp="LINEAR")

    # ------------------------------------------------ bebês slime pulando ao fundo (eventos)
    for k, (x, z, t0) in enumerate(((-1.15, -0.95, 10), (1.2, -0.7, 70), (0.45, -1.35, 140), (-2.2, -0.3, 105))):
        g = c.grupo(f"bebe{k}", pivo=(x, 0.0, z))
        bebe(c, g, x, z, 0.9 + 0.1 * (k % 2))
        py, sy, sx = [(0, 0.0)], [(0, 1.0)], [(0, 1.0)]
        for rep in range(2):
            b = t0 + rep * 120
            if b >= LOOP - 40:
                b -= 120
            pass
        base = t0 % 120
        for rep in (0, 120):
            b = base + rep
            if b + 36 > LOOP:
                continue
            py += [(b, 0.0), (b + 6, 0.0), (b + 18, 0.38), (b + 30, 0.0)]
            sy += [(b, 1.0), (b + 6, 0.8), (b + 18, 1.18), (b + 30, 0.82), (b + 36, 1.0)]
            sx += [(b, 1.0), (b + 6, 1.15), (b + 18, 0.88), (b + 30, 1.12), (b + 36, 1.0)]
        py.append((LOOP, 0.0)); sy.append((LOOP, 1.0)); sx.append((LOOP, 1.0))
        c.chaves_multi(g, {("pos", "y"): sorted(set(py)), ("esc", "y"): sorted(set(sy)), ("esc", "x"): sorted(set(sx)),
                           ("esc", "z"): sorted(set(sx))}, interp="LINEAR")

    # ------------------------------------------------ esporos subindo e cogumelinhos brilhantes (noite/tarde)
    for k, (x, z) in enumerate(((-1.55, -1.05), (1.75, -1.15), (3.55, -1.55), (-3.6, -1.6))):
        for j in range(1):
            g = c.grupo(f"esporo{k}_{j}", pivo=(x + 0.1 * j, 1.5 + 0.3 * k, z), periodo=None)
            c.peca(g, c.esfera((x + 0.1 * j, 1.5 + 0.3 * k, z), 0.022, "pinta", segs=6, aneis=4), 0)
            ks = []
            for q in range(0, LOOP + 1, 20):
                f = ((q + (k * 2 + j) * 60) % 240) / 240
                ks.append((q, (0.6 * f, 0.05 * math.sin(f * 12), 0)))
            c.chaves_multi(g, {("pos", "y"): [(q, p[0]) for q, p in ks], ("pos", "x"): [(q, p[1]) for q, p in ks],
                               ("esc", "xyz"): [(q, max(0.01, math.sin(math.pi * (((q + (k * 2 + j) * 60) % 240) / 240)))) for q, p in ks]},
                           interp="LINEAR")
    for k, (x, z, h) in enumerate(((-0.95, 0.9, 0.2), (1.1, 1.0, 0.26), (3.4, 0.9, 0.22), (-3.3, 1.0, 0.24), (-1.9, -0.3, 0.18))):
        g = c.grupo(f"cogu_luz{k}", pivo=(x, 0, z), periodo="noite")
        c.peca(g, c.cilindro((x, 0, z), h, 0.03, "caule", segs=6), 0.003)
        c.peca(g, c.esfera((x, h, z), 0.09, "luz_cogu", segs=10, aneis=6, escala=(1, 0.65, 1)), 0.0, luz=True)
        c.oscilar(g, "esc", "xyz", 0.12, ciclos=[2, 3, 1, 2, 4][k], fase=k * 0.2)
    # ------------------------------------------------ vaga-lumes
    for per, n in (("noite", 9), ("tarde", 4)):
        for k in range(n):
            x = -3.8 + (k * 1.77) % 7.8
            y = 0.5 + (k * 0.53) % 1.5
            z = -1.0 + (k * 0.71) % 1.6 - (0.6 if abs(x) < 1 else 0)
            if abs(x) < 0.9 and z > -0.7:
                z = -1.2
            g = c.grupo(f"vagalume_{per}{k}", pivo=(x, y, z), periodo=per)
            c.peca(g, c.esfera((x, y, z), 0.035, "vaga", segs=6, aneis=4), 0, luz=True)
            c.oscilar_multi(g, [("pos", "x", 0.35 + 0.1 * (k % 3), 1 + k % 2, k * 0.13), ("pos", "y", 0.18, 2, k * 0.27),
                                ("pos", "z", 0.2, 1, k * 0.41), ("esc", "xyz", 0.5, 3 + k % 3, k * 0.2)])

    # ------------------------------------------------ âncoras
    c.ancora("parede", (-0.4, 2.1, -1.74), 0.55)
    c.ancora("teto", (0.0, 2.72, -1.85), 3.4)
    c.ancora("chao_e", (-2.25, 0.0, 0.45), 0.85)
    c.ancora("chao_d", (2.75, 0.0, 0.55), 0.85)
    c.ancora("mesa", (2.35, 0.43, -0.6), 0.45)
    c.ancora("porta", (0.95, 1.28, -1.76), 0.45)


def main():
    a = args_padrao("lazer_slime_classico")
    instalar_compactador(3)
    instalar_casco_leve()
    c = Cena("lazer_slime_classico", PALETA)
    construir(c)
    c.exportar(a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
