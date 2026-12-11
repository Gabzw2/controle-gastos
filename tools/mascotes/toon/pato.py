#!/usr/bin/env python3
"""Mascote Pato (6 skins) em 3D toon (cartoon com contorno), por script (Blender como módulo `bpy`).

Uso:  /tmp/bvenv/bin/python pato.py -o DIR [--skin ID] [-v]      -> DIR/pato_<skin>.glb

Skins: classico, detetive, psicopato, jason, pirata, ricaco.
A técnica é a de construir_psicopato.py (veja LEIAME.md): tubos/folhas + modificadores, cel shading baked por UV
(rampa `pato_rampa.png`, 1 textura para todas as peças), contorno por inverted hull, materiais unlit.
A skin `psicopato` chama o código aprovado de construir_psicopato.py (mesmo personagem).
Nós: pato_corpo (corpo + roupa), cabeca (chapéu/máscara/tapa-olho...), mao (lupa/saco), olho_e/olho_d (origem no
centro), contorno_<grupo>. Asas, pernas/pés e cauda são tubos separados do tronco (com espaço), tronco de pé.
"""
import argparse
import json
import math
import pathlib
import struct
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import bpy
import bmesh
from mathutils import Matrix, Vector
from PIL import Image

import construir_psicopato as P
from construir_psicopato import (V, G, lerp, tubo, folha, poligonos, mod, aplicar, subdiv, solidify, bevel,
                                 bvh_de, projetar, objeto, juntar, casco, hexrgb)

# ---------------------------------------------------------------- paleta (base, sombra, funda, brilho)
PAL = {
    "branco":   ("F8F6F0", "C4CFE4", "9DAAC9", None),
    "amarelo":  ("FFD83C", "EBA822", "B8761B", "FFF0A0"),
    "amarelo2": ("FFEC93", "F3C95E", "D9A040", None),
    "laranja":  ("FF9A2B", "E2701C", "B8501A", "FFC070"),
    "rosa":     ("FF8FA6", "E36A88", "B8476A", None),
    "preto":    ("15131A", "15131A", "15131A", None),
    "olho_b":   ("FFFFFF", "FFFFFF", "FFFFFF", None),
    "vermelho": ("D23A32", "9A2622", "6A1A18", "FF7B6C"),
    "oliva":    ("77833E", "545E2B", "394120", "9AA85A"),
    "oliva2":   ("55602F", "3D4622", "2A3118", None),
    "mascara":  ("F7F2E2", "D9D0B2", "B2A887", "FFFEF4"),
    "oco":      ("34303C", "28242F", "1C1923", None),
    "ouro":     ("F5C534", "C99220", "946314", "FFF2A8"),
    "madeira":  ("8A5230", "5E3720", "3E2415", "B07848"),
    "xadrez_a": ("D9B879", "B8925A", "8D6C3D", None),
    "xadrez_b": ("A57C48", "815D33", "5E4224", None),
    "xadrez_c": ("7B5530", "5E4024", "432C18", None),
    "couro":    ("6E4A30", "4C3220", "34211A", "93694A"),
    "cartola":  ("2F2D3B", "211F2B", "15131A", "7D7A94"),
    "fraque":   ("35364C", "252639", "181826", "5C5E7D"),
    "azul":     ("2F5DA6", "224782", "17305A", None),
    "calca":    ("6B4630", "4B2F20", "34201A", None),
    "saco":     ("DDBB7A", "B9944F", "8C6C37", "F4DC9F"),
    "vidro":    ("D2F0FF", "A4CBE8", "74A4CC", "FFFFFF"),
    "osso":     ("F6F1E3", "CBC5B0", "9B947F", None),
    "prata":    ("D8DEE4", "A3AEBB", "7B8794", "FFFFFF"),
}
ROW = {n: i for i, n in enumerate(PAL)}
NL = 32
TEX_W = TEX_H = 256
LPX = TEX_H // NL


def gerar_textura(caminho):
    img = Image.new("RGB", (TEX_W, TEX_H), (255, 0, 255))
    px = img.load()
    for nome, (base, sombra, funda, brilho) in PAL.items():
        r = ROW[nome]
        cores = (hexrgb(funda), hexrgb(sombra), hexrgb(base), hexrgb(brilho or base))
        for x in range(TEX_W):
            faixa = sum(x >= c for c in P.CORTES)
            for y in range(LPX):
                px[x, TEX_H - 1 - (r * LPX + y)] = cores[faixa]
    img.save(caminho)


# ---------------------------------------------------------------- utilidades próprias
class Ctx:
    def __init__(s):
        s.partes = {"corpo": [], "cabeca": [], "mao": []}
        s.cab = None
        s.HC = (0, 0.7, 0.02)
        s.hbvh = None
        s.olho = None  # dict(x, y, tam, lev, glint)

    def add(s, g, ob, t, plano=False, vies=None):
        P.uv_toon(ob, plano, vies=vies)
        s.partes[g].append((ob, t))
        return ob


def R(n):
    return ROW[n]


def interp(tab, y):
    """tab = [(y, a, b, ...)] crescente -> valores interpolados em y."""
    if y <= tab[0][0]:
        return tab[0][1:]
    for i in range(len(tab) - 1):
        if y <= tab[i + 1][0]:
            t = (y - tab[i][0]) / (tab[i + 1][0] - tab[i][0])
            return tuple(lerp(a, b, t) for a, b in zip(tab[i][1:], tab[i + 1][1:]))
    return tab[-1][1:]


def tubo_s(nome, cam, rx, rz, esc=10.0, **kw):
    """Tubo de peça fina: constrói em escala ampliada (tolerância do recalc de normais) e reduz."""
    ob = tubo(nome, [tuple(c * esc for c in p) for p in cam], [r * esc for r in rx], [r * esc for r in rz], **kw)
    for v in ob.data.vertices:
        v.co /= esc
    return ob


def fio(nome, cam, r, row, segs=6, esc=10.0):
    return tubo_s(nome, cam, [r] * len(cam), [r] * len(cam), esc=esc, segs=segs, linhas=[R(row)] * (len(cam) - 1))


def esfera(nome, c, r, row, n=None, seg=12, an=8):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=an, radius=1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if n is None:
        M = Matrix.Identity(3)
    else:
        z = Vector(n).normalized()
        x = Vector((0, 1, 0)).cross(z)
        if x.length < 1e-4:
            x = Vector((1, 0, 0))
        x.normalize()
        y = z.cross(x).normalized()
        M = Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))
    S = Matrix.Diagonal(Vector(r))
    for v in bm.verts:
        v.co = V(M @ (S @ v.co) + Vector(c))
    for f in bm.faces:
        f.material_index = R(row)
    return objeto(nome, bm)


