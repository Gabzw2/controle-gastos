#!/usr/bin/env python3
"""Base de corpo "épica" do Unicórnio (montaria / pet de RPG de ação), usada por `unicornio.py` em todas as skins.

Não roda sozinho: `unicornio.construir()` chama `corpo_epico()` passando o próprio módulo (`U`) para compartilhar paleta
(ROW), helpers (tubo, casco, uv_toon...) e o exportador. Proporção chibi heroica de quadrúpede: peito estufado,
pescoço arqueado, cabeça estilizada de focinho longo e elegante inclinada para baixo, olhos grandes e intensos,
chifre espiralado longo, crina e cauda em mechas esvoaçantes (camadas de luz e sombra), patas curtas e firmes
com cascos definidos, armadura leve (testeira + peitoral + gorjal) quando a skin pede.

Coordenadas glTF (x direita, y cima, z frente), antes da normalização para altura 1.
Âncoras exportadas em ANC (cabeça, chifre, peito, "mão" flutuante) para os acessórios das skins.
"""
import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

U = None
ANC = {}

# ---- quadro da cabeça: eixo D (para o focinho, inclinado para baixo), UP (topo do crânio), X (lado)
K = 1.28  # escala da cabeça (cabeça grande: proporção chibi heroica)
HC = Vector((0.0, 0.715, 0.300))
D = Vector((0.0, -0.55, 0.835)).normalized()
UP = Vector((0.0, D.z, -D.y))
X = Vector((1.0, 0.0, 0.0))


def hp(s, h=0.0, w=0.0):
    return HC + (D * s + UP * h + X * w) * K


def iniciar(mod):
    global U
    U = mod


# ------------------------------------------------------------------ utilitários de projeção
def raio(bvh, origem, direcao, folga=0.0):
    """Projeta (origem, direcao) em coordenadas glTF sobre o bvh. Devolve (ponto, normal) ou (None, None)."""
    o = U.V(tuple(origem))
    d = U.V(tuple(direcao)).normalized()
    hit = bvh.ray_cast(o, d)
    if hit[0] is None:
        return None, None
    n = U.G(hit[1]).normalized()
    return U.G(hit[0]) + n * folga, n


def rede(nome, bvh, fn, nu, nv, linhas, folga=0.01, esp=0.012, bevel_=0.003, plano=False):
    """Placa que segue a superfície: fn(u,v) -> (origem, direcao, folga_extra). Solidify + bevel."""
    bm = bmesh.new()
    g = []
    for i in range(nu + 1):
        col = []
        for j in range(nv + 1):
            o, d, extra = fn(i / nu, j / nv)
            p, n = raio(bvh, o, d, folga + extra)
            if p is None:
                p = Vector(o) + Vector(d) * 0.2
            col.append(bm.verts.new(U.V(tuple(p))))
        g.append(col)
    for i in range(nu):
        for j in range(nv):
            try:
                f = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
                f.material_index = linhas[0] if isinstance(linhas, (list, tuple)) else linhas
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    ob = U.objeto(nome, bm)
    U.solidify(ob, esp)
    if bevel_:
        U.bevel(ob, bevel_)
    U.aplicar(ob)
    return ob


def decal_local(nome, bvh, ctr, ex, ey, n, pts, linha, folga=0.004):
    """Decalque 2D no quadro local (ex,ey) de um ponto da superfície; pts = contorno (a,b)."""
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    bm = bmesh.new()

    def pv(a, b):
        p, _ = raio(bvh, ctr + ex * a + ey * b + n * 0.25, -n, folga)
        if p is None:
            p = ctr + ex * a + ey * b
        return bm.verts.new(U.V(tuple(p)))
    c = pv(cx, cy)
    r1 = [pv(U.lerp(cx, a, 0.5), U.lerp(cy, b, 0.5)) for a, b in pts]
    r2 = [pv(a, b) for a, b in pts]
    k = len(pts)
    for i in range(k):
        j = (i + 1) % k
        for fv in ((c, r1[i], r1[j]), (r1[i], r2[i], r2[j], r1[j])):
            try:
                f = bm.faces.new(fv)
                f.material_index = linha
            except ValueError:
                pass
    return U.objeto(nome, bm)


