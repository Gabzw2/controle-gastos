"""Peças compartilhadas pelas áreas de lazer da espécie PINGUIM (lazer_pinguim_<skin>.py)."""
import math
import random

from kit import LOOP, plano, tons

PAL_PG = {
    "pg_corpo": tons("2A3358", 0.20, 0.38, 0.22),
    "pg_barriga": tons("F7F4EC", 0.10, 0.24, 0.0),
    "pg_bico": tons("F59A2B", 0.18, 0.34, 0.25),
}


def estrela4(c, g, x, y, z, s, linha, luz=True, contorno=0.0, r=0.28):
    """Brilhinho de 4 pontas virado para +z."""
    pts = []
    for k in range(8):
        a = math.pi / 4 * k + math.pi / 2
        rr = s if k % 2 == 0 else s * r
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a), z))
    ob = c.poligonos([pts], linha)
    return c.peca(g, ob, contorno, luz=luz)


def neve(c, nome, x0, x1, z0, z1, H, n, tam, seed, linha="nuvem", periodo_q=LOOP, deriva=0.12, periodo=None,
         y_base=0.0):
    """Neve caindo que fecha o loop: dois blocos de flocos (altura H) descendo H em `periodo_q` quadros
    (repetido LOOP/periodo_q vezes). Visível em [y_base, y_base+H]; o que passa de y_base some atrás do chão/parede."""
    rng = random.Random(seed)
    g = c.grupo(nome, pivo=(0, y_base, 0), periodo=periodo)
    pts = [(rng.uniform(x0, x1), rng.uniform(0, H), rng.uniform(z0, z1), tam * rng.uniform(0.7, 1.3)) for _ in range(n)]
    polis = []
    for dy in (0.0, H):
        for (x, y, z, s) in pts:
            yy = y_base + y + dy
            polis.append([(x, yy - s, z), (x + s * 0.8, yy, z), (x, yy + s, z), (x - s * 0.8, yy, z)])
    c.peca(g, c.poligonos(polis, linha), 0, luz=True)
    reps = LOOP // periodo_q
    xs = []
    ys = []
    for r in range(reps):
        for k in range(periodo_q):
            ys.append((r * periodo_q + k, -H * k / periodo_q))
    ys.append((LOOP, 0.0))
    for r in range(reps):
        for k in range(0, periodo_q + 1, max(1, periodo_q // 4)):
            xs.append((r * periodo_q + k, deriva * math.sin(2 * math.pi * k / periodo_q)))
    xs = sorted(set(xs))
    c.chaves_multi(g, {("pos", "y"): ys, ("pos", "x"): xs}, interp="LINEAR")
    return g


def pinheiro(c, x, z, h, verde, neve_l, y=0.0, camadas=3, r0=None, segs=7):
    """Pinheiro com neve nas pontas. Devolve UM objeto (juntar) com tronco + cones."""
    r0 = r0 or h * 0.30
    obs = [c.cilindro((x, y, z), h * 0.16, h * 0.045, "tronco_pg", segs=5)]
    for k in range(camadas):
        t = k / camadas
        yb = y + h * (0.12 + 0.62 * t * 0.9)
        r = r0 * (1 - t * 0.78)
        obs.append(c.cilindro((x, yb, z), h * 0.34, r, verde, segs=segs, r_topo=0.0005))
        obs.append(c.cilindro((x, yb + h * 0.20, z), h * 0.14, r * 0.46, neve_l, segs=segs, r_topo=0.0005))
    return c.juntar_obs(obs)


def cristal(c, x, y, z, h, r, linha, rot=(0, 0, 0), segs=6, linha_ponta=None):
    """Cristal hexagonal com ponta (base em y)."""
    corpo = c.cilindro((x, y, z), h * 0.68, r, linha, segs=segs, r_topo=r * 0.92)
    ponta = c.cilindro((x, y + h * 0.68, z), h * 0.32, r * 0.92, linha_ponta or linha, segs=segs, r_topo=0.001)
    ob = c.juntar_obs([corpo, ponta])
    if rot != (0, 0, 0):
        c.mover(ob, rot=rot, pivo=(x, y, z))
    return ob


def pico(c, x, y, z, h, r, linha, segs=6):
    """Estalactite: cone com a ponta para baixo, topo em y."""
    return c.cilindro((x, y - h, z), h, 0.001, linha, segs=segs, r_topo=r)


def pinguim_mini(c, x, z, y=0.0, s=1.0, corpo="pg_corpo", barriga="pg_barriga", bico="pg_bico", olhos=True):
    """Pinguim pequeno (altura ~0.34*s) em pé, olhando para +z. Devolve lista de objetos (corpo, barriga, bico,
    pés, asas)."""
    obs = []
    obs.append(c.esfera((x, y + 0.17 * s, z), 0.115 * s, corpo, segs=10, aneis=6, escala=(1.0, 1.35, 0.95)))
    obs.append(c.esfera((x, y + 0.155 * s, z + 0.062 * s), 0.085 * s, barriga, segs=8, aneis=5, escala=(1.0, 1.4, 0.8)))
    obs.append(c.cilindro((x, y + 0.255 * s, z + 0.095 * s), 0.05 * s, 0.022 * s, bico, segs=5, r_topo=0.004,
                          eixo=(0, -0.2, 1)))
    for dx in (-0.045, 0.045):
        obs.append(c.esfera((x + dx * s, y + 0.012 * s, z + 0.045 * s), 0.035 * s, bico, segs=6, aneis=3,
                            escala=(1.0, 0.45, 1.4)))
    if olhos:
        for dx in (-0.04, 0.04):
            obs.append(c.esfera((x + dx * s, y + 0.285 * s, z + 0.085 * s), 0.016 * s, "preto", segs=5, aneis=3))
    return obs


def asa(c, x, y, z, s, lado, corpo="pg_corpo", comp=0.10):
    """Asa de pinguim mini (elipsoide fina) com topo em (x,y,z); girar pelo pivô (x,y,z)."""
    return c.esfera((x + lado * 0.02 * s, y - comp * 0.5 * s, z), 0.03 * s, corpo, segs=6, aneis=5,
                    escala=(0.5, 1.7 * comp / 0.06 * 0.6, 1.0))


def serie_sawtooth(periodo_q, valor):
    """Chaves LINEAR de dente de serra por quadro: valor(0..1)->float, repetida LOOP/periodo_q vezes."""
    out = []
    for r in range(LOOP // periodo_q):
        for k in range(periodo_q):
            out.append((r * periodo_q + k, valor(k / periodo_q)))
    out.append((LOOP, valor(0.0)))
    return out
