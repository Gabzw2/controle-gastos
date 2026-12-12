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
import pato_boca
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
    "mascara":  ("EEE3B8", "CFC08C", "A89A68", "FFF6D2"),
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
    "botao":    ("3F352E", "2B241F", "1C1714", "74645A"),
    "tweed":    ("7A5636", "56391F", "3A2614", "9B7549"),
    "oliva_g":  ("8A9552", "69743F", "4A5430", "A9B472"),
    "boca":     ("5A1E2A", "421520", "2C0C14", None),
    "lingua":   ("F27C92", "D2566F", "A63A55", "FFA3B5"),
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
        s.partes = {"corpo": [], "cabeca": [], "mao": [], "mand": []}
        s.cab = None
        s.HC = (0, 0.7, 0.02)
        s.hbvh = None
        s.olho = None  # dict(x, y, tam, lev, glint)
        s.pivo_mand = None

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
HS = 1.10   # cabeça (crânio) um pouco maior: mais carisma, olhos e bico mais legíveis


def cabeca_longa(ctx, c, cor="branco", base_y=0.40):
    yb = c - 0.131
    L = yb - base_y
    ys = [base_y, base_y + L * 0.4, base_y + L * 0.75, yb, c - 0.087, c - 0.062, c - 0.032, c - 0.002,
          c + 0.028, c + 0.053, c + 0.070]
    rx = [0.082, 0.070, 0.064, 0.068, 0.096, 0.120, 0.128, 0.124, 0.110, 0.080, 0.040]
    rz = [0.076, 0.066, 0.062, 0.068, 0.100, 0.124, 0.132, 0.130, 0.116, 0.086, 0.044]
    zo = [0.0, 0.0, 0.0, 0.004, 0.012, 0.02, 0.022, 0.02, 0.015, 0.01, 0.008]
    for i in range(4, 11):
        ys[i] = c + (ys[i] - c) * HS
        rx[i] *= HS
        rz[i] *= HS
        zo[i] *= HS
    cab = tubo("cabeca", [(0, y, z) for y, z in zip(ys, zo)], rx, rz, segs=18, linhas=[R(cor)] * 10)
    subdiv(cab, 1); aplicar(cab)
    ctx.cab = cab
    ctx.HC = (0, c, 0.02)
    ctx.hbvh = bvh_de(cab)
    ctx.add("corpo", cab, 0.013)
    ctx.olho = dict(x=0.084, y=c - 0.008, tam=(0.023, 0.031, 0.012), lev=0.0, glint=True)
    return cab


def bico(ctx, c, k=1.0, w=1.0, th=1.0, dz=0.085, row="laranja"):
    ry = [-0.072, -0.072, -0.078, -0.090, -0.106, -0.116]
    zs = ZU = pato_boca.ZU
    wx = [0.078, 0.104, 0.122, 0.128, 0.112, 0.060]
    tz = [0.040, 0.040, 0.034, 0.028, 0.022, 0.012]
    bs = tubo("bico_cima", [(0, c + y, dz + (z - 0.085) * k) for y, z in zip(ry, zs)], [a * w for a in wx],
              [a * th for a in tz], segs=16, linhas=[R(row)] * 5)
    subdiv(bs, 1); aplicar(bs)
    pato_boca.pintar_teto(bs, R("boca"))
    ctx.add("corpo", bs, 0.011)
    ctx.pivo_mand = pato_boca.construir(c, dz, k, w, ctx.add, R)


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


# ---------------------------------------------------------------- base "ganso" (corpo do Psicopato aprovado)
CG = 0.805  # centro da cabeça do Psicopato (0.76 + DH)
CY = [0.100, 0.140, 0.220, 0.320, 0.400, 0.460, 0.500, 0.522]
CRX = [0.218, 0.218, 0.203, 0.186, 0.174, 0.156, 0.118, 0.082]
CRZ = [0.176, 0.181, 0.172, 0.160, 0.149, 0.131, 0.102, 0.074]
MANGA = [(0.15, 0.455, 0.0), (0.19, 0.385, 0.004), (0.222, 0.300, 0.016), (0.236, 0.225, 0.028),
         (0.240, 0.190, 0.034), (0.238, 0.150, 0.040)]
