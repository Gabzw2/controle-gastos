#!/usr/bin/env python3
"""Dragão-besta de RPG (7 skins): corpo de réptil empinado em guarda, NADA de boneco humanoide.

Não roda sozinho: `dragao.gerar()` chama `gerar()` daqui (compartilha paleta/ROW, helpers e o exportador).
Anatomia (postura e juntas em `dragao_besta_rig.py`, lida também pelo esqueleto):
  tronco inclinado ~45 graus (peito largo e alto, cintura fina, quadril baixo), pescoço longo em S com placas de garganta,
  cabeça de réptil (crânio anguloso, focinho comprido, mandíbula articulada, presas, olhos de predador oblíquos com pupila
  em fenda, arcada agressiva, 2 chifres longos para trás), patas traseiras digitígradas com 3 garras, patas dianteiras
  curtas em guarda, asas de morcego grandes (membrana de 3 pontas com nervuras), cauda longa curvada para o lado -X com
  ponta de skin, espinhos do pescoço à cauda.
Tudo em UM nó `dragao_corpo` (+ `mandibula`, olhos e contornos); o esqueleto separa as peças pela posição.
"""
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

import dragao_besta_rig as RIG

D = None   # módulo dragao (injetado)
PROF = {} if __import__("os").environ.get("BESTA_PROF") else None
ESC_CAB = 1.0
SKINS = ("classico", "fogo", "gelo", "tesouro", "sombrio", "negro", "vermelho")

# ------------------------------------------------------------------------------------------------ paletas
# Linhas comuns (em dragao.COMUM): pele barriga barriga2 focinho chifre asa osso espinho rubor preto branco iris boca lingua
# + extras abaixo. "pele2" = escama do dorso (mais escura/saturada), "garra", "mem2" = membrana interna.
EXTRA = ["pele2", "garra", "mem2", "metal", "metal2", "gema", "gema2", "veio", "veio2", "chama", "chama2", "lamina", "lamina2",
         "fogo_a", "fogo_b", "cristal", "cristal2"]

PALETAS = {
    # verde-esmeralda, barriga creme/dourada
    "classico": dict(
        pele="3FB24C", pele2="1F7A3A", barriga="FFF4C2", barriga2="FFD66E", focinho="58C857", chifre="F6EBC8", asa="8FDB62",
        mem2="C6F08A", osso="17542B", espinho="F2D86C", rubor="000000", iris="FFC62E", garra="FFF3CF", metal="D9A441",
        metal2="8C5A22", gema="E0364B", gema2="FFF08A", veio="5FD35A", veio2="FFFFFF", chama="FFCF3A", chama2="FFF08A",
        lamina="F3D878", lamina2="B8821A", fogo_a="FFCF3A", fogo_b="FFF08A", cristal="A5E26E", cristal2="F8EAB6"),
    # laranja-magma claro, barriga amarelada, chifres negros, muita chama
    "fogo": dict(
        pele="FF7A22", pele2="D2380F", barriga="FFE79A", barriga2="FFC24A", focinho="FF8C36", chifre="2A1F24", asa="FFA03A",
        mem2="FFCF5A", osso="8A1E10", espinho="FFC13D", rubor="000000", iris="FFF05A", garra="2A1F24", metal="463337",
        metal2="FF8A1F", gema="FFB02E", gema2="FFF08A", veio="FFC21F", veio2="FFF3A0", chama="FF5A14", chama2="FFE066",
        lamina="3A2A2E", lamina2="FF9A1F", fogo_a="FF7A1A", fogo_b="FFE97A", cristal="FF8A1F", cristal2="FFE066"),
    # azul-gelo, cristais, asas azul-gelo claras
    "gelo": dict(
        pele="63B6EE", pele2="2E73C4", barriga="F4FBFF", barriga2="CDE8FA", focinho="86CBF5", chifre="E4F7FF", asa="BFE9FF",
        mem2="EAF9FF", osso="2A5EA6", espinho="9FE0FF", rubor="000000", iris="3A4BEA", garra="F2FCFF", metal="DCEBF7",
        metal2="5C9BD6", gema="7CE7FF", gema2="FFFFFF", veio="FFFFFF", veio2="E8FBFF", chama="8FE0FF", chama2="FFFFFF",
        lamina="9EDCFF", lamina2="FFFFFF", fogo_a="8FE0FF", fogo_b="FFFFFF", cristal="7FD3FF", cristal2="E8FBFF"),
    # ouro e âmbar, placas douradas, gemas
    "tesouro": dict(
        pele="B0601C", pele2="6E3410", barriga="FFEBAE", barriga2="FFD070", focinho="DE8E26", chifre="FFF2C4", asa="D8421C",
        mem2="FF8A3A", osso="5C240A", espinho="FFE04A", rubor="000000", iris="14B866", garra="FFF4CE", metal="FFD93B",
        metal2="B87A10", gema="E0364B", gema2="3C83E3", veio="FFE680", veio2="FFFFFF", chama="FFD93B", chama2="FFF3A0",
        lamina="FFD93B", lamina2="B97A12", fogo_a="FFD93B", fogo_b="FFF3A0", cristal="FFD93B", cristal2="FFF3A0"),
    # roxo profundo, asas rasgadas, olhos brilhantes
    "sombrio": dict(
        pele="6B45B0", pele2="35205F", barriga="C3A7EE", barriga2="9C7FD6", focinho="7C5AC0", chifre="EFE6FB", asa="4A2C92",
        mem2="8C5FE0", osso="1D1236", espinho="E4D8F6", rubor="000000", iris="E6FF3A", garra="EFE6FB", metal="2D1F4D",
        metal2="B79BE3", gema="FF3FD0", gema2="FF9AF0", veio="D04CFF", veio2="F6C8FF", chama="9B5BFF", chama2="EBCBFF",
        lamina="C9B8EE", lamina2="FF3FD0", fogo_a="9B5BFF", fogo_b="EBCBFF", cristal="D04CFF", cristal2="F6C8FF"),
    # obsidiana/grafite, fissuras ciano/roxo
    "negro": dict(
        pele="323B50", pele2="12151F", barriga="8C98B0", barriga2="626E8A", focinho="3E4960", chifre="DCE6F2", asa="332A7C",
        mem2="6A5BD0", osso="0A0C14", espinho="C5D3E6", rubor="000000", iris="36E6FF", garra="DCE6F2", metal="AEBBD0",
        metal2="55668A", gema="19D4F2", gema2="7AF0FF", veio="27D9FF", veio2="D2FBFF", chama="1FB4E8", chama2="BFF4FF",
        lamina="1D9FD0", lamina2="8DEBFF", fogo_a="B070FF", fogo_b="F0D8FF", cristal="29C7F0", cristal2="BFF4FF"),
    # carmesim escuro e blindado, ouro velho
    "vermelho": dict(
        pele="BE1F2C", pele2="640D18", barriga="F6DDA8", barriga2="D9A24A", focinho="CF3434", chifre="2E2229", asa="E8581E",
        mem2="FF9A3A", osso="3A0A10", espinho="E8B23A", rubor="000000", iris="FFE24A", garra="2E2229", metal="3A2D33",
        metal2="E8B040", gema="FF7412", gema2="FFE066", veio="FFB020", veio2="FFF08A", chama="FF4A1C", chama2="FFE066",
        lamina="E8590C", lamina2="FFC83A", fogo_a="FF8A1E", fogo_b="FFF3A0", cristal="FFB020", cristal2="FFF08A"),
}
BRILHO_CUSTOM = {
    "classico": {"pele": "7CDB6C", "pele2": "3FA655", "barriga": "FFFBE2", "focinho": "8BE67A", "asa": "BFF58C", "osso": "3F8F4E"},
    "fogo": {"pele": "FFB060", "pele2": "F05A2A", "barriga": "FFF2B8", "focinho": "FFB86A", "asa": "FFC25E", "osso": "C23A22",
             "chifre": "5A484E", "garra": "5A484E", "metal": "6B5559", "lamina": "6B5559"},
    "gelo": {"pele": "A8DDFF", "pele2": "5C9CE6", "barriga": "FFFFFF", "focinho": "C2E8FF", "asa": "E4F8FF", "osso": "5C8FD6"},
    "tesouro": {"pele": "D88A30", "pele2": "9A5018", "barriga": "FFF8D8", "focinho": "F8B04E", "asa": "F2683A", "osso": "9A4A1A"},
    "sombrio": {"pele": "9A72E0", "pele2": "5A3A96", "barriga": "E4D4FF", "focinho": "AA86F0", "asa": "7A52D4", "osso": "4A3490"},
    "negro": {"pele": "5C6A86", "pele2": "2E3650", "barriga": "BCC6DA", "focinho": "6C7A98", "asa": "5C4FC0", "osso": "2C3350",
              "mem2": "9A8CF5"},
    "vermelho": {"pele": "E84A3E", "pele2": "9A1C2C", "barriga": "FFF6D8", "focinho": "F06A4B", "asa": "FF8338", "osso": "7A1C20",
                 "chifre": "5A4650", "garra": "5A4650", "metal": "6A5560", "lamina": "FF9A3A"},
}
AUTO_BRILHO = ("pele", "pele2", "barriga", "barriga2", "focinho", "asa", "mem2", "osso")
TINTAS = {"negro": ((0.62, 0.70, 0.88), (0.36, 0.42, 0.66)), "vermelho": ((0.80, 0.60, 0.72), (0.56, 0.36, 0.56)),
          "fogo": ((0.80, 0.62, 0.78), (0.58, 0.40, 0.62)), "tesouro": ((0.86, 0.66, 0.74), (0.66, 0.44, 0.58))}

