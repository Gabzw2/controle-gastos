#!/usr/bin/env python3
"""Pinguins (5 skins) em 3D toon (cartoon com contorno), por script (Blender como módulo `bpy`).

Uso:  /tmp/bvenv/bin/python pinguim.py -o DIR [--skin ID] [-v]     -> DIR/pinguim_<skin>.glb

Mesma técnica do construir_psicopato.py (veja LEIAME.md): tubos/folhas + modificadores, cel shading baked em UV
(textura pinguim_rampa.png), contorno por casco invertido, materiais unlit. Nós:
  pinguim_corpo (tronco+cabeça, asas, pés, cauda, bico e decalques: partes separadas na mesma malha),
  cabeca / tronco / mao (acessórios por parte do corpo), olho_e / olho_d (origem no centro), contorno_<grupo>.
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

# ---------------------------------------------------------------- paleta (linha = material)
# (base, sombra, sombra_funda, brilho)
PALETA = {
    "corpo":    ("3A4A75", "27345A", "19213F", "6879AA"),
    "branco":   ("FBFAF4", "D3DBEB", "A9B6D3", None),
    "laranja":  ("FFA52B", "E87B1C", "B9561A", "FFCB6B"),
    "rosa":     ("FF8FA3", "EA6A84", "BD4764", None),
    "ouro":     ("FFD23F", "E3A31C", "A8701A", "FFF0A0"),
    "ouro2":    ("FFC24A", "E79A24", "B8691A", None),
    "vermelho": ("E4392F", "A82426", "701819", "FF7B6C"),
    "turquesa": ("2EC4D6", "1A92B5", "146A8C", "8EEAF2"),
    "chiclete": ("FF4F9A", "D02C78", "8E1D55", "FF9CC9"),
    "amarelo":  ("FFE14D", "E8B820", "B08418", None),
    "preto":    ("15131A", "15131A", "15131A", None),
    "lente":    ("2A3042", "1B2030", "11141D", "9FB2DA"),
    "verde":    ("34A862", "22814A", "165A34", "7FD9A0"),
    "prancha":  ("FF6B3D", "D8472A", "A02F1F", "FF9E78"),
    "creme":    ("FFF3D6", "E5D5AA", "BFAE80", None),
    "cinza":    ("9AA6BC", "6E7B96", "4A5470", "CBD5E6"),
    "tela":     ("C2F5CF", "94D7A8", "6CB083", None),
    "azul":     ("4B86E6", "3160B8", "223F86", "8DB4F7"),
    "bolso":    ("D3E6F8", "ABC4E0", "8199BD", None),
    "armacao":  ("B8692B", "8A4A1E", "5E3113", "E29A55"),
    "pelo":     ("FFFFFF", "DDE4F2", "B6C2DE", None),
    "boca":     ("6A1F2E", "4A1421", "300C16", None),
}
LINHAS = list(PALETA)
ROW = {n: i for i, n in enumerate(LINHAS)}
NLIN = 32
TEX_W, TEX_H = 256, 256
LINHA_PX = TEX_H // NLIN
CORTES = (112, 160, 240)
LUZ = Vector((-0.30, 0.80, 0.50)).normalized()
U_PLANO = 0.78  # coluna "base" (sem sombra) para olhos


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def gerar_textura(caminho):
    img = Image.new("RGB", (TEX_W, TEX_H), (255, 0, 255))
    px = img.load()
    for nome, (base, sombra, funda, brilho) in PALETA.items():
        r = ROW[nome]
        cores = (hexrgb(funda), hexrgb(sombra), hexrgb(base), hexrgb(brilho or base))
        for x in range(TEX_W):
            faixa = sum(x >= c for c in CORTES)
            for y in range(LINHA_PX):
                px[x, TEX_H - 1 - (r * LINHA_PX + y)] = cores[faixa]
    img.save(caminho)


# ---------------------------------------------------------------- utilidades de geometria (copiadas do psicopato)
def V(p):
    return Vector((p[0], -p[2], p[1]))


def G(v):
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


def tubo(nome, caminho, rx, rz, segs=20, linhas=None, tampa0=True, tampa1=True, ref=(0, 0, 1)):
    bm = bmesh.new()
    n = len(caminho)
    P = [Vector(p) for p in caminho]
    aneis = []
    for i in range(n):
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
    linhas = linhas or [0] * (n - 1)
    for i in range(n - 1):
        for k in range(segs):
            f = bm.faces.new((aneis[i][k], aneis[i][(k + 1) % segs], aneis[i + 1][(k + 1) % segs], aneis[i + 1][k]))
            f.material_index = linhas[i]
    if tampa0:
        f = bm.faces.new(aneis[0][::-1]); f.material_index = linhas[0]
    if tampa1:
        f = bm.faces.new(aneis[-1]); f.material_index = linhas[-1]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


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


def bvh_de(*obs):
    bm = bmesh.new()
    for ob in obs:
        bm.from_mesh(ob.data)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


def projetar(bvh, x, y, folga=0.0):
    hit = bvh.ray_cast(V((x, y, 2.0)), V((0, 0, 0)) + Vector((0, 1, 0)))
    if hit[0] is None:
        return Vector((x, y, 0.0)), Vector((0, 0, 1))
    n = G(hit[1])
    return G(hit[0]) + n * folga, n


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


def uv_chapado(ob, u=U_PLANO):
    """Cor chapada (sem faixas de sombra): usada nos olhos."""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (u, (f.material_index + 0.5) / NLIN)
    bm.to_mesh(me); bm.free()


def casco(ob, esp, nome, ratio=0.22):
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


# ---------------------------------------------------------------- primitivas novas (coordenadas glTF)
def base_de(z, cima=(0, 1, 0)):
    """Matriz 3x3 (colunas x,y,z) com eixo z = `z`."""
    z = Vector(z).normalized()
    x = Vector(cima).cross(z)
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x).normalized()
    return Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))


def colocar(ob, c, M=None):
    """Move os vértices (já em glTF local) para c + M @ p."""
    M = M or Matrix.Identity(3)
    c = Vector(c)
    for v in ob.data.vertices:
        v.co = V(c + M @ G(v.co))
    return ob


def elips(nome, c, r, linha, M=None, seg=14, an=10):
    """Elipsoide de semieixos r=(a,b,c) (x,y,z locais), centro c."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=an, radius=1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = linha
    for v in bm.verts:
        p = G(v.co)
        v.co = V(Vector((p.x * r[0], p.y * r[1], p.z * r[2])))
    ob = objeto(nome, bm)
    return colocar(ob, c, M)


