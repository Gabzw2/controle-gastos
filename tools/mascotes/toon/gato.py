#!/usr/bin/env python3
"""Gatos toon (cartoon 3D com contorno), 5 skins, por script (Blender como módulo `bpy`).

Uso:  /tmp/bvenv/bin/python gato.py -o DIR [--skin ID] [-v]   ->  DIR/gato_<skin>.glb

Mesma técnica do Psicopato (veja LEIAME.md): tubos com anéis + subdivisão, cel shading baked em UV (rampa de
3-4 faixas por linha de paleta, textura NEAREST), contorno por inverted hull, materiais unlit.
Cada skin escreve a própria rampa `gato_<skin>_rampa.png` ao lado do script.

Nós: gato_corpo (corpo + orelhas + braços + pernas + cauda, partes soltas com folga entre si),
acessorio_cabeca / acessorio_mao / acessorio_corpo (conforme a skin), olho_e (+X) / olho_d (origem no centro),
contorno_corpo / contorno_acessorio_*.
"""
import argparse
import json
import math
import pathlib
import struct

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent

NLIN = 32
TEX_W, TEX_H = 256, 256
LINHA_PX = TEX_H // NLIN
CORTES = (112, 160, 240)
LUZ = Vector((-0.30, 0.80, 0.50)).normalized()
U_BASE = 0.78  # coluna da faixa "base" da rampa

PALETA = {}
ROW = {}

CH = Vector((0.0, 0.60, 0.01))   # centro da cabeça (raios radiais)
CT = Vector((0.0, 0.30, 0.0))    # centro do tronco


# ---------------------------------------------------------------- cores
def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hx(r, g, b):
    return "%02X%02X%02X" % tuple(max(0, min(255, int(round(c)))) for c in (r, g, b))


def pal(base, bril=False, sombra=None, funda=None, brilho=None):
    """(base, sombra, funda, brilho) com sombras levemente arroxeadas (cartoon)."""
    r, g, b = hexrgb(base)
    s = sombra or _hx(r * 0.80, g * 0.74, b * 0.82 + 10)
    f = funda or _hx(r * 0.60, g * 0.52, b * 0.66 + 18)
    br = brilho or (_hx(r + (255 - r) * 0.38, g + (255 - g) * 0.36, b + (255 - b) * 0.30) if bril else None)
    return (base, s, f, br)


PRETO = ("15131A", "15131A", "15131A", None)
BRANCO = ("FFFFFF", "DDE3F0", "B9C3DB", None)
BIGODE = ("FFFFFF", "E4E8F2", "C2CAE0", None)


def definir_paleta(p):
    global PALETA, ROW
    assert len(p) <= NLIN
    PALETA = p
    ROW = {n: i for i, n in enumerate(p)}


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


def paleta_skin(skin):
    comum = {
        "rosa": pal("FF8FA8", True), "preto": PRETO, "branco": BRANCO, "bigode": BIGODE,
        "bocaint": ("5C1A30", "431224", "2E0A18", None), "lingua": pal("FF7C94", True),
    }
    if skin == "classico":
        p = {"pelo": pal("FFA13D", True), "marca": pal("DE6A1F"), "barriga": pal("FFEFD6", sombra="F4CFA2", funda="D9A878"),
             "vermelho": pal("E2463C", True), "ouro": pal("FFD04A", True),
             "porco": pal("FF9DB8", True), "porco2": pal("FF7FA3", True)}
    elif skin == "ninja":
        p = {"pelo": pal("6E6C8C", True), "barriga": pal("6E6C8C", True), "pano": pal("27315E", True),
             "faixa": pal("D93A35", True), "prata": pal("D5DCE6", True), "couro": pal("6A4630", True),
             "bainha": pal("4A3A68", True), "cabo": pal("B8334A", True), "iris": pal("FFE94D", True),
             "ouro": pal("FFD04A", True)}
        comum["bigode"] = ("E8ECF6", "BCC3D8", "8C95B4", None)
    elif skin == "mago":
        p = {"pelo": pal("9CA6BE", True), "marca": pal("6D7791"), "barriga": pal("F3F5FB", sombra="CBD2E6", funda="A5AECB"),
             "azul": pal("3B4BB8", True), "azul2": pal("5B78E0", True), "ouro": pal("FFD04A", True),
             "madeira": pal("8A5A38", True), "orbe": pal("52E0F0", True, brilho="E6FFFF")}
    elif skin == "sorte":
        p = {"pelo": pal("FBF8F3", False, sombra="D3D9EC", funda="AAB4D4"), "laranja": pal("FF9A3C", True),
             "mancha": pal("4A4860", True), "barriga": pal("FBF8F3", False, sombra="D3D9EC", funda="AAB4D4"),
             "vermelho": pal("E2463C", True), "ouro": pal("FFD04A", True), "ouro2": pal("D9962B", True)}
    elif skin == "pirata":
        p = {"pelo": pal("8C5B3D", True), "marca": pal("5A3826"), "barriga": pal("F0DDBB", sombra="D2B58C", funda="A98D66"),
             "bandana": pal("D8332F", True), "couro": pal("5A3A26", True), "ouro": pal("FFD04A", True),
             "prata": pal("DCE3EC", True), "madeira": pal("7A4A2E", True)}
    else:
        raise SystemExit("skin desconhecida: " + skin)
    q = dict(p)
    q.update(comum)
    return q


# ---------------------------------------------------------------- utilidades de geometria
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


def poligonos(nome, polis, linhas):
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
    hit = bvh.ray_cast(V((x, y, 2.0)), Vector((0, 1, 0)))
    if hit[0] is None:
        return Vector((x, y, 0.0)), Vector((0, 0, 1))
    n = G(hit[1])
    return G(hit[0]) + n * folga, n


def eixos(n, up=(0, 1, 0)):
    z = Vector(n).normalized()
    x = Vector(up).cross(z)
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x).normalized()
    return x, y, z


def dirc(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)))


def radial_d(bvh, C, d, folga=0.0):
    """Raio do centro C (glTF) na direção d (glTF) até a superfície. Devolve (ponto, normal) glTF."""
    d = Vector(d).normalized()
    hit = bvh.ray_cast(V(C), V(d))
    if hit[0] is None:
        return Vector(C) + d * 0.2, d
    n = G(hit[1])
    nn = (n + d).normalized()
    return G(hit[0]) + nn * folga, nn


def radial(bvh, C, az, el, folga=0.0):
    return radial_d(bvh, C, dirc(az, el), folga)


def orientar(bm, C):
    """Vira as faces cujo normal aponta para o centro C (glTF): decalques ficam voltados para fora."""
    bm.normal_update()
    cb = V(C)
    for f in bm.faces:
        if f.normal.dot(f.calc_center_median() - cb) < 0:
            f.normal_flip()
    bm.normal_update()


def elips(nome, c, s, linha, n=(0, 0, 1), up=(0, 1, 0), seg=12, anel=8):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=anel, radius=1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    x, y, z = eixos(n, up)
    for v in bm.verts:
        p = v.co
        v.co = V(Vector(c) + x * (p.x * s[0]) + y * (p.y * s[1]) + z * (p.z * s[2]))
    for f in bm.faces:
        f.material_index = linha
    return objeto(nome, bm)


def anel_fechado(nome, pts, nors, hw, ht, linha, seg=8, up=(0, 1, 0)):
    """Tubo fechado em laço pelos pontos `pts` (glTF); seção elíptica: `ht` ao longo da normal, `hw` ao longo de `up`."""
    bm = bmesh.new()
    aneis = []
    for p, nn in zip(pts, nors):
        nn = Vector(nn).normalized()
        a = Vector(up) - nn * Vector(up).dot(nn)
        a = a.normalized() if a.length > 1e-4 else Vector((0, 1, 0))
        ring = []
        for k in range(seg):
            t = 2 * math.pi * k / seg
            ring.append(bm.verts.new(V(Vector(p) + nn * (ht * math.cos(t)) + a * (hw * math.sin(t)))))
        aneis.append(ring)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        for k in range(seg):
            f = bm.faces.new((aneis[i][k], aneis[i][(k + 1) % seg], aneis[j][(k + 1) % seg], aneis[j][k]))
            f.material_index = linha
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