# ------------------------------------------------------------------------------------------------ variações por skin
# horn: lista de chifres no referencial da cabeça (x lado, y cima, z frente): (pontos, raios, linhas por trecho ou None)
H_PAR = [([(0.045, 0.085, -0.02), (0.075, 0.125, -0.09), (0.095, 0.150, -0.20), (0.100, 0.150, -0.33), (0.085, 0.175, -0.45)],
          [0.036, 0.032, 0.024, 0.014, 0.003], None)]
HORNS = {
    "classico": [([(0.045, 0.085, -0.02), (0.07, 0.13, -0.08), (0.085, 0.165, -0.19), (0.075, 0.18, -0.31), (0.05, 0.215, -0.40)],
                  [0.036, 0.031, 0.022, 0.012, 0.003], None),
                 ([(0.085, 0.045, -0.04), (0.125, 0.07, -0.10), (0.15, 0.10, -0.17)], [0.022, 0.016, 0.003], None)],
    "fogo": [([(0.05, 0.08, -0.02), (0.12, 0.105, -0.07), (0.185, 0.14, -0.10), (0.215, 0.20, -0.07), (0.195, 0.255, 0.00)],
              [0.040, 0.036, 0.029, 0.018, 0.003], ["chifre", "chifre", "chifre", "fogo_a"]),
             ([(0.04, 0.09, -0.07), (0.055, 0.15, -0.15), (0.05, 0.195, -0.25)], [0.024, 0.017, 0.003], None)],
    "gelo": [([(0.05, 0.085, -0.02), (0.08, 0.14, -0.07), (0.10, 0.21, -0.12), (0.105, 0.285, -0.17)],
              [0.040, 0.035, 0.024, 0.003], None),
             ([(0.09, 0.05, -0.04), (0.145, 0.075, -0.09), (0.185, 0.115, -0.14)], [0.026, 0.020, 0.003], None)],
    "tesouro": [([(0.05, 0.08, 0.0), (0.12, 0.115, 0.01), (0.17, 0.17, -0.01), (0.19, 0.24, -0.06), (0.17, 0.30, -0.13)],
                 [0.040, 0.034, 0.026, 0.016, 0.003], None),
                ([(0.04, 0.09, -0.07), (0.05, 0.15, -0.16), (0.045, 0.20, -0.26)], [0.026, 0.019, 0.003], None)],
    "sombrio": [([(0.045, 0.085, -0.02), (0.075, 0.12, -0.10), (0.10, 0.145, -0.22), (0.115, 0.15, -0.36), (0.10, 0.18, -0.50)],
                 [0.040, 0.034, 0.025, 0.014, 0.003], None),
                ([(0.09, 0.04, -0.03), (0.15, 0.055, -0.10), (0.205, 0.08, -0.19), (0.235, 0.115, -0.27)],
                 [0.028, 0.022, 0.014, 0.003], None),
                ([(0.03, 0.10, -0.06), (0.04, 0.17, -0.12), (0.035, 0.22, -0.19)], [0.020, 0.014, 0.003], None)],
    "negro": [([(0.045, 0.085, -0.02), (0.075, 0.125, -0.10), (0.095, 0.150, -0.23), (0.100, 0.155, -0.38), (0.085, 0.185, -0.53)],
               [0.040, 0.035, 0.026, 0.015, 0.003], None),
              ([(0.09, 0.05, -0.03), (0.15, 0.075, -0.09), (0.205, 0.105, -0.16), (0.235, 0.15, -0.23)],
               [0.030, 0.024, 0.015, 0.003], None),
              ([(0.03, 0.10, -0.06), (0.04, 0.165, -0.13), (0.035, 0.215, -0.21)], [0.020, 0.014, 0.003], None)],
    "vermelho": [([(0.045, 0.085, -0.02), (0.075, 0.125, -0.09), (0.10, 0.155, -0.21), (0.108, 0.16, -0.34), (0.095, 0.19, -0.47)],
                  [0.040, 0.035, 0.026, 0.015, 0.003], None),
                 ([(0.09, 0.05, -0.03), (0.145, 0.07, -0.09), (0.19, 0.10, -0.15)], [0.026, 0.020, 0.003], None)],
}

# asa: pontas dos dedos (3, ou mais nas rasgadas), arqueamento das bordas, estilo
ASA_CFG = {
    "classico": dict(sag=0.36, pontas=[(1.52, 2.30, -0.34), (1.98, 1.84, -0.38), (1.88, 1.22, -0.38), (1.36, 0.94, -0.36)]),
    "fogo": dict(sag=0.38, pontas=[(1.50, 2.34, -0.34), (2.02, 1.90, -0.38), (1.92, 1.26, -0.38), (1.40, 0.96, -0.36)]),
    "gelo": dict(sag=0.30, pontas=[(1.50, 2.32, -0.34), (2.00, 1.86, -0.38), (1.90, 1.24, -0.38), (1.38, 0.96, -0.36)]),
    "tesouro": dict(sag=0.34, pontas=[(1.50, 2.28, -0.34), (1.96, 1.82, -0.38), (1.86, 1.22, -0.38), (1.34, 0.94, -0.36)]),
    "sombrio": dict(sag=0.44, pontas=[(1.50, 2.34, -0.34), (2.06, 1.92, -0.38), (2.02, 1.38, -0.38), (1.72, 0.92, -0.36),
                                       (1.22, 0.80, -0.34)], per=3),
    "negro": dict(sag=0.38, pontas=[(1.52, 2.34, -0.34), (2.00, 1.88, -0.38), (1.90, 1.24, -0.38), (1.38, 0.96, -0.36)]),
    "vermelho": dict(sag=0.36, pontas=[(1.50, 2.30, -0.34), (1.98, 1.84, -0.38), (1.88, 1.22, -0.38), (1.36, 0.94, -0.36)]),
}



def _esc_asa(p, k=0.85 * 0.88):
    r = RIG.ASA["raiz"]
    return tuple(r[i] + (p[i] - r[i]) * k * (0.9 if i == 0 else 1.0) for i in range(3))


for _c in ASA_CFG.values():
    _c["pontas"] = [_esc_asa(p) for p in _c["pontas"]]

