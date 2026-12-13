#!/usr/bin/env python3
"""Cachorro v2 (5 skins) em estilo mascote de RPG de ação: cão guerreiro de proporção chibi heroica.

Chamado por cachorro.py (`gerar`) para todas as skins; reaproveita os utilitários, o exportador e o contrato de nós
do cachorro.py (cachorro_corpo, acessorio_cabeca/mao/corpo, mandibula, olho_e/olho_d, contorno_*) sem alterá-los.

Direção de arte: cabeça ~36% da altura, focinho longo e definido com presas pequenas, orelhas eretas de ponta afiada com
interior claro, olhos grandes (contorno + íris + pupila + 2 brilhos + pálpebra inclinada), sobrancelha de atitude, peito
largo inclinado para a frente, braços e pernas firmes com garras, cauda volumosa em ponta.
"""
import math
import sys
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import bpy
import bmesh
from mathutils import Matrix, Vector

import cachorro as C
from cachorro import (V, G, lerp, tubo, elipsoide, folha, caixa, mod, aplicar, subdiv, solidify, bevel, xform, rot,
                      bvh_de, projetar, ponto_em, poli_forma, estrela_forma, anel_pontos, objeto, juntar, uv_toon,
                      ROW, tom, hexrgb)

# ------------------------------------------------------------------ geometria base
CAB_C = (0.0, 0.700, 0.060)
CAB_R = (0.236, 0.200, 0.215)
C.FOC_Z[:] = [0.140, 0.210, 0.270, 0.325, 0.372, 0.405, 0.422]
C.FOC_YL[:] = [0.650, 0.648, 0.646, 0.644, 0.642, 0.641, 0.641]
C.FOC_RX[:] = [0.088, 0.090, 0.086, 0.076, 0.060, 0.041, 0.020]
C.FOC_RZ_CIMA[:] = [0.100, 0.098, 0.090, 0.079, 0.065, 0.048, 0.026]
C.FOC_RZ_BAIXO[:] = [0.052, 0.052, 0.049, 0.043, 0.035, 0.027, 0.014]
C.HINGE_Z = 0.190
YL = 0.645
MAO = (0.268, 0.235, 0.095)   # mão direita do personagem = -X (valor de x com sinal na skin)

TY = [0.150, 0.170, 0.230, 0.310, 0.390, 0.450, 0.500, 0.530]
TRX = [0.085, 0.135, 0.170, 0.205, 0.218, 0.186, 0.130, 0.080]
TZ = [0.0, 0.0, 0.0, 0.006, 0.016, 0.028, 0.036, 0.040]


def rt(y, rx=None):
    rx = rx or TRX
    return float(__import__("numpy").interp(y, TY, rx))


def zt(y):
    return float(__import__("numpy").interp(y, TY, TZ))


# ------------------------------------------------------------------ paletas
COMUM = {
    "preto": tom("15131A", plano=True),
    "olho_brilho": tom("FFFFFF", plano=True),
    "nariz": tom("2B2731", brilho=0.55),
    "lingua": tom("F2708A"),
    "boca": tom("3A1020", plano=True),
    "ouro": tom("F6C445", brilho=0.55),
    "branco": tom("FAF8F4", fria=True),
    "garra": tom("F1E8D4", brilho=0.3),
    "metal": tom("BCC7D8", brilho=0.5, fria=True),
}

PAL = {
    "caramelo": {
        "pelo": tom("DE8A2E"), "orelha": tom("8E4A18"), "orelha_i": tom("F6C99A"), "creme": tom("FAE8BE"),
        "sobr": tom("5A2A0C"), "iris": tom("FFC21A", brilho=0.4), "coleira": tom("2F7BEA", brilho=0.35),
        "coleira2": tom("163F94"), "ouro_esc": tom("C98418", brilho=0.3), "couro": tom("6B3A1C", brilho=0.25),
        "focinho": tom("F4D9A0"),
    },
    "policial": {
        "pelo": tom("C9944F"), "orelha": tom("2E2420"), "orelha_i": tom("E3B77C"), "focinho": tom("3A2B22"),
        "sobr": tom("1E1713"), "iris": tom("FFD23A", brilho=0.4), "uniforme": tom("2D4DA8"), "calca": tom("1B2A63"),
        "camisa": tom("A9CBF5"), "bota": tom("24212A", brilho=0.30), "bone": tom("20336F"),
        "viseira": tom("14121A", brilho=0.30), "cinto": tom("18161D", brilho=0.20), "madeira": tom("9A6034", brilho=0.2),
        "vidro": tom("A6E4FF", brilho=0.5), "ombro": tom("F3C43A", brilho=0.4), "creme": tom("E8CFA2"),
    },
    "chef": {
        "pelo": tom("E9B25E"), "orelha": tom("B87A32"), "orelha_i": tom("FFE8BE"), "focinho": tom("FFF0D2"),
        "sobr": tom("7A4A1C"), "iris": tom("4B2A12", brilho=0.5), "jaqueta": tom("FAFAF7", fria=True),
        "cachecol": tom("DE2F2F"), "botao": tom("2B2630", plano=True), "madeira": tom("B57F47", brilho=0.25),
        "calca": tom("3E5CAA"), "sapato": tom("2E2824", brilho=0.25), "avental": tom("3A3F52"),
        "toque": tom("FFFFFF", fria=True), "iris2": tom("FFB02E", brilho=0.5),
    },
    "astronauta": {
        "pelo": tom("7C8AA6"), "orelha": tom("2C3550"), "orelha_i": tom("DDE6F5"), "focinho": tom("F4F7FC", fria=True),
        "sobr": tom("1F2740"), "iris": tom("3FD2FF", brilho=0.5), "traje": tom("F0F2F8", fria=True),
        "azul": tom("2F63D0", brilho=0.35), "laranja": tom("F78A25", brilho=0.3), "cinza": tom("A3AEC4", brilho=0.35),
        "bota": tom("4B5A82", brilho=0.2), "painel": tom("323A52"), "vermelho": tom("E0443C", brilho=0.3),
        "amarelo": tom("FFD447", brilho=0.3), "capacete": tom("E8EEF9", fria=True), "chama1": tom("FF8A28", plano=True),
        "chama2": tom("FFD65A", plano=True), "bandeira": tom("2E3C94"), "lua": tom("FFE079", plano=True),
    },
    "dalmata": {
        "mancha": tom("17151D", brilho=0.30), "orelha_i": tom("F2A8B8"), "sobr": tom("17151D"),
        "iris": tom("FFC42E", brilho=0.4), "gravata": tom("D9283A", brilho=0.2), "couro": tom("8A4F2A", brilho=0.3),
        "cartola": tom("24222B", brilho=0.35), "camisa": tom("FFFFFF", fria=True), "prata": tom("C9D0DA", brilho=0.5),
        "creme": tom("FFFFFF", fria=True),
    },
}