def toro(nome, c, n, R, r, linha, up=(0, 1, 0), n_u=20, seg=6, achata=1.0):
    """Argola de raio R e raio de tubo r, no plano perpendicular a n."""
    x, y, z = eixos(n, up)
    pts, nors = [], []
    for i in range(n_u):
        a = 2 * math.pi * i / n_u
        d = x * math.cos(a) + y * math.sin(a)
        pts.append(Vector(c) + d * R)
        nors.append(d)
    return anel_fechado(nome, pts, nors, r * achata, r, linha, seg=seg, up=z)


def ponto_caminho(caminho, rx, rz, f):
    n = len(caminho)
    f = max(0.0, min(n - 1.0001, f))
    i = int(f)
    t = f - i
    P = [Vector(p) for p in caminho]
    c = P[i].lerp(P[i + 1], t)
    T = (P[min(i + 2, n - 1)] - P[max(i - 1, 0)]).normalized() if False else (P[i + 1] - P[i]).normalized()
    return c, T, lerp(rx[i], rx[i + 1], t), lerp(rz[i], rz[i + 1], t)


def aro_tubo(nome, caminho, rx, rz, f, linha, hw=0.011, ht=0.004, ref=(0, 0, 1), k=0.97, seg=6, n_u=14):
    """Anel de listra em volta de um tubo (mesmos eixos de tubo()) na posição fracionária f do caminho."""
    c, T, a, b = ponto_caminho(caminho, rx, rz, f)
    u = T.cross(Vector(ref))
    if u.length < 1e-4:
        u = T.cross(Vector((0, 1, 0)))
    u.normalize()
    v = T.cross(u).normalized()
    pts, nors = [], []
    for i in range(n_u):
        ang = 2 * math.pi * i / n_u
        d = u * (a * math.cos(ang)) + v * (b * math.sin(ang))
        nd = (u * (math.cos(ang) / max(a, 1e-4)) + v * (math.sin(ang) / max(b, 1e-4))).normalized()
        pts.append(c + d * k)
        nors.append(nd)
    return anel_fechado(nome, pts, nors, hw, ht, linha, seg=seg, up=T)


# decalques projetados sobre uma superfície (raios do centro C)
def fita(nome, bvh, C, pts, hw, folga, linha, nv=None):
    """Fita sobre a superfície ao longo de uma polilinha (az, el) em graus; hw = meia-largura em graus (número ou lista)."""
    n = len(pts)
    hws = hw if isinstance(hw, (list, tuple)) else [hw] * n
    nv = nv or max(6, 4 * (n - 1))
    bm = bmesh.new()
    cols = []
    for j in range(nv + 1):
        t = j / nv
        f = t * (n - 1)
        i = min(int(f), n - 2)
        u = f - i
        az = lerp(pts[i][0], pts[i + 1][0], u)
        el = lerp(pts[i][1], pts[i + 1][1], u)
        w = lerp(hws[i], hws[i + 1], u)
        da, de = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        L = math.hypot(da, de) or 1.0
        pa, pe = -de / L, da / L
        col = []
        for s in (-1, 0, 1):
            p, _ = radial(bvh, C, az + pa * w * s, el + pe * w * s, folga)
            col.append(bm.verts.new(V(p)))
        cols.append(col)
    for j in range(nv):
        for i in range(2):
            f = bm.faces.new((cols[j][i], cols[j][i + 1], cols[j + 1][i + 1], cols[j + 1][i]))
            f.material_index = linha
    orientar(bm, C)
    return objeto(nome, bm)


def mancha(nome, bvh, C, az, el, ra, rb, rot, folga, linha, nang=18, nr=3, forma=None):
    """Mancha (elipse, ou `forma(ang)` -> fator de raio) sobre a superfície; ra/rb em graus."""
    bm = bmesh.new()
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def pt(u, v):
        k = forma(u) if forma else 1.0
        x, y = math.cos(u) * ra * v * k, math.sin(u) * rb * v * k
        p, _ = radial(bvh, C, az + x * cr - y * sr, el + x * sr + y * cr, folga)
        return V(p)

    centro = bm.verts.new(pt(0, 0))
    aneis = [[bm.verts.new(pt(2 * math.pi * k / nang, (j + 1) / nr)) for k in range(nang)] for j in range(nr)]
    for k in range(nang):
        f = bm.faces.new((centro, aneis[0][k], aneis[0][(k + 1) % nang])); f.material_index = linha
    for j in range(nr - 1):
        for k in range(nang):
            f = bm.faces.new((aneis[j][k], aneis[j + 1][k], aneis[j + 1][(k + 1) % nang], aneis[j][(k + 1) % nang]))
            f.material_index = linha
    orientar(bm, C)
    return objeto(nome, bm)


def casquete(nome, bvh, C, fimax, folga, linha, nang=28, nr=6):
    """Calota sobre a cabeça: polar em torno do eixo vertical; fimax(theta) = ângulo polar máximo (graus)."""
    bm = bmesh.new()

    def pt(th, j):
        fi = math.radians(fimax(th) * j / nr)
        d = (math.sin(fi) * math.sin(th), math.cos(fi), math.sin(fi) * math.cos(th))
        p, _ = radial_d(bvh, C, d, folga)
        return V(p)

    centro = bm.verts.new(pt(0, 0))
    aneis = [[bm.verts.new(pt(2 * math.pi * k / nang, j)) for k in range(nang)] for j in range(1, nr + 1)]
    for k in range(nang):
        f = bm.faces.new((centro, aneis[0][k], aneis[0][(k + 1) % nang])); f.material_index = linha
    for j in range(nr - 1):
        for k in range(nang):
            f = bm.faces.new((aneis[j][k], aneis[j + 1][k], aneis[j + 1][(k + 1) % nang], aneis[j][(k + 1) % nang]))
            f.material_index = linha
    orientar(bm, C)
    return objeto(nome, bm)


def estrela_forma(n=5, ratio=0.45):
    def f(u):
        t = (u * n / (2 * math.pi)) % 1.0
        s = abs(2 * t - 1)  # 1 na ponta
        return lerp(ratio, 1.0, s ** 0.8) if False else lerp(1.0, ratio, min(1.0, abs(t - 0.5) * 2.0) ** 1.0)
    return f


def fita3d(nome, caminho, largs, nflat, linha, esp=0.008):
    """Fita 3D (bandana, rabo de faixa): largura `largs[i]` ao longo de tangente x nflat; vira casca com Solidify."""
    bm = bmesh.new()
    n = len(caminho)
    P = [Vector(p) for p in caminho]
    cols = []
    for i in range(n):
        T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        s = T.cross(Vector(nflat)).normalized()
        cols.append([bm.verts.new(V(P[i] + s * largs[i] * k)) for k in (-1, 0, 1)])
    for i in range(n - 1):
        for k in range(2):
            f = bm.faces.new((cols[i][k], cols[i][k + 1], cols[i + 1][k + 1], cols[i + 1][k]))
            f.material_index = linha
    ob = objeto(nome, bm)
    solidify(ob, esp); aplicar(ob)
    return ob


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


# ---------------------------------------------------------------- olhos
def olho(nome, bvh, C, lado, az, el, pecas, tilt=0.0, mistura=0.4):
    """Olho (origem recentrada depois). `pecas`: (dx, dy, dz, sx, sy, sz, tipo, linha). Eixos locais: x lateral, y cima,
    z normal. tipo 'p' = preto (material 1 do nó), 't' = toon (linha da paleta). Centro na superfície da cabeça."""
    p, n = radial(bvh, C, lado * az, el, 0.0)
    n = (n * (1 - mistura) + Vector((0, 0, 1)) * mistura).normalized()
    x, y, z = eixos(n, (tilt * lado, 1, 0))
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    for (dx, dy, dz, sx, sy, sz, tipo, linha) in pecas:
        sub = bmesh.new()
        bmesh.ops.create_uvsphere(sub, u_segments=14, v_segments=10, radius=1.0)
        bmesh.ops.recalc_face_normals(sub, faces=sub.faces)
        zc = dz
        for v in sub.verts:
            q = p + x * (dx * lado + v.co.x * sx) + y * (dy + v.co.y * sy) + z * (zc + v.co.z * sz)
            v.co = V(q)
        me = bpy.data.meshes.new("t"); sub.to_mesh(me); sub.free()
        i0 = len(bm.faces)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        bm.faces.ensure_lookup_table()
        for f in list(bm.faces)[i0:]:
            f.material_index = 0 if tipo == "p" else 1
            for l in f.loops:
                l[uv].uv = (U_BASE, ((ROW[linha] if linha else 0) + 0.5) / NLIN)
    return objeto(nome, bm), p