def trilha_local(nome, bvh, ctr, ex, ey, n, pts, esp, linha, folga=0.005, afina=True):
    bm = bmesh.new()
    L, Rr = [], []
    m = len(pts)
    for i, (a, b) in enumerate(pts):
        p0 = pts[max(i - 1, 0)]
        p1 = pts[min(i + 1, m - 1)]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        t = i / (m - 1)
        w = esp * 0.5 * ((1.0 - 0.75 * abs(2 * t - 1) ** 1.5) if afina else 1.0)
        res = []
        for sg in (1, -1):
            p, _ = raio(bvh, ctr + ex * (a + nx * w * sg) + ey * (b + ny * w * sg) + n * 0.25, -n, folga)
            if p is None:
                p = ctr + ex * a + ey * b
            res.append(bm.verts.new(U.V(tuple(p))))
        L.append(res[0])
        Rr.append(res[1])
    for i in range(m - 1):
        f = bm.faces.new((L[i], Rr[i], Rr[i + 1], L[i + 1]))
        f.material_index = linha
    return U.objeto(nome, bm)


def bvh_mal(*obs):
    return U.bvh_de(*obs)


# ------------------------------------------------------------------ mechas (crina / cauda)
def curva(ctl, n, onda=0.0, fase=0.0, sobe=0.0, freq=1.4, ondy=0.0):
    pts = U.bez(*ctl, n)
    out = []
    for i, p in enumerate(pts):
        t = i / (n - 1)
        x = p[0] + onda * math.sin(2 * math.pi * freq * t + fase) * min(1.0, t * 3) * (0.4 + 0.6 * t)
        y = p[1] + sobe * t ** 2.2 + ondy * math.sin(2 * math.pi * freq * t + fase * 1.3 + 1.0) * min(1.0, t * 3) * t
        out.append((x, y, p[2]))
    return out


def raios(n, rmax, forma, achatx=0.42):
    rz, rx = [], []
    for i in range(n):
        t = i / (n - 1)
        if forma == "chama":  # base larga, barriga a ~30%, ponta fina e longa (língua de fogo)
            sub = 0.45 + 0.55 * math.sin(min(1.0, t / 0.30) * math.pi / 2)
            r = rmax * sub * (1.0 if t < 0.30 else (1 - ((t - 0.30) / 0.70) ** 1.25)) + 0.0025
        elif forma == "ponta":  # fio afiado
            r = rmax * (1 - t) ** 0.8 + 0.0025
        else:  # fluida: incha e afila com a ponta em gota
            r = rmax * (0.55 + 0.45 * math.sin(min(1.0, t * 1.8) * math.pi / 2)) * (1 - t ** 2.0) + 0.0035
        rz.append(r)
        rx.append(r * achatx)
    return rx, rz


def aneis_fita(bm, P, rx, rz, segs, i0=0, xmin=None):
    """Anéis de uma fita: eixo fino = X projetado perpendicular à tangente (a mecha fica larga no plano de perfil)."""
    n = len(P)
    aneis = []
    for i in range(i0, n):
        T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        u = Vector((1, 0, 0)) - T * T.x
        if u.length < 1e-3:
            u = Vector((0, 0, 1)) - T * T.z
        u.normalize()
        v = T.cross(u).normalized()
        anel = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            q = P[i] + u * (rx[i] * math.cos(a)) + v * (rz[i] * math.sin(a))
            if xmin is not None:
                q.x = max(q.x, xmin)
            anel.append(bm.verts.new(U.V(q)))
        aneis.append(anel)
    return aneis


def mecha_pts(nome, pts, rmax, linha, forma="fluida", achatx=0.42, segs=8):
    n = len(pts)
    rx, rz = raios(n, rmax, forma, achatx)
    bm = bmesh.new()
    an = aneis_fita(bm, [Vector(p) for p in pts], rx, rz, segs)
    for i in range(n - 1):
        for k in range(segs):
            f = bm.faces.new((an[i][k], an[i][(k + 1) % segs], an[i + 1][(k + 1) % segs], an[i + 1][k]))
            f.material_index = linha
    f = bm.faces.new(an[0][::-1]); f.material_index = linha
    f = bm.faces.new(an[-1]); f.material_index = linha
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return U.objeto(nome, bm)


def feixe_apice(nome, fios, apice, linhas, achatx=0.5, segs=10, ref=(0, 0, 1), xmin=0.050):
    """Vários fios que partem do MESMO vértice (apice): a cauda vira uma ilha única de malha (o esqueleto a
    reconhece como `rabo`). fios = [(pts, rmax, forma)]."""
    bm = U.bmesh.new()
    ap = bm.verts.new(U.V(tuple(apice)))
    for (pts, rmax, forma), lin in zip(fios, linhas):
        n = len(pts)
        rx, rz = raios(n, rmax, forma, achatx)
        P = [Vector(p) for p in pts]
        aneis = aneis_fita(bm, P, rx, rz, segs, i0=1, xmin=xmin)
        for k in range(segs):
            f = bm.faces.new((ap, aneis[0][(k + 1) % segs], aneis[0][k]))
            f.material_index = lin
        for i in range(len(aneis) - 1):
            for k in range(segs):
                f = bm.faces.new((aneis[i][k], aneis[i][(k + 1) % segs], aneis[i + 1][(k + 1) % segs], aneis[i + 1][k]))
                f.material_index = lin
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return U.objeto(nome, bm)


