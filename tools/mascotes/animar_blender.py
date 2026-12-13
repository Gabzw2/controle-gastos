#!/usr/bin/env python3
"""Anima os mascotes 3D: esqueleto chibi genérico + clipes glTF (Blender como módulo Python, `bpy`).

Uso (precisa de Python 3.13 com `pip install bpy`, veja ANIMACOES.md):
    python animar_blender.py ENTRADA.glb|PASTA [-o SAIDA.glb|PASTA] [--perfil NOME] [-v]

Para cada .glb de entrada (gerado por gerar_mascotes.py):
 1. importa o glb (corpo = malha única, acessórios = nós separados, olhos = olho_e/olho_d);
 2. detecta pela geometria do corpo: pescoço, pés, asas/braços e rabo, e cria a armature
    (raiz, quadril, tronco, cabeça, asa_e/asa_d, pe_e/pe_d, rabo);
 3. skinning automático (Blender "parent with automatic weights") no corpo; roupas (peças coladas no
    corpo) herdam os pesos do corpo; chapéus, máscaras, lupa etc. ficam presos ao osso mais próximo;
    olhos presos à cabeça (nomes olho_e/olho_d preservados);
 4. cria as animações "idle", "feliz", "acenar", "triste", "atencao", "andar" (NLA -> glTF animations);
 5. exporta .glb com materiais PBR, COLOR_0 e nomes de nós, e compacta (COLOR_0 em ubyte).
"""
import argparse
import json
import math
import pathlib
import struct
import sys

try:
    import bpy
    import numpy as np
    from mathutils import Euler, Matrix, Quaternion, Vector
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
except ImportError:  # pragma: no cover
    sys.exit("Precisa do módulo bpy (Python 3.13): /tmp/bvenv/bin/pip install bpy  (veja tools/mascotes/ANIMACOES.md)")

FPS = 30
SUB = 10  # subamostras por quadro nos sinais (para molas/atrasos estáveis)

# Ajustes por espécie (o prefixo do arquivo, ex.: "slime_classico.glb" -> "slime"). Tudo opcional.
PERFIS = {
    "slime": {"pes": False, "bracos": False, "rabo": False},
}


# ============================================================================
# Util: sinais (arrays numpy amostrados em FPS*SUB) para as curvas de animação
# ============================================================================
class Grade:
    def __init__(self, dur, loop):
        self.dur, self.loop = dur, loop
        self.n = int(round(dur * FPS))
        self.t = np.arange(self.n * SUB + 1) / (FPS * SUB)
        self.dt = 1.0 / (FPS * SUB)

    def z(self):
        return np.zeros_like(self.t)

    def um(self):
        return np.ones_like(self.t)


