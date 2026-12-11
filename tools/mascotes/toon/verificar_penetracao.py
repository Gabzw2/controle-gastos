#!/usr/bin/env python3
"""Verificador de interpenetração corpo x roupa nos glb estáticos toon (pele "passando pra camiseta").

Uso: /tmp/bvenv/bin/python verificar_penetracao.py ARQ.glb|PASTA [-v] [--json saida.json]

Cada malha visível (sem `contorno_*`/`olho_*`) é dividida em componentes conexos (vértices soldados; cada tubo, decalque,
roupa... é um componente). Um par (A, B) é "A veste sob B" quando B é um volume fechado e >= 60% dos vértices de A ficam
DENTRO de B (paridade de raios em 3 eixos) e A e B não usam o mesmo conjunto de linhas de paleta (cor). Um vértice v de A
"fura" a roupa B quando está FORA de B, colado nela:
  * a superfície de B mais próxima fica a menos de 2% da altura,
  * a normal de B ali aponta para o mesmo lado da normal de v (cos > 0,5: descarta a face de dentro e as bordas), e
  * v está acima da superfície externa de B (distância assinada > 0,2% da altura).
Isso é a pele (ou o que está por baixo) aparecendo em cima do pano. Saída: por arquivo, nº de pares/vértices que furam, maior
profundidade (% da altura) e onde (y, centro), para corrigir no script da espécie (afastar a roupa ou encolher o corpo).
Peças que se unem de propósito (bico na cabeça, pé na perna) ficam abaixo de 60% dentro e não entram; confira o que sobrar
nas folhas de imagem.
"""
import argparse
import json
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import bpy  # noqa: E402,F401
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import linhas_internas as li  # noqa: E402

DIST = 0.02
COS = 0.5
FUNDO = 0.002
FRACAO_DENTRO = 0.60
MIN_VERTS = 40


class Comp:
    def __init__(self, nome, P, T, idx, linhas):
        self.nome = nome
        self.linhas = linhas
        self.idx = idx
        self.P = P
        self.T = T
        self.mn, self.mx = P.min(0), P.max(0)
        self.ext = float(np.linalg.norm(self.mx - self.mn))
        Nf = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        self.N = np.zeros_like(P)
        for k in range(3):
            np.add.at(self.N, T[:, k], Nf)
        self.N /= np.maximum(np.linalg.norm(self.N, axis=1, keepdims=True), 1e-12)
        self.bvh = BVHTree.FromPolygons([tuple(map(float, p)) for p in P], [tuple(map(int, t)) for t in T])
        # fechada = toda aresta tem 2 faces
        e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
        _, cnt = np.unique(e, axis=0, return_counts=True)
        self.fechada = bool((cnt == 2).all())

    def dentro(self, p):
        """Paridade de raios em +x, +y, +z (maioria)."""
        votos = 0
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            n, o = 0, Vector(map(float, p))
            dv = Vector(d)
            for _ in range(40):
                h = self.bvh.ray_cast(o, dv)
                if h[0] is None:
                    break
                n += 1
                o = h[0] + dv * 1e-5
            votos += n % 2
        return votos >= 2


def carregar(caminho):
    js, bin_ = li.ler_glb(caminho)
    img = li.Image.open(li.io.BytesIO(li.imagem_bytes(js, bin_)))
    nl = img.size[1] // li.LINHA_PX
    comps = []
    for nd in js["nodes"]:
        if "mesh" not in nd or nd["name"].startswith(("contorno_", "olho_")):
            continue
        pr = js["meshes"][nd["mesh"]]["primitives"][0]
        if "TEXCOORD_0" not in pr["attributes"]:
            continue
        P = li.ler_acessor(js, bin_, pr["attributes"]["POSITION"]).astype(float)
        UV = li.ler_acessor(js, bin_, pr["attributes"]["TEXCOORD_0"]).astype(float)
        T = li.ler_acessor(js, bin_, pr["indices"]).reshape(-1, 3).astype(int)
        linha_f = np.floor((1.0 - UV[T[:, 0], 1]) * nl + 1e-6).astype(int)
        chave = np.round(P * 1e5).astype(np.int64)
        uniq, inv = np.unique(chave, axis=0, return_inverse=True)
        inv = inv.ravel()
        Pw = np.zeros((len(uniq), 3))
        Pw[inv] = P
        Tw = inv[T]
        bom = (Tw[:, 0] != Tw[:, 1]) & (Tw[:, 1] != Tw[:, 2]) & (Tw[:, 0] != Tw[:, 2])
        Tw, linha_f = Tw[bom], linha_f[bom]
        lab = li.componentes(len(uniq), Tw)
        for c in np.unique(lab[Tw[:, 0]]):
            sel = lab[Tw[:, 0]] == c
            tri = Tw[sel]
            usados = np.unique(tri)
            mp = np.full(len(uniq), -1)
            mp[usados] = np.arange(len(usados))
            comps.append(Comp(nd["name"], Pw[usados], mp[tri], len(comps), frozenset(int(x) for x in np.unique(linha_f[sel]))))
    return comps


def verificar(caminho):
    comps = carregar(caminho)
    H = max(float(c.mx[1]) for c in comps)
    achados = []
    for B in comps:
        if not B.fechada or B.ext < 0.05:
            continue
        for A in comps:
            if A is B or len(A.P) < MIN_VERTS or A.linhas <= B.linhas:
                continue
            if np.any(A.mx < B.mn - 0.01) or np.any(A.mn > B.mx + 0.01):
                continue
            amostra = A.P[np.linspace(0, len(A.P) - 1, min(len(A.P), 120)).astype(int)]
            f_in = float(np.mean([B.dentro(p) for p in amostra]))
            if f_in < FRACAO_DENTRO:
                continue
            furam = []
            for i, v in enumerate(A.P):
                if np.any(v < B.mn - DIST) or np.any(v > B.mx + DIST):
                    continue
                loc, n, _, d = B.bvh.find_nearest(Vector(map(float, v)), DIST)
                if loc is None:
                    continue
                n = np.array(n)
                s = float((v - np.array(loc)) @ n)
                if n @ A.N[i] > COS and s > FUNDO and not B.dentro(v):
                    furam.append((i, s))
            if furam:
                pts = A.P[[i for i, _ in furam]]
                achados.append(dict(corpo=A.idx, roupa=B.idx, nos=[A.nome, B.nome], f_dentro=round(f_in, 2), n=len(furam),
                                    de=len(A.P), prof_max=round(max(s for _, s in furam) * 100 / H, 2),
                                    y=[round(float(pts[:, 1].min()), 3), round(float(pts[:, 1].max()), 3)],
                                    centro=[round(float(x), 3) for x in pts.mean(0)], extA=round(A.ext, 3), extB=round(B.ext, 3)))
    return achados


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    ent = pathlib.Path(a.entrada)
    arqs = sorted(ent.glob("*.glb")) if ent.is_dir() else [ent]
    tudo = {}
    for f in arqs:
        r = verificar(f)
        tudo[f.stem] = r
        tot = sum(x["n"] for x in r)
        print(f"{f.stem}: {len(r)} pares, {tot} vértices furando" + ("" if not r else f", pior {max(x['prof_max'] for x in r)}% da altura"))
        if a.verbose:
            for x in r:
                print("   ", x)
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(tudo, indent=1))


if __name__ == "__main__":
    main()
