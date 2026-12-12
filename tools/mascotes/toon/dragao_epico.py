#!/usr/bin/env python3
"""Dragões "épicos" (negro e vermelho): corpo heroico bípede de proporção chibi, para `dragao.py`.

Não roda sozinho: `dragao.gerar()` chama `gerar()` daqui para as skins em `EPICOS`, passando o próprio módulo
(`iniciar(D)`) para compartilhar paleta (ROW), helpers (tubo, folha, casco...) e o exportador (`normalizar_e_montar`).
Mesma base de corpo nas duas skins ("irmãos"); mudam paleta, chifres, olhos, ornamentos (prata x ouro), ponta da cauda.

Peças: crânio + focinho comprido e anguloso + mandíbula, coroa de chifres em leque, nadadeiras de bochecha, peito
estufado com gema engastada, placas da barriga, gorjal, ombreiras, braceletes, cinto, grevas, braços/pernas com garras,
asas grandes recortadas (membrana + osso + 4 dedos + veios luminosos), cauda longa com lâmina, espinhos dorsais, veios.
"""
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

D = None   # módulo dragao (injetado)
ESC_CAB = 1.0
EPICOS = ("negro", "vermelho")

COMUM_EXTRA = ["metal", "metal2", "gema", "veio", "veio2", "chama", "chama2", "lamina", "lamina2"]

PALETAS = {
    "negro": dict(
        pele="25324D", barriga="7482AD", barriga2="5C6A97", focinho="33476E", chifre="CFC8EE", asa="40227E",
        osso="1B2338", espinho="B9C3D8", rubor="000000", iris="FFC933", metal="B6C0D4", metal2="5C6888",
        gema="A63CFF", veio="C27DFF", veio2="F2DEFF", chama="9B5BFF", chama2="EBCBFF", lamina="6A3FD6", lamina2="B58CFF"),
    "vermelho": dict(
        pele="D1262F", barriga="FBE6B0", barriga2="F2C25E", focinho="DE3B36", chifre="3D2B36", asa="FF8A2A",
        osso="8F1822", espinho="F6C445", rubor="000000", iris="FFE24A", metal="F5C23E", metal2="C58A1D",
        gema="FF7412", veio="FFB020", veio2="FFF08A", chama="FF4A1C", chama2="FFE066", lamina="E8590C", lamina2="FFC83A", fogo_a="FFB22E", fogo_b="FFF3A0"),
}
BRILHO_CUSTOM = {
    "negro": {"pele": "5B7AAE", "barriga": "9AA6CE", "barriga2": "8591BC", "focinho": "6B8EC4", "asa": "6A3DB8",
              "osso": "42618F", "chifre": "F4F0FF", "espinho": "EEF2FA", "metal": "F0F4FF", "metal2": "9AA6C6",
              "gema": "D9A0FF", "lamina": "A98BFF", "lamina2": "E3D2FF"},
    "vermelho": {"pele": "F2593F", "barriga": "FFF6D8", "barriga2": "FFE08F", "focinho": "F5704B", "asa": "FFB74F",
                 "osso": "CC3B3B", "chifre": "74595F", "espinho": "FFE27E", "metal": "FFE486", "metal2": "E2AE3A",
                 "gema": "FFB04D", "lamina": "FF9A3A", "lamina2": "FFF0A0"},
}
TINTAS = {"negro": ((0.62, 0.70, 0.88), (0.36, 0.42, 0.66)), "vermelho": ((0.80, 0.60, 0.72), (0.56, 0.36, 0.56))}

CONFIG = {
    "negro": dict(
        olho_ang=14, olho_corte=0.62, chifre_x=1.0, lamina="lamina", veio_asa="veio", chama_cauda=False, gema_cor="gema"),
    "vermelho": dict(
        olho_ang=17, olho_corte=0.58, chifre_x=1.0, lamina="lamina", veio_asa="veio2", chama_cauda=True, gema_cor="gema"),
}

