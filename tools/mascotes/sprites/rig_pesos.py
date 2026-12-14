"""Pesos de skinning do rig 2D (espelho em numpy do algoritmo de PuppetSkin.kt).

negro_rig.json: ossos (nome, pai, pivo) e regioes (osso, poligonos e/ou eixo+raio, pena em px, rampa opcional).
Algoritmo (grade de `grade` px sobre o quadro tam x tam):
 1. rotulo por celula: as regioes, na ordem do json, sobrescrevem; o resto e do osso "base";
 2. peso bruto de cada osso = borrao gaussiano (sigma = pena da regiao do osso, em px) do rotulo one-hot;
 3. rampa: perto do pivo o osso entrega parte do peso ao pai (smoothstep entre r0 e r1);
 4. normaliza para somar 1.
"""
import json
import math
import numpy as np


def carregar(caminho):
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _in_poly(px, py, poly):
    inside = np.zeros(px.shape, bool)
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        cond = ((yi > py) != (yj > py)) & (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi)
        inside ^= cond
        j = i
    return inside


def _dist_seg(px, py, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / (l2 + 1e-12), 0, 1)
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy))


def mascara_regiao(reg, px, py):
    m = np.zeros(px.shape, bool)
    for poly in reg.get("poligonos", []):
        m |= _in_poly(px, py, poly)
    eixo = reg.get("eixo")
    if eixo:
        r = reg["raio"]
        for a, b in zip(eixo[:-1], eixo[1:]):
            m |= _dist_seg(px, py, a, b) <= r
    return m


def _gauss1d(sig_cells):
    if sig_cells < 0.3:
        return np.array([1.0])
    r = int(math.ceil(3 * sig_cells))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig_cells) ** 2)
    return k / k.sum()


def _blur(a, sig_cells):
    k = _gauss1d(sig_cells)
    r = len(k) // 2
    p = np.pad(a, r, mode="edge")
    # separavel
    tmp = np.zeros((p.shape[0], a.shape[1]))
    for i, w in enumerate(k):
        tmp += w * p[:, i:i + a.shape[1]]
    out = np.zeros_like(a)
    for i, w in enumerate(k):
        out += w * tmp[i:i + a.shape[0], :]
    return out


def smooth01(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def pesos(rig):
    tam = rig["tam"]
    g = rig.get("grade", 4)
    n = tam // g
    cs = (np.arange(n) + 0.5) * g
    px, py = np.meshgrid(cs, cs)
    ossos = rig["ossos"]
    idx = {o["nome"]: i for i, o in enumerate(ossos)}
    base = idx[rig.get("base", "torso")]
    rot = np.full((n, n), base, int)
    pena = {i: 5.0 for i in range(len(ossos))}
    for reg in rig["regioes"]:
        b = idx[reg["osso"]]
        rot[mascara_regiao(reg, px, py)] = b
        pena[b] = reg.get("pena", 5.0)
    W = np.zeros((len(ossos), n, n))
    for b in range(len(ossos)):
        W[b] = _blur((rot == b).astype(float), pena[b] / g)
    # rampas
    for reg in rig["regioes"]:
        if "rampa" not in reg:
            continue
        b = idx[reg["osso"]]
        pai = idx[ossos[b]["pai"]]
        r0, r1 = reg["rampa"]
        pv = ossos[b]["pivo"]
        d = np.hypot(px - pv[0], py - pv[1])
        keep = smooth01((d - r0) / (r1 - r0))
        moved = W[b] * (1 - keep)
        W[b] -= moved
        W[pai] += moved
    s = W.sum(axis=0)
    W /= np.maximum(s, 1e-9)
    return W, g


def dominante(W):
    return W.argmax(axis=0)
