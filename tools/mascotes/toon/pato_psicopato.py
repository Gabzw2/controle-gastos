#!/usr/bin/env python3
"""Psicopato v2 (ganso branco de fedora + sobretudo + faca no bico), estilo mascote de RPG de ação.

Chamado por pato.py (`--skin psicopato`) via `gerar_glb(saida, verbose)`; também roda sozinho:
    /tmp/bvenv/bin/python pato_psicopato.py -o DIR/pato_psicopato.glb [-v]

Mesma técnica e mesmo contrato de nós das outras skins do pato (veja LEIAME.md): nós pato_corpo, chapeu, faca,
mandibula (pivô na dobradiça) + contorno_*, olho_e/olho_d com origem no centro. As funções utilitárias vêm de
construir_psicopato.py (sem alterá-las); aqui só há código novo.

Direção de arte: postura inclinada para a frente (cisalhamento suave em z), ombros largos, sobretudo com dobras e
barra em pontas, gola alta pontuda com forro vermelho, fedora de aba dobrada, bico vermelho-alaranjado afiado com
faixa escura na raiz (separa do branco da cabeça), olhos estreitos com sobrancelha pesada, lâmina clara.
"""
import argparse
import json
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
from construir_psicopato import (V, G, lerp, tubo, folha, poligonos, aplicar, subdiv, solidify, bevel, bvh_de,
                                 projetar, objeto, juntar, casco, hexrgb)

# ---------------------------------------------------------------- paleta (base, sombra, funda, brilho)
PAL = {
    "branco":    ("F8F6F0", "C4CFE4", "9DAAC9", None),
    "bico":      ("FF6A14", "D4470C", "962F0A", "FFA24A"),
    "bico2":     ("E0480F", "AE3309", "70200A", None),
    "bico_base": ("6E1E10", "52160B", "360E07", None),
    "iris":      ("FFD21F", "F2A10C", "C26D08", "FFF3A0"),
    "preto":     ("15131A", "15131A", "15131A", None),
    "olho_b":    ("FFFFFF", "FFFFFF", "FFFFFF", None),
    "sobr":      ("34304A", "262338", "17141F", "5A5578"),
    "casaco":    ("5C5766", "413D4D", "2B2835", "7B7588"),
    "casaco2":   ("756E80", "524C60", "37323F", "9B94A8"),
    "forro":     ("B52A33", "821D26", "521219", "DC505A"),
    "chapeu":    ("8E6239", "63421F", "432A10", "B88855"),
    "aba":       ("B07C44", "7F5529", "523417", "D9AA6C"),
    "faixa":     ("D23A32", "9A2622", "6A1A18", "FF7B6C"),
    "couro":     ("3C2C2A", "2A201E", "1C1514", "6E5249"),
    "prata":     ("D8DEE4", "A3AEBB", "7B8794", "FFFFFF"),
    "ouro":      ("EAB23A", "B88220", "7A5410", "FFE394"),
    "lamina":    ("EAF6FF", "B0CBDF", "7396B6", "FFFFFF"),
    "lamina2":   ("A9BFD2", "7691AB", "4F6882", None),
    "cabo":      ("4A2F24", "331F17", "22130E", "7A5240"),
    "camisa":    ("FFFFFF", "D3DBEB", "AEBAD3", None),
    "gravata":   ("E0453A", "A62A24", "701A17", "FF8576"),
    "linha":     ("3A312B", "2C2520", "211B18", None),
    "boca":      ("5A1E2A", "421520", "2C0C14", None),
    "lingua":    ("F27C92", "D2566F", "A63A55", "FFA3B5"),
}
ROW = {n: i for i, n in enumerate(PAL)}
NL = 32
TEX_W = TEX_H = 256
LPX = TEX_H // NL
HS = 1.26
DH = 0.045
LEAN = 0.13          # inclinação para a frente (z em função da altura)


def R(n):
    return ROW[n]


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


# ---------------------------------------------------------------- utilidades
def mapear(ob, fn):
    """fn(Vector glTF) -> Vector glTF, aplicado em todos os vértices."""
    for v in ob.data.vertices:
        v.co = V(fn(G(v.co)))


def girar(ob, pivo, eixo, ang):
    M = Matrix.Rotation(ang, 4, V(eixo))
    p = V(pivo)
    for v in ob.data.vertices:
        v.co = p + (M @ (v.co - p))