CONFIG = {
    "classico": dict(olho_ang=16, olho_corte=0.62, cauda="lanca", cauda_tam=(0.40, 0.13), dorsal=("espinho", 0.075, 0.020),
                     presas=True, placas=None, veios=False, crista=None, peito_gema=False),
    "fogo": dict(olho_ang=22, olho_corte=0.52, cauda="chama", cauda_tam=(0.34, 0.12), dorsal=("chama", 0.17, 0.040),
                 presas=True, placas=None, veios=True, crista="chama", peito_gema=False, ombro="chama", juba="chama"),
    "gelo": dict(olho_ang=14, olho_corte=0.58, cauda="cristais", cauda_tam=(0.30, 0.10), dorsal=("cristal", 0.17, 0.040),
                 presas=True, placas=None, veios=False, crista=None, peito_gema=False, cristais=True, ombro="cristais", juba="cristal"),
    "tesouro": dict(olho_ang=16, olho_corte=0.64, cauda="seta", cauda_tam=(0.40, 0.14), dorsal=("espinho", 0.090, 0.024),
                    presas=True, placas="ouro", veios=False, crista=None, peito_gema=True, diadema=True),
    "sombrio": dict(olho_ang=24, olho_corte=0.50, cauda="barbela", cauda_tam=(0.36, 0.13), dorsal=("espinho", 0.095, 0.021),
                    presas=True, placas=None, veios=True, crista="chama", peito_gema=True, ombro="espinhos"),
    "negro": dict(olho_ang=22, olho_corte=0.52, cauda="lamina", cauda_tam=(0.40, 0.13), dorsal=("espinho", 0.085, 0.021),
                  presas=True, placas=None, veios=True, crista=None, peito_gema=False, ombro="espinhos"),
    "vermelho": dict(olho_ang=21, olho_corte=0.54, cauda="lamina_chama", cauda_tam=(0.36, 0.12), dorsal=("espinho", 0.085, 0.021),
                     presas=True, placas="escuro", veios=True, crista="chama_baixa", peito_gema=False),
}

_USADOS = ("objeto folha poligonos solidify bevel aplicar subdiv uv_toon uv_const R unit V G lerp espinho cristal ntris "
           "elipsoide_eixos tubo").split()


