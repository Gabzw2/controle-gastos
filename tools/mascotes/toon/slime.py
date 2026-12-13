#!/usr/bin/env python3
"""Slime (gota de RPG, base larga, sem membros) em 3D toon, 5 skins, por script (Blender como módulo `bpy`).

Uso:  /tmp/bvenv/bin/python slime.py -o DIR [--skin ID] [-v]     ->  DIR/slime_<skin>.glb

Mesma técnica do Psicopato (veja LEIAME.md): tubos com anéis + subdivisão, cel shading baked em UV (rampa
`slime_rampa.png`, NEAREST), contorno por inverted hull, materiais Background (KHR_materials_unlit).

Nós por skin: slime_corpo (gota), slime_topo (a ponta, para o esqueleto corpo+topo), acessórios agrupados por quem
os carrega (cabeça: coroa/moeda_topo/suor; corpo: capa/moedas_corpo/brilhos), olho_e (+X) / olho_d com origem no
centro (piscar = escalar Y) e contorno_<nó> por grupo.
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
ORIGENS = {}  # origem (glTF) de objetos que giram/escalam no pivô: 'boca'

# ---------------------------------------------------------------- paleta (linha = material da rampa)
# (base, sombra, sombra_funda, brilho)
PALETA = {
    "verde":    ("6FDC6A", "45B857", "2C8C4C", "C2FAB0"),
    "azul":     ("5DAEF5", "3C85D6", "2A5CAB", "B4E0FF"),
    "roxo":     ("A56FE6", "7B4BBD", "55338F", "D8B4FF"),
    "metal":    ("B9C6DA", "7A8CAC", "47567A", "FFFFFF"),
    "amarelo":  ("FFD84F", "F0AC2C", "BC7420", "FFF3A8"),
    "preto":    ("17141C", "17141C", "17141C", None),
    "boca":     ("45151F", "45151F", "45151F", None),
    "lingua":   ("FF7C95", "E25872", "B33C57", None),
    "rosa":     ("FF8FA8", "EE6C8C", "CC4F72", None),
    "branco":   ("FFFFFF", "DDE6F6", "B7C5E2", None),
    "gel":      ("FFFFFF", "FFFFFF", "F2F8FF", None),
    "ouro":     ("FFD54A", "EBA51E", "B36A10", "FFF2A8"),
    "ouro2":    ("F0B02A", "D08A14", "9A5A0C", "FFDB70"),
    "capa":     ("E0414A", "A82836", "701A29", "FF8A8F"),
    "arminho":  ("FFFFFF", "DAE2F2", "B1BEDC", None),
    "gema_r":   ("F0435A", "B71F3A", "7C1228", "FFA3B2"),
    "gema_a":   ("43B0FA", "2877CC", "194E8E", "B4E4FF"),
    "agua":     ("93DBFF", "5FB8F0", "3E8FCB", "E8F9FF"),
    "estrela":  ("FFFFFF", "FFFFFF", "DCE8FA", None),
    "ciano":    ("8EEBFF", "5EC4EA", "3C98C4", "F2FFFF"),
}
LINHAS = list(PALETA)
ROW = {n: i for i, n in enumerate(LINHAS)}
NLIN = 32
TEX_W, TEX_H = 256, 256
LINHA_PX = TEX_H // NLIN  # 8 px por linha
CORTES = (112, 160, 240)
LUZ = Vector((-0.30, 0.80, 0.50)).normalized()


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
                px[x, TEX_H - 1 - (r * LINHA_PX + y)] = cores[faixa]
    img.save(caminho)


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
    """Grade com pontos fn(s,t)->glTF. `linha` = int ou função (s,t) -> linha (no centro da face)."""
    bm = bmesh.new()
    g = [[bm.verts.new(V(fn(i / nu, j / nv))) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            try:
                f = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
                f.material_index = linha((i + .5) / nu, (j + .5) / nv) if callable(linha) else linha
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


def esfera(nome, c, r3, linha, segs=14, aneis=9):
    """Elipsoide centrado em c (glTF) com semi-eixos r3. Normais orientadas em escala unitária."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=aneis, radius=1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for v in bm.verts:
        u = G(v.co)
        v.co = V((c[0] + u.x * r3[0], c[1] + u.y * r3[1], c[2] + u.z * r3[2]))
    for f in bm.faces:
        f.material_index = linha
    return objeto(nome, bm)


def toro(nome, c, Rx, Rz, r, linha, na=30, nb=10, rz_fator=1.0):
    """Toro horizontal (anel) centrado em c, raio maior elíptico (Rx,Rz), raio do tubo r."""
    bm = bmesh.new()
    g = []
    for i in range(na):
        a = 2 * math.pi * i / na
        linha_v = []
        for j in range(nb):
            b = 2 * math.pi * j / nb
            rr = 1 + r * math.cos(b) / Rx
            p = (c[0] + Rx * rr * math.sin(a), c[1] + r * rz_fator * math.sin(b),
                 c[2] + Rz * (1 + r * math.cos(b) / Rz) * math.cos(a))
            linha_v.append(bm.verts.new(V(p)))
        g.append(linha_v)
    for i in range(na):
        for j in range(nb):
            f = bm.faces.new((g[i][j], g[(i + 1) % na][j], g[(i + 1) % na][(j + 1) % nb], g[i][(j + 1) % nb]))
            f.material_index = linha
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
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
    """Projeta (x,y) para a frente da superfície (raio de +z para -z, glTF). Devolve (ponto, normal)."""
    hit = bvh.ray_cast(V((x, y, 2.0)), Vector((0, 1, 0)))
    if hit[0] is None:
        return Vector((x, y, 0.0)), Vector((0, 0, 1))
    n = G(hit[1])
    return G(hit[0]) + n * folga, n


