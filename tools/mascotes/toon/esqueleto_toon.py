#!/usr/bin/env python3
"""Esqueleto + 13 clipes para os mascotes toon (cartoon com contorno), Blender como módulo `bpy`.

Uso (venv com bpy, veja ../ANIMACOES.md):
    /tmp/bvenv/bin/python esqueleto_toon.py ENTRADA.glb|PASTA [-o SAIDA.glb|PASTA] [--perfil NOME] [-v]

Entrada: glb toon gerado por tools/mascotes/toon/<especie>.py (nome <especie>_<skin>.glb): corpo = malha única
(braços/asas/patas/cauda são ilhas de malha separadas), acessórios = nós, `contorno_*` = cascos invertidos,
olho_e/olho_d, materiais unlit com rampa NEAREST e UVs que codificam o sombreamento.

Saída: o mesmo glb com esqueleto + clipes idle, feliz, acenar, triste, atencao, andar (base) e falar, pensar, surpreso,
comemorar, dormir, bravo, timido (expressão). Peças `mandibula` / `boca` (+ `contorno_*`) ficam rígidas na cabeça, filhas
do nó da peça, para o app animar a transformação (lip-sync). O que o script faz de diferente
do pipeline antigo (animar_blender.py, modelos SDF):
 * pesos por posição, calculados por ILHA da malha (pé/asa/pata/cauda/orelha = ilha que segue o osso do membro;
   o resto segue a coluna por altura). Nada de "automatic weights" (a malha tem partes sobrepostas);
 * `contorno_corpo` recebe os pesos do corpo por proximidade (a ilha do corpo mais próxima de cada ilha do casco);
   contornos de acessórios seguem o osso (ou os pesos) do acessório; olhos presos à cabeça;
 * materiais, textura, sampler NEAREST e UVs são COPIADOS do glb de entrada (o export do Blender só fornece a
   geometria + pele + animações) e conferidos no fim;
 * pesos/juntas são quantizados (ubyte) para caber no orçamento (< 600 KB);
 * perfis por espécie (PERFIS): pescoço de 1-2 ossos (pato), cauda/asa de 2 ossos (dragão), quadrúpedes (patas
   dianteiras = asa_e/asa_d, traseiras = pe_e/pe_d), slime (raiz/corpo/topo), orelhas, amplitudes.
"""
import argparse
import copy
import json
import math
import pathlib
import struct
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
import animar_blender as ab  # noqa: E402  (clipes base, util de sinais, compactação)
import linhas_internas as li  # noqa: E402  (sampler NEAREST; linha de tinta das linhas internas)
sys.path.insert(0, str(AQUI))
import dragao_besta_rig as RG  # noqa: E402  (juntas do dragão-besta)
from animar_blender import (CLIPES, FPS, SUB, Pose, B, K, bpy, coords_mundo, janela, lag, np, vol)  # noqa: E402

# 6 clipes base (animar_blender.CLIPES) + 7 de expressão definidos aqui (falar ... timido)
CLIPES_NOMES = ["idle", "feliz", "acenar", "triste", "atencao", "andar",
                "falar", "pensar", "surpreso", "comemorar", "dormir", "bravo", "timido"]

# ---------------------------------------------------------------------------------------------------
# Perfis por espécie (prefixo do arquivo: <especie>_<skin>.glb). Tudo opcional.
#   pescoco   : ossos de pescoço (0-2) entre a base do pescoço e a cabeça
#   asas      : procura ilhas laterais grandes (asa/braço/nadadeira) -> asa_e/asa_d
#   asa_n     : 1 ou 2 ossos por asa (2 = ponta com follow-through)
#   pes       : pés (ilhas baixas) -> pe_e/pe_d
#   quad      : 4 patas: dianteiras viram asa_*, traseiras pe_*
#   rabo      : 0-2 ossos de cauda (procura uma ilha atrás do corpo)
#   orelhas   : ossos orelha_e/orelha_d (ilhas laterais pequenas na altura da cabeça)
#   slime     : esqueleto raiz/corpo/topo
#   amp       : fator por osso nas rotações de todos os clipes
#   squash    : multiplicador do squash & stretch da raiz;  pulo: multiplicador da altura de pulo
#   asa_caida : fração da inclinação de repouso da asa que o clipe `triste` derruba
# ---------------------------------------------------------------------------------------------------
_PATO = dict(pescoco=2, asas=True, asa_n=1, pes=True, rabo=1, amp={"cabeca": 1.15}, squash=1.0, pulo=1.0)
PERFIS = {
    "pato": _PATO,
    "psicopato": _PATO,
    "pinguim": dict(pescoco=0, asas=True, asa_n=1, pes=True, rabo=0, amp={"asa_e": 0.8, "asa_d": 0.8, "quadril": 1.5, "tronco": 1.3},
                    squash=1.05, pulo=0.9, asa_caida=0.2),
    # dragão-besta (dragao_besta.py): rig explícito lido de dragao_besta_rig.py (7 skins com a mesma postura)
    "dragao": dict(besta=True, pescoco=3, asas=True, asa_n=2, aletas=True, aleta_n=2, pes=True, rabo=4, squash=1.0, pulo=0.65,
                   aleta_k=0.16, yaw_max=12.0, amp={"raiz": 0.75, "tronco": 0.7, "quadril": 0.7, "rabo": 0.45}),
    "slime": dict(slime=True, squash=1.6, pulo=1.2),
    "unicornio": dict(pescoco=1, asas=True, asa_n=1, pes=True, quad=True, rabo=2, orelhas=False, squash=1.0, pulo=1.0),
    "cachorro": dict(pescoco=0, asas=True, asa_n=1, pes=True, rabo=2, orelhas=True, squash=1.0, pulo=1.0),
    "gato": dict(pescoco=0, asas=True, asa_n=1, pes=True, rabo=2, orelhas=True, squash=1.0, pulo=1.0),
    "coruja": dict(pescoco=0, asas=True, asa_n=2, pes=True, rabo=0, amp={"cabeca": 1.3, "asa_e": 0.9, "asa_d": 0.9}, squash=1.0,
                   pulo=1.0, asa_caida=0.5),
}
PADRAO = dict(pescoco=0, asas=True, asa_n=1, pes=True, rabo=1, squash=1.0, pulo=1.0)

# ---------------------------------------------------------------------------------------------------
# Geometria: ilhas e análise
# ---------------------------------------------------------------------------------------------------


def ilhas(o, P=None):
    """Rótulo de ilha por vértice (vértices coincidentes são soldados: o glb divide vértices por UV)."""
    P = coords_mundo(o) if P is None else P
    key = np.round(P * 1e4).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    m = int(inv.max()) + 1
    pai = list(range(m))

    def raiz(a):
        while pai[a] != a:
            pai[a] = pai[pai[a]]
            a = pai[a]
        return a

    for poly in o.data.polygons:
        vs = [int(inv[i]) for i in poly.vertices]
        r0 = raiz(vs[0])
        for a in vs[1:]:
            ra = raiz(a)
            if ra != r0:
                pai[ra] = r0
    rot = np.array([raiz(i) for i in range(m)])
    _, lab_w = np.unique(rot, return_inverse=True)
    return lab_w[inv].astype(np.int32), inv


