"""Espécie Gato (motor SDF): laranja, ninja, mago, da sorte e pirata.

Estilo vinil/chibi: gatinho sentado, cabeça grande fundida ao corpo, orelhas arredondadas,
bochechas, cauda em S e roupas/acessórios como peças separadas que vestem o corpo.
"""
import math

import numpy as np

from sdf3d import (M_COURO, M_OURO, M_PLASTICO, M_PRATA, M_TECIDO, M_VIDRO, M_VINIL, Warp, capsule, curve_tube, ellipsoid,
                   half_space, hexc, intersect, material, rounded_box, rounded_cone, rounded_cylinder, sphere, torus, tube,
                   union)

ESPECIE = {"id": "gato", "nome": "Gato"}
USA_SDF = True

ROSA = "#FF9FA8"
NARIZ = "#F2878F"
TINTA = "#1b1a20"

HEAD_C = np.array([0.0, 0.625, 0.04])
HEAD_R = np.array([0.335, 0.275, 0.285])
TORSO_C = np.array([0.0, 0.265, -0.02])
TORSO_R = np.array([0.245, 0.245, 0.235])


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


def _bezier(p0, p1, p2, p3, n=9):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * np.array(p0) + 3 * (1 - t) ** 2 * t * np.array(p1) + 3 * (1 - t) * t ** 2 * np.array(p2) + t ** 3 * np.array(p3)


def partes(pelo="#F0A04B", barriga="#FFE6C4", orelha_int=ROSA, ponta_cauda=None, focinho=None, bochecha=True,
           pata_levantada=False, cauda=True, listras=None, sem_pata_e=False):
    b = Base()
    focinho = focinho or barriga
    torso = ellipsoid(TORSO_C, TORSO_R, pelo, soft=0.1)
    torso = torso.tint(ellipsoid((0, 0.235, 0.15), (0.17, 0.19, 0.15), barriga), barriga, soft=0.07)
    b.torso = torso
    head = ellipsoid(HEAD_C, HEAD_R, pelo, soft=0.1)
    # focinho claro e bochechas
    head = head.tint(ellipsoid(head_pt(0, -22, -0.03), (0.105, 0.07, 0.09), focinho), focinho, soft=0.045)
    for sx in (1, -1):
        cx, cy, cz = head_pt(sx * 52, -14, -0.015)
        head = head.union(ellipsoid((cx, cy, cz), (0.07, 0.056, 0.052), pelo, soft=0.05, rot=(0, sx * 40, 0)), k=0.05)
        if bochecha:
            head = head.tint(S(head_pt(sx * 55, -12, 0.0), 0.054, ROSA), ROSA, soft=0.03, amount=0.8)
    b.head = head
    # orelhas triangulares arredondadas, interior rosa moldado na própria orelha
    orelhas = []
    for sx in (1, -1):
        base_p = np.array(head_pt(sx * 42, 56, -0.05))
        tip = base_p + np.array([sx * 0.055, 0.185, -0.025])
        o = rounded_cone(tuple(base_p), tuple(tip), 0.115, 0.032, pelo, soft=0.03)
        ic = base_p + np.array([-sx * 0.004, 0.07, 0.07])
        o = o.tint(ellipsoid(tuple(ic), (0.05, 0.075, 0.05), orelha_int, rot=(0, 0, -sx * 14)), orelha_int, soft=0.02)
        orelhas.append(o)
    b.orelhas = orelhas
    b.orelhas_int = []
    # patas
    pernas = []
    for sx in (1, -1):
        pernas.append(capsule((sx * 0.1, 0.31, 0.17), (sx * 0.095, 0.06, 0.215), 0.066, pelo, soft=0.04, r2=0.058))
        pernas.append(ellipsoid((sx * 0.095, 0.042, 0.255), (0.07, 0.048, 0.085), barriga, soft=0.02))
        pernas.append(ellipsoid((sx * 0.215, 0.13, -0.01), (0.115, 0.13, 0.19), pelo, soft=0.04))
        pernas.append(ellipsoid((sx * 0.19, 0.04, 0.17), (0.068, 0.042, 0.1), barriga, soft=0.02))
    b.pernas = pernas
    b.pata_levantada = pata_levantada
    if sem_pata_e:
        b.pernas = [p for i, p in enumerate(b.pernas) if i != 5]
    if pata_levantada:
        # braço direito do gato (-X? lado +X do gato) levantado acenando
        b.pernas = [p for i, p in enumerate(pernas) if i != 0 and i != 1]
        b.pernas.append(capsule((0.17, 0.34, 0.12), (0.30, 0.60, 0.20), 0.066, pelo, soft=0.04, r2=0.06))
        b.pernas.append(ellipsoid((0.315, 0.665, 0.22), (0.075, 0.08, 0.07), barriga, soft=0.02))
    # cauda
    if cauda:
        pts = _bezier((0.1, 0.13, -0.2), (0.45, 0.02, -0.3), (0.55, 0.3, -0.12), (0.36, 0.55, -0.15))
        rad = np.linspace(0.062, 0.048, len(pts))
        b.cauda = tube(pts, rad, pelo, soft=0.04)
        b.cauda_ponta = ponta_cauda
        b.cauda_pts = pts
        if ponta_cauda:
            b.cauda = b.cauda.tint(S(tuple(pts[-1] + np.array([0.0, 0.03, 0.0])), 0.075, ponta_cauda), ponta_cauda, soft=0.015)
    else:
        b.cauda = None
    return b


