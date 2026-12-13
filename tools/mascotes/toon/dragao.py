#!/usr/bin/env python3
"""Dragão (filhote chibi de RPG) em 3D toon, 6 skins, por script (Blender como módulo `bpy`).

Uso:  /tmp/bvenv/bin/python dragao.py -o DIR [--skin ID] [-v]     -> DIR/dragao_<skin>.glb

Mesma técnica de construir_psicopato.py (veja LEIAME.md): tubos/folhas + modificadores, cel shading baked por UV
(rampa dragao_rampa_<skin>.png), contorno por casco invertido, materiais unlit.
Nós: dragao_corpo (corpo + chifres + asas + cauda + garras, partes separadas do tronco), acc_cabeca, acc_mao,
acc_corpo, olho_e (+X) / olho_d (origem no centro) e contorno_<grupo>.
"""
import argparse
import json
import math
import pathlib
import struct
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
EPICOS = ("classico", "fogo", "gelo", "tesouro", "sombrio", "negro", "vermelho")

# ---------------------------------------------------------------- paleta
SOMBRA_MUL = (0.76, 0.72, 0.92)
FUNDA_MUL = (0.52, 0.47, 0.72)
PLANAS = {"preto", "branco", "iris", "rubor", "boca"}      # linhas sem faixas
BRILHO = {"chifre", "ouro", "gema_v", "gema_a", "cristal", "cristal2", "chama", "chama2", "fogo1", "fogo2", "espinho_b",
          "lingua"}

COMUM = ["pele", "barriga", "barriga2", "focinho", "chifre", "asa", "osso", "espinho", "rubor", "preto", "branco", "iris",
         "boca", "lingua"]
BOCA_COR = {"boca": "3B1220", "lingua": "F0708A"}      # interior da boca (escuro) e língua rosada

SKINS = {
    "classico": dict(
        pele="55C45A", barriga="F8EAB6", barriga2="EDD68C", focinho="F6E4A6", chifre="F4E6BC", asa="A5E26E",
        osso="3C9D4B", espinho="F3D878", rubor="FF8DA3", iris="000000", ouro="FFCF3A", ouro2="C9921B"),
    "fogo": dict(
        pele="E8452F", barriga="FFC45E", barriga2="FFA640", focinho="FFB352", chifre="46363A", asa="FF8B38",
        osso="A9261F", espinho="FFB236", rubor="FF7C66", iris="000000", fogo1="FF8A1F", fogo2="FFDB4A"),
    "gelo": dict(
        pele="7CC8F4", barriga="F6FBFF", barriga2="D8EEFB", focinho="E6F4FD", chifre="D2F2FF", asa="CBEAFF",
        osso="4BA2DC", espinho="BBE8FF", rubor="FFB2C9", iris="000000", cristal="97DBFF", cristal2="E4F7FF"),
    "tesouro": dict(
        pele="F5B02E", barriga="FFE8A4", barriga2="FFD87A", focinho="FFE18E", chifre="FFF4CE", asa="F6862B",
        osso="BF5F18", espinho="FFD93F", rubor="FF8A68", iris="000000", ouro="FFD93B", ouro2="C68D10",
        gema_v="E0364B", gema_a="3C83E3", saco="BC8248", cordao="7C4A26"),
    "sombrio": dict(
        pele="6B4AA2", barriga="AE93DB", barriga2="9479CB", focinho="9A80CF", chifre="E9E0F7", asa="4A3280",
        osso="2B1D49", espinho="D3C7EC", rubor="A55CB8", iris="FFE23A", chama="9B5BFF", chama2="EBCBFF"),
    # preto-azulado: a base (faixa clara da rampa) já é azul-escuro legível sobre o contorno preto; as sombras
    # ficam azul-marinho e o brilho vira cinza-azulado/petróleo (BRILHO_CUSTOM), para não virar mancha preta.
    "negro": dict(
        pele="2C4058", barriga="7C8898", barriga2="66727F", focinho="3B5370", chifre="EADFC6", asa="741525",
        osso="223049", espinho="C9BFA6", rubor="B04462", iris="FF2438", chama="C2307A", chama2="FF8A86"),
}
# brilho próprio por skin (faixa mais clara da rampa) em vez do "base clareado 42%"
BRILHO_CUSTOM = {"negro": {"pele": "5C93A8", "barriga": "B4C2D0", "barriga2": "A0AEBE", "focinho": "6BA3B8",
                           "asa": "B02A44", "osso": "4D7A92", "rubor": "D4708A"}}


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mul(c, f):
    return tuple(max(0, min(255, round(c[i] * f[i]))) for i in range(3))


TINTAS = {"negro": ((0.62, 0.70, 0.88), (0.36, 0.42, 0.66)), "tesouro": ((0.86, 0.66, 0.74), (0.66, 0.44, 0.58)), "fogo": ((0.80, 0.62, 0.78), (0.58, 0.40, 0.62))}
SKIN_ATUAL = None


def linha_rampa(nome, hexa):
    base = hexrgb(hexa)
    if nome in PLANAS:
        return (base,) * 4
    brilho = tuple(round(base[i] + (255 - base[i]) * 0.42) for i in range(3)) if nome in BRILHO else base
    brilho = hexrgb(BRILHO_CUSTOM.get(SKIN_ATUAL, {}).get(nome, "")) if nome in BRILHO_CUSTOM.get(SKIN_ATUAL, {}) else brilho
    sm, fm = TINTAS.get(SKIN_ATUAL, (SOMBRA_MUL, FUNDA_MUL))
    return (mul(base, fm), mul(base, sm), base, brilho)


NLIN = 32
TEX_W, TEX_H = 256, 256
LINHA_PX = TEX_H // NLIN
CORTES = (112, 160, 240)
LUZ = Vector((-0.30, 0.80, 0.50)).normalized()
ROW = {}


def preparar_paleta(skin):
    global SKIN_ATUAL
    SKIN_ATUAL = skin
    pal = SKINS[skin]
    nomes = list(COMUM) + [k for k in pal if k not in COMUM]
    # preto/branco fixos
    cores = dict(pal)
    cores["preto"] = "15131A"
    cores["branco"] = "FFFFFF"
    for k, v in BOCA_COR.items():
        cores.setdefault(k, v)
    ROW.clear()
    for i, n in enumerate(nomes):
        ROW[n] = i
    assert len(nomes) <= NLIN
    return nomes, cores


def gerar_textura(caminho, nomes, cores):
    img = Image.new("RGB", (TEX_W, TEX_H), (255, 0, 255))
    px = img.load()
    for nome in nomes:
        r = ROW[nome]
        c4 = linha_rampa(nome, cores[nome])
        for x in range(TEX_W):
            faixa = sum(x >= c for c in CORTES)
            for y in range(LINHA_PX):
                px[x, TEX_H - 1 - (r * LINHA_PX + y)] = c4[faixa]
    img.save(caminho)


