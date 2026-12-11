"""Espécie Dragão (motor SDF): dragãozinho filhote de RPG.

Estilo vinil: cabeça grande fundida ao corpo, chifres curvos, placas de barriga em geometria,
asas membranosas moldadas (ossos + membrana com borda recortada), cauda que afina e espinhos no dorso.
"""
import math

import numpy as np

from sdf3d import (M_OURO, M_VIDRO, M_VINIL, M_TECIDO, Shape, capsule, curve_tube, ellipsoid, hexc, intersect, material,
                   half_space, rounded_box, rounded_cone, rounded_cylinder, sphere, torus, union)

ESPECIE = {"id": "dragao", "nome": "Dragão"}
USA_SDF = True

HEAD_C = np.array([0.0, 0.62, 0.06])
HEAD_R = np.array([0.31, 0.27, 0.285])
TORSO_C = np.array([0.0, 0.27, -0.01])
TORSO_R = np.array([0.25, 0.235, 0.25])
TINTA = "#1b1620"


def head_pt(az, el, off=0.0):
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    return tuple(HEAD_C + (HEAD_R + off) * d)


def bez(p0, p1, p2, t):
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


def S(*a, **k):
    return sphere(*a, **k)


# ---------------------------------------------------------------------------
# polígono 2D extrudado (membrana da asa)
# ---------------------------------------------------------------------------
class Poly2D(Shape):
    """Polígono no plano XY (local) com espessura em Z; borda arredondada."""

    def __init__(self, pts, half_t, rr, color, soft=0.01):
        self.P = np.array(pts, np.float32)
        self.h, self.rr, self.color, self.soft = half_t, rr, color, soft

    def ev(self, p, col=True):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        P = self.P
        n = len(P)
        d = np.full(len(p), 1e9, np.float32)
        s = np.ones(len(p), np.float32)
        j = n - 1
        for i in range(n):
            e = P[j] - P[i]
            w = np.stack([x - P[i][0], y - P[i][1]], 1)
            t = np.clip((w @ e) / max(float(e @ e), 1e-9), 0, 1)
            b = w - t[:, None] * e
            d = np.minimum(d, np.einsum("ij,ij->i", b, b))
            c1 = y >= P[i][1]
            c2 = y < P[j][1]
            c3 = e[0] * w[:, 1] > e[1] * w[:, 0]
            flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
            s = np.where(flip, -s, s)
            j = i
        d2 = s * np.sqrt(d)
        wx, wy = d2, np.abs(z) - self.h
        dd = np.minimum(np.maximum(wx, wy), 0) + np.sqrt(np.maximum(wx, 0) ** 2 + np.maximum(wy, 0) ** 2) - self.rr
        c = None
        if col:
            c = np.broadcast_to(hexc(self.color), (len(p), 3)).copy() if not callable(self.color) else self.color(p)
        return dd, c

    def bounds(self):
        lo = np.array([self.P[:, 0].min(), self.P[:, 1].min(), -self.h - self.rr], np.float32) - 0.01
        hi = np.array([self.P[:, 0].max(), self.P[:, 1].max(), self.h + self.rr], np.float32) + 0.01
        return lo, hi


def asa_local(tips, wrist, raiz, mem, osso, esp_osso=0.014, sag=0.35, garra=None, espessura=0.006):
    """Asa no plano XY local (ombro na origem, +x para fora, +y para cima)."""
    tips = [np.array(t, float) for t in tips]
    wr = np.array(wrist, float)
    rz = np.array(raiz, float)
    pts = [np.zeros(2), wr]
    pts.append(tips[0])
    seq = tips + [rz]
    for a, b in zip(seq[:-1], seq[1:]):
        mid = (a + b) / 2
        ctrl = mid + (wr - mid) * sag
        for t in (0.25, 0.5, 0.75):
            pts.append(bez(a, ctrl, b, t) if False else (1 - t) ** 2 * a + 2 * (1 - t) * t * ctrl + t ** 2 * b)
        pts.append(b)
    pts.pop()  # último = raiz, adiciona de novo abaixo
    pts.append(rz)
    poly = [tuple(p) for p in pts]
    membrana = Poly2D(poly, espessura, 0.004, mem)
    ossos = [capsule((0, 0, 0), (wr[0], wr[1], 0), esp_osso * 1.25, osso, soft=0.01, r2=esp_osso)]
    for t in tips:
        ossos.append(capsule((wr[0], wr[1], 0), (t[0], t[1], 0), esp_osso, osso, soft=0.01, r2=esp_osso * 0.35))
    ossos.append(capsule((0, 0, 0), (rz[0], rz[1], 0), esp_osso * 0.9, osso, soft=0.01, r2=esp_osso * 0.6))
    return union(membrana, *ossos, k=0.006)


