#!/usr/bin/env python3
"""Unicórnio chibi em 3D toon (cartoon 3D com contorno), 5 skins, por script (Blender como módulo `bpy`).

Uso:  /tmp/bvenv/bin/python unicornio.py -o DIR [--skin ID] [-v]     -> DIR/unicornio_<skin>.glb

Mesma técnica do Psicopato (veja LEIAME.md): tubos com anéis + subdivisão, cel shading baked por UV (rampa 256x256,
32 linhas de paleta, amostragem NEAREST), contorno por casco invertido (um nó `contorno_*` por grupo), materiais unlit.

Nós: unicornio_corpo (corpo + cabeça + orelhas + focinho + braços + pernas + cauda + crina + chifre, partes separadas
do tronco por pequenos vãos), acess_cabeca / acess_mao / acess_corpo (acessórios por parte que os carrega),
olho_e (+X) / olho_d (origem no centro), contorno_<grupo>.
"""
import argparse
import colorsys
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

# ---------------------------------------------------------------- rampa / paleta
NLIN = 32
TEX_W, TEX_H = 256, 256
LINHA_PX = TEX_H // NLIN
CORTES = (112, 160, 240)  # fundo < 112 <= sombra < 160 <= base < 240 <= brilho
LUZ = Vector((-0.30, 0.80, 0.50)).normalized()


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(r, g, b):
    return "%02X%02X%02X" % (round(max(0, min(1, r)) * 255), round(max(0, min(1, g)) * 255), round(max(0, min(1, b)) * 255))


def rp(base, sombra=None, funda=None, brilho=None, hl=True):
    """Linha de paleta (base, sombra, funda, brilho). Sombras derivadas (frias, mais saturadas) se não dadas."""
    r, g, b = (x / 255 for x in hexrgb(base))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    def der(dv, ds, mix, smin):
        dh = (0.72 - h + 0.5) % 1.0 - 0.5  # caminho mais curto até o azul-violeta
        hh = (h + dh * mix) % 1.0
        ss = min(1.0, max(smin, s * ds))
        return _hex(*colorsys.hsv_to_rgb(hh, ss, v * dv))

    sombra = sombra or der(0.80, 1.10, 0.12, 0.10 if s < 0.25 else 0.0)
    funda = funda or der(0.60, 1.25, 0.22, 0.18 if s < 0.25 else 0.0)
    if brilho is None and hl:
        brilho = _hex(*(c + (1 - c) * 0.38 for c in (r, g, b)))
    return (base, sombra, funda, brilho)


def plano(c):
    return (c, c, c, c)


PAL = {}
ROW = {}


def usar_paleta(pal):
    global PAL, ROW
    assert len(pal) <= NLIN, len(pal)
    PAL = pal
    ROW = {n: i for i, n in enumerate(pal)}


def R(nome):
    return ROW[nome]


def gerar_textura(caminho):
    img = Image.new("RGB", (TEX_W, TEX_H), (255, 0, 255))
    px = img.load()
    for nome, (base, sombra, funda, brilho) in PAL.items():
        r = ROW[nome]
        cores = (hexrgb(funda), hexrgb(sombra), hexrgb(base), hexrgb(brilho or base))
        for x in range(TEX_W):
            faixa = sum(x >= c for c in CORTES)
            for y in range(LINHA_PX):
                px[x, TEX_H - 1 - (r * LINHA_PX + y)] = cores[faixa]
    img.save(caminho)


# ---------------------------------------------------------------- geometria (helpers do psicopato, copiados)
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
    Pp = [Vector(p) for p in caminho]
    aneis = []
    for i in range(n):
        T = (Pp[min(i + 1, n - 1)] - Pp[max(i - 1, 0)]).normalized()
        u = T.cross(Vector(ref))
        if u.length < 1e-4:
            u = T.cross(Vector((0, 1, 0)))
        u.normalize()
        v = T.cross(u).normalized()
        anel = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            anel.append(bm.verts.new(V(Pp[i] + u * (rx[i] * math.cos(a)) + v * (rz[i] * math.sin(a)))))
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


def ntris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def casco(ob, esp, nome):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * esp
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = 0
    nt = len(bm.faces)
    h = objeto(nome, bm)
    ratio = 1.0 if ntris(ob) < 70 else (0.6 if ntris(ob) < 220 else 0.32)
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


# ---------------------------------------------------------------- peças parametrizadas
def bez(p0, p1, p2, p3, n):
    pts = []
    for i in range(n):
        t = i / (n - 1); u = 1 - t
        pts.append(tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d
                         for a, b, c, d in zip(p0, p1, p2, p3)))
    return pts


def mecha(nome, ctl, rmax, linha, estilo="fofo", n=7, segs=8, achat=0.62):
    """Mecha de crina/cauda: tubo achatado que incha e afina até a ponta."""
    pts = bez(*ctl, n)
    rx, rz = [], []
    for i in range(n):
        t = i / (n - 1)
        if estilo == "fofo":
            r = rmax * (0.55 + 0.45 * math.sin(min(1.0, t * 1.7) * math.pi / 2)) * (1 - t ** 2.2) + 0.004
        else:  # espinhosa
            r = rmax * (1 - t) ** 0.85 + 0.003
        rx.append(r); rz.append(r * achat)
    return tubo(nome, pts, rx, rz, segs=segs, linhas=[linha] * (n - 1))


