"""Espécie Slime (motor SDF): gota de gelatina brilhante com base larga achatada.

Estilo vinil/JRPG: corpo único (domo + saia achatada + pontinha), roughness baixa, reflexo especular
como peça de geometria colada à superfície, olhos grandes com brilho e bochechas.
"""
import math

import numpy as np

from sdf3d import (M_BRILHO, M_OURO, M_PLASTICO, M_PRATA, M_TECIDO, M_VIDRO, M_VINIL, capsule, curve_tube, tube, ellipsoid,
                   half_space, hexc, intersect, material, rounded_box, rounded_cone, rounded_cylinder, sphere, torus,
                   union, vgrad)

ESPECIE = {"id": "slime", "nome": "Slime"}
USA_SDF = True

TINTA = "#1d1a26"
ROSA = "#FF9DB0"

DC = np.array([0.0, 0.31, 0.02])
DR = np.array([0.43, 0.30, 0.40])

GEL = material(roughness=0.10)
GEL_METAL = material(metallic=0.65, roughness=0.14)
GEL_OURO = material(metallic=0.75, roughness=0.18)


def dpt(az, el, off=0.0):
    """Ponto na superfície do domo. az: graus a partir de +Z para +X; el: graus para cima."""
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    return tuple(DC + (DR + off) * d)


def S(*a, **k):
    return sphere(*a, **k)


def corpo_slime(cor, cor_base=None, ponta=True, ponta_cor=None, bochechas=True, extra=()):
    """cor: hex da parte de cima; cor_base: hex da saia (mais escuro)."""
    cb = cor_base or cor
    grad = vgrad(0.02, cb, 0.55, cor)
    dome = ellipsoid(DC, DR, grad, soft=0.1)
    saia = ellipsoid((0, 0.115, 0.0), (0.51, 0.125, 0.47), grad, soft=0.08)
    s = union(dome, saia, k=0.11)
    if ponta:
        t = curve_tube((0, 0.46, 0.0), (0.0, 0.66, 0.0), (0.075, 0.80, -0.035), 0.17, 0.02, grad, soft=0.05)
        s = union(s, t, k=0.14)
    for e in extra:
        s = union(s, e, k=0.05)
    if bochechas:
        for sx in (1, -1):
            s = s.tint(S(dpt(sx * 43, -6, 0.0), 0.06, ROSA), ROSA, soft=0.035, amount=0.9)
    return s


def brilho(corpo, off=0.006, cor="#FFFFFF"):
    """Reflexo especular grande + 2 pontos, moldados na superfície."""
    grande = ellipsoid(dpt(-38, 52, 0.0), (0.075, 0.11, 0.06), cor, rot=(0, -38, 0))
    grande = ellipsoid(dpt(-36, 50, 0.01), (0.07, 0.10, 0.05), cor, soft=0.02, rot=(-40, -36, -18))
    p1 = ellipsoid(dpt(-52, 34, 0.01), (0.03, 0.04, 0.03), cor, soft=0.02)
    p2 = S(dpt(-26, 66, 0.01), 0.018, cor)
    g = union(grande, p1, p2, k=0.0)
    return intersect(g, corpo.offset(off)).recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def olhos_s(m, r=0.082, **kw):
    x, y, z = dpt(21, 9, -0.034)
    m.olhos(x, y, z, r, **kw)
    return x, y, z


def linha(fn, a0, a1, n=9, off=-0.002):
    """Pontos sobre a superfície do domo: fn(az)->elevação."""
    return [dpt(a, fn(a), off) for a in np.linspace(a0, a1, n)]


def sorriso(m, largura=13, el=-5, cor=TINTA, r=0.0085):
    pts = linha(lambda a: el - 3.5 * (1 - (a / largura) ** 2), -largura, largura)
    m.peca("boca", tube(pts, r, cor, soft=0.01), mat=M_VINIL, res=72, tris=400)


def _montar(m, cor, base, tris=9000, mat=GEL, **kw):
    sh = corpo_slime(cor, base, **kw)
    m.corpo(sh, tris=tris, mat=mat)
    return sh


