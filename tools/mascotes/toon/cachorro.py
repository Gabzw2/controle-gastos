#!/usr/bin/env python3
"""Cachorro (5 skins) em 3D toon (cartoon com contorno), por script (Blender como módulo `bpy`).

Uso:  /tmp/bvenv/bin/python cachorro.py -o DIR [--skin ID] [-v]     -> DIR/cachorro_<skin>.glb

Skins: caramelo, policial, chef, astronauta, dalmata (ids do catalogo.json).
Técnica (veja LEIAME.md): tubos com anéis + subdivisão, cel shading baked por UV (rampa de faixas, NEAREST),
contorno por "inverted hull" (um nó por grupo), materiais unlit (Background -> KHR_materials_unlit).

Nós do glb:  cachorro_corpo (cabeça, tronco, orelhas, braços, pernas, cauda: ilhas de malha separadas),
acessorio_cabeca / acessorio_mao / acessorio_corpo (quando a skin tem), olho_e (+X) / olho_d (origem no centro),
contorno_<grupo> para cada grupo. Y para cima, frente +Z, pés em y=0, altura 1,0 (contorno incluído).
"""
import argparse
import json
import math
import pathlib
import struct

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent

# ---------------------------------------------------------------- paleta (uma rampa por skin)
NLIN = 32
TEX_W, TEX_H = 256, 256
LINHA_PX = TEX_H // NLIN  # 8 px por linha (potência de 2: o mipmap não mistura linhas)
CORTES = (112, 160, 240)  # fundo < 112 <= sombra < 160 <= base < 240 <= brilho
LUZ = Vector((-0.30, 0.80, 0.50)).normalized()  # luz de cima-frente-esquerda (glTF)
ROW = {}


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def clarear(c, t):
    return tuple(round(x + (255 - x) * t) for x in c)


def tom(base, brilho=0.0, plano=False, fria=False):
    """(base, sombra, sombra_funda, brilho) derivados da cor base; sombras puxadas para o azul/roxo."""
    c = hexrgb(base)
    if plano:
        return (c, c, c, None)
    ms, mf = ((0.80, 0.83, 0.95), (0.62, 0.67, 0.86)) if fria else ((0.80, 0.75, 0.88), (0.60, 0.53, 0.76))
    s = tuple(round(a * b) for a, b in zip(c, ms))
    f = tuple(round(a * b) for a, b in zip(c, mf))
    return (c, s, f, clarear(c, brilho) if brilho else None)


COMUM = {
    "preto": tom("17151C", plano=True),
    "olho_brilho": tom("FFFFFF", plano=True),
    "nariz": tom("2B2731", brilho=0.55),
    "lingua": tom("F2708A"),
    "boca": tom("4A1626", plano=True),
    "rosa": tom("F59BA9", plano=True),
    "ouro": tom("F6C445", brilho=0.55),
    "branco": tom("FAF8F4", fria=True),
}

PAL_SKIN = {
    "caramelo": {
        "pelo": tom("DA8B37"), "orelha": tom("A65A1E"), "creme": tom("F8E4B8"), "sobr": tom("F2B865"),
        "coleira": tom("3B7BDC", brilho=0.35), "ouro_esc": tom("D9962A", brilho=0.3),
    },
    "policial": {
        "pelo": tom("9B7459"), "orelha": tom("6B4A38"), "focinho": tom("DDBC94"), "sobr": tom("4A3226"),
        "uniforme": tom("2E4382"), "calca": tom("222F65"), "camisa": tom("8DB1E8"),
        "bota": tom("26232C", brilho=0.30), "bone": tom("27386F"), "viseira": tom("18161D", brilho=0.30),
        "cinto": tom("1E1C24", brilho=0.20), "madeira": tom("8E5732", brilho=0.2), "vidro": tom("A6DCF3", brilho=0.5),
    },
    "chef": {
        "pelo": tom("EDBD7C"), "orelha": tom("C98C4D"), "focinho": tom("FCECCD"), "sobr": tom("C98C4D"),
        "jaqueta": tom("F9F9F6", fria=True), "cachecol": tom("DB3D36"), "botao": tom("2B2630", plano=True),
        "madeira": tom("B57F47", brilho=0.25), "calca": tom("5576B8"), "sapato": tom("3A332F", brilho=0.25),
    },
    "astronauta": {
        "pelo": tom("EFE8DD"), "orelha": tom("C2C6D3"), "focinho": tom("FFFFFF", fria=True), "sobr": tom("9A8F80"),
        "traje": tom("F1F3F8", fria=True), "azul": tom("3F70D6", brilho=0.35), "laranja": tom("F28B2E"),
        "cinza": tom("A9B3C6", brilho=0.35), "bota": tom("5E6C8E", brilho=0.2), "painel": tom("39425A"),
        "vermelho": tom("E0443C", brilho=0.3), "amarelo": tom("FFD447", brilho=0.3),
        "capacete": tom("F6F8FC", brilho=0.0, fria=True), "chama1": tom("FF8A28", plano=True),
        "chama2": tom("FFD65A", plano=True), "bandeira": tom("2E3C94"), "lua": tom("FFE079", plano=True),
    },
    "dalmata": {
        "mancha": tom("26242D", brilho=0.25), "gravata": tom("CC3640", brilho=0.2),
        "couro": tom("85532F", brilho=0.3), "cartola": tom("2A2831", brilho=0.3),
        "camisa": tom("FFFFFF", fria=True), "prata": tom("C9D0DA", brilho=0.5),
    },
}


def gerar_textura(caminho, pal):
    img = Image.new("RGB", (TEX_W, TEX_H), (255, 0, 255))
    px = img.load()
    for nome, (base, sombra, funda, brilho) in pal.items():
        r = ROW[nome]
        cores = (funda, sombra, base, brilho or base)
        for x in range(TEX_W):
            faixa = sum(x >= c for c in CORTES)
            for y in range(LINHA_PX):
                px[x, TEX_H - 1 - (r * LINHA_PX + y)] = cores[faixa]
    img.save(caminho)


def usar_paleta(skin):
    pal = dict(COMUM)
    for k, v in PAL_SKIN[skin].items():
        pal[k] = v
    assert len(pal) <= NLIN
    ROW.clear()
    ROW.update({n: i for i, n in enumerate(pal)})
    return pal


# ---------------------------------------------------------------- utilidades de geometria
def V(p):
    """glTF (x dir, y cima, z frente) -> Blender (x, -z, y)."""
    return Vector((p[0], -p[2], p[1]))


def G(v):
    """Blender -> glTF."""
    return Vector((v.x, v.z, -v.y))


def lerp(a, b, t):
    return a + (b - a) * t


def objeto(nome, bm):
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.collection.objects.link(ob)
    return ob


def tubo(nome, caminho, rx, rz, segs=20, linhas=None, tampa0=True, tampa1=True, ref=(0, 0, 1), fechado=False):
    """Tubo com anéis elípticos ao longo de um caminho (glTF). rx/rz = raios por anel (u = T x ref, v = T x u).
    `linhas[i]` = linha da paleta do trecho entre o anel i e i+1. `fechado`: laço (toro)."""
    bm = bmesh.new()
    n = len(caminho)
    P = [Vector(p) for p in caminho]
    aneis = []
    for i in range(n):
        if fechado:
            T = (P[(i + 1) % n] - P[(i - 1) % n]).normalized()
        else:
            T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        u = T.cross(Vector(ref))
        if u.length < 1e-4:
            u = T.cross(Vector((0, 1, 0)))
        u.normalize()
        v = T.cross(u).normalized()
        anel = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            anel.append(bm.verts.new(V(P[i] + u * (rx[i] * math.cos(a)) + v * (rz[i] * math.sin(a)))))
        aneis.append(anel)
    ntr = n if fechado else n - 1
    linhas = linhas or [0] * ntr
    for i in range(ntr):
        j = (i + 1) % n
        for k in range(segs):
            f = bm.faces.new((aneis[i][k], aneis[i][(k + 1) % segs], aneis[j][(k + 1) % segs], aneis[j][k]))
            f.material_index = linhas[i]
    if not fechado:
        if tampa0:
            f = bm.faces.new(aneis[0][::-1]); f.material_index = linhas[0]
        if tampa1:
            f = bm.faces.new(aneis[-1]); f.material_index = linhas[-1]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