def caixa(nome, c, dim, linha, M=None, bev=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = linha
    for v in bm.verts:
        p = G(v.co)
        v.co = V(Vector((p.x * dim[0], p.y * dim[1], p.z * dim[2])))
    ob = objeto(nome, bm)
    colocar(ob, c, M)
    if bev > 0:
        bevel(ob, bev, seg=1); aplicar(ob)
    return ob


def toro(nome, c, Rx, Ry, r, linha=0, M=None, segs=36, segm=8, linha_fn=None, rz=None):
    """Toro com eixo maior elíptico no plano local XY (Rx,Ry), tubo de raio r (achatado em z por rz)."""
    bm = bmesh.new()
    rz = rz or r
    A = [[None] * segm for _ in range(segs)]
    for i in range(segs):
        a = 2 * math.pi * i / segs
        for j in range(segm):
            b = 2 * math.pi * j / segm
            x = (Rx + r * math.cos(b)) * math.cos(a)
            y = (Ry + r * math.cos(b)) * math.sin(a)
            z = rz * math.sin(b)
            A[i][j] = bm.verts.new(V((x, y, z)))
    for i in range(segs):
        for j in range(segm):
            f = bm.faces.new((A[i][j], A[(i + 1) % segs][j], A[(i + 1) % segs][(j + 1) % segm], A[i][(j + 1) % segm]))
            f.material_index = linha_fn(i) if linha_fn else linha
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = objeto(nome, bm)
    return colocar(ob, c, M)


def disco(nome, bvh, cx, cy, rx, ry, linha, folga=0.004, nu=12, nv=3, espes=0.004, giro=0.0):
    """Decalque oval projetado sobre a superfície (de frente)."""
    cg, sg = math.cos(giro), math.sin(giro)

    def fn(s, t):
        a = 2 * math.pi * s
        lx, ly = rx * t * math.cos(a), ry * t * math.sin(a)
        x, y = cx + lx * cg - ly * sg, cy + lx * sg + ly * cg
        p, n = projetar(bvh, x, y, folga)
        return (p.x, p.y, p.z)
    d = folha(nome, fn, nu, nv, linha)
    solidify(d, espes); aplicar(d)
    return d


def interp(tab, x):
    """Interpolação linear em lista [(x, y)] crescente em x."""
    if x <= tab[0][0]:
        return tab[0][1]
    for (x0, y0), (x1, y1) in zip(tab, tab[1:]):
        if x <= x1:
            return lerp(y0, y1, (x - x0) / (x1 - x0))
    return tab[-1][1]


# ---------------------------------------------------------------- o corpo do pinguim (compartilhado)
PERFIL = [  # y, rx, rz  (pera: barriga larga, cabeça arredondada)
    (0.060, 0.100, 0.090), (0.095, 0.200, 0.165), (0.170, 0.268, 0.222), (0.280, 0.305, 0.248),
    (0.400, 0.300, 0.245), (0.500, 0.272, 0.232), (0.580, 0.256, 0.225), (0.640, 0.272, 0.245),
    (0.710, 0.292, 0.272), (0.780, 0.292, 0.272), (0.840, 0.250, 0.240), (0.885, 0.178, 0.172),
    (0.915, 0.090, 0.090), (0.932, 0.030, 0.030),
]
HORIZ = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))  # plano local XY -> plano horizontal XZ
OLHO_X, OLHO_Y = 0.112, 0.765