def montar_corpo(b, extras=()):
    s = union(b.torso, b.head, k=0.13)
    s = union(s, *b.pernas, k=0.04)
    for o in b.orelhas:
        s = union(s, o, k=0.035)
    if b.cauda is not None:
        s = union(s, b.cauda, k=0.04)
    for e in extras:
        s = union(s, e)
    # sulco entre as patas e canto interno das orelhas
    return s


def _orelhas_internas_x(b, cor=ROSA, m=None):
    # interior da orelha é cor do corpo via tint nas pontas: aplicado como peça fina por cima
    return union(*b.orelhas_int, k=0.0).recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def olhos_padrao(m, r=0.064, cor_iris=None, **kw):
    x, y, z = head_pt(23, 6, -0.032)
    if cor_iris:
        kw.setdefault("layers", [(10, TINTA), (26, cor_iris)])
        kw.setdefault("base", "#F6F2E6")
    m.olhos(x, y, z, r, **kw)
    return x, y, z


def rosto(m, nariz=NARIZ, bigodes="#FBF7EF"):
    """Nariz, boquinha e bigodes (peças finas)."""
    nx, ny, nz = head_pt(0, -8, 0.002)
    n = union(ellipsoid((nx, ny, nz), (0.034, 0.024, 0.02), nariz, soft=0.012),
              capsule((nx, ny - 0.02, nz - 0.002), (nx, ny - 0.05, nz - 0.006), 0.005, TINTA, soft=0.004), k=0.004)
    m.peca("nariz", n, mat=M_VINIL, res=56, tris=300)
    boca = []
    for sx in (1, -1):
        p0 = (0.0, ny - 0.05, nz - 0.006)
        p1 = (sx * 0.018, ny - 0.07, nz - 0.012)
        p2 = (sx * 0.04, ny - 0.055, nz - 0.018)
        boca.append(curve_tube(p0, p1, p2, 0.0042, 0.0038, TINTA, soft=0.004, n=6))
    m.peca("boca", union(*boca, k=0.003), mat=M_VINIL, res=60, tris=300)
    bg = []
    for sx in (1, -1):
        for dy, dz, ang in ((0.015, 0, 10), (-0.01, 0, -2), (-0.033, 0, -14)):
            a = head_pt(sx * 36, -10 + dy * 80, 0.0)
            e = (a[0] + sx * 0.17, a[1] + math.tan(math.radians(ang)) * 0.17 + 0.01, a[2] - 0.0)
            bg.append(capsule(a, e, 0.0075, bigodes, soft=0.004, r2=0.004))
    m.peca("bigodes", union(*bg, k=0.0), mat=M_VINIL, res=88, tris=900)


