"""Espécie Cachorro (motor SDF): caramelo, policial, chef, astronauta e dálmata.

Estilo vinil chibi: cabeça grande fundida ao corpo, focinho claro, orelhas caídas, patinhas curtas com
união suave. Roupas = offset da SDF do corpo (peças separadas); detalhes nítidos em geometria própria.
"""
import math

import numpy as np

from sdf3d import (M_COURO, M_OURO, M_PLASTICO, M_PRATA, M_TECIDO, M_VIDRO, M_VINIL, material, capsule, curve_tube,
                   ellipsoid, half_space, hexc, intersect, rounded_box, rounded_cone, rounded_cylinder, sphere, torus,
                   union)

ESPECIE = {"id": "cachorro", "nome": "Cachorro"}
USA_SDF = True

ROSA = "#FF9FA8"
TINTA = "#1B1618"
LINGUA = "#F2788F"

HEAD_C = np.array([0.0, 0.64, 0.04])
HEAD_R = np.array([0.315, 0.285, 0.295])
TORSO_C = np.array([0.0, 0.27, -0.02])
TORSO_R = np.array([0.28, 0.26, 0.27])


def _dir(az, el):
    a, e = math.radians(az), math.radians(el)
    return np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])


def head_pt(az, el, off=0.0):
    return tuple(HEAD_C + (HEAD_R + off) * _dir(az, el))


def torso_pt(az, el, off=0.0):
    return tuple(TORSO_C + (TORSO_R + off) * _dir(az, el))


def S(*a, **k):
    return sphere(*a, **k)


class Base:
    pass


def partes(cor="#E0A04C", claro="#F8E3B8", orelha="#B56F2E", nariz=TINTA, cauda=None, lingua=True, bochechas=True,
           tint_claro=True, orelha_rot=18, lingua_fora=True):
    b = Base()
    cauda = cauda or cor
    torso = ellipsoid(TORSO_C, TORSO_R, cor, soft=0.1)
    if tint_claro:
        torso = torso.tint(ellipsoid((0, 0.26, 0.17), (0.18, 0.20, 0.16), claro), claro, soft=0.07)
    b.torso = torso
    head = ellipsoid(HEAD_C, HEAD_R, cor, soft=0.1)
    if bochechas:
        for sx in (1, -1):
            head = head.tint(S(head_pt(sx * 54, -10, 0.0), 0.058, ROSA), ROSA, soft=0.03, amount=0.85)
    b.head = head
    # focinho claro com nariz brilhante
    snout = ellipsoid((0, 0.565, 0.318), (0.142, 0.103, 0.125), claro, soft=0.05)
    b.snout = snout
    b.nariz = ellipsoid((0, 0.622, 0.432), (0.056, 0.039, 0.036), nariz, soft=0.02)
    b.queixo = ellipsoid((0, 0.50, 0.29), (0.085, 0.045, 0.09), claro, soft=0.03)
    b.lingua = ellipsoid((0, 0.51, 0.345), (0.042, 0.016, 0.062), LINGUA, soft=0.012, rot=(-18, 0, 0)) if lingua_fora else None
    # orelhas caídas
    b.orelhas = []
    for sx in (1, -1):
        b.orelhas.append(ellipsoid((sx * 0.305, 0.585, -0.01), (0.058, 0.165, 0.115), orelha, soft=0.03,
                                   rot=(8, 0, sx * orelha_rot)))
    # patas dianteiras
    b.pernas = []
    for sx in (1, -1):
        b.pernas.append(capsule((sx * 0.125, 0.33, 0.15), (sx * 0.13, 0.065, 0.235), 0.066, cor, soft=0.04, r2=0.06))
    b.patas = []
    for sx in (1, -1):
        p = ellipsoid((sx * 0.13, 0.04, 0.262), (0.072, 0.042, 0.088), claro, soft=0.025)
        b.patas.append(p)
    # traseiras
    b.coxas = []
    b.pes = []
    for sx in (1, -1):
        b.coxas.append(ellipsoid((sx * 0.205, 0.125, -0.03), (0.105, 0.12, 0.185), cor, soft=0.05))
        b.pes.append(ellipsoid((sx * 0.185, 0.035, 0.155), (0.068, 0.038, 0.1), claro, soft=0.025))
    b.rabo = curve_tube((0, 0.15, -0.23), (0, 0.17, -0.45), (0, 0.36, -0.41), 0.058, 0.032, cauda, soft=0.04)
    return b