def elipsoide(nome, c, rx, ry, rz, linha, segs=14, nan=8):
    caminho, arx, arz = [], [], []
    for i in range(nan + 1):
        th = math.pi * i / nan
        caminho.append((c[0], c[1] + ry * math.cos(th), c[2]))
        s = max(math.sin(th), 0.05)
        arx.append(rx * s); arz.append(rz * s)
    return tubo(nome, caminho, arx, arz, segs=segs, linhas=[linha] * nan)


def anel_pontos(c, rx, rz, n=20, plano="xz"):
    """Pontos de uma elipse (glTF). plano 'xz' horizontal (y=c.y); 'xy' vertical de frente."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        if plano == "xz":
            pts.append((c[0] + rx * math.cos(a), c[1], c[2] + rz * math.sin(a)))
        else:
            pts.append((c[0] + rx * math.cos(a), c[1] + rz * math.sin(a), c[2]))
    return pts


def folha(nome, fn, nu, nv, linha=0):
    bm = bmesh.new()
    g = [[bm.verts.new(V(fn(i / nu, j / nv))) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            try:
                f = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
                f.material_index = linha
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return objeto(nome, bm)


def poligonos(nome, polis, linhas):
    bm = bmesh.new()
    for pts, lin in zip(polis, linhas):
        vs = [bm.verts.new(V(p)) for p in pts]
        f = bm.faces.new(vs); f.material_index = lin
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return objeto(nome, bm)


def caixa(nome, c, w, h, d, linha):
    """Caixa (w em x, h em y, d em z), glTF, centrada em c."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = V((c[0] + v.co.x * w, c[1] + v.co.z * h, c[2] - v.co.y * d))
    for f in bm.faces:
        f.material_index = linha
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


def mod(ob, tipo, **kw):
    m = ob.modifiers.new(tipo.title(), tipo)
    for k, v in kw.items():
        setattr(m, k, v)
    return m


def aplicar(ob, recalc=True):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    antigo = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(antigo)
    if recalc:
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
    return ob


def subdiv(ob, n=1):
    mod(ob, "SUBSURF", levels=n, render_levels=n, quality=3)


def solidify(ob, esp, offset=0.0):
    mod(ob, "SOLIDIFY", thickness=esp, offset=offset, use_even_offset=True, use_rim=True)


def bevel(ob, larg, angulo=35, seg=1):
    mod(ob, "BEVEL", width=larg, segments=seg, limit_method="ANGLE", angle_limit=math.radians(angulo))


def xform(ob, M=None, t=(0, 0, 0)):
    """Aplica a um objeto uma transformação em coordenadas glTF: p -> M @ p + t."""
    M = M or Matrix.Identity(3)
    t = Vector(t)
    for v in ob.data.vertices:
        v.co = V(M @ G(v.co) + t)
    return ob


def rot(ax=0.0, ay=0.0, az=0.0):
    """Matriz 3x3 de rotação (graus) em coordenadas glTF: aplica X, depois Y, depois Z."""
    return (Matrix.Rotation(math.radians(az), 3, "Z") @ Matrix.Rotation(math.radians(ay), 3, "Y")
            @ Matrix.Rotation(math.radians(ax), 3, "X"))


def bvh_de(*obs):
    bm = bmesh.new()
    for ob in obs:
        bm.from_mesh(ob.data)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


def projetar(bvh, x, y, folga=0.0):
    """Projeta (x,y) na superfície a partir da frente (raio de +z para -z). Devolve (ponto, normal) glTF."""
    hit = bvh.ray_cast(V((x, y, 2.0)), V((0, 0, -1)))
    if hit[0] is None:
        return Vector((x, y, 0.0)), Vector((0, 0, 1))
    n = G(hit[1])
    return G(hit[0]) + n * folga, n


def ponto_em(bvh, alvo, d, dist=0.7):
    """Raio saindo de alvo - d*dist na direção d; devolve (ponto, normal) glTF (ou None)."""
    d = Vector(d).normalized()
    o = Vector(alvo) - d * dist
    hit = bvh.ray_cast(V(o), V(d))
    if hit[0] is None:
        return None, None
    return G(hit[0]), G(hit[1]).normalized()


def poli_forma(n, giro=0.0):
    """Raio relativo (1 = circunradio) de um polígono regular em função do ângulo."""
    def f(a):
        s = 2 * math.pi / n
        b = ((a - giro + s / 2) % s) - s / 2
        return math.cos(s / 2) / math.cos(b)
    return f


def estrela_forma(n, k=0.45, giro=0.0):
    def f(a):
        s = math.pi / n
        b = ((a - giro) % (2 * s)) / s
        return 1.0 if abs(b - 1.0) < 1e-9 else (lerp(1.0, k, b) if b <= 1 else lerp(k, 1.0, b - 1))
    return f


def decalque(nome, bvh, alvo, d, ru, rv, linha, aneis=2, segs=14, folga=0.004, giro=0.0, forma=None, dist=0.8):
    """Disco/forma achatada projetada sobre a superfície (um raio por vértice na direção d), levantada `folga`.
    `alvo` = ponto aproximado na superfície; `ru`/`rv` = semieixos; `giro` = rotação no plano (graus)."""
    d = Vector(d).normalized()
    a = d.cross(Vector((0, 1, 0)))
    if a.length < 0.1:
        a = d.cross(Vector((1, 0, 0)))
    a.normalize()
    b = a.cross(d).normalized()
    g = math.radians(giro)
    a2 = a * math.cos(g) + b * math.sin(g)
    b2 = -a * math.sin(g) + b * math.cos(g)
    o = Vector(alvo) - d * dist
    bm = bmesh.new()

    def hit_de(off_a, off_b):
        p = o + a2 * off_a + b2 * off_b
        h = bvh.ray_cast(V(p), V(d))
        if h[0] is None:
            return None
        return G(h[0]) + G(h[1]).normalized() * folga

    c0 = hit_de(0, 0)
    if c0 is None:
        bm.free()
        return None
    vc = bm.verts.new(V(c0))
    grade = [[None] * segs for _ in range(aneis)]
    for k in range(aneis):
        r = (k + 1) / aneis
        for j in range(segs):
            ang = 2 * math.pi * j / segs
            rr = r * (forma(ang) if forma else 1.0)
            p = hit_de(ru * rr * math.cos(ang), rv * rr * math.sin(ang))
            grade[k][j] = bm.verts.new(V(p)) if p is not None else None
    fs = []
    for j in range(segs):
        j2 = (j + 1) % segs
        if grade[0][j] and grade[0][j2]:
            fs.append(bm.faces.new((vc, grade[0][j], grade[0][j2])))
        for k in range(aneis - 1):
            q = (grade[k][j], grade[k + 1][j], grade[k + 1][j2], grade[k][j2])
            if all(q):
                fs.append(bm.faces.new(q))
    bm.normal_update()
    for f in fs:
        f.material_index = linha
        if f.normal.dot(V(d)) > 0:
            f.normal_flip()
    return objeto(nome, bm)


# ---------------------------------------------------------------- cel shading baked em UV + contorno
def uv_toon(ob, lado_plano=False, ang=55, vies=None):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    lim = math.radians(ang)
    L = V(LUZ)
    for f in bm.faces:
        v = (f.material_index + 0.5) / NLIN
        for l in f.loops:
            if lado_plano:
                n = f.normal
            else:
                acc = Vector()
                for g in l.vert.link_faces:
                    if g.normal.angle(f.normal) < lim:
                        acc += g.normal * g.calc_area()
                n = acc.normalized() if acc.length > 0 else f.normal
            ndl = n.dot(L) + (vies(G(l.vert.co).y) if vies else 0.0)
            l[uv].uv = (min(1.0, max(0.0, (ndl + 1) * 0.5)), v)
    bm.to_mesh(me); bm.free()


def casco(ob, esp, nome, ratio=0.3):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * esp
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = 0
    h = objeto(nome, bm)
    if ratio < 1:
        mod(h, "DECIMATE", decimate_type="COLLAPSE", ratio=ratio, use_collapse_triangulate=True)
        aplicar(h, recalc=False)
    return h