def toro(nome, c, eixo, Rg, r, row, seg=24, sec=6, esc=10.0):
    eixo = Vector(eixo).normalized()
    a = Vector((0, 1, 0)) if abs(eixo.y) < 0.9 else Vector((1, 0, 0))
    u = eixo.cross(a).normalized()
    w = eixo.cross(u).normalized()
    bm = bmesh.new()
    g = []
    for i in range(seg):
        al = 2 * math.pi * i / seg
        d = u * math.cos(al) + w * math.sin(al)
        anel = []
        for k in range(sec):
            b = 2 * math.pi * k / sec
            p = Vector(c) + d * (Rg + r * math.cos(b)) + eixo * (r * math.sin(b))
            anel.append(bm.verts.new(V(p * esc)))
        g.append(anel)
    for i in range(seg):
        for k in range(sec):
            f = bm.faces.new((g[i][k], g[(i + 1) % seg][k], g[(i + 1) % seg][(k + 1) % sec], g[i][(k + 1) % sec]))
            f.material_index = R(row)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for v in bm.verts:
        v.co /= esc
    return objeto(nome, bm)


def girar(ob, pivo, eixo, ang):
    """Gira a malha em torno de pivo (glTF) no eixo (glTF), ang em rad."""
    M = Matrix.Rotation(ang, 4, V(eixo))
    p = V(pivo)
    for v in ob.data.vertices:
        v.co = p + (M @ (v.co - p))
    return ob


def repintar(ob, fn):
    for p in ob.data.polygons:
        r = fn(G(p.center))
        if r is not None:
            p.material_index = r


def plaid(y0, na=24, dh=0.03, per=4, cz=0.0, cx=0.0):
    def f(c):
        i = int((math.atan2(c.x - cx, c.z - cz) + math.pi) / (2 * math.pi) * na)
        j = int((c.y - y0) / dh)
        a, b = i % per == 0, j % per == 0
        return R("xadrez_c") if a and b else R("xadrez_b") if a or b else R("xadrez_a")
    return f


def onda(ob, y_top, alt, n=5, amp=0.06):
    """Barra ondulada: raio radial varia com cos(n*ângulo), crescendo para baixo."""
    for v in ob.data.vertices:
        p = G(v.co)
        k = max(0.0, min(1.0, (y_top - p.y) / alt))
        s = 1 + amp * k * math.cos(n * math.atan2(p.x, p.z))
        v.co = V((p.x * s, p.y, p.z * s))


def sobre(bvh, x, y, folga):
    p, n = projetar(bvh, x, y, folga)
    return (p.x, p.y, p.z)


# ---- superfície da cabeça (decalques por azimute/elevação)
def sup(ctx, az, el, folga=0.0):
    d = Vector((math.cos(el) * math.sin(az), math.sin(el), math.cos(el) * math.cos(az)))
    o = Vector(ctx.HC) + d * 1.5
    hit = ctx.hbvh.ray_cast(V(o), V(-d))
    if hit[0] is None:
        return Vector(ctx.HC) + d * 0.1, d
    n = G(hit[1])
    return G(hit[0]) + n * folga, n


def _orienta(bm, n_de_face):
    bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(V(n_de_face(f))) < 0:
            f.normal_flip()


def decal_cab(ctx, nome, az, el, da, de, row, folga=0.007, rot=0.0, n=16, esp=0.0):
    bm = bmesh.new()
    cen, nc = sup(ctx, az, el, folga + 0.002)
    vc = bm.verts.new(V(cen))
    ring = []
    for k in range(n):
        a = 2 * math.pi * k / n
        dx, dy = da * math.cos(a), de * math.sin(a)
        x = dx * math.cos(rot) - dy * math.sin(rot)
        y = dx * math.sin(rot) + dy * math.cos(rot)
        p, _ = sup(ctx, az + x, el + y, folga)
        ring.append(bm.verts.new(V(p)))
    for k in range(n):
        f = bm.faces.new((vc, ring[k], ring[(k + 1) % n]))
        f.material_index = R(row)
    _orienta(bm, lambda f: nc)
    ob = objeto(nome, bm)
    if esp:
        solidify(ob, esp, 1.0); aplicar(ob)
    return ob


def cinta_cab(ctx, nome, pts, larg, row, folga=0.007, subs=6, esp=0.0):
    dens = []
    for i in range(len(pts) - 1):
        for s in range(subs):
            t = s / subs
            dens.append((lerp(pts[i][0], pts[i + 1][0], t), lerp(pts[i][1], pts[i + 1][1], t)))
    dens.append(pts[-1])
    P3, N3 = [], []
    for az, el in dens:
        p, n = sup(ctx, az, el, folga)
        P3.append(p); N3.append(n)
    n_ = len(P3)
    w0, w1 = larg if isinstance(larg, tuple) else (larg, larg)
    bm = bmesh.new()
    L, Rr = [], []
    for i in range(n_):
        t = (P3[min(i + 1, n_ - 1)] - P3[max(i - 1, 0)]).normalized()
        side = N3[i].cross(t).normalized()
        w = lerp(w0, w1, i / (n_ - 1)) / 2
        L.append(bm.verts.new(V(P3[i] - side * w)))
        Rr.append(bm.verts.new(V(P3[i] + side * w)))
    idx = {}
    for i in range(n_ - 1):
        f = bm.faces.new((L[i], Rr[i], Rr[i + 1], L[i + 1]))
        f.material_index = R(row)
        idx[f] = N3[i]
    _orienta(bm, lambda f: idx[f])
    ob = objeto(nome, bm)
    if esp:
        solidify(ob, esp, 1.0); aplicar(ob)
    return ob


# ---------------------------------------------------------------- peças comuns do corpo
def cabeca_longa(ctx, c, cor="branco", base_y=0.40):
    yb = c - 0.131
    L = yb - base_y
    ys = [base_y, base_y + L * 0.4, base_y + L * 0.75, yb, c - 0.087, c - 0.062, c - 0.032, c - 0.002,
          c + 0.028, c + 0.053, c + 0.070]
    rx = [0.082, 0.070, 0.064, 0.068, 0.096, 0.120, 0.128, 0.124, 0.110, 0.080, 0.040]
    rz = [0.076, 0.066, 0.062, 0.068, 0.100, 0.124, 0.132, 0.130, 0.116, 0.086, 0.044]
    zo = [0.0, 0.0, 0.0, 0.004, 0.012, 0.02, 0.022, 0.02, 0.015, 0.01, 0.008]
    cab = tubo("cabeca", [(0, y, z) for y, z in zip(ys, zo)], rx, rz, segs=18, linhas=[R(cor)] * 10)
    subdiv(cab, 1); aplicar(cab)
    ctx.cab = cab
    ctx.HC = (0, c, 0.02)
    ctx.hbvh = bvh_de(cab)
    ctx.add("corpo", cab, 0.013)
    ctx.olho = dict(x=0.076, y=c - 0.008, tam=(0.019, 0.026, 0.011), lev=0.0, glint=True)
    return cab