def _casaco(b, t=0.024, y0=0.09, y1=0.40, cor="#888", manga=True, cabeca=False):
    torso = b.torso
    regiao = intersect(half_space((0, -1, 0), (0, y0, 0)), half_space((0, 1, 0), (0, y1, 0)))
    casco = intersect(torso.offset(t), regiao, k=0.02)
    return casco.recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def _col(s, cor):
    return s.recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def _faixas_cabeca(head_shape, cor, itens, t=0.006):
    """Peça de listras: geometria intersectada com offset da cabeça."""
    return intersect(union(*itens, k=0.0), head_shape.offset(t))


# ---------------------------------------------------------------------------
# skins
# ---------------------------------------------------------------------------
def _skin_classico(m):
    laranja, escuro, creme = "#F2A24A", "#D9762A", "#FFE9CB"
    b = partes(pelo=laranja, barriga=creme, ponta_cauda=None, focinho=creme)
    corpo = montar_corpo(b)
    # sulcos nas patas
    m.corpo(corpo, tris=8200)
    olhos_padrao(m, r=0.064, cor_iris="#6E8B3D")
    rosto(m)
    # listras em geometria: testa, bochechas, flancos e cauda
    lis = []
    for dx in (-0.075, 0.0, 0.075):
        a = head_pt(dx * 150 * 0.5, 64 + (4 if dx == 0 else 0), 0.004)
        c = head_pt(dx * 150 * 0.5 + dx * 80 * 0.2, 36, 0.004)
        lis.append(capsule(a, c, 0.018 if dx else 0.021, escuro, soft=0.006, r2=0.008))
    for sx in (1, -1):
        for el in (-4, -14):
            lis.append(capsule(head_pt(sx * 64, el + 3, 0.004), head_pt(sx * 84, el, 0.004), 0.011, escuro, soft=0.006, r2=0.006))
        for el_ in (48, 30, 12):
            lis.append(capsule(torso_pt(sx * 88, el_ + 6, 0.0), torso_pt(sx * 62, el_ + 2, 0.0), 0.017, escuro, soft=0.006, r2=0.01))
    cabeca_s = ellipsoid(HEAD_C, HEAD_R, "#fff", soft=0.1)
    t = union(b.torso, b.head, k=0.13)
    m.peca("listras", intersect(union(*lis, k=0.0), t.offset(0.006)), mat=M_VINIL, res=104, tris=1800)
    aneis = []
    for i in (2, 4, 6):
        c = b.cauda_pts[i]
        aneis.append(rounded_cylinder(tuple(c), 0.2, 0.025, 0.003, escuro, rot=(0, 0, 0)).rotate(0, 0, 0))
    cauda_s = intersect(union(*aneis, k=0.0), b.cauda.offset(0.005))
    m.peca("cauda_aneis", cauda_s, mat=M_VINIL, res=88, tris=700)
    # almofada de preguiça
    alm = union(rounded_cylinder((0, 0.03, 0.0), 0.43, 0.06, 0.025, "#F6C77A", soft=0.03),
                torus((0, 0.045, 0.0), 0.4, 0.028, "#E9AE57", soft=0.02), k=0.03)
    m.peca("almofada", alm, mat=M_TECIDO, res=88, tris=1100)
    # moeda no chão ao lado
    m.peca("moeda", rounded_cylinder((0.34, 0.025, 0.34), 0.055, 0.015, 0.006, "#F2C14E", rot=(80, 0, 0)), mat=M_OURO, res=64, tris=260)


