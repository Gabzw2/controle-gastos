#!/usr/bin/env python3
"""Linhas internas (ink lines) para os mascotes toon: etapa entre o modelo estático e o esqueleto.

Uso (venv com bpy; so usa numpy/PIL/mathutils):
    /tmp/bvenv/bin/python linhas_internas.py ENTRADA.glb|PASTA -o SAIDA.glb|PASTA [--largura 0.009] [--sem-vincos] [-v]

O contorno "inverted hull" só desenha a silhueta de cada peça. Entre regiões de cor diferentes dentro da mesma
peça (barriga x corpo, listras, gola x camisa, máscara x cabeça, manchas) não havia traço nenhum, e a cor parecia
"vazar". Aqui, para cada malha visível (`*_corpo`, `cabeca`, `mao`...; nunca `contorno_*` e `olho_*`):

 1. solda os vértices coincidentes (o glb divide vértices por UV) e acha as ARESTAS DE FRONTEIRA: arestas entre
    faces de linhas de paleta diferentes (linha = floor(v * linhas); a UV v codifica a linha), bordas abertas
    (aresta de uma face só: barra de camisa, punho, gola) e vincos acentuados (> 65 graus, mesma cor);
 2. descarta as arestas escondidas dentro de outra peça (raio de cada ponto ao longo da normal bate em outra
    superfície a menos de ~3% da altura: o casco/roupa já cobre) e polilinhas minúsculas (ruído);
 3. encadeia as arestas em polilinhas (junções de grau > 2 terminam a cadeia, ciclos viram laços fechados),
    suaviza (Laplaciano leve, extremos fixos) e simplifica (Douglas-Peucker, tolerância 0,12% da altura);
 4. gera FITAS pretas (largura ~0,9% da altura, levantadas ~0,2% ao longo da normal da superfície, com junta em
    esquadro nas curvas e prolongamento de meia largura nas pontas para fechar as junções) na MESMA malha, com a
    UV apontando para uma linha PRETA da rampa (a última linha da textura, que nenhuma espécie usa, é pintada de
    preto puro no PNG embutido). As fitas são faces como as outras: o esqueleto as deforma junto (veja
    `esqueleto_toon.py`, que as separa para a análise de ilhas e depois as religa à peça com pesos por
    proximidade).

Também corrige o sampler do glb: minFilter NEAREST (9728), sem mipmap. Com 9984 (NEAREST_MIPMAP_NEAREST) o
Filament usa mipmaps quando o mascote aparece pequeno e as linhas de 8 px da rampa se misturam (cor vazando entre
regiões). As UVs ficam no CENTRO de cada linha (v = (linha+0,5)/linhas) e u em [0,1] com borda em clamp.
"""
import argparse
import io
import json
import pathlib
import struct
import sys

import numpy as np
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
LINHA_PX = 8
NEAREST = 9728

PADRAO = dict(largura=0.009, lift=0.0022, vinco=0.0, tol_dp=0.0012, min_cadeia=0.014, oculta_dist=0.03,
              contato_ang=50.0, contato_min=0.0025, contato_max=0.02, contato_diag=0.06, contato_cadeia=0.03)


# ---------------------------------------------------------------------------------------------------
# E/S glb (sem bpy)
# ---------------------------------------------------------------------------------------------------
def ler_glb(caminho):
    b = pathlib.Path(caminho).read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    js = json.loads(b[20:20 + n])
    off = 20 + n
    n2 = struct.unpack("<I", b[off:off + 4])[0]
    return js, b[off + 8: off + 8 + n2]


def escrever_glb(caminho, js, bin_):
    j = json.dumps(js, separators=(",", ":")).encode()
    j += b" " * ((-len(j)) % 4)
    bin_ += b"\0" * ((-len(bin_)) % 4)
    tot = 12 + 8 + len(j) + 8 + len(bin_)
    data = (struct.pack("<III", 0x46546C67, 2, tot) + struct.pack("<II", len(j), 0x4E4F534A) + j
            + struct.pack("<II", len(bin_), 0x004E4942) + bin_)
    pathlib.Path(caminho).write_bytes(data)
    return len(data)