def pchip(xs, ys, x, flat_ends=True):
    """Hermite cúbica monótona (passa pelas chaves, sem overshoot além delas: o overshoot é pedido nas chaves)."""
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(ys)
    for i in range(1, len(ys) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    if not flat_ends:
        m[0], m[-1] = d[0], d[-1]
    x = np.clip(x, xs[0], xs[-1])
    k = np.clip(np.searchsorted(xs, x, side="right") - 1, 0, len(xs) - 2)
    hh = h[k]
    s = (x - xs[k]) / hh
    h00 = (1 + 2 * s) * (1 - s) ** 2
    h10 = s * (1 - s) ** 2
    h01 = s * s * (3 - 2 * s)
    h11 = s * s * (s - 1)
    return h00 * ys[k] + h10 * hh * m[k] + h01 * ys[k + 1] + h11 * hh * m[k + 1]


def K(g, pts):
    """Curva por chaves [(t, v), ...]. Em loop, repete periodicamente (primeira e última chave devem coincidir)."""
    pts = sorted(pts)
    if g.loop:
        ext = [(t - g.dur, v) for t, v in pts[:-1]] + pts + [(t + g.dur, v) for t, v in pts[1:]]
        return pchip([p[0] for p in ext], [p[1] for p in ext], g.t, flat_ends=False)
    return pchip([p[0] for p in pts], [p[1] for p in pts], g.t)


def lag(g, sig, freq, zeta=0.45):
    """Segue o sinal com uma mola amortecida de 2a ordem (follow-through / overshoot)."""
    w = 2 * math.pi * freq
    n = len(sig)
    src = np.concatenate([sig[:-1], sig[:-1], sig]) if g.loop else np.concatenate([np.full(SUB * 6, sig[0]), sig])
    x, v = src[0], 0.0
    out = np.empty_like(src)
    dt = g.dt
    for i, tgt in enumerate(src):
        a = w * w * (tgt - x) - 2 * zeta * w * v
        v += a * dt
        x += v * dt
        out[i] = x
    if g.loop:
        return out[n - 1 + n - 1: n - 1 + n - 1 + n]
    return out[SUB * 6:]


def spring_hit(g, t0, amp, freq, decay, delay=0.0):
    tau = np.maximum(g.t - t0 - delay, 0)
    return np.where(g.t >= t0 + delay, amp * np.exp(-decay * tau) * np.cos(2 * math.pi * freq * tau), 0.0)


def janela(g, a, b, fade=0.08):
    """0 fora de [a,b], 1 dentro, com rampas suaves."""
    up = np.clip((g.t - a) / fade, 0, 1)
    dn = np.clip((b - g.t) / fade, 0, 1)
    s = np.minimum(up, dn)
    return s * s * (3 - 2 * s)


def vol(sy):
    """Squash & stretch preservando volume: (sx, sy, sz)."""
    return 1.0 / np.sqrt(sy), sy, 1.0 / np.sqrt(sy)


class Pose:
    """Acumula canais por osso: rot (pitch, roll, yaw em graus, eixos do personagem), loc (x, cima, frente), scl."""

    def __init__(self, g):
        self.g = g
        self.d = {}

    def _b(self, bone):
        return self.d.setdefault(bone, {})

    def rot(self, bone, pitch=0.0, roll=0.0, yaw=0.0):
        b = self._b(bone)
        cur = b.get("rot", np.zeros((len(self.g.t), 3)))
        for i, v in enumerate((pitch, roll, yaw)):
            cur[:, i] = cur[:, i] + v
        b["rot"] = cur

    def loc(self, bone, x=0.0, up=0.0, front=0.0):
        b = self._b(bone)
        cur = b.get("loc", np.zeros((len(self.g.t), 3)))
        for i, v in enumerate((x, up, front)):
            cur[:, i] = cur[:, i] + v
        b["loc"] = cur

    def scl(self, bone, sx=1.0, sy=1.0, sz=1.0):
        b = self._b(bone)
        cur = b.get("scl", np.ones((len(self.g.t), 3)))
        for i, v in enumerate((sx, sy, sz)):
            cur[:, i] = cur[:, i] * v
        b["scl"] = cur

    def squash(self, bone, sy):
        self.scl(bone, *vol(sy))

    def asa(self, lado, raise_=0.0, pitch=0.0, yaw=0.0):
        """Asa/braço: raise_ > 0 levanta para cima/fora (graus); pitch > 0 vai para trás."""
        s = 1.0 if lado == "e" else -1.0
        self.rot("asa_" + lado, pitch=pitch, roll=-s * raise_, yaw=s * yaw)


# ============================================================================
# Clipes
# ============================================================================
def clip_idle(g, H):
    p = Pose(g)
    ph = 2 * math.pi * g.t / g.dur
    resp = np.sin(ph - 0.6)
    sy = 1 + 0.020 * resp
    p.squash("raiz", sy)
    p.scl("tronco", 1.0, 1 + 0.012 * resp, 1.0)
    p.rot("tronco", pitch=-1.6 * resp, roll=1.2 * np.sin(ph + 0.8))
    p.rot("quadril", roll=2.4 * np.sin(ph + 0.8), yaw=2.0 * np.sin(ph - 0.3))
    p.loc("quadril", x=0.007 * H * np.sin(ph + 0.8))
    p.rot("cabeca", pitch=2.4 * np.sin(2 * ph - 0.3) - 1.0, roll=5.0 * np.sin(ph - 1.0) + 1.2 * np.sin(2 * ph),
          yaw=8.0 * np.sin(ph - 0.4) + 3.0 * np.sin(2 * ph + 1.0))
    p.scl("cabeca", 1.0, 1 - 0.010 * resp, 1.0)
    for lado, off in (("e", 0.0), ("d", 0.9)):
        p.asa(lado, raise_=7 + 9 * np.sin(2 * ph + 0.3 + off) + 3 * np.sin(ph), pitch=5 * np.sin(2 * ph + 1.2 + off))
    p.rot("rabo", yaw=16 * np.sin(3 * ph + 0.5), pitch=4 * np.sin(ph))
    return p


def clip_feliz(g, H):
    p = Pose(g)
    t = g.t
    a, b = 0.30, 0.92  # decolagem e pouso
    air = (t > a) & (t < b)
    u = np.clip((t - a) / (b - a), 0, 1)
    h = np.where(air, 4 * 0.30 * H * u * (1 - u), 0.0)
    p.loc("raiz", up=h)
    # Sempre de frente (3/4): sem giro no eixo vertical. Antecipação inclinando para a frente, peito aberto no ápice,
    # impacto no pouso; só um balanço curto de yaw (±10°) para dar vida.
    p.rot("raiz", yaw=K(g, [(0, 0), (0.12, -5), (a, -9), (0.5, 7), (0.7, -4), (b, 3), (1.2, -1), (1.6, 0)]),
          pitch=K(g, [(0, 0), (a - 0.04, 7), (a + 0.06, -9), (0.62, -6), (b - 0.02, 2), (b + 0.06, 8), (b + 0.24, -2), (1.6, 0)]))
    sy = K(g, [(0, 1), (0.12, 0.96), (a - 0.04, 0.80), (a, 0.82), (a + 0.05, 1.12), (0.5, 1.05), (0.61, 0.98), (0.78, 1.04), (b - 0.02, 1.07),
               (b + 0.05, 0.76), (b + 0.14, 1.09), (b + 0.24, 0.95), (b + 0.36, 1.025), (b + 0.5, 0.995), (1.6, 1.0)])
    p.squash("raiz", sy)
    ssy = lag(g, sy, 3.6, 0.38)
    p.scl("cabeca", 1.0, 1 + 0.30 * (ssy - 1), 1.0)
    p.scl("tronco", 1.0, 1 + 0.25 * (ssy - 1), 1.0)
    p.rot("tronco", pitch=K(g, [(0, 0), (a - 0.04, 9), (a + 0.08, -12), (0.6, -4), (b - 0.02, 3), (b + 0.08, 12), (b + 0.26, -5), (1.3, 1), (1.6, 0)]),
          roll=K(g, [(0, 0), (0.5, 5), (0.75, -5), (b + 0.1, 3), (1.2, -1), (1.6, 0)]))
    p.rot("cabeca", pitch=K(g, [(0, 0), (a - 0.02, 8), (a + 0.12, -16), (0.62, -9), (0.85, -2), (b + 0.06, 17), (b + 0.2, -7), (1.2, 3), (1.45, -0.6), (1.6, 0)]),
          roll=K(g, [(0, 0), (0.5, 7), (0.78, -7), (b + 0.12, 4), (1.25, -2), (1.6, 0)]),
          yaw=K(g, [(0, 0), (0.45, -8), (0.8, 6), (b + 0.2, -3), (1.6, 0)]))
    for lado, dl in (("e", 0.0), ("d", 0.035)):
        rz = K(g, [(0, 0), (0.14 + dl, -14), (a + dl, -28), (a + 0.07 + dl, 78), (0.5 + dl, 158), (0.62 + dl, 134), (0.74 + dl, 156), (0.86 + dl, 128), (b + 0.03 + dl, 118),
                   (b + 0.15 + dl, 20), (b + 0.27 + dl, -14), (b + 0.42 + dl, 7), (b + 0.58 + dl, -2), (1.6, 0)])
        flap = 14 * np.sin(2 * math.pi * 5.5 * (t - 0.36 - dl)) * janela(g, 0.36 + dl, 0.9 + dl, 0.12)
        pr = K(g, [(0, 0), (0.14, 22), (a, 30), (a + 0.1, -18), (0.62, -8), (b, -6), (b + 0.14, 10), (b + 0.3, -3), (1.6, 0)])
        p.asa(lado, raise_=rz + flap, pitch=pr)
    p.rot("rabo", yaw=26 * np.sin(2 * math.pi * 6.5 * np.maximum(t - 0.95, 0)) * np.exp(-2.2 * np.maximum(t - 0.95, 0)) * (t > 0.95),
          pitch=K(g, [(0, 0), (a, 12), (0.5, -20), (b, -6), (b + 0.12, 14), (1.2, 0), (1.6, 0)]))
    tuck = janela(g, a + 0.08, b - 0.04, 0.1)
    for lado in ("e", "d"):
        p.rot("pe_" + lado, pitch=34 * tuck + 8 * (t > b) * np.exp(-9 * np.maximum(t - b, 0)) * np.sin(2 * math.pi * 3 * np.maximum(t - b, 0)))
    p.rot("quadril", roll=K(g, [(0, 0), (0.55, -3), (0.75, 3), (b + 0.12, -2), (1.3, 0.5), (1.6, 0)]))
    return p


def clip_acenar(g, H):
    p = Pose(g)
    t = g.t
    onda = janela(g, 0.34, 1.12, 0.10)
    beat = np.sin(2 * math.pi * 3.2 * (t - 0.34))
    up = K(g, [(0, 0), (0.12, -10), (0.34, 128), (0.40, 138), (0.52, 124), (1.12, 124), (1.2, 138), (1.30, -14), (1.42, 5), (1.5, 0)])
    p.asa("e", raise_=up + 21 * beat * onda, pitch=K(g, [(0, 0), (0.12, 12), (0.34, -10), (1.12, -10), (1.3, 8), (1.5, 0)]) + 6 * beat * onda,
          yaw=10 * beat * onda)
    p.asa("d", raise_=K(g, [(0, 0), (0.12, -6), (0.4, 6), (1.0, 5), (1.3, -5), (1.42, 2), (1.5, 0)]), pitch=K(g, [(0, 0), (0.3, 6), (1.2, 3), (1.5, 0)]))
    sy = 1 + 0.0 * t
    sy = K(g, [(0, 1), (0.12, 0.965), (0.30, 1.03), (0.4, 1.0), (1.5, 1.0)]) - 0.018 * np.abs(np.sin(2 * math.pi * 1.6 * (t - 0.34))) * onda
    p.squash("raiz", sy)
    p.rot("tronco", roll=K(g, [(0, 0), (0.12, 4), (0.4, -5), (1.1, -5), (1.35, 2), (1.5, 0)]) + 2.2 * beat * onda,
          pitch=K(g, [(0, 0), (0.12, 4), (0.4, -3), (1.2, -2), (1.5, 0)]))
    p.rot("quadril", roll=K(g, [(0, 0), (0.12, -2), (0.4, 3), (1.1, 3), (1.5, 0)]), yaw=K(g, [(0, 0), (0.4, 6), (1.1, 6), (1.5, 0)]))
    p.rot("cabeca", roll=K(g, [(0, 0), (0.14, -5), (0.42, 10), (1.1, 9), (1.32, -3), (1.42, 1), (1.5, 0)]) - 4 * beat * onda,
          pitch=K(g, [(0, 0), (0.14, 7), (0.40, -4), (0.6, 2), (0.8, -4), (1.0, 2), (1.2, -3), (1.35, 5), (1.5, 0)]),
          yaw=K(g, [(0, 0), (0.14, -6), (0.42, 8), (1.2, 6), (1.5, 0)]))
    p.rot("rabo", yaw=20 * np.sin(2 * math.pi * 4 * t) * onda)
    return p


def clip_triste(g, H):
    p = Pose(g)
    t = g.t
    d = g.dur
    # suspiro: inspira (0.2-1.0), segura, expira longo (1.3-2.3)
    insp = K(g, [(0, 0), (0.2, 0), (1.0, 1.0), (1.25, 1.0), (2.35, 0), (d, 0)])
    sy = 1 - 0.035 + 0.026 * insp
    p.squash("raiz", sy)
    p.scl("tronco", 1.0, 1 + 0.02 * insp, 1.0)
    p.rot("tronco", pitch=11 - 7 * insp, roll=1.5 * np.sin(2 * math.pi * t / d))
    p.rot("quadril", pitch=2.0 - 1.0 * insp)
    head = lag(g, K(g, [(0, 24), (0.6, 22), (1.0, 14), (1.3, 15), (2.0, 30), (2.45, 27), (d, 24)]), 3.0, 0.5)
    p.rot("cabeca", pitch=head, roll=3.5 * np.sin(2 * math.pi * t / d - 0.6) + 2, yaw=K(g, [(0, -8), (1.0, 4), (1.6, -2), (2.2, -12), (d, -8)]))
    for lado, off in (("e", 0.0), ("d", 0.15)):
        pen = lag(g, K(g, [(0, -14), (0.8, -9), (1.0, -4), (1.3, -5), (2.0, -18), (2.4, -14), (d, -14)]), 2.2, 0.5)
        p.asa(lado, raise_=pen, pitch=K(g, [(0, 10), (1.0, 4), (2.0, 14), (d, 10)]))
    p.rot("rabo", pitch=K(g, [(0, 24), (1.1, 12), (2.0, 28), (d, 24)]), yaw=6 * np.sin(2 * math.pi * t / d))
    for lado in ("e", "d"):
        p.rot("pe_" + lado, pitch=-3)
    return p


def clip_atencao(g, H):
    p = Pose(g)
    t = g.t
    hop = lambda c: np.where(np.abs(t - c) < 0.15, 0.034 * H * (1 - ((t - c) / 0.15) ** 2), 0.0)
    p.loc("raiz", up=hop(0.62) + hop(1.0) + hop(1.38))
    sy = K(g, [(0, 1), (0.12, 0.93), (0.22, 1.07), (0.34, 1.0), (0.5, 0.97), (0.62, 1.03), (0.76, 0.97), (0.88, 0.97), (1.0, 1.03), (1.14, 0.97),
               (1.26, 0.97), (1.38, 1.03), (1.52, 0.98), (1.65, 1.015), (1.8, 1.0)])
    p.squash("raiz", sy)
    p.rot("raiz", yaw=K(g, [(0, 0), (0.12, 4), (0.3, -16), (0.55, -22), (1.2, -22), (1.5, -4), (1.65, 3), (1.8, 0)]))
    p.rot("tronco", pitch=K(g, [(0, 0), (0.12, -4), (0.3, 12), (0.5, 10), (1.3, 10), (1.55, -3), (1.8, 0)]),
          roll=K(g, [(0, 0), (0.12, -3), (0.3, 9), (0.5, 8), (1.3, 8), (1.55, -2), (1.8, 0)]))
    p.rot("cabeca", pitch=K(g, [(0, 0), (0.12, -6), (0.32, 8), (0.55, 4), (1.3, 5), (1.55, -4), (1.8, 0)]),
          roll=K(g, [(0, 0), (0.3, -12), (0.55, -14), (0.8, -9), (1.1, -14), (1.3, -12), (1.55, 3), (1.8, 0)]),
          yaw=K(g, [(0, 0), (0.3, 10), (1.3, 8), (1.55, -2), (1.8, 0)]))
    beat = np.sin(2 * math.pi * 2.0 * (t - 0.45))
    on = janela(g, 0.4, 1.4, 0.1)
    p.asa("e", raise_=K(g, [(0, 0), (0.12, -8), (0.3, 105), (0.38, 112), (0.5, 100), (1.4, 100), (1.5, -10), (1.62, 4), (1.8, 0)]) + 6 * beat * on,
          pitch=K(g, [(0, 0), (0.3, -22), (1.4, -22), (1.6, 4), (1.8, 0)]) + 30 * beat * on, yaw=0)
    p.asa("d", raise_=K(g, [(0, 0), (0.12, -6), (0.5, 12), (0.8, 7), (1.2, 12), (1.5, -4), (1.8, 0)]), pitch=K(g, [(0, 0), (0.5, -8), (1.4, -8), (1.8, 0)]))
    p.rot("rabo", yaw=24 * np.sin(2 * math.pi * 5 * t) * janela(g, 0.4, 1.5, 0.1), pitch=K(g, [(0, 0), (0.4, -12), (1.4, -12), (1.8, 0)]))
    return p


def clip_andar(g, H):
    p = Pose(g)
    t = g.t
    ph = 2 * math.pi * t / g.dur  # 1 ciclo = 2 passos
    step = np.abs(np.sin(ph))  # 0 no contato, 1 no ar
    p.loc("raiz", up=0.045 * H * step)
    sy = 1 - 0.07 * (1 - step) ** 6 + 0.035 * step
    p.squash("raiz", sy)
    ssy = lag(g, sy, 4.5, 0.4)
    p.scl("cabeca", 1.0, 1 + 0.6 * (ssy - 1), 1.0)
    p.rot("quadril", roll=5.0 * np.sin(ph), yaw=8.0 * np.sin(ph - 0.3), pitch=3.0)
    p.rot("tronco", roll=-3.5 * np.sin(ph - 0.4), yaw=-5.0 * np.sin(ph - 0.3), pitch=3.0 - 2 * step)
    p.rot("cabeca", roll=-4.0 * np.sin(ph - 1.0), pitch=2.5 * np.sin(2 * ph - 1.4) - 2.0, yaw=-5.0 * np.sin(ph - 0.9))
    for lado, off in (("e", 0.0), ("d", math.pi)):
        s = np.sin(ph + off)
        p.asa(lado, raise_=24 + 22 * s, pitch=-22 * np.sin(ph + off + 0.5))  # balançam alternadas
        lift = np.maximum(s, 0)
        p.loc("pe_" + lado, up=0.05 * H * lift, front=0.03 * H * np.sin(ph + off))
        p.rot("pe_" + lado, pitch=-26 * np.sin(ph + off - 0.5) * 0.0 + 34 * lift - 8 * np.maximum(-s, 0))
    p.rot("rabo", yaw=15 * np.sin(2 * ph - 0.8), pitch=5 * np.sin(2 * ph - 0.3))
    return p


CLIPES = {
    "idle": (2.5, True, clip_idle),
    "feliz": (1.6, False, clip_feliz),
    "acenar": (1.5, False, clip_acenar),
    "triste": (3.0, True, clip_triste),
    "atencao": (1.8, False, clip_atencao),
    "andar": (1.0, True, clip_andar),
}


# ============================================================================
# Cena: import, análise, armature, skinning
# ============================================================================
def para_modelo(v):
    """Vetor do Blender (x, y, z; Z para cima, frente = -Y) -> (x, cima, frente) do glTF."""
    return np.array([v[0], v[2], -v[1]])


def B(x, cima, frente):
    """(x, cima, frente) -> Vector do Blender."""
    return Vector((x, -frente, cima))


def limpar_e_importar(caminho):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(caminho))
    objs = list(bpy.data.objects)
    raiz = next((o for o in objs if o.type == "EMPTY" and o.parent is None), None)
    nome = raiz.name if raiz else pathlib.Path(caminho).stem
    meshes = [o for o in objs if o.type == "MESH"]
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
    if raiz:
        bpy.data.objects.remove(raiz)
    return nome, {o.name: o for o in meshes}