def _skin_ninja(m):
    pelo, claro = "#41414F", "#5A5A6A"
    b = partes(pelo=pelo, barriga=claro, focinho=claro, orelha_int="#8A2D3B", bochecha=False)
    m.corpo(montar_corpo(b), tris=7600)
    x, y, z = head_pt(26, 8, -0.032)
    kw = dict(layers=[(7, "#0F0F12"), (26, "#E8D44D")], base="#F2E9A0")
    m.olho("e", (x, y, z), 0.066, look=(0.14, 0, 1), highlights=((-0.3, 0.34, 0.16),), **kw)
    m.olho("d", (-x, y, z), 0.066, look=(-0.14, 0, 1), highlights=((0.3, 0.34, 0.16),), **kw)
    rosto(m, nariz="#E88A93", bigodes="#E4E2EA")
    t = union(b.torso, b.head, k=0.13)
    vermelho, v2 = "#C0303A", "#9E2430"
    # máscara cobrindo focinho: casca do rosto abaixo dos olhos
    regiao = intersect(half_space((0, 1, 0), (0, 0.585, 0)), half_space((0, 0, -1), (0, 0, 0.08)))
    regiao = intersect(regiao, half_space((0, -1, 0), (0, 0.47, 0)))
    mask = intersect(ellipsoid(HEAD_C, HEAD_R, "#ffffff", soft=0.1).offset(0.016), regiao, k=0.012)
    mask = mask.sub(ellipsoid((0, 0.7, 0.3), (0.5, 0.06, 0.4), "#fff", rot=(-8, 0, 0)), k=0.012)
    mask = _col(mask, "#17171E")
    m.peca("mascara", mask, mat=M_TECIDO, res=108, tris=2000)
    # bandana vermelha na testa com nó atrás
    faixa = intersect(t.offset(0.02), intersect(half_space((0, 1, 0), (0, 0.8, 0)), half_space((0, -1, 0), (0, 0.745, 0))), k=0.012)
    faixa = _col(faixa, vermelho)
    no = union(sphere((0, 0.775, -0.27), 0.04, v2),
               rounded_cone((0, 0.775, -0.27), (0.15, 0.68, -0.37), 0.03, 0.02, vermelho),
               rounded_cone((0, 0.775, -0.27), (-0.11, 0.66, -0.38), 0.03, 0.02, vermelho), k=0.02)
    m.peca("bandana", union(faixa, no, k=0.015), mat=M_TECIDO, res=104, tris=2000)
    # placa de metal na testa
    placa = rounded_box((0, 0.775, 0.318), (0.085, 0.045, 0.012), 0.009, "#C9CED6")
    m.peca("placa", placa, mat=M_PRATA, res=64, tris=250)
    # cinto vermelho e faixa
    cinto = intersect(b.torso.offset(0.022), intersect(half_space((0, -1, 0), (0, 0.19, 0)), half_space((0, 1, 0), (0, 0.25, 0))), k=0.01)
    cinto = _col(cinto, vermelho)
    m.peca("cinto", cinto, mat=M_TECIDO, res=96, tris=900)
    # shuriken nas costas? mão: estrela de ninja na pata
    pts = []
    for i in range(4):
        a = i * 90 + 45
        pts.append(rounded_cone((0, 0, 0), (math.cos(math.radians(a)) * 0.08, math.sin(math.radians(a)) * 0.08, 0), 0.018, 0.004, "#BFC4CE", soft=0.004))
    star = union(*pts, sphere((0, 0, 0), 0.02, "#BFC4CE"), k=0.01).move(0.19, 0.17, 0.36).rotate(10, -10, 0)
    m.peca("shuriken", star, mat=M_PRATA, res=64, tris=450)


