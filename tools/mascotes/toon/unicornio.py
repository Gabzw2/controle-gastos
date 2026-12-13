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
import sys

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
    p["palpebra"] = rp("2A1B3D", "1E1230", "140A22", None, hl=False)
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
        corpo=rp("261D4A", "1B1439", "110C26", "443880"),
        claro=rp("40337A", "30255C", "211846", None),
        casco=rp("120B20", "0C0716", "07040E", "2D2148"),
        orelha=rp("D63FBF", "A62A92", "761A68", None, hl=False),
        rubor=rp("7A2F9A", hl=False),
        olho=plano("FF3358"), pupila=plano("14060F"),
        chifre_a=rp("5A32B0", "3E2084", "261256", "E08CFF"),
        chifre_b=rp("FF4FE0", "D02FB4", "922087", "FFC2F6"),
        crina=[rp("5B2BB4", "3F1C8A", "29105E", "8A5CE0"), rp("8B3FEA", "6A2BBE", "4A1C8C", "BA82FF"),
               rp("C23AF2", "9327C2", "651A8C", "E58AFF"), rp("FF4FD8", "D02FAE", "93207C", "FF9AEC"),
               rp("F6D2FF", "D3A6EC", "A878C4", "FFFFFF")],
        extra=dict(olho_borda=plano("8A1236"), olho_brilho=plano("FFB8C4"),
                   prata=rp("D5DAF0", "9CA4C8", "656C94", "FFFFFF"),
                   gema=rp("FF3CD0", "C21FA0", "7E1070", "FFB0F0"))),
    crina=["c1", "c2", "c3", "c4", "c5"], cauda=["c1", "c2", "c4", "c3", "c1", "c5"],
    crina_forma="chama", crina_luz="c5", palpebra=True, orbe_chifre=True, pupila=True, armadura=True, olho_borda=True, olho_brilho=True)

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
    P = {"corpo": [], "chifre": [], "mandibula": [], "acess_cabeca": [], "acess_mao": [], "acess_corpo": []}

    def add(g, ob, t, plano=False, ang=55):
        uv_toon(ob, plano, ang=ang)
        P[g].append((ob, t))
        return ob

    # corpo-base épico (quadrúpede heroico): ver unicornio_epico.py
    import unicornio_epico as EP
    ctx = EP.corpo_epico(sys.modules[__name__], S, sk, add, P)
    olhos = ctx["olhos"]
    c = Ctx()
    c.add = add; c.R = R; c.bvh_t = ctx["bvh_t"]; c.bvh_c = ctx["bvh_c"]; c.S = S; c.P = P; c.anc = ctx["anc"]
    c.EP = EP; c.olhos = olhos
    ACESS[sk](c)
    return P, olhos


# ---------------------------------------------------------------- acessórios (modelados sobre a base épica, sem deslocamento)
def _perp(d):
    d = Vector(d).normalized()
    ex = d.cross(Vector((1, 0, 0)))
    if ex.length < 1e-3:
        ex = d.cross(Vector((0, 1, 0)))
    ex.normalize()
    return ex, d.cross(ex).normalized()


DIR_CHIFRE = Vector((0.0, 0.86, 0.51)).normalized()


def _pl_testeira(c, linha, gema, comp=1.0, gema2=None):
    """Testeira (chanfron) em crista sobre o nariz, da base do chifre até `comp` do focinho; gema na base."""
    EP = c.EP
    R = c.R

    def tf(u, v):
        uu = 2 * u - 1
        s = 0.012 + 0.165 * v * comp
        larg = 0.040 * (1.0 - 0.55 * (v * comp) ** 1.2) + 0.004
        o = EP.hp(s, 0.25, uu * larg)
        return o, -EP.UP, 0.004 + 0.011 * (1 - abs(uu)) ** 1.5 * (1 - 0.3 * v * comp)
    ch = EP.rede("testeira", c.bvh_c, tf, 6, 9, R(linha), folga=0.005, esp=0.012, bevel_=0.003)
    c.add("acess_cabeca", ch, 0.007, ang=40)
    g0 = EP.hp(0.014, 0.121)
    gm = elipsoide("gema_testa", tuple(g0 + EP.UP * 0.002), (0.030, 0.026, 0.017), R(gema), 10, 7, (EP.X, EP.D, EP.UP))
    c.add("acess_cabeca", gm, 0.006, ang=40)
    col = EP.anel_em("colar_chifre", tuple(c.anc["chifre_base"] + DIR_CHIFRE * 0.004), DIR_CHIFRE, 0.034, 0.011,
                     R(gema2 or linha), nseg=18, nlado=5)
    c.add("acess_cabeca", col, 0.006)