# ---------------------------------------------------------------- geometria (helpers copiados do psicopato)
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
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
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


def projetar_atras(bvh, x, y):
    hit = bvh.ray_cast(V((x, y, -2.0)), Vector((0, -1, 0)))
    if hit[0] is None:
        return Vector((x, y, -0.1)), Vector((0, 0, -1))
    return G(hit[0]), G(hit[1])


def uv_toon(ob, ang=55):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    lim = math.radians(ang)
    L = V(LUZ)
    for f in bm.faces:
        v = (f.material_index + 0.5) / NLIN
        for l in f.loops:
            acc = Vector()
            for g in l.vert.link_faces:
                if g.normal.length > 1e-6 and f.normal.length > 1e-6 and g.normal.angle(f.normal) < lim:
                    acc += g.normal * g.calc_area()
            n = acc.normalized() if acc.length > 0 else (f.normal if f.normal.length > 1e-6 else Vector((0, 0, 1)))
            l[uv].uv = (min(1.0, max(0.0, (n.dot(L) + 1) * 0.5)), v)
    bm.to_mesh(me); bm.free()


def uv_const(ob, u=0.7):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (u, (f.material_index + 0.5) / NLIN)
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
    h = objeto(nome, bm)
    n = ntris(ob)
    ratio = 0.2 if n > 800 else (0.35 if n > 200 else 0.6)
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


# ---------------------------------------------------------------- peças do dragão
def R(n):
    return ROW[n]


def unit(v):
    return Vector(v).normalized()


def espinho(nome, base, dire, comp, raio, row, segs=8, liso=False):
    segs = min(segs, 7) if not liso else segs
    d = unit(dire)
    pts = [tuple(Vector(base) - d * 0.012), tuple(Vector(base) + d * comp * 0.5), tuple(Vector(base) + d * comp)]
    ob = tubo(nome, pts, [raio, raio * 0.55, raio * 0.04], [raio, raio * 0.55, raio * 0.04], segs=segs,
              linhas=[row, row])
    if liso:
        subdiv(ob, 1); aplicar(ob)
    return ob


def cristal(nome, base, dire, comp, raio, row):
    d = unit(dire)
    b = Vector(base)
    pts = [tuple(b - d * 0.008), tuple(b + d * comp * 0.62), tuple(b + d * comp)]
    return tubo(nome, pts, [raio, raio, raio * 0.02], [raio, raio, raio * 0.02], segs=6, linhas=[row, row])


def chama(nome, base, h, w, row, inclin=0.0, torcer=0.0, segs=10):
    s = [0.0, 0.16, 0.38, 0.6, 0.8, 1.0]
    rp = [0.6, 1.0, 0.92, 0.6, 0.28, 0.02]
    pts = [(base[0] + inclin * h * si + torcer * h * si * si, base[1] + h * si, base[2]) for si in s]
    return tubo(nome, pts, [w * r for r in rp], [w * r * 0.9 for r in rp], segs=8, linhas=[row] * 5)


def disco(nome, c, eixo, raio, esp, rows, segs=12):
    a = unit(eixo)
    c = Vector(c)
    pts = [tuple(c - a * esp), tuple(c - a * esp * 0.6), tuple(c + a * esp * 0.6), tuple(c + a * esp)]
    r = [raio * 0.84, raio, raio, raio * 0.84]
    return tubo(nome, pts, r, r, segs=segs, linhas=rows)


def elipsoide_sup(bm, centro, n, raios, row, corte_topo=None, off=(0, 0, 0)):
    """Elipsoide orientado pela normal n (z local = n), centro em glTF. Devolve nada (adiciona ao bm)."""
    n = unit(n)
    xa = Vector((0, 1, 0)).cross(n)
    if xa.length < 1e-4:
        xa = Vector((1, 0, 0))
    xa.normalize()
    ya = n.cross(xa).normalized()
    M = Matrix(((xa.x, ya.x, n.x), (xa.y, ya.y, n.y), (xa.z, ya.z, n.z)))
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


def decal(nome, bvh, x, y, raios, row, folga=0.0, aprof=0.002):
    p, n = projetar(bvh, x, y, 0.0)
    bm = bmesh.new()
    elipsoide_sup(bm, p - n * aprof, n, raios, row)
    ob = objeto(nome, bm)
    uv_const(ob)
    return ob


def risco(nome, bvh, pts2d, raio, row, folga=0.004, segs=6):
    P = []
    for x, y in pts2d:
        p, n = projetar(bvh, x, y, folga)
        P.append(tuple(p))
    ob = tubo(nome, P, [raio] * len(P), [raio] * len(P), segs=segs, linhas=[row] * (len(P) - 1))
    uv_const(ob)
    return ob



# ---------------------------------------------------------------- boca (mandibula articulada) e cabeça maior
HEAD_OBS = []          # objetos que crescem junto com a cabeça (escalar_cabeca)
DOBRADICA = {}         # skin -> ponto (glTF) da dobradiça da mandibula (canto de trás da boca)


def elipsoide_eixos(bm, centro, raios, row, u=10, v=6):
    """Elipsoide alinhado aos eixos glTF (x, y, z) com centro `centro`."""
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=u, v_segments=v, radius=1.0)
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    mp = {}
    for vv in tmp.verts:
        q = Vector((vv.co.x * raios[0], vv.co.z * raios[1], vv.co.y * raios[2])) + Vector(centro)
        mp[vv] = bm.verts.new(V(q))
    for f in tmp.faces:
        nf = bm.faces.new([mp[vv] for vv in f.verts])
        nf.material_index = row
    tmp.free()


def partir_objeto(ob, co, n, banda, row_banda, row_tampa):
    """Divide `ob` pelo plano (ponto `co`, normal `n`, glTF). Devolve (acima, abaixo): dois sólidos fechados por tampas
    `row_tampa` (interior escuro da boca). As faces a menos de `banda` do corte ganham `row_banda` (linha escura que
    vira o traço da boca, mesmo antes das linhas internas)."""
    c = V(co)
    nb = V(n).normalized()
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for off in (0.0, banda, -banda):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-7, plane_co=c + nb * off, plane_no=nb,
                               clear_inner=False, clear_outer=False)
    bm.faces.ensure_lookup_table()
    ds = []
    for f in bm.faces:
        d = (f.calc_center_median() - c).dot(nb)
        ds.append(d)
        if abs(d) < banda * 0.999:
            f.material_index = row_banda
    res = []
    for sinal in (1, -1):
        b2 = bm.copy()
        b2.faces.ensure_lookup_table()
        apagar = [b2.faces[i] for i, d in enumerate(ds) if d * sinal < 0]
        bmesh.ops.delete(b2, geom=apagar, context="FACES")
        borda = [e for e in b2.edges if e.is_boundary]
        r = bmesh.ops.holes_fill(b2, edges=borda, sides=max(3, len(borda)))
        for f in r["faces"]:
            f.material_index = row_tampa
        bmesh.ops.recalc_face_normals(b2, faces=b2.faces)
        res.append(objeto(ob.name + ("_sup" if sinal > 0 else "_inf"), b2))
    bm.free()
    return res[0], res[1]