def posiciona_asa(asa, ombro, rot):
    return asa.rotate(*rot).move(*ombro)


# ---------------------------------------------------------------------------
# paleta e corpo
# ---------------------------------------------------------------------------
def pal(corpo, barriga, asa_osso, asa_mem, chifre, espinho, **kw):
    d = dict(corpo=corpo, barriga=barriga, osso=asa_osso, mem=asa_mem, chifre=chifre, espinho=espinho,
             garra="#F4EBD3", rosa="#FF9AA2", nariz="#2a1a22", boca="#5b2a33", iris="#F2A33A", brilho=None)
    d.update(kw)
    return d


def espinho(base, direc, h, r, cor):
    direc = np.array(direc, float)
    direc = direc / np.linalg.norm(direc)
    b = np.array(base, float)
    return rounded_cone(tuple(b), tuple(b + direc * h), r, r * 0.12, cor, soft=0.02)


def cauda_pts():
    return (0.0, 0.19, -0.2), (0.12, 0.05, -0.62), (0.42, 0.11, -0.32)


def corpo_base(P, horn=1.0, bochechas=True, mostrar_plates=True, tail_tip=True, espinhos=True):
    cor = P["corpo"]
    bar = P["barriga"]
    torso = ellipsoid(TORSO_C, TORSO_R, cor, soft=0.1)
    head = ellipsoid(HEAD_C, HEAD_R, cor, soft=0.1)
    s = union(torso, head, k=0.13)
    # focinho curto e arredondado
    focinho = ellipsoid((0, 0.545, 0.285), (0.135, 0.092, 0.115), cor, soft=0.05)
    s = union(s, focinho, k=0.06)
    # bochechas
    if bochechas:
        for sx in (1, -1):
            cx, cy, cz = head_pt(sx * 54, -9, -0.014)
            s = union(s, ellipsoid((cx, cy, cz), (0.06, 0.052, 0.05), cor, soft=0.05, rot=(0, sx * 40, 0)), k=0.05)
            s = s.tint(S(head_pt(sx * 58, -10, 0.0), 0.056, P["rosa"]), P["rosa"], soft=0.03, amount=0.85)
    # sulco do sorriso e narinas
    # coxas, pés
    for sx in (1, -1):
        s = union(s, ellipsoid((0.17 * sx, 0.14, 0.01), (0.1, 0.115, 0.14), cor, soft=0.05), k=0.05)
        pe = ellipsoid((0.13 * sx, 0.036, 0.085), (0.09, 0.048, 0.12), bar, soft=0.03)
        for dx in (-0.045, 0.0, 0.045):
            pe = union(pe, rounded_cone((0.13 * sx + dx * 0.8, 0.034, 0.17 - abs(dx) * 0.6),
                                        (0.13 * sx + dx * 1.15, 0.03, 0.222 - abs(dx) * 0.9), 0.027, 0.017, P["garra"], soft=0.01), k=0.012)
        s = union(s, pe, k=0.03)
        # bracinhos
        bra = capsule((0.205 * sx, 0.36, 0.10), (0.27 * sx, 0.27, 0.21), 0.052, cor, soft=0.04, r2=0.043)
        mao = ellipsoid((0.275 * sx, 0.255, 0.225), (0.05, 0.045, 0.05), cor, soft=0.03)
        s = union(s, bra, mao, k=0.04)
        for dx in (-0.025, 0.0, 0.025):
            s = union(s, rounded_cone((0.275 * sx + dx * 0.9, 0.255, 0.255), (0.275 * sx + dx * 1.2, 0.248, 0.29), 0.016, 0.008, P["garra"], soft=0.008), k=0.01)
        # orelhas/barbatanas
        ex, ey, ez = head_pt(sx * 92, 6, -0.015)
        s = union(s, ellipsoid((ex, ey, ez), (0.025, 0.065, 0.055), P["osso"], soft=0.03, rot=(0, 0, sx * -12)), k=0.03)
        # chifres curvos para trás
        b0 = np.array(head_pt(sx * 47, 51, -0.03))
        c1 = b0 + np.array([0.045 * sx * horn, 0.12 * horn, 0.0])
        c2 = b0 + np.array([0.085 * sx * horn, 0.195 * horn, -0.115 * horn])
        s = union(s, curve_tube(tuple(b0), tuple(c1), tuple(c2), 0.042, 0.007, P["chifre"], soft=0.03, n=9), k=0.03)
    # placas da barriga (geometria, bordas marcadas)
    if mostrar_plates:
        s = s.tint(ellipsoid((0, 0.22, 0.14), (0.16, 0.23, 0.2), bar), bar, soft=0.05, amount=0.6)
        placas = []
        casco = ellipsoid(TORSO_C, TORSO_R, bar, soft=0.1).offset(0.017)
        frente = intersect(ellipsoid((0, 0.255, 0.0), (0.158, 0.5, 0.6), bar), half_space((0, 0, -1), (0, 0, 0.03)), k=0.01)
        for y in np.linspace(0.40, 0.125, 5):
            faixa = rounded_cylinder((0, y, 0), 0.7, 0.0265, 0.012, bar)
            placas.append(intersect(intersect(casco, faixa, k=0.008), frente, k=0.015))
        s = union(s, *placas, k=0.004)
    # cauda que afina, curvando para o lado
    p0, p1, p2 = cauda_pts()
    pts = [bez(p0, p1, p2, t) for t in np.linspace(0, 1, 11)]
    rad = [0.105 * (1 - t) ** 1.2 + 0.016 for t in np.linspace(0, 1, 11)]
    from sdf3d import tube
    cauda = tube([tuple(p) for p in pts], rad, cor, soft=0.04)
    s = union(s, cauda, k=0.06)
    if tail_tip:
        tg = np.array(p2) - np.array(p1)
        ang = math.degrees(math.atan2(tg[0], tg[2]))
        c = np.array(p2) + tg / np.linalg.norm(tg) * 0.045
        s = union(s, ellipsoid(tuple(c), (0.052, 0.02, 0.072), P["espinho"], soft=0.03, rot=(0, ang, 0)), k=0.03)
    if espinhos:
        sp = []
        for y, z, h, r in ((0.775, -0.215, 0.085, 0.036), (0.585, -0.255, 0.085, 0.04), (0.42, -0.262, 0.08, 0.038), (0.27, -0.262, 0.07, 0.034)):
            sp.append(espinho((0, y, z), (0, 0.55, -0.85), h, r, P["espinho"]))
        for t, h in ((0.2, 0.065), (0.38, 0.06), (0.56, 0.052), (0.74, 0.044)):
            bp = bez(p0, p1, p2, t)
            rr = 0.105 * (1 - t) ** 1.2 + 0.016
            sp.append(espinho(tuple(bp + np.array([0, rr * 0.5, 0])), (0, 1, -0.1), h, rr * 0.55, P["espinho"]))
        s = union(s, *sp, k=0.02)
    return s