# ---------------------------------------------------------------------------
def _skin_classico(m):
    sh = _montar(m, "#79D68A", "#4FB36F")
    olhos_s(m)
    sorriso(m)
    m.peca("brilho", brilho(sh), mat=M_BRILHO, res=96, tris=500)


def _skin_azul(m):
    sh = _montar(m, "#69B2F2", "#4287D4")
    # tímido: olhar para baixo/lado, bochechas fortes, franja de gelatina e gota de suor
    x, y, z = dpt(21, 8, -0.034)
    m.olho("e", (x, y, z), 0.082, look=(-0.30, -0.42, 1), highlights=((-0.32, 0.36, 0.2), (0.28, -0.3, 0.09)))
    m.olho("d", (-x, y, z), 0.082, look=(-0.18, -0.42, 1), highlights=((0.32, 0.36, 0.2), (-0.28, -0.3, 0.09)))
    # boquinha pequena ondulada
    pts = linha(lambda a: -8 - 1.6 * math.sin(a * 0.55), -8, 8, n=9)
    m.peca("boca", tube(pts, 0.0085, TINTA, soft=0.01), mat=M_VINIL, res=72, tris=400)
    franja = union(
        curve_tube(dpt(-6, 62, -0.01), dpt(20, 70, 0.045), dpt(30, 40, 0.04), 0.05, 0.018, "#2E6FC2", soft=0.03),
        curve_tube(dpt(-6, 64, -0.01), dpt(-24, 62, 0.04), dpt(-34, 40, 0.035), 0.05, 0.02, "#2E6FC2", soft=0.03),
        curve_tube(dpt(0, 66, -0.01), dpt(4, 62, 0.07), dpt(4, 45, 0.065), 0.045, 0.014, "#2E6FC2", soft=0.03), k=0.03)
    m.peca("franja", franja, mat=GEL, res=84, tris=1200)
    cx, cy, cz = dpt(66, 40, 0.025)
    gota = union(S((cx, cy, cz), 0.03, "#CDEBFF", soft=0.01),
                 rounded_cone((cx, cy, cz), (cx - 0.005, cy + 0.065, cz - 0.01), 0.03, 0.004, "#CDEBFF", soft=0.01), k=0.02)
    m.peca("gota", gota, mat=material(alpha=0.7, roughness=0.05), res=64, tris=400)
    m.peca("brilho", brilho(sh), mat=M_BRILHO, res=96, tris=500)