def escalar_cabeca(partes, olhos_def, s, piv, extra=()):
    """Cresce a cabeça (e tudo que está nela) `s` vezes em torno de `piv` (pescoço)."""
    piv = Vector(piv)
    obs = list(HEAD_OBS) + [o for o, _ in partes["acc_cabeca"]] + [o for o, _ in partes.get("mandibula", [])]
    vistos = set()   # a mandibula também está em HEAD_OBS: não escalar duas vezes
    obs = [o for o in obs if not (o.name in vistos or vistos.add(o.name))]
    for ob in obs:
        for v in ob.data.vertices:
            v.co = V(piv + (G(v.co) - piv) * s)
    olhos_def[:] = [(l, piv + (p - piv) * s, n) for l, p, n in olhos_def]
    return piv


def cabeca_ponto(p, s, piv):
    return Vector(piv) + (Vector(p) - Vector(piv)) * s


# ---------------------------------------------------------------- construção
def construir(skin, verbose=False):
    cfg = CONFIG[skin]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    partes = {"corpo": [], "acc_cabeca": [], "acc_mao": [], "acc_corpo": [], "mandibula": []}
    olhos_def = []
    HEAD_OBS.clear()

    def add(grupo, ob, t, const=False, head=False):
        if not const:
            uv_toon(ob)
        partes[grupo].append((ob, t))
        if head:
            HEAD_OBS.append(ob)
        return ob

    def suave(ob, n=1):
        subdiv(ob, n); aplicar(ob)
        return ob

    # --- cabeça
    ys = [0.455, 0.49, 0.54, 0.60, 0.66, 0.72, 0.78, 0.83, 0.865, 0.885]
    rx = [0.10, 0.15, 0.188, 0.208, 0.218, 0.218, 0.205, 0.175, 0.12, 0.05]
    rz = [0.09, 0.13, 0.168, 0.186, 0.192, 0.19, 0.18, 0.155, 0.11, 0.045]
    zo = [0.0, 0.0, 0.01, 0.02, 0.025, 0.025, 0.02, 0.01, 0.0, 0.0]
    cab = tubo("cabeca", [(0, y, z) for y, z in zip(ys, zo)], rx, rz, segs=18, linhas=[R("pele")] * 9)
    suave(cab)
    add("corpo", cab, 0.012, head=True)

    # --- focinho curto e largo
    foc = tubo("focinho", [(0, 0.597 - 0.004 * i, z) for i, z in enumerate((0.12, 0.19, 0.25, 0.295, 0.322))],
               [0.108, 0.106, 0.098, 0.082, 0.048], [0.088, 0.084, 0.076, 0.060, 0.034], segs=16,
               linhas=[R("focinho")] * 4, ref=(0, 1, 0))
    suave(foc)
    bvh_cara = bvh_de(cab, foc)
    # boca: o focinho é cortado num plano horizontal; a metade de baixo vira a "mandibula" (objeto próprio, dobradiça no
    # canto de trás da boca); as duas tampas do corte são o interior escuro da boca
    bx, by, bs, _ = cfg["boca"]
    ybo = by - 0.45 * bs
    sup, inf = partir_objeto(foc, (0, ybo, 0.2), (0, 1, 0), 0.0045, R("boca"), R("boca"))
    bpy.data.objects.remove(foc)
    add("corpo", sup, 0.010, head=True)
    add("mandibula", inf, 0.009, head=True)
    DOBRADICA["p"] = Vector((0.0, ybo, 0.125))
    cav = bmesh.new()
    elipsoide_eixos(cav, (0.0, ybo, 0.175), (0.072, 0.034, 0.055), R("boca"))
    add("corpo", objeto("cavidade", cav), 0.0, const=True, head=True)
    lg = bmesh.new()
    elipsoide_eixos(lg, (0.0, ybo - 0.002, 0.215), (0.046, 0.016, 0.085), R("lingua"))
    add("mandibula", objeto("lingua", lg), 0.0, head=True)

    # --- tronco (pera)
    cy = [0.085, 0.13, 0.20, 0.28, 0.36, 0.43, 0.49, 0.53]
    crx = [0.14, 0.18, 0.20, 0.20, 0.18, 0.15, 0.12, 0.09]
    crz = [0.12, 0.16, 0.18, 0.18, 0.165, 0.14, 0.11, 0.08]
    tro = tubo("tronco", [(0, y, 0.0) for y in cy], crx, crz, segs=20, linhas=[R("pele")] * 7)
    suave(tro)
    add("corpo", tro, 0.012)
    bvh_tronco = bvh_de(tro)
    bvh_costas = bvh_de(tro, cab)

    # --- barriga: placas (faixas alternadas) projetadas na frente do tronco
    nplacas = 6
    y0, y1 = 0.115, 0.455
    for i in range(nplacas):
        ya = lerp(y0, y1, i / nplacas)
        yb = lerp(y0, y1, (i + 1) / nplacas) + 0.004

        def placa(s, t, ya=ya, yb=yb):
            y = lerp(ya, yb, t)
            u = (y - y0) / (y1 - y0)
            w = 0.135 * math.sin(math.pi * min(1.0, 0.1 + 0.9 * u)) ** 0.6 * (1.0 - 0.15 * u) + 0.02
            x = lerp(-1, 1, s) * w
            p, n = projetar(bvh_tronco, x, y, 0.004)
            return tuple(p + n * 0.0)
        pl = folha("placa", placa, 6, 2, R("barriga") if i % 2 == 0 else R("barriga2"))
        solidify(pl, 0.005); aplicar(pl)
        add("corpo", pl, 0.0)

    # --- pernas e pés
    for lado in (1, -1):
        x = 0.10 * lado
        per = tubo("perna", [(x, 0.18, 0.02), (x * 1.02, 0.10, 0.04), (x * 1.05, 0.045, 0.05)],
                   [0.078, 0.072, 0.068], [0.074, 0.07, 0.066], segs=12, linhas=[R("pele")] * 2)
        suave(per)
        add("corpo", per, 0.010)
        xp = x * 1.05
        pe = tubo("pe", [(xp, 0.034, z) for z in (-0.02, 0.04, 0.10, 0.15, 0.178)],
                  [0.062, 0.078, 0.080, 0.066, 0.034], [0.034, 0.036, 0.034, 0.028, 0.016], segs=12,
                  linhas=[R("pele")] * 4, ref=(0, 1, 0))
        suave(pe)
        add("corpo", pe, 0.010)
        for dx in (-0.04, 0.0, 0.04):
            g = espinho("garra", (xp + dx * 0.9, 0.034, 0.165), (dx * 1.4, -0.08, 1.0), 0.055, 0.019, R("chifre"),
                        segs=8)
            add("corpo", g, 0.006)

    # --- braços (T-pose leve) com mãos e garras
    maos = {}
    for lado in (1, -1):
        cam = [(0.12 * lado, 0.405, 0.02), (0.20 * lado, 0.395, 0.045), (0.275 * lado, 0.365, 0.075),
               (0.335 * lado, 0.33, 0.10), (0.36 * lado, 0.315, 0.108)]
        r = [0.062, 0.058, 0.052, 0.052, 0.036]
        bra = tubo("braco", cam, r, r, segs=12, linhas=[R("pele")] * 4)
        suave(bra)
        add("corpo", bra, 0.010)
        maos[lado] = Vector(cam[-1])
        for k in (-1, 0, 1):
            d = (1.0 * lado, -0.35 - 0.15 * abs(k), 0.9 * 1.0 + 0.0)
            d = (0.35 * lado + 0.0, -0.55, 0.65 * 1.0)
            d = (0.55 * lado, -0.35 - 0.12 * abs(k), 0.25 + 0.55 * k * 0.6 + 0.4)
            base = (cam[-1][0] + 0.0, cam[-1][1] - 0.004, cam[-1][2] + 0.026 * k)
            g = espinho("garra", base, (0.9 * lado, -0.35, 0.55 * k + 0.25), 0.05, 0.014, R("chifre"), segs=8)
            add("corpo", g, 0.006)

    # --- orelhas / nadadeiras laterais
    o = cfg["orelha"]
    for lado in (1, -1):
        pts = [(0.19 * lado, 0.69, -0.015), (0.245 * lado, 0.725 + 0.2 * o[1], -0.05),
               (0.30 * lado, 0.76 + o[1], -0.09 - 0.02), ((0.30 + o[0]) * lado, 0.79 + 1.4 * o[1], -0.13)]
        ore = tubo("orelha", pts, [0.050 + 0.2 * o[1], 0.040 + 0.2 * o[1], 0.022, 0.004], [0.013, 0.012, 0.009, 0.003], segs=10,
                   linhas=[R("asa")] * 3)
        suave(ore)
        add("corpo", ore, 0.008, head=True)

    # --- chifres (curvos)
    for lado in (1, -1):
        pts, rr = cfg["chifre"]
        P = [(x * lado, y, z) for x, y, z in pts]
        if cfg.get("cristal_chifre"):
            ch = tubo("chifre", P, rr, rr, segs=6, linhas=[R("chifre")] * (len(P) - 1))
            add("corpo", ch, 0.008, head=True)
        else:
            ch = tubo("chifre", P, rr, rr, segs=12, linhas=[R("chifre")] * (len(P) - 1))
            suave(ch)
            add("corpo", ch, 0.009, head=True)
    # chifres do queixo
    if cfg.get("queixo"):
        for lado in (1, -1):
            ch = espinho("queixo", (0.17 * lado, 0.56, 0.08), (1.0 * lado, -0.1, -0.7), cfg["queixo"], 0.024,
                         R("chifre"), segs=10)
            add("corpo", ch, 0.007, head=True)

    # --- asas membranosas
    w = cfg["asa"]
    for lado in (1, -1):
        def M(p):
            return (p[0] * lado, p[1], p[2])
        Rr, Wr, A = w["raiz"], w["pulso"], w["inner"]
        tips = w["pontas"]
        perim = [M(t) for t in tips] + [M(A), M((Rr[0] + 0.03, Rr[1] - 0.03, Rr[2] - 0.02))]
        Wm = M(Wr)
        nseg = len(perim) - 1
        per = 5

        def mem(s, t):
            sg = s * nseg
            i = min(int(sg), nseg - 1)
            u = sg - i
            a, b = Vector(perim[i]), Vector(perim[i + 1])
            p = a.lerp(b, u)
            sag = w["sag"] * math.sin(math.pi * u) * (1.0 if i < len(tips) - 1 else 0.35)
            p = p + (Vector(Wm) - p) * sag
            q = Vector(Wm) + (p - Vector(Wm)) * t
            q.z += 0.02 * math.sin(math.pi * t) * math.sin(math.pi * s)
            return tuple(q)
        me = folha("membrana", mem, nseg * per, 3, R("asa"))
        solidify(me, 0.008); bevel(me, 0.0025); aplicar(me)
        add("corpo", me, 0.007)
        # osso do braço da asa + dedos
        Rm = Vector(M(Rr))
        cot = Vector(M(w["cotovelo"]))
        ab = tubo("asa_osso", [tuple(Rm), tuple(cot), tuple(Vector(Wm))], [0.040, 0.030, 0.024], [0.040, 0.030, 0.024],
                  segs=8, linhas=[R("osso")] * 2)
        suave(ab)
        add("corpo", ab, 0.007)
        for t in tips:
            tm = Vector(M(t))
            mid = Vector(Wm).lerp(tm, 0.5) + Vector((0, 0, 0.0))
            dd = tm - Vector(Wm)
            mid += Vector((-dd.y, dd.x * 0.0, 0)) * 0.05
            dedo = tubo("asa_dedo", [tuple(Wm), tuple(mid), tuple(tm)], [0.019, 0.013, 0.004], [0.019, 0.013, 0.004], segs=8,
                        linhas=[R("osso")] * 2)
            add("corpo", dedo, 0.005)
        # garra do pulso
        gp = espinho("asa_garra", tuple(Vector(Wm) + Vector((0.01 * lado, 0.01, 0.01))),
                     (0.3 * lado, 0.6, 1.0), 0.06, 0.02, R("chifre"), segs=8)
        add("corpo", gp, 0.006)

    # --- cauda
    tp = cfg["cauda"]
    tr = [0.078, 0.071, 0.061, 0.050, 0.038, 0.027, 0.014]
    cauda = tubo("cauda", tp, tr, tr, segs=14, linhas=[R("pele")] * 6)
    suave(cauda)
    add("corpo", cauda, 0.011)
    tip = Vector(tp[-1])
    tdir = (Vector(tp[-1]) - Vector(tp[-2])).normalized()

    # ponta da cauda (nadadeira) por skin
    ponta = cfg.get("ponta_cauda")
    if ponta == "losango":
        L, Wd = cfg.get("ponta_tam", (0.14, 0.07))
        side = tdir.cross(Vector((0, 0, 1))).normalized()
        if side.length < 0.1:
            side = Vector((1, 0, 0))
        b = tip - tdir * 0.01
        pts = [tuple(b), tuple(b + tdir * 0.3 * L + side * Wd), tuple(b + tdir * L), tuple(b + tdir * 0.3 * L - side * Wd)]
        pts2 = [tuple(b), tuple(b + tdir * 0.3 * L - side * Wd), tuple(b + tdir * L), tuple(b + tdir * 0.3 * L + side * Wd)]
        sp = poligonos("ponta", [pts], [R("asa")])
        solidify(sp, 0.012); bevel(sp, 0.003); aplicar(sp)
        add("corpo", sp, 0.007)

    # --- espinhos dorsais (cabeça -> cauda)
    ed = cfg["dorsal"]
    ysd = [(0.80, 0.9), (0.715, 1.0), (0.63, 0.95), (0.45, 0.9), (0.365, 1.0), (0.28, 0.95), (0.20, 0.85)]
    for i, (yy, k) in enumerate(ysd):
        p, n = projetar_atras(bvh_costas, 0.0, yy)
        cabeca_ = yy > 0.6
        d = unit(n * (0.55 if cabeca_ else 0.8) + Vector((0, 1.0, 0)))
        k = k * (1.5 if cabeca_ else 1.0)
        if cfg.get("dorsal_cristal"):
            e = cristal("dorsal", tuple(p), d, ed[0] * k, ed[1] * k * 0.95, R("espinho"))
        else:
            e = espinho("dorsal", tuple(p), d, ed[0] * k, ed[1] * k * 1.2, R("espinho"), segs=8)
        add("corpo", e, 0.006, head=cabeca_)
    for i in range(2, 6):
        p = Vector(tp[i]) + Vector((0, tr[i] * 0.85, 0))
        k = 1.0 - 0.13 * i
        d = Vector((0, 1.0, 0.15 if i < 4 else 0.0)).normalized()
        if cfg.get("dorsal_cristal"):
            e = cristal("dorsal_c", tuple(p), d, ed[0] * k * 0.9, ed[1] * k * 0.95, R("espinho"))
        else:
            e = espinho("dorsal_c", tuple(p), d, ed[0] * k * 0.9, ed[1] * k, R("espinho"), segs=8)
        add("corpo", e, 0.006)

    # --- rosto: olhos, focinho, boca
    for lado in (1, -1):
        add("corpo", decal("narina", bvh_cara, 0.034 * lado, 0.606, (0.012, 0.008, 0.01), R("preto")), 0.0, True, True)
        add("corpo", decal("rubor", bvh_cara, 0.158 * lado, 0.605, (0.040, 0.025, 0.012), R("rubor")), 0.0, True, True)
    mouth = cfg["boca"]
    # cantinhos da boca (sorriso): dois traços curtos subindo nas laterais do corte
    for lado in (1, -1):
        pts = [(mouth[0] * 1.02 * lado, ybo + 0.001), (mouth[0] * 1.22 * lado, ybo + 0.004),
               (mouth[0] * 1.38 * lado, ybo + 0.014)]
        add("corpo", risco("sorriso", bvh_cara, pts, 0.0046, R("preto"), 0.0015, segs=5), 0.0, True, True)
    if cfg.get("presas"):
        for lado in (1, -1):
            xx = mouth[0] * 0.80 * lado
            p, n = projetar(bvh_cara, xx, ybo + 0.003, 0.0)
            pr = espinho("presa", tuple(p + n * 0.014 + Vector((0, 0.008, 0))), (0.0, -1.0, 0.9), 0.042, 0.0125,
                         R("branco"), segs=8)
            add("corpo", pr, 0.0045, head=True)
    # sobrancelhas
    sb = cfg.get("sobrancelha")
    if sb:
        for lado in (1, -1):
            pts = [(x * lado, y) for x, y in sb]
            add("corpo", risco("sobr", bvh_cara, pts, cfg.get("sobr_esp", 0.0105) * 1.1, R("preto"), 0.0), 0.0, True, True)

    # olhos: (centro, normal) calculados; malhas criadas depois
    for lado in (1, -1):
        p, n = projetar(bvh_cara, 0.098 * lado, cfg["olho_y"], 0.0)
        olhos_def.append((lado, p, n))

    # ---------------- acessórios
    for fn in cfg.get("acessorios", []):
        fn(partes, add, maos, tp, bvh_cara)

    # cabeça maior (mais carisma): tudo que está nela cresce em torno do pescoço
    global ESC_CAB
    ESC_CAB = cfg.get("cabeca", 1.12)
    piv = escalar_cabeca(partes, olhos_def, ESC_CAB, (0.0, 0.50, 0.0))
    DOBRADICA["p"] = cabeca_ponto(DOBRADICA["p"], ESC_CAB, piv)
    return partes, olhos_def, cfg