def _skin_mago(m):
    pelo, claro = "#A9AAB8", "#E6E7EE"
    b = partes(pelo=pelo, barriga=claro, focinho=claro)
    m.corpo(montar_corpo(b), tris=7400)
    olhos_padrao(m, r=0.064, cor_iris="#4A78C8")
    rosto(m)
    t = union(b.torso, b.head, k=0.13)
    # listras de tabby cinza escuro
    esc = "#6E6F80"
    lis = [capsule(head_pt(dx, 54, 0.004), head_pt(dx * 1.2, 38, 0.004), 0.012, esc, soft=0.006, r2=0.006) for dx in (-9, 0, 9)]
    m.peca("listras", intersect(union(*lis, k=0.0), t.offset(0.006)), mat=M_VINIL, res=88, tris=600)
    azul, azul2, ouro = "#2F3F94", "#3D50B3", "#F2C94C"
    # manto: gola + peça sobre o corpo
    manto = intersect(b.torso.offset(0.03), intersect(half_space((0, -1, 0), (0, 0.07, 0)), half_space((0, 1, 0), (0, 0.42, 0))), k=0.02)
    manto = manto.sub(ellipsoid((0, 0.28, 0.3), (0.12, 0.3, 0.12), "#fff", rot=(-8, 0, 0)), k=0.02)
    gola = torus((0, 0.43, -0.015), 0.19, 0.045, azul2, soft=0.03, rot=(-8, 0, 0))
    m.peca("manto", _col(union(manto, gola, k=0.03), azul), mat=M_TECIDO, res=104, tris=2600)
    fecho = sphere((0, 0.40, 0.205), 0.026, ouro)
    m.peca("fecho", fecho, mat=M_OURO, res=48, tris=200)
    # chapéu de mago: aba, cone dobrado, faixa dourada, estrelas
    aba = rounded_cylinder((0, 0.82, 0.04), 0.33, 0.034, 0.015, azul, soft=0.02, rot=(-4, 0, 0))
    cone = rounded_cone((0, 0.83, 0.04), (0, 1.15, 0.03), 0.21, 0.05, azul, soft=0.05)

    def dobra(p):
        h = np.clip(p[:, 1] - 0.9, 0, None)
        p[:, 2] = p[:, 2] - 0.9 * h ** 2
        return p
    chapeu = Warp(union(aba, cone, k=0.03), dobra, pad=0.25)
    banda = torus((0, 0.865, 0.04), 0.205, 0.024, ouro, soft=0.01, rot=(-4, 0, 0))
    m.peca("chapeu", chapeu, mat=M_TECIDO, res=108, tris=2200)
    m.peca("chapeu_faixa", banda, mat=M_OURO, res=84, tris=500)
    estr = []
    for (x, y, z, r) in ((0.0, 0.99, 0.245, 0.035), (0.09, 0.93, 0.225, 0.026), (-0.09, 1.03, 0.2, 0.025)):
        pts = []
        for i in range(5):
            a = math.radians(90 + i * 72)
            pts.append(rounded_cone((x, y, z), (x + math.cos(a) * r, y + math.sin(a) * r, z), r * 0.32, r * 0.05, ouro, soft=0.004))
        estr.append(union(*pts, k=0.004))
    m.peca("estrelas", union(*estr, k=0.0), mat=M_OURO, res=84, tris=700)
    # cajado com orbe
    haste = capsule((-0.40, 0.02, 0.27), (-0.40, 0.88, 0.25), 0.024, "#6B4528", soft=0.01)
    garra = torus((-0.40, 0.93, 0.25), 0.05, 0.013, ouro, soft=0.01, rot=(0, 90, 0))
    m.peca("cajado", haste, mat=M_COURO, res=72, tris=500)
    m.peca("cajado_aro", garra, mat=M_OURO, res=64, tris=350)
    m.peca("orbe", sphere((-0.40, 0.935, 0.25), 0.052, "#7FD7F5"), mat=material(alpha=0.85, roughness=0.1, emissive=(0.1, 0.3, 0.4)), res=64, tris=350)
    # pata segurando o cajado
    m.peca("pata_cajado", capsule((-0.13, 0.28, 0.2), (-0.38, 0.36, 0.26), 0.058, pelo, soft=0.02), mat=M_VINIL, res=72, tris=450)