def _clarear(hexa, f):
    c = [int(hexa[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(v + (255 - v) * f):02X}" for v in c)


def iniciar(dragao):
    global D
    D = dragao
    g = globals()
    for n in _USADOS:
        g[n] = getattr(D, n)
    for sk, pal in PALETAS.items():
        D.SKINS[sk] = dict(pal)
    D.BRILHO.update({"metal", "metal2", "gema", "gema2", "chama", "chama2", "lamina", "lamina2", "cristal", "cristal2",
                     "garra", "chifre"})
    D.PLANAS.update({"veio", "veio2", "fogo_a", "fogo_b"})
    for sk in PALETAS:
        c = dict(BRILHO_CUSTOM.get(sk, {}))
        for n in AUTO_BRILHO:
            c.setdefault(n, _clarear(PALETAS[sk][n], 0.26))
        D.BRILHO_CUSTOM[sk] = c
    D.TINTAS.update(TINTAS)


# ------------------------------------------------------------------------------------------------ geometria base
def cr(vals, t):
    """Catmull-Rom uniforme (Vector ou float) em t in [0, n-1]."""
    n = len(vals)
    i = min(int(t), n - 2)
    f = t - i
    p0, p1, p2, p3 = vals[max(i - 1, 0)], vals[i], vals[i + 1], vals[min(i + 2, n - 1)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)


class Curva:
    """Spline com raios elípticos (rx lateral, rz dorsal-ventral) e quadros por transporte paralelo.
    u = lado (+x), v = dorso. Ponto da superfície: p + u*rx*cos(a) + v*rz*sin(a); a = 90 graus é o dorso, -90 o ventre."""

    def __init__(self, pts, rx, rz, N=120):
        n = len(pts)
        P = [Vector(p) for p in pts]
        self.pts = P
        taus = [i * (n - 1) / (N - 1) for i in range(N)]
        self.pos = [cr(P, t) for t in taus]
        self.rx = [max(0.002, cr(list(rx), t)) for t in taus]
        self.rz = [max(0.002, cr(list(rz), t)) for t in taus]
        self.T = []
        for i in range(N):
            d = self.pos[min(i + 1, N - 1)] - self.pos[max(i - 1, 0)]
            self.T.append(d.normalized())
        u = Vector((1, 0, 0))
        u = (u - self.T[0] * u.dot(self.T[0])).normalized()
        if self.T[0].cross(u).y < 0:
            u = -u
        self.u, self.v = [], []
        for i in range(N):
            uu = u - self.T[i] * u.dot(self.T[i])
            u = uu.normalized()
            self.u.append(u)
            self.v.append(self.T[i].cross(u).normalized())
        acc = [0.0]
        for i in range(1, N):
            acc.append(acc[-1] + (self.pos[i] - self.pos[i - 1]).length)
        self.len = acc[-1]
        self.acc = [a / acc[-1] for a in acc]
        self.N = N

    def at(self, s):
        s = min(1.0, max(0.0, s))
        lo, hi = 0, self.N - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if self.acc[m] <= s:
                lo = m
            else:
                hi = m
        f = (s - self.acc[lo]) / max(self.acc[hi] - self.acc[lo], 1e-9)

        def mix(a, b):
            return a + (b - a) * f
        p = mix(self.pos[lo], self.pos[hi])
        T = mix(self.T[lo], self.T[hi]).normalized()
        u = mix(self.u[lo], self.u[hi])
        u = (u - T * u.dot(T)).normalized()
        v = T.cross(u).normalized()
        return p, T, u, v, mix(self.rx[lo], self.rx[hi]), mix(self.rz[lo], self.rz[hi])

    def sup(self, s, a, off=0.0):
        p, T, u, v, rx, rz = self.at(s)
        return p + u * ((rx + off) * math.cos(a)) + v * ((rz + off) * math.sin(a))

    def normal(self, s, a):
        p, T, u, v, rx, rz = self.at(s)
        n = u * (math.cos(a) / max(rx, 1e-4)) + v * (math.sin(a) / max(rz, 1e-4))
        return n.normalized()


def tubo_c(nome, c, ns=12, segs=12, rowfn=None, tampa0=True, tampa1=True, s0=0.0, s1=1.0, rows=None):
    """Tubo ao longo da Curva `c` com `ns` anéis. rowfn(i, am) -> linha (i = faixa entre anéis i e i+1, am = ângulo médio)."""
    bm = bmesh.new()
    aneis = []
    for i in range(ns):
        s = lerp(s0, s1, i / (ns - 1))
        p, T, u, v, rx, rz = c.at(s)
        aneis.append([bm.verts.new(V(p + u * (rx * math.cos(2 * math.pi * k / segs)) + v * (rz * math.sin(2 * math.pi * k / segs))))
                      for k in range(segs)])
    for i in range(ns - 1):
        for k in range(segs):
            f = bm.faces.new((aneis[i][k], aneis[i][(k + 1) % segs], aneis[i + 1][(k + 1) % segs], aneis[i + 1][k]))
            am = 2 * math.pi * (k + 0.5) / segs
            f.material_index = rowfn(i, am) if rowfn else rows
    if tampa0:
        f = bm.faces.new(aneis[0][::-1]); f.material_index = rowfn(0, 0.0) if rowfn else rows
    if tampa1:
        f = bm.faces.new(aneis[-1]); f.material_index = rowfn(ns - 2, 0.0) if rowfn else rows
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


def placa_c(nome, c, s0, s1, a0, a1, off, row, nu=2, nv=6):
    """Folha colada na superfície da Curva (faixa ventral/dorsal), virada para fora."""
    bm = bmesh.new()
    g = [[bm.verts.new(V(c.sup(lerp(s0, s1, i / nu), lerp(a0, a1, j / nv), off))) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            f = bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
            f.material_index = row
            s = lerp(s0, s1, (i + 0.5) / nu)
            a = lerp(a0, a1, (j + 0.5) / nv)
            f.normal_update()
            cen = f.calc_center_median()
            fora = V(c.sup(s, a, off + 0.05)) - V(c.sup(s, a, off))
            if f.normal.dot(fora) < 0:
                f.normal_flip()
    return objeto(nome, bm)


def mover(ob, M):
    """Aplica a matriz M (glTF) aos vértices do objeto (coordenadas glTF)."""
    for v in ob.data.vertices:
        v.co = V(M @ G(v.co))
    return ob


def loft(nome, secs, rows, caps=True, ridge=True):
    """Loft de seções hexagonais (+ cumeeira) para cabeça/mandíbula. secs: (z, yr, yt, ym, yb, wt, wm, wb).
    rows = (telhado, lado superior, lado inferior, base)."""
    bm = bmesh.new()
    an = []
    for z, yr, yt, ym, yb, wt, wm, wb in secs:
        pts = [(0, yr), (wt, yt), (wm, ym), (wb, yb), (-wb, yb), (-wm, ym), (-wt, yt)]
        an.append([bm.verts.new(V((x, y, z))) for x, y in pts])
    nvx = 7
    rowk = [rows[0], rows[1], rows[2], rows[3], rows[2], rows[1], rows[0]]
    # arestas k -> k+1 : 0:(R,TR) telhado, 1:(TR,MR) lado sup, 2:(MR,BR) lado inf, 3:(BR,BL) base, 4:(BL,ML) inf, 5:(ML,TL) sup, 6:(TL,R) telhado
    for i in range(len(secs) - 1):
        for k in range(nvx):
            f = bm.faces.new((an[i][k], an[i + 1][k], an[i + 1][(k + 1) % nvx], an[i][(k + 1) % nvx]))
            f.material_index = rowk[k]
    if caps:
        f = bm.faces.new(an[0]); f.material_index = rows[1]
        f = bm.faces.new(an[-1][::-1]); f.material_index = rows[1]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objeto(nome, bm)


def elip_rot(bm, centro, n, raios, row, ang=0.0, corte_topo=None, off=(0, 0, 0), us=10, vs=6):
    n = unit(n)
    xa = Vector((0, 1, 0)).cross(n)
    if xa.length < 1e-4:
        xa = Vector((1, 0, 0))
    xa.normalize()
    ya = n.cross(xa).normalized()
    a = math.radians(ang)
    xr = xa * math.cos(a) + ya * math.sin(a)
    yr = -xa * math.sin(a) + ya * math.cos(a)
    M = Matrix(((xr.x, yr.x, n.x), (xr.y, yr.y, n.y), (xr.z, yr.z, n.z)))
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=us, v_segments=vs, radius=1.0)
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    mp = {}
    for v in tmp.verts:
        lx, ly, lz = v.co.x * raios[0], v.co.y * raios[1], v.co.z * raios[2]
        if corte_topo is not None:
            ly = min(ly, corte_topo * raios[1])
        q = M @ Vector((lx + off[0], ly + off[1], lz + off[2])) + Vector(centro)
        mp[v] = bm.verts.new(V(q))
    for f in tmp.faces:
        nf = bm.faces.new([mp[v] for v in f.verts])
        nf.material_index = row
    tmp.free()


def caminho_tubo(nome, pts, raios, row, segs=7, rows=None, tampa1=True, tampa0=True, ns=None):
    """Tubo fino por Curva (raios circulares). `rows` = linhas por trecho (len(pts)-1) ou None."""
    c = Curva(pts, raios, raios, N=48)
    n = len(pts)
    ns = ns or max(4, 2 * (n - 1) + 1)

    def rf(i, am):
        if rows is None:
            return row
        return rows[min(int(i * (len(rows)) / (ns - 1)), len(rows) - 1)]
    return tubo_c(nome, c, ns=ns, segs=segs, rowfn=rf, tampa0=tampa0, tampa1=tampa1)


def chama_dir(nome, base, dire, h, w, row, curl=(0, 0, 0), segs=5):
    """Língua de fogo: tubo afunilado a partir de `base` na direção `dire`, curvando para `curl`."""
    d = unit(dire)
    prof = [(0.0, 0.62), (0.30, 1.0), (0.62, 0.62), (0.86, 0.25), (1.0, 0.02)]
    pts, rr = [], []
    for s, r in prof:
        pts.append(tuple(Vector(base) + d * (h * s) + Vector(curl) * (h * s * s)))
        rr.append(w * r)
    return caminho_tubo(nome, pts, rr, row, segs=4, ns=5)


def orient_blade(tip_dir):
    cam = Vector((-0.459, 0.21, 0.864))
    side = tip_dir.cross(cam)
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    return side.normalized()


ACENTO = {"classico": "chama", "fogo": "chama2", "gelo": "chama", "tesouro": "chama2", "sombrio": "veio", "negro": "veio",
          "vermelho": "chama2"}


def esp2(nome, base, dire, comp, raio, row, rowtip, segs=5):
    """Espinho/garra com a ponta (último terço) na cor de energia `rowtip`."""
    segs = min(segs, 7)
    d = unit(dire)
    pts = [tuple(Vector(base) - d * 0.012), tuple(Vector(base) + d * comp * 0.58), tuple(Vector(base) + d * comp)]
    rr = [raio, raio * 0.48, raio * 0.04]
    return tubo(nome, pts, rr, rr, segs=segs, linhas=[row, rowtip])


# ------------------------------------------------------------------------------------------------ construção
def construir(skin, verbose=False):
    cfg = CONFIG[skin]
    pal = PALETAS[skin]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    partes = {"corpo": [], "acc_cabeca": [], "acc_mao": [], "acc_corpo": [], "mandibula": []}
    olhos_def = []

    def add(ob, t, const=False, grupo="corpo"):
        if not const:
            uv_toon(ob)
        partes[grupo].append((ob, t))
        if PROF is not None:
            PROF[ob.name.split(".")[0]] = PROF.get(ob.name.split(".")[0], 0) + len(ob.data.polygons)
        return ob

    pele, pele2, barriga, barriga2 = R("pele"), R("pele2"), R("barriga"), R("barriga2")
    ESPEC = skin  # alias

    # ============================================================ tronco inclinado (~45 graus)
    tr = Curva([(0.0, 0.50, -0.24), (0.0, 0.60, -0.21), (0.0, 0.74, -0.12), (0.0, 0.88, -0.05), (0.0, 1.00, 0.02), (0.0, 1.09, 0.07)],
               [0.215, 0.215, 0.255, 0.320, 0.345, 0.250], [0.200, 0.200, 0.235, 0.300, 0.320, 0.235])

    def row_corpo(i, am, dor=None):
        sn = math.sin(am)
        if sn < -0.12:
            return barriga if (i // 2) % 2 == 0 else barriga2
        if sn > 0.55:
            return pele2
        return pele
    add(tubo_c("tronco", tr, ns=15, segs=14, rowfn=row_corpo), 0.011)

    # ============================================================ pescoço em S (3 ossos)
    pn = RIG.PESC
    nk = Curva([(0.0, 1.00, 0.02), (0.0, 1.08, 0.12), (0.0, 1.17, 0.21), (0.0, 1.27, 0.29), (0.0, 1.36, 0.315)],
               [0.230, 0.185, 0.160, 0.145, 0.140], [0.215, 0.180, 0.155, 0.140, 0.135])

    def row_pesc(i, am):
        sn = math.sin(am)
        if sn < -0.12:
            return barriga if (i // 2) % 2 == 0 else barriga2
        if sn > 0.50:
            return pele2
        return pele
    add(tubo_c("pescoco", nk, ns=11, segs=12, rowfn=row_pesc), 0.010)

    # placas ventrais segmentadas: garganta+pescoço e barriga (alternadas barriga/barriga2)
    def faixa(c, s0, s1, n, off, a0=-2.55, a1=-0.59, nome="placa"):
        for i in range(n):
            sa = lerp(s0, s1, i / n)
            sb = lerp(s0, s1, (i + 1) / n) - 0.022
            add(placa_c(nome, c, sa, sb, a0, a1, off, barriga if i % 2 == 0 else barriga2, nu=1, nv=5), 0.0, True)

    # ============================================================ cauda (curva ampla para -x, 4 ossos)
    cd = Curva(RIG.CAUDA, RIG.CAUDA_R, [r * 0.94 for r in RIG.CAUDA_R], N=140)

    def row_cauda(i, am):
        sn = math.sin(am)
        if sn > 0.30:
            return pele2
        return pele
    add(tubo_c("cauda", cd, ns=22, segs=10, rowfn=row_cauda), 0.010)
    faixa(cd, 0.04, 0.34, 3, 0.008, -2.1, -1.04, "cauda_placa")

    # ============================================================ patas traseiras digitígradas
    metal, metal2 = R("metal"), R("metal2")
    garra = R("garra")
    for lado in (1, -1):
        def X(p):
            return (p[0] * lado, p[1], p[2])
        hq, jo, ja, bd, pt = [X(p) for p in RIG.PERNA]
        coxa = Curva([hq, tuple(Vector(hq).lerp(Vector(jo), 0.5) + Vector((0.01 * lado, 0.015, 0.0))), jo],
                     [0.170, 0.175, 0.110], [0.180, 0.180, 0.108], N=30)
        add(tubo_c("coxa", coxa, ns=8, segs=10, rows=pele), 0.010)
        canela = Curva([jo, tuple(Vector(jo).lerp(Vector(ja), 0.5) + Vector((0.0, 0.0, -0.01))), ja], [0.100, 0.075, 0.056],
                       [0.100, 0.074, 0.054], N=24)
        add(tubo_c("canela", canela, ns=7, segs=8, rows=pele2), 0.009)
        # joelho (rótula angulosa) e jarrete
        add(espinho("jarrete", ja, (0.2 * lado, 0.30, -1.0), 0.07, 0.024, garra, segs=4), 0.0)
        meta = Curva([ja, tuple(Vector(ja).lerp(Vector(bd), 0.5)), bd], [0.058, 0.055, 0.062], [0.052, 0.050, 0.040], N=24)
        add(tubo_c("metatarso", meta, ns=6, segs=6, rows=pele2), 0.008)
        # pé: 3 dedos com garra, apoiados no chão
        for dx, dzf in ((-0.10, 0.90), (0.0, 1.0), (0.10, 0.90)):
            x0 = bd[0] + dx * lado * 0.55
            ponta = (bd[0] + dx * lado * 1.25, 0.022, pt[2] + 0.02 * dzf)
            dedo = Curva([(x0, bd[1] + 0.005, bd[2] - 0.005), (x0 + (ponta[0] - x0) * 0.5, 0.032, (bd[2] + ponta[2]) * 0.5),
                          ponta], [0.050, 0.044, 0.034], [0.040, 0.034, 0.026], N=16)
            add(tubo_c("dedo", dedo, ns=4, segs=6, rows=pele2), 0.007)
            dr = Vector(ponta) - Vector((x0, bd[1], bd[2]))
            dr.y = -0.18 * dr.length
            add(esp2("garra", tuple(Vector(ponta) - dr.normalized() * 0.01), tuple(dr), 0.10, 0.026, garra, R(ACENTO[skin]), segs=4), 0.0)

    # ============================================================ patas dianteiras (em guarda)
    for lado in (1, -1):
        def X(p):
            return (p[0] * lado, p[1], p[2])
        om, co, pu, mao = [X(p) for p in RIG.BRACO]
        bra = Curva([om, co, pu, mao], [0.125, 0.105, 0.085, 0.080], [0.120, 0.100, 0.080, 0.072], N=36)
        add(tubo_c("braco", bra, ns=9, segs=10, rows=pele), 0.009)
        add(espinho("cotovelo", co, (0.4 * lado, 0.1, -1.0), 0.09, 0.035, garra, segs=4), 0.0)
        for dx in (-0.07, 0.0, 0.07):
            x0 = mao[0] + dx * lado * 0.45
            ponta = (mao[0] + dx * lado * 1.3, mao[1] - 0.07, mao[2] + 0.14)
            dedo = Curva([(x0, mao[1] + 0.0, mao[2] - 0.01), ponta], [0.040, 0.030], [0.036, 0.028], N=10)
            add(tubo_c("dedo_m", dedo, ns=3, segs=5, rows=pele2), 0.0)
            dr = Vector(ponta) - Vector((x0, mao[1], mao[2]))
            dr.y -= 0.08
            add(esp2("garra_m", tuple(Vector(ponta) - dr.normalized() * 0.008), tuple(dr), 0.12, 0.028, garra, R(ACENTO[skin]), segs=4), 0.004)

    # ============================================================ cabeça (referencial local -> mundo)
    H = Vector(RIG.CABECA_J)
    # (glTF: pitch positivo gira +z para baixo em torno de X; yaw positivo gira +z para +x em torno de Y)
    Rh = Matrix.Rotation(math.radians(RIG.CABECA_YAW), 4, "Y") @ Matrix.Rotation(math.radians(RIG.CABECA_PITCH), 4, "X")

    HS = RIG.CABECA_ESC
    MH = Matrix.Translation(H) @ Rh @ Matrix.Diagonal((HS, HS * 1.10, HS * RIG.CABECA_ZS, 1.0))

    def Mh(p):
        return MH @ Vector(p)

    def cab(ob, t, const=False):
        mover(ob, MH)
        return add(ob, t, const)

    sup = loft("crânio", [
        (-0.085, 0.092, 0.082, 0.034, -0.026, 0.052, 0.082, 0.058),
        (-0.005, 0.128, 0.108, 0.040, -0.014, 0.074, 0.112, 0.076),
        (0.075, 0.124, 0.102, 0.040, -0.012, 0.078, 0.108, 0.072),
        (0.150, 0.092, 0.078, 0.028, -0.012, 0.064, 0.090, 0.062),
        (0.250, 0.066, 0.056, 0.018, -0.012, 0.050, 0.070, 0.050),
        (0.350, 0.052, 0.045, 0.012, -0.012, 0.041, 0.055, 0.042),
        (0.448, 0.048, 0.041, 0.010, -0.012, 0.035, 0.045, 0.035)],
        (R("pele2"), R("pele"), R("focinho"), R("boca")))
    cab(sup, 0.010)
    inf = loft("mandibula_m", [
        (-0.030, -0.010, -0.011, -0.040, -0.072, 0.062, 0.060, 0.036),
        (0.075, -0.010, -0.011, -0.040, -0.068, 0.068, 0.064, 0.040),
        (0.215, -0.010, -0.011, -0.034, -0.055, 0.050, 0.048, 0.030),
        (0.335, -0.010, -0.011, -0.030, -0.046, 0.039, 0.037, 0.026),
        (0.438, -0.010, -0.011, -0.026, -0.040, 0.031, 0.030, 0.022)],
        (R("boca"), R("focinho"), R("focinho"), R("barriga")))
    mover(inf, MH)
    add(inf, 0.009, grupo="mandibula")
    dobr = Mh((0.0, -0.012, -0.02))
    D.DOBRADICA["p"] = dobr
    # língua e interior (dentro da mandíbula, escuro)
    lg = bmesh.new()
    D.elipsoide_eixos(lg, (0.0, -0.014, 0.23), (0.030, 0.010, 0.17), R("lingua"), u=6, v=4)
    ling = mover(objeto("lingua", lg), MH)
    add(ling, 0.0, True, grupo="mandibula")

    # presas: caninos superiores e inferiores
    pr_z = (0.30, 0.40)
    for lado in (1, -1):
        for j, z in enumerate(pr_z):
            pb = Mh((0.047 * lado * (1 + 0.05 * j) + 0.0, -0.011, z))
            dd = Rh @ Vector((0.05 * lado, -1.0, -0.15))
            add(espinho("presa", tuple(pb), tuple(dd), (0.055 - 0.012 * j) * HS, 0.0135 * HS, R("branco"), segs=4), 0.0)
    # presas inferiores presas à mandíbula
    for lado in (1, -1):
        pb = Mh((0.031 * lado, -0.006, 0.37))
        dd = Rh @ Vector((0.0, 1.0, 0.12))
        mp = espinho("presa_i", tuple(pb), tuple(dd), 0.042 * HS, 0.011 * HS, R("branco"), segs=4)
        add(mp, 0.0, grupo="mandibula")

    # narinas e cumeeira do focinho
    for lado in (1, -1):
        bm = bmesh.new()
        elip_rot(bm, tuple(Mh((0.018 * lado, 0.047, 0.425))), Rh @ Vector((0.25 * lado, 1.0, 0.1)), (0.011 * HS, 0.016 * HS, 0.008 * HS), R("preto"), us=6, vs=3)
        add(objeto("narina", bm), 0.0, True)

    # arcada supraciliar agressiva (osso grosso sobre cada olho, termina em ponta para trás)
    for lado in (1, -1):
        pts = [Mh((0.050 * lado, 0.112, 0.145)), Mh((0.086 * lado, 0.118, 0.085)), Mh((0.108 * lado, 0.112, 0.020)),
               Mh((0.112 * lado, 0.108, -0.045))]
        sb = caminho_tubo("sobr", [tuple(p) for p in pts], [0.016 * HS, 0.024 * HS, 0.022 * HS, 0.008 * HS], R("pele2"), segs=6)
        add(sb, 0.006)
        pt_ = Mh((0.108 * lado, 0.108, -0.040))
        add(espinho("sobr_ponta", tuple(pt_), tuple(Rh @ Vector((0.7 * lado, 0.1, -1.0))), 0.065 * HS, 0.017 * HS, R("chifre"), segs=4), 0.0)

    # nadadeiras/espinhos de bochecha (3 por lado) varridos para trás
    for lado in (1, -1):
        for j, (z, y, comp) in enumerate(((0.015, -0.040, 0.085), (-0.030, -0.052, 0.075), (-0.070, -0.050, 0.06))):
            b = Mh((0.080 * lado, y, z))
            d = Rh @ Vector((0.65 * lado, -0.25 + 0.0 * j, -1.0))
            add(espinho("bochecha", tuple(b), tuple(d), comp * HS, 0.018 * HS, R("espinho"), segs=4), 0.0)

    # chifres: do crânio para trás, curvados
    for horn_pts, horn_r, horn_rows in HORNS[skin]:
        for lado in (1, -1):
            pts = [tuple(Mh((p[0] * lado, p[1] * 0.90, p[2] * 0.95))) for p in horn_pts]
            rows = [R(r) for r in horn_rows] if horn_rows else [R("chifre"), R("chifre"), R("chifre"), R(ACENTO[skin])]
            hc = Curva(pts, [r_ * HS * 1.1 for r_ in horn_r], [r_ * HS * 1.1 for r_ in horn_r], N=40)
            ns = 5
            hrow = R("chifre")

            def rfh(i, am, rows=rows, ns=ns, hrow=hrow):
                if rows is None:
                    return hrow
                return rows[min(int(i * len(rows) / (ns - 1)), len(rows) - 1)]
            add(tubo_c("chifre", hc, ns=ns, segs=5, rowfn=rfh), 0.006)

    # juba/colar de espinhos atrás da cabeça
    fr_est = cfg.get("juba", "espinho")
    for lado in (1, -1):
        for j, (px, py, dx, dy, comp) in enumerate(((0.07, 0.075, 0.85, 0.20, 0.11), (0.06, 0.02, 0.95, -0.15, 0.10),
                                                    (0.045, 0.115, 0.55, 0.75, 0.11))):
            b = Mh((px * lado, py, -0.06 - 0.015 * j))
            dv = tuple(Rh @ Vector((dx * lado, dy, -1.0)))
            if fr_est == "cristal":
                add(cristal("juba", tuple(b), dv, comp * HS, 0.036 * HS, R("cristal" if j % 2 else "cristal2")), 0.0)
            elif fr_est == "chama":
                add(chama_dir("juba", tuple(b), dv, comp * HS * 1.3, 0.04 * HS, R("fogo_a"), curl=(0, 0.04, 0)), 0.006)
            else:
                add(esp2("juba", tuple(b), dv, comp * HS, 0.024 * HS, R("espinho"), R(ACENTO[skin]), segs=4), 0.0)
    b = Mh((0.0, 0.10, -0.08))
    add(esp2("juba_c", tuple(b), tuple(Rh @ Vector((0.0, 0.7, -1.0))), 0.18 * HS, 0.030 * HS, R("espinho"), R(ACENTO[skin]), segs=4), 0.0)

    # olhos de predador (nós próprios): estreitos, oblíquos, na lateral do crânio
    for lado in (1, -1):
        p = Mh((0.0925 * lado, 0.068, 0.074))
        n = Rh @ Vector((0.72 * lado, 0.36, 0.58))
        olhos_def.append((lado, p, n))

    # diadema (tesouro): coroa de pontas de ouro
    if cfg.get("diadema"):
        for dx, comp, inc in ((-0.05, 0.07, -0.3), (0.0, 0.10, 0.0), (0.05, 0.07, 0.3)):
            b = Mh((dx, 0.118, 0.06))
            add(espinho("diad", tuple(b), tuple(Rh @ Vector((inc, 1.0, -0.2))), comp * HS, 0.020 * HS, metal, segs=4), 0.0)
        bm = bmesh.new()
        elip_rot(bm, tuple(Mh((0.0, 0.122, 0.09))), Rh @ Vector((0, 1.0, 0.35)), (0.020 * HS, 0.024 * HS, 0.014 * HS), R("gema2"))
        add(objeto("gema_testa", bm), 0.0, True)

    # crista de chamas entre os chifres (fogo, sombrio, vermelho)
    if cfg.get("crista") in ("chama", "chama_baixa"):
        sc_ = 1.0 if cfg["crista"] == "chama" else 0.6
        for dx, h_, dd in ((-0.045, 0.14, (-0.2, 1.0, -0.7)), (0.0, 0.2, (0.0, 1.0, -0.8)), (0.045, 0.14, (0.2, 1.0, -0.7))):
            b = Mh((dx, 0.12, -0.03))
            add(chama_dir("crista", tuple(b), tuple(Rh @ Vector(dd)), h_ * sc_ * HS, 0.03 * sc_ * HS, R("fogo_a"), curl=(0, -0.05, -0.1)), 0.006)
        b = Mh((0.0, 0.121, -0.025))
        add(chama_dir("crista_i", tuple(b), tuple(Rh @ Vector((0, 1.0, -0.8))), 0.12 * sc_ * HS, 0.018 * sc_ * HS, R("fogo_b"), curl=(0, -0.04, -0.08)), 0.0)

    # ============================================================ asas de morcego ENORMES (4 dedos, borda em arcos)
    ac = ASA_CFG[skin]
    energia = cfg.get("veios")
    veio_asa = R("veio") if energia else R("osso")
    osso_r = R("osso")
    for lado in (1, -1):
        def X(p):
            return (p[0] * lado, p[1], p[2])
        raiz, cot, pul = X(RIG.ASA["raiz"]), X(RIG.ASA["cot"]), X(RIG.ASA["pulso"])
        pontas = [X(t) for t in ac["pontas"]]
        flanco = X(RIG.ASA_FLANCO)
        perim = pontas + [flanco, (raiz[0] + 0.03 * lado, raiz[1] - 0.10, raiz[2] - 0.03)]
        Wm = Vector(pul)
        nseg = len(perim) - 1
        per = ac.get("per", 4)
        sag = ac["sag"]

        def mem(s, t, perim=perim, Wm=Wm, nseg=nseg, sag=sag, npt=len(pontas)):
            sg = s * nseg
            i = min(int(sg), nseg - 1)
            u = sg - i
            a, b = Vector(perim[i]), Vector(perim[i + 1])
            p = a.lerp(b, u)
            sg_ = sag * math.sin(math.pi * u) * (1.0 if i < npt - 1 else 0.35)
            p = p + (Wm - p) * sg_
            q = Wm + (p - Wm) * t
            q.z += 0.03 * math.sin(math.pi * t) * math.sin(math.pi * s)
            return tuple(q)
        me = folha("membrana", mem, nseg * per, 3, R("asa"))
        if lado == -1:   # espelhada: inverte o enrolamento para a face continuar virada para a câmera
            bmf = bmesh.new()
            bmf.from_mesh(me.data)
            bmesh.ops.reverse_faces(bmf, faces=bmf.faces)
            bmf.to_mesh(me.data)
            bmf.free()
        add(me, 0.007)
        # braço da asa: ombro -> cotovelo -> pulso (osso grosso, escuro)
        ab = Curva([raiz, cot, pul], [0.075, 0.058, 0.044], [0.075, 0.058, 0.044], N=30)
        add(tubo_c("asa_osso", ab, ns=8, segs=7, rows=osso_r), 0.007)
        # dedos finos e longos que irradiam do pulso, ponta afiada na cor de energia
        for fi, t_ in enumerate(pontas):
            tm = Vector(t_)
            mid = Wm.lerp(tm, 0.5) + Vector((0.0, 0.07, 0.0)) * (1 if fi < 2 else 0.3)
            dd = Curva([tuple(Wm), tuple(mid), tuple(tm)], [0.036, 0.024, 0.006], [0.036, 0.024, 0.006], N=20)
            add(tubo_c("asa_dedo", dd, ns=4, segs=4, rowfn=lambda i, am: (R(ACENTO[skin]) if i >= 2 else osso_r)), 0.0)
            tdir = (tm - mid).normalized()
            add(esp2("asa_pta", tuple(tm - tdir * 0.10), tuple(tdir), 0.17, 0.018, osso_r, R(ACENTO[skin]), segs=4), 0.0)
        # nervuras/fissuras entre os dedos (linhas finas na membrana)
        for i in range(len(pontas) - 1):
            s = (i + 0.5) / nseg
            ln = [Vector(mem(s, t)) + Vector((0, 0, 0.016)) for t in (0.14, 0.38, 0.62, 0.84)]
            vr = [0.016, 0.016, 0.013, 0.007]
            vv = caminho_tubo("nervura", [tuple(p) for p in ln], vr, veio_asa, segs=4, ns=4)
            uv_const(vv)
            add(vv, 0.0, True)
        # garra grande do pulso (polegar) e espinho no cotovelo
        add(esp2("asa_garra", tuple(Wm + Vector((0.0, 0.03, 0.03))), (0.35 * lado, 1.0, 0.5), 0.22, 0.040, R("garra"),
                 R(ACENTO[skin]), segs=5), 0.0)
        add(espinho("asa_cot", cot, (0.2 * lado, 0.6, -1.0), 0.13, 0.034, R("espinho"), segs=4), 0.0)
        if cfg.get("cristais"):
            for t_ in pontas[:3]:
                add(cristal("asa_cris", tuple(Vector(t_) - Vector((0, 0.04, 0))), (0.3 * lado, 1.0, 0.0), 0.2, 0.040, R("cristal2")), 0.006)

    # ============================================================ ponta da cauda
    tipe = Vector(cd.pos[-1])
    tdir = cd.T[-1]
    estilo = cfg["cauda"]
    L, Wd = cfg["cauda_tam"]
    L, Wd = L * 1.35, Wd * 1.35
    if estilo == "cristais":
        for dv, cmp_, rr_, cor in (((0.2, 1.0, 0.1), 0.19, 0.045, "cristal"), ((-0.7, 0.8, 0.0), 0.14, 0.036, "cristal2"),
                                   ((0.8, 0.7, 0.2), 0.13, 0.034, "cristal2"), ((0.0, 0.7, -0.8), 0.12, 0.030, "cristal")):
            add(cristal("cris_cauda", tuple(tipe - tdir * 0.01), dv, cmp_, rr_, R(cor)), 0.006)
    else:
        side = orient_blade(tdir)
        forma = {"lamina": [(0.34, 1.0)], "lamina_chama": [(0.34, 0.9)], "lanca": [(0.22, 0.55), (0.50, 1.0), (0.74, 0.46)],
                 "seta": [(0.16, 0.40), (0.46, 1.0), (0.52, 0.42)],
                 "barbela": [(0.14, 0.30), (0.30, 1.0), (0.40, 0.34), (0.55, 0.78), (0.64, 0.30)],
                 "chama": [(0.30, 0.5)]}[estilo]
        b = tipe - tdir * 0.012
        if estilo not in ("chama",):
            pts = [tuple(b)] + [tuple(b + tdir * (t * L) + side * (w * Wd)) for t, w in forma] + [tuple(b + tdir * L)] \
                + [tuple(b + tdir * (t * L) - side * (w * Wd)) for t, w in reversed(forma)]
            sp = poligonos("lamina", [pts], [R("lamina")])
            solidify(sp, 0.034)
            bevel(sp, 0.006)
            aplicar(sp)
            add(sp, 0.007)
            nv_ = caminho_tubo("lamina_veio", [tuple(b + tdir * 0.03), tuple(b + tdir * 0.5 * L), tuple(b + tdir * 0.9 * L)],
                               [0.020, 0.024, 0.008], R("lamina2"), segs=6)
            uv_const(nv_)
            add(nv_, 0.0, True)
        if estilo in ("chama", "lamina_chama", "barbela"):
            base = tuple(b + tdir * (0.1 if estilo == "chama" else L * 0.82))
            hh = 0.34 if estilo == "chama" else 0.22
            fa = R("fogo_a")
            for dv, h_, w_, c_ in (((0.0, 1.0, 0.0), 1.0, 0.075, (0.0, 0.0, 0.0)), ((-0.5, 0.9, 0.2), 0.62, 0.052, (-0.05, 0.0, 0.0)),
                                   ((0.5, 0.9, -0.2), 0.68, 0.054, (0.05, 0.0, 0.0))):
                dvv = (tdir * 0.9 + Vector((0.0, 0.9, 0.0)) + Vector(dv) * 0.5).normalized()
                add(chama_dir("lingua", base, tuple(dvv), hh * h_, w_, fa, curl=(0.0, 0.05, 0.0)), 0.008)
            add(chama_dir("miolo", tuple(Vector(base) + Vector((0, 0.01, 0.02))), tuple((tdir * 0.9 + Vector((0, 1, 0))).normalized()),
                          hh * 0.66, 0.04, R("fogo_b"), curl=(0.0, 0.04, 0.0)), 0.0)

    # ============================================================ espinhos do pescoço até a ponta da cauda
    est_d, comp_d, rai_d = cfg["dorsal"]

    def dorsal(c, s, k, fator_inc=0.9):
        p, T, u, v, rx, rz = c.at(s)
        base = p + v * (rz * 0.92)
        d = (v * 1.0 - T * fator_inc).normalized()
        cmp_ = comp_d * k
        if est_d == "chama":
            return chama_dir("dorsal_f", tuple(base), tuple((v * 1.0 - T * 0.5).normalized()), cmp_ * 1.25, rai_d * k * 1.2, R("fogo_a"),
                             curl=tuple(-T * 0.06))
        if est_d == "cristal":
            return cristal("dorsal", tuple(base), tuple(d), cmp_, rai_d * k * 1.1, R("cristal" if s < 0.5 else "cristal2"))
        return esp2("dorsal", tuple(base), tuple(d), cmp_ * 1.2, rai_d * k * 1.3, R("espinho"), R(ACENTO[skin]), segs=4)
    for s, k in ((0.10, 1.0), (0.26, 1.15), (0.42, 1.25), (0.58, 1.3), (0.74, 1.2), (0.90, 1.0)):
        add(dorsal(nk, s, k * 0.9), 0.0)
    for s, k in ((0.12, 1.0), (0.30, 1.2), (0.48, 1.3), (0.66, 1.3), (0.84, 1.15)):
        add(dorsal(tr, s, k), 0.0)
    for s, k in ((0.06, 1.2), (0.16, 1.2), (0.27, 1.15), (0.38, 1.05), (0.50, 0.95), (0.62, 0.85), (0.74, 0.72), (0.84, 0.6)):
        add(dorsal(cd, s, k, 0.7), 0.0)

    # ============================================================ ornamentos por skin
    if cfg.get("peito_gema"):
        p = tr.sup(0.72, -math.pi / 2, 0.012)
        bm = bmesh.new()
        n = tr.normal(0.72, -math.pi / 2)
        elip_rot(bm, tuple(p), n, (0.060, 0.070, 0.016), metal)
        add(objeto("moldura", bm), 0.0, True)
        bm = bmesh.new()
        elip_rot(bm, tuple(tr.sup(0.72, -math.pi / 2, 0.020)), n, (0.040, 0.050, 0.018), R("gema"))
        add(objeto("gema_peito", bm), 0.0, True)
        bm = bmesh.new()
        elip_rot(bm, tuple(tr.sup(0.72, -math.pi / 2, 0.030) + Vector((-0.01, 0.015, 0.01))), n, (0.012, 0.016, 0.01), R("gema2"))
        add(objeto("brilho_peito", bm), 0.0, True)
    if cfg.get("placas") in ("ouro", "escuro"):
        cor = metal if cfg["placas"] == "ouro" else metal
        cor2 = metal2
        # placas dorsais (cobertura de ombro e costas) e ombreiras
        for s, w in ((0.30, 0.8), (0.50, 0.9), (0.70, 1.0)):
            pl = placa_c("placa_dorso", tr, s - 0.07, s + 0.07, 0.45, 2.7, 0.016, cor if int(s * 10) % 2 else cor2, nu=2, nv=6)
            add(pl, 0.0, True)
        for s in (0.15, 0.30, 0.46, 0.62):
            pl = placa_c("placa_pesc", nk, s - 0.06, s + 0.06, 0.55, 2.6, 0.012, cor if int(s * 100) % 2 else cor2, nu=1, nv=5)
            add(pl, 0.0, True)
        for lado in (1, -1):
            om = tuple(Vector(RIG.BRACO[0]) * Vector((lado, 1, 1)) + Vector((0.03 * lado, 0.06, 0.0)))
            add(espinho("ombreira", om, (0.7 * lado, 0.8, -0.2), 0.24, 0.105, cor, segs=7), 0.007)
            add(esp2("ombreira2", om, (0.3 * lado, 1.0, 0.1), 0.24, 0.070, cor2, R(ACENTO[skin]), segs=6), 0.0)
            add(esp2("ombreira3", om, (1.0 * lado, 0.2, 0.3), 0.20, 0.060, cor, R(ACENTO[skin]), segs=6), 0.0)
            # bracelete na pata dianteira
            bc = Curva([tuple(Vector(RIG.BRACO[2]) * Vector((lado, 1, 1)) - Vector((0, 0.02, 0.04))),
                        tuple(Vector(RIG.BRACO[2]) * Vector((lado, 1, 1)) + Vector((0, -0.02, 0.04)))], [0.060, 0.060], [0.058, 0.058], N=8)
            add(tubo_c("bracelete", bc, ns=3, segs=10, rows=cor2, tampa0=False, tampa1=False), 0.006)
    om_t = cfg.get("ombro")
    if om_t:
        for lado in (1, -1):
            om = Vector(RIG.BRACO[0]) * Vector((lado, 1, 1)) + Vector((0.06 * lado, 0.09, -0.03))
            for dv, cmp_, rr_ in (((0.9 * lado, 0.55, -0.25), 0.26, 0.060), ((0.45 * lado, 1.0, -0.2), 0.22, 0.052),
                                  ((1.0 * lado, 0.1, 0.2), 0.18, 0.046)):
                if om_t == "cristais":
                    add(cristal("ombro_cr", tuple(om), dv, cmp_, rr_ * 1.2, R("cristal" if cmp_ > 0.2 else "cristal2")), 0.0)
                elif om_t == "chama":
                    add(chama_dir("ombro_f", tuple(om), dv, cmp_ * 1.1, rr_ * 1.1, R("fogo_a"), curl=(0, 0.06, 0)), 0.006)
                else:
                    add(esp2("ombro_e", tuple(om), dv, cmp_, rr_, R("metal"), R(ACENTO[skin]), segs=5), 0.0)
    if cfg.get("veios"):
        # fissuras de energia/brasa na superfície do corpo
        for lado in (1, -1):
            for pts_ in (
                [(0.30, 0.15), (0.45, 0.30), (0.62, 0.40), (0.80, 0.55)],
            ):
                pass
        def veio_c(c, par, off=0.006, r=0.017):
            P = [tuple(c.sup(s, a, off)) for s, a in par]
            v = caminho_tubo("veio", P, [r] * len(P), R("veio"), segs=4, ns=2 * len(P) - 1)
            uv_const(v)
            add(v, 0.0, True)
        veio_c(tr, [(0.18, 2.1), (0.34, 1.4), (0.52, 1.0), (0.70, 0.5), (0.85, 0.1)])
        veio_c(tr, [(0.22, 0.4), (0.40, 0.2), (0.58, -0.1), (0.78, -0.5)])
        veio_c(nk, [(0.15, 2.0), (0.35, 1.3), (0.55, 1.1), (0.78, 1.4)])
        veio_c(cd, [(0.10, 1.9), (0.22, 1.3), (0.36, 0.9), (0.52, 0.8)])
        veio_c(cd, [(0.15, 0.2), (0.28, 0.1), (0.42, 0.3)])
        for lado in (1, -1):
            cx = Curva([tuple(Vector(p) * Vector((lado, 1, 1))) for p in RIG.PERNA[:2]], [0.105, 0.08], [0.115, 0.078], N=12)
            veio_c(cx, [(0.15, 0.9), (0.4, 0.6), (0.7, 0.3)])

    # ============================================================ pronto: olhos viram nós
    return partes, olhos_def, cfg


def criar_olhos(skin, olhos_def):
    cfg = CONFIG[skin]
    res = []
    for lado, p, n in olhos_def:
        bm = bmesh.new()
        k = 1.0
        rx_, ry_, d = 0.062 * k * RIG.CABECA_ESC, 0.052 * k * RIG.CABECA_ESC, 0.016 * k * RIG.CABECA_ESC
        ang = cfg["olho_ang"] * lado * 0.8
        corte = min(0.80, cfg["olho_corte"] + 0.22)
        centro = Vector(p) - Vector(n).normalized() * 0.002
        # contorno escuro, íris brilhante, pupila em fenda, brilho branco grande
        elip_rot(bm, centro, n, (rx_ * 1.13, ry_ * 1.13, d * 0.7), R("preto"), ang, corte_topo=corte, off=(0, 0, -d * 0.1))
        elip_rot(bm, centro, n, (rx_, ry_, d), R("iris"), ang, corte_topo=corte)
        elip_rot(bm, centro, n, (rx_ * 0.20, ry_ * 0.90, d), R("preto"), ang, corte_topo=corte,
                 off=(rx_ * 0.08, -ry_ * 0.02, d * 0.30))
        elip_rot(bm, centro, n, (rx_ * 0.20, ry_ * 0.24, d * 0.40), R("branco"), ang,
                 off=(-rx_ * 0.42 * (1 if lado == 1 else -1), ry_ * 0.30, d * 0.95))
        ob = objeto("olho_e" if lado == 1 else "olho_d", bm)
        uv_const(ob)
        res.append((ob, centro))
    return res


def gerar(dragao, skin, pasta, verbose=False):
    import pathlib
    iniciar(dragao)
    D.preparar_paleta_cache = D.preparar_paleta(skin)
    D.criar_olhos = criar_olhos
    D.ESCALA_FIXA = (RIG.ESC, (0.0, 0.0, 0.0))
    partes, olhos_def, cfg = construir(skin, verbose)
    if PROF is not None:
        print("PROF", sorted(PROF.items(), key=lambda kv: -kv[1])[:28])
    saida = pathlib.Path(pasta) / f"dragao_{skin}.glb"
    D.normalizar_e_montar(skin, partes, olhos_def, cfg, saida, verbose)
    return saida