def instalar_paleta(skin):
    C.COMUM.clear(); C.COMUM.update(COMUM)
    C.PAL_SKIN[skin] = PAL[skin]
    return C.usar_paleta(skin)


# ------------------------------------------------------------------ olhos
def olho_e(c, base, lado, x, y, rx, ry, iris="iris", brilho=0.30, lid=22):
    """Olho de RPG: contorno escuro, íris, pupila, 2 brilhos e pálpebra inclinada (fica fechada ao escalar Y)."""
    p, n = projetar(base["bvh_cab"], x * lado, y, 0.0)
    n = n.normalized()
    zx = n
    xx = Vector((0, 1, 0)).cross(zx).normalized()
    yy = zx.cross(xx).normalized()
    M = Matrix(((xx.x, yy.x, zx.x), (xx.y, yy.y, zx.y), (xx.z, yy.z, zx.z)))
    centro = p - n * 0.002
    cam = []

    def camada(nome, off_local, esc, linha, off_n, giro=0.0, seg=(12, 8)):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1.0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        Sd = Matrix.Diagonal(esc)
        Rz = Matrix.Rotation(math.radians(giro), 3, "Z")
        cen = centro + M @ Vector(off_local) + n * off_n
        for v in bm.verts:
            v.co = V(M @ (Rz @ (Sd @ v.co)) + cen)
        for f in bm.faces:
            f.material_index = ROW[linha]
        o = objeto(nome, bm)
        uv_toon(o, True)
        cam.append(o)

    pr = 0.008
    camada("olho_p", (0, 0, 0), (rx, ry, pr), "preto", 0.0)
    camada("olho_i", (0, -ry * 0.04, 0), (rx * 0.88, ry * 0.90, pr), iris, 0.005)
    camada("olho_u", (0, -ry * 0.04, 0), (rx * 0.44, ry * 0.60, pr), "preto", 0.009)
    camada("olho_b", (rx * 0.30, ry * 0.36, 0), (rx * 0.27, rx * 0.27, pr * 0.8), "olho_brilho", 0.013, seg=(8, 6))
    camada("olho_b2", (-rx * 0.30, -ry * 0.42, 0), (rx * 0.12, rx * 0.12, pr * 0.8), "olho_brilho", 0.013, seg=(6, 5))
    # pálpebra: tampa o topo da íris com inclinação "determinada" (lado interno mais baixo)
    camada("olho_l", (0, ry * 0.98, 0), (rx * 1.18, ry * 0.52, pr), "preto", 0.012, giro=lado * lid)
    ob = juntar("olho_e" if lado > 0 else "olho_d", cam)
    c.olhos.append(ob)
    return ob


def sobrancelha(c, base, lado, x0, y0, x1, y1, esp=0.013, linha="sobr", folga=0.012):
    """Sobrancelha afiada: tubo achatado projetado na cabeça de (x0,y0) externo a (x1,y1) interno."""
    pts = []
    N = 6
    for i in range(N):
        t = i / (N - 1)
        x = lerp(x0, x1, t) * lado
        y = lerp(y0, y1, t)
        p, n = projetar(base["bvh_cab"], x, y, folga)
        pts.append((p.x, p.y, p.z))
    # grossa no meio-interno, afinando para a ponta externa e fechando no interno
    w = [0.004, esp * 0.7, esp, esp * 0.95, esp * 0.75, esp * 0.5]
    d = [0.010, 0.014, 0.016, 0.016, 0.014, 0.010]
    t = tubo("sobr", pts, w, d, segs=6, linhas=[ROW[linha]] * (N - 1), ref=(0, 0, 1))
    subdiv(t, 1); aplicar(t)
    c.add("corpo", t, 0.0045, ratio=0.5)


# ------------------------------------------------------------------ corpo
def orelha(c, sg, pts, larg, esp, lin_ext, lin_int, interna=True):
    n = len(pts)
    caminho = [(sg * x, y, z) for x, y, z in pts]
    segs = 8
    ob = tubo("orelha", caminho, larg, esp, segs=segs, linhas=[ROW[lin_ext]] * (n - 1))
    if interna:
        me = ob.data
        for fi in range(0, (n - 2) * segs):
            k = fi % segs
            if k in (5, 6, 7):
                me.polygons[fi].material_index = ROW[lin_int]
    subdiv(ob, 1); aplicar(ob)
    c.add("corpo", ob, 0.008, ratio=0.4)


def cone(c, grupo, nome, p0, p1, r0, linha, segs=5, t=0.0, ref=(0, 1, 0), ratio=1.0):
    """Cone fino (garra/presa) de p0 (base) a p1 (ponta)."""
    ob = tubo(nome, [p0, tuple(lerp(a, b, 0.5) for a, b in zip(p0, p1)), p1], [r0, r0 * 0.6, r0 * 0.05],
              [r0, r0 * 0.6, r0 * 0.05], segs=segs, linhas=[ROW[linha]] * 2, ref=ref)
    return c.add(grupo, ob, t, ratio=ratio)