def bico(ctx, c, k=1.0, w=1.0, th=1.0, dz=0.085, row="laranja"):
    ry = [-0.072, -0.072, -0.078, -0.090, -0.106, -0.116]
    zs = [0.085, 0.140, 0.205, 0.270, 0.325, 0.345]
    wx = [0.078, 0.104, 0.122, 0.128, 0.112, 0.060]
    tz = [0.040, 0.040, 0.034, 0.028, 0.022, 0.012]
    bs = tubo("bico_cima", [(0, c + y, dz + (z - 0.085) * k) for y, z in zip(ry, zs)], [a * w for a in wx],
              [a * th for a in tz], segs=16, linhas=[R(row)] * 5)
    subdiv(bs, 1); aplicar(bs)
    ctx.add("corpo", bs, 0.011)
    ry2 = [-0.116, -0.120, -0.128, -0.138, -0.148]
    zs2 = [0.095, 0.165, 0.235, 0.295, 0.325]
    wx2 = [0.056, 0.074, 0.086, 0.084, 0.050]
    tz2 = [0.016, 0.016, 0.014, 0.012, 0.008]
    bi = tubo("bico_baixo", [(0, c + y, dz + (z - 0.085) * k) for y, z in zip(ry2, zs2)], [a * w for a in wx2],
              [a * th for a in tz2], segs=12, linhas=[R(row)] * 4)
    subdiv(bi, 1); aplicar(bi)
    ctx.add("corpo", bi, 0.010)


def pes(ctx, x=0.085, esc=1.0, y0=0.020):
    for lado in (1, -1):
        xx = x * lado
        pe = tubo("pe", [(xx, y0, z * esc) for z in (-0.020, 0.040, 0.100, 0.150, 0.190, 0.215)],
                  [r * esc for r in (0.032, 0.052, 0.062, 0.062, 0.050, 0.022)],
                  [r * esc for r in (0.016, 0.018, 0.018, 0.016, 0.012, 0.008)],
                  segs=12, linhas=[R("laranja")] * 5)
        subdiv(pe, 1); aplicar(pe)
        ctx.add("corpo", pe, 0.010)
        perna = tubo("perna", [(xx, y0 + 0.01, 0.045 * esc), (xx, 0.100, 0.045 * esc), (xx, 0.140, 0.045 * esc)],
                     [0.020] * 3, [0.020] * 3, segs=10, linhas=[R("laranja")] * 2)
        subdiv(perna, 1); aplicar(perna)
        ctx.add("corpo", perna, 0.008)


def torso(ctx, ys, rx, rz, linhas, t=0.015, vies=None, segs=24, nome="torso", zo=0.0, ondulado=None):
    ob = tubo(nome, [(0, y, zo) for y in ys], rx, rz, segs=segs, linhas=linhas)
    if ondulado:
        onda(ob, *ondulado)
    subdiv(ob, 1); aplicar(ob)
    ctx.add("corpo", ob, t, vies=vies)
    return ob


def asa(ctx, lado, cam, rx, rz, linhas, t=0.012, segs=12, vies=None, grupo="corpo"):
    cam = [(x * lado, y, z) for x, y, z in cam]
    m = tubo("asa", cam, rx, rz, segs=segs, linhas=linhas)
    subdiv(m, 1); aplicar(m)
    ctx.add(grupo, m, t, vies=vies)
    return m


ASA_NUA = ([(0.200, 0.430, 0.0), (0.250, 0.390, 0.0), (0.285, 0.320, 0.005), (0.310, 0.250, 0.010),
            (0.322, 0.195, 0.015)],
           [0.034, 0.044, 0.046, 0.038, 0.020], [0.050, 0.070, 0.075, 0.060, 0.028])


def asas_nuas(ctx, cor="branco", cam=None, **kw):
    cam, rx, rz = cam or ASA_NUA
    for lado in (1, -1):
        asa(ctx, lado, cam, rx, rz, [R(cor)] * (len(cam) - 1), **kw)


def cauda(ctx, cor="branco", y=0.20, rg=1.0):
    ob = tubo("cauda", [(0, y, -0.15), (0, y + 0.04, -0.25), (0, y + 0.10, -0.31)],
              [0.075 * rg, 0.06 * rg, 0.016], [0.030, 0.026, 0.010], segs=10, linhas=[R(cor)] * 2)
    subdiv(ob, 1); aplicar(ob)
    ctx.add("corpo", ob, 0.009)


def gola_arco(ctx, y0, alt, rxg, rzg, row, esp=0.013, abertura=152):
    def f(s, t):
        th = math.radians(lerp(-abertura, abertura, s))
        h = alt - 0.55 * alt * (abs(th) / math.radians(abertura)) ** 2
        return ((rxg + 0.012 * t) * math.sin(th), y0 + t * h, -(rzg + 0.012 * t) * math.cos(th))
    g = folha("gola", f, 18, 3, R(row))
    solidify(g, esp); bevel(g, 0.0035); aplicar(g)
    ctx.add("corpo", g, 0.010)


# ---------------------------------------------------------------- skin CLÁSSICO (patinho amarelo fofo)
def skin_classico(ctx):
    am = "amarelo"
    hs = 1.12
    c = 0.62
    # tronco gordinho
    ys = [0.050, 0.080, 0.140, 0.230, 0.330, 0.420, 0.480, 0.505]
    rx = [0.100, 0.175, 0.230, 0.265, 0.258, 0.215, 0.155, 0.105]
    rz = [0.090, 0.160, 0.215, 0.245, 0.238, 0.200, 0.145, 0.100]
    tr = torso(ctx, ys, rx, rz, [R(am)] * 7, t=0.015)
    # cabeça grande (esfera achatada) com pescocinho escondido
    rel = [-0.20, -0.17, -0.12, -0.05, 0.03, 0.10, 0.16, 0.205]
    rr = [0.09, 0.15, 0.20, 0.225, 0.23, 0.21, 0.15, 0.06]
    cab = tubo("cabeca", [(0, c + r * hs, 0.012 * (i > 2)) for i, r in enumerate(rel)],
               [r * hs * 1.08 for r in rr], [r * hs * 1.02 for r in rr], segs=22, linhas=[R(am)] * 7)
    subdiv(cab, 1); aplicar(cab)
    ctx.cab = cab; ctx.HC = (0, c + 0.0, 0.01); ctx.hbvh = bvh_de(cab)
    ctx.add("corpo", cab, 0.014)
    ctx.olho = dict(x=0.092, y=c + 0.045, tam=(0.030, 0.041, 0.017), lev=0.0, glint=True)
    # bico pequeno e redondo
    bico(ctx, c + 0.035, k=0.50, w=0.78, th=1.9, dz=0.215)
    # bochechas rosa
    for lado in (1, -1):
        ctx.add("corpo", decal_cab(ctx, "bochecha", lado * 0.92, -0.10, 0.20, 0.13, "rosa", folga=0.006, n=18), 0.0)
    # topete: 3 penas curvas
    top = c + 0.205 * hs
    for k, (dx, inc) in enumerate(((-0.040, -0.55), (0.0, 0.0), (0.040, 0.55))):
        cam = [(dx * 0.6, top - 0.025, 0.0), (dx * 1.3, top + 0.040, 0.0 + 0.008),
               (dx * 2.2 + inc * 0.02, top + 0.090, 0.030)]
        pena = tubo_s("pena", cam, [0.022, 0.016, 0.005], [0.016, 0.012, 0.004], segs=8, linhas=[R(am)] * 2)
        subdiv(pena, 1); aplicar(pena)
        ctx.add("corpo", pena, 0.008)
    # barriguinha clara (projetada no tronco)
    bv = bvh_de(tr)

    def bar(s, t):
        a = 2 * math.pi * s
        rad = t
        x = 0.135 * rad * math.cos(a)
        y = 0.225 + 0.150 * rad * math.sin(a)
        return sobre(bv, x, y, 0.004)
    b = folha("barriga", bar, 20, 4, R("amarelo2"))
    solidify(b, 0.004); aplicar(b)
    ctx.add("corpo", b, 0.0)
    # asinhas (separadas do tronco, levemente abertas)
    cam = [(0.248, 0.385, 0.0), (0.305, 0.335, 0.0), (0.350, 0.275, 0.005), (0.375, 0.215, 0.010)]
    for lado in (1, -1):
        asa(ctx, lado, cam, [0.030, 0.046, 0.042, 0.018], [0.050, 0.085, 0.075, 0.030], [R(am)] * 3)
    cauda(ctx, am, y=0.17, rg=1.1)
    pes(ctx, x=0.105, esc=1.15, y0=0.022)