def montar_corpo(b, com_orelhas=True, com_lingua=False):
    s = union(b.torso, b.head, k=0.13)
    s = union(s, *b.pernas, k=0.05)
    s = union(s, *b.coxas, k=0.05)
    s = union(s, *b.patas, *b.pes, k=0.035)
    s = union(s, b.rabo, k=0.05)
    s = union(s, b.snout, k=0.045)
    s = union(s, b.queixo, k=0.03)
    if com_lingua and b.lingua is not None:
        s = union(s, b.lingua, k=0.012)
    s = union(s, b.nariz, k=0.02)
    if com_orelhas:
        s = union(s, *b.orelhas, k=0.014)
    return s


def boca_e_lingua(m, lingua=True):
    boca = union(capsule((0, 0.598, 0.452), (0, 0.55, 0.447), 0.0062, TINTA, soft=0.004),
                 curve_tube((0, 0.55, 0.447), (-0.04, 0.522, 0.436), (-0.082, 0.546, 0.412), 0.0062, 0.0062, TINTA, soft=0.004),
                 curve_tube((0, 0.55, 0.447), (0.04, 0.522, 0.436), (0.082, 0.546, 0.412), 0.0062, 0.0062, TINTA, soft=0.004), k=0.003)
    m.peca("boca", boca, mat=M_VINIL, res=80, tris=500)
    if lingua:
        l = union(ellipsoid((0, 0.516, 0.438), (0.036, 0.034, 0.019), LINGUA, soft=0.01, rot=(-14, 0, 0)),
                  ellipsoid((0, 0.545, 0.444), (0.03, 0.022, 0.016), LINGUA), k=0.02)
        l = l.tint(capsule((0, 0.545, 0.455), (0, 0.475, 0.445), 0.0045, "#D9566F"), "#D9566F", soft=0.005)
        m.peca("lingua", l, mat=M_VINIL, res=72, tris=450)


def olhos_padrao(m, r=0.062, **kw):
    x, y, z = head_pt(27, 12, -0.032)
    m.olhos(x, y, z, r, **kw)
    boca_e_lingua(m)
    return x, y, z


def sobrancelhas_pontos(m, cor="#7A4A20", r=0.014):
    pass


def _regiao_y(y0, y1):
    return intersect(half_space((0, -1, 0), (0, y0, 0)), half_space((0, 1, 0), (0, y1, 0)))


def _roupa(b, t=0.025, y0=0.10, y1=0.44, cor="#1D2B4D", manga_y=0.2, cor_fn=None):
    casco = intersect(b.torso.offset(t), _regiao_y(y0, y1), k=0.02)
    mangas = [intersect(p.offset(t * 0.9), half_space((0, -1, 0), (0, manga_y, 0)), k=0.015) for p in b.pernas]
    s = union(casco, *mangas, k=0.03)
    if cor_fn is not None:
        return s.recolor(cor_fn)
    return s.recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def _estrela(c, R, r, cor, rz=0):
    pts = []
    pontas = []
    for i in range(5):
        a = math.radians(90 + 72 * i + rz)
        pontas.append(rounded_cone((c[0], c[1], c[2]), (c[0] + R * math.cos(a), c[1] + R * math.sin(a), c[2]), r, r * 0.35, cor, soft=0.004))
    return union(*pontas, k=0.004)