# nomes dos helpers de dragao.py usados aqui (ligados em iniciar)
_USADOS = ("tubo folha poligonos solidify bevel aplicar subdiv bvh_de projetar projetar_atras uv_toon uv_const objeto V "
           "G lerp espinho cristal chama disco decal risco R unit mod juntar ntris partir_objeto elipsoide_eixos escalar_cabeca cabeca_ponto").split()


def iniciar(dragao):
    global D
    D = dragao
    g = globals()
    for n in _USADOS:
        g[n] = getattr(D, n)
    for sk, pal in PALETAS.items():
        D.SKINS[sk] = dict(pal)
    D.BRILHO.update({"metal", "metal2", "gema", "chama", "chama2", "lamina", "lamina2"})
    D.PLANAS.update({"veio", "veio2", "fogo_a", "fogo_b"})
    for sk, c in BRILHO_CUSTOM.items():
        D.BRILHO_CUSTOM[sk] = dict(c)
    D.TINTAS.update(TINTAS)
    D.COMUM_EPICO = list(COMUM_EXTRA)
    # as linhas extras entram depois das comuns, na ordem do dict da paleta (preparar_paleta já faz isso)


def elip_rot(bm, centro, n, raios, row, ang=0.0, corte_topo=None, off=(0, 0, 0)):
    """Como elipsoide_sup, com o plano local girado `ang` graus em volta da normal (olhos inclinados)."""
    n = unit(n)
    xa = Vector((0, 1, 0)).cross(n)
    if xa.length < 1e-4:
        xa = Vector((1, 0, 0))
    xa.normalize()
    ya = n.cross(xa).normalized()
    a = math.radians(ang)
    xr = xa * math.cos(a) + ya * math.sin(a)
    yr = -xa * math.sin(a) + ya * math.cos(a)
    M = Matrix(((xr.x, yr.x, n.x), (xr.y, yr.y, n.y), (xr.z, yr.z, n.z)))
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=10, v_segments=6, radius=1.0)
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    mp = {}
    for v in tmp.verts:
        lx, ly, lz = v.co.x * raios[0], v.co.y * raios[1], v.co.z * raios[2]
        if corte_topo is not None:
            ly = min(ly, corte_topo * raios[1])
        q = M @ Vector((lx + off[0], ly + off[1], lz + off[2])) + Vector(centro)
        mp[v] = bm.verts.new(V(q))
    for f in tmp.faces:
        nf = bm.faces.new([mp[v] for v in f.verts])
        nf.material_index = row
    tmp.free()


def criar_olhos(skin, olhos_def):
    cfg = CONFIG[skin]
    res = []
    for lado, p, n in olhos_def:
        bm = bmesh.new()
        k = ESC_CAB * 1.05
        rx_, ry_, d = 0.052 * k, 0.056 * k, 0.020 * k
        ang = cfg["olho_ang"] * lado
        centro = p - n * 0.002
        # íris dourada com tampa (pálpebra) reta e inclinada: olhar intenso
        elip_rot(bm, centro, n, (rx_, ry_, d), R("iris"), ang, corte_topo=cfg["olho_corte"])
        elip_rot(bm, centro, n, (rx_ * 0.30, ry_ * 0.82, d), R("preto"), ang, corte_topo=cfg["olho_corte"],
                 off=(0, -ry_ * 0.04, d * 0.22))
        elip_rot(bm, centro, n, (rx_ * 0.26, ry_ * 0.22, d * 0.38), R("branco"), ang,
                 off=(-rx_ * 0.30, -ry_ * 0.05, d * 0.9))
        ob = objeto("olho_e" if lado == 1 else "olho_d", bm)
        uv_const(ob)
        res.append((ob, centro))
    return res


def caminho_pt(P, t):
    """Ponto numa polilinha por parâmetro t em [0, len-1]."""
    i = min(int(t), len(P) - 2)
    return Vector(P[i]).lerp(Vector(P[i + 1]), t - i)