# ---------------------------------------------------------------- skin DETETIVE
def skin_detetive(ctx):
    c = 0.74
    cabeca_longa(ctx, c)
    bico(ctx, c, k=0.85)
    # tronco branco
    ys = [0.100, 0.140, 0.220, 0.320, 0.400, 0.460, 0.500, 0.525]
    rx = [0.150, 0.195, 0.215, 0.205, 0.178, 0.135, 0.100, 0.080]
    rz = [0.135, 0.172, 0.190, 0.182, 0.160, 0.120, 0.090, 0.074]
    torso(ctx, ys, rx, rz, [R("branco")] * 7)
    cam = [(0.205, 0.405, 0.0), (0.252, 0.350, 0.0), (0.285, 0.285, 0.005), (0.305, 0.225, 0.010),
           (0.312, 0.185, 0.015)]
    for lado in (1, -1):
        asa(ctx, lado, cam, [0.034, 0.044, 0.046, 0.038, 0.020], [0.050, 0.068, 0.072, 0.058, 0.028],
            [R("branco")] * 4)
    cauda(ctx)
    pes(ctx)
    # capa curta xadrez (sino) sobre os ombros, com gola
    cy = [0.525, 0.510, 0.470, 0.415, 0.360, 0.315, 0.285]
    crx = [0.112, 0.128, 0.162, 0.206, 0.238, 0.262, 0.272]
    crz = [0.100, 0.114, 0.146, 0.186, 0.214, 0.236, 0.244]
    capa = tubo("capa", [(0, y, 0.0) for y in cy], crx, crz, segs=26, linhas=[R("xadrez_a")] * 6, tampa0=False,
                tampa1=False)
    onda(capa, 0.40, 0.12, n=6, amp=0.045)
    subdiv(capa, 1); aplicar(capa)
    repintar(capa, plaid(0.0, na=26, dh=0.032, per=4))
    ctx.add("corpo", capa, 0.014)
    # fecho dourado
    p = (0.0, 0.50, 0.118)
    ctx.add("corpo", esfera("fecho", (0.0, 0.497, 0.114), (0.020, 0.020, 0.014), "ouro", n=(0, 0, 1)), 0.006)
    # --- chapéu deerstalker (cabeça)
    ch = c + 0.022
    hy = [ch + y for y in (-0.012, 0.0, 0.030, 0.070, 0.105, 0.128, 0.138)]
    hrx = [0.142, 0.146, 0.144, 0.132, 0.108, 0.074, 0.034]
    hrz = [0.150, 0.154, 0.152, 0.140, 0.116, 0.080, 0.036]
    copa = tubo("copa", [(0, y, 0.022) for y in hy], hrx, hrz, segs=26, linhas=[R("xadrez_a")] * 6)
    subdiv(copa, 1); aplicar(copa)
    repintar(copa, plaid(ch, na=26, dh=0.030, per=4, cz=0.022))
    ctx.add("cabeca", copa, 0.012)
    # abas (frente e trás)
    def aba_f(s, t, sinal=1):
        x = (s * 2 - 1) * lerp(0.100, 0.082, t)
        z = 0.022 + sinal * (0.140 + 0.105 * t)
        y = ch + 0.020 - 0.040 * t * (1 if sinal > 0 else -0.35)
        return (x, y, z)
    for nome, sg in (("aba_f", 1), ("aba_t", -1)):
        ab = folha(nome, lambda s, t, sg=sg: aba_f(s, t, sg), 8, 4, R("couro"))
        solidify(ab, 0.018); bevel(ab, 0.004); aplicar(ab)
        ctx.add("cabeca", ab, 0.010)
    # abas laterais amarradas para cima: faixa xadrez no topo + laço
    cam = [(0, ch + 0.118, -0.115), (0, ch + 0.150, -0.060), (0, ch + 0.158, 0.022), (0, ch + 0.150, 0.100),
           (0, ch + 0.118, 0.155)]
    rid = tubo_s("laco_faixa", cam, [0.030, 0.034, 0.034, 0.034, 0.030], [0.016, 0.018, 0.018, 0.018, 0.016],
                 segs=10, linhas=[R("xadrez_b")] * 4)
    subdiv(rid, 1); aplicar(rid)
    ctx.add("cabeca", rid, 0.009)
    for lado in (1, -1):
        lc = esfera("laco", (0.045 * lado, ch + 0.162, 0.022), (0.036, 0.020, 0.024), "couro", seg=10)
        ctx.add("cabeca", lc, 0.007)
    ctx.add("cabeca", esfera("nó", (0, ch + 0.162, 0.022), (0.016, 0.016, 0.016), "couro", seg=10), 0.006)
    # --- cachimbo no canto do bico
    by = c - 0.112
    haste = tubo_s("haste", [(0.050, by, 0.140), (0.095, by - 0.010, 0.235), (0.125, by - 0.004, 0.300)],
                   [0.014] * 3, [0.014] * 3, segs=8, linhas=[R("preto")] * 2)
    subdiv(haste, 1); aplicar(haste)
    ctx.add("cabeca", haste, 0.007)
    fornalha = tubo_s("fornalha", [(0.130, by - 0.035, 0.335), (0.130, by + 0.015, 0.335), (0.130, by + 0.060, 0.335),
                                   (0.130, by + 0.075, 0.335)],
                      [0.032, 0.036, 0.042, 0.047], [0.032, 0.036, 0.042, 0.047], segs=14, linhas=[R("madeira")] * 3)
    subdiv(fornalha, 1); aplicar(fornalha)
    ctx.add("cabeca", fornalha, 0.008)
    ctx.add("cabeca", esfera("brasa", (0.130, by + 0.076, 0.335), (0.040, 0.007, 0.040), "preto", seg=12), 0.0)
    # --- lupa na asa +X
    lc = Vector((0.385, 0.345, 0.085))
    ctx.add("mao", toro("aro", lc, (0, 0, 1), 0.082, 0.013, "ouro", seg=28, sec=8), 0.007)
    disco = tubo_s("vidro", [(lc.x, lc.y, lc.z - 0.004), (lc.x, lc.y, lc.z + 0.004)], [0.081, 0.081], [0.081, 0.081],
                   segs=28, linhas=[R("vidro")])
    # tubo é alongado em z (eixo do caminho): raios dão o disco no plano xy
    ctx.add("mao", disco, 0.0, plano=True)
    cabo = tubo_s("cabo", [(0.300, 0.195, 0.018), (0.328, 0.240, 0.040), (0.352, 0.268, 0.068)],
                  [0.018] * 3, [0.018] * 3, segs=10, linhas=[R("madeira")] * 2)
    subdiv(cabo, 1); aplicar(cabo)
    ctx.add("mao", cabo, 0.007)
    ctx.add("mao", esfera("cabo_ponta", (0.300, 0.195, 0.018), (0.022, 0.022, 0.022), "madeira", seg=10), 0.007)