def elipsoide(nome, c, r, linha, segs=10, aneis=7, eixos=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=aneis, radius=1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ex, ey, ez = eixos or (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    c = Vector(c)
    for v in bm.verts:
        q = c + ex * (v.co.x * r[0]) + ey * (v.co.y * r[1]) + ez * (v.co.z * r[2])
        v.co = V(q)
    for f in bm.faces:
        f.material_index = linha
    return objeto(nome, bm)


def toro(nome, c, ex, ey, Rr, r, linha, nseg=26, nlado=8, rzf=1.0):
    c, ex, ey = Vector(c), Vector(ex).normalized(), Vector(ey).normalized()
    en = ex.cross(ey)
    bm = bmesh.new()
    an = []
    for i in range(nseg):
        a = 2 * math.pi * i / nseg
        rad = ex * math.cos(a) + ey * math.sin(a)
        cen = c + rad * Rr
        an.append([bm.verts.new(V(cen + rad * (r * math.cos(b)) + en * (r * rzf * math.sin(b)))) for b in
                   (2 * math.pi * k / nlado for k in range(nlado))])
    for i in range(nseg):
        for k in range(nlado):
            f = bm.faces.new((an[i][k], an[i][(k + 1) % nlado], an[(i + 1) % nseg][(k + 1) % nlado],
                              an[(i + 1) % nseg][k]))
            f.material_index = linha
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


def estrela(nome, c, ex, ey, ro, ri, n, esp, linha):
    c, ex, ey = Vector(c), Vector(ex).normalized(), Vector(ey).normalized()
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + i * math.pi / n
        r = ro if i % 2 == 0 else ri
        pts.append(c + ex * (r * math.cos(a)) + ey * (r * math.sin(a)))
    polis = [[c, pts[i], pts[(i + 1) % (2 * n)]] for i in range(2 * n)]
    ob = poligonos(nome, polis, [linha] * len(polis))
    solidify(ob, esp); bevel(ob, esp * 0.35); aplicar(ob)
    return ob


def moeda(nome, c, eixo, r, esp, linha_face, linha_borda):
    c = Vector(c); eixo = Vector(eixo).normalized()
    cam = [c - eixo * esp * 0.5, c - eixo * esp * 0.3, c + eixo * esp * 0.3, c + eixo * esp * 0.5]
    ob = tubo(nome, [tuple(p) for p in cam], [r * 0.8, r, r, r * 0.8], [r * 0.8, r, r, r * 0.8], segs=18,
              linhas=[linha_face, linha_borda, linha_face])
    subdiv(ob, 1); aplicar(ob)
    return ob


def decalque(nome, bvh, contorno, linha, folga=0.004, centro=None):
    """Decalque sobre a superfície: contorno = lista de (x,y) em ordem anti-horária (vista de frente)."""
    cx, cy = centro or (sum(p[0] for p in contorno) / len(contorno), sum(p[1] for p in contorno) / len(contorno))
    bm = bmesh.new()

    def pv(x, y):
        p, _ = projetar(bvh, x, y, folga)
        return bm.verts.new(V(p))
    c = pv(cx, cy)
    n = len(contorno)
    r1 = [pv(lerp(cx, x, 0.5), lerp(cy, y, 0.5)) for x, y in contorno]
    r2 = [pv(x, y) for x, y in contorno]
    for i in range(n):
        j = (i + 1) % n
        for fv in ((c, r1[i], r1[j]), (r1[i], r2[i], r2[j], r1[j])):
            try:
                f = bm.faces.new(fv); f.material_index = linha
            except ValueError:
                pass
    return objeto(nome, bm)


def trilha(nome, bvh, pts, esp, linha, folga=0.004):
    """Traço (boca, sobrancelha) projetado: polilinha 2D (x,y) com espessura."""
    bm = bmesh.new()
    L, Rr = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        w = esp * 0.5 * (1.0 if i not in (0, len(pts) - 1) else 0.6)
        pl, _ = projetar(bvh, x + nx * w, y + ny * w, folga)
        pr, _ = projetar(bvh, x - nx * w, y - ny * w, folga)
        L.append(bm.verts.new(V(pl))); Rr.append(bm.verts.new(V(pr)))
    for i in range(len(pts) - 1):
        f = bm.faces.new((L[i], Rr[i], Rr[i + 1], L[i + 1])); f.material_index = linha
    return objeto(nome, bm)


def elipse2d(cx, cy, rx, ry, n=14, rot=0.0):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return out


def coracao2d(cx, cy, s, n=20):
    out = []
    for i in range(n):
        t = -2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((cx + x * s / 17, cy + y * s / 17))
    return out


def estrela2d(cx, cy, ro, ri, n=4, rot=0.0):
    out = []
    for i in range(2 * n):
        a = math.pi / 2 + rot + i * math.pi / n
        r = ro if i % 2 == 0 else ri
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def chifre(nome, base, altura, r0, linhas, desloca=2, segs=24, aneis=20, inclina=0.035):
    """Chifre em espiral: cone com 2 sulcos helicoidais. Cada anel gira `desloca` segmentos, então as faixas de cor
    (por face) seguem a hélice exatamente, sem degraus."""
    bm = bmesh.new()
    an = []
    for i in range(aneis):
        t = i / (aneis - 1)
        rr = r0 * (1 - t) ** 0.95 * (1.0 + 0.18 * max(0.0, 1 - t * 6)) + 0.0015
        cen = Vector(base) + Vector((0, altura * t, inclina * t * t))
        anel = []
        for k in range(segs):
            a = 2 * math.pi * (k + desloca * i) / segs
            rid = 1 + 0.22 * math.cos(4 * math.pi * k / segs) * (1 - t * 0.4)
            anel.append(bm.verts.new(V(cen + Vector((math.cos(a), 0, math.sin(a))) * (rr * rid))))
        an.append(anel)
    for i in range(aneis - 1):
        for k in range(segs):
            f = bm.faces.new((an[i][k], an[i][(k + 1) % segs], an[i + 1][(k + 1) % segs], an[i + 1][k]))
            f.material_index = linhas[0] if math.cos(4 * math.pi * (k + 0.5) / segs) > 0.0 else linhas[1]
    f = bm.faces.new(an[0][::-1]); f.material_index = linhas[1]
    f = bm.faces.new(an[-1]); f.material_index = linhas[0]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


# ---------------------------------------------------------------- skins
def _pal_comum(corpo, claro, casco, orelha, rubor, olho, chifre_a, chifre_b, crina, extra, pupila=None):
    p = {}
    p["corpo"] = corpo; p["claro"] = claro; p["casco"] = casco; p["orelha"] = orelha; p["rubor"] = rubor
    p["olho"] = olho; p["pupila"] = pupila or olho; p["branco"] = plano("FFFFFF"); p["preto"] = plano("17121F")
    p["nariz"] = rp("5A3A5E", hl=False)
    p["boca_int"] = rp("4A1632", "3A0F27", "26091A", None, hl=False)
    p["lingua"] = rp("FF7FA0", "E8567F", "B8335C", "FFB0C6")
    p["chifre_a"] = chifre_a; p["chifre_b"] = chifre_b
    for i, c in enumerate(crina):
        p["c%d" % (i + 1)] = c
    p.update(extra)
    return p


SKINS = {}

SKINS["classico"] = dict(
    pal=_pal_comum(
        corpo=rp("FBF8FF", "DDD7F3", "B9B0DE", None),
        claro=rp("FFEAF3", "F4CBDF", "DBA6C6", None),
        casco=rp("C9A9F2", hl=True),
        orelha=rp("FF9EC4", hl=False),
        rubor=rp("FF8DB5", hl=False),
        olho=plano("2A1B4D"),
        chifre_a=rp("FFD65C", "EAA92C", "BC7D16", "FFF0A8"),
        chifre_b=rp("FFD3E8", "F3A5CB", "CC78A6", None),
        crina=[rp("FF5C8A", hl=False), rp("FF9A3C", hl=False), rp("FFD93C", hl=False), rp("5CD68A", hl=False),
               rp("4FB3FF", hl=False), rp("A77BFF", hl=False)],
        extra=dict(ouro=rp("FFD34D", "E3A21E", "B27412", "FFF2A8"), ouro2=rp("FFEC8E", "F0BC3A", "C58A1E", None),
                   rosa=rp("FF5C9A", hl=True))),
    crina=["c1", "c2", "c3", "c4", "c5", "c6"], cauda=["c1", "c2", "c3", "c4", "c5", "c6"],
    estilo="fofo", pupila=False, marca="coracao")

SKINS["sombrio"] = dict(
    pal=_pal_comum(
        corpo=rp("7660B0", "54448A", "392D62", "9A86D4"),
        claro=rp("A592D2", "7E6CB2", "594A8C", None),
        casco=rp("241A3A", "181028", "0E0A18", "3E3260"),
        orelha=rp("C04AAA", hl=False),
        rubor=rp("8C3FA8", hl=False),
        olho=plano("FF55DA"), pupila=plano("1A0B24"),
        chifre_a=rp("DFE2F2", "ABB0CE", "7B81A6", "FFFFFF"),
        chifre_b=rp("5E3F9A", "432A72", "2E1B4D", None),
        crina=[rp("A453FF", hl=True), rp("E23CC2", hl=False), rp("2FD9C6", hl=False), rp("2D2148", hl=True),
               rp("6B3FC8", hl=True)],
        extra=dict(asa=rp("7C2EA2", "571F75", "3B1452", "A650CC"), osso=rp("2A1F47", hl=True),
                   fantasma=rp("F4EEFF", "CBC1EA", "9D91C9", None), brilho=rp("D14BFF", "B02FE0", "7C1FA3", None))),
    crina=["c1", "c3", "c2", "c4", "c5"], cauda=["c1", "c3", "c2", "c4", "c5"],
    estilo="espinho", pupila=True, bravo=True)

SKINS["princesa"] = dict(
    pal=_pal_comum(
        corpo=rp("FFCFE1", "F3A2C1", "D2769B", "FFE8F0"),
        claro=rp("FFEEF4", "F9CADC", "DFA1BE", None),
        casco=rp("F59DC1", hl=True),
        orelha=rp("FF84B4", hl=False),
        rubor=rp("FF7AA6", hl=False),
        olho=plano("4B2A72"),
        chifre_a=rp("FFD65C", "EAA92C", "BC7D16", "FFF0A8"),
        chifre_b=rp("FFF0F6", "F5C6DA", "D99CBA", None),
        crina=[rp("FF4F9E", hl=True), rp("B98BFF", hl=True), rp("FF92C6", hl=True),
               rp("8E6CFF", hl=True), rp("FFC98A", hl=True)],
        extra=dict(ouro=rp("FFD34D", "E3A21E", "B27412", "FFF2A8"), ouro2=rp("FFEC8E", "F0BC3A", "C58A1E", None),
                   gema=rp("FF4F86", "D12E64", "9E1B48", "FFA3BF"), gema2=rp("7FD6FF", "4FA9E0", "2F7DB0", "D4F2FF"),
                   tecido=rp("FF3E86", "C4245F", "8E1744", "FF86B6"))),
    crina=["c1", "c2", "c3", "c4", "c5", "c2"], cauda=["c1", "c2", "c3", "c4", "c5"],
    estilo="fofo", pupila=False, cilios=True)

SKINS["cosmico"] = dict(
    pal=_pal_comum(
        corpo=rp("4153BE", "2D3B92", "1D2766", "6579E6"),
        claro=rp("6D7FE0", "5163BC", "3A4A92", None),
        casco=rp("15194A", "0F1233", "0A0C22", "2F3874"),
        orelha=rp("B25FE4", hl=False),
        rubor=rp("FF70D2", hl=False),
        olho=plano("0B0F2E"),
        chifre_a=rp("86F2FF", "3EC6DE", "2594AA", "DAFDFF"),
        chifre_b=rp("C8A0FF", "9B6CE2", "6E46B0", None),
        crina=[rp("1FE3D2", hl=True), rp("B25CFF", hl=True), rp("FF5CC8", hl=True), rp("4FA6FF", hl=True),
               rp("70FFD9", hl=True)],
        extra=dict(estrela=rp("FFE85A", "F2B91E", "C28A10", "FFFBC4"),
                   planeta=rp("FF8D5E", "D9603A", "A8402A", "FFBA9C"),
                   anel=rp("FFE56F", "E7B431", "B58220", "FFF7B8"),
                   lua=rp("FFF0A0", "F2C94A", "C79A25", "FFFFFF"))),
    crina=["c1", "c2", "c3", "c4", "c5", "c2"], cauda=["c1", "c2", "c3", "c4", "c5"],
    estilo="fofo", pupila=False, estrelas=True)

SKINS["dourado"] = dict(
    pal=_pal_comum(
        corpo=rp("FFD23F", "E8A724", "B97A14", "FFE98E"),
        claro=rp("FFF0AA", "F6CE5E", "D8A230", None),
        casco=rp("DA8B1A", "B26B10", "824A0A", "F4B54C"),
        orelha=rp("FFA24A", hl=False),
        rubor=rp("FF9A3D", hl=False),
        olho=plano("3A230C"),
        chifre_a=rp("F4FDFF", "B9DDF1", "84B3D2", "FFFFFF"),
        chifre_b=rp("86D3F7", "52A6D9", "3079AB", "C8EFFF"),
        crina=[rp("FFF7DA", "F3DE9E", "D7BA60", None), rp("FF9F2E", hl=True), rp("FFFFFF", "E8EEF6", "C3CDDC", None),
               rp("FFD66B", hl=True)],
        extra=dict(ouro=rp("FFE45C", "EDA917", "B2720A", "FFF6A8"), ouro2=rp("FFB92E", "DE8A12", "A85C08", "FFE07A"),
                   gema=rp("5FC8FF", "2E96D6", "1E6AA0", "BDEBFF"), gema2=rp("A6E4FF", "6CB9E8", "4488B8", "E6F8FF"),
                   chain=rp("FFC93A", "D8920F", "A06004", "FFEB8A"))),
    crina=["c1", "c2", "c3", "c4", "c1", "c2"], cauda=["c1", "c2", "c3", "c4", "c1"],
    estilo="fofo", pupila=False, moeda=True)

HINGE = (0.0, 0.452, 0.088)  # dobradiça da mandíbula (canto de trás da boca)
JAW_Y = 0.446
HC = (0.0, 0.58, 0.0)
HR = (0.262, 0.236, 0.236)
HAND = (0.335, 0.205, 0.06)  # ponta do braço +X (esquerdo do personagem)


def ph(az, el, off=0.0):
    a, e = math.radians(az), math.radians(el)
    return (( HR[0] + off) * math.cos(e) * math.sin(a), HC[1] + (HR[1] + off) * math.sin(e),
            (HR[2] + off) * math.cos(e) * math.cos(a))


class Ctx:
    pass


def construir(sk, verbose=False):
    S = SKINS[sk]
    usar_paleta(S["pal"])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    P = {"corpo": [], "mandibula": [], "acess_cabeca": [], "acess_mao": [], "acess_corpo": []}

    def add(g, ob, t, plano=False, ang=55):
        uv_toon(ob, plano, ang=ang)
        P[g].append((ob, t))
        return ob

    # ---- cabeça grande (esferoide)
    els = [-80 + 160 * i / 12 for i in range(13)]
    cab = tubo("cabeca",
               [(0, HC[1] + HR[1] * math.sin(math.radians(e)), 0.0) for e in els],
               [HR[0] * math.cos(math.radians(e)) * (1 - 0.05 * math.sin(math.radians(e))) for e in els],
               [HR[2] * math.cos(math.radians(e)) for e in els], segs=24, linhas=[R("corpo")] * 12)
    subdiv(cab, 1); aplicar(cab)
    add("corpo", cab, 0.012)

    # ---- tronco em pera
    by = [0.085, 0.125, 0.195, 0.275, 0.345, 0.405, 0.455]
    brx = [0.100, 0.152, 0.188, 0.184, 0.158, 0.122, 0.090]
    brz = [0.090, 0.130, 0.165, 0.160, 0.140, 0.110, 0.080]
    cor = tubo("tronco", [(0, y, 0.0) for y in by], brx, brz, segs=22, linhas=[R("corpo")] * 6)
    subdiv(cor, 1); aplicar(cor)
    add("corpo", cor, 0.012)

    # ---- focinho (claro)
    muz = tubo("focinho", [(0, 0.500, z) for z in (0.172, 0.202, 0.234, 0.258, 0.270)],
               [0.058, 0.084, 0.084, 0.060, 0.025], [0.044, 0.064, 0.060, 0.042, 0.016], segs=16,
               linhas=[R("claro")] * 4)
    subdiv(muz, 1); aplicar(muz)
    add("corpo", muz, 0.010)
    bvh_c = bvh_de(cab, muz)
    bvh_t = bvh_de(cor, cab, muz)

    # ---- boca: cavidade escura (no corpo, escondida pela mandíbula fechada) + mandíbula separada (com língua)
    cav = elipsoide("boca_cav", (0.0, 0.447, 0.212), (0.046, 0.021, 0.038), R("boca_int"), 12, 8)
    add("corpo", cav, 0.0)
    jaw = tubo("mand", [(0, JAW_Y, z) for z in (0.092, 0.140, 0.190, 0.232, 0.260)],
               [0.040, 0.058, 0.064, 0.056, 0.032], [0.019, 0.028, 0.031, 0.028, 0.017], segs=14,
               linhas=[R("claro")] * 4)
    subdiv(jaw, 1); aplicar(jaw)
    add("mandibula", jaw, 0.010)
    lin = elipsoide("lingua", (0.0, JAW_Y + 0.020, 0.206), (0.030, 0.011, 0.040), R("lingua"), 10, 7)
    add("mandibula", lin, 0.0)

    # ---- pernas (casco escuro) e braços (patas da frente), separados do tronco
    for s in (1, -1):
        x = 0.088 * s
        pe = tubo("perna", [(x, 0.17, 0.012), (x, 0.11, 0.02), (x, 0.062, 0.03), (x, 0.030, 0.040), (x, 0.004, 0.046)],
                  [0.056, 0.054, 0.060, 0.066, 0.064], [0.056, 0.054, 0.062, 0.070, 0.070], segs=14,
                  linhas=[R("corpo"), R("corpo"), R("casco"), R("casco")])
        subdiv(pe, 1); aplicar(pe)
        add("corpo", pe, 0.010)
        br = tubo("braco", [(0.206 * s, 0.388, 0.010), (0.246 * s, 0.350, 0.020), (0.282 * s, 0.302, 0.036),
                            (0.312 * s, 0.252, 0.052), (0.333 * s, 0.208, 0.062)],
                  [0.046, 0.045, 0.043, 0.047, 0.050], [0.046, 0.045, 0.043, 0.047, 0.050], segs=12,
                  linhas=[R("corpo"), R("corpo"), R("casco"), R("casco")])
        subdiv(br, 1); aplicar(br)
        add("corpo", br, 0.010)

    # ---- orelhas (com miolo rosa)
    for s in (1, -1):
        ore = tubo("orelha", [(0.125 * s, 0.752, -0.030), (0.155 * s, 0.820, -0.036), (0.190 * s, 0.890, -0.040),
                              (0.212 * s, 0.945, -0.042)],
                   [0.070, 0.063, 0.044, 0.012], [0.034, 0.030, 0.022, 0.009], segs=10, linhas=[R("corpo")] * 3)
        subdiv(ore, 1); aplicar(ore)
        add("corpo", ore, 0.010)
        mio = tubo("miolo", [(0.130 * s, 0.762, -0.012), (0.158 * s, 0.822, -0.018), (0.186 * s, 0.880, -0.022),
                             (0.203 * s, 0.920, -0.024)],
                   [0.042, 0.037, 0.023, 0.006], [0.030, 0.028, 0.019, 0.007], segs=8, linhas=[R("orelha")] * 3)
        subdiv(mio, 1); aplicar(mio)
        add("corpo", mio, 0.0)

    # ---- chifre em espiral
    ch = chifre("chifre", (0.0, 0.738, 0.105), 0.268, 0.060, (R("chifre_a"), R("chifre_b")))
    add("corpo", ch, 0.010, ang=50)

    # ---- crina (mechas) e cauda
    estilo = S["estilo"]
    cm = S["crina"]
    ci = [0]

    def prox(lista):
        r = lista[ci[0] % len(lista)]
        ci[0] += 1
        return R(r)

    # franjas sobre a testa (ao redor do chifre)
    for s in (1, -1):
        for j, (ctl, rm) in enumerate((
                ([ph(6 * s, 80, 0.015), ph(26 * s, 72, 0.075), ph(52 * s, 56, 0.095), ph(74 * s, 36, 0.06)], 0.050),
                ([ph(3 * s, 84, 0.02), ph(14 * s, 66, 0.07), ph(26 * s, 48, 0.085), ph(34 * s, 34, 0.055)], 0.042))):
            m = mecha("franja", ctl, rm, prox(cm), estilo)
            add("corpo", m, 0.008)
        # mechas laterais atrás das bochechas
        m = mecha("lateral", [ph(100 * s, 42, 0.0), ph(106 * s, 30, 0.06), ph(116 * s, 8, 0.08),
                              ph(128 * s, -18, 0.05)], 0.040, prox(cm), estilo)
        add("corpo", m, 0.008)
    # crina das costas
    dorso = [
        [(0, 0.790, -0.10), (0, 0.775, -0.20), (0.07, 0.680, -0.285), (0.095, 0.56, -0.28)],
        [(0, 0.690, -0.19), (0, 0.630, -0.275), (-0.075, 0.510, -0.305), (-0.10, 0.39, -0.275)],
        [(0, 0.560, -0.215), (0, 0.480, -0.275), (0.075, 0.370, -0.275), (0.10, 0.27, -0.245)],
        [(0, 0.430, -0.170), (0, 0.350, -0.240), (-0.065, 0.260, -0.245), (-0.08, 0.17, -0.215)],
    ]
    for ctl in dorso:
        m = mecha("crina", ctl, 0.085, prox(cm), estilo, achat=0.70)
        add("corpo", m, 0.008)
    if estilo == "espinho":  # espinhos na nuca (silhueta sombria)
        for x in (-0.085, 0.0, 0.085):
            sp = mecha("espinho", [(x, 0.77, -0.07), (x * 1.3, 0.84, -0.13), (x * 1.8, 0.92, -0.22), (x * 2.4, 0.99, -0.33)],
                       0.050, prox(cm), "espinho", n=6)
            add("corpo", sp, 0.008)
    # cauda (vãos para o tronco)
    cb = (0.0, 0.205, -0.158)
    ct = S["cauda"]
    ci[0] = 0
    caudas = [
        ([(0, 0.205, -0.165), (0, 0.15, -0.34), (0, 0.30, -0.50), (0, 0.50, -0.42)], 0.090),
        ([(0.03, 0.20, -0.165), (0.12, 0.15, -0.32), (0.26, 0.24, -0.44), (0.31, 0.43, -0.36)], 0.078),
        ([(-0.03, 0.20, -0.165), (-0.12, 0.15, -0.32), (-0.26, 0.24, -0.44), (-0.31, 0.43, -0.36)], 0.078),
        ([(0.05, 0.18, -0.16), (0.14, 0.08, -0.26), (0.26, 0.08, -0.36), (0.34, 0.22, -0.30)], 0.065),
        ([(-0.05, 0.18, -0.16), (-0.14, 0.08, -0.26), (-0.26, 0.08, -0.36), (-0.34, 0.22, -0.30)], 0.065),
    ]
    for ctl, rm in caudas:
        m = mecha("cauda", ctl, rm, prox(ct), estilo, n=8, achat=0.75)
        add("corpo", m, 0.008)

    # ---- decalques de superfície (barriga, bochechas, nariz, boca, marca)
    barr = decalque("barriga", bvh_t, elipse2d(0, 0.255, 0.085, 0.100, 14), R("claro"), 0.004)
    add("corpo", barr, 0.0)
    for s in (1, -1):
        b = decalque("rubor", bvh_c, elipse2d(0.165 * s, 0.505, 0.040, 0.026, 12), R("rubor"), 0.004)
        add("corpo", b, 0.0)
        n = decalque("narina", bvh_c, elipse2d(0.030 * s, 0.525, 0.011, 0.0085, 10), R("nariz"), 0.004)
        add("corpo", n, 0.0)
    boca = trilha("boca", bvh_c, [(-0.04, 0.488), (-0.022, 0.470), (0.0, 0.464), (0.022, 0.470), (0.04, 0.488)],
                  0.0075, R("nariz"), 0.004)
    add("corpo", boca, 0.0)
    marca = S.get("marca")
    if marca == "coracao":
        mk = decalque("marca", bvh_t, coracao2d(0.0, 0.255, 0.075), R("c1"), 0.006)
        add("corpo", mk, 0.0)
    if S.get("estrelas"):
        for (x, y, rr) in ((-0.07, 0.31, 0.034), (0.075, 0.22, 0.028), (-0.045, 0.18, 0.02), (0.105, 0.335, 0.020)):
            mk = decalque("estrela_d", bvh_t, estrela2d(x, y, rr, rr * 0.42, 4), R("estrela"), 0.006)
            add("corpo", mk, 0.0)
        for (x, y, rr) in ((-0.16, 0.60, 0.022), (0.17, 0.66, 0.018), (-0.10, 0.70, 0.015)):
            mk = decalque("estrela_c", bvh_c, estrela2d(x, y, rr, rr * 0.42, 4), R("estrela"), 0.005)
            add("corpo", mk, 0.0)
    if S.get("bravo"):
        for s in (1, -1):
            sb = trilha("sobrancelha", bvh_c, [(0.045 * s, 0.655), (0.095 * s, 0.676), (0.150 * s, 0.712)], 0.026,
                        R("preto"), 0.005)
            add("corpo", sb, 0.0)

    # ---- olhos (nós próprios; origem no centro)
    olhos = []
    for nome, s in (("olho_e", 1), ("olho_d", -1)):
        p, n = projetar(bvh_c, 0.108 * s, 0.586, 0.0)
        n = n.normalized()
        ez = n
        ex = Vector((0, 1, 0)).cross(ez).normalized()
        ey = ez.cross(ex).normalized()
        ctr = p - n * 0.001
        partes_o = []
        o1 = elipsoide("o_iris", ctr, (0.047, 0.066, 0.026), R("olho"), 14, 10, (ex, ey, ez))
        partes_o.append(o1)
        if S.get("pupila"):
            partes_o.append(elipsoide("o_pup", ctr + ez * 0.003, (0.018, 0.047, 0.025), R("pupila"), 12, 8, (ex, ey, ez)))
        if S.get("cilios"):
            for dx, dy, ang in ((0.044, 0.056, 0.9), (0.055, 0.024, 0.35)):
                a0 = ctr + ex * (dx * s) + ey * dy + ez * 0.005
                d = ex * (s * math.cos(ang)) + ey * math.sin(ang)
                cil = tubo("cilio", [tuple(a0), tuple(a0 + d * 0.022), tuple(a0 + d * 0.044)],
                           [0.0095, 0.0080, 0.004], [0.0095, 0.0080, 0.004], segs=6, linhas=[R("preto")] * 2)
                partes_o.append(cil)
        partes_o.append(elipsoide("o_b1", ctr + ex * (-0.015) + ey * 0.027 + ez * 0.0185, (0.0175, 0.020, 0.010),
                                  R("branco"), 10, 7, (ex, ey, ez)))
        partes_o.append(elipsoide("o_b2", ctr + ex * 0.019 + ey * (-0.029) + ez * 0.0160, (0.0092, 0.010, 0.0065),
                                  R("branco"), 8, 6, (ex, ey, ez)))
        for o in partes_o:
            uv_toon(o, False)
        olhos.append((nome, juntar(nome, partes_o), ctr, (ex, ey, ez)))

    # ---- acessórios da skin
    c = Ctx()
    c.add = add; c.R = R; c.bvh_t = bvh_t; c.bvh_c = bvh_c; c.S = S; c.P = P
    ACESS[sk](c)
    return P, olhos


# ---------------------------------------------------------------- acessórios
def ac_classico(c):
    add, R = c.add, c.R
    # grampo de estrela na franja
    e = estrela("grampo", (0.150, 0.745, 0.150), (0.8, 0.1, 0.5), (-0.1, 1, 0.1), 0.048, 0.022, 5, 0.016, R("ouro"))
    add("acess_cabeca", e, 0.007)
    # moeda de ouro na mão (arco-íris de centavos)
    mo = moeda("moeda", (0.352, 0.305, 0.092), (0.0, 0.25, 1.0), 0.068, 0.024, R("ouro2"), R("ouro"))
    add("acess_mao", mo, 0.008)
    mi = moeda("moeda_i", (0.352, 0.309, 0.108), (0.0, 0.25, 1.0), 0.040, 0.014, R("ouro"), R("ouro"))
    add("acess_mao", mi, 0.0)
    # laço de fita no peito? (não): estrelinha decorativa
    return


def ac_sombrio(c):
    add, R = c.add, c.R
    # asas de morcego (corpo), afastadas das costas
    for s in (1, -1):
        raiz = Vector((0.085 * s, 0.370, -0.205))
        pontas = [Vector((0.250 * s, 0.700, -0.300)), Vector((0.455 * s, 0.640, -0.330)),
                  Vector((0.520 * s, 0.440, -0.300)), Vector((0.420 * s, 0.230, -0.270)),
                  Vector((0.215 * s, 0.170, -0.230))]
        contorno = [pontas[0]]
        for a, b in zip(pontas[:-1], pontas[1:]):
            mid = (a + b) * 0.5
            mid = mid + (raiz - mid) * 0.20
            contorno += [mid, b]
        polis = [[raiz, contorno[i], contorno[i + 1]] for i in range(len(contorno) - 1)]
        mem = poligonos("asa", polis, [R("asa")] * len(polis))
        solidify(mem, 0.014); bevel(mem, 0.003); aplicar(mem)
        add("acess_corpo", mem, 0.009)
        for pt in pontas[:4]:
            osso = tubo("osso", [tuple(raiz), tuple(raiz + (pt - raiz) * 0.5 + Vector((0, 0.01, 0.012))), tuple(pt)],
                        [0.016, 0.013, 0.006], [0.016, 0.013, 0.006], segs=6, linhas=[R("osso")] * 2)
            add("acess_corpo", osso, 0.006)
    # fantasminha na mão
    g0 = Vector((0.350, 0.300, 0.100))
    gy = [0.0, 0.025, 0.05, 0.075, 0.098, 0.118]
    gr = [0.044, 0.050, 0.050, 0.046, 0.034, 0.010]
    gh = tubo("fantasma", [tuple(g0 + Vector((0, y, 0))) for y in gy], gr, [r * 0.9 for r in gr], segs=14,
              linhas=[R("fantasma")] * 5)
    # barra ondulada
    for v in gh.data.vertices:
        gyy = G(v.co).y - g0.y
        if gyy < 0.003:
            a = math.atan2(-v.co.y - g0.z, v.co.x - g0.x)
            v.co.z += 0.012 * math.cos(a * 3)
    subdiv(gh, 1); aplicar(gh)
    add("acess_mao", gh, 0.008)
    for dx in (-0.016, 0.016):
        o = elipsoide("fant_olho", (g0.x + dx, g0.y + 0.072, g0.z + 0.044), (0.0068, 0.0105, 0.006), R("preto"), 8, 6)
        add("acess_mao", o, 0.0)
    b = elipsoide("fant_boca", (g0.x, g0.y + 0.048, g0.z + 0.046), (0.0085, 0.0095, 0.006), R("preto"), 8, 6)
    add("acess_mao", b, 0.0)
    # colar com gema (no peito)
    p, n = projetar(c.bvh_t, 0.0, 0.318, 0.012)
    gm = elipsoide("gema", p + n * 0.004, (0.026, 0.034, 0.015), R("brilho"), 8, 6,
                   (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))))
    add("acess_corpo", gm, 0.007, ang=40)