def rx_em(y):
    return interp([(p[0], p[1]) for p in PERFIL], y)


def rz_em(y):
    return interp([(p[0], p[2]) for p in PERFIL], y)


class Ctx:
    pass


def corpo_base(partes, add):
    """Tronco+cabeça, barriga, asas, pés, cauda, bico, bochechas e brancos dos olhos. Devolve contexto."""
    c = Ctx()
    ys = [p[0] for p in PERFIL]
    zo = [0.0] * 8 + [0.004, 0.008, 0.008, 0.004, 0.0, 0.0]
    tr = tubo("tronco", [(0, y, z) for y, z in zip(ys, zo)], [p[1] for p in PERFIL], [p[2] for p in PERFIL],
              segs=28, linhas=[ROW["corpo"]] * (len(ys) - 1))
    subdiv(tr, 1); aplicar(tr)
    add("corpo", tr, 0.014)
    c.tronco = tr
    bv0 = bvh_de(tr)

    # barriga branca (decalque em forma de ovo)
    larg = [(0.10, 0.0), (0.115, 0.075), (0.15, 0.16), (0.22, 0.215), (0.34, 0.240), (0.46, 0.225), (0.55, 0.185),
            (0.61, 0.130), (0.655, 0.065), (0.672, 0.0)]

    def bar(s, t):
        y = lerp(0.672, 0.10, t)
        w = interp(larg, y)
        p, n = projetar(bv0, lerp(-1, 1, s) * w, y, 0.005)
        return (p.x, p.y, p.z)
    bg = folha("barriga", bar, 16, 28, ROW["branco"])
    solidify(bg, 0.005); aplicar(bg)
    add("corpo", bg, 0.0)
    c.bvh = bvh_de(tr, bg)

    # asas (nadadeiras) um pouco abertas (T-pose leve), separadas do tronco
    for lado in (1, -1):
        cam = [(0.262 * lado, 0.545, 0.0), (0.318 * lado, 0.505, 0.0), (0.380 * lado, 0.435, 0.006),
               (0.428 * lado, 0.355, 0.012), (0.458 * lado, 0.280, 0.016), (0.468 * lado, 0.240, 0.016)]
        a = tubo("asa", cam, [0.052, 0.060, 0.060, 0.052, 0.038, 0.016], [0.030, 0.032, 0.030, 0.026, 0.020, 0.010],
                 segs=14, ref=(0, 0, 1), linhas=[ROW["corpo"]] * 5)
        subdiv(a, 1); aplicar(a)
        add("corpo", a, 0.011)

    # pés palmados e tornozelos
    for lado in (1, -1):
        x = 0.115 * lado
        pe = tubo("pe", [(x, 0.024, z) for z in (-0.012, 0.040, 0.100, 0.160, 0.215, 0.250)],
                  [0.042, 0.064, 0.076, 0.076, 0.058, 0.026], [0.022, 0.025, 0.025, 0.021, 0.015, 0.009],
                  segs=12, linhas=[ROW["laranja"]] * 5)
        subdiv(pe, 1); aplicar(pe)
        add("corpo", pe, 0.009)
        tz = tubo("tornozelo", [(x, 0.030, 0.045), (x, 0.080, 0.045), (x, 0.115, 0.045)],
                  [0.034, 0.034, 0.034], [0.034, 0.034, 0.034], segs=10, linhas=[ROW["laranja"]] * 2, ref=(1, 0, 0))
        subdiv(tz, 1); aplicar(tz)
        add("corpo", tz, 0.007)

    # cauda
    cd = tubo("cauda", [(0, 0.150, -0.165), (0, 0.120, -0.225), (0, 0.085, -0.285), (0, 0.062, -0.330)],
              [0.026, 0.024, 0.018, 0.010], [0.070, 0.078, 0.060, 0.022], segs=12, ref=(1, 0, 0),
              linhas=[ROW["corpo"]] * 3)
    subdiv(cd, 1); aplicar(cd)
    add("corpo", cd, 0.010)

    # bico de cima (maior e mais legível) + cavidade escura da boca; a mandíbula é objeto separado
    bs = tubo("bico_cima", [(0, y, z) for y, z in zip((0.716, 0.715, 0.710, 0.701, 0.690), (0.185, 0.240, 0.298, 0.352, 0.395))],
              [0.040, 0.050, 0.047, 0.032, 0.013], [0.064, 0.090, 0.083, 0.048, 0.016], segs=14,
              linhas=[ROW["laranja"]] * 4, ref=(1, 0, 0))
    subdiv(bs, 1); aplicar(bs)
    add("corpo", bs, 0.010)
    # teto da boca (disco escuro sob o bico de cima) e fundo da garganta: ficam dentro do volume da mandíbula fechada
    cav = elips("boca_teto", (0, 0.664, 0.272), (0.058, 0.011, 0.098), ROW["boca"], seg=14, an=6)
    add("corpo", cav, 0.0, plano=True)
    gar = elips("boca_garganta", (0, 0.668, 0.282), (0.046, 0.020, 0.052), ROW["boca"], seg=12, an=8)
    add("corpo", gar, 0.0, plano=True)
    # mandíbula (pivô na dobradiça: canto de trás da boca)
    bi = tubo("bico_baixo", [(0, y, z) for y, z in zip((0.672, 0.667, 0.660, 0.652, 0.645), (0.175, 0.230, 0.290, 0.345, 0.378))],
              [0.024, 0.031, 0.028, 0.019, 0.008], [0.054, 0.074, 0.062, 0.036, 0.013], segs=12,
              linhas=[ROW["laranja"]] * 4, ref=(1, 0, 0))
    subdiv(bi, 1); aplicar(bi)
    add("mandibula", bi, 0.009)
    lg = elips("lingua", (0, 0.683, 0.275), (0.036, 0.011, 0.066), ROW["rosa"], seg=12, an=6)
    add("mandibula", lg, 0.0)
    c.dobradica = (0.0, 0.676, 0.185)
    return c