def construir(skin, verbose=False):
    cfg = CONFIG[skin]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    partes = {"corpo": [], "acc_cabeca": [], "acc_mao": [], "acc_corpo": [], "mandibula": []}
    olhos_def = []
    D.HEAD_OBS.clear()

    def add(grupo, ob, t, const=False, head=False):
        if not const:
            uv_toon(ob)
        partes[grupo].append((ob, t))
        if head:
            D.HEAD_OBS.append(ob)
        return ob

    def suave(ob, n=1):
        subdiv(ob, n)
        aplicar(ob)
        return ob

    metal, metal2 = R("metal"), R("metal2")

    # ================================================= cabeça
    ys = [0.595, 0.63, 0.68, 0.74, 0.80, 0.855, 0.90, 0.925]
    rx = [0.09, 0.145, 0.19, 0.21, 0.216, 0.203, 0.162, 0.075]
    rz = [0.08, 0.13, 0.168, 0.184, 0.186, 0.173, 0.14, 0.065]
    zo = [0.0, 0.0, 0.01, 0.02, 0.025, 0.025, 0.02, 0.0]
    cab = tubo("cranio", [(0, y, z) for y, z in zip(ys, zo)], rx, rz, segs=12, linhas=[R("pele")] * 7)
    suave(cab)
    add("corpo", cab, 0.012, head=True)

    # focinho comprido e anguloso (seção octogonal, subdiv leve) + mandíbula
    zs = [0.09, 0.16, 0.23, 0.30, 0.355, 0.39]
    yf = [0.742, 0.737, 0.727, 0.716, 0.706, 0.70]
    foc = tubo("focinho", [(0, y, z) for y, z in zip(yf, zs)],
               [0.118, 0.110, 0.099, 0.088, 0.074, 0.050], [0.098, 0.090, 0.080, 0.070, 0.058, 0.040], segs=8,
               linhas=[R("focinho")] * 5, ref=(0, 1, 0))
    suave(foc)
    bvh_cabeca = bvh_de(cab)
    bvh_cara = bvh_de(cab, foc)
    # boca: o focinho é cortado por um plano levemente inclinado; a parte de baixo é a mandibula (objeto próprio,
    # dobradiça no canto de trás da boca); as tampas do corte são o interior escuro
    z0, zp = 0.09, 0.39
    yc0, yc1 = 0.708, 0.688
    inc = (yc1 - yc0) / (zp - z0)
    sup, inf = D.partir_objeto(foc, (0, yc0, z0), (0, 1, -inc), 0.005, R("boca"), R("boca"))
    bpy.data.objects.remove(foc)
    add("corpo", sup, 0.010, head=True)
    add("mandibula", inf, 0.009, head=True)
    D.DOBRADICA["p"] = Vector((0.0, yc0 + inc * 0.04, 0.13))
    cav = bmesh.new()
    D.elipsoide_eixos(cav, (0.0, yc0 + inc * 0.12, 0.20), (0.075, 0.034, 0.06), R("boca"))
    add("corpo", objeto("cavidade", cav), 0.0, True, True)
    lg = bmesh.new()
    D.elipsoide_eixos(lg, (0.0, yc0 + inc * 0.22 - 0.002, 0.255), (0.044, 0.016, 0.085), R("lingua"))
    add("mandibula", objeto("lingua", lg), 0.0, head=True)

    # sobrancelhas grossas (osso supraorbital) para o olhar intenso
    for lado in (1, -1):
        pts = []
        for x, y in ((0.035, 0.905), (0.09, 0.915), (0.15, 0.90), (0.19, 0.872)):
            p, n = projetar(bvh_cabeca, x * lado, y, 0.004)
            pts.append(tuple(p))
        sb = tubo("sobr", pts, [0.022, 0.026, 0.023, 0.012], [0.020, 0.022, 0.018, 0.010], segs=8,
                  linhas=[R("pele")] * 3)
        suave(sb)
        add("corpo", sb, 0.007, head=True)

    # ================================================= tronco: peito estufado
    # (começa entre as pernas e termina dentro da cabeça: o maior volume de caixa entre as ilhas centrais é o tronco)
    ty = [0.13, 0.20, 0.26, 0.33, 0.40, 0.47, 0.53, 0.575, 0.605, 0.66]
    tz = [-0.02, -0.02, -0.01, 0.0, 0.02, 0.05, 0.05, 0.03, 0.02, 0.02]
    trx = [0.085, 0.12, 0.135, 0.15, 0.175, 0.205, 0.195, 0.15, 0.11, 0.09]
    trz = [0.075, 0.10, 0.115, 0.125, 0.145, 0.168, 0.145, 0.115, 0.09, 0.075]
    tro = tubo("tronco", [(0, y, z) for y, z in zip(ty, tz)], trx, trz, segs=14, linhas=[R("pele")] * 9)
    suave(tro)
    add("corpo", tro, 0.012)
    bvh_tronco = bvh_de(tro)
    bvh_costas = bvh_de(tro, cab)

    # placas da barriga (alternadas), afuniladas para o peito
    nplacas = 5
    y0, y1 = 0.205, 0.45
    for i in range(nplacas):
        ya = lerp(y0, y1, i / nplacas)
        yb = lerp(y0, y1, (i + 1) / nplacas) + 0.004

        def placa(s, t, ya=ya, yb=yb):
            y = lerp(ya, yb, t)
            u = (y - y0) / (y1 - y0)
            w = 0.112 * (1.0 - 0.18 * u) * (0.78 + 0.22 * math.sin(math.pi * min(1.0, 0.25 + 0.75 * u))) + 0.012
            x = lerp(-1, 1, s) * w
            p, n = projetar(bvh_tronco, x, y, 0.004)
            return tuple(p)
        pl = folha("placa", placa, 6, 2, R("barriga") if i % 2 == 0 else R("barriga2"))
        solidify(pl, 0.005)
        aplicar(pl)
        add("corpo", pl, 0.0)

    # gema do peito engastada (moldura de metal + gema + brilho)
    gem_y = 0.497
    add("corpo", decal("moldura", bvh_tronco, 0.0, gem_y, (0.060, 0.068, 0.020), metal, aprof=0.006), 0.0, True)
    add("corpo", decal("gema", bvh_tronco, 0.0, gem_y, (0.041, 0.049, 0.027), R(cfg["gema_cor"]), aprof=0.004), 0.0, True)
    add("corpo", decal("brilho", bvh_tronco, -0.012, gem_y + 0.016, (0.012, 0.016, 0.030), R("veio2"), aprof=0.004),
        0.0, True)

    # gorjal (colar de metal) e cinto
    gor = tubo("gorjal", [(0, 0.585, 0.02), (0, 0.598, 0.02), (0, 0.612, 0.02)], [0.150, 0.158, 0.146],
               [0.128, 0.134, 0.122], segs=14, linhas=[metal, metal], tampa0=False, tampa1=False)
    suave(gor)
    add("acc_corpo", gor, 0.008)
    cin = tubo("cinto", [(0, 0.262, -0.012), (0, 0.277, -0.012), (0, 0.292, -0.012)], [0.147, 0.152, 0.144],
               [0.127, 0.132, 0.124], segs=14, linhas=[metal2, metal2], tampa0=False, tampa1=False)
    suave(cin)
    add("acc_corpo", cin, 0.008)
    fiv = decal("fivela", bvh_tronco, 0.0, 0.277, (0.034, 0.030, 0.014), metal, aprof=0.002)
    add("acc_corpo", fiv, 0.0, True)

    # ================================================= pernas e pés
    for lado in (1, -1):
        x = 0.098 * lado
        per = tubo("perna", [(x, 0.25, 0.0), (x * 1.10, 0.17, 0.035), (x * 1.14, 0.095, 0.035), (x * 1.14, 0.05, 0.04)],
                   [0.092, 0.082, 0.066, 0.060], [0.088, 0.080, 0.064, 0.058], segs=10, linhas=[R("pele")] * 3)
        suave(per)
        add("corpo", per, 0.010)
        xp = x * 1.14
        pe = tubo("pe", [(xp, 0.036, z) for z in (-0.03, 0.04, 0.11, 0.17, 0.205)],
                  [0.066, 0.082, 0.082, 0.066, 0.036], [0.036, 0.038, 0.036, 0.030, 0.018], segs=10,
                  linhas=[R("pele")] * 4, ref=(0, 1, 0))
        suave(pe)
        add("corpo", pe, 0.010)
        for dx in (-0.042, 0.0, 0.042):
            g = espinho("garra", (xp + dx * 0.9, 0.034, 0.192), (dx * 1.4, -0.08, 1.0), 0.052, 0.017, R("chifre"),
                        segs=6)
            add("corpo", g, 0.006)
        # greva (bracelete de tornozelo)
        gv = tubo("greva", [(xp, 0.085, 0.036), (xp, 0.10, 0.036), (xp, 0.115, 0.036)], [0.072, 0.080, 0.070],
                  [0.070, 0.078, 0.068], segs=12, linhas=[metal, metal], tampa0=False, tampa1=False)
        add("acc_corpo", gv, 0.007)

    # ================================================= braços, ombreiras, braceletes, garras
    maos = {}
    for lado in (1, -1):
        cam = [(0.17 * lado, 0.50, 0.0), (0.225 * lado, 0.465, 0.025), (0.262 * lado, 0.415, 0.055),
               (0.282 * lado, 0.36, 0.09), (0.288 * lado, 0.31, 0.125), (0.282 * lado, 0.272, 0.158)]
        r = [0.064, 0.060, 0.056, 0.054, 0.052, 0.040]
        bra = tubo("braco", cam, r, r, segs=10, linhas=[R("pele")] * 5)
        suave(bra)
        add("corpo", bra, 0.010)
        maos[lado] = Vector(cam[-1])
        for k in (-1, 0, 1):
            base = (cam[-1][0], cam[-1][1] - 0.004, cam[-1][2] + 0.024 * k + 0.004)
            g = espinho("garra", base, (0.25 * lado, -0.55, 0.55 + 0.35 * k), 0.052, 0.015, R("chifre"), segs=6)
            add("corpo", g, 0.006)
        # bracelete no antebraço
        ca = caminho_pt(cam, 3.45)
        da = (caminho_pt(cam, 3.7) - caminho_pt(cam, 3.2)).normalized()
        br = tubo("bracelete", [tuple(ca - da * 0.04), tuple(ca), tuple(ca + da * 0.04)], [0.068, 0.076, 0.068],
                  [0.068, 0.076, 0.068], segs=12, linhas=[metal, metal2], tampa0=False, tampa1=False)
        add("acc_mao", br, 0.007)
        # ombreira: domo em 3 anéis + ponta
        c0 = Vector((0.185 * lado, 0.525, 0.0))
        dd = Vector((0.92 * lado, 0.38, 0.0)).normalized()
        pts = [tuple(c0 + dd * s) for s in (-0.02, 0.03, 0.075, 0.115, 0.14)]
        om = tubo("ombreira", pts, [0.092, 0.115, 0.105, 0.068, 0.016], [0.092, 0.115, 0.105, 0.068, 0.016], segs=10,
                  linhas=[metal, metal, metal2, metal2], ref=(0, 0, 1))
        add("acc_mao", om, 0.008)
        pont = espinho("ombreira_ponta", tuple(c0 + dd * 0.125 + Vector((0, 0.02, 0.0))), (0.35 * lado, 1.0, 0.1), 0.075,
                       0.026, R("espinho"), segs=8)
        add("acc_mao", pont, 0.006)

    # ================================================= nadadeiras de bochecha
    for lado in (1, -1):
        for (a, b, c, esc) in (((0.19, 0.79, 0.0), (0.265, 0.80, -0.06), (0.35, 0.83, -0.12), 1.0),
                               ((0.17, 0.725, 0.0), (0.225, 0.715, -0.05), (0.285, 0.715, -0.09), 0.6)):
            pts = [(a[0] * lado, a[1], a[2]), (b[0] * lado, b[1], b[2]), (c[0] * lado, c[1], c[2])]
            ore = tubo("bochecha", pts, [0.052 * esc, 0.036 * esc, 0.004], [0.014, 0.011, 0.003], segs=8,
                       linhas=[R("asa")] * 2)
            suave(ore)
            add("corpo", ore, 0.007, head=True)

    # ================================================= coroa de chifres em leque
    chifres = [
        ([(0.10, 0.885, -0.01), (0.135, 0.955, -0.05), (0.165, 1.03, -0.12), (0.165, 1.095, -0.22), (0.135, 1.13, -0.32)],
         [0.060, 0.054, 0.040, 0.024, 0.004]),
        ([(0.155, 0.855, -0.02), (0.22, 0.89, -0.06), (0.28, 0.94, -0.13), (0.32, 1.0, -0.22)],
         [0.046, 0.040, 0.026, 0.004]),
        ([(0.08, 0.925, 0.07), (0.092, 0.975, 0.065), (0.09, 1.025, 0.04)], [0.030, 0.022, 0.004]),
    ]
    for lado in (1, -1):
        for pts, rr in chifres:
            P = [(x * lado, y, z) for x, y, z in pts]
            ch = tubo("chifre", P, rr, rr, segs=8, linhas=[R("chifre")] * (len(P) - 1))
            suave(ch)
            add("corpo", ch, 0.009, head=True)
    # crista central
    cr = espinho("crista", (0.0, 0.915, 0.01), (0.0, 1.0, -0.25), 0.095, 0.034, R("chifre"), segs=8)
    add("corpo", cr, 0.008, head=True)

    # ================================================= asas grandes
    asa = dict(raiz=(0.09, 0.52, -0.12), cot=(0.25, 0.70, -0.17), pulso=(0.39, 0.90, -0.22),
               pontas=[(0.47, 1.085, -0.30), (0.72, 0.99, -0.34), (0.80, 0.78, -0.35), (0.68, 0.55, -0.31)],
               inner=(0.14, 0.335, -0.215), sag=0.24)
    for lado in (1, -1):
        def Mx(p):
            return (p[0] * lado, p[1], p[2])
        Rr, Wr, A = asa["raiz"], asa["pulso"], asa["inner"]
        tips = asa["pontas"]
        perim = [Mx(t) for t in tips] + [Mx(A), Mx((Rr[0] + 0.03, Rr[1] - 0.03, Rr[2] - 0.02))]
        Wm = Mx(Wr)
        nseg = len(perim) - 1
        per = 4

        def mem(s, t, perim=perim, Wm=Wm, nseg=nseg, tips=tips):
            sg = s * nseg
            i = min(int(sg), nseg - 1)
            u = sg - i
            a, b = Vector(perim[i]), Vector(perim[i + 1])
            p = a.lerp(b, u)
            sag = asa["sag"] * math.sin(math.pi * u) * (1.0 if i < len(tips) - 1 else 0.35)
            p = p + (Vector(Wm) - p) * sag
            q = Vector(Wm) + (p - Vector(Wm)) * t
            q.z += 0.02 * math.sin(math.pi * t) * math.sin(math.pi * s)
            return tuple(q)
        me = folha("membrana", mem, nseg * per, 3, R("asa"))
        solidify(me, 0.008)
        bevel(me, 0.0025)
        aplicar(me)
        add("corpo", me, 0.007)
        Rm, cot = Vector(Mx(Rr)), Vector(Mx(asa["cot"]))
        ab = tubo("asa_osso", [tuple(Rm), tuple(cot), tuple(Vector(Wm))], [0.046, 0.034, 0.028], [0.046, 0.034, 0.028],
                  segs=8, linhas=[R("osso")] * 2)
        suave(ab)
        add("corpo", ab, 0.007)
        for t in tips:
            tm = Vector(Mx(t))
            dd = tm - Vector(Wm)
            mid = Vector(Wm).lerp(tm, 0.5) + Vector((-dd.y, 0, 0)) * 0.05
            dedo = tubo("asa_dedo", [tuple(Wm), tuple(mid), tuple(tm)], [0.028, 0.019, 0.006], [0.028, 0.019, 0.006],
                        segs=7, linhas=[R("osso")] * 2)
            add("corpo", dedo, 0.005)
        gp = espinho("asa_garra", tuple(Vector(Wm) + Vector((0.01 * lado, 0.015, 0.01))), (0.3 * lado, 0.7, 1.0), 0.07,
                     0.024, R("chifre"), segs=6)
        add("corpo", gp, 0.006)
        # veios luminosos no meio de cada gomo da membrana
        for i in range(len(tips) - 1):
            s = (i + 0.5) / nseg
            ts = [0.22, 0.45, 0.68, 0.84]
            ln = []
            for t in ts:
                q = Vector(mem(s, t))
                ln.append(tuple(q))
            # veio grosso, centrado na membrana: aparece dos dois lados
            vr = [0.024, 0.024, 0.020, 0.010]
            v = tubo("veio_asa", ln, vr, vr, segs=6, linhas=[R(cfg["veio_asa"])] * 3)
            uv_const(v)
            add("corpo", v, 0.0, True)

    # ================================================= cauda com lâmina
    tp = [(0.0, 0.22, -0.08), (0.0, 0.17, -0.2), (0.02, 0.13, -0.34), (0.07, 0.117, -0.48), (0.15, 0.135, -0.60),
          (0.235, 0.18, -0.67), (0.30, 0.255, -0.68)]
    tr = [0.105, 0.096, 0.080, 0.065, 0.050, 0.037, 0.022]
    cauda = tubo("cauda", tp, tr, tr, segs=10, linhas=[R("pele")] * 6)
    suave(cauda)
    add("corpo", cauda, 0.011)
    tip = Vector(tp[-1])
    tdir = (Vector(tp[-1]) - Vector(tp[-2])).normalized()
    # lâmina: losango alongado (plano que contém a direção da cauda e Y) com nervura central
    L, Wd = 0.38, 0.135
    side = Vector((tdir.y, -tdir.x, 0)).normalized()
    b = tip - tdir * 0.012
    cor_l = R(cfg["lamina"])
    pts = [tuple(b), tuple(b + tdir * 0.34 * L + side * Wd), tuple(b + tdir * L), tuple(b + tdir * 0.34 * L - side * Wd)]
    sp = poligonos("lamina", [pts], [cor_l])
    solidify(sp, 0.034)
    bevel(sp, 0.006)
    aplicar(sp)
    add("acc_corpo", sp, 0.007)
    nerv = tubo("lamina_veio", [tuple(b + tdir * 0.03), tuple(b + tdir * 0.5 * L), tuple(b + tdir * 0.9 * L)],
                [0.022, 0.026, 0.008], [0.022, 0.026, 0.008], segs=6, linhas=[R("lamina2")] * 2)
    uv_const(nerv)
    add("acc_corpo", nerv, 0.0, True)
    if cfg["chama_cauda"]:
        base = tuple(b + tdir * L * 0.92 + Vector((0, 0.0, 0.0)))
        for dx, h, w, inc, tor in ((0.0, 0.36, 0.088, 0.0, -0.2), (-0.075, 0.22, 0.058, -0.35, -0.25),
                                    (0.078, 0.24, 0.060, 0.4, 0.3)):
            f = chama("lingua", (base[0] + dx, base[1], base[2]), h * 1.15, w, R("fogo_a"), inclin=inc, torcer=tor)
            add("acc_corpo", f, 0.009)
        add("acc_corpo", chama("miolo", (base[0], base[1] + 0.002, base[2] + 0.03), 0.25, 0.05, R("fogo_b"),
                               torcer=-0.15), 0.0)

    # ================================================= espinhos dorsais
    ysd = [(0.88, 1.3), (0.80, 1.4), (0.72, 1.2), (0.52, 1.1), (0.44, 1.1), (0.36, 1.0), (0.28, 0.9)]
    for yy, k in ysd:
        p, n = projetar_atras(bvh_costas, 0.0, yy)
        cab_ = yy > 0.62
        d = unit(n * (0.55 if cab_ else 0.8) + Vector((0, 1.0, 0)))
        e = espinho("dorsal", tuple(p), d, 0.062 * k, 0.026 * k, R("espinho"), segs=7)
        add("corpo", e, 0.006, head=cab_)
    for i in range(2, 6):
        p = Vector(tp[i]) + Vector((0, tr[i] * 0.85, 0))
        k = 1.0 - 0.14 * i
        e = espinho("dorsal_c", tuple(p), Vector((0, 1.0, 0.1)).normalized(), 0.085 * k, 0.026 * k, R("espinho"), segs=7)
        add("corpo", e, 0.006)

    # ================================================= rosto: narinas, presas, veios
    for lado in (1, -1):
        add("corpo", decal("narina", bvh_cara, 0.030 * lado, 0.712, (0.013, 0.009, 0.012), R("preto")), 0.0, True, True)
        p, n = projetar(bvh_cara, 0.055 * lado, 0.69, 0.0)
        pr = espinho("presa", tuple(p - n * 0.006 + Vector((0, 0.0, 0.0))), (0.0, -1.0, 0.2), 0.044, 0.013,
                     R("branco"), segs=6)
        add("corpo", pr, 0.0045, head=True)
    # veios da testa e do corpo (projetados de frente)
    for lado in (1, -1):
        add("corpo", risco("veio_testa", bvh_cabeca, [(0.03 * lado, 0.925), (0.065 * lado, 0.955), (0.10 * lado, 0.965)],
                           0.0075, R("veio"), 0.002, segs=5), 0.0, True, True)
    bvh_tudo = bvh_de(*[ob for ob, t in partes["corpo"] if ob.name.startswith(("tronco", "braco", "perna", "cranio"))])
    for lado in (1, -1):
        add("corpo", risco("veio_peito", bvh_tudo, [(0.060 * lado, 0.515), (0.105 * lado, 0.50), (0.140 * lado, 0.455),
                                                       (0.150 * lado, 0.40)], 0.017, R("veio"), 0.002, segs=6), 0.0, True)
        add("corpo", risco("veio_braco", bvh_tudo, [(0.245 * lado, 0.455), (0.268 * lado, 0.405), (0.284 * lado, 0.35),
                                                       (0.288 * lado, 0.31)], 0.017, R("veio"), 0.002, segs=6), 0.0, True)
        add("corpo", risco("veio_coxa", bvh_tudo, [(0.105 * lado, 0.235), (0.118 * lado, 0.185), (0.125 * lado, 0.14)],
                           0.017, R("veio"), 0.002, segs=6), 0.0, True)

    for lado in (1, -1):
        p, n = projetar(bvh_cara, 0.112 * lado, 0.838, 0.0)
        olhos_def.append((lado, p, n))
    global ESC_CAB
    ESC_CAB = 1.22
    D.ESC_CAB = ESC_CAB
    piv = D.escalar_cabeca(partes, olhos_def, ESC_CAB, (0.0, 0.60, 0.0))
    D.DOBRADICA["p"] = D.cabeca_ponto(D.DOBRADICA["p"], ESC_CAB, piv)
    return partes, olhos_def, cfg


def gerar(dragao, skin, pasta, verbose=False):
    iniciar(dragao)
    D.preparar_paleta_cache = D.preparar_paleta(skin)
    D.criar_olhos = criar_olhos
    partes, olhos_def, cfg = construir(skin, verbose)
    import pathlib
    saida = pathlib.Path(pasta) / f"dragao_{skin}.glb"
    D.normalizar_e_montar(skin, partes, olhos_def, cfg, saida, verbose)
    return saida