_DT = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1", 5122: "<i2", 5120: "i1"}
_NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def ler_acessor(js, bin_, i):
    a = js["accessors"][i]
    v = js["bufferViews"][a["bufferView"]]
    nc = _NC[a["type"]]
    dt = _DT[a["componentType"]]
    esz = np.dtype(dt).itemsize
    stride = v.get("byteStride", nc * esz)
    off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    n = a["count"]
    raw = np.frombuffer(bin_, np.uint8, count=(n - 1) * stride + nc * esz, offset=off)
    return np.lib.stride_tricks.as_strided(raw, shape=(n, nc * esz), strides=(stride, 1)).copy().view(dt).reshape(n, nc)


def forcar_nearest(js):
    """Sampler final NEAREST/NEAREST (sem mipmap), clamp. Devolve True se mudou algo."""
    novo = [dict(magFilter=NEAREST, minFilter=NEAREST, wrapS=33071, wrapT=33071)]
    mudou = js.get("samplers") != novo
    if js.get("textures"):
        js["samplers"] = novo
        for t in js["textures"]:
            t["sampler"] = 0
    return mudou


def imagem_bytes(js, bin_):
    v = js["bufferViews"][js["images"][0]["bufferView"]]
    return bin_[v.get("byteOffset", 0): v.get("byteOffset", 0) + v["byteLength"]]


def linha_tinta(js, bin_, tinta=(0, 0, 0)):
    """(png RGB pintado, numero de linhas, linha da tinta). A tinta é a última linha da rampa (livre = magenta)."""
    img = Image.open(io.BytesIO(imagem_bytes(js, bin_))).convert("RGB")
    W, H = img.size
    nl = H // LINHA_PX
    r = nl - 1
    px = img.load()
    cor = px[3, H - 1 - (r * LINHA_PX + 3)]
    if cor not in ((255, 0, 255), (0, 0, 0)):
        raise SystemExit(f"a última linha da rampa ({r}) não está livre: {cor}")
    for x in range(W):
        for y in range(LINHA_PX):
            px[x, H - 1 - (r * LINHA_PX + y)] = tinta
    return img, nl, r


# ---------------------------------------------------------------------------------------------------
# Geometria
# ---------------------------------------------------------------------------------------------------
def normais_faces(P, T):
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    return n


def douglas_peucker(Q, tol, fechado=False):
    """Índices mantidos de uma polilinha (Q: n x 3)."""
    n = len(Q)
    if n <= 2:
        return list(range(n))
    keep = np.zeros(n, bool)
    keep[0] = keep[-1] = True
    pilha = [(0, n - 1)]
    while pilha:
        i, j = pilha.pop()
        if j - i < 2:
            continue
        a, b = Q[i], Q[j]
        d = b - a
        L = np.linalg.norm(d)
        seg = Q[i + 1:j] - a
        if L < 1e-9:
            dist = np.linalg.norm(seg, axis=1)
        else:
            dist = np.linalg.norm(np.cross(seg, d / L), axis=1)
        k = int(np.argmax(dist))
        if dist[k] > tol:
            keep[i + 1 + k] = True
            pilha += [(i, i + 1 + k), (i + 1 + k, j)]
    return list(np.nonzero(keep)[0])