def chifre_dir(nome, base, dirv, comp, r0, linhas, grooves=3, desloca=2, segs=20, aneis=22, curva_=0.04, ponta=None):
    """Chifre espiralado longo ao longo de `dirv` (sulcos helicoidais, ponta afiada, leve curvatura para cima)."""
    dirv = Vector(dirv).normalized()
    lado = Vector((1, 0, 0))
    perp = lado.cross(dirv).normalized()  # no plano yz, perpendicular ao eixo
    bm = bmesh.new()
    an = []
    for i in range(aneis):
        t = i / (aneis - 1)
        rr = r0 * (1 - t) ** 0.92 * (1.0 + 0.16 * max(0.0, 1 - t * 5)) + 0.0012
        cen = Vector(base) + dirv * (comp * t) + Vector((0, 1, 0)) * (curva_ * t * t)
        anel = []
        for k in range(segs):
            a = 2 * math.pi * (k + desloca * i) / segs
            rid = 1 + 0.26 * math.cos(grooves * 2 * math.pi * k / segs) * (1 - t * 0.35)
            anel.append(bm.verts.new(U.V(cen + (lado * math.cos(a) + perp * math.sin(a)) * (rr * rid))))
        an.append(anel)
    for i in range(aneis - 1):
        for k in range(segs):
            f = bm.faces.new((an[i][k], an[i][(k + 1) % segs], an[i + 1][(k + 1) % segs], an[i + 1][k]))
            f.material_index = linhas[0] if math.cos(grooves * 2 * math.pi * (k + 0.5) / segs) > 0.0 else linhas[1]
            if ponta is not None and i >= aneis * 0.80:  # ponta acesa (brilho magenta)
                f.material_index = ponta
    f = bm.faces.new(an[0][::-1]); f.material_index = linhas[1]
    f = bm.faces.new(an[-1]); f.material_index = linhas[0]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return U.objeto(nome, bm)


def anel_em(nome, c, eixo, R, r, linha, nseg=22, nlado=6, sx=1.0):
    eixo = Vector(eixo).normalized()
    ex = eixo.cross(Vector((1, 0, 0)))
    if ex.length < 1e-3:
        ex = eixo.cross(Vector((0, 1, 0)))
    ex.normalize()
    ey = eixo.cross(ex).normalized()
    return U.toro(nome, c, ex * sx, ey, R, r, linha, nseg=nseg, nlado=nlado)