# ---------------------------------------------------------------------------
# skins
# ---------------------------------------------------------------------------
def _skin_caramelo(m):
    cor, claro = "#E3A24E", "#FBE7BE"
    b = partes(cor=cor, claro=claro, orelha="#B8692A")
    corpo = montar_corpo(b)
    # mancha clara na testa (listra) e manchas nas patas
    corpo = corpo.tint(ellipsoid(head_pt(0, 52, 0.0), (0.045, 0.1, 0.06), claro, soft=0.01, rot=(-38, 0, 0)), claro, soft=0.03)
    corpo = corpo.tint(ellipsoid(head_pt(-60, 30, 0.0), (0.07, 0.06, 0.05), "#B8692A", soft=0.01), "#C9803A", soft=0.05, amount=0.5)
    m.corpo(corpo, tris=9000)
    olhos_padrao(m)
    azul, azul2 = "#3B79C9", "#2F5FA3"
    # bandana azul: triângulo moldado ao peito + argola no pescoço, bolinhas brancas em geometria
    tri_r = intersect(half_space((0.5, -0.29, 0), (0.0, 0.11, 0)), half_space((-0.5, -0.29, 0), (0.0, 0.11, 0)), k=0.012)
    tri_r = intersect(tri_r, half_space((0, 1, 0), (0, 0.52, 0)), k=0.01)
    tri_r = intersect(tri_r, half_space((0, 0, -1), (0, 0, 0.02)), k=0.01)
    casco = intersect(b.torso.offset(0.03), tri_r, k=0.012).recolor(lambda p, c: np.broadcast_to(hexc(azul), c.shape).copy())
    anel = torus((0, 0.47, 0.0), 0.215, 0.05, azul, soft=0.03, rot=(-8, 0, 0))
    nó = union(sphere((0.0, 0.485, 0.205), 0.04, azul2), rounded_cone((0.03, 0.485, 0.21), (0.12, 0.43, 0.2), 0.03, 0.02, azul2),
               rounded_cone((-0.03, 0.485, 0.21), (-0.12, 0.43, 0.2), 0.03, 0.02, azul2), k=0.015)
    lenco = union(casco, anel, nó, k=0.02)
    m.peca("bandana", lenco, mat=M_TECIDO, res=104, tris=2800)
    bol = union(*[S(torso_pt(az, el, 0.0), 0.02, "#FFFFFF") for az, el in ((0, -2), (18, 10), (-18, 10), (0, -22), (-13, -14), (13, -14), (0, 16))], k=0.0)
    m.peca("bandana_bolinhas", intersect(bol, casco.offset(0.004)).recolor(lambda p, c: np.broadcast_to(hexc("#FFFFFF"), c.shape).copy()),
           mat=M_TECIDO, res=80, tris=700)
    # plaquinha de osso dourada
    placa = rounded_cylinder((0.0, 0.27, 0.31), 0.032, 0.012, 0.005, "#E6B94B", rot=(90, 0, 0))
    m.peca("plaquinha", union(placa, torus((0.0, 0.30, 0.308), 0.012, 0.0045, "#E6B94B", rot=(90, 0, 0)), k=0.004), mat=M_OURO, res=64, tris=350)


