#!/usr/bin/env python3
"""Lazer do Unicórnio de Ouro: TEMPLO DOURADO.

Terraço de templo no alto da montanha: colunas de ouro, escadaria com tapete real, disco solar com raios girando no
altar, braseiros crepitando, estátuas de unicórnio, baú de tesouro, gemas girando, sinos dourados balançando,
guirlandas e folhas de louro, raios de luz (sol/lua) com poeira dourada, mar de nuvens ao fundo; eventos: os sinos
tocam, moedas pulam do baú, brilho percorre o disco solar.

  /tmp/bvenv/bin/python tools/cenarios/lazer_unicornio_dourado.py -o /tmp/cenarios/lazer_unicornio_dourado.glb
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
from _uni_comum import (brilho4, ceus, ciclo, estrela_pts, estrelas_ceu, exportar_leve, nuvem_plana,  # noqa: E402
                        pulso)

PALETA = {
    "areia": tons("EBD6A4", 0.14, 0.28, 0.15),
    "areia2": tons("D2B070", 0.16, 0.32, 0.12),
    "ouro": tons("F4B91C", 0.20, 0.38, 0.38),
    "ouro2": tons("C98A14", 0.20, 0.38, 0.25),
    "tapete": tons("B8272F", 0.20, 0.36, 0.2),
    "louro": tons("78AE4C", 0.20, 0.38, 0.22),
    "louro_e": tons("4C8738", 0.20, 0.38, 0.15),
    "longe": tons("C9A66E", 0.12, 0.24, 0.0),
    "nuvem": tons("FFF0C8", 0.10, 0.22, 0.0),
    "gema_a": plano("FF4D8D"), "gema_b": plano("4DD9FF"), "gema_c": plano("7CFF8A"),
    "chama1": plano("FFB020"), "chama2": plano("FF6A1A"), "chama3": plano("FFF0A0"),
    "branco_luz": plano("FFFFFF"),
    "ceu_dia": plano("8FD8F5"), "ceu_dia2": plano("FFF1C4"),
    "ceu_tarde": plano("F28B54"), "ceu_tarde2": plano("FFD27A"),
    "ceu_noite": plano("141E52"), "ceu_noite2": plano("3B3A86"),
    "sol": plano("FFE070"), "lua": plano("FFF6D0"),
    "raio_dia": plano("FFF2A8"), "raio_tarde": plano("FFD070"), "raio_noite": plano("B8D2FF"),
    "marfim": tons("FFF6E0", 0.12, 0.26, 0.0),
}


def coluna(c, g, x, z, h, e=1.0):
    r = 0.2 * e
    c.peca(g, c.caixa((x, 0.06, z), (r * 3.0, 0.12, r * 3.0), "areia2", chanfro=0.02), 0.01, plano=True)
    c.peca(g, c.cilindro((x, 0.12, z), 0.1, r * 1.35, "ouro2", segs=10), 0.01)
    c.peca(g, c.cilindro((x, 0.22, z), h - 0.4, r, "ouro", segs=10, r_topo=r * 0.9), 0.012)
    for dx in (-0.13, -0.045, 0.045, 0.13):  # caneluras (tinta)
        zb = math.sqrt(max(1e-6, r * r - (dx * e) ** 2)) + 0.004
        zt = math.sqrt(max(1e-6, (0.9 * r) ** 2 - (dx * e) ** 2)) + 0.004
        c.peca(g, c.tinta([(x + dx * e, 0.3, z + zb), (x + dx * e, h - 0.25, z + zt)], 0.014, normal=(0, 0, 1), afasta=0.0, linha="ouro2"), 0)
    c.peca(g, c.cilindro((x, h - 0.18, z), 0.1, r * 1.25, "ouro2", segs=10), 0.01)
    c.peca(g, c.caixa((x, h - 0.04, z), (r * 3.0, 0.1, r * 3.0), "ouro", chanfro=0.02), 0.01, plano=True)
    for s in (-1, 1):  # volutas do capitel
        c.peca(g, c.toro((x + s * r * 1.15, h - 0.17, z + r * 0.9), r * 0.45, 0.035, "ouro", segs=8, segs_tubo=4, rot=(90, 0, 0)), 0.005)


def estatua_unicornio(c, g, x, z, s, e=1.0):
    """Estátua dourada de unicórnio olhando para o centro (s=+1 olha para +x). Em pedestal."""
    c.peca(g, c.caixa((x, 0.3, z), (0.7, 0.6, 0.5), "areia", chanfro=0.03), 0.012, plano=True)
    c.peca(g, c.caixa((x, 0.62, z), (0.78, 0.07, 0.58), "areia2", chanfro=0.02), 0.01, plano=True)
    by0 = 0.62 + 0.04
    by = by0 + 0.1
    c.peca(g, c.esfera((x, by + 0.3 * e, z), 0.2 * e, "ouro", segs=9, aneis=6, escala=(1.45, 0.85, 0.85)), 0.011)
    c.peca(g, c.tubo([(x + s * 0.2 * e, by + 0.32 * e, z), (x + s * 0.28 * e, by + 0.5 * e, z), (x + s * 0.34 * e, by + 0.62 * e, z)],
                     [0.11 * e, 0.09 * e, 0.075 * e], segs=6, linhas="ouro"), 0.01)
    c.peca(g, c.esfera((x + s * 0.42 * e, by + 0.66 * e, z), 0.085 * e, "ouro", segs=8, aneis=5, escala=(1.35, 1, 0.9)), 0.009)
    c.peca(g, c.cilindro((x + s * 0.4 * e, by + 0.72 * e, z), 0.22 * e, 0.022 * e, "ouro2", r_topo=0.001, segs=5, eixo=(s * 0.45, 1, 0)), 0.006)
    for dz in (-0.045, 0.045):
        c.peca(g, c.extrudar([(0, 0), (0.035 * e * s, 0.09 * e), (0.07 * e * s, 0)] if s > 0 else [(0, 0), (-0.07 * e, 0), (-0.035 * e, 0.09 * e)],
                             0.02, "ouro", origem=(x + s * 0.33 * e, by + 0.74 * e, z + dz)), 0.004)
    for lx, lz in ((-0.17, -0.09), (-0.17, 0.09), (0.15, -0.09), (0.15, 0.09)):
        c.peca(g, c.cilindro((x + lx * e, by0, z + lz * e), 0.3 * e, 0.045 * e, "ouro", r_topo=0.035 * e, segs=6), 0.006)
    c.peca(g, c.tubo([(x - s * 0.27 * e, by + 0.36 * e, z), (x - s * 0.38 * e, by + 0.32 * e, z), (x - s * 0.36 * e, by + 0.1 * e, z)],
                     [0.03 * e, 0.05 * e, 0.02 * e], segs=5, linhas="ouro2"), 0.005)


def sino(c, nome, x, y, z, e, fase, big=False):
    g = c.grupo(nome, pivo=(x, y, z))
    c.peca(g, c.tubo([(x, y, z), (x, y - 0.16 * e, z)], 0.008, segs=3, linhas="preto"), 0)
    prof = [(0.03, 0.0), (0.07, -0.03), (0.09, -0.12), (0.12, -0.2), (0.17, -0.3)]
    caminho = [(x, y - 0.16 * e + py * e, z) for _, py in prof]
    rs = [r * e for r, _ in prof]
    c.peca(g, c.tubo(caminho, rs, segs=8, linhas="ouro", tampa0=True, tampa1=False), 0.009)
    c.peca(g, c.toro((x, y - 0.46 * e, z), 0.17 * e, 0.015 * e, "ouro2", segs=10, segs_tubo=4), 0.004)
    gc = c.grupo(nome + "_badalo", pivo=(x, y - 0.36 * e, z), pai=g)
    c.peca(gc, c.esfera((x, y - 0.5 * e, z), 0.04 * e, "ouro2", segs=6, aneis=4), 0.005)
    amp = 6
    c.chaves(g, "rot", "z", [(0, 0), (30, amp * 0.5), (60, 0), (90, -amp * 0.5), (110, 0), (120, 0), (127, 22), (135, -20), (142, 18), (150, -15),
                              (158, 12), (166, -9), (174, 6), (182, -3), (190, 0), (LOOP, 0)] if fase == 0 else
             [(0, 0), (30, -amp * 0.4), (60, 0), (90, amp * 0.4), (110, 0), (123, 0), (130, -20), (138, 18), (146, -16), (154, 13), (162, -10),
              (170, 7), (178, -4), (186, 0), (LOOP, 0)])
    c.chaves(gc, "rot", "z", [(0, 0), (127, 0), (135, 30), (143, -28), (151, 24), (159, -18), (167, 12), (175, -7), (185, 0), (LOOP, 0)] if fase == 0 else
             [(0, 0), (123, 0), (131, -28), (139, 26), (147, -22), (155, 17), (163, -12), (171, 8), (181, 0), (LOOP, 0)])


def folhas_louro(c, g, pts, tam=0.07, cor1="louro", cor2="louro_e"):
    for k, (px, py, pz, ang) in enumerate(pts):
        poly = [(0, 0), (0.45 * tam, 0.3 * tam), (0, 1.0 * tam), (-0.45 * tam, 0.3 * tam)]
        c.peca(g, c.extrudar(poly, 0.01, cor1 if k % 2 else cor2, origem=(px, py, pz), rot=(0, 0, ang)), 0.003)


def chama(c, nome, x, y, z, e, fase, periodo=None):
    g = c.grupo(nome, pivo=(x, y, z), periodo=periodo)
    c.peca(g, c.cilindro((x, y, z), 0.28 * e, 0.09 * e, "chama2", r_topo=0.001, segs=6), 0, luz=True)
    gi = c.grupo(nome + "_i", pivo=(x, y, z), pai=g)
    c.peca(gi, c.cilindro((x, y, z), 0.2 * e, 0.06 * e, "chama1", r_topo=0.001, segs=6), 0, luz=True)
    c.peca(gi, c.cilindro((x, y, z), 0.12 * e, 0.035 * e, "chama3", r_topo=0.001, segs=5), 0, luz=True)
    c.oscilar_multi(g, [("esc", "y", 0.2, 7, fase), ("esc", "x", 0.1, 5, fase + 0.3), ("rot", "z", 5, 3, fase)])
    c.oscilar_multi(gi, [("esc", "y", 0.25, 11, fase + 0.5), ("rot", "z", -6, 4, fase)])


def braseiro(c, g, nome, x, z, fase):
    for k in range(3):
        a = math.radians(90 + 120 * k)
        c.peca(g, c.tubo([(x + 0.2 * math.cos(a), 0.0, z + 0.2 * math.sin(a)), (x + 0.06 * math.cos(a), 0.62, z + 0.06 * math.sin(a))], 0.022,
                         segs=5, linhas="ouro2"), 0.006)
    c.peca(g, c.cilindro((x, 0.58, z), 0.14, 0.12, "ouro", r_topo=0.26, segs=10), 0.01)
    c.peca(g, c.toro((x, 0.72, z), 0.26, 0.025, "ouro2", segs=12, segs_tubo=4), 0.005)
    c.peca(g, c.cilindro((x, 0.68, z), 0.04, 0.22, "chama2", segs=10), 0, luz=True)
    chama(c, nome, x, 0.7, z, 1.15, fase)
    g2 = c.grupo(nome + "_fagulha", pivo=(x, 0.9, z))
    c.peca(g2, c.esfera((x, 0.9, z), 0.018, "chama3", segs=4, aneis=3), 0, luz=True)
    ciclo(c, g2, 60, int(fase * 60), lambda f: {("pos", "y"): 0.5 * f, ("pos", "x"): 0.08 * math.sin(f * 9), ("esc", "xyz"): pulso(f, 0.3)},
          passo=5)


def construir(c: Cena):
    ceus(c, {"dia": ("ceu_dia", "ceu_dia2"), "tarde": ("ceu_tarde", "ceu_tarde2"), "noite": ("ceu_noite", "ceu_noite2")})
    # astros
    g = c.grupo("sol", pivo=(3.3, 3.3, -8.4), periodo="dia")
    c.peca(g, c.cilindro((3.3, 3.3, -8.4), 0.05, 0.8, "sol", eixo="z", segs=24), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.05, ciclos=3)
    g = c.grupo("sol_raios", pivo=(3.3, 3.3, -8.42), periodo="dia")
    for k in range(12):
        a = 2 * math.pi * k / 12
        c.peca(g, c.extrudar([(math.cos(a - 0.12) * 0.95, math.sin(a - 0.12) * 0.95), (math.cos(a) * 1.4, math.sin(a) * 1.4),
                              (math.cos(a + 0.12) * 0.95, math.sin(a + 0.12) * 0.95)], 0.03, "sol", origem=(3.3, 3.3, -8.42)), 0, luz=True)
    c.girar(g, "z", 1)
    g = c.grupo("sol_tarde", pivo=(-3.0, 1.1, -8.4), periodo="tarde")
    c.peca(g, c.cilindro((-3.0, 1.1, -8.4), 0.05, 1.3, "sol", eixo="z", segs=28), 0, luz=True)
    c.peca(g, c.cilindro((-3.0, 1.1, -8.42), 0.05, 1.8, "ceu_tarde2", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "pos", "y", 0.1, ciclos=1)
    g = c.grupo("lua", pivo=(-3.2, 3.3, -8.4), periodo="noite")
    c.peca(g, c.cilindro((-3.2, 3.3, -8.4), 0.05, 0.85, "lua", eixo="z", segs=28), 0, luz=True)
    c.peca(g, c.cilindro((-2.85, 3.45, -8.36), 0.05, 0.72, "ceu_noite", eixo="z", segs=28), 0, luz=True)
    c.oscilar(g, "rot", "z", 3, ciclos=1)
    estrelas_ceu(c, [(-1.4, 3.3), (0.6, 3.8), (2.2, 3.1), (-5.0, 2.7), (5.2, 2.6), (1.0, 2.9), (-0.4, 3.0)], ["branco_luz", "sol", "chama3"])
    # mar de nuvens douradas e montanhas distantes
    f = c.grupo("fixo")
    for k in range(7):
        nuvem_plana(c, f, (-9 + k * 3.0, -0.9 - 0.1 * (k % 2), -6.5 - (k % 2)), 2.4 + 0.3 * (k % 3), "nuvem", cont=0.02, larg=1.2, prof=0.4)
    pts = [(-9, 0)] + [(-9 + i, 0.5 + 0.9 * abs(math.sin(i * 1.1 + 0.5))) for i in range(19)] + [(9, 0)]
    c.peca(f, c.extrudar(pts[::-1], 0.3, "longe", origem=(0, -0.2, -7.0)), 0)
    for k, (x, y, z, e, dx) in enumerate(((-3.8, 2.4, -6.0, 1.4, 0.5), (3.7, 2.7, -6.5, 1.5, -0.5), (0.4, 3.4, -7.4, 1.6, 0.4))):
        g = c.grupo(f"nuvem{k}", pivo=(x, y, z))
        nuvem_plana(c, g, (x, y, z), e, "nuvem", cont=0.014, prof=0.4)
        c.oscilar_multi(g, [("pos", "x", dx, 1, k * 0.2), ("pos", "y", 0.05, 2, k * 0.1)])

    # ------------------------------------------------ terraço (piso, balaustrada, tapete)
    c.peca(f, c.caixa((0, -0.2, -1.6), (13.0, 0.4, 7.2), "areia"), 0, plano=True)
    for k in range(-6, 7):  # juntas do piso
        c.peca(f, c.tinta([(k * 1.0, 0, 2.0), (k * 1.0, 0, -5.1)], 0.012, normal=(0, 1, 0), afasta=0.003, linha="areia2"), 0)
    for k in range(7):
        c.peca(f, c.tinta([(-6.4, 0, 1.6 - k * 1.0), (6.4, 0, 1.6 - k * 1.0)], 0.012, normal=(0, 1, 0), afasta=0.003, linha="areia2"), 0)
    # tapete real
    c.peca(f, c.tinta([(0, 0, 2.0), (0, 0, -1.9)], 1.0, normal=(0, 1, 0), afasta=0.006, linha="tapete"), 0)
    for s in (-1, 1):
        c.peca(f, c.tinta([(s * 0.5, 0, 2.0), (s * 0.5, 0, -1.9)], 0.045, normal=(0, 1, 0), afasta=0.008, linha="ouro"), 0)
    for k in range(5):
        c.peca(f, c.extrudar([(0, 0.07), (0.05, 0), (0, -0.07), (-0.05, 0)], 0.004, "ouro", plano="xz", origem=(0, 0.01, 1.4 - k * 0.7)), 0)
    # escadaria até a plataforma do altar
    for i in range(5):
        h = 0.16 * (i + 1)
        zf = -1.9 - 0.3 * i
        prof = zf + 3.4
        c.peca(f, c.caixa((0, h / 2, (zf - 3.4) / 2), (3.2, h, -prof if prof < 0 else 0.3), "areia2", chanfro=0.012), 0.009, plano=True)
        c.peca(f, c.tinta([(-1.55, h - 0.04, zf + 0.001), (1.55, h - 0.04, zf + 0.001)], 0.03, normal=(0, 0, 1), afasta=0.0, linha="ouro"), 0)
    c.peca(f, c.caixa((0, 0.4, -4.15), (3.2, 0.8, 1.5), "areia2", chanfro=0.02), 0.01, plano=True)
    c.peca(f, c.tinta([(0, 0.803, -4.7), (0, 0.803, -3.4)], 0.9, normal=(0, 1, 0), afasta=0.0, linha="tapete"), 0)
    for k in range(5):  # tapete sobe os degraus
        h = 0.16 * (k + 1)
        c.peca(f, c.tinta([(0, h + 0.003, -1.9 - 0.3 * k - 0.3), (0, h + 0.003, -1.9 - 0.3 * k)], 0.9, normal=(0, 1, 0), afasta=0.0, linha="tapete"), 0)
        c.peca(f, c.tinta([(0, h - 0.16, -1.9 - 0.3 * k + 0.002), (0, h, -1.9 - 0.3 * k + 0.002)], 0.9, normal=(0, 0, 1), afasta=0.0, linha="tapete"), 0)
    # balaustrada ao fundo
    pos_b = [i * 0.38 - 6.2 for i in range(34)]
    obs = []
    for x in pos_b:
        if abs(x) < 0.8:
            continue
        obs.append(c.cilindro((x, 0.0, -5.2), 0.42, 0.07, "areia", r_topo=0.045, segs=6))
    c.peca(f, c.juntar_obs(obs), 0.006)
    c.peca(f, c.caixa((-3.6, 0.5, -5.2), (5.7, 0.1, 0.16), "areia2", chanfro=0.02), 0.008, plano=True)
    c.peca(f, c.caixa((3.6, 0.5, -5.2), (5.7, 0.1, 0.16), "areia2", chanfro=0.02), 0.008, plano=True)
    c.peca(f, c.caixa((0, 0.5, -5.2), (1.6, 0.1, 0.16), "areia2", chanfro=0.02), 0.008, plano=True)

    # ------------------------------------------------ colunas, arquitrave, guirlandas
    for (x, z, h) in ((-2.05, -1.6, 2.0), (2.05, -1.6, 2.0), (-3.1, -2.9, 2.3), (3.1, -2.9, 2.3), (-4.1, -4.2, 2.6), (4.1, -4.2, 2.6)):
        coluna(c, f, x, z, h)
    c.peca(f, c.caixa((0, 2.16, -1.6), (4.5, 0.14, 0.4), "ouro", chanfro=0.02), 0.011, plano=True)
    c.peca(f, c.caixa((0, 2.29, -1.6), (4.7, 0.1, 0.48), "ouro2", chanfro=0.018), 0.01, plano=True)
    for k in range(9):  # dentículos
        c.peca(f, c.caixa((-1.9 + k * 0.475, 2.04, -1.38), (0.14, 0.08, 0.06), "ouro2"), 0.004)
    # guirlanda de louro na frente da arquitrave
    arco = [(-1.9 + 3.8 * t / 14, 2.12 - 0.22 * math.sin(math.pi * t / 14), -1.36) for t in range(15)]
    c.peca(f, c.tubo(arco, 0.015, segs=3, linhas="louro_e"), 0)
    folhas_louro(c, f, [(x, y - 0.02, z + 0.01, (-60 if k % 2 else 60) + (k % 3) * 6) for k, (x, y, z) in enumerate(arco)], 0.1)
    # ------------------------------------------------ disco solar no altar
    sx, sy, sz = 0.0, 1.55, -4.45
    c.peca(f, c.cilindro((sx, 0.8, sz), 0.7, 0.1, "ouro2", segs=8), 0.009)
    c.peca(f, c.cilindro((sx, 0.8, sz), 0.12, 0.28, "ouro", segs=10), 0.009)
    c.peca(f, c.cilindro((sx, sy, sz), 0.1, 0.62, "ouro", eixo="z", segs=20), 0.012)
    c.peca(f, c.toro((sx, sy, sz + 0.05), 0.62, 0.05, "ouro2", segs=20, segs_tubo=4, rot=(90, 0, 0)), 0.008)
    c.peca(f, c.cilindro((sx, sy, sz + 0.1), 0.03, 0.46, "areia", eixo="z", segs=16), 0)
    for s in (-1, 1):  # rosto sereno
        c.peca(f, c.tinta([(sx + s * 0.2 + 0.09, sy + 0.1, sz + 0.14), (sx + s * 0.2, sy + 0.06, sz + 0.14), (sx + s * 0.2 - 0.09, sy + 0.1, sz + 0.14)],
                          0.025, normal=(0, 0, 1), afasta=0.0, linha="ouro2"), 0)
    c.peca(f, c.tinta([(sx - 0.17, sy - 0.12, sz + 0.14), (sx - 0.08, sy - 0.2, sz + 0.14), (sx + 0.08, sy - 0.2, sz + 0.14), (sx + 0.17, sy - 0.12, sz + 0.14)],
                      0.03, normal=(0, 0, 1), afasta=0.0, linha="ouro2"), 0)
    g = c.grupo("disco_halo", pivo=(sx, sy, sz - 0.1))
    c.peca(g, c.cilindro((sx, sy, sz - 0.12), 0.04, 1.2, "sol", eixo="z", segs=24), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.06, ciclos=3)
    g = c.grupo("disco_raios", pivo=(sx, sy, sz - 0.04))
    for k in range(16):
        a = 2 * math.pi * k / 16
        r1 = 1.05 if k % 2 == 0 else 0.86
        c.peca(g, c.extrudar([(math.cos(a - 0.11) * 0.66, math.sin(a - 0.11) * 0.66), (math.cos(a) * r1, math.sin(a) * r1),
                              (math.cos(a + 0.11) * 0.66, math.sin(a + 0.11) * 0.66)], 0.04, "ouro", origem=(sx, sy, sz - 0.04)), 0.007)
    c.girar(g, "z", -1)
    g = c.grupo("disco_brilho", pivo=(sx, sy, sz + 0.14))
    brilho4(c, g, (sx - 0.3, sy + 0.3, sz + 0.14), 0.12, "branco_luz")
    c.piscar(g, [(40, 52), (150, 162)])
    g = c.grupo("disco_brilho2", pivo=(sx, sy, sz + 0.14))
    brilho4(c, g, (sx + 0.32, sy - 0.25, sz + 0.14), 0.1, "branco_luz")
    c.piscar(g, [(100, 110), (200, 212)])
    # louro em volta do disco
    folhas_louro(c, f, [(sx + 0.72 * math.cos(math.radians(a)), sy + 0.72 * math.sin(math.radians(a)) - 0.0, sz + 0.1, a + (90 if k % 2 else -90) + 0)
                        for k, a in enumerate(range(200, 345, 12))], 0.09)

    # ------------------------------------------------ braseiros, estátuas, obeliscos
    braseiro(c, f, "braseiro0", -1.0, -1.9, 0.0)
    braseiro(c, f, "braseiro1", 1.0, -1.9, 0.5)
    estatua_unicornio(c, f, -2.55, -0.35, 1)
    estatua_unicornio(c, f, 2.55, -0.35, -1)
    for s in (-1, 1):
        x = s * 4.5
        c.peca(f, c.cilindro((x, 0, -0.9), 0.15, 0.3, "areia2", r_topo=0.25, segs=4), 0.01)
        c.peca(f, c.cilindro((x, 0.15, -0.9), 1.9, 0.2, "areia", r_topo=0.13, segs=4), 0.011)
        c.peca(f, c.cilindro((x, 2.05, -0.9), 0.22, 0.13, "ouro", r_topo=0.001, segs=4), 0.01)
        for k, gy in enumerate((0.5, 0.95, 1.4)):
            c.peca(f, c.extrudar([(0, 0.06), (0.05, 0), (0, -0.06), (-0.05, 0)], 0.01, "ouro2", origem=(x, gy, -0.9 + 0.17 - 0.04 * k * 0)), 0)
    # ------------------------------------------------ baú de tesouro + moedas + gemas
    cx, cz = 1.7, -0.55
    c.peca(f, c.caixa((cx, 0.14, cz), (0.58, 0.28, 0.36), "ouro2", chanfro=0.025), 0.011)
    c.peca(f, c.caixa((cx, 0.14, cz + 0.181), (0.6, 0.05, 0.02), "ouro"), 0.003)
    c.peca(f, c.caixa((cx, 0.15, cz + 0.19), (0.07, 0.1, 0.02), "ouro"), 0.003)
    c.peca(f, c.cilindro((cx - 0.29, 0.28, cz - 0.17), 0.34, 0.2, "ouro2", eixo="z", segs=8, r_topo=0.2), 0.01)
    for k, (dx, dz) in enumerate(((-0.15, 0.0), (0.0, 0.03), (0.15, -0.02), (-0.08, 0.1), (0.1, 0.08), (0.0, -0.1))):
        c.peca(f, c.cilindro((cx + dx, 0.28 + 0.02 * (k % 3), cz + dz), 0.03, 0.065, "ouro", segs=7), 0.004)
    for k, (dx, dz, cor) in enumerate(((-0.05, 0.06, "gema_a"), (0.12, 0.03, "gema_b"), (-0.17, 0.08, "gema_c"))):
        c.peca(f, c.esfera((cx + dx, 0.4, cz + dz), 0.045, cor, segs=4, aneis=3, escala=(1, 1.3, 1)), 0, luz=True)
    for k, q0 in enumerate((188, 196, 205)):
        gc = c.grupo(f"moeda{k}", pivo=(cx - 0.1 + 0.1 * k, 0.42, cz))
        c.peca(gc, c.cilindro((cx - 0.1 + 0.1 * k, 0.42, cz - 0.015), 0.03, 0.065, "ouro", eixo="z", segs=8), 0.005)
        c.peca(gc, c.cilindro((cx - 0.1 + 0.1 * k, 0.42, cz + 0.016), 0.004, 0.04, "sol", eixo="z", segs=8), 0, luz=True)
        c.chaves_multi(gc, {("pos", "y"): [(0, -0.05), (q0, -0.05), (q0 + 10, 0.65), (q0 + 22, -0.05), (LOOP, -0.05)],
                            ("pos", "x"): [(0, 0), (q0, 0), (q0 + 22, (k - 1) * 0.3), (LOOP, (k - 1) * 0.3)],
                            ("rot", "y"): [(0, 0), (q0, 0), (q0 + 22, 540), (LOOP, 540)],
                            ("vis", "xyz"): [(0, 0), (q0, 1), (q0 + 22, 0), (LOOP, 0)]}, interp="LINEAR")
    # pilha de moedas e vasos
    px, pz = -3.45, -0.55
    c.peca(f, c.cilindro((px, 0, pz), 0.45, 0.45, "ouro", r_topo=0.08, segs=9), 0.01)
    for k in range(6):
        a = k * 1.1
        c.peca(f, c.cilindro((px + 0.28 * math.cos(a), 0.0 + 0.05 * (k % 2), pz + 0.28 * math.sin(a) + 0.0), 0.035, 0.07, "ouro2", segs=7, eixo=(0.3, 1, 0.3)), 0.004)
    c.peca(f, c.cilindro((px - 0.72, 0, pz + 0.1), 0.2, 0.1, "ouro2", r_topo=0.15, segs=8), 0.008)
    c.peca(f, c.cilindro((px - 0.72, 0.2, pz + 0.1), 0.16, 0.15, "ouro", r_topo=0.07, segs=8), 0.008)
    # mesa de oferendas (âncora)
    mx, mz, my = -1.65, -0.85, 0.36
    c.peca(f, c.cilindro((mx, 0, mz), my, 0.05, "ouro2", r_topo=0.07, segs=8), 0.008)
    c.peca(f, c.cilindro((mx, 0, mz), 0.04, 0.17, "ouro2", segs=10), 0.007)
    c.peca(f, c.cilindro((mx, my, mz), 0.04, 0.3, "ouro", segs=14), 0.01)
    c.peca(f, c.cilindro((mx - 0.08, my + 0.04, mz), 0.12, 0.035, "ouro2", r_topo=0.07, segs=8), 0.005)
    c.peca(f, c.cilindro((mx - 0.08, my + 0.16, mz), 0.06, 0.07, "ouro", r_topo=0.1, segs=8), 0.005)
    c.peca(f, c.esfera((mx + 0.1, my + 0.09, mz + 0.05), 0.05, "tapete", segs=6, aneis=4), 0.004)
    c.peca(f, c.esfera((mx + 0.17, my + 0.08, mz - 0.02), 0.04, "louro", segs=6, aneis=4), 0.004)
    c.ancora("mesa", (mx, my + 0.04, mz), 0.4)

    # ------------------------------------------------ sinos dourados
    sino(c, "sino0", -1.25, 2.1, -1.6, 1.3, 0)
    sino(c, "sino1", -0.45, 2.1, -1.6, 1.0, 1)
    sino(c, "sino2", 0.45, 2.1, -1.6, 1.0, 0)
    sino(c, "sino3", 1.25, 2.1, -1.6, 1.3, 1)
    # ------------------------------------------------ gemas giratórias sobre pedestais
    for k, (x, z, cor) in enumerate(((3.4, 0.2, "gema_b"), (-3.5, 0.9, "gema_a"))):
        c.peca(f, c.cilindro((x, 0, z), 0.4, 0.12, "areia", r_topo=0.09, segs=6), 0.008)
        c.peca(f, c.cilindro((x, 0.4, z), 0.04, 0.14, "ouro", segs=6), 0.005)
        g = c.grupo(f"gema{k}", pivo=(x, 0.65, z))
        c.peca(g, c.esfera((x, 0.65, z), 0.12, cor, segs=4, aneis=2, escala=(1, 1.4, 1)), 0.007, luz=True)
        c.girar(g, "y", 1)
        c.oscilar(g, "pos", "y", 0.04, ciclos=2)
        gs = c.grupo(f"gema_brilho{k}", pivo=(x + 0.1, 0.85, z + 0.12))
        brilho4(c, gs, (x + 0.1, 0.85, z + 0.12), 0.07, "branco_luz")
        c.oscilar(gs, "esc", "xyz", 0.8, ciclos=3 + k)

    # ------------------------------------------------ raios de luz por período e poeira dourada
    for per, cor in (("dia", "raio_dia"), ("tarde", "raio_tarde"), ("noite", "raio_noite")):
        g = c.grupo(f"raios_{per}", pivo=(0, 2.8, -3.5), periodo=per)
        for k, (x0, w, yb) in enumerate(((-3.6, 0.35, 0.0), (-1.2, 0.5, 0.85), (1.2, 0.4, 0.85), (3.7, 0.3, 0.0))):
            c.peca(g, c.poligonos([[(x0 - w / 2 - 0.0, yb, -3.55), (x0 + w / 2, yb, -3.55), (x0 + w / 2 + 1.3, 3.3, -3.55),
                                    (x0 - w / 2 + 1.3, 3.3, -3.55)]], cor), 0, luz=True)
        c.oscilar(g, "esc", "x", 0.1, ciclos=2)
    for k, (x, y, z) in enumerate(((-0.6, 1.3, -2.6), (0.9, 1.0, -2.8), (-2.9, 1.2, -1.4), (2.9, 1.5, -1.6))):
        g = c.grupo(f"poeira{k}", pivo=(x, y, z))
        c.peca(g, c.esfera((x, y, z), 0.022, "sol", segs=4, aneis=3), 0, luz=True)
        c.peca(g, c.esfera((x + 0.15, y - 0.1, z), 0.016, "branco_luz", segs=4, aneis=3), 0, luz=True)
        ciclo(c, g, 240, 0, lambda f_, k=k: {("pos", "x"): 0.3 * math.sin(2 * math.pi * f_ + k), ("pos", "y"): 0.25 * math.sin(4 * math.pi * f_ + k) + 0.2 * f_ - 0.1,
                                             ("esc", "xyz"): 0.6 + 0.5 * abs(math.sin(6 * math.pi * f_ + k))}, passo=8)
    # folhas de louro caindo
    for k, (x, z, off) in enumerate(((-1.5, -1.0, 0), (1.1, -0.9, 80), (3.0, -1.2, 160))):
        g = c.grupo(f"louro_cai{k}", pivo=(x, 2.4, z))
        folhas_louro(c, g, [(x, 2.4, z, 0)], 0.1)
        ciclo(c, g, 240, off, lambda f_, k=k: {("pos", "y"): -2.35 * f_, ("pos", "x"): 0.3 * math.sin(f_ * 5 * math.pi + k),
                                               ("rot", "z"): 70 * math.sin(f_ * 5 * math.pi + k), ("rot", "y"): 360 * f_,
                                               ("esc", "xyz"): pulso(f_, 0.05)}, passo=6)

    # ------------------------------------------------ medalhão no piso, urnas, estandartes
    import math as _m
    for r_, w_ in ((1.55, 0.04), (1.35, 0.02)):
        c.peca(f, c.tinta([(r_ * _m.cos(_m.radians(a)), 0, 0.2 + r_ * _m.sin(_m.radians(a)) * 0.9) for a in range(0, 361, 15)], w_, normal=(0, 1, 0),
                          afasta=0.004, linha="ouro"), 0)
    for k in range(8):
        a = _m.radians(45 * k + 22.5)
        c.peca(f, c.extrudar([(0, 0.07), (0.04, 0), (0, -0.07), (-0.04, 0)], 0.004, "ouro", plano="xz",
                             origem=(1.45 * _m.cos(a), 0.008, 0.2 + 1.45 * _m.sin(a) * 0.9), rot=(0, -_m.degrees(a), 0)), 0)
    for s_ in (-1, 1):
        ux, uz = s_ * 3.0, 0.95
        c.peca(f, c.cilindro((ux, 0, uz), 0.1, 0.17, "ouro2", r_topo=0.12, segs=8), 0.008)
        c.peca(f, c.cilindro((ux, 0.1, uz), 0.3, 0.12, "ouro", r_topo=0.22, segs=8), 0.01)
        c.peca(f, c.toro((ux, 0.4, uz), 0.22, 0.03, "ouro2", segs=10, segs_tubo=4), 0.005)
        for k in range(5):
            a = _m.radians(-70 + 35 * k)
            c.peca(f, c.extrudar([(0, 0), (0.04, 0.1), (0, 0.22), (-0.04, 0.1)], 0.01, "louro" if k % 2 else "louro_e",
                                 origem=(ux + 0.07 * _m.sin(a), 0.38, uz + 0.05), rot=(0, 0, -_m.degrees(a) * 0.9)), 0.003)
    for k, xb in enumerate((-1.75, 1.75)):
        g = c.grupo(f"estandarte{k}", pivo=(xb, 2.05, -1.55))
        c.peca(g, c.caixa((xb, 1.65, -1.55), (0.36, 0.8, 0.02), "tapete"), 0.005)
        c.peca(g, c.extrudar([(-0.18, 0), (0.18, 0), (0, -0.15)], 0.02, "tapete", origem=(xb, 1.25, -1.55)), 0.005)
        c.peca(g, c.cilindro((xb, 1.68, -1.535), 0.012, 0.09, "ouro", eixo="z", segs=10), 0)
        c.peca(g, c.tinta([(xb - 0.16, 1.98, -1.54), (xb + 0.16, 1.98, -1.54)], 0.025, linha="ouro"), 0)
        c.oscilar_multi(g, [("rot", "z", 3.5, 2, k * 0.3), ("rot", "x", 3, 3, 0.2 + k * 0.4)])

    c.ancora("parede", (0.0, 2.75, -4.5), 0.55)
    c.ancora("teto", (0.0, 2.55, -1.2), 3.4)
    c.ancora("chao_e", (-1.5, 0.0, 0.3), 0.8)
    c.ancora("chao_d", (3.45, 0.0, 1.1), 0.8)
    c.ancora("porta", (0.0, 1.55, -4.2), 0.4)


def main():
    a = args_padrao("lazer_unicornio_dourado")
    c = Cena("lazer_unicornio_dourado", PALETA)
    construir(c)
    exportar_leve(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