def sobre_ang(bvh, y, ang_deg, folga=0.0):
    """Ponto da superfície na altura y e ângulo (0 = frente, + = lado +X), raio de fora para o eixo."""
    a = math.radians(ang_deg)
    o = V((2.0 * math.sin(a), y, 2.0 * math.cos(a)))
    d = V((0, y, 0)) - o
    hit = bvh.ray_cast(o, d.normalized())
    if hit[0] is None:
        return Vector((0, y, 0)), Vector((0, 0, 1))
    n = G(hit[1])
    return G(hit[0]) + n * folga, n


def base_local(n, up=(0, 1, 0)):
    z = Vector(n).normalized()
    x = Vector(up).cross(z)
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x).normalized()
    return x, y, z


def orientar(ob, pos, n, up=(0, 1, 0), roll=0.0):
    """Leva a peça modelada em local (x,y,z=frente) com origem na origem para pos, com z = normal."""
    x, y, z = base_local(n, up)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    x, y = x * c + y * s, y * c - x * s
    for v in ob.data.vertices:
        p = G(v.co)
        v.co = V(Vector(pos) + x * p.x + y * p.y + z * p.z)
    return ob


def mover(ob, rx=0.0, ry=0.0, rz=0.0, t=(0, 0, 0), pivo=(0, 0, 0)):
    """Rotaciona (graus, eixos glTF x,y,z nessa ordem de aplicação: z, x, y) em torno de pivo e translada."""
    M = Matrix.Rotation(math.radians(ry), 3, 'Y') @ Matrix.Rotation(math.radians(rx), 3, 'X') @ \
        Matrix.Rotation(math.radians(rz), 3, 'Z')
    pv = Vector(pivo)
    for v in ob.data.vertices:
        p = G(v.co)
        v.co = V(pv + M @ (p - pv) + Vector(t))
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
            ndl = n.dot(L) + (vies(G(l.vert.co)) if vies else 0.0)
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
    for o in obs:
        o.name = "_tmp"
    bm = bmesh.new()
    for o in obs:
        bm.from_mesh(o.data)
    ob = objeto(nome, bm)
    for o in obs:
        bpy.data.objects.remove(o)
    return ob


# ---------------------------------------------------------------- decalques projetados no corpo
def fita(nome, curva, larg, nu, linha, bvh, folga=0.004, esp=0.004):
    """Faixa de largura `larg(s)` ao longo de curva(s)->(x,y), projetada sobre o corpo."""
    def fn(s, t):
        x, y = curva(s)
        x2, y2 = curva(min(1.0, s + 1e-3)); x1, y1 = curva(max(0.0, s - 1e-3))
        tx, ty = x2 - x1, y2 - y1
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L, tx / L
        w = larg(s)
        p, _ = projetar(bvh, x + nx * (t - 0.5) * w, y + ny * (t - 0.5) * w, folga)
        return (p.x, p.y, p.z)
    ob = folha(nome, fn, nu, 2, linha)
    solidify(ob, esp); aplicar(ob)
    return ob


def preencher(nome, x0, x1, topo, base, nu, nv, linha, bvh, folga=0.004, esp=0.004):
    """Região entre y=topo(x) e y=base(x), x em [x0,x1]."""
    def fn(s, t):
        x = lerp(x0, x1, s)
        p, _ = projetar(bvh, x, lerp(topo(x), base(x), t), folga)
        return (p.x, p.y, p.z)
    ob = folha(nome, fn, nu, nv, linha)
    solidify(ob, esp); aplicar(ob)
    return ob


def elipse(nome, cx, cy, rx, ry, linha, bvh, folga=0.004, esp=0.004, ang=0.0, nu=16, nv=3):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def fn(s, t):
        a = 2 * math.pi * s
        dx, dy = rx * t * math.cos(a), ry * t * math.sin(a)
        p, _ = projetar(bvh, cx + dx * ca - dy * sa, cy + dx * sa + dy * ca, folga)
        return (p.x, p.y, p.z)
    ob = folha(nome, fn, nu, nv, linha)
    solidify(ob, esp); aplicar(ob)
    return ob


def uv_chapado(ob, u=0.78):
    """Cor chapada (sem faixas de sombra): olhos."""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (u, (f.material_index + 0.5) / NLIN)
    bm.to_mesh(me); bm.free()


