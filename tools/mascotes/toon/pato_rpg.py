#!/usr/bin/env python3
"""Skins do Pato v3 (arte de RPG de ação, mesmo nível do Psicopato): classico, detetive, jason, pirata, ricaco.

Chamado por pato.py (`--skin <id>`) via `gerar_glb(skin, saida, verbose)`; também roda sozinho:
    /tmp/bvenv/bin/python pato_rpg.py --skin detetive -o DIR/pato_detetive.glb

Mesma base do Psicopato (pato_psicopato.py, intocado): cabeça afilada, penachos de bochecha, bico com base escura,
mandíbula articulada (pato_boca), pernas com garras, cauda de penas, postura inclinada para a frente (cisalhamento),
olhos grandes com sobrancelha pesada. Cada skin tem a sua própria paleta (<= 32 linhas) e acessórios.
Nós: pato_corpo, mandibula (+ contornos), olho_e/olho_d e os acessórios (chapeu, lupa, facao, sabre, saco...).
"""
import argparse
import math
import pathlib
import sys
import tempfile

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import bpy
import bmesh
from mathutils import Matrix, Vector
from PIL import Image

import construir_psicopato as P
import pato_boca
import pato as PT
from construir_psicopato import (V, G, lerp, tubo, folha, poligonos, aplicar, subdiv, solidify, bevel, bvh_de,
                                 projetar, objeto, juntar, casco, hexrgb)

HS = 1.26
DH = 0.045
LEAN = 0.13
NL = 32
TEX_W = TEX_H = 256
LPX = TEX_H // NL

# ---------------------------------------------------------------- paletas (base, sombra, funda, brilho)
COMUM = {
    "branco":    ("F8F6F0", "C4CFE4", "9DAAC9", None),
    "bico":      ("FF6A14", "D4470C", "962F0A", "FFA24A"),
    "bico2":     ("E0480F", "AE3309", "70200A", None),
    "bico_base": ("6E1E10", "52160B", "360E07", None),
    "preto":     ("15131A", "15131A", "15131A", None),
    "olho_b":    ("FFFFFF", "FFFFFF", "FFFFFF", None),
    "boca":      ("5A1E2A", "421520", "2C0C14", None),
    "lingua":    ("F27C92", "D2566F", "A63A55", "FFA3B5"),
    "ouro":      ("EAB23A", "B88220", "7A5410", "FFE394"),
    "prata":     ("D8DEE4", "A3AEBB", "7B8794", "FFFFFF"),
    "couro":     ("4A3226", "33221A", "21150F", "7A5240"),
    "linha":     ("3A312B", "2C2520", "211B18", None),
    "camisa":    ("FFFFFF", "D3DBEB", "AEBAD3", None),
    "sobr":      ("34304A", "262338", "17141F", "5A5578"),
}
ESPEC = {
    "classico": {
        "amarelo":   ("FFD22E", "EDA312", "B8700F", "FFF08A"),
        "amarelo2":  ("FFEE8C", "F5CB52", "D9A03A", None),
        "ambar":     ("F29A1A", "C8720E", "8F4E0A", "FFC65A"),
        "iris":      ("B8400E", "8E2D08", "5A1A05", "FF9A5A"),
        "sobr_m":    ("6A3E18", "4C2A0E", "301807", "8A5A2C"),
        "rosa":      ("FF8FA6", "E36A88", "B8476A", None),
    },
    "detetive": {
        "trench":    ("C9A266", "A07C48", "6E512C", "E6C78C"),
        "trench2":   ("8E6A3C", "6A4B27", "452F16", "B58C58"),
        "gravata":   ("B52A33", "821D26", "521219", "DC505A"),
        "xadrez_a":  ("B98E55", "94703F", "6B4E2A", "D6B07A"),
        "xadrez_b":  ("7E5A33", "5E4124", "3F2A15", None),
        "xadrez_c":  ("4A3322", "362416", "241709", None),
        "vidro":     ("D2F0FF", "A4CBE8", "74A4CC", "FFFFFF"),
        "madeira":   ("8A5230", "5E3720", "3E2415", "B07848"),
        "iris":      ("3FB8E8", "2388B8", "14577E", "B8F0FF"),
    },
    "jason": {
        "oliva":     ("6C7A3A", "4E5A27", "333C18", "93A458"),
        "oliva2":    ("8D9C55", "69783A", "49552A", "B4C676"),
        "mascara":   ("F6F2E6", "CBCDD8", "9EA3BC", "FFFFFF"),
        "marca":     ("D6342B", "9E2420", "6A1714", "FF7B6C"),
        "ferrugem":  ("8B3A22", "662A17", "421A0D", None),
        "lamina":    ("DDE9F2", "A9BDCB", "6E8499", "FFFFFF"),
        "lamina2":   ("8FA3B3", "66798A", "435565", None),
        "cabo":      ("3A2A22", "281C16", "190F0B", "6A4A3C"),
        "iris":      ("FF5A36", "D1301C", "8A1A10", "FFB09A"),
        "pena_e":    ("4A4858", "363443", "232130", "6C6A80"),
    },
    "pirata": {
        "listra_a":  ("2B52A0", "203C78", "152850", "4C78C8"),
        "listra_b":  ("F4F0E4", "C9CFE0", "9AA6C6", None),
        "colete":    ("8A2B2B", "651E1F", "421314", "B04848"),
        "faixa":     ("D23A32", "9A2622", "6A1A18", "FF7B6C"),
        "tricornio": ("3A3650", "282539", "191622", "6E6A92"),
        "osso":      ("F6F1E3", "CBC5B0", "9B947F", None),
        "calca":     ("6B4630", "4B2F20", "34201A", "8C6246"),
        "lamina":    ("E4EEF6", "AEC0CF", "73889C", "FFFFFF"),
        "iris":      ("49C8B0", "2A9C8A", "16645A", "C0FFF0"),
    },
    "ricaco": {
        "fraque":    ("2C48A0", "203578", "142250", "5B7AD6"),
        "fraque2":   ("5876D0", "3F58A8", "293C7C", "8AA4F0"),
        "cartola":   ("34314A", "242137", "16131F", "7A7698"),
        "colete":    ("F2C23C", "C99220", "946314", "FFF2A8"),
        "gravata":   ("E0453A", "A62A24", "701A17", "FF8576"),
        "saco":      ("DDBB7A", "B9944F", "8C6C37", "F4DC9F"),
        "vidro":     ("D2F0FF", "A4CBE8", "74A4CC", "FFFFFF"),
        "iris":      ("4FD08A", "2C9E62", "176B40", "C4FFDC"),
    },
}
ROW = {}


def montar_paleta(skin):
    global ROW
    pal = dict(COMUM)
    pal.update(ESPEC[skin])
    assert len(pal) <= NL - 1, len(pal)
    ROW = {n: i for i, n in enumerate(pal)}
    PT.ROW = ROW          # os utilitários de pato.py (decal_cab, toro, fio...) leem a paleta daqui
    return pal


def R(n):
    return ROW[n]


def gerar_textura(caminho, pal):
    img = Image.new("RGB", (TEX_W, TEX_H), (255, 0, 255))
    px = img.load()
    for nome, (base, sombra, funda, brilho) in pal.items():
        r = ROW[nome]
        cores = (hexrgb(funda), hexrgb(sombra), hexrgb(base), hexrgb(brilho or base))
        for x in range(TEX_W):
            faixa = sum(x >= c for c in P.CORTES)
            for y in range(LPX):
                px[x, TEX_H - 1 - (r * LPX + y)] = cores[faixa]
    img.save(caminho)


# ---------------------------------------------------------------- utilidades
def mapear(ob, fn):
    for v in ob.data.vertices:
        v.co = V(fn(G(v.co)))


def girar(ob, pivo, eixo, ang):
    M = Matrix.Rotation(ang, 4, V(eixo))
    p = V(pivo)
    for v in ob.data.vertices:
        v.co = p + (M @ (v.co - p))