def _pl_peitoral(c, linha, gema, largura=0.100):
    EP = c.EP
    R = c.R

    def pf(u, v):
        uu = 2 * u - 1
        y = 0.225 + 0.215 * v
        larg = largura * (0.35 + 0.65 * math.sin(min(1.0, v * 1.25) * math.pi / 2)) if v < 0.8 else largura * (1 - (v - 0.8) * 1.2)
        return Vector((uu * larg, y, 0.9)), Vector((0, 0, -1)), 0.005 + 0.014 * (1 - abs(uu)) ** 1.2
    pt = EP.rede("peitoral", c.bvh_t, pf, 7, 8, R(linha), folga=0.004, esp=0.013, bevel_=0.003)
    c.add("acess_corpo", pt, 0.007, ang=40)
    p, n = EP.raio(c.bvh_t, Vector((0, 0.352, 0.9)), Vector((0, 0, -1)), 0.020)
    if p is not None and gema:
        gm = elipsoide("gema_peito", tuple(p), (0.030, 0.038, 0.018), R(gema), 10, 7)
        c.add("acess_corpo", gm, 0.007, ang=40)


def _gorjal(c, linha, r=0.0):
    EP = c.EP
    t = 0.20
    cc = Vector((0, 0.470, 0.208)) + (Vector((0, 0.650, 0.270)) - Vector((0, 0.470, 0.208))) * t
    ax = Vector((0, 0.180, 0.062)).normalized()
    an = EP.anel_em("gorjal", tuple(cc), ax, 0.114, 0.022 if not r else r, c.R(linha), nseg=20, nlado=5, sx=0.85)
    c.add("acess_corpo", an, 0.006)


def _faixas_patas(c, linha, r=0.012):
    for s in (1, -1):
        for (x, z, y) in ((0.094 * s, 0.136, 0.060), (0.100 * s, -0.215, 0.064)):
            b = toro("faixa", (x, y, z), (1, 0, 0), (0, 0, 1), 0.050, r, c.R(linha), nseg=12, nlado=4)
            c.add("acess_corpo", b, 0.005)


def _estrela_flanco(c, linha, lado, y, z, ro, ri=None, n=5):
    """Decalque de estrela no flanco (lado = +1/-1), projetado de lado sobre o tronco."""
    EP = c.EP
    p, nn = EP.raio(c.bvh_t, Vector((0.6 * lado, y, z)), Vector((-lado, 0, 0)), 0.0)
    if p is None:
        return
    ex = Vector((0, 0, -1)) if lado > 0 else Vector((0, 0, 1))
    ey = Vector((0, 1, 0))
    pts = estrela2d(0, 0, ro, ri or ro * 0.45, n, 0.0)
    d = EP.decal_local("estrela_flanco", c.bvh_t, p, ex, ey, nn, pts, c.R(linha), 0.004)
    c.add("acess_corpo", d, 0.0)


def ac_classico(c):
    R = c.R
    _pl_testeira(c, "ouro", "rosa", comp=0.55, gema2="ouro")
    # grampo de estrela na franja (presa entre a orelha e o chifre)
    EP = c.EP
    e = estrela("grampo", tuple(EP.hp(-0.020, 0.100, 0.090)), (1, 0, 0), tuple(EP.UP), 0.044, 0.020, 5, 0.016, R("ouro"))
    c.add("acess_cabeca", e, 0.007)
    # gorjal de ouro + moeda grande de pingente no peito
    _gorjal(c, "ouro", 0.016)
    p, n = c.EP.raio(c.bvh_t, Vector((0, 0.350, 0.9)), Vector((0, 0, -1)), 0.016)
    mo = moeda("moeda", tuple(p + n * 0.010), tuple(n + Vector((0, 0.10, 0))), 0.062, 0.022, R("ouro2"), R("ouro"))
    c.add("acess_corpo", mo, 0.008)
    mi = moeda("moeda_i", tuple(p + n * 0.026), tuple(n + Vector((0, 0.10, 0))), 0.036, 0.012, R("ouro"), R("ouro"))
    c.add("acess_corpo", mi, 0.0)
    _faixas_patas(c, "ouro")


def ac_sombrio(c):
    """Sombrio: tudo (armadura, chifre, chamas) já vem da base épica (S["armadura"], crina_forma="chama")."""
    return