def aplicar_transformacao(o):
    mw = o.matrix_world.copy()
    o.data.transform(mw)
    o.matrix_world = Matrix.Identity(4)
    o.data.update()


def coords_mundo(o):
    n = len(o.data.vertices)
    a = np.empty(n * 3, np.float32)
    o.data.vertices.foreach_get("co", a)
    a = a.reshape(n, 3)
    mw = np.array(o.matrix_world)
    w = a @ mw[:3, :3].T + mw[:3, 3]
    return np.stack([w[:, 0], w[:, 2], -w[:, 1]], 1)  # x, cima, frente


def analisar(corpo, perfil, verbose=False):
    """Detecta pescoço, pés, braços e rabo pela geometria do corpo. Tudo em (x, cima, frente)."""
    V = coords_mundo(corpo)
    H = float(V[:, 1].max())
    # perfil de largura por altura
    ys = np.arange(0.0, H + 1e-6, 0.02 * H)
    w = np.zeros(len(ys))
    for i, y in enumerate(ys):
        sel = np.abs(V[:, 1] - y) < 0.02 * H
        w[i] = np.abs(V[sel, 0]).max() if sel.any() else 0
    ws = np.convolve(np.pad(w, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    lo, hi = int(0.12 * len(ys)), int(0.5 * len(ys))
    it = lo + int(np.argmax(ws[lo:hi]))
    ih = int(0.45 * len(ys)) + int(np.argmax(ws[int(0.45 * len(ys)): int(0.95 * len(ys))]))
    neck = 0.5 * H
    if ih > it + int(0.12 * len(ys)):
        seg = ws[it:ih + 1]
        im = it + int(np.argmin(seg))
        if ws[im] < 0.97 * min(ws[it], ws[ih]):
            neck = ys[im]
    neck = float(np.clip(neck, 0.34 * H, 0.62 * H))
    info = dict(H=H, neck=neck, zc=float(np.median(V[(V[:, 1] > 0.15 * H) & (V[:, 1] < neck), 2])))
    # pés
    pes = []
    for lim in (0.035, 0.05, 0.075):  # solas: só os pés tocam o chão; a barriga fica mais acima
        baixo = V[V[:, 1] < lim * H]
        if len(baixo) < 24:
            continue
        pes = []
        for s in (1, -1):
            c = baixo[s * baixo[:, 0] > 0.004 * H]
            if len(c) > 0.12 * len(baixo):
                pes.append((s, c))
        if len(pes) == 2 and pes[0][1][:, 0].min() - pes[1][1][:, 0].max() >= 0.012 * H:
            break
        pes = []
    if not perfil.get("pes", True):
        pes = []
    if pes:  # pega o pé inteiro (até a altura do tornozelo) para o centro/frente
        todo = V[V[:, 1] < 0.10 * H]
        pes = [(s, todo[(s * todo[:, 0] > 0.004 * H) & (np.abs(todo[:, 0] - c[:, 0].mean()) < 0.1 * H)]) for s, c in pes]
    info["pes"] = {}
    for s, c in pes:
        cx = float(c[:, 0].mean())
        zf = float(np.percentile(c[:, 2], 92))
        zb = float(np.percentile(c[:, 2], 20))
        info["pes"]["e" if s > 0 else "d"] = dict(ankle=(cx, 0.075 * H, 0.5 * (zf + zb) - 0.02 * H), toe=(cx, 0.012 * H, zf))
    # braços/asas: região lateral do tronco
    info["bracos"] = {}
    if perfil.get("bracos", True):
        for s, lado in ((1, "e"), (-1, "d")):
            z = V[(V[:, 1] > 0.10 * H) & (V[:, 1] < neck * 0.98) & (s * V[:, 0] > 0)]
            if len(z) < 30:
                continue
            xm = float(np.percentile(s * z[:, 0], 99.5))
            c = z[s * z[:, 0] > 0.80 * xm]
            if len(c) < 20:
                continue
            ytop, ybot = float(np.percentile(c[:, 1], 92)), float(np.percentile(c[:, 1], 6))
            zc = float(c[:, 2].mean())
            info["bracos"][lado] = dict(
                shoulder=(s * 0.74 * xm, min(ytop + 0.015 * H, neck - 0.03 * H), zc),
                tip=(s * 1.02 * xm, max(ybot - 0.01 * H, 0.09 * H), zc))
    # rabo: ponta protuberante para trás
    info["rabo"] = None
    if perfil.get("rabo", True):
        zmin = float(V[:, 2].min())
        ref = float(np.percentile(V[(V[:, 1] > 0.1 * H) & (V[:, 1] < neck), 2], 4))
        if ref - zmin > 0.04 * H:
            c = V[V[:, 2] < zmin + 0.05 * H]
            if len(c) < 0.06 * len(V) and np.abs(c[:, 0]).max() < 0.2 * H:
                tip = c.mean(0)
                info["rabo"] = dict(base=(0.0, max(float(tip[1]) - 0.07 * H, 0.1 * H), max(ref - 0.01 * H, float(tip[2]) + 0.06 * H)),
                                    tip=(0.0, float(tip[1]) + 0.02 * H, float(tip[2]) - 0.01 * H))
    if verbose:
        print("   análise:", json.dumps(info, default=lambda o: [round(float(x), 3) for x in o], indent=None))
    return info


def criar_armature(nome, info):
    H, neck, zc = info["H"], info["neck"], info["zc"]
    data = bpy.data.armatures.new("Armature")
    arm = bpy.data.objects.new(nome, data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = data.edit_bones
    hip0 = 0.10 * H
    hip1 = hip0 + 0.28 * (neck - hip0)

    def osso(n, a, b, pai=None):
        e = eb.new(n)
        e.head, e.tail = B(*a), B(*b)
        e.use_connect = False
        if pai:
            e.parent = eb[pai]
        return e

    osso("raiz", (0, 0, zc), (0, 0.07 * H, zc))
    osso("quadril", (0, hip0, zc), (0, hip1, zc), "raiz")
    osso("tronco", (0, hip1, zc), (0, neck, zc), "quadril")
    osso("cabeca", (0, neck, zc), (0, 0.97 * H, zc), "tronco")
    for lado, d in info["bracos"].items():
        osso("asa_" + lado, d["shoulder"], d["tip"], "tronco")
    for lado, d in info["pes"].items():
        osso("pe_" + lado, d["ankle"], d["toe"], "raiz")
    if info["rabo"]:
        osso("rabo", info["rabo"]["base"], info["rabo"]["tip"], "quadril")
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in data.bones:
        b.use_deform = True
    data.display_type = "STICK"
    return arm


def segmentos_ossos(arm):
    out = {}
    for b in arm.data.bones:
        h, t = para_modelo(b.head_local), para_modelo(b.tail_local)
        out[b.name] = (h, t)
    return out


def dist_segmento(p, a, b):
    ab = b - a
    t = np.clip(np.dot(p - a, ab) / max(np.dot(ab, ab), 1e-9), 0, 1)
    return float(np.linalg.norm(p - (a + t * ab)))


def pesos_por_distancia(corpo, arm):
    """Fallback quando a ponderação automática falha: pesos suaves por distância ao segmento de cada osso."""
    segs = segmentos_ossos(arm)
    V = coords_mundo(corpo)
    for n in segs:
        if n not in corpo.vertex_groups:
            corpo.vertex_groups.new(name=n)
    for i, v in enumerate(V):
        d = {n: dist_segmento(v, *s) for n, s in segs.items() if n != "raiz"}
        w = {n: math.exp(-(x / 0.05) ** 2) for n, x in d.items()}
        tot = sum(w.values()) or 1.0
        for n, x in sorted(w.items(), key=lambda kv: -kv[1])[:4]:
            if x / tot > 0.01:
                corpo.vertex_groups[n].add([i], x / tot, "REPLACE")


def skin_corpo(corpo, arm, verbose=False):
    bpy.ops.object.select_all(action="DESELECT")
    corpo.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    try:
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    except RuntimeError as e:
        print("   aviso: pesos automáticos falharam:", e)
    sem = sum(1 for v in corpo.data.vertices if sum(g.weight for g in v.groups) < 0.01)
    if sem > 0.002 * len(corpo.data.vertices):
        print(f"   aviso: {sem} vértices sem peso; usando pesos por distância")
        if corpo.parent is None:
            corpo.parent = arm
            mod = corpo.modifiers.new("Armature", "ARMATURE")
            mod.object = arm
        for vg in list(corpo.vertex_groups):
            corpo.vertex_groups.remove(vg)
        pesos_por_distancia(corpo, arm)
    # limita a 4 influências e normaliza
    bpy.ops.object.select_all(action="DESELECT")
    corpo.select_set(True)
    bpy.context.view_layer.objects.active = corpo
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    if verbose:
        usados = {}
        for v in corpo.data.vertices:
            for g in v.groups:
                if g.weight > 0.5:
                    usados[corpo.vertex_groups[g.group].name] = usados.get(corpo.vertex_groups[g.group].name, 0) + 1
        print("   vértices dominados por osso:", usados)


def preso_ao_osso(o, arm, osso):
    """Parent type BONE mantendo a posição de repouso."""
    mw = o.matrix_world.copy()
    o.parent = arm
    o.parent_type = "BONE"
    o.parent_bone = osso
    bpy.context.view_layer.update()
    # matriz do pai para filhos de osso: armature * osso(repouso) * translação até a ponta
    bone = arm.data.bones[osso]
    pai = arm.matrix_world @ bone.matrix_local @ Matrix.Translation((0, bone.length, 0))
    o.matrix_parent_inverse = pai.inverted()
    bpy.context.view_layer.update()
    if (o.matrix_world.translation - mw.translation).length > 1e-4:  # convenção diferente: tenta a matriz do osso na cabeça
        o.matrix_parent_inverse = (arm.matrix_world @ bone.matrix_local).inverted()
        bpy.context.view_layer.update()
    return (o.matrix_world.translation - mw.translation).length


def classificar_e_prender(objs, corpo, arm, info, verbose=False):
    """Roupas (coladas no corpo) herdam pesos do corpo; o resto fica preso ao osso mais próximo."""
    H, neck = info["H"], info["neck"]
    segs = segmentos_ossos(arm)
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(corpo, dg)
    kd = KDTree(len(corpo.data.vertices))
    for i, v in enumerate(corpo.data.vertices):
        kd.insert(v.co, i)
    kd.balance()
    nomes_osso = [vg.name for vg in corpo.vertex_groups]
    pesos_corpo = [{g.group: g.weight for g in v.groups} for v in corpo.data.vertices]
    dominante = [max(p, key=p.get) if p else None for p in pesos_corpo]

    grupos = {}
    for nome, o in objs.items():
        if o is corpo:
            continue
        if nome.startswith("olho_"):
            if preso_ao_osso(o, arm, "cabeca") > 1e-3:
                print(f"   aviso: {nome} mudou de posição ao prender na cabeça")
            continue
        grupos.setdefault(nome.split("_")[0], []).append(o)

    resumo = {}
    for chave, lista in grupos.items():
        # peças "coladas" no corpo (roupa) -> skin; o grupo inteiro decide
        tot = near = 0
        todos = []
        for o in lista:
            for v in o.data.vertices:
                loc, nrm, idx, d = bvh.find_nearest(o.matrix_world @ v.co)
                tot += 1
                near += 1 if d is not None and d < 0.045 * H / 1.0 else 0
            todos.append(coords_mundo(o))
        frac = near / max(tot, 1)
        C = np.concatenate(todos)
        centro = 0.5 * (C.min(0) + C.max(0))
        if frac >= 0.30 and centro[1] < neck - 0.01 * H:
            for o in lista:
                for vg in nomes_osso:
                    o.vertex_groups.new(name=vg)
                for i, v in enumerate(o.data.vertices):
                    pos = o.matrix_world @ v.co
                    acc = {}
                    for _, idx, d in kd.find_n(pos, 3):
                        wgt = 1.0 / (d + 0.004)
                        for gi, gw in pesos_corpo[idx].items():
                            acc[gi] = acc.get(gi, 0.0) + gw * wgt
                    s = sum(acc.values()) or 1.0
                    for gi, gw in acc.items():
                        if gw / s > 0.02:
                            o.vertex_groups[gi].add([i], gw / s, "REPLACE")
                mod = o.modifiers.new("Armature", "ARMATURE")
                mod.object = arm
                o.parent = arm
                o.matrix_parent_inverse = arm.matrix_world.inverted()
            resumo[chave] = "skin(%.2f)" % frac
            continue
        # rígido: cabeça se estiver na altura da cabeça; senão o osso que domina a superfície do corpo mais próxima
        if centro[1] >= neck - 0.02 * H:
            osso = "cabeca"
        else:
            votos = {}
            for o in lista:
                for v in o.data.vertices:
                    _, idx, _ = kd.find(o.matrix_world @ v.co)
                    d = dominante[idx]
                    if d is not None:
                        votos[d] = votos.get(d, 0) + 1
            osso = nomes_osso[max(votos, key=votos.get)] if votos else "tronco"
            if osso == "raiz":
                osso = "tronco"
        for o in lista:
            if preso_ao_osso(o, arm, osso) > 1e-3:
                print(f"   aviso: {o.name} mudou de posição ao prender em {osso}")
        resumo[chave] = osso
    if verbose:
        print("   peças:", resumo)
    return resumo


def pesos_dominantes_viram_rigidos(objs, arm):
    """Peças skinadas cujo peso é ~100% de um osso viram filhas rígidas do osso (menos dados)."""
    for nome, o in list(objs.items()):
        if nome == "corpo" or nome.startswith("olho_") or o.parent_type == "BONE" or not o.modifiers:
            continue
        dom = {}
        soma = {}
        for v in o.data.vertices:
            if v.groups:
                g = max(v.groups, key=lambda x: x.weight)
                dom[g.group] = dom.get(g.group, 0) + 1
                soma[g.group] = soma.get(g.group, 0.0) + g.weight
        if not dom:
            continue
        topo = max(dom, key=dom.get)
        if dom[topo] >= 0.95 * len(o.data.vertices) and soma[topo] / dom[topo] >= 0.9:
            osso = o.vertex_groups[topo].name
            o.modifiers.clear()
            for vg in list(o.vertex_groups):
                o.vertex_groups.remove(vg)
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
            preso_ao_osso(o, arm, osso)


# ============================================================================
# Animação
# ============================================================================
def baixar_pose(arm):
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)


def montar_clipe(arm, nome, dur, loop, fn, H):
    g = Grade(dur, loop)
    pose = fn(g, H)
    ad = arm.animation_data_create()
    acao = bpy.data.actions.new(nome)
    ad.action = acao
    baixar_pose(arm)
    sel = slice(None, None, SUB)
    for osso, ch in pose.d.items():
        if osso not in arm.pose.bones:
            continue
        pb = arm.pose.bones[osso]
        pb.rotation_mode = "QUATERNION"
        Rr = pb.bone.matrix_local.to_quaternion()
        if "rot" in ch:
            ang = np.radians(ch["rot"][sel])
        if "loc" in ch:
            loc = ch["loc"][sel]
        if "scl" in ch:
            scl = ch["scl"][sel]
        prev = None
        for f in range(g.n + 1):
            if "rot" in ch:
                pitch, roll, yaw = ang[f]
                Q = Euler((pitch, roll, yaw), "XYZ").to_quaternion()
                ql = Rr.inverted() @ Q @ Rr
                if prev is not None and ql.dot(prev) < 0:
                    ql = -ql
                prev = ql
                pb.rotation_quaternion = ql
                pb.keyframe_insert("rotation_quaternion", frame=f, group=osso)
            if "loc" in ch:
                x, up, fr = loc[f]
                v = Rr.inverted() @ B(x, up, fr)
                pb.location = v
                pb.keyframe_insert("location", frame=f, group=osso)
            if "scl" in ch:
                pb.scale = tuple(scl[f])
                pb.keyframe_insert("scale", frame=f, group=osso)
    baixar_pose(arm)
    ad.action = None
    trilha = ad.nla_tracks.new()
    trilha.name = nome
    faixa = trilha.strips.new(nome, 0, acao)
    faixa.name = nome
    return acao


# ============================================================================
# Export + compactação
# ============================================================================
def exportar(caminho):
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.frame_start = 0
    bpy.context.scene.frame_end = 150
    bpy.ops.export_scene.gltf(
        filepath=str(caminho), export_format="GLB", export_yup=True, export_apply=False,
        export_materials="EXPORT", export_vertex_color="ACTIVE", export_active_vertex_color_when_no_material=True,
        export_normals=True, export_tangents=False, export_texcoords=False, export_cameras=False, export_lights=False,
        export_skins=True, export_def_bones=False, export_animations=True, export_animation_mode="NLA_TRACKS",
        export_force_sampling=True, export_optimize_animation_size=True, export_frame_step=1, export_extras=False,
        use_selection=False)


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
    data = struct.pack("<III", 0x46546C67, 2, tot) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(bin_), 0x004E4942) + bin_
    pathlib.Path(caminho).write_bytes(data)
    return len(data)


TOL_ROT_GRAUS = 0.12
TOL_POS = 0.0004
TOL_ESC = 0.0007


def _ler_acessor(js, bin_, i):
    a = js["accessors"][i]
    v = js["bufferViews"][a["bufferView"]]
    n = a["count"]
    nc = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
    off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(bin_, "<f4", count=n * nc, offset=off).reshape(n, nc).astype(np.float64)


def _manter_chaves(t, val, path):
    """Ramer-Douglas-Peucker sobre as chaves: mantém só as que o resto não reproduz por interpolação linear."""
    n = len(t)
    keep = np.zeros(n, bool)
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        i, j = stack.pop()
        if j - i < 2:
            continue
        w = ((t[i + 1:j] - t[i]) / (t[j] - t[i]))[:, None]
        interp = val[i] * (1 - w) + val[j] * w
        if path == "rotation":
            nrm = np.linalg.norm(interp, axis=1, keepdims=True)
            interp = interp / np.maximum(nrm, 1e-9)
            dot = np.clip(np.abs((interp * val[i + 1:j]).sum(1)), 0, 1)
            err = np.degrees(2 * np.arccos(dot))
            tol = TOL_ROT_GRAUS
        else:
            err = np.abs(interp - val[i + 1:j]).max(1)
            tol = TOL_POS if path == "translation" else TOL_ESC
        k = int(np.argmax(err))
        if err[k] > tol:
            keep[i + 1 + k] = True
            stack += [(i, i + 1 + k), (i + 1 + k, j)]
    return np.nonzero(keep)[0]


def _reduzir_animacoes(js, bin_):
    """Reamostra as curvas do Blender (1 chave por quadro) para só as chaves necessárias.
    Dados de todas as animações vão para UM bufferView; tempos iguais compartilham o accessor."""
    novos = bytearray(bin_)
    base = len(novos)
    dados = bytearray()
    tempos = {}
    saidas = {}
    for anim in js.get("animations", []):
        cache = {}
        samplers = []
        for ch in anim["channels"]:
            sm = anim["samplers"][ch["sampler"]]
            path = ch["target"]["path"]
            chave = (sm["input"], sm["output"], path)
            if chave not in cache:
                t = _ler_acessor(js, bin_, sm["input"])[:, 0]
                v = _ler_acessor(js, bin_, sm["output"])
                idx = _manter_chaves(t, v, path)
                tt = t[idx].astype("<f4").tobytes()
                vv = v[idx].astype("<f4").tobytes()
                if tt not in tempos:
                    js["accessors"].append(dict(bufferView=-1, byteOffset=len(dados), componentType=5126, count=len(idx), type="SCALAR",
                                                min=[float(t[idx].min())], max=[float(t[idx].max())]))
                    dados += tt
                    tempos[tt] = len(js["accessors"]) - 1
                if vv not in saidas:  # saídas idênticas (canais parados) compartilham o accessor
                    js["accessors"].append(dict(bufferView=-1, byteOffset=len(dados), componentType=5126, count=len(idx),
                                                type={3: "VEC3", 4: "VEC4"}[v.shape[1]]))
                    dados += vv
                    saidas[vv] = len(js["accessors"]) - 1
                cache[chave] = (tempos[tt], saidas[vv])
            ni, no = cache[chave]
            samplers.append(dict(input=ni, output=no, interpolation="LINEAR"))
            ch["sampler"] = len(samplers) - 1
        anim["samplers"] = samplers
    if dados:
        js["bufferViews"].append(dict(buffer=0, byteOffset=base, byteLength=len(dados)))
        for a in js["accessors"]:
            if a.get("bufferView") == -1:
                a["bufferView"] = len(js["bufferViews"]) - 1
        novos += dados
    return bytes(novos)


def _coletar_lixo(js, bin_):
    """Remove accessors e bufferViews sem uso e reconstrói o buffer."""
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
    vus = sorted({a["bufferView"] for a in accs if "bufferView" in a})
    mview = {}
    saida = bytearray()
    novas = []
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


def compactar(caminho, reduzir=True):
    """COLOR_0 volta a ser ubyte normalizado (como no gerador), poda chaves redundantes das animações e remove lixo."""
    js, bin_ = ler_glb(caminho)
    views = js["bufferViews"]
    novos = []  # (accessor index, bytes)
    for m in js["meshes"]:
        for pr in m["primitives"]:
            ia = pr["attributes"].get("COLOR_0")
            if ia is None:
                continue
            a = js["accessors"][ia]
            if a["componentType"] == 5121 and a["type"] == "VEC4":
                continue
            v = views[a["bufferView"]]
            n = a["count"]
            ncomp = {"VEC3": 3, "VEC4": 4}[a["type"]]
            dt = {5126: "<f4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
            esz = np.dtype(dt).itemsize
            stride = v.get("byteStride", ncomp * esz)
            raw = np.frombuffer(bin_, np.uint8, count=v["byteLength"], offset=v.get("byteOffset", 0) + a.get("byteOffset", 0))
            arr = np.lib.stride_tricks.as_strided(raw, shape=(n, ncomp * esz), strides=(stride, 1)).copy().view(dt).reshape(n, ncomp)
            f = arr / 65535.0 if a["componentType"] == 5123 else (arr if a["componentType"] == 5126 else arr / 255.0)
            if ncomp == 3:
                f = np.concatenate([f, np.ones((n, 1))], 1)
            novos.append((ia, np.clip(np.round(f * 255), 0, 255).astype(np.uint8).tobytes()))
    bin_ = bytearray(bin_)
    for ia, data in novos:
        views.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(data), target=34962))
        bin_ += data + b"\0" * ((-len(data)) % 4)
        a = js["accessors"][ia]
        a.update(bufferView=len(views) - 1, componentType=5121, type="VEC4", normalized=True)
        for k in ("byteOffset", "min", "max"):
            a.pop(k, None)
    bin_ = bytes(bin_)
    if reduzir:
        bin_ = _reduzir_animacoes(js, bin_)
    saida = _coletar_lixo(js, bin_)
    return escrever_glb(caminho, js, saida)


