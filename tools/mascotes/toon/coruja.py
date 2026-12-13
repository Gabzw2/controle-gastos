#!/usr/bin/env python3
"""Corujas toon (5 skins) em 3D cartoon com contorno, por script (Blender como módulo `bpy`).

Uso:  /tmp/bvenv/bin/python coruja.py -o DIR [--skin ID] [-v]     ->  DIR/coruja_<skin>.glb

Mesma técnica do psicopato (veja LEIAME.md): tubos com anéis + Subdivision, decalques projetados sobre o corpo,
cel shading baked por UV (rampa 256x128 por skin: coruja_rampa_<skin>.png), contorno por inverted hull, tudo unlit.
Nós: coruja_corpo (tronco + cabeça + tufos + bico + asas + patas + cauda; asas/patas/cauda são cascas separadas com
folga do tronco), acess_cabeca / acess_mao / acess_corpo, olho_e (+X) / olho_d (origem no centro) e contorno_*.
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

NLIN = 32
TEX_W, TEX_H = 256, 256
LINHA_PX = TEX_H // NLIN
CORTES = (112, 160, 240)  # fundo < 112 <= sombra < 160 <= base < 240 <= brilho
LUZ = Vector((-0.30, 0.80, 0.50)).normalized()
TINT_FRIO = (64, 46, 120)


# ---------------------------------------------------------------- paleta
def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def misturar(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def R(base, brilho=None, tint=TINT_FRIO, k1=0.78, k2=0.56, plano=False, sombra=None, funda=None):
    """(fundo, sombra, base, brilho) em RGB. Sombras = base escurecida + tinta fria (harmonia)."""
    b = hexrgb(base)
    if plano:
        return (b, b, b, b)
    s = hexrgb(sombra) if sombra else misturar(tuple(round(x * k1) for x in b), tint, 0.16)
    f = hexrgb(funda) if funda else misturar(tuple(round(x * k2) for x in b), tint, 0.30)
    br = hexrgb(brilho) if brilho else b
    return (f, s, b, br)


ROW = {}
PAL = {}


def definir_paleta(pal):
    global ROW, PAL
    assert len(pal) <= NLIN, len(pal)
    PAL = pal
    ROW = {n: i for i, n in enumerate(pal)}


def gerar_textura(caminho):
    img = Image.new("RGB", (TEX_W, TEX_H), (255, 0, 255))
    px = img.load()
    for nome, cores in PAL.items():
        r = ROW[nome]
        for x in range(TEX_W):
            faixa = sum(x >= c for c in CORTES)
            for y in range(LINHA_PX):
                px[x, TEX_H - 1 - (r * LINHA_PX + y)] = cores[faixa]
    img.save(caminho)


def prender(pena, alvo, n=2, segs=6):
    """Cola n vértices da base da pena (anel 0) em vértices do `alvo`: a pena vira parte da mesma ilha de malha
    (o esqueleto soldaria vértices coincidentes) e acompanha o osso da asa."""
    av = [v.co.copy() for v in alvo.data.vertices]
    cand = []
    for i in range(segs):
        v = pena.data.vertices[i]
        d, j = min(((v.co - p).length, k) for k, p in enumerate(av))
        cand.append((d, i, j))
    cand.sort()
    usados = set()
    for d, i, j in cand:
        if j in usados:
            continue
        usados.add(j)
        pena.data.vertices[i].co = av[j]
        if len(usados) >= n:
            break


def vies_baixo(y):
    """Escurece a barriga da coruja perto do chão (faixa de sombra)."""
    return -0.50 * min(1.0, max(0.0, (0.20 - y) / 0.13))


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


def tubo(nome, caminho, rx, rz, segs=20, linhas=None, tampa0=True, tampa1=True, ref=(0, 0, 1)):
    """Tubo com anéis elípticos ao longo de um caminho (coordenadas glTF). rx/rz = raios por anel.
    `linhas[i]` = linha da paleta do trecho entre o anel i e i+1."""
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
    """Grade (nu x nv quadrados) com pontos fn(s,t)->(x,y,z) glTF, s,t em [0,1]. Folha aberta."""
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
    """Faces planas a partir de listas de pontos (glTF). Pontos iguais são soldados."""
    bm = bmesh.new()
    for pts, lin in zip(polis, linhas):
        vs = [bm.verts.new(V(p)) for p in pts]
        f = bm.faces.new(vs); f.material_index = lin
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
    """Projeta (x,y) para a frente da superfície (raio de +z para -z, coords glTF). Devolve (ponto, normal) glTF."""
    hit = bvh.ray_cast(V((x, y, 2.0)), V((0, 0, 0)) + Vector((0, 1, 0)))
    if hit[0] is None:
        return Vector((x, y, 0.0)), Vector((0, 0, 1))
    n = G(hit[1])
    return G(hit[0]) + n * folga, n


# ---------------------------------------------------------------- cel shading baked em UV + contorno
def uv_toon(ob, lado_plano=False, ang=55, vies=None):
    """Cada canto de face: u = (N·L+1)/2 com normal suave (média só de faces a < `ang`°), v = linha da paleta."""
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
    """Contorno (inverted hull): vértices ao longo da normal suave, faces invertidas."""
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



# ---------------------------------------------------------------- helpers novos (coruja)
def claro(h, t):
    return "".join(f"{c:02X}" for c in misturar(hexrgb(h), (255, 255, 255), t))


def eixos(n):
    n = Vector(n).normalized()
    xa = Vector((0, 1, 0)).cross(n).normalized()
    ya = n.cross(xa).normalized()
    return xa, ya, n


def matriz(xa, ya, za):
    return Matrix(((xa.x, ya.x, za.x), (xa.y, ya.y, za.y), (xa.z, ya.z, za.z)))


def esfera(nome, c, S, linha, M=None, segs=14, aneis=10, corte=None):
    """Elipsoide (glTF) de semi-eixos S, eixos locais por M, centro c. `corte`: achata o topo local (pálpebra)."""
    M = M or Matrix.Identity(3)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=aneis, radius=1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)  # em escala unitária
    for f in bm.faces:
        f.material_index = linha
    for v in bm.verts:
        q = Vector((v.co.x * S[0], v.co.y * S[1], v.co.z * S[2]))
        if corte is not None and q.y > corte * S[1]:
            q.y = corte * S[1]
        v.co = V(M @ q + Vector(c))
    return objeto(nome, bm)


def anel(nome, c, ex, ey, R0, r0, linha, nu=28, nv=8):
    """Toro com centro c, no plano (ex, ey), raio maior R0 e do tubo r0."""
    ex, ey = Vector(ex).normalized(), Vector(ey).normalized()
    ez = ex.cross(ey).normalized()
    bm = bmesh.new()
    g = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        rd = ex * math.cos(a) + ey * math.sin(a)
        linha_v = []
        for j in range(nv):
            b = 2 * math.pi * j / nv
            p = Vector(c) + rd * (R0 + r0 * math.cos(b)) + ez * (r0 * math.sin(b))
            linha_v.append(bm.verts.new(V(p)))
        g.append(linha_v)
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((g[i][j], g[(i + 1) % nu][j], g[(i + 1) % nu][(j + 1) % nv], g[i][(j + 1) % nv]))
            f.material_index = linha
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


def caixa(nome, c, d, linha, rotz=0.0, roty=0.0, larg_bevel=0.006):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    Rz = Matrix.Rotation(math.radians(rotz), 3, "Z")
    Ry = Matrix.Rotation(math.radians(roty), 3, "Y")
    for v in bm.verts:
        q = Vector((v.co.x * d[0], v.co.y * d[1], v.co.z * d[2]))
        v.co = V(Rz @ (Ry @ q) + Vector(c))
    for f in bm.faces:
        f.material_index = linha
    ob = objeto(nome, bm)
    if larg_bevel:
        bevel(ob, larg_bevel, 30, 2)
        aplicar(ob)
    return ob


def estrela(nome, c, Ro, Ri, esp, linha, npts=5, rot=0.0, M=None):
    """Estrela facetada (frente +z local), glTF."""
    M = M or Matrix.Identity(3)
    bm = bmesh.new()
    top = bm.verts.new(V(M @ Vector((0, 0, esp)) + Vector(c)))
    bot = bm.verts.new(V(M @ Vector((0, 0, -esp)) + Vector(c)))
    ring = []
    for k in range(2 * npts):
        a = math.radians(rot) + math.pi * k / npts + math.pi / 2
        r = Ro if k % 2 == 0 else Ri
        ring.append(bm.verts.new(V(M @ Vector((r * math.cos(a), r * math.sin(a), 0)) + Vector(c))))
    for k in range(2 * npts):
        a, b = ring[k], ring[(k + 1) % (2 * npts)]
        f1 = bm.faces.new((top, a, b)); f1.material_index = linha
        f2 = bm.faces.new((bot, b, a)); f2.material_index = linha
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


def orientar(bm, n):
    bm.normal_update()
    for f in bm.faces:
        if G(f.normal).dot(n) < 0:
            f.normal_flip()


def disco(nome, cx, cy, a, b, bvh, linha, folga, nseg=28, nr=3):
    """Elipse projetada sobre a superfície (ray +z -> -z), folha de uma face só."""
    bm = bmesh.new()
    pc, nc = projetar(bvh, cx, cy, folga)
    centro = bm.verts.new(V(pc))
    aneis = []
    for j in range(1, nr + 1):
        r = j / nr
        anel_v = []
        for k in range(nseg):
            t = 2 * math.pi * k / nseg
            p, _ = projetar(bvh, cx + a * r * math.cos(t), cy + b * r * math.sin(t), folga)
            anel_v.append(bm.verts.new(V(p)))
        aneis.append(anel_v)
    for k in range(nseg):
        f = bm.faces.new((centro, aneis[0][k], aneis[0][(k + 1) % nseg])); f.material_index = linha
    for j in range(nr - 1):
        for k in range(nseg):
            f = bm.faces.new((aneis[j][k], aneis[j + 1][k], aneis[j + 1][(k + 1) % nseg], aneis[j][(k + 1) % nseg]))
            f.material_index = linha
    orientar(bm, nc)
    return objeto(nome, bm)


def faixa(nome, pts, larg, bvh, linha, folga, proj=None):
    """Tira de largura `larg` ao longo da polilinha 2D `pts`, projetada sobre a superfície (chevrons, marcas)."""
    base = [Vector(p) for p in pts]
    P2 = []
    for i in range(len(base) - 1):
        for k in range(3):
            P2.append(base[i].lerp(base[i + 1], k / 3))
    P2.append(base[-1])
    n = len(P2)
    bm = bmesh.new()
    pares = []
    nref = Vector((0, 0, 1))

    def perp(i):
        d = (P2[i + 1] - P2[i]).normalized()
        return Vector((-d.y, d.x))

    for i in range(n):
        if i == 0:
            m, k = perp(0), 1.0
        elif i == n - 1:
            m, k = perp(n - 2), 1.0
        else:
            m = (perp(i - 1) + perp(i)).normalized()
            k = 1.0 / max(0.4, m.dot(perp(i)))
        off = m * (k * larg / 2)
        a, na = (proj or projetar)(bvh, P2[i].x + off.x, P2[i].y + off.y, folga)
        b, nb = (proj or projetar)(bvh, P2[i].x - off.x, P2[i].y - off.y, folga)
        pares.append((bm.verts.new(V(a)), bm.verts.new(V(b))))
        nref = na
    for i in range(n - 1):
        f = bm.faces.new((pares[i][0], pares[i + 1][0], pares[i + 1][1], pares[i][1])); f.material_index = linha
    orientar(bm, nref)
    return objeto(nome, bm)


def proj_lado(lado):
    """Projetor lateral (raio ao longo de -x*lado); (u, v) = (z, y) em glTF. Para marcas nas asas."""
    def f(bvh, u, v, folga=0.0):
        hit = bvh.ray_cast(V((lado * 2.0, v, u)), Vector((-lado, 0.0, 0.0)))
        if hit[0] is None:
            return Vector((lado * 0.3, v, u)), Vector((lado, 0, 0))
        n = G(hit[1])
        return G(hit[0]) + n * folga, n
    return f


def proj_costas(bvh, x, y, folga=0.0):
    hit = bvh.ray_cast(V((x, y, -2.0)), Vector((0, -1, 0)))
    if hit[0] is None:
        return Vector((x, y, 0.0)), Vector((0, 0, -1))
    n = G(hit[1])
    return G(hit[0]) + n * folga, n


def rayar(ob, fn):
    """Define a linha da paleta de cada face pela posição do centro (glTF)."""
    for p in ob.data.polygons:
        c = G(p.center)
        p.material_index = fn(c)


# ---------------------------------------------------------------- paletas das skins
def pal_base(corpo, esc, barriga, rosto, bico="FFB02E", pata="F29A2E", tint=TINT_FRIO, iris="FFB21E", sobr=None,
             garra="2B2630", **extra):
    p = {
        "corpo": R(corpo, tint=tint), "corpo_esc": R(esc, tint=tint), "barriga": R(barriga, tint=tint),
        "rosto": R(rosto, tint=tint), "bico": R(bico, brilho=claro(bico, 0.45), tint=tint),
        "pata": R(pata, tint=tint), "preto": R("17141C", plano=True), "brilho": R("FFFFFF", plano=True),
        "boca": R("5A1F30", plano=True), "iris": R(iris, brilho=claro(iris, 0.45), tint=tint),
        "sobr": R(sobr or esc, tint=tint), "garra": R(garra, brilho=claro(garra, 0.35), tint=tint), "lingua": R("F0788C", sombra="D2566E", funda="A03A52", tint=tint),
    }
    for k, v in extra.items():
        p[k] = v if isinstance(v, tuple) else R(v, tint=tint)
    return p


def ouro(tint=TINT_FRIO):
    return R("FFC83D", brilho="FFF0A6", tint=tint, sombra="E09A22", funda="A9651A")


SKINS = {
    "classico": dict(
        tufos=True, blush=True,
        pal=pal_base("A8744D", "6B4430", "F0CE92", "FAE3B4", tint=(150, 78, 72), iris="FFB21E", sobr="4A2A1C", blush=R("F29A8C", plano=True), ouro=ouro(),
                     ouro2=R("E8A92C", sombra="C07F1C", funda="94591A"))),
    "contadora": dict(
        tufos=True, blush=False, alias={"botao1": "rosto"},
        pal=pal_base("72829E", "4D5C7A", "EEE5D3", "F7F1E4", bico="FFAE2B", iris="3FD0F5", sobr="2D3750",
                     aro=R("34303D", brilho="6B6578"), gravata=R("D8433B"), calc=R("46555C", brilho="7C8E96"),
                     tela=R("B8F0BC", plano=True), botao1=R("F6F1E6"), botao2=R("F5A33C"))),
    "noturna": dict(
        tufos=False, blush=False, sonolenta=True, alias={"estrela": "gorro2", "caneca": "gorro_dobra"},
        pal=pal_base("3F4FA3", "2A3578", "A9B7F2", "CCD5FB", bico="FFC247", pata="FFC247", iris="FFE45A", sobr="141C54",
                     tint=(30, 24, 90),
                     gorro=R("6C55C9"), gorro2=R("F3D66C"), gorro_dobra=R("F4EFFF"),
                     pom=R("FFE98A", brilho="FFFAD0"), caneca=R("F6EFE3"), cacau=R("7E4C33", plano=True))),
    "feiticeira": dict(
        tufos=False, blush=False,
        pal=pal_base("8D55C7", "5F3893", "E6D0F8", "F2E3FC", bico="FFB63B", pata="FFB63B", iris="3CFFC8", sobr="2C1650",
                     chapeu=R("4C2E8E"), ouro=ouro(), varinha=R("5A3A2C", brilho="86604C"),
                     faisca=R("FFE98A", plano=True), faisca2=R("A8ECFF", plano=True), orbe=R("55E6FF", brilho="E6FFFF"))),
    "neve": dict(
        tufos=False, blush=True, alias={"la_branca": "pom", "lingua": "blush"},
        pal=pal_base("F6F8FC", "C9D2E6", "FFFFFF", "FFFFFF", bico="FFC03A", pata="F6B142", iris="3E9BFF", sobr="2F63C4", garra="3D5A92", azul=R("3F86E8"), azul2=R("A9D3FF"),
                     tint=(80, 100, 170),
                     mancha=R("4C7FD0", plano=True), blush=R("F7A6A6", plano=True),
                     la_verm=R("2F6FD8"),
                     gorro=R("6DB4F0"), gorro_dobra=R("EAF4FF"), pom=R("FFFFFF", tint=(80, 100, 170)))),
}

# neve: sombras bem claras (coruja branca não pode virar cinza)
_n = SKINS["neve"]["pal"]
_n["corpo"] = R("F6F8FC", sombra="DDE4F3", funda="BAC6E2")
_n["barriga"] = R("FFFFFF", sombra="EAEFF9", funda="C9D3EA")
_n["rosto"] = R("FFFFFF", sombra="E9EEF8", funda="C6D0E8")
_n["corpo_esc"] = R("C4CEE4", sombra="A8B4D0", funda="8795B8")


# ---------------------------------------------------------------- modelagem
PY = [0.055, 0.085, 0.15, 0.24, 0.34, 0.44, 0.52, 0.585, 0.655, 0.725, 0.790, 0.835, 0.848]
PRX = [0.070, 0.150, 0.225, 0.268, 0.288, 0.274, 0.250, 0.292, 0.334, 0.320, 0.236, 0.115, 0.045]
PRZ = [0.065, 0.135, 0.195, 0.225, 0.242, 0.232, 0.215, 0.247, 0.277, 0.264, 0.200, 0.100, 0.040]
PZC = [0.0, 0.0, 0.0, 0.006, 0.018, 0.026, 0.020, 0.010, 0.0, 0.0, 0.0, 0.0, 0.0]   # peito para a frente
OLHO_X, OLHO_Y = 0.110, 0.662


def perfil(y):
    if y <= PY[0]:
        return PRX[0], PRZ[0]
    for i in range(len(PY) - 1):
        if y <= PY[i + 1]:
            t = (y - PY[i]) / (PY[i + 1] - PY[i])
            return lerp(PRX[i], PRX[i + 1], t), lerp(PRZ[i], PRZ[i + 1], t)
    return PRX[-1], PRZ[-1]


def construir(skin, verbose=False):
    cfg = SKINS[skin]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    alias = cfg.get("alias", {})
    definir_paleta({k: v for k, v in cfg["pal"].items() if k not in alias})
    for k, v in alias.items():
        ROW[k] = ROW[v]
    partes = {"corpo": [], "cabeca": [], "mao": [], "acess_corpo": [], "mand": []}
    olhos = []
    dobradica = [0.0, 0.0, 0.0]

    def add(grupo, ob, t, plano=False, vies=None):
        uv_toon(ob, plano, vies=vies)
        partes[grupo].append((ob, t))
        return ob

    lado_mao = 1  # asa esquerda da coruja (+X) segura o objeto

    # --- tronco + cabeça (uma malha contínua, formato de ovo)
    corpo = tubo("tronco", [(0, y, z) for y, z in zip(PY, PZC)], PRX, PRZ, segs=24, linhas=[ROW["corpo"]] * (len(PY) - 1))
    subdiv(corpo, 1); aplicar(corpo)
    add("corpo", corpo, 0.014, vies=vies_baixo)
    bvh_c = bvh_de(corpo)

    # --- tufos de pena (orelhas): chifres de pena afiados, curvados para fora, ponta escura
    if cfg["tufos"]:
        for lado in (1, -1):
            c = [(0.150 * lado, 0.770, 0.0), (0.185 * lado, 0.840, -0.006), (0.225 * lado, 0.915, -0.016),
                 (0.268 * lado, 0.985, -0.030), (0.300 * lado, 1.035, -0.044)]
            tf = tubo("tufo", c, [0.076, 0.070, 0.050, 0.028, 0.004], [0.052, 0.048, 0.034, 0.020, 0.004], segs=12,
                      linhas=[ROW["corpo"], ROW["corpo"], ROW["sobr"], ROW["sobr"]])
            subdiv(tf, 1); aplicar(tf)
            add("corpo", tf, 0.010)

    # --- máscara facial (dois discos com aro escuro) e barriga
    for lado in (1, -1):
        x = OLHO_X * lado
        add("corpo", disco("aro_rosto", x, OLHO_Y, 0.165, 0.164, bvh_c, ROW["corpo_esc"], 0.006, nseg=40, nr=6), 0.0)
    for lado in (1, -1):
        x = OLHO_X * lado
        add("corpo", disco("rosto", x, OLHO_Y, 0.150, 0.150, bvh_c, ROW["rosto"], 0.010, nseg=40, nr=6), 0.0)
    if cfg["blush"]:
        for lado in (1, -1):
            add("corpo", disco("blush", 0.205 * lado, 0.563, 0.040, 0.026, bvh_c, ROW["blush"], 0.014, nseg=16, nr=3), 0.0)
    add("corpo", disco("barriga", 0.0, 0.275, 0.200, 0.222, bvh_c, ROW["barriga"], 0.007, nseg=40, nr=7), 0.0, vies=vies_baixo)
    # penugem do peito: chevrons
    marca = "mancha" if skin == "neve" else "corpo_esc"
    fileiras = [(0.405, [-0.095, 0.0, 0.095]), (0.325, [-0.14, -0.047, 0.047, 0.14]), (0.245, [-0.095, 0.0, 0.095]),
                (0.168, [-0.05, 0.05])]
    for y, xs in fileiras:
        for x in xs:
            w, h = 0.040, 0.026
            add("corpo", faixa("chevron", [(x - w, y + h), (x, y), (x + w, y + h)], 0.0125, bvh_c, ROW[marca], 0.011), 0.0, vies=vies_baixo)

    # penas das costas (chevrons de costas)
    for y, xs in ((0.540, [-0.10, 0.0, 0.10]), (0.455, [-0.15, -0.05, 0.05, 0.15]), (0.370, [-0.10, 0.0, 0.10]),
                  (0.285, [-0.15, -0.05, 0.05, 0.15]), (0.200, [-0.10, 0.0, 0.10])):
        for x in xs:
            w, h = 0.042, 0.027
            add("corpo", faixa("pena_costas", [(x + w, y + h), (x, y), (x - w, y + h)], 0.0125, bvh_c,
                               ROW["corpo_esc"], 0.011, proj=proj_costas), 0.0, vies=vies_baixo)

    # --- bico: parte de cima (gancho curto) + cavidade escura; a mandíbula é objeto separado ("mandibula")
    bico = tubo("bico", [(0, 0.634, 0.216), (0, 0.626, 0.262), (0, 0.610, 0.304), (0, 0.586, 0.336), (0, 0.558, 0.346)],
                [0.066, 0.066, 0.058, 0.040, 0.010], [0.044, 0.044, 0.038, 0.030, 0.010], segs=14,
                linhas=[ROW["bico"]] * 4)
    subdiv(bico, 1); aplicar(bico)
    add("corpo", bico, 0.010)
    cav = esfera("boca_interior", (0, 0.578, 0.278), (0.036, 0.019, 0.070), ROW["boca"], segs=14, aneis=8)
    add("corpo", cav, 0.0, plano=True)
    mand = tubo("mandibula_m", [(0, 0.590, 0.226), (0, 0.580, 0.266), (0, 0.566, 0.304), (0, 0.552, 0.332),
                                (0, 0.544, 0.342)],
                [0.054, 0.056, 0.048, 0.030, 0.009], [0.028, 0.030, 0.028, 0.021, 0.009], segs=12,
                linhas=[ROW["bico"]] * 4)
    subdiv(mand, 1); aplicar(mand)
    add("mand", mand, 0.008)
    lin = esfera("lingua_m", (0, 0.597, 0.282), (0.024, 0.010, 0.052), ROW["lingua"], segs=12, aneis=6)
    add("mand", lin, 0.0)
    dobradica[:] = [0.0, 0.598, 0.228]

    # --- asas (cascas separadas), levemente abertas, com penas primárias recortadas (pontas afiadas)
    for lado in (1, -1):
        c = [(0.312 * lado, 0.560, 0.014), (0.342 * lado, 0.470, 0.016), (0.372 * lado, 0.360, 0.008),
             (0.398 * lado, 0.250, -0.008), (0.418 * lado, 0.150, -0.030), (0.428 * lado, 0.072, -0.052)]
        asa = tubo("asa", c, [0.050, 0.062, 0.066, 0.062, 0.048, 0.020], [0.100, 0.134, 0.146, 0.128, 0.092, 0.036],
                   segs=14, linhas=[ROW["corpo_esc"]] * 4 + [ROW["corpo"]])
        subdiv(asa, 1); aplicar(asa)
        add("corpo", asa, 0.010)
        bvh_a = bvh_de(asa)
        for y, w, h in ((0.425, 0.060, 0.032), (0.330, 0.068, 0.034), (0.235, 0.064, 0.032)):
            zc = 0.012 - (0.5 - y) * 0.09
            add("corpo", faixa("pena", [(zc - w, y + h), (zc, y), (zc + w, y + h)], 0.0125, bvh_a, ROW["corpo"], 0.007,
                               proj=proj_lado(lado)), 0.0)
        # penas recortadas na borda externa (ponta para fora/baixo), a mais baixa é a mais longa
        for y0, comp, ang, z0 in ((0.450, 0.095, 40, 0.02), (0.360, 0.115, 44, 0.015), (0.268, 0.135, 48, 0.0),
                                  (0.178, 0.150, 52, -0.015), (0.092, 0.140, 58, -0.035)):
            a_ = math.radians(ang)
            x0 = (0.312 + (0.56 - y0) * 0.2367 + 0.012) * lado
            d = Vector((math.sin(a_) * lado, -math.cos(a_), -0.05))
            P0 = Vector((x0 + 0.030 * lado, y0, z0))
            pts = [tuple(P0 + d * (comp * k / 3)) for k in range(4)]
            pn = tubo("pena_asa", pts, [0.038, 0.036, 0.026, 0.004], [0.014, 0.013, 0.010, 0.003], segs=6,
                      linhas=[ROW["corpo_esc"], ROW["corpo"], ROW["sobr"]], ref=(0, 0, 1))
            prender(pn, asa, n=3)
            add("corpo", pn, 0.006)

    # --- cauda: leque de penas atrás do corpo, pontas afiadas
    for k, (ax, comp) in enumerate(((-24, 0.16), (-12, 0.19), (0, 0.21), (12, 0.19), (24, 0.16))):
        a_ = math.radians(ax)
        d = Vector((math.sin(a_), -0.55, -0.80)).normalized()
        P0 = Vector((0.0, 0.200, -0.215))
        pts = [tuple(P0 + d * (comp * i / 3)) for i in range(4)]
        pn = tubo("pena_cauda", pts, [0.040, 0.044, 0.032, 0.004], [0.014, 0.013, 0.010, 0.003], segs=6,
                  linhas=[ROW["corpo"], ROW["corpo_esc"], ROW["sobr"]], ref=(0, 1, 0))
        add("corpo", pn, 0.006)

    # --- patas firmes (perna + 3 dedos com garras)
    for lado in (1, -1):
        x = 0.105 * lado
        perna = tubo("perna", [(x, 0.060, 0.060), (x, 0.038, 0.062), (x, 0.018, 0.066)],
                     [0.036, 0.036, 0.036], [0.036, 0.036, 0.036], segs=10, linhas=[ROW["pata"]] * 2)
        subdiv(perna, 1); aplicar(perna)
        add("corpo", perna, 0.007)
        for ang in (-32, 0, 32):
            a = math.radians(ang)
            dx, dz = math.sin(a) * lado, math.cos(a)
            base = Vector((x, 0.026, 0.060))
            pts = [tuple(base + Vector((dx, 0, dz)) * s_) for s_ in (0.0, 0.040, 0.082, 0.118, 0.140)]
            dedo = tubo("dedo", pts, [0.029, 0.030, 0.027, 0.020, 0.010], [0.024, 0.024, 0.021, 0.017, 0.009], segs=8,
                        linhas=[ROW["pata"]] * 4, ref=(0, 1, 0))
            subdiv(dedo, 1); aplicar(dedo)
            add("corpo", dedo, 0.006)
            g0 = base + Vector((dx, 0, dz)) * 0.132
            g1 = base + Vector((dx, 0, dz)) * 0.176 + Vector((0, -0.016, 0))
            gt = tubo("garra", [tuple(g0), tuple((g0 + g1) / 2), tuple(g1)], [0.016, 0.011, 0.002], [0.016, 0.011, 0.002],
                      segs=5, linhas=[ROW["garra"]] * 2, ref=(0, 1, 0))
            add("corpo", gt, 0.0)

    # ---------------------------------------------------------------- acessórios por skin
    if skin == "classico":
        # moeda de ouro na asa esquerda: "guardar antes de gastar"
        z0 = 0.132
        moeda = tubo("moeda", [(0.392, 0.205, z0 + dz) for dz in (0.0, 0.004, 0.030, 0.034)],
                     [0.064, 0.075, 0.075, 0.064], [0.064, 0.075, 0.075, 0.064], segs=22,
                     linhas=[ROW["ouro2"], ROW["ouro2"], ROW["ouro"]], ref=(0, 1, 0))
        subdiv(moeda, 1); aplicar(moeda)
        add("mao", moeda, 0.009)
        miolo = tubo("miolo", [(0.392, 0.205, z0 + dz) for dz in (0.032, 0.040, 0.044)],
                     [0.046, 0.046, 0.040], [0.046, 0.046, 0.040], segs=20, linhas=[ROW["ouro2"], ROW["ouro2"]],
                     ref=(0, 1, 0))
        subdiv(miolo, 1); aplicar(miolo)
        add("mao", miolo, 0.0)
        add("mao", estrela("cunho", (0.392, 0.205, z0 + 0.046), 0.030, 0.014, 0.003, ROW["ouro"]), 0.0, plano=True)

    elif skin == "contadora":
        # óculos redondos
        for lado in (1, -1):
            p, n = projetar(bvh_c, OLHO_X * lado, OLHO_Y, 0.0)
            xa, ya, na = eixos(n)
            a = anel("aro", p + na * 0.036, xa, ya, 0.098, 0.0125, ROW["aro"], nu=32, nv=8)
            add("cabeca", a, 0.003)
        ponte = tubo("ponte", [(-0.012, OLHO_Y + 0.040, 0.270), (0.0, OLHO_Y + 0.044, 0.278), (0.012, OLHO_Y + 0.040, 0.270)],
                     [0.012, 0.012, 0.012], [0.012, 0.012, 0.012], segs=8, linhas=[ROW["aro"]] * 2, ref=(0, 0, 1))
        subdiv(ponte, 1); aplicar(ponte)
        add("cabeca", ponte, 0.0)
        # gravata
        def grav(s, t):
            y = lerp(0.486, 0.315, t)
            if t < 0.10:
                w = lerp(0.016, 0.012, t / 0.10)
            elif t < 0.93:
                w = lerp(0.012, 0.034, (t - 0.10) / 0.83)
            else:
                w = lerp(0.034, 0.0, (t - 0.93) / 0.07)
            x = lerp(-1, 1, s) * w
            p, n = projetar(bvh_c, x, y, 0.016)
            return (p.x, p.y, p.z + (0.008 if t < 0.10 else 0))
        gr = folha("gravata", grav, 4, 18, ROW["gravata"])
        solidify(gr, 0.010); bevel(gr, 0.003); aplicar(gr)
        add("acess_corpo", gr, 0.007)
        # calculadora na asa esquerda
        cx, cy, cz = 0.396, 0.205, 0.158
        calc = caixa("calc", (cx, cy, cz), (0.130, 0.185, 0.042), ROW["calc"], rotz=-10, larg_bevel=0.008)
        add("mao", calc, 0.008, plano=False)
        rz = Matrix.Rotation(math.radians(-10), 3, "Z")
        def loc(dx, dy, dz):
            return tuple(rz @ Vector((dx, dy, dz)) + Vector((cx, cy, cz)))
        tela = caixa("tela", loc(0, 0.060, 0.023), (0.098, 0.044, 0.008), ROW["tela"], rotz=-10, larg_bevel=0.003)
        add("mao", tela, 0.0, plano=True)
        for i in range(3):
            for j in range(3):
                row = ROW["botao2"] if (j == 2 and i == 2) else ROW["botao1"]
                b = caixa("botao", loc((i - 1) * 0.034, 0.012 - j * 0.035, 0.023), (0.024, 0.022, 0.008), row, rotz=-10,
                          larg_bevel=0.003)
                add("mao", b, 0.0, plano=True)

    elif skin == "noturna":
        # gorro de dormir caído para o lado + caneca de cacau
        def rr(y, extra):
            rx, rz = perfil(y)
            return rx + extra, rz + extra
        ys = [0.756, 0.798]
        ex = [0.028, 0.040]
        pts = [(0, y, -0.012) for y in ys]
        rx = [rr(y, e)[0] for y, e in zip(ys, ex)]
        rz = [rr(y, e)[1] for y, e in zip(ys, ex)]
        pts += [(0.000, 0.850, -0.022), (0.025, 0.912, -0.040), (0.100, 0.962, -0.058), (0.200, 0.968, -0.068),
                (0.285, 0.920, -0.072), (0.328, 0.852, -0.072)]
        rx += [0.228, 0.186, 0.142, 0.106, 0.076, 0.050]
        rz += [0.208, 0.170, 0.130, 0.098, 0.072, 0.050]
        L = [ROW["gorro"], ROW["gorro"], ROW["gorro2"], ROW["gorro"], ROW["gorro"], ROW["gorro2"], ROW["gorro"],
             ROW["gorro"]]
        gorro = tubo("gorro", pts, rx, rz, segs=24, linhas=L)
        subdiv(gorro, 1); aplicar(gorro)
        add("cabeca", gorro, 0.012)
        ys2 = [0.736, 0.768, 0.800]
        rb = [perfil(y)[0] + e for y, e in zip(ys2, (0.034, 0.046, 0.034))]
        rbz = [perfil(y)[1] + e for y, e in zip(ys2, (0.034, 0.046, 0.034))]
        dobra = tubo("dobra", [(0, y, -0.012) for y in ys2], rb, rbz, segs=28, linhas=[ROW["gorro_dobra"]] * 2)
        subdiv(dobra, 1); aplicar(dobra)
        add("cabeca", dobra, 0.011)
        add("cabeca", esfera("pom", (0.338, 0.812, -0.072), (0.056, 0.056, 0.056), ROW["pom"], segs=12, aneis=8), 0.009)
        bvh_g = bvh_de(gorro)
        for x, y, R_ in ((-0.085, 0.842, 0.030), (0.070, 0.868, 0.024), (-0.010, 0.915, 0.020)):
            p, n = projetar(bvh_g, x, y, 0.0)
            xa, ya, na = eixos(n)
            st = estrela("estrela", p + n * 0.004, R_, R_ * 0.45, 0.004, ROW["estrela"], M=matriz(xa, ya, na))
            add("cabeca", st, 0.0, plano=True)
        # caneca
        cx, cy, cz = 0.385, 0.150, 0.150
        can = tubo("caneca", [(cx, cy + dy, cz) for dy in (0.0, 0.004, 0.100, 0.106)],
                   [0.050, 0.056, 0.056, 0.050], [0.050, 0.056, 0.056, 0.050], segs=18,
                   linhas=[ROW["caneca"], ROW["caneca"], ROW["cacau"]], ref=(0, 0, 1))
        subdiv(can, 1); aplicar(can)
        add("mao", can, 0.008)
        alca = anel("alca", (cx + 0.056, cy + 0.054, cz), (1, 0, 0), (0, 1, 0), 0.028, 0.010, ROW["caneca"], nu=18, nv=6)
        add("mao", alca, 0.006)

    elif skin == "feiticeira":
        # chapéu de bruxa com ponta dobrada, faixa dourada e fivela
        ys = [0.770, 0.788, 0.828, 0.846, 0.912, 0.992, 1.067, 1.127, 1.167]
        px = [0, 0, 0, 0, 0, 0.000, 0.015, 0.060, 0.130]
        pz = [0, 0, 0, 0, -0.006, -0.018, -0.038, -0.062, -0.082]
        pts = [(x, y, z - 0.014) for x, y, z in zip(px, ys, pz)]
        rb = [0.274, 0.270, 0.268, 0.254, 0.222, 0.176, 0.128, 0.078, 0.022]
        rbz = [0.258, 0.254, 0.254, 0.242, 0.210, 0.166, 0.122, 0.074, 0.020]
        L = [ROW["chapeu"], ROW["ouro"], ROW["chapeu"], ROW["chapeu"], ROW["chapeu"], ROW["chapeu"], ROW["chapeu"],
             ROW["chapeu"]]
        copa = tubo("copa", pts, rb, rbz, segs=26, linhas=L)
        subdiv(copa, 1); aplicar(copa)
        add("cabeca", copa, 0.012)

        def aba(s, t):
            a = 2 * math.pi * s
            r = lerp(0.275, 1.0, t)
            x, z = 0.48 * r * math.sin(a), 0.45 * r * math.cos(a)
            y = 0.774 + 0.040 * (r - 0.55) ** 2 * (1 if r > 0.55 else 0.0) * 0.0 \
                - 0.060 * max(0.0, (r - 0.55) / 0.45) ** 1.6 * (0.55 + 0.45 * (z / 0.45)) \
                + 0.030 * max(0.0, (r - 0.55) / 0.45) ** 2 * (0.5 - 0.5 * (z / 0.45))
            return (x, y, z - 0.014)
        ab = folha("aba", aba, 36, 5, ROW["chapeu"])
        bm = bmesh.new(); bm.from_mesh(ab.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(ab.data); bm.free()
        solidify(ab, 0.018); bevel(ab, 0.005); aplicar(ab)
        add("cabeca", ab, 0.012)
        bvh_h = bvh_de(copa)
        p, n = projetar(bvh_h, 0.0, 0.807, 0.0)
        xa, ya, na = eixos(n)
        add("cabeca", estrela("fivela", p + n * 0.006, 0.046, 0.021, 0.006, ROW["ouro"], M=matriz(xa, ya, na)), 0.006,
            plano=True)
        # cajado de maga: haste de madeira, garra de ouro e orbe luminoso no topo
        c = [(0.400, 0.020, 0.150), (0.430, 0.250, 0.168), (0.462, 0.500, 0.184), (0.490, 0.700, 0.196)]
        var = tubo("cajado", c, [0.020, 0.019, 0.018, 0.017], [0.020, 0.019, 0.018, 0.017], segs=10,
                   linhas=[ROW["varinha"], ROW["varinha"], ROW["varinha"]], ref=(0, 0, 1))
        subdiv(var, 1); aplicar(var)
        add("mao", var, 0.007)
        add("mao", esfera("orbe", (0.495, 0.790, 0.198), (0.070, 0.070, 0.070), ROW["orbe"], segs=16, aneis=10), 0.008)
        add("mao", esfera("orbe_i", (0.490, 0.790, 0.226), (0.030, 0.030, 0.020), ROW["brilho"], segs=10, aneis=6), 0.0)
        for ang in range(0, 360, 90):
            a_ = math.radians(ang + 45)
            pts = [(0.490 + 0.046 * math.cos(a_), 0.712, 0.198 + 0.046 * math.sin(a_)),
                   (0.490 + 0.074 * math.cos(a_), 0.752, 0.198 + 0.074 * math.sin(a_)),
                   (0.490 + 0.056 * math.cos(a_), 0.800, 0.198 + 0.056 * math.sin(a_))]
            gar = tubo("garra_orbe", pts, [0.014, 0.012, 0.004], [0.014, 0.012, 0.004], segs=6,
                       linhas=[ROW["ouro"]] * 2, ref=(0, 1, 0))
            add("mao", gar, 0.004)
        add("mao", estrela("faisca_a", (0.585, 0.880, 0.170), 0.036, 0.011, 0.005, ROW["faisca"], npts=4), 0.004,
            plano=True)
        add("mao", estrela("faisca_b", (0.400, 0.900, 0.185), 0.028, 0.009, 0.004, ROW["faisca2"], npts=4), 0.004,
            plano=True)
        add("mao", estrela("faisca_c", (0.610, 0.730, 0.175), 0.022, 0.007, 0.004, ROW["faisca"], npts=4), 0.003,
            plano=True)

    elif skin == "neve":
        # touca de lã com pompom
        def rr(y, e):
            rx, rz = perfil(y)
            return rx + e, rz + e
        ys = [0.742, 0.785, 0.835, 0.885, 0.930, 0.966, 0.985]
        rx = [0.322, 0.316, 0.292, 0.248, 0.188, 0.112, 0.040]
        rz = [0.290, 0.286, 0.264, 0.224, 0.170, 0.102, 0.038]
        touca = tubo("touca", [(0, y, -0.010) for y in ys], rx, rz, segs=26, linhas=[ROW["gorro"]] * 6)
        subdiv(touca, 1); aplicar(touca)
        add("cabeca", touca, 0.012)
        ys2 = [0.724, 0.758, 0.792]
        rb = [perfil(y)[0] + e for y, e in zip(ys2, (0.028, 0.036, 0.028))]
        rbz = [perfil(y)[1] + e for y, e in zip(ys2, (0.028, 0.036, 0.028))]
        dobra = tubo("dobra", [(0, y, -0.010) for y in ys2], rb, rbz, segs=28, linhas=[ROW["gorro_dobra"]] * 2)
        subdiv(dobra, 1); aplicar(dobra)
        add("cabeca", dobra, 0.011)
        add("cabeca", esfera("pom", (0.0, 1.022, -0.010), (0.060, 0.060, 0.060), ROW["pom"], segs=12, aneis=8), 0.010)
        # cachecol listrado + ponta caída
        ys3 = [0.392, 0.420, 0.448, 0.476]
        e3 = (0.012, 0.034, 0.034, 0.012)
        rc = [perfil(y)[0] + e for y, e in zip(ys3, e3)]
        rcz = [perfil(y)[1] + e for y, e in zip(ys3, e3)]
        cach = tubo("cachecol", [(0, y, 0.0) for y in ys3], rc, rcz, segs=28,
                    linhas=[ROW["la_verm"], ROW["la_branca"], ROW["la_verm"]])
        subdiv(cach, 1); aplicar(cach)
        add("acess_corpo", cach, 0.010)

        def ponta(s, t):
            y = lerp(0.440, 0.195, t)
            x = 0.108 + 0.016 * math.sin(t * 3.0) + (s - 0.5) * 0.095
            p, n = projetar(bvh_c, x, y, 0.024)
            return (p.x, p.y, p.z + 0.008 * math.sin(math.pi * s))
        pt = folha("ponta", ponta, 4, 16, ROW["la_verm"])
        rayar(pt, lambda c: ROW["la_verm"] if int((0.440 - c.y) / 0.034) % 2 == 0 else ROW["la_branca"])
        solidify(pt, 0.014); bevel(pt, 0.003); aplicar(pt)
        add("acess_corpo", pt, 0.008)

    # ---------------------------------------------------------------- olhos de RPG + sobrancelhas de penas
    lid = {"classico": 20, "contadora": 14, "noturna": 4, "feiticeira": 26, "neve": 18}.get(skin, 18)
    sono = cfg.get("sonolenta")
    for nome, lado in (("olho_e", 1), ("olho_d", -1)):
        p, n = projetar(bvh_c, OLHO_X * lado, OLHO_Y, 0.0)
        xa, ya, na = eixos(n)
        M = matriz(xa, ya, na)
        c0 = p - na * 0.002
        Rx, Ry = 0.092, 0.106

        def cam(nm, off, S3, linha, zoff, ang=0.0, segs=12, aneis=8):
            M2 = M @ Matrix.Rotation(math.radians(ang), 3, "Z")
            cen = c0 + M @ Vector((off[0], off[1], zoff))
            return esfera(nome + nm, cen, S3, linha, M2, segs=segs, aneis=aneis)
        pcs = [cam("_o", (0, 0), (Rx, Ry, 0.016), ROW["preto"], 0.0),
               cam("_i", (0, -0.004), (Rx * 0.88, Ry * 0.90, 0.016), ROW["iris"], 0.006),
               cam("_p", (0, -0.004), (Rx * 0.42, Ry * 0.62, 0.016), ROW["preto"], 0.011),
               cam("_h1", (-0.030, 0.040), (0.024, 0.027, 0.010), ROW["brilho"], 0.019, segs=8, aneis=6),
               cam("_h2", (0.032, -0.038), (0.011, 0.012, 0.007), ROW["brilho"], 0.019, segs=6, aneis=4)]
        ly, sy = (0.074, 0.62) if sono else (0.098, 0.50)
        pcs.append(cam("_l", (0, ly), (Rx * 1.20, Ry * sy, 0.016), ROW["sobr"], 0.016, ang=lado * lid))
        for o in pcs:
            uv_toon(o)
        olhos.append((juntar(nome, pcs), c0))
        # sobrancelha de penas afiadas: 3 lâminas saindo do canto interno para fora/cima
        for k, (dx, dy, comp, ang) in enumerate(((0.020, 0.112, 0.120, 32), (0.070, 0.126, 0.135, 52), (0.124, 0.130, 0.120, 74))):
            if sono and k == 0:
                continue
            pb, nb = projetar(bvh_c, (OLHO_X + dx - 0.045) * lado, OLHO_Y + dy, 0.0)
            a_ = math.radians(ang)
            d = Vector((math.cos(a_) * lado, math.sin(a_), -0.06))
            P0 = pb - nb * 0.008
            pts = [tuple(P0 + d * (comp * i / 3) + nb * (0.010 * math.sin(math.pi * i / 3))) for i in range(4)]
            bl = tubo("sobr", pts, [0.030, 0.034, 0.024, 0.003], [0.016, 0.016, 0.011, 0.003], segs=6,
                      linhas=[ROW["sobr"]] * 3, ref=(0, 0, 1))
            add("corpo", bl, 0.005)
    return partes, olhos, dobradica


NOMES_NO = {"corpo": "coruja_corpo", "cabeca": "acess_cabeca", "mao": "acess_mao", "acess_corpo": "acess_corpo",
            "mand": "mandibula"}


def montar(skin, partes, olhos, dobradica, saida_glb, verbose=False):
    contornos = {}
    for g, lista in partes.items():
        contornos[g] = [casco(ob, t, f"h_{g}{i}") for i, (ob, t) in enumerate(lista) if t > 0]
    # normaliza: pés em y=0, altura 1,0 (contorno incluído), centrado em x/z
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    todos = [ob for g in partes.values() for ob, _ in g] + [h for hs in contornos.values() for h in hs]
    todos += [o for o, _ in olhos]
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
    for ob in todos:
        xf(ob)

    nos = {}
    for g, lista in partes.items():
        if lista:
            nos[NOMES_NO[g]] = juntar(NOMES_NO[g], [o for o, _ in lista])
        if contornos[g]:
            nos["contorno_" + ("mandibula" if g == "mand" else g)] = juntar(
                "contorno_" + ("mandibula" if g == "mand" else g), contornos[g])
    # mandíbula: origem (pivô) na dobradiça; o contorno é filho dela
    if "mandibula" in nos:
        piv = V((Vector(dobradica) + off) * esc)
        for n in ("mandibula", "contorno_mandibula"):
            for v in nos[n].data.vertices:
                v.co -= piv
            nos[n].location = piv
        nos["contorno_mandibula"].parent = nos["mandibula"]
        nos["contorno_mandibula"].location = (0, 0, 0)
    for ob, _ in olhos:
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[ob.name] = ob
    if verbose:
        for n, o in nos.items():
            print("  no", n, sum(len(p.vertices) - 2 for p in o.data.polygons), "tris")

    # materiais unlit (Background -> KHR_materials_unlit)
    tex = AQUI / f"coruja_rampa_{skin}.png"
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
        contorno = nome.startswith("contorno")
        ob.data.materials.append(m_preto if contorno else m_toon)
        for f in ob.data.polygons:
            f.material_index = 0
            f.use_smooth = True
        if contorno:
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
    for nd in j["nodes"]:
        a = j["accessors"][j["meshes"][nd["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
        t = nd.get("translation", [0, 0, 0])
        for i in range(3):
            mn[i] = min(mn[i], a["min"][i] + t[i]); mx[i] = max(mx[i], a["max"][i] + t[i])
    return {
        "kb": round(len(d) / 1024, 1), "tris": tris,
        "unlit_todos": all("KHR_materials_unlit" in m.get("extensions", {}) for m in j["materials"]),
        "doubleSided_algum": any(m.get("doubleSided", False) for m in j["materials"]),
        "nos": [n["name"] for n in j["nodes"]],
        "bbox_min": [round(v, 3) for v in mn], "bbox_max": [round(v, 3) for v in mx],
    }


def gerar(skin, saida, verbose=False):
    partes, olhos, dobradica = construir(skin, verbose)
    montar(skin, partes, olhos, dobradica, saida, verbose)
    return verificar(saida)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", default="/tmp/toon_coruja")
    ap.add_argument("--skin", choices=list(SKINS))
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    d = pathlib.Path(a.saida)
    d.mkdir(parents=True, exist_ok=True)
    for skin in ([a.skin] if a.skin else SKINS):
        arq = d / f"coruja_{skin}.glb"
        info = gerar(skin, arq, a.verbose)
        print(skin, json.dumps(info, ensure_ascii=False))


if __name__ == "__main__":
    main()
