#!/usr/bin/env python3
"""Kit para construir os CENÁRIOS dos mascotes (escritório, casa, lazer, decorações sazonais) no mesmo estilo
toon dos mascotes (cel shading baked em UV + contorno por inverted hull + materiais unlit), com animação.

Roda com o Blender como módulo:  /tmp/bvenv/bin/python tools/cenarios/<cena>.py -o SAIDA.glb

Convenções (veja LEIAME.md):
  * coordenadas glTF: x direita, y cima, z frente (para a câmera). Chão em y=0. O mascote (altura 1,0) fica em
    pé na origem, olhando para +z. A área x∈[-0,7;0,7], z∈[-0,5;0,6] fica LIVRE (é o lugar do mascote).
  * câmera do app: veja CAMERA abaixo (a prévia usa a mesma).
  * paleta: até 32 linhas (nome -> base, sombra, funda, brilho). Linha "preto" (contorno/tinta) é criada sozinha.
  * cada `grupo` vira UM nó do glb (uma malha). Peças que se mexem juntas ficam no mesmo grupo; o grupo tem pivô.
  * dois materiais: "toon" (escurece à noite no app) e "toon_luz" (luzes, telas, céu, fogo: não escurece).
  * animação: um único clipe "loop" de LOOP quadros a FPS (10 s). Todo movimento tem de fechar no quadro LOOP
    (use períodos que dividem LOOP: 240, 120, 80, 60, 48, 40, 30, 24, 20...).
  * períodos do dia: grupos com periodo="dia"|"tarde"|"noite" ficam sob os nós periodo_dia/periodo_tarde/
    periodo_noite; o app mostra só o do horário atual.
  * âncoras de decoração sazonal: `ancora(nome, pos, escala)` cria nós vazios ancora_<nome>; o pacote sazonal
    tem nós deco_<nome> que o app pendura na âncora de mesmo nome (veja ANCORAS).
"""
import json
import math
import pathlib
import random
import struct
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector
from PIL import Image

FPS = 24
LOOP = 240  # quadros (10 s)

# Câmera do app (CenarioStage no Kotlin) em coordenadas da cena (chão y=0, mascote na origem)
CAMERA = {
    "foco_mm": 28.0, "sensor_altura_mm": 24.0,
    "pos": (0.0, 1.30, 3.20),
    "alvo": (0.0, 0.80, 0.0),
}

# Âncoras padrão que TODA cena (escritório, casa, lazer) deve ter
ANCORAS = ("parede", "teto", "chao_e", "chao_d", "mesa", "porta")
PERIODOS = ("dia", "tarde", "noite")

TEX_W, TEX_H = 256, 256
NLIN = 32
LINHA_PX = TEX_H // NLIN  # 8 px
CORTES = (100, 150, 232)  # funda < 100 <= sombra < 150 <= base < 232 <= brilho
LUZ_PADRAO = Vector((-0.35, 0.80, 0.48)).normalized()


# ---------------------------------------------------------------- conversões
def V(p):
    """glTF (x dir, y cima, z frente) -> Blender (x, -z, y)."""
    return Vector((p[0], -p[2], p[1]))


def G(v):
    """Blender -> glTF."""
    return Vector((v.x, v.z, -v.y))


def lerp(a, b, t):
    return a + (b - a) * t


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def clarear(h, k):
    r, g, b = hexrgb(h)
    return "%02X%02X%02X" % tuple(int(min(255, c + (255 - c) * k)) for c in (r, g, b))


def escurecer(h, k):
    r, g, b = hexrgb(h)
    return "%02X%02X%02X" % tuple(int(c * (1 - k)) for c in (r, g, b))


def tons(base, sombra=0.22, funda=0.40, brilho=0.30):
    """(base, sombra, funda, brilho) a partir de uma cor base (atalho para a paleta). brilho=0 -> sem brilho."""
    return (base, escurecer(base, sombra), escurecer(base, funda), clarear(base, brilho) if brilho else None)


def plano(cor):
    """Linha de paleta de cor única (telas, céu, luz, tinta colorida)."""
    return (cor, cor, cor, None)