def ac_princesa(c):
    R = c.R
    EP = c.EP
    # coroa/tiara em volta da base do chifre (o chifre atravessa o centro): anel + pontas com gemas
    cen = c.anc["chifre_base"] + DIR_CHIFRE * 0.030
    ex, ey = _perp(DIR_CHIFRE)
    banda = EP.anel_em("tiara", tuple(cen), DIR_CHIFRE, 0.078, 0.014, R("ouro"), nseg=22, nlado=5)
    c.add("acess_cabeca", banda, 0.007)
    for i in range(5):
        a = 2 * math.pi * (i + 0.5) / 5
        rad = ex * math.cos(a) + ey * math.sin(a)
        b0 = cen + rad * 0.078
        h = 0.095 if i == 0 else 0.070
        pts = [tuple(b0), tuple(b0 + DIR_CHIFRE * h * 0.55 + rad * 0.008), tuple(b0 + DIR_CHIFRE * h + rad * 0.016)]
        sp = tubo("ponta", pts, [0.026, 0.017, 0.004], [0.014, 0.010, 0.004], segs=6, linhas=[R("ouro")] * 2, ref=(0, 0, 1))
        c.add("acess_cabeca", sp, 0.006)
        gm = elipsoide("gema", b0 + DIR_CHIFRE * (h + 0.006) + rad * 0.016, (0.016, 0.016, 0.016), R("gema") if i else R("gema2"), 8, 6)
        c.add("acess_cabeca", gm, 0.005, ang=40)
    # capa real: placa que segue o dorso (dos ombros à garupa) com barra de ouro
    axy = lambda z: 0.318 + 0.060 * max(0.0, z + 0.0) + (0.0 if z > -0.15 else 0.0)

    def capa(u, v):
        th = math.radians(lerp(-1, 1, u) * (62 + 26 * v))
        z = lerp(0.150, -0.150 - 0.025 * math.cos(u * math.pi * 6) * 0.0, v) - 0.012 * abs(math.sin(u * math.pi * 5)) * v
        yc = 0.315 + 0.145 * max(0.0, (z - 0.02)) 
        d = Vector((math.sin(th), math.cos(th), 0))
        return Vector((0, yc, z)) + d * 0.55, -d, 0.006 + 0.020 * v * (0.5 + 0.5 * math.cos(u * math.pi * 4))
    cp = EP.rede("capa", c.bvh_t, capa, 10, 7, R("tecido"), folga=0.010, esp=0.012, bevel_=0.002)
    c.add("acess_corpo", cp, 0.008, ang=45)
    # broche de gema no peito + gorjal de ouro + faixas de ouro nas patas
    _gorjal(c, "ouro", 0.016)
    p, n = EP.raio(c.bvh_t, Vector((0, 0.395, 0.9)), Vector((0, 0, -1)), 0.016)
    gm = elipsoide("broche", tuple(p + n * 0.006), (0.034, 0.042, 0.018), R("gema"), 10, 7)
    c.add("acess_corpo", gm, 0.007, ang=40)
    for sd in (1, -1):
        gp = elipsoide("broche_p", tuple(p + n * 0.003 + Vector((0.050 * sd, 0.0, -0.004))), (0.014, 0.014, 0.010), R("ouro"), 8, 5)
        c.add("acess_corpo", gp, 0.004)
    _faixas_patas(c, "ouro")


def ac_cosmico(c):
    R = c.R
    EP = c.EP
    ex = EP.X
    ey = EP.UP
    # lua crescente na testa (diadema) + colar de cristal no chifre
    ctr = EP.hp(0.040, 0.158)
    nrm = (EP.D * 0.5 + EP.UP * 1.0).normalized()
    ax = ex
    ay = nrm.cross(ex).normalized()
    N = 14
    ext = [(math.cos(math.radians(a)) * 0.064, math.sin(math.radians(a)) * 0.064) for a in (lerp(42.8, 317.2, i / N) for i in range(N + 1))]
    inn = [(0.35 * 0.064 + 0.78 * 0.064 * math.cos(math.radians(a)), 0.78 * 0.064 * math.sin(math.radians(a)))
           for a in (lerp(60.5, 299.5, i / N) for i in range(N + 1))]
    P3 = lambda ab: ctr + ax * ab[0] + ay * ab[1]
    polis = [[P3(ext[i]), P3(ext[i + 1]), P3(inn[i + 1]), P3(inn[i])] for i in range(N)]
    lua = poligonos("lua", polis, [R("lua")] * N)
    solidify(lua, 0.022); bevel(lua, 0.004); aplicar(lua)
    c.add("acess_cabeca", lua, 0.008)
    col = EP.anel_em("colar_chifre", tuple(c.anc["chifre_base"] + DIR_CHIFRE * 0.004), DIR_CHIFRE, 0.036, 0.012, R("estrela"), nseg=18, nlado=5)
    c.add("acess_cabeca", col, 0.006)
    gm = elipsoide("gema_testa", tuple(EP.hp(0.014, 0.121) + EP.UP * 0.002), (0.030, 0.026, 0.017), R("anel"), 10, 7, (EP.X, EP.D, EP.UP))
    c.add("acess_cabeca", gm, 0.006, ang=40)
    # constelação: estrelas de ouro no flanco e na garupa
    for sd in (1, -1):
        for (y, z, ro) in ((0.36, 0.06, 0.050), (0.32, -0.10, 0.038), (0.38, -0.18, 0.030), (0.30, 0.16, 0.030)):
            _estrela_flanco(c, "estrela", sd, y, z * sd if False else z, ro, n=4 if ro < 0.04 else 5)
    # planeta com anel preso no peito por um gorjal de cristal
    _gorjal(c, "anel", 0.014)
    p, n = EP.raio(c.bvh_t, Vector((0, 0.370, 0.9)), Vector((0, 0, -1)), 0.020)
    pc = p + n * 0.040
    pl = elipsoide("planeta", tuple(pc), (0.046, 0.046, 0.046), R("planeta"), 12, 9)
    c.add("acess_corpo", pl, 0.007)
    axr = Vector((math.cos(0.45), math.sin(0.45), 0.0))
    ayr = Vector((0.0, 0.45, 0.89)).normalized()
    an = toro("anel", tuple(pc), axr, ayr, 0.080, 0.012, R("anel"), nseg=20, nlado=5, rzf=0.6)
    c.add("acess_corpo", an, 0.005)
    _faixas_patas(c, "estrela", 0.010)