def _skin_sorte(m):
    pelo, creme = "#FBF8F2", "#FFF1DD"
    b = partes(pelo=pelo, barriga=creme, focinho=creme, orelha_int="#FFB6BC", pata_levantada=True)
    t_corpo = montar_corpo(b)
    # manchas laranja/pretas (cor nítida via tint)
    t_corpo = t_corpo.tint(S(head_pt(-48, 42, -0.01), 0.075, "#F2A24A"), "#F2A24A", soft=0.012)
    t_corpo = t_corpo.tint(S(head_pt(18, 50, -0.005), 0.055, "#2B2B33"), "#2B2B33", soft=0.012)
    t_corpo = t_corpo.tint(S(torso_pt(-70, 15, -0.01), 0.1, "#F2A24A"), "#F2A24A", soft=0.012)
    m.corpo(t_corpo, tris=7800)
    olhos_padrao(m, r=0.064)
    rosto(m)
    vermelho = "#CC2F3A"
    # coleira vermelha + sino dourado
    col = torus((0, 0.43, -0.01), 0.205, 0.03, vermelho, soft=0.012, rot=(-10, 0, 0))
    m.peca("coleira", col, mat=M_TECIDO, res=96, tris=900)
    sino = union(sphere((0, 0.385, 0.2), 0.05, "#F2C14E"), torus((0, 0.4, 0.2), 0.035, 0.008, "#C8962A", rot=(90, 0, 0)), k=0.004)
    sino = sino.sub(rounded_box((0, 0.37, 0.248), (0.045, 0.004, 0.02), 0.002, "#fff"), k=0.002, inside="#7A5418")
    m.peca("sino", sino, mat=M_OURO, res=72, tris=700)
    # moeda koban dourada segurada na pata esquerda do gato (-X)
    koban = union(ellipsoid((-0.12, 0.16, 0.34), (0.09, 0.115, 0.016), "#F4C95A", soft=0.01, rot=(-10, 20, 0)),
                  torus((-0.12, 0.16, 0.34), 0.072, 0.009, "#E0AA32", soft=0.005, rot=(-10, 20, 0)), k=0.005)
    m.peca("koban", koban, mat=M_OURO, res=76, tris=700)
    marca = rounded_box((-0.12, 0.16, 0.358), (0.012, 0.07, 0.006), 0.003, "#B9831E", rot=(-10, 20, 0))
    m.peca("koban_marca", marca, mat=M_OURO, res=48, tris=120)
    m.peca("pata_koban", capsule((-0.1, 0.27, 0.2), (-0.12, 0.17, 0.33), 0.062, pelo, soft=0.02), mat=M_VINIL, res=72, tris=450)


