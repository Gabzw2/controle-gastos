"""Espécie Unicórnio (motor SDF): clássico, sombrio, princesa, cósmico e dourado.

Estilo vinil/chibi: cabeça grande fundida ao corpo, focinho curto, orelhas pontudas, chifre em espiral
(cone + fita helicoidal), crina e cauda em mechas onduladas fundidas (tubos de bézier/Catmull-Rom).
"""
import math

import numpy as np

from sdf3d import (M_COURO, M_OURO, M_PLASTICO, M_TECIDO, M_VIDRO, M_VINIL, material, capsule, curve_tube, ellipsoid,
                   half_space, hexc, intersect, rounded_box, rounded_cone, rounded_cylinder, sphere, torus, tube, union, vgrad)

ESPECIE = {"id": "unicornio", "nome": "Unicórnio"}
USA_SDF = True

HEAD_C = np.array([0.0, 0.64, 0.06])
HEAD_R = np.array([0.315, 0.285, 0.29])
TORSO_C = np.array([0.0, 0.285, -0.03])
TORSO_R = np.array([0.255, 0.25, 0.265])
HORN_BASE = np.array([0.0, 0.885, 0.2])
HORN_TILT = 24.0  # graus para frente


def head_pt(az, el, off=0.0):
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    return tuple(HEAD_C + (HEAD_R + off) * d)


def torso_pt(az, el, off=0.0):
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    return tuple(TORSO_C + (TORSO_R + off) * d)


def S(*a, **k):
    return sphere(*a, **k)