MANGA_R = [0.060, 0.064, 0.060, 0.052, 0.040, 0.026]


def ganso_cabeca(ctx, cor="branco", vivo=False):
    """Cabeça/pescoço/bico/olho idênticos aos do Psicopato (olho de pontinho); `vivo` = olho maior com brilho."""
    cabeca_longa(ctx, CG, cor)
    if vivo:
        ctx.olho = dict(x=0.084, y=CG + 0.002, tam=(0.0195, 0.027, 0.011), lev=0.0, glint=True)
    else:
        ctx.olho = dict(x=0.080, y=CG + 0.002, tam=(0.0165, 0.0215, 0.010), lev=0.0, glint=False)
    bico(ctx, CG)


def casaco(ctx, row, linhas=None, vies=P.vies_baixo, escala=1.0):
    lin = linhas or [R(row)] * 7
    return torso(ctx, CY, [r * escala for r in CRX], [r * escala for r in CRZ], lin, t=0.015, vies=vies)


def mangas(ctx, linhas, vies=P.vies_baixo, cam=None, r=None):
    for lado in (1, -1):
        m = tubo("manga", [(x * lado, y, z) for x, y, z in (cam or MANGA)], r or MANGA_R, r or MANGA_R, segs=12,
                 linhas=linhas)
        subdiv(m, 1); aplicar(m)
        ctx.add("corpo", m, 0.012, vies=vies)