def _skin_pirata(m):
    pelo, claro, esc = "#8B5E48", "#E8D5C4", "#5A3A2B"
    b = partes(pelo=pelo, barriga=claro, focinho=claro, orelha_int="#E8A0A0", sem_pata_e=True)
    corpo = montar_corpo(b)
    cic = capsule(head_pt(-36, 14, -0.005), head_pt(-48, -4, -0.005), 0.0065, "#F1D9C9", soft=0.006)
    m.corpo(union(corpo, cic, k=0.005), tris=7400)
    x, y, z = head_pt(23, 6, -0.032)
    m.olho("d", (-x, y, z), 0.064, look=(-0.14, 0, 1), highlights=((0.3, 0.34, 0.16), (-0.28, -0.3, 0.07)))
    m.olho("e", (x, y, z), 0.06, look=(0.14, 0, 1), highlights=((-0.3, 0.34, 0.16),))
    rosto(m)
    t = union(b.torso, b.head, k=0.13)
    lis = [capsule(head_pt(dx, 56, 0.004), head_pt(dx * 1.2, 42, 0.004), 0.012, esc, soft=0.006, r2=0.006) for dx in (-9, 0, 9)]
    m.peca("listras", intersect(union(*lis, k=0.0), t.offset(0.006)), mat=M_VINIL, res=88, tris=600)
    # bandana vermelha de bolinhas
    verm = "#C42E39"
    regiao = intersect(half_space((0, 1, 0), (0, 0.805, 0)), half_space((0, -1, 0), (0, 0.725, 0)))
    cap = intersect(ellipsoid(HEAD_C, HEAD_R, "#ffffff", soft=0.1).offset(0.024), regiao, k=0.012)
    cap = _col(cap, verm)
    nos = union(sphere((0.0, 0.76, -0.255), 0.045, "#A02530"),
                rounded_cone((0, 0.76, -0.255), (0.14, 0.67, -0.37), 0.03, 0.02, verm),
                rounded_cone((0, 0.76, -0.255), (-0.1, 0.65, -0.38), 0.03, 0.02, verm), k=0.02)
    m.peca("bandana", union(cap, nos, k=0.015), mat=M_TECIDO, res=108, tris=2300)
    bol = []
    for az, el in ((0, 36), (24, 38), (-24, 38), (48, 34), (-48, 34), (72, 28), (-72, 28), (96, 20), (-96, 20), (150, 20), (-150, 20), (180, 22)):
        bol.append(S(head_pt(az, el, 0.024), 0.014, "#F6F2E8"))
    m.peca("bandana_bolas", intersect(union(*bol, k=0.0), cap.offset(0.004)), mat=M_TECIDO, res=96, tris=700)
    # tapa-olho (lado +X, olho esquerdo) com tira
    ex, ey, ez = head_pt(26, 7, 0.0)
    tapa = union(ellipsoid((ex, ey, ez - 0.012), (0.082, 0.082, 0.04), "#1B1B22", soft=0.02, rot=(0, 26, 0)),
                 torus((0, 0.70, 0.04), 0.335, 0.011, "#1B1B22", rot=(-12, 0, 10)), k=0.01)
    m.peca("tapa_olho", tapa, mat=M_COURO, res=100, tris=1200)
    br = torus(head_pt(-84, -2, 0.0), 0.034, 0.0072, "#E1B547", rot=(0, 0, 90))
    m.peca("brinco", br, mat=M_OURO, res=60, tris=300)
    # gancho dourado no lugar da pata
    manga = rounded_cone((-0.099, 0.17, 0.195), (-0.097, 0.115, 0.205), 0.07, 0.068, "#2F3F6B", soft=0.02)
    gancho = curve_tube((-0.097, 0.11, 0.205), (-0.097, -0.02, 0.38), (-0.097, 0.13, 0.42), 0.022, 0.009, "#CFD3DA", soft=0.008, n=9)
    m.peca("manga", manga, mat=M_TECIDO, res=64, tris=350)
    m.peca("gancho", gancho, mat=M_PRATA, res=72, tris=500)


SKINS = [
    {"id": "classico", "nome": "Gato Laranja",
     "descricao": "Cochila em cima do cofrinho e só acorda pra economizar.",
     "personalidade": "fofo", "build": _skin_classico},
    {"id": "ninja", "nome": "Gato Ninja",
     "descricao": "Some com os gastos supérfluos sem fazer barulho.",
     "personalidade": "furtivo", "build": _skin_ninja},
    {"id": "mago", "nome": "Gato Mago",
     "descricao": "Transforma sobras do mês em investimento, num passe de mágica.",
     "personalidade": "sábio", "build": _skin_mago},
    {"id": "sorte", "nome": "Gato da Sorte",
     "descricao": "Acena pra cada moeda que entra na conta.",
     "personalidade": "sortudo", "build": _skin_sorte},
    {"id": "pirata", "nome": "Gato Pirata",
     "descricao": "Caça tesouros e promoções pelos sete mares do mercado.",
     "personalidade": "pirata", "build": _skin_pirata},
]