def olho_obj(nome, p, n, S, cut, highs, iris="ouro", giro=0.0):
    """Olho de RPG: aro escuro + íris colorida + pupila em fenda + 2 brilhos (linhas da rampa, cor chapada)."""
    x, y, z = base_local(n)
    M = Matrix(((x.x, y.x, z.x), (x.y, y.y, z.y), (x.z, y.z, z.z)))
    M = M @ Matrix.Rotation(giro, 3, "Z")
    centro = p - z * 0.002
    bm = bmesh.new()

    def camada(kx, ky, kz, dz, dy, row, seg=18, an=12):
        b2 = bmesh.new()
        bmesh.ops.create_uvsphere(b2, u_segments=seg, v_segments=an, radius=1.0)
        bmesh.ops.recalc_face_normals(b2, faces=b2.faces)
        mp = {}
        for v in b2.verts:
            u = G(v.co)
            u = Vector((u.x * S[0] * kx, u.y * S[1] * ky + dy * S[1], u.z * S[2] * kz + dz))
            if cut is not None:
                u.y = min(u.y, cut * S[1])
            mp[v] = bm.verts.new(V(centro + M @ u))
        for f in b2.faces:
            try:
                ff = bm.faces.new([mp[v] for v in f.verts]); ff.material_index = row
            except ValueError:
                pass
        b2.free()
    camada(1.0, 1.0, 1.0, 0.0, 0.0, ROW["preto"])
    camada(0.80, 0.84, 1.0, 0.0045, -0.02, ROW[iris])
    camada(0.36, 0.66, 1.0, 0.0085, -0.02, ROW["preto"], 12, 8)
    for (hx, hy, r) in highs:
        if cut is not None and hy * S[1] > cut * S[1]:
            continue
        zz = S[2] * math.sqrt(max(0.08, 1 - hx * hx - hy * hy)) * 0.98 + 0.010
        loc = Vector((hx * S[0], hy * S[1], zz))
        b2 = bmesh.new()
        bmesh.ops.create_uvsphere(b2, u_segments=8, v_segments=6, radius=1.0)
        bmesh.ops.recalc_face_normals(b2, faces=b2.faces)
        mp = {}
        for v in b2.verts:
            u = G(v.co)
            q = loc + Vector((u.x * r * S[0], u.y * r * S[0], u.z * r * S[0] * 0.55))
            mp[v] = bm.verts.new(V(centro + M @ q))
        for f in b2.faces:
            ff = bm.faces.new([mp[v] for v in f.verts]); ff.material_index = ROW["branco"]
        b2.free()
    ob = objeto(nome, bm)
    uv_chapado(ob)
    return ob, centro


# ---------------------------------------------------------------- perfis do corpo
def perfil_corpo(cfg):
    """Anéis (y, rx) da gota: bainha larga na base, domo cheio (superelipse), topo estreito."""
    w, h = cfg.get("larg", 1.0), cfg.get("alt", 1.0)
    topo = cfg.get("topo_redondo", 0.0)
    ytopo, R = 0.76, 0.445
    ys = [0.000, 0.016, 0.040, 0.075, 0.115]
    rx = [0.385, 0.468, 0.500, 0.480, 0.448]
    for t in (0.14, 0.28, 0.42, 0.56, 0.68, 0.78, 0.86, 0.93, 0.975):
        y = 0.115 + t * (ytopo - 0.115)
        r = R * (1 - t ** cfg.get('expo', 2.0)) ** 0.5
        ys.append(y)
        rx.append(r * (1 + topo * max(0.0, t - 0.6)))
    return [y * h for y in ys], [r * w for r in rx]


def raio_em(ys, rs, y):
    for i in range(len(ys) - 1):
        if ys[i] <= y <= ys[i + 1]:
            return lerp(rs[i], rs[i + 1], (y - ys[i]) / (ys[i + 1] - ys[i]))
    return rs[-1] if y > ys[-1] else rs[0]


def y_do_raio(ys, rs, r):
    """Altura (descendo do topo) em que o corpo tem raio r."""
    for i in range(len(ys) - 1, 0, -1):
        if rs[i - 1] >= r >= rs[i]:
            return lerp(ys[i], ys[i - 1], (r - rs[i]) / max(1e-6, rs[i - 1] - rs[i]))
    return ys[-1]


def caminho_ponta(cfg, y0):
    """Ponta do topo como arco: (ang graus = quanto curva para +X, atrás = curva para -Z)."""
    n = 9
    L = cfg["ponta_alt"]
    ang, atras = cfg.get("ponta_ang", 30), cfg.get("ponta_atras", 0)
    pos = Vector((0, y0, 0))
    pts = [tuple(pos)]
    for k in range(1, n):
        t = k / (n - 1)
        a = math.radians(ang) * t ** 1.4
        b = math.radians(atras) * t ** 1.4
        passo = L / (n - 1)
        pos = pos + Vector((math.sin(a) * passo, math.cos(a) * math.cos(b) * passo, -math.sin(b) * passo))
        pts.append(tuple(pos))
    return pts


# ---------------------------------------------------------------- skins
SKINS = {
    "classico": dict(cor="verde", ponta_alt=0.38, ponta_ang=42, ponta_atras=0, ponta_r=0.17),
    "azul":     dict(cor="azul", ponta_alt=0.31, ponta_ang=105, ponta_atras=0, alt=0.97),
    "rei":      dict(cor="roxo", ponta_alt=0.17, ponta_ang=10, ponta_atras=40, larg=1.04, expo=3.4, alt=0.94,
                     ponta_r=0.12),
    "metal":    dict(cor="metal", ponta_alt=0.48, ponta_ang=24, ponta_atras=0, larg=0.97, alt=1.02),
    "moedas":   dict(cor="amarelo", ponta_alt=0.16, ponta_ang=20, ponta_atras=55, larg=1.02, expo=2.7, alt=0.96,
                     ponta_r=0.12),
}