def cadeias(arestas):
    """Encadeia arestas (pares de vértices soldados) em polilinhas. Devolve lista de (ids, fechada)."""
    adj = {}
    for k, (a, b) in enumerate(arestas):
        adj.setdefault(int(a), []).append((int(b), k))
        adj.setdefault(int(b), []).append((int(a), k))
    usada = np.zeros(len(arestas), bool)
    saida = []

    def andar(v0, v1, k0):
        ids = [v0, v1]
        usada[k0] = True
        atual, anterior = v1, v0
        while len(adj[atual]) == 2:
            prox = [(w, k) for w, k in adj[atual] if not usada[k]]
            if not prox:
                break
            w, k = prox[0]
            usada[k] = True
            ids.append(w)
            anterior, atual = atual, w
            if w == ids[0]:
                break
        return ids

    for v, lst in adj.items():
        if len(lst) != 2:  # pontas e junções
            for w, k in lst:
                if not usada[k]:
                    saida.append((andar(v, w, k), False))
    for k, (a, b) in enumerate(arestas):  # ciclos puros
        if not usada[k]:
            ids = andar(int(a), int(b), k)
            saida.append((ids, ids[0] == ids[-1]))
    return saida



def componentes(nw, T):
    """Rótulo de componente conexo por vértice soldado."""
    pai = np.arange(nw)

    def raiz(a):
        while pai[a] != a:
            pai[a] = pai[pai[a]]
            a = pai[a]
        return a
    for t in T:
        r0 = raiz(t[0])
        for k in (1, 2):
            r = raiz(t[k])
            if r != r0:
                pai[r] = r0
    return np.array([raiz(i) for i in range(nw)])


class ContatoOutros:
    """Distância (e normal) de um vértice à superfície de OUTRAS componentes da malha (BVH por componente)."""

    def __init__(self, Pw, T, comp):
        import bpy  # noqa: F401
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        self.Pw, self.comp, self.V = Pw, comp, Vector
        self.bvh = {}
        self.caixa = {}
        por = {}
        for t in T:
            por.setdefault(int(comp[t[0]]), []).append(t)
        for c, ts in por.items():
            usados = sorted({int(i) for t in ts for i in t})
            mp = {v: k for k, v in enumerate(usados)}
            self.bvh[c] = BVHTree.FromPolygons([tuple(map(float, Pw[v])) for v in usados],
                                               [tuple(mp[int(i)] for i in t) for t in ts])
            q = Pw[usados]
            self.caixa[c] = (q.min(0), q.max(0))
        self.cache = {}

    def perto(self, v, maxd):
        """(distância, normal da superfície mais próxima) ou (1e9, None)."""
        if v in self.cache:
            return self.cache[v]
        p = self.Pw[v]
        melhor = (1e9, None)
        for c, bvh in self.bvh.items():
            if c == self.comp[v]:
                continue
            lo, hi = self.caixa[c]
            if np.any(p < lo - maxd) or np.any(p > hi + maxd):
                continue
            r = bvh.find_nearest(self.V(map(float, p)), maxd)
            if r[0] is not None and r[3] < melhor[0]:
                melhor = (r[3], np.array(r[1], float))
        self.cache[v] = melhor
        return melhor