def suave(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def eixo_pca(Q):
    c = Q.mean(0)
    u, s, vt = np.linalg.svd(Q - c, full_matrices=False)
    return c, vt[0]


def poli(Q, ini, fim, n, ate=0.10):
    """Pontos-junta (n+1) ao longo do eixo ini->fim: média dos vértices nas faixas de t (curva da peça)."""
    u = fim - ini
    L = float(np.linalg.norm(u))
    u = u / max(L, 1e-9)
    t = (Q - ini) @ u / max(L, 1e-9)
    juntas = []
    for k in range(n + 1):
        a = k / n
        if k == 0:
            sel = t <= ate
        elif k == n:
            sel = t >= 1 - ate
        else:
            sel = np.abs(t - a) <= 0.06
        juntas.append(Q[sel].mean(0) if sel.any() else ini + u * L * a)
    return juntas


class Ilha:
    def __init__(self, i, Q):
        self.i = i
        self.Q = Q
        self.mn, self.mx = Q.min(0), Q.max(0)
        self.c = 0.5 * (self.mn + self.mx)
        self.n = len(Q)
        self.ext = float(np.linalg.norm(self.mx - self.mn))


def analisar(corpo, objs, perfil, verbose=False):
    """Detecta ilhas de membros e as juntas da coluna. Coordenadas (x, cima, frente)."""
    if perfil.get("besta"):
        return analisar_besta(corpo, objs, perfil, verbose)
    P = coords_mundo(corpo)
    lab, inv = ilhas(corpo, P)
    H = max(float(coords_mundo(o)[:, 1].max()) for o in objs.values())
    il = [Ilha(i, P[lab == i]) for i in range(int(lab.max()) + 1)]
    info = dict(H=H, P=P, lab=lab, inv=inv, ilhas=il, papeis={}, membros=[])
    slime = perfil.get("slime", False)
    # --- ilha principal (tronco): maior em volume de caixa entre as centrais
    def centrada(a):
        return a.mn[0] < 0.015 * H and a.mx[0] > -0.015 * H
    centrais = [a for a in il if centrada(a)]
    vol_caixa = lambda a: float(np.prod(np.maximum(a.mx - a.mn, 1e-3)))
    tronco_il = max(centrais or il, key=vol_caixa)
    zc = float(np.median(tronco_il.Q[:, 2]))
    info["zc"] = zc
    info["tronco_il"] = tronco_il.i

    if slime:
        info.update(top=float(P[:, 1].max()), neck=0.5 * float(P[:, 1].max()))
        return info

    def usado(a):
        return a.i in info["papeis"]

    def papel(a, nome, lado=None):
        info["papeis"][a.i] = (nome, lado)

    # --- pés / patas baixas
    baixas = [a for a in il if a.i != tronco_il.i and a.mn[1] <= 0.045 * H and a.mx[1] <= 0.30 * H and abs(a.c[0]) >= 0.03 * H
              and a.ext >= 0.03 * H]
    pernas = {}  # (lado, frente?) -> [ilhas]
    if perfil.get("pes", True) or perfil.get("quad", False):
        if perfil.get("quad", False) and baixas:
            zm = float(np.median([a.c[2] for a in baixas]))
            zspan = max(a.c[2] for a in baixas) - min(a.c[2] for a in baixas)
            dividir = zspan > 0.06 * H
        else:
            zm, dividir = 0.0, False
        for a in baixas:
            lado = "e" if a.c[0] > 0 else "d"
            frente = bool(dividir and a.c[2] > zm)
            pernas.setdefault((lado, frente), []).append(a)
    quad = perfil.get("quad", False)
    for (lado, frente), lista in pernas.items():
        Q = np.concatenate([a.Q for a in lista])
        if quad:
            nome = "asa" if frente else "pe"
            topo = float(np.percentile(Q[:, 1], 97))
            cx, cz = float(Q[:, 0].mean()), float(Q[:, 2].mean())
            zf = float(np.percentile(Q[:, 2], 90))
            head = np.array([cx, min(topo, 0.30 * H) - 0.01 * H, cz])
            tail = np.array([cx, 0.012 * H, cz + 0.2 * (zf - cz)])
            modo = "t"
        else:
            nome = "pe"
            cx = float(np.median(Q[:, 0]))
            zf = float(np.percentile(Q[:, 2], 94))
            zb = float(np.percentile(Q[:, 2], 8))
            head = np.array([cx, 0.075 * H, 0.5 * (zf + zb) - 0.02 * H])
            tail = np.array([cx, 0.012 * H, zf])
            modo = "y"
        for a in lista:
            papel(a, nome, lado)
        info["membros"].append(dict(tipo=nome, lado=lado, ilhas=[a.i for a in lista], juntas=[head, tail], modo=modo, n=1,
                                    t0=0.0, t1=0.35, ankle=float(head[1])))
    # --- rabo: ilha alongada atrás do tronco (antes das asas: o rabo do gato é lateral)
    nr = perfil.get("rabo", 0)
    if nr:
        zmin_t = float(tronco_il.mn[2])
        depth = float(tronco_il.mx[2] - tronco_il.mn[2])

        def alongada(a):
            sv = np.linalg.svd(a.Q - a.Q.mean(0), compute_uv=False)
            return sv[0] / max(sv[1], 1e-9)
        cands = [a for a in il if not usado(a) and a.i != tronco_il.i and a.c[2] < zmin_t + 0.35 * depth and a.c[1] < 0.75 * H
                 and a.ext >= 0.10 * H and alongada(a) >= 2.0 and a.mn[1] > 0.04 * H]
        if cands:
            a = min(cands, key=lambda a: a.c[2])
            c, u = eixo_pca(a.Q)
            t = (a.Q - c) @ u
            p0, p1 = c + u * t.min(), c + u * t.max()
            alvo = np.array([0.0, 0.35 * H, float(tronco_il.c[2])])
            if np.linalg.norm(p1 - alvo) < np.linalg.norm(p0 - alvo):
                p0, p1 = p1, p0  # cabeça do osso = ponta mais perto do corpo
            papel(a, "rabo")
            info["membros"].append(dict(tipo="rabo", lado=None, ilhas=[a.i], juntas=poli(a.Q, p0, p1, nr), modo="t", n=nr, t0=0.0, t1=0.3))
        elif verbose:
            print("   aviso: rabo não encontrado")
    # --- asas/braços: ilhas laterais grandes (um por lado), longe do eixo; aletas = asas atrás do tronco (dragão)
    def lateral(lado, sgn, filtro):
        return [a for a in il if not usado(a) and a.i != tronco_il.i and abs(a.c[0]) >= 0.11 * H and a.ext >= 0.07 * H
                and a.c[0] * sgn > 0 and filtro(a)]
    if perfil.get("aletas", False):
        for lado, sgn in (("e", 1), ("d", -1)):
            lista = [a for a in il if not usado(a) and a.i != tronco_il.i and abs(a.c[0]) >= 0.05 * H and a.ext >= 0.08 * H
                     and a.c[0] * sgn > 0 and a.c[2] < zc - 0.10 * H and a.c[1] > 0.2 * H]
            if not lista:
                continue
            a = max(lista, key=lambda a: a.n)
            c, u = eixo_pca(a.Q)
            t = (a.Q - c) @ u
            p0, p1 = c + u * t.min(), c + u * t.max()
            alvo = np.array([0.0, 0.5 * H, zc - 0.15 * H])
            if np.linalg.norm(p1 - alvo) < np.linalg.norm(p0 - alvo):
                p0, p1 = p1, p0
            n = perfil.get("aleta_n", 2)
            papel(a, "aleta", lado)
            info["membros"].append(dict(tipo="aleta", lado=lado, ilhas=[a.i], juntas=poli(a.Q, p0, p1, n), modo="t", n=n, t0=0.0, t1=0.3))
    if perfil.get("asas", True) and not quad:
        neck_guess = 0.52 * H
        for lado, sgn in (("e", 1), ("d", -1)):
            lista = lateral(lado, sgn, lambda a: True)
            if not lista:
                continue
            a = max(lista, key=lambda a: a.n)
            c, u = eixo_pca(a.Q)
            t = (a.Q - c) @ u
            p0, p1 = c + u * t.min(), c + u * t.max()
            alvo = np.array([0.0, 0.9 * neck_guess, zc])
            if np.linalg.norm(p1 - alvo) < np.linalg.norm(p0 - alvo):
                p0, p1 = p1, p0
            n = perfil.get("asa_n", 1)
            papel(a, "asa", lado)
            info["membros"].append(dict(tipo="asa", lado=lado, ilhas=[a.i], juntas=poli(a.Q, p0, p1, n), modo="t", n=n,
                                        t0=0.0, t1=0.35))
    # --- coluna: pescoço / cabeça pela largura das ilhas centrais (sem membros)
    usadas = {a.i for a in il if usado(a)}
    V = P[np.isin(lab, list(usadas), invert=True)]
    ys = np.arange(0.0, H + 1e-6, 0.01 * H)
    w = np.zeros(len(ys))
    for a_ in il:  # perfil de largura = envelope dos perfis de cada ilha (interpolado dentro da faixa de y da ilha)
        if a_.i in usadas or a_.ext < 0.04 * H:
            continue
        wi = np.full(len(ys), -1.0)
        for i, y in enumerate(ys):
            if y < a_.mn[1] - 0.012 * H or y > a_.mx[1] + 0.012 * H:
                continue
            sel = np.abs(a_.Q[:, 1] - y) < 0.012 * H
            if sel.any():
                wi[i] = np.abs(a_.Q[sel, 0]).max()
        pre = wi >= 0
        if pre.sum() >= 2:
            dentro = (ys >= a_.mn[1]) & (ys <= a_.mx[1])
            wi[dentro] = np.interp(ys[dentro], ys[pre], wi[pre])
        w = np.maximum(w, np.where(wi >= 0, wi, 0))
    ws = np.convolve(np.pad(w, 3, mode="edge"), np.ones(7) / 7, mode="valid")
    n_ = len(ys)
    lo, hi = int(0.10 * n_), int(0.55 * n_)
    it = lo + int(np.argmax(ws[lo:hi]))
    r0, r1 = max(it + 4, int(0.40 * n_)), int(0.80 * n_)
    neck = 0.55 * H
    base = head = None
    if r1 > r0 + 2:
        topo_i = int(0.97 * n_)
        razao = [ws[k] / max(min(ws[it:k + 1].max(), ws[k:topo_i].max()), 1e-6) for k in range(r0, r1)]
        im = r0 + int(np.argmin(razao))
        if razao[im - r0] < 0.85:
            neck = float(ys[im])
            lim = ws[im] * 1.18
            ib = im
            while ib > it and ws[ib] < lim:
                ib -= 1
            ih2 = im
            while ih2 < topo_i - 1 and ws[ih2] < lim:
                ih2 += 1
            base = max(float(ys[min(ib + 1, im)]), neck - 0.12 * H)
            head = min(float(ys[max(ih2 - 1, im)]), neck + 0.12 * H)
    neck = float(np.clip(neck, 0.30 * H, 0.70 * H))
    npes = perfil.get("pescoco", 0)
    if base is None or head is None or head - base < 0.05 * H or npes == 0:
        base = head = neck
        npes = 0
    elif head - base < 0.10 * H:
        npes = min(npes, 1)
    topo = float(V[:, 1].max())
    info.update(neck=neck, base=base, head=head, npes=npes, top=topo)
    # --- orelhas: ilhas laterais pequenas na altura da cabeça
    if perfil.get("orelhas", False):
        cands = [a for a in il if not usado(a) and a.i != tronco_il.i and abs(a.c[0]) >= 0.05 * H and a.c[1] >= head and a.ext >= 0.05 * H]
        for lado, sgn in (("e", 1), ("d", -1)):
            lista = [a for a in cands if a.c[0] * sgn > 0]
            if not lista:
                continue
            a = max(lista, key=lambda a: a.n)
            c, u = eixo_pca(a.Q)
            t = (a.Q - c) @ u
            p0, p1 = c + u * t.min(), c + u * t.max()
            alvo = np.array([0.0, 0.5 * (head + topo), zc])
            if np.linalg.norm(p1 - alvo) < np.linalg.norm(p0 - alvo):
                p0, p1 = p1, p0
            papel(a, "orelha", lado)
            info["membros"].append(dict(tipo="orelha", lado=lado, ilhas=[a.i], juntas=poli(a.Q, p0, p1, 1), modo="t", n=1, t0=0.0, t1=0.3))
    # repouso das asas: ângulo em relação a "para baixo"
    info["asa_rest"] = {}
    for m in info["membros"]:
        if m["tipo"] == "asa":
            d = m["juntas"][-1] - m["juntas"][0]
            info["asa_rest"][m["lado"]] = float(math.degrees(math.atan2(abs(d[0]), max(-d[1], 1e-6))))
    if verbose:
        print(f"   H={H:.3f} zc={zc:.3f} ilhas={len(il)} neck={neck:.3f} base={base:.3f} cabeça={head:.3f} topo={topo:.3f} npes={npes}")
        for m in info["membros"]:
            print("   membro", m["tipo"], m["lado"], "ilhas", m["ilhas"], "juntas", [[round(float(x), 3) for x in j] for j in m["juntas"]])
        print("   repouso das asas (graus):", {k: round(v) for k, v in info["asa_rest"].items()})
    return info


# ---------------------------------------------------------------------------------------------------
# Dragão-besta: rig explícito (juntas em dragao_besta_rig.py, mesmas nas 7 skins). Cada ilha da malha é atribuída à
# cadeia de ossos mais próxima do seu centro (espinha, asa, pata dianteira, pata traseira, cauda).
# ---------------------------------------------------------------------------------------------------
def _dist_poli(Q, pts):
    """Distância mínima de cada ponto de Q (n,3) à polilinha pts."""
    d = np.full(len(Q), 1e9)
    for a, b in zip(pts[:-1], pts[1:]):
        ab = b - a
        t = np.clip(((Q - a) @ ab) / max(float(ab @ ab), 1e-12), 0, 1)
        d = np.minimum(d, np.linalg.norm(Q - (a + t[:, None] * ab), axis=1))
    return d


def param_poli(Q, pts):
    """Parâmetro t em [0,1] (fração do comprimento) do ponto mais próximo de cada ponto de Q sobre a polilinha pts."""
    seg = [np.linalg.norm(b - a) for a, b in zip(pts[:-1], pts[1:])]
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    best = np.full(len(Q), 1e9)
    tt = np.zeros(len(Q))
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        ab = b - a
        t = np.clip(((Q - a) @ ab) / max(float(ab @ ab), 1e-12), 0, 1)
        d = np.linalg.norm(Q - (a + t[:, None] * ab), axis=1)
        m = d < best
        best = np.where(m, d, best)
        tt = np.where(m, cum[k] + t * seg[k], tt)
    return tt / cum[-1], cum / cum[-1]


def coord_espinha(P, info):
    """Coordenada s (comprimento de arco) da projeção de cada ponto na polilinha da coluna (plano y-z), ou y."""
    poli = info.get("esp_poli")
    if poli is None:
        return P[:, 1]
    A = np.array(poli)[:, 1:]  # (y, z)
    Q = P[:, 1:]
    seg = [np.linalg.norm(b - a) for a, b in zip(A[:-1], A[1:])]
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    best = np.full(len(Q), 1e9)
    ss = np.zeros(len(Q))
    for k, (a, b) in enumerate(zip(A[:-1], A[1:])):
        ab = b - a
        t = np.clip(((Q - a) @ ab) / max(float(ab @ ab), 1e-12), 0, 1)
        d = np.linalg.norm(Q - (a + t[:, None] * ab), axis=1)
        m = d < best
        best = np.where(m, d, best)
        ss = np.where(m, cum[k] + t * seg[k], ss)
    return ss


def analisar_besta(corpo, objs, perfil, verbose=False):
    E = RG.ESC
    S = lambda p: np.array(p, float) * E  # noqa: E731
    P = coords_mundo(corpo)
    lab, inv = ilhas(corpo, P)
    H = max(float(coords_mundo(o)[:, 1].max()) for o in objs.values())
    il = [Ilha(i, P[lab == i]) for i in range(int(lab.max()) + 1)]
    info = dict(H=H, P=P, lab=lab, inv=inv, ilhas=il, papeis={}, membros=[])
    cab_dir = RG.cabeca_dir()
    jq, jm, jp = S(RG.QUADRIL), S(RG.MEIO), S(RG.PEITO)
    n1, n2, jh = S(RG.PESC[1]), S(RG.PESC[2]), S(RG.PESC[3])
    ponta_cab = jh + np.array(cab_dir) * 0.62 * E
    espinha = [jq, jm, jp, n1, n2, jh, ponta_cab]
    info["esp_poli"] = espinha
    seg = [np.linalg.norm(b - a) for a, b in zip(espinha[:-1], espinha[1:])]
    # coordenada s só no plano y-z: comprimentos de arco no plano
    segyz = [np.linalg.norm((b - a)[1:]) for a, b in zip(espinha[:-1], espinha[1:])]
    cum = np.concatenate([[0.0], np.cumsum(segyz)])
    info["juntas_esp"] = [float(c) for c in cum[1:6]]
    info["largura_esp"] = [0.045 * H, 0.04 * H, 0.03 * H, 0.03 * H, 0.03 * H]
    info["espinha"] = [(n, 0.0) for n in ("quadril", "tronco", "pescoco", "pescoco2", "pescoco3", "cabeca")]
    info["cabeca_osso"] = "cabeca"
    info["zc"] = float(jm[2])
    info["neck"] = float(jp[1])
    info["head"] = float(jh[1] - 0.05 * H)
    info["base"] = float(jp[1])
    info["top"] = float(H)
    info["npes"] = 3
    info["osso_espinha"] = [("quadril", jq, jm, "raiz"), ("tronco", jm, jp, "quadril"), ("pescoco", jp, n1, "tronco"),
                            ("pescoco2", n1, n2, "pescoco"), ("pescoco3", n2, jh, "pescoco2"), ("cabeca", jh, ponta_cab, "pescoco3")]
    # cadeias de membros (juntas finais)
    cadeias = {}

    def lado_(sgn):
        return lambda p: np.array([p[0] * sgn, p[1], p[2]])
    chains_cls = {}   # chave -> lista de polilinhas para classificar ilhas
    for lado, sgn in (("e", 1), ("d", -1)):
        X = lambda p, sgn=sgn: S((p[0] * sgn, p[1], p[2]))  # noqa: E731
        br = [X(p) for p in RG.BRACO]
        asa_r, asa_c, asa_p = X(RG.ASA["raiz"]), X(RG.ASA["cot"]), X(RG.ASA["pulso"])
        pts = [X(p) for p in RG.ASA_PONTAS]
        tipmid = asa_p + (np.mean(pts, axis=0) - asa_p) * 0.62
        pe = [X(p) for p in RG.PERNA]
        cadeias[("asa", lado)] = dict(tipo="asa", lado=lado, juntas=[br[0], br[1], br[3]], n=2, t0=0.0, t1=0.30, bw=0.12)
        cadeias[("aleta", lado)] = dict(tipo="aleta", lado=lado, juntas=[asa_r, asa_p, tipmid], n=2, t0=0.0, t1=0.22, bw=0.10)
        cadeias[("pe", lado)] = dict(tipo="pe", lado=lado, juntas=[pe[0], pe[2], pe[4]], n=2, t0=0.0, t1=0.34, bw=0.10)
        chains_cls[("asa", lado)] = [br]
        chains_cls[("aleta", lado)] = [[asa_r, asa_c, asa_p]] + [[asa_p, t] for t in pts] + [[X(RG.ASA_FLANCO), asa_r]]
        chains_cls[("pe", lado)] = [pe]
    cj = [S(RG.CAUDA[i]) for i in RG.CAUDA_OSSOS]
    cadeias[("rabo", None)] = dict(tipo="rabo", lado=None, juntas=cj, n=4, t0=0.0, t1=0.16, bw=0.10)
    chains_cls[("rabo", None)] = [[S(p) for p in RG.CAUDA]]
    chains_cls[("espinha", None)] = [espinha]
    # atribuição: cada ilha à cadeia mais próxima do centro (todas as ilhas pertencem a alguma)
    grupos = {k: [] for k in chains_cls}
    for a in il:
        c = np.array([a.c])
        # centro "ponderado": média dos vértices (mais robusto que a caixa para peças curvas como a cauda)
        c = a.Q.mean(0, keepdims=True)
        dist = {k: min(float(_dist_poli(c, np.array(pl))[0]) for pl in pls) for k, pls in chains_cls.items()}
        # espinha tem leve vantagem (peças centrais)
        dist[("espinha", None)] *= 0.9
        dist[("rabo", None)] *= 0.55   # a ponta da cauda sobe perto do flanco da asa: fica no rabo
        k = min(dist, key=dist.get)
        grupos[k].append(a.i)
    for k, lista in grupos.items():
        if k[0] == "espinha":
            continue
        cfg = dict(cadeias[k])
        if not lista:
            continue
        j = cfg["juntas"]
        _, cum_ = param_poli(np.array([j[0]]), j)
        cfg.update(ilhas=lista, modo="t", poli=True, cortes=[float(x) for x in cum_[1:-1]])
        info["membros"].append(cfg)
        for i in lista:
            info["papeis"][i] = (cfg["tipo"], cfg["lado"])
    esp_il = grupos[("espinha", None)]
    info["tronco_il"] = max(esp_il, key=lambda i: il[i].n) if esp_il else 0
    info["asa_rest"] = {"e": 0.0, "d": 0.0}
    if verbose:
        print(f"   [besta] H={H:.3f} ilhas={len(il)} espinha={len(esp_il)} " +
              " ".join(f"{k[0]}{k[1] or ''}={len(v)}" for k, v in grupos.items() if k[0] != "espinha"))
    return info


# ---------------------------------------------------------------------------------------------------
# Armature
# ---------------------------------------------------------------------------------------------------
def nomes_membro(m):
    s = "_" + m["lado"] if m["lado"] else ""
    base = m["tipo"]
    if m["tipo"] == "rabo":
        return ["rabo"] + [f"rabo{k + 1}" for k in range(1, m["n"])]
    if m["n"] == 1:
        return [base + s]
    return [base + s] + [f"{base}{k + 1}{s}" for k in range(1, m["n"])]


def criar_armature(nome, info, perfil):
    H, zc = info["H"], info["zc"]
    data = bpy.data.armatures.new("Armature")
    arm = bpy.data.objects.new(nome, data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = data.edit_bones
    ordem = []

    def osso(n, a, b, pai=None):
        e = eb.new(n)
        e.head, e.tail = B(*a), B(*b)
        e.use_connect = False
        if pai:
            e.parent = eb[pai]
        ordem.append(n)

    osso("raiz", (0, 0, zc), (0, 0.07 * H, zc))
    if perfil.get("besta"):
        for n_, a_, b_, p_ in info["osso_espinha"]:
            osso(n_, tuple(a_), tuple(b_), p_)
        for m in info["membros"]:
            ns = nomes_membro(m)
            m["ossos"] = ns
            pj = {"asa": "tronco", "aleta": "tronco", "pe": "raiz", "rabo": "quadril"}[m["tipo"]]
            for k, nn in enumerate(ns):
                osso(nn, tuple(m["juntas"][k]), tuple(m["juntas"][k + 1]), pj)
                pj = nn
        bpy.ops.object.mode_set(mode="OBJECT")
        for b in data.bones:
            b.use_deform = True
        data.display_type = "STICK"
        info["nomes"] = ordem
        return arm
    espinha = []
    if perfil.get("slime"):
        topo = info["top"]
        osso("corpo", (0, 0.02 * H, zc), (0, 0.5 * topo, zc), "raiz")
        osso("topo", (0, 0.5 * topo, zc), (0, 0.97 * topo, zc), "corpo")
        info["espinha"] = [("corpo", 0.02 * H), ("topo", 0.5 * topo)]
        info["juntas_esp"] = [0.5 * topo]
        info["largura_esp"] = [0.22 * topo]
        info["cabeca_osso"] = "topo"
        bpy.ops.object.mode_set(mode="OBJECT")
        for b in data.bones:
            b.use_deform = True
        data.display_type = "STICK"
        info["nomes"] = ordem
        return arm
    hip0 = min(0.10 * H, info["neck"] * 0.5)
    base, head, topo = info["base"], info["head"], info["top"]
    hip1 = hip0 + 0.28 * (base - hip0)
    osso("quadril", (0, hip0, zc), (0, hip1, zc), "raiz")
    osso("tronco", (0, hip1, zc), (0, base, zc), "quadril")
    esp = [("quadril", hip0), ("tronco", hip1)]
    pai = "tronco"
    npes = info["npes"]
    ncab = (head - base) / (npes + 1) if npes else 0.0
    for k, nn in enumerate(["pescoco", "pescoco2"][:npes]):
        osso(nn, (0, base + ncab * k, zc), (0, base + ncab * (k + 1), zc), pai)
        esp.append((nn, base + ncab * k))
        pai = nn
    osso("cabeca", (0, head, zc), (0, topo, zc), pai)
    esp.append(("cabeca", head))
    info["espinha"] = esp
    # junta k separa espinha[k] de espinha[k+1]
    if npes:
        info["juntas_esp"] = [hip1] + [base + ncab * k for k in range(npes + 1)]
        lj = float(np.clip(0.4 * ncab, 0.02 * H, 0.05 * H))
        info["largura_esp"] = [0.07 * H] + [lj] * (npes + 1)
    else:
        info["juntas_esp"] = [hip1, base]
        info["largura_esp"] = [0.07 * H, 0.04 * H]
    info["cabeca_osso"] = "cabeca"
    for m in info["membros"]:
        ns = nomes_membro(m)
        m["ossos"] = ns
        pj = {"asa": "tronco", "aleta": "tronco", "pe": "raiz", "rabo": "quadril", "orelha": "cabeca"}[m["tipo"]]
        for k, nn in enumerate(ns):
            osso(nn, tuple(m["juntas"][k]), tuple(m["juntas"][k + 1]), pj)
            pj = nn
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in data.bones:
        b.use_deform = True
    data.display_type = "STICK"
    info["nomes"] = ordem
    return arm


# ---------------------------------------------------------------------------------------------------
# Pesos
# ---------------------------------------------------------------------------------------------------
def pesos_espinha(y, info):
    """Pesos da coluna por altura (n x n_ossos_espinha), transições suaves nas juntas."""
    esp = [n for n, _ in info["espinha"]]
    j, lw = info["juntas_esp"], info["largura_esp"]
    ss = [suave((y - (j[k] - lw[k])) / (2 * lw[k])) for k in range(len(esp) - 1)]
    out = np.zeros((len(y), len(esp)))
    for k in range(len(esp)):
        a = ss[k - 1] if k > 0 else np.ones(len(y))
        b = ss[k] if k < len(esp) - 1 else np.zeros(len(y))
        out[:, k] = a - b
    return out


def peso_cadeia(t, n, cortes=None, bw=0.14):
    """n segmentos ao longo de t em [0,1], com transições suaves (n x nseg). `cortes` = posições (t) das juntas."""
    if n == 1:
        return np.ones((len(t), 1))
    out = np.zeros((len(t), n))
    cortes = cortes if cortes is not None else [(k + 1) / n for k in range(n - 1)]
    for k in range(n):
        a = suave((t - (cortes[k - 1] - bw)) / (2 * bw)) if k > 0 else np.ones(len(t))
        b = suave((t - (cortes[k] - bw)) / (2 * bw)) if k < n - 1 else np.zeros(len(t))
        out[:, k] = a - b
    return out


def calcular_pesos(info, perfil):
    """Pesos por vértice do corpo (n x n_ossos), função da posição; limitados a 4 influências e normalizados."""
    P, lab = info["P"], info["lab"]
    nomes = info["nomes"]
    idx = {n: i for i, n in enumerate(nomes)}
    W = np.zeros((len(P), len(nomes)))
    esp = [n for n, _ in info["espinha"]]
    S = pesos_espinha(coord_espinha(P, info), info)
    for k, n in enumerate(esp):
        W[:, idx[n]] = S[:, k]
    membro_de = {}
    for m in info["membros"]:
        for i in m["ilhas"]:
            membro_de[i] = m
    for i, m in membro_de.items():
        sel = np.nonzero(lab == i)[0]
        Q = P[sel]
        j = m["juntas"]
        a, b = j[0], j[-1]
        u = b - a
        L = float(np.linalg.norm(u))
        u = u / max(L, 1e-9)
        t = (Q - a) @ u / max(L, 1e-9)
        if m.get("poli"):
            t, _ = param_poli(Q, [np.asarray(x) for x in j])
        if m["modo"] == "y":
            wl = 1.0 - suave((Q[:, 1] - m["ankle"]) / (0.06 * info["H"]))
        else:
            wl = suave((t - m["t0"]) / max(m["t1"] - m["t0"], 1e-6))
        ch = peso_cadeia(np.clip(t, 0, 1), m["n"], m.get("cortes"), m.get("bw", 0.14)) * wl[:, None]
        Wl = S[sel] * (1 - wl)[:, None]
        base = np.zeros((len(sel), len(nomes)))
        for k, n in enumerate(esp):
            base[:, idx[n]] = Wl[:, k]
        for k, bn in enumerate(m["ossos"]):
            base[:, idx[bn]] += ch[:, k]
        W[sel] = base
    # ilhas pequenas encostadas num membro (garras, dedos da asa, espinhos) seguem o membro, não a coluna
    H = info["H"]
    limbs = [i for i, m in membro_de.items() if m["tipo"] != "orelha" or True]
    tr = info["tronco_il"]

    def amostra(idx, n=250):
        return idx if len(idx) <= n else idx[np.linspace(0, len(idx) - 1, n).astype(int)]

    def dmin(a, b):
        d2 = ((P[a][:, None, :] - P[b][None, :, :]) ** 2).sum(-1)
        return float(np.sqrt(d2.min()))
    idx_il = {i: np.nonzero(lab == i)[0] for i in range(int(lab.max()) + 1)}
    for x in range(int(lab.max()) + 1):
        if x in membro_de or x == tr or perfil.get("besta"):
            continue
        ax = amostra(idx_il[x])
        d_tr = dmin(ax, amostra(idx_il[tr]))
        melhor, dm = None, 1e9
        for l in limbs:
            if len(idx_il[l]) <= len(idx_il[x]):
                continue
            d = dmin(ax, amostra(idx_il[l]))
            if d < dm:
                melhor, dm = l, d
        if melhor is not None and dm < 0.02 * H and dm < 0.9 * d_tr:
            pool = idx_il[melhor]
            sel = idx_il[x]
            d2 = ((P[sel][:, None, :] - P[pool][None, :, :]) ** 2).sum(-1)
            k3 = np.argsort(d2, axis=1)[:, :3]
            dd = np.sqrt(np.take_along_axis(d2, k3, 1))
            wg = 1.0 / (dd + 0.004)
            wg /= wg.sum(1, keepdims=True)
            W[sel] = (W[pool][k3] * wg[:, :, None]).sum(1)
    return limitar(W)


def limitar(W, k=4):
    W = W.copy()
    if W.shape[1] > k:
        corte = -np.sort(-W, axis=1)[:, k - 1:k]
        W[W < corte] = 0.0
    s = W.sum(1, keepdims=True)
    s[s < 1e-9] = 1.0
    return W / s


def transferir(Q, labQ, info, Wb):
    """Pesos por proximidade para pontos Q (casco/acessório): cada ilha de Q copia da ilha do corpo mais próxima
    (voto por vértice), usando os 3 vértices mais próximos dessa ilha (peso 1/(d+eps))."""
    P, lab = info["P"], info["lab"]
    m = len(Q)
    viz = np.empty(m, np.int32)
    for i0 in range(0, m, 256):
        d2 = ((Q[i0:i0 + 256, None, :] - P[None, :, :]) ** 2).sum(-1)
        viz[i0:i0 + 256] = np.argmin(d2, axis=1)
    out = np.zeros((m, Wb.shape[1]))
    for li in np.unique(labQ):
        sel = np.nonzero(labQ == li)[0]
        votos = np.bincount(lab[viz[sel]])
        ilha = int(np.argmax(votos))
        pool = np.nonzero(lab == ilha)[0]
        Pp = P[pool]
        d2 = ((Q[sel, None, :] - Pp[None, :, :]) ** 2).sum(-1)
        k3 = np.argsort(d2, axis=1)[:, :3]
        dd = np.sqrt(np.take_along_axis(d2, k3, 1))
        wgt = 1.0 / (dd + 0.004)
        wgt /= wgt.sum(1, keepdims=True)
        out[sel] = (Wb[pool][k3] * wgt[:, :, None]).sum(1)
    return limitar(out)


def aplicar_pesos(o, arm, W, nomes):
    for vg in list(o.vertex_groups):
        o.vertex_groups.remove(vg)
    grupos = [o.vertex_groups.new(name=n) for n in nomes]
    for i in range(len(W)):
        for b in np.nonzero(W[i] > 1e-4)[0]:
            grupos[b].add([i], float(W[i, b]), "REPLACE")
    mod = o.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    o.parent = arm
    o.matrix_parent_inverse = arm.matrix_world.inverted()


# ---------------------------------------------------------------------------------------------------
# Montagem da cena (acessórios, contornos, olhos)
# ---------------------------------------------------------------------------------------------------
PECAS_MOVEIS = ("mandibula", "boca")  # peças que o app anima pela transformação do nó (mandíbula gira em X, boca escala Y)


def movel(nome):
    """True para `mandibula`/`boca` e seus contornos (`contorno_mandibula`/`contorno_boca`): ficam RÍGIDAS no osso da cabeça,
    sem skinning, sem fusão com o corpo e com a origem do nó (a dobradiça) intacta."""
    return nome in PECAS_MOVEIS or (nome.startswith("contorno_") and nome[len("contorno_"):] in PECAS_MOVEIS)


def importar(caminho):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(caminho))
    objs = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in objs:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    return {o.name: o for o in objs}


def escolher_corpo(objs):
    cands = {n: o for n, o in objs.items() if not n.startswith(("contorno_", "olho_"))}
    por_nome = [n for n in cands if n == "corpo" or n.endswith("_corpo")]
    if por_nome:
        return max(por_nome, key=lambda n: len(cands[n].data.vertices))
    return max(cands, key=lambda n: len(cands[n].data.vertices))


def grupo_do_contorno(nome, corpo_nome, objs):
    x = nome[len("contorno_"):]
    if x == "corpo" or x == corpo_nome:
        return corpo_nome
    if x in objs:
        return x
    for n in objs:
        if n.endswith("_" + x) and not n.startswith("contorno_"):
            return n
    return None



def separar_tinta(objs):
    """Tira das malhas as FITAS das linhas internas (faces na última linha da rampa, ver linhas_internas.py): elas não
    entram na análise de ilhas/pesos do corpo. Devolve {nome da peça: objeto das fitas}."""
    import bmesh
    img = next((i for i in bpy.data.images if i.size[1] >= 128), None)
    if img is None:
        return {}
    nl = img.size[1] // li.LINHA_PX
    lim = (nl - 1) / nl
    tintas = {}
    for n, o in objs.items():
        if n.startswith(("contorno_", "olho_")) or o.data.uv_layers.active is None:
            continue
        uv = o.data.uv_layers.active.data
        ids = {p.index for p in o.data.polygons if uv[p.loop_start].uv[1] > lim}
        if not ids:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.ensure_lookup_table()
        bt = bm.copy()
        bt.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in ids], context="FACES")
        bmesh.ops.delete(bt, geom=[f for f in bt.faces if f.index not in ids], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        me = bpy.data.meshes.new(n + "_tinta")
        bt.to_mesh(me)
        bt.free()
        ob = bpy.data.objects.new(n + "_tinta", me)
        bpy.context.collection.objects.link(ob)
        ob.matrix_world = o.matrix_world.copy()
        tintas[n] = ob
    return tintas


def juntar_obj(pai, filho):
    """Junta `filho` na malha de `pai` (os vértices do filho vão para o fim; grupos de vértices se fundem por nome)."""
    with bpy.context.temp_override(active_object=pai, object=pai, selected_objects=[pai, filho],
                                   selected_editable_objects=[pai, filho]):
        bpy.ops.object.join()


def montar(entrada, perfil, verbose=False):
    objs = importar(entrada)
    corpo_nome = escolher_corpo(objs)
    corpo = objs[corpo_nome]
    for n, o in objs.items():
        if not n.startswith("olho_") and not movel(n):  # olhos e mandíbula/boca mantêm a origem (pivô) do nó
            ab.aplicar_transformacao(o)
    tintas = separar_tinta(objs)
    nome_arm = pathlib.Path(entrada).stem
    info = analisar(corpo, objs, perfil, verbose)
    arm = criar_armature(nome_arm, info, perfil)
    nomes = info["nomes"]
    W = calcular_pesos(info, perfil) if not perfil.get("slime") else calcular_pesos_slime(info)
    aplicar_pesos(corpo, arm, W, nomes)
    P, inv = info["P"], info["inv"]
    H = info["H"]
    cab_osso = info["cabeca_osso"]
    resumo = {}
    # --- acessórios: pele (colados no corpo e abaixo da cabeça) ou rígidos no osso
    kd = ab.KDTree(len(P))
    for i, p in enumerate(P):
        kd.insert((float(p[0]), float(p[1]), float(p[2])), i)
    kd.balance()
    dom = np.argmax(W, axis=1)
    destino = {}  # nome -> ("pele",) | ("osso", nome)
    head_y = info.get("head", info["neck"])
    for n, o in objs.items():
        if n == corpo_nome or n.startswith(("contorno_", "olho_")):
            continue
        if movel(n):  # mandíbula/boca: sempre rígidas no osso da cabeça (tolerante: só entra aqui se existir)
            destino[n] = ("osso", cab_osso)
            continue
        Q = coords_mundo(o)
        near = sum(1 for p in Q if kd.find((float(p[0]), float(p[1]), float(p[2])))[2] < 0.045 * H) / max(len(Q), 1)
        centro = 0.5 * (Q.min(0) + Q.max(0))
        if near >= 0.30 and centro[1] < head_y - 0.01 * H:
            destino[n] = ("pele",)
        elif centro[1] >= head_y - 0.02 * H:
            destino[n] = ("osso", cab_osso)
        else:
            votos = {}
            for p in Q:
                d = int(dom[kd.find((float(p[0]), float(p[1]), float(p[2])))[1]])
                votos[nomes[d]] = votos.get(nomes[d], 0) + 1
            osso = max(votos, key=votos.get)
            destino[n] = ("osso", "tronco" if osso == "raiz" else osso)
    for n, o in objs.items():
        if not n.startswith("contorno_"):
            continue
        g = grupo_do_contorno(n, corpo_nome, objs)
        destino[n] = ("corpo",) if g == corpo_nome else destino.get(g, ("osso", cab_osso))
    for n, o in objs.items():
        if n == corpo_nome:
            continue
        if n.startswith("olho_"):
            d = ab.preso_ao_osso(o, arm, cab_osso)
            if d > 1e-3:
                print(f"   aviso: {n} mudou de posição ({d:.4f})")
            resumo[n] = cab_osso
            continue
        dst = destino[n]
        if movel(n):
            if n.startswith("contorno_"):
                continue  # vira filho da peça (abaixo), para abrir/fechar junto
            ab.preso_ao_osso(o, arm, cab_osso)
            resumo[n] = cab_osso
            continue
        if dst[0] in ("pele", "corpo"):
            Q = coords_mundo(o)
            labQ, _ = ilhas(o, Q)
            aplicar_pesos(o, arm, transferir(Q, labQ, info, W), nomes)
            resumo[n] = "pele" if dst[0] == "pele" else "pele(corpo)"
        else:
            ab.preso_ao_osso(o, arm, dst[1])
            resumo[n] = dst[1]
    # --- contornos de mandibula/boca: filhos do nó da peça (mantendo a posição do mundo), seguem a abertura
    for n, o in objs.items():
        if movel(n) and n.startswith("contorno_"):
            pai = objs.get(n[len("contorno_"):])
            if pai is not None:
                mw = o.matrix_world.copy()
                o.parent = pai
                o.matrix_parent_inverse = pai.matrix_world.inverted()
                o.matrix_world = mw
                resumo[n] = "filho de " + pai.name
            else:
                ab.preso_ao_osso(o, arm, cab_osso)
                resumo[n] = cab_osso
    # --- fitas das linhas internas: mesmos pesos do corpo por proximidade (peças de pele) ou o osso da peça (rígidas);
    #     depois voltam para a MESMA malha da peça
    for n, ink in tintas.items():
        o = objs[n]
        dst = ("corpo",) if n == corpo_nome else destino[n]
        if dst[0] in ("pele", "corpo"):
            Q = coords_mundo(ink)
            labQ, _ = ilhas(ink, Q)
            aplicar_pesos(ink, arm, transferir(Q, labQ, info, W), nomes)
            juntar_obj(o, ink)
        else:
            juntar_obj(o, ink)  # peça rígida (já presa ao osso): as fitas passam a fazer parte da malha dela
        for pl in o.data.polygons:  # uma só primitiva (o material é restaurado do glb de entrada)
            pl.material_index = 0
    if tintas:
        resumo["tinta"] = sorted(tintas)
    bpy.context.view_layer.update()
    if verbose:
        print("   peças:", resumo)
        usados = {}
        for i in range(len(W)):
            usados[nomes[dom[i]]] = usados.get(nomes[dom[i]], 0) + 1
        print("   vértices do corpo dominados por osso:", usados)
    return arm, info, objs


def calcular_pesos_slime(info):
    P = info["P"]
    nomes = info["nomes"]
    idx = {n: i for i, n in enumerate(nomes)}
    W = np.zeros((len(P), len(nomes)))
    s = suave((P[:, 1] - (info["juntas_esp"][0] - info["largura_esp"][0])) / (2 * info["largura_esp"][0]))
    W[:, idx["corpo"]] = 1 - s
    W[:, idx["topo"]] = s
    return limitar(W)


# ---------------------------------------------------------------------------------------------------
# Clipes: adaptação por espécie
# ---------------------------------------------------------------------------------------------------
def cabeca_pose(p):
    return p.d.get("cabeca", {}).get("rot")


def sec(g, sig, freq, zeta):
    """Atraso de mola menos o sinal: quanto a ponta fica para trás (follow-through)."""
    return lag(g, sig, freq, zeta) - sig


def clip_andar_quad(g, H):
    p = Pose(g)
    t = g.t
    ph = 2 * math.pi * t / g.dur
    step = np.abs(np.sin(ph))
    p.loc("raiz", up=0.05 * H * step)
    sy = 1 - 0.06 * (1 - step) ** 6 + 0.03 * step
    p.squash("raiz", sy)
    ssy = lag(g, sy, 4.5, 0.4)
    p.scl("cabeca", 1.0, 1 + 0.5 * (ssy - 1), 1.0)
    p.rot("quadril", roll=3.0 * np.sin(ph), yaw=5.0 * np.sin(ph - 0.3), pitch=2.0)
    p.rot("tronco", roll=-2.5 * np.sin(ph - 0.4), yaw=-4.0 * np.sin(ph - 0.3), pitch=2.0 - 3.0 * step)
    p.rot("cabeca", roll=-3.0 * np.sin(ph - 1.0), pitch=3.0 * np.sin(2 * ph - 1.2) - 2.0, yaw=-4.0 * np.sin(ph - 0.9))
    # patas diagonais em fase: asa_e com pe_d, asa_d com pe_e
    for osso, off in (("asa_e", 0.0), ("pe_d", 0.0), ("asa_d", math.pi), ("pe_e", math.pi)):
        s = np.sin(ph + off)
        lift = np.maximum(s, 0)
        p.rot(osso, pitch=-32 * s)  # pitch < 0 = para frente
        p.loc(osso, up=0.035 * H * lift)
    p.rot("rabo", yaw=14 * np.sin(2 * ph - 0.8), pitch=4 * np.sin(2 * ph - 0.3))
    return p


# ---------------------------------------------------------------------------------------------------
# Clipes novos de expressão (mesma linguagem dos base: antecipação, overshoot, follow-through).
# Convenções (as mesmas do animar_blender): pitch > 0 = inclinar para a frente/baixo (cabeça baixa), roll > 0 = inclinar
# para +X (esquerda do personagem), yaw > 0 = virar para a esquerda; asa raise_ > 0 levanta, pitch < 0 leva para a frente.
# ---------------------------------------------------------------------------------------------------
def hop(g, a, b, alt):
    """Arco de pulo parabólico entre a e b (alt = fração de H)."""
    u = np.clip((g.t - a) / (b - a), 0, 1)
    return np.where((g.t > a) & (g.t < b), 4 * alt * u * (1 - u), 0.0)


def clip_falar(g, H):
    """Gesticula e balança a cabeça no ritmo da fala (loop de 1,6 s; o app abre/fecha a boca por cima)."""
    p = Pose(g)
    t, d = g.t, g.dur
    ph = 2 * math.pi * t / d
    beat = np.sin(3 * ph - 0.4)
    sy = 1 + 0.014 * beat + 0.006 * np.sin(5 * ph + 1.0)
    p.squash("raiz", sy)
    p.loc("raiz", up=0.006 * H * np.maximum(beat, 0))
    p.rot("quadril", roll=2.2 * np.sin(2 * ph + 0.6), yaw=3.0 * np.sin(ph + 0.3))
    p.rot("tronco", pitch=2.5 - 2.2 * beat, roll=2.4 * np.sin(2 * ph + 0.2), yaw=-3.0 * np.sin(ph + 0.3))
    p.rot("cabeca", pitch=2.0 + 3.6 * np.sin(3 * ph - 0.9) + 1.6 * np.sin(5 * ph + 0.4),
          roll=4.5 * np.sin(2 * ph - 0.2) + 1.5 * np.sin(3 * ph), yaw=8.0 * np.sin(ph + 0.5) + 3.0 * np.sin(3 * ph + 1.4))
    p.scl("cabeca", 1.0, 1 - 0.012 * beat, 1.0)
    # gestos: cada asa dá 2 "ênfases" por ciclo, defasadas, com overshoot (mola)
    ench = {"e": [(0, 12), (0.22, 58), (0.40, 30), (0.56, 22), (0.86, 12), (1.04, 66), (1.22, 34), (1.40, 20), (1.6, 12)],
            "d": [(0, 20), (0.20, 14), (0.50, 12), (0.68, 60), (0.86, 28), (1.12, 14), (1.30, 56), (1.46, 30), (1.6, 20)]}
    for lado, off in (("e", 0.0), ("d", 0.62)):
        r = lag(g, K(g, ench[lado]), 5.5, 0.34)
        p.asa(lado, raise_=r, pitch=-16 * (r - 12) / 54 - 4 * np.sin(3 * ph + off), yaw=5 * np.sin(3 * ph + 0.8 + off))
    p.rot("rabo", yaw=9 * np.sin(3 * ph + 0.5), pitch=3 * np.sin(2 * ph))
    for lado, off in (("e", 0.0), ("d", math.pi)):
        p.rot("pe_" + lado, pitch=1.5 * np.sin(3 * ph + off))
    return p


def clip_pensar(g, H):
    """Hmmm: olha para cima e para o lado, inclina a cabeça, asa no "queixo" tamborilando, pé batendo (loop de 3,2 s)."""
    p = Pose(g)
    t, d = g.t, g.dur
    ph = 2 * math.pi * t / d
    sy = 1 + 0.016 * np.sin(ph - 0.8)
    p.squash("raiz", sy)
    p.loc("raiz", x=0.006 * H * np.sin(ph + 0.4))
    p.rot("quadril", roll=3.0 * np.sin(ph + 0.4), yaw=K(g, [(0, 2), (0.9, 5), (1.8, -3), (2.5, 2), (d, 2)]))
    p.rot("tronco", pitch=K(g, [(0, 3), (0.6, 5), (1.4, 1), (2.2, 4), (d, 3)]), roll=-2.5 * np.sin(ph + 0.4))
    # a cabeça "procura" a ideia: sobe e vira (lag dá o balanço de quem chega e assenta)
    pitch = lag(g, K(g, [(0, 4), (0.5, -9), (1.1, -11), (1.6, 2), (2.3, -5), (2.8, 3), (d, 4)]), 3.6, 0.42)
    yaw = lag(g, K(g, [(0, 4), (0.5, 15), (1.1, 17), (1.6, 4), (2.3, -12), (2.8, -4), (d, 4)]), 3.4, 0.45)
    p.rot("cabeca", pitch=pitch, roll=K(g, [(0, 7), (0.7, 12), (1.5, 8), (2.3, 13), (d, 7)]) + 1.2 * np.sin(3 * ph), yaw=yaw)
    # asa esquerda no queixo, com tamborilar; a direita descansa levemente atrás
    chin = K(g, [(0, 8), (0.45, 70), (0.6, 62), (d - 0.55, 62), (d - 0.3, 18), (d, 8)])
    chin = lag(g, chin, 4.6, 0.4)
    tap = janela(g, 0.7, d - 0.7, 0.2) * np.sin(2 * math.pi * 4.0 * t)
    p.asa("e", raise_=chin + 3.0 * tap, pitch=-K(g, [(0, 0), (0.45, 52), (d - 0.55, 52), (d - 0.3, 5), (d, 0)]) + 6 * tap)
    p.asa("d", raise_=9 + 2 * np.sin(ph + 1), pitch=6 + 2 * np.sin(2 * ph))
    # o pé bate no chão em compasso
    beat = np.maximum(np.sin(2 * math.pi * 2.0 * t), 0) ** 3
    p.rot("pe_d", pitch=-0.0 + 20 * beat * janela(g, 0.9, d - 0.5, 0.2))
    p.loc("pe_d", up=0.012 * H * beat * janela(g, 0.9, d - 0.5, 0.2))
    p.rot("rabo", yaw=7 * np.sin(2 * ph + 0.3), pitch=K(g, [(0, 2), (1.5, 8), (d, 2)]))
    return p


def clip_surpreso(g, H):
    """Susto: um tremor de antecipação, pulinho para trás com esticada, olhos arregalados (cabeça para trás, asas abertas),
    segura tremendo e assenta com overshoot (1,5 s)."""
    p = Pose(g)
    t = g.t
    a, b = 0.10, 0.36  # decolagem/pouso do pulinho
    p.loc("raiz", up=hop(g, a, b, 0.07))
    p.loc("raiz", front=K(g, [(0, 0), (a, 0), (b, -0.03 * H), (b + 0.12, -0.024 * H), (1.0, -0.024 * H), (1.5, 0)]))
    sy = K(g, [(0, 1), (0.05, 0.955), (a, 0.93), (a + 0.05, 1.10), (0.24, 1.07), (b - 0.02, 1.04), (b + 0.05, 0.89), (b + 0.14, 1.04),
               (b + 0.26, 0.985), (0.9, 1.012), (1.2, 0.998), (1.5, 1.0)])
    p.squash("raiz", sy)
    ssy = lag(g, sy, 3.6, 0.38)
    p.scl("cabeca", 1.0, 1 + 0.30 * (ssy - 1), 1.0)
    p.scl("tronco", 1.0, 1 + 0.25 * (ssy - 1), 1.0)
    trem = 1.0 * np.sin(2 * math.pi * 13.0 * t) * janela(g, 0.42, 1.0, 0.14) * np.exp(-1.2 * np.maximum(t - 0.42, 0))
    p.rot("tronco", pitch=K(g, [(0, 0), (0.05, 7), (a, 9), (a + 0.08, -15), (0.5, -11), (1.0, -8), (1.25, 2), (1.5, 0)]) + 0.6 * trem,
          roll=K(g, [(0, 0), (0.3, -3), (0.8, 2), (1.5, 0)]))
    p.rot("quadril", pitch=K(g, [(0, 0), (a, 5), (a + 0.08, -6), (1.0, -3), (1.5, 0)]), yaw=3 * trem)
    p.rot("cabeca", pitch=K(g, [(0, 0), (0.05, 5), (a + 0.04, -12), (0.5, -9), (1.0, -6), (1.22, 3), (1.35, -1), (1.5, 0)]) + 1.2 * trem,
          roll=K(g, [(0, 0), (0.3, 6), (0.7, -5), (1.1, 2), (1.5, 0)]) + 2.0 * trem,
          yaw=K(g, [(0, 0), (0.3, -7), (0.8, 5), (1.2, -1), (1.5, 0)]))
    for lado, dl in (("e", 0.0), ("d", 0.025)):
        r = K(g, [(0, 0), (0.05 + dl, -12), (a + dl, -16), (a + 0.09 + dl, 84), (0.34 + dl, 98), (b + 0.1 + dl, 74), (1.0, 66), (1.25, 10), (1.38, -4), (1.5, 0)])
        pr = K(g, [(0, 0), (0.05, 14), (a + 0.09, 6), (0.5, 8), (1.2, 4), (1.5, 0)])
        p.asa(lado, raise_=r + 5 * trem, pitch=pr)
    p.rot("rabo", pitch=K(g, [(0, 0), (a, 8), (a + 0.1, -24), (b + 0.1, -8), (1.1, -5), (1.5, 0)]), yaw=14 * trem)
    tuck = janela(g, a + 0.05, b - 0.03, 0.05)
    for lado in ("e", "d"):
        p.rot("pe_" + lado, pitch=28 * tuck + 8 * (t > b) * np.exp(-10 * np.maximum(t - b, 0)) * np.sin(2 * math.pi * 3 * np.maximum(t - b, 0)))
    return p


def clip_comemorar(g, H):
    """Festa: agacha, pula com braços para cima, depois um pulo com giro e um terceiro bem alto com soco no ar,
    batendo as asas e balançando o rabo; pouso com mola (2,4 s)."""
    p = Pose(g)
    t = g.t
    hops = [(0.26, 0.64, 0.20), (0.80, 1.20, 0.16), (1.34, 1.84, 0.30)]
    p.loc("raiz", up=sum(hop(g, a, b, h) for a, b, h in hops))
    # Sempre de frente (3/4): no lugar do giro de 360°, o segundo pulo é um "power pose" com o peito aberto.
    p.rot("raiz", yaw=K(g, [(0, 0), (0.2, -6), (0.7, -4), (0.85, 5), (1.02, 9), (1.16, 6), (1.26, -3), (1.4, -6), (1.55, 2), (2.4, 0)]),
          pitch=K(g, [(0, 0), (0.22, 6), (0.32, -7), (0.62, 0), (0.76, 5), (0.86, -10), (1.1, -8), (1.24, 6), (1.32, 5), (1.42, -9), (1.7, -6), (1.9, 9), (2.05, -2), (2.4, 0)]))
    sy = K(g, [(0, 1), (0.14, 0.95), (0.22, 0.82), (0.26, 0.84), (0.31, 1.12), (0.5, 1.04), (0.62, 1.05), (0.68, 0.85), (0.76, 0.88), (0.84, 1.10),
               (1.04, 1.03), (1.16, 1.05), (1.24, 0.86), (1.30, 0.84), (1.40, 1.14), (1.6, 1.06), (1.78, 1.08), (1.88, 0.76), (1.98, 1.09),
               (2.1, 0.96), (2.22, 1.02), (2.4, 1.0)])
    p.squash("raiz", sy)
    ssy = lag(g, sy, 3.6, 0.38)
    p.scl("cabeca", 1.0, 1 + 0.30 * (ssy - 1), 1.0)
    p.scl("tronco", 1.0, 1 + 0.25 * (ssy - 1), 1.0)
    p.rot("tronco", pitch=K(g, [(0, 0), (0.2, 10), (0.32, -13), (0.6, -4), (0.7, 11), (0.86, -12), (1.2, -3), (1.3, 11), (1.42, -16), (1.8, -5),
                                (1.92, 14), (2.1, -4), (2.4, 0)]),
          roll=K(g, [(0, 0), (0.45, 5), (0.95, -6), (1.55, 6), (1.95, -3), (2.4, 0)]))
    p.rot("cabeca", pitch=K(g, [(0, 0), (0.2, 8), (0.34, -17), (0.64, -6), (0.72, 10), (0.88, -14), (1.24, 6), (1.44, -18), (1.84, -6), (1.96, 16),
                                (2.14, -5), (2.4, 0)]),
          roll=K(g, [(0, 0), (0.45, 8), (0.95, -9), (1.6, 9), (2.0, -4), (2.4, 0)]), yaw=K(g, [(0, 0), (0.45, -9), (1.0, 8), (1.7, -7), (2.4, 0)]))
    for lado, dl in (("e", 0.0), ("d", 0.04)):
        up1 = K(g, [(0, 0), (0.16 + dl, -14), (0.26 + dl, -26), (0.34 + dl, 150), (0.5 + dl, 168), (0.66 + dl, 60), (0.76 + dl, -16), (0.9 + dl, 152),
                    (1.1 + dl, 140), (1.25 + dl, 30), (1.3 + dl, -14), (1.42 + dl, 172), (1.7 + dl, 176), (1.88 + dl, 120), (2.0 + dl, 10),
                    (2.14 + dl, -12), (2.28 + dl, 4), (2.4, 0)])
        flap = 14 * np.sin(2 * math.pi * 6.0 * (t - 0.34 - dl)) * (janela(g, 0.36 + dl, 0.62 + dl, 0.08) + janela(g, 0.9 + dl, 1.14 + dl, 0.08)
                                                                    + janela(g, 1.44 + dl, 1.86 + dl, 0.1))
        pr = K(g, [(0, 0), (0.22, 24), (0.34, -12), (0.7, 4), (0.9, -14), (1.3, 20), (1.42, -12), (1.9, -4), (2.0, 12), (2.2, -3), (2.4, 0)])
        p.asa(lado, raise_=up1 + flap, pitch=pr)
    wag = 22 * np.sin(2 * math.pi * 6.0 * t) * janela(g, 0.3, 2.1, 0.2)
    p.rot("rabo", yaw=wag, pitch=K(g, [(0, 0), (0.26, 14), (0.4, -22), (0.68, 8), (0.84, -20), (1.3, 14), (1.44, -24), (1.9, 6), (2.4, 0)]))
    for lado in ("e", "d"):
        tuck = sum(janela(g, a + 0.07, b - 0.05, 0.08) for a, b, _ in hops)
        land = sum((t > b) * np.exp(-9 * np.maximum(t - b, 0)) * np.sin(2 * math.pi * 3 * np.maximum(t - b, 0)) for _, b, _ in hops)
        p.rot("pe_" + lado, pitch=34 * tuck + 8 * land)
    p.rot("quadril", roll=K(g, [(0, 0), (0.45, -3), (0.95, 4), (1.6, -4), (2.0, 2), (2.4, 0)]))
    return p


def clip_dormir(g, H):
    """Sonolento: respiração lenta e funda, corpo caído, cabeça que pesa, cai e dá um "tranco" ao quase acordar (loop de 4 s)."""
    p = Pose(g)
    t, d = g.t, g.dur
    ph = 2 * math.pi * t / d
    resp = np.sin(ph - 0.5)
    sy = 0.965 + 0.034 * resp
    p.squash("raiz", sy)
    p.loc("raiz", up=-0.008 * H)
    p.scl("tronco", 1.0, 1 + 0.025 * resp, 1.0)
    p.rot("quadril", pitch=3.0, roll=2.0 * np.sin(ph + 0.6))
    p.rot("tronco", pitch=8 - 2.2 * resp, roll=3.2 * np.sin(ph + 0.6))
    # cabeça: vai pesando (queda lenta), tranco para cima perto de 2,3 s, cai de novo mais devagar; follow-through na mola
    head = K(g, [(0, 12), (0.9, 17), (1.7, 25), (2.0, 26), (2.18, 6), (2.34, 3), (2.5, 10), (3.3, 18), (d, 12)])
    p.rot("cabeca", pitch=lag(g, head, 4.2, 0.55), roll=K(g, [(0, 5), (1.2, 9), (2.0, 11), (2.3, 3), (3.0, 8), (d, 5)]) + 1.0 * np.sin(2 * ph),
          yaw=K(g, [(0, -6), (1.4, -10), (2.0, -9), (2.3, 2), (3.0, -8), (d, -6)]))
    p.scl("cabeca", 1.0, 1 - 0.015 * resp, 1.0)
    for lado, off in (("e", 0.0), ("d", 0.2)):
        pen = lag(g, K(g, [(0, -16), (1.0, -17), (2.1, -18), (2.2, -8), (2.6, -16), (d, -16)]), 2.4, 0.5)
        p.asa(lado, raise_=pen + 1.5 * np.sin(ph + off), pitch=10 + 2 * np.sin(ph - 0.4 + off))
    p.rot("rabo", pitch=26 + 2 * np.sin(ph), yaw=4 * np.sin(ph + 1.0))
    for lado in ("e", "d"):
        p.rot("pe_" + lado, pitch=-3)
    return p


def clip_bravo(g, H):
    """Furioso: recua (antecipação), inclina para a frente encarando, treme de raiva, bate o pé duas vezes e solta
    o ar (1,9 s)."""
    p = Pose(g)
    t = g.t
    rage = janela(g, 0.34, 1.50, 0.12)
    shake = np.sin(2 * math.pi * 12.0 * t) * rage
    sy = K(g, [(0, 1), (0.14, 1.04), (0.3, 0.93), (0.4, 0.93), (0.56, 0.95), (0.62, 0.9), (0.72, 0.95), (0.9, 0.94), (0.98, 0.9), (1.08, 0.95),
               (1.4, 0.945), (1.52, 1.045), (1.7, 0.99), (1.9, 1.0)])
    p.squash("raiz", sy)
    p.loc("raiz", up=0.012 * H * (np.maximum(np.sin(2 * math.pi * 12.0 * t + 1.1), 0)) * rage)
    p.rot("raiz", yaw=K(g, [(0, 0), (0.14, 6), (0.34, -4), (1.4, -4), (1.6, 3), (1.9, 0)]) + 1.6 * shake)
    p.rot("tronco", pitch=K(g, [(0, 0), (0.14, -7), (0.36, 11), (0.5, 10), (1.45, 10), (1.6, -5), (1.75, 1.5), (1.9, 0)]) + 0.8 * shake,
          roll=K(g, [(0, 0), (0.4, -3), (0.8, 3), (1.2, -3), (1.5, 0), (1.9, 0)]))
    p.rot("quadril", pitch=K(g, [(0, 0), (0.14, -4), (0.36, 6), (1.45, 6), (1.7, 0), (1.9, 0)]), roll=1.5 * shake)
    # cabeça encara para baixo e balança "não, não" no meio
    nao = 11 * np.sin(2 * math.pi * 3.0 * (t - 0.62)) * janela(g, 0.62, 1.30, 0.1)
    p.rot("cabeca", pitch=K(g, [(0, 0), (0.14, -8), (0.38, 10), (0.5, 8), (1.45, 8), (1.6, -6), (1.75, 2), (1.9, 0)]) + 1.0 * shake,
          roll=K(g, [(0, 0), (0.4, -6), (1.4, -6), (1.6, 2), (1.9, 0)]) + 1.8 * shake, yaw=nao + 2.0 * shake)
    p.scl("cabeca", 1.0, 1 - 0.02 * rage, 1.0)
    for lado, dl in (("e", 0.0), ("d", 0.04)):
        r = K(g, [(0, 0), (0.14, 18), (0.34 + dl, -20), (0.5, -18), (1.4, -16), (1.5, 26), (1.7, -4), (1.9, 0)])
        pr = K(g, [(0, 0), (0.14, -14), (0.36, 24), (1.4, 22), (1.6, -10), (1.9, 0)])
        p.asa(lado, raise_=r + 3.0 * shake, pitch=pr)
    # pisões: pé esquerdo em 0.62, direito em 1.0 (levanta, bate, trepida)
    for lado, c in (("e", 0.62), ("d", 1.0)):
        up = K(g, [(0, 0), (c - 0.2, 0), (c - 0.07, 42), (c, -4), (c + 0.05, 5), (c + 0.12, 0), (1.9, 0)])
        p.rot("pe_" + lado, pitch=up)
        p.loc("pe_" + lado, up=0.03 * H * K(g, [(0, 0), (c - 0.2, 0), (c - 0.07, 1), (c, 0), (1.9, 0)]))
    p.rot("rabo", yaw=9 * shake, pitch=K(g, [(0, 0), (0.36, 18), (1.45, 18), (1.7, -8), (1.9, 0)]))
    return p


def clip_timido(g, H):
    """Tímido: encolhe, vira o rosto e olha de lado, asinhas juntas à frente se mexendo, balança o corpo, espia de relance
    e se esconde de novo (2,6 s)."""
    p = Pose(g)
    t = g.t
    sy = K(g, [(0, 1), (0.25, 0.955), (0.5, 0.965), (1.5, 0.965), (1.8, 0.975), (2.1, 0.97), (2.4, 1.01), (2.6, 1.0)])
    p.squash("raiz", sy)
    sway = K(g, [(0, 0), (0.5, 4), (1.0, -3), (1.5, 3.5), (2.0, -2), (2.6, 0)])
    p.rot("quadril", roll=sway, yaw=K(g, [(0, 0), (0.45, -7), (1.6, -6), (2.0, 3), (2.6, 0)]))
    p.rot("tronco", pitch=K(g, [(0, 0), (0.3, 9), (0.6, 8), (1.5, 8), (1.8, 4), (2.1, 8), (2.4, -1), (2.6, 0)]), roll=-0.7 * sway)
    # cabeça: baixa e vira para longe (antecipa um pouquinho para o lado oposto), espia de volta em ~1.7 s e volta a se esconder
    head_p = lag(g, K(g, [(0, 0), (0.12, -3), (0.5, 20), (1.2, 22), (1.55, 14), (1.8, 7), (2.1, 18), (2.4, 2), (2.6, 0)]), 3.8, 0.45)
    head_y = lag(g, K(g, [(0, 0), (0.12, 4), (0.5, -24), (1.3, -26), (1.55, -3), (1.85, 9), (2.1, -16), (2.4, 2), (2.6, 0)]), 3.8, 0.45)
    p.rot("cabeca", pitch=head_p, roll=K(g, [(0, 0), (0.5, 10), (1.3, 12), (1.8, -3), (2.1, 8), (2.6, 0)]) + 1.2 * np.sin(2 * math.pi * 1.5 * t) * janela(g, 0.5, 2.2, 0.2),
          yaw=head_y)
    p.scl("cabeca", 1.0, 1 - 0.015 * janela(g, 0.3, 2.2, 0.2), 1.0)
    # asinhas à frente, esfregando uma na outra
    fid = np.sin(2 * math.pi * 3.5 * t) * janela(g, 0.7, 2.0, 0.2)
    for lado, s in (("e", 1.0), ("d", -1.0)):
        r = lag(g, K(g, [(0, 0), (0.3, 6), (0.6, 14), (1.8, 14), (2.2, 6), (2.6, 0)]), 4.0, 0.4)
        pr = lag(g, K(g, [(0, 0), (0.3, -20), (0.6, -44), (1.8, -44), (2.2, -18), (2.6, 0)]), 4.0, 0.4)
        p.asa(lado, raise_=r, pitch=pr + 5 * s * fid, yaw=-14 * K(g, [(0, 0), (0.6, 1), (1.8, 1), (2.4, 0), (2.6, 0)]) + 3 * fid)
    p.rot("rabo", pitch=K(g, [(0, 0), (0.4, 26), (1.8, 24), (2.3, 6), (2.6, 0)]), yaw=6 * np.sin(2 * math.pi * 1.5 * t) * janela(g, 0.5, 2.2, 0.2))
    # pés virados para dentro, um pouco de peso trocado
    p.rot("pe_e", yaw=K(g, [(0, 0), (0.4, -10), (1.9, -10), (2.6, 0)]), pitch=2 * np.maximum(sway, 0) / 4)
    p.rot("pe_d", yaw=K(g, [(0, 0), (0.4, 10), (1.9, 10), (2.6, 0)]), pitch=2 * np.maximum(-sway, 0) / 4)
    return p


CLIPES_NOVOS = {
    "falar": (1.6, True, clip_falar),
    "pensar": (3.2, True, clip_pensar),
    "surpreso": (1.5, False, clip_surpreso),
    "comemorar": (2.4, False, clip_comemorar),
    "dormir": (4.0, True, clip_dormir),
    "bravo": (1.9, False, clip_bravo),
    "timido": (2.6, False, clip_timido),
}
CLIPES_TOON = dict(CLIPES, **CLIPES_NOVOS)


def clip_perfil(nome, fn, perfil):
    if nome == "andar" and perfil.get("quad"):
        return clip_andar_quad
    return fn


def girar_canais(pose, osso, f):
    ch = pose.d.get(osso)
    if ch and "rot" in ch:
        ch["rot"] = ch["rot"] * f


def adaptar(pose, g, H, nome, perfil, info, ossos):
    """Pós-processa a Pose genérica do animar_blender: amplitudes, cadeias (pescoço/cauda/asa/orelha), quadrúpedes,
    slime, cobertura total de canais."""
    t = g.t
    d = pose.d
    # 0) amplitudes por osso e squash/pulo da raiz
    for osso, f in perfil.get("amp", {}).items():
        girar_canais(pose, osso, f)
    kq = perfil.get("squash", 1.0)
    if "raiz" in d and "scl" in d["raiz"] and kq != 1.0:
        sy = 1 + (d["raiz"]["scl"][:, 1] - 1) * kq
        d["raiz"]["scl"] = np.stack([1 / np.sqrt(sy), sy, 1 / np.sqrt(sy)], 1)
    if "raiz" in d and "loc" in d["raiz"] and perfil.get("pulo", 1.0) != 1.0:
        d["raiz"]["loc"][:, 1] *= perfil["pulo"]
    up = d.get("raiz", {}).get("loc")
    upv = up[:, 1] if up is not None else np.zeros_like(t)
    inerc = sec(g, upv / H, 5.0, 0.3)
    zeros = np.zeros((len(t), 3))
    ph_ = 2 * math.pi * t / g.dur
    # 0b) aletas (asas do dragão atrás do tronco): seguem o levantar dos braços + batida própria + inércia do pulo
    if any(o.startswith("aleta") for o in ossos):
        avg = 0.5 * (-d.get("asa_e", {}).get("rot", zeros)[:, 1] + d.get("asa_d", {}).get("rot", zeros)[:, 1])
        for lado, s in (("e", 1.0), ("d", -1.0)):
            if "aleta_" + lado not in ossos:
                continue
            off = 0.0 if lado == "e" else 0.7
            raise_ = perfil.get("aleta_k", 0.35) * np.clip(avg, -30, None) + 5 * np.sin(2 * ph_ + off) \
                + 3 * np.sin(ph_ + 1.3 + off) - 260 * inerc
            if perfil.get("besta"):   # asa grande: repouso aberto; fecha um pouco ao dormir/timidez, abre na surpresa
                raise_ = raise_ + {"dormir": -12, "timido": -9, "surpreso": 12, "bravo": 12, "pensar": -3, "atencao": 5}.get(nome, 0)
                raise_ = np.clip(raise_, -7, 12)
            if nome == "feliz":
                raise_ = raise_ + (9 if perfil.get('besta') else 26) * np.sin(2 * math.pi * 5.5 * (t - 0.36 - off * 0.05)) * janela(g, 0.36, 0.92, 0.12)
            if nome == "triste":
                raise_ = raise_ - (8 if perfil.get("besta") else 18)
            if perfil.get("besta"):
                raise_ = np.clip(raise_, -7, 9)
            if nome == "andar":
                raise_ = raise_ + 8 * np.sin(2 * ph_ + off)
            pose.rot("aleta_" + lado, roll=-s * raise_, pitch=-0.12 * raise_)
            if "aleta2_" + lado in ossos:
                pose.rot("aleta2_" + lado, roll=s * 0.9 * sec(g, raise_, 6.5, 0.25), pitch=0.0)
    # 0c) braços em repouso abertos (T-pose): todos os clipes abaixam o repouso (cap para não passar da vertical)
    for lado, s in (("e", 1.0), ("d", -1.0)):
        r = info.get("asa_rest", {}).get(lado, 0.0)
        n = "asa_" + lado
        if r > 20 and n in ossos:
            rot = d.setdefault(n, {}).setdefault("rot", np.zeros((len(t), 3)))
            raise_ = np.minimum(-s * rot[:, 1] - 0.7 * r, 172 - r)
            rot[:, 1] = -s * raise_
    # 1) asa caída no `triste` (membros que repousam abertos)
    if nome == "triste" and perfil.get("asa_caida"):
        for lado in ("e", "d"):
            r = info["asa_rest"].get(lado, 0.0)
            if r > 8 and "asa_" + lado in ossos:
                pose.asa(lado, raise_=-perfil["asa_caida"] * r)
    # 2) slime: mapeia os ossos genéricos para raiz/corpo/topo
    if perfil.get("slime"):
        return slime_pose(pose, g, H, nome, ossos)
    # 3) quadrúpedes / dragão-besta: asa (pata dianteira) levanta para frente em vez de abrir para o lado
    if (perfil.get("quad") and nome != "andar") or perfil.get("besta"):
        for lado, s in (("e", 1.0), ("d", -1.0)):
            ch = d.get("asa_" + lado)
            if not ch or "rot" not in ch:
                continue
            rot = ch["rot"]
            raise_ = -s * rot[:, 1]
            kb_ = 0.34 if perfil.get("besta") else 0.62
            ch["rot"] = np.stack([-kb_ * np.clip(raise_, -40, None) + 0.4 * rot[:, 0], -s * 0.12 * raise_, 0 * raise_], 1)
    # 4) cadeia do pescoço: a rotação da cabeça é repartida com atraso entre os ossos do pescoço
    R = cabeca_pose(pose)
    pescocos = [n for n in ("pescoco", "pescoco2", "pescoco3") if n in ossos]
    if R is not None and pescocos:
        parts = []
        for share, f, z in ([(0.26, 3.2, 0.5), (0.30, 4.4, 0.45)] if len(pescocos) < 3 else
                            [(0.20, 3.0, 0.5), (0.24, 4.0, 0.45), (0.26, 5.2, 0.42)])[:len(pescocos)]:
            parts.append(np.stack([share * lag(g, R[:, i], f, z) for i in range(3)], 1))
        for n, part in zip(pescocos, parts):
            pose.rot(n, pitch=part[:, 0], roll=part[:, 1], yaw=part[:, 2])
        d["cabeca"]["rot"] = R - sum(parts)
        ph = 2 * math.pi * t / g.dur
        if nome == "idle":
            pose.rot("pescoco", pitch=2.2 * np.sin(ph - 1.0))
            if "pescoco2" in ossos:
                pose.rot("pescoco2", pitch=-1.8 * np.sin(ph - 1.0), roll=2 * np.sin(2 * ph))
            if "pescoco3" in ossos:
                pose.rot("pescoco3", pitch=1.6 * np.sin(ph - 1.4), roll=-1.5 * np.sin(2 * ph + 0.5))
        if nome == "andar":
            pose.rot("pescoco", pitch=7 * np.sin(2 * ph - 0.6))
            if "pescoco2" in ossos:
                pose.rot("pescoco2", pitch=-9 * np.sin(2 * ph - 1.1))
        if nome in ("feliz", "atencao", "comemorar", "surpreso"):
            pose.rot("pescoco", pitch=-18 * sec(g, upv / H, 4.0, 0.35) * 8)
    # 5) secundárias: cauda, ponta da asa, orelhas (inércia da cabeça e do pulo)
    if R is not None:
        Rh = d["cabeca"]["rot"] if "cabeca" in d else R
    for i, n in enumerate(("rabo", "rabo2", "rabo3", "rabo4")):
        if n in ossos and i > 0:
            base = d.get("rabo", {}).get("rot")
            if base is None:
                base = np.zeros((len(t), 3))
            fq, amp_ = ((6.0, 1.4), (5.0, 1.6), (4.2, 1.7))[i - 1]
            seg = np.stack([sec(g, base[:, k], fq, 0.28) for k in range(3)], 1)
            pose.rot(n, pitch=-amp_ * seg[:, 0] + 90 * inerc, roll=0, yaw=-amp_ * seg[:, 2])
    if "rabo" in ossos:
        pose.rot("rabo", pitch=-60 * inerc)
    for lado, s in (("e", 1.0), ("d", -1.0)):
        n2 = "asa2_" + lado
        if n2 in ossos:
            base = d.get("asa_" + lado, {}).get("rot", np.zeros((len(t), 3)))
            seg = np.stack([sec(g, base[:, k], 6.5, 0.25) for k in range(3)], 1)
            pose.rot(n2, pitch=-0.9 * seg[:, 0], roll=-0.9 * seg[:, 1], yaw=-0.9 * seg[:, 2])
        no = "orelha_" + lado
        if no in ossos:
            hr = d.get("cabeca", {}).get("rot", np.zeros((len(t), 3)))
            seg = np.stack([sec(g, hr[:, k], 6.0, 0.3) for k in range(3)], 1)
            ph = 2 * math.pi * t / g.dur
            pose.rot(no, pitch=-2.2 * seg[:, 0] + 160 * inerc, roll=s * (-1.8 * seg[:, 1] + 160 * inerc * 0.4), yaw=-1.2 * seg[:, 2])
            if nome in ("idle", "atencao"):
                pose.rot(no, roll=s * 3.0 * np.sin(2 * ph + (0 if lado == "e" else 1.7)))
    # 5b) dragão-besta: pé (pe2) compensa a perna para ficar assentado; yaw da coluna/cabeça limitado (sempre de frente)
    if perfil.get("besta"):
        for lado in ("e", "d"):
            if "pe_" + lado in d and "rot" in d["pe_" + lado] and "pe2_" + lado in ossos:
                pr = d["pe_" + lado]["rot"][:, 0]
                pose.rot("pe2_" + lado, pitch=-0.75 * pr)
        ym = perfil.get("yaw_max", 12.0)
        for osso in ("raiz", "quadril", "tronco", "pescoco", "pescoco2", "pescoco3", "cabeca"):
            if osso in d and "rot" in d[osso]:
                d[osso]["rot"][:, 2] = np.clip(d[osso]["rot"][:, 2], -ym, ym)
    # 6) cobertura total: todos os ossos com canais de rot/loc/scl em todos os clipes
    for osso in ossos:
        pose.rot(osso)
        pose.loc(osso)
        pose.scl(osso)
    return pose


def slime_pose(p, g, H, nome, ossos):
    q = Pose(g)
    t = g.t
    d = p.d
    ch = d.get("raiz", {})
    for k in ("rot", "loc", "scl"):
        if k in ch:
            q._b("raiz")[k] = ch[k].copy()
    sy = ch["scl"][:, 1] if "scl" in ch else np.ones_like(t)
    # tronco/quadril -> corpo (inclinação), cabeça -> topo
    for b, f in (("quadril", 0.7), ("tronco", 0.7)):
        if b in d and "rot" in d[b]:
            q.rot("corpo", *(d[b]["rot"] * f).T)
        if b in d and "loc" in d[b]:
            q.loc("corpo", *(d[b]["loc"] * 0.5).T)
    if "cabeca" in d and "rot" in d["cabeca"]:
        q.rot("topo", *(d["cabeca"]["rot"] * 0.55).T)
    # gelatina: o topo fica para trás do squash da raiz (follow-through) e o corpo tem meia mola
    topo_sy = np.clip(1 + 1.0 * (lag(g, sy, 3.0, 0.2) - sy), 0.6, 1.5)
    q.squash("topo", topo_sy)
    q.squash("corpo", np.clip(1 + 0.45 * (lag(g, sy, 4.2, 0.3) - sy), 0.7, 1.4))
    # braço/asa levantado do clipe base vira inclinação e esticada do slime (acenar, atenção, feliz)
    raise_ = -(d.get("asa_e", {}).get("rot", np.zeros((len(t), 3)))[:, 1])
    raise_d = (d.get("asa_d", {}).get("rot", np.zeros((len(t), 3)))[:, 1])
    if nome in ("acenar", "atencao"):
        q.rot("topo", roll=0.20 * raise_, pitch=-0.05 * raise_)
        q.rot("corpo", roll=0.07 * raise_)
        q.squash("corpo", 1 + 0.0006 * np.clip(raise_, 0, None))
    if nome in ("feliz", "comemorar"):
        q.squash("topo", 1 + 0.0004 * np.clip(raise_ + raise_d, 0, None))
    ph = 2 * math.pi * t / g.dur
    if nome in ("idle", "triste"):
        k = 0.012 if nome == "idle" else 0.02
        q.squash("topo", 1 + k * np.sin(2 * ph - 0.9))
    for osso in ossos:
        q.rot(osso)
        q.loc(osso)
        q.scl(osso)
    return q


# ---------------------------------------------------------------------------------------------------
# Export + pós-processamento do glb
# ---------------------------------------------------------------------------------------------------
def exportar(caminho):
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.frame_start = 0
    bpy.context.scene.frame_end = 300
    bpy.ops.export_scene.gltf(
        filepath=str(caminho), export_format="GLB", export_yup=True, export_apply=False,
        export_materials="EXPORT", export_vertex_color="NONE", export_normals=False, export_tangents=False,
        export_texcoords=True, export_cameras=False, export_lights=False,
        export_skins=True, export_def_bones=False, export_animations=True, export_animation_mode="NLA_TRACKS",
        export_force_sampling=True, export_optimize_animation_size=True, export_frame_step=1, export_extras=False,
        use_selection=False)


def _ler(js, bin_, i):
    a = js["accessors"][i]
    v = js["bufferViews"][a["bufferView"]]
    nc = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1", 5122: "<i2", 5120: "i1"}[a["componentType"]]
    esz = np.dtype(dt).itemsize
    stride = v.get("byteStride", nc * esz)
    off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    n = a["count"]
    raw = np.frombuffer(bin_, np.uint8, count=(n - 1) * stride + nc * esz, offset=off)
    arr = np.lib.stride_tricks.as_strided(raw, shape=(n, nc * esz), strides=(stride, 1)).copy().view(dt).reshape(n, nc)
    return arr


def quantizar_pele(js, bin_):
    """JOINTS_0 -> ubyte, WEIGHTS_0 -> ubyte normalizado (soma 255): 8 bytes por vértice em vez de 24."""
    bin_ = bytearray(bin_)
    for m in js["meshes"]:
        for pr in m["primitives"]:
            at = pr["attributes"]
            if "JOINTS_0" not in at:
                continue
            j = _ler(js, bin_, at["JOINTS_0"]).astype(np.int64)
            w = _ler(js, bin_, at["WEIGHTS_0"]).astype(np.float64)
            w = w / np.maximum(w.sum(1, keepdims=True), 1e-9)
            q = np.round(w * 255).astype(np.int64)
            falta = 255 - q.sum(1)
            q[np.arange(len(q)), np.argmax(q, 1)] += falta
            q = np.maximum(q, 0)
            j = np.where(q == 0, 0, j)
            assert j.max() < 256
            for nome, arr, ct in (("JOINTS_0", j.astype(np.uint8), 5121), ("WEIGHTS_0", q.astype(np.uint8), 5121)):
                data = arr.tobytes()
                js["bufferViews"].append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(data), target=34962))
                bin_ += data + b"\0" * ((-len(data)) % 4)
                a = dict(bufferView=len(js["bufferViews"]) - 1, componentType=ct, count=len(arr), type="VEC4")
                if nome == "WEIGHTS_0":
                    a["normalized"] = True
                js["accessors"].append(a)
                at[nome] = len(js["accessors"]) - 1
    return bytes(bin_)