def cao_e(c, S):
    R_pelo, R_orelha = S["pelo"], S["orelha"]
    R_focinho = S.get("focinho", "creme")
    R_pata = S.get("pata", "creme")

    # cabeça
    cab = elipsoide("cabeca", CAB_C, *CAB_R, ROW[R_pelo], segs=18, nan=9)
    subdiv(cab, 1); aplicar(cab)
    c.add("corpo", cab, 0.011, ratio=0.3)

    # tronco: peito largo, cintura marcada, inclinado para a frente
    trx = S.get("torso_rx", TRX)
    linhas_t = S.get("torso_linhas", [R_pelo] * 7)
    tor = tubo("tronco", [(0, y, z) for y, z in zip(TY, TZ)], trx, [r * 0.82 for r in trx], segs=18,
               linhas=[ROW[x] for x in linhas_t])
    subdiv(tor, 1); aplicar(tor)
    c.add("corpo", tor, 0.011, vies=S.get("vies"), ratio=0.3)
    bvh_tor = bvh_de(tor)

    # focinho + mandíbula (cavidade escura entre eles) + nariz
    sup = C.meio_focinho("focinho", True, R_focinho, "boca")
    c.add("corpo", sup, 0.008, ratio=0.4)
    inf = C.meio_focinho("mand_casca", False, R_focinho, "boca")
    c.add("mandibula", inf, 0.007, ratio=0.4)
    bvh_cab = bvh_de(cab)
    bvh_sup = bvh_de(sup)
    nar = elipsoide("nariz", (0, 0.664, 0.410), 0.050, 0.036, 0.036, ROW["nariz"], segs=12, nan=7)
    subdiv(nar, 1); aplicar(nar)
    c.add("corpo", nar, 0.005, ratio=0.5)
    c.decal("corpo", "garganta", bvh_cab, (0, 0.585, 0.26), (0, 0.12, -1), 0.080, 0.050, "boca", aneis=2, segs=16,
            folga=0.003)
    lg = elipsoide("lingua_int", (0, YL + 0.002, 0.275), 0.036, 0.016, 0.085, ROW["lingua"], segs=12, nan=6)
    subdiv(lg, 1); aplicar(lg)
    c.add("mandibula", lg, 0.0, ratio=1.0)

    # boca (linhas) e presas
    boca = S.get("boca", "sorriso")
    lin = []
    if boca != "seria":
        lin.append([(0.0, 0.660), (0.0, 0.643)])
    for sg in (1, -1):
        if boca in ("sorriso", "lingua", "aberta"):
            pts_s = [(0.385, YL), (0.355, YL + 0.002), (0.325, YL + 0.010), (0.300, YL + 0.024)]
        else:
            pts_s = [(0.385, YL), (0.350, YL), (0.318, YL + 0.003)]
        pts = []
        for z, y in pts_s:
            p, n = ponto_em(bvh_sup, (sg * 0.09, y, z), (-sg, 0, 0), dist=0.3)
            if p is None:
                continue
            pts.append((p.x + sg * 0.002, p.y, p.z))
        if len(pts) > 1:
            lin.append(pts)
    for pts in lin:
        if pts[0][0] == 0.0 and len(pts) == 2:
            pts = []
            for y in (0.660, 0.643):
                p, n = projetar(bvh_sup, 0.0, y, 0.002)
                pts.append((p.x, p.y, p.z))
        m = tubo("boca", pts, [0.0050] * len(pts), [0.0050] * len(pts), segs=5, linhas=[ROW["preto"]] * (len(pts) - 1))
        c.add("corpo", m, 0.0)
    if boca == "lingua":
        tl = tubo("lingua", [(0, YL + 0.002, 0.300), (0, YL, 0.380), (0, YL - 0.018, 0.418), (0, YL - 0.052, 0.424),
                             (0, YL - 0.080, 0.414)],
                  [0.030, 0.034, 0.038, 0.038, 0.020], [0.010, 0.012, 0.013, 0.013, 0.009], segs=10,
                  linhas=[ROW["lingua"]] * 4, ref=(1, 0, 0))
        subdiv(tl, 1); aplicar(tl)
        c.add("mandibula", tl, 0.006, ratio=0.5)
    for sg in (1, -1):
        cone(c, "corpo", "presa", (sg * 0.046, YL + 0.002, 0.345), (sg * 0.046, YL - 0.040, 0.352), 0.011, "branco",
             t=0.0, ref=(1, 0, 0))

    # orelhas eretas, de ponta afiada
    pts_o = S.get("orelha_pts", [(0.105, 0.815, 0.015), (0.130, 0.905, 0.000), (0.152, 0.985, -0.022),
                                  (0.170, 1.050, -0.042), (0.182, 1.100, -0.058)])
    larg = S.get("orelha_larg", [0.068, 0.080, 0.064, 0.036, 0.005])
    esp = [0.028, 0.028, 0.024, 0.017, 0.004]
    for sg in (1, -1):
        orelha(c, sg, pts_o, larg, esp, R_orelha, "orelha_i")

    # tufos de pelo nas bochechas (pontas para trás/fora)
    if S.get("ruff", True):
        for sg in (1, -1):
            for y0, dz, dx in ((0.640, 0.0, 0.085), (0.585, 0.02, 0.07)):
                cone(c, "corpo", "ruff", (sg * 0.205, y0, 0.090 + dz), (sg * (0.205 + dx), y0 - 0.045, 0.020 + dz), 0.034,
                     R_pelo, segs=5, ref=(0, 1, 0))
    # sobrancelhas de atitude + olhos
    sobrancelha(c, base_tmp := {"bvh_cab": bvh_cab}, 1, 0.168, 0.805, 0.052, 0.752, linha=S.get("sobr", "sobr"))
    sobrancelha(c, base_tmp, -1, 0.168, 0.805, 0.052, 0.752, linha=S.get("sobr", "sobr"))

    # braços
    b_rows = S.get("braco_linhas", [R_pelo, R_pelo, R_pelo, R_pata])
    for sg in (1, -1):
        cam = [(sg * 0.200, 0.455, 0.020), (sg * 0.236, 0.390, 0.045), (sg * 0.258, 0.315, 0.075),
               (sg * 0.268, 0.255, 0.095), (sg * 0.270, 0.228, 0.105)]
        r = [0.052, 0.056, 0.054, 0.060, 0.030]
        a = tubo("braco", cam, r, r, segs=10, linhas=[ROW[x] for x in b_rows])
        subdiv(a, 1); aplicar(a)
        c.add("corpo", a, 0.009, vies=S.get("vies_braco"), ratio=0.35)
        # punho/pata + garras
        for dx in (-0.026, 0.0, 0.026):
            cone(c, "corpo", "garra", (sg * (0.270 + dx), 0.228, 0.120), (sg * (0.270 + dx * 1.2), 0.200, 0.150), 0.014,
                 "garra", segs=5, ref=(1, 0, 0))

    r_perna = S.get("perna", R_pelo)
    r_pe = S.get("pe", R_pata)
    for sg in (1, -1):
        x = sg * 0.102
        pn = tubo("perna", [(x, 0.215, 0.0), (x, 0.110, 0.010), (x, 0.062, 0.018)], [0.070, 0.062, 0.058],
                  [0.068, 0.060, 0.056], segs=10, linhas=[ROW[r_perna]] * 2)
        subdiv(pn, 1); aplicar(pn)
        c.add("corpo", pn, 0.009, vies=S.get("vies_perna"), ratio=0.35)
        pe = tubo("pe", [(x, 0.040, z) for z in (-0.050, 0.040, 0.120, 0.185, 0.232)],
                  [0.054, 0.074, 0.076, 0.066, 0.034], [0.036, 0.042, 0.042, 0.036, 0.018], segs=10,
                  linhas=[ROW[r_pe]] * 4, ref=(0, 1, 0))
        subdiv(pe, 1); aplicar(pe)
        c.add("corpo", pe, 0.009, ratio=0.35)
        for dx in (-0.028, 0.0, 0.028):
            cone(c, "corpo", "garra", (x + dx, 0.034, 0.228), (x + dx * 1.15, 0.020, 0.268), 0.013, "garra", segs=5,
                 ref=(1, 0, 0))

    # cauda volumosa em ponta
    cp = S.get("cauda_pts", [(0, 0.225, -0.140), (0, 0.245, -0.250), (0, 0.320, -0.320), (0, 0.430, -0.335),
                              (0, 0.545, -0.300), (0, 0.640, -0.240)])
    cr = S.get("cauda_r", [0.040, 0.054, 0.062, 0.056, 0.036, 0.006])
    cl = S.get("cauda_linhas", [R_pelo] * (len(cp) - 1))
    ct = tubo("cauda", cp, cr, cr, segs=10, linhas=[ROW[x] for x in cl], ref=(1, 0, 0))
    subdiv(ct, 1); aplicar(ct)
    c.add("corpo", ct, 0.009, ratio=0.35)

    # peito claro (babador em V)
    if S.get("barriga"):
        c.decal("corpo", "peito", bvh_tor, (0, 0.360, 0.25), (0, 0, -1), 0.100, 0.150, S["barriga"], aneis=3, segs=16,
                folga=0.004, forma=poli_forma(3, math.radians(90) + math.pi))
    return {"cab": cab, "foc": sup, "tor": tor, "bvh_cab": bvh_cab, "bvh_tor": bvh_tor}