def fitas_de(cs, Pw, Nl, Dl, prm, nl, v_uv, base_off, outward):
    """Gera vértices/triângulos das fitas para as cadeias `cs` (lista de (ids, fechada)).
    Nl = normal de levantamento por vértice soldado; Dl = direção "para fora" (só `outward`: fita encostada na borda de um
    decalque, estendendo-se para FORA dela, como faria um casco)."""
    meia = prm["largura"] / 2
    vout, uvout, tout = [], [], []
    nch = 0
    for ids, fechada in cs:
        ids = list(ids)
        Q = Pw[ids].copy()
        comp = float(np.linalg.norm(np.diff(Q, axis=0), axis=1).sum())
        minimo = prm["contato_cadeia"] if outward else prm["min_cadeia"]
        if comp < minimo and not (fechada and comp > 0.5 * minimo):
            continue
        N = Nl[ids]
        D = Dl[ids] if outward else None
        if fechada:
            Qc, Nc = Q[:-1], N[:-1]
            Dc = D[:-1] if outward else None
        else:
            Qc, Nc, Dc = Q, N, D
        # suaviza (Laplaciano, extremos fixos; laço fechado: todos livres)
        # (Taubin: passo lambda>0 e passo mu<0 alternados, para o laço não encolher)
        for lam in (0.5, -0.53, 0.5, -0.53):
            if len(Qc) < 3:
                break
            if fechada:
                Qc = Qc + lam * (0.5 * (np.roll(Qc, 1, 0) + np.roll(Qc, -1, 0)) - Qc)
            else:
                Qn = Qc.copy()
                Qn[1:-1] = Qc[1:-1] + lam * (0.5 * (Qc[:-2] + Qc[2:]) - Qc[1:-1])
                Qc = Qn
        # simplifica
        if fechada:
            q2 = np.vstack([Qc, Qc[:1]])
            k = douglas_peucker(q2, prm["tol_dp"])
            if len(k) < 4:
                k = [0, len(q2) // 3, 2 * len(q2) // 3, len(q2) - 1]
            sel = [i for i in k if i < len(Qc)]
        else:
            sel = douglas_peucker(Qc, prm["tol_dp"])
        Qc, Nc = Qc[sel], Nc[sel]
        if outward:
            Dc = Dc[sel]
        m = len(Qc)
        if m < 2:
            continue
        if fechada:
            tg = np.roll(Qc, -1, 0) - np.roll(Qc, 1, 0)
        else:
            tg = np.zeros_like(Qc)
            tg[1:-1] = Qc[2:] - Qc[:-2]
            tg[0] = Qc[1] - Qc[0]
            tg[-1] = Qc[-1] - Qc[-2]
        tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-12)
        Qe = Qc.copy()
        if not fechada:  # pontas: prolonga meia largura (fecha junções)
            Qe[0] = Qc[0] - tg[0] * meia * 0.9
            Qe[-1] = Qc[-1] + tg[-1] * meia * 0.9
        Nn = Nc - tg * (Nc * tg).sum(1, keepdims=True)
        Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
        S = np.cross(Nn, tg)
        S /= np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-12)
        seg_d = np.diff(np.vstack([Qc, Qc[:1]]) if fechada else Qc, axis=0)
        seg_d /= np.maximum(np.linalg.norm(seg_d, axis=1, keepdims=True), 1e-12)
        esc = np.ones(m)
        if fechada:
            cs_ = np.clip((np.roll(seg_d, 1, 0) * seg_d).sum(1), -1, 1)
            esc = 1.0 / np.clip(np.sqrt((1 + cs_) / 2), 0.6, 1.0)
        elif m > 2:
            cs_ = np.clip((seg_d[:-1] * seg_d[1:]).sum(1), -1, 1)
            esc[1:-1] = 1.0 / np.clip(np.sqrt((1 + cs_) / 2), 0.6, 1.0)
        base = Qe + Nn * prm["lift"]
        if outward:
            Dd = Dc - Nn * (Dc * Nn).sum(1, keepdims=True)
            Dd /= np.maximum(np.linalg.norm(Dd, axis=1, keepdims=True), 1e-12)
            # a fita começa um pouco DENTRO da borda do decalque e vai para fora
            base = base + Dd * (meia * 0.85)
        Lp = base - S * (meia * esc)[:, None]
        Rp = base + S * (meia * esc)[:, None]
        o = base_off + sum(len(x) for x in vout)
        arr = np.empty((2 * m, 3))
        arr[0::2], arr[1::2] = Lp, Rp
        vout.append(arr)
        uvout.append(np.tile([0.5, v_uv], (2 * m, 1)))
        nseg = m if fechada else m - 1
        for i in range(nseg):
            j = (i + 1) % m
            l0, r0, l1, r1 = o + 2 * i, o + 2 * i + 1, o + 2 * j, o + 2 * j + 1
            tout.append((l0, l1, r1))
            tout.append((l0, r1, r0))
        nch += 1
    return vout, uvout, tout, nch