def frente_casaco(ctx, bvh, lapela, camisa="branco", gravata="vermelho", botoes="botao", botao_x=0.068):
    """Camisa em V, colarinho, lapelas grandes, gravata, traspasse e botões (como o Psicopato)."""
    c1 = folha("camisa", lambda s, t: sobre(bvh, lerp(-1, 1, s) * lerp(0.050, 0.012, t), lerp(0.535, 0.31, t), 0.006),
               4, 10, R(camisa))
    solidify(c1, 0.006); aplicar(c1)
    ctx.add("corpo", c1, 0.007)
    for lado in (1, -1):
        def col(s, t, lado=lado):
            ax, ay = 0.012 * lado, 0.525
            bx, by = 0.060 * lado, 0.493
            cx, cy2 = 0.016 * lado, 0.478
            x = lerp(lerp(ax, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh, x, y, 0.014)
            return (p.x, p.y, p.z + 0.012 * s * (1 - t))
        c = folha("colarinho", col, 4, 3, R(camisa))
        solidify(c, 0.006); aplicar(c)
        ctx.add("corpo", c, 0.007)

        def lap(s, t, lado=lado):
            ax, ay = 0.040 * lado, 0.530
            bx, by = 0.175 * lado, 0.485
            cx, cy2 = 0.012 * lado, 0.300
            x = lerp(lerp(ax, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh, x, y, 0.012)
            lev = 0.042 * (s ** 2) * (1 - t * 0.6)
            return (p.x + 0.004 * lado * s, p.y + 0.006 * s, p.z + lev)
        l = folha("lapela", lap, 8, 10, R(lapela))
        solidify(l, 0.014); bevel(l, 0.004); aplicar(l)
        ctx.add("corpo", l, 0.010)
    if gravata:
        def grav(s, t):
            y = lerp(0.510, 0.338, t)
            if t < 0.12:
                w = lerp(0.014, 0.011, t / 0.12)
            elif t < 0.93:
                w = lerp(0.011, 0.027, (t - 0.12) / 0.81)
            else:
                w = lerp(0.027, 0.0, (t - 0.93) / 0.07)
            p, n = projetar(bvh, lerp(-1, 1, s) * w, y, 0.016)
            return (p.x, p.y, p.z + (0.006 if t < 0.12 else 0))
        g = folha("gravata", grav, 4, 18, R(gravata))
        solidify(g, 0.008); bevel(g, 0.0025); aplicar(g)
        ctx.add("corpo", g, 0.007)
    lin = folha("linha", lambda s, t: sobre(bvh, lerp(-0.004, 0.004, s), lerp(0.300, 0.104, t), 0.003), 1, 10,
                R("botao"))
    solidify(lin, 0.003); aplicar(lin)
    ctx.add("corpo", lin, 0.0)
    for x in (-botao_x, botao_x):
        for y in (0.282, 0.212, 0.146):
            xx = x * lerp(0.95, 1.12, (0.282 - y) / 0.136)
            p, n = projetar(bvh, xx, y, 0.0)
            cam = [p - n * 0.004, p + n * 0.008, p + n * 0.012]
            b = tubo("botao", [tuple(q) for q in cam], [0.020, 0.020, 0.012], [0.020, 0.020, 0.012], segs=8,
                     linhas=[R(botoes)] * 2)
            subdiv(b, 1); aplicar(b)
            ctx.add("corpo", b, 0.006)


# ---------------------------------------------------------------- skin CLÁSSICO (pato amarelo no corpo do Psicopato)
def skin_classico(ctx):
    am = "amarelo"
    cc = 0.742
    cabeca_longa(ctx, cc, am)
    ctx.olho = dict(x=0.086, y=cc - 0.004, tam=(0.025, 0.034, 0.012), lev=0.0, glint=True)
    bico(ctx, cc, k=0.92, w=1.0)
    rx = [0.202, 0.208, 0.200, 0.186, 0.172, 0.152, 0.116, 0.082]
    rz = [0.176, 0.182, 0.174, 0.160, 0.147, 0.128, 0.100, 0.074]
    tr = torso(ctx, CY, rx, rz, [R(am)] * 7, t=0.015)
    bv = bvh_de(tr, ctx.cab)
    # barriga mais clara
    def bar(s, t):
        a = 2 * math.pi * s
        x = 0.118 * t * math.cos(a)
        y = 0.285 + 0.140 * t * math.sin(a)
        return sobre(bv, x, y, 0.005)
    b = folha("barriga", bar, 22, 4, R("amarelo2"))
    solidify(b, 0.004); aplicar(b)
    ctx.add("corpo", b, 0.0)
    # asas
    cam = [(0.150, 0.455, 0.0), (0.200, 0.390, 0.004), (0.240, 0.305, 0.014), (0.262, 0.225, 0.024),
           (0.268, 0.165, 0.030), (0.266, 0.130, 0.034)]
    r = [0.060, 0.068, 0.066, 0.058, 0.044, 0.020]
    rz2 = [0.052, 0.056, 0.054, 0.046, 0.036, 0.018]
    for lado in (1, -1):
        m = tubo("asa", [(x * lado, y, z) for x, y, z in cam], r, rz2, segs=12, linhas=[R(am)] * 5)
        subdiv(m, 1); aplicar(m)
        ctx.add("corpo", m, 0.012)
    cauda(ctx, am, y=0.20, rg=1.1)
    pes(ctx)
    # bochechas discretas
    for lado in (1, -1):
        ctx.add("corpo", decal_cab(ctx, "bochecha", lado * 0.92, -0.20, 0.15, 0.105, "rosa", folga=0.005, n=16), 0.0)
    # topetinho (3 penas curvas para a frente)
    top = cc + 0.066
    for dx, inc in ((-0.030, -1.0), (0.0, 0.0), (0.030, 1.0)):
        cam = [(dx * 0.5, top - 0.020, 0.006), (dx * 1.1, top + 0.030, 0.014), (dx * 1.6 + inc * 0.004, top + 0.084, 0.034)]
        pena = tubo_s("pena", cam, [0.023, 0.018, 0.006], [0.018, 0.014, 0.006], segs=8, linhas=[R(am)] * 2)
        subdiv(pena, 1); aplicar(pena)
        ctx.add("corpo", pena, 0.008)


# ---------------------------------------------------------------- skin DETETIVE
def skin_detetive(ctx):
    ganso_cabeca(ctx, vivo=True)
    cas = casaco(ctx, "tweed")
    bvh = bvh_de(cas, ctx.cab)
    mangas(ctx, [R("tweed")] * 4 + [R("branco")])
    cauda(ctx)
    pes(ctx)
    frente_casaco(ctx, bvh, "tweed", gravata="vermelho", botoes="couro")
    # ---- capa curta xadrez por cima (aberta na frente), com barra ondulada
    tab = [(0.240, 0.352, 0.292), (0.300, 0.328, 0.268), (0.350, 0.296, 0.238), (0.400, 0.254, 0.202), (0.460, 0.194, 0.152),
           (0.500, 0.146, 0.118), (0.527, 0.120, 0.100)]
    def capa(s, t):
        y = lerp(0.527, 0.240, t)
        rx_, rz_ = interp(tab, y)
        S = lerp(150, 132, t)
        th = math.radians(lerp(-S, S, s))
        w = 1 + 0.035 * t ** 2.5 * math.cos(7 * th)
        return (rx_ * w * math.sin(th), y, -rz_ * w * math.cos(th))
    cp = folha("capa", capa, 28, 8, R("xadrez_a"))
    solidify(cp, 0.018); bevel(cp, 0.0035); aplicar(cp)
    repintar(cp, plaid(0.0, na=20, dh=0.045, per=3))
    ctx.add("corpo", cp, 0.013)
    def gola_c(s, t):
        th = math.radians(lerp(-150, 150, s))
        h = 0.085 - 0.040 * (abs(th) / math.radians(150)) ** 2
        r_ = 0.118 + 0.016 * t
        return (r_ * math.sin(th), 0.505 + t * h, -(r_ * 0.9) * math.cos(th))
    gc = folha("gola_capa", gola_c, 24, 3, R("xadrez_b"))
    solidify(gc, 0.014); bevel(gc, 0.003); aplicar(gc)
    ctx.add("corpo", gc, 0.010)
    # botão dourado de fecho na gola
    ctx.add("corpo", esfera("fecho", (0.0, 0.512, 0.125), (0.014, 0.014, 0.010), "ouro", n=(0, 0, 1), seg=10), 0.005)
    # ---- chapéu deerstalker
    ch = CG + 0.022
    cpa = [(y_, r_ * HS) for y_, r_ in ((ch - 0.012, 0.142), (ch + 0.0, 0.146), (ch + 0.030, 0.144),
                                        (ch + 0.070, 0.132), (ch + 0.105, 0.108), (ch + 0.128, 0.074),
                                        (ch + 0.138, 0.034))]
    hy = [p[0] for p in cpa]
    hrx = [p[1] for p in cpa]
    copa = tubo("copa", [(0, y, 0.022) for y in hy], hrx, [r_ * 1.05 for r_ in hrx], segs=26,
                linhas=[R("xadrez_a")] * 6)
    subdiv(copa, 1); aplicar(copa)
    repintar(copa, plaid(ch, na=18, dh=0.045, per=3, cz=0.022))
    ctx.add("cabeca", copa, 0.012)
    def visor(s, t, sg):
        x = (s * 2 - 1) * lerp(0.110, 0.055, t ** 1.5)
        z = 0.022 + sg * (0.152 + 0.075 * t)
        y = ch + 0.046 - 0.048 * t ** 1.3 * (1 if sg > 0 else -0.35)   # aba da frente alta: deixa os olhos aparecerem
        return (x, y, z)
    for nome, sg in (("visor_f", 1), ("visor_t", -1)):
        ab = folha(nome, lambda s, t, sg=sg: visor(s, t, sg), 8, 4, R("couro"))
        solidify(ab, 0.024); bevel(ab, 0.004); aplicar(ab)
        ctx.add("cabeca", ab, 0.010)
    # abas laterais dobradas para cima e amarradas no topo
    def rad_copa(y):
        return interp([(a, b) for a, b in cpa], y)[0]
    for lado in (1, -1):
        def aba(s, t, lado=lado):
            y = lerp(ch + 0.004, ch + 0.130, t)
            r_ = rad_copa(y) + 0.013
            w = 0.106 * (1 - 0.40 * t)
            dz = (2 * s - 1) * w
            x = lado * r_ * math.sqrt(max(0.0, 1 - (dz / (r_ * 1.08)) ** 2))
            return (x, y + 0.004 * (1 - abs(2 * s - 1)) , 0.022 + dz)
        fl = folha("aba_lateral", aba, 8, 6, R("xadrez_b"))
        solidify(fl, 0.016); bevel(fl, 0.003); aplicar(fl)
        repintar(fl, plaid(ch, na=18, dh=0.045, per=3, cz=0.022))
        ctx.add("cabeca", fl, 0.010)
    # laço no topo
    ty = ch + 0.152
    ctx.add("cabeca", esfera("nó", (0, ty, 0.022), (0.016, 0.015, 0.016), "couro", seg=10), 0.006)
    for lado in (1, -1):
        ctx.add("cabeca", esfera("laco", (0.040 * lado, ty + 0.004, 0.022), (0.034, 0.016, 0.022), "couro", seg=10), 0.006)
    # ---- cachimbo curvo no canto do bico
    m = CG - 0.110
    Z0 = 0.215
    haste = tubo_s("haste", [(-0.060, m, Z0 - 0.02), (-0.125, m - 0.003, Z0 + 0.02), (-0.175, m - 0.002, Z0 + 0.075),
                             (-0.205, m + 0.012, Z0 + 0.130), (-0.212, m + 0.040, Z0 + 0.160)],
                   [0.015] * 5, [0.015] * 5, segs=8, linhas=[R("preto")] * 4)
    subdiv(haste, 1); aplicar(haste)
    ctx.add("cabeca", haste, 0.006)
    bx_, bz_ = -0.212, Z0 + 0.160
    fornalha = tubo_s("fornalha", [(bx_, m + 0.034, bz_), (bx_, m + 0.060, bz_), (bx_, m + 0.090, bz_),
                                   (bx_, m + 0.112, bz_), (bx_, m + 0.122, bz_)],
                      [0.016, 0.032, 0.041, 0.042, 0.036], [0.016, 0.032, 0.041, 0.042, 0.036], segs=14,
                      linhas=[R("madeira")] * 4)
    subdiv(fornalha, 1); aplicar(fornalha)
    ctx.add("cabeca", fornalha, 0.008)
    ctx.add("cabeca", esfera("brasa", (bx_, m + 0.126, bz_), (0.031, 0.006, 0.031), "preto", seg=12), 0.0)
    ctx.add("cabeca", toro("anel_cachimbo", (bx_, m + 0.052, bz_), (0, 1, 0), 0.031, 0.007, "ouro"), 0.003)
    # ---- lupa grande de aro dourado na mão (+X)
    cen = Vector((0.400, 0.400, 0.380))
    nrm = Vector((0.55, 0.0, 1.0)).normalized()
    ctx.add("mao", toro("aro", cen, nrm, 0.100, 0.018, "ouro", seg=24, sec=6), 0.007)
    ctx.add("mao", esfera("vidro", cen, (0.098, 0.098, 0.006), "vidro", n=nrm, seg=20, an=4), 0.0)
    cabo = tubo_s("cabo", [(0.244, 0.152, 0.048), (0.285, 0.175, 0.150), (0.340, 0.250, 0.250), (0.385, 0.325, 0.300)],
                  [0.021] * 4, [0.021] * 4, segs=10, linhas=[R("madeira")] * 3)
    subdiv(cabo, 1); aplicar(cabo)
    ctx.add("mao", cabo, 0.007)
    ctx.add("mao", esfera("punho", (0.243, 0.150, 0.046), (0.030, 0.026, 0.030), "branco", seg=10), 0.007)
    ctx.add("mao", toro("colar", (0.304, 0.318, 0.282), (0.30, 0.0, 1.0), 0.0, 0.0, "ouro", seg=4, sec=4) if False else
            esfera("colar", (0.352, 0.270, 0.262), (0.030, 0.030, 0.030), "ouro", seg=10), 0.005)


# ---------------------------------------------------------------- skin JASON
def skin_jason(ctx):
    ganso_cabeca(ctx)
    ctx.olho["lev"] = 0.0
    lin = [R("oliva2")] + [R("oliva")] * 6
    jaq = casaco(ctx, "oliva", linhas=lin)
    bvh = bvh_de(jaq, ctx.cab)
    mangas(ctx, [R("oliva")] * 3 + [R("oliva2"), R("branco")])
    cauda(ctx)
    pes(ctx)
    gola_arco(ctx, 0.455, 0.112, 0.108, 0.092, "oliva2")
    # zíper + puxador
    zp = folha("ziper", lambda s, t: sobre(bvh, lerp(-0.007, 0.007, s), lerp(0.506, 0.118, t), 0.005), 1, 14, R("prata"))
    solidify(zp, 0.005); aplicar(zp)
    ctx.add("corpo", zp, 0.0)
    ctx.add("corpo", esfera("puxador", sobre(bvh, 0.0, 0.468, 0.012), (0.012, 0.020, 0.009), "prata", n=(0, 0, 1)), 0.004)
    # abas de bolso (peito e cintura) e remendos gastos
    def bolso(x0, x1, y0, y1, row="oliva2", lev=0.010):
        def f(s, t):
            return sobre(bvh, lerp(x0, x1, s), lerp(y0, y1, t), lev)
        b = folha("bolso", f, 5, 3, R(row))
        solidify(b, 0.012); bevel(b, 0.003); aplicar(b)
        ctx.add("corpo", b, 0.008)
    for lado in (1, -1):
        bolso(lado * 0.040, lado * 0.120, 0.345, 0.300)   # peito
        bolso(lado * 0.050, lado * 0.135, 0.205, 0.150)   # cintura
    def remendo(x, y, rx_, ry_, row, rot=0.0):
        def sg(s, t):
            a = 2 * math.pi * s
            xx = rx_ * t * math.cos(a); yy = ry_ * t * math.sin(a)
            return sobre(bvh, x + xx * math.cos(rot) - yy * math.sin(rot), y + xx * math.sin(rot) + yy * math.cos(rot), 0.006)
        sp = folha("remendo", sg, 12, 3, R(row))
        solidify(sp, 0.003); aplicar(sp)
        ctx.add("corpo", sp, 0.0)
    remendo(-0.115, 0.395, 0.032, 0.026, "oliva_g", 0.3)
    remendo(0.140, 0.255, 0.030, 0.040, "oliva_g", -0.2)
    remendo(-0.130, 0.235, 0.028, 0.020, "oliva2", 0.5)
    remendo(0.100, 0.425, 0.022, 0.016, "oliva2", -0.4)
    # ---- máscara de hóquei moldada ao rosto
    AM = 1.45
    def liso(x):
        x = max(0.0, min(1.0, x))
        return x * x * (3 - 2 * x)
    def topo(az):
        return 0.12 + 0.95 * math.sqrt(max(0.0, 1 - (az / AM) ** 2))
    def baixo(az):
        return lerp(-0.28, -1.12, liso((abs(az) - 0.62) / 0.42))
    nu, nv = 44, 28
    bm = bmesh.new()
    gr = [[None] * (nv + 1) for _ in range(nu + 1)]
    NN = {}
    for i in range(nu + 1):
        az = lerp(-AM, AM, i / nu)
        lo, hi = baixo(az), topo(az)
        for j in range(nv + 1):
            el = lerp(lo, hi, j / nv)
            p, n = sup(ctx, az, el, 0.009)
            gr[i][j] = bm.verts.new(V(p)); NN[gr[i][j]] = n
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((gr[i][j], gr[i + 1][j], gr[i + 1][j + 1], gr[i][j + 1]))
            f.material_index = R("mascara")
    _orienta(bm, lambda f: NN[f.verts[0]])
    mk = objeto("mascara", bm)
    solidify(mk, 0.016, 1.0); bevel(mk, 0.004); aplicar(mk)
    ctx.add("cabeca", mk, 0.009)
    F = 0.0275
    # furos dos olhos (fendas escuras inclinadas)
    for lado in (1, -1):
        ctx.add("cabeca", decal_cab(ctx, "oco_olho", lado * 0.60, 0.07, 0.30, 0.15, "preto", folga=F, rot=lado * 0.38, n=20), 0.0)
    # furos de ventilação em fileiras nas bochechas
    for lado in (1, -1):
        for el_ in (-0.40, -0.62, -0.84):
            for az_ in (1.04, 1.22):
                h = decal_cab(ctx, "furo", lado * az_, el_, 0.062, 0.078, "preto", folga=F, n=12)
                ctx.add("cabeca", h, 0.0)
    # marcas vermelhas em V (triângulos apontando para baixo)
    ctx.add("cabeca", decal_cab(ctx, "marca", 0.0, 0.50, 0.40, 0.29, "vermelho", folga=F + 0.001,
                                rot=-math.pi / 2, n=3), 0.0)
    for lado in (1, -1):
        ctx.add("cabeca", decal_cab(ctx, "marca", lado * 0.92, -0.18, 0.21, 0.19, "vermelho", folga=F + 0.001,
                                    rot=-math.pi / 2, n=3), 0.0)
    # alças pretas para trás da cabeça
    for el in (0.55, 0.05, -0.45):
        a0 = 1.25
        st = cinta_cab(ctx, "alca", [(a0, el), (2.1, el + 0.05), (3.14, el + 0.08), (4.18, el + 0.05), (2 * math.pi - a0, el)],
                       0.052, "preto", folga=0.007, esp=0.006, subs=8)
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
                [r_ * HS for r_ in (0.134, 0.134, 0.128, 0.110, 0.074)], [r_ * HS for r_ in (0.142, 0.142, 0.136, 0.118, 0.080)], segs=24,
                linhas=[R("cartola")] * 4)
    subdiv(copa, 1); aplicar(copa)
    def Rr(a):
        return 0.272 * 1.05 * (1 + 0.20 * math.cos(3 * a))
    def brim(s, t):
        a = 2 * math.pi * s
        r = lerp(0.140, Rr(a), t)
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
    pp, nn = projetar(bvc, 0.0, base_y + 0.094, 0.003)
    crani = esfera("cranio", pp + nn * 0.004, (0.038, 0.035, 0.016), "osso", n=nn, seg=12)
    mand = esfera("queixo_caveira", pp + Vector((0, -0.033, 0.0)) + nn * 0.003, (0.024, 0.017, 0.014), "osso", n=nn, seg=10)
    olhos_c = [esfera("ocaso", pp + Vector((0.015 * s, 0.003, 0.0)) + nn * 0.019, (0.0105, 0.0125, 0.005), "preto", n=nn, seg=8)
               for s in (1, -1)]
    ossos = []
    for sg in (1, -1):
        p0, n0 = projetar(bvc, -0.050 * sg, base_y + 0.030, 0.006)
        p1, n1 = projetar(bvc, 0.050 * sg, base_y + 0.062, 0.006)
        ossos.append(fio("osso", [tuple(p0), tuple(p1)], 0.0105, "osso", segs=6))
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
    cr_rx = [r_ * HS for r_ in (0.122, 0.122, 0.124, 0.128, 0.128, 0.108, 0.066)]
    copa = tubo("copa", [(0, hb + y, 0.022) for y in cr_y], cr_rx, [r_ * 1.06 for r_ in cr_rx], segs=24,
                linhas=[R("ouro"), R("cartola"), R("cartola"), R("cartola"), R("cartola"), R("cartola")])
    # faixa dourada nos primeiros 0.05
    subdiv(copa, 1); aplicar(copa)
    repintar(copa, lambda cc: R("ouro") if cc.y < hb + 0.058 else None)
    ctx.add("cabeca", copa, 0.012)
    def aba_(s, t):
        a = 2 * math.pi * s
        rr_ = lerp(0.138, 0.228, t)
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
    ctx.add("cabeca", toro("monoculo", cen, n, 0.056, 0.012, "ouro", seg=26, sec=8), 0.006)
    ctx.add("cabeca", fio("corrente_m", [tuple(cen + Vector((-0.002, -0.052, 0.002))), (-0.100, c - 0.125, 0.150),
                                         (-0.135, c - 0.205, 0.158), (-0.120, 0.470, 0.172)], 0.0065, "ouro", segs=6), 0.003)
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
    # moedas no chão: pilha de 3 + 1 caída (legíveis no celular)
    for mx_, mz_, nlev in ((0.470, 0.215, 3), (0.420, 0.285, 1)):
        for i in range(nlev):
            mo = tubo_s("moeda", [(mx_, 0.021 * i, mz_), (mx_, 0.021 * i + 0.019, mz_)], [0.044, 0.044], [0.044, 0.044],
                        segs=14, linhas=[R("ouro")])
            ctx.add("mao", mo, 0.005)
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
        if o.get("glint", True):
            # brilhinho: elipsoide pequeno em cima/esquerda do olho
            x_ax = Vector((0, 1, 0)).cross(n).normalized()
            y_ax = n.cross(x_ax).normalized()
            cg = base + x_ax * (-0.28 * a) + y_ax * (0.32 * b) + n * (1.0 * cc)
            gl = esfera(nome + "_g", cg, (0.30 * a, 0.30 * b, 0.40 * cc), "olho_b", n=n, seg=8, an=6)
            P.uv_toon(pr, True); P.uv_toon(gl, True)
            ob = juntar(nome, [pr, gl])
        else:
            P.uv_toon(pr, True)
            pr.name = nome
            ob = pr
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
    nomes = {"corpo": "pato_corpo", "cabeca": "cabeca", "mao": "mao", "mand": "mandibula"}
    for g, l in partes.items():
        if l:
            nos[nomes[g]] = juntar(nomes[g], [o_ for o_, _ in l])
            if contornos[g]:
                nos["contorno_" + {"corpo": "corpo", "mand": "mandibula"}.get(g, g)] = juntar("contorno_" + g, contornos[g])
        else:
            for h in contornos[g]:
                bpy.data.objects.remove(h)
    # mandíbula: origem na dobradiça (pivô), contorno filho dela
    nos["contorno_mandibula"].name = "contorno_mandibula"
    piv = V((Vector(ctx.pivo_mand) + off) * esc)
    nos["mandibula"].name = "mandibula"
    for nm in ("mandibula", "contorno_mandibula"):
        for v in nos[nm].data.vertices:
            v.co -= piv
    nos["mandibula"].location = piv
    nos["contorno_mandibula"].parent = nos["mandibula"]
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
        P.NLIN = NL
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