def ac_princesa(c):
    add, R = c.add, c.R
    # tiara (faixa + pontas com gemas) em volta da base do chifre, levemente inclinada
    cen = Vector((0.0, 0.800, 0.080))

    def tilt(p):
        d = Vector(p) - cen
        a = math.radians(-14)
        y = d.y * math.cos(a) - d.z * math.sin(a)
        z = d.y * math.sin(a) + d.z * math.cos(a)
        return (cen.x + d.x, cen.y + y, cen.z + z)
    banda = folha("tiara", lambda s, t: tilt((0.106 * math.sin(2 * math.pi * s), cen.y + 0.042 * t,
                                              cen.z + 0.106 * math.cos(2 * math.pi * s))), 28, 1, R("ouro"))
    solidify(banda, 0.020); bevel(banda, 0.004); aplicar(banda)
    add("acess_cabeca", banda, 0.008)
    for i, a in enumerate((-70, -35, 0, 35, 70)):
        ar = math.radians(a)
        bx, bz = 0.106 * math.sin(ar), 0.106 * math.cos(ar)
        h = 0.110 if a == 0 else 0.078
        sp = tubo("ponta", [tilt((bx, cen.y + 0.024, cen.z + bz)), tilt((bx, cen.y + 0.024 + h * 0.6, cen.z + bz)),
                            tilt((bx, cen.y + 0.024 + h, cen.z + bz))],
                  [0.036, 0.023, 0.006], [0.020, 0.014, 0.006], segs=8, linhas=[R("ouro")] * 2, ref=(0, 0, 1))
        subdiv(sp, 1); aplicar(sp)
        add("acess_cabeca", sp, 0.006)
        gm = elipsoide("gema", tilt((bx, cen.y + 0.024 + h + 0.004, cen.z + bz)), (0.018, 0.018, 0.018), R("gema") if a != 0 else R("gema2"), 8, 6)
        add("acess_cabeca", gm, 0.005, ang=40)
    # cetro com estrela na mão
    hx, hz = 0.340, 0.070
    cabo = tubo("cetro", [(hx, 0.115, hz), (hx, 0.250, hz), (hx, 0.400, hz)], [0.018, 0.017, 0.016], [0.018, 0.017, 0.016],
                segs=8, linhas=[R("ouro")] * 2)
    subdiv(cabo, 1); aplicar(cabo)
    add("acess_mao", cabo, 0.007)
    es = estrela("cetro_estrela", (hx, 0.470, hz), (1, 0, 0), (0, 1, 0), 0.085, 0.040, 5, 0.030, R("gema"))
    add("acess_mao", es, 0.008, ang=40)
    bola = elipsoide("cetro_bola", (hx, 0.405, hz), (0.020, 0.020, 0.020), R("ouro2"), 10, 7)
    add("acess_mao", bola, 0.006)
    # laço de fita no peito
    p, n = projetar(c.bvh_t, 0.0, 0.325, 0.012)
    for s in (1, -1):
        lo = elipsoide("laco", p + Vector((0.052 * s, 0.0, 0.004)), (0.054, 0.036, 0.020), R("tecido"), 12, 8,
                       (Vector((math.cos(0.35), math.sin(0.35 * s), 0)), Vector((-math.sin(0.35 * s), math.cos(0.35), 0)),
                        Vector((0, 0, 1))))
        add("acess_corpo", lo, 0.008)
        ta = tubo("laco_fita", [tuple(p + Vector((0.01 * s, -0.01, 0.008))), tuple(p + Vector((0.035 * s, -0.050, 0.004))),
                                tuple(p + Vector((0.052 * s, -0.085, -0.004)))],
                  [0.018, 0.020, 0.016], [0.007, 0.007, 0.006], segs=8, linhas=[R("tecido")] * 2)
        subdiv(ta, 1); aplicar(ta)
        add("acess_corpo", ta, 0.006)
    nó = elipsoide("laco_no", p + Vector((0, 0, 0.012)), (0.024, 0.024, 0.020), R("tecido"), 10, 7)
    add("acess_corpo", nó, 0.007)