def construir_tinta(P, UV, T, nl, linha_tinta_idx, prm, ocultador=None, verbose=False):
    """Devolve (verts, uvs, tris, stats) das fitas para a malha (P, UV, T). Coordenadas = as do glb."""
    chave = np.round(P * 1e5).astype(np.int64)
    uniq, inv = np.unique(chave, axis=0, return_inverse=True)
    inv = inv.ravel()
    nw = len(uniq)
    Pw = np.zeros((nw, 3))
    Pw[inv] = P
    Tw = inv[T]
    ok = (Tw[:, 0] != Tw[:, 1]) & (Tw[:, 1] != Tw[:, 2]) & (Tw[:, 0] != Tw[:, 2])
    # linha da paleta de cada face (v do glTF = 1 - v_blender; v_blender = (linha + 0.5) / nl)
    vb = 1.0 - UV[T[:, 0], 1]
    linha = np.floor(vb * nl + 1e-6).astype(np.int32)
    Nf = normais_faces(Pw, Tw)
    area = np.linalg.norm(Nf, axis=1)
    ok &= area > 1e-12
    Nu = Nf / np.maximum(area, 1e-12)[:, None]
    Nv = np.zeros((nw, 3))  # normais suaves por vértice soldado (ponderadas por área)
    for k in range(3):
        np.add.at(Nv, Tw[ok, k], Nf[ok])
    Nv /= np.maximum(np.linalg.norm(Nv, axis=1, keepdims=True), 1e-12)
    fi = np.nonzero(ok)[0]
    E = np.concatenate([Tw[fi][:, [0, 1]], Tw[fi][:, [1, 2]], Tw[fi][:, [2, 0]]])
    F = np.concatenate([fi, fi, fi])
    lo, hi = E.min(1), E.max(1)
    cod = lo.astype(np.int64) * nw + hi
    ordem = np.argsort(cod, kind="stable")
    cod_s, F_s = cod[ordem], F[ordem]
    ini = np.r_[0, np.nonzero(np.diff(cod_s))[0] + 1]
    fim = np.r_[ini[1:], len(cod_s)]
    cnt = fim - ini
    tipos = {"cor": [], "borda": [], "vinco": [], "contato": []}
    cos_lim = np.cos(np.radians(prm["vinco"])) if prm["vinco"] else None
    cos_ct = np.cos(np.radians(prm["contato_ang"])) if prm["contato_ang"] else None
    comp = componentes(nw, Tw[ok])
    cdiag = {}
    for c_ in np.unique(comp):
        q = Pw[comp == c_]
        cdiag[c_] = float(np.linalg.norm(q.max(0) - q.min(0)))
    contato = ContatoOutros(Pw, Tw[ok], comp) if cos_ct is not None else None
    Nl = Nv.copy()  # normal de levantamento por vértice (arestas de contato: normal da face de CIMA)
    Dl = np.zeros((nw, 3))  # direção para fora da borda do decalque
    Ncont = np.zeros((nw, 3))
    # centro do personagem em x/z (para a direção "para fora" de cada ponto)
    eixo = np.array([float(np.median(Pw[:, 0])), 0.0, float(np.median(Pw[:, 2]))])
    candidatos = []  # arestas de vinco de componentes grandes o bastante: (a, b, f1, f2)
    for s, e, c in zip(ini, fim, cnt):
        a, b = int(cod_s[s] // nw), int(cod_s[s] % nw)
        if c == 1:
            if linha[F_s[s]] != linha_tinta_idx:
                tipos["borda"].append((a, b))
        elif c == 2:
            f1, f2 = F_s[s], F_s[s + 1]
            if linha[f1] == linha_tinta_idx or linha[f2] == linha_tinta_idx:
                continue
            if linha[f1] != linha[f2]:
                tipos["cor"].append((a, b))
            elif cos_lim is not None and float(Nu[f1] @ Nu[f2]) < cos_lim:
                tipos["vinco"].append((a, b))
            elif cos_ct is not None and float(Nu[f1] @ Nu[f2]) < cos_ct and cdiag[comp[a]] >= prm["contato_diag"]:
                candidatos.append((a, b, f1, f2))

    def distancias(a, b):
        da, na_ = contato.perto(a, prm["contato_max"])
        db, nb_ = contato.perto(b, prm["contato_max"])
        ok_ = prm["contato_min"] <= da <= prm["contato_max"] and prm["contato_min"] <= db <= prm["contato_max"]
        return ok_, na_, nb_

    def fora(v):
        d = Pw[v] - eixo
        d[1] = 0.0
        n = np.linalg.norm(d)
        return d / n if n > 1e-9 else d

    # vincos de decalques/peças finas que repousam sobre outra superfície (borda de barriga, bochecha, mancha...):
    # só a aresta de CIMA (a de baixo encosta na superfície de baixo). Componente "decalque" = >= 60% dos vértices
    # a menos de contato_max de outra superfície; nele, as arestas de cima que falharam no teste de distância
    # (vizinhança de outro decalque/bico) entram pelo teste de orientação (face de cima voltada para fora).
    por_comp = {}
    for cand in candidatos:
        por_comp.setdefault(comp[cand[0]], []).append(cand)
    for cc, lst in por_comp.items():
        res = [(cand, distancias(cand[0], cand[1])) for cand in lst]
        passou = sum(1 for _, r in res if r[0])
        vs = np.nonzero(comp == cc)[0]
        perto_ = sum(1 for v in vs if contato.perto(int(v), prm["contato_max"])[0] <= prm["contato_max"])
        decalque = perto_ >= 0.6 * len(vs)  # a peça repousa sobre outra superfície em quase toda a extensão
        for (a, b, f1, f2), (ok_, na_, nb_) in res:
            if ok_:
                npar = na_ + nb_
                topo = f1 if Nu[f1] @ npar >= Nu[f2] @ npar else f2
            elif decalque:
                ofa = fora(a) + fora(b)
                topo = f1 if Nu[f1] @ ofa >= Nu[f2] @ ofa else f2
                if Nu[topo] @ (ofa / max(np.linalg.norm(ofa), 1e-9)) < 0.25:
                    continue
            else:
                continue
            # vértice da face de cima que NÃO está na aresta -> direção para fora (no plano da face de cima)
            opp = [v for v in Tw[topo] if v != a and v != b]
            if not opp:
                continue
            m = 0.5 * (Pw[a] + Pw[b])
            ed = Pw[b] - Pw[a]
            ed /= max(np.linalg.norm(ed), 1e-12)
            d = m - Pw[opp[0]]
            d -= ed * (d @ ed)
            d -= Nu[topo] * (d @ Nu[topo])
            nd = np.linalg.norm(d)
            if nd < 1e-9:
                continue
            d /= nd
            for v in (a, b):
                Ncont[v] += Nu[topo]
                Dl[v] += d
            tipos["contato"].append((a, b))
    for v in np.nonzero(np.linalg.norm(Ncont, axis=1) > 0)[0]:
        Nl[v] = Ncont[v] / np.linalg.norm(Ncont[v])
    stats = {k: len(v) for k, v in tipos.items()}
    grupos = {"normal": list(dict.fromkeys(tipos["cor"] + tipos["borda"] + tipos["vinco"])),
              "contato": list(dict.fromkeys(tipos["contato"]))}
    if not grupos["normal"] and not grupos["contato"]:
        return None, None, None, dict(stats, arestas=0, cadeias=0, tris=0)
    # --- oculta pontos dentro de outra peça
    escondido = np.zeros(nw, bool)
    if ocultador is not None:
        usados = np.unique(np.array(grupos["normal"] + grupos["contato"]).ravel())
        for v in usados:
            origem = Pw[v] + Nl[v] * (prm["lift"] * 1.6)
            if ocultador(origem, Nl[v], prm["oculta_dist"]):
                escondido[v] = True
    v_uv = 1.0 - (linha_tinta_idx + 0.5) / nl
    vout, uvout, tout, nch = [], [], [], 0
    narest = 0
    for nome, lst in grupos.items():
        vis = [(a, b) for a, b in lst if not (escondido[a] and escondido[b])]
        narest += len(vis)
        if not vis:
            continue
        vo, uo, to, n = fitas_de(cadeias(vis), Pw, Nl, Dl, prm, nl, v_uv, sum(len(x) for x in vout), nome == "contato")
        vout += vo; uvout += uo; tout += to; nch += n
    stats["ocultas"] = len(grupos["normal"]) + len(grupos["contato"]) - narest
    stats["arestas"] = narest
    if not vout:
        return None, None, None, dict(stats, cadeias=0, tris=0)
    V = np.vstack(vout)
    UVn = np.vstack(uvout)
    Tn = np.array(tout, dtype=np.int64)
    stats["cadeias"] = nch
    stats["tris"] = len(Tn)
    stats["verts"] = len(V)
    return V, UVn, Tn, stats


def criar_ocultador(P, T):
    """f(origem, normal, dist) -> True se o raio origem + t*normal (t < dist) bate em alguma face da malha."""
    import bpy  # noqa: F401  (registra mathutils)
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([tuple(map(float, p)) for p in P], [tuple(map(int, t)) for t in T])

    def f(origem, n, dist):
        h = bvh.ray_cast(Vector(map(float, origem)), Vector(map(float, n)), dist)
        return h[0] is not None
    return f


# ---------------------------------------------------------------------------------------------------
def processar(entrada, saida, prm=None, verbose=False, cor=(0, 0, 0)):
    prm = dict(PADRAO, **(prm or {}))
    js, bin_ = ler_glb(entrada)
    img, nl, r_tinta = linha_tinta(js, bin_, cor)
    total = {}
    novos = []  # (accessor_index_pos, uv, idx, V, UV, T)
    for nd in js["nodes"]:
        nome = nd["name"]
        if "mesh" not in nd or nome.startswith(("contorno_", "olho_")):
            continue
        pr = js["meshes"][nd["mesh"]]["primitives"][0]
        if "TEXCOORD_0" not in pr["attributes"]:
            continue
        P = ler_acessor(js, bin_, pr["attributes"]["POSITION"]).astype(np.float64)
        UV = ler_acessor(js, bin_, pr["attributes"]["TEXCOORD_0"]).astype(np.float64)
        T = ler_acessor(js, bin_, pr["indices"]).reshape(-1, 3).astype(np.int64)
        oc = criar_ocultador(P, T)
        V, UVn, Tn, st = construir_tinta(P, UV, T, nl, r_tinta, prm, oc, verbose)
        total[nome] = st
        if V is None:
            continue
        novos.append((pr, P, UV, T, V, UVn, Tn))
    # reescreve os acessores das malhas alteradas
    bin_ = bytearray(bin_)

    def novo_view(data, alvo):
        js["bufferViews"].append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(data), target=alvo))
        bin_.extend(data + b"\0" * ((-len(data)) % 4))
        return len(js["bufferViews"]) - 1

    for pr, P, UV, T, V, UVn, Tn in novos:
        P2 = np.vstack([P, V]).astype(np.float32)
        UV2 = np.vstack([UV, UVn]).astype(np.float32)
        T2 = np.vstack([T, Tn + len(P)]).astype(np.int64)
        for chave, arr in (("POSITION", P2), ("TEXCOORD_0", UV2)):
            ac = js["accessors"][pr["attributes"][chave]]
            vw = novo_view(arr.tobytes(), 34962)
            nova = dict(bufferView=vw, componentType=5126, count=len(arr), type=ac["type"])
            if chave == "POSITION":
                nova["min"] = [float(x) for x in arr.min(0)]
                nova["max"] = [float(x) for x in arr.max(0)]
            js["accessors"].append(nova)
            pr["attributes"][chave] = len(js["accessors"]) - 1
        grande = len(P2) > 65535
        idx = T2.ravel().astype(np.uint32 if grande else np.uint16)
        vw = novo_view(idx.tobytes(), 34963)
        js["accessors"].append(dict(bufferView=vw, componentType=5125 if grande else 5123, count=len(idx), type="SCALAR"))
        pr["indices"] = len(js["accessors"]) - 1
    # imagem com a linha de tinta pintada
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    data = buf.getvalue()
    js["bufferViews"].append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(data)))
    bin_.extend(data + b"\0" * ((-len(data)) % 4))
    js["images"][0]["bufferView"] = len(js["bufferViews"]) - 1
    forcar_nearest(js)
    bin_ = compactar(js, bytes(bin_))
    tam = escrever_glb(saida, js, bin_)
    return tam, total


