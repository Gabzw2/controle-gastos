#!/usr/bin/env python3
"""Psicopato (ganso de fedora + trench coat + faca no bico) em 3D toon, por script (Blender como módulo `bpy`).

Uso:  /tmp/bvenv/bin/python construir_psicopato.py [-o SAIDA.glb] [-v]

Técnica (veja LEIAME.md):
  * cada peça é modelada em coordenadas glTF (x direita, y cima, z frente) como tubos com anéis (loops) /
    folhas (grade) + modificadores reais do Blender (Subdivision, Solidify, Bevel), aplicados no fim;
  * cel shading "baked": cada canto de face recebe UV = (N·L remapeado, linha da paleta). A textura 256x128 é
    uma rampa de 3-4 faixas por linha de paleta, amostrada com NEAREST -> faixas nítidas mesmo em malha baixa;
  * contorno por "inverted hull": cópia da peça inflada ao longo da normal, faces invertidas, material preto
    unlit. Com backface culling do glTF só aparece a borda;
  * materiais "Background" -> o exportador do Blender escreve KHR_materials_unlit.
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

# ---------------------------------------------------------------- paleta (linha = material)
# (base, sombra, sombra_funda, brilho)   -> faixas da rampa
PALETA = {
    "branco":   ("F8F6F0", "C4CFE4", "9DAAC9", None),
    "laranja":  ("FF9A2B", "E2701C", "B8501A", "FFC070"),
    "casaco":   ("72655A", "4B4038", "342B25", None),
    "chapeu":   ("85653F", "5E452B", "412F1E", None),
    "faixa":    ("C4352E", "8C221F", "5E1717", None),
    "gravata":  ("CF3B33", "962622", "671A18", None),
    "botao":    ("3F352E", "2B241F", "1C1714", "74645A"),
    "preto":    ("15131A", "15131A", "15131A", None),
    "lamina":   ("F1F5F8", "B7C4D0", "8E9DAD", "FFFFFF"),
    "lamina2":  ("B4C0CC", "8695A5", "69788A", None),
    "cabo":     ("5E3C29", "40291C", "2B1A12", "835740"),
    "linha":    ("3A312B", "2C2520", "211B18", None),
    "prata":    ("D8DEE4", "A3AEBB", "7B8794", "FFFFFF"),
    "camisa":   ("FFFFFF", "D3DBEB", "AEBAD3", None),
    "boca":     ("5A1E2A", "421520", "2C0C14", None),     # interior da boca / teto do bico
    "lingua":   ("F27C92", "D2566F", "A63A55", "FFA3B5"),
}
LINHAS = list(PALETA)
ROW = {n: i for i, n in enumerate(LINHAS)}
NLIN = 32   # 32 linhas de 8 px (a última fica livre: é a tinta das linhas internas)
TEX_W, TEX_H = 256, 256
HS = 1.10   # cabeça (crânio) maior
LINHA_PX = TEX_H // NLIN  # 8 px por linha (alinhado a potências de 2 para o mipmap não misturar linhas)
# colunas da rampa (u = (N·L+1)/2): fundo < 112 <= sombra < 160 <= base < 240 <= brilho
CORTES = (112, 160, 240)
LUZ = Vector((-0.30, 0.80, 0.50)).normalized()  # luz de cima-frente-esquerda (glTF)
PIVO_MAND = (0.0, 0.69, 0.085)   # atualizado por construir()
DH = 0.045  # quanto a cabeça/chapéu/faca sobem (pescoço longo)


def vies_baixo(y):
    """Escurece a barra do casaco (faixa de sombra horizontal, como na referência)."""
    return -0.55 * min(1.0, max(0.0, (0.27 - y) / 0.13))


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
                # PNG: origem no topo; linha 0 do glTF/UV (v=0 embaixo no Blender) -> invertido
                px[x, TEX_H - 1 - (r * LINHA_PX + y)] = cores[faixa]
    img.save(caminho)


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


# ---------------------------------------------------------------- modelagem
def construir(verbose=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    partes = {"corpo": [], "chapeu": [], "faca": [], "mand": []}  # (obj, espessura_contorno)

    def add(grupo, ob, t, plano=False, vies=None):
        uv_toon(ob, plano, vies=vies)
        partes[grupo].append((ob, t))
        return ob

    # --- cabeça + pescoço (uma superfície contínua, branca)
    ys = [0.40, 0.48, 0.57, 0.64 + DH, 0.675 + DH, 0.70 + DH, 0.73 + DH, 0.76 + DH, 0.79 + DH, 0.815 + DH, 0.832 + DH]
    ys[3] = 0.64 + DH * 0.8
    rx = [0.082, 0.070, 0.064, 0.068, 0.096, 0.120, 0.128, 0.124, 0.110, 0.080, 0.040]
    rzv = [0.076, 0.066, 0.062, 0.068, 0.100, 0.124, 0.132, 0.130, 0.116, 0.086, 0.044]
    zo = [0.0, 0.0, 0.0, 0.004, 0.012, 0.02, 0.022, 0.02, 0.015, 0.01, 0.008]
    cc_ = 0.805
    for i in range(4, 11):   # crânio maior (HS)
        ys[i] = cc_ + (ys[i] - cc_) * HS
        rx[i] *= HS; rzv[i] *= HS; zo[i] *= HS
    cab = tubo("cabeca", [(0, y, z) for y, z in zip(ys, zo)], rx, rzv, segs=18, linhas=[ROW["branco"]] * 10)
    subdiv(cab, 1); aplicar(cab)
    add("corpo", cab, 0.013)

    # --- casaco (corpo) : tubo elíptico com anéis, abertura na gola
    cy = [0.100, 0.140, 0.220, 0.320, 0.400, 0.460, 0.500, 0.522]
    crx = [0.218, 0.218, 0.203, 0.186, 0.174, 0.156, 0.118, 0.082]
    crz = [0.176, 0.181, 0.172, 0.160, 0.149, 0.131, 0.102, 0.074]
    cas = tubo("casaco", [(0, y, 0.0) for y in cy], crx, crz, segs=24, linhas=[ROW["casaco"]] * 7)
    subdiv(cas, 1); aplicar(cas)
    add("corpo", cas, 0.015, vies=vies_baixo)
    bvh_corpo = bvh_de(cas, cab)

    # --- mangas (asas dentro do casaco) com ponta branca saindo do punho
    for lado in (1, -1):
        cam = [(0.15 * lado, 0.455, 0.0), (0.19 * lado, 0.385, 0.004), (0.222 * lado, 0.300, 0.016),
               (0.236 * lado, 0.225, 0.028), (0.240 * lado, 0.190, 0.034), (0.238 * lado, 0.150, 0.040)]
        r = [0.060, 0.064, 0.060, 0.052, 0.040, 0.026]
        m = tubo("manga", cam, r, r, segs=12, linhas=[ROW["casaco"]] * 3 + [ROW["casaco"], ROW["branco"]])
        subdiv(m, 1); aplicar(m)
        add("corpo", m, 0.012, vies=vies_baixo)

    # --- gola alta (arco aberto na frente) com Solidify
    def gola(s, t):
        th = math.radians(lerp(-152, 152, s))
        h = 0.112 - 0.062 * (abs(th) / math.radians(152)) ** 2
        y = 0.455 + t * h
        rxg, rzg = 0.108 + 0.012 * t, 0.092 + 0.012 * t
        return (rxg * math.sin(th), y, 0.0 - rzg * math.cos(th))
    g = folha("gola", gola, 18, 3, ROW["casaco"])
    solidify(g, 0.013); bevel(g, 0.0035); aplicar(g)
    add("corpo", g, 0.010)

    # --- camisa (V entre as lapelas) + colarinho + gravata projetados sobre o corpo
    def sobre(x, y, folga, extra=0.0):
        p, n = projetar(bvh_corpo, x, y, folga)
        return (p.x, p.y, p.z + extra)

    camisa = folha("camisa", lambda s, t: sobre(lerp(-1, 1, s) * lerp(0.050, 0.012, t), lerp(0.535, 0.31, t), 0.006),
                   4, 10, ROW["camisa"])
    solidify(camisa, 0.006); aplicar(camisa)
    add("corpo", camisa, 0.007)

    for lado in (1, -1):
        # colarinho da camisa (pontas)
        def col(s, t, lado=lado):
            ax, ay = 0.012 * lado, 0.525
            bx, by = 0.060 * lado, 0.493
            cx, cy2 = 0.016 * lado, 0.478
            x = lerp(lerp(ax, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh_corpo, x, y, 0.014)
            return (p.x, p.y, p.z + 0.012 * s * (1 - t))
        c = folha("colarinho", col, 4, 3, ROW["camisa"])
        solidify(c, 0.006); aplicar(c)
        add("corpo", c, 0.007)

        # lapela grande: triângulo que se abre para fora
        def lap(s, t, lado=lado):
            ax, ay = 0.040 * lado, 0.530
            bx, by = 0.175 * lado, 0.485
            cx, cy2 = 0.012 * lado, 0.300
            x = lerp(lerp(ax, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh_corpo, x, y, 0.012)
            lev = 0.042 * (s ** 2) * (1 - t * 0.6)
            return (p.x + 0.004 * lado * s, p.y + 0.006 * s, p.z + lev)
        l = folha("lapela", lap, 8, 10, ROW["casaco"])
        solidify(l, 0.014); bevel(l, 0.004); aplicar(l)
        add("corpo", l, 0.010)


    # --- gravata: nó + lâmina (largura por altura), projetada sobre a camisa
    def grav(s, t):
        y = lerp(0.510, 0.338, t)
        if t < 0.12:
            w = lerp(0.014, 0.011, t / 0.12)
        elif t < 0.93:
            w = lerp(0.011, 0.027, (t - 0.12) / 0.81) * (1 - 0.0)
        else:
            w = lerp(0.027, 0.0, (t - 0.93) / 0.07)
        x = lerp(-1, 1, s) * w
        p, n = projetar(bvh_corpo, x, y, 0.016)
        return (p.x, p.y, p.z + (0.006 if t < 0.12 else 0))
    gr = folha("gravata", grav, 4, 18, ROW["gravata"])
    solidify(gr, 0.008); bevel(gr, 0.0025); aplicar(gr)
    add("corpo", gr, 0.007)

    # --- linha central (traspasse) e botões (2 colunas x 3)
    lin = folha("linha", lambda s, t: sobre(lerp(-0.004, 0.004, s), lerp(0.300, 0.104, t), 0.003), 1, 10, ROW["linha"])
    solidify(lin, 0.003); aplicar(lin)
    add("corpo", lin, 0.0)  # sem contorno próprio (vira só um vinco)
    partes["corpo"][-1] = (lin, 0.0)
    for x in (-0.068, 0.068):
        for y in (0.282, 0.212, 0.146):
            xx = x * lerp(0.95, 1.12, (0.282 - y) / 0.136)
            p, n = projetar(bvh_corpo, xx, y, 0.0)
            c0 = p + n * 0.0
            cam = [c0 - n * 0.004, c0 + n * 0.008, c0 + n * 0.012]
            b = tubo("botao", [tuple(q) for q in cam], [0.020, 0.020, 0.012], [0.020, 0.020, 0.012], segs=8,
                     linhas=[ROW["botao"]] * 2)
            subdiv(b, 1); aplicar(b)
            add("corpo", b, 0.006)

    # --- bico: metade de cima (grande, achatada, espatulada) e metade de baixo
    bs = tubo("bico_cima",
              [(0, y, z) for y, z in zip([0.690 + DH, 0.690 + DH, 0.684 + DH, 0.672 + DH, 0.656 + DH, 0.646 + DH],
                                         [0.085, 0.140, 0.205, 0.270, 0.325, 0.345])],
              [0.078, 0.104, 0.122, 0.128, 0.112, 0.060], [0.040, 0.040, 0.034, 0.028, 0.022, 0.012],
              segs=16, linhas=[ROW["laranja"]] * 5)
    subdiv(bs, 1); aplicar(bs)
    import pato_boca
    pato_boca.pintar_teto(bs, ROW["boca"])
    add("corpo", bs, 0.011)
    global PIVO_MAND
    PIVO_MAND = pato_boca.construir(0.805, 0.085, 1.0, 1.0, add, ROW.__getitem__)

    # --- pernas e pés laranja (palmados)
    for lado in (1, -1):
        x = 0.085 * lado
        pe = tubo("pe", [(x, 0.020, z) for z in (-0.020, 0.040, 0.100, 0.150, 0.190, 0.215)],
                  [0.032, 0.052, 0.062, 0.062, 0.050, 0.022], [0.016, 0.018, 0.018, 0.016, 0.012, 0.008],
                  segs=12, linhas=[ROW["laranja"]] * 5)
        subdiv(pe, 1); aplicar(pe)
        add("corpo", pe, 0.010)
        perna = tubo("perna", [(x, 0.030, 0.045), (x, 0.100, 0.045), (x, 0.130, 0.045)],
                     [0.020, 0.020, 0.020], [0.020, 0.020, 0.020], segs=10, linhas=[ROW["laranja"]] * 2)
        subdiv(perna, 1); aplicar(perna)
        add("corpo", perna, 0.008)

    # --- chapéu fedora: copa com faixa vermelha + aba (Solidify)
    hy = [y + DH for y in (0.775, 0.802, 0.806, 0.834, 0.840, 0.915, 0.955, 0.980, 0.990)]
    hrx = [r_ * HS for r_ in (0.136, 0.138, 0.1425, 0.1425, 0.138, 0.126, 0.114, 0.088, 0.054)]
    hrz = [r_ * HS for r_ in (0.144, 0.146, 0.1505, 0.1505, 0.146, 0.136, 0.122, 0.094, 0.058)]
    copa = tubo("copa", [(0, y, 0.022) for y in hy], hrx, hrz, segs=24,
                linhas=[ROW["chapeu"], ROW["chapeu"], ROW["faixa"], ROW["chapeu"], ROW["chapeu"], ROW["chapeu"],
                        ROW["chapeu"], ROW["chapeu"]])
    # vinco no topo (fedora)
    for v in copa.data.vertices:
        gy = v.co.z
        if gy > 0.95 + DH:
            v.co.z -= 0.026 * math.exp(-(v.co.x / 0.040) ** 2) * (gy - 0.95 - DH) / 0.04
    subdiv(copa, 1); aplicar(copa)
    add("chapeu", copa, 0.012)

    def aba(s, t):
        a = 2 * math.pi * s
        r = lerp(0.128, 1.0, t)
        x, z = 0.215 * HS * r * math.sin(a), 0.205 * HS * r * math.cos(a)
        y = 0.800 + DH + 0.024 * (x / 0.215) ** 2 - 0.010 * max(0.0, z / 0.205) * r * r + 0.004 * r * r
        return (x, y, z + 0.022)
    ab = folha("aba", aba, 32, 4, ROW["chapeu"])
    # fecha a costura do círculo
    bm = bmesh.new(); bm.from_mesh(ab.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(ab.data); bm.free()
    solidify(ab, 0.014); bevel(ab, 0.004); aplicar(ab)
    add("chapeu", ab, 0.012)

    # --- faca de cozinha atravessada no bico (lâmina para -X, cabo para +X)
    fy, fz = 0.692 + DH, 0.225   # presa ao bico de CIMA (a mandíbula abaixo abre)
    P = lambda x, y: (x, fy + y, fz)
    lam = poligonos("lamina", [
        [P(0.04, 0.020), P(-0.30, 0.020), P(-0.365, 0.0), P(0.04, 0.0)],
        [P(0.04, 0.0), P(-0.365, 0.0), P(-0.305, -0.011), P(-0.17, -0.019), P(0.04, -0.019)],
    ], [ROW["lamina"], ROW["lamina2"]])
    solidify(lam, 0.010); bevel(lam, 0.0012); aplicar(lam)
    add("faca", lam, 0.006)
    cabo = tubo("cabo", [(x, fy, fz) for x in (0.035, 0.052, 0.056, 0.120, 0.200, 0.225)],
                [0.017, 0.017, 0.0165, 0.017, 0.019, 0.016], [0.012, 0.012, 0.012, 0.0135, 0.015, 0.012],
                segs=10, linhas=[ROW["prata"], ROW["prata"], ROW["cabo"], ROW["cabo"], ROW["cabo"]], ref=(0, 0, 1))
    # tubo ao longo de +x: u = T x ref aponta em -y; ok (elipse alinhada)
    subdiv(cabo, 1); aplicar(cabo)
    add("faca", cabo, 0.008)

    return partes


def normalizar_e_montar(partes, saida_glb, verbose=False):
    # --- contornos
    contornos = {}
    for gnome, lista in partes.items():
        hulls = []
        for i, (ob, t) in enumerate(lista):
            if t > 0:
                hulls.append(casco(ob, t, f"h{gnome}{i}"))
        contornos[gnome] = hulls
    # --- bounding box de todos os visuais -> altura 1.0, pés em y=0, centrado em x/z
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    todos = [ob for g in partes.values() for ob, _ in g] + [h for hs in contornos.values() for h in hs]
    for ob in todos:
        if True:
            for v in ob.data.vertices:
                p = G(v.co)
                for i in range(3):
                    mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    esc = 1.0 / (mx.y - mn.y)
    if verbose:
        print("bbox", tuple(mn), tuple(mx), "escala", esc)
    # centro em x (a faca assimétrica não entra no centro): usa x do corpo+chapéu
    cx = 0.0
    off = Vector((cx, -mn.y, 0.0))

    def xf(ob):
        for v in ob.data.vertices:
            p = (G(v.co) + off) * esc
            v.co = V(p)

    # --- olhos (pontos pretos, origem no centro)
    olhos = []
    for nome, lado in (("olho_e", 1), ("olho_d", -1)):
        c = Vector((0.080 * lado, 0.762 + DH, 0.0))
        # z na superfície da cabeça
        cab = next(o for o, _ in partes["corpo"] if o.name.startswith("cabeca"))
        bvh = bvh_de(cab)
        p, n = projetar(bvh, c.x, c.y, 0.0)
        n = n.normalized()
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)  # em escala unitária (objetos minúsculos falham a tolerância)
        # elipsoide achatado ao longo da normal
        z_axis = n
        x_axis = Vector((0, 1, 0)).cross(z_axis).normalized()
        y_axis = z_axis.cross(x_axis).normalized()
        M = Matrix(((x_axis.x, y_axis.x, z_axis.x), (x_axis.y, y_axis.y, z_axis.y), (x_axis.z, y_axis.z, z_axis.z)))
        S = Matrix.Diagonal((0.0165, 0.0215, 0.010))
        centro = p - n * 0.001
        for v in bm.verts:
            q = M @ (S @ v.co) + centro
            v.co = V(q)
        ob = objeto(nome, bm)
        olhos.append((ob, centro))

    # aplica a normalização a tudo
    for lista in partes.values():
        for ob, _ in lista:
            xf(ob)
    for hs in contornos.values():
        for h in hs:
            xf(h)
    for ob, _ in olhos:
        xf(ob)

    if verbose:
        for g, lista in partes.items():
            for ob, t in lista:
                print("  parte", g, ob.name, sum(len(p.vertices) - 2 for p in ob.data.polygons), "tris")
        for g, hs in contornos.items():
            print("  contorno", g, sum(sum(len(p.vertices) - 2 for p in h.data.polygons) for h in hs))
    # --- funde em nós finais
    nos = {}
    nos["psicopato_corpo"] = juntar("psicopato_corpo", [o for o, _ in partes["corpo"]])
    nos["chapeu"] = juntar("chapeu", [o for o, _ in partes["chapeu"]])
    nos["faca"] = juntar("faca", [o for o, _ in partes["faca"]])
    nos["contorno_corpo"] = juntar("contorno_corpo", contornos["corpo"])
    nos["contorno_chapeu"] = juntar("contorno_chapeu", contornos["chapeu"])
    nos["contorno_faca"] = juntar("contorno_faca", contornos["faca"])
    nos["mandibula"] = juntar("mandibula", [o for o, _ in partes["mand"]])
    nos["contorno_mandibula"] = juntar("contorno_mandibula", contornos["mand"])
    nos["mandibula"].name = "mandibula"
    # mandíbula: origem na dobradiça; o contorno é filho dela
    piv = V((Vector(PIVO_MAND) + off) * esc)
    for nm in ("mandibula", "contorno_mandibula"):
        for v in nos[nm].data.vertices:
            v.co -= piv
    nos["mandibula"].location = piv
    nos["contorno_mandibula"].parent = nos["mandibula"]
    for ob, centro in olhos:
        # origem no centro do olho: recentra a malha e põe a posição do objeto
        c = (G(Vector((0, 0, 0))))  # placeholder
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[ob.name] = ob

    # --- materiais (todos 'Background' -> KHR_materials_unlit)
    tex = AQUI / "psicopato_rampa.png"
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
        if nome.startswith("contorno") or nome.startswith("olho"):
            ob.data.materials.append(m_preto)
        else:
            ob.data.materials.append(m_toon)
        for f in ob.data.polygons:
            f.material_index = 0
            f.use_smooth = True
        # contornos/olhos não precisam de UV
        if nome.startswith("contorno") or nome.startswith("olho"):
            while ob.data.uv_layers:
                ob.data.uv_layers.remove(ob.data.uv_layers[0])

    # --- exporta
    bpy.context.view_layer.update()
    for ob in bpy.context.scene.objects:
        ob.select_set(ob in nos.values())
    bpy.ops.export_scene.gltf(
        filepath=str(saida_glb), export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_materials="EXPORT", export_normals=False,  # unlit não usa normais (economiza ~25% do tamanho)
         export_texcoords=True, export_vertex_color="NONE",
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
    pai = {}
    for i_, nd in enumerate(j["nodes"]):
        for ch_ in nd.get("children", []):
            pai[ch_] = i_
    for i_, nd in enumerate(j["nodes"]):
        a = j["accessors"][j["meshes"][nd["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
        t = list(nd.get("translation", [0, 0, 0]))
        q_ = pai.get(i_)
        while q_ is not None:                      # soma a translação dos ancestrais (contorno_mandibula é filho)
            tp = j["nodes"][q_].get("translation", [0, 0, 0])
            t = [t[k] + tp[k] for k in range(3)]
            q_ = pai.get(q_)
        for i in range(3):
            mn[i] = min(mn[i], a["min"][i] + t[i]); mx[i] = max(mx[i], a["max"][i] + t[i])
    return {
        "kb": round(len(d) / 1024, 1), "tris": tris,
        "extensionsUsed": j.get("extensionsUsed"),
        "materiais": [(m["name"], "KHR_materials_unlit" in m.get("extensions", {}), m.get("doubleSided", False))
                      for m in j["materials"]],
        "nos": [n["name"] for n in j["nodes"]],
        "contorno_culling": all(not m.get("doubleSided", False) for m in j["materials"]),
        "bbox_min": [round(v, 3) for v in mn], "bbox_max": [round(v, 3) for v in mx],
        "samplers": j.get("samplers"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", default="/tmp/toon/psicopato.glb")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    pathlib.Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    partes = construir(a.verbose)
    normalizar_e_montar(partes, a.saida, a.verbose)
    print(json.dumps(verificar(a.saida), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