def _skin_policial(m):
    cor, claro = "#9A7458", "#EBD7C0"
    b = partes(cor=cor, claro=claro, orelha="#68462F")
    corpo = montar_corpo(b)
    m.corpo(corpo, tris=7200)
    olhos_padrao(m, r=0.06, diverge=0.04)
    marinho, marinho2, ouro = "#1F2E55", "#2A3C6B", "#E6BC4B"
    jaq = _roupa(b, t=0.026, y0=0.10, y1=0.44, cor=marinho, manga_y=0.19)
    jaq = jaq.sub(rounded_box((0, 0.30, 0.31), (0.065, 0.30, 0.1), 0.02, "#fff", rot=(-6, 0, 0)), k=0.015) if False else jaq
    gola = union(rounded_box((0.075, 0.445, 0.235), (0.1, 0.06, 0.045), 0.02, marinho2, rot=(30, 20, 20)),
                 rounded_box((-0.075, 0.445, 0.235), (0.1, 0.06, 0.045), 0.02, marinho2, rot=(30, -20, -20)),
                 torus((0, 0.445, -0.01), 0.215, 0.04, marinho2, soft=0.04, rot=(-10, 0, 0)), k=0.02)
    m.peca("farda", union(jaq, gola, k=0.03), mat=M_TECIDO, res=104, tris=3200)
    cinto = torus((0, 0.19, -0.015), 0.292, 0.021, "#17171C", soft=0.01)
    m.peca("cinto", cinto, mat=M_COURO, res=96, tris=800)
    m.peca("fivela", rounded_box((0, 0.19, 0.285), (0.065, 0.05, 0.02), 0.009, ouro), mat=M_OURO, res=64, tris=250)
    botoes = union(*[sphere((0.0, 0.34 - 0.07 * i, 0.285 - 0.005 * i), 0.0135, ouro) for i in range(2)], k=0.0)
    m.peca("botoes", botoes, mat=M_OURO, res=64, tris=300)
    # distintivo estrela
    est = _estrela((0.14, 0.33, 0.25), 0.045, 0.016, ouro, rz=0).rotate(-10, 24, 0, pivot=(0.14, 0.33, 0.25))
    m.peca("estrela", est, mat=M_OURO, res=84, tris=600)
    # quepe
    copa = union(rounded_cylinder((0, 0.925, 0.025), 0.2, 0.075, 0.03, marinho, rot=(-6, 0, 0)),
                 rounded_cylinder((0, 0.98, 0.0), 0.225, 0.04, 0.02, marinho2, rot=(-6, 0, 0)), k=0.02)
    faixa = rounded_cylinder((0, 0.885, 0.03), 0.21, 0.026, 0.01, "#12121A", rot=(-6, 0, 0))
    aba = ellipsoid((0, 0.872, 0.235), (0.15, 0.014, 0.1), "#0F0F14", soft=0.012, rot=(-14, 0, 0))
    m.peca("quepe", union(copa, faixa, k=0.01), mat=M_TECIDO, res=104, tris=2200)
    m.peca("quepe_aba", aba, mat=material(roughness=0.25), res=72, tris=350)
    m.peca("quepe_emblema", _estrela((0, 0.95, 0.225), 0.04, 0.014, ouro).rotate(-6, 0, 0, pivot=(0, 0.95, 0.225)), mat=M_OURO, res=72, tris=450)
    # apito dourado na corrente
    corr = curve_tube((0.07, 0.43, 0.24), (0.14, 0.34, 0.275), (0.10, 0.24, 0.285), 0.005, 0.005, "#CBA13F")
    apito = union(rounded_cylinder((0.10, 0.225, 0.295), 0.022, 0.03, 0.01, ouro, rot=(90, 0, 0)), rounded_box((0.125, 0.225, 0.295), (0.04, 0.018, 0.02), 0.007, ouro), k=0.008)
    m.peca("apito", union(corr, apito, k=0.004), mat=M_OURO, res=72, tris=450)