def ac_cosmico(c):
    add, R = c.add, c.R
    # lua crescente presa na franja + estrelinhas flutuando
    ctr = Vector((0.165, 0.792, 0.150))
    N = 14
    ext = [Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * 0.070 for a in
           (lerp(42.8, 317.2, i / N) for i in range(N + 1))]
    inn = [Vector((0.35 + 0.78 * math.cos(math.radians(a)), 0.78 * math.sin(math.radians(a)), 0)) * 0.070 for a in
           (lerp(60.5, 299.5, i / N) for i in range(N + 1))]
    polis = [[ctr + ext[i], ctr + ext[i + 1], ctr + inn[i + 1], ctr + inn[i]] for i in range(N)]
    lua = poligonos("lua", polis, [R("lua")] * N)
    solidify(lua, 0.020); bevel(lua, 0.004); aplicar(lua)
    add("acess_cabeca", lua, 0.008)
    for (x, y, z, r) in ((-0.230, 0.900, 0.060, 0.032), (0.285, 0.970, -0.010, 0.026), (-0.275, 0.760, 0.150, 0.022)):
        es = estrela("flutua", (x, y, z), (1, 0, 0), (0, 1, 0), r * 1.4, r * 0.6, 4, 0.022, R("estrela"))
        add("acess_cabeca", es, 0.006)
    # planeta com anel na mão (flutuando acima do casco)
    pc = Vector((0.350, 0.325, 0.095))
    pl = elipsoide("planeta", pc, (0.056, 0.056, 0.056), R("planeta"), 14, 10)
    add("acess_mao", pl, 0.008)
    ax = Vector((math.cos(0.35), math.sin(0.35), 0.0))
    ay = Vector((0.0, 0.40, 0.92)).normalized()
    an = toro("anel", pc, ax, ay, 0.092, 0.016, R("anel"), nseg=24, nlado=6, rzf=0.55)
    add("acess_mao", an, 0.006)
    # pingente de estrela no peito
    p, n = projetar(c.bvh_t, 0.0, 0.318, 0.014)
    es = estrela("pingente", p + n * 0.004, (1, 0, 0), (0, 1, 0), 0.052, 0.024, 5, 0.020, R("estrela"))
    add("acess_corpo", es, 0.007)