def compactar(js, bin_):
    """Remove acessores/bufferViews sem uso (mantém as imagens)."""
    usados = set()
    for m in js["meshes"]:
        for pr in m["primitives"]:
            usados.update(pr["attributes"].values())
            if "indices" in pr:
                usados.add(pr["indices"])
    for an in js.get("animations", []):
        for sm in an["samplers"]:
            usados.update((sm["input"], sm["output"]))
    for sk in js.get("skins", []):
        if "inverseBindMatrices" in sk:
            usados.add(sk["inverseBindMatrices"])
    ordem = sorted(usados)
    macc = {a: i for i, a in enumerate(ordem)}
    accs = [js["accessors"][i] for i in ordem]
    vus = sorted({a["bufferView"] for a in accs if "bufferView" in a} | {im["bufferView"] for im in js.get("images", [])})
    mview, saida, novas = {}, bytearray(), []
    for i in vus:
        v = dict(js["bufferViews"][i])
        ini = v.get("byteOffset", 0)
        v["byteOffset"] = len(saida)
        saida += bin_[ini:ini + v["byteLength"]]
        saida += b"\0" * ((-len(saida)) % 4)
        mview[i] = len(novas)
        novas.append(v)
    for a in accs:
        if "bufferView" in a:
            a["bufferView"] = mview[a["bufferView"]]
    for im in js.get("images", []):
        im["bufferView"] = mview[im["bufferView"]]
    for m in js["meshes"]:
        for pr in m["primitives"]:
            pr["attributes"] = {k: macc[i] for k, i in pr["attributes"].items()}
            if "indices" in pr:
                pr["indices"] = macc[pr["indices"]]
    for an in js.get("animations", []):
        for sm in an["samplers"]:
            sm["input"], sm["output"] = macc[sm["input"]], macc[sm["output"]]
    for sk in js.get("skins", []):
        if "inverseBindMatrices" in sk:
            sk["inverseBindMatrices"] = macc[sk["inverseBindMatrices"]]
    js["accessors"], js["bufferViews"] = accs, novas
    js["buffers"] = [dict(byteLength=len(saida))]
    return bytes(saida)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada")
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--largura", type=float, default=PADRAO["largura"])
    ap.add_argument("--lift", type=float, default=PADRAO["lift"])
    ap.add_argument("--vinco", type=float, default=PADRAO["vinco"], help="graus (ex.: 65); 0 = sem vincos (padrão)")
    ap.add_argument("--sem-vincos", action="store_true")
    ap.add_argument("--sem-contato", action="store_true")
    ap.add_argument("--debug", action="store_true", help="fitas em vermelho (só para depurar)")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    prm = dict(largura=a.largura, lift=a.lift, vinco=0.0 if a.sem_vincos else a.vinco)
    if a.sem_contato:
        prm["contato_ang"] = 0.0
    ent = pathlib.Path(a.entrada)
    if ent.is_dir():
        pares = [(f, pathlib.Path(a.saida) / f.name) for f in sorted(ent.glob("*.glb"))]
    else:
        pares = [(ent, pathlib.Path(a.saida))]
    for f, d in pares:
        d.parent.mkdir(parents=True, exist_ok=True)
        tam, st = processar(f, d, prm, a.verbose, (255, 0, 0) if a.debug else (0, 0, 0))
        print(f"{f.name}: {tam / 1024:.0f} KB", {k: v for k, v in st.items()})


if __name__ == "__main__":
    main()