def juntar(nome, obs):
    bm = bmesh.new()
    for o in obs:
        bm.from_mesh(o.data)
    ob = objeto(nome, bm)
    for o in obs:
        bpy.data.objects.remove(o)
    return ob


class Ctx:
    def __init__(self):
        self.partes = {}  # grupo -> [(ob, espessura, ratio)]
        self.olhos = []

    def add(self, grupo, ob, t, plano=False, vies=None, ratio=0.3):
        uv_toon(ob, plano, vies=vies)
        self.partes.setdefault(grupo, []).append((ob, t, ratio))
        return ob

    def tubo(self, grupo, nome, caminho, rx, rz, linhas, t, segs=16, sub=None, ref=(0, 0, 1), fechado=False,
             tampa0=True, tampa1=True, ratio=0.3):
        if sub is None:
            sub = 0 if fechado else 1
        if isinstance(linhas, str):
            linhas = [linhas] * (len(caminho) if fechado else len(caminho) - 1)
        ob = tubo(nome, caminho, rx, rz, segs=segs, linhas=[ROW[x] for x in linhas], ref=ref, fechado=fechado,
                  tampa0=tampa0, tampa1=tampa1)
        if sub:
            subdiv(ob, sub); aplicar(ob)
        return self.add(grupo, ob, t, ratio=ratio)

    def elip(self, grupo, nome, c, r, linha, t, segs=14, nan=8, sub=1, ratio=0.3, M=None):
        ob = elipsoide(nome, c, r[0], r[1], r[2], ROW[linha], segs=segs, nan=nan)
        if sub:
            subdiv(ob, sub); aplicar(ob)
        if M is not None:
            xform(ob, M, c)  # M gira em torno de c: reposiciona
        return self.add(grupo, ob, t, ratio=ratio)

    def elip_rot(self, grupo, nome, c, r, linha, t, M, segs=14, nan=8, sub=1, ratio=0.3):
        """Elipsóide centrado em c, girado por M em torno do próprio centro."""
        ob = elipsoide(nome, (0, 0, 0), r[0], r[1], r[2], ROW[linha], segs=segs, nan=nan)
        if sub:
            subdiv(ob, sub); aplicar(ob)
        xform(ob, M, c)
        return self.add(grupo, ob, t, ratio=ratio)

    def decal(self, grupo, nome, bvh, alvo, d, ru, rv, linha, **kw):
        ob = decalque(nome, bvh, alvo, d, ru, rv, ROW[linha], **kw)
        if ob is None:
            return None
        return self.add(grupo, ob, 0.0)


def meio_focinho(nome, cima, linha_ext, linha_int, n=8):
    """Metade (de cima ou de baixo) do focinho: casca em meia-elipse + face plana na linha da boca (cavidade escura).
    Sem subdivisão (a face plana não pode arredondar): os anéis de FOC_* já são densos."""
    bm = bmesh.new()
    sg = 1 if cima else -1
    rzs = FOC_RZ_CIMA if cima else FOC_RZ_BAIXO
    arcs = []
    for i, z in enumerate(FOC_Z):
        arcs.append([bm.verts.new(V((FOC_RX[i] * math.cos(math.pi * k / n),
                                     FOC_YL[i] + sg * rzs[i] * math.sin(math.pi * k / n), z))) for k in range(n + 1)])
    for i in range(len(FOC_Z) - 1):
        for k in range(n):
            f = bm.faces.new((arcs[i][k], arcs[i][k + 1], arcs[i + 1][k + 1], arcs[i + 1][k]))
            f.material_index = ROW[linha_ext]
        f = bm.faces.new((arcs[i][0], arcs[i + 1][0], arcs[i + 1][n], arcs[i][n]))
        f.material_index = ROW[linha_int]
    f = bm.faces.new(arcs[-1]); f.material_index = ROW[linha_ext]
    f = bm.faces.new(arcs[0][::-1]); f.material_index = ROW[linha_ext]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


# ---------------------------------------------------------------- o cachorro base (parametrizado por skin)
CAB_C = (0.0, 0.658, 0.010)
CAB_R = (0.250, 0.214, 0.228)
# boca: linha da boca (y) por anel do focinho; a mandíbula gira em torno da dobradiça (0, y, HINGE_Z)
HINGE_Z = 0.150
FOC_Z = [0.100, 0.170, 0.225, 0.275, 0.315, 0.338, 0.350]
FOC_YL = [0.560, 0.558, 0.556, 0.554, 0.552, 0.551, 0.551]
FOC_RX = [0.088, 0.092, 0.090, 0.082, 0.066, 0.046, 0.022]
FOC_RZ_CIMA = [0.108, 0.106, 0.100, 0.090, 0.075, 0.057, 0.030]
FOC_RZ_BAIXO = [0.056, 0.056, 0.053, 0.047, 0.040, 0.031, 0.016]