def restaurar_materiais(js, bin_, entrada):
    """Copia materiais, texturas, samplers e imagens do glb de entrada e religa cada nó ao material que tinha."""
    ji, bi = ab.ler_glb(entrada)
    mat_in = {}
    for n in ji["nodes"]:
        if "mesh" in n:
            mat_in[n["name"]] = [pr.get("material") for pr in ji["meshes"][n["mesh"]]["primitives"]]
    for k in ("materials", "textures", "samplers", "images"):
        if k in ji:
            js[k] = copy.deepcopy(ji[k])
        else:
            js.pop(k, None)
    bin_ = bytearray(bin_)
    for img in js.get("images", []):
        v = ji["bufferViews"][img["bufferView"]]
        data = bi[v.get("byteOffset", 0): v.get("byteOffset", 0) + v["byteLength"]]
        js["bufferViews"].append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(data)))
        bin_ += data + b"\0" * ((-len(data)) % 4)
        img["bufferView"] = len(js["bufferViews"]) - 1
    for n in js["nodes"]:
        if "mesh" in n and n["name"] in mat_in:
            lista_m = mat_in[n["name"]]
            for k, pr in enumerate(js["meshes"][n["mesh"]]["primitives"]):
                # um material por primitiva (olhos: preto + toon); se a contagem mudou, usa o da primeira
                mt = lista_m[k] if len(lista_m) == len(js["meshes"][n["mesh"]]["primitives"]) else lista_m[0]
                if mt is None:
                    pr.pop("material", None)
                else:
                    pr["material"] = mt
    li.forcar_nearest(js)  # NEAREST/NEAREST sem mipmap (minFilter 9984 mistura as linhas da rampa no celular)
    ext = set(ji.get("extensionsUsed", []))
    js["extensionsUsed"] = sorted(ext)
    js.pop("extensionsRequired", None)
    return bytes(bin_)