# ------------------------------------------------------------------ construção
def corpo_epico(Umod, S, sk, add, P):
    """Constrói o corpo-base e devolve (ctx dict) com bvhs, olhos e âncoras. `add(g, ob, t)` registra peças."""
    iniciar(Umod)
    R = U.R
    ctx = {}
    armadura = bool(S.get("armadura"))
    forma_crina = S.get("crina_forma", "fluida")
    chama = forma_crina == "chama"

    # ---- tronco + pescoço arqueado num único tubo curvo (uma só ilha de malha: o esqueleto a reconhece como tronco)
    tr_pts = [(0, 0.292, -0.265), (0, 0.312, -0.185), (0, 0.328, -0.070), (0, 0.352, 0.050), (0, 0.388, 0.140),
              (0, 0.440, 0.195), (0, 0.510, 0.222), (0, 0.582, 0.248), (0, 0.650, 0.270), (0, 0.705, 0.288)]
    tr_rx = [0.104, 0.132, 0.144, 0.148, 0.144, 0.134, 0.112, 0.098, 0.092, 0.092]
    tr_rz = [0.098, 0.126, 0.140, 0.148, 0.158, 0.150, 0.130, 0.112, 0.103, 0.100]
    tronco = U.tubo("tronco", tr_pts, tr_rx, tr_rz, segs=18, linhas=[R("corpo")] * 9)
    U.subdiv(tronco, 1); U.aplicar(tronco)
    add("corpo", tronco, 0.012)
    pesc = tronco

    ss = [-0.095, -0.050, 0.0, 0.050, 0.100, 0.150, 0.200, 0.245, 0.285, 0.305]
    rxs = [0.062, 0.102, 0.120, 0.113, 0.092, 0.070, 0.059, 0.058, 0.047, 0.026]
    rzs = [0.072, 0.114, 0.126, 0.118, 0.100, 0.074, 0.061, 0.058, 0.047, 0.026]
    lin_cab = [R("corpo")] * 5 + [R("claro")] * 4
    cab = U.tubo("cabeca", [tuple(hp(s)) for s in ss], [r * K for r in rxs], [r * K for r in rzs], segs=20, linhas=lin_cab)
    U.subdiv(cab, 1); U.aplicar(cab)
    add("corpo", cab, 0.012)
    bvh_c = U.bvh_de(cab)
    bvh_t = U.bvh_de(tronco, cab)

    # ---- pernas curtas e firmes, cascos definidos (topo escondido na barriga, y <= 0.30)
    for s in (1, -1):
        fx, fz = 0.094 * s, 0.120
        pf = U.tubo("perna_d", [(fx, 0.240, fz - 0.005), (fx, 0.165, fz + 0.002), (fx, 0.100, fz + 0.010), (fx, 0.070, fz + 0.014),
                                (fx, 0.054, fz + 0.016), (fx, 0.0, fz + 0.024)],
                    [0.066, 0.056, 0.046, 0.044, 0.064, 0.070], [0.068, 0.058, 0.048, 0.046, 0.064, 0.074], segs=10,
                    linhas=[R("corpo"), R("corpo"), R("corpo"), R("casco"), R("casco")])
        U.subdiv(pf, 1); U.aplicar(pf)
        add("corpo", pf, 0.010)
        hx, hz = 0.100 * s, -0.205
        ph_ = U.tubo("perna_t", [(hx, 0.240, hz + 0.010), (hx, 0.180, hz - 0.030), (hx, 0.112, hz - 0.040), (hx, 0.074, hz - 0.018),
                                 (hx, 0.056, hz - 0.012), (hx, 0.0, hz - 0.006)],
                     [0.076, 0.064, 0.048, 0.042, 0.062, 0.070], [0.078, 0.070, 0.052, 0.044, 0.062, 0.074], segs=10,
                     linhas=[R("corpo"), R("corpo"), R("corpo"), R("casco"), R("casco")])
        U.subdiv(ph_, 1); U.aplicar(ph_)
        add("corpo", ph_, 0.010)

    # ---- orelhas (pontudas, varridas para trás) com miolo
    for s in (1, -1):
        b = hp(-0.065, 0.085, 0.060 * s)
        dirs = Vector((0.40 * s, 0.80, -0.45)).normalized()
        pts = [tuple(b + dirs * t) for t in (0.0, 0.062, 0.124, 0.190)]
        ore = U.tubo("orelha", pts, [0.058, 0.054, 0.034, 0.006], [0.027, 0.025, 0.018, 0.006], segs=8,
                     linhas=[R("corpo")] * 3)
        U.subdiv(ore, 1); U.aplicar(ore)
        add("corpo", ore, 0.010)
        pm = [Vector(p) + Vector((0, 0.0, 0.013)) for p in pts]
        pm[3] = pm[2] + (pm[3] - pm[2]) * 0.55
        mio = U.tubo("miolo", [tuple(p) for p in pm], [0.036, 0.031, 0.017, 0.006], [0.021, 0.019, 0.012, 0.006], segs=6,
                     linhas=[R("orelha")] * 3)
        U.aplicar(mio)
        add("corpo", mio, 0.0)

    # ---- boca: cavidade (no corpo) + mandíbula móvel
    hinge = hp(0.040, -0.088)
    U.HINGE = tuple(hinge)
    cav = U.elipsoide("boca_cav", tuple(hp(0.175, -0.050)), (0.040 * K, 0.026 * K, 0.060 * K), R("boca_int"), 12, 8,
                      (X, UP, D))
    add("corpo", cav, 0.0)
    jaw_s = [0.050, 0.095, 0.150, 0.205, 0.250, 0.272]
    jaw_h = [-0.094, -0.082, -0.066, -0.056, -0.050, -0.050]
    jaw = U.tubo("mand", [tuple(hp(s, h)) for s, h in zip(jaw_s, jaw_h)],
                 [r * K for r in (0.048, 0.050, 0.046, 0.042, 0.035, 0.022)], [r * K for r in (0.026, 0.030, 0.028, 0.024, 0.021, 0.015)], segs=12,
                 linhas=[R("claro")] * 5)
    U.aplicar(jaw)
    add("mandibula", jaw, 0.010)
    lin = U.elipsoide("lingua", tuple(hp(0.170, -0.070)), (0.026 * K, 0.010 * K, 0.060 * K), R("lingua"), 10, 7, (X, UP, D))
    add("mandibula", lin, 0.0)

    # ---- chifre longo espiralado + colar
    base_h = hp(0.012, 0.113)
    dir_h = Vector((0.0, 0.86, 0.51)).normalized()
    ch = chifre_dir("chifre", tuple(base_h - dir_h * 0.012), dir_h, 0.460, 0.052, (R("chifre_a"), R("chifre_b")), ponta=R("chifre_b") if S.get("orbe_chifre") else None)
    add("chifre", ch, 0.010, ang=50)
    ANC["chifre_base"] = base_h
    ANC["chifre_ponta"] = base_h + dir_h * 0.460

    # ---- crina (mechas em camadas) ---------------------------------------------------------
    cm = list(S["crina"])
    luz = S.get("crina_luz")
    cm_luz = [luz] if luz else cm
    if luz:
        cm = [r for r in cm if r != luz]
    ci = [0]

    def prox(lista):
        r = lista[ci[0] % len(lista)]
        ci[0] += 1
        return R(r)

    sg_ = 1.0
    # base da crina (pontos na crista do pescoço, do topo para a cernelha)
    crista = [(0.0, 0.868, 0.296), (0.0, 0.806, 0.270), (0.0, 0.740, 0.245), (0.0, 0.668, 0.222), (0.0, 0.590, 0.190),
              (0.0, 0.515, 0.150)]
    camadas = [  # (indice crista, lado, comprimento, rmax)
        (0, 1, 0.30, 0.080), (1, -1, 0.34, 0.088), (2, 1, 0.38, 0.092), (3, -1, 0.36, 0.090), (4, 1, 0.31, 0.084),
        (5, -1, 0.26, 0.074), (1, 1, 0.26, 0.070), (3, 1, 0.24, 0.068),
    ]
    for i, (ic, sd, comp, rm) in enumerate(camadas):
        c0 = Vector(crista[ic]) + Vector((0.020 * sd, 0, 0))
        if chama:
            ctl = [tuple(c0), tuple(c0 + Vector((0.030 * sd, 0.060, -0.060))),
                   tuple(c0 + Vector((0.085 * sd, 0.050 + 0.06 * comp, -comp * 0.66))),
                   tuple(c0 + Vector((0.060 * sd, 0.070 + 0.20 * comp, -comp * 1.10)))]
            pts = curva(ctl, 12, onda=0.034, fase=i * 1.9, sobe=0.03, freq=1.3)
        else:
            ctl = [tuple(c0), tuple(c0 + Vector((0.030 * sd, 0.020, -0.100))),
                   tuple(c0 + Vector((0.080 * sd, -0.020, -comp * 0.70))), tuple(c0 + Vector((0.060 * sd, -0.080, -comp)))]
            pts = curva(ctl, 12, onda=0.020, fase=i * 1.9, sobe=0.03, freq=1.1)
        m = mecha_pts("crina", pts, rm, prox(cm), forma_crina, segs=6)
        add("corpo", m, 0.008)
    # mechas finas de realce (camada clara por cima)
    for i, ic in enumerate((1, 3)):
        sd = 1 if i == 0 else -1
        c0 = Vector(crista[ic]) + Vector((0.040 * sd, 0.0, 0.010))
        if chama:
            ctl = [tuple(c0), tuple(c0 + Vector((0.040 * sd, 0.07, -0.06))), tuple(c0 + Vector((0.090 * sd, 0.15, -0.16))),
                   tuple(c0 + Vector((0.080 * sd, 0.28, -0.24)))]
        else:
            ctl = [tuple(c0), tuple(c0 + Vector((0.04 * sd, 0.02, -0.09))), tuple(c0 + Vector((0.09 * sd, -0.02, -0.19))),
                   tuple(c0 + Vector((0.10 * sd, -0.12, -0.23)))]
        pts = curva(ctl, 10, onda=0.02, fase=i, sobe=0.05 if chama else 0.0)
        m = mecha_pts("crina_f", pts, 0.042 if chama else 0.032, prox(cm_luz), "chama" if chama else "ponta")
        add("corpo", m, 0.007)
    # topete (entre as orelhas e o chifre) e mechas laterais da face
    for s in (1, -1):
        c0 = hp(-0.035, 0.108, 0.052 * s)
        if chama:
            ctl = [tuple(c0), tuple(c0 + Vector((0.050 * s, 0.050, -0.040))), tuple(c0 + Vector((0.100 * s, 0.100, -0.120))),
                   tuple(c0 + Vector((0.120 * s, 0.200, -0.200)))]
        else:
            ctl = [tuple(c0), tuple(c0 + Vector((0.050 * s, 0.040, -0.030))), tuple(c0 + Vector((0.100 * s, 0.020, -0.100))),
                   tuple(c0 + Vector((0.115 * s, -0.060, -0.150)))]
        m = mecha_pts("topete", curva(ctl, 8, onda=0.012, fase=s, sobe=0.04 if chama else 0), 0.034 if chama else 0.032,
                      prox(cm), "chama" if chama else "fluida")
        add("corpo", m, 0.007)

    # ---- cauda: feixe de fios saindo de um único vértice (ilha única -> osso `rabo`)
    ct = S["cauda"]
    ci[0] = 0
    # a cauda inteira fica do lado +X (x >= 0.03): como ilha única NÃO central, o esqueleto não a confunde com o tronco
    ap = (0.05, 0.318, -0.255)
    DYC = -0.060
    A0 = ap
    if chama:
        fios_def = [
            ([A0, (0.10, 0.50, -0.48), (0.12, 0.64, -0.70), (0.13, 0.80, -0.84)], 0.105, 0.0, "chama"),
            ([A0, (0.12, 0.48, -0.46), (0.16, 0.58, -0.74), (0.19, 0.70, -0.92)], 0.095, 0.0, "chama"),
            ([A0, (0.09, 0.44, -0.50), (0.11, 0.50, -0.80), (0.13, 0.58, -0.96)], 0.085, 0.0, "chama"),
            ([A0, (0.11, 0.40, -0.44), (0.14, 0.42, -0.74), (0.17, 0.46, -0.94)], 0.080, 0.0, "chama"),
            ([A0, (0.06, 0.36, -0.46), (0.08, 0.32, -0.70), (0.10, 0.34, -0.88)], 0.070, 0.0, "chama"),
            ([A0, (0.07, 0.42, -0.56), (0.09, 0.50, -0.92), (0.11, 0.58, -1.12)], 0.045, 0.0, "ponta"),
        ]
    else:
        fios_def = [
            ([A0, (0.09, 0.48, -0.46), (0.11, 0.46, -0.70), (0.12, 0.32, -0.88)], 0.110, 0.0, "fluida"),
            ([A0, (0.12, 0.46, -0.44), (0.16, 0.42, -0.70), (0.19, 0.26, -0.90)], 0.100, 0.0, "fluida"),
            ([A0, (0.07, 0.42, -0.44), (0.09, 0.34, -0.68), (0.10, 0.18, -0.86)], 0.090, 0.0, "fluida"),
            ([A0, (0.11, 0.42, -0.42), (0.14, 0.36, -0.66), (0.17, 0.22, -0.82)], 0.080, 0.0, "fluida"),
            ([A0, (0.06, 0.44, -0.46), (0.08, 0.46, -0.72), (0.09, 0.40, -0.96)], 0.070, 0.0, "fluida"),
            ([A0, (0.07, 0.42, -0.56), (0.09, 0.36, -0.88), (0.11, 0.24, -1.06)], 0.050, 0.0, "fluida"),
        ]
    fios, lins = [], []
    for k, (ctl, rm, dx, forma) in enumerate(fios_def):
        ctl = [(a_, b_ + (DYC if i_ else 0.0), c_) for i_, (a_, b_, c_) in enumerate(ctl)]
        pts = curva(ctl, 11, onda=0.030 if chama else 0.02, fase=k * 1.3, sobe=0.10 if chama else 0.0, freq=1.4,
                    ondy=0.05 if chama else 0.0)
        fios.append((pts[1:], rm, forma))
        lins.append(prox(ct))
    cauda = feixe_apice("cauda", fios, ap, lins)
    add("corpo", cauda, 0.008)

    # ---- decalques: barriga clara, rubor, narinas, boca
    barr = decal_world(bvh_t, "barriga", [(0, 0.34, 0.10), (0, 0.29, 0.00)], R("claro"))
    add("corpo", barr, 0.0)
    for s in (1, -1):
        ctr, n = raio(bvh_c, hp(0.245, 0.05, 0.20 * s), Vector((-0.95 * s, -0.10, -0.05)) , 0.0)
        if ctr is not None:
            ex = Vector((0, 1, 0)).cross(n).normalized()
            ey = n.cross(ex).normalized()
            nar = decal_local("narina", bvh_c, ctr, ex, ey, n, U.elipse2d(0, 0, 0.011, 0.0075, 10), R("nariz"), 0.004)
            add("corpo", nar, 0.0)
        ctr, n = raio(bvh_c, hp(0.080, -0.028, 0.30 * s), Vector((-s, 0.0, 0.0)), 0.0)
        if ctr is not None:
            ex = Vector((0, 1, 0)).cross(n).normalized()
            ey = n.cross(ex).normalized()
            rub = decal_local("rubor", bvh_c, ctr, ex, ey, n, U.elipse2d(0, 0, 0.034, 0.020, 12, rot=0.3), R("rubor"), 0.004)
            add("corpo", rub, 0.0)

    # ---- olhos
    olhos = []
    for nome, s in (("olho_e", 1), ("olho_d", -1)):
        E = hp(0.105, 0.010, 0.052 * s)
        dr = -(X * s * 0.40 + D * 0.85 + UP * 0.10).normalized()
        p, n = raio(bvh_c, E - dr * 0.5, dr, 0.0)
        if p is None:
            p, n = E, X * s
        ez = n.normalized()
        ex = Vector((0, 1, 0)).cross(ez).normalized()
        ey = ez.cross(ex).normalized()
        ctr = p - ez * 0.001
        partes = []
        borda = S.get("olho_borda")
        if borda:
            partes.append(U.elipsoide("o_borda", ctr, (0.064, 0.084, 0.026), R("olho_borda"), 14, 10, (ex, ey, ez)))
        partes.append(U.elipsoide("o_iris", ctr + ez * 0.002, (0.056, 0.076, 0.026), R("olho"), 14, 10, (ex, ey, ez)))
        if S.get("olho_brilho"):
            partes.append(U.elipsoide("o_core", ctr + ez * 0.006 - ey * 0.014, (0.034, 0.044, 0.024), R("olho_brilho"), 12, 8,
                                      (ex, ey, ez)))
        if S.get("pupila"):
            partes.append(U.elipsoide("o_pup", ctr + ez * 0.008, (0.016, 0.054, 0.024), R("pupila"), 12, 8, (ex, ey, ez)))
        if S.get("cilios"):
            for dx, dy, ang in ((0.046, 0.058, 0.9), (0.058, 0.024, 0.35)):
                a0 = ctr + ex * (dx * s) + ey * dy + ez * 0.005
                dd = ex * (s * math.cos(ang)) + ey * math.sin(ang)
                partes.append(U.tubo("cilio", [tuple(a0), tuple(a0 + dd * 0.022), tuple(a0 + dd * 0.046)],
                                     [0.0095, 0.0080, 0.004], [0.0095, 0.0080, 0.004], segs=6, linhas=[R("preto")] * 2))
        if S.get("palpebra", False):  # pálpebra superior inclinada (atitude): ponta externa alta, interna baixa
            th = math.radians(24)
            ax_ = ex * (s * math.cos(th)) + ey * math.sin(th)
            bx_ = ey * math.cos(th) - ex * (s * math.sin(th))
            partes.append(U.elipsoide("o_lid", ctr + ey * 0.074 + ez * 0.012, (0.074, 0.030, 0.030), R("palpebra"), 12, 8,
                                      (ax_, bx_, ez)))
        partes.append(U.elipsoide("o_b1", ctr + ex * (-0.018 * s) + ey * 0.034 + ez * 0.0215, (0.021, 0.024, 0.010), R("branco"),
                                  10, 7, (ex, ey, ez)))
        partes.append(U.elipsoide("o_b2", ctr + ex * (0.022 * s) + ey * (-0.035) + ez * 0.018, (0.011, 0.012, 0.0065),
                                  R("branco"), 8, 6, (ex, ey, ez)))
        for o in partes:
            U.uv_toon(o, False)
        olhos.append((nome, U.juntar(nome, partes), ctr, (ex, ey, ez)))

    ctx.update(bvh_c=bvh_c, bvh_t=bvh_t, cab=cab, tronco=tronco, pesc=pesc, olhos=olhos)

    # ---- armadura leve (testeira + peitoral + gorjal) -------------------------------------
    if armadura:
        armadura_epica(S, add, bvh_c, bvh_t, ctx)
    ANC.update(cabeca=HC, peito=Vector((0, 0.43, 0.20)), mao=Vector((0.20, 0.30, 0.30)))
    ctx["anc"] = ANC
    return ctx