def _skin_rei(m):
    # sem ponta: a coroa assenta no topo do domo
    sh = _montar(m, "#A981EE", "#7C52C9", ponta=False, tris=8200)
    olhos_s(m)
    sorriso(m, largura=12, el=-7)
    ouro = "#F2BE3B"
    topo = DC + np.array([0, DR[1], 0])
    base_y = topo[1] - 0.045
    anel = rounded_cylinder((0, base_y + 0.04, 0.02), 0.145, 0.04, 0.014, ouro, soft=0.01)
    aro_sup = torus((0, base_y + 0.08, 0.02), 0.142, 0.013, ouro, soft=0.01)
    pontas = []
    gemas = []
    for i in range(5):
        a = math.radians(-144 + i * 72 + 0)
        px, pz = 0.128 * math.sin(a), 0.02 + 0.128 * math.cos(a)
        alta = 0.115 if i != 2 else 0.115
        pontas.append(rounded_cone((px, base_y + 0.07, pz), (px * 1.05, base_y + 0.07 + alta, 0.02 + (pz - 0.02) * 1.05),
                                   0.034, 0.012, ouro, soft=0.01))
        gemas.append(S((px * 1.05, base_y + 0.07 + alta + 0.012, 0.02 + (pz - 0.02) * 1.05), 0.022, "#D9323F"))
    coroa = union(anel, aro_sup, *pontas, k=0.012)
    m.peca("coroa", coroa, mat=M_OURO, res=96, tris=1800)
    m.peca("coroa_gemas", union(*gemas, S((0, base_y + 0.04, 0.02 + 0.158), 0.02, "#3B7BD6"), k=0.0), mat=M_PLASTICO, res=64, tris=500)
    # bigode de gelatina branca
    bg = union(ellipsoid(dpt(-9, -1, 0.0), (0.07, 0.024, 0.03), "#F7F4FA", soft=0.015, rot=(0, 0, 18)),
               ellipsoid(dpt(9, -1, 0.0), (0.07, 0.024, 0.03), "#F7F4FA", soft=0.015, rot=(0, 0, -18)), k=0.01)
    m.peca("bigode", bg, mat=M_VINIL, res=70, tris=500)
    # manto vermelho nas costas com gola de arminho
    costas = intersect(sh.offset(0.03), half_space((0, 0, 1), (0, 0, 0.05)), k=0.02)
    costas = intersect(costas, half_space((0, -1, 0), (0, 0.06, 0)), k=0.02)
    costas = intersect(costas, half_space((0, 1, 0), (0, 0.46, 0)), k=0.02)
    costas = costas.recolor(lambda p, c: np.broadcast_to(hexc("#B8283A"), c.shape).copy())
    m.peca("manto", costas, mat=M_TECIDO, res=100, tris=2400)
    gola = intersect(sh.offset(0.05), half_space((0, 0, 1), (0, 0, 0.05)), k=0.02)
    gola = intersect(gola, half_space((0, -1, 0), (0, 0.39, 0)), k=0.02)
    gola = intersect(gola, half_space((0, 1, 0), (0, 0.47, 0)), k=0.02)
    gola = gola.recolor(lambda p, c: np.broadcast_to(hexc("#F4F0EA"), c.shape).copy())
    m.peca("gola", gola, mat=M_TECIDO, res=96, tris=1600)
    m.peca("brilho", brilho(sh), mat=M_BRILHO, res=96, tris=500)


def _skin_metal(m):
    sh = _montar(m, "#F3F6FB", "#B7C1D1", mat=GEL_METAL, bochechas=False, tris=8200)
    x, y, z = dpt(21, 8, -0.034)
    base_olho = "#F4F7FB"
    ly = dict(layers=[(10, "#10151f"), (24, "#59708f")], base=base_olho)
    m.olho("e", (x, y, z), 0.082, look=(0.14, -0.05, 1), highlights=((-0.32, 0.3, 0.17),), **ly)
    m.olho("d", (-x, y, z), 0.082, look=(-0.1, -0.05, 1), highlights=((0.32, 0.3, 0.17),), **ly)
    # pálpebras caídas (convencido) + sobrancelhas
    for sx in (1, -1):
        ex = x * sx
        lid = intersect(S((ex, y, z), 0.0885, "#B6BFCD"), half_space((0, -1, 0), (0, y + 0.018, 0)), k=0.004)
        lid = intersect(lid, half_space((0, 0, 1), (0, 0, z + 0.2)), k=0.0)
        m.peca("palpebra_" + ("e" if sx > 0 else "d"), lid, mat=GEL_METAL, res=64, tris=500)
    sobr = []
    for sx in (1, -1):
        a = dpt(sx * 38, 31, 0.012)
        c = dpt(sx * 10, 25 if sx > 0 else 30, 0.012)
        sobr.append(capsule(a, c, 0.014, "#2B3342", soft=0.01, r2=0.01))
    m.peca("sobrancelhas", union(*sobr, k=0.01), mat=M_VINIL, res=64, tris=400)
    # sorriso torto de lado
    pts = linha(lambda a: -5 - 5 * (1 - ((a - 2) / 15) ** 2) + max(0, a - 8) * 0.5, -13, 19, n=11)
    m.peca("boca", tube(pts, 0.009, "#232a38", soft=0.01), mat=M_VINIL, res=72, tris=400)
    # linhas de velocidade atrás
    ln = []
    for y0, comp in ((0.17, 0.34), (0.29, 0.44), (0.41, 0.3)):
        ln.append(rounded_cone((0, y0, -0.40), (0, y0 - 0.005, -0.40 - comp), 0.03, 0.006, "#AEB9C9", soft=0.01))
    m.peca("rastros", union(*ln, k=0.0), mat=M_PRATA, res=72, tris=700)
    # estrelinha de brilho
    cx, cy, cz = dpt(52, 50, 0.04)
    estr = union(capsule((cx - 0.05, cy, cz), (cx + 0.05, cy, cz), 0.007, "#FFFFFF", r2=0.007),
                 capsule((cx, cy - 0.07, cz), (cx, cy + 0.07, cz), 0.007, "#FFFFFF"), S((cx, cy, cz), 0.014, "#FFFFFF"), k=0.01)
    m.peca("estrela", estr, mat=M_BRILHO, res=64, tris=300)
    m.peca("brilho", brilho(sh), mat=M_BRILHO, res=96, tris=500)