def coletar_lixo(js, bin_):
    """Como ab._coletar_lixo, mas preserva os bufferViews das imagens."""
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
    for a in accs:
        for k in ("min", "max"):
            if k in a:
                a[k] = [round(float(x), 6) for x in a[k]]
    js["accessors"], js["bufferViews"] = accs, novas
    js["buffers"] = [dict(byteLength=len(saida))]
    return bytes(saida)


def enxugar_saidas(saida):
    """Orçamento do dragão-besta (21 ossos x 13 clipes): tira min/max dos acessores de SAÍDA das animações (opcionais no
    glTF; só a entrada de tempo precisa deles). Poupa ~80 KB de json."""
    js, bin_ = ab.ler_glb(saida)
    saidas = {sm["output"] for an in js.get("animations", []) for sm in an["samplers"]}
    for i in saidas:
        js["accessors"][i].pop("min", None)
        js["accessors"][i].pop("max", None)
    return ab.escrever_glb(saida, js, bin_)


def pos_processar(saida, entrada):
    js, bin_ = ab.ler_glb(saida)
    bin_ = ab._reduzir_animacoes(js, bin_)
    bin_ = quantizar_pele(js, bin_)
    bin_ = restaurar_materiais(js, bin_, entrada)
    bin_ = coletar_lixo(js, bin_)
    return ab.escrever_glb(saida, js, bin_)