def rosto(corpo, P, sorriso=True):
    if sorriso:
        pts = [(-0.085, 0.535, 0.378), (0.0, 0.505, 0.405), (0.085, 0.535, 0.378)]
        corpo = corpo.sub(curve_tube(pts[0], pts[1], pts[2], 0.0055, 0.0055, "#fff", soft=0.004), k=0.004, inside=P["boca"])
    for sx in (1, -1):
        corpo = corpo.tint(S((0.05 * sx, 0.575, 0.392), 0.013, P["nariz"]), P["nariz"], soft=0.008)
    return corpo


def olhos(m, P, r=0.064, squash=1.0, look_y=0.0):
    x, y, z = head_pt(27, 13, -0.034)
    kw = dict(layers=[(11, "#0f0c12"), (30, P["iris"])], base="#171219", squash=squash,
              highlights=((-0.3, 0.32, 0.2), (0.27, -0.3, 0.09)))
    m.olhos(x, y, z, r, diverge=0.08, **kw)


def asas(m, P, tips, wrist, raiz, ombro=(0.15, 0.43, -0.17), rot=(0, 35, 8), sag=0.35, nome="asas", espessura=0.006,
         esp_osso=0.014, mem=None):
    w = asa_local(tips, wrist, raiz, mem or P["mem"], P["osso"], sag=sag, espessura=espessura, esp_osso=esp_osso)
    w = posiciona_asa(w, ombro, rot)
    # mantém as duas asas separadas: a asa esquerda é a espelhada
    m.peca(nome, w.mirror_x(), mat=M_VINIL, res=120, tris=3200)