def _skin_moedas(m):
    sh = corpo_slime("#FFD25E", "#E8A93A", ponta=False, extra=())
    # fenda de cofrinho no topo
    topo = DC + np.array([0, DR[1], 0])
    fenda = rounded_box((0, topo[1] + 0.005, 0.015), (0.115, 0.03, 0.021), 0.01, "#fff", rot=(0, 0, 0))
    sh = sh.sub(fenda, k=0.01, inside="#3a2412")
    m.corpo(sh, tris=8200, mat=GEL_OURO)
    olhos_s(m)
    sorriso(m, largura=13, el=-5)
    # moeda entrando na fenda
    ouro = "#F7B731"
    moeda = rounded_cylinder((0.0, topo[1] + 0.1, 0.015), 0.085, 0.012, 0.006, ouro, soft=0.005, rot=(90, 0, 8))
    miolo = torus((0.0, topo[1] + 0.1, 0.015 + 0.0), 0.058, 0.005, "#E09B1A", soft=0.005, rot=(90, 0, 8))
    m.peca("moeda", union(moeda, miolo, k=0.004), mat=M_OURO, res=84, tris=900)
    # moedas espetadas na gelatina
    cs = []
    for az, el, rz in ((75, 4, 0), (-78, 10, 0), (140, 5, 0), (-140, 12, 0), (35, -42, 0)):
        px, py, pz = dpt(az, el, 0.0)
        nx, ny, nz = np.array([px, py, pz]) - DC
        # cilindro com eixo Y -> girar para alinhar com a normal
        yaw = math.degrees(math.atan2(nx / DR[0], nz / DR[2]))
        pit = math.degrees(math.atan2(ny / DR[1], 1.0))
        cs.append(rounded_cylinder((px * 1.02, py, pz * 1.02), 0.085, 0.014, 0.006, ouro, soft=0.005, rot=(90 - pit * 0.3, yaw, 0)))
    m.peca("moedas", union(*cs, k=0.0), mat=M_OURO, res=96, tris=2400)
    m.peca("brilho", brilho(sh), mat=M_BRILHO, res=96, tris=500)


SKINS = [
    {"id": "classico", "nome": "Slime Verde",
     "descricao": "Fofo e molenga: gruda em cada centavo que você economiza.",
     "personalidade": "fofo", "build": _skin_classico},
    {"id": "azul", "nome": "Slime Azul",
     "descricao": "Tímido, mas fica vermelho (azul?) toda vez que a fatura chega.",
     "personalidade": "timido", "build": _skin_azul},
    {"id": "rei", "nome": "Rei Slime",
     "descricao": "Reina sobre o orçamento e decreta: sem gasto supérfluo neste reino!",
     "personalidade": "nobre", "build": _skin_rei},
    {"id": "metal", "nome": "Slime de Metal",
     "descricao": "Raro e veloz: some com a sua grana antes de você piscar... ou será que ele investe?",
     "personalidade": "convencido", "build": _skin_metal},
    {"id": "moedas", "nome": "Slime Cofrinho",
     "descricao": "Poupador nato: engole moedinhas e só devolve com juros.",
     "personalidade": "poupador", "build": _skin_moedas},
]