def cao(c, cfg):
    """Cria o corpo do cachorro (grupo 'corpo'): cabeça, tronco, focinho, orelhas, braços, pernas, cauda, rosto.
    Devolve dict com BVHs para os acessórios."""
    S = cfg
    R_pelo, R_orelha = S["pelo"], S["orelha"]
    R_focinho = S.get("focinho", "creme")
    R_pata = S.get("pata", "creme")

    # --- cabeça (elipsóide grande)
    cab = elipsoide("cabeca", CAB_C, *CAB_R, ROW[R_pelo], segs=18, nan=8)
    subdiv(cab, 1); aplicar(cab)
    c.add("corpo", cab, 0.011, ratio=0.3)

    # --- tronco (pêra), linhas por trecho
    ty = [0.135, 0.150, 0.205, 0.285, 0.365, 0.435, 0.495, 0.520]
    trx = S.get("torso_rx", [0.060, 0.128, 0.166, 0.172, 0.152, 0.124, 0.098, 0.062])
    trz = [r * 0.88 for r in trx]
    linhas_t = S.get("torso_linhas", [R_pelo] * 7)
    tor = tubo("tronco", [(0, y, 0.0) for y in ty], trx, trz, segs=18, linhas=[ROW[x] for x in linhas_t])
    subdiv(tor, 1); aplicar(tor)
    c.add("corpo", tor, 0.011, vies=S.get("vies"), ratio=0.3)
    bvh_tor = bvh_de(tor)

    # --- focinho: metade de cima (corpo) + mandíbula (objeto separado, pivô na dobradiça) + cavidade escura
    sup = meio_focinho("focinho", True, R_focinho, "boca")
    c.add("corpo", sup, 0.008, ratio=0.4)
    inf = meio_focinho("mand_casca", False, R_focinho, "boca")
    c.add("mandibula", inf, 0.007, ratio=0.4)
    bvh_cab = bvh_de(cab)
    bvh_sup = bvh_de(sup)
    bvh_rosto = bvh_de(cab, sup, inf)
    nar = elipsoide("nariz", (0, 0.600, 0.323), 0.045, 0.032, 0.033, ROW["nariz"], segs=12, nan=7)
    subdiv(nar, 1); aplicar(nar)
    c.add("corpo", nar, 0.005, ratio=0.5)
    # garganta: mancha escura na cabeça (atrás da abertura); escondida pelo focinho com a boca fechada
    c.decal("corpo", "garganta", bvh_cab, (0, 0.530, 0.20), (0, 0.12, -1), 0.074, 0.050, "boca", aneis=2, segs=16,
            folga=0.003)
    # língua dentro da boca (na mandíbula: acompanha a abertura), escondida com a boca fechada
    lg = elipsoide("lingua_int", (0, 0.556, 0.225), 0.034, 0.016, 0.075, ROW["lingua"], segs=12, nan=6)
    subdiv(lg, 1); aplicar(lg)
    c.add("mandibula", lg, 0.0, ratio=1.0)

    # --- boca: sulco abaixo do nariz + covinhas (a linha da boca é a divisão entre o focinho e a mandíbula)
    boca = S.get("boca", "sorriso")
    traco = 0.0048
    lin = []
    if boca != "seria":
        lin.append([(0.0, 0.567), (0.0, 0.5535)])
    for sg in (1, -1):
        if boca in ("sorriso", "lingua", "aberta"):
            pts_s = [(0.262, 0.553), (0.238, 0.556), (0.218, 0.564), (0.205, 0.576)]
        else:
            pts_s = [(0.262, 0.553), (0.236, 0.553), (0.214, 0.556)]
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
            for y in (0.567, 0.5535):
                p, n = projetar(bvh_sup, 0.0, y, 0.002)
                pts.append((p.x, p.y, p.z))
        m = tubo("boca", pts, [traco] * len(pts), [traco] * len(pts), segs=5, linhas=[ROW["preto"]] * (len(pts) - 1))
        c.add("corpo", m, 0.0)
    if boca == "lingua":
        tl = tubo("lingua", [(0, 0.556, 0.250), (0, 0.553, 0.330), (0, 0.534, 0.366), (0, 0.498, 0.372), (0, 0.472, 0.362)],
                  [0.030, 0.034, 0.038, 0.038, 0.020], [0.010, 0.012, 0.013, 0.013, 0.009], segs=10,
                  linhas=[ROW["lingua"]] * 4, ref=(1, 0, 0))
        subdiv(tl, 1); aplicar(tl)
        c.add("mandibula", tl, 0.006, ratio=0.5)

    # --- bochechas
    if S.get("bochecha"):
        for sg in (1, -1):
            d = Vector((-sg * 0.45, 0.0, -1.0))
            c.decal("corpo", "bochecha", bvh_cab, (sg * 0.152, 0.600, 0.150), d, 0.034, 0.022, "rosa", segs=12,
                    folga=0.0035)

    # --- sobrancelhas
    sob = S.get("sobrancelha")
    if sob == "pontos":
        for sg in (1, -1):
            c.decal("corpo", "sobr", bvh_cab, (sg * 0.090, 0.752, 0.18), (0, -0.30, -1), 0.030, 0.019, S["sobr"],
                    giro=sg * 12, segs=12, folga=0.004)
    elif sob == "franzida":
        for sg in (1, -1):
            c.decal("corpo", "sobr", bvh_cab, (sg * 0.088, 0.748, 0.18), (0, -0.30, -1), 0.040, 0.011, S["sobr"],
                    giro=-sg * 22, segs=12, folga=0.004)

    # --- orelhas caídas
    es = S.get("orelha_esc", (1.0, 1.0))  # (largura, comprimento)
    for sg in (1, -1):
        e = S.get("orelha_pts", [(0.150, 0.800), (0.205, 0.765), (0.255, 0.690), (0.272, 0.600), (0.262, 0.530)])
        e = [(sg * (0.150 + (x - 0.150) * es[1] ** 0.3), 0.800 + (y - 0.800) * es[1], 0.0 + 0.004 * i) for i, (x, y) in enumerate(e)]
        ort = [0.020, 0.026, 0.028, 0.026, 0.012]
        orz = [w * es[0] for w in (0.046, 0.076, 0.090, 0.082, 0.045)]
        o = tubo("orelha", e, ort, orz, segs=10, linhas=[ROW[R_orelha]] * 4)
        subdiv(o, 1); aplicar(o)
        c.add("corpo", o, 0.009, ratio=0.35)

    # --- braços (afastados do tronco, T-pose leve) e pernas/pés
    b_rows = S.get("braco_linhas", [R_pelo, R_pelo, R_pelo, R_pata, R_pata])
    br = S.get("braco_r", 1.0)
    for sg in (1, -1):
        cam = [(sg * 0.190, 0.418, 0.0), (sg * 0.212, 0.374, 0.008), (sg * 0.236, 0.328, 0.019),
               (sg * 0.256, 0.288, 0.030), (sg * 0.268, 0.260, 0.037), (sg * 0.275, 0.243, 0.041)]
        r = [x * br for x in (0.040, 0.044, 0.043, 0.045, 0.054, 0.016)]
        a = tubo("braco", cam, r, r, segs=10, linhas=[ROW[x] for x in b_rows])
        subdiv(a, 1); aplicar(a)
        c.add("corpo", a, 0.009, vies=S.get("vies_braco"), ratio=0.35)

    r_perna = S.get("perna", R_pelo)
    r_pe = S.get("pe", R_pata)
    for sg in (1, -1):
        x = sg * 0.090
        pn = tubo("perna", [(x, 0.215, 0.0), (x, 0.110, 0.005), (x, 0.060, 0.010)], [0.058, 0.053, 0.050],
                  [0.058, 0.053, 0.050], segs=10, linhas=[ROW[r_perna]] * 2)
        subdiv(pn, 1); aplicar(pn)
        c.add("corpo", pn, 0.009, vies=S.get("vies_perna"), ratio=0.35)
        pe = tubo("pe", [(x, 0.036, z) for z in (-0.045, 0.030, 0.100, 0.160, 0.205)],
                  [0.047, 0.064, 0.067, 0.060, 0.032], [0.034, 0.039, 0.038, 0.033, 0.018], segs=10,
                  linhas=[ROW[r_pe]] * 4, ref=(0, 1, 0))
        subdiv(pe, 1); aplicar(pe)
        c.add("corpo", pe, 0.009, ratio=0.35)

    # --- cauda
    cp = S.get("cauda_pts", [(0, 0.218, -0.158), (0, 0.236, -0.232), (0, 0.300, -0.280), (0, 0.390, -0.282),
                              (0, 0.455, -0.232), (0, 0.462, -0.170)])
    cr = S.get("cauda_r", [0.032, 0.037, 0.041, 0.040, 0.034, 0.016])
    cl = S.get("cauda_linhas", [R_pelo] * (len(cp) - 1))
    ct = tubo("cauda", cp, cr, cr, segs=10, linhas=[ROW[x] for x in cl], ref=(1, 0, 0))
    subdiv(ct, 1); aplicar(ct)
    c.add("corpo", ct, 0.009, ratio=0.35)

    # --- barriga / peito (decalque claro)
    if S.get("barriga"):
        c.decal("corpo", "barriga", bvh_tor, (0, 0.325, 0.2), (0, 0, -1), 0.090, 0.125, S["barriga"], aneis=3, segs=16,
                folga=0.004)
    return {"cab": cab, "foc": sup, "tor": tor, "bvh_cab": bvh_cab, "bvh_rosto": bvh_rosto, "bvh_tor": bvh_tor}


def olho(c, base, lado, x, y, rx, ry, prof=0.012, brilho=0.36):
    """Olho oval preto com brilhinho; origem no centro (para piscar escalar Y). lado=+1 -> olho_e (+X)."""
    p, n = projetar(base["bvh_cab"], x * lado, y, 0.0)
    n = n.normalized()
    zx = n
    xx = Vector((0, 1, 0)).cross(zx).normalized()
    yy = zx.cross(xx).normalized()
    M = Matrix(((xx.x, yy.x, zx.x), (xx.y, yy.y, zx.y), (xx.z, yy.z, zx.z)))
    centro = p - n * 0.001
    partes = []
    for nome, cen, S3, lin in (
            ("olho_p", centro, (rx, ry, prof), ROW["preto"]),
            ("olho_b", centro + xx * (rx * 0.30) + yy * (ry * 0.36) + n * (prof * 0.62),
             (rx * brilho, rx * brilho, prof * 0.45), ROW["olho_brilho"])):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12 if lin == ROW["preto"] else 8, v_segments=8 if lin == ROW["preto"] else 6, radius=1.0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        Sd = Matrix.Diagonal(S3)
        for v in bm.verts:
            v.co = V(M @ (Sd @ v.co) + cen)
        for f in bm.faces:
            f.material_index = lin
        partes.append(objeto(nome, bm))
        uv_toon(partes[-1], True)
    ob = juntar("olho_e" if lado > 0 else "olho_d", partes)
    c.olhos.append(ob)
    return ob