# ---------------------------------------------------------------------------------------------------
# Conferência
# ---------------------------------------------------------------------------------------------------
def conferir(entrada, saida, verbose=False):
    """Compara a saída com a entrada: nós, olhos, materiais/sampler/textura/imagem, UVs, canais das animações."""
    a, ba = ab.ler_glb(entrada)
    b, bb = ab.ler_glb(saida)
    av = []
    na = {n["name"] for n in a["nodes"]}
    nb = {n["name"] for n in b["nodes"]}
    if na - nb:
        av.append(f"nós perdidos: {sorted(na - nb)}")
    if a.get("materials") != b.get("materials"):
        av.append("materiais diferentes")
    if a.get("textures") != b.get("textures"):
        av.append("textura diferente")
    if b.get("samplers") != [dict(magFilter=9728, minFilter=9728, wrapS=33071, wrapT=33071)]:
        av.append(f"sampler não é NEAREST/NEAREST sem mipmap: {b.get('samplers')}")
    if any(m.get("doubleSided") for m in b["materials"]):
        av.append("doubleSided ligado")
    if "KHR_materials_unlit" not in b.get("extensionsUsed", []):
        av.append("sem KHR_materials_unlit")

    def imagem(js, bn):
        v = js["bufferViews"][js["images"][0]["bufferView"]]
        return bn[v.get("byteOffset", 0): v.get("byteOffset", 0) + v["byteLength"]]
    if imagem(a, ba) != imagem(b, bb):
        av.append("imagem da rampa diferente")

    def uvs(js, bn, nome):
        for n in js["nodes"]:
            if n["name"] == nome and "mesh" in n:
                pr = js["meshes"][n["mesh"]]["primitives"][0]
                if "TEXCOORD_0" not in pr["attributes"]:
                    return None
                uv = _ler(js, bn, pr["attributes"]["TEXCOORD_0"])
                pos = _ler(js, bn, pr["attributes"]["POSITION"])
                return np.round(np.concatenate([pos, uv], 1), 4)
        return None
    for n in sorted(na):
        ua, ub = uvs(a, ba, n), uvs(b, bb, n)
        if (ua is None) != (ub is None):
            av.append(f"UV de {n}: presença mudou")
        elif ua is not None:
            sa = np.unique(ua[:, 3:], axis=0)
            sb = np.unique(ub[:, 3:], axis=0)
            if sa.shape != sb.shape or not np.allclose(sa, sb):
                av.append(f"UV de {n} diferente")
            if len(ua) != len(ub):
                av.append(f"{n}: {len(ua)} -> {len(ub)} vértices")
    # canais por clipe
    anims = {an["name"]: an for an in b.get("animations", [])}
    faltam = [c for c in CLIPES_NOMES if c not in anims]
    if faltam:
        av.append(f"clipes ausentes: {faltam}")
    alvos = [{(c["target"]["node"], c["target"]["path"]) for c in an["channels"]} for an in anims.values()]
    if alvos and any(x != alvos[0] for x in alvos):
        av.append("clipes com conjuntos de canais diferentes")
    return av