def construir(skin, verbose=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cfg = SKINS[skin]
    cor = ROW[cfg["cor"]]
    partes = {}  # nó -> [(obj, espessura_contorno)]
    olhos = []

    def add(grupo, ob, t, plano=False, vies=None):
        uv_toon(ob, plano, vies=vies)
        partes.setdefault(grupo, []).append((ob, t))
        return ob

    vies_corpo = None
    if skin == "metal":
        # reflexo de horizonte: parte de baixo escura, faixa clara acima (aspecto cromado em 3 faixas)
        def vies_corpo(y):
            if y < 0.22: return -0.75
            if y < 0.33: return -0.38
            if y > 0.80: return 0.30
            return 0.16 if 0.52 < y < 0.66 else 0.0

    # --- corpo (gota)
    ys, rs = perfil_corpo(cfg)
    rzf = 0.92
    corpo = tubo("corpo", [(0, y, 0) for y in ys], rs, [r * rzf for r in rs], segs=30, linhas=[cor] * (len(ys) - 1))
    subdiv(corpo, 1); aplicar(corpo)
    add("slime_corpo", corpo, 0.013, vies=vies_corpo)
    bvh = bvh_de(corpo)
    ytopo = ys[-1]

    # --- topo (ponta): peça separada que emerge do domo
    y0 = ytopo - 0.075
    cam = caminho_ponta(cfg, y0)
    npt = len(cam)
    r_base = cfg.get('ponta_r', 0.16)
    rpt = []
    for k in range(npt):
        t = k / (npt - 1)
        rpt.append(max(0.004, r_base * (1 - t) ** 1.45))
    ponta = tubo("topo", cam, rpt, [r * 0.95 for r in rpt], segs=14, linhas=[cor] * (npt - 1), tampa0=False)
    subdiv(ponta, 1); aplicar(ponta)
    add("slime_topo", ponta, 0.011, vies=vies_corpo)
    topo_pos = Vector(cam[-1])

    # --- rosto (olhos grandes e afastados = mais carisma; legíveis em tamanho de celular)
    E = dict(ex=0.172, ey=0.392, S=(0.078, 0.098, 0.028), cut=None)
    rosto = {
        "classico": dict(),
        "azul": dict(ex=0.166, ey=0.372, S=(0.076, 0.098, 0.028)),
        "rei": dict(ex=0.166, ey=0.386, S=(0.074, 0.092, 0.028), cut=0.60),
        "metal": dict(ex=0.176, ey=0.390, S=(0.080, 0.088, 0.028), cut=-0.02),
        "moedas": dict(ex=0.172, ey=0.396, S=(0.078, 0.100, 0.028)),
    }[skin]
    E.update(rosto)
    IRIS = {"classico": "ouro", "azul": "ciano", "rei": "ouro", "metal": "gema_r", "moedas": "gema_a"}
    highs_normal = [(-0.30, 0.42, 0.38), (0.32, -0.38, 0.20)]
    highs = {
        "classico": highs_normal,
        "azul": [(-0.30, 0.38, 0.44), (0.34, -0.40, 0.22), (-0.34, -0.30, 0.14)],
        "rei": highs_normal,
        "metal": [(-0.34, -0.55, 0.30), (0.38, -0.68, 0.16)],
        "moedas": [(-0.28, 0.42, 0.40), (0.32, -0.36, 0.20)],
    }[skin]
    # direção do olhar: desloca os brilhinhos junto com a pupila (azul olha para baixo/esquerda do corpo)
    for nome, lado in (("olho_e", 1), ("olho_d", -1)):
        p, n = projetar(bvh, E["ex"] * lado, E["ey"], 0.0)
        ob, centro = olho_obj(nome, p, n, E["S"], E["cut"], highs, IRIS[skin], 0.20 * lado)
        olhos.append((ob, centro))

    # bochechas
    if skin == "classico":
        for lado in (1, -1):
            add("slime_corpo", elipse("blush", 0.262 * lado, 0.300, 0.050, 0.030, ROW["rosa"], bvh, 0.004, 0.004), 0)
    if skin == "azul":
        for lado in (1, -1):
            add("slime_corpo", elipse("blush", 0.250 * lado, 0.300, 0.066, 0.040, ROW["rosa"], bvh, 0.004, 0.004), 0)
            for k in (-1, 0, 1):  # três tracinhos de vergonha
                x0 = (0.236 + 0.026 * k) * lado
                add("slime_corpo", fita("trac", lambda s, x0=x0, lado=lado: (x0 + 0.012 * s * lado, 0.318 - 0.036 * s),
                                        lambda s: 0.007, 4, ROW["capa"], bvh, 0.009, 0.003), 0)
    if skin == "moedas":
        for lado in (1, -1):
            add("slime_corpo", elipse("blush", 0.262 * lado, 0.300, 0.050, 0.030, ROW["rosa"], bvh, 0.004, 0.004), 0)
    if skin == "rei":
        for lado in (1, -1):
            add("slime_corpo", elipse("blush", 0.258 * lado, 0.305, 0.042, 0.026, ROW["rosa"], bvh, 0.004, 0.004), 0)

    # boca: objeto "boca" (aberta: cavidade escura + língua), origem no centro da linha da boca fechada; o app
    # escala Y de 0.05 (linha) a 1.0 (falando). Cantinhos fixos no corpo dão a expressão com a boca fechada.
    MB = {  # ym, w, a(cima), b(baixo), pt, pb, língua, cantinhos (dy_esq, dy_dir, comprimento)
        "classico": (0.292, 0.086, 0.010, 0.074, 1.0, 0.70, True, (0.020, 0.020, 0.022)),
        "azul":     (0.276, 0.050, 0.040, 0.044, 0.55, 0.55, False, (-0.016, -0.016, 0.016)),
        "rei":      (0.250, 0.062, 0.018, 0.066, 0.60, 0.60, True, (0.020, 0.020, 0.018)),
        "metal":    (0.280, 0.084, 0.012, 0.060, 0.90, 0.70, True, (0.006, 0.030, 0.022)),
        "moedas":   (0.292, 0.096, 0.012, 0.084, 1.0, 0.70, True, (0.020, 0.020, 0.024)),
    }[skin]
    ym, w, ma, mb, pt_, pb_, com_lingua, (c_e, c_d, c_l) = MB
    cima = lambda x: ym + ma * max(0.0, 1 - (x / w) ** 2) ** pt_
    baixo = lambda x: ym - mb * max(0.0, 1 - (x / w) ** 2) ** pb_
    bo = preencher("boca", -w, w, cima, baixo, 16, 6, ROW["boca"], bvh, 0.006, 0.004)
    uv_toon(bo)
    partes["boca"] = [(bo, 0.0042)]
    if com_lingua:
        wl = w * 0.62
        yb = lambda x: ym - mb * max(0.0, 1 - (x / w) ** 2) ** pb_ + 0.004
        lg = preencher("lingua", -wl, wl, lambda x: ym - mb * 0.60 * max(0.0, 1 - (x / wl) ** 2) ** 0.8,
                       yb, 12, 4, ROW["lingua"], bvh, 0.0105, 0.003)
        uv_toon(lg)
        partes["boca"].append((lg, 0))
    po, _ = projetar(bvh, 0.0, ym, 0.0)
    ORIGENS["boca"] = po
    # fio da boca fechada: linha preta de ponta a ponta (sorriso/preocupação); fica sob a "boca" aberta
    W = w + 0.012 + c_l * 0.3
    add("slime_corpo", fita("fio", lambda s: (lerp(-W, W, s), ym + (c_e * (1 - s) + c_d * s) * abs(2 * s - 1) ** 2),
                            lambda s: 0.0125 * (1 - 0.3 * abs(2 * s - 1)), 14, ROW["preto"], bvh, 0.004, 0.004), 0)
    if skin == "metal":
        add("slime_corpo", fita("covinha", lambda s: (0.118 + 0.010 * s, 0.296 + 0.022 * s),
                                lambda s: 0.010, 4, ROW["preto"], bvh, 0.005, 0.004), 0)

    # sobrancelhas
    ex, ey = E["ex"], E["ey"]
    if skin == "azul":  # preocupadas: pontas internas para cima
        for lado in (1, -1):
            add("slime_corpo", fita("sobr", lambda s, lado=lado: ((0.205 - 0.100 * s) * lado, ey + 0.118 + 0.040 * s),
                                    lambda s: 0.012 * (1 - 0.35 * s), 8, ROW["preto"], bvh, 0.005, 0.004), 0)
    if skin == "rei":  # arqueadas, imponentes
        for lado in (1, -1):
            add("slime_corpo", fita("sobr", lambda s, lado=lado: ((0.205 - 0.115 * s) * lado,
                                                                 ey + 0.112 + 0.030 * math.sin(s * math.pi * 0.9)),
                                    lambda s: 0.016 * (1 - 0.45 * s), 8, ROW["preto"], bvh, 0.005, 0.004), 0)
    if skin in ("classico", "moedas"):  # determinadas: pontas internas para baixo
        for lado in (1, -1):
            add("slime_corpo", fita("sobr", lambda s, lado=lado: ((0.232 - 0.140 * s) * lado, ey + 0.128 - 0.050 * s),
                                    lambda s: 0.019 * (1 - 0.25 * s), 8, ROW["preto"], bvh, 0.005, 0.004), 0)
    if skin == "metal":  # uma sobrancelha erguida, a outra relaxada; pálpebra marcada
        add("slime_corpo", fita("sobr", lambda s: ((0.205 - 0.100 * s), ey + 0.108 + 0.040 * math.sin(s * math.pi * 0.8)),
                                lambda s: 0.015, 8, ROW["preto"], bvh, 0.005, 0.004), 0)
        add("slime_corpo", fita("sobr", lambda s: (-(0.205 - 0.100 * s), ey + 0.092 - 0.006 * s),
                                lambda s: 0.015, 8, ROW["preto"], bvh, 0.005, 0.004), 0)

    # brilho de gelatina (decalques claros no alto à esquerda)
    brilho_cor = ROW["gel"]
    if skin == "metal":
        brilho_cor = ROW["estrela"]
    add("slime_corpo", fita("brilho", lambda s: (lerp(-0.110, -0.240, s ** 0.9), lerp(0.700, 0.565, s) - 0.02 * math.sin(s * 3)),
                            lambda s: 0.042 * math.sin(math.pi * (0.1 + 0.8 * s)) + 0.004, 12, brilho_cor, bvh, 0.005, 0.004), 0)
    add("slime_corpo", elipse("brilho2", -0.268, 0.540, 0.017, 0.017, brilho_cor, bvh, 0.005, 0.004, nu=10, nv=2), 0)

    # ---------------------------------------------------------------- acessórios por skin
    if skin == "azul":
        # gota de suor (cabeça)
        suor = tubo("suor", [(0, y, 0) for y in (0.0, 0.012, 0.040, 0.068, 0.092, 0.110, 0.122)],
                    [0.004, 0.034, 0.046, 0.040, 0.026, 0.011, 0.002], [0.003, 0.024, 0.032, 0.028, 0.018, 0.008, 0.002],
                    segs=12, linhas=[ROW["agua"]] * 6)
        subdiv(suor, 1); aplicar(suor)
        mover(suor, rz=-18, t=(0.330, 0.585, 0.200))
        add("suor", suor, 0.008)
        s2 = esfera("suor_br", (0.352, 0.592, 0.232), (0.010, 0.016, 0.006), ROW["gel"], 8, 6)
        add("suor", s2, 0)

    if skin == "rei":
        # coroa (cabeça): faixa dourada com pontas, bolinhas e gemas
        R = 0.168
        yc = y_do_raio(ys, rs, R * 0.97 * rzf + 0.004) - 0.006

        def coroa_fn(s, t):
            a = 2 * math.pi * s
            k = (s * 5) % 1.0
            tri = 1 - abs(2 * k - 1)  # 0..1..0 por ponta
            h = 0.058 + 0.115 * tri ** 1.1
            r = lerp(R * 0.95, R, t)
            return (r * math.sin(a), t * h, r * math.cos(a) * 0.96)
        cor_ = folha("coroa_f", coroa_fn, 60, 3, ROW["ouro"])
        solidify(cor_, 0.015); bevel(cor_, 0.004); aplicar(cor_)
        aro = toro("aro", (0, 0.004, 0), R * 0.98, R * 0.94, 0.012, ROW["ouro2"], 40, 8)
        itens = [cor_, aro]
        for i in range(5):
            a = 2 * math.pi * (i + 0.5) / 5
            px, pz = R * math.sin(a), R * math.cos(a) * 0.96
            itens.append(esfera("bola", (px, 0.178, pz), (0.021, 0.021, 0.021), ROW["gema_r"] if i % 2 == 0 else ROW["gema_a"], 10, 7))
        gem = esfera("gema", (0, 0.040, R * 0.96 + 0.006), (0.028, 0.028, 0.012), ROW["gema_r"], 10, 7)
        itens.append(gem)
        for ob in itens:
            uv_toon(ob)
        coroa = juntar("coroa", itens)
        mover(coroa, rx=-7)
        mover(coroa, t=(0.0, yc, 0.0))
        partes.setdefault("coroa", []).append((coroa, 0.010))

        # capa + gola de arminho (corpo)
        def capa_fn(s, t):
            th = math.radians(lerp(52, 308, s))
            y = lerp(0.560, 0.012, t)
            r = raio_em(ys, rs, min(y, ys[-1])) * 1.06 + 0.024 + 0.070 * t ** 2.2 + 0.008 * math.sin(7 * th) * t
            return (r * math.sin(th), y, r * rzf * math.cos(th))

        def capa_linha(s, t):
            if t > 0.94 or s < 0.030 or s > 0.970:
                return ROW["arminho"]
            return ROW["capa"]
        capa = folha("capa", capa_fn, 40, 12, capa_linha)
        solidify(capa, 0.016); bevel(capa, 0.004); aplicar(capa)
        uv_toon(capa)
        partes.setdefault("capa", []).append((capa, 0.011))
        rg = raio_em(ys, rs, 0.560)
        gola = toro("gola", (0, 0.556, 0.0), rg * 1.02 + 0.020, rg * rzf + 0.020, 0.040, ROW["arminho"], 32, 10, rz_fator=0.85)
        uv_toon(gola)
        partes["capa"].append((gola, 0.011))
        for i, (ang) in enumerate((-70, -40, 38, 72, 150, 205)):
            a = math.radians(ang)
            mancha = esfera("mancha", ((rg + 0.058) * math.sin(a), 0.556 + 0.020, (rg * rzf + 0.058) * math.cos(a)),
                            (0.011, 0.016, 0.011), ROW["preto"], 8, 6)
            uv_toon(mancha)
            partes["capa"].append((mancha, 0))
        fecho = esfera("fecho", (0, 0.552, rg * rzf + 0.058), (0.030, 0.030, 0.020), ROW["ouro"], 12, 8)
        uv_toon(fecho)
        partes["capa"].append((fecho, 0.007))
        # bigode branco: dois tufos fofos curvados para cima
        for lado in (1, -1):
            add("slime_corpo", elipse("bigode", lado * 0.046, 0.312, 0.054, 0.024, ROW["arminho"], bvh, 0.008, 0.006,
                                      ang=lado * 24, nu=18, nv=3), 0.004)

    if skin == "metal":
        # reflexos extras de cromado: faixa clara no flanco direito e traço de horizonte escuro
        add("slime_corpo", fita("refl", lambda s: (lerp(0.300, 0.352, s), lerp(0.520, 0.300, s) + 0.02 * math.sin(s * 3)),
                                lambda s: 0.030 * math.sin(math.pi * (0.1 + 0.8 * s)) + 0.004, 12, ROW["ciano"], bvh, 0.005, 0.004), 0)
        add("slime_corpo", fita("hor", lambda s: (lerp(-0.34, 0.34, s), 0.235 + 0.04 * (1 - (2 * s - 1) ** 2) * -1 + 0.012),
                                lambda s: 0.016 * math.sin(math.pi * (0.04 + 0.92 * s)) + 0.003, 20, ROW["metal"], bvh, 0.005, 0.004), 0)
        # estrelinhas de brilho (flutuando ao redor do corpo)
        def estrela(nome, c, tam):
            pts = []
            for k in range(8):
                a = math.pi / 2 + k * math.pi / 4
                r = tam if k % 2 == 0 else tam * 0.26
                pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a) * 1.0, c[2]))
            ob = poligonos(nome, [pts], [ROW["estrela"]])
            solidify(ob, 0.010); bevel(ob, 0.0015); aplicar(ob)
            uv_toon(ob, True)
            return ob
        for (cx, cy, cz, tam) in ((-0.43, 0.70, 0.20, 0.080), (0.40, 0.62, 0.24, 0.050), (-0.47, 0.50, 0.26, 0.036)):
            e = estrela("est", (cx, cy, cz), tam)
            partes.setdefault("brilhos", []).append((e, 0.005))

    if skin == "moedas":
        def moeda(nome, r, z_esp=0.020, detalhe=True):
            m = tubo(nome, [(0, 0, -z_esp), (0, 0, -z_esp * 0.7), (0, 0, z_esp * 0.7), (0, 0, z_esp)],
                     [r * 0.88, r, r, r * 0.88], [r * 0.88, r, r, r * 0.88], segs=26, linhas=[ROW["ouro"]] * 3)
            subdiv(m, 1); aplicar(m)
            uv_toon(m)
            pecas = [m]
            if detalhe:
                anel = toro(nome + "_a", (0, 0, 0), r * 0.70, r * 0.70, r * 0.075, ROW["ouro2"], 24, 6)
                # toro horizontal -> deita em pé (eixo z)
                for v in anel.data.vertices:
                    p = G(v.co)
                    v.co = V((p.x, p.z, z_esp * 0.95 + p.y * 0.6))
                bm = bmesh.new(); bm.from_mesh(anel.data)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                bm.to_mesh(anel.data); bm.free()
                uv_toon(anel)
                barra = poligonos(nome + "_b", [[(-r * 0.075, -r * 0.40, z_esp * 1.0), (r * 0.075, -r * 0.40, z_esp * 1.0),
                                                 (r * 0.075, r * 0.40, z_esp * 1.0), (-r * 0.075, r * 0.40, z_esp * 1.0)]],
                                  [ROW["ouro2"]])
                solidify(barra, 0.006); aplicar(barra)
                uv_toon(barra, True)
                pecas += [anel, barra]
            return juntar(nome, pecas)

        # moeda na fenda do topo (cabeça): em pé, meio enterrada
        mt = moeda("moeda_topo", 0.128, 0.022)
        mover(mt, rx=-14, ry=-22)
        yfen = y_do_raio(ys, rs, 0.105)
        mover(mt, t=(0.012, yfen + 0.052, 0.050))
        partes.setdefault("moeda_topo", []).append((mt, 0.010))
        fenda = elipse("fenda", 0.012, yfen - 0.004, 0.092, 0.030, ROW["preto"], bvh, 0.003, 0.004)
        add("slime_corpo", fenda, 0)
        # moedas engolidas aparecendo na lateral da barriga (corpo)
        for (y, ang, r) in ((0.255, 62, 0.085), (0.455, -58, 0.062), (0.150, -26, 0.050)):
            p, n = sobre_ang(bvh, y, ang, -0.006)
            m = moeda("moeda_c", r, 0.015)
            orientar(m, p, n, roll=(18 if ang > 0 else -14))
            partes.setdefault("moedas_corpo", []).append((m, 0.008))

    # núcleo: cristal facetado engastado na barriga (brilha por contraste) + espinhos de gel laterais
    NUC = {"classico": "amarelo", "azul": "gema_r", "rei": "ciano", "metal": "gema_r", "moedas": "gema_a"}[skin]
    pc, nc = projetar(bvh, 0.0, 0.112, 0.0)
    cr = esfera("cristal_nucleo", tuple(pc + nc * 0.004), (0.048, 0.072, 0.042), ROW[NUC], 6, 4)
    uv_toon(cr, True)
    add("slime_corpo", cr, 0.008, plano=True)
    cr2 = esfera("cristal_brilho", tuple(pc + nc * 0.030 + Vector((-0.012, 0.020, 0.0))), (0.010, 0.020, 0.007), ROW["branco"], 6, 4)
    uv_toon(cr2, True)
    add("slime_corpo", cr2, 0, plano=True)
    if skin in ("classico", "azul", "metal"):
        for lado in (1, -1):
            cam = [(0.300 * lado, 0.400, 0.0), (0.395 * lado, 0.470, 0.0), (0.455 * lado, 0.575, 0.0), (0.470 * lado, 0.690, 0.0)]
            rr = [0.065, 0.055, 0.034, 0.004]
            sp = tubo("espinho", cam, rr, [r * 0.9 for r in rr], segs=12, linhas=[cor] * 3, tampa0=False)
            subdiv(sp, 1); aplicar(sp)
            add("slime_corpo", sp, 0.010, vies=vies_corpo)
    return partes, olhos, bvh