ASA_PEQ = dict(tips=[(0.19, 0.37), (0.37, 0.26), (0.39, 0.03)], wrist=(0.18, 0.17), raiz=(0.02, -0.17), esp_osso=0.017)
ASA_GRANDE = dict(tips=[(0.11, 0.44), (0.32, 0.37), (0.47, 0.15), (0.38, -0.08)], wrist=(0.19, 0.18), raiz=(0.03, -0.2), sag=0.42)


def _padrao(m, P, horn=1.0, asa=None, sorriso=True, **kw):
    corpo = corpo_base(P, horn=horn, **kw)
    corpo = rosto(corpo, P, sorriso)
    return corpo


# ---------------------------------------------------------------------------
# skins
# ---------------------------------------------------------------------------
VERDE = pal("#6FCB7A", "#F4E7B0", "#2E8A52", "#4DB86F", "#F6E8BE", "#3F9E5F")


def _skin_classico(m):
    P = VERDE
    m.corpo(_padrao(m, P), tris=9000)
    olhos(m, P)
    asas(m, P, **ASA_PEQ)


def _skin_fogo(m):
    P = pal("#EE5B3C", "#FFC76A", "#A8261E", "#F2762F", "#FFD98A", "#F59A2C", iris="#FFD23C")
    m.corpo(_padrao(m, P, horn=1.12), tris=9000)
    olhos(m, P, squash=0.9)
    asas(m, P, **ASA_PEQ)
    # sobrancelhas bravas
    sobr = []
    for sx in (1, -1):
        a = head_pt(sx * 44, 33, 0.012)
        c = head_pt(sx * 12, 25, 0.012)
        sobr.append(capsule(a, c, 0.021, "#5b1a14", soft=0.01, r2=0.013))
    m.peca("sobrancelhas", union(*sobr, k=0.01), mat=M_VINIL, res=64, tris=400)
    # chama na ponta da cauda
    p0, p1, p2 = cauda_pts()
    base = np.array(p2) + np.array([0.0, 0.03, 0.0])
    ch = union(
        rounded_cone(tuple(base), tuple(base + (0, 0.20, 0)), 0.065, 0.004, "#FF7A1F", soft=0.03),
        rounded_cone(tuple(base + (0.035, 0, 0.01)), tuple(base + (0.07, 0.13, 0.0)), 0.04, 0.004, "#FF9A2A", soft=0.03),
        rounded_cone(tuple(base + (-0.035, 0, -0.005)), tuple(base + (-0.06, 0.12, -0.01)), 0.038, 0.004, "#FF9A2A", soft=0.03),
        rounded_cone(tuple(base + (0, -0.005, 0.01)), tuple(base + (0.005, 0.12, 0.01)), 0.038, 0.004, "#FFD84A", soft=0.03), k=0.02)
    m.peca("chama", ch, mat=material(roughness=0.4, emissive="#FF7A1F"), res=72, tris=800)
    # fumacinhas nas narinas
    fum = []
    for sx in (1, -1):
        fum.append(S((0.05 * sx, 0.603, 0.425), 0.014, "#B9B2B2"))
        fum.append(S((0.065 * sx, 0.632, 0.452), 0.02, "#CFC9C9"))
    m.peca("fumaca", union(*fum, k=0.0), mat=material(alpha=0.8, roughness=0.9), res=64, tris=300)