# ---------------------------------------------------------------- skin JASON
def skin_jason(ctx):
    c = 0.72
    cabeca_longa(ctx, c)
    ctx.olho["lev"] = 0.011
    ctx.olho["x"] = 0.074
    bico(ctx, c, k=0.72, w=0.90, th=0.9)
    # jaqueta verde-oliva
    ys = [0.100, 0.130, 0.200, 0.300, 0.390, 0.450, 0.490, 0.520]
    rx = [0.205, 0.215, 0.205, 0.188, 0.172, 0.150, 0.116, 0.084]
    rz = [0.170, 0.180, 0.172, 0.160, 0.148, 0.128, 0.100, 0.074]
    lin = [R("oliva2")] + [R("oliva")] * 6
    jaq = torso(ctx, ys, rx, rz, lin, t=0.015, vies=P.vies_baixo)
    bvh = bvh_de(jaq, ctx.cab)
    # mangas separadas do tronco, punhos de malha e ponta branca
    cam = [(0.165, 0.440, 0.0), (0.215, 0.385, 0.004), (0.252, 0.305, 0.016), (0.272, 0.235, 0.028),
           (0.280, 0.195, 0.034), (0.280, 0.150, 0.040)]
    r = [0.060, 0.064, 0.060, 0.052, 0.042, 0.027]
    for lado in (1, -1):
        m = tubo("manga", [(x * lado, y, z) for x, y, z in cam], r, r, segs=12,
                 linhas=[R("oliva")] * 3 + [R("oliva2"), R("branco")])
        subdiv(m, 1); aplicar(m)
        ctx.add("corpo", m, 0.012, vies=P.vies_baixo)
    cauda(ctx)
    pes(ctx)
    gola_arco(ctx, 0.445, 0.105, 0.112, 0.096, "oliva2")
    # zíper + bolsos + gotas de sangue
    zip_ = folha("ziper", lambda s, t: sobre(bvh, lerp(-0.006, 0.006, s), lerp(0.505, 0.115, t), 0.004), 1, 14,
                 R("prata"))
    solidify(zip_, 0.004); aplicar(zip_)
    ctx.add("corpo", zip_, 0.0)
    for lado in (1, -1):
        def bol(s, t, lado=lado):
            x = lado * lerp(0.050, 0.130, s)
            y = lerp(0.205, 0.130, t) - (0.015 if t > 0.0 else 0) * 0
            return sobre(bvh, x, y, 0.010)
        bo = folha("bolso", bol, 4, 3, R("oliva2"))
        solidify(bo, 0.012); bevel(bo, 0.003); aplicar(bo)
        ctx.add("corpo", bo, 0.008)
    for (x, y, rx_, ry_) in ((-0.110, 0.330, 0.022, 0.036), (0.090, 0.270, 0.018, 0.026), (-0.060, 0.400, 0.012, 0.018)):
        def sg(s, t, x=x, y=y, rx_=rx_, ry_=ry_):
            a = 2 * math.pi * s
            return sobre(bvh, x + rx_ * t * math.cos(a), y + ry_ * t * math.sin(a), 0.005)
        sp = folha("sangue", sg, 12, 3, R("vermelho"))
        solidify(sp, 0.003); aplicar(sp)
        ctx.add("corpo", sp, 0.0)
    # ---- máscara de hóquei (cabeça)
    def ela(az):
        return math.radians(-27 - 26 * min(1, abs(az) / 95) ** 1.6)
    def eha(az):
        return math.radians(54 - 24 * (abs(az) / 95) ** 2)
    nu, nv = 26, 12
    bm = bmesh.new()
    gr = [[None] * (nv + 1) for _ in range(nu + 1)]
    NN = {}
    for i in range(nu + 1):
        azd = lerp(-95, 95, i / nu)
        for j in range(nv + 1):
            el = lerp(ela(azd), eha(azd), j / nv)
            p, n = sup(ctx, math.radians(azd), el, 0.005)
            gr[i][j] = bm.verts.new(V(p)); NN[gr[i][j]] = n
    bm.verts.ensure_lookup_table()
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((gr[i][j], gr[i + 1][j], gr[i + 1][j + 1], gr[i][j + 1]))
            f.material_index = R("mascara")
    _orienta(bm, lambda f: NN[f.verts[0]])
    mk = objeto("mascara", bm)
    solidify(mk, 0.011, 1.0); bevel(mk, 0.003); aplicar(mk)
    ctx.add("cabeca", mk, 0.008)
    F = 0.0215
    ax = math.radians(26)
    for lado in (1, -1):
        d = decal_cab(ctx, "oco_olho", lado * ax, 0.0, 0.24, 0.15, "oco", folga=F, rot=-lado * 0.40, n=18)
        ctx.add("cabeca", d, 0.0)
        for (a_, e_) in ((56, -24), (68, -15), (66, -32)):
            h = decal_cab(ctx, "furo", lado * math.radians(a_), math.radians(e_), 0.105, 0.105, "oco", folga=F, n=12)
            ctx.add("cabeca", h, 0.0)
    # borda escura da máscara
    az_ = [math.radians(a_) for a_ in range(-95, 96, 19)]
    laco = [(a_, ela(math.degrees(a_))) for a_ in az_] + \
           [(a_, eha(math.degrees(a_))) for a_ in reversed(az_)] + [(az_[0], ela(-80))][:0]
    ctx.add("cabeca", cinta_cab(ctx, "borda", laco, 0.014, "oco", folga=F - 0.003, subs=3), 0.0)
    # marcas vermelhas: V na testa e riscos nas bochechas
    r1 = cinta_cab(ctx, "marca", [(-0.34, 0.60), (0.0, 0.26), (0.34, 0.60)], 0.026, "vermelho", folga=F + 0.001)
    ctx.add("cabeca", r1, 0.0)
    r2 = cinta_cab(ctx, "marca", [(0.66, 0.02), (0.80, -0.20), (0.92, -0.48)], (0.036, 0.012), "vermelho", folga=F + 0.001)
    ctx.add("cabeca", r2, 0.0)
    r3 = cinta_cab(ctx, "marca", [(-0.50, 0.12), (-0.66, -0.10), (-0.80, -0.30)], (0.026, 0.010), "vermelho", folga=F + 0.001)
    ctx.add("cabeca", r3, 0.0)
    # tiras elásticas
    for el in (0.55, -0.05):
        st = cinta_cab(ctx, "tira", [(1.30, el), (2.2, el + 0.05), (3.1, el + 0.08), (4.0, el + 0.05), (4.9, el)], 0.028,
                       "preto", folga=0.005, esp=0.004)
        ctx.add("cabeca", st, 0.004)