def ac_dourado(c):
    add, R = c.add, c.R
    # auréola dourada ao redor do chifre
    ha = toro("aureola", (0.0, 0.945, 0.10), (1, 0, 0), (0, 0, 1), 0.135, 0.0170, R("ouro"), nseg=28, nlado=8)
    add("acess_cabeca", ha, 0.007)
    # monóculo no olho direito (-X) com correntinha
    p, n = projetar(c.bvh_c, -0.108, 0.586, 0.0)
    n = n.normalized()
    ex = Vector((0, 1, 0)).cross(n).normalized(); ey = n.cross(ex).normalized()
    mo = toro("monoculo", p + n * 0.020, ex, ey, 0.064, 0.0090, R("ouro2"), nseg=22, nlado=6)
    add("acess_cabeca", mo, 0.005)
    ch = tubo("monoculo_corrente", [tuple(p + n * 0.022 + ey * -0.064 + ex * 0.0), tuple(p + n * 0.030 + ey * -0.11 + ex * -0.03),
                                    tuple(p + n * 0.026 + ey * -0.17 + ex * -0.01)],
              [0.0075, 0.0075, 0.0075], [0.0075, 0.0075, 0.0075], segs=6, linhas=[R("chain")] * 2)
    add("acess_cabeca", ch, 0.004)
    # cristais na mão
    hx, hz = 0.345, 0.085
    for (dx, dz, h, tx, rad) in ((0.0, 0.0, 0.17, 0.0, 0.034), (-0.04, 0.012, 0.11, -0.45, 0.026), (0.042, 0.008, 0.12, 0.45, 0.027)):
        d = Vector((math.sin(tx), math.cos(tx), 0.0))
        b0 = Vector((hx + dx, 0.215, hz + dz))
        cr = tubo("cristal", [tuple(b0), tuple(b0 + d * h * 0.62), tuple(b0 + d * h * 0.88), tuple(b0 + d * h)],
                  [rad * 0.85, rad, rad * 0.9, 0.003], [rad * 0.85, rad, rad * 0.9, 0.003], segs=6,
                  linhas=[R("gema"), R("gema2"), R("gema")], ref=(0, 0, 1))
        add("acess_mao", cr, 0.007, ang=40)
    # corrente de ouro com moeda no peito
    pts = []
    for i in range(11):
        x = -0.135 + 0.27 * i / 10
        y = 0.350 - 0.060 * (1 - (x / 0.135) ** 2)
        pp, nn = projetar(c.bvh_t, x, y, 0.010)
        pts.append(tuple(pp))
    cor = tubo("corrente", pts, [0.012] * 11, [0.012] * 11, segs=6, linhas=[R("chain")] * 10)
    add("acess_corpo", cor, 0.005)
    p, n = projetar(c.bvh_t, 0.0, 0.272, 0.016)
    mo2 = moeda("moeda_peito", p + n * 0.012, n + Vector((0, 0.15, 0)), 0.052, 0.022, R("ouro"), R("ouro2"))
    add("acess_corpo", mo2, 0.007)
    mi = moeda("moeda_peito_i", p + n * 0.024, n + Vector((0, 0.15, 0)), 0.030, 0.010, R("ouro2"), R("ouro2"))
    add("acess_corpo", mi, 0.0)