def inclinar(p):
    y = p.y
    if y > 0.50:
        y = 0.50 + (y - 0.50) * 0.55 if y <= 0.66 else y - 0.072
    t = max(0.0, (y - 0.10) / 0.90)
    return Vector((p.x, y, p.z + LEAN * t ** 1.4))


def interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    for i in range(len(xs) - 1):
        if x <= xs[i + 1]:
            return lerp(ys[i], ys[i + 1], (x - xs[i]) / (xs[i + 1] - xs[i]))
    return ys[-1]


def esfera(nome, c, r, row, n=None, rot=0.0, seg=12, an=8):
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
        if rot:
            M = M @ Matrix.Rotation(rot, 3, "Z")
    S = Matrix.Diagonal(Vector(r))
    for v in bm.verts:
        v.co = V(M @ (S @ v.co) + Vector(c))
    for f in bm.faces:
        f.material_index = R(row)
    return objeto(nome, bm)


def lamina(nome, pts_cima, pts_baixo, row_c, row_b, esp=0.011, bev=0.0012):
    """Lâmina de duas faixas (cima/baixo) com o fio na linha comum."""
    lam = poligonos(nome, [pts_cima, pts_baixo], [R(row_c), R(row_b)])
    solidify(lam, esp); bevel(lam, bev); aplicar(lam)
    return lam


class Cena:
    """Acumula as peças por grupo; `add` já aplica o UV toon."""
    def __init__(s):
        s.partes = {"corpo": [], "mand": []}
        s.piv = None
        s.cab = None

    def add(s, g, ob, t, plano=False, vies=None):
        P.uv_toon(ob, plano, vies=vies)
        s.partes.setdefault(g, []).append((ob, t))
        return ob


# ---------------------------------------------------------------- base comum (cabeça, bico, pernas, cauda)
CY = [0.090, 0.130, 0.200, 0.270, 0.340, 0.410, 0.460, 0.500, 0.525]
CRX = [0.285, 0.256, 0.208, 0.162, 0.188, 0.218, 0.196, 0.130, 0.082]
CRZ = [0.225, 0.208, 0.176, 0.146, 0.164, 0.180, 0.152, 0.108, 0.074]
CZO = [-0.01, -0.005, 0.0, 0.010, 0.030, 0.038, 0.018, 0.0, 0.0]
HEAD_C = Vector((0.0, 0.805, 0.02))


def cabeca(S, cor, tufo, tufo_len=1.0, hs=HS):
    ys = [0.40, 0.48, 0.57, 0.64 + DH * 0.8, 0.675 + DH, 0.70 + DH, 0.73 + DH, 0.76 + DH, 0.79 + DH, 0.815 + DH,
          0.832 + DH]
    rx = [0.080, 0.066, 0.058, 0.064, 0.090, 0.112, 0.122, 0.118, 0.104, 0.076, 0.038]
    rzv = [0.076, 0.066, 0.062, 0.068, 0.100, 0.124, 0.132, 0.130, 0.116, 0.086, 0.044]
    zo = [0.0, 0.0, 0.0, 0.006, 0.014, 0.022, 0.024, 0.022, 0.016, 0.010, 0.008]
    cc_ = 0.805
    for i in range(4, 11):
        ys[i] = cc_ + (ys[i] - cc_) * hs
        rx[i] *= hs; rzv[i] *= hs; zo[i] *= hs
    cab = tubo("cabeca", [(0, y, z) for y, z in zip(ys, zo)], rx, rzv, segs=14, linhas=[R(cor)] * 10)
    subdiv(cab, 1); aplicar(cab)
    S.add("corpo", cab, 0.013)
    S.cab = cab
    for lado in (1, -1):
        def pen(s, t, lado=lado):
            cx = lado * lerp(0.115, 0.165 * tufo_len, t ** 0.9)
            cy = lerp(0.770, 0.690, t) + 0.01 * math.sin(t * math.pi)
            cz = lerp(0.040, -0.085 * tufo_len, t)
            w = 0.062 * (1 - t) ** 0.9
            return (cx, cy + (s - 0.5) * w, cz)
        pn = folha("penacho", pen, 2, 8, R(tufo))
        solidify(pn, 0.012); bevel(pn, 0.002); aplicar(pn)
        S.add("corpo", pn, 0.008)


def bico(S, k=1.12, w=0.92, dz=0.085, c=0.805):
    zr = [0.085, 0.140, 0.205, 0.270, 0.325, 0.360, 0.395, 0.425]
    ry = [-0.072, -0.072, -0.078, -0.090, -0.106, -0.116, -0.128, -0.150]
    wx = [0.078, 0.104, 0.114, 0.108, 0.086, 0.056, 0.030, 0.008]
    tz = [0.040, 0.040, 0.034, 0.028, 0.022, 0.012, 0.009, 0.004]
    bs = tubo("bico_cima", [(0, c + y, dz + (z - 0.085) * k) for y, z in zip(ry, zr)], [a * w for a in wx], tz,
              segs=12, linhas=[R("bico"), R("bico_base"), R("bico"), R("bico"), R("bico"), R("bico"),
                               R("bico_base")])
    subdiv(bs, 1); aplicar(bs)
    pato_boca.pintar_teto(bs, R("boca"))
    S.add("corpo", bs, 0.013)

    def add_m(grupo, ob, t, **kw):
        if ob.name.startswith("mandibula"):
            for pl in ob.data.polygons:
                if G(pl.center).z < dz + (0.100 - 0.085) * k and pl.material_index != R("boca"):
                    pl.material_index = R("bico_base")
        return S.add(grupo, ob, t, **kw)
    S.piv = list(pato_boca.construir(c, dz, k, w, add_m, lambda n: ROW["bico2" if n == "laranja" else n]))


def pernas(S, row="bico"):
    for lado in (1, -1):
        x = 0.088 * lado
        pe = tubo("pe", [(x, 0.020, z) for z in (-0.020, 0.040, 0.100, 0.150, 0.195, 0.232)],
                  [0.032, 0.054, 0.064, 0.062, 0.046, 0.010], [0.017, 0.019, 0.019, 0.016, 0.012, 0.005],
                  segs=10, linhas=[R(row)] * 5)
        subdiv(pe, 1); aplicar(pe)
        S.add("corpo", pe, 0.010)
        perna = tubo("perna", [(x, 0.030, 0.045), (x, 0.100, 0.045), (x, 0.130, 0.045)],
                     [0.022] * 3, [0.022] * 3, segs=10, linhas=[R(row)] * 2)
        subdiv(perna, 1); aplicar(perna)
        S.add("corpo", perna, 0.008)
        for dx in (-0.040, 0.0, 0.040):
            gz = tubo("garra", [(x + dx, 0.024, 0.205), (x + dx * 1.35, 0.021, 0.250), (x + dx * 1.55, 0.012, 0.290)],
                      [0.014, 0.010, 0.002], [0.014, 0.010, 0.002], segs=6, linhas=[R("bico_base")] * 2)
            S.add("corpo", gz, 0.006)


def cauda(S, row="branco", base_y=0.215, comp=1.0):
    polis, lins = [], []
    base = (0.0, base_y, -0.150)
    for ang, c_, alt in ((0.0, 0.200, 0.115), (0.45, 0.165, 0.080), (-0.45, 0.165, 0.080)):
        c_ *= comp
        dx = math.sin(ang)
        tip = (dx * c_, base[1] + alt, base[2] - 0.20 - (c_ - 0.165) * 0.4)
        ma = (dx * c_ * 0.45 + 0.030, base[1] + alt * 0.30 + 0.010, base[2] - 0.11)
        mb = (dx * c_ * 0.45 - 0.030, base[1] + alt * 0.30 + 0.010, base[2] - 0.11)
        polis.append([base, ma, tip, mb]); lins.append(R(row))
    ca = poligonos("cauda", polis, lins)
    solidify(ca, 0.014); bevel(ca, 0.003); aplicar(ca)
    S.add("corpo", ca, 0.009)