def olho_cat(bvh, lado, grande=1.0, brilho=True, iris=None, fenda=False, tilt=0.0, az=32.0, el=-4.0):
    sx, sy, sz = 0.042 * grande, 0.058 * grande, 0.018
    pecas = []
    hx = 0.32
    if iris:
        pecas.append((0, 0, 0, sx, sy, sz, "t", iris))
        if fenda:
            pecas.append((0, 0, 0.002, sx * 0.30, sy * 0.92, sz * 1.0, "p", None))
        else:
            pecas.append((0, 0, 0.002, sx * 0.62, sy * 0.70, sz * 1.0, "p", None))
        hx = 0.66
    else:
        pecas.append((0, 0, 0, sx, sy, sz, "p", None))
    if brilho:
        for fx, fy, r in ((-hx, 0.38, 0.34), (hx * 0.9, -0.46, 0.17)):
            q = max(0.05, 1 - fx * fx - fy * fy)
            zs = sz * math.sqrt(q) - 0.0015
            pecas.append((fx * sx, fy * sy, zs, sx * r, sx * r, 0.004, "t", "branco"))
    return olho("olho_e" if lado > 0 else "olho_d", bvh, CH, lado, az, el, pecas, tilt)


# ---------------------------------------------------------------- corpo do gato
class Montagem:
    def __init__(self):
        self.partes = {"corpo": [], "cabeca": [], "mao": [], "tronco": [], "mandibula": []}
        self.hinge = Vector((0.0, 0.545, 0.050))   # dobradiça da mandibula (glTF, antes da normalização)
        self.olhos = []

    def add(self, grupo, ob, t, plano=False, vies=None):
        uv_toon(ob, plano, vies=vies)
        self.partes[grupo].append((ob, t))
        return ob


S_H = 1.12                        # cabeça maior (mais carisma)
HC = Vector((0.0, 0.64, 0.01))    # centro da escala da cabeça


def hp(p):
    """Ponto (x, y, z) das medidas antigas da cabeça -> posição na cabeça maior."""
    v = HC + (Vector(p) - HC) * S_H
    return (v.x, v.y, v.z)


def hy(y):
    return HC.y + (y - HC.y) * S_H


CAB_Y = [hy(y) for y in (0.445, 0.470, 0.510, 0.560, 0.610, 0.670, 0.730, 0.780, 0.815, 0.835)]
CAB_RX = [r * S_H for r in (0.075, 0.140, 0.205, 0.248, 0.262, 0.250, 0.215, 0.155, 0.085, 0.030)]
CAB_RZ = [r * S_H for r in (0.065, 0.115, 0.160, 0.190, 0.200, 0.196, 0.175, 0.135, 0.080, 0.030)]

TORSO_Y = [0.140, 0.170, 0.230, 0.300, 0.370, 0.430, 0.470]
TORSO_RX = [0.100, 0.150, 0.170, 0.165, 0.140, 0.115, 0.085]
TORSO_RZ = [0.085, 0.120, 0.140, 0.135, 0.115, 0.095, 0.075]

SX = 1  # lado da cauda e dos brincos etc.: -X


def caminho_braco(lado):
    return [(0.185 * lado, 0.385, 0.0), (0.230 * lado, 0.372, 0.004), (0.275 * lado, 0.350, 0.008),
            (0.320 * lado, 0.322, 0.012), (0.356 * lado, 0.296, 0.014), (0.382 * lado, 0.270, 0.014)]


RB = [0.038, 0.040, 0.040, 0.040, 0.047, 0.040]

CAUDA_BASE = [(0.0, 0.190, -0.150), (-0.005, 0.180, -0.235), (-0.050, 0.215, -0.305), (-0.130, 0.300, -0.335),
                 (-0.205, 0.410, -0.310), (-0.250, 0.520, -0.250), (-0.250, 0.610, -0.180)]
CAMINHO_CAUDA = CAUDA_BASE
RT = [0.034, 0.040, 0.043, 0.042, 0.040, 0.038, 0.030]


def orelha_pts(lado):
    return [hp(p) for p in ((0.150 * lado, 0.745, -0.010), (0.162 * lado, 0.795, -0.014), (0.180 * lado, 0.855, -0.020),
                            (0.200 * lado, 0.915, -0.026), (0.214 * lado, 0.960, -0.030), (0.222 * lado, 0.990, -0.033))]