# ---------------------------------------------------------------- acessórios por skin
def acc_moeda(partes, add, maos, tp, bvh):
    c = maos[-1] + Vector((-0.005, 0.07, 0.065))
    moeda = disco("moeda", tuple(c), (0.0, 0.25, 1.0), 0.095, 0.016, [R("ouro"), R("ouro2"), R("ouro")])
    suave_ = lambda o: (subdiv(o, 1), aplicar(o))
    add("acc_mao", moeda, 0.007)
    em = disco("moeda_em", tuple(c + Vector((0, 0.004, 0.017))), (0.0, 0.25, 1.0), 0.062, 0.005,
               [R("ouro2"), R("ouro2"), R("ouro2")], segs=14)
    add("acc_mao", em, 0.0)


def fogueira(add, grupo, base, esc, r_ext, r_int, t_ext=0.008):
    """Chama de 3 línguas (externa) + miolo (interna). base glTF, esc = escala."""
    b = Vector(base)
    for dx, h, w, inc, tor in ((0.0, 0.24, 0.062, 0.0, -0.22), (-0.045, 0.14, 0.04, -0.35, -0.25),
                                (0.047, 0.16, 0.042, 0.4, 0.3)):
        add(grupo, chama("lingua", tuple(b + Vector((dx * esc, 0, 0))), h * esc, w * esc, r_ext, inclin=inc, torcer=tor), t_ext)
    add(grupo, chama("miolo", tuple(b + Vector((0, 0.002, 0.022 * esc))), 0.13 * esc, 0.035 * esc, r_int, torcer=-0.15), 0.0)