def inclinar(p):
    """Cisalhamento: o topo vai para a frente (peito para fora, postura de combate)."""
    y = p.y
    if y > 0.50:                          # pescoço mais curto: cabeça/chapéu/faca descem juntos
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
    """Elipsoide de semieixos r=(a,b,c) centrado em c (glTF), eixo c ao longo de n, girado `rot` em torno de n."""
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


# ---------------------------------------------------------------- modelagem
CY = [0.090, 0.130, 0.200, 0.270, 0.340, 0.410, 0.460, 0.500, 0.525]
CRX = [0.285, 0.256, 0.208, 0.162, 0.188, 0.218, 0.196, 0.130, 0.082]
CRZ = [0.225, 0.208, 0.176, 0.146, 0.164, 0.180, 0.152, 0.108, 0.074]
CZO = [-0.01, -0.005, 0.0, 0.010, 0.030, 0.038, 0.018, 0.0, 0.0]
PIV = [0.0, 0.0, 0.0]


def construir(verbose=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    partes = {"corpo": [], "chapeu": [], "faca": [], "mand": []}

    def add(grupo, ob, t, plano=False, vies=None):
        P.uv_toon(ob, plano, vies=vies)
        partes[grupo].append((ob, t))
        return ob

    # --- cabeça + pescoço branco (cabeça mais estreita/afiada)
    ys = [0.40, 0.48, 0.57, 0.64 + DH * 0.8, 0.675 + DH, 0.70 + DH, 0.73 + DH, 0.76 + DH, 0.79 + DH, 0.815 + DH,
          0.832 + DH]
    rx = [0.080, 0.066, 0.058, 0.064, 0.090, 0.112, 0.122, 0.118, 0.104, 0.076, 0.038]
    rzv = [0.076, 0.066, 0.062, 0.068, 0.100, 0.124, 0.132, 0.130, 0.116, 0.086, 0.044]
    zo = [0.0, 0.0, 0.0, 0.006, 0.014, 0.022, 0.024, 0.022, 0.016, 0.010, 0.008]
    cc_ = 0.805
    for i in range(4, 11):
        ys[i] = cc_ + (ys[i] - cc_) * HS
        rx[i] *= HS; rzv[i] *= HS; zo[i] *= HS
    cab = tubo("cabeca", [(0, y, z) for y, z in zip(ys, zo)], rx, rzv, segs=14, linhas=[R("branco")] * 10)
    subdiv(cab, 1); aplicar(cab)
    add("corpo", cab, 0.013)
    bvh_cab = bvh_de(cab)

    # --- penachos de bochecha (pontas para trás)
    for lado in (1, -1):
        def pen(s, t, lado=lado):
            cx = lado * lerp(0.115, 0.165, t ** 0.9)
            cy = lerp(0.770, 0.690, t) + 0.01 * math.sin(t * math.pi)
            cz = lerp(0.040, -0.085, t)
            w = 0.062 * (1 - t) ** 0.9
            return (cx, cy + (s - 0.5) * w, cz)
        pn = folha("penacho", pen, 2, 8, R("branco"))
        solidify(pn, 0.012); bevel(pn, 0.002); aplicar(pn)
        add("corpo", pn, 0.008)

    # --- casaco: ombros largos, cintura marcada, dobras e barra em pontas
    cas = tubo("casaco", [(0, y, z) for y, z in zip(CY, CZO)], CRX, CRZ, segs=24, linhas=[R("casaco")] * 8)
    for v in cas.data.vertices:
        p = G(v.co)
        th = math.atan2(p.x, p.z - interp(CY, CZO, p.y))
        amt = min(1.0, max(0.0, (0.36 - p.y) / 0.24))
        f = 1.0 + 0.095 * amt * max(-0.6, math.cos(6 * th))
        zc = interp(CY, CZO, p.y)
        q = Vector((p.x * f, p.y, zc + (p.z - zc) * f))
        if p.y < 0.135:                       # barra em pontas (uma por dobra) e aba traseira
            pt = max(0.0, math.cos(6 * th)) ** 2
            q.y -= 0.046 * pt
            q.z -= 0.060 * max(0.0, -math.cos(th)) * amt
        v.co = V(q)
    subdiv(cas, 1); aplicar(cas)
    add("corpo", cas, 0.015, vies=P.vies_baixo)
    bvh_corpo = bvh_de(cas, cab)

    # --- mangas (asas dentro do casaco): afastadas do corpo, punho de couro e ponta branca pontuda
    for lado in (1, -1):
        cam = [(0.17 * lado, 0.455, 0.0), (0.222 * lado, 0.396, 0.014), (0.262 * lado, 0.322, 0.040),
               (0.284 * lado, 0.248, 0.066), (0.292 * lado, 0.196, 0.082), (0.292 * lado, 0.152, 0.094),
               (0.290 * lado, 0.112, 0.102), (0.288 * lado, 0.066, 0.110)]
        r = [0.056, 0.062, 0.057, 0.050, 0.054, 0.052, 0.042, 0.004]
        m = tubo("manga", cam, r, r, segs=10,
                 linhas=[R("casaco")] * 4 + [R("couro"), R("branco"), R("branco")])
        subdiv(m, 1); aplicar(m)
        add("corpo", m, 0.012, vies=P.vies_baixo)

        # ombreira
        def omb(s, t, lado=lado):
            x = lerp(0.095, 0.268, t) * lado
            y = lerp(0.512, 0.405, t) + 0.026 + 0.020 * math.sin(math.pi * t)
            z = lerp(-0.072, 0.072, s) * (1.0 - 0.30 * t)
            return (x, y, z)
        ob_ = folha("ombreira", omb, 3, 5, R("casaco2"))
        solidify(ob_, 0.028); bevel(ob_, 0.006); aplicar(ob_)
        add("corpo", ob_, 0.009)
        bt = tubo("botao_o", [(0.122 * lado, 0.522, 0.0), (0.122 * lado, 0.544, 0.0)], [0.016, 0.016], [0.016, 0.016],
                  segs=8, linhas=[R("ouro")])
        add("corpo", bt, 0.006)

    # --- gola alta pontuda (forro vermelho por dentro)
    def gola(s, t, dr=0.0, k=1.0):
        th = math.radians(lerp(-150, 150, s))
        pico = math.exp(-((abs(th) - math.radians(118)) / math.radians(26)) ** 2)
        h = 0.060 + 0.150 * pico * k
        rxg = 0.106 + dr + 0.030 * t ** 1.6 * (0.4 + pico)
        rzg = 0.090 + dr + 0.030 * t ** 1.6 * (0.4 + pico)
        return (rxg * math.sin(th), 0.452 + t * h, 0.004 - rzg * math.cos(th))
    g = folha("gola", gola, 30, 3, R("casaco2"))
    solidify(g, 0.014); bevel(g, 0.0035); aplicar(g)
    add("corpo", g, 0.010)
    gf = folha("gola_forro", lambda s, t: gola(s, t, -0.015, 0.93), 30, 3, R("forro"))
    solidify(gf, 0.004); aplicar(gf)
    add("corpo", gf, 0.0)

    # --- camisa, colarinho, lapelas, gravata
    def sobre(x, y, folga, extra=0.0):
        p, n = projetar(bvh_corpo, x, y, folga)
        return (p.x, p.y, p.z + extra)

    camisa = folha("camisa", lambda s, t: sobre(lerp(-1, 1, s) * lerp(0.052, 0.012, t), lerp(0.538, 0.31, t), 0.006),
                   4, 10, R("camisa"))
    solidify(camisa, 0.006); aplicar(camisa)
    add("corpo", camisa, 0.007)

    for lado in (1, -1):
        def col(s, t, lado=lado):
            ax, ay = 0.012 * lado, 0.528
            bx, by = 0.066 * lado, 0.497
            cx, cy2 = 0.016 * lado, 0.478
            x = lerp(lerp(ax, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh_corpo, x, y, 0.014)
            return (p.x, p.y, p.z + 0.012 * s * (1 - t))
        c = folha("colarinho", col, 4, 3, R("camisa"))
        solidify(c, 0.006); aplicar(c)
        add("corpo", c, 0.007)

        def lap(s, t, lado=lado):
            ax, ay = 0.040 * lado, 0.534
            bx, by = 0.196 * lado, 0.492
            cx, cy2 = 0.012 * lado, 0.285
            x = lerp(lerp(ax, bx, s), cx, t)
            y = lerp(lerp(ay, by, s), cy2, t)
            p, n = projetar(bvh_corpo, x, y, 0.012)
            lev = 0.046 * (s ** 2) * (1 - t * 0.6)
            return (p.x + 0.004 * lado * s, p.y + 0.006 * s, p.z + lev)
        l = folha("lapela", lap, 6, 8, R("casaco2"))
        solidify(l, 0.016); bevel(l, 0.004); aplicar(l)
        add("corpo", l, 0.010)

    def grav(s, t):
        y = lerp(0.512, 0.330, t)
        if t < 0.12:
            w = lerp(0.014, 0.011, t / 0.12)
        elif t < 0.90:
            w = lerp(0.011, 0.030, (t - 0.12) / 0.78)
        else:
            w = lerp(0.030, 0.0, (t - 0.90) / 0.10)
        x = lerp(-1, 1, s) * w
        p, n = projetar(bvh_corpo, x, y, 0.016)
        return (p.x, p.y, p.z + (0.006 if t < 0.12 else 0))
    gr = folha("gravata", grav, 2, 14, R("gravata"))
    solidify(gr, 0.008); bevel(gr, 0.0025); aplicar(gr)
    add("corpo", gr, 0.007)

    # --- traspasse, botões dourados (2 colunas x 3), cinto com fivela
    lin = folha("linha", lambda s, t: sobre(lerp(-0.004, 0.004, s), lerp(0.285, 0.110, t), 0.003), 1, 10, R("linha"))
    solidify(lin, 0.003); aplicar(lin)
    add("corpo", lin, 0.0)
    for x in (-0.072, 0.072):
        for y in (0.205, 0.152, 0.110):
            p, n = projetar(bvh_corpo, x * lerp(1.0, 1.10, (0.205 - y) / 0.1), y, 0.0)
            cam = [p - n * 0.004, p + n * 0.008, p + n * 0.013]
            b = tubo("botao", [tuple(q) for q in cam], [0.021, 0.021, 0.012], [0.021, 0.021, 0.012], segs=8,
                     linhas=[R("ouro")] * 2)
            subdiv(b, 1); aplicar(b)
            add("corpo", b, 0.006)

    yb = 0.262
    rxb = interp(CY, CRX, yb) + 0.010
    rzb = interp(CY, CRZ, yb) + 0.010
    zb = interp(CY, CZO, yb)
    cinto = tubo("cinto", [(0, y, zb) for y in (yb - 0.026, yb - 0.010, yb + 0.010, yb + 0.026)],
                 [rxb - 0.004, rxb, rxb, rxb - 0.004], [rzb - 0.004, rzb, rzb, rzb - 0.004], segs=28,
                 linhas=[R("couro")] * 3, tampa0=False, tampa1=False)
    bevel(cinto, 0.004); aplicar(cinto)
    add("corpo", cinto, 0.007)
    pf, nf = projetar(bvh_de(cinto), 0.0, yb, 0.0)
    fiv = tubo("fivela", [tuple(pf - nf * 0.004), tuple(pf + nf * 0.016)], [0.040, 0.040], [0.031, 0.031], segs=4,
               linhas=[R("ouro")])
    bevel(fiv, 0.006, seg=2); aplicar(fiv)
    add("corpo", fiv, 0.007)

    # --- bicos: separação por cor/valor (base escura, bico vermelho-alaranjado, mandíbula mais escura)
    c, dz, k, w = 0.805, 0.085, 1.12, 0.92
    zr = [0.085, 0.140, 0.205, 0.270, 0.325, 0.360, 0.395, 0.425]
    ry = [-0.072, -0.072, -0.078, -0.090, -0.106, -0.116, -0.128, -0.150]
    wx = [0.078, 0.104, 0.114, 0.108, 0.086, 0.056, 0.030, 0.008]
    tz = [0.040, 0.040, 0.034, 0.028, 0.022, 0.012, 0.009, 0.004]
    bs = tubo("bico_cima", [(0, c + y, dz + (z - 0.085) * k) for y, z in zip(ry, zr)], [a * w for a in wx], tz,
              segs=12, linhas=[R("bico"), R("bico_base"), R("bico"), R("bico"), R("bico"), R("bico"),
                               R("bico_base")])
    subdiv(bs, 1); aplicar(bs)
    pato_boca.pintar_teto(bs, R("boca"))
    add("corpo", bs, 0.013)

    def add_m(grupo, ob, t, **kw):
        if ob.name.startswith("mandibula"):       # raiz da mandíbula escura (mesma faixa do bico de cima)
            for pl in ob.data.polygons:
                if G(pl.center).z < dz + (0.100 - 0.085) * k and pl.material_index != R("boca"):
                    pl.material_index = R("bico_base")
        return add(grupo, ob, t, **kw)

    piv = pato_boca.construir(c, dz, k, w, add_m, lambda n: ROW["bico2" if n == "laranja" else n])
    PIV[:] = list(piv)

    # --- pernas e pés com garras
    for lado in (1, -1):
        x = 0.088 * lado
        pe = tubo("pe", [(x, 0.020, z) for z in (-0.020, 0.040, 0.100, 0.150, 0.195, 0.232)],
                  [0.032, 0.054, 0.064, 0.062, 0.046, 0.010], [0.017, 0.019, 0.019, 0.016, 0.012, 0.005],
                  segs=10, linhas=[R("bico")] * 5)
        subdiv(pe, 1); aplicar(pe)
        add("corpo", pe, 0.010)
        perna = tubo("perna", [(x, 0.030, 0.045), (x, 0.100, 0.045), (x, 0.130, 0.045)],
                     [0.022] * 3, [0.022] * 3, segs=10, linhas=[R("bico")] * 2)
        subdiv(perna, 1); aplicar(perna)
        add("corpo", perna, 0.008)
        for dx in (-0.040, 0.0, 0.040):
            gz = tubo("garra", [(x + dx * 1.0, 0.024, 0.205), (x + dx * 1.35, 0.021, 0.250),
                                (x + dx * 1.55, 0.012, 0.290)], [0.014, 0.010, 0.002], [0.014, 0.010, 0.002],
                      segs=6, linhas=[R("bico_base")] * 2)
            add("corpo", gz, 0.006)

    # --- cauda: três penas pontudas saindo atrás do casaco
    polis, lins = [], []
    base = (0.0, 0.215, -0.150)
    for ang, comp, alt in ((0.0, 0.200, 0.115), (0.45, 0.165, 0.080), (-0.45, 0.165, 0.080)):
        dx = math.sin(ang)
        tip = (dx * comp, base[1] + alt, base[2] - 0.20 - (comp - 0.165) * 0.4)
        mid_a = (dx * comp * 0.45 + 0.030, base[1] + alt * 0.30 + 0.010, base[2] - 0.11)
        mid_b = (dx * comp * 0.45 - 0.030, base[1] + alt * 0.30 + 0.010, base[2] - 0.11)
        polis.append([base, mid_a, tip, mid_b]); lins.append(R("branco"))
    cauda = poligonos("cauda", polis, lins)
    solidify(cauda, 0.014); bevel(cauda, 0.003); aplicar(cauda)
    add("corpo", cauda, 0.009)

    # --- fedora: copa afunilada com vinco, faixa vermelha e aba dobrada (frente baixa, pontuda)
    hy = [y + DH for y in (0.775, 0.802, 0.808, 0.842, 0.850, 0.925, 0.975, 1.012, 1.028)]
    hrx = [r_ * HS for r_ in (0.136, 0.138, 0.1435, 0.1435, 0.136, 0.116, 0.096, 0.070, 0.042)]
    hrz = [r_ * HS for r_ in (0.144, 0.146, 0.1515, 0.1515, 0.144, 0.130, 0.112, 0.086, 0.052)]
    copa = tubo("copa", [(0, y, 0.022) for y in hy], hrx, hrz, segs=16,
                linhas=[R("chapeu"), R("faixa"), R("faixa"), R("chapeu"), R("chapeu"), R("chapeu"), R("chapeu"),
                        R("chapeu")])
    for v in copa.data.vertices:
        p = G(v.co)
        if p.y > 0.90 + DH:
            u = (p.y - 0.90 - DH) / 0.10
            p.z -= 0.040 * math.exp(-(p.x / 0.045) ** 2) * u            # vinco longitudinal
            if p.z > 0.022:
                p.x *= 1.0 - 0.30 * min(1.0, u)                         # beliscões frontais
        v.co = V(p)
    subdiv(copa, 1); aplicar(copa)
    chap = [copa]
    add("chapeu", copa, 0.012)

    def aba(s, t):
        a = 2 * math.pi * s
        fr = max(0.0, math.cos(a)) ** 5
        r = lerp(0.128, 1.0, t) * (1.0 + 0.16 * fr)
        x, z = 0.215 * HS * r * math.sin(a), 0.205 * HS * r * math.cos(a)
        y = (0.800 + DH + 0.034 * (x / 0.215 / HS) ** 2 * t - 0.007 * max(0.0, z / 0.205 / HS) * r * r
             + 0.024 * max(0.0, -z / 0.205 / HS) * r * r)
        return (x, y, z + 0.022)
    ab = folha("aba", aba, 24, 3, R("aba"))
    bm = bmesh.new(); bm.from_mesh(ab.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(ab.data); bm.free()
    solidify(ab, 0.016); bevel(ab, 0.005); aplicar(ab)
    add("chapeu", ab, 0.012)
    chap.append(ab)

    def pena(s, t):
        cx = 0.150 * HS + 0.025 * t
        cy = 0.842 + DH + 0.135 * t - 0.03 * t * t
        cz = lerp(0.000, -0.150, t ** 1.2)
        w = 0.040 * math.sin(math.pi * min(1.0, t * 1.15 + 0.08)) ** 0.7 * (1 - 0.25 * t)
        return (cx + (s - 0.5) * w * 0.5, cy + (s - 0.5) * w * 0.8, cz)
    pn = folha("pena", pena, 3, 8, R("faixa"))
    solidify(pn, 0.008); aplicar(pn)
    add("chapeu", pn, 0.007)
    chap.append(pn)
    for o in chap:                         # chapéu levemente caído para a frente e torto
        girar(o, (0, 0.80 + DH, 0.0), (1, 0, 0), math.radians(2.5))
        girar(o, (0, 0.80 + DH, 0.0), (0, 0, 1), math.radians(-5))
        mapear(o, lambda p: p + Vector((0, 0.036, 0)))

    # --- faca de cozinha atravessada no bico (lâmina clara para -X, cabo para +X)
    fy, fz = 0.727, 0.235
    Pf = lambda x, y: (x, fy + y, fz)
    lam = poligonos("lamina", [
        [Pf(0.045, 0.022), Pf(-0.30, 0.024), Pf(-0.405, 0.010), Pf(-0.445, -0.004), Pf(0.045, -0.002)],
        [Pf(0.045, -0.002), Pf(-0.445, -0.004), Pf(-0.360, -0.017), Pf(-0.18, -0.027), Pf(0.045, -0.028)],
    ], [R("lamina"), R("lamina2")])
    solidify(lam, 0.011); bevel(lam, 0.0012); aplicar(lam)
    add("faca", lam, 0.006)
    cabo = tubo("cabo", [(x, fy, fz) for x in (0.030, 0.050, 0.060, 0.120, 0.210, 0.262, 0.274)],
                [0.020, 0.020, 0.0175, 0.0185, 0.021, 0.019, 0.010], [0.015, 0.015, 0.0125, 0.0145, 0.0165, 0.0145, 0.008],
                segs=8, linhas=[R("prata"), R("prata"), R("cabo"), R("cabo"), R("cabo"), R("prata")],
                ref=(0, 0, 1))
    subdiv(cabo, 1); aplicar(cabo)
    add("faca", cabo, 0.008)
    for x in (0.130, 0.195):
        rb = tubo("rebite", [(x, fy + 0.012, fz), (x, fy + 0.024, fz)], [0.0065, 0.0065], [0.0065, 0.0065], segs=6,
                  linhas=[R("prata")])
        add("faca", rb, 0.0)

    # --- inclinação para a frente (tudo junto) e pivô da mandíbula
    for g_ in partes.values():
        for ob, _ in g_:
            mapear(ob, inclinar)
    PIV[:] = list(inclinar(Vector(PIV)))
    return partes, bvh_de(cab)


def olhos(bvh_cab):
    """Olhos: íris dourada estreita e inclinada + pupila + brilho; sobrancelha pesada fica no corpo (devolvida à parte)."""
    saida = []
    sobrs = []
    for nome, lado in (("olho_e", 1), ("olho_d", -1)):
        ex, ey = 0.100, 0.748 + DH - 0.072   # já no espaço do pescoço encurtado
        p, n = projetar(bvh_cab, ex * lado, ey, 0.0)
        n = n.normalized()
        tilt = lado * math.radians(-13)      # canto interno mais baixo (olhar fechado)
        centro = p - n * 0.001
        ir = esfera(nome + "_i", centro, (0.0470, 0.0330, 0.0130), "iris", n=n, rot=tilt, seg=16, an=10)
        xa = Vector((0, 1, 0)).cross(n).normalized()
        ya = n.cross(xa).normalized()
        R2 = Matrix.Rotation(tilt, 3, n)
        xa, ya = R2 @ xa, R2 @ ya
        pu = esfera(nome + "_p", centro + n * 0.0055 + xa * (-0.004 * lado), (0.0140, 0.0300, 0.0100), "preto", n=n,
                    rot=tilt, seg=10, an=8)
        gl = esfera(nome + "_g", centro + n * 0.0110 + xa * (0.014 * lado) + ya * (-0.001), (0.0115, 0.0095, 0.0050),
                    "olho_b", n=n, rot=tilt, seg=8, an=6)
        P.uv_toon(ir, True); P.uv_toon(pu, True); P.uv_toon(gl, True)
        ob = juntar(nome, [ir, pu, gl])
        saida.append((ob, centro))

        # sobrancelha / pálpebra pesada: cunha escura, canto interno baixo, canto externo alto
        def sob(s, t, lado=lado, ex=ex, ey=ey):
            xi, xo = ex - 0.058, ex + 0.052
            xx = lerp(xi, xo, s)
            yb = lerp(ey + 0.008, ey + 0.034, s)
            yt = lerp(ey + 0.044, ey + 0.072, s) + 0.004 * math.sin(math.pi * s)
            y = lerp(yb, yt, t)
            pp, nn = projetar(bvh_cab, xx * lado, y, 0.007)
            return (pp.x, pp.y, pp.z)
        sb = folha("sobr", sob, 6, 2, R("sobr"))
        solidify(sb, 0.010); bevel(sb, 0.0025); aplicar(sb)
        sobrs.append(sb)
    return saida, sobrs


def normalizar_e_montar(partes, bvh_cab, saida_glb, verbose=False):
    olhos_l, sobrs = olhos(bvh_cab)
    for sb in sobrs:
        P.uv_toon(sb, False)
        partes["corpo"].append((sb, 0.007))
    contornos = {g: [casco(ob, t, f"h{g}{i}", 0.22) for i, (ob, t) in enumerate(l) if t > 0] for g, l in partes.items()}
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    todos = [ob for g in partes.values() for ob, _ in g] + [h for hs in contornos.values() for h in hs]
    for ob in todos:
        for v in ob.data.vertices:
            p = G(v.co)
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    esc = 1.0 / (mx.y - mn.y)
    off = Vector((0.0, -mn.y, -0.5 * (mn.z + mx.z) * 0.0))
    if verbose:
        print("bbox", tuple(mn), tuple(mx), "escala", esc)
        tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
        for g, l in partes.items():
            for ob, t in l:
                print("  parte", g, ob.name, tri(ob))
        for g, hs in contornos.items():
            print("  contorno", g, sum(tri(h) for h in hs))

    def xf(ob):
        for v in ob.data.vertices:
            v.co = V((G(v.co) + off) * esc)
    for ob in todos + [o for o, _ in olhos_l]:
        xf(ob)
    nos = {}
    nos["pato_corpo"] = juntar("pato_corpo", [o for o, _ in partes["corpo"]])
    for g, nm in (("chapeu", "chapeu"), ("faca", "faca"), ("mand", "mandibula")):
        nos[nm] = juntar(nm, [o for o, _ in partes[g]])
        nos["contorno_" + nm] = juntar("contorno_" + nm, contornos[g])
    nos["contorno_corpo"] = juntar("contorno_corpo", contornos["corpo"])
    for nm, ob in nos.items():            # o juntar() cria antes de apagar as peças: tira sufixos .001
        ob.name = nm
        ob.data.name = nm
    pv = V((Vector(PIV) + off) * esc)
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

    tex = pathlib.Path(tempfile.gettempdir()) / "psicopato_v2_rampa.png"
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


def gerar_glb(saida, verbose=False):
    """Gera o glb estático (nó do corpo já chamado pato_corpo). P.NLIN precisa ser 32."""
    P.NLIN = NL
    partes, bvh_cab = construir(verbose)
    normalizar_e_montar(partes, bvh_cab, pathlib.Path(saida), verbose)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    pathlib.Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    gerar_glb(a.saida, a.verbose)
    r = P.verificar(a.saida)
    print(r["tris"], "tris", r["kb"], "KB", r["bbox_min"], r["bbox_max"])


if __name__ == "__main__":
    main()
