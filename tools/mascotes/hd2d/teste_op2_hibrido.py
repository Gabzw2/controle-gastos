#!/usr/bin/env python3
"""Abordagem 2 - pipeline hibrido: arte base polida 512x512 (pycairo) -> reducao HD-2D.

1. Desenha o Dragao Negro em 512x512 (curvas suaves, cel-shading de 3 faixas,
   oclusao nas juncoes, brilhos especulares), em pecas articuladas animadas.
2. Reduz para 96x96 (BOX/area), quantiza com paleta global limpa (hue-shift ja
   embutido na arte), contorno de 1 px (indigo escuro; mais claro no lado da luz),
   limpa pixels soltos e escala 2x NEAREST -> 192x192.
3. Se existir arte externa em <entrada>/<especie>_<skin>.png (ou pasta
   <especie>_<skin>/ com <clipe>_<n>.png) ela substitui o desenho procedural.

Uso: python3 teste_op2_hibrido.py [--entrada DIR] [--especie dragao] [--skin negro] [--saida DIR]
"""
import argparse, colorsys, glob, json, math, os, re
import cairo
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..', '..'))
S = 512
LUZ = np.array([-0.55, -0.83])   # luz vem de cima, da esquerda
CHAO = 470.0
BASE_PE = 176                     # linha dos pes na saida 192

# ----------------------------------------------------------------- cores
def hexc(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))

def _hlerp(h, alvo, k):
    d = ((alvo - h + 0.5) % 1.0) - 0.5
    return (h + d * k) % 1.0

class Mat:
    """Material cel-shaded: 4 tons (realce, base, sombra, sombra profunda) com hue-shift."""
    def __init__(self, base, hi_k=1.0, dark_k=1.0):
        r, g, b = hexc(base)
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        def mk(hh, ss, vv):
            return colorsys.hsv_to_rgb(hh % 1, min(1, max(0, ss)), min(1, max(0, vv)))
        self.base = (r, g, b)
        self.hi = mk(_hlerp(h, 0.56, 0.18 * hi_k), s * 0.7, v * 1.65 * hi_k + 0.10)
        self.mid = mk(_hlerp(h, 0.72, 0.28 * dark_k), s * 1.08 + 0.05, v * 0.68)
        self.deep = mk(_hlerp(h, 0.76, 0.40 * dark_k), s * 1.2 + 0.1, v * 0.40)

CORPO = Mat('#4e5178')
CORPO_LONGE = Mat('#3e4162')
BARRIGA = Mat('#c2b6e8')
MEMB = Mat('#7446c0')
MEMB_LONGE = Mat('#5a38a0')
OSSO = Mat('#454868')
CHIFRE = Mat('#d6cdf0', 0.6, 0.9)
GARRA = Mat('#e4dcf6', 0.5, 0.9)
LINHA = hexc('#120a26')
CIANO = hexc('#3be4ff')
CIANO_CLARO = hexc('#bffcff')
ROXO = hexc('#a45cff')

# ----------------------------------------------------------------- geometria
def rot(p, a, o):
    p = np.asarray(p, float); o = np.asarray(o, float)
    c, s = math.cos(a), math.sin(a)
    d = p - o
    return o + np.array([c * d[..., 0] - s * d[..., 1], s * d[..., 0] + c * d[..., 1]]).T if d.ndim > 1 else \
        o + np.array([c * d[0] - s * d[1], s * d[0] + c * d[1]])

def catmull(pts, closed=True, n=10):
    pts = np.asarray(pts, float)
    if closed:
        P = np.vstack([pts[-1], pts, pts[0], pts[1]])
    else:
        P = np.vstack([pts[0], pts, pts[-1]])
    out = []
    segs = len(pts) if closed else len(pts) - 1
    for i in range(segs):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                              (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(pts[-1])
    return np.array(out)

def quad(a, c, b, n=12):
    a, c, b = map(lambda v: np.asarray(v, float), (a, c, b))
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * (1 - t) * t * c + t ** 2 * b

def ribbon(ctrl, widths, n=10):
    c = catmull(ctrl, False, n)
    w = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(widths)), widths)
    t = np.gradient(c, axis=0)
    t /= (np.linalg.norm(t, axis=1, keepdims=True) + 1e-9)
    nr = np.stack([-t[:, 1], t[:, 0]], 1)
    return np.vstack([c + nr * w[:, None] / 2, (c - nr * w[:, None] / 2)[::-1]])

def blob(ctrl, n=10):
    return catmull(ctrl, True, n)

# ----------------------------------------------------------------- cairo helpers
def sub(c, pts):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.close_path()

def path(c, pts):
    c.new_path(); sub(c, pts)