def decalques_cara(add, c, cor_bochecha="rosa", amarelo=False):
    for lado in (1, -1):
        w = disco("olho_branco", c.bvh, OLHO_X * lado, OLHO_Y, 0.066, 0.078, ROW["branco"], folga=0.004, espes=0.004)
        add("corpo", w, 0.0)
        if amarelo:  # manchas douradas de pinguim-imperador
            b = disco("mancha", c.bvh, 0.215 * lado, 0.705, 0.040, 0.078, ROW["ouro2"], folga=0.004, espes=0.004,
                      giro=0.25 * lado)
        else:
            b = disco("bochecha", c.bvh, 0.185 * lado, 0.690, 0.048, 0.034, ROW[cor_bochecha], folga=0.004, espes=0.004)
        add("corpo", b, 0.0)


# ---------------------------------------------------------------- skins
def skin_classico(add, c):
    decalques_cara(add, c)
    # moedinha dourada na asa direita (do personagem: -x)
    x, y, z = -0.488, 0.300, 0.060
    moeda = tubo("moeda", [(x, y, z - 0.014), (x, y, z - 0.006), (x, y, z + 0.006), (x, y, z + 0.014)],
                 [0.058, 0.074, 0.074, 0.058], [0.058, 0.074, 0.074, 0.058], segs=22,
                 linhas=[ROW["ouro"], ROW["ouro"], ROW["ouro"]], ref=(1, 0, 0))
    subdiv(moeda, 1); aplicar(moeda)
    add("mao", moeda, 0.009)
    miolo = tubo("moeda_miolo", [(x, y, z + 0.0135), (x, y, z + 0.019)], [0.046, 0.046], [0.046, 0.046], segs=18,
                 linhas=[ROW["ouro2"]], ref=(1, 0, 0))
    solidify_ok = miolo
    add("mao", solidify_ok, 0.0)
    cifra = caixa("moeda_barra", (x, y, z + 0.0195), (0.016, 0.060, 0.006), ROW["ouro"])
    add("mao", cifra, 0.0)
    # mechinha de penas na cabeça
    for i, (dx, dz) in enumerate(((0.0, 0.0), (0.035, -0.012), (-0.035, -0.012))):
        pn = tubo("pena", [(dx, 0.90 + 0.0, 0.0 + dz), (dx * 1.2, 0.95, 0.012 + dz), (dx * 1.6 + 0.01, 0.995 - 0.01 * i, 0.03 + dz),
                           (dx * 2 + 0.02, 1.02 - 0.012 * i, 0.05 + dz)],
                  [0.026, 0.024, 0.017, 0.004], [0.026, 0.024, 0.017, 0.004], segs=8, ref=(1, 0, 0),
                  linhas=[ROW["corpo"]] * 3)
        subdiv(pn, 1); aplicar(pn)
        add("cabeca", pn, 0.008)