def acc_fogo(partes, add, maos, tp, bvh):
    c = maos[-1] + Vector((-0.01, 0.02, 0.06))
    fogueira(add, "acc_mao", tuple(c), 0.95, R("fogo1"), R("fogo2"))
    # tufo de chamas na cabeça
    for dx, h, inc in ((-0.05, 0.11, -0.25), (0.0, 0.16, 0.0), (0.05, 0.11, 0.25)):
        f = chama("tufo", (dx, 0.86, 0.0), h, 0.04, R("fogo1"), inclin=inc, torcer=inc * 0.6)
        add("acc_cabeca", f, 0.007)
    add("acc_cabeca", chama("tufo_i", (0.0, 0.862, 0.016), 0.09, 0.022, R("fogo2")), 0.0)
    # chama na ponta da cauda
    tip = Vector(tp[-1]) + Vector((0, 0.01, 0))
    fogueira(add, "acc_corpo", tuple(tip), 0.8, R("fogo1"), R("fogo2"))


def acc_gelo(partes, add, maos, tp, bvh):
    c = maos[-1] + Vector((-0.01, 0.045, 0.045))
    add("acc_mao", cristal("cristal", tuple(c), (0.0, 1.0, 0.1), 0.17, 0.040, R("cristal")), 0.007)
    add("acc_mao", cristal("cristal", tuple(c + Vector((-0.03, 0, 0.01))), (-0.6, 1.0, 0.1), 0.10, 0.028, R("cristal2")), 0.006)
    add("acc_mao", cristal("cristal", tuple(c + Vector((0.03, 0, 0.01))), (0.6, 1.0, 0.1), 0.115, 0.028, R("cristal")), 0.006)
    # coroa de cristais na cabeça
    for dx, h, inc, r in ((0.0, 0.15, 0.0, 0.034), (-0.055, 0.10, -0.55, 0.026), (0.055, 0.11, 0.55, 0.026),
                          (0.0, 0.09, 0.0, 0.024)):
        z = 0.0 if r > 0.025 and h > 0.095 else -0.06
        add("acc_cabeca", cristal("cris", (dx, 0.865, z), (inc, 1.0, 0.0 if z == 0 else -0.5), h, r, R("cristal2") if dx == 0 else R("cristal")), 0.007)
    # cristal na ponta da cauda
    tip = Vector(tp[-1]); d = (tip - Vector(tp[-2])).normalized()
    add("acc_corpo", cristal("cris_cauda", tuple(tip), tuple(d + Vector((0, 0.5, 0))), 0.13, 0.04, R("cristal")), 0.007)
    add("acc_corpo", cristal("cris_cauda2", tuple(tip), tuple(d + Vector((-0.5, 0.2, 0.5))), 0.08, 0.028, R("cristal2")), 0.006)