def _skin_chef(m):
    cor, claro = "#D1A877", "#F7E9D2"
    b = partes(cor=cor, claro=claro, orelha="#99683A")
    m.corpo(montar_corpo(b), tris=7200)
    olhos_padrao(m, r=0.062)
    branco, creme = "#F7F4EC", "#E9E4D6"
    # avental: frente do torso + alça no pescoço
    frente = intersect(b.torso.offset(0.042), half_space((0, 0, -1), (0, 0, 0.02)), k=0.02)
    frente = intersect(frente, _regiao_y(0.07, 0.42), k=0.02)
    frente = frente.recolor(lambda p, c: np.broadcast_to(hexc(branco), c.shape).copy())
    alca = torus((0, 0.45, -0.01), 0.215, 0.022, creme, soft=0.015, rot=(-8, 0, 0))
    cinto = torus((0, 0.20, -0.02), 0.292, 0.022, creme, soft=0.01)
    bolso = rounded_box((0, 0.2, 0.282), (0.12, 0.075, 0.02), 0.012, creme, rot=(-10, 0, 0))
    m.peca("avental", union(frente, alca, cinto, bolso, k=0.012), mat=M_TECIDO, res=104, tris=3000)
    laco = union(sphere((0, 0.2, -0.3), 0.03, creme), rounded_cone((0.02, 0.2, -0.31), (0.1, 0.17, -0.31), 0.025, 0.012, creme),
                 rounded_cone((-0.02, 0.2, -0.31), (-0.1, 0.17, -0.31), 0.025, 0.012, creme), k=0.01)
    # lenço vermelho no pescoço
    len_ = union(torus((0, 0.455, 0.0), 0.212, 0.04, "#C9453B", soft=0.03, rot=(-8, 0, 0)),
                 rounded_cone((0.03, 0.43, 0.2), (0.07, 0.36, 0.22), 0.028, 0.012, "#C9453B"),
                 rounded_cone((-0.03, 0.43, 0.2), (-0.07, 0.36, 0.22), 0.028, 0.012, "#C9453B"), k=0.02)
    m.peca("lenco", len_, mat=M_TECIDO, res=84, tris=900)
    # chapéu de chef (toque)
    faixa = rounded_cylinder((0, 0.915, 0.03), 0.2, 0.09, 0.03, branco, rot=(-4, 0, 0))
    nuvem = union(sphere((0, 1.07, 0.03), 0.2, branco),
                  sphere((0.16, 1.0, 0.03), 0.145, branco), sphere((-0.16, 1.0, 0.03), 0.145, branco),
                  sphere((0, 1.0, 0.17), 0.14, branco), sphere((0, 1.0, -0.11), 0.14, branco),
                  sphere((0.11, 1.0, 0.14), 0.12, branco), sphere((-0.11, 1.0, 0.14), 0.12, branco), k=0.04)
    toque = union(faixa, nuvem, k=0.04)
    for a in (0, 40, -40, 80, -80):
        pass
    plis = union(*[capsule((0.19 * math.sin(math.radians(a)), 0.88, 0.03 + 0.19 * math.cos(math.radians(a))),
                           (0.17 * math.sin(math.radians(a)), 0.95, 0.03 + 0.17 * math.cos(math.radians(a))), 0.008, creme)
                   for a in range(-60, 61, 20)], k=0.0)
    m.peca("toque", toque, mat=M_TECIDO, res=108, tris=2800)
    # colher de pau na pata
    mad = "#B98547"
    cabo = capsule((0.17, 0.06, 0.32), (0.29, 0.43, 0.27), 0.016, mad)
    concha = ellipsoid((0.315, 0.485, 0.265), (0.052, 0.07, 0.016), mad, soft=0.01, rot=(0, 0, -14))
    m.peca("colher", union(cabo, concha, k=0.015), mat=M_COURO, res=84, tris=700)