def rosto(c, base, S, ex=0.096, ey=0.728, rx=0.050, ry=0.064, iris="iris", lid=22):
    for lado in (1, -1):
        olho_e(c, base, lado, ex, ey, rx, ry, iris=iris, lid=lid)


# ------------------------------------------------------------------ skins
def skin_caramelo(c):
    cfg = dict(pelo="pelo", orelha="orelha", focinho="focinho", pata="creme", barriga="creme", boca="lingua",
               sobr="sobr", cauda_linhas=["pelo"] * 4 + ["creme"],
               orelha_pts=[(0.108, 0.815, 0.015), (0.138, 0.900, 0.000), (0.160, 0.975, -0.015), (0.182, 1.040, -0.020),
                           (0.205, 1.090, -0.010)])
    base = cao_e(c, cfg)
    rosto(c, base, cfg, iris="iris")
    bt = base["bvh_tor"]
    # topete rebelde (3 tufos pontudos)
    for x, h, inc in ((-0.040, 0.075, -0.030), (0.0, 0.105, 0.0), (0.042, 0.070, 0.034)):
        c.tubo("corpo", "tufo", [(x, 0.865, 0.090), (x + inc * 0.4, 0.865 + h * 0.5, 0.100), (x + inc, 0.865 + h, 0.125)],
               [0.026, 0.020, 0.003], [0.022, 0.016, 0.003], "pelo", 0.006, segs=6, ratio=0.5)
    # bandana azul (colar + triângulo) e plaquinha de ouro
    yc = 0.505
    c.tubo("ac_corpo", "coleira", anel_pontos((0, yc, zt(yc)), rt(yc) * 1.04 + 0.004, rt(yc) * 0.84 + 0.004, 22),
           [0.020] * 22, [0.014] * 22, "coleira", 0.005, segs=10, ref=(0, 1, 0), fechado=True, sub=1, ratio=0.4)
    c.decal("ac_corpo", "bandana", bt, (0, 0.445, 0.25), (0, 0, -1), 0.100, 0.085, "coleira", aneis=3, segs=12,
            folga=0.010, forma=poli_forma(3, math.radians(90) + math.pi))
    c.decal("ac_corpo", "bandana_b", bt, (0, 0.462, 0.25), (0, 0, -1), 0.060, 0.026, "coleira2", aneis=2, segs=10,
            folga=0.013, forma=poli_forma(3, math.radians(90) + math.pi))
    c.tubo("ac_corpo", "plaq", [(0, 0.408, 0.150), (0, 0.408, 0.162), (0, 0.408, 0.168)], [0.028, 0.028, 0.018],
           [0.028, 0.028, 0.018], "ouro", 0.005, segs=12, ref=(1, 0, 0), ratio=0.5)
    # braçadeira de couro com tachas no braço esquerdo (+X) e moeda de ouro na mão direita (-X)
    c.tubo("ac_corpo", "braçadeira", [(0.262, 0.292, 0.080), (0.264, 0.272, 0.086)], [0.074, 0.074], [0.074, 0.074],
           "couro", 0.006, segs=12, sub=0, ref=(0, 1, 0), ratio=0.5)
    px, py, pz = -MAO[0], MAO[1], MAO[2]
    cx, cy, cz = px, py + 0.080, pz + 0.025
    c.tubo("mao", "moeda", [(cx, cy, cz - 0.010), (cx, cy, cz + 0.010)], [0.062, 0.062], [0.062, 0.062], "ouro", 0.007,
           segs=18, sub=0, ref=(0, 1, 0), ratio=0.5)
    c.tubo("mao", "moeda_miolo", [(cx, cy, cz + 0.009), (cx, cy, cz + 0.015)], [0.042, 0.042], [0.042, 0.042], "ouro_esc",
           0.0, segs=16, sub=0, ref=(0, 1, 0), ratio=1.0)
    c.partes["mao"][-1] = (c.partes["mao"][-1][0], 0.0, 1.0)
    return cfg