def skin_imperador(add, c):
    decalques_cara(add, c, amarelo=True)
    # coroa: aro + pontas + joias + almofada
    aro = tubo("coroa_aro", [(0, 0.885, 0.0), (0, 0.925, 0.0), (0, 0.962, 0.0)], [0.188, 0.194, 0.204], [0.176, 0.182, 0.192],
               segs=28, tampa0=False, tampa1=False, linhas=[ROW["ouro"]] * 2, ref=(1, 0, 0))
    solidify(aro, 0.020); bevel(aro, 0.004); aplicar(aro)
    add("cabeca", aro, 0.009)
    alm = elips("coroa_almofada", (0, 0.935, 0), (0.168, 0.062, 0.158), ROW["vermelho"], seg=18, an=8)
    add("cabeca", alm, 0.0)
    n = 7
    for k in range(n):
        a = 2 * math.pi * k / n
        px, pz = 0.196 * math.sin(a), 0.186 * math.cos(a)
        alt = 1.046 if k % 2 == 0 else 1.034
        sp = tubo("ponta", [(px, 0.950, pz), (px * 1.01, 0.990, pz * 1.01), (px * 1.02, alt, pz * 1.02)],
                  [0.050, 0.032, 0.004], [0.050, 0.032, 0.004], segs=10, linhas=[ROW["ouro"]] * 2, ref=(1, 0, 0))
        subdiv(sp, 1); aplicar(sp)
        add("cabeca", sp, 0.008)
        bol = elips("coroa_bola", (px * 1.02, alt + 0.004, pz * 1.02), (0.022, 0.022, 0.022), ROW["vermelho"], seg=10, an=8)
        add("cabeca", bol, 0.005)
    jo = elips("coroa_joia", (0, 0.925, 0.200), (0.030, 0.030, 0.014), ROW["vermelho"], seg=12, an=8)
    add("cabeca", jo, 0.005)
    # colar de ouro com pingente
    col = toro("colar", (0, 0.572, 0.0), 0.268, 0.244, 0.026, ROW["ouro"], segs=36, segm=8, M=HORIZ)
    add("tronco", col, 0.008)
    pg = elips("pingente", (0, 0.545, 0.268), (0.042, 0.050, 0.020), ROW["azul"], seg=12, an=8)
    add("tronco", pg, 0.007)
    # capa vermelha (costas) com barra de pelo branco
    def capa_fn(t0, t1):
        def f(s, t):
            tt = lerp(t0, t1, t)
            y = lerp(0.625, 0.105, tt)
            th = math.radians(lerp(-84, 84, s))
            off = 0.045 + 0.20 * tt * tt
            return ((rx_em(y) + off) * math.sin(th), y, -(rz_em(y) + off) * math.cos(th) + 0.01)
        return f
    cp = folha("capa", capa_fn(0.0, 0.88), 16, 10, ROW["vermelho"])
    solidify(cp, 0.014); bevel(cp, 0.003); aplicar(cp)
    add("tronco", cp, 0.009)
    pl = folha("capa_pelo", capa_fn(0.88, 1.0), 16, 2, ROW["pelo"])
    solidify(pl, 0.026); bevel(pl, 0.006); aplicar(pl)
    add("tronco", pl, 0.009)
    # cetro na asa direita (-x)
    x = -0.486
    ce = tubo("cetro", [(x, 0.080, 0.050), (x, 0.500, 0.050), (x, 0.800, 0.050)], [0.0145] * 3, [0.0145] * 3, segs=10,
              linhas=[ROW["ouro"]] * 2, ref=(1, 0, 0))
    subdiv(ce, 1); aplicar(ce)
    add("mao", ce, 0.008)
    orb = elips("cetro_orbe", (x, 0.855, 0.050), (0.052, 0.052, 0.052), ROW["ouro"], seg=16, an=12)
    add("mao", orb, 0.008)
    gem = elips("cetro_gema", (x, 0.855, 0.098), (0.026, 0.026, 0.014), ROW["vermelho"], seg=10, an=8)
    add("mao", gem, 0.004)
    anel = toro("cetro_anel", (x, 0.790, 0.050), 0.030, 0.030, 0.012, ROW["ouro"], segs=14, segm=6,
                M=HORIZ)
    add("mao", anel, 0.005)