# ---------------------------------------------------------------------------------------------------
def perfil_de(nome_arquivo, forcado=None):
    esp = forcado or pathlib.Path(nome_arquivo).stem.split("_")[0]
    return esp, dict(PADRAO, **PERFIS.get(esp, {}))


def processar(entrada, saida, forcado=None, verbose=False):
    entrada, saida = pathlib.Path(entrada), pathlib.Path(saida)
    esp, perfil = perfil_de(entrada, forcado)
    print(f"[{entrada.name}] perfil '{esp}'" + ("" if esp in PERFIS else " (padrão: espécie desconhecida)"))
    arm, info, objs = montar(entrada, perfil, verbose)
    ossos = list(info["nomes"])
    H = info["H"]
    for cn in CLIPES_NOMES:
        dur, loop, fn = CLIPES_TOON[cn]
        fn = clip_perfil(cn, fn, perfil)

        def gerar(g, HH, fn=fn, cn=cn):
            return adaptar(fn(g, HH), g, HH, cn, perfil, info, ossos)
        ab.montar_clipe(arm, cn, dur, loop, gerar, H)
    saida.parent.mkdir(parents=True, exist_ok=True)
    exportar(saida)
    tam = pos_processar(saida, entrada)
    if perfil.get("besta"):
        tam = enxugar_saidas(saida)
    av = conferir(entrada, saida, verbose)
    print(f"   -> {saida} ({tam / 1024:.0f} KB)" + ("  AVISOS: " + "; ".join(av) if av else "  (nós, materiais, rampa, sampler, UVs e canais conferem)"))
    if tam > 600 * 1024:
        print("   AVISO: acima de 600 KB!")
    return tam


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada", help=".glb toon ou pasta com .glb")
    ap.add_argument("-o", "--saida", help="arquivo/pasta de saída (padrão: <nome>_anim.glb ou <pasta>_anim/)")
    ap.add_argument("--perfil", help="força a espécie (pato, pinguim, dragao, slime, unicornio, cachorro, gato, coruja)")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    ent = pathlib.Path(a.entrada)
    if ent.is_dir():
        saida = pathlib.Path(a.saida) if a.saida else ent.parent / (ent.name + "_anim")
        arquivos = sorted(ent.glob("*.glb"))
        destinos = [saida / f.name for f in arquivos]
    else:
        arquivos = [ent]
        if a.saida and not a.saida.endswith(".glb"):
            destinos = [pathlib.Path(a.saida) / ent.name]
        else:
            destinos = [pathlib.Path(a.saida) if a.saida else ent.with_name(ent.stem + "_anim.glb")]
    for f, d in zip(arquivos, destinos):
        processar(f, d, a.perfil, a.verbose)


if __name__ == "__main__":
    main()