def skin_policial(c):
    tr = [0.085, 0.140, 0.178, 0.212, 0.226, 0.192, 0.134, 0.082]
    cfg = dict(pelo="pelo", orelha="orelha", focinho="focinho", pata="pelo", boca="seria", sobr="sobr",
               barriga=None, torso_rx=tr,
               torso_linhas=["calca", "calca", "uniforme", "uniforme", "uniforme", "uniforme", "uniforme"],
               braco_linhas=["uniforme", "uniforme", "uniforme", "pelo"], perna="calca", pe="bota",
               orelha_pts=[(0.150, 0.800, 0.012), (0.188, 0.880, 0.000), (0.222, 0.950, -0.014), (0.250, 1.010, -0.028),
                           (0.270, 1.058, -0.040)],
               cauda_pts=[(0, 0.225, -0.140), (0, 0.250, -0.250), (0, 0.320, -0.320), (0, 0.420, -0.335),
                          (0, 0.500, -0.290)], cauda_r=[0.038, 0.050, 0.056, 0.044, 0.008])
    base = cao_e(c, cfg)
    rosto(c, base, cfg, iris="iris", lid=26)
    bt = base["bvh_tor"]
    # colarinho claro (V) + gravata
    c.decal("ac_corpo", "camisa", bt, (0, 0.455, 0.25), (0, 0, -1), 0.066, 0.085, "camisa", aneis=3, segs=14,
            folga=0.007, forma=poli_forma(3, math.radians(90) + math.pi))
    c.decal("ac_corpo", "gravata", bt, (0, 0.420, 0.25), (0, 0, -1), 0.022, 0.085, "preto", aneis=2, segs=10,
            folga=0.010, forma=poli_forma(3, math.radians(90) + math.pi))
    for y in (0.345, 0.285):
        c.decal("ac_corpo", "botao", bt, (0.0, y, 0.25), (0, 0, -1), 0.016, 0.016, "ouro", aneis=1, segs=10, folga=0.009)
    # distintivo grande no peito (escudo estrela)
    c.decal("ac_corpo", "estrela", bt, (0.092, 0.395, 0.25), (0.15, 0, -1), 0.050, 0.050, "ouro", aneis=2, segs=30,
            folga=0.009, forma=estrela_forma(5, 0.48, math.radians(90)))
    # ombreiras douradas
    for sg in (1, -1):
        c.elip_rot("ac_corpo", "ombreira", (sg * 0.215, 0.468, 0.020), (0.062, 0.034, 0.066), "ombro", 0.006,
                   rot(0, 0, -sg * 20), segs=12, nan=6, sub=0, ratio=0.5)
    # cinto + fivela
    y = 0.232
    c.tubo("ac_corpo", "cinto", anel_pontos((0, y, zt(y)), rt(y, tr) * 1.03 + 0.004, rt(y, tr) * 0.84 + 0.004, 24),
           [0.011] * 24, [0.026] * 24, "cinto", 0.005, segs=10, ref=(0, 1, 0), fechado=True, ratio=0.4)
    fv = caixa("fivela", (0, y, zt(y) + rt(y, tr) * 0.84 + 0.012), 0.058, 0.048, 0.014, ROW["ouro"])
    bevel(fv, 0.004); aplicar(fv)
    c.add("ac_corpo", fv, 0.004, plano=True, ratio=0.6)
    # quepe: copa alta + faixa + viseira + insígnia (as orelhas furam as laterais)
    hy = 0.800
    cp_y = [hy, hy + 0.034, hy + 0.090, hy + 0.140, hy + 0.158, hy + 0.164]
    cp_rx = [0.198, 0.210, 0.226, 0.246, 0.236, 0.110]
    c.tubo("cabeca", "copa", [(0, y, 0.050) for y in cp_y], cp_rx, [r * 0.96 for r in cp_rx],
           ["viseira", "bone", "bone", "bone", "bone"], 0.010, segs=22)
    c.tubo("cabeca", "faixa_ouro", anel_pontos((0, hy + 0.040, 0.050), 0.2125, 0.2035, 22), [0.0085] * 22, [0.0095] * 22,
           "ouro", 0.0, segs=8, ref=(0, 1, 0), fechado=True, ratio=1.0)
    c.partes["cabeca"][-1] = (c.partes["cabeca"][-1][0], 0.0, 1.0)

    def visor(s, t):
        ph = math.radians(lerp(-70, 70, s))
        r = lerp(0.19, 0.300, t)
        return (r * math.sin(ph), hy - 0.002 - 0.040 * t ** 1.6, 0.050 + r * math.cos(ph))
    vs = folha("viseira", visor, 14, 3, ROW["viseira"])
    solidify(vs, 0.014); bevel(vs, 0.003); aplicar(vs)
    c.add("cabeca", vs, 0.007)
    c.decal("cabeca", "insignia", bvh_de(c.partes["cabeca"][0][0]), (0, hy + 0.085, 0.28), (0, 0, -1), 0.040, 0.040,
            "ouro", aneis=2, segs=16, folga=0.007, forma=estrela_forma(5, 0.55, math.radians(90)))
    # lupa de fiscal na mão direita (-X)
    px, py, pz = -MAO[0], MAO[1], MAO[2]
    ex, ey, ez = px, py + 0.120, pz + 0.075
    cb = tubo("cabo_lupa", [(px, py - 0.02, pz), (px, py + 0.04, pz + 0.03), (ex, ey, ez)],
              [0.019, 0.0185, 0.018], [0.019, 0.0185, 0.018], segs=8, linhas=[ROW["madeira"]] * 2)
    subdiv(cb, 1); aplicar(cb)
    c.add("mao", cb, 0.006, ratio=0.5)
    RL = 0.074
    lc = (ex, ey + RL + 0.004, ez + 0.01)
    c.tubo("mao", "aro_lupa", anel_pontos(lc, RL, RL, 22, "xy"), [0.013] * 22, [0.013] * 22, "ouro", 0.006,
           segs=8, ref=(0, 0, 1), fechado=True, ratio=0.4)

    def vid(s, t):
        a = 2 * math.pi * s
        r = (RL - 0.004) * t
        return (lc[0] + r * math.cos(a), lc[1] + r * math.sin(a), lc[2])
    vd = folha("vidro", vid, 20, 2, ROW["vidro"])
    solidify(vd, 0.006); aplicar(vd)
    c.add("mao", vd, 0.0, plano=True)
    return cfg