def verificar(entrada, saida):
    """Compara nós, materiais e atributos entre o glb de entrada e o animado."""
    a, _ = ler_glb(entrada)
    b, _ = ler_glb(saida)
    avisos = []
    na = {n["name"] for n in a["nodes"]}
    nb = {n["name"] for n in b["nodes"]}
    faltam = na - nb
    if faltam:
        avisos.append(f"nós perdidos: {sorted(faltam)}")
    for olho in ("olho_e", "olho_d"):
        if olho in na and olho not in nb:
            avisos.append(f"{olho} sumiu")

    def mats(js):
        out = {}
        for n in js["nodes"]:
            if "mesh" in n:
                pr = js["meshes"][n["mesh"]]["primitives"][0]
                m = js["materials"][pr["material"]] if "material" in pr else {}
                pbr = m.get("pbrMetallicRoughness", {})
                out[n["name"]] = (tuple(round(x, 3) for x in pbr.get("baseColorFactor", [1, 1, 1, 1])), round(pbr.get("metallicFactor", 1), 3),
                                  round(pbr.get("roughnessFactor", 1), 3), m.get("alphaMode", "OPAQUE"), "COLOR_0" in pr["attributes"],
                                  tuple(m.get("emissiveFactor", [0, 0, 0])))
        return out
    ma, mb = mats(a), mats(b)
    for n, v in ma.items():
        if n in mb and mb[n] != v:
            avisos.append(f"material de {n}: {v} -> {mb[n]}")
    return avisos