def cel(c, pts, mat, sh=10.0, detalhes=None, lw=4.0, ao=None, contorno=True):
    """Preenche pts com 3 faixas cel + realce de borda, com oclusao opcional sobre pecas anteriores."""
    pts = np.asarray(pts, float)
    for o, forca in (ao or []):
        c.save(); path(c, o); c.clip()
        for dx, dy, w, a in ((3, 5, 22, 0.20), (2, 3, 12, 0.28)):
            path(c, pts + [dx * forca, dy * forca]); c.set_line_width(w * forca)
            c.set_line_join(cairo.LINE_JOIN_ROUND)
            c.set_source_rgba(*LINHA, a); c.stroke()
        c.restore()
    c.save()
    path(c, pts); c.clip()
    c.set_source_rgb(*mat.hi); c.paint()
    c.set_source_rgb(*mat.base); path(c, pts + LUZ * -sh * 0.42); c.fill()
    for k, cor in ((1.0, mat.mid), (0.42, mat.deep)):
        c.set_source_rgb(*cor)
        c.new_path(); c.rectangle(-50, -50, S + 100, S + 100); sub(c, pts + LUZ * sh * k)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.fill(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    if detalhes:
        detalhes(c)
    c.restore()
    if contorno:
        path(c, pts); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgb(*LINHA); c.stroke()

def escamas(c, x0, y0, x1, y1, sp=24, alpha=0.30, cor=None):
    cor = cor or LINHA
    sp *= 1.7; alpha *= 0.8
    c.set_line_width(3.6); c.set_source_rgba(*cor, alpha)
    j = 0
    y = y0
    while y < y1:
        x = x0 + (j % 2) * sp / 2
        while x < x1:
            c.new_path(); c.arc(x, y, sp * 0.5, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
            x += sp
        y += sp * 0.62; j += 1

def rachadura(c, pts, w=4.0, pul=1.0):
    linha(c, pts, w + 5, ROXO, 0.45)
    linha(c, pts, w, CIANO, 0.55 + 0.45 * pul)
    linha(c, pts, w * 0.4, CIANO_CLARO, 0.9)

def brilho(c, x, y, rx, ry, ang=0.0, a=0.9, cor=(1, 1, 1)):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(rx, ry)
    c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*cor, a); c.fill()

def halo(c, x, y, r, cor, a=0.55):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *cor, a); g.add_color_stop_rgba(1, *cor, 0)
    c.set_source(g); c.new_path(); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def linha(c, pts, w, cor, a=1.0, cap=cairo.LINE_CAP_ROUND):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    c.set_line_width(w); c.set_line_cap(cap); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*cor, a); c.stroke()

def sombra_oco(c, pts, forca=1.0):  # sombra projetada (oclusao) sobre o que ja foi desenhado
    pass

# ----------------------------------------------------------------- pose / animacao
def pose_idle(i, n=8):
    t = i / n
    br = math.sin(2 * math.pi * t)
    blink = {5: 1.0, 4: 0.45, 6: 0.45}.get(i, 0.0)
    return dict(br=br, bs=0.0, dy=0.0, sx=1.0, sy=1.0, wl=3 * math.sin(2 * math.pi * t + 0.6) + 2,
                wr=3 * math.sin(2 * math.pi * t + 0.6) + 2, tail=7 * math.sin(2 * math.pi * t - 0.8),
                head=2.0 * math.sin(2 * math.pi * t - 0.5), jaw=0.0, blink=blink, happy=0.0,
                arm=0.0, tuck=0.0, pulso=0.5 + 0.5 * math.sin(2 * math.pi * t))

def pose_feliz(i, n=10):
    t = i / n
    # agachar, saltar, pairar, aterrissar
    perfil = [(-1, 0), (0, 0), (0.6, 0), (1, 0), (1, 0)]
    dy_tab = [0, -3, -9, -14, -17, -14, -9, -3, 0, 0]
    sq_tab = [0.93, 1.0, 1.02, 1.03, 1.03, 1.02, 1.0, 0.96, 0.93, 0.98]
    dy = dy_tab[i]
    sy = sq_tab[i]
    sx = 1.0 + (1.0 - sy) * 0.8
    f = 10 * math.sin(2 * math.pi * (i / n) * 1.0 - 1.9) + 5   # + = asa para cima
    arm = [0.0, 0.2, 0.7, 1.0, 1.0, 1.0, 0.8, 0.4, 0.0, 0.0][i]
    jaw = [0.3, 0.6, 1.0, 1.0, 1.0, 1.0, 1.0, 0.8, 0.5, 0.3][i]
    return dict(br=0.3 * math.sin(2 * math.pi * t), bs=0.0, dy=dy, sx=sx, sy=sy, wl=f, wr=f,
                tail=-12 * math.sin(2 * math.pi * t), head=-4 * arm + 2, jaw=jaw, blink=0.0,
                happy=1.0, arm=arm, tuck=min(1.0, max(0.0, -dy / 40)), pulso=1.0)

class Rig:
    """Aplica a pose aos pontos de controle: respiracao, pulo, quadril fixo."""
    def __init__(self, p):
        self.p = p

    def G(self, pt):  # global: squash/stretch sobre os pes + pulo
        pt = np.asarray(pt, float)
        x = CHAO_X + (pt[..., 0] - CHAO_X) * self.p['sx'] * ESC
        y = CHAO + (pt[..., 1] - CHAO) * self.p['sy'] * ESC + self.p['dy'] + AJUSTE_Y
        return np.stack([x, y], -1)

    def W(self, pt, k=1.0):  # respiracao: parte de cima sobe e abre
        pt = np.asarray(pt, float)
        f = np.clip((425 - pt[..., 1]) / 200, 0, 1) * k
        y = pt[..., 1] - 6.0 * self.p['br'] * f
        x = pt[..., 0] + 2.5 * self.p['br'] * f * np.clip((pt[..., 0] - 230) / 100, -1, 1)
        return np.stack([x, y], -1)

    def up(self, pts, k=1.0):
        return self.G(self.W(pts, k))