def ac_dourado(c):
    R = c.R
    EP = c.EP
    _pl_testeira(c, "chifre_a", "gema", comp=0.9, gema2="ouro2")
    _pl_peitoral(c, "chifre_a", "gema")
    _gorjal(c, "chifre_a", 0.020)
    _faixas_patas(c, "chifre_a", 0.014)
    # monóculo de ouro no olho (-X) com correntinha presa ao gorjal
    nome, ob, ctr, (exo, eyo, ezo) = c.olhos[0]
    mo = toro("monoculo", tuple(ctr + ezo * 0.030), exo, eyo, 0.088, 0.010, R("ouro2"), nseg=22, nlado=5)
    c.add("acess_cabeca", mo, 0.005)
    pts = []
    base = ctr + ezo * 0.036 - eyo * 0.088
    for i, (dy, dz) in enumerate(((0.0, 0.0), (-0.05, -0.02), (-0.10, -0.05), (-0.15, -0.08), (-0.20, -0.10))):
        q = base + Vector((0.0, dy, dz))
        p, n = EP.raio(c.bvh_t, q + Vector((-0.5, 0, 0)), Vector((1, 0, 0)), 0.012) if i else (q, None)
        pts.append(tuple(p if p is not None else q))
    ch = tubo("corrente", pts, [0.0075] * len(pts), [0.0075] * len(pts), segs=5, linhas=[R("chain")] * (len(pts) - 1))
    c.add("acess_cabeca", ch, 0.004)
    # cristais de gema brotando da cernelha (ombros)
    for (x, z, h, tx, rad) in ((0.0, 0.120, 0.17, 0.0, 0.034), (-0.050, 0.100, 0.11, -0.45, 0.026), (0.052, 0.104, 0.12, 0.45, 0.027)):
        p, n = EP.raio(c.bvh_t, Vector((x, 1.0, z)), Vector((0, -1, 0)), -0.006)
        if p is None:
            continue
        d = Vector((math.sin(tx), math.cos(tx), 0.0))
        cr = tubo("cristal", [tuple(p), tuple(p + d * h * 0.62), tuple(p + d * h * 0.88), tuple(p + d * h)],
                  [rad * 0.85, rad, rad * 0.9, 0.003], [rad * 0.85, rad, rad * 0.9, 0.003], segs=6,
                  linhas=[R("gema"), R("gema2"), R("gema")], ref=(0, 0, 1))
        c.add("acess_corpo", cr, 0.007, ang=40)
    # moeda de ouro no peitoral
    p, n = EP.raio(c.bvh_t, Vector((0, 0.300, 0.9)), Vector((0, 0, -1)), 0.020)
    mo2 = moeda("moeda_peito", tuple(p + n * 0.010), tuple(n + Vector((0, 0.15, 0))), 0.040, 0.016, R("ouro2"), R("ouro"))
    c.add("acess_corpo", mo2, 0.006)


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
    arm = SKINS[sk].get("armadura")
    # nomes dos nós: o HD-2D classifica o material pelo nome (cristal -> gema, armadura -> metal)
    nomes = (("corpo", "unicornio_corpo"), ("chifre", "cristal_chifre" if arm else "chifre"),
             ("acess_cabeca", "armadura_cabeca" if arm else "acess_cabeca"), ("acess_mao", "acess_mao"),
             ("acess_corpo", "armadura_corpo" if arm else "acess_corpo"))
    for g, nome in nomes:
        if P[g]:
            nos[nome] = juntar(nome, [o for o, _ in P[g]])
            nos[nome].name = nome
        if contornos[g]:
            cn = "corpo" if g == "corpo" else nome
            nos["contorno_" + cn] = juntar("contorno_" + cn, contornos[g])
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