# ---------------------------------------------------------------- o kit
class Cena:
    def __init__(self, nome, paleta, luz=LUZ_PADRAO):
        """paleta: dict nome -> (base, sombra, funda, brilho|None) em hex."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.nome = nome
        pal = {"preto": ("111014", "111014", "111014", None)}
        pal.update(paleta)
        if len(pal) > NLIN:
            raise ValueError(f"paleta com {len(pal)} linhas (máx {NLIN})")
        self.paleta = pal
        self.row = {n: i for i, n in enumerate(pal)}
        self.luz = Vector(luz).normalized()
        self.grupos = {}
        self.ancoras = {}
        self.anims = []
        self.rng = random.Random(7)

    # ------------------------------------------------ primitivas (todas em coordenadas glTF)
    def _obj(self, nome, bm):
        me = bpy.data.meshes.new(nome)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nome, me)
        bpy.context.collection.objects.link(ob)
        return ob

    def L(self, linha):
        if isinstance(linha, int):
            return linha
        if linha not in self.row:
            raise KeyError(f"linha de paleta '{linha}' não existe")
        return self.row[linha]

    def tubo(self, caminho, rx, rz=None, segs=16, linhas="preto", tampa0=True, tampa1=True, ref=(0, 0, 1)):
        """Tubo com anéis elípticos ao longo de um caminho. rx/rz: número ou lista por anel.
        linhas: nome da paleta ou lista (um por trecho entre anéis)."""
        n = len(caminho)
        rx = [rx] * n if isinstance(rx, (int, float)) else list(rx)
        rz = rx if rz is None else ([rz] * n if isinstance(rz, (int, float)) else list(rz))
        linhas = [self.L(linhas)] * (n - 1) if isinstance(linhas, (str, int)) else [self.L(x) for x in linhas]
        bm = bmesh.new()
        P = [Vector(p) for p in caminho]
        aneis = []
        for i in range(n):
            T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
            u = T.cross(Vector(ref))
            if u.length < 1e-4:
                u = T.cross(Vector((0, 1, 0)))
            if u.length < 1e-4:
                u = T.cross(Vector((1, 0, 0)))
            u.normalize()
            v = T.cross(u).normalized()
            anel = []
            for k in range(segs):
                a = 2 * math.pi * k / segs
                anel.append(bm.verts.new(V(P[i] + u * (rx[i] * math.cos(a)) + v * (rz[i] * math.sin(a)))))
            aneis.append(anel)
        for i in range(n - 1):
            for k in range(segs):
                f = bm.faces.new((aneis[i][k], aneis[i][(k + 1) % segs], aneis[i + 1][(k + 1) % segs], aneis[i + 1][k]))
                f.material_index = linhas[i]
        if tampa0:
            f = bm.faces.new(aneis[0][::-1]); f.material_index = linhas[0]
        if tampa1:
            f = bm.faces.new(aneis[-1]); f.material_index = linhas[-1]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._obj("tubo", bm)

    def caixa(self, centro, tam, linha, chanfro=0.0, seg=1, linhas_faces=None, rot=(0, 0, 0)):
        """Caixa (centro, tamanho x,y,z). chanfro>0 arredonda as quinas. rot em graus (x,y,z glTF).
        linhas_faces: dict opcional {'frente','tras','cima','baixo','esq','dir'} -> linha."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        lf = linhas_faces or {}
        for f in bm.faces:
            n = G(f.normal)
            lado = ("dir" if n.x > 0.5 else "esq" if n.x < -0.5 else "cima" if n.y > 0.5 else
                    "baixo" if n.y < -0.5 else "frente" if n.z > 0.5 else "tras")
            f.material_index = self.L(lf.get(lado, linha))
        sx, sy, sz = tam
        bmesh.ops.scale(bm, vec=Vector((sx, sz, sy)), verts=bm.verts)
        ob = self._obj("caixa", bm)
        if chanfro > 0:
            self.bevel(ob, min(chanfro, 0.49 * min(tam)), seg=seg, angulo=60)
            self.aplicar(ob)
        self._transformar(ob, centro, rot)
        return ob

    def cilindro(self, base, altura, r, linha, segs=20, r_topo=None, eixo="y", tampa=True, chanfro=0.0,
                 linha_topo=None):
        """Cilindro/cone a partir do centro da `base`, ao longo do eixo ('x'|'y'|'z' ou vetor)."""
        e = {"x": Vector((1, 0, 0)), "y": Vector((0, 1, 0)), "z": Vector((0, 0, 1))}.get(eixo) if isinstance(eixo, str) else None
        e = Vector(eixo).normalized() if e is None else e
        b = Vector(base)
        rt = r if r_topo is None else r_topo
        ob = self.tubo([b, b + e * altura], [r, rt], segs=segs, linhas=linha, tampa0=tampa, tampa1=tampa,
                       ref=(0, 0, 1) if abs(e.z) < 0.9 else (0, 1, 0))
        if linha_topo is not None:
            for f in ob.data.polygons:
                if len(f.vertices) > 4 and G(f.normal).dot(e) > 0.9:
                    f.material_index = self.L(linha_topo)
        if chanfro > 0:
            self.bevel(ob, chanfro, angulo=50)
            self.aplicar(ob)
        return ob

    def esfera(self, centro, raio, linha, segs=16, aneis=10, escala=(1, 1, 1)):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=aneis, radius=1.0)
        for f in bm.faces:
            f.material_index = self.L(linha)
        bmesh.ops.scale(bm, vec=Vector((raio * escala[0], raio * escala[2], raio * escala[1])), verts=bm.verts)
        ob = self._obj("esfera", bm)
        self._transformar(ob, centro, (0, 0, 0))
        return ob

    def toro(self, centro, r_maior, r_menor, linha, segs=24, segs_tubo=10, rot=(0, 0, 0)):
        """Anel deitado no plano xz (gire com rot)."""
        bm = bmesh.new()
        aneis = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            c = Vector((r_maior * math.cos(a), 0, r_maior * math.sin(a)))
            radial = Vector((math.cos(a), 0, math.sin(a)))
            anel = []
            for k in range(segs_tubo):
                b = 2 * math.pi * k / segs_tubo
                p = c + radial * (r_menor * math.cos(b)) + Vector((0, 1, 0)) * (r_menor * math.sin(b))
                anel.append(bm.verts.new(V(p)))
            aneis.append(anel)
        for i in range(segs):
            for k in range(segs_tubo):
                a0, a1 = aneis[i], aneis[(i + 1) % segs]
                f = bm.faces.new((a0[k], a1[k], a1[(k + 1) % segs_tubo], a0[(k + 1) % segs_tubo]))
                f.material_index = self.L(linha)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ob = self._obj("toro", bm)
        self._transformar(ob, centro, rot)
        return ob

    def folha(self, fn, nu, nv, linha):
        """Grade aberta com pontos fn(s,t)->(x,y,z), s,t∈[0,1]. Use solidify() para dar espessura."""
        bm = bmesh.new()
        g = [[bm.verts.new(V(fn(i / nu, j / nv))) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                try:
                    f = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
                    f.material_index = self.L(linha)
                except ValueError:
                    pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        return self._obj("folha", bm)

    def poligonos(self, polis, linhas):
        """Faces planas (listas de pontos glTF, anti-horário visto de onde a face aponta). linhas: nome ou lista."""
        linhas = [linhas] * len(polis) if isinstance(linhas, (str, int)) else linhas
        bm = bmesh.new()
        for pts, lin in zip(polis, linhas):
            vs = [bm.verts.new(V(p)) for p in pts]
            f = bm.faces.new(vs); f.material_index = self.L(lin)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        return self._obj("poli", bm)

    def extrudar(self, pts2d, prof, linha, plano="xy", origem=(0, 0, 0), rot=(0, 0, 0), chanfro=0.0,
                 linha_lado=None):
        """Perfil 2D (lista de (a,b), anti-horário) extrudado `prof` (centrado) na normal do plano.
        plano 'xy' (de frente, +z), 'xz' (deitado, +y) ou 'zy' (de lado, +x)."""
        bm = bmesh.new()

        def p3(a, b, c):
            return {"xy": (a, b, c), "xz": (a, c, -b), "zy": (c, b, -a)}[plano]
        n = len(pts2d)
        fr = [bm.verts.new(V(p3(a, b, prof / 2))) for a, b in pts2d]
        tr = [bm.verts.new(V(p3(a, b, -prof / 2))) for a, b in pts2d]
        f = bm.faces.new(fr); f.material_index = self.L(linha)
        f = bm.faces.new(tr[::-1]); f.material_index = self.L(linha)
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((fr[i], tr[i], tr[j], fr[j]))
            f.material_index = self.L(linha_lado or linha)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ob = self._obj("extr", bm)
        if chanfro > 0:
            self.bevel(ob, chanfro, angulo=40)
            self.aplicar(ob)
        self._transformar(ob, origem, rot)
        return ob

    def tinta(self, pontos, largura=0.012, normal=(0, 0, 1), afasta=0.004, linha="preto", fechado=False):
        """Traço de tinta (fita plana) ao longo de pontos glTF sobre uma superfície cuja normal é `normal`
        (parede de fundo: (0,0,1); chão: (0,1,0)). Para tábuas, rejuntes, desenhos. Registre com contorno=0."""
        nrm = Vector(normal).normalized()
        P = [Vector(p) + nrm * afasta for p in pontos]
        if fechado:
            P.append(P[0])
        bm = bmesh.new()
        esq, dir_ = [], []
        for i, p in enumerate(P):
            T = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            s = T.cross(nrm).normalized() * (largura / 2)
            esq.append(bm.verts.new(V(p - s)))
            dir_.append(bm.verts.new(V(p + s)))
        for i in range(len(P) - 1):
            f = bm.faces.new((esq[i], dir_[i], dir_[i + 1], esq[i + 1]))
            f.material_index = self.L(linha)
        bm.normal_update()
        bm.faces.ensure_lookup_table()
        if bm.faces and G(bm.faces[0].normal).dot(nrm) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        return self._obj("tinta", bm)

    # ------------------------------------------------ modificadores / transformações
    def mod(self, ob, tipo, **kw):
        m = ob.modifiers.new(tipo.title(), tipo)
        for k, v in kw.items():
            setattr(m, k, v)
        return m

    def aplicar(self, ob, recalc=True):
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

    def subdiv(self, ob, n=1):
        self.mod(ob, "SUBSURF", levels=n, render_levels=n, quality=3)
        return self.aplicar(ob)

    def solidify(self, ob, esp, offset=0.0):
        self.mod(ob, "SOLIDIFY", thickness=esp, offset=offset, use_even_offset=True, use_rim=True)
        return self.aplicar(ob)

    def bevel(self, ob, larg, angulo=35, seg=1):
        self.mod(ob, "BEVEL", width=larg, segments=seg, limit_method="ANGLE", angle_limit=math.radians(angulo))

    @staticmethod
    def _rot(rot):
        rx, ry, rz = (math.radians(a) for a in rot)
        # eixos glTF no espaço do Blender: x->x, y->z, z->-y
        return (Matrix.Rotation(ry, 4, Vector((0, 0, 1))) @ Matrix.Rotation(rx, 4, Vector((1, 0, 0)))
                @ Matrix.Rotation(rz, 4, Vector((0, -1, 0))))

    def _transformar(self, ob, centro, rot):
        M = Matrix.Translation(V(centro)) @ self._rot(rot)
        ob.data.transform(M)
        ob.data.update()
        return ob

    def mover(self, ob, desloc=(0, 0, 0), rot=(0, 0, 0), pivo=(0, 0, 0), escala=1.0):
        """Gira (graus, eixos glTF, ordem z->x->y) em torno de `pivo`, escala e desloca a malha já criada."""
        pv = V(pivo)
        s = escala if isinstance(escala, (tuple, list)) else (escala,) * 3
        S = Matrix.Diagonal((s[0], s[2], s[1], 1.0))
        M = Matrix.Translation(V(desloc)) @ Matrix.Translation(pv) @ self._rot(rot) @ S @ Matrix.Translation(-pv)
        ob.data.transform(M)
        ob.data.update()
        return ob

    def juntar_obs(self, obs, nome="junto"):
        bm = bmesh.new()
        for o in obs:
            bm.from_mesh(o.data)
        ob = self._obj(nome, bm)
        for o in obs:
            bpy.data.objects.remove(o)
        return ob

    def copiar(self, ob):
        me = ob.data.copy()
        o2 = bpy.data.objects.new(ob.name + "_c", me)
        bpy.context.collection.objects.link(o2)
        return o2

    # ------------------------------------------------ grupos, peças, âncoras
    def grupo(self, nome, pivo=(0, 0, 0), pai=None, periodo=None):
        """Declara um nó (uma malha). pivo: ponto (glTF, coords da cena) em torno do qual o nó gira/escala.
        pai: outro grupo (declarado antes). periodo: 'dia'|'tarde'|'noite'|None (sempre visível)."""
        if periodo is not None and periodo not in PERIODOS:
            raise ValueError(periodo)
        if pai is not None and pai not in self.grupos:
            raise KeyError(f"grupo pai '{pai}' não declarado")
        self.grupos[nome] = {"pecas": [], "pivo": Vector(pivo), "pai": pai, "periodo": periodo}
        return nome

    def peca(self, grupo, ob, contorno=0.010, luz=False, plano=False, vies=None, ang=50, ratio=0.5):
        """Registra uma peça no grupo: cel shading (UV) e, se contorno>0, casco preto de espessura `contorno`.
        luz=True -> material toon_luz (não escurece à noite). plano=True -> sombreamento por face.
        vies(y)->float escurece(-)/clareia(+) por altura (ex.: canto do chão mais escuro)."""
        if grupo not in self.grupos:
            self.grupo(grupo)
        self._uv_toon(ob, plano, ang, vies)
        self.grupos[grupo]["pecas"].append((ob, contorno, luz, ratio))
        return ob

    def ancora(self, nome, pos, escala=1.0, rot_y=0.0):
        """Âncora para decoração sazonal (nó vazio ancora_<nome>). escala = tamanho útil em unidades."""
        self.ancoras[nome] = (Vector(pos), escala, rot_y)

    def _uv_toon(self, ob, plano, ang, vies):
        me = ob.data
        bm = bmesh.new(); bm.from_mesh(me)
        bm.normal_update()
        uv = bm.loops.layers.uv.verify()
        lim = math.radians(ang)
        Lb = V(self.luz)
        for f in bm.faces:
            v = (f.material_index + 0.5) / NLIN
            for l in f.loops:
                if plano:
                    n = f.normal
                else:
                    acc = Vector()
                    for g in l.vert.link_faces:
                        if g.normal.angle(f.normal, 0) < lim:
                            acc += g.normal * max(g.calc_area(), 1e-9)
                    n = acc.normalized() if acc.length > 0 else f.normal
                ndl = n.dot(Lb) + (vies(G(l.vert.co).y) if vies else 0.0)
                l[uv].uv = (min(0.999, max(0.001, (ndl + 1) * 0.5)), v)
        bm.to_mesh(me); bm.free()

    def _casco(self, ob, esp, ratio):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.normal_update()
        for v in bm.verts:
            v.co += v.normal * esp
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        uv = bm.loops.layers.uv.verify()
        vp = (self.row["preto"] + 0.5) / NLIN
        for f in bm.faces:
            f.material_index = 0
            for l in f.loops:
                l[uv].uv = (0.5, vp)
        h = self._obj("casco", bm)
        if ratio < 1 and len(h.data.polygons) > 300:
            self.mod(h, "DECIMATE", decimate_type="COLLAPSE", ratio=ratio, use_collapse_triangulate=True)
            self.aplicar(h, recalc=False)
        return h

    # ------------------------------------------------ animação (keyframes no nó do grupo)
    def animar(self, grupo, fn):
        """fn(ob) recebe o objeto final do grupo (origem no pivô) e insere keyframes (quadros 0..LOOP)."""
        self.anims.append((grupo, fn))

    def girar(self, grupo, eixo="y", voltas=1):
        """Giro contínuo (voltas inteiras, negativo = sentido contrário) em torno do eixo glTF pelo pivô."""
        def fn(ob):
            idx, sinal = _eixo_blender(eixo)
            ob.rotation_mode = "XYZ"
            passos = max(8, 8 * abs(voltas))
            for k in range(passos + 1):
                r = list(ob.rotation_euler)
                r[idx] = sinal * 2 * math.pi * voltas * k / passos
                ob.rotation_euler = r
                ob.keyframe_insert("rotation_euler", index=idx, frame=LOOP * k / passos)
            _interp(ob, "LINEAR")
        self.animar(grupo, fn)

    def oscilar(self, grupo, tipo="rot", eixo="z", amp=10.0, ciclos=1, fase=0.0):
        """Senoide que fecha o loop (ciclos inteiros). tipo 'rot' (graus), 'pos' (unidades), 'esc' (relativa;
        eixo 'xyz' = uniforme). fase em fração de ciclo (0..1)."""
        self.oscilar_multi(grupo, [(tipo, eixo, amp, ciclos, fase)])

    def oscilar_multi(self, grupo, termos):
        """Vários termos (tipo, eixo, amp, ciclos, fase) somados no mesmo nó (ex.: balanço + flutuação)."""
        def fn(ob):
            passos = max(24, 12 * max(t[3] for t in termos))
            ob.rotation_mode = "XYZ"
            loc0 = Vector(ob.location)
            for k in range(passos + 1):
                rot = [0.0, 0.0, 0.0]; loc = Vector(loc0); esc = [1.0, 1.0, 1.0]
                for tipo, eixo, amp, ciclos, fase in termos:
                    s = math.sin(2 * math.pi * (ciclos * k / passos + fase)) * amp
                    if tipo == "rot":
                        i, sg = _eixo_blender(eixo); rot[i] += sg * math.radians(s)
                    elif tipo == "pos":
                        i, sg = _eixo_blender(eixo); loc[i] += sg * s
                    elif eixo == "xyz":
                        esc = [e + s for e in esc]
                    else:
                        i, _ = _eixo_blender(eixo); esc[i] += s
                ob.rotation_euler = rot; ob.location = loc; ob.scale = esc
                f = LOOP * k / passos
                for p in ("rotation_euler", "location", "scale"):
                    ob.keyframe_insert(p, frame=f)
            _interp(ob, "BEZIER")
        self.animar(grupo, fn)

    def chaves(self, grupo, tipo, eixo, quadros, interp="BEZIER"):
        """Keyframes explícitos: quadros = [(q 0..LOOP, valor)] (inclua q=LOOP igual a q=0).
        tipo 'rot' (graus), 'pos' (deslocamento), 'esc' (fator; eixo 'xyz' = uniforme), 'vis' (0/1, degrau).
        interp: BEZIER|LINEAR|CONSTANT. Para combinar tipos no mesmo grupo use `chaves_multi`."""
        self.chaves_multi(grupo, {(tipo, eixo): quadros}, interp)

    def chaves_multi(self, grupo, trilhas, interp="BEZIER"):
        """trilhas: {(tipo, eixo): [(q, valor)]}. Todas as trilhas no mesmo nó; valores ausentes = repouso."""
        def fn(ob):
            ob.rotation_mode = "XYZ"
            loc0 = Vector(ob.location)
            qs = sorted({q for lst in trilhas.values() for q, _ in lst})

            def val_em(lst, q):
                lst = sorted(lst)
                if q <= lst[0][0]:
                    return lst[0][1]
                for (q0, v0), (q1, v1) in zip(lst, lst[1:]):
                    if q0 <= q <= q1:
                        if interp == "CONSTANT" or q1 == q0:
                            return v0 if q < q1 else v1
                        t = (q - q0) / (q1 - q0)
                        if interp == "BEZIER":
                            t = t * t * (3 - 2 * t)
                        return lerp(v0, v1, t)
                return lst[-1][1]
            for q in qs:
                rot = [0.0, 0.0, 0.0]; loc = Vector(loc0); esc = [1.0, 1.0, 1.0]
                for (tipo, eixo), lst in trilhas.items():
                    v = val_em(lst, q)
                    if tipo == "rot":
                        i, sg = _eixo_blender(eixo); rot[i] += sg * math.radians(v)
                    elif tipo == "pos":
                        i, sg = _eixo_blender(eixo); loc[i] += sg * v
                    elif tipo == "esc":
                        if eixo == "xyz":
                            esc = [e * v for e in esc]
                        else:
                            i, _ = _eixo_blender(eixo); esc[i] *= v
                    elif tipo == "vis":
                        if not v:
                            esc = [1e-4, 1e-4, 1e-4]
                ob.rotation_euler = rot; ob.location = loc; ob.scale = esc
                for p in ("rotation_euler", "location", "scale"):
                    ob.keyframe_insert(p, frame=q)
            tem_vis = any(t == "vis" for t, _ in trilhas)
            _interp(ob, "CONSTANT" if (tem_vis or interp == "CONSTANT") else interp)
        self.animar(grupo, fn)

    def piscar(self, grupo, ligado):
        """Visibilidade em degrau: `ligado` = lista de (inicio, fim) em quadros (0..LOOP) em que o grupo aparece."""
        q = {0: 0, LOOP: 0}
        for a, b in ligado:
            q[a] = 1
            q.setdefault(b, 0)
        if any(a == 0 for a, _ in ligado):
            q[LOOP] = 1 if not any(b == LOOP for _, b in ligado) else 1
        # garante que dentro dos intervalos fica 1
        lst = sorted(q.items())
        out = []
        for qq, _ in lst:
            vis = any(a <= qq < b for a, b in ligado) or (qq == LOOP and any(a == 0 for a, _ in ligado))
            out.append((qq, 1 if vis else 0))
        self.chaves(grupo, "vis", "xyz", out, interp="CONSTANT")

    # ------------------------------------------------ montagem e exportação
    def _montar(self):
        tex = pathlib.Path("/tmp") / f"rampa_{self.nome}.png"
        self._textura(tex)
        img = bpy.data.images.load(str(tex)); img.colorspace_settings.name = "sRGB"; img.pack()
        img.name = f"rampa_{self.nome}"
        m_toon = _mat_unlit("toon", img)
        m_luz = _mat_unlit("toon_luz", img)

        raiz = bpy.data.objects.new(f"cenario_{self.nome}", None)
        bpy.context.collection.objects.link(raiz)
        per_nos = {}
        for p in PERIODOS:
            if any(g["periodo"] == p for g in self.grupos.values()):
                e = bpy.data.objects.new(f"periodo_{p}", None)
                bpy.context.collection.objects.link(e)
                e.parent = raiz
                per_nos[p] = e

        finais = {}
        for nome, g in self.grupos.items():
            if not g["pecas"]:
                continue
            obs_toon, obs_luz = [], []
            for ob, esp, luz, ratio in g["pecas"]:
                (obs_luz if luz else obs_toon).append(ob)
                if esp > 0:
                    obs_toon.append(self._casco(ob, esp, ratio))
            bm = bmesh.new()
            for o in obs_toon:
                bm.from_mesh(o.data)
            n_toon = len(bm.faces)
            for o in obs_luz:
                bm.from_mesh(o.data)
            bm.faces.ensure_lookup_table()
            for i, f in enumerate(bm.faces):
                f.material_index = 0 if i < n_toon else 1
                f.smooth = True
            bmesh.ops.translate(bm, vec=-V(g["pivo"]), verts=bm.verts)
            me = bpy.data.meshes.new(nome)
            bm.to_mesh(me); bm.free()
            for o in obs_toon + obs_luz:
                bpy.data.objects.remove(o)
            me.materials.append(m_toon)
            me.materials.append(m_luz)
            ob = bpy.data.objects.new(nome, me)
            bpy.context.collection.objects.link(ob)
            finais[nome] = ob

        for nome, ob in finais.items():
            g = self.grupos[nome]
            pai = g["pai"]
            while pai and pai not in finais:
                pai = self.grupos[pai]["pai"]
            if pai:
                ob.parent = finais[pai]
                ob.location = V(g["pivo"]) - V(self.grupos[pai]["pivo"])
            else:
                ob.parent = per_nos.get(g["periodo"], raiz)
                ob.location = V(g["pivo"])
        for nome, (pos, esc, roty) in self.ancoras.items():
            e = bpy.data.objects.new(f"ancora_{nome}", None)
            bpy.context.collection.objects.link(e)
            e.parent = raiz
            e.location = V(pos)
            e.scale = (esc, esc, esc)
            e.rotation_euler = (0, 0, math.radians(roty))
        sc = bpy.context.scene
        sc.render.fps = FPS
        sc.frame_start = 0
        sc.frame_end = LOOP
        for nome, fn in self.anims:
            if nome not in finais:
                raise KeyError(f"animação para grupo vazio/inexistente: {nome}")
            fn(finais[nome])
        self.finais = finais
        return finais

    def _textura(self, caminho):
        img = Image.new("RGB", (TEX_W, TEX_H), (255, 0, 255))
        px = img.load()
        for nome, cores in self.paleta.items():
            base, sombra, funda, brilho = cores
            r = self.row[nome]
            cs = (hexrgb(funda), hexrgb(sombra), hexrgb(base), hexrgb(brilho or base))
            for x in range(TEX_W):
                faixa = sum(x >= c for c in CORTES)
                for y in range(LINHA_PX):
                    px[x, TEX_H - 1 - (r * LINHA_PX + y)] = cs[faixa]
        img.save(caminho)

    def exportar(self, saida, max_kb=1600, max_tris=70000, exigir_ancoras=True):
        saida = pathlib.Path(saida)
        saida.parent.mkdir(parents=True, exist_ok=True)
        self._montar()
        tem_anim = bool(self.anims)
        bpy.context.view_layer.update()
        for ob in bpy.context.scene.objects:
            ob.select_set(True)
        bpy.context.scene.name = "loop"
        bpy.ops.export_scene.gltf(
            filepath=str(saida), export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
            export_materials="EXPORT", export_normals=False, export_texcoords=True, export_vertex_color="NONE",
            export_cameras=False, export_lights=False, export_skins=False,
            export_animations=tem_anim, export_animation_mode="SCENE", export_frame_range=True,
            export_force_sampling=True, export_optimize_animation_size=True,
            export_image_format="AUTO", export_extras=False)
        consertar_glb(saida)
        info = verificar(saida)
        print(json.dumps(info, ensure_ascii=False))
        erros = []
        if info["kb"] > max_kb:
            erros.append(f"glb com {info['kb']} KB (máx {max_kb})")
        if info["tris"] > max_tris:
            erros.append(f"{info['tris']} triângulos (máx {max_tris})")
        if not all(m[1] for m in info["materiais"]):
            erros.append("material sem KHR_materials_unlit")
        if any(m[2] for m in info["materiais"]):
            erros.append("material doubleSided (o contorno some)")
        if tem_anim and abs(info["duracao_s"] - LOOP / FPS) > 0.05:
            erros.append(f"clipe com {info['duracao_s']} s (esperado {LOOP / FPS})")
        faltam = [a for a in ANCORAS if f"ancora_{a}" not in info["nos"]] if exigir_ancoras else []
        if faltam:
            erros.append(f"faltam âncoras: {faltam}")
        if erros:
            print("ERROS:", "; ".join(erros), file=sys.stderr)
            sys.exit(2)
        return info


# ---------------------------------------------------------------- utilidades de animação
def _eixo_blender(eixo):
    # glTF x -> Blender x; glTF y -> Blender z; glTF z -> Blender -y
    return {"x": (0, 1), "y": (2, 1), "z": (1, -1)}[eixo]


def _fcurves(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    fcs = getattr(act, "fcurves", None)
    if fcs is not None and len(fcs):
        return list(fcs)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def _interp(ob, modo):
    for fc in _fcurves(ob):
        for k in fc.keyframe_points:
            k.interpolation = modo


def _mat_unlit(nome, textura):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = textura; t.interpolation = "Closest"
    t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True
    return m


# ---------------------------------------------------------------- pós-processo e verificação do glb
def _ler_glb(caminho):
    d = pathlib.Path(caminho).read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + n])
    return j, d[20 + n:]


def _escrever_glb(caminho, j, resto):
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    total = 12 + 8 + len(js) + len(resto)
    out = struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(js), 0x4E4F534A) + js + resto
    pathlib.Path(caminho).write_bytes(out)