def skin_chef(c):
    tr = [0.085, 0.140, 0.180, 0.214, 0.226, 0.192, 0.134, 0.082]
    cfg = dict(pelo="pelo", orelha="orelha", focinho="focinho", pata="pelo", barriga=None, boca="aberta",
               sobr="sobr", torso_rx=tr, torso_linhas=["jaqueta"] * 7,
               braco_linhas=["jaqueta", "jaqueta", "jaqueta", "pelo"], perna="calca", pe="sapato",
               orelha_pts=[(0.150, 0.800, 0.012), (0.188, 0.880, 0.000), (0.222, 0.950, -0.014), (0.250, 1.010, -0.028),
                           (0.270, 1.058, -0.040)])
    base = cao_e(c, cfg)
    rosto(c, base, cfg, iris="iris", lid=18)
    bt = base["bvh_tor"]
    # lenço vermelho + nó
    yc = 0.505
    c.tubo("ac_corpo", "lenco", anel_pontos((0, yc, zt(yc)), rt(yc, tr) * 1.04 + 0.004, rt(yc, tr) * 0.84 + 0.004, 22),
           [0.020] * 22, [0.015] * 22, "cachecol", 0.005, segs=10, ref=(0, 1, 0), fechado=True, ratio=0.4)
    c.decal("ac_corpo", "no", bt, (0, 0.440, 0.25), (0, 0, -1), 0.050, 0.060, "cachecol", aneis=3, segs=12, folga=0.011,
            forma=poli_forma(3, math.radians(90) + math.pi))
    # avental escuro com bolso + botões da jaqueta trespassada
    c.decal("ac_corpo", "avental", bt, (0, 0.265, 0.25), (0, 0, -1), 0.120, 0.095, "avental", aneis=3, segs=14,
            folga=0.006, forma=poli_forma(4, math.radians(45)))
    for sg in (1, -1):
        for y in (0.390, 0.340):
            c.decal("ac_corpo", "botao", bt, (sg * 0.060, y, 0.25), (0, 0, -1), 0.016, 0.016, "botao", aneis=1, segs=10,
                    folga=0.009)
    # toque alto: faixa + nuvens (as orelhas furam as laterais)
    c.tubo("cabeca", "faixa", [(0, 0.795, 0.045), (0, 0.835, 0.045), (0, 0.880, 0.045)], [0.188, 0.196, 0.198],
           [0.182, 0.190, 0.192], "toque", 0.008, segs=20, sub=1, ratio=0.35)
    puffs = [((0, 1.020, 0.045), (0.125, 0.105, 0.125)),
             ((0.135, 0.955, 0.045), (0.090, 0.088, 0.090)), ((-0.135, 0.955, 0.045), (0.090, 0.088, 0.090)),
             ((0.0, 0.955, 0.180), (0.090, 0.088, 0.090)), ((0.0, 0.955, -0.090), (0.090, 0.088, 0.090)),
             ((0.095, 0.975, 0.140), (0.085, 0.082, 0.085)), ((-0.095, 0.975, 0.140), (0.085, 0.082, 0.085)),
             ((0.095, 0.975, -0.050), (0.085, 0.082, 0.085)), ((-0.095, 0.975, -0.050), (0.085, 0.082, 0.085))]
    for ctr, rr in puffs:
        c.elip("cabeca", "nuvem", ctr, rr, "toque", 0.006, segs=14, nan=8, sub=0, ratio=0.5)
    # colher de pau grande (arma de chef) na mão direita (-X)
    px, py, pz = -MAO[0], MAO[1], MAO[2]
    cb = tubo("cabo_colher", [(px, py - 0.03, pz), (px, py + 0.09, pz), (px, py + 0.22, pz)],
              [0.019, 0.018, 0.021], [0.019, 0.018, 0.021], segs=10, linhas=[ROW["madeira"]] * 2)
    subdiv(cb, 1); aplicar(cb)
    c.add("mao", cb, 0.006, ratio=0.5)
    c.elip("mao", "concha", (px, py + 0.295, pz), (0.050, 0.075, 0.020), "madeira", 0.006, segs=14, nan=8, ratio=0.4)
    return cfg