ACESS = {"classico": ac_classico, "sombrio": ac_sombrio, "princesa": ac_princesa, "cosmico": ac_cosmico,
         "dourado": ac_dourado}


# ---------------------------------------------------------------- montagem / export
def normalizar_e_montar(sk, P, olhos, saida_glb, verbose=False):
    contornos = {}
    for g, lista in P.items():
        hulls = []
        for i, (ob, t) in enumerate(lista):
            if t > 0:
                hulls.append(casco(ob, t, f"h{g}{i}"))
        contornos[g] = hulls
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    todos = [ob for g in P.values() for ob, _ in g] + [h for hs in contornos.values() for h in hs]
    for ob in todos:
        for v in ob.data.vertices:
            p = G(v.co)
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    esc = 1.0 / (mx.y - mn.y)
    off = Vector((0.0, -mn.y, 0.0))

    def xf(ob):
        for v in ob.data.vertices:
            v.co = V((G(v.co) + off) * esc)

    for g in P.values():
        for ob, _ in g:
            xf(ob)
    for hs in contornos.values():
        for h in hs:
            xf(h)
    for _, ob, _, _ in olhos:
        xf(ob)
    if verbose:
        print("bbox", tuple(mn), tuple(mx), "escala", esc)
        for g, lista in P.items():
            print("  grupo", g, sum(ntris(o) for o, _ in lista), "tris;", "contorno",
                  sum(ntris(h) for h in contornos[g]))

    nos = {}
    for g, nome in (("corpo", "unicornio_corpo"), ("acess_cabeca", "acess_cabeca"), ("acess_mao", "acess_mao"),
                    ("acess_corpo", "acess_corpo")):
        if P[g]:
            nos[nome] = juntar(nome, [o for o, _ in P[g]])
        if contornos[g]:
            nos["contorno_" + g.replace("corpo", "corpo")] = juntar("contorno_" + g, contornos[g])
    # mandíbula: nó próprio com pivô na dobradiça; o casco é filho dela
    hing = (Vector(HINGE) + off) * esc
    mand = juntar("mandibula", [o for o, _ in P["mandibula"]])
    hm = juntar("contorno_mandibula", contornos["mandibula"])
    for ob in (mand, hm):
        for v in ob.data.vertices:
            v.co -= V(hing)
    mand.location = V(hing)
    hm.parent = mand
    hm.location = (0, 0, 0)
    nos["mandibula"] = mand
    nos["contorno_mandibula"] = hm
    for nome, ob, _, _ in olhos:
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[nome] = ob

    tex = AQUI / f"unicornio_rampa_{sk}.png"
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
        "unlit": all("KHR_materials_unlit" in m.get("extensions", {}) for m in j["materials"]),
        "doubleSided": any(m.get("doubleSided", False) for m in j["materials"]),
        "nos": [n["name"] for n in j["nodes"]],
        "bbox_min": [round(v, 3) for v in mn], "bbox_max": [round(v, 3) for v in mx],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", required=True, help="diretório de saída")
    ap.add_argument("--skin", choices=list(SKINS))
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    out = pathlib.Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    for sk in ([a.skin] if a.skin else list(SKINS)):
        P, olhos = construir(sk, a.verbose)
        arq = out / f"unicornio_{sk}.glb"
        normalizar_e_montar(sk, P, olhos, arq, a.verbose)
        print(sk, json.dumps(verificar(arq), ensure_ascii=False))


if __name__ == "__main__":
    main()