def base_gato(m, cfg):
    """Corpo da espécie. cfg: pelo, luva (patas), pe, barriga (None), focinho (None), nariz, orelha, estrias (None|True).
    Devolve dict com bvh da cabeça/tronco."""
    pelo = ROW[cfg["pelo"]]
    luva = ROW[cfg.get("luva", cfg["pelo"])]
    pe = ROW[cfg.get("pe", cfg.get("luva", cfg["pelo"]))]
    inf = {}

    # --- cabeça
    cab = tubo("cabeca", [(0, y, 0.010) for y in CAB_Y], CAB_RX, CAB_RZ, segs=24, linhas=[pelo] * 9)
    subdiv(cab, 1); aplicar(cab)
    m.add("corpo", cab, 0.012)
    bvh_c = bvh_de(cab)
    inf["bvh_cab"] = bvh_c

    # --- tronco
    tor = tubo("tronco", [(0, y, 0.0) for y in TORSO_Y], TORSO_RX, TORSO_RZ, segs=20, linhas=[pelo] * 6)
    subdiv(tor, 1); aplicar(tor)
    m.add("corpo", tor, 0.012)
    bvh_t = bvh_de(tor)
    inf["bvh_tor"] = bvh_t

    # --- orelhas (pontudas, achatadas) com miolo rosa
    for lado in (1, -1):
        pts = orelha_pts(lado)
        rx = [0.100, 0.100, 0.088, 0.064, 0.036, 0.011]
        rz = [0.044, 0.040, 0.034, 0.025, 0.017, 0.009]
        o = tubo("orelha", pts, rx, rz, segs=10, linhas=[pelo] * 5)
        subdiv(o, 1); aplicar(o)
        m.add("corpo", o, 0.009)
        bo = bvh_de(o)
        a = (0.040 * lado, 0.790); b = (0.168 * lado, 0.785); c = (0.208 * lado, 0.945)

        def mio(s, t, a=a, b=b, c=c, bo=bo, lado=lado):
            x = lerp(lerp(a[0], b[0], s), c[0], t)
            y = lerp(lerp(a[1], b[1], s), c[1], t)
            p, n = projetar(bo, x, y, 0.004)
            return (p.x, p.y, p.z)
        # triângulo interno (mais estreito)
        def mio2(s, t, lado=lado, bo=bo):
            xb = lerp(0.150 * lado, 0.208 * lado, t) * S_H
            w = lerp(0.058, 0.007, t)
            yb = hy(lerp(0.790, 0.950, t))
            p, n = projetar(bo, xb + (s - 0.5) * 2 * w * 0.9, yb, 0.0035)
            return (p.x, p.y, p.z)
        mi = folha("miolo", mio2, 3, 8, ROW[cfg.get("orelha", "rosa")])
        bm = bmesh.new(); bm.from_mesh(mi.data); orientar(bm, (0.2 * lado, 0.85, -0.5)); bm.to_mesh(mi.data); bm.free()
        m.add("corpo", mi, 0.0)

    # --- braços (soltos do tronco), patinhas claras
    for lado in (1, -1):
        cam = caminho_braco(lado)
        br = tubo("braco", cam, RB, RB, segs=12, linhas=[pelo, pelo, pelo, luva, luva])
        subdiv(br, 1); aplicar(br)
        m.add("corpo", br, 0.010)
        if cfg.get("estrias"):
            for f in (1.0, 2.0):
                rr = aro_tubo("estria", cam, RB, RB, f + 0.2, ROW["marca"], hw=0.010, ht=0.003)
                m.add("corpo", rr, 0.0)
        if cfg.get("pulso"):
            rr = aro_tubo("pulso", cam, RB, RB, 3.45, ROW[cfg["pulso"]], hw=0.020, ht=0.006)
            m.add("corpo", rr, 0.004)
    inf["mao"] = {1: caminho_braco(1)[-1], -1: caminho_braco(-1)[-1]}

    # --- pernas e pés
    for lado in (1, -1):
        x = 0.088 * lado
        cp = [(x, 0.128, 0.005), (x, 0.095, 0.008), (x, 0.060, 0.010)]
        perna = tubo("perna", cp, [0.056, 0.054, 0.052], [0.056, 0.054, 0.052], segs=12, linhas=[pelo, pelo])
        subdiv(perna, 1); aplicar(perna)
        m.add("corpo", perna, 0.010)
        if cfg.get("pulso"):
            rr = aro_tubo("pulso", cp, [0.056, 0.054, 0.052], [0.056, 0.054, 0.052], 1.35, ROW[cfg["pulso"]], hw=0.016, ht=0.006)
            m.add("corpo", rr, 0.004)
        pes = tubo("pe", [(x, 0.040, z) for z in (-0.020, 0.025, 0.075, 0.118, 0.140)],
                   [0.050, 0.060, 0.063, 0.056, 0.030], [0.034, 0.038, 0.037, 0.030, 0.018], segs=12,
                   linhas=[pe] * 4, ref=(0, 1, 0))
        subdiv(pes, 1); aplicar(pes)
        m.add("corpo", pes, 0.010)

    # --- cauda
    ladoc = -cfg.get("cauda_lado", -1)
    CAMINHO_CAUDA = [(x * ladoc, y, z) for x, y, z in CAUDA_BASE]
    cau = tubo("cauda", CAMINHO_CAUDA, RT, RT, segs=12, linhas=[pelo] * 6)
    subdiv(cau, 1); aplicar(cau)
    m.add("corpo", cau, 0.010)
    if cfg.get("estrias"):
        for f in (1.7, 2.6, 3.5, 4.4):
            rr = aro_tubo("estria", CAMINHO_CAUDA, RT, RT, f, ROW["marca"], hw=0.013, ht=0.004)
            m.add("corpo", rr, 0.0)

    # --- decalques do rosto e do tronco
    if cfg.get("barriga"):
        r = cfg.get("barriga_r", (32, 38))
        b = mancha("barriga", bvh_t, CT, 0, -2, r[0], r[1], 0, 0.004, ROW[cfg["barriga"]], nang=20, nr=4)
        m.add("corpo", b, 0.0)
    if cfg.get("focinho"):
        for lado in (1, -1):
            f = mancha("focinho", bvh_c, CH, 9.5 * lado, -23, 15, 11, -12 * lado, 0.004, ROW[cfg["focinho"]], nang=16, nr=3)
            m.add("corpo", f, 0.0)
        qx = mancha("queixo", bvh_c, CH, 0, -38, 12, 8, 0, 0.004, ROW[cfg["focinho"]], nang=14, nr=2)
        m.add("corpo", qx, 0.0)

    if cfg.get("blush"):
        for lado in (1, -1):
            bl = mancha("blush", bvh_c, CH, 46 * lado, -15, 8, 4.5, -8 * lado, 0.004, ROW["rosa"], nang=12, nr=2)
            m.add("corpo", bl, 0.0)

    # --- bigodes
    for lado in (1, -1):
        for ang in (13, 0, -13):
            p, n = radial(bvh_c, CH, 33 * lado, -17 + ang * 0.25, -0.002)
            d = Vector((lado * math.cos(math.radians(ang)), math.sin(math.radians(ang)) * 0.9, 0.18)).normalized()
            q1 = p + d * 0.08 + Vector((0, -0.006, 0))
            q2 = p + d * 0.16 + Vector((0, -0.022, -0.01))
            w = tubo("bigode", [tuple(p), tuple(q1), tuple(q2)], [0.0068, 0.0055, 0.0026], [0.0068, 0.0055, 0.0026],
                     segs=5, linhas=[ROW["bigode"]] * 2, tampa0=False)
            m.add("cabeca" if cfg.get("bigode_cabeca") else "corpo", w, 0.0)
    return inf


def rosto(m, inf, cfg, nariz=True, boca=True):
    bvh_c = inf["bvh_cab"]
    if nariz:
        p, n = radial(bvh_c, CH, 0, -14.5, 0.0)
        no = elips("nariz", p + n * 0.002, (0.027, 0.019, 0.015), ROW[cfg.get("nariz", "rosa")], n=n, seg=10, anel=7)
        m.add("corpo", no, 0.0)
    if boca:
        pretoR = ROW["preto"]
        for pts in (((0, -18), (0, -22.5)), ((0, -22.5), (-4.0, -26.5), (-9.5, -24.0)),
                    ((0, -22.5), (4.0, -26.5), (9.5, -24.0))):
            f = fita("boca", bvh_c, CH, list(pts), 1.25, 0.005, pretoR)
            m.add("corpo", f, 0.0)


def listras_cabeca(m, inf, linha):
    b = inf["bvh_cab"]
    for az, el0, el1, w in ((0, 33, 57, 4.0), (-11, 35, 53, 3.4), (11, 35, 53, 3.4)):
        f = fita("listra", b, CH, [(az, el0), (az * 1.2, (el0 + el1) / 2), (az * 1.5, el1)], [w, w, 0.6], 0.004, linha)
        m.add("corpo", f, 0.0)
    for lado in (1, -1):
        for el in (-6, 2):
            f = fita("listra", b, CH, [(50 * lado, el), (70 * lado, el + 4)], [3.2, 1.0], 0.004, linha)
            m.add("corpo", f, 0.0)


def coleira(m, inf, linha_c, linha_o):
    tor = inf["bvh_tor"]
    C = Vector((0, 0.447, 0.0))
    pts, nors = [], []
    for i in range(28):
        a = 2 * math.pi * i / 28
        p, n = radial_d(tor, C, (math.sin(a), 0, math.cos(a)), 0.002)
        pts.append(p); nors.append(n)
    c = anel_fechado("coleira", pts, nors, 0.020, 0.013, linha_c, seg=8)
    m.add("tronco", c, 0.006)
    p, n = radial(tor, C, 0, -8, 0.0)
    sino = elips("sino", p + n * 0.012 + Vector((0, -0.012, 0)), (0.030, 0.030, 0.028), linha_o, n=n, seg=12, anel=8)
    m.add("tronco", sino, 0.006)
    fe = elips("sino_fenda", p + n * 0.012 + Vector((0, -0.016, 0.024)), (0.016, 0.0035, 0.006), ROW["preto"], n=n, seg=8, anel=5)
    m.add("tronco", fe, 0.0)


# ---------------------------------------------------------------- boca (mandibula separada + cavidade)
def _topo_boca(az):
    """Elevação (graus) da borda de cima da mandibula: segue o 'w' da boca do gato."""
    a = abs(az)
    pts = ((0.0, -22.5), (4.0, -26.5), (9.5, -23.5), (16.0, -19.0), (30.0, -14.0))
    for (a0, e0), (a1, e1) in zip(pts, pts[1:]):
        if a <= a1:
            return lerp(e0, e1, (a - a0) / (a1 - a0))
    return pts[-1][1]


