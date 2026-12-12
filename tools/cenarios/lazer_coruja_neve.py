#!/usr/bin/env python3
"""Lazer da Coruja das Neves (neve): FLORESTA NEVADA COM AURORA.

Pinheiros carregados de neve, aurora boreal ondulando (à noite), neve caindo em várias camadas, lago congelado com um
coelho patinando, raposa que atravessa correndo (evento), passarinho que pousa no galho e derruba um monte de neve
(evento), cabana de toras com chaminé fumegando e janela acesa, fogueira de acampamento, boneco de neve com cachecol
ao vento, lampião, pingentes de gelo pingando, brilhos na neve, montanhas ao fundo. Dia: céu azul-gelo; tarde: rosa e
dourado; noite: aurora verde, azul e roxa.

  /tmp/bvenv/bin/python tools/cenarios/lazer_coruja_neve.py -o /tmp/cenarios/lazer_coruja_neve.glb
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, args_padrao, lerp, plano, tons  # noqa: E402
import _coruja_comum as L  # noqa: E402

PALETA = {
    "ceu_d1": plano("8FC6F0"), "ceu_d2": plano("BFE0F6"), "ceu_d3": plano("EAF5FC"),
    "ceu_t1": plano("6F7FC8"), "ceu_t2": plano("E8A6B8"), "ceu_t3": plano("FFCB9C"),
    "ceu_n1": plano("0A1A3C"), "ceu_n2": plano("133660"),
    "sol": plano("FFF3C0"),
    "lua": plano("FFF6DD"),
    "aur1": plano("5CFFB0"), "aur2": plano("6CD8FF"), "aur3": plano("B88CFF"),
    "neve": ("F6FAFF", "C6D9F0", "A3BEE0", "FFFFFF"),
    "gelo": tons("A8DDF2", 0.15, 0.28, 0.35),
    "brilho": plano("FFFFFF"),
    "pinho": tons("2F6B58", 0.20, 0.38, 0.14),
    "pinho2": tons("3F8467", 0.20, 0.38, 0.16),
    "tronco": tons("6B4A3A", 0.20, 0.38, 0.12),
    "tora": tons("9A6A45", 0.20, 0.36, 0.16),
    "telha": tons("B04A3A", 0.20, 0.36, 0.2),
    "luz_am": plano("FFD66B"),
    "fogo": plano("FF9640"),
    "nuvem": plano("FFFFFF"),
    "raposa": tons("E8843A", 0.18, 0.34, 0.2),
    "pelo_b": tons("FFF3E6", 0.12, 0.26, 0.0),
    "verm": tons("D9443A", 0.18, 0.34, 0.22),
    "pedra": tons("8892A6", 0.20, 0.38, 0.22),
    "azul": tons("4C86D6", 0.18, 0.34, 0.22),
}


def construir(c: Cena):
    L.caixas_retas(c)
    rng = random.Random(33)
    zc = -7.5
    # ------------------------------------------------ céu, astros, aurora
    L.ceu_bandas(c, {
        "dia": [("ceu_d1", 3.0, 10), ("ceu_d2", 1.6, 3.0), ("ceu_d3", -2, 1.6)],
        "tarde": [("ceu_t1", 3.0, 10), ("ceu_t2", 1.6, 3.0), ("ceu_t3", -2, 1.6)],
        "noite": [("ceu_n1", 2.6, 10), ("ceu_n2", -2, 2.6)],
    }, z=zc)
    g = c.grupo("sol_dia", pivo=(-2.6, 2.5, zc + 0.05), pai="ceu_dia")
    L.disco(c, g, -2.6, 2.5, zc + 0.05, 0.55, "sol", segs=22)
    c.oscilar(g, "pos", "y", 0.06, ciclos=1)
    g = c.grupo("sol_tarde", pivo=(2.6, 1.5, zc + 0.05), pai="ceu_tarde")
    L.disco(c, g, 2.6, 1.5, zc + 0.05, 0.95, "sol", segs=24)
    c.oscilar(g, "pos", "y", 0.05, ciclos=1)
    g = c.grupo("lua_noite", pivo=(3.1, 3.5, zc + 0.05), pai="ceu_noite")
    L.disco(c, g, 3.1, 3.5, zc + 0.05, 0.75, "lua", segs=24)
    L.disco(c, g, 3.35, 3.7, zc + 0.06, 0.12, "ceu_n1", segs=10)
    L.disco(c, g, 2.8, 3.25, zc + 0.06, 0.09, "ceu_n1", segs=10)
    rs = random.Random(8)
    estr = [(rs.uniform(-9, 9), rs.uniform(2.0, 4.5), rs.uniform(0.05, 0.11)) for _ in range(30)]
    L.estrelas_ceu(c, "ceu_noite", estr, zc + 0.08, prefixo="estr_n", n_grupos=4, indiv=7)
    L.nuvem_vaga(c, "nuvem_d0", "ceu_dia", 3.2, zc + 0.1, 1.6, "nuvem", -11, 11, 0.1)
    L.nuvem_vaga(c, "nuvem_d1", "ceu_dia", 2.2, zc + 0.1, 1.1, "nuvem", -11, 11, 0.6)
    L.nuvem_vaga(c, "nuvem_t0", "ceu_tarde", 2.8, zc + 0.1, 1.5, "nuvem", -11, 11, 0.35)
    # aurora: 3 cortinas de raios que ondulam
    for k, (lin, z, yb, ph, alt) in enumerate((("aur1", zc + 0.15, 1.7, 0.0, 1.5), ("aur2", zc + 0.2, 2.3, 0.33, 1.25), ("aur3", zc + 0.25, 2.9, 0.66, 0.9))):
        g = c.grupo(f"aurora{k}", pivo=(0, yb, z), pai="ceu_noite")
        quads, raios = [], []
        N = 40
        xs = [-10 + 20.0 * i / N for i in range(N + 1)]
        bot = [yb + 0.3 * math.sin(x * 0.55 + k * 1.3) + 0.12 * math.sin(x * 1.7) for x in xs]
        top = [b + alt * (0.7 + 0.3 * math.sin(x * 0.35 + k) + 0.15 * math.sin(x * 1.3 + 2 * k)) for x, b in zip(xs, bot)]
        for i in range(N):
            quads.append([(xs[i], bot[i], z), (xs[i + 1], bot[i + 1], z), (xs[i + 1], top[i + 1], z), (xs[i], top[i], z)])
            if i % 2 == 0:
                xm = (xs[i] + xs[i + 1]) / 2
                raios.append([(xm - 0.03, bot[i] + 0.05, z + 0.01), (xm + 0.03, bot[i] + 0.05, z + 0.01),
                              (xm + 0.02, top[i] * 0.85 + bot[i] * 0.15, z + 0.01), (xm - 0.02, top[i] * 0.85 + bot[i] * 0.15, z + 0.01)])
        c.peca(g, c.poligonos(quads, lin), 0, luz=True)
        c.peca(g, c.poligonos(raios, "brilho"), 0, luz=True)
        c.oscilar_multi(g, [("pos", "x", 0.55, 1, ph), ("esc", "y", 0.12, 2, ph + 0.2)])
    # ------------------------------------------------ montanhas ao fundo
    c.grupo("fundo")
    for k, (x, h, r) in enumerate(((-9.0, 2.9, 2.3), (-5.4, 3.5, 2.6), (-1.6, 2.5, 2.1), (2.6, 3.6, 2.7), (6.4, 2.9, 2.3), (10.0, 2.7, 2.2))):
        c.peca("fundo", c.cilindro((x, -0.2, -7.0), h, r, "pedra", r_topo=0.0, segs=6), 0)
        c.peca("fundo", c.cilindro((x, -0.2 + h * 0.47, -7.0), h * 0.56, r * 0.58, "neve", r_topo=0.0, segs=6), 0)
    # ------------------------------------------------ chão nevado, deque, lago congelado
    c.grupo("terreno")
    c.peca("terreno", c.caixa((0, -0.1, -3.0), (30, 0.2, 10.0), "neve"), 0, plano=True)
    c.peca("terreno", c.caixa((0, -0.1, 1.8), (30, 0.2, 1.0), "neve"), 0, plano=True)
    for k, (x, z, r) in enumerate(((-3.8, -2.6, 0.9), (-1.0, -3.3, 1.0), (3.7, -2.4, 0.9), (0.4, -3.4, 1.2), (-5.2, -1.2, 0.9), (5.4, -1.0, 0.8))):
        c.peca("terreno", c.esfera((x, 0.0, z), r, "neve", segs=9, aneis=5, escala=(1.6, 0.4, 0.9)), 0)
    deque = c.cilindro((0, 0.0, 0.05), 0.05, 1.12, "tora", segs=24)
    c.peca("terreno", deque, 0.009)
    for k in range(-4, 5):
        x = k * 0.25
        zz = math.sqrt(max(0.0, 1.12 ** 2 - x * x))
        c.peca("terreno", c.tinta([(x, 0.052, 0.05 - zz), (x, 0.052, 0.05 + zz)], 0.012, normal=(0, 1, 0), linha="tronco"), 0)
    # lago congelado
    lx, lz = 1.95, -1.65
    lago = c.cilindro((lx, 0.0, lz), 0.02, 1.0, "gelo", segs=26)
    c.mover(lago, escala=(1.75, 1.0, 0.7), pivo=(lx, 0, lz))
    c.peca("terreno", lago, 0.0)
    borda = c.toro((lx, 0.02, lz), 1.0, 0.05, "neve", segs=26, segs_tubo=4)
    c.mover(borda, escala=(1.78, 1.0, 0.72), pivo=(lx, 0, lz))
    c.peca("terreno", borda, 0.0)
    for k, (dx, dz, ln) in enumerate(((-0.8, -0.1, 0.5), (0.3, 0.2, 0.7), (0.9, -0.2, 0.4), (-0.2, -0.3, 0.45))):
        c.peca("terreno", c.tinta([(lx + dx, 0.025, lz + dz), (lx + dx + ln, 0.025, lz + dz + 0.05)], 0.018, normal=(0, 1, 0), linha="brilho"), 0, luz=True)
    c.peca("terreno", c.tinta([(lx - 0.3, 0.025, lz - 0.1), (lx, 0.025, lz + 0.05), (lx + 0.35, 0.025, lz - 0.02), (lx + 0.55, 0.025, lz + 0.2)], 0.01, normal=(0, 1, 0), linha="pedra"), 0)
    for k in range(5):  # pedras na margem
        a = 0.4 + k * 1.2
        c.peca("terreno", c.esfera((lx + 1.8 * math.cos(a), 0.05, lz + 0.72 * math.sin(a)), 0.09, "pedra", segs=6, aneis=4, escala=(1.3, 0.7, 1)), 0.005)
    # coelho patinador (circula o lago)
    g = c.grupo("coelho_patins", pivo=(lx, 0.0, lz))
    px, pz = lx, lz
    c.peca(g, c.esfera((px, 0.17, pz), 0.12, "pelo_b", segs=8, aneis=6, escala=(1, 1.1, 1)), 0.007)
    c.peca(g, c.esfera((px, 0.33, pz + 0.03), 0.085, "pelo_b", segs=8, aneis=5), 0.006)
    for s_ in (-1, 1):
        c.peca(g, c.cilindro((px + s_ * 0.035, 0.37, pz + 0.03), 0.17, 0.022, "pelo_b", r_topo=0.012, segs=5), 0.004)
        c.peca(g, c.caixa((px + s_ * 0.05, 0.02, pz + 0.02), (0.035, 0.02, 0.2), "azul"), 0.003)
        c.peca(g, c.cilindro((px + s_ * 0.036, 0.34, pz + 0.105), 0.008, 0.014, "preto", eixo="z", segs=5), 0)
    c.peca(g, c.cilindro((px, 0.25, pz), 0.04, 0.1, "verm", segs=8, r_topo=0.095), 0.004)
    xs, zs, ry = [], [], []
    for q in range(0, LOOP + 1, 5):
        a = 2 * math.pi * q / LOOP
        xs.append((q, 1.2 * math.cos(a)))
        zs.append((q, 0.42 * math.sin(a)))
    # sentido anti-horário visto de cima; o coelho olha na direção do movimento
    ry = [(q, -(360.0 * q / LOOP)) for q in range(0, LOOP + 1, 5)]
    c.chaves_multi(g, {("pos", "x"): xs, ("pos", "z"): zs, ("rot", "y"): ry}, interp="LINEAR")

    # ------------------------------------------------ cabana de toras com chaminé
    cx_, cz_ = -3.3, -2.2
    c.peca("terreno", c.caixa((cx_, 0.55, cz_), (1.7, 1.1, 1.2), "tora"), 0.012, plano=True)
    for k in range(7):
        c.peca("terreno", c.tinta([(cx_ - 0.85, 0.08 + k * 0.155, cz_ + 0.601), (cx_ + 0.85, 0.08 + k * 0.155, cz_ + 0.601)], 0.014, linha="tronco"), 0)
    c.peca("terreno", c.extrudar([(-1.0, 0), (1.0, 0), (0.0, 0.62)], 1.4, "telha", origem=(cx_, 1.1, cz_)), 0.012)
    c.peca("terreno", c.caixa((cx_ - 0.5, 1.47, cz_), (1.2, 0.08, 1.5), "neve", rot=(0, 0, 31.8)), 0.008)
    c.peca("terreno", c.caixa((cx_ + 0.5, 1.47, cz_), (1.2, 0.08, 1.5), "neve", rot=(0, 0, -31.8)), 0.008)
    c.peca("terreno", c.caixa((cx_ + 0.5, 1.7, cz_ - 0.2), (0.28, 0.6, 0.28), "pedra"), 0.009)
    c.peca("terreno", c.caixa((cx_ + 0.5, 2.03, cz_ - 0.2), (0.34, 0.07, 0.34), "neve"), 0.006)
    L.fumaca(c, "fumaca_cab", "terreno", cx_ + 0.5, 2.1, cz_ - 0.2, lin="nuvem", n=3, altura=0.9, r=0.1, deriva=0.2, cresce=1.5)
    # porta e janela
    c.peca("terreno", c.caixa((cx_ - 0.35, 0.4, cz_ + 0.61), (0.36, 0.8, 0.03), "tronco"), 0.006)
    c.peca("terreno", c.esfera((cx_ - 0.25, 0.4, cz_ + 0.64), 0.025, "luz_am", segs=5, aneis=3), 0.002, luz=True)
    g = c.grupo("janela_cabana", pivo=(cx_ + 0.35, 0.62, cz_ + 0.62))
    c.peca(g, c.caixa((cx_ + 0.35, 0.62, cz_ + 0.615), (0.34, 0.3, 0.02), "luz_am"), 0, luz=True)
    c.peca("terreno", c.caixa((cx_ + 0.35, 0.62, cz_ + 0.63), (0.02, 0.3, 0.01), "tronco"), 0)
    c.peca("terreno", c.caixa((cx_ + 0.35, 0.62, cz_ + 0.63), (0.34, 0.02, 0.01), "tronco"), 0)
    c.piscar(g, [(0, 100), (106, 180), (186, LOOP)])
    c.peca("terreno", c.caixa((cx_ + 0.35, 0.44, cz_ + 0.66), (0.4, 0.04, 0.12), "tora"), 0.005)
    # pingentes de gelo no beiral (dois pingam)
    for k in range(7):
        x = cx_ - 0.78 + k * 0.26
        c.peca("terreno", c.cilindro((x, 1.1 - (0.15 - 0.03 * (k % 3)), cz_ + 0.66), 0.15 - 0.03 * (k % 3), 0.0, "gelo", r_topo=0.028, segs=5), 0.003)
    for k, (x, q0) in enumerate(((cx_ - 0.52, 30), (cx_ + 0.26, 140))):
        g = c.grupo(f"gota{k}", pivo=(x, 0.95, cz_ + 0.66))
        c.peca(g, c.esfera((x, 0.95, cz_ + 0.66), 0.025, "gelo", segs=5, aneis=4, escala=(0.8, 1.3, 0.8)), 0.002)
        c.chaves_multi(g, {("pos", "y"): [(0, 0), (q0, 0), (q0 + 14, -0.75), (LOOP, -0.75)],
                           ("vis", "xyz"): [(0, 0), (q0, 1), (q0 + 14, 0), (LOOP, 0)]}, interp="LINEAR")
    # ------------------------------------------------ pinheiros nevados
    g = c.grupo("pinheiros_f")
    for (x, z, h, r) in ((-4.3, -1.4, 3.0, 0.9), (-3.3, -3.4, 2.6, 0.8), (-0.2, -3.2, 2.2, 0.7), (1.4, -3.6, 2.8, 0.8), (4.4, -2.9, 3.0, 0.9),
                         (5.0, -1.2, 2.5, 0.8), (-5.4, -3.0, 3.0, 0.9)):
        L.pinheiro(c, g, x, z, h, r, "pinho", "tronco", neve="neve", camadas=4)
    for g_, (x, z, h, r, ph) in zip(("pinheiro_a", "pinheiro_b"), ((-1.95, -1.1, 1.8, 0.6, 0.0), (3.6, -0.55, 1.8, 0.6, 0.5))):
        gg = c.grupo(g_, pivo=(x, 0.0, z))
        L.pinheiro(c, gg, x, z, h, r, "pinho2", "tronco", neve="neve", camadas=4)
        c.oscilar(gg, "rot", "z", 1.2, ciclos=2, fase=ph)
    # galho com passarinho que derruba neve (evento)
    bx, bz, by = -1.95, -1.1, 1.0
    g = c.grupo("passaro", pivo=(bx + 0.5, by + 0.05, bz + 0.45))
    px0, py0, pz0 = bx + 0.5, by + 0.14, bz + 0.45
    c.peca(g, c.esfera((px0, py0, pz0), 0.07, "azul", segs=8, aneis=5, escala=(1.2, 1, 1)), 0.005)
    c.peca(g, c.esfera((px0 + 0.07, py0 + 0.06, pz0), 0.045, "azul", segs=7, aneis=5), 0.004)
    c.peca(g, c.extrudar([(0, 0), (0.035, 0.01), (0, 0.025)], 0.01, "luz_am", origem=(px0 + 0.11, py0 + 0.06, pz0)), 0.003)
    c.peca(g, c.extrudar([(0, 0), (-0.12, 0.02), (-0.14, -0.02)], 0.01, "pelo_b", origem=(px0 - 0.07, py0, pz0)), 0.003)
    c.chaves_multi(g, {("pos", "x"): [(0, 9.0), (100, 9.0), (130, 0.0), (190, 0.0), (214, -3.5), (LOOP, -3.5)],
                       ("pos", "y"): [(0, 0.8), (108, 0.8), (118, 1.0), (130, 0.0), (190, 0.0), (200, 0.35), (214, 0.9), (LOOP, 0.9)],
                       ("rot", "z"): [(0, 0), (150, 0), (156, 6), (162, -6), (168, 0), (LOOP, 0)]}, interp="LINEAR")
    # monte de neve que cai do galho
    g = c.grupo("neve_cai", pivo=(bx + 0.45, by + 0.2, bz + 0.4))
    obs = [c.esfera((bx + 0.45 + dx, by + 0.2, bz + 0.4 + dz), r, "neve", segs=6, aneis=4) for dx, dz, r in ((0, 0, 0.1), (0.1, 0.03, 0.07), (-0.08, -0.02, 0.07))]
    c.peca(g, c.juntar_obs(obs), 0.004)
    c.chaves_multi(g, {("pos", "y"): [(0, 0), (150, 0), (152, 0.0), (172, -1.15), (LOOP, -1.15)],
                       ("esc", "xyz"): [(0, 0.01), (150, 0.01), (152, 1.0), (170, 1.0), (176, 2.2), (186, 0.01), (LOOP, 0.01)]}, interp="LINEAR")
    # ------------------------------------------------ fogueira de acampamento, lampião, boneco de neve
    fx, fz = 1.35, 0.45
    for k in range(7):
        a = 2 * math.pi * k / 7
        c.peca("terreno", c.esfera((fx + 0.3 * math.cos(a), 0.06, fz + 0.3 * math.sin(a)), 0.07, "pedra", segs=6, aneis=4, escala=(1, 0.8, 1)), 0.005)
    for k in range(3):
        a = k * 1.05
        c.peca("terreno", c.cilindro((fx + 0.18 * math.cos(a), 0.06, fz + 0.18 * math.sin(a)), 0.34, 0.035, "tronco", segs=5, eixo=(-0.5 * math.cos(a), 0.8, -0.5 * math.sin(a))), 0.004)
    L.chama(c, "fogueira0", "terreno", fx, 0.08, fz, 0.38, "fogo", "luz_am", ciclos=5)
    L.chama(c, "fogueira1", "terreno", fx + 0.1, 0.08, fz - 0.08, 0.26, "fogo", "luz_am", ciclos=6, fase=0.4)
    L.fumaca(c, "fumaca_fogo", "terreno", fx, 0.5, fz, lin="nuvem", n=2, altura=0.8, r=0.06, deriva=0.12)
    for k, (dx, dz) in enumerate(((0.75, 0.2), (-0.1, 0.75))):  # tocos de assento
        c.peca("terreno", c.cilindro((fx + dx, 0, fz + dz), 0.22, 0.14, "tora", segs=8), 0.007)
        c.peca("terreno", c.cilindro((fx + dx, 0.22, fz + dz), 0.03, 0.15, "neve", segs=8), 0.004)
    # lampião no poste
    lpx, lpz = -1.05, 0.5
    c.peca("terreno", c.cilindro((lpx, 0, lpz), 1.25, 0.04, "tronco", segs=5), 0.007)
    c.peca("terreno", c.caixa((lpx + 0.13, 1.18, lpz), (0.3, 0.04, 0.04), "tronco"), 0.004)
    g = c.grupo("lampiao_poste", pivo=(lpx + 0.27, 1.17, lpz))
    c.peca(g, c.cilindro((lpx + 0.27, 0.98, lpz), 0.12, 0.007, "preto", segs=4), 0)
    c.peca(g, c.cilindro((lpx + 0.27, 0.86, lpz), 0.18, 0.08, "luz_am", segs=8, r_topo=0.095), 0.005, luz=True)
    c.peca(g, c.cilindro((lpx + 0.27, 1.04, lpz), 0.05, 0.11, "neve", segs=8), 0.004)
    c.oscilar(g, "rot", "z", 3, ciclos=2)
    # boneco de neve com cachecol ao vento
    sx_, sz_ = 2.75, 0.55
    c.peca("terreno", c.esfera((sx_, 0.23, sz_), 0.26, "neve", segs=10, aneis=7), 0.009)
    c.peca("terreno", c.esfera((sx_, 0.62, sz_), 0.2, "neve", segs=10, aneis=7), 0.009)
    c.peca("terreno", c.esfera((sx_, 0.93, sz_), 0.15, "neve", segs=10, aneis=7), 0.009)
    for s_ in (-1, 1):
        c.peca("terreno", c.esfera((sx_ + s_ * 0.05, 0.97, sz_ + 0.13), 0.02, "preto", segs=5, aneis=3), 0)
    c.peca("terreno", c.cilindro((sx_, 0.92, sz_ + 0.13), 0.16, 0.025, "raposa", r_topo=0.0, segs=6, eixo=(0, 0, 1)), 0.004)
    for k in range(3):
        c.peca("terreno", c.esfera((sx_, 0.7 - k * 0.12, sz_ + 0.19), 0.02, "preto", segs=5, aneis=3), 0)
    c.peca("terreno", c.cilindro((sx_, 1.04, sz_), 0.02, 0.19, "preto", segs=10), 0.005)
    c.peca("terreno", c.cilindro((sx_, 1.06, sz_), 0.17, 0.12, "preto", segs=10), 0.006)
    c.peca("terreno", c.cilindro((sx_, 1.08, sz_), 0.04, 0.123, "verm", segs=10), 0)
    c.peca("terreno", c.toro((sx_, 0.8, sz_), 0.14, 0.04, "verm", segs=10, segs_tubo=4), 0.004)
    g = c.grupo("cachecol", pivo=(sx_ + 0.12, 0.8, sz_ + 0.05))
    c.peca(g, c.extrudar([(0, 0), (0.22, -0.05), (0.26, -0.2), (0.1, -0.22), (0.06, -0.1)], 0.07, "verm", origem=(sx_ + 0.12, 0.8, sz_ + 0.05)), 0.005)
    c.oscilar_multi(g, [("rot", "z", 8, 3, 0.0), ("rot", "y", 12, 2, 0.2)])
    for s_ in (-1, 1):
        c.peca("terreno", c.cilindro((sx_ + s_ * 0.17, 0.68, sz_), 0.3, 0.015, "tronco", segs=4, eixo=(s_ * 0.8, 0.5, 0)), 0.003)

    # ------------------------------------------------ raposa que atravessa correndo (evento)
    fy, fzr = 0.0, -0.95
    g = c.grupo("raposa", pivo=(5.5, 0.0, fzr))
    x0 = 5.5
    c.peca(g, c.esfera((x0, 0.2, fzr), 0.17, "raposa", segs=9, aneis=6, escala=(1.6, 0.9, 0.9)), 0.008)
    c.peca(g, c.esfera((x0 - 0.26, 0.27, fzr), 0.11, "raposa", segs=8, aneis=6), 0.007)
    c.peca(g, c.cilindro((x0 - 0.35, 0.26, fzr), 0.16, 0.05, "pelo_b", segs=6, r_topo=0.012, eixo=(-1, -0.1, 0)), 0.004)
    for s_ in (-1, 1):
        c.peca(g, c.extrudar([(0, 0), (0.04 * s_, 0.09), (0.08 * s_, 0.0)], 0.03, "raposa", origem=(x0 - 0.24 + 0.0, 0.36, fzr + s_ * 0.0)), 0.004)
    tail = c.tubo([(x0 + 0.22, 0.24, fzr), (x0 + 0.45, 0.3, fzr), (x0 + 0.62, 0.34, fzr)], [0.05, 0.07, 0.04], segs=7, linhas=["raposa", "pelo_b"])
    c.peca(g, tail, 0.006)
    for dx in (-0.14, 0.18):
        for dz in (-0.07, 0.07):
            c.peca(g, c.cilindro((x0 + dx, 0.0, fzr + dz), 0.12, 0.025, "tronco", segs=5), 0.003)
    c.peca(g, c.esfera((x0 - 0.3, 0.28, fzr + 0.045), 0.012, "preto", segs=4, aneis=3), 0)
    tx_, ty_ = [], []
    for q in range(0, LOOP + 1, 3):
        if q < 56:
            x = 0.0
        elif q < 146:
            x = -11.5 * (q - 56) / 90.0
        else:
            x = -11.5
        tx_.append((q, x))
        ty_.append((q, 0.07 * abs(math.sin(2 * math.pi * 8 * q / LOOP)) if 56 <= q <= 146 else 0.0))
    c.chaves_multi(g, {("pos", "x"): tx_, ("pos", "y"): ty_}, interp="LINEAR")

    # ------------------------------------------------ neve caindo, brilhos e arbustos
    for k, (x0_, larg, z, D, n, tam, sw, cs, seed) in enumerate(((-3.5, 4.2, -2.0, 1.5, 4, 0.025, 0.18, 2, 1), (0.7, 4.5, -0.9, 1.7, 4, 0.03, 0.22, 3, 2),
                                                                 (4.0, 4.2, -1.5, 1.4, 4, 0.025, 0.15, 2, 3), (-1.0, 5.5, 0.4, 2.0, 3, 0.04, 0.3, 1, 4),
                                                                 (2.2, 4.0, 1.3, 2.2, 2, 0.05, 0.35, 2, 5))):
        L.queda(c, f"neve_cai{k}", "terreno", x0_, larg, z, 4.2, 4.8, D, n, "flocos", "brilho", seed=seed, tam=tam * 0.7, sway=sw, ciclos_sway=cs)
    brilhos = [(-2.0, 0.7), (-0.5, 0.25), (1.0, -0.55), (3.5, -0.2), (-3.6, 0.5), (1.7, -1.0), (0.6, 0.9)]
    for j in range(2):
        g = c.grupo(f"cintila{j}", pivo=(0, 0.0, 0))
        for k, (x, z) in enumerate(brilhos[j::2]):
            L.estrela4(c, g, x, 0.07, z, 0.1, "brilho")
        a = 20 + j * 70
        c.piscar(g, [(0, a), (a + 18, a + 100), (a + 118, LOOP)])
    for (x, z, r) in ((-1.9, 0.55, 0.28), (0.95, 1.0, 0.22), (-3.7, 0.2, 0.3), (3.85, 0.9, 0.26)):
        obs = [c.esfera((x + dx, r * 0.55, z + dz), r * k_, "pinho2", segs=7, aneis=5, escala=(1, 0.85, 1)) for dx, dz, k_ in ((0, 0, 1.0), (r * 0.8, 0.0, 0.7), (-r * 0.7, 0.05, 0.75))]
        c.peca("terreno", c.juntar_obs(obs), 0.008)
        c.peca("terreno", c.esfera((x, r * 1.1, z), r * 0.85, "neve", segs=7, aneis=4, escala=(1.1, 0.5, 1)), 0.005)

    # ------------------------------------------------ âncoras
    c.ancora("parede", (-0.4, 2.45, -3.0), 0.55)
    c.ancora("teto", (0.0, 2.7, -1.75), 3.6)
    c.ancora("chao_e", (-1.7, 0.0, 0.8), 0.85)
    c.ancora("chao_d", (2.0, 0.0, 1.05), 0.85)
    c.ancora("mesa", (fx + 0.75, 0.22, fz + 0.2), 0.45)
    c.ancora("porta", (cx_ - 0.35, 0.95, cz_ + 0.64), 0.45)


def main():
    a = args_padrao("lazer_coruja_neve")
    c = Cena("lazer_coruja_neve", PALETA)
    construir(c)
    L.exportar(c, a.saida, max_kb=700, max_tris=45000)


if __name__ == "__main__":
    main()