def consertar_glb(caminho):
    """Sampler NEAREST/NEAREST + clamp (a rampa de 8 px por linha não pode misturar) e um único clipe 'loop'."""
    j, resto = _ler_glb(caminho)
    j["samplers"] = [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}]
    for t in j.get("textures", []):
        t["sampler"] = 0
    anims = j.get("animations", [])
    if len(anims) > 1:
        base = anims[0]
        for a in anims[1:]:
            off = len(base["samplers"])
            base["samplers"].extend(a["samplers"])
            for c in a["channels"]:
                c["sampler"] += off
                base["channels"].append(c)
        j["animations"] = [base]
    for a in j.get("animations", []):
        a["name"] = "loop"
    _escrever_glb(caminho, j, resto)


def verificar(glb):
    j, _ = _ler_glb(glb)
    tris = 0
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            tris += j["accessors"][p["indices"]]["count"] // 3
    anim = j.get("animations", [])
    dur = 0.0
    for a in anim:
        for s in a["samplers"]:
            dur = max(dur, j["accessors"][s["input"]]["max"][0])
    return {
        "kb": round(pathlib.Path(glb).stat().st_size / 1024, 1), "tris": tris,
        "materiais": [(m["name"], "KHR_materials_unlit" in m.get("extensions", {}), m.get("doubleSided", False))
                      for m in j.get("materials", [])],
        "nos": [n.get("name") for n in j["nodes"]],
        "animacoes": [(a["name"], len(a["channels"])) for a in anim],
        "duracao_s": round(dur, 3),
    }


def args_padrao(nome_padrao):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--saida", default=f"/tmp/cenarios/{nome_padrao}.glb")
    return ap.parse_args()