# ---------------------------------------------------------------- skins
def skin_caramelo(c):
    cfg = dict(pelo="pelo", orelha="orelha", focinho="creme", pata="creme", barriga="creme", boca="lingua",
               bochecha=True, sobrancelha="pontos", sobr="sobr",
               cauda_linhas=["pelo", "pelo", "pelo", "pelo", "creme"],
               orelha_esc=(1.05, 1.0),
               cauda_r=[0.036, 0.042, 0.046, 0.045, 0.039, 0.020])
    base = cao(c, cfg)
    for lado in (1, -1):
        olho(c, base, lado, 0.090, 0.682, 0.034, 0.048)
    # topete (3 tufos) no alto da cabeça
    for x, h, inc in ((-0.030, 0.060, -0.010), (0.0, 0.080, 0.0), (0.032, 0.056, 0.012)):
        c.tubo("corpo", "tufo", [(x, 0.835, 0.050), (x + inc * 0.5, 0.835 + h * 0.55, 0.062), (x + inc, 0.835 + h, 0.085)],
               [0.024, 0.019, 0.004], [0.020, 0.016, 0.004], "pelo", 0.006, segs=8, ratio=0.5)
    # coleira azul + plaquinha de ouro
    c.tubo("ac_corpo", "coleira", anel_pontos((0, 0.452, 0.005), 0.122, 0.112, 22), [0.014] * 22, [0.0105] * 22,
           "coleira", 0.005, segs=10, ref=(0, 1, 0), fechado=True, sub=1, ratio=0.4)
    c.tubo("ac_corpo", "plaq", [(0, 0.418, 0.118), (0, 0.418, 0.128), (0, 0.418, 0.134)], [0.026, 0.026, 0.016],
           [0.026, 0.026, 0.016], "ouro", 0.005, segs=12, ref=(1, 0, 0), ratio=0.5)
    # moedinha (o "troquinho") segurada na mão direita (-X)
    px, py, pz = -0.268, 0.252, 0.040
    cx, cy, cz = px, py + 0.070, pz + 0.022
    c.tubo("mao", "moeda", [(cx, cy, cz - 0.009), (cx, cy, cz + 0.009)], [0.054, 0.054], [0.054, 0.054], "ouro", 0.007,
           segs=18, sub=0, ref=(0, 1, 0), ratio=0.5)
    c.tubo("mao", "moeda_miolo", [(cx, cy, cz + 0.008), (cx, cy, cz + 0.013)], [0.037, 0.037], [0.037, 0.037], "ouro_esc",
           0.0, segs=16, sub=0, ref=(0, 1, 0), ratio=1.0)
    c.partes["mao"][-1] = (c.partes["mao"][-1][0], 0.0, 1.0)
    return cfg