def acc_tesouro(partes, add, maos, tp, bvh):
    # coroa: anel com pontas (folha + solidify)
    y0, h = 0.832, 0.040

    def coroa(s, t):
        a = 2 * math.pi * s
        tri = 1 - abs(2 * ((s * 6) % 1.0) - 1)
        H = h * (1 + 1.15 * tri ** 1.2)
        return (0.162 * math.sin(a) * (1 + 0.04 * t), y0 + t * H, 0.0 + 0.150 * math.cos(a) * (1 + 0.04 * t) + 0.012)
    co = folha("coroa", coroa, 36, 2, R("ouro"))
    solidify(co, 0.014); aplicar(co)
    add("acc_cabeca", co, 0.008)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        pos = (0.162 * 1.04 * math.sin(a), y0 + h * 2.15 + 0.006, 0.150 * 1.04 * math.cos(a) + 0.012)
        b = tubo("bolinha", [(pos[0], pos[1] - 0.012, pos[2]), (pos[0], pos[1], pos[2]), (pos[0], pos[1] + 0.012, pos[2])],
                 [0.012, 0.018, 0.009], [0.012, 0.018, 0.009], segs=8, linhas=[R("gema_v")] * 2)
        subdiv(b, 1); aplicar(b)
        add("acc_cabeca", b, 0.005)
    # gema grande na frente
    gem = tubo("gema", [(0.0, y0 + 0.022, 0.176), (0.0, y0 + 0.022, 0.184), (0.0, y0 + 0.022, 0.19)],
               [0.020, 0.024, 0.012], [0.026, 0.030, 0.016], segs=10, linhas=[R("gema_a")] * 2, ref=(0, 1, 0))
    subdiv(gem, 1); aplicar(gem)
    add("acc_cabeca", gem, 0.005)
    # saco de moedas na mão
    c = maos[-1] + Vector((-0.012, 0.0, 0.04))
    ys = [0.0, 0.035, 0.075, 0.11, 0.135, 0.15, 0.175]
    rr = [0.055, 0.088, 0.092, 0.060, 0.032, 0.046, 0.066]
    saco = tubo("saco", [(c.x, c.y + y + 0.01, c.z) for y in ys], rr, rr, segs=16,
                linhas=[R("saco")] * 3 + [R("saco"), R("cordao"), R("saco")])
    pass
    add("acc_mao", saco, 0.008)
    em = disco("emblema", (c.x, c.y + 0.075, c.z + 0.089), (0, 0.0, 1.0), 0.04, 0.004, [R("ouro")] * 3, segs=14)
    add("acc_mao", em, 0.004)
    # pilha de moedas aos pés
    mont = tubo("monte", [(0.0, 0.0, 0.03), (0.0, 0.03, 0.03), (0.0, 0.06, 0.03), (0.0, 0.082, 0.03)],
                [0.31, 0.30, 0.25, 0.16], [0.28, 0.27, 0.22, 0.13], segs=20, linhas=[R("ouro")] * 3)
    pass
    add("acc_corpo", mont, 0.010)
    for i, (ang, rad, inc) in enumerate(((0.3, 0.27, 0.9), (1.3, 0.27, 0.8), (2.4, 0.27, 0.9),
                                          (3.4, 0.27, 0.8), (4.4, 0.27, 1.0), (5.4, 0.27, 0.8))):
        cx, cz = rad * 0.98 * math.sin(ang), 0.03 + rad * 0.86 * math.cos(ang)
        if abs(cz) < 0.15 and abs(cx) < 0.17:
            continue
        ax = (math.sin(ang) * 0.5, 0.8, math.cos(ang) * 0.5)
        add("acc_corpo", disco("moeda", (cx, 0.085, cz), ax, 0.052, 0.010, [R("ouro"), R("ouro2"), R("ouro")], segs=14), 0.006)
    for cx, cz in ((-0.2, 0.2), (0.22, 0.17)):
        add("acc_corpo", disco("moeda", (cx, 0.088, cz), (0.1, 1.0, 0.1), 0.05, 0.010, [R("ouro"), R("ouro2"), R("ouro")], segs=14), 0.006)


def acc_sombrio(partes, add, maos, tp, bvh):
    c = maos[-1] + Vector((-0.01, 0.02, 0.06))
    fogueira(add, "acc_mao", tuple(c), 1.2, R("chama"), R("chama2"))
    # colar de espinhos
    for k in range(7):
        a = math.radians(-70 + k * 23.3)
        pos = (0.14 * math.sin(a), 0.47, 0.115 * math.cos(a) + 0.015)
        d = (math.sin(a) * 0.9, -0.3, math.cos(a) * 0.9 + 0.2)
        add("acc_corpo", espinho("colar", pos, d, 0.055, 0.020, R("espinho")), 0.006)


def acc_negro(partes, add, maos, tp, bvh):
    # brasa roxa-avermelhada na mão (maior que a do sombrio; as narinas ficam limpas, a chama lá virava "espeto" no focinho)
    c = maos[-1] + Vector((-0.01, 0.02, 0.06))
    fogueira(add, "acc_mao", tuple(c), 1.2, R("chama"), R("chama2"))
    # gola de placas na nuca/peito: pontas curtas ao redor do pescoço
    for k in range(9):
        a = math.radians(-100 + k * 25)
        pos = (0.15 * math.sin(a), 0.468, 0.12 * math.cos(a) + 0.012)
        d = (math.sin(a) * 0.9, -0.15, math.cos(a) * 0.9 + 0.1)
        add("acc_corpo", espinho("gola", pos, d, 0.045, 0.019, R("osso")), 0.006)