# ============================================================================
# Pipeline por arquivo
# ============================================================================
def processar(entrada, saida, perfil_nome=None, verbose=False):
    entrada, saida = pathlib.Path(entrada), pathlib.Path(saida)
    especie = perfil_nome or entrada.stem.split("_")[0]
    perfil = PERFIS.get(especie, {})
    print(f"[{entrada.name}] perfil '{especie}'")
    nome, objs = limpar_e_importar(entrada)
    corpo = objs.get("corpo") or max(objs.values(), key=lambda o: len(o.data.vertices))
    for n, o in objs.items():
        if not n.startswith("olho_"):
            aplicar_transformacao(o)
    info = analisar(corpo, perfil, verbose)
    arm = criar_armature(nome, info)
    skin_corpo(corpo, arm, verbose)
    classificar_e_prender(objs, corpo, arm, info, verbose)
    pesos_dominantes_viram_rigidos(objs, arm)
    bpy.context.view_layer.update()
    for cn, (dur, loop, fn) in CLIPES.items():
        montar_clipe(arm, cn, dur, loop, fn, info["H"])
    saida.parent.mkdir(parents=True, exist_ok=True)
    exportar(saida)
    tam = compactar(saida)
    avisos = verificar(entrada, saida)
    print(f"   -> {saida} ({tam / 1024:.0f} KB)" + ("  AVISOS: " + "; ".join(avisos) if avisos else "  (nós/materiais conferem)"))
    if tam > 500 * 1024:
        print("   AVISO: acima de 500 KB!")
    return tam


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada", help=".glb ou pasta com .glb")
    ap.add_argument("-o", "--saida", help="arquivo/pasta de saída (padrão: <entrada>_anim/ ou <nome>_anim.glb)")
    ap.add_argument("--perfil", help="força o perfil de espécie (ex.: slime)")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args()
    ent = pathlib.Path(a.entrada)
    if ent.is_dir():
        saida = pathlib.Path(a.saida) if a.saida else ent.parent / (ent.name + "_anim")
        arquivos = sorted(ent.glob("*.glb"))
        destinos = [saida / f.name for f in arquivos]
    else:
        arquivos = [ent]
        destinos = [pathlib.Path(a.saida) if a.saida else ent.with_name(ent.stem + "_anim.glb")]
        if a.saida and not a.saida.endswith(".glb"):
            destinos = [pathlib.Path(a.saida) / ent.name]
    for f, d in zip(arquivos, destinos):
        processar(f, d, a.perfil, a.verbose)


if __name__ == "__main__":
    main()