def skin_policial(c):
    cfg = dict(pelo="pelo", orelha="orelha", focinho="focinho", pata="pelo", boca="seria", sobrancelha=None,
               sobr="sobr",
               torso_linhas=["calca", "calca", "uniforme", "uniforme", "uniforme", "uniforme", "uniforme"],
               braco_linhas=["uniforme", "uniforme", "uniforme", "pelo", "pelo"], perna="calca", pe="bota",
               orelha_esc=(0.95, 0.85),
               cauda_pts=[(0, 0.218, -0.158), (0, 0.240, -0.230), (0, 0.300, -0.272), (0, 0.370, -0.285),
                          (0, 0.420, -0.262)], cauda_r=[0.030, 0.034, 0.036, 0.030, 0.014])
    base = cao(c, cfg)
    for lado in (1, -1):
        olho(c, base, lado, 0.090, 0.678, 0.029, 0.037)
    bt = base["bvh_tor"]
    # camisa/colarinho claro (V) sob o pescoço + gravata preta
    c.decal("ac_corpo", "camisa", bt, (0, 0.425, 0.2), (0, 0, -1), 0.060, 0.075, "camisa", aneis=3, segs=14,
            folga=0.006, forma=poli_forma(3, math.radians(90) + math.pi))
    c.decal("ac_corpo", "gravata", bt, (0, 0.395, 0.2), (0, 0, -1), 0.020, 0.075, "preto", aneis=2, segs=10,
            folga=0.009, forma=poli_forma(3, math.radians(90) + math.pi))
    # botões dourados
    for y in (0.34, 0.28, 0.22):
        c.decal("ac_corpo", "botao", bt, (0.0, y, 0.2), (0, 0, -1), 0.014, 0.014, "ouro", aneis=1, segs=10, folga=0.008)
    # distintivo (estrela dourada) no peito
    c.decal("ac_corpo", "estrela", bt, (0.075, 0.375, 0.2), (0.15, 0, -1), 0.038, 0.038, "ouro", aneis=2, segs=30,
            folga=0.008, forma=estrela_forma(5, 0.50, math.radians(90)))
    # cinto + fivela
    c.tubo("ac_corpo", "cinto", anel_pontos((0, 0.215, 0.0), 0.173, 0.150, 24), [0.0085] * 24, [0.021] * 24,
           "cinto", 0.005, segs=10, ref=(0, 1, 0), fechado=True, ratio=0.4)
    fv = caixa("fivela", (0, 0.215, 0.152), 0.046, 0.040, 0.012, ROW["ouro"])
    bevel(fv, 0.004); aplicar(fv)
    c.add("ac_corpo", fv, 0.004, plano=True, ratio=0.6)
    # quepe: copa + faixa + dourado + viseira
    cp_y = [0.742, 0.772, 0.825, 0.872, 0.888, 0.894]
    cp_rx = [0.200, 0.206, 0.216, 0.226, 0.216, 0.100]
    cp_rz = [r * 0.97 for r in cp_rx]
    c.tubo("cabeca", "copa", [(0, y, 0.004) for y in cp_y], cp_rx, cp_rz,
           ["viseira", "bone", "bone", "bone", "bone"], 0.010, segs=22)
    c.tubo("cabeca", "faixa_ouro", anel_pontos((0, 0.778, 0.004), 0.2095, 0.203, 22), [0.0070] * 22, [0.0085] * 22,
           "ouro", 0.0, segs=8, ref=(0, 1, 0), fechado=True, ratio=1.0)
    c.partes["cabeca"][-1] = (c.partes["cabeca"][-1][0], 0.0, 1.0)

    def visor(s, t):
        ph = math.radians(lerp(-68, 68, s))
        r = lerp(0.19, 0.282, t)
        return (r * math.sin(ph), 0.770 - 0.035 * t ** 1.6, 0.004 + r * math.cos(ph))
    vs = folha("viseira", visor, 14, 3, ROW["viseira"])
    solidify(vs, 0.012); bevel(vs, 0.003); aplicar(vs)
    c.add("cabeca", vs, 0.007)
    c.decal("cabeca", "insignia", bvh_de(c.partes["cabeca"][0][0]), (0, 0.815, 0.22), (0, 0, -1), 0.034, 0.034,
            "ouro", aneis=2, segs=16, folga=0.006, forma=estrela_forma(5, 0.55, math.radians(90)))
    # lupa na mão direita (-X): cabo + aro dourado + vidro
    px, py, pz = -0.268, 0.252, 0.040
    ex, ey, ez = px, py + 0.115, pz + 0.075  # ponta do cabo
    cb = tubo("cabo_lupa", [(px, py - 0.02, pz), (px, py + 0.04, pz + 0.03), (ex, ey, ez)],
              [0.017, 0.0165, 0.016], [0.017, 0.0165, 0.016], segs=8, linhas=[ROW["madeira"]] * 2)
    subdiv(cb, 1); aplicar(cb)
    c.add("mao", cb, 0.006, ratio=0.5)
    RL = 0.064
    lc = (ex, ey + RL + 0.004, ez + 0.01)
    c.tubo("mao", "aro_lupa", anel_pontos(lc, RL, RL, 22, "xy"), [0.011] * 22, [0.011] * 22, "ouro", 0.006,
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
    cfg = dict(pelo="pelo", orelha="orelha", focinho="focinho", pata="focinho", barriga=None, boca="aberta",
               bochecha=True, sobrancelha="pontos", sobr="sobr",
               torso_linhas=["jaqueta"] * 7, braco_linhas=["jaqueta", "jaqueta", "jaqueta", "pelo", "pelo"],
               pata_="pelo", perna="calca", pe="sapato", orelha_esc=(1.0, 1.0),
               torso_rx=[0.060, 0.132, 0.172, 0.178, 0.158, 0.128, 0.098, 0.062])
    cfg["pata"] = "pelo"
    base = cao(c, cfg)
    for lado in (1, -1):
        olho(c, base, lado, 0.091, 0.684, 0.030, 0.043)
    bt = base["bvh_tor"]
    # lenço vermelho no pescoço + nó triangular
    c.tubo("ac_corpo", "lenco", anel_pontos((0, 0.455, 0.004), 0.123, 0.113, 22), [0.016] * 22, [0.012] * 22, "cachecol",
           0.005, segs=10, ref=(0, 1, 0), fechado=True, ratio=0.4)
    c.decal("ac_corpo", "no", bt, (0, 0.405, 0.2), (0, 0, -1), 0.040, 0.050, "cachecol", aneis=3, segs=12, folga=0.010,
            forma=poli_forma(3, math.radians(90) + math.pi))
    # botões (duas colunas, jaqueta trespassada)
    for sg in (1, -1):
        for y in (0.345, 0.285, 0.225):
            c.decal("ac_corpo", "botao", bt, (sg * 0.052, y, 0.2), (0, 0, -1), 0.014, 0.014, "botao", aneis=1, segs=10,
                    folga=0.007)
    # toque: faixa + 7 nuvens
    c.tubo("cabeca", "faixa", [(0, 0.760, 0.01), (0, 0.800, 0.01), (0, 0.845, 0.01)], [0.178, 0.186, 0.188],
           [0.172, 0.180, 0.182], "jaqueta", 0.008, segs=20, sub=1, ratio=0.35)
    puffs = [((0, 0.955, 0.01), (0.115, 0.095, 0.115)),
             ((0.130, 0.905, 0.01), (0.085, 0.080, 0.085)), ((-0.130, 0.905, 0.01), (0.085, 0.080, 0.085)),
             ((0.0, 0.905, 0.135), (0.085, 0.080, 0.085)), ((0.0, 0.905, -0.115), (0.085, 0.080, 0.085)),
             ((0.092, 0.925, 0.100), (0.080, 0.075, 0.080)), ((-0.092, 0.925, 0.100), (0.080, 0.075, 0.080)),
             ((0.092, 0.925, -0.085), (0.080, 0.075, 0.080)), ((-0.092, 0.925, -0.085), (0.080, 0.075, 0.080))]
    for ctr, rr in puffs:
        c.elip("cabeca", "nuvem", ctr, rr, "jaqueta", 0.006, segs=14, nan=8, sub=0, ratio=0.5)
    # colher de pau na mão direita
    px, py, pz = -0.268, 0.252, 0.040
    cb = tubo("cabo_colher", [(px, py - 0.03, pz), (px, py + 0.08, pz), (px, py + 0.20, pz)],
              [0.016, 0.015, 0.018], [0.016, 0.015, 0.018], segs=10, linhas=[ROW["madeira"]] * 2)
    subdiv(cb, 1); aplicar(cb)
    c.add("mao", cb, 0.006, ratio=0.5)
    c.elip("mao", "concha", (px, py + 0.265, pz), (0.040, 0.062, 0.016), "madeira", 0.006, segs=14, nan=8, ratio=0.4)
    return cfg


def skin_astronauta(c):
    cfg = dict(pelo="pelo", orelha="orelha", focinho="focinho", pata="traje", boca="sorriso", bochecha=False,
               sobrancelha="pontos", sobr="sobr",
               torso_linhas=["traje"] * 7, braco_linhas=["traje", "traje", "traje", "azul", "traje"], perna="traje",
               pe="bota", orelha_esc=(0.85, 0.8),
               torso_rx=[0.065, 0.132, 0.168, 0.175, 0.162, 0.145, 0.120, 0.080],
               cauda_pts=[(0, 0.218, -0.158), (0, 0.222, -0.230), (0, 0.240, -0.285), (0, 0.272, -0.312)],
               cauda_r=[0.030, 0.034, 0.034, 0.016], cauda_linhas=["pelo"] * 3)
    base = cao(c, cfg)
    for lado in (1, -1):
        olho(c, base, lado, 0.090, 0.684, 0.032, 0.046, brilho=0.40)
    bt = base["bvh_tor"]
    # painel no peito com luzinhas
    c.decal("ac_corpo", "painel", bt, (0, 0.330, 0.2), (0, 0, -1), 0.080, 0.056, "painel", aneis=3, segs=16,
            folga=0.006, forma=poli_forma(4, math.radians(45)))
    for x, cor in ((-0.040, "vermelho"), (0.0, "amarelo"), (0.040, "azul")):
        c.decal("ac_corpo", "luz", bt, (x, 0.332, 0.2), (0, 0, -1), 0.014, 0.014, cor, aneis=1, segs=10, folga=0.011)
    # cinto laranja
    c.tubo("ac_corpo", "cinto", anel_pontos((0, 0.222, 0.0), 0.176, 0.153, 24), [0.0085] * 24, [0.021] * 24,
           "laranja", 0.005, segs=10, ref=(0, 1, 0), fechado=True, ratio=0.4)
    # mochila a jato
    for sg in (1, -1):
        c.tubo("ac_corpo", "tanque", [(sg * 0.062, 0.205, -0.205), (sg * 0.062, 0.300, -0.205), (sg * 0.062, 0.440, -0.205),
                                      (sg * 0.062, 0.470, -0.205)],
               [0.050, 0.052, 0.050, 0.030], [0.050, 0.052, 0.050, 0.030], "cinza", 0.007, segs=14, ratio=0.4)
        c.tubo("ac_corpo", "chama", [(sg * 0.062, 0.215, -0.205), (sg * 0.062, 0.170, -0.205), (sg * 0.062, 0.095, -0.205)],
               [0.034, 0.030, 0.004], [0.034, 0.030, 0.004], ["chama1", "chama1"], 0.0, segs=10, sub=0, ratio=1.0)
        c.partes["ac_corpo"][-1] = (c.partes["ac_corpo"][-1][0], 0.006, 0.5)
        c.tubo("ac_corpo", "chama_i", [(sg * 0.062, 0.215, -0.205), (sg * 0.062, 0.185, -0.205), (sg * 0.062, 0.140, -0.205)],
               [0.018, 0.016, 0.004], [0.018, 0.016, 0.004], ["chama2", "chama2"], 0.0, segs=8, sub=0, ratio=1.0)
    ponte = caixa("ponte", (0, 0.300, -0.205), 0.080, 0.050, 0.040, ROW["azul"])
    bevel(ponte, 0.006); aplicar(ponte)
    c.add("ac_corpo", ponte, 0.005, plano=True, ratio=0.6)
    # capacete: cúpula aberta na frente + aro + antena
    HC = (0.0, 0.660, 0.015)
    RH = 0.318
    TMAX = math.radians(114)
    nan = 9
    cam, rx_, rz_ = [], [], []
    for i in range(nan + 1):
        th = TMAX * i / nan
        cam.append((HC[0], HC[1] + RH * math.cos(th), HC[2]))
        s = max(math.sin(th), 0.04)
        rx_.append(RH * s); rz_.append(RH * s)
    dome = tubo("capacete", cam, rx_, rz_, segs=20, linhas=[ROW["capacete"]] * nan, tampa1=False)
    bm = bmesh.new(); bm.from_mesh(dome.data)
    ALFA = 0.97
    apagar = []
    for f in bm.faces:
        ctr = G(f.calc_center_median()) - Vector(HC)
        if ctr.length > 1e-6 and math.acos(max(-1, min(1, ctr.normalized().z))) < ALFA:
            apagar.append(f)
    bmesh.ops.delete(bm, geom=apagar, context="FACES")
    bm.to_mesh(dome.data); bm.free()
    subdiv(dome, 1); aplicar(dome)
    solidify(dome, 0.016, offset=-1.0); aplicar(dome)
    c.add("cabeca", dome, 0.010, ratio=0.3)
    # aro da viseira
    pts = []
    for i in range(28):
        ph = 2 * math.pi * i / 28
        a = ALFA
        pts.append((HC[0] + (RH + 0.004) * math.sin(a) * math.cos(ph), HC[1] + (RH + 0.004) * math.sin(a) * math.sin(ph),
                    HC[2] + (RH + 0.004) * math.cos(a) - 0.006))
    c.tubo("cabeca", "aro", pts, [0.018] * 28, [0.018] * 28, "azul", 0.007, segs=10, ref=(0, 0, 1), fechado=True,
           ratio=0.4)
    # aro de baixo (pescoço do traje): arco só por trás/lados (a frente fica livre para o rosto)
    yb = HC[1] + RH * math.cos(TMAX)
    rb = RH * math.sin(TMAX)
    arco = []
    for i in range(21):
        ps = math.radians(lerp(52, 308, i / 20))
        arco.append((HC[0] + rb * math.sin(ps), yb, HC[2] + rb * math.cos(ps)))
    c.tubo("cabeca", "aro_baixo", arco, [0.016] * 21, [0.016] * 21, "azul", 0.007, segs=8, ref=(0, 1, 0), sub=0,
           ratio=0.4)
    # antena + bolinha + fones laterais
    c.tubo("cabeca", "antena", [(0.10, 0.972, -0.05), (0.115, 1.020, -0.06), (0.128, 1.075, -0.07)],
           [0.011, 0.011, 0.011], [0.011, 0.011, 0.011], "cinza", 0.006, segs=8, sub=0, ratio=0.6)
    c.elip("cabeca", "antena_bola", (0.128, 1.085, -0.07), (0.027, 0.027, 0.027), "vermelho", 0.005, segs=10, nan=6,
           ratio=0.5)
    for sg in (1, -1):
        c.elip("cabeca", "fone", (sg * 0.335, 0.665, 0.015), (0.028, 0.065, 0.065), "azul", 0.006, segs=12, nan=7,
               ratio=0.4)
    # bandeira com lua na mão direita
    px, py, pz = -0.268, 0.252, 0.040
    c.tubo("mao", "mastro", [(px, py - 0.03, pz), (px, py + 0.15, pz), (px, py + 0.30, pz)], [0.013, 0.013, 0.013],
           [0.013, 0.013, 0.013], "cinza", 0.005, segs=8, sub=0, ratio=0.6)

    def ban(s, t):
        x = px - 0.005 - 0.17 * s
        return (x, py + 0.295 - 0.105 * t + 0.010 * math.sin(s * 6.0), pz + 0.012 * math.sin(s * 5.0))
    bn = folha("bandeira", ban, 8, 3, ROW["bandeira"])
    solidify(bn, 0.008); aplicar(bn)
    c.add("mao", bn, 0.006)
    bvhb = bvh_de(bn)
    c.decal("mao", "lua", bvhb, (px - 0.085, py + 0.245, pz + 0.01), (0, 0, -1), 0.028, 0.028, "lua", aneis=2, segs=14,
            folga=0.010)
    return cfg


def skin_dalmata(c):
    cfg = dict(pelo="branco", orelha="mancha", focinho="branco", pata="branco", boca="sorriso", bochecha=True,
               sobrancelha="pontos", sobr="mancha", barriga=None,
               cauda_pts=[(0, 0.218, -0.158), (0, 0.236, -0.232), (0, 0.292, -0.292), (0, 0.376, -0.328),
                          (0, 0.466, -0.332), (0, 0.560, -0.300)], cauda_r=[0.030, 0.032, 0.030, 0.026, 0.020, 0.008],
               cauda_linhas=["branco", "branco", "branco", "branco", "mancha"],
               orelha_esc=(1.0, 1.0))
    base = cao(c, cfg)
    bt = base["bvh_tor"]
    bv_all = bvh_de(base["cab"], base["tor"], *[o for o, _, _ in c.partes["corpo"] if o.name.startswith(("braco", "perna", "cauda"))])
    # mancha ao redor do olho esquerdo (+X) e olhos
    c.decal("corpo", "mancha_olho", base["bvh_cab"], (0.112, 0.668, 0.18), (0, 0, -1), 0.058, 0.064, "mancha", aneis=3,
            segs=16, folga=0.0030)
    for lado in (1, -1):
        olho(c, base, lado, 0.090, 0.684, 0.030, 0.043)
    # manchas no corpo
    ms = [
        ("t1", bt, (-0.060, 0.340, 0.2), (0, 0, -1), 0.040, 0.034, 20),
        ("t2", bt, (0.085, 0.250, 0.2), (0, 0, -1), 0.030, 0.040, -10),
        ("t3", bt, (-0.095, 0.200, 0.2), (0, 0, -1), 0.026, 0.026, 0),
        ("t4", bt, (0.040, 0.405, 0.2), (0, 0, -1), 0.020, 0.018, 0),
        ("t5", bt, (0.120, 0.330, 0.0), (-1, 0, 0), 0.040, 0.034, 0),
        ("t6", bt, (-0.130, 0.280, -0.02), (1, 0, 0), 0.034, 0.044, 30),
        ("t7", bt, (0.040, 0.320, -0.30), (0, 0, 1), 0.050, 0.040, 0),
        ("t8", bt, (-0.070, 0.230, -0.30), (0, 0, 1), 0.034, 0.030, 0),
        ("cab1", base["bvh_cab"], (-0.120, 0.770, 0.10), (0.2, -0.3, -1), 0.034, 0.028, 10),
        ("cab2", base["bvh_cab"], (0.030, 0.840, -0.02), (0, -1, 0), 0.030, 0.034, 0),
    ]
    for nome, bv, alvo, d, ru, rv, g in ms:
        c.decal("corpo", "mancha_" + nome, bv, alvo, d, ru, rv, "mancha", aneis=2, segs=12, folga=0.0045, giro=g)
    # manchas nos braços / pernas / cauda: peças já criadas, projeta via BVH de cada uma
    outros = [o for o, _, _ in c.partes["corpo"] if o.name.startswith(("braco", "perna"))]
    for i, ob in enumerate(outros[:4]):
        b2 = bvh_de(ob)
        cen = sum((G(v.co) for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        sg = 1 if cen.x > 0 else -1
        if ob.name.startswith("braco"):
            c.decal("corpo", "mancha_b", b2, (cen.x + sg * 0.01, cen.y + 0.01, cen.z), (-sg, 0, 0), 0.022, 0.026,
                    "mancha", aneis=2, segs=10, folga=0.004, dist=0.3)
    # gravata vermelha: nó + lâmina, projetada sobre o peito
    def grav(s, t):
        y = lerp(0.440, 0.268, t)
        if t < 0.13:
            w = lerp(0.016, 0.012, t / 0.13)
        elif t < 0.92:
            w = lerp(0.012, 0.030, (t - 0.13) / 0.79)
        else:
            w = lerp(0.030, 0.0, (t - 0.92) / 0.08)
        x = lerp(-1, 1, s) * w
        p, n = projetar(bt, x, y, 0.014)
        return (p.x, p.y, p.z + (0.007 if t < 0.13 else 0))
    gr = folha("gravata", grav, 4, 18, ROW["gravata"])
    solidify(gr, 0.009); bevel(gr, 0.0025); aplicar(gr)
    c.add("ac_corpo", gr, 0.006)
    # colarinho branco
    c.tubo("ac_corpo", "colarinho", anel_pontos((0, 0.452, 0.004), 0.124, 0.114, 22), [0.015] * 22, [0.012] * 22,
           "camisa", 0.005, segs=10, ref=(0, 1, 0), fechado=True, ratio=0.4)
    # monóculo (olho +X)
    pm, nm = projetar(base["bvh_cab"], 0.088, 0.684, 0.0)
    nmn = nm.normalized()
    mono = tubo("monoculo", anel_pontos((0, 0, 0), 0.050, 0.050, 22, "xy"), [0.0105] * 22, [0.0105] * 22, segs=8,
                linhas=[ROW["ouro"]] * 22, ref=(0, 0, 1), fechado=True)
    ang_y = math.degrees(math.atan2(nmn.x, nmn.z))
    xform(mono, rot(0, ang_y, 0), pm + nmn * 0.030)
    subdiv(mono, 1); aplicar(mono)
    c.add("ac_corpo", mono, 0.004, ratio=0.5)
    # cartola preta com faixa vermelha
    hy = [0.795, 0.800, 0.860, 0.866, 0.945, 0.955, 0.958]
    hr = [0.128, 0.128, 0.128, 0.130, 0.124, 0.124, 0.100]
    c.tubo("cabeca", "copa", [(0, y, 0.002) for y in hy], hr, [r * 0.97 for r in hr],
           ["cartola", "gravata", "cartola", "cartola", "cartola", "cartola"], 0.009, segs=20, ratio=0.3)

    def aba(s, t):
        a = 2 * math.pi * s
        r = lerp(0.12, 1.0, t)
        return (0.215 * r * math.sin(a), 0.795 + 0.012 * r * r, 0.002 + 0.208 * r * math.cos(a))
    ab = folha("aba", aba, 32, 3, ROW["cartola"])
    bm = bmesh.new(); bm.from_mesh(ab.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(ab.data); bm.free()
    solidify(ab, 0.012); bevel(ab, 0.003); aplicar(ab)
    c.add("cabeca", ab, 0.008)
    # maleta na mão direita (-X)
    px, py, pz = -0.270, 0.256, 0.042
    alca = tubo("alca", [(px, py - 0.004, pz - 0.050), (px, py + 0.002, pz - 0.032), (px, py + 0.004, pz), (px, py + 0.002, pz + 0.032),
                         (px, py - 0.004, pz + 0.050)],
                [0.009] * 5, [0.009] * 5, segs=8, linhas=[ROW["ouro"]] * 4, ref=(1, 0, 0))
    c.add("mao", alca, 0.004, ratio=0.6)
    cy = py - 0.012 - 0.065
    mal = caixa("maleta", (px, cy, pz + 0.01), 0.055, 0.130, 0.190, ROW["couro"])
    bevel(mal, 0.011, seg=2); aplicar(mal)
    xform(mal, rot(0, -18, 0), (0, 0, 0) if False else (0, 0, 0))
    c.add("mao", mal, 0.007, ratio=0.5)
    return cfg


SKINS = {
    "caramelo": skin_caramelo, "policial": skin_policial, "chef": skin_chef,
    "astronauta": skin_astronauta, "dalmata": skin_dalmata,
}


# ---------------------------------------------------------------- montagem / exportação
def normalizar_e_montar(c, skin, pal, saida_glb, verbose=False):
    contornos = {}
    for g, lista in c.partes.items():
        contornos[g] = [casco(ob, t, f"h{g}{i}", ratio=r) for i, (ob, t, r) in enumerate(lista) if t > 0]
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    todos = [ob for l in c.partes.values() for ob, _, _ in l] + [h for hs in contornos.values() for h in hs]
    for ob in todos:
        for v in ob.data.vertices:
            p = G(v.co)
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    esc = 1.0 / (mx.y - mn.y)
    off = Vector((0.0, -mn.y, 0.0))
    if verbose:
        print("bbox", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx), "escala", round(esc, 3))

    def xf(ob):
        for v in ob.data.vertices:
            v.co = V((G(v.co) + off) * esc)

    for ob in todos + c.olhos:
        xf(ob)
    if verbose:
        for g, lista in c.partes.items():
            print("  grupo", g, sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob, _, _ in lista), "tris,",
                  "contorno", sum(sum(len(p.vertices) - 2 for p in h.data.polygons) for h in contornos[g]))
    nos = {}
    nos["cachorro_corpo"] = juntar("cachorro_corpo", [o for o, _, _ in c.partes["corpo"]])
    nos["contorno_corpo"] = juntar("contorno_corpo", contornos["corpo"])
    for g, nome in (("cabeca", "acessorio_cabeca"), ("mao", "acessorio_mao"), ("ac_corpo", "acessorio_corpo")):
        if g in c.partes:
            nos[nome] = juntar(nome, [o for o, _, _ in c.partes[g]])
            if contornos[g]:
                nos["contorno_" + nome] = juntar("contorno_" + nome, contornos[g])
    if "mandibula" in c.partes:
        piv = V((Vector((0.0, FOC_YL[0], HINGE_Z)) + off) * esc)
        mand = juntar("mandibula", [o for o, _, _ in c.partes["mandibula"]])
        cont = juntar("contorno_mandibula", contornos["mandibula"])
        for o in (mand, cont):
            for v in o.data.vertices:
                v.co -= piv
            o.location = piv if o is mand else Vector((0, 0, 0))
        cont.parent = mand
        nos["mandibula"] = mand
        nos["contorno_mandibula"] = cont
    for ob in c.olhos:
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[ob.name] = ob

    tex = AQUI / f"cachorro_rampa_{skin}.png"
    gerar_textura(tex, pal)
    img = bpy.data.images.load(str(tex)); img.colorspace_settings.name = "sRGB"; img.pack()

    def mat_unlit(nome, textura=None, cor=(0, 0, 0, 1)):
        m = bpy.data.materials.new(nome); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        bg = nt.nodes.new("ShaderNodeBackground")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        if textura:
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = textura; t.interpolation = "Closest"
            t.extension = "EXTEND"
            nt.links.new(t.outputs["Color"], bg.inputs["Color"])
        else:
            bg.inputs["Color"].default_value = cor
        nt.links.new(bg.outputs[0], out.inputs["Surface"])
        m.use_backface_culling = True
        return m

    m_toon = mat_unlit("toon_cel", img)
    m_preto = mat_unlit("contorno_preto", None, (0.0, 0.0, 0.0, 1.0))
    for nome, ob in nos.items():
        ob.data.materials.clear()
        ob.data.materials.append(m_preto if nome.startswith("contorno") else m_toon)
        for f in ob.data.polygons:
            f.material_index = 0
            f.use_smooth = True
        if nome.startswith("contorno"):
            while ob.data.uv_layers:
                ob.data.uv_layers.remove(ob.data.uv_layers[0])
    bpy.context.view_layer.update()
    for ob in bpy.context.scene.objects:
        ob.select_set(ob in nos.values())
    bpy.ops.export_scene.gltf(
        filepath=str(saida_glb), export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_materials="EXPORT", export_normals=False, export_texcoords=True, export_vertex_color="NONE",
        export_cameras=False, export_lights=False, export_skins=False, export_animations=False,
        export_image_format="AUTO", export_extras=False)
    return nos


def verificar(glb):
    d = pathlib.Path(glb).read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + n])
    tris = 0
    for m in j["meshes"]:
        for p in m["primitives"]:
            tris += j["accessors"][p["indices"]]["count"] // 3
    mn = [1e9] * 3; mx = [-1e9] * 3
    pai = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}
    for k, nd in enumerate(j["nodes"]):
        a = j["accessors"][j["meshes"][nd["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
        t = list(nd.get("translation", [0, 0, 0]))
        if k in pai:
            t = [x + y for x, y in zip(t, j["nodes"][pai[k]].get("translation", [0, 0, 0]))]
        for i in range(3):
            mn[i] = min(mn[i], a["min"][i] + t[i]); mx[i] = max(mx[i], a["max"][i] + t[i])
    return {
        "kb": round(len(d) / 1024, 1), "tris": tris,
        "unlit": all("KHR_materials_unlit" in m.get("extensions", {}) for m in j["materials"]),
        "doubleSided": any(m.get("doubleSided", False) for m in j["materials"]),
        "nos": [n["name"] for n in j["nodes"]],
        "bbox_min": [round(v, 3) for v in mn], "bbox_max": [round(v, 3) for v in mx],
    }


def gerar(skin, saida_dir, verbose=False):
    if skin in ("caramelo", "policial", "chef", "astronauta", "dalmata"):
        import cachorro_epico   # v2 (RPG de ação): modelo novo, reaproveita os utilitários deste arquivo
        return cachorro_epico.gerar(skin, saida_dir, verbose)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pal = usar_paleta(skin)
    c = Ctx()
    SKINS[skin](c)
    arq = pathlib.Path(saida_dir) / f"cachorro_{skin}.glb"
    normalizar_e_montar(c, skin, pal, arq, verbose)
    return arq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", required=True, help="diretório de saída (gera cachorro_<skin>.glb)")
    ap.add_argument("--skin", choices=list(SKINS), help="só uma skin (padrão: todas)")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    pathlib.Path(a.saida).mkdir(parents=True, exist_ok=True)
    for skin in ([a.skin] if a.skin else list(SKINS)):
        arq = gerar(skin, a.saida, a.verbose)
        r = verificar(arq)
        print(skin, json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