# ---------------------------------------------------------------- configuração por skin
def asa_cfg(esc=1.0, dedos=3, alt=0.0, sag=0.22, abre=0.8):
    R_ = (0.09, 0.455, -0.115)
    W = (0.30, 0.64 + alt * 0.4, -0.18)
    pts3 = [(0.47 * abre, 0.80 + alt, -0.24), (0.55 * abre, 0.62 + alt * 0.4, -0.26), (0.47 * abre, 0.43, -0.24)]
    if dedos == 4:
        pts3 = [(0.43 * abre, 0.84 + alt, -0.23), (0.56 * abre, 0.70 + alt * 0.7, -0.26), (0.57 * abre, 0.53, -0.26),
                (0.46 * abre, 0.40, -0.24)]
    pts3 = [tuple(W[i] + (p[i] - W[i]) * (esc if i < 2 else 1.0) for i in range(3)) for p in pts3]
    return dict(raiz=R_, cotovelo=(0.19, 0.57 + alt * 0.2, -0.15), pulso=W, pontas=pts3, inner=(0.12, 0.30, -0.215),
                sag=sag)


TAIL_BASE = [(0.0, 0.18, -0.12), (0.0, 0.135, -0.22), (0.04, 0.105, -0.33), (0.13, 0.095, -0.41),
             (0.245, 0.12, -0.44), (0.33, 0.185, -0.425), (0.375, 0.27, -0.38)]
TAIL_SOMB = [(0.0, 0.18, -0.12), (0.0, 0.14, -0.23), (0.03, 0.115, -0.35), (0.10, 0.11, -0.46),
             (0.21, 0.14, -0.53), (0.30, 0.20, -0.52), (0.345, 0.285, -0.47)]

CONFIG = {
    "classico": dict(
        orelha=(0.05, 0.0), olho_y=0.70, boca=(0.06, 0.571, 0.016, 0.0), dorsal=(0.065, 0.032),
        chifre=([(0.105, 0.845, 0.01), (0.125, 0.89, 0.0), (0.14, 0.935, -0.03), (0.138, 0.97, -0.075)],
                [0.042, 0.036, 0.024, 0.004]),
        asa=asa_cfg(0.95), cauda=TAIL_BASE, ponta_cauda="losango", ponta_tam=(0.15, 0.07),
        acessorios=[acc_moeda]),
    "fogo": dict(
        orelha=(0.07, 0.01), olho_y=0.70, boca=(0.062, 0.575, 0.012, 0.0), dorsal=(0.085, 0.036), presas=True,
        sobrancelha=[(0.152, 0.775), (0.12, 0.762), (0.09, 0.752), (0.058, 0.738)], queixo=0.07,
        chifre=([(0.105, 0.835, 0.0), (0.145, 0.885, -0.02), (0.185, 0.94, -0.07), (0.205, 0.995, -0.15), (0.19, 1.03, -0.24)],
                [0.052, 0.046, 0.034, 0.018, 0.004]),
        asa=asa_cfg(1.15, alt=0.04, sag=0.18), cauda=TAIL_BASE,
        acessorios=[acc_fogo]),
    "gelo": dict(
        orelha=(0.04, 0.0), olho_y=0.70, boca=(0.05, 0.573, 0.010, 0.0), dorsal=(0.095, 0.034), dorsal_cristal=True,
        cristal_chifre=True, sobrancelha=[(0.145, 0.762), (0.118, 0.769), (0.09, 0.768), (0.062, 0.76)], sobr_esp=0.008,
        chifre=([(0.12, 0.83, 0.0), (0.15, 0.88, -0.01), (0.175, 0.945, -0.04), (0.19, 1.0, -0.08)],
                [0.050, 0.047, 0.032, 0.003]),
        asa=asa_cfg(1.0, sag=0.1), cauda=TAIL_BASE,
        acessorios=[acc_gelo]),
    "tesouro": dict(
        orelha=(0.04, 0.0), olho_y=0.70, boca=(0.058, 0.572, 0.012, 0.012), dorsal=(0.07, 0.032),
        sobrancelha=[(0.145, 0.755), (0.12, 0.766), (0.09, 0.768), (0.062, 0.762)], sobr_esp=0.007,
        chifre=([(0.17, 0.77, 0.0), (0.215, 0.80, -0.01), (0.25, 0.855, -0.03), (0.262, 0.925, -0.06)],
                [0.044, 0.038, 0.026, 0.004]),
        asa=asa_cfg(0.9, sag=0.2), cauda=TAIL_BASE, ponta_cauda="losango", ponta_tam=(0.13, 0.06),
        acessorios=[acc_tesouro]),
    "sombrio": dict(
        orelha=(0.08, 0.02), olho_y=0.70, boca=(0.06, 0.575, 0.010, 0.0), dorsal=(0.10, 0.032), presas=True,
        sobrancelha=[(0.152, 0.77), (0.12, 0.758), (0.09, 0.752), (0.06, 0.742)], sobr_esp=0.009, queixo=0.075,
        chifre=([(0.10, 0.84, 0.0), (0.125, 0.91, -0.02), (0.14, 0.975, -0.07), (0.125, 1.03, -0.15), (0.085, 1.06, -0.23)],
                [0.050, 0.043, 0.031, 0.016, 0.004]),
        asa=asa_cfg(1.2, dedos=4, alt=0.07, sag=0.24), cauda=TAIL_SOMB, ponta_cauda="losango", ponta_tam=(0.17, 0.065),
        acessorios=[acc_sombrio]),
    "negro": dict(
        orelha=(0.09, 0.03), olho_y=0.70, boca=(0.062, 0.575, 0.010, 0.0), dorsal=(0.135, 0.036), presas=True,
        sobrancelha=[(0.158, 0.775), (0.125, 0.762), (0.09, 0.752), (0.058, 0.738)], sobr_esp=0.011, queixo=0.06,
        chifre=([(0.10, 0.84, 0.0), (0.128, 0.905, -0.035), (0.145, 0.97, -0.10), (0.138, 1.02, -0.19),
                 (0.108, 1.05, -0.285), (0.07, 1.06, -0.35)],
                [0.060, 0.053, 0.041, 0.027, 0.014, 0.003]),
        asa=asa_cfg(1.32, dedos=4, alt=0.10, sag=0.26, abre=0.95), cauda=TAIL_SOMB, ponta_cauda="losango",
        ponta_tam=(0.19, 0.075),
        acessorios=[acc_negro]),
}

ESTILO_OLHO = {"negro": "fenda", "classico": "normal", "fogo": "bravo", "gelo": "calmo", "tesouro": "normal", "sombrio": "fenda"}


ESC_CAB = 1.0