def skin_surfista(add, c):
    decalques_cara(add, c)
    # óculos escuros
    for lado in (1, -1):
        p, n = projetar(c.bvh, OLHO_X * lado, OLHO_Y, 0.0)
        M = base_de(n)
        lente = elips("lente", p + n * 0.028, (0.082, 0.068, 0.026), ROW["lente"], M=M, seg=16, an=10)
        add("cabeca", lente, 0.009)
        br = elips("lente_brilho", p + n * 0.028 + M @ Vector((-0.030, 0.024, 0.021)), (0.020, 0.008, 0.006), ROW["branco"],
                   M=M @ Matrix.Rotation(-0.6, 3, "Z"), seg=8, an=6)
        add("cabeca", br, 0.0)
    ponte = caixa("ponte", (0, OLHO_Y + 0.012, 0.268), (0.050, 0.018, 0.016), ROW["preto"], bev=0.004)
    add("cabeca", ponte, 0.004)
    for lado in (1, -1):
        tm = tubo("haste", [(0.168 * lado, OLHO_Y + 0.004, 0.208), (0.250 * lado, OLHO_Y + 0.004, 0.130),
                            (0.272 * lado, OLHO_Y + 0.004, 0.040)], [0.008] * 3, [0.008] * 3, segs=6,
                  linhas=[ROW["preto"]] * 2, ref=(0, 1, 0))
        add("cabeca", tm, 0.004)
    # boia turquesa com bolinhas
    boia = toro("boia", (0, 0.205, 0.0), 0.300, 0.255, 0.052, ROW["turquesa"], segs=40, segm=10, rz=0.052,
                M=HORIZ)
    # M manda o plano local XY para o plano XZ; rz vira altura
    add("tronco", boia, 0.011)
    cores = ["chiclete", "amarelo", "chiclete", "amarelo", "chiclete", "amarelo", "chiclete"]
    for k, cor in enumerate(cores):
        a = math.radians(-66 + 22 * k)
        bx, bz = 0.300 * math.sin(a), 0.255 * math.cos(a)
        bb = elips("bolinha", (bx * 1.19, 0.215, bz * 1.19), (0.026, 0.026, 0.026), ROW[cor], seg=10, an=8)
        add("tronco", bb, 0.0)
    # prancha de surfe na asa esquerda (+x)
    ys = [0.040, 0.100, 0.190, 0.330, 0.500, 0.670, 0.800, 0.900, 0.965, 1.000]
    wd = [0.040, 0.086, 0.104, 0.108, 0.108, 0.102, 0.088, 0.064, 0.032, 0.004]
    lin = [ROW["prancha"], ROW["prancha"], ROW["creme"], ROW["creme"], ROW["prancha"], ROW["prancha"],
           ROW["turquesa"], ROW["turquesa"], ROW["prancha"]]
    ang = math.radians(7)
    cx = 0.508
    pts = [(cx + (y - 0.5) * math.sin(-ang) * -1.0 * 0 + (y - 0.5) * math.tan(ang) * 0.0, y, 0.040) for y in ys]
    pts = [(cx + (y - 0.5) * math.sin(ang), 0.5 + (y - 0.5) * math.cos(ang), 0.040) for y in ys]
    pr = tubo("prancha", pts, wd, [0.026] * len(ys), segs=16, linhas=lin, ref=(0, 0, 1))
    subdiv(pr, 1); aplicar(pr)
    add("mao", pr, 0.010)
    nad = caixa("quilha", (cx - 0.012, 0.075, -0.012), (0.012, 0.075, 0.075), ROW["preto"], bev=0.004,
                M=Matrix.Rotation(-ang, 3, "Z"))
    add("mao", nad, 0.005)


def skin_nerd(add, c):
    decalques_cara(add, c)
    # óculos de aro grosso
    for lado in (1, -1):
        p, n = projetar(c.bvh, OLHO_X * lado, OLHO_Y, 0.0)
        M = base_de(n)
        ar = toro("aro", p + n * 0.012, 0.074, 0.088, 0.014, ROW["armacao"], M=M, segs=28, segm=8)
        add("cabeca", ar, 0.005)
    ponte = tubo("ponte", [(-0.050, OLHO_Y + 0.020, 0.246), (0.0, OLHO_Y + 0.032, 0.256), (0.050, OLHO_Y + 0.020, 0.246)],
                 [0.011] * 3, [0.011] * 3, segs=8, linhas=[ROW["armacao"]] * 2, ref=(0, 1, 0))
    add("cabeca", ponte, 0.004)
    # topete de penas
    for i, (dx, rot) in enumerate(((0.0, 0.0), (0.030, 0.35))):
        pn = tubo("topete", [(dx * 0.4, 0.905, 0.0), (dx * 0.5 - 0.004, 0.965, 0.006),
                             (dx + 0.015, 1.008, 0.014), (dx + 0.060 + 0.03 * rot, 1.025, 0.020)],
                  [0.028, 0.024, 0.017, 0.004], [0.028, 0.024, 0.017, 0.004], segs=8, ref=(0, 0, 1),
                  linhas=[ROW["corpo"]] * 3)
        subdiv(pn, 1); aplicar(pn)
        add("cabeca", pn, 0.008)
    # gravata vermelha sobre a barriga
    def grav(s, t):
        y = lerp(0.640, 0.355, t)
        if t < 0.14:
            w = lerp(0.020, 0.016, t / 0.14)
        elif t < 0.93:
            w = lerp(0.016, 0.044, (t - 0.14) / 0.79)
        else:
            w = lerp(0.044, 0.0, (t - 0.93) / 0.07)
        p, n = projetar(c.bvh, lerp(-1, 1, s) * w, y, 0.014)
        return (p.x, p.y, p.z + (0.008 if t < 0.14 else 0.0))
    gr = folha("gravata", grav, 4, 20, ROW["vermelho"])
    solidify(gr, 0.012); bevel(gr, 0.003); aplicar(gr)
    add("tronco", gr, 0.007)
    # bolso com canetas (lado -x do personagem = direita)
    def bolso(s, t):
        p, n = projetar(c.bvh, lerp(-0.205, -0.115, s), lerp(0.40, 0.31, t), 0.012)
        return (p.x, p.y, p.z)
    bo = folha("bolso", bolso, 3, 4, ROW["bolso"])
    solidify(bo, 0.012); bevel(bo, 0.003); aplicar(bo)
    add("tronco", bo, 0.006)
    for xx, cor in ((-0.178, "vermelho"), (-0.148, "azul")):
        p, n = projetar(c.bvh, xx, 0.395, 0.012)
        ca = tubo("caneta", [(p.x, p.y - 0.045, p.z + 0.006), (p.x + 0.002, p.y + 0.010, p.z + 0.010),
                             (p.x + 0.003, p.y + 0.052, p.z + 0.010)], [0.011] * 3, [0.011] * 3, segs=6,
                  linhas=[ROW[cor]] * 2, ref=(0, 0, 1))
        add("tronco", ca, 0.004)
    # calculadora na asa esquerda (+x)
    M = Matrix.Rotation(-0.14, 3, "Z")
    cc = Vector((0.520, 0.335, 0.070))

    def lc(dx, dy, dz):
        return cc + M @ Vector((dx, dy, dz))
    cb = caixa("calc", cc, (0.150, 0.200, 0.040), ROW["cinza"], M=M, bev=0.010)
    add("mao", cb, 0.008)
    te = caixa("calc_tela", lc(0, 0.062, 0.021), (0.114, 0.050, 0.006), ROW["tela"], M=M)
    add("mao", te, 0.0)
    for i in range(3):
        for j in range(3):
            cor = "laranja" if i == 2 and j == 2 else ("branco" if (i + j) % 2 else "creme")
            bt = caixa("calc_botao", lc(-0.040 + 0.040 * j, 0.012 - 0.040 * i, 0.021), (0.030, 0.027, 0.010), ROW[cor], M=M,
                       bev=0.003)
            add("mao", bt, 0.0)