def skin_astronauta(c):
    tr = [0.090, 0.142, 0.178, 0.212, 0.226, 0.200, 0.150, 0.095]
    cfg = dict(pelo="pelo", orelha="orelha", focinho="focinho", pata="traje", boca="sorriso", sobr="sobr", ruff=False,
               barriga=None, torso_rx=tr, torso_linhas=["traje"] * 7,
               braco_linhas=["traje", "traje", "traje", "azul"], perna="traje", pe="bota",
               orelha_pts=[(0.105, 0.815, 0.015), (0.130, 0.905, 0.000), (0.152, 0.985, -0.022), (0.170, 1.050, -0.042),
                           (0.182, 1.100, -0.058)],
               cauda_pts=[(0, 0.225, -0.140), (0, 0.235, -0.250), (0, 0.270, -0.330), (0, 0.320, -0.380),
                          (0, 0.380, -0.400)], cauda_r=[0.040, 0.050, 0.050, 0.036, 0.006],
               cauda_linhas=["pelo"] * 4)
    base = cao_e(c, cfg)
    rosto(c, base, cfg, iris="iris", lid=20)
    bt = base["bvh_tor"]
    # painel de comando no peito + luzinhas
    c.decal("ac_corpo", "painel", bt, (0, 0.350, 0.25), (0, 0, -1), 0.095, 0.066, "painel", aneis=3, segs=16,
            folga=0.007, forma=poli_forma(4, math.radians(45)))
    for x, cor in ((-0.048, "vermelho"), (0.0, "amarelo"), (0.048, "azul")):
        c.decal("ac_corpo", "luz", bt, (x, 0.352, 0.25), (0, 0, -1), 0.016, 0.016, cor, aneis=1, segs=10, folga=0.012)
    # cinto laranja + ombreiras laranja
    y = 0.232
    c.tubo("ac_corpo", "cinto", anel_pontos((0, y, zt(y)), rt(y, tr) * 1.03 + 0.004, rt(y, tr) * 0.84 + 0.004, 24),
           [0.011] * 24, [0.026] * 24, "laranja", 0.005, segs=10, ref=(0, 1, 0), fechado=True, ratio=0.4)
    for sg in (1, -1):
        c.elip_rot("ac_corpo", "ombreira", (sg * 0.220, 0.470, 0.022), (0.062, 0.036, 0.068), "laranja", 0.006,
                   rot(0, 0, -sg * 20), segs=12, nan=6, sub=0, ratio=0.5)
    # mochila a jato
    for sg in (1, -1):
        c.tubo("ac_corpo", "tanque", [(sg * 0.075, 0.215, -0.235), (sg * 0.075, 0.320, -0.235), (sg * 0.075, 0.470, -0.235),
                                      (sg * 0.075, 0.510, -0.235)],
               [0.056, 0.058, 0.056, 0.034], [0.056, 0.058, 0.056, 0.034], "cinza", 0.007, segs=14, ratio=0.4)
        c.tubo("ac_corpo", "chama", [(sg * 0.075, 0.225, -0.235), (sg * 0.075, 0.170, -0.235), (sg * 0.075, 0.080, -0.235)],
               [0.040, 0.034, 0.004], [0.040, 0.034, 0.004], ["chama1", "chama1"], 0.0, segs=10, sub=0, ratio=1.0)
        c.partes["ac_corpo"][-1] = (c.partes["ac_corpo"][-1][0], 0.006, 0.5)
        c.tubo("ac_corpo", "chama_i", [(sg * 0.075, 0.225, -0.235), (sg * 0.075, 0.190, -0.235), (sg * 0.075, 0.130, -0.235)],
               [0.022, 0.018, 0.004], [0.022, 0.018, 0.004], ["chama2", "chama2"], 0.0, segs=8, sub=0, ratio=1.0)
    ponte = caixa("ponte", (0, 0.330, -0.235), 0.090, 0.054, 0.044, ROW["azul"])
    bevel(ponte, 0.006); aplicar(ponte)
    c.add("ac_corpo", ponte, 0.005, plano=True, ratio=0.6)
    # capacete: cúpula aberta na frente e com furos para as orelhas + aro azul + antena
    HC = (0.0, 0.700, 0.050)
    RH = 0.330
    TMAX = math.radians(114)
    nan = 9
    cam_, rx_, rz_ = [], [], []
    for i in range(nan + 1):
        th = TMAX * i / nan
        cam_.append((HC[0], HC[1] + RH * math.cos(th), HC[2]))
        s = max(math.sin(th), 0.04)
        rx_.append(RH * s); rz_.append(RH * s)
    dome = tubo("capacete", cam_, rx_, rz_, segs=24, linhas=[ROW["capacete"]] * nan, tampa1=False)
    bm = bmesh.new(); bm.from_mesh(dome.data)
    ALFA = 1.06
    apagar = []
    orelhas_ref = [Vector(p) for p in ((0.12, 0.90, 0.0), (0.15, 0.97, -0.02), (0.17, 1.03, -0.04))]
    for f in bm.faces:
        gc = G(f.calc_center_median())
        ctr = gc - Vector(HC)
        if ctr.length > 1e-6 and math.acos(max(-1, min(1, ctr.normalized().z))) < ALFA:
            apagar.append(f); continue
        for sg in (1, -1):
            for q in orelhas_ref:
                if (gc - Vector((sg * q.x, q.y, q.z))).length < 0.085:
                    apagar.append(f); break
    bmesh.ops.delete(bm, geom=list(set(apagar)), context="FACES")
    bm.to_mesh(dome.data); bm.free()
    subdiv(dome, 1); aplicar(dome)
    solidify(dome, 0.016, offset=-1.0); aplicar(dome)
    c.add("cabeca", dome, 0.010, ratio=0.3)
    pts = []
    for i in range(28):
        ph = 2 * math.pi * i / 28
        pts.append((HC[0] + (RH + 0.004) * math.sin(ALFA) * math.cos(ph), HC[1] + (RH + 0.004) * math.sin(ALFA) * math.sin(ph),
                    HC[2] + (RH + 0.004) * math.cos(ALFA) - 0.006))
    c.tubo("cabeca", "aro", pts, [0.014] * 28, [0.014] * 28, "azul", 0.007, segs=10, ref=(0, 0, 1), fechado=True, ratio=0.4)
    yb = HC[1] + RH * math.cos(TMAX)
    rb = RH * math.sin(TMAX)
    arco = []
    for i in range(21):
        ps = math.radians(lerp(52, 308, i / 20))
        arco.append((HC[0] + rb * math.sin(ps), yb, HC[2] + rb * math.cos(ps)))
    c.tubo("cabeca", "aro_baixo", arco, [0.018] * 21, [0.018] * 21, "azul", 0.007, segs=8, ref=(0, 1, 0), sub=0, ratio=0.4)
    c.tubo("cabeca", "antena", [(0.0, 1.020, -0.10), (0.0, 1.080, -0.12), (0.0, 1.150, -0.14)],
           [0.012, 0.012, 0.012], [0.012, 0.012, 0.012], "cinza", 0.006, segs=8, sub=0, ratio=0.6)
    c.elip("cabeca", "antena_bola", (0.0, 1.165, -0.14), (0.030, 0.030, 0.030), "vermelho", 0.005, segs=10, nan=6, ratio=0.5)
    # bandeira com lua na mão direita
    px, py, pz = -MAO[0], MAO[1], MAO[2]
    c.tubo("mao", "mastro", [(px, py - 0.03, pz), (px, py + 0.17, pz), (px, py + 0.34, pz)], [0.015, 0.015, 0.015],
           [0.015, 0.015, 0.015], "cinza", 0.005, segs=8, sub=0, ratio=0.6)

    def ban(s, t):
        x = px - 0.005 - 0.20 * s
        return (x, py + 0.335 - 0.125 * t + 0.010 * math.sin(s * 6.0), pz + 0.012 * math.sin(s * 5.0))
    bn = folha("bandeira", ban, 8, 3, ROW["bandeira"])
    solidify(bn, 0.008); aplicar(bn)
    c.add("mao", bn, 0.006)
    c.decal("mao", "lua", bvh_de(bn), (px - 0.10, py + 0.280, pz + 0.01), (0, 0, -1), 0.034, 0.034, "lua", aneis=2,
            segs=14, folga=0.010)
    return cfg