def normalizar_e_montar(partes, olhos, saida_glb, verbose=False):
    # --- contornos por grupo
    contornos = {}
    for gnome, lista in partes.items():
        hulls = []
        for i, (ob, t) in enumerate(lista):
            if t > 0:
                n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
                hulls.append(casco(ob, t, f"h{gnome}{i}", ratio=0.30 if n > 1500 else (0.5 if n > 300 else 1.0)))
        contornos[gnome] = hulls
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    todos = [ob for g in partes.values() for ob, _ in g] + [h for hs in contornos.values() for h in hs]
    for ob in todos:
        for v in ob.data.vertices:
            p = G(v.co)
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    esc = 1.0 / (mx.y - mn.y)
    if verbose:
        print("bbox", tuple(mn), tuple(mx), "escala", esc)
    off = Vector((0.0, -mn.y, 0.0))

    def xf(ob):
        for v in ob.data.vertices:
            v.co = V((G(v.co) + off) * esc)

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
            print("  grupo", g, sum(sum(len(p.vertices) - 2 for p in ob.data.polygons) for ob, _ in lista), "tris")
        for g, hs in contornos.items():
            print("  contorno", g, sum(sum(len(p.vertices) - 2 for p in h.data.polygons) for h in hs))

    nos = {}
    for g, lista in partes.items():
        nos[g] = juntar(g, [o for o, _ in lista])
        if contornos[g]:
            nos["contorno_" + g.replace("slime_", "")] = juntar("contorno_" + g.replace("slime_", ""), contornos[g])
    # peças que giram/escalam no pivô: boca (origem na linha da boca) + contorno_boca como FILHO dela
    for g, po in ORIGENS.items():
        if g not in nos:
            continue
        pv = V((po + off) * esc)  # projetar() já devolve coordenadas glTF
        for nm in (g, "contorno_" + g):
            if nm in nos:
                for v in nos[nm].data.vertices:
                    v.co -= pv
                nos[nm].location = pv
        if "contorno_" + g in nos:
            nos["contorno_" + g].parent = nos[g]
            nos["contorno_" + g].location = (0, 0, 0)
    for ob, centro in olhos:
        cen = sum((v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
        for v in ob.data.vertices:
            v.co -= cen
        ob.location = cen
        nos[ob.name] = ob

    # --- materiais (todos 'Background' -> KHR_materials_unlit)
    tex = AQUI / "slime_rampa.png"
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
    m_branco = mat_unlit("olho_brilho", None, (1.0, 1.0, 1.0, 1.0))
    if "boca" in nos:
        nos["boca"].scale = (1.0, 1.0, 0.05)  # blender: Y glTF = Z blender; boca fechada = linha
    for nome, ob in nos.items():
        idx_olho = [f.material_index for f in ob.data.polygons]
        ob.data.materials.clear()
        e_olho = nome.startswith("olho")
        e_cont = nome.startswith("contorno")
        if e_cont:
            ob.data.materials.append(m_preto)
        elif e_olho:
            ob.data.materials.append(m_toon)
        else:
            ob.data.materials.append(m_toon)
        for f in ob.data.polygons:
            f.material_index = 0
            f.use_smooth = True
        if e_cont:
            while ob.data.uv_layers:
                ob.data.uv_layers.remove(ob.data.uv_layers[0])

    bpy.context.view_layer.update()
    for ob in bpy.context.scene.objects:
        ob.select_set(ob in nos.values())
    bpy.ops.export_scene.gltf(
        filepath=str(saida_glb), export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_materials="EXPORT", export_normals=False,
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
    for nd in j["nodes"]:
        a = j["accessors"][j["meshes"][nd["mesh"]]["primitives"][0]["attributes"]["POSITION"]]
        t = nd.get("translation", [0, 0, 0])
        for i in range(3):
            mn[i] = min(mn[i], a["min"][i] + t[i]); mx[i] = max(mx[i], a["max"][i] + t[i])
    return {
        "kb": round(len(d) / 1024, 1), "tris": tris,
        "unlit_todos": all("KHR_materials_unlit" in m.get("extensions", {}) for m in j["materials"]),
        "materiais": [(m["name"], "KHR_materials_unlit" in m.get("extensions", {}), m.get("doubleSided", False))
                      for m in j["materials"]],
        "nos": [nd["name"] for nd in j["nodes"]],
        "bbox_min": [round(v, 3) for v in mn], "bbox_max": [round(v, 3) for v in mx],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", required=True, help="diretório de saída")
    ap.add_argument("--skin", choices=list(SKINS))
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    pasta = pathlib.Path(a.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    for skin in ([a.skin] if a.skin else list(SKINS)):
        arq = pasta / f"slime_{skin}.glb"
        partes, olhos, _ = construir(skin, a.verbose)
        normalizar_e_montar(partes, olhos, arq, a.verbose)
        info = verificar(arq)
        print(skin, json.dumps(info, ensure_ascii=False) if a.verbose else
              f"{info['tris']} tris, {info['kb']} KB, unlit={info['unlit_todos']}, y {info['bbox_min'][1]}..{info['bbox_max'][1]}")


if __name__ == "__main__":
    main()