# ---------------------------------------------------------------- skin PIRATA
def skin_pirata(ctx):
    c = 0.74
    cabeca_longa(ctx, c)
    bico(ctx, c, k=0.85)
    # camisa listrada (tronco) + calça + faixa
    n = 14
    yy = [0.150 + 0.360 * i / (n - 1) for i in range(n)]
    tab = [(0.10, 0.150, 0.135), (0.15, 0.205, 0.178), (0.22, 0.215, 0.185), (0.32, 0.200, 0.172),
           (0.40, 0.176, 0.152), (0.46, 0.140, 0.118), (0.50, 0.105, 0.090), (0.525, 0.082, 0.075)]
    rxs, rzs = zip(*[interp(tab, y) for y in yy])
    lin = [R("azul") if i % 2 == 0 else R("branco") for i in range(n - 1)]
    cam = tubo("camisa", [(0, y, 0) for y in yy], list(rxs), list(rzs), segs=24, linhas=lin)
    subdiv(cam, 1); aplicar(cam)
    ctx.add("corpo", cam, 0.014)
    # calça escura, barra irregular
    yc = [0.095, 0.130, 0.180, 0.215]
    cal = tubo("calca", [(0, y, 0) for y in yc], [0.168, 0.200, 0.214, 0.218], [0.150, 0.178, 0.186, 0.188], segs=24,
               linhas=[R("calca")] * 3)
    subdiv(cal, 1); aplicar(cal)
    ctx.add("corpo", cal, 0.014)
    # faixa vermelha na cintura + nó + pontas
    fx = tubo("faixa", [(0, y, 0) for y in (0.205, 0.235, 0.265)], [0.226, 0.232, 0.224], [0.192, 0.198, 0.191],
              segs=24, linhas=[R("vermelho")] * 2, tampa0=False, tampa1=False)
    subdiv(fx, 1); aplicar(fx)
    ctx.add("corpo", fx, 0.010)
    ctx.add("corpo", esfera("no", (0.175, 0.232, 0.150), (0.040, 0.034, 0.034), "vermelho", seg=10), 0.008)
    for dx, dz in ((0.0, 0.0), (0.03, 0.02)):
        pt = tubo_s("ponta", [(0.178 + dx, 0.225, 0.158), (0.190 + dx, 0.170, 0.172 + dz), (0.200 + dx, 0.125, 0.175 + dz)],
                    [0.022, 0.024, 0.026], [0.008, 0.007, 0.006], segs=8, linhas=[R("vermelho")] * 2)
        subdiv(pt, 1); aplicar(pt)
        ctx.add("corpo", pt, 0.006)
    # fivela dourada
    # mangas listradas (separadas do tronco)
    ac = [(0.205, 0.425, 0.0), (0.245, 0.380, 0.004), (0.276, 0.310, 0.016), (0.296, 0.245, 0.028),
          (0.304, 0.205, 0.034), (0.304, 0.165, 0.040)]
    rr = [0.058, 0.062, 0.058, 0.050, 0.040, 0.026]
    for lado in (1, -1):
        m = tubo("manga", [(x * lado, y, z) for x, y, z in ac], rr, rr, segs=12,
                 linhas=[R("azul"), R("branco"), R("azul"), R("branco"), R("branco")])
        subdiv(m, 1); aplicar(m)
        ctx.add("corpo", m, 0.012)
    cauda(ctx)
    pes(ctx)
    # colarinho em V (camisa branca)
    gola_arco(ctx, 0.478, 0.050, 0.098, 0.086, "branco", esp=0.010, abertura=140)
    # ---- tricórnio
    cy = c + 0.060
    base_y = c + 0.026
    copa = tubo("copa", [(0, base_y + y, 0.022) for y in (0.0, 0.030, 0.085, 0.130, 0.155)],
                [0.134, 0.134, 0.128, 0.110, 0.074], [0.142, 0.142, 0.136, 0.118, 0.080], segs=24,
                linhas=[R("cartola")] * 4)
    subdiv(copa, 1); aplicar(copa)
    def Rr(a):
        return 0.272 * (1 + 0.20 * math.cos(3 * a))
    def brim(s, t):
        a = 2 * math.pi * s
        r = lerp(0.128, 1.0, t) * (Rr(a) if t > 0.0 else 0.128)
        r = lerp(0.128, Rr(a), t)
        lift = 0.082 * max(0.0, -math.cos(3 * a)) ** 0.9 * t ** 1.6
        y = base_y + 0.030 - 0.018 * t * (math.cos(3 * a) + 1) / 2 * 0.6 + lift
        return (r * math.sin(a), y, 0.022 + r * math.cos(a))
    br = folha("aba", brim, 36, 5, R("cartola"))
    bm = bmesh.new(); bm.from_mesh(br.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(br.data); bm.free()
    solidify(br, 0.014); bevel(br, 0.0035); aplicar(br)
    def ouro_borda(cc):
        a = math.atan2(cc.x, cc.z - 0.022)
        rad = math.hypot(cc.x, cc.z - 0.022)
        return R("ouro") if rad > 0.90 * Rr(a) else None
    repintar(br, ouro_borda)
    # caveira na frente da copa
    bvc = bvh_de(copa)
    pp, nn = projetar(bvc, 0.0, base_y + 0.092, 0.003)
    crani = esfera("cranio", pp + nn * 0.004, (0.030, 0.028, 0.014), "osso", n=nn, seg=12)
    mand = esfera("mandibula", pp + Vector((0, -0.026, 0.0)) + nn * 0.003, (0.019, 0.014, 0.012), "osso", n=nn, seg=10)
    olhos_c = [esfera("ocaso", pp + Vector((0.012 * s, 0.002, 0.0)) + nn * 0.016, (0.0085, 0.010, 0.004), "preto", n=nn, seg=8)
               for s in (1, -1)]
    ossos = []
    for sg in (1, -1):
        p0, n0 = projetar(bvc, -0.050 * sg, base_y + 0.030, 0.006)
        p1, n1 = projetar(bvc, 0.050 * sg, base_y + 0.062, 0.006)
        ossos.append(fio("osso", [tuple(p0), tuple(p1)], 0.0075, "osso", segs=6))
    hat = [copa, br, crani, mand] + olhos_c + ossos
    pivo = (0.0, base_y, 0.022)
    for ob in hat:
        girar(ob, pivo, (0, 0, 1), math.radians(-6))
    ctx.add("cabeca", copa, 0.012)
    ctx.add("cabeca", br, 0.012)
    for ob in [crani, mand] + ossos:
        ctx.add("cabeca", ob, 0.004)
    for ob in olhos_c:
        ctx.add("cabeca", ob, 0.0)
    # ---- tapa-olho no olho +X + tiras
    ax = math.radians(26)
    pt = decal_cab(ctx, "tapa", ax, -0.02, 0.36, 0.30, "cartola", folga=0.007, esp=0.010, n=18)
    ctx.add("cabeca", pt, 0.006)
    s1 = cinta_cab(ctx, "tira", [(0.62, 0.06), (0.34, 0.42), (-0.05, 0.85)], 0.014, "preto", folga=0.006, esp=0.005)
    ctx.add("cabeca", s1, 0.004)
    s2 = cinta_cab(ctx, "tira", [(0.80, -0.02), (1.5, 0.05), (2.4, 0.12), (3.4, 0.12)], 0.014, "preto", folga=0.006,
                   esp=0.005)
    ctx.add("cabeca", s2, 0.004)
    # brinco de ouro
    p, nrm = sup(ctx, math.radians(-90), -0.18, 0.0)
    ctx.add("cabeca", toro("brinco", p + Vector((-0.012, -0.020, 0.0)), (1, 0, 0), 0.026, 0.0075, "ouro"), 0.005)


# ---------------------------------------------------------------- skin RICAÇO
def skin_ricaco(ctx):
    c = 0.72
    cabeca_longa(ctx, c)
    ctx.olho["x"] = 0.074
    bico(ctx, c, k=0.85)
    # fraque
    ys = [0.100, 0.135, 0.210, 0.310, 0.395, 0.455, 0.495, 0.522]
    rx = [0.185, 0.200, 0.200, 0.184, 0.168, 0.146, 0.112, 0.082]
    rz = [0.160, 0.172, 0.172, 0.158, 0.145, 0.126, 0.098, 0.074]
    fr = torso(ctx, ys, rx, rz, [R("fraque")] * 7, t=0.015, vies=P.vies_baixo)
    bvh = bvh_de(fr, ctx.cab)
    cam = [(0.165, 0.440, 0.0), (0.212, 0.385, 0.004), (0.246, 0.305, 0.016), (0.264, 0.235, 0.028),
           (0.272, 0.195, 0.034), (0.272, 0.155, 0.040)]
    r = [0.058, 0.062, 0.058, 0.050, 0.040, 0.026]
    for lado in (1, -1):
        cm = cam if lado < 0 else [(0.165, 0.440, 0.0), (0.222, 0.395, 0.004), (0.280, 0.335, 0.016),
                                   (0.330, 0.292, 0.030), (0.362, 0.270, 0.044), (0.378, 0.258, 0.052)]
        cm = [(x * lado, y, z) for x, y, z in cm] if lado < 0 else cm
        m = tubo("manga", [(x * lado, y, z) for x, y, z in cam] if lado < 0 else cm, r, r, segs=12,
                 linhas=[R("fraque")] * 3 + [R("fraque"), R("branco")])
        subdiv(m, 1); aplicar(m)
        ctx.add("corpo", m, 0.012, vies=P.vies_baixo)
    cauda(ctx)
    pes(ctx)
    # abas do fraque (atrás)
    def aba(s, t):
        x = (s * 2 - 1) * lerp(0.100, 0.150, t)
        z = -lerp(0.150, 0.215, t)
        y = lerp(0.300, 0.058, t)
        return (x, y + 0.0, z + 0.012 * math.sin(math.pi * s * 4) * t)
    ab = folha("abas", aba, 10, 6, R("fraque"))
    solidify(ab, 0.012); bevel(ab, 0.003); aplicar(ab)
    ctx.add("corpo", ab, 0.010, vies=P.vies_baixo)
    # camisa social, lapelas, colete dourado
    camisa = folha("camisa", lambda s, t: sobre(bvh, lerp(-1, 1, s) * lerp(0.060, 0.048, t), lerp(0.512, 0.200, t), 0.006),
                   4, 10, R("branco"))
    solidify(camisa, 0.006); aplicar(camisa)
    ctx.add("corpo", camisa, 0.007)
    colete = folha("colete", lambda s, t: sobre(bvh, lerp(-1, 1, s) * lerp(0.052, 0.052, t), lerp(0.330, 0.150, t), 0.009),
                   4, 8, R("ouro"))
    solidify(colete, 0.006); bevel(colete, 0.002); aplicar(colete)
    ctx.add("corpo", colete, 0.007)
    for lado in (1, -1):
        def lap(s, t, lado=lado):
            ax_, ay = 0.045 * lado, 0.524
            bx, by = 0.160 * lado, 0.478
            cx, cy2 = 0.040 * lado, 0.318
            x = lerp(lerp(ax_, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh, x, y, 0.012)
            lev = 0.040 * (s ** 2) * (1 - t * 0.6)
            return (p.x + 0.004 * lado * s, p.y + 0.006 * s, p.z + lev)
        l = folha("lapela", lap, 8, 10, R("fraque"))
        solidify(l, 0.014); bevel(l, 0.004); aplicar(l)
        ctx.add("corpo", l, 0.010)
    for y in (0.290, 0.225, 0.160):
        p, n = projetar(bvh, 0.0, y, 0.0)
        ctx.add("corpo", esfera("botao", p + n * 0.010, (0.017, 0.017, 0.010), "ouro", n=n, seg=10), 0.005)
    # corrente de relógio (colete -> bolso)
    ch = [sobre(bvh, x, y, 0.016) for x, y in ((0.0, 0.318), (-0.040, 0.296), (-0.082, 0.288), (-0.108, 0.300))]
    ctx.add("corpo", fio("corrente", ch, 0.0045, "ouro", segs=6), 0.003)
    # gravata borboleta vermelha
    pn, nn = projetar(bvh, 0.0, 0.488, 0.015)
    for lado in (1, -1):
        asab = poligonos("laco", [[(0.010 * lado, 0.488, pn.z), (0.078 * lado, 0.525, pn.z - 0.012),
                                   (0.088 * lado, 0.488, pn.z - 0.016), (0.078 * lado, 0.451, pn.z - 0.012)]],
                         [R("vermelho")])
        solidify(asab, 0.018); bevel(asab, 0.004); subdiv(asab, 1); aplicar(asab)
        ctx.add("corpo", asab, 0.007)
    ctx.add("corpo", esfera("no", (0.0, 0.488, pn.z + 0.004), (0.020, 0.024, 0.018), "vermelho", seg=10), 0.006)
    # ---- cartola
    hb = c + 0.026
    cr_y = [0.0, 0.030, 0.110, 0.190, 0.222, 0.236, 0.242]
    cr_rx = [0.122, 0.122, 0.124, 0.128, 0.128, 0.108, 0.066]
    copa = tubo("copa", [(0, hb + y, 0.022) for y in cr_y], cr_rx, [r_ * 1.06 for r_ in cr_rx], segs=24,
                linhas=[R("ouro"), R("cartola"), R("cartola"), R("cartola"), R("cartola"), R("cartola")])
    # faixa dourada nos primeiros 0.05
    subdiv(copa, 1); aplicar(copa)
    repintar(copa, lambda cc: R("ouro") if cc.y < hb + 0.058 else None)
    ctx.add("cabeca", copa, 0.012)
    def aba_(s, t):
        a = 2 * math.pi * s
        rr_ = lerp(0.126, 0.215, t)
        x, z = rr_ * 1.0 * math.sin(a), rr_ * 1.06 * math.cos(a)
        y = hb - 0.002 + 0.022 * t ** 2.2
        return (x, y, z + 0.022)
    ab2 = folha("aba", aba_, 32, 4, R("cartola"))
    bm = bmesh.new(); bm.from_mesh(ab2.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(ab2.data); bm.free()
    solidify(ab2, 0.014); bevel(ab2, 0.004); aplicar(ab2)
    ctx.add("cabeca", ab2, 0.012)
    # ---- monóculo (olho -X) com corrente
    p, n = sup(ctx, math.radians(-27), 0.0, 0.0)
    cen = p + n * 0.012
    ctx.add("cabeca", toro("monoculo", cen, n, 0.050, 0.0085, "ouro", seg=26, sec=8), 0.006)
    ctx.add("cabeca", fio("corrente_m", [tuple(cen + Vector((-0.002, -0.052, 0.002))), (-0.100, c - 0.125, 0.150),
                                         (-0.135, c - 0.205, 0.158), (-0.120, 0.470, 0.172)], 0.0045, "ouro", segs=6), 0.003)
    # ---- saco de dinheiro na asa +X
    bx, bz = 0.385, 0.052
    sy = [0.0, 0.014, 0.050, 0.100, 0.150, 0.185, 0.205, 0.215, 0.238, 0.262]
    sr = [0.060, 0.098, 0.122, 0.121, 0.098, 0.058, 0.036, 0.036, 0.052, 0.046]
    saco = tubo("saco", [(bx, y, bz) for y in sy], sr, sr, segs=18, linhas=[R("saco")] * 9, tampa0=True)
    subdiv(saco, 1); aplicar(saco)
    ctx.add("mao", saco, 0.012)
    ctx.add("mao", toro("amarra", (bx, 0.206, bz), (0, 1, 0), 0.040, 0.0085, "ouro"), 0.004)
    # cifrão dourado
    zf = bz + 0.124
    rS = 0.020
    top = [(rS * math.cos(math.radians(a)), 0.140 + rS + rS * math.sin(math.radians(a))) for a in range(30, 271, 30)]
    bot = [(rS * math.cos(math.radians(a)), 0.140 - rS + rS * math.sin(math.radians(a))) for a in range(90, -151, -30)]
    pts = [(bx + x, y, zf - 0.012 * (abs(x) / rS) ** 2) for x, y in top + bot[1:]]
    ctx.add("mao", fio("cifrao", pts, 0.0055, "ouro", segs=6), 0.0025)
    ctx.add("mao", fio("cifrao_v", [(bx, 0.095, zf - 0.004), (bx, 0.186, zf - 0.004)], 0.0045, "ouro", segs=6), 0.002)
    # moedas no chão
    for k, (mx_, mz_) in enumerate(((0.500, 0.170), (0.470, 0.230))):
        mo = tubo_s("moeda", [(mx_, 0.0, mz_), (mx_, 0.014, mz_)], [0.034, 0.034], [0.034, 0.034], segs=14,
                    linhas=[R("ouro")])
        mo = mo
        ctx.add("mao", mo, 0.004, plano=False)
    # asa +X estendida até o nó do saco
    # (a asa padrão fica no corpo; aqui substitui a manga +X por uma que alcança a amarra)


SKINS = ["classico", "detetive", "psicopato", "jason", "pirata", "ricaco"]
FUN = {"classico": skin_classico, "detetive": skin_detetive, "jason": skin_jason, "pirata": skin_pirata,
       "ricaco": skin_ricaco}


# ---------------------------------------------------------------- montagem / exportação
def montar(ctx, saida):
    partes = ctx.partes
    contornos = {g: [casco(ob, t, f"h{g}{i}") for i, (ob, t) in enumerate(l) if t > 0] for g, l in partes.items()}
    # olhos (antes da normalização, na superfície da cabeça)
    olhos = []
    o = ctx.olho
    bvh = ctx.hbvh
    for nome, lado in (("olho_e", 1), ("olho_d", -1)):
        p, n = projetar(bvh, o["x"] * lado, o["y"], 0.0)
        n = n.normalized()
        a, b, cc = o["tam"]
        base = p - n * 0.001 + n * o["lev"]
        pr = esfera(nome + "_p", base, (a, b, cc), "preto", n=n, seg=14, an=10)
        gl = esfera(nome + "_g", base, (0, 0, 0), "olho_b", n=n)
        # brilhinho: elipsoide pequeno em cima/esquerda do olho
        x_ax = Vector((0, 1, 0)).cross(n).normalized()
        y_ax = n.cross(x_ax).normalized()
        cg = base + x_ax * (-0.28 * a) + y_ax * (0.32 * b) + n * (1.0 * cc)
        bpy.data.objects.remove(gl)
        gl = esfera(nome + "_g", cg, (0.30 * a, 0.30 * b, 0.40 * cc), "olho_b", n=n, seg=8, an=6)
        P.uv_toon(pr, True); P.uv_toon(gl, True)
        ob = juntar(nome, [pr, gl])
        olhos.append((ob, base))
    # bbox -> altura 1
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    todos = [ob for g in partes.values() for ob, _ in g] + [h for hs in contornos.values() for h in hs]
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
    for ob in todos + [ob for ob, _ in olhos]:
        xf(ob)
    nos = {}
    nomes = {"corpo": "pato_corpo", "cabeca": "cabeca", "mao": "mao"}
    for g, l in partes.items():
        if l:
            nos[nomes[g]] = juntar(nomes[g], [o_ for o_, _ in l])
            if contornos[g]:
                nos["contorno_" + ("corpo" if g == "corpo" else g)] = juntar("contorno_" + g, contornos[g])
        else:
            for h in contornos[g]:
                bpy.data.objects.remove(h)
    for ob, _ in olhos:
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[ob.name] = ob
    # materiais
    tex = AQUI / "pato_rampa.png"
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


def renomear_no(glb, antigo, novo):
    d = pathlib.Path(glb).read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + n])
    for nd in j["nodes"]:
        if nd["name"] == antigo:
            nd["name"] = novo
    for m in j["meshes"]:
        if m.get("name") == antigo:
            m["name"] = novo
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    resto = d[20 + n:]
    total = 12 + 8 + len(js) + len(resto)
    pathlib.Path(glb).write_bytes(d[:8] + struct.pack("<I", total) + struct.pack("<I", len(js)) + d[16:20] + js + resto)


def gerar(skin, saida, verbose=False):
    saida = pathlib.Path(saida)
    if skin == "psicopato":
        P.NLIN = 16
        partes = P.construir(verbose)
        P.normalizar_e_montar(partes, saida, verbose)
        renomear_no(saida, "psicopato_corpo", "pato_corpo")
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        P.NLIN = NL
        ctx = Ctx()
        FUN[skin](ctx)
        montar(ctx, saida)
    r = P.verificar(saida)
    print(skin, r["tris"], "tris", r["kb"], "KB", "bbox", r["bbox_min"], r["bbox_max"])
    if verbose:
        print(json.dumps(r, ensure_ascii=False))
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--skin", choices=SKINS)
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    d = pathlib.Path(a.saida)
    d.mkdir(parents=True, exist_ok=True)
    for s in ([a.skin] if a.skin else SKINS):
        gerar(s, d / f"pato_{s}.glb", a.verbose)


if __name__ == "__main__":
    main()