def _skin_astronauta(m):
    cor, claro = "#E6E8EC", "#FFFFFF"
    b = partes(cor=cor, claro=claro, orelha="#A8AEB8")
    m.corpo(montar_corpo(b), tris=7000)
    olhos_padrao(m, r=0.062)
    traje = "#F3F4F6"
    suit = _roupa(b, t=0.025, y0=0.09, y1=0.43, cor=traje, manga_y=0.1)
    pesc = torus((0, 0.435, 0.0), 0.22, 0.05, "#FF8A4C", soft=0.03, rot=(-6, 0, 0))
    punhos = union(*[torus((sx * 0.128, 0.15, 0.225), 0.078, 0.02, "#FF8A4C", rot=(78, 0, 0)) for sx in (1, -1)], k=0.0)
    m.peca("traje", suit, mat=M_TECIDO, res=104, tris=3000)
    m.peca("colar", pesc, mat=M_PLASTICO, res=90, tris=900)
    painel = rounded_box((0, 0.325, 0.28), (0.15, 0.095, 0.035), 0.02, "#44546A", rot=(-8, 0, 0))
    m.peca("painel", painel, mat=M_PLASTICO, res=72, tris=500)
    luzes = union(S((-0.045, 0.325, 0.3), 0.0175, "#E5564C"), S((0.0, 0.325, 0.303), 0.0175, "#F4C842"), S((0.045, 0.325, 0.3), 0.0175, "#58C27D"), k=0.0)
    m.peca("painel_luzes", luzes, mat=material(roughness=0.3), res=64, tris=450)
    emblema = union(torus((0.12, 0.395, 0.265), 0.034, 0.008, "#3B6FD0", rot=(-10, 14, 0)), S((0.12, 0.395, 0.268), 0.014, "#3B6FD0"), k=0.004)
    m.peca("emblema", emblema, mat=M_PLASTICO, res=64, tris=350)
    mochila = union(rounded_box((0, 0.3, -0.325), (0.3, 0.34, 0.14), 0.05, "#C3CAD4"),
                    rounded_cylinder((0.085, 0.1, -0.33), 0.04, 0.085, 0.015, "#FF8A4C"),
                    rounded_cylinder((-0.085, 0.1, -0.33), 0.04, 0.085, 0.015, "#FF8A4C"), k=0.02)
    m.peca("mochila", mochila, mat=M_PLASTICO, res=90, tris=1400)
    # capacete de vidro + anel + antena
    anel = torus((0, 0.485, 0.03), 0.265, 0.042, "#C9D0DA", soft=0.02, rot=(-4, 0, 0))
    m.peca("anel_capacete", anel, mat=M_PRATA, res=100, tris=1000)
    # domo: esfera cortada abaixo do anel
    domo = intersect(sphere((0, 0.665, 0.03), 0.43, "#BFE3F6"), half_space((0, -1, 0), (0, 0.49, 0)), k=0.005)
    m.peca("capacete", domo, mat=material(alpha=0.2, roughness=0.05, metallic=0.0), res=96, tris=1800)
    ant = union(capsule((-0.30, 0.8, 0.03), (-0.34, 1.0, 0.03), 0.013, "#C9D0DA"), S((-0.34, 1.02, 0.03), 0.03, "#E5564C"), k=0.01)
    m.peca("antena", ant, mat=M_PLASTICO, res=64, tris=400)