# ---------------------------------------------------------------- peças de roupa (reutilizadas)
def casaco(S, rows, fold=0.095, hem=0.046, esc=1.0, crx=None, crz=None, nome="casaco", t=0.015, pintar=None):
    rx = [r * esc for r in (crx or CRX)]
    rz = [r * esc for r in (crz or CRZ)]
    cas = tubo(nome, [(0, y, z) for y, z in zip(CY, CZO)], rx, rz, segs=24, linhas=rows)
    for v in cas.data.vertices:
        p = G(v.co)
        th = math.atan2(p.x, p.z - interp(CY, CZO, p.y))
        amt = min(1.0, max(0.0, (0.36 - p.y) / 0.24))
        f = 1.0 + fold * amt * max(-0.6, math.cos(6 * th))
        zc = interp(CY, CZO, p.y)
        q = Vector((p.x * f, p.y, zc + (p.z - zc) * f))
        if p.y < 0.135 and hem:
            pt = max(0.0, math.cos(6 * th)) ** 2
            q.y -= hem * pt
            q.z -= 0.060 * max(0.0, -math.cos(th)) * amt
        v.co = V(q)
    subdiv(cas, 1); aplicar(cas)
    if pintar:
        PT.repintar(cas, pintar)
    S.add("corpo", cas, t, vies=P.vies_baixo)
    return cas


def mangas(S, rows, ponta=0.004, afastar=1.0, r_extra=0.0):
    for lado in (1, -1):
        cam = [(0.17 * lado, 0.455, 0.0), (0.222 * lado, 0.396, 0.014), (0.262 * lado, 0.322, 0.040),
               (0.284 * lado, 0.248, 0.066), (0.292 * lado, 0.196, 0.082), (0.292 * lado, 0.152, 0.094),
               (0.290 * lado, 0.112, 0.102), (0.288 * lado, 0.066, 0.110)]
        r = [0.056, 0.062, 0.057, 0.050, 0.054, 0.052, 0.042, ponta]
        r = [a + r_extra for a in r[:-1]] + [ponta]
        m = tubo("manga", cam, r, r, segs=10, linhas=rows)
        subdiv(m, 1); aplicar(m)
        S.add("corpo", m, 0.012, vies=P.vies_baixo)


def ombreiras(S, row, botao=None):
    for lado in (1, -1):
        def omb(s, t, lado=lado):
            x = lerp(0.095, 0.268, t) * lado
            y = lerp(0.512, 0.405, t) + 0.026 + 0.020 * math.sin(math.pi * t)
            z = lerp(-0.072, 0.072, s) * (1.0 - 0.30 * t)
            return (x, y, z)
        o = folha("ombreira", omb, 3, 5, R(row))
        solidify(o, 0.028); bevel(o, 0.006); aplicar(o)
        S.add("corpo", o, 0.009)
        if botao:
            bt = tubo("botao_o", [(0.122 * lado, 0.522, 0.0), (0.122 * lado, 0.544, 0.0)], [0.016] * 2, [0.016] * 2,
                      segs=8, linhas=[R(botao)])
            S.add("corpo", bt, 0.006)


def gola_alta(S, row, forro=None, k=1.0, y0=0.452):
    def gola(s, t, dr=0.0, kk=1.0):
        th = math.radians(lerp(-150, 150, s))
        pico = math.exp(-((abs(th) - math.radians(118)) / math.radians(26)) ** 2)
        h = 0.060 + 0.150 * pico * kk
        rxg = 0.106 + dr + 0.030 * t ** 1.6 * (0.4 + pico)
        rzg = 0.090 + dr + 0.030 * t ** 1.6 * (0.4 + pico)
        return (rxg * math.sin(th), y0 + t * h, 0.004 - rzg * math.cos(th))
    g = folha("gola", lambda s, t: gola(s, t, 0.0, k), 30, 3, R(row))
    solidify(g, 0.014); bevel(g, 0.0035); aplicar(g)
    S.add("corpo", g, 0.010)
    if forro:
        gf = folha("gola_forro", lambda s, t: gola(s, t, -0.015, 0.93 * k), 30, 3, R(forro))
        solidify(gf, 0.004); aplicar(gf)
        S.add("corpo", gf, 0.0)