def skin_dalmata(c):
    tr = [0.085, 0.138, 0.174, 0.208, 0.220, 0.188, 0.132, 0.082]
    cfg = dict(pelo="branco", orelha="mancha", focinho="branco", pata="branco", boca="sorriso", sobr="sobr",
               barriga=None, torso_rx=tr,
               orelha_pts=[(0.150, 0.800, 0.012), (0.188, 0.880, 0.000), (0.222, 0.950, -0.014), (0.250, 1.010, -0.028),
                           (0.270, 1.058, -0.040)],
               cauda_pts=[(0, 0.225, -0.140), (0, 0.245, -0.250), (0, 0.310, -0.330), (0, 0.410, -0.360),
                          (0, 0.520, -0.340), (0, 0.620, -0.290)], cauda_r=[0.038, 0.046, 0.048, 0.042, 0.028, 0.006],
               cauda_linhas=["branco", "branco", "branco", "branco", "mancha"])
    base = cao_e(c, cfg)
    bt = base["bvh_tor"]
    # mancha escura em volta do olho +X (a íris clara destaca) e olhos
    c.decal("corpo", "mancha_olho", base["bvh_cab"], (0.112, 0.725, 0.24), (0, 0, -1), 0.074, 0.082, "mancha", aneis=3,
            segs=16, folga=0.0030)
    rosto(c, base, cfg, iris="iris", lid=20)
    ms = [
        ("t1", bt, (-0.070, 0.350, 0.25), (0, 0, -1), 0.050, 0.044, 20),
        ("t2", bt, (0.095, 0.270, 0.25), (0, 0, -1), 0.040, 0.050, -10),
        ("t3", bt, (-0.110, 0.230, 0.25), (0, 0, -1), 0.032, 0.032, 0),
        ("t4", bt, (0.050, 0.430, 0.25), (0, 0, -1), 0.028, 0.024, 0),
        ("t5", bt, (0.150, 0.350, 0.0), (-1, 0, 0), 0.050, 0.044, 0),
        ("t6", bt, (-0.160, 0.300, -0.02), (1, 0, 0), 0.042, 0.054, 30),
        ("t7", bt, (0.050, 0.340, -0.30), (0, 0, 1), 0.060, 0.050, 0),
        ("t8", bt, (-0.080, 0.250, -0.30), (0, 0, 1), 0.042, 0.038, 0),
        ("cab1", base["bvh_cab"], (-0.130, 0.800, 0.12), (0.2, -0.3, -1), 0.042, 0.034, 10),
        ("cab2", base["bvh_cab"], (0.030, 0.880, 0.00), (0, -1, 0), 0.036, 0.040, 0),
    ]
    for nome, bv, alvo, d, ru, rv, g in ms:
        c.decal("corpo", "mancha_" + nome, bv, alvo, d, ru, rv, "mancha", aneis=2, segs=12, folga=0.0045, giro=g)
    outros = [o for o, _, _ in c.partes["corpo"] if o.name.startswith(("braco", "perna"))]
    for ob in outros:
        b2 = bvh_de(ob)
        cen = sum((G(v.co) for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        sg = 1 if cen.x > 0 else -1
        if ob.name.startswith("braco"):
            c.decal("corpo", "mancha_b", b2, (cen.x + sg * 0.01, cen.y + 0.01, cen.z), (-sg, 0, 0), 0.030, 0.034,
                    "mancha", aneis=2, segs=10, folga=0.004, dist=0.3)
        else:
            c.decal("corpo", "mancha_p", b2, (cen.x + sg * 0.01, cen.y + 0.03, cen.z), (-sg, 0, 0), 0.026, 0.034,
                    "mancha", aneis=2, segs=10, folga=0.004, dist=0.3)

    def grav(s, t):
        y = lerp(0.475, 0.290, t)
        if t < 0.13:
            w = lerp(0.020, 0.015, t / 0.13)
        elif t < 0.92:
            w = lerp(0.015, 0.036, (t - 0.13) / 0.79)
        else:
            w = lerp(0.036, 0.0, (t - 0.92) / 0.08)
        x = lerp(-1, 1, s) * w
        p, n = projetar(bt, x, y, 0.016)
        return (p.x, p.y, p.z + (0.008 if t < 0.13 else 0))
    gr = folha("gravata", grav, 4, 18, ROW["gravata"])
    solidify(gr, 0.010); bevel(gr, 0.0025); aplicar(gr)
    c.add("ac_corpo", gr, 0.006)
    yc = 0.505
    c.tubo("ac_corpo", "colarinho", anel_pontos((0, yc, zt(yc)), rt(yc, tr) * 1.04 + 0.004, rt(yc, tr) * 0.84 + 0.004, 22),
           [0.019] * 22, [0.014] * 22, "camisa", 0.005, segs=10, ref=(0, 1, 0), fechado=True, ratio=0.4)
    # monóculo de ouro (olho +X) com correntinha
    pm, nm = projetar(base["bvh_cab"], 0.096, 0.728, 0.0)
    nmn = nm.normalized()
    mono = tubo("monoculo", anel_pontos((0, 0, 0), 0.066, 0.066, 22, "xy"), [0.012] * 22, [0.012] * 22, segs=8,
                linhas=[ROW["ouro"]] * 22, ref=(0, 0, 1), fechado=True)
    ang_y = math.degrees(math.atan2(nmn.x, nmn.z))
    xform(mono, rot(0, ang_y, 0), pm + nmn * 0.036)
    subdiv(mono, 1); aplicar(mono)
    c.add("ac_corpo", mono, 0.004, ratio=0.5)
    # cartola preta com faixa vermelha e fivela de ouro (orelhas furam a aba)
    hy0 = 0.830
    hy = [hy0, hy0 + 0.005, hy0 + 0.066, hy0 + 0.072, hy0 + 0.150, hy0 + 0.160, hy0 + 0.163]
    hr = [0.150, 0.150, 0.150, 0.152, 0.144, 0.144, 0.116]
    c.tubo("cabeca", "copa", [(0, y, 0.040) for y in hy], hr, [r * 0.97 for r in hr],
           ["cartola", "gravata", "cartola", "cartola", "cartola", "cartola"], 0.009, segs=20, ratio=0.3)

    def aba(s, t):
        a = 2 * math.pi * s
        r = lerp(0.12, 1.0, t)
        return (0.232 * r * math.sin(a), hy0 + 0.012 * r * r, 0.040 + 0.225 * r * math.cos(a))
    ab = folha("aba", aba, 32, 3, ROW["cartola"])
    bm = bmesh.new(); bm.from_mesh(ab.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(ab.data); bm.free()
    solidify(ab, 0.014); bevel(ab, 0.003); aplicar(ab)
    c.add("cabeca", ab, 0.008)
    c.decal("cabeca", "fivela_c", bvh_de(c.partes["cabeca"][0][0]), (0, hy0 + 0.036, 0.20), (0, 0, -1), 0.026, 0.026,
            "ouro", aneis=1, segs=4, folga=0.006, forma=poli_forma(4, math.radians(45)))
    # maleta de executivo na mão direita (-X)
    px, py, pz = -MAO[0], MAO[1], MAO[2]
    alca = tubo("alca", [(px, py - 0.004, pz - 0.055), (px, py + 0.004, pz - 0.035), (px, py + 0.006, pz),
                         (px, py + 0.004, pz + 0.035), (px, py - 0.004, pz + 0.055)],
                [0.010] * 5, [0.010] * 5, segs=8, linhas=[ROW["ouro"]] * 4, ref=(1, 0, 0))
    c.add("mao", alca, 0.004, ratio=0.6)
    cy = py - 0.012 - 0.075
    mal = caixa("maleta", (px, cy, pz + 0.01), 0.064, 0.150, 0.215, ROW["couro"])
    bevel(mal, 0.012, seg=2); aplicar(mal)
    c.add("mao", mal, 0.007, ratio=0.5)
    return cfg


SKINS = {"caramelo": skin_caramelo, "policial": skin_policial, "chef": skin_chef, "astronauta": skin_astronauta,
         "dalmata": skin_dalmata}


def gerar(skin, saida_dir, verbose=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pal = instalar_paleta(skin)
    c = C.Ctx()
    SKINS[skin](c)
    arq = pathlib.Path(saida_dir) / f"cachorro_{skin}.glb"
    C.normalizar_e_montar(c, skin, pal, arq, verbose)
    return arq