def _skin_dalmata(m):
    branco, claro, preto = "#FBFAF6", "#FFFFFF", "#1E1C20"
    b = partes(cor=branco, claro=claro, orelha=preto, cauda=branco, tint_claro=False)
    corpo = montar_corpo(b)
    m.corpo(corpo, tris=7000)
    x, y, z = head_pt(27, 12, -0.032)
    m.olhos(x, y, z, 0.062)
    boca_e_lingua(m)
    # manchas pretas em peça própria (bordas nítidas)
    pts = [(torso_pt(70, 15), 0.06), (torso_pt(-60, 35), 0.07), (torso_pt(160, 25), 0.075), (torso_pt(-140, 0), 0.07),
           (torso_pt(100, -25), 0.05), (torso_pt(-20, 60), 0.05), (torso_pt(30, 55), 0.04),
           (head_pt(-30, 58), 0.07), (head_pt(25, 70), 0.04), (head_pt(-75, 25), 0.05), (head_pt(110, 40), 0.06),
           (head_pt(-38, 14, 0.0), 0.085)]
    sp = union(*[sphere(c, r, preto) for c, r in pts], k=0.0)
    sp2 = union(*[ellipsoid(c, (0.07, 0.065, 0.07), preto) for c in [(0.19, 0.13, -0.17), (-0.2, 0.09, 0.0), (0.2, 0.06, 0.0)]], k=0.0)
    m.peca("manchas", intersect(union(sp, sp2, k=0.0), corpo.offset(0.004)).recolor(lambda p, c: np.broadcast_to(hexc(preto), c.shape).copy()),
           mat=M_VINIL, res=130, tris=1800)
    # camisa social + gravata vermelha
    camisa = intersect(b.torso.offset(0.022), _regiao_y(0.30, 0.45), k=0.02)
    camisa = camisa.recolor(lambda p, c: np.broadcast_to(hexc("#E8EEF7"), c.shape).copy())
    colarinho = union(torus((0, 0.445, 0.0), 0.212, 0.036, "#E8EEF7", soft=0.03, rot=(-8, 0, 0)),
                      rounded_box((0.05, 0.445, 0.225), (0.07, 0.04, 0.03), 0.014, "#E8EEF7", rot=(30, 20, 30)),
                      rounded_box((-0.05, 0.445, 0.225), (0.07, 0.04, 0.03), 0.014, "#E8EEF7", rot=(30, -20, -30)), k=0.015)
    m.peca("colarinho", colarinho, mat=M_TECIDO, res=84, tris=1000)
    verm = "#C2303A"
    gravata = union(sphere((0, 0.43, 0.262), 0.026, verm),
                    rounded_cone((0.0, 0.415, 0.268), (0.0, 0.3, 0.292), 0.026, 0.04, verm), k=0.015)
    gravata = intersect(gravata, half_space((0, 0, -1), (0, 0, 0.2)), k=0.0) if False else gravata
    m.peca("gravata", gravata, mat=material(roughness=0.45), res=84, tris=700)
    # maleta de couro com fechos dourados
    cx, cy, cz = 0.31, 0.08, 0.31
    caixa = rounded_box((cx, cy, cz), (0.22, 0.16, 0.075), 0.03, "#7A4A2B", rot=(0, 18, 0))
    alca = curve_tube((cx - 0.05, cy + 0.075, cz), (cx, cy + 0.15, cz), (cx + 0.05, cy + 0.075, cz), 0.01, 0.01, "#5C3520")
    m.peca("maleta", union(caixa, alca, k=0.01), mat=M_COURO, res=96, tris=1400)
    fecho = union(rounded_box((cx - 0.05, cy + 0.04, cz + 0.045), (0.028, 0.028, 0.012), 0.005, "#E2B64A", rot=(0, 18, 0)),
                  rounded_box((cx + 0.05, cy + 0.04, cz + 0.045), (0.028, 0.028, 0.012), 0.005, "#E2B64A", rot=(0, 18, 0)), k=0.0)
    m.peca("maleta_fecho", fecho, mat=M_OURO, res=64, tris=300)


SKINS = [
    {"id": "caramelo", "nome": "Vira-lata Caramelo",
     "descricao": "Patrimônio nacional: leal, fofo e sempre de olho no troquinho.",
     "personalidade": "fofo", "build": _skin_caramelo},
    {"id": "policial", "nome": "Cão Fiscal",
     "descricao": "Fiscaliza cada gasto e farejou aquele delivery escondido.",
     "personalidade": "detetive", "build": _skin_policial},
    {"id": "chef", "nome": "Cão Chef",
     "descricao": "Cozinha em casa e economiza com gosto.",
     "personalidade": "alegre", "build": _skin_chef},
    {"id": "astronauta", "nome": "Cão Astronauta",
     "descricao": "Sonha alto: a meta de economia é a Lua.",
     "personalidade": "sonhador", "build": _skin_astronauta},
    {"id": "dalmata", "nome": "Dálmata Investidor",
     "descricao": "Gravata, maleta e juros compostos: nobre até no latido.",
     "personalidade": "nobre", "build": _skin_dalmata},
]