def frente(S, bvh, lapela, gravata=None, botoes="ouro", lap_larg=0.196, n_bot=3, y_bot=(0.205, 0.152, 0.110),
           x_bot=0.072, camisa="camisa"):
    def sobre(x, y, folga, extra=0.0):
        p, n = projetar(bvh, x, y, folga)
        return (p.x, p.y, p.z + extra)
    cm = folha("camisa", lambda s, t: sobre(lerp(-1, 1, s) * lerp(0.052, 0.012, t), lerp(0.538, 0.31, t), 0.006),
               4, 10, R(camisa))
    solidify(cm, 0.006); aplicar(cm)
    S.add("corpo", cm, 0.007)
    for lado in (1, -1):
        def col(s, t, lado=lado):
            ax, ay = 0.012 * lado, 0.528
            bx, by = 0.066 * lado, 0.497
            cx, cy2 = 0.016 * lado, 0.478
            x = lerp(lerp(ax, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh, x, y, 0.014)
            return (p.x, p.y, p.z + 0.012 * s * (1 - t))
        c = folha("colarinho", col, 4, 3, R(camisa))
        solidify(c, 0.006); aplicar(c)
        S.add("corpo", c, 0.007)

        def lap(s, t, lado=lado):
            ax, ay = 0.040 * lado, 0.534
            bx, by = lap_larg * lado, 0.492
            cx, cy2 = 0.012 * lado, 0.285
            x = lerp(lerp(ax, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh, x, y, 0.012)
            lev = 0.046 * (s ** 2) * (1 - t * 0.6)
            return (p.x + 0.004 * lado * s, p.y + 0.006 * s, p.z + lev)
        l = folha("lapela", lap, 6, 8, R(lapela))
        solidify(l, 0.016); bevel(l, 0.004); aplicar(l)
        S.add("corpo", l, 0.010)
    if gravata:
        def grav(s, t):
            y = lerp(0.512, 0.330, t)
            if t < 0.12:
                w = lerp(0.014, 0.011, t / 0.12)
            elif t < 0.90:
                w = lerp(0.011, 0.030, (t - 0.12) / 0.78)
            else:
                w = lerp(0.030, 0.0, (t - 0.90) / 0.10)
            p, n = projetar(bvh, lerp(-1, 1, s) * w, y, 0.016)
            return (p.x, p.y, p.z + (0.006 if t < 0.12 else 0))
        gr = folha("gravata", grav, 2, 14, R(gravata))
        solidify(gr, 0.008); bevel(gr, 0.0025); aplicar(gr)
        S.add("corpo", gr, 0.007)
    lin = folha("linha", lambda s, t: sobre(lerp(-0.004, 0.004, s), lerp(0.285, 0.110, t), 0.003), 1, 10, R("linha"))
    solidify(lin, 0.003); aplicar(lin)
    S.add("corpo", lin, 0.0)
    for x in (-x_bot, x_bot):
        for y in y_bot[:n_bot]:
            p, n = projetar(bvh, x * lerp(1.0, 1.10, (0.205 - y) / 0.1), y, 0.0)
            b = tubo("botao", [tuple(p - n * 0.004), tuple(p + n * 0.008), tuple(p + n * 0.013)],
                     [0.021, 0.021, 0.012], [0.021, 0.021, 0.012], segs=8, linhas=[R(botoes)] * 2)
            subdiv(b, 1); aplicar(b)
            S.add("corpo", b, 0.006)


def cinto(S, row="couro", fivela="ouro", yb=0.262, larg=0.0):
    rxb = interp(CY, CRX, yb) + 0.010 + larg
    rzb = interp(CY, CRZ, yb) + 0.010 + larg
    zb = interp(CY, CZO, yb)
    ci = tubo("cinto", [(0, y, zb) for y in (yb - 0.026, yb - 0.010, yb + 0.010, yb + 0.026)],
              [rxb - 0.004, rxb, rxb, rxb - 0.004], [rzb - 0.004, rzb, rzb, rzb - 0.004], segs=28,
              linhas=[R(row)] * 3, tampa0=False, tampa1=False)
    bevel(ci, 0.004); aplicar(ci)
    S.add("corpo", ci, 0.007)
    pf, nf = projetar(bvh_de(ci), 0.0, yb, 0.0)
    fv = tubo("fivela", [tuple(pf - nf * 0.004), tuple(pf + nf * 0.016)], [0.040] * 2, [0.031] * 2, segs=4,
              linhas=[R(fivela)])
    bevel(fv, 0.006, seg=2); aplicar(fv)
    S.add("corpo", fv, 0.007)


class Sup:
    """Superfície da cabeça (decalques por azimute/elevação) para PT.decal_cab / cinta_cab / sup."""
    def __init__(s, cab):
        s.HC = tuple(HEAD_C)
        s.hbvh = bvh_de(cab)


# ---------------------------------------------------------------- olhos (pós-inclinação)
def olhos(bvh_cab, cfg):
    saida, sobrs = [], []
    for nome, lado in (("olho_e", 1), ("olho_d", -1)):
        ex, ey = cfg.get("ex", 0.100), cfg.get("ey", 0.721)
        p, n = projetar(bvh_cab, ex * lado, ey, 0.0)
        n = n.normalized()
        tilt = lado * math.radians(cfg.get("tilt", -13))
        centro = p - n * 0.001
        ia, ib = cfg.get("iris", (0.0470, 0.0330))
        ir = esfera(nome + "_i", centro, (ia, ib, 0.0130), "iris", n=n, rot=tilt, seg=16, an=10)
        xa = Vector((0, 1, 0)).cross(n).normalized()
        ya = n.cross(xa).normalized()
        R2 = Matrix.Rotation(tilt, 3, n)
        xa, ya = R2 @ xa, R2 @ ya
        pu = esfera(nome + "_p", centro + n * 0.0055 + xa * (-0.004 * lado), (ia * 0.30, ib * 0.91, 0.0100), "preto",
                    n=n, rot=tilt, seg=10, an=8)
        gl = esfera(nome + "_g", centro + n * 0.0110 + xa * (0.014 * lado) + ya * (-0.001),
                    (ia * 0.245, ib * 0.29, 0.0050), "olho_b", n=n, rot=tilt, seg=8, an=6)
        P.uv_toon(ir, True); P.uv_toon(pu, True); P.uv_toon(gl, True)
        saida.append((juntar(nome, [ir, pu, gl]), centro))
        brow = cfg.get("brow", "sobr")
        if brow and lado in cfg.get("brow_lados", (1, -1)):
            esp_ = cfg.get("brow_esp", 1.0)

            def sob(s, t, lado=lado, ex=ex, ey=ey):
                xi, xo = ex - 0.058, ex + 0.052
                xx = lerp(xi, xo, s)
                yb = lerp(ey + 0.008, ey + 0.034, s)
                yt = lerp(ey + 0.044, ey + 0.072, s) + 0.004 * math.sin(math.pi * s)
                y = lerp(yb, yt, t)
                pp, nn = projetar(bvh_cab, xx * lado, y, 0.007)
                return (pp.x, pp.y, pp.z)
            sb = folha("sobr", sob, 6, 2, R(brow))
            solidify(sb, 0.010 * esp_); bevel(sb, 0.0025); aplicar(sb)
            sobrs.append(sb)
    return saida, sobrs


# ---------------------------------------------------------------- montagem
NOS = {"corpo": "pato_corpo", "mand": "mandibula"}


def montar(S, cfg, pal, saida_glb):
    bvh_cab = bvh_de(S.cab)
    olhos_l, sobrs = olhos(bvh_cab, cfg)
    for sb in sobrs:
        P.uv_toon(sb, False)
        S.partes["corpo"].append((sb, 0.007))
    partes = {g: l for g, l in S.partes.items() if l}
    contornos = {g: [casco(ob, t, f"h{g}{i}", 0.22) for i, (ob, t) in enumerate(l) if t > 0] for g, l in partes.items()}
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    todos = [ob for g in partes.values() for ob, _ in g] + [h for hs in contornos.values() for h in hs]
    for ob in todos:
        for v in ob.data.vertices:
            p = G(v.co)
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    esc = 1.0 / (mx.y - mn.y)
    off = Vector((0.0, -mn.y, 0.0))
    for ob in todos + [o for o, _ in olhos_l]:
        for v in ob.data.vertices:
            v.co = V((G(v.co) + off) * esc)
    nos = {}
    for g in partes:
        nm = NOS.get(g, g)
        nos[nm] = juntar(nm, [o for o, _ in partes[g]])
        nos["contorno_" + nm] = juntar("contorno_" + nm, contornos[g])
    for nm, ob in nos.items():
        ob.name = nm
        ob.data.name = nm
    pv = V((Vector(S.piv) + off) * esc)
    for nm in ("mandibula", "contorno_mandibula"):
        for v in nos[nm].data.vertices:
            v.co -= pv
    nos["mandibula"].location = pv
    nos["contorno_mandibula"].parent = nos["mandibula"]
    for ob, _ in olhos_l:
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[ob.name] = ob

    tex = pathlib.Path(tempfile.gettempdir()) / f"pato_rpg_{cfg['skin']}_rampa.png"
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


def finalizar(S):
    """Inclinação para a frente (tudo junto) + pivô da mandíbula."""
    for l in S.partes.values():
        for ob, _ in l:
            mapear(ob, inclinar)
    S.piv = list(inclinar(Vector(S.piv)))


# ================================================================ SKINS
def skin_classico(S):
    cfg = dict(skin="classico", iris=(0.0580, 0.0460), tilt=-5, brow="sobr_m", brow_esp=0.5, ex=0.112)
    cabeca(S, "amarelo", "amarelo", tufo_len=0.9, hs=1.40)
    bico(S, k=1.0, w=0.98)
    # tronco: peito largo de guardião, barriga clara, sem roupa
    cy = CY
    rx = [0.232, 0.232, 0.212, 0.186, 0.200, 0.222, 0.198, 0.130, 0.084]
    rz = [0.215, 0.206, 0.184, 0.164, 0.170, 0.184, 0.154, 0.108, 0.074]
    tr = tubo("tronco", [(0, y, z) for y, z in zip(cy, CZO)], rx, rz, segs=22, linhas=[R("amarelo")] * 8)
    subdiv(tr, 1); aplicar(tr)
    S.add("corpo", tr, 0.015, vies=P.vies_baixo)
    bv = bvh_de(tr, S.cab)

    def bar(s, t):
        a = 2 * math.pi * s
        x = 0.128 * t * math.cos(a)
        y = 0.270 + 0.185 * t * math.sin(a)
        p, n = projetar(bv, x, y, 0.006)
        return (p.x, p.y, p.z)
    b = folha("barriga", bar, 22, 4, R("amarelo2"))
    solidify(b, 0.004); aplicar(b)
    S.add("corpo", b, 0.0)
    # asas: braço em lâmina com penas primárias pontudas (ambar) para baixo/trás
    for lado in (1, -1):
        cam = [(0.17 * lado, 0.455, 0.0), (0.228 * lado, 0.396, 0.014), (0.272 * lado, 0.322, 0.040),
               (0.298 * lado, 0.248, 0.066), (0.308 * lado, 0.190, 0.082), (0.306 * lado, 0.140, 0.092),
               (0.300 * lado, 0.095, 0.100)]
        r = [0.058, 0.068, 0.066, 0.062, 0.058, 0.044, 0.006]
        rzw = [0.048, 0.056, 0.054, 0.048, 0.042, 0.030, 0.006]
        m = tubo("asa", cam, r, rzw, segs=10, linhas=[R("amarelo")] * 4 + [R("ambar")] * 2)
        subdiv(m, 1); aplicar(m)
        S.add("corpo", m, 0.012, vies=P.vies_baixo)
    # crista de 3 penas afiadas (ambar, contraste com a cabeça)
    top = 0.805 + 0.091 * 1.40 / 1.0 * 0.0 + 0.070 * 1.40 + 0.020
    for dx, inc, h in ((-0.050, -1.0, 0.100), (0.0, 0.0, 0.135), (0.050, 1.0, 0.100)):
        def pena(s, t, dx=dx, inc=inc, h=h):
            w = 0.040 * (1 - t) ** 0.8
            return (dx * (1 + 0.9 * t) + inc * 0.020 * t * t + (s - 0.5) * w, top - 0.030 + h * t,
                    0.000 + 0.060 * t * t - 0.004 + (s - 0.5) * w * 0.3)
        pn = folha("crista", pena, 2, 6, R("ambar"))
        solidify(pn, 0.014); bevel(pn, 0.002); aplicar(pn)
        S.add("corpo", pn, 0.008)
    # bochechas rosadas pequenas (marca do pato clássico)
    cu = Sup(S.cab)
    for lado in (1, -1):
        d = PT.decal_cab(cu, "bochecha", lado * 1.0, -0.22, 0.17, 0.12, "rosa", folga=0.005, n=14)
        S.add("corpo", d, 0.0)
    cauda(S, "amarelo", 0.225, 1.1)
    pernas(S)
    finalizar(S)
    return cfg


def skin_detetive(S):
    cfg = dict(skin="detetive", iris=(0.0480, 0.0340), tilt=-10)
    cabeca(S, "branco", "branco")
    bico(S, k=1.0, w=0.95)
    cas = casaco(S, [R("trench")] * 8, fold=0.07, hem=0.040)
    mangas(S, [R("trench")] * 4 + [R("couro"), R("branco"), R("branco")])
    ombreiras(S, "trench2", "ouro")
    gola_alta(S, "trench2", "forro" if "forro" in ROW else "gravata", k=1.0)
    bvh = bvh_de(cas, S.cab)
    frente(S, bvh, "trench2", gravata="gravata", botoes="couro")
    cinto(S, "couro", "ouro", yb=0.262)
    # bolsos de aba no peito
    cauda(S, "branco")
    pernas(S)
    # ---- deerstalker xadrez: copa, duas abas (frente/trás) e abas laterais amarradas no topo
    hb = 0.862
    cz = 0.022
    cy_ = [hb, hb + 0.030, hb + 0.075, hb + 0.120, hb + 0.150, hb + 0.166]
    crx = [0.172, 0.176, 0.164, 0.138, 0.098, 0.040]
    copa = tubo("copa", [(0, y, cz) for y in cy_], crx, [r * 1.06 for r in crx], segs=22,
                linhas=[R("xadrez_a")] * 5)
    subdiv(copa, 1); aplicar(copa)
    PT.repintar(copa, PT.plaid(hb, na=16, dh=0.048, per=3, cz=cz))
    S.add("chapeu", copa, 0.012)

    def visor(s, t, sg):
        x = (s * 2 - 1) * lerp(0.130, 0.060, t ** 1.5)
        z = cz + sg * (0.168 + 0.085 * t)
        y = hb + 0.050 - 0.058 * t ** 1.2 * (1 if sg > 0 else -0.30)
        return (x, y, z)
    for nome, sg in (("visor_f", 1), ("visor_t", -1)):
        ab = folha(nome, lambda s, t, sg=sg: visor(s, t, sg), 8, 4, R("couro"))
        solidify(ab, 0.024); bevel(ab, 0.004); aplicar(ab)
        S.add("chapeu", ab, 0.010)
    for lado in (1, -1):
        def aba(s, t, lado=lado):
            y = lerp(hb + 0.004, hb + 0.150, t)
            r_ = interp(cy_, crx, y) + 0.016
            w = 0.120 * (1 - 0.45 * t)
            dz = (2 * s - 1) * w
            x = lado * r_ * math.sqrt(max(0.0, 1 - (dz / (r_ * 1.10)) ** 2))
            return (x, y + 0.006 * (1 - abs(2 * s - 1)), cz + dz)
        fl = folha("aba_lat", aba, 8, 6, R("xadrez_b"))
        solidify(fl, 0.016); bevel(fl, 0.003); aplicar(fl)
        PT.repintar(fl, PT.plaid(hb, na=16, dh=0.048, per=3, cz=cz))
        S.add("chapeu", fl, 0.010)
    ty = hb + 0.178
    S.add("chapeu", esfera("no", (0, ty, cz), (0.018, 0.017, 0.018), "couro", seg=10), 0.006)
    for lado in (1, -1):
        S.add("chapeu", esfera("laco", (0.046 * lado, ty + 0.004, cz), (0.038, 0.017, 0.024), "couro", seg=10), 0.006)
    # ---- lupa de aro dourado na asa +X
    cen = Vector((0.385, 0.340, 0.300))
    nrm = Vector((0.45, 0.0, 1.0)).normalized()
    S.add("lupa", PT.toro("aro", cen, nrm, 0.100, 0.019, "ouro", seg=24, sec=6), 0.007)
    S.add("lupa", esfera("vidro", cen, (0.100, 0.100, 0.006), "vidro", n=nrm, seg=20, an=4), 0.0)
    cabo = PT.tubo_s("cabo", [(0.292, 0.085, 0.108), (0.312, 0.140, 0.170), (0.342, 0.210, 0.240), (0.372, 0.268, 0.282)],
                     [0.022] * 4, [0.022] * 4, segs=10, linhas=[R("madeira")] * 3)
    subdiv(cabo, 1); aplicar(cabo)
    S.add("lupa", cabo, 0.007)
    S.add("lupa", esfera("punho", (0.292, 0.082, 0.108), (0.034, 0.030, 0.034), "branco", seg=10), 0.007)
    finalizar(S)
    return cfg


def skin_jason(S):
    cfg = dict(skin="jason", iris=(0.0420, 0.0300), tilt=-6, brow=None)
    cabeca(S, "pena_e", "pena_e")
    bico(S, k=1.0, w=0.95)
    cas = casaco(S, [R("oliva")] * 8, fold=0.10, hem=0.050)
    mangas(S, [R("oliva")] * 4 + [R("couro"), R("branco"), R("branco")])
    ombreiras(S, "oliva2")
    bvh = bvh_de(cas, S.cab)
    # capuz arriado atrás da cabeça + gola alta
    gola_alta(S, "oliva2", "oliva", k=0.7, y0=0.446)

    def capuz(s, t):
        th = math.radians(lerp(-120, 120, s))
        y = lerp(0.540, 0.440, t)
        r = 0.150 + 0.025 * math.sin(math.pi * t)
        return (r * math.sin(th), y, -0.040 - r * 0.95 * math.cos(th) * (1 - 0.15 * t))
    cp = folha("capuz", capuz, 20, 4, R("oliva2"))
    solidify(cp, 0.028); bevel(cp, 0.006); aplicar(cp)
    S.add("corpo", cp, 0.012)
    # zíper, bandoleira de couro cruzada com fivela e remendos de ferrugem
    zp = folha("ziper", lambda s, t: (lambda p: (p.x, p.y, p.z))(projetar(bvh, lerp(-0.007, 0.007, s), lerp(0.500, 0.100, t), 0.005)[0]),
               1, 14, R("prata"))
    solidify(zp, 0.005); aplicar(zp)
    S.add("corpo", zp, 0.0)

    def banda(s, t):
        u = t
        x = lerp(0.150, -0.150, u)
        y = lerp(0.480, 0.170, u) + (s - 0.5) * 0.050
        p, n = projetar(bvh, x, y, 0.012)
        return (p.x, p.y, p.z)
    bd = folha("bandoleira", banda, 2, 14, R("couro"))
    solidify(bd, 0.010); bevel(bd, 0.002); aplicar(bd)
    S.add("corpo", bd, 0.008)
    pf, nf = projetar(bvh, 0.0, 0.325, 0.014)
    S.add("corpo", esfera("fivela_b", pf + nf * 0.006, (0.034, 0.034, 0.012), "prata", n=nf, seg=8), 0.006)
    for (x, y, a, b_, rot) in ((0.115, 0.285, 0.040, 0.050, 0.3), (-0.135, 0.205, 0.045, 0.034, -0.4),
                               (0.060, 0.150, 0.036, 0.028, 0.2)):
        def rem(s, t, x=x, y=y, a=a, b_=b_, rot=rot):
            ang = 2 * math.pi * s
            xx, yy = a * t * math.cos(ang), b_ * t * math.sin(ang)
            p, n = projetar(bvh, x + xx * math.cos(rot) - yy * math.sin(rot), y + xx * math.sin(rot) + yy * math.cos(rot), 0.007)
            return (p.x, p.y, p.z)
        rm = folha("remendo", rem, 10, 3, R("ferrugem"))
        solidify(rm, 0.003); aplicar(rm)
        S.add("corpo", rm, 0.0)
    cinto(S, "couro", "prata", yb=0.230)
    cauda(S, "branco")
    pernas(S)
    # ---- máscara de hóquei branca original: casca moldada ao crânio com furos reais nos olhos
    cu = Sup(S.cab)
    AM = 1.12

    def liso(x):
        x = max(0.0, min(1.0, x))
        return x * x * (3 - 2 * x)

    def topo_(az):
        return 0.30 + 0.55 * math.sqrt(max(0.0, 1 - (az / AM) ** 2))

    def baixo_(az):
        return lerp(-0.40, -0.95, liso((abs(az) - 0.45) / 0.45))
    # centro dos olhos (az, el) a partir da projeção real
    pe, _ = projetar(cu.hbvh, 0.100, 0.793, 0.0)
    az_o = math.atan2(pe.x, pe.z - HEAD_C.z)
    el_o = math.atan2(pe.y - HEAD_C.y, math.hypot(pe.x, pe.z - HEAD_C.z))
    nu, nv = 48, 26
    bm = bmesh.new()
    gr = [[None] * (nv + 1) for _ in range(nu + 1)]
    NN = {}
    for i in range(nu + 1):
        az = lerp(-AM, AM, i / nu)
        lo, hi = baixo_(az), topo_(az)
        for j in range(nv + 1):
            el = lerp(lo, hi, j / nv)
            p, n = PT.sup(cu, az, el, 0.010)
            gr[i][j] = bm.verts.new(V(p)); NN[gr[i][j]] = n
    furos = []
    for i in range(nu):
        for j in range(nv):
            az = lerp(-AM, AM, (i + 0.5) / nu)
            el = lerp(baixo_(az), topo_(az), (j + 0.5) / nv)
            dentro = False
            for lado in (1, -1):
                da = (abs(az) - az_o)
                de = (el - el_o)
                # furo do olho: elipse inclinada (canto interno mais baixo)
                u = da * math.cos(0.45) + de * math.sin(0.45) * (1 if az > 0 else -1) * -1
                v_ = de * math.cos(0.45) - da * math.sin(0.45) * (1 if az > 0 else -1) * -1
                if az * lado > 0 and (u / 0.36) ** 2 + (v_ / 0.27) ** 2 < 1.0:
                    dentro = True
            if dentro:
                continue
            f = bm.faces.new((gr[i][j], gr[i + 1][j], gr[i + 1][j + 1], gr[i][j + 1]))
            f.material_index = R("mascara")
    PT._orienta(bm, lambda f: NN[f.verts[0]])
    mk = objeto("mascara", bm)
    solidify(mk, 0.018, 1.0); bevel(mk, 0.004); aplicar(mk)
    S.add("mascara", mk, 0.010)
    F = 0.032
    # marcas vermelhas angulares: seta no topo e riscos nas bochechas (design próprio)
    S.add("mascara", PT.decal_cab(cu, "marca", 0.0, 0.62, 0.26, 0.30, "marca", folga=F, rot=-math.pi / 2, n=3), 0.0)
    for lado in (1, -1):
        S.add("mascara", PT.decal_cab(cu, "marca", lado * 0.55, 0.62, 0.20, 0.14, "marca", folga=F, rot=lado * 0.6, n=3), 0.0)
        S.add("mascara", PT.decal_cab(cu, "marca", lado * 0.90, -0.28, 0.20, 0.16, "marca", folga=F, rot=-math.pi / 2, n=3), 0.0)
        for el_ in (-0.52, -0.72):
            for az_ in (0.98, 1.10):
                S.add("mascara", PT.decal_cab(cu, "furo", lado * az_, el_, 0.050, 0.062, "preto", folga=F, n=10), 0.0)
        # rachadura escura na testa
    S.add("mascara", PT.decal_cab(cu, "racha", -0.42, 0.62, 0.05, 0.22, "preto", folga=F, rot=0.5, n=8), 0.0)
    for el in (0.95, 0.50, 0.0):
        st = PT.cinta_cab(cu, "alca", [(1.12, el - 0.20), (2.1, el - 0.18), (3.14, el - 0.16), (4.18, el - 0.18),
                                       (2 * math.pi - 1.12, el - 0.20)], 0.050, "couro", folga=0.008, esp=0.006, subs=8)
        S.add("mascara", st, 0.004)
    # ---- facão na asa +X
    fy, hx = 0.090, 0.292
    Pf = lambda x, y, z=0.150: (x, y, z)
    lam = lamina("lamina", [Pf(hx + 0.01, fy + 0.07), Pf(hx + 0.14, fy + 0.40, 0.16), Pf(hx + 0.20, fy + 0.52, 0.17),
                            Pf(hx + 0.205, fy + 0.45, 0.165), Pf(hx + 0.055, fy + 0.06)],
                 [Pf(hx + 0.055, fy + 0.06), Pf(hx + 0.205, fy + 0.45, 0.165), Pf(hx + 0.215, fy + 0.40, 0.165),
                  Pf(hx + 0.10, fy + 0.04)], "lamina", "lamina2", esp=0.012)
    S.add("facao", lam, 0.007)
    cb = PT.tubo_s("cabo", [(hx, fy - 0.040, 0.150), (hx + 0.004, fy + 0.020, 0.150), (hx + 0.012, fy + 0.060, 0.150)],
                   [0.022] * 3, [0.019] * 3, segs=8, linhas=[R("cabo")] * 2)
    S.add("facao", cb, 0.007)
    finalizar(S)
    return cfg


def skin_pirata(S):
    cfg = dict(skin="pirata", iris=(0.0460, 0.0330), tilt=-12, brow_lados=(-1,))
    cabeca(S, "branco", "branco")
    bico(S, k=1.0, w=0.95)
    # camisa listrada: faixas por altura
    rowsx = [R("listra_b")] * 8
    cas = casaco(S, rowsx, fold=0.02, hem=0.025, crx=[0.260, 0.240, 0.206, 0.170, 0.196, 0.214, 0.192, 0.128, 0.082],
                 nome="camisa_l", pintar=lambda c: R("listra_a") if int((c.y + 0.5) / 0.055) % 2 == 0 else R("listra_b"))
    # mangas listradas, punho vermelho largo
    mangas(S, [R("listra_a"), R("listra_b"), R("listra_a"), R("listra_b"), R("faixa"), R("faixa"), R("listra_b")], r_extra=0.0)
    gola_alta(S, "branco", "colete", k=0.55, y0=0.452)
    bvh = bvh_de(cas, S.cab)
    # colete aberto (duas lapelas ruivas) + botões de ouro
    for lado in (1, -1):
        def lap(s, t, lado=lado):
            ax, ay = 0.040 * lado, 0.530
            bx, by = 0.135 * lado, 0.480
            cx, cy2 = 0.075 * lado, 0.250
            x = lerp(lerp(ax, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh, x, y, 0.010)
            return (p.x, p.y, p.z + 0.030 * s * s)
        l = folha("colete", lap, 6, 10, R("colete"))
        solidify(l, 0.016); bevel(l, 0.004); aplicar(l)
        S.add("corpo", l, 0.010)
        for y in (0.390, 0.330, 0.270):
            p, n = projetar(bvh, 0.070 * lado, y, 0.0)
            S.add("corpo", esfera("botao", p + n * 0.020, (0.017, 0.017, 0.012), "ouro", n=n, seg=8), 0.005)
    # faixa vermelha na cintura + nó + pontas, cinto de couro + sabre
    fx = tubo("faixa", [(0, y, 0.0) for y in (0.205, 0.240, 0.282, 0.312)],
              [interp(CY, [0.256, 0.240, 0.206, 0.170, 0.196, 0.214, 0.192, 0.128, 0.082], y) + 0.016 for y in (0.205, 0.240, 0.282, 0.312)],
              [interp(CY, CRZ, y) + 0.014 for y in (0.205, 0.240, 0.282, 0.312)], segs=26,
              linhas=[R("faixa")] * 3, tampa0=False, tampa1=False)
    subdiv(fx, 1); aplicar(fx)
    S.add("corpo", fx, 0.010)
    S.add("corpo", esfera("no", (0.185, 0.250, 0.160), (0.044, 0.038, 0.038), "faixa", seg=10), 0.008)
    for dx, dz in ((0.0, 0.0), (0.04, 0.03)):
        pt = PT.tubo_s("ponta", [(0.186 + dx, 0.245, 0.166), (0.200 + dx, 0.180, 0.180 + dz), (0.212 + dx, 0.120, 0.186 + dz)],
                       [0.024, 0.028, 0.030], [0.008, 0.007, 0.006], segs=8, linhas=[R("faixa")] * 2)
        subdiv(pt, 1); aplicar(pt)
        S.add("corpo", pt, 0.006)
    cinto(S, "couro", "ouro", yb=0.196, larg=0.004)
    cauda(S, "branco")
    pernas(S)
    # sabre curvo no lado -X: bainha/guarda dourada e lâmina clara
    gx, gy, gz = -0.215, 0.215, 0.130
    S.add("sabre", PT.tubo_s("punho", [(gx, gy + 0.020, gz), (gx - 0.012, gy + 0.065, gz), (gx - 0.020, gy + 0.110, gz)],
                              [0.022] * 3, [0.022] * 3, segs=8, linhas=[R("couro")] * 2), 0.006)
    S.add("sabre", PT.toro("guarda", (gx - 0.006, gy + 0.012, gz), (0, 1, 0), 0.040, 0.0095, "ouro", seg=12, sec=5), 0.004)
    cur = lambda t: (gx - 0.16 * t, gy - 0.02 - 0.19 * t, gz + 0.06 - 0.10 * t - 0.10 * t * t)
    n_ = 10
    top_ = []
    bot_ = []
    for k in range(n_ + 1):
        t = k / n_
        x, y, z = cur(t)
        w = 0.044 * (1 - t ** 1.6) + 0.004
        top_.append((x - w * 0.5, y + 0.02, z)); bot_.append((x + w * 0.5, y - 0.0, z))
    pol = []
    for k in range(n_):
        pol.append([top_[k], bot_[k], bot_[k + 1], top_[k + 1]])
    sb = poligonos("lamina_s", pol, [R("lamina")] * n_)
    solidify(sb, 0.012); bevel(sb, 0.0015); aplicar(sb)
    S.add("sabre", sb, 0.007)
    # ---- tricórnio
    base_y = 0.868
    cz = 0.022
    cr = [(0.0, 0.158), (0.030, 0.158), (0.085, 0.150), (0.130, 0.128), (0.155, 0.086)]
    copa = tubo("copa", [(0, base_y + y, cz) for y, _ in cr], [r for _, r in cr], [r * 1.06 for _, r in cr], segs=24,
                linhas=[R("tricornio")] * 4)
    subdiv(copa, 1); aplicar(copa)

    def Rr(a):
        return 0.300 * (1 + 0.22 * math.cos(3 * a))

    def brim(s, t):
        a = 2 * math.pi * s
        r = lerp(0.150, Rr(a), t)
        lift = 0.100 * max(0.0, -math.cos(3 * a)) ** 0.9 * t ** 1.6
        y = base_y + 0.030 - 0.020 * t * (math.cos(3 * a) + 1) / 2 * 0.6 + lift
        return (r * math.sin(a), y, cz + r * math.cos(a))
    br = folha("aba", brim, 36, 5, R("tricornio"))
    solidify(br, 0.016); bevel(br, 0.004); aplicar(br)
    PT.repintar(br, lambda c: R("ouro") if math.hypot(c.x, c.z - cz) > 0.90 * Rr(math.atan2(c.x, c.z - cz)) else None)
    bvc = bvh_de(copa)
    pp, nn = projetar(bvc, 0.0, base_y + 0.092, 0.003)
    crani = esfera("cranio", pp + nn * 0.004, (0.042, 0.039, 0.018), "osso", n=nn, seg=12)
    quei = esfera("queixo", pp + Vector((0, -0.036, 0)) + nn * 0.003, (0.027, 0.019, 0.015), "osso", n=nn, seg=10)
    ocos = [esfera("oco", pp + Vector((0.016 * s_, 0.003, 0)) + nn * 0.021, (0.012, 0.014, 0.006), "preto", n=nn, seg=8)
            for s_ in (1, -1)]
    ossos = []
    for sg in (1, -1):
        p0, _ = projetar(bvc, -0.060 * sg, base_y + 0.026, 0.006)
        p1, _ = projetar(bvc, 0.060 * sg, base_y + 0.064, 0.006)
        ossos.append(PT.fio("osso", [tuple(p0), tuple(p1)], 0.012, "osso", segs=6))
    hat = [copa, br, crani, quei] + ocos + ossos
    for ob in hat:
        girar(ob, (0, base_y, cz), (0, 0, 1), math.radians(-7))
    S.add("chapeu", copa, 0.012); S.add("chapeu", br, 0.012)
    for ob in [crani, quei] + ossos:
        S.add("chapeu", ob, 0.004)
    for ob in ocos:
        S.add("chapeu", ob, 0.0)
    # ---- tapa-olho (olho +X) com tiras e brinco
    cu = Sup(S.cab)
    ax = math.radians(26)
    S.add("chapeu", PT.decal_cab(cu, "tapa", ax, -0.02, 0.30, 0.25, "preto", folga=0.009, esp=0.012, n=18), 0.007)
    S.add("chapeu", PT.cinta_cab(cu, "tira", [(0.62, 0.06), (0.34, 0.45), (-0.05, 0.88)], 0.016, "preto", folga=0.007, esp=0.005), 0.004)
    S.add("chapeu", PT.cinta_cab(cu, "tira", [(0.85, -0.02), (1.5, 0.05), (2.4, 0.10), (3.4, 0.10)], 0.016, "preto", folga=0.007, esp=0.005), 0.004)
    p, _ = PT.sup(cu, math.radians(-92), -0.20, 0.0)
    S.add("chapeu", PT.toro("brinco", p + Vector((-0.010, -0.024, 0.0)), (1, 0, 0), 0.030, 0.009, "ouro"), 0.005)
    finalizar(S)
    return cfg


def skin_ricaco(S):
    cfg = dict(skin="ricaco", iris=(0.0450, 0.0330), tilt=-9)
    cabeca(S, "branco", "branco")
    bico(S, k=1.0, w=0.95)
    cas = casaco(S, [R("fraque")] * 8, fold=0.035, hem=0.030, esc=0.97)
    mangas(S, [R("fraque")] * 4 + [R("colete"), R("branco"), R("branco")])
    ombreiras(S, "fraque2", "ouro")
    gola_alta(S, "fraque2", "colete", k=0.55, y0=0.452)
    bvh = bvh_de(cas, S.cab)
    frente(S, bvh, "fraque2", gravata=None, botoes="ouro", n_bot=3, y_bot=(0.215, 0.165, 0.120), x_bot=0.0)
    # colete dourado sob o casaco + corrente de relógio
    cl = folha("colete_d", lambda s, t: (lambda p: (p.x, p.y, p.z))(projetar(bvh, lerp(-1, 1, s) * 0.072 * (1 - 0.75 * t ** 2.5), lerp(0.400, 0.140, t), 0.009)[0]),
               4, 8, R("colete"))
    solidify(cl, 0.006); bevel(cl, 0.002); aplicar(cl)
    S.add("corpo", cl, 0.007)
    ch = []
    for x, y in ((0.0, 0.330), (-0.050, 0.305), (-0.095, 0.300), (-0.125, 0.320)):
        p, n = projetar(bvh, x, y, 0.020)
        ch.append(tuple(p))
    S.add("corpo", PT.fio("corrente", ch, 0.0055, "ouro", segs=6), 0.003)
    # caudas do fraque (duas pontas atrás)
    for lado in (1, -1):
        def aba(s, t, lado=lado):
            x = lado * lerp(0.035, 0.120, s) * lerp(1.0, 0.6, t)
            y = lerp(0.215, 0.020, t)
            z = -lerp(0.150, 0.235, t) + 0.0
            return (x, y, z)
        ab = folha("cauda_f", aba, 3, 6, R("fraque"))
        solidify(ab, 0.014); bevel(ab, 0.003); aplicar(ab)
        S.add("corpo", ab, 0.010, vies=P.vies_baixo)
    # gravata borboleta vermelha
    pn, nn = projetar(bvh, 0.0, 0.490, 0.015)
    for lado in (1, -1):
        asab = poligonos("laco", [[(0.008 * lado, 0.490, pn.z), (0.110 * lado, 0.536, pn.z - 0.010),
                                   (0.122 * lado, 0.490, pn.z - 0.014), (0.110 * lado, 0.444, pn.z - 0.010)]], [R("gravata")])
        solidify(asab, 0.020); bevel(asab, 0.004); subdiv(asab, 1); aplicar(asab)
        S.add("corpo", asab, 0.007)
    S.add("corpo", esfera("no", (0.0, 0.490, pn.z + 0.006), (0.022, 0.026, 0.020), "gravata", seg=10), 0.006)
    cauda(S, "branco")
    pernas(S)
    # ---- cartola alta com faixa de ouro e fivela
    hb = 0.866
    cz = 0.022
    ys_ = [0.0, 0.026, 0.110, 0.200, 0.236, 0.250, 0.256]
    rr = [0.172, 0.172, 0.168, 0.176, 0.176, 0.150, 0.092]
    copa = tubo("copa", [(0, hb + y, cz) for y in ys_], rr, [r * 1.06 for r in rr], segs=24,
                linhas=[R("colete"), R("cartola"), R("cartola"), R("cartola"), R("cartola"), R("cartola")])
    subdiv(copa, 1); aplicar(copa)
    PT.repintar(copa, lambda c: R("colete") if c.y < hb + 0.066 else None)
    S.add("chapeu", copa, 0.012)

    def aba_(s, t):
        a = 2 * math.pi * s
        r_ = lerp(0.172, 0.285, t)
        return (r_ * math.sin(a), hb - 0.004 + 0.032 * t ** 2.2, cz + r_ * 1.06 * math.cos(a))
    ab2 = folha("aba", aba_, 32, 4, R("cartola"))
    solidify(ab2, 0.016); bevel(ab2, 0.004); aplicar(ab2)
    S.add("chapeu", ab2, 0.012)
    S.add("chapeu", PT.toro("fivela_c", (0.0, hb + 0.032, cz + 0.172), (0, 0, 1), 0.026, 0.008, "ouro", seg=4, sec=4), 0.004)
    # ---- monóculo dourado (olho -X) com corrente
    cu = Sup(S.cab)
    p, n = PT.sup(cu, math.radians(-30), -0.02, 0.0)
    cen = p + n * 0.014
    S.add("chapeu", PT.toro("monoculo", cen, n, 0.066, 0.014, "ouro", seg=26, sec=8), 0.006)
    S.add("chapeu", PT.fio("corrente_m", [tuple(cen + Vector((-0.002, -0.062, 0.002))), (-0.110, 0.690, 0.170),
                                          (-0.150, 0.600, 0.180), (-0.130, 0.480, 0.190)], 0.0075, "ouro", segs=6), 0.003)
    # ---- saco de dinheiro na asa +X
    bx, bz = 0.395, 0.110
    sy = [0.0, 0.016, 0.054, 0.108, 0.162, 0.200, 0.222, 0.232, 0.262, 0.292]
    sr = [0.068, 0.108, 0.136, 0.134, 0.108, 0.064, 0.040, 0.040, 0.058, 0.050]
    saco = tubo("saco", [(bx, y, bz) for y in sy], sr, sr, segs=18, linhas=[R("saco")] * 9)
    subdiv(saco, 1); aplicar(saco)
    S.add("saco", saco, 0.012)
    S.add("saco", PT.toro("amarra", (bx, 0.222, bz), (0, 1, 0), 0.044, 0.010, "ouro"), 0.004)
    zf = bz + 0.136
    rS = 0.024
    top = [(rS * math.cos(math.radians(a)), 0.150 + rS + rS * math.sin(math.radians(a))) for a in range(30, 271, 30)]
    bot = [(rS * math.cos(math.radians(a)), 0.150 - rS + rS * math.sin(math.radians(a))) for a in range(90, -151, -30)]
    pts = [(bx + x, y, zf - 0.014 * (abs(x) / rS) ** 2) for x, y in top + bot[1:]]
    S.add("saco", PT.fio("cifrao", pts, 0.0065, "ouro", segs=6), 0.0025)
    S.add("saco", PT.fio("cifrao_v", [(bx, 0.098, zf - 0.004), (bx, 0.202, zf - 0.004)], 0.0055, "ouro", segs=6), 0.002)
    for mx_, mz_, nlev in ((0.215, 0.290, 3), (0.290, 0.330, 1)):
        for i in range(nlev):
            S.add("corpo", PT.tubo_s("moeda", [(mx_, 0.023 * i, mz_), (mx_, 0.023 * i + 0.021, mz_)], [0.048] * 2, [0.048] * 2,
                                    segs=14, linhas=[R("ouro")]), 0.005)
    finalizar(S)
    return cfg


SKINS = {"classico": skin_classico, "detetive": skin_detetive, "jason": skin_jason, "pirata": skin_pirata,
         "ricaco": skin_ricaco}
NOS.update({"chapeu": "chapeu", "lupa": "lupa", "facao": "facao", "sabre": "sabre", "saco": "saco",
            "mascara": "mascara"})


def gerar_glb(skin, saida, verbose=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    P.NLIN = NL
    pal = montar_paleta(skin)
    S = Cena()
    cfg = SKINS[skin](S)
    if verbose:
        for g, l in S.partes.items():
            print(g, sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o, _ in l))
    montar(S, cfg, pal, pathlib.Path(saida))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--skin", required=True, choices=list(SKINS))
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    pathlib.Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    gerar_glb(a.skin, a.saida, a.verbose)
    r = P.verificar(a.saida)
    print(a.skin, r["tris"], "tris", r["kb"], "KB", r["bbox_min"], r["bbox_max"])


if __name__ == "__main__":
    main()