def _cristal(base, direc, h, r, cor="#CFF3FF"):
    direc = np.array(direc, float)
    direc /= np.linalg.norm(direc)
    b = np.array(base, float)
    return rounded_cone(tuple(b), tuple(b + direc * h), r, r * 0.25, cor, soft=0.006)


def _skin_gelo(m):
    P = pal("#8DCFF0", "#F1FAFF", "#3F8FC8", "#7FC4EC", "#FFFFFF", "#CFF3FF", iris="#3FA9F5")
    corpo = _padrao(m, P)
    m.corpo(corpo, tris=9000)
    olhos(m, P)
    asas(m, P, **ASA_PEQ)
    cr = []
    top = np.array(head_pt(0, 70, -0.02))
    cr.append(_cristal(top, (0, 1, 0.1), 0.15, 0.033))
    cr.append(_cristal(top + (-0.05, -0.01, -0.02), (-0.5, 1, -0.1), 0.11, 0.026))
    cr.append(_cristal(top + (0.05, -0.01, -0.02), (0.5, 1, -0.1), 0.11, 0.026))
    for y, z, h in ((0.55, -0.25, 0.1), (0.38, -0.265, 0.09)):
        cr.append(_cristal((0, y, z), (0, 0.5, -0.9), h * 1.4, 0.03))
    p0, p1, p2 = cauda_pts()
    cr.append(_cristal(tuple(np.array(p2) + (0, 0.01, 0)), (0.2, 1, 0), 0.17, 0.04))
    cr.append(_cristal(tuple(np.array(p2) + (0.02, 0.0, 0.0)), (0.9, 0.8, 0.3), 0.11, 0.028))
    m.peca("cristais", union(*cr, k=0.008), mat=material(alpha=0.82, roughness=0.12, metallic=0.1), res=96, tris=1600)
    fl = []
    for sx in (1, -1):
        fl.append(S((0.31 * sx, 0.035, 0.30), 0.03, "#FFFFFF"))
        fl.append(S((0.36 * sx, 0.03, 0.22), 0.02, "#FFFFFF"))
    m.peca("neve", union(*fl, k=0.0), mat=M_VINIL, res=48, tris=300)