def criar_olhos(skin, olhos_def):
    est = ESTILO_OLHO[skin]
    res = []
    for lado, p, n in olhos_def:
        bm = bmesh.new()
        k = ESC_CAB * 1.06
        rx_, ry_, d = 0.040 * k, 0.053 * k, 0.018 * k
        corte = None
        if est == "calmo":
            rx_, ry_, corte = 0.042 * k, 0.044 * k, 0.15
        if est == "bravo":
            rx_, ry_ = 0.037 * k, 0.050 * k
        centro = p - n * 0.002
        base_row = R("iris") if est == "fenda" else R("preto")
        elipsoide_sup(bm, centro, n, (rx_, ry_, d), base_row, corte_topo=corte)
        if est == "fenda":
            elipsoide_sup(bm, centro, n, (rx_ * 0.34, ry_ * 0.9, d), R("preto"), off=(0, 0, d * 0.22))
        hl = ry_ * (0.38 if corte is None else 0.0)
        elipsoide_sup(bm, centro, n, (rx_ * 0.30, ry_ * 0.26, d * 0.38), R("branco"),
                      off=(-rx_ * 0.28, (hl if corte is None else -ry_ * 0.05), d * 0.9))
        elipsoide_sup(bm, centro, n, (rx_ * 0.13, ry_ * 0.11, d * 0.2), R("branco"),
                      off=(rx_ * 0.30, -ry_ * 0.32 if corte is None else -ry_ * 0.4, d * 0.92))
        ob = objeto("olho_e" if lado == 1 else "olho_d", bm)
        uv_const(ob)
        res.append((ob, centro))
    return res


# ---------------------------------------------------------------- montagem / export
def normalizar_e_montar(skin, partes, olhos_def, cfg, saida_glb, verbose=False):
    nomes, cores = preparar_paleta_cache
    contornos = {}
    for g, lista in partes.items():
        contornos[g] = [casco(ob, t, f"h{g}{i}") for i, (ob, t) in enumerate(lista) if t > 0]
    olhos = criar_olhos(skin, olhos_def)

    todos = [ob for g in partes.values() for ob, _ in g] + [h for hs in contornos.values() for h in hs]
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for ob in todos:
        for v in ob.data.vertices:
            p = G(v.co)
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    esc = 1.0 / (mx.y - mn.y)
    off = Vector((0.0, -mn.y, 0.0))
    if ESCALA_FIXA:   # dragão-besta: mesma escala/origem nas 7 skins (o esqueleto lê as juntas de dragao_besta_rig.py)
        esc, off = ESCALA_FIXA[0], Vector(ESCALA_FIXA[1])
    if verbose:
        print("bbox", tuple(mn), tuple(mx), "escala", esc)

    def xf(ob):
        for v in ob.data.vertices:
            v.co = V((G(v.co) + off) * esc)

    for ob in todos:
        xf(ob)
    for ob, _ in olhos:
        xf(ob)

    if verbose:
        from collections import Counter
        c = Counter()
        for g, lista in partes.items():
            for ob, t in lista:
                c[ob.name] += ntris(ob)
        print("  por peça", c.most_common(12))
        for g, lista in partes.items():
            print("  grupo", g, sum(ntris(o) for o, _ in lista), "tris;",
                  "contorno", sum(ntris(h) for h in contornos[g]))

    nos = {}
    nos["dragao_corpo"] = juntar("dragao_corpo", [o for o, _ in partes["corpo"]])
    nos["contorno_corpo"] = juntar("contorno_corpo", contornos["corpo"])
    for g in ("acc_cabeca", "acc_mao", "acc_corpo"):
        if partes[g]:
            nos[g] = juntar(g, [o for o, _ in partes[g]])
            if contornos[g]:
                nos["contorno_" + g] = juntar("contorno_" + g, contornos[g])
    if partes.get("mandibula"):
        # mandibula: objeto próprio, origem (pivô) na dobradiça; fechada por padrão, abre girando em X (+, para baixo)
        mand = juntar("mandibula", [o for o, _ in partes["mandibula"]])
        cmand = juntar("contorno_mandibula", contornos["mandibula"])
        hb = V((DOBRADICA["p"] + off) * esc)
        for ob in (mand, cmand):
            for v in ob.data.vertices:
                v.co -= hb
        mand.location = hb
        cmand.parent = mand
        nos["mandibula"] = mand
        nos["contorno_mandibula"] = cmand
    for ob, _ in olhos:
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[ob.name] = ob

    import os
    tex = pathlib.Path(os.environ.get("DRAGAO_RAMPA_DIR", str(AQUI))) / f"dragao_rampa_{skin}.png"
    gerar_textura(tex, nomes, cores)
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
    mn = [1e9] * 3; mx = [-1e9] * 3
    pai = {c: i for i, nd in enumerate(j["nodes"]) for c in nd.get("children", [])}
    for i, nd in enumerate(j["nodes"]):
        t = list(nd.get("translation", [0, 0, 0]))
        if i in pai:
            t = [t[k] + j["nodes"][pai[i]].get("translation", [0, 0, 0])[k] for k in range(3)]
        for p in j["meshes"][nd["mesh"]]["primitives"]:
            tris += j["accessors"][p["indices"]]["count"] // 3
            a = j["accessors"][p["attributes"]["POSITION"]]
            for i in range(3):
                mn[i] = min(mn[i], a["min"][i] + t[i]); mx[i] = max(mx[i], a["max"][i] + t[i])
    return {
        "kb": round(len(d) / 1024, 1), "tris": tris,
        "unlit_todos": all("KHR_materials_unlit" in m.get("extensions", {}) for m in j["materials"]),
        "doubleSided": [m.get("doubleSided", False) for m in j["materials"]],
        "nos": [x["name"] for x in j["nodes"]],
        "bbox_min": [round(v, 3) for v in mn], "bbox_max": [round(v, 3) for v in mx],
    }


preparar_paleta_cache = None
ESCALA_FIXA = None


def gerar(skin, pasta, verbose=False):
    global preparar_paleta_cache
    if skin in EPICOS:   # dragão-besta de RPG (7 skins): dragao_besta.py compartilha este módulo (dragao_epico.py = versão antiga, bípede)
        import importlib
        return importlib.import_module("dragao_besta").gerar(sys.modules[__name__], skin, pasta, verbose)
    preparar_paleta_cache = preparar_paleta(skin)
    partes, olhos_def, cfg = construir(skin, verbose)
    saida = pathlib.Path(pasta) / f"dragao_{skin}.glb"
    normalizar_e_montar(skin, partes, olhos_def, cfg, saida, verbose)
    return saida


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--skin")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    pathlib.Path(a.saida).mkdir(parents=True, exist_ok=True)
    for skin in ([a.skin] if a.skin else list(dict.fromkeys(list(SKINS) + list(EPICOS)))):
        arq = gerar(skin, a.saida, a.verbose)
        print(skin, json.dumps(verificar(arq), ensure_ascii=False))


if __name__ == "__main__":
    main()