def boca_gato(m, inf, cfg, linha_jaw=None, abertura_cavidade=True, esp=0.016, extra_d=0.0):
    """Mandibula (queixo) como peça separada + cavidade escura e língua no rosto (escondidas com a boca fechada)."""
    bvh_c = inf["bvh_cab"]
    linha = ROW[linha_jaw or cfg.get("focinho") or cfg["pelo"]]
    A = 21.0

    def jaw(s, t):
        u = 2 * s - 1
        v = t
        az = u * A * (1 - 0.58 * v ** 1.5)
        top = _topo_boca(u * A)
        bot = -53.0 + 7.0 * u * u
        el = lerp(top, bot, v ** 0.92)
        bump = math.sqrt(max(0.0, 1 - u * u)) * (1 - 0.30 * v)
        d = 0.004 + 0.016 * bump
        d *= (1 - 0.55 * v ** 3)
        d += extra_d
        p, _ = radial(bvh_c, CH, az, el, d)
        return (p.x, p.y, p.z)
    jw = folha("mand_tmp", jaw, 16, 9, linha)
    bm = bmesh.new(); bm.from_mesh(jw.data); orientar(bm, CH); bm.to_mesh(jw.data); bm.free()
    md = mod(jw, "SOLIDIFY", thickness=esp, offset=-1.0, use_even_offset=True, use_rim=True)
    md.material_offset = ROW["bocaint"] - linha
    md.material_offset_rim = 0
    aplicar(jw)
    m.add("mandibula", jw, 0.007)
    if abertura_cavidade:
        for col, lin, ra, rb, el, extra in (("bocaint", "bocaint", 15.0, 7.4, -30.8, 0.0), ("lingua", "lingua", 8.0, 3.2, -34.0, 0.001)):
            c = mancha("cavidade", bvh_c, CH, 0, el, ra, rb, 0, 0.0065 + extra, ROW[lin], nang=20, nr=3)
            m.add("corpo", c, 0.0)


# ---------------------------------------------------------------- skins
def skin_classico(m):
    cfg = dict(pelo="pelo", luva="barriga", pe="barriga", barriga="barriga", focinho="barriga", estrias=True, blush=True,
               cauda_lado=1)
    inf = base_gato(m, cfg)
    rosto(m, inf, cfg)
    listras_cabeca(m, inf, ROW["marca"])
    # listras no tronco
    for lado in (1, -1):
        for el, w in ((18, 3.2), (-2, 3.4), (-22, 3.2)):
            f = fita("listra", inf["bvh_tor"], CT, [(52 * lado, el + 2), (80 * lado, el - 2), (104 * lado, el - 4)],
                     [w, w, 1.2], 0.004, ROW["marca"])
            m.add("corpo", f, 0.0)
    coleira(m, inf, ROW["vermelho"], ROW["ouro"])
    boca_gato(m, inf, cfg)
    m.olhos = [olho_cat(inf["bvh_cab"], 1, 1.08), olho_cat(inf["bvh_cab"], -1, 1.08)]
    # cofrinho de porquinho na mão (-X)
    h = Vector(inf["mao"][-1])
    c = Vector((h.x - 0.030, h.y + 0.085, 0.075))
    pr = ROW["porco"]
    corpo = elips("cofre", c, (0.092, 0.074, 0.078), pr, seg=16, anel=10)
    m.add("mao", corpo, 0.009)
    foc = elips("cofre_focinho", c + Vector((0, -0.004, 0.082)), (0.040, 0.033, 0.026), ROW["porco2"], seg=12, anel=8)
    m.add("mao", foc, 0.006)
    for dx in (-0.014, 0.014):
        nar = elips("cofre_narina", c + Vector((dx, -0.004, 0.106)), (0.005, 0.008, 0.004), ROW["preto"], seg=6, anel=4)
        m.add("mao", nar, 0.0)
    for dx in (-0.040, 0.040):
        ore = elips("cofre_orelha", c + Vector((dx, 0.066, 0.030)), (0.026, 0.030, 0.012), pr, n=(dx * 6, 0.5, 0.6), seg=8, anel=6)
        m.add("mao", ore, 0.006)
    ol = elips("cofre_olho", c + Vector((0.042, 0.024, 0.065)), (0.0075, 0.0095, 0.006), ROW["preto"], seg=6, anel=4)
    m.add("mao", ol, 0.0)
    ol = elips("cofre_olho", c + Vector((-0.042, 0.024, 0.065)), (0.0075, 0.0095, 0.006), ROW["preto"], seg=6, anel=4)
    m.add("mao", ol, 0.0)
    fe = fita("cofre_fenda", bvh_de(corpo), c, [(-24, 62), (24, 62)], 3.0, 0.004, ROW["preto"], nv=6)
    m.add("mao", fe, 0.0)
    return inf


def skin_ninja(m):
    cfg = dict(pelo="pelo", luva="pelo", pe="pelo", barriga=None, focinho=None, bigode_cabeca=False, pulso="pano")
    inf = base_gato(m, cfg)
    bvh_c = inf["bvh_cab"]
    # olhos amarelos de fenda, inclinados
    m.olhos = [olho_cat(bvh_c, 1, 1.06, iris="iris", fenda=True, tilt=0.35, el=-2),
               olho_cat(bvh_c, -1, 1.06, iris="iris", fenda=True, tilt=0.35, el=-2)]
    # máscara de pano (do nariz para baixo)
    def mascara(s, t):
        az = lerp(-64, 64, s)
        topo = -13.0 + 11.0 * (abs(az) / 64.0) ** 2
        el = lerp(topo, -50.0, t)
        p, _ = radial(bvh_c, CH, az, el, 0.012)
        return (p.x, p.y, p.z)
    mk = folha("mascara", mascara, 48, 20, ROW["pano"])
    bm = bmesh.new(); bm.from_mesh(mk.data); orientar(bm, CH)
    # abre um buraco na máscara para a mandibula (que abre e mostra a cavidade escura)
    ap_ = []
    for f in bm.faces:
        c = G(f.calc_center_median()) - CH
        az = math.degrees(math.atan2(c.x, c.z)); el = math.degrees(math.asin(c.y / c.length))
        if el < -22.0 and abs(az) < lerp(7.0, 15.5, min(1.0, (el + 50.0) / 28.0)):
            ap_.append(f)
    bmesh.ops.delete(bm, geom=ap_, context="FACES")
    bm.to_mesh(mk.data); bm.free()
    solidify(mk, 0.008, offset=1.0); aplicar(mk)
    m.add("cabeca", mk, 0.009)
    boca_gato(m, inf, cfg, linha_jaw="pano", extra_d=0.010)
    # bandana (faixa) em volta da testa, com placa de metal
    pts, nors = [], []
    for i in range(30):
        a = 2 * math.pi * i / 30
        d = Vector((math.sin(a) * math.cos(math.radians(17)), math.sin(math.radians(17)), math.cos(a) * math.cos(math.radians(17))))
        p, n = radial_d(bvh_c, CH, d, 0.008)
        pts.append(p); nors.append(n)
    fx = anel_fechado("faixa", pts, nors, 0.034, 0.014, ROW["faixa"], seg=8)
    m.add("cabeca", fx, 0.008)
    plc = fita("placa", bvh_c, CH, [(-13, 17), (13, 17)], [7.5, 7.5], 0.024, ROW["prata"], nv=4)
    m.add("cabeca", plc, 0.006)
    # rabos da faixa, voando para trás
    nodo = elips("no", hp((0.0, 0.69, -0.215)), (0.050, 0.045, 0.034), ROW["faixa"], n=(0, 0, -1), seg=10, anel=7)
    m.add("cabeca", nodo, 0.007)
    for lado, k in ((1, 1.0), (-1, 0.8)):
        cam = []
        for i in range(9):
            t = i / 8
            cam.append(hp((lado * (0.03 + 0.20 * t * k), 0.685 - 0.15 * t + 0.030 * math.sin(t * 7.0 + (0 if lado > 0 else 1.5)),
                           -0.225 - 0.20 * t)))
        rb = fita3d("rabo_faixa", cam, [0.040 - 0.013 * i / 8 for i in range(9)], (0, 1, 0), ROW["faixa"], 0.010)
        m.add("cabeca", rb, 0.007)
    # katana nas costas + tira atravessada no peito
    S = Vector((-0.17, 0.10, -0.185)); E = Vector((0.33, 0.70, -0.215))
    d = (E - S)
    ponto = lambda f: S + d * f
    ban = tubo("bainha", [tuple(ponto(f)) for f in (0.0, 0.25, 0.55, 0.78)], [0.030, 0.030, 0.030, 0.030],
               [0.022, 0.022, 0.022, 0.022], segs=10, linhas=[ROW["bainha"]] * 3, ref=(0, 0, 1))
    subdiv(ban, 1); aplicar(ban)
    m.add("tronco", ban, 0.008)
    cabo = tubo("cabo_katana", [tuple(ponto(f)) for f in (0.80, 0.86, 0.93, 1.0)], [0.025, 0.025, 0.025, 0.029],
                [0.020, 0.020, 0.020, 0.024], segs=10, linhas=[ROW["cabo"]] * 3, ref=(0, 0, 1))
    subdiv(cabo, 1); aplicar(cabo)
    m.add("tronco", cabo, 0.008)
    tsu = elips("tsuba", ponto(0.795), (0.054, 0.054, 0.014), ROW["ouro"], n=d, up=(0, 0, 1), seg=14, anel=6)
    m.add("tronco", tsu, 0.006)
    tira = fita("tira", inf["bvh_tor"], CT, [(58, 40), (22, 22), (-22, -8), (-60, -38)], 7.0, 0.006, ROW["couro"])
    m.add("tronco", tira, 0.0)
    # shuriken na mão (+X)
    h = Vector(inf["mao"][1])
    c = Vector((h.x + 0.045, h.y + 0.050, 0.065))
    pts = []
    for i in range(8):
        a = math.radians(45 + 45 * i)
        r = 0.118 if i % 2 == 0 else 0.040
        pts.append((c.x + r * math.cos(a), c.y + r * math.sin(a), c.z))
    sh = poligonos("shuriken", [pts], [ROW["prata"]])
    solidify(sh, 0.018); bevel(sh, 0.003); aplicar(sh)
    m.add("mao", sh, 0.006, plano=True)
    miolo = elips("shuriken_c", (c.x, c.y, c.z + 0.008), (0.014, 0.014, 0.012), ROW["preto"], seg=8, anel=5)
    m.add("mao", miolo, 0.0)
    return inf