def _skin_tesouro(m):
    P = pal("#F2BF3A", "#FFF0B5", "#B8741A", "#F0B84A", "#FFF6DC", "#D18A1E", iris="#B8541C")
    m.corpo(_padrao(m, P, horn=0.95), tris=9000)
    olhos(m, P)
    asas(m, P, **ASA_PEQ)
    # coroa moldada entre os chifres
    ang = (-14, 0, 0)
    cc = (0, 0.875, 0.055)
    base = rounded_cylinder(cc, 0.095, 0.034, 0.012, "#E2B33C", soft=0.01, rot=ang)
    forro = rounded_cylinder((0, 0.905, 0.055), 0.088, 0.02, 0.01, "#B8232F", soft=0.01, rot=ang)
    pts = []
    for k in range(5):
        a = math.radians(72 * k)
        px, pz = 0.088 * math.sin(a), 0.088 * math.cos(a)
        pts.append(rounded_cone((px, 0.895, 0.055 + pz), (px * 1.05, 0.975, 0.055 + pz * 1.05), 0.022, 0.009, "#E2B33C", soft=0.008))
    coroa = union(base, *pts, k=0.01).rotate(-14, 0, 0, pivot=cc)
    m.peca("coroa", coroa, mat=M_OURO, res=96, tris=1300)
    m.peca("coroa_forro", forro, mat=M_TECIDO, res=60, tris=300)
    gem = union(S((0, 0.89, 0.15), 0.021, "#3B6FE0"), S((0.06, 0.885, 0.125), 0.014, "#D63A4E"), S((-0.06, 0.885, 0.125), 0.014, "#3FBF7A"), k=0.0)
    m.peca("gemas", gem.rotate(-14, 0, 0, pivot=cc), mat=material(roughness=0.1), res=60, tris=300)
    # pilha de moedas e lingote embaixo (negativo em y: o export reposiciona os pés em y=0)
    base_p = ellipsoid((0, -0.1, 0.02), (0.43, 0.1, 0.39), "#A8731A", soft=0.05)
    moedas = [base_p]
    for rr, y, tl, n, off in ((0.40, 0.0, 14, 10, 0.0), (0.27, 0.035, 9, 7, 0.4)):
        for i in range(n):
            a = 2 * math.pi * (i + off) / n
            x, z = rr * math.sin(a), 0.02 + rr * 0.92 * math.cos(a)
            moedas.append(rounded_cylinder((x, y + 0.006 * (i % 2), z), 0.092, 0.026, 0.01, "#F7CF52" if i % 2 else "#EBB93A", soft=0.004,
                                           rot=(tl * math.cos(a), 0, -tl * math.sin(a))))
    m.peca("moedas", union(*moedas, k=0.004), mat=M_OURO, res=120, tris=3000)
    # moeda em pé ao lado
    m.peca("moeda_em_pe", rounded_cylinder((0.36, 0.075, 0.2), 0.095, 0.02, 0.007, "#FFD65A", rot=(80, 24, 0)), mat=M_OURO, res=64, tris=400)


def _skin_sombrio(m):
    P = pal("#5B3A86", "#9877C4", "#2A1640", "#3B2160", "#D9CCE8", "#B58BFF", iris="#FFD84A", rosa="#8E5AB5")
    m.corpo(_padrao(m, P, horn=1.2, bochechas=True), tris=9000)
    olhos(m, P, r=0.066, squash=0.88)
    asas(m, P, mem="#43276E", **{**ASA_GRANDE, "esp_osso": 0.02})
    # chifres extras pontudos e sobrancelhas
    ex = []
    for sx in (1, -1):
        a = head_pt(sx * 80, 26, -0.02)
        ex.append(rounded_cone(a, tuple(np.array(a) + (0.1 * sx, 0.07, -0.05)), 0.03, 0.005, "#D9CCE8", soft=0.01))
        a = head_pt(sx * 44, 34, 0.012)
        c = head_pt(sx * 12, 26, 0.012)
        ex.append(capsule(a, c, 0.021, "#1c0f2b", soft=0.01, r2=0.013))
    m.peca("extras", union(*ex, k=0.01), mat=M_VINIL, res=72, tris=700)
    p0, p1, p2 = cauda_pts()
    orb = S(tuple(np.array(p2) + (0.04, 0.035, 0.03)), 0.045, "#B58BFF")
    m.peca("orbe", orb, mat=material(roughness=0.15, emissive="#9D6BFF"), res=48, tris=300)


SKINS = [
    {"id": "classico", "nome": "Dragão Verde", "descricao": "Cospe fogo só em quem esquece de anotar o gasto.",
     "personalidade": "fofo", "build": _skin_classico},
    {"id": "fogo", "nome": "Dragão de Fogo", "descricao": "Queima a fatura inteira antes que ela queime você.",
     "personalidade": "bravo", "build": _skin_fogo},
    {"id": "gelo", "nome": "Dragão de Gelo", "descricao": "Mantém a calma e congela gastos supérfluos.",
     "personalidade": "calmo", "build": _skin_gelo},
    {"id": "tesouro", "nome": "Dragão do Tesouro", "descricao": "Guardião do cofre: cada moeda tem dono.",
     "personalidade": "nobre", "build": _skin_tesouro},
    {"id": "sombrio", "nome": "Dragão Sombrio", "descricao": "Vigia suas dívidas na escuridão.",
     "personalidade": "sombrio", "build": _skin_sombrio},
]