CHAO_X = 240.0
ESC = 0.90
AJUSTE_Y = -5.0

# ----------------------------------------------------------------- desenho do dragao
def desenhar_dragao(p):
    R = Rig(p)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    A = np.array
    br, pul = p['br'], p['pulso']
    G, W, U = R.G, R.W, R.up
    DEG = math.pi / 180
    feitos = {}

    # ---------- asas
    def asa(S0, E0, W0, T0, B0, ang, lado, mat, mat_osso, sh=18):
        S_ = U(A(S0), 1)
        a = ang * DEG * lado   # lado +1 esquerda (sobe girando horario), -1 direita
        E = S_ + rot(A(E0) - A(S0), a, (0, 0)) * ESC
        Wr = E + rot(A(W0) - A(E0), a * 1.25, (0, 0)) * ESC
        Ts = [Wr + rot(A(t) - A(W0), a * 1.25 + (0.10 if k in (2, 3) else 0.0) * (-lado) * (-ang / 30), (0, 0)) * ESC
              for k, t in enumerate(T0)]
        Ts = [Wr + (T - Wr) * (1.0 - 0.0) for T in Ts]
        # as pontas recolhem um pouco no movimento
        enc = 1.0 - 0.06 * max(0, -ang) / 30
        Ts = [Wr + (T - Wr) * enc for T in Ts]
        Bp = U(A(B0), 1)
        G_ = lambda v: np.asarray(v, float)
        lead = catmull(A([S_, E, Wr, Ts[0]]), False, 12)
        pts = list(lead)
        seq = Ts
        for q in range(len(seq) - 1):
            m = (seq[q] + seq[q + 1]) / 2
            pts += list(quad(seq[q], m + (Wr - m) * 0.30, seq[q + 1], 12)[1:])
        m = (seq[-1] + Bp) / 2
        pts += list(quad(seq[-1], m + (Wr - m) * 0.22, Bp, 12)[1:])
        mem = A(pts)
        def det(cc):
            # veias de energia ao longo dos dedos
            for T in Ts[1:]:
                v = (T - Wr)
                linha(cc, [Wr + v * 0.12, Wr + v * 0.55, Wr + v * 0.9], 3.2, ROXO, 0.65)
                linha(cc, [Wr + v * 0.18, Wr + v * 0.5], 1.8, CIANO, 0.9)
            for T in Ts[1:]:
                pass
        cel(c, mem, mat, sh=sh, detalhes=det, lw=4.2)
        # ossos
        arm_ = ribbon(A([S_, E, Wr, Ts[0]]), [22, 15, 11, 4], 12)
        cel(c, arm_, mat_osso, sh=7, lw=3.4)
        for T in Ts[1:]:
            cel(c, ribbon(A([Wr, (Wr + T) / 2 + (Wr - T) * 0.02, T]), [10, 6, 3], 8), mat_osso, sh=4, lw=2.8)
        # garra do pulso
        v = (Ts[0] - Wr); v = v / (np.linalg.norm(v) + 1e-9)
        nrm = np.array([-v[1], v[0]]) * (-lado)
        gp = A([Wr + nrm * 8, Wr + nrm * 30 - v * 14, Wr - nrm * 2 - v * 3])
        cel(c, gp, GARRA, sh=3, lw=2.6)
        for T in Ts:
            halo(c, *T, 14, CIANO, 0.35 + 0.35 * pul)
            brilho(c, T[0], T[1], 3, 3, 0, 0.9, CIANO_CLARO)
        return mem

    ET = ([22, 40], [20, 150], [50, 218], [108, 262])
    aL = asa([196, 232], [138, 168], [98, 112], ET, [190, 318], p['wl'], 1, MEMB_LONGE, OSSO, 16)
    feitos['asaL'] = aL
    ER = ([488, 42], [500, 142], [470, 208], [408, 250])
    aR = asa([270, 232], [330, 170], [402, 100], ER, [284, 316], p['wr'], -1, MEMB, OSSO, 16)
    feitos['asaR'] = aR

    # ---------- cauda (curva em S, ponta brilhante)
    base = A([175, 392.0])
    ctrl = A([[175, 392], [132, 432], [78, 430], [40, 396], [24, 340], [40, 290], [66, 262]])
    ang_t = p['tail'] * DEG
    ct = [ctrl[0]]
    for k in range(1, len(ctrl)):
        s = k / (len(ctrl) - 1)
        ct.append(rot(ctrl[k], ang_t * s, base))
    ct = G(A(ct))
    cauda = ribbon(ct, [58, 50, 42, 32, 22, 12, 6], 12)
    # espinhos dorsais da cauda
    cen = catmull(ct, False, 12)
    esp = []
    for fr in (0.18, 0.32, 0.46, 0.60, 0.74):
        k = int(fr * (len(cen) - 1)); a = cen[k]; b = cen[min(k + 2, len(cen) - 1)]
        t = (b - a) / (np.linalg.norm(b - a) + 1e-9); n = np.array([t[1], -t[0]])
        wdt = np.interp(fr, np.linspace(0, 1, 7), [58, 50, 42, 32, 22, 12, 6]) / 2
        if n[1] > 0: n = -n
        h = 26 - fr * 14
        esp.append(A([a - t * 8 + n * wdt * 0.6, a + n * (wdt + h) + t * 6, a + t * 12 + n * wdt * 0.6]))
    for e in esp:
        cel(c, e, OSSO, sh=5, lw=3.2)
    cel(c, cauda, CORPO_LONGE, sh=14, detalhes=lambda cc: escamas(cc, 0, 250, 300, 460, 20, 0.28))
    feitos['cauda'] = cauda
    # ponta brilhante: lamina de energia
    tip = ct[-1]; pr = ct[-2]
    d = (tip - pr) / (np.linalg.norm(tip - pr) + 1e-9); nn = np.array([-d[1], d[0]])
    ponta = A([tip - d * 8 + nn * 11, tip + d * 34 + nn * 3, tip + d * 52 - nn * 6, tip - d * 4 - nn * 13])
    ponta = catmull(ponta, True, 6)
    halo(c, *(tip + d * 22), 34, CIANO, 0.35 + 0.3 * pul)
    cel(c, ponta, Mat('#3be4ff', 0.4, 0.8), sh=7, lw=3.4)
    linha(c, [tip, tip + d * 36], 3, CIANO_CLARO, 0.9)

    # ---------- espinhos dorsais do corpo
    for q, (b0, tp) in enumerate(((A([176, 250]), A([140, 226])), (A([170, 290]), A([128, 276])),
                                  (A([170, 332]), A([124, 332])), (A([176, 370]), A([136, 388])))):
        b0 = U(b0, 1); tp = U(tp, 1)
        v = tp - b0; nn = np.array([-v[1], v[0]]) / (np.linalg.norm(v)) * 9
        cel(c, A([b0 + nn, tp, b0 - nn + v * 0.1]), OSSO, sh=5, lw=3.2)

    # ---------- perna de tras (longe)
    def perna(dx, mat, tuck):
        coxa = catmull(U(A([[150 + dx, 366], [210 + dx, 334], [270 + dx, 362], [286 + dx, 408], [246 + dx, 444],
                    [186 + dx, 442], [148 + dx, 408]]), 1), True, 10)
        canela = ribbon(G(A([[238 + dx, 420], [214 + dx, 444], [198 + dx, 460]])), [42, 34, 28], 10)
        pe_y = 470 - tuck * 14
        pe = blob(G(A([[176 + dx, pe_y - 18], [222 + dx, pe_y - 22], [286 + dx, pe_y - 14], [312 + dx, pe_y - 2],
                       [306 + dx, pe_y + 0], [236 + dx, pe_y + 0], [182 + dx, pe_y + 0], [168 + dx, pe_y - 8]])), 8)
        garras = []
        for q, gx in enumerate((282, 296, 306)):
            gy = pe_y - 14 + q * 5 - 4
            base_g = G(A([gx + dx - 8, gy])) if False else None
        gs = []
        for q in range(3):
            x0 = 276 + dx + q * 12; y0 = pe_y - 14 + q * 3
            tipo = G(A([x0 + 26 - q * 3, pe_y - 1]))
            b1 = G(A([x0 - 2, y0 - 6])); b2 = G(A([x0 + 3, y0 + 10]))
            gs.append(A([b1, tipo, b2]))
        return coxa, canela, pe, gs

    cx_, cn_, pe_, gs_ = perna(58, CORPO_LONGE, p['tuck'])
    for g in gs_: cel(c, g, GARRA, sh=3, lw=2.6)
    cel(c, pe_, CORPO_LONGE, sh=9)
    cel(c, cn_, CORPO_LONGE, sh=10, ao=[(pe_, 1.0)])
    cel(c, cx_, CORPO_LONGE, sh=16, ao=[(cn_, 0.8)],
        detalhes=lambda cc: escamas(cc, 200, 330, 380, 450, 20, 0.26))

    # ---------- braco de tras (longe), guarda
    def braco(S_, E_, M_, mat, ang_up):
        pass

    def lerp(a, b, t): return A(a) * (1 - t) + A(b) * t
    ar = p['arm']
    # longe
    far = [lerp([296, 260], [296, 260], ar), lerp([352, 300], [370, 296], ar), lerp([392, 262], [432, 252], ar)]
    far = U(A(far), 1)
    # perto
    near = [lerp([258, 262], [258, 262], ar), lerp([322, 318], [340, 308], ar), lerp([356, 266], [390, 268], ar)]
    near = U(A(near), 1)

    def draw_braco(pts3, mat, escala=1.0):
        up = ribbon(A([pts3[0], (pts3[0] + pts3[1]) / 2 + [4, 0], pts3[1]]), [48 * escala, 44 * escala, 36 * escala], 8)
        lo = ribbon(A([pts3[1], (pts3[1] + pts3[2]) / 2, pts3[2]]), [36 * escala, 38 * escala, 32 * escala], 8)
        h = pts3[2]
        dirv = (pts3[2] - pts3[1]); dirv = dirv / (np.linalg.norm(dirv) + 1e-9)
        nv = np.array([-dirv[1], dirv[0]])
        mao = blob(A([h - dirv * 12 + nv * 20, h + dirv * 26 + nv * 16, h + dirv * 34 - nv * 4,
                      h + dirv * 22 - nv * 20, h - dirv * 12 - nv * 20]), 8)
        # garras
        gl = []
        for q, o in enumerate((-13, 0, 13)):
            base_ = h + dirv * 28 + nv * o
            tip_ = base_ + dirv * 26 + nv * o * 0.5
            gl.append(A([base_ + nv * 6, tip_, base_ - nv * 6]))
        for g in gl: cel(c, g, GARRA, sh=3, lw=2.6)
        cel(c, mao, mat, sh=10, lw=3.6)
        cel(c, lo, mat, sh=11, ao=[(mao, 0.0)], lw=3.8)
        cel(c, up, mat, sh=12, ao=([(feitos['torso'], 0.8)] if 'torso' in feitos and mat is not CORPO_LONGE else []), lw=3.8,
            detalhes=lambda cc: escamas(cc, 200, 240, 420, 360, 18, 0.28))
        return up, lo, mao

    draw_braco(far, CORPO_LONGE, 0.9)

    # ---------- torso
    tor = U(A([[250, 204], [292, 226], [314, 266], [312, 322], [296, 372], [268, 412], [224, 430],
               [178, 414], [156, 370], [152, 316], [166, 262], [206, 218]]), 1)
    tor = catmull(tor, True, 10)
    feitos['torso'] = tor

    def det_torso(cc):
        escamas(cc, 130, 200, 340, 440, 24, 0.20)
        rachadura(cc, list(U(A([[180, 262], [196, 290], [184, 314], [200, 338]]), 1)), 3.6, pul)
        rachadura(cc, list(U(A([[200, 292], [222, 296], [230, 312]]), 1)), 3.0, pul)
    cel(c, tor, CORPO, sh=26, detalhes=det_torso, ao=[(cx_, 0.9)])

    # barriga: placas ventrais claras
    barr = catmull(U(A([[290, 236], [308, 268], [306, 322], [292, 368], [262, 402], [232, 386], [238, 330],
                        [240, 280], [248, 246]]), 1), True, 10)
    def det_barr(cc):
        ys = np.linspace(232, 398, 8)
        for k, y in enumerate(ys):
            pts = U(A([[240, y + 12], [276, y - 2 + (k % 2) * 0], [316, y + 4]]), 1)
            cc.new_path(); cc.move_to(*pts[0]); cc.curve_to(*pts[0], *pts[1], *pts[2])
            cc.set_line_width(3.2); cc.set_source_rgba(*LINHA, 0.55); cc.stroke()
            cc.new_path(); cc.move_to(*(pts[0] + [0, 3.5])); cc.curve_to(*(pts[0] + [0, 3.5]), *(pts[1] + [0, 3.5]), *(pts[2] + [0, 3.5]))
            cc.set_line_width(2); cc.set_source_rgba(1, 1, 1, 0.22); cc.stroke()
    cel(c, barr, BARRIGA, sh=14, detalhes=det_barr, ao=[(tor, 0.0)], lw=3.4)
    # gema peitoral
    gx, gy = U(A([268, 326]), 1)
    halo(c, gx, gy, 30, CIANO, 0.35 + 0.35 * pul)
    gem = A([[gx, gy - 14], [gx + 10, gy], [gx, gy + 14], [gx - 10, gy]])
    cel(c, gem, Mat('#2fd8f5', 0.5, 0.7), sh=6, lw=3)
    brilho(c, gx - 3, gy - 5, 2.5, 4, 0.5, 0.95)

    # ---------- perna da frente (perto)
    cx_, cn_, pe_, gs_ = perna(0, CORPO, p['tuck'])
    for g in gs_: cel(c, g, GARRA, sh=3, lw=2.6)
    cel(c, pe_, CORPO, sh=9)
    cel(c, cn_, CORPO, sh=10, ao=[(pe_, 1.0)])
    cel(c, cx_, CORPO, sh=18, ao=[(tor, 1.0), (cn_, 0.7)],
        detalhes=lambda cc: (escamas(cc, 140, 330, 300, 450, 20, 0.28),
                             rachadura(cc, list(G(A([[206, 366], [228, 384], [214, 404], [232, 424]]))), 3.6, pul),
                             brilho(cc, 196, 362, 14, 7, -0.4, 0.28, (0.8, 0.9, 1))))
    feitos['coxa'] = cx_
    # joelho/tornozelo: faixa de energia
    # ---------- pescoco
    pesc = catmull(U(A([[262, 150], [320, 168], [346, 196], [318, 238], [262, 248], [236, 214]]), 1), True, 9)
    cel(c, pesc, CORPO, sh=16, ao=[(tor, 0.8)], detalhes=lambda cc: escamas(cc, 220, 150, 360, 250, 20, 0.3))

    # ---------- cabeça
    ph = A([284, 214])
    hr = p['head'] * DEG
    jaw = p['jaw'] * 20 * DEG
    dvh = A([0, -3.2 * br + 0])
    HC = A([330.0, 190.0])
    def H(pts):
        pts = np.asarray(pts, float)
        pts = np.asarray(pts, float)
        pts = (pts - HC) * 1.12 + HC
        pts = rot(pts, hr, ph) + dvh
        return U(pts, 1)
    # chifres de tras
    chL = ribbon(H(A([[316, 104], [300, 70], [272, 52], [236, 52]])), [26, 20, 12, 4], 10)
    cel(c, chL, CHIFRE, sh=7, lw=3.6)
    # cabeca superior
    cab = catmull(H(A([[256, 156], [268, 124], [300, 102], [344, 98], [382, 114], [416, 136], [424, 152],
                      [410, 162], [372, 164], [336, 174], [300, 180], [270, 178]])), True, 10)
    # interior da boca
    jbase = A([[300, 180], [336, 174], [372, 165], [408, 163], [412, 178], [392, 194], [352, 204], [314, 208], [286, 198]])
    jv = rot(jbase, jaw, A([300, 180]))
    inter = A([[306, 178], [372, 166], [408, 164], [402, 184 + 0], [340, 196]])
    inter[3:] = rot(inter[3:], jaw * 0.8, A([300, 180]))
    inter = H(inter)
    jawp = catmull(H(jv), True, 8)
    if p['jaw'] > 0.05:
        cel(c, catmull(inter, True, 6), Mat('#d8306a', 0.5, 0.8), sh=6, lw=3.2)
        tg = H(A([[336, 190], [366, 184], [384, 188], [372, 198], [340, 202]]))
        tg = rot(tg, jaw * 0.3, A([300, 180]) + 0)
        cel(c, catmull(tg, True, 6), Mat('#ff7aa8', 0.5, 0.8), sh=4, lw=2.4)
    cel(c, jawp, CORPO, sh=12, ao=[(cab, 0.0)],
        detalhes=lambda cc: escamas(cc, 280, 170, 420, 215, 16, 0.3))
    # dentes inferiores (caninos)
    jt = rot(A([[372, 170], [380, 150], [388, 170]]), jaw, A([300, 180]))
    cel(c, H(jt), Mat('#f4f0ff', 0.2, 0.7), sh=2, lw=2.2)
    # chifre perto
    chN = ribbon(H(A([[292, 114], [266, 84], [230, 72], [190, 82]])), [32, 24, 14, 4], 10)
    # cabeça
    def det_cab(cc):
        escamas(cc, 250, 96, 420, 180, 16, 0.3)
        # arco superciliar
        sob = H(A([[316, 124], [346, 118], [374, 128]]))
        linha(cc, sob, 9, LINHA, 0.55)
        brilho(cc, *H(A([300, 118])), 18, 7, -0.2, 0.2, (0.8, 0.9, 1))
    cel(c, chN, CHIFRE, sh=8, lw=3.6, ao=[(cab, 0)])
    # detalhe luz no chifre
    c.save(); path(c, chN); c.clip()
    linha(c, [*H(A([[286, 104], [262, 82], [232, 76]]))], 3.5, (1, 1, 1), 0.65)
    linha(c, [*H(A([[222, 78], [200, 80]]))], 4.5, CIANO, 0.9)
    c.restore()
    cel(c, cab, CORPO, sh=16, detalhes=det_cab, ao=[(pesc, 0.0)])
    # chifre da bochecha
    ck = ribbon(H(A([[270, 172], [246, 186], [218, 184]])), [18, 12, 3], 8)
    cel(c, ck, CHIFRE, sh=5, lw=3.2)
    # narina
    nx, ny = H(A([404, 142]))
    brilho(c, nx, ny, 6, 3.4, 0.4, 0.9, (0.07, 0.04, 0.16))
    brilho(c, nx - 1.5, ny - 1, 2, 1, 0.4, 0.7)
    # presas superiores
    cel(c, H(A([[392, 163], [400, 163], [397, 177]])), Mat('#f4f0ff', 0.2, 0.7), sh=2, lw=2.2)
    # olho
    ex, ey = H(A([350, 140]))
    if p['happy'] > 0.5:
        linha(c, [A([ex - 17, ey + 7]), A([ex, ey - 11]), A([ex + 17, ey + 7])], 12, LINHA, 1)
        pts = catmull(A([[ex - 15, ey + 6], [ex, ey - 8], [ex + 15, ey + 6]]), False, 8)
        linha(c, list(pts), 6, CIANO, 1)
        linha(c, list(pts[: len(pts) // 2 + 1] + [0, -1]), 1.8, CIANO_CLARO, 0.9)
        halo(c, ex, ey - 2, 26, CIANO, 0.35)
    else:
        ry = 18 * (1 - 0.92 * p['blink']); rx = 21
        c.save(); c.translate(ex, ey); c.rotate(-0.1)
        c.new_path(); c.save(); c.scale(rx + 3.5, ry + 3.5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*hexc('#0a0618')); c.fill()
        c.save(); c.scale(rx, max(ry, 1.3)); c.new_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        g = cairo.LinearGradient(0, -ry, 0, ry)
        g.add_color_stop_rgb(0, *hexc('#d8ffff')); g.add_color_stop_rgb(0.35, *hexc('#46e6ff'))
        g.add_color_stop_rgb(1, *hexc('#2a6ee0'))
        c.set_source(g); c.fill_preserve(); c.clip()
        if p['blink'] < 0.7:
            c.save(); c.scale(4.2, ry * 0.82); c.new_path(); c.arc(0.4, 0, 1, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(*hexc('#10082a')); c.fill()
            brilho(c, -7, -ry * 0.45, 4.6, 4.0, 0, 0.98)
            brilho(c, 6, ry * 0.45, 2.4, 2.0, 0, 0.8)
        c.restore()
        # palpebra superior (olhar firme)
        c.save(); c.translate(ex, ey); c.rotate(-0.1)
        linha(c, [A([-rx - 2, -ry * 0.2 - 4]), A([0, -ry - 5]), A([rx + 3, -ry * 0.1 - 2])], 5.5, LINHA, 1)
        c.restore()
        halo(c, ex, ey, 30, CIANO, 0.22)
    # bochecha: marca de energia
    linha(c, list(H(A([[332, 168], [352, 164], [372, 168]]))), 3, ROXO, 0.8)
    feitos['cab'] = cab

    # ---------- braco de frente (perto)
    draw_braco(near, CORPO, 1.0)

    # estrelinhas de alegria
    if p['happy'] > 0.5:
        for q, (sx_, sy_, r) in enumerate(((120, 120, 11), (440, 250, 10), (380, 40, 8))):
            sy2 = sy_ + p['dy'] * 0.3
            e = A([[sx_, sy2 - r], [sx_ + r * 0.28, sy2 - r * 0.28], [sx_ + r, sy2], [sx_ + r * 0.28, sy2 + r * 0.28],
                   [sx_, sy2 + r], [sx_ - r * 0.28, sy2 + r * 0.28], [sx_ - r, sy2], [sx_ - r * 0.28, sy2 - r * 0.28]])
            path(c, e); c.set_source_rgba(*CIANO_CLARO, 0.95); c.fill_preserve()
            c.set_source_rgba(*CIANO, 1); c.set_line_width(2.5); c.stroke()
    return surf

# ----------------------------------------------------------------- reducao HD-2D
def surf_para_pil(surf):
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(S, S, 4)[..., [2, 1, 0, 3]].copy()
    return Image.fromarray(a, 'RGBa').convert('RGBA')

def pil_para_surf(im):
    im = im.convert('RGBA')
    a = np.array(im).astype(np.float32)
    a[..., :3] *= a[..., 3:4] / 255
    bgra = np.ascontiguousarray(a[..., [2, 1, 0, 3]].astype(np.uint8))
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height)

def caixa96(im512):
    pre = Image.fromarray(np.array(im512.convert('RGBA')), 'RGBA').convert('RGBa')
    return pre.resize((96, 96), Image.BOX).convert('RGBA')

def realce(arr):
    """Pequeno ganho de saturacao/contraste antes de quantizar (o BOX deixa a arte lavada)."""
    rgb = arr[..., :3].astype(np.float32) / 255
    m = rgb.mean(-1, keepdims=True)
    rgb = np.clip(m + (rgb - m) * 1.18, 0, 1)
    rgb = np.clip((rgb - 0.5) * 1.10 + 0.5, 0, 1)
    out = arr.copy(); out[..., :3] = (rgb * 255 + 0.5).astype(np.uint8)
    return out

FORCADAS = [(0x3b, 0xe4, 0xff), (0x1c, 0x9c, 0xe6), (0xf2, 0xee, 0xff), (0xe0, 0x44, 0x7c)]

def montar_paleta(quadros, n=20):
    px = []
    for a in quadros:
        m = a[..., 3] >= 128
        px.append(a[..., :3][m])
    px = np.concatenate(px)
    img = Image.fromarray(px.reshape(-1, 1, 3).astype(np.uint8), 'RGB')
    q = img.quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:n * 3]).reshape(-1, 3)
    return np.vstack([pal, np.array(FORCADAS)]).astype(np.int32)

COR_ESC = (0x12, 0x0a, 0x26)
COR_MED = (0x2a, 0x1e, 0x55)
COR_LUZ = (0x5a, 0x4c, 0xa8)

def pixelar(a, pal):
    """a: HxWx4 uint8 (96x96). Mapeia p/ paleta, limpa soltos, contorno 1px."""
    H, W = a.shape[:2]
    op = a[..., 3] >= 118
    rgb = a[..., :3].astype(np.int32)
    d = ((rgb[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(-1)
    idx = d.argmin(-1)
    idx[~op] = -1
    # limpeza de pixels soltos (opacos isolados e cores unicas)
    for _ in range(2):
        pad = np.pad(idx, 1, constant_values=-1)
        for y in range(H):
            for x in range(W):
                v = idx[y, x]
                if v < 0:
                    continue
                viz = [pad[y + 1 + dy, x + 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dx or dy)]
                n4 = [pad[y, x + 1], pad[y + 2, x + 1], pad[y + 1, x], pad[y + 1, x + 2]]
                if all(k < 0 for k in n4):
                    idx[y, x] = -1; continue
                ops = [k for k in viz if k >= 0]
                if ops and v not in ops:
                    vals, cnt = np.unique(ops, return_counts=True)
                    if cnt.max() >= 4:
                        idx[y, x] = vals[cnt.argmax()]
        # buracos transparentes de 1 px dentro da silhueta
        pad = np.pad(idx, 1, constant_values=-1)
        for y in range(H):
            for x in range(W):
                if idx[y, x] < 0:
                    n4 = [pad[y, x + 1], pad[y + 2, x + 1], pad[y + 1, x], pad[y + 1, x + 2]]
                    if all(k >= 0 for k in n4):
                        vals, cnt = np.unique(n4, return_counts=True)
                        idx[y, x] = vals[cnt.argmax()]
    out = np.zeros((H, W, 4), np.uint8)
    m = idx >= 0
    out[m, :3] = pal[idx[m]]
    out[m, 3] = 255
    # contorno externo: 1px, claro no lado da luz (cima/esquerda da silhueta), escuro no resto
    pad = np.pad(m, 1, constant_values=False)
    ESC = np.array(COR_ESC, np.uint8); LUZc = np.array(COR_LUZ, np.uint8)
    for y in range(H):
        for x in range(W):
            if m[y, x]:
                continue
            dn = pad[y + 2, x + 1]; up = pad[y, x + 1]; rt = pad[y + 1, x + 2]; lf = pad[y + 1, x]
            if not (dn or up or rt or lf):
                continue
            # vizinho opaco abaixo/direita => este pixel fica em cima/esquerda da forma => lado da luz
            if (dn or rt) and not (up or lf):
                out[y, x, :3] = LUZc
            else:
                out[y, x, :3] = ESC
            out[y, x, 3] = 255
    return out

# ----------------------------------------------------------------- base externa
def achar_base_custom(entrada, especie, skin, clipe, i, n):
    nome = f'{especie}_{skin}'
    pasta = os.path.join(entrada, nome)
    if os.path.isdir(pasta):
        fs = sorted(glob.glob(os.path.join(pasta, f'{clipe}_*.png')),
                    key=lambda f: int(re.findall(r'_(\d+)\.png$', f)[0]) if re.findall(r'_(\d+)\.png$', f) else 0)
        if fs:
            return Image.open(fs[min(len(fs) - 1, i * len(fs) // n)]).convert('RGBA'), True
    arq = os.path.join(entrada, nome + '.png')
    if os.path.isfile(arq):
        return Image.open(arq).convert('RGBA'), False
    return None, False

def base_custom_para_quadro(im, animado, p):
    if im.size != (S, S):
        im = im.resize((S, S), Image.LANCZOS)
    if animado:
        return im
    # imagem unica: respiracao / pulo por transformacao da imagem inteira (ancora nos pes)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(surf)
    c.translate(CHAO_X, CHAO + p['dy'])
    c.scale(p['sx'] * (1 + 0.006 * p['br']), p['sy'] * (1 + 0.018 * p['br']))
    c.translate(-CHAO_X, -CHAO)
    c.set_source_surface(pil_para_surf(im), 0, 0); c.paint()
    return surf_para_pil(surf)

# ----------------------------------------------------------------- principal
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--entrada', default=os.path.join(RAIZ, 'app/src/main/assets/mascotes/base_custom'))
    ap.add_argument('--especie', default='dragao')
    ap.add_argument('--skin', default='negro')
    ap.add_argument('--saida', default=os.path.join(AQUI, 'pagina/comparativo/op2'))
    ap.add_argument('--cores', type=int, default=20, help='cores da paleta (sem contar 3 de contorno)')
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)

    clipes = {'idle': [pose_idle(i, 8) for i in range(8)], 'feliz': [pose_feliz(i, 10) for i in range(10)]}
    reduz, bases, usou_custom = {}, {}, False
    for nome, poses in clipes.items():
        reduz[nome] = []
        for i, p in enumerate(poses):
            im, anim = achar_base_custom(a.entrada, a.especie, a.skin, nome, i, len(poses))
            if im is not None:
                usou_custom = True
                im512 = base_custom_para_quadro(im, anim, p)
            else:
                im512 = surf_para_pil(desenhar_dragao(p))
            if nome == 'idle' and i == 0:
                im512.save(os.path.join(a.saida, 'base_512.png'))
            reduz[nome].append(realce(np.array(caixa96(im512))))
    pal = montar_paleta([q for v in reduz.values() for q in v], a.cores - 4)
    meta = {'cel': 192, 'fps': 10, 'clipes': {}}
    for nome, qs in reduz.items():
        fr = []
        for q in qs:
            px = pixelar(q, pal)
            fr.append(Image.fromarray(px, 'RGBA').resize((192, 192), Image.NEAREST))
        tira = Image.new('RGBA', (192 * len(fr), 192), (0, 0, 0, 0))
        for k, f in enumerate(fr):
            tira.paste(f, (192 * k, 0))
        tira.save(os.path.join(a.saida, f'{nome}.png'))
        meta['clipes'][nome] = {'quadros': len(fr)}
    with open(os.path.join(a.saida, 'meta.json'), 'w') as f:
        json.dump(meta, f, ensure_ascii=False)
    print('ok', a.saida, 'base_custom' if usou_custom else 'procedural', 'paleta', len(pal) + 3)

if __name__ == '__main__':
    main()