# ---------------------------------------------------------------------------
# caminhos suaves e mechas
# ---------------------------------------------------------------------------
def spline(ctrl, n=30):
    """Catmull-Rom por pontos de controle."""
    P = np.array(ctrl, float)
    P = np.vstack([P[0] * 2 - P[1], P, P[-1] * 2 - P[-2]])
    out = []
    per = max(2, n // (len(P) - 3))
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, per, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return np.array(out)


def mecha(ctrl, r0, r1, cor, amp=0.025, freq=1.6, fase=0.0, eixo=(1, 0, 0), n=30, soft=0.03):
    """Mecha ondulada: spline com ondulação lateral e raio afinando até a ponta."""
    pts = spline(ctrl, n)
    t = np.linspace(0, 1, len(pts))
    ax = np.array(eixo, float)
    pts = pts + np.outer(np.sin(t * freq * 2 * math.pi + fase) * amp * (0.35 + t), ax)
    rr = r0 + (r1 - r0) * t ** 0.8
    return tube(pts, rr, cor, soft)


# ---------------------------------------------------------------------------
# chifre em espiral
# ---------------------------------------------------------------------------
def chifre(cor, cor_fita, L=0.42, r=0.078, voltas=3.6, rf=0.0175, soft=0.01):
    """Chifre apontando +Y na origem: cone arredondado + fita helicoidal bem marcada; depois inclinado."""
    cone = rounded_cone((0, -0.03, 0), (0, L, 0), r, 0.006, cor, soft=soft)
    n = int(voltas * 11)
    pts, rad = [], []
    for i in range(n + 1):
        t = i / n
        y = 0.01 + (L - 0.04) * t
        rc = (r * (1 - t) + 0.006 * t) * 0.97
        ang = t * voltas * 2 * math.pi
        pts.append((rc * math.cos(ang), y, rc * math.sin(ang)))
        rad.append(rf * (1 - 0.5 * t))
    fita = tube(pts, rad, cor_fita, soft=0.006)
    s = union(cone, fita, k=0.006, kc=0.004)
    return s.rotate(HORN_TILT, 0, 0).move(*HORN_BASE)


# ---------------------------------------------------------------------------
# corpo
# ---------------------------------------------------------------------------
class Base:
    pass


def partes(cor, focinho, casco, crina, cauda=None, rosa="#FFA9BD", orelha_int=None, franja=True):
    b = Base()
    b.cor = cor
    torso = ellipsoid(TORSO_C, TORSO_R, cor, soft=0.1)
    torso = torso.tint(ellipsoid((0, 0.24, 0.16), (0.19, 0.18, 0.16), focinho), focinho, soft=0.07, amount=0.8)
    b.torso = torso
    head = ellipsoid(HEAD_C, HEAD_R, cor, soft=0.1)
    # focinho curto e largo
    foc = ellipsoid((0, 0.585, 0.305), (0.135, 0.1, 0.105), focinho, soft=0.05)
    head = head.union(foc, k=0.06)
    for sx in (1, -1):
        cx, cy, cz = head_pt(sx * 55, -10, -0.012)
        head = head.union(ellipsoid((cx, cy, cz), (0.062, 0.055, 0.05), cor, soft=0.05, rot=(0, sx * 40, 0)), k=0.05)
        head = head.tint(S(head_pt(sx * 58, -11, 0.0), 0.06, rosa), rosa, soft=0.03, amount=0.85)
        # narinas: dois furinhos suaves
        head = head.sub(S((0.04 * sx, 0.6, 0.405), 0.011, "#fff"), k=0.01, inside="#7A4A66")
    b.head = head
    # boca: sulco fino
    b.boca = capsule((-0.05, 0.545, 0.385), (0.05, 0.545, 0.385), 0.004, "#7A4A66")
    # orelhas pontudas
    orelhas = []
    for sx in (1, -1):
        orelhas.append(rounded_cone((0.17 * sx, 0.84, -0.01), (0.23 * sx, 1.0, -0.04), 0.075, 0.016, cor, soft=0.04))
    b.orelhas = union(*orelhas, k=0.01)
    ints = []
    for sx in (1, -1):
        ints.append(rounded_cone((0.172 * sx, 0.855, 0.03), (0.22 * sx, 0.975, 0.0), 0.048, 0.01, orelha_int or rosa, soft=0.02))
    b.orelhas_int = union(*ints, k=0.01)
    # pernas: dianteiras curtas, traseiras com coxa; cascos
    pernas = []
    for sx in (1, -1):
        pernas.append(capsule((0.115 * sx, 0.17, 0.14), (0.12 * sx, 0.055, 0.19), 0.075, cor, soft=0.04, r2=0.062))
        pernas.append(ellipsoid((0.215 * sx, 0.12, -0.08), (0.095, 0.115, 0.15), cor, soft=0.05))
        pernas.append(ellipsoid((0.2 * sx, 0.03, 0.015), (0.075, 0.04, 0.1), cor, soft=0.04))
    b.pernas = union(*pernas, k=0.04)
    cascos = []
    for sx in (1, -1):
        cascos.append(rounded_cone((0.12 * sx, 0.062, 0.19), (0.12 * sx, 0.018, 0.21), 0.066, 0.07, casco, soft=0.015))
        cascos.append(ellipsoid((0.2 * sx, 0.026, 0.045), (0.07, 0.03, 0.08), casco, soft=0.015))
    b.cascos = union(*cascos, k=0.01)
    # crina: franja + nuca/pescoço (mechas onduladas coloridas, fundidas)
    cs = crina
    ms = []
    # nuca/costas
    base_path = [(0, 0.935, 0.10), (0, 0.90, -0.12), (0, 0.76, -0.235), (0, 0.60, -0.235), (0, 0.45, -0.25), (0, 0.33, -0.30)]
    for i, dx in enumerate((-0.06, 0.0, 0.06, -0.03, 0.03)):
        path = [(p[0] + dx, p[1] - 0.005 * (i % 3), p[2] - 0.012 * (i % 2)) for p in base_path]
        cut = len(path) - (i % 3)
        ms.append(mecha(path[:cut], 0.052, 0.024, cs[i % len(cs)], amp=0.03, freq=1.4, fase=i * 1.3, n=15))
    if franja:
        # franja: mechas que caem da coroa para o lado, rente à cabeça, terminando em ponta
        def hp(az, el, off=0.03):
            return head_pt(az, el, off)
        for i, (daz, dEl, fim) in enumerate(((0, 0, -10), (-5, 7, 8), (5, -6, 22))):
            path = [hp(-6 + daz, 76 + dEl * 0.3, 0.035), hp(18 + daz, 64 + dEl, 0.035), hp(42 + daz, 46 + dEl, 0.03),
                    hp(60 + daz, 24 + dEl, 0.03), hp(68 + daz, fim - 12, 0.028)]
            ms.append(mecha(path, 0.058, 0.014, cs[(i + 1) % len(cs)], amp=0.02, freq=1.1, fase=i * 0.9, eixo=(0, 1, 0), n=13))
        path = [hp(8, 76, 0.035), hp(-20, 64, 0.03), hp(-46, 44, 0.03), hp(-62, 20, 0.028)]
        ms.append(mecha(path, 0.04, 0.012, cs[4 % len(cs)], amp=0.015, freq=1.0, fase=0.5, eixo=(0, 1, 0), n=10))
    b.crina = union(*ms, k=0.018)
    # cauda: mechas em onda
    cc = cauda or crina
    ts = []
    for i in range(5):
        dx = (-0.045, 0.0, 0.045, -0.022, 0.022)[i]
        y1 = 0.02 * (i % 3)
        path = [(dx * 0.3, 0.27, -0.26), (dx * 0.8, 0.27, -0.42), (dx * 1.2, 0.36 + y1, -0.57), (dx * 1.5, 0.53 + y1, -0.63),
                (dx * 1.2, 0.69 + y1 + 0.02 * i, -0.56), (dx * 0.7, 0.78 + y1 + 0.02 * i, -0.43)]
        ts.append(mecha(path[:len(path) - (i % 2)], 0.11 - 0.008 * (i % 3), 0.034, cc[i % len(cc)], amp=0.035, freq=1.5, fase=i * 1.1, n=16))
    b.cauda = union(*ts, k=0.018)
    return b


def montar_corpo(b, extras=(), com_crina=True):
    s = union(b.torso, b.head, k=0.13)
    s = union(s, b.pernas, k=0.04)
    s = union(s, b.cascos, k=0.012)
    s = union(s, b.orelhas, k=0.03)
    s = union(s, b.orelhas_int, k=0.0, kc=0.006)
    if com_crina:
        s = union(s, b.crina, k=0.025, kc=0.012)
        s = union(s, b.cauda, k=0.03, kc=0.012)
    for e in extras:
        s = union(s, e)
    return s


def olhos_padrao(m, r=0.073, iris="#7B4FB5", pupila="#231436", **kw):
    x, y, z = head_pt(25, 8, -0.03)
    base = kw.pop("base", "#1a1224")
    layers = kw.pop("layers", [(38, iris), (19, pupila)])
    m.olhos(x, y, z, r, base=base, layers=layers, **kw)
    return x, y, z


def estrela(c, R, r, cor, esp=0.02, rot=(0, 0, 0)):
    """Estrela de 5 pontas no plano XY centrado em c (extrusão fina em Z)."""
    pts = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        rad = R if i % 2 == 0 else r
        pts.append((rad * math.cos(ang), rad * math.sin(ang)))
    parts = []
    for i in range(5):
        tip = pts[2 * i]
        parts.append(rounded_cone((0, 0, 0), (tip[0], tip[1], 0), R * 0.30, R * 0.04, cor, soft=0.004))
    s = union(*parts, k=0.0)
    s = intersect(s, rounded_box((0, 0, 0), (R * 1.2, R * 1.2, esp), esp * 0.4, cor))
    return s.rotate(*rot).move(*c)


def _estrela_corpo(torso, az, el, R, cor):
    c = torso_pt(az, el, 0.0)
    st = estrela((0, 0, 0), R, R * 0.47, cor, esp=0.03, rot=(0, az, 0)).move(*c)
    return intersect(st, torso.offset(0.011))


def _painel(pts, esp, cor):
    """Triângulo plano (prisma fino) a partir de 3 pontos 3D."""
    A, B, C = [np.array(p, float) for p in pts]
    n = np.cross(B - A, C - A)
    n /= np.linalg.norm(n)
    cen = (A + B + C) / 3
    hs = [half_space(tuple(n), tuple(cen + n * esp)), half_space(tuple(-n), tuple(cen - n * esp))]
    for P, Q in ((A, B), (B, C), (C, A)):
        e = Q - P
        out = np.cross(e, n)
        if np.dot(out, cen - P) > 0:
            out = -out
        out /= np.linalg.norm(out)
        hs.append(half_space(tuple(out), tuple(P)))
    sh = sphere(tuple(cen), max(np.linalg.norm(q - cen) for q in (A, B, C)) + 0.02, cor)
    for h in hs:
        sh = intersect(sh, h, k=0.004)
    return sh.recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


def _casco_marca(forma, corpo_sdf, t, cor):
    """Marca em relevo fino moldada na superfície do corpo."""
    return intersect(forma, corpo_sdf.offset(t)).recolor(lambda p, c: np.broadcast_to(hexc(cor), c.shape).copy())


# ---------------------------------------------------------------------------
# skins
# ---------------------------------------------------------------------------
ARCO = ["#FF86A9", "#FFB566", "#FFE27A", "#7FD9A8", "#79B8F2", "#B493F0"]


def _skin_classico(m):
    b = partes("#FBF6FA", "#FFE3EC", "#D9C2F0", ARCO, cauda=ARCO[::-1])
    corpo = montar_corpo(b)
    m.corpo(corpo, tris=9500)
    olhos_padrao(m)
    m.peca("chifre", chifre("#FFF1CB", "#F2BB5A"), mat=M_PLASTICO, res=110, tris=2400)
    # estrela dourada no flanco (peça de geometria)
    est = _estrela_corpo(b.torso, 62, -2, 0.1, "#FFC94D")
    m.peca("estrela", est, mat=M_PLASTICO, res=80, tris=600)
    # florzinha ao lado do chifre
    fl = []
    cx, cy, cz = head_pt(38, 55, 0.0)
    for i in range(5):
        a = i * 2 * math.pi / 5
        fl.append(S((cx + 0.026 * math.cos(a), cy + 0.026 * math.sin(a) * 0.9, cz + 0.012), 0.017, "#FF8FB1"))
    fl.append(S((cx, cy, cz + 0.016), 0.015, "#FFE27A"))
    m.peca("flor", union(*fl, k=0.006), mat=M_VINIL, res=64, tris=450)


def _skin_sombrio(m):
    roxos = ["#8A4FD0", "#5A2F92", "#A66BE6", "#6C3CAD", "#C79BF5"]
    b = partes("#4A3F63", "#5E5280", "#17121f", roxos, rosa="#7B4F9F", orelha_int="#8A4FD0")
    # asas de morcego: ossos + membrana em painéis triangulares (peça separada)
    asa_mem, asa_osso = [], []
    for sx in (1, -1):
        sh = np.array((0.19 * sx, 0.44, -0.2))
        wr = np.array((0.38 * sx, 0.72, -0.27))
        tips = [np.array(t) for t in ((0.55 * sx, 0.62, -0.33), (0.52 * sx, 0.45, -0.35), (0.37 * sx, 0.33, -0.31))]
        mem = []
        for a_, b_, c_ in ((sh, wr, tips[0]), (sh, tips[0], tips[1]), (sh, tips[1], tips[2])):
            mem.append(_painel([a_, b_, c_], 0.016, "#5A3A92"))
        mem = union(*mem, k=0.004)
        cadeia = [wr] + tips
        for q0, q1 in zip(cadeia[:-1], cadeia[1:]):
            mid = (q0 + q1) / 2
            fora = mid - sh
            fora = fora / np.linalg.norm(fora)
            raio = np.linalg.norm(q1 - q0) * 0.38
            mem = mem.sub(sphere(tuple(mid + fora * raio * 0.55), raio, "#fff"), k=0.006)
        asa_mem.append(mem)
        asa_osso.append(capsule(tuple(sh), tuple(wr), 0.027, "#2C1D4A", soft=0.01, r2=0.02))
        for t_ in tips:
            asa_osso.append(capsule(tuple(wr), tuple(t_), 0.018, "#2C1D4A", soft=0.01, r2=0.008))
    asa_sdf = union(union(*asa_mem, k=0.004), union(*asa_osso, k=0.006), k=0.006)
    m.corpo(montar_corpo(b), tris=8800)
    m.peca("asas", asa_sdf, mat=M_TECIDO, res=110, tris=2400)
    olhos_padrao(m, iris="#D14BFF", pupila="#2B0A3D", base="#1a0f26")
    m.peca("chifre", chifre("#DDE3EA", "#8E9DB0"), mat=M_PRATA if False else material(metallic=0.5, roughness=0.3), res=110, tris=2400)
    # sobrancelhas sérias
    sobr = []
    for sx in (1, -1):
        a = head_pt(sx * 40, 29, 0.012)
        c = head_pt(sx * 10, 22, 0.012)
        sobr.append(capsule(a, c, 0.017, "#17121f", soft=0.01, r2=0.011))
    m.peca("sobrancelhas", union(*sobr, k=0.01), mat=M_VINIL, res=64, tris=400)
    # lua minguante no peito
    lua = torus((0, 0, 0), 0.052, 0.013, "#D5DDE6", soft=0.004, rot=(90, 0, 0))
    lua = lua.sub(S((0.03, 0.0, 0.0), 0.05, "#fff"), k=0.004)
    m.peca("lua", lua.move(0, 0.4, 0.268), mat=M_PRATA if False else material(metallic=0.6, roughness=0.3), res=72, tris=400)


def _skin_princesa(m):
    rosa = ["#FF7FB0", "#FFB6D2", "#FF9EC6", "#FFD6E7", "#F46FA6"]
    b = partes("#FFD5E5", "#FFF0F6", "#F2A3C3", rosa, rosa="#FF8FB8", franja=False)
    m.corpo(montar_corpo(b), tris=9500)
    olhos_padrao(m, iris="#A24BC2", pupila="#331545")
    m.peca("chifre", chifre("#FFF2C8", "#F4C245"), mat=M_PLASTICO, res=110, tris=2400)
    ouro = "#FFD45E"
    # tiara dourada: aro sobre a cabeça, picos e gemas
    aro = torus((0, 0.0, 0.0), 0.185, 0.027, ouro, soft=0.008).rotate(-22, 0, 0).move(0, 0.89, 0.035)
    picos = []
    for az in (-80, -55, 55, 80):
        x, y, z = head_pt(az, 46, 0.012)
        picos.append(rounded_cone((x, y + 0.005, z), (x * 1.04, y + 0.095, z - 0.004), 0.028, 0.006, ouro, soft=0.006))
        picos.append(S((x * 1.04, y + 0.105, z - 0.004), 0.017, "#FFF3C4"))
    tiara = union(aro, *picos, k=0.01)
    m.peca("tiara", tiara, mat=M_OURO, res=110, tris=1300)
    gem = []
    for az in (-80, -55, 55, 80):
        pass
    ex, ey, ez = head_pt(-22, 52, 0.02)
    gem.append(S((ex, ey + 0.012, ez), 0.022, "#FF4F8B"))
    ex, ey, ez = head_pt(22, 52, 0.02)
    gem.append(S((ex, ey + 0.012, ez), 0.022, "#6FD3FF"))
    m.peca("tiara_gemas", union(*gem, k=0.0), mat=M_VIDRO, res=60, tris=300)
    # laço grande no pescoço + colar de pérolas
    lacos = union(ellipsoid((0.075, 0.0, 0.0), (0.075, 0.052, 0.03), "#E8457F", soft=0.02, rot=(0, 0, 22)),
                  ellipsoid((-0.075, 0.0, 0.0), (0.075, 0.052, 0.03), "#E8457F", soft=0.02, rot=(0, 0, -22)), k=0.015)
    laco = union(lacos, S((0, 0, 0.004), 0.032, "#C42A62"), k=0.012).move(0, 0.455, 0.285)
    m.peca("laco", laco, mat=M_TECIDO, res=88, tris=1100)
    perolas = [S(torso_pt(a, 24, 0.0), 0.017, "#FFFFFF") for a in np.linspace(-52, 52, 9)]
    m.peca("colar", union(*perolas, k=0.0), mat=material(roughness=0.2, metallic=0.1), res=64, tris=700)
    # laço na cauda
    lc = union(ellipsoid((0.06, 0, 0), (0.06, 0.042, 0.025), "#E8457F", soft=0.02, rot=(0, 0, 22)),
               ellipsoid((-0.06, 0, 0), (0.06, 0.042, 0.025), "#E8457F", soft=0.02, rot=(0, 0, -22)),
               S((0, 0, 0.003), 0.026, "#C42A62"), k=0.012).rotate(0, 90, 0).move(0.0, 0.3, -0.34)
    m.peca("laco_cauda", lc, mat=M_TECIDO, res=80, tris=700)


def _skin_cosmico(m):
    cor = ["#7C5CFF", "#2CC7DA", "#B699FF", "#56D6E6", "#8F6CFF"]
    b = partes("#2E3C9E", "#4656BA", "#0F1457", cor, rosa="#6B7BDB", orelha_int="#7C5CFF")
    corpo = montar_corpo(b)
    m.corpo(corpo, tris=9500)
    olhos_padrao(m, iris="#6FE3F2", pupila="#0B1B4A", base="#0c1030")
    m.peca("chifre", chifre("#E6D8FF", "#2CC7DA"), mat=M_PLASTICO, res=110, tris=2400)
    am = "#FFE066"
    est = [_estrela_corpo(b.torso, 62, 2, 0.1, am), _estrela_corpo(b.torso, -70, -8, 0.075, am),
           _estrela_corpo(b.torso, -12, -12, 0.06, am), _estrela_corpo(b.torso, 125, 0, 0.07, am)]
    m.peca("estrelas", union(*est, k=0.0), mat=M_PLASTICO, res=100, tris=1800)
    cx, cy, cz = head_pt(-55, 42, 0.0)
    m.peca("estrela_testa", intersect(estrela((0, 0, 0), 0.045, 0.021, am, esp=0.03, rot=(0, -55, 0)).move(cx, cy, cz), b.head.offset(0.012)),
           mat=M_PLASTICO, res=72, tris=400)
    pts = union(*[S(head_pt(a, e, 0.01), 0.008, "#BFF4FF") for a, e in ((58, 30), (-62, 14), (70, -2))], k=0.0)
    m.peca("brilhos", pts, mat=M_PLASTICO, res=64, tris=250)


def _skin_dourado(m):
    ouro = ["#F5B731", "#FFD866", "#E8A21C", "#FFE79A", "#F5B731"]
    b = partes("#F8CD55", "#FFE5A0", "#C98411", ouro, rosa="#FFA45E", orelha_int="#E8A21C", franja=False)
    m.corpo(montar_corpo(b), tris=9500)
    olhos_padrao(m, iris="#8A5412", pupila="#2E1A05", base="#2a1805")
    # chifre de cristal hexagonal (prisma afunilado) + colar de ouro
    prisma = None
    for ang in (0, 60, 120):
        sl = rounded_box((0, 0.2, 0), (0.088, 0.3, 1.0), 0.004, "#BDEFF6", rot=(0, ang, 0))
        prisma = sl if prisma is None else intersect(prisma, sl, k=0.0)
    ponta = rounded_cone((0, -0.03, 0), (0, 0.46, 0), 0.14, 0.004, "#BDEFF6", soft=0.004)
    cris = intersect(prisma, ponta, k=0.0).rotate(HORN_TILT, 0, 0).move(*HORN_BASE)
    cris = cris.recolor(lambda p, c: np.where((p[:, 1:2] * 0 + 1) > 0, vgrad(0.88, "#6FCFE2", 1.25, "#DDF8FF")(p), c))
    m.peca("chifre", cris, mat=material(alpha=1.0, metallic=0.15, roughness=0.15), res=110, tris=2000)
    base_h = torus((0, 0, 0), 0.062, 0.021, "#E0A21F", soft=0.006).rotate(HORN_TILT, 0, 0).move(*HORN_BASE)
    m.peca("chifre_base", base_h, mat=M_OURO, res=80, tris=400)
    # coroa
    aro = torus((0, 0, 0), 0.185, 0.028, "#FFC24A", soft=0.008).rotate(-22, 0, 0).move(0, 0.875, 0.035)
    picos = []
    for az, cor_g in ((-80, "#3FA866"), (-55, "#E53B3B"), (55, "#3FA866"), (80, "#E53B3B")):
        x, y, z = head_pt(az, 46, 0.012)
        picos.append(rounded_cone((x, y - 0.01, z), (x * 1.04, y + 0.085, z - 0.004), 0.027, 0.006, "#FFC24A", soft=0.006))
        picos.append(S((x * 1.04, y + 0.092, z - 0.004), 0.016, cor_g))
    m.peca("coroa", union(aro, *picos, k=0.01), mat=M_OURO, res=110, tris=1300)
    # medalhão no peito
    med = union(rounded_cylinder((0, 0, 0), 0.07, 0.016, 0.007, "#FFE27A", rot=(90, 0, 0)),
                rounded_cylinder((0, 0, 0.012), 0.047, 0.012, 0.005, "#E8921C", rot=(90, 0, 0)), k=0.003).move(0, 0.4, 0.27)
    m.peca("medalhao", med, mat=M_OURO, res=72, tris=500)
    corr = torus((0, 0.0, 0.0), 0.2, 0.008, "#E0A21F", soft=0.004, rot=(-8, 0, 0)).move(0, 0.47, -0.02)
    m.peca("corrente", corr, mat=M_OURO, res=96, tris=500)
    # pilha de moedas ao lado do casco
    mo = union(rounded_cylinder((0.36, 0.022, 0.14), 0.07, 0.022, 0.009, "#FFE27A"),
               rounded_cylinder((0.36, 0.066, 0.14), 0.07, 0.022, 0.009, "#F2B93A", rot=(0, 20, 0)),
               rounded_cylinder((0.36, 0.11, 0.14), 0.07, 0.022, 0.009, "#FFE27A", rot=(0, 45, 0)),
               rounded_cylinder((0.46, 0.05, 0.05), 0.07, 0.022, 0.009, "#F2B93A", rot=(75, 20, 0)), k=0.0)
    m.peca("moedas", mo, mat=M_OURO, res=90, tris=1000)


SKINS = [
    {"id": "classico", "nome": "Unicórnio Arco-íris",
     "descricao": "Cada centavo poupado vira um arco-íris.", "personalidade": "fofo", "build": _skin_classico},
    {"id": "sombrio", "nome": "Unicórnio Sombrio",
     "descricao": "Assombra as suas compras por impulso.", "personalidade": "sombrio", "build": _skin_sombrio},
    {"id": "princesa", "nome": "Unicórnio Princesa",
     "descricao": "Realeza que sabe o preço de cada joia.", "personalidade": "nobre", "build": _skin_princesa},
    {"id": "cosmico", "nome": "Unicórnio Cósmico",
     "descricao": "Sonha com uma reserva de emergência estelar.", "personalidade": "sonhador", "build": _skin_cosmico},
    {"id": "dourado", "nome": "Unicórnio de Ouro",
     "descricao": "Raro, rico e investindo em cristais.", "personalidade": "rico", "build": _skin_dourado},
]
