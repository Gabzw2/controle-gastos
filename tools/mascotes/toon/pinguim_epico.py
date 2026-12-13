#!/usr/bin/env python3
"""Pinguins de RPG de ação (5 skins): guardião chibi heroico, para `pinguim.py`.

Não roda sozinho: `pinguim.construir()` chama `construir()` daqui passando o próprio módulo (`iniciar(P)`), para
compartilhar paleta (ROW), helpers (tubo, folha, casco...) e o exportador.
Corpo base (igual nas cinco): cabeça larga (~38% da altura) separada do tronco por um pescoço/gorjal, peito estufado com
escudo branco de contraste, nadadeiras em lâmina com penas primárias recortadas (uma folha única = uma ilha para o
esqueleto), bico longo e afiado (mandíbula móvel), sobrancelha-pluma varrida para trás + crista de 3 penas, olhos grandes
inclinados (esclera + íris colorida + pupila + 2 brilhos), pés fortes com garras, cauda de penas em lâmina.
Skins: classico (guardião do gelo, escudo-moeda), imperador (coroa de lâminas, capa, cetro-lança), surfista (óculos na
testa, prancha-lâmina, boia), nerd (armação grossa, gravata, bolsa, calculadora-escudo), natal (gorro longo, cachecol,
bengala-lança, presente).
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

P = None


def iniciar(mod):
    global P
    P = mod


# paleta extra (acrescentada à PALETA do pinguim.py)
EXTRA = {
    "corpo2": ("6C86C6", "4B64A0", "33467A", "A9C0F2"),
    "gelo":   ("D4F6FF", "8FD6F2", "55A8D0", "FFFFFF"),
    "prata":  ("E6EEF8", "A5B4CC", "68789C", "FFFFFF"),
    "bronze": ("D99A52", "A96A30", "6E4420", "F7CE92"),
    "sobr":   ("FFFFFF", "DDE6F6", "B7C5E2", None),
}

TORSO = [  # y, rx, rz, zoff
    (0.085, 0.150, 0.130, 0.000), (0.130, 0.225, 0.190, 0.000), (0.220, 0.282, 0.232, 0.008),
    (0.340, 0.312, 0.258, 0.020), (0.440, 0.318, 0.268, 0.030), (0.520, 0.300, 0.256, 0.034),
    (0.575, 0.250, 0.222, 0.030), (0.620, 0.170, 0.160, 0.020), (0.650, 0.100, 0.100, 0.014),
]
CABECA = [  # y, rx, rz, zoff
    (0.560, 0.150, 0.140, 0.030), (0.595, 0.232, 0.208, 0.034), (0.655, 0.296, 0.256, 0.036),
    (0.725, 0.322, 0.278, 0.036), (0.795, 0.318, 0.276, 0.030), (0.860, 0.276, 0.250, 0.020),
    (0.912, 0.196, 0.188, 0.010), (0.946, 0.095, 0.095, 0.000), (0.962, 0.022, 0.022, 0.000),
]
OLHO_X, OLHO_Y = 0.150, 0.775
CABECA_BASE = 0.030


def _tab(tab, y, i):
    return P.interp([(p[0], p[i]) for p in tab], y)


def rx_em(y):
    return _tab(TORSO, y, 1)


def rz_em(y):
    return _tab(TORSO, y, 2)


def zo_em(y):
    return _tab(TORSO, y, 3)


def rx_cab(y):
    return _tab(CABECA, y, 1)


def rz_cab(y):
    return _tab(CABECA, y, 2)


def folha_l(nome, fn, nu, nv, linha_fn):
    """Grade com pontos fn(s,t) -> glTF e linha por face = linha_fn(s_centro, t_centro)."""
    bm = bmesh.new()
    g = [[bm.verts.new(P.V(fn(i / nu, j / nv))) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            try:
                f = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
                f.material_index = linha_fn((j + 0.5) / nv, (i + 0.5) / nu)
            except ValueError:
                pass
    return P.objeto(nome, bm)


def lamina(nome, pts, larg, esp, linha, ref=(0, 0, 1), segs=8):
    """Peça fina pontuda: tubo achatado ao longo de `pts` (larg = semi-largura por ponto, esp = semi-espessura)."""
    n = len(pts)
    ob = P.tubo(nome, pts, list(larg), [esp] * n if not isinstance(esp, (list, tuple)) else list(esp), segs=segs,
                linhas=[linha] * (n - 1), ref=ref)
    P.subdiv(ob, 1); P.aplicar(ob)
    return ob


# ---------------------------------------------------------------- corpo base
def corpo_base(partes, add, acc="gelo"):
    R = P.ROW
    c = P.Ctx()
    c.acc = acc
    # tronco
    cam = [(0, y, z) for y, _, _, z in TORSO]
    tr = P.tubo("tronco", cam, [p[1] for p in TORSO], [p[2] for p in TORSO], segs=28,
                linhas=[R["corpo"]] * (len(TORSO) - 1))
    P.subdiv(tr, 1); P.aplicar(tr)
    add("corpo", tr, 0.014)
    c.tronco = tr
    bvt0 = P.bvh_de(tr)
    # cabeça larga
    cam = [(0, y, z) for y, _, _, z in CABECA]
    cb = P.tubo("cabeca_c", cam, [p[1] for p in CABECA], [p[2] for p in CABECA], segs=30,
                linhas=[R["corpo"]] * (len(CABECA) - 1))
    P.subdiv(cb, 1); P.aplicar(cb)
    add("corpo", cb, 0.014)
    c.bvh_cab = P.bvh_de(cb)

    # escudo branco do peito (decalque em escudo, ponta para baixo)
    larg = [(0.105, 0.0), (0.125, 0.085), (0.16, 0.165), (0.24, 0.225), (0.36, 0.255), (0.47, 0.245), (0.55, 0.205),
            (0.60, 0.150), (0.632, 0.075), (0.648, 0.0)]

    def bar(s, t):
        y = P.lerp(0.648, 0.105, t)
        w = P.interp(larg, y)
        p, n = P.projetar(bvt0, P.lerp(-1, 1, s) * w, y, 0.006)
        return (p.x, p.y, p.z)
    bg = P.folha("barriga", bar, 16, 30, R["branco"])
    P.solidify(bg, 0.006); P.aplicar(bg)
    add("corpo", bg, 0.0)
    c.bvh = P.bvh_de(tr, bg)

    # nadadeiras: lâmina única (ilha própria) com penas primárias recortadas
    for lado in (1, -1):
        A0, Ac, A1 = Vector((0.262, 0.572)), Vector((0.492, 0.545)), Vector((0.585, 0.262))

        def eixo(t):
            a = (1 - t) ** 2 * A0 + 2 * (1 - t) * t * Ac + t * t * A1
            return a

        def tang(t):
            d = 2 * (1 - t) * (Ac - A0) + 2 * t * (A1 - Ac)
            return d.normalized()

        def trail(t):
            base = 0.092 * (math.sin(math.pi * min(1.0, t ** 0.78))) ** 0.9
            dente = 0.0
            if t > 0.5:
                ph = ((t - 0.5) / 0.125) % 1.0
                dente = 0.050 * ph * (1.0 - 0.45 * (t - 0.5) / 0.5)
            return max(0.0, base + dente) if t < 0.999 else 0.0

        def lead(t):
            return 0.030 * math.sin(math.pi * min(1.0, t ** 0.9)) + 0.004

        def fn(s, t, lado=lado):
            a = eixo(t)
            T = tang(t)
            pe = Vector((-T.y, T.x))
            w = P.lerp(lead(t), -trail(t), s)
            xy = a + pe * w
            return (lado * xy.x, xy.y, 0.004 + 0.07 * t * t)

        def linha(s, t):
            if t < 0.17:
                return R["corpo"]
            if t > 0.50 and s > 0.58:
                return R[acc]
            return R["corpo2"]
        a = folha_l("asa", fn, 40, 6, linha)
        P.solidify(a, 0.030); P.bevel(a, 0.006); P.aplicar(a)
        add("corpo", a, 0.011)

    # pés fortes com garras, tornozelos
    for lado in (1, -1):
        x = 0.125 * lado
        pe = P.tubo("pe", [(x, 0.028, z) for z in (-0.012, 0.040, 0.105, 0.170, 0.225, 0.262)],
                    [0.046, 0.068, 0.082, 0.082, 0.062, 0.030], [0.025, 0.029, 0.029, 0.024, 0.017, 0.010],
                    segs=12, linhas=[R["laranja"]] * 5)
        P.subdiv(pe, 1); P.aplicar(pe)
        add("corpo", pe, 0.010)
        for dx, ang in ((-0.050, 0.34), (0.0, 0.0), (0.050, -0.34)):
            gx = x + dx * lado
            ga = lamina("garra", [(gx, 0.026, 0.215), (gx + 0.020 * math.sin(ang * lado) * 2, 0.026, 0.268),
                                  (gx + 0.040 * math.sin(ang * lado) * 2, 0.022, 0.308)],
                        [0.022, 0.016, 0.003], 0.014, R["creme"], ref=(0, 1, 0), segs=6)
            add("corpo", ga, 0.006)
        tz = P.tubo("tornozelo", [(x, 0.030, 0.050), (x, 0.080, 0.050), (x, 0.130, 0.050)],
                    [0.040, 0.038, 0.040], [0.040, 0.038, 0.040], segs=10, linhas=[R["laranja"]] * 2, ref=(1, 0, 0))
        P.subdiv(tz, 1); P.aplicar(tz)
        add("corpo", tz, 0.008)

    # cauda: três penas em lâmina
    for k, (dx, ang) in enumerate(((0.0, 0.0), (0.07, 0.42), (-0.07, -0.42))):
        pn = lamina("cauda", [(dx * 0.3, 0.175, -0.150), (dx * 0.9, 0.140, -0.235 + abs(dx) * 0.4),
                              (dx * 1.6, 0.095 - abs(dx) * 0.3, -0.335 + abs(dx) * 0.8)],
                    [0.044, 0.040, 0.004], 0.012, R["corpo2"] if k == 0 else R["corpo"], ref=(1, 0, 0))
        add("corpo", pn, 0.009)

    # bico longo e afiado + cavidade; mandíbula é objeto separado
    ys_b = (0.728, 0.730, 0.726, 0.714, 0.692)
    zs_b = (0.200, 0.265, 0.345, 0.425, 0.500)
    bs = P.tubo("bico_cima", [(0, y, z) for y, z in zip(ys_b, zs_b)],
                [0.044, 0.062, 0.057, 0.036, 0.008], [0.056, 0.080, 0.068, 0.040, 0.007], segs=14,
                linhas=[R["laranja"]] * 4, ref=(1, 0, 0))
    P.subdiv(bs, 1); P.aplicar(bs)
    add("corpo", bs, 0.010)
    cav = P.elips("boca_teto", (0, 0.682, 0.285), (0.056, 0.010, 0.100), R["boca"], seg=14, an=6)
    add("corpo", cav, 0.0, plano=True)
    gar = P.elips("boca_garganta", (0, 0.686, 0.290), (0.045, 0.020, 0.052), R["boca"], seg=12, an=8)
    add("corpo", gar, 0.0, plano=True)
    bi = P.tubo("bico_baixo", [(0, y, z) for y, z in zip((0.690, 0.686, 0.678, 0.668, 0.655), (0.190, 0.250, 0.320, 0.385, 0.440))],
                [0.026, 0.034, 0.030, 0.020, 0.006], [0.046, 0.064, 0.052, 0.030, 0.006], segs=12,
                linhas=[R["laranja"]] * 4, ref=(1, 0, 0))
    P.subdiv(bi, 1); P.aplicar(bi)
    add("mandibula", bi, 0.009)
    lg = P.elips("lingua", (0, 0.701, 0.290), (0.036, 0.011, 0.068), R["rosa"], seg=12, an=6)
    add("mandibula", lg, 0.0)
    c.dobradica = (0.0, 0.693, 0.190)
    return c


def cara(add, c, brow="gelo", crista="corpo2", crista_ponta=None, sobr=True):
    """Esclera inclinada, sobrancelha-pluma varrida para trás, bochechas em pena, crista de 3 penas."""
    R = P.ROW
    for lado in (1, -1):
        w = P.disco("olho_branco", c.bvh_cab, OLHO_X * lado, OLHO_Y, 0.074, 0.088, R["branco"], folga=0.004, espes=0.005,
                    giro=0.30 * lado)
        add("corpo", w, 0.0)
        # sobrancelha: lâmina que nasce acima do canto interno, sobe e varre para trás além da cabeça
        pts = []
        for xi, yi in ((0.060, 0.842), (0.125, 0.865), (0.205, 0.898), (0.275, 0.925)):
            p, n = P.projetar(c.bvh_cab, xi * lado, yi, 0.020)
            pts.append((p.x, p.y, p.z))
        pts.append((0.320 * lado, 0.940, pts[-1][2] - 0.040))
        pts.append((0.350 * lado, 0.952, pts[-1][2] - 0.050))
        sb = lamina("sobrancelha", pts, [0.016, 0.027, 0.030, 0.024, 0.014, 0.003], 0.017, R[brow], ref=(0, 0, 1))
        add("cabeca", sb, 0.008)
        # penas da bochecha (cones varridos)
        for k, (yy, comp) in enumerate(((0.715, 0.15), (0.680, 0.11))):
            p, n = P.projetar(c.bvh_cab, 0.285 * lado, yy, -0.004)
            bp = lamina("bochecha_pena", [(p.x * 0.92, p.y, p.z - 0.01), (p.x * 1.02 + 0.06 * lado, p.y - 0.005, p.z - 0.08),
                                          (p.x * 1.02 + comp * lado, p.y - 0.035, p.z - 0.17 - 0.02 * k)],
                        [0.040, 0.036, 0.003], 0.016, R["corpo2"], ref=(0, 1, 0))
            add("cabeca", bp, 0.008)
    # crista de 3 penas varridas para trás
    for k, (dx, alt, rec) in enumerate(((0.0, 1.045, 0.20), (0.070, 1.012, 0.17), (-0.070, 1.012, 0.17))):
        cr = lamina("crista", [(dx * 0.35, 0.915, -0.005), (dx * 0.6, 0.985, -0.045),
                               (dx * 0.9 + (0.01 if k else 0.0), alt - 0.020, -0.045 - rec * 0.55),
                               (dx * 1.15, alt, -0.045 - rec)],
                    [0.044, 0.040, 0.026, 0.003], 0.015, R[crista_ponta or crista] if k == 0 else R[crista], ref=(1, 0, 0))
        add("cabeca", cr, 0.008)


def criar_olhos(c):
    """Olhos de RPG: íris colorida + pupila + 2 brilhos (cor chapada); origem recentrada pelo chamador."""
    R = P.ROW
    olhos = []
    for nome, lado in (("olho_e", 1), ("olho_d", -1)):
        p, n = P.projetar(c.bvh_cab, OLHO_X * lado, OLHO_Y - 0.004, 0.0)
        M = P.base_de(n) @ Matrix.Rotation(0.30 * lado, 3, "Z")
        ir = P.elips("iris", p + n * 0.006, (0.052, 0.068, 0.014), R[c.iris], M=M, seg=16, an=10)
        pu = P.elips("pupila", p + n * 0.010, (0.028, 0.050, 0.012), R["preto"], M=M, seg=14, an=10)
        b1 = P.elips("brilho", p + n * 0.012 + M @ Vector((-0.016, 0.026, 0.0)), (0.0145, 0.0165, 0.008), R["branco"],
                     M=M, seg=8, an=6)
        b2 = P.elips("brilho2", p + n * 0.012 + M @ Vector((0.017, -0.026, 0.0)), (0.008, 0.008, 0.006), R["branco"],
                     M=M, seg=8, an=6)
        o = P.juntar(nome, [ir, pu, b1, b2])
        P.uv_chapado(o)
        olhos.append(o)
    return olhos


def ombreiras(add, c, linha="prata", esp="bronze", espinho=True):
    """Ombreira de placa com espinho (par), na junta da nadadeira."""
    R = P.ROW
    for lado in (1, -1):
        pl = P.elips("ombreira", (0.285 * lado, 0.575, 0.012), (0.082, 0.050, 0.095), R[linha], seg=14, an=8,
                     M=Matrix.Rotation(-0.35 * lado, 3, "Z"))
        add("tronco", pl, 0.010)
        if espinho:
            sp = lamina("ombreira_espinho", [(0.300 * lado, 0.600, 0.010), (0.340 * lado, 0.665, 0.0),
                                             (0.372 * lado, 0.725, -0.020)],
                        [0.036, 0.026, 0.003], 0.020, R[esp], ref=(0, 0, 1), segs=6)
            add("tronco", sp, 0.008)


# ---------------------------------------------------------------- skins
def skin_classico(add, c):
    R = P.ROW
    c.iris = "turquesa"
    cara(add, c, brow="gelo", crista="corpo2", crista_ponta="gelo")
    ombreiras(add, c, "prata", "gelo")
    # gorjal de prata com gema de gelo
    col = P.toro("gorjal", (0, 0.612, 0.020), 0.200, 0.176, 0.030, R["prata"], segs=32, segm=8, M=P.HORIZ)
    add("tronco", col, 0.009)
    gm = P.elips("gema_gorjal", (0, 0.590, 0.200), (0.036, 0.046, 0.020), R["turquesa"], seg=10, an=8)
    add("tronco", gm, 0.006)
    # escudo-moeda de ouro na nadadeira direita (-x), segurado como broquel
    x, y, z = -0.610, 0.285, 0.105
    aro = P.tubo("moeda", [(x, y, z - 0.026), (x, y, z - 0.012), (x, y, z + 0.012), (x, y, z + 0.026)],
                 [0.115, 0.142, 0.142, 0.115], [0.115, 0.142, 0.142, 0.115], segs=26,
                 linhas=[R["ouro"]] * 3, ref=(1, 0, 0))
    P.subdiv(aro, 1); P.aplicar(aro)
    add("mao", aro, 0.011)
    face = P.tubo("moeda_face", [(x, y, z + 0.025), (x, y, z + 0.034)], [0.104, 0.104], [0.104, 0.104], segs=22,
                  linhas=[R["ouro2"]], ref=(1, 0, 0))
    add("mao", face, 0.0)
    barra = P.caixa("moeda_barra", (x, y, z + 0.038), (0.030, 0.150, 0.010), R["ouro"], bev=0.004)
    add("mao", barra, 0.0)
    for dy, w in ((0.045, 0.080), (-0.045, 0.080)):
        arc = P.caixa("moeda_arco", (x, y + dy, z + 0.038), (w, 0.024, 0.010), R["ouro"], bev=0.004)
        add("mao", arc, 0.0)


def skin_imperador(add, c):
    R = P.ROW
    c.iris = "vermelho"
    c.acc = "ouro"
    cara(add, c, brow="ouro", crista="corpo2", crista_ponta="ouro")
    ombreiras(add, c, "ouro", "ouro2")
    # coroa de lâminas
    aro = P.tubo("coroa_aro", [(0, 0.905, 0.010), (0, 0.940, 0.010), (0, 0.975, 0.010)], [0.202, 0.208, 0.216],
                 [0.186, 0.192, 0.200], segs=28, tampa0=False, tampa1=False, linhas=[R["ouro"]] * 2, ref=(1, 0, 0))
    P.solidify(aro, 0.022); P.bevel(aro, 0.004); P.aplicar(aro)
    add("cabeca", aro, 0.010)
    alm = P.elips("coroa_almofada", (0, 0.950, 0.010), (0.178, 0.066, 0.166), R["vermelho"], seg=18, an=8)
    add("cabeca", alm, 0.0)
    n = 7
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        px, pz = 0.210 * math.sin(a), 0.196 * math.cos(a) + 0.010
        alt = 1.100 if k % 2 == 0 else 1.062
        sp = lamina("coroa_ponta", [(px, 0.965, pz), (px * 1.01, (0.965 + alt) / 2, pz * 1.01), (px * 1.02, alt, pz * 1.02)],
                    [0.052, 0.036, 0.003], 0.020, R["ouro"], ref=(0, 0, 1) if abs(math.cos(a)) < 0.7 else (1, 0, 0), segs=6)
        add("cabeca", sp, 0.009)
    jo = P.elips("coroa_joia", (0, 0.945, 0.212), (0.034, 0.034, 0.016), R["vermelho"], seg=12, an=8)
    add("cabeca", jo, 0.006)
    # gorjal de ouro com pingente de safira
    col = P.toro("colar", (0, 0.612, 0.020), 0.204, 0.180, 0.034, R["ouro"], segs=32, segm=8, M=P.HORIZ)
    add("tronco", col, 0.010)
    pg = P.elips("joia_colar", (0, 0.575, 0.205), (0.046, 0.058, 0.022), R["azul"], seg=12, an=8)
    add("tronco", pg, 0.007)

    # capa vermelha com barra de pelo
    def capa_fn(t0, t1):
        def f(s, t):
            tt = P.lerp(t0, t1, t)
            y = P.lerp(0.640, 0.095, tt)
            th = math.radians(P.lerp(-86, 86, s))
            off = 0.050 + 0.22 * tt * tt
            return ((rx_em(y) + off) * math.sin(th), y, -(rz_em(y) + off) * math.cos(th) + zo_em(y) - 0.005)
        return f
    cp = P.folha("capa", capa_fn(0.0, 0.88), 18, 10, R["vermelho"])
    P.solidify(cp, 0.016); P.bevel(cp, 0.003); P.aplicar(cp)
    add("tronco", cp, 0.010)
    pl = P.folha("capa_pelo", capa_fn(0.88, 1.0), 18, 2, R["pelo"])
    P.solidify(pl, 0.030); P.bevel(pl, 0.006); P.aplicar(pl)
    add("tronco", pl, 0.010)
    # cetro-lança na nadadeira direita (-x)
    x, z = -0.600, 0.100
    ce = P.tubo("cetro", [(x, 0.030, z), (x, 0.450, z), (x, 0.780, z)], [0.017] * 3, [0.017] * 3, segs=10,
                linhas=[R["ouro"]] * 2, ref=(1, 0, 0))
    P.subdiv(ce, 1); P.aplicar(ce)
    add("mao", ce, 0.009)
    ponta = lamina("cetro_lamina", [(x, 0.760, z), (x, 0.860, z), (x, 0.985, z)], [0.050, 0.042, 0.004], 0.014,
                   R["prata"], ref=(0, 0, 1), segs=8)
    add("mao", ponta, 0.009)
    gem = P.elips("cetro_gema", (x, 0.760, z + 0.032), (0.030, 0.030, 0.016), R["vermelho"], seg=10, an=8)
    add("mao", gem, 0.005)
    anel = P.toro("cetro_anel", (x, 0.730, z), 0.034, 0.034, 0.014, R["ouro"], segs=14, segm=6, M=P.HORIZ)
    add("mao", anel, 0.006)


def skin_surfista(add, c):
    R = P.ROW
    c.iris = "azul"
    cara(add, c, brow="prancha", crista="corpo2", crista_ponta="turquesa")
    # óculos escuros empurrados para a testa (olhos livres)
    for lado in (1, -1):
        p, n = P.projetar(c.bvh_cab, 0.105 * lado, 0.900, 0.0)
        M = P.base_de(n) @ Matrix.Rotation(0.22 * lado, 3, "Z")
        le = P.elips("lente", p + n * 0.030, (0.088, 0.050, 0.030), R["lente"], M=M, seg=16, an=10)
        add("cabeca", le, 0.010)
        br = P.elips("lente_brilho", p + n * 0.030 + M @ Vector((-0.032, 0.018, 0.026)), (0.024, 0.008, 0.006),
                     R["turquesa"], M=M @ Matrix.Rotation(-0.5, 3, "Z"), seg=8, an=6)
        add("cabeca", br, 0.0)
        tm = P.tubo("haste", [(0.185 * lado, 0.905, 0.200), (0.285 * lado, 0.915, 0.120), (0.318 * lado, 0.915, 0.020)],
                    [0.010] * 3, [0.010] * 3, segs=6, linhas=[R["prancha"]] * 2, ref=(0, 1, 0))
        add("cabeca", tm, 0.005)
    pt = P.caixa("ponte", (0, 0.905, 0.268), (0.060, 0.020, 0.020), R["prancha"], bev=0.004)
    add("cabeca", pt, 0.005)
    # boia no quadril (anel turquesa com listras brancas) e bandoleira
    boia = P.toro("boia", (0, 0.215, 0.0), 0.330, 0.285, 0.056, R["turquesa"], segs=40, segm=10, rz=0.056, M=P.HORIZ,
                  linha_fn=lambda i: R["branco"] if (i // 4) % 4 == 3 else R["turquesa"])
    add("tronco", boia, 0.012)
    # prancha-lâmina na nadadeira esquerda (+x), ponta afiada
    ys = [0.040, 0.100, 0.200, 0.360, 0.540, 0.720, 0.850, 0.950, 1.030, 1.080]
    wd = [0.040, 0.092, 0.116, 0.122, 0.122, 0.114, 0.094, 0.062, 0.030, 0.004]
    lin = [R["prancha"], R["prancha"], R["creme"], R["creme"], R["prancha"], R["prancha"], R["turquesa"],
           R["turquesa"], R["prancha"]]
    ang = math.radians(8)
    cx = 0.600
    pts = [(cx + (y - 0.5) * math.sin(ang), 0.5 + (y - 0.5) * math.cos(ang), 0.080) for y in ys]
    pr = P.tubo("prancha", pts, wd, [0.030] * len(ys), segs=16, linhas=lin, ref=(0, 0, 1))
    P.subdiv(pr, 1); P.aplicar(pr)
    add("mao", pr, 0.011)
    qu = P.caixa("quilha", (cx - 0.014, 0.080, 0.080 - 0.045), (0.014, 0.080, 0.090), R["preto"], bev=0.004,
                 M=Matrix.Rotation(-ang, 3, "Z"))
    add("mao", qu, 0.006)


def skin_nerd(add, c):
    R = P.ROW
    c.iris = "verde"
    cara(add, c, brow="armacao", crista="corpo2", crista_ponta="creme")
    # óculos de armação grossa, retangulares (4 barras por olho) sem tampar a íris
    for lado in (1, -1):
        p, n = P.projetar(c.bvh_cab, OLHO_X * lado, OLHO_Y, 0.0)
        M = P.base_de(n) @ Matrix.Rotation(0.12 * lado, 3, "Z")
        for dx, dy, w, h in ((0, 0.103, 0.200, 0.024), (0, -0.103, 0.200, 0.024), (0.100, 0, 0.024, 0.230),
                             (-0.100, 0, 0.024, 0.230)):
            b = P.caixa("armacao", p + n * 0.030 + M @ Vector((dx * 0.82, dy * 0.82, 0)), (w * 0.82, h * 0.82, 0.032), R["armacao"],
                        M=M, bev=0.007)
            add("cabeca", b, 0.007)
    pt = P.caixa("ponte", (0, OLHO_Y + 0.020, 0.318), (0.070, 0.024, 0.026), R["armacao"], bev=0.006)
    add("cabeca", pt, 0.006)
    for lado in (1, -1):
        hs = P.tubo("haste", [(0.230 * lado, OLHO_Y + 0.020, 0.280), (0.310 * lado, OLHO_Y + 0.020, 0.170),
                              (0.325 * lado, OLHO_Y + 0.020, 0.040)], [0.014] * 3, [0.014] * 3, segs=6,
                    linhas=[R["armacao"]] * 2, ref=(0, 1, 0))
        add("cabeca", hs, 0.006)
    # gravata vermelha em ponta
    def grav(s, t):
        y = P.lerp(0.598, 0.255, t)
        if t < 0.12:
            w = P.lerp(0.024, 0.020, t / 0.12)
        elif t < 0.88:
            w = P.lerp(0.020, 0.060, (t - 0.12) / 0.76)
        else:
            w = P.lerp(0.060, 0.0, (t - 0.88) / 0.12)
        p, n = P.projetar(c.bvh, P.lerp(-1, 1, s) * w, y, 0.018)
        return (p.x, p.y, p.z)
    gr = P.folha("gravata", grav, 4, 24, R["vermelho"])
    P.solidify(gr, 0.014); P.bevel(gr, 0.003); P.aplicar(gr)
    add("tronco", gr, 0.008)
    # bolsa a tiracolo (faixa diagonal + bolsa lateral)
    def faixa(s, t):
        a = P.lerp(0.0, 1.0, t)
        x = P.lerp(0.255, -0.215, a)
        y = P.lerp(0.585, 0.205, a)
        w = 0.030
        p, n = P.projetar(c.bvh, x + P.lerp(-w, w, s) * 0.6, y + P.lerp(w, -w, s) * 0.8, 0.014)
        return (p.x, p.y, p.z)
    fa = P.folha("faixa", faixa, 3, 20, R["armacao"])
    P.solidify(fa, 0.014); P.bevel(fa, 0.003); P.aplicar(fa)
    add("tronco", fa, 0.007)
    fv = P.caixa("fivela", (-0.020, 0.395, 0.268), (0.050, 0.050, 0.020), R["prata"], bev=0.005)
    add("tronco", fv, 0.005)
    # calculadora-escudo na nadadeira esquerda (+x)
    M = Matrix.Rotation(-0.14, 3, "Z")
    cc = Vector((0.600, 0.290, 0.105))

    def lc(dx, dy, dz):
        return cc + M @ Vector((dx, dy, dz))
    cb = P.caixa("calc", cc, (0.190, 0.255, 0.050), R["cinza"], M=M, bev=0.012)
    add("mao", cb, 0.009)
    te = P.caixa("calc_tela", lc(0, 0.078, 0.027), (0.146, 0.062, 0.008), R["tela"], M=M)
    add("mao", te, 0.0)
    for i in range(3):
        for j in range(3):
            cor = "laranja" if i == 2 and j == 2 else ("branco" if (i + j) % 2 else "creme")
            bt = P.caixa("calc_botao", lc(-0.050 + 0.050 * j, 0.012 - 0.050 * i, 0.028), (0.038, 0.034, 0.012), R[cor], M=M,
                         bev=0.004)
            add("mao", bt, 0.0)


def skin_natal(add, c):
    R = P.ROW
    c.iris = "verde"
    cara(add, c, brow="vermelho", crista="corpo2", crista_ponta="branco")
    # gorro longo e pontudo, caído para trás com a ponta curvada; faixa e pompom de pelo
    cam = [(0, 0.915, -0.005), (0, 0.985, -0.030), (0.005, 1.060, -0.075), (0.035, 1.115, -0.140), (0.095, 1.130, -0.215),
           (0.170, 1.100, -0.275), (0.235, 1.045, -0.310)]
    gor = P.tubo("gorro", cam, [0.215, 0.196, 0.160, 0.118, 0.080, 0.044, 0.008], [0.215, 0.196, 0.160, 0.118, 0.080, 0.044, 0.008],
                 segs=26, linhas=[R["vermelho"]] * 6, ref=(1, 0, 0))
    P.subdiv(gor, 1); P.aplicar(gor)
    add("cabeca", gor, 0.012)
    faixa = P.toro("gorro_faixa", (0, 0.896, 0.000), 0.250, 0.238, 0.044, R["pelo"], segs=32, segm=10, M=P.HORIZ)
    add("cabeca", faixa, 0.011)
    pom = P.elips("pompom", (0.250, 1.030, -0.322), (0.062, 0.062, 0.062), R["pelo"], seg=14, an=10)
    add("cabeca", pom, 0.010)
    # azevinho na faixa
    for dx, dz in ((-0.14, 0.215), (-0.07, 0.235)):
        fo = P.elips("azevinho", (dx, 0.915, dz), (0.036, 0.016, 0.050), R["verde"], seg=8, an=6,
                     M=Matrix.Rotation(0.6 if dx < -0.1 else -0.6, 3, "Y"))
        add("cabeca", fo, 0.005)
    for dx in (-0.105, -0.095):
        bb = P.elips("baga", (dx, 0.925, 0.250), (0.020, 0.020, 0.020), R["vermelho"], seg=8, an=6)
        add("cabeca", bb, 0.0)
    # cachecol verde listrado com ponta comprida
    esc = P.toro("cachecol", (0, 0.612, 0.020), 0.236, 0.205, 0.050, R["verde"], segs=36, segm=10,
                 linha_fn=lambda i: R["branco"] if (i // 3) % 3 == 2 else R["verde"], rz=0.046, M=P.HORIZ)
    add("tronco", esc, 0.012)
    pts = [(0.130, 0.595, 0.265), (0.165, 0.520, 0.288), (0.172, 0.420, 0.292), (0.162, 0.320, 0.286), (0.150, 0.240, 0.278)]
    ponta = P.tubo("cachecol_ponta", pts, [0.056, 0.062, 0.062, 0.062, 0.062], [0.018, 0.020, 0.020, 0.020, 0.020], segs=10,
                   linhas=[R["verde"], R["branco"], R["verde"], R["branco"]], ref=(0, 0, 1))
    P.subdiv(ponta, 1); P.aplicar(ponta)
    add("tronco", ponta, 0.010)
    # bengala-doce em lança na nadadeira direita (-x)
    x, z = -0.600, 0.100
    cam = [(x, 0.040, z), (x, 0.200, z), (x, 0.360, z), (x, 0.520, z), (x, 0.660, z)]
    bg = P.tubo("bengala", cam, [0.022] * 5, [0.022] * 5, segs=10,
                linhas=[R["vermelho"], R["branco"], R["vermelho"], R["branco"]], ref=(1, 0, 0))
    P.subdiv(bg, 1); P.aplicar(bg)
    add("mao_d", bg, 0.010)
    gancho = P.tubo("bengala_gancho", [(x, 0.655, z), (x - 0.030, 0.720, z), (x - 0.100, 0.755, z), (x - 0.165, 0.720, z),
                                       (x - 0.185, 0.655, z)], [0.022] * 5, [0.022] * 5, segs=10,
                    linhas=[R["vermelho"], R["branco"], R["vermelho"], R["branco"]], ref=(0, 0, 1))
    P.subdiv(gancho, 1); P.aplicar(gancho)
    add("mao_d", gancho, 0.010)
    # presente na nadadeira esquerda (+x)
    cc = Vector((0.610, 0.285, 0.100))
    M = Matrix.Rotation(-0.10, 3, "Z")

    def lc(dx, dy, dz):
        return cc + M @ Vector((dx, dy, dz))
    cx = P.caixa("presente", cc, (0.205, 0.185, 0.185), R["azul"], M=M, bev=0.010)
    add("mao", cx, 0.010)
    f1 = P.caixa("fita_v", cc, (0.040, 0.194, 0.194), R["ouro"], M=M, bev=0.003)
    add("mao", f1, 0.0)
    f2 = P.caixa("fita_h", cc, (0.214, 0.040, 0.194), R["ouro"], M=M, bev=0.003)
    add("mao", f2, 0.0)
    for lado in (1, -1):
        la = P.elips("laco", lc(0.046 * lado, 0.112, 0.0), (0.054, 0.032, 0.024), R["ouro"],
                     M=M @ Matrix.Rotation(0.55 * lado, 3, "Z"), seg=10, an=8)
        add("mao", la, 0.007)


SKINS = {"classico": skin_classico, "imperador": skin_imperador, "surfista": skin_surfista,
         "nerd": skin_nerd, "natal": skin_natal}
ACC = {"classico": "gelo", "imperador": "ouro", "surfista": "turquesa", "nerd": "azul", "natal": "vermelho"}


def construir(skin):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    partes = {"corpo": [], "cabeca": [], "tronco": [], "mao": [], "mandibula": []}

    def add(grupo, ob, t, plano=False, vies=None):
        P.uv_toon(ob, plano, vies=vies)
        partes.setdefault(grupo, []).append((ob, t))
        return ob

    c = corpo_base(partes, add, ACC[skin])
    SKINS[skin](add, c)
    return partes, c