def skin_natal(add, c):
    decalques_cara(add, c)
    # gorro vermelho caído para trás, faixa e pompom de pelo
    cam = [(0, 0.885, -0.010), (0, 0.955, -0.030), (0.005, 1.020, -0.065), (0.035, 1.052, -0.120), (0.085, 1.040, -0.170),
           (0.130, 0.995, -0.205)]
    gor = tubo("gorro", cam, [0.212, 0.190, 0.150, 0.108, 0.070, 0.036], [0.212, 0.190, 0.150, 0.108, 0.070, 0.036],
               segs=24, linhas=[ROW["vermelho"]] * 5, ref=(1, 0, 0))
    subdiv(gor, 1); aplicar(gor)
    add("cabeca", gor, 0.012)
    faixa = toro("gorro_faixa", (0, 0.862, -0.012), 0.236, 0.226, 0.040, ROW["pelo"], segs=32, segm=10,
                 M=HORIZ)
    add("cabeca", faixa, 0.011)
    pom = elips("pompom", (0.150, 0.965, -0.222), (0.058, 0.058, 0.058), ROW["pelo"], seg=14, an=10)
    add("cabeca", pom, 0.010)
    # cachecol verde listrado + ponta caída
    esc = toro("cachecol", (0, 0.602, 0.0), 0.262, 0.238, 0.046, ROW["verde"], segs=36, segm=10,
               linha_fn=lambda i: ROW["branco"] if (i // 3) % 3 == 2 else ROW["verde"], rz=0.040, M=HORIZ)
    add("tronco", esc, 0.011)
    pts = [(0.115, 0.585, 0.255), (0.150, 0.520, 0.262), (0.158, 0.430, 0.262), (0.150, 0.340, 0.258), (0.145, 0.285, 0.255)]
    ponta = tubo("cachecol_ponta", pts, [0.050, 0.056, 0.056, 0.056, 0.056], [0.016, 0.018, 0.018, 0.018, 0.018], segs=10,
                 linhas=[ROW["verde"], ROW["verde"], ROW["branco"], ROW["verde"]], ref=(0, 0, 1))
    subdiv(ponta, 1); aplicar(ponta)
    add("tronco", ponta, 0.009)
    # presente na asa esquerda (+x)
    cc = Vector((0.545, 0.345, 0.060))
    M = Matrix.Rotation(-0.10, 3, "Z")

    def lc(dx, dy, dz):
        return cc + M @ Vector((dx, dy, dz))
    cx = caixa("presente", cc, (0.170, 0.150, 0.150), ROW["azul"], M=M, bev=0.008)
    add("mao", cx, 0.009)
    f1 = caixa("fita_v", cc, (0.032, 0.158, 0.158), ROW["ouro"], M=M, bev=0.003)
    add("mao", f1, 0.0)
    f2 = caixa("fita_h", cc, (0.178, 0.032, 0.158), ROW["ouro"], M=M, bev=0.003)
    add("mao", f2, 0.0)
    for lado in (1, -1):
        la = elips("laco", lc(0.034 * lado, 0.092, 0.0), (0.042, 0.026, 0.020), ROW["ouro"],
                   M=M @ Matrix.Rotation(0.55 * lado, 3, "Z"), seg=10, an=8)
        add("mao", la, 0.006)


SKINS = {
    "classico": skin_classico,
    "imperador": skin_imperador,
    "surfista": skin_surfista,
    "nerd": skin_nerd,
    "natal": skin_natal,
}


# ---------------------------------------------------------------- montagem
def construir(skin):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    partes = {"corpo": [], "cabeca": [], "tronco": [], "mao": [], "mandibula": []}

    def add(grupo, ob, t, plano=False, vies=None):
        uv_toon(ob, plano, vies=vies)
        partes[grupo].append((ob, t))
        return ob

    c = corpo_base(partes, add)
    SKINS[skin](add, c)
    return partes, c


def montar(partes, c, skin, saida, verbose=False):
    contornos = {}
    for g, lista in partes.items():
        contornos[g] = [casco(ob, t, f"h{g}{i}") for i, (ob, t) in enumerate(lista) if t > 0]
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    todos = [ob for g in partes.values() for ob, _ in g] + [h for hs in contornos.values() for h in hs]
    for ob in todos:
        for v in ob.data.vertices:
            p = G(v.co)
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    esc = 1.0 / (mx.y - mn.y)
    off = Vector((0.0, -mn.y, 0.0))
    if verbose:
        print("bbox", tuple(mn), tuple(mx), "escala", esc)

    def xf(ob):
        for v in ob.data.vertices:
            v.co = V((G(v.co) + off) * esc)

    # olhos: pupila + brilhinho (cor chapada)
    olhos = []
    for nome, lado in (("olho_e", 1), ("olho_d", -1)):
        p, n = projetar(c.bvh, OLHO_X * lado, OLHO_Y, 0.0)
        M = base_de(n)
        pu = elips("pupila_" + nome, p + n * 0.003, (0.038, 0.051, 0.014), ROW["preto"], M=M, seg=14, an=10)
        br = elips("brilho", p + n * 0.003 + M @ Vector((-0.012, 0.019, 0.010)),
                   (0.013, 0.015, 0.006), ROW["branco"], M=M, seg=8, an=6)
        pu = juntar(nome, [pu, br])
        uv_chapado(pu)
        olhos.append(pu)

    for lista in partes.values():
        for ob, _ in lista:
            xf(ob)
    for hs in contornos.values():
        for h in hs:
            xf(h)
    for ob in olhos:
        xf(ob)

    nos = {"pinguim_corpo": juntar("pinguim_corpo", [o for o, _ in partes["corpo"]])}
    for g in ("cabeca", "tronco", "mao", "mandibula"):
        if partes[g]:
            nos[g] = juntar(g, [o for o, _ in partes[g]])
    for g, hs in contornos.items():
        if hs:
            nos["contorno_" + g] = juntar("contorno_" + g, hs)
    # mandíbula: pivô na dobradiça (canto de trás da boca); o casco é filho dela
    dob = (Vector(c.dobradica) + off) * esc
    for nome in ("mandibula", "contorno_mandibula"):
        ob = nos[nome]
        for v in ob.data.vertices:
            v.co -= V(dob)
    nos["mandibula"].location = V(dob)
    nos["contorno_mandibula"].parent = nos["mandibula"]
    nos["contorno_mandibula"].location = (0, 0, 0)
    for ob in olhos:
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[ob.name] = ob

    tex = AQUI / "pinguim_rampa.png"
    gerar_textura(tex)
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
        filepath=str(saida), export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_materials="EXPORT", export_normals=False, export_texcoords=True, export_vertex_color="NONE",
        export_cameras=False, export_lights=False, export_skins=False, export_animations=False,
        export_image_format="AUTO", export_extras=False)


def i_of(j, nd):
    return next(k for k, q in enumerate(j["nodes"]) if q is nd)


def verificar(glb):
    d = pathlib.Path(glb).read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + n])
    tris = sum(j["accessors"][p["indices"]]["count"] // 3 for m in j["meshes"] for p in m["primitives"])
    mn = [1e9] * 3; mx = [-1e9] * 3
    for nd in j["nodes"]:
        a = j["accessors"][j["meshes"][nd["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
        t = list(nd.get("translation", [0, 0, 0]))
        pai = next((q for q in j["nodes"] if i_of(j, nd) in q.get("children", [])), None)
        if pai is not None:
            t = [t[i] + pai.get("translation", [0, 0, 0])[i] for i in range(3)]
        for i in range(3):
            mn[i] = min(mn[i], a["min"][i] + t[i]); mx[i] = max(mx[i], a["max"][i] + t[i])
    return {
        "kb": round(len(d) / 1024, 1), "tris": tris,
        "unlit": [(m["name"], "KHR_materials_unlit" in m.get("extensions", {}), m.get("doubleSided", False))
                  for m in j["materials"]],
        "nos": [n["name"] for n in j["nodes"]],
        "bbox_min": [round(v, 3) for v in mn], "bbox_max": [round(v, 3) for v in mx],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", default="/tmp/toon_pinguim")
    ap.add_argument("--skin", choices=list(SKINS))
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    pasta = pathlib.Path(a.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    for skin in ([a.skin] if a.skin else list(SKINS)):
        partes, c = construir(skin)
        arq = pasta / f"pinguim_{skin}.glb"
        montar(partes, c, skin, arq, a.verbose)
        print(skin, json.dumps(verificar(arq), ensure_ascii=False))


if __name__ == "__main__":
    main()