def skin_mago(m):
    cfg = dict(pelo="pelo", luva="barriga", pe="barriga", barriga="barriga", focinho="barriga", estrias=False,
               bigode_cabeca=True)
    inf = base_gato(m, cfg)
    bvh_c = inf["bvh_cab"]
    rosto(m, inf, cfg)
    listras_cabeca(m, inf, ROW["marca"])
    m.olhos = [olho_cat(bvh_c, 1, 1.0), olho_cat(bvh_c, -1, 1.0)]
    # óculos redondos de ouro
    for lado in (1, -1):
        p, n = radial(bvh_c, CH, 32 * lado, -4, 0.0)
        n = (n * 0.6 + Vector((0, 0, 1)) * 0.4).normalized()
        a = toro("lente", p + n * 0.006, n, 0.068, 0.0085, ROW["ouro"], n_u=24, seg=6)
        m.add("cabeca", a, 0.004)
    pe, ne = radial(bvh_c, CH, 0, -4, 0.0)
    pt = tubo("ponte", [(-0.05, pe.y + 0.012, pe.z + 0.0), (0.0, pe.y + 0.026, pe.z + 0.01), (0.05, pe.y + 0.012, pe.z + 0.0)],
              [0.0075] * 3, [0.0075] * 3, segs=6, linhas=[ROW["ouro"]] * 2)
    m.add("cabeca", pt, 0.0)
    # bigode branco (acima da boca) e sobrancelhas; barba de ponta presa à mandibula
    for lado in (1, -1):
        cam = []
        for az, el, off in ((2.5, -17.5, 0.012), (8.0, -18.8, 0.016), (14.0, -18.0, 0.018), (20.0, -14.5, 0.014), (23.5, -9.5, 0.010)):
            p, n = radial(bvh_c, CH, az * lado, el, off)
            cam.append(tuple(p))
        bg = tubo("bigode_mago", cam, [0.026, 0.034, 0.032, 0.022, 0.008], [0.024, 0.030, 0.028, 0.020, 0.008], segs=10,
                  linhas=[ROW["branco"]] * 4, ref=(0, 1, 0))
        subdiv(bg, 1); aplicar(bg)
        m.add("cabeca", bg, 0.008)
        sob = fita("sobrancelha", bvh_c, CH, [(23 * lado, 11), (34 * lado, 15), (44 * lado, 9)], [3.2, 3.6, 1.8], 0.008, ROW["branco"])
        m.add("cabeca", sob, 0.0)
    boca_gato(m, inf, cfg)
    pb, nb = radial(bvh_c, CH, 0, -42, 0.012)
    cam = [tuple(pb + Vector((0, 0.010, -0.006))), tuple(pb + Vector((0, -0.035, 0.012))),
           tuple(pb + Vector((0, -0.078, 0.022))), tuple(pb + Vector((0, -0.125, 0.026)))]
    bb = tubo("barba", cam, [0.054, 0.052, 0.036, 0.010], [0.034, 0.034, 0.024, 0.008], segs=12, linhas=[ROW["branco"]] * 3,
              ref=(0, 0, 1))
    subdiv(bb, 1); aplicar(bb)
    m.add("mandibula", bb, 0.008)
    # chapéu pontudo (aba + cone torto + faixa + estrelas)
    cam = [hp(p) for p in ((0.0, 0.795, 0.0), (0.0, 0.845, 0.0), (0.0, 0.915, -0.008), (0.002, 0.975, -0.024),
                           (0.020, 1.020, -0.055), (0.058, 1.048, -0.090))]
    rr = [r * S_H for r in (0.150, 0.135, 0.106, 0.076, 0.046, 0.014)]
    cone = tubo("cone", cam, rr, rr, segs=16, linhas=[ROW["azul"]] * 5)
    subdiv(cone, 1); aplicar(cone)
    m.add("cabeca", cone, 0.011)
    bvh_h = bvh_de(cone)

    def aba(s, t):
        a = 2 * math.pi * s
        r = lerp(0.12, 1.0, t)
        x, z = 0.330 * r * math.sin(a), 0.315 * r * math.cos(a)
        y = hy(0.792) + 0.034 * (r ** 2) * (1 + 0.35 * math.cos(a * 2)) * 0.8 - 0.004
        return (x, y, z)
    ab = folha("aba", aba, 24, 3, ROW["azul"])
    bm = bmesh.new(); bm.from_mesh(ab.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(ab.data); bm.free()
    solidify(ab, 0.018); bevel(ab, 0.004); aplicar(ab)
    m.add("cabeca", ab, 0.011)
    pts, nors = [], []
    for i in range(24):
        a = 2 * math.pi * i / 24
        p, n = radial_d(bvh_h, Vector((0, hy(0.865), 0)), (math.sin(a), 0, math.cos(a)), 0.003)
        pts.append(p); nors.append(n)
    fx = anel_fechado("faixa_chapeu", pts, nors, 0.024, 0.012, ROW["ouro"], seg=6)
    m.add("cabeca", fx, 0.004)
    for az, el, R in ((-40, 22, 19), (55, 10, 16), (8, 34, 13), (-95, 0, 14), (115, 20, 15)):
        st = mancha("estrela", bvh_h, Vector((0, hy(0.935), 0)), az, el, R, R, 0, 0.004, ROW["ouro"], nang=10, nr=1,
                    forma=lambda u: 1.0 if int(round(u / (2 * math.pi) * 10)) % 2 == 0 else 0.46)
        m.add("cabeca", st, 0.0)
    # túnica azul com barra de ouro, faixa e estrelas
    ty = [0.118, 0.160, 0.230, 0.310, 0.385, 0.440, 0.480]
    trx = [0.215, 0.200, 0.180, 0.168, 0.148, 0.122, 0.096]
    trz = [0.185, 0.172, 0.157, 0.147, 0.128, 0.106, 0.086]
    tun = tubo("tunica", [(0, y, 0.0) for y in ty], trx, trz, segs=22, linhas=[ROW["azul"]] * 6)
    subdiv(tun, 1); aplicar(tun)
    m.add("tronco", tun, 0.012)
    bvh_u = bvh_de(tun)
    for y, r in ((0.128, 0.0), ):
        pts, nors = [], []
        for i in range(30):
            a = 2 * math.pi * i / 30
            p, n = radial_d(bvh_u, Vector((0, 0.15, 0)), (math.sin(a), 0.0, math.cos(a)), 0.002)
            pts.append(p); nors.append(n)
        bar = anel_fechado("barra", pts, nors, 0.016, 0.009, ROW["ouro"], seg=6)
        m.add("tronco", bar, 0.0)
    pts, nors = [], []
    for i in range(28):
        a = 2 * math.pi * i / 28
        p, n = radial_d(bvh_u, Vector((0, 0.30, 0)), (math.sin(a), 0.0, math.cos(a)), 0.003)
        pts.append(p); nors.append(n)
    fx = anel_fechado("cinto", pts, nors, 0.024, 0.010, ROW["azul2"], seg=6)
    m.add("tronco", fx, 0.006)
    fiv = elips("fivela", (0, 0.30, 0.172), (0.034, 0.030, 0.012), ROW["ouro"], seg=10, anel=7)
    m.add("tronco", fiv, 0.006)
    for az, el, R in ((-30, 22, 17), (28, 38, 14), (-62, -2, 14), (62, 16, 15)):
        st = mancha("estrela", bvh_u, Vector((0, 0.34, 0)), az, el, R, R, 0, 0.004, ROW["ouro"], nang=10, nr=1,
                    forma=lambda u: 1.0 if int(round(u / (2 * math.pi) * 10)) % 2 == 0 else 0.46)
        m.add("tronco", st, 0.0)
    # cajado com orbe, na mão (+X)
    h = Vector(inf["mao"][1])
    topo = Vector((h.x + 0.012, 0.875, h.z + 0.0))
    caj = tubo("cajado", [(h.x + 0.004, 0.0, h.z), (h.x + 0.004, 0.28, h.z), (h.x + 0.008, 0.58, h.z), tuple(topo)],
               [0.017, 0.017, 0.017, 0.020], [0.017, 0.017, 0.017, 0.020], segs=10, linhas=[ROW["madeira"]] * 3)
    subdiv(caj, 1); aplicar(caj)
    m.add("mao", caj, 0.008)
    arg = toro("garra", (topo.x, 0.885, topo.z), (0, 1, 0), 0.034, 0.0095, ROW["ouro"], up=(1, 0, 0), n_u=18, seg=6)
    m.add("mao", arg, 0.0)
    orb = elips("orbe", (topo.x, 0.940, topo.z), (0.050, 0.050, 0.050), ROW["orbe"], seg=14, anel=10)
    m.add("mao", orb, 0.008)
    return inf


def skin_sorte(m):
    cfg = dict(pelo="pelo", luva="pelo", pe="pelo", barriga="barriga", focinho="barriga", estrias=False, blush=True)
    inf = base_gato(m, cfg)
    bvh_c = inf["bvh_cab"]
    rosto(m, inf, cfg)
    # manchas de gato da sorte (laranja e cinza-escuro)
    m.add("corpo", mancha("mancha", bvh_c, CH, -38, 30, 34, 24, -30, 0.004, ROW["laranja"], nang=20, nr=4), 0.0)
    m.add("corpo", mancha("mancha", bvh_c, CH, 46, 38, 26, 17, 25, 0.004, ROW["mancha"], nang=20, nr=4), 0.0)
    m.add("corpo", mancha("mancha", inf["bvh_tor"], CT, 100, 14, 34, 28, 0, 0.004, ROW["laranja"], nang=20, nr=4), 0.0)
    m.add("corpo", mancha("mancha", inf["bvh_tor"], CT, -120, 14, 40, 26, 0, 0.004, ROW["mancha"], nang=20, nr=4), 0.0)
    m.olhos = [olho_cat(bvh_c, 1, 1.08), olho_cat(bvh_c, -1, 1.08)]
    coleira(m, inf, ROW["vermelho"], ROW["ouro"])
    boca_gato(m, inf, cfg)
    # moeda dourada na testa
    p, n = radial(bvh_c, CH, 0, 38, 0.0)
    moeda = elips("moeda_testa", p + n * 0.003, (0.040, 0.040, 0.012), ROW["ouro"], n=n, seg=14, anel=6)
    m.add("cabeca", moeda, 0.005)
    mi = elips("moeda_testa2", p + n * 0.011, (0.020, 0.020, 0.004), ROW["ouro2"], n=n, seg=12, anel=5)
    m.add("cabeca", mi, 0.0)
    # koban (moeda oval grande) na mão (+X)
    h = Vector(inf["mao"][1])
    c = Vector((h.x + 0.030, h.y + 0.070, 0.070))
    kb = elips("koban", c, (0.086, 0.118, 0.026), ROW["ouro"], seg=18, anel=10)
    m.add("mao", kb, 0.008)
    kb2 = elips("koban_in", c + Vector((0, 0, 0.012)), (0.058, 0.088, 0.016), ROW["ouro2"], seg=16, anel=8)
    m.add("mao", kb2, 0.0)
    for dy in (-0.05, -0.012, 0.026, 0.064):
        barra = elips("koban_barra", c + Vector((0, dy, 0.026)), (0.030, 0.0065, 0.006), ROW["ouro"], seg=8, anel=5)
        m.add("mao", barra, 0.0)
    return inf


def skin_pirata(m):
    cfg = dict(pelo="pelo", luva="barriga", pe="barriga", barriga="barriga", barriga_r=(22, 34), focinho="barriga",
               estrias=False)
    inf = base_gato(m, cfg)
    bvh_c = inf["bvh_cab"]
    rosto(m, inf, cfg)
    boca_gato(m, inf, cfg)
    m.olhos = [olho_cat(bvh_c, 1, 1.08), olho_cat(bvh_c, -1, 1.08)]
    # cicatriz no olho (-X)
    for pts in (((-32, 12), (-32, -14)),):
        m.add("corpo", fita("cicatriz", bvh_c, CH, list(pts), 0.9, 0.004, ROW["barriga"]), 0.0)
    for el in (6, -2, -9):
        m.add("corpo", fita("cicatriz", bvh_c, CH, [(-37, el + 1.5), (-27, el - 1.5)], 0.7, 0.004, ROW["barriga"]), 0.0)
    # tapa-olho (+X) com tira
    p, n = radial(bvh_c, CH, 32, -4, 0.0)
    n = (n * 0.6 + Vector((0, 0, 1)) * 0.4).normalized()
    tp = elips("tapa", p + n * 0.020, (0.068, 0.072, 0.026), ROW["preto"], n=n, seg=20, anel=10)
    m.add("cabeca", tp, 0.007)
    m.add("cabeca", fita("tira", bvh_c, CH, [(36, 0), (14, 20), (-30, 24), (-70, 14), (-100, 6)], 2.2, 0.010, ROW["preto"], nv=24), 0.0)
    # bandana vermelha (casquete) + nó e pontas atrás
    cp = casquete("bandana", bvh_c, CH, lambda th: 66.0 - 8.0 * math.cos(th), 0.013, ROW["bandana"], nang=28, nr=6)
    solidify(cp, 0.010, offset=1.0); aplicar(cp)
    m.add("cabeca", cp, 0.009)
    nodo = elips("no", hp((0.0, 0.66, -0.215)), (0.046, 0.040, 0.034), ROW["bandana"], n=(0, 0, -1), seg=10, anel=7)
    m.add("cabeca", nodo, 0.007)
    for lado in (1, -1):
        cam = [hp((lado * (0.02 + 0.075 * i / 7), 0.655 - 0.17 * i / 7 + 0.018 * math.sin(i * 0.9), -0.225 - 0.060 * i / 7))
               for i in range(8)]
        rb = fita3d("ponta", cam, [0.032 - 0.010 * i / 7 for i in range(8)], (0, 0, 1), ROW["bandana"], 0.010)
        m.add("cabeca", rb, 0.007)
    for az, el, R in ((20, 50, 6), (-25, 55, 6), (60, 40, 5.5), (-70, 35, 5.5), (0, 72, 5.5), (120, 45, 6), (-120, 45, 6)):
        m.add("cabeca", mancha("bolinha", bvh_c, CH, az, el, R, R, 0, 0.027, ROW["branco"], nang=8, nr=1), 0.0)
    # brinco de argola dourado (orelha -X)
    br = toro("brinco", hp((-0.232, 0.790, -0.012)), (0, 0, 1), 0.034, 0.0095, ROW["ouro"], n_u=16, seg=6)
    m.add("cabeca", br, 0.004)
    # cinto com fivela dourada
    tor = inf["bvh_tor"]
    pts, nors = [], []
    for i in range(28):
        a = 2 * math.pi * i / 28
        p, n = radial_d(tor, Vector((0, 0.255, 0)), (math.sin(a), 0.0, math.cos(a)), 0.003)
        pts.append(p); nors.append(n)
    cin = anel_fechado("cinto", pts, nors, 0.024, 0.011, ROW["couro"], seg=6)
    m.add("tronco", cin, 0.007)
    fiv = elips("fivela", (0, 0.255, 0.168), (0.036, 0.032, 0.012), ROW["ouro"], seg=10, anel=7)
    m.add("tronco", fiv, 0.006)
    # sabre curvo na mão (+X)
    h = Vector(inf["mao"][1])
    base_y = h.y + 0.050

    def lamina(s, t):
        yy = base_y + 0.040 + 0.43 * t
        xx = h.x + 0.020 + 0.20 * t * t
        ang = math.atan2(0.43, 0.40 * t)  # tangente
        tx, ty = 0.40 * t, 0.43
        L = math.hypot(tx, ty)
        nx, ny = ty / L, -tx / L  # normal (para fora, +x)
        w = 0.036 * (1 - 0.55 * t) if t < 0.92 else 0.036 * (1 - 0.55 * t) * (1 - t) / 0.08
        off = (s - 0.35) * 2 * w
        return (xx + nx * off, yy + ny * off, h.z + 0.012)
    lam = folha("lamina", lamina, 2, 14, ROW["prata"])
    solidify(lam, 0.016); bevel(lam, 0.002); aplicar(lam)
    m.add("mao", lam, 0.006)
    cab = tubo("punho", [(h.x + 0.002, base_y - 0.075, h.z + 0.012), (h.x + 0.004, base_y - 0.02, h.z + 0.012),
                         (h.x + 0.012, base_y + 0.035, h.z + 0.012)], [0.020, 0.020, 0.020], [0.020, 0.020, 0.020],
               segs=8, linhas=[ROW["madeira"]] * 2)
    subdiv(cab, 1); aplicar(cab)
    m.add("mao", cab, 0.006)
    gd = elips("guarda", (h.x + 0.018, base_y + 0.040, h.z + 0.012), (0.050, 0.012, 0.030), ROW["ouro"], seg=12, anel=6)
    m.add("mao", gd, 0.005)
    pm = elips("pomo", (h.x + 0.0, base_y - 0.078, h.z + 0.012), (0.020, 0.020, 0.020), ROW["ouro"], seg=10, anel=7)
    m.add("mao", pm, 0.004)
    return inf


SKINS = {"classico": skin_classico, "ninja": skin_ninja, "mago": skin_mago, "sorte": skin_sorte,
         "pirata": skin_pirata}

NOS = {"corpo": "gato_corpo", "cabeca": "acessorio_cabeca", "mao": "acessorio_mao", "tronco": "acessorio_corpo",
       "mandibula": "mandibula"}


# ---------------------------------------------------------------- montagem e exportação
def montar(skin, saida_glb, verbose=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    definir_paleta(paleta_skin(skin))
    m = Montagem()
    SKINS[skin](m)
    partes = m.partes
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
        for g, lista in partes.items():
            for ob, t in lista:
                print("  parte", g, ob.name, sum(len(q.vertices) - 2 for q in ob.data.polygons))
            print("  contorno", g, sum(sum(len(q.vertices) - 2 for q in h.data.polygons) for h in contornos[g]))
    if verbose:
        print("bbox", tuple(mn), tuple(mx), "escala", esc)

    def xf(ob):
        for v in ob.data.vertices:
            v.co = V((G(v.co) + off) * esc)

    for ob in todos:
        xf(ob)
    olhos = []
    for ob, p in m.olhos:
        xf(ob)
        olhos.append(ob)

    nos = {}
    for g, lista in partes.items():
        if not lista:
            continue
        nos[NOS[g]] = juntar(NOS[g], [o for o, _ in lista])
        if contornos[g]:
            nome = "contorno_" + ("corpo" if g == "corpo" else NOS[g])
            nos[nome] = juntar(nome, contornos[g])
    if "mandibula" in nos:
        hb = V((m.hinge + off) * esc)
        for nome in ("mandibula", "contorno_mandibula"):
            for v in nos[nome].data.vertices:
                v.co -= hb
        nos["mandibula"].location = hb
        nos["contorno_mandibula"].parent = nos["mandibula"]
    for ob in olhos:
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[ob.name] = ob

    tex = AQUI / f"gato_{skin}_rampa.png"
    gerar_textura(tex)
    img = bpy.data.images.load(str(tex)); img.colorspace_settings.name = "sRGB"; img.pack()

    def mat_unlit(nome, textura=None, cor=(0, 0, 0, 1)):
        mt = bpy.data.materials.new(nome); mt.use_nodes = True
        nt = mt.node_tree; nt.nodes.clear()
        bg = nt.nodes.new("ShaderNodeBackground")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        if textura:
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = textura; t.interpolation = "Closest"
            t.extension = "EXTEND"
            nt.links.new(t.outputs["Color"], bg.inputs["Color"])
        else:
            bg.inputs["Color"].default_value = cor
        nt.links.new(bg.outputs[0], out.inputs["Surface"])
        mt.use_backface_culling = True
        return mt

    m_toon = mat_unlit("toon_cel", img)
    m_preto = mat_unlit("contorno_preto", None, (0.0, 0.0, 0.0, 1.0))
    for nome, ob in nos.items():
        idx = [f.material_index for f in ob.data.polygons]
        ob.data.materials.clear()
        if nome.startswith("olho"):
            ob.data.materials.append(m_preto)
            ob.data.materials.append(m_toon)
        elif nome.startswith("contorno"):
            ob.data.materials.append(m_preto)
        else:
            ob.data.materials.append(m_toon)
        for f, i in zip(ob.data.polygons, idx):
            f.material_index = i if nome.startswith("olho") else 0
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


def verificar(glb):
    d = pathlib.Path(glb).read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + n])
    tris = 0
    mn = [1e9] * 3; mx = [-1e9] * 3
    for nd in j["nodes"]:
        t = nd.get("translation", [0, 0, 0])
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            tris += j["accessors"][p["indices"]]["count"] // 3
            a = j["accessors"][p["attributes"]["POSITION"]]
            for i in range(3):
                mn[i] = min(mn[i], a["min"][i] + t[i]); mx[i] = max(mx[i], a["max"][i] + t[i])
    return {
        "kb": round(len(d) / 1024, 1), "tris": tris,
        "unlit": all("KHR_materials_unlit" in mt.get("extensions", {}) for mt in j["materials"]),
        "materiais": [mt["name"] for mt in j["materials"]],
        "cull": all(not mt.get("doubleSided", False) for mt in j["materials"]),
        "nos": [nd["name"] for nd in j["nodes"]],
        "bbox_min": [round(v, 3) for v in mn], "bbox_max": [round(v, 3) for v in mx],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", default="/tmp/toon_gato")
    ap.add_argument("--skin", choices=list(SKINS))
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    d = pathlib.Path(a.saida)
    d.mkdir(parents=True, exist_ok=True)
    for skin in ([a.skin] if a.skin else list(SKINS)):
        arq = d / f"gato_{skin}.glb"
        montar(skin, arq, a.verbose)
        v = verificar(arq)
        print(skin, v["tris"], "tris", v["kb"], "KB", "unlit" if v["unlit"] else "SEM-UNLIT", "cull" if v["cull"] else "",
              v["bbox_min"], v["bbox_max"])
        if a.verbose:
            print(json.dumps(v, ensure_ascii=False))


if __name__ == "__main__":
    main()