def decal_world(bvh, nome, linha_pts, linha, **kw):
    """Barriga: elipse vista de baixo, projetada (raio vertical para cima) na parte de baixo do tronco."""
    bm = bmesh.new()
    cx, cz = 0.0, -0.045
    rx_, rz_ = 0.085, 0.165
    n = 16

    def pv(x, z, folga=0.004):
        p, nn = raio(bvh, Vector((x, 0.05, z)), Vector((0, 1, 0)), folga)
        if p is None:
            p = Vector((x, 0.27, z))
        return bm.verts.new(U.V(tuple(p)))
    c = pv(cx, cz)
    r1 = [pv(cx + 0.5 * rx_ * math.cos(2 * math.pi * i / n), cz + 0.5 * rz_ * math.sin(2 * math.pi * i / n)) for i in range(n)]
    r2 = [pv(cx + rx_ * math.cos(2 * math.pi * i / n), cz + rz_ * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        for fv in ((c, r1[j], r1[i]), (r1[i], r1[j], r2[j], r2[i])):
            try:
                f = bm.faces.new(fv)
                f.material_index = linha
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return U.objeto(nome, bm)


def armadura_epica(S, add, bvh_c, bvh_t, ctx):
    R = U.R
    # --- testeira (chanfron): placa em crista sobre o nariz até a base do chifre
    def tf(u, v):  # u: -1..1 (lado) -> 0..1 ; v: 0..1 da base do chifre ao focinho
        uu = 2 * u - 1
        s = 0.012 + 0.165 * v
        larg = 0.040 * (1.0 - 0.55 * v ** 1.2) + 0.004
        w = uu * larg
        o = hp(s, 0.25, w)
        return o, -UP, 0.004 + 0.011 * (1 - abs(uu)) ** 1.5 * (1 - 0.3 * v)
    ch = rede("testeira", bvh_c, tf, 6, 9, R("prata"), folga=0.005, esp=0.012, bevel_=0.003)
    add("acess_cabeca", ch, 0.007, ang=40)
    # gema na base do chifre + colar do chifre
    g0 = hp(0.014, 0.121)
    gm = U.elipsoide("gema_testa", tuple(g0 + UP * 0.002), (0.030, 0.026, 0.017), R("gema"), 10, 7, (X, D, UP))
    add("acess_cabeca", gm, 0.006, ang=40)
    dir_h = Vector((0.0, 0.86, 0.51)).normalized()
    col = anel_em("colar_chifre", tuple(ANC["chifre_base"] + dir_h * 0.004), dir_h, 0.034, 0.011, R("prata"), nseg=20, nlado=6)
    add("acess_cabeca", col, 0.006)
    # --- peitoral (escudo em V com crista central e gema)
    def pf(u, v):
        uu = 2 * u - 1
        y = 0.225 + 0.215 * v
        larg = 0.100 * (0.35 + 0.65 * math.sin(min(1.0, v * 1.25) * math.pi / 2)) if v < 0.8 else 0.100 * (1 - (v - 0.8) * 1.2)
        return Vector((uu * larg, y, 0.9)), Vector((0, 0, -1)), 0.005 + 0.014 * (1 - abs(uu)) ** 1.2
    pt = rede("peitoral", bvh_t, pf, 7, 8, R("prata"), folga=0.004, esp=0.013, bevel_=0.003)
    add("acess_corpo", pt, 0.007, ang=40)
    p, n = raio(bvh_t, Vector((0, 0.352, 0.9)), Vector((0, 0, -1)), 0.020)
    if p is not None:
        gm = U.elipsoide("gema_peito", tuple(p), (0.030, 0.038, 0.018), R("gema"), 10, 7)
        add("acess_corpo", gm, 0.007, ang=40)
    # --- gorjal: dois anéis no pescoço
    for t, rr in ((0.20, 0.100),):
        c = Vector((0, 0.470, 0.208)) + (Vector((0, 0.650, 0.270)) - Vector((0, 0.470, 0.208))) * t
        ax = Vector((0, 0.650 - 0.470, 0.270 - 0.208)).normalized()
        an = anel_em("gorjal", tuple(c), ax, rr * 0.80 + 0.034, 0.024, R("prata"), nseg=22, nlado=6, sx=0.85)
        add("acess_corpo", an, 0.006)
    # --- braçadeiras de prata acima dos cascos (detalhe da perna)
    for s in (1, -1):
        for (x, z, y) in ((0.094 * s, 0.136, 0.060), (0.100 * s, -0.215, 0.064)):
            b = U.toro("faixa", (x, y, z), (1, 0, 0), (0, 0, 1), 0.050, 0.012, R("prata"), nseg=12, nlado=4)
            add("acess_corpo", b, 0.005)
