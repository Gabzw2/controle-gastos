#!/usr/bin/python3
"""Abordagem 1: Dragao Negro em pixel art 2D pura (sem 3D).

Sprite 64x64 por quadro, desenhado por camadas de formas com rotulo de material,
sombreado por material (5 tons, luz cima-esquerda, hue-shifting), contorno seletivo
indigo, limpeza de orfaos. Escala 3x NEAREST -> 192x192, pes em y=176.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

N = 64
SS = 4
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pagina", "comparativo", "op1")

# ---------------------------------------------------------------- paletas (5 tons)
def C(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

RAMPS = {
    # obsidiana: sombra roxo-azulada -> luz ciano
    "scale": [C("#0f0a26"), C("#1d1840"), C("#2f2d5e"), C("#4a5a94"), C("#5fb4d4")],
    "scale2": [C("#0e0926"), C("#1d1740"), C("#322d60"), C("#4f5a90"), C("#8aa6d4")],
    "wing": [C("#170b36"), C("#2a1550"), C("#432670"), C("#613d94"), C("#8a62b8")],
    "bone": [C("#140e30"), C("#2a2455"), C("#4d54a0"), C("#86a0d4"), C("#c4f4fa")],
    "plate": [C("#2b2859"), C("#4a4a82"), C("#7a7fae"), C("#b2bfd2"), C("#e6faff")],
    "horn": [C("#1a1238"), C("#33295e"), C("#5b568c"), C("#98a8c8"), C("#d4f6ff")],
    "belly": [C("#2a2456"), C("#4b4580"), C("#766ea6"), C("#a7a4c8"), C("#dcdcf2")],
    "mouth": [C("#2a0f3a"), C("#4a1a56"), C("#7a2a72"), C("#b04a8c"), C("#e07aa8")],
}
INDIGO = C("#0d0828")
INDIGO_LIT = C("#2a2468")
CYAN = C("#3ee8ff")
CYAN_D = C("#1b8ad0")
CYAN_L = C("#bff9ff")
PURP_G = C("#a05cff")
WHITE = C("#f4ffff")


# ---------------------------------------------------------------- primitivas
class Mask:
    def __init__(self):
        self.im = Image.new("L", (N * SS, N * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def P(self, x, y):
        return (x * SS, y * SS)

    def ell(self, cx, cy, rx, ry, rot=0.0):
        pts = []
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        for i in range(40):
            a = i / 40 * 2 * math.pi
            x, y = rx * math.cos(a), ry * math.sin(a)
            pts.append(self.P(cx + x * c - y * s, cy + x * s + y * c))
        self.d.polygon(pts, fill=255)
        return self

    def poly(self, pts):
        self.d.polygon([self.P(x, y) for x, y in pts], fill=255)
        return self

    def circ(self, x, y, r):
        self.d.ellipse([ (x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=255)

    def taper(self, pts, w0, w1, curve=True):
        """cadeia de circulos ao longo de uma curva catmull-rom, largura w0->w1."""
        path = spline(pts) if curve and len(pts) > 2 else lerp_path(pts)
        n = len(path)
        for i, (x, y) in enumerate(path):
            t = i / max(1, n - 1)
            w = w0 + (w1 - w0) * t
            self.circ(x, y, max(0.35, w / 2))
        return self

    def arr(self, thr=0.42):
        a = np.asarray(self.im, dtype=np.float32) / 255.0
        a = a.reshape(N, SS, N, SS).mean(axis=(1, 3))
        return a >= thr


def lerp_path(pts, step=0.25):
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(L):
            t = i / L
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    out.append(pts[-1])
    return out


def spline(pts, step=0.25):
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        L = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step))
        for k in range(L):
            t = k / L
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def sh(p, dx, dy):
    return (p[0] + dx, p[1] + dy)


def rot(p, o, a):
    c, s = math.cos(a), math.sin(a)
    x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x * c - y * s, o[1] + x * s + y * c)


# ---------------------------------------------------------------- compositor
class Canvas:
    def __init__(self):
        self.rgb = np.zeros((N, N, 3), np.int32)
        self.alpha = np.zeros((N, N), bool)
        self.pid = -np.ones((N, N), np.int32)   # camada dona do pixel
        self.mat = np.full((N, N), "", dtype=object)
        self.lvl = np.zeros((N, N), np.int32)
        self.parts = []  # (mask, mat, line)
        self.emis = []   # (x, y, color)

    def add(self, mask, mat, off=0, line=True, cap=3.2, rough=0.5, ramp=None):
        m = mask.arr() if isinstance(mask, Mask) else mask
        if not m.any():
            return
        ramp = ramp or RAMPS[mat]
        pid = len(self.parts)
        edt = ndi.distance_transform_edt(np.pad(m, 2))[2:-2, 2:-2]
        e = np.clip(np.minimum(edt, cap) - 0.5, 0, cap) / cap
        h = cap * np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1))
        h = ndi.gaussian_filter(h, 0.7) * rough
        gy, gx = np.gradient(h)
        nx, ny, nz = -gx, -gy, np.ones_like(h)
        ln = np.sqrt(nx * nx + ny * ny + nz * nz)
        L = np.array([-0.55, -0.62, 0.56])
        d = (nx * L[0] + ny * L[1] + nz * L[2]) / ln
        lv = np.digitize(d, [0.38, 0.52, 0.68, 0.86])
        lv = np.clip(lv + off, 0, 4)
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            self.rgb[y, x] = ramp[lv[y, x]]
            self.alpha[y, x] = True
            self.pid[y, x] = pid
            self.mat[y, x] = mat
            self.lvl[y, x] = lv[y, x]
        self.parts.append((m, mat, line, ramp))

    def emit(self, pts, color):
        for x, y in pts:
            if 0 <= x < N and 0 <= y < N:
                self.emis.append((int(x), int(y), color))

    # ------------------------------------------------ contorno seletivo
    def outline(self):
        a = self.alpha
        H, W = a.shape
        base = self.rgb.copy()
        # internos: pixels da camada da frente que tocam camada de tras
        for pid, (m, mat, line, ramp) in enumerate(self.parts):
            if not line:
                continue
            for y, x in zip(*np.nonzero(self.pid == pid)):
                lit_nb = shade_nb = False
                touch = False
                for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < W and 0 <= yy < H and a[yy, xx]:
                        q = self.pid[yy, xx]
                        if q != pid and q < pid:   # vizinho esta atras
                            touch = True
                            if dx < 0 or dy < 0:
                                lit_nb = True
                            else:
                                shade_nb = True
                if touch:
                    if lit_nb and not shade_nb:
                        col = mix(ramp[3], INDIGO_LIT, 0.35)   # lado iluminado: traço mais claro
                    else:
                        col = mix(ramp[0], INDIGO, 0.55)
                    base[y, x] = col
        self.rgb = base
        # externo: indigo escuro (mais claro no lado iluminado)
        out = np.zeros_like(a)
        col = {}
        for y in range(H):
            for x in range(W):
                if a[y, x]:
                    continue
                lit = False
                dark = False
                near = None
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < W and 0 <= yy < H and a[yy, xx]:
                        near = (yy, xx)
                        if dx > 0 or dy > 0:
                            lit = True     # corpo esta a direita/abaixo => borda sup-esq
                        else:
                            dark = True
                if near is not None:
                    out[y, x] = True
                    c = INDIGO_LIT if (lit and not dark) else INDIGO
                    rr = self.parts[self.pid[near]][3]
                    col[(y, x)] = mix(c, rr[0], 0.25)
        for (y, x), c in col.items():
            self.rgb[y, x] = c
        self.alpha = self.alpha | out
        self.is_outline = out

    def rim(self):
        """luz de recorte ciano na borda inferior-direita (hue-shift)."""
        a = self.alpha & ~self.is_outline
        H, W = a.shape
        for y in range(H):
            for x in range(W):
                if not a[y, x] or self.mat[y, x] not in ("scale", "scale2", "bone", "horn"):
                    continue
                r = (x + 1 < W and self.is_outline[y, x + 1]) or (y + 1 < H and self.is_outline[y + 1, x])
                if r and self.lvl[y, x] <= 2:
                    self.rgb[y, x] = mix(self.rgb[y, x], CYAN_D, 0.55)

    def cleanup(self):
        """remove orfaos: pixel de cor unica cercado por 3+ vizinhos iguais."""
        for _ in range(2):
            rgb = self.rgb.copy()
            al = self.alpha.copy()
            H, W = al.shape
            for y in range(H):
                for x in range(W):
                    nbs = []
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < W and 0 <= yy < H and self.alpha[yy, xx]:
                            nbs.append(tuple(self.rgb[yy, xx]))
                        else:
                            nbs.append(None)
                    if self.alpha[y, x]:
                        if all(n is None for n in nbs):
                            al[y, x] = False   # pixel solto
                            continue
                        me = tuple(self.rgb[y, x])
                        if me in nbs:
                            continue
                        cnt = {}
                        for n in nbs:
                            if n is not None:
                                cnt[n] = cnt.get(n, 0) + 1
                        best = max(cnt, key=cnt.get)
                        if cnt[best] >= 3 and (x, y) not in self.emis_set():
                            rgb[y, x] = best
                    else:
                        cnt = {}
                        for n in nbs:
                            if n is not None:
                                cnt[n] = cnt.get(n, 0) + 1
                        if cnt and max(cnt.values()) >= 3:
                            best = max(cnt, key=cnt.get)
                            rgb[y, x] = best
                            al[y, x] = True
            self.rgb, self.alpha = rgb, al

    def emis_set(self):
        return {(x, y) for x, y, _ in self.emis}

    def finish(self):
        for x, y, c in self.emis:
            self.rgb[y, x] = c
            self.alpha[y, x] = True
        out = np.zeros((N, N, 4), np.uint8)
        out[..., :3] = np.clip(self.rgb, 0, 255)
        out[..., 3] = np.where(self.alpha, 255, 0)
        out = np.roll(out, -1, axis=0)   # pes+contorno terminam na linha 58 (y=176 em 192)
        out[-1] = 0
        return out


def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


# ---------------------------------------------------------------- personagem
def wing_geom(sh_, rel_wrist, rel_tips, root, f, flip=1):
    """retorna pontos do braço da asa. f=ângulo de batida (rad), + = para cima."""
    ang = -f * flip
    wrist = rot((sh_[0] + rel_wrist[0], sh_[1] + rel_wrist[1]), sh_, ang)
    tips = []
    for rt in rel_tips:
        tp = (sh_[0] + rt[0], sh_[1] + rt[1])
        tp = rot(tp, sh_, ang * 1.25)       # dedos giram um pouco mais (curvatura)
        tips.append(tp)
    return wrist, tips


def draw_wing(cv, sh_, wrist, tips, root, mem_mat, off, bone_w=2.6, near=True):
    # membrana com bordas recortadas (scallops)
    pts = [sh_, wrist, tips[0]]
    for a, b in zip(tips[:-1], tips[1:]):
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        # puxa o ponto medio em direcao ao ombro/raiz -> recorte
        cx, cy = (sh_[0] + root[0]) / 2, (sh_[1] + root[1]) / 2
        mid = (mid[0] + (cx - mid[0]) * 0.28, mid[1] + (cy - mid[1]) * 0.28)
        pts += [mid, b]
    ra = tips[-1]
    mid = ((ra[0] + root[0]) / 2, (ra[1] + root[1]) / 2)
    cx, cy = (sh_[0] + root[0]) / 2, (sh_[1] + root[1]) / 2
    mid = (mid[0] + (cx - mid[0]) * 0.2, mid[1] + (cy - mid[1]) * 0.2)
    pts += [mid, root]
    m = Mask().poly(pts)
    cv.add(m, "wing", off=off, line=False, cap=4.5, rough=0.55)
    # ossos
    arm = Mask().taper([sh_, ((sh_[0] + wrist[0]) / 2, (sh_[1] + wrist[1]) / 2 + 1.0), wrist], bone_w + 0.6, bone_w - 0.8)
    cv.add(arm, "bone", off=off + 1, line=True, cap=2)
    for t in tips:
        fm = Mask().taper([wrist, t], 1.5, 0.7, curve=False)
        cv.add(fm, "bone", off=off + 1, line=False, cap=1.5)
    # garra do pulso
    d = (wrist[0] - sh_[0], wrist[1] - sh_[1])
    L = math.hypot(*d) or 1
    d = (d[0] / L, d[1] / L)
    claw = Mask().poly([(wrist[0] - 1.2, wrist[1] + 0.8), (wrist[0] + 1.2, wrist[1] + 0.8), (wrist[0] + d[0] * 4.2 - d[1] * 0.2, wrist[1] + d[1] * 4.2)])
    cv.add(claw, "horn", off=off + 1, line=False, cap=1.5)
    return wrist, tips


def build(p):
    """p: dict de parametros do quadro."""
    cv = Canvas()
    b = p.get("b", 0)              # respiração: peito/cabeça sobem b px
    J = p.get("j", 0)              # pulo (negativo = sobe)
    flap = p.get("flap", 0.0)
    jaw = p.get("jaw", 0)          # boca aberta (px)
    eye = p.get("eye", "open")     # open | blink | happy
    tail = p.get("tail", 0.0)      # balanço da ponta da cauda (px)
    arms = p.get("arms", 0)        # braços para cima (feliz)

    top = -b + J                   # deslocamento das partes superiores
    bot = J                        # partes inferiores

    # ---------- asas (atrás de tudo)
    wl_sh = (25, 33 + top)
    wl_wrist, wl_tips = wing_geom(wl_sh, (-16, -22), [(-23, -12), (-21, 2), (-12, 8)], (23, 43 + bot), flap, 1)
    draw_wing(cv, wl_sh, wl_wrist, wl_tips, (23, 43 + bot), "wing", 0)
    wr_sh = (35, 31 + top)
    wr_wrist, wr_tips = wing_geom(wr_sh, (18, -21), [(25, -11), (24, 3), (14, 9)], (36, 42 + bot), flap, -1)
    draw_wing(cv, wr_sh, wr_wrist, wr_tips, (36, 42 + bot), "wing", 0)

    # ---------- cauda
    t = tail
    tail_pts = [(19, 46 + bot), (14, 53 + bot), (8, 55 + bot), (4, 51 + bot), (3, 45 + bot + t * 0.4), (5.5, 40 + bot + t)]
    tm = Mask().taper(tail_pts[:-1], 8.5, 3.0)
    cv.add(tm, "scale", off=0, line=True, cap=3.6)
    tip = Mask().taper([tail_pts[-2], tail_pts[-1], (tail_pts[-1][0] + 1.5, tail_pts[-1][1] - 3.0)], 3.2, 0.8, curve=False)
    cv.add(tip, "horn", off=2, line=False, cap=1.4)
    for (x, y, dx, dy) in [(15, 49, -2.5, -2.5), (9.5, 51.5, -1.0, -3.2), (5.5, 48.5, -3.2, -1.2)]:
        sp = Mask().poly([(x - 1.2, y + bot - 0.5), (x + 1.2, y + bot + 0.8), (x + dx, y + bot + dy)])
        cv.add(sp, "horn", off=0, line=False, cap=1.2)

    # ---------- perna traseira distante
    far = Mask().taper([(31, 47 + bot), (35, 51 + bot), (33, 55 + bot)], 7, 4.5)
    far.poly([(31, 55.5 + bot), (40, 55.5 + bot), (41, 58.8 + bot), (31, 58.8 + bot)])
    cv.add(far, "scale2", off=-1, line=True, cap=2.6)
    for k in range(3):
        cx = 39 + k * 0.9
        cl = Mask().poly([(cx - 0.8, 57 + bot), (cx + 0.8, 57 + bot), (cx + 1.4, 58.6 + bot)])
        cv.add(cl, "horn", off=0, line=False, cap=1.2)

    # ---------- braço distante
    farm = Mask().taper([(36, 37 + top), (41, 43 + top), (43, 49 + top - arms * 5)], 5.5, 4.5)
    cv.add(farm, "scale2", off=-1, line=True, cap=2.4)
    fh = Mask().ell(43.5, 50.5 + top - arms * 5, 2.8, 2.4)
    cv.add(fh, "scale2", off=-1, line=True, cap=2.2)

    # ---------- tronco (quadril + peito)
    torso = Mask().ell(25.5, 47, 8.5, 8.5, 0)
    torso.ell(31.5, 39, 9.5, 10.5, -8)
    cv.add(torso, "scale", off=0, line=True, cap=5.5, rough=0.55)
    bel = Mask().ell(34.5, 40, 5.4, 9.5, -4)
    cv.add(bel, "belly", off=0, line=True, cap=3.5)
    for i in range(5):
        y = 33.2 + i * 3.6 + top * (1 - i / 5.0)
        pl = Mask().ell(35.0 - i * 0.2, y + 1.4, 4.9, 2.1, -2)
        cv.add(pl, "plate", off=0, line=True, cap=2.0)
    cv.emit([(35, int(34 + top * 0.8))], PURP_G)
    cv.emit([(35, int(35 + top * 0.8))], CYAN)

    # ---------- pescoço
    neck = Mask().taper([(32, 34 + top), (36, 29 + top), (39, 25 + top)], 10.5, 9.5)
    cv.add(neck, "scale", off=1, line=True, cap=4.2)

    # ---------- perna traseira próxima (digitigrada)
    ly = bot
    thigh = Mask().taper([(21.5, 44 + ly), (26, 49.5 + ly), (29.5, 52 + ly)], 11, 7.5)
    cv.add(thigh, "scale", off=1, line=True, cap=4.2)
    shin = Mask().taper([(29.5, 52 + ly), (26, 54.5 + ly), (25, 57 + ly)], 6, 4.4)
    cv.add(shin, "scale", off=1, line=True, cap=2.6)
    foot = Mask().poly([(21, 55.5 + ly), (28.5, 54.8 + ly), (33.5, 56.5 + ly), (34, 58.8 + ly), (21, 58.8 + ly)])
    cv.add(foot, "scale", off=1, line=True, cap=2.6)
    for k in range(3):
        cx = 31.6 + k * 1.5
        cl = Mask().poly([(cx - 1.0, 57 + ly), (cx + 1.0, 57 + ly), (cx + 1.5, 58.6 + ly)])
        cv.add(cl, "horn", off=1, line=False, cap=1.2)
    # espinhos dorsais
    for (x, y, dx, dy) in [(23, 35, -3.4, -2.2), (21, 40, -3.6, -1.4), (18.5, 45.5, -3.6, -0.6)]:
        yy = y + top * (0.6 if y < 38 else 0.2)
        sp = Mask().poly([(x + 1.0, yy - 1.5), (x + 1.8, yy + 1.6), (x + dx, yy + dy)])
        cv.add(sp, "horn", off=0, line=False, cap=1.2)

    # ---------- braço próximo (em guarda)
    a = arms
    sx, sy = 38.5, 36 + top
    ex, ey = 42, 43.5 + top - a * 5
    hx, hy = (46.5, 38 + top - a * 10) if a else (46.5, 38 + top)
    uarm = Mask().taper([(sx, sy), (sx + 2, (sy + ey) / 2 + 0.5), (ex, ey)], 7, 6)
    cv.add(uarm, "scale", off=1, line=True, cap=3.2)
    farm2 = Mask().taper([(ex, ey), ((ex + hx) / 2, (ey + hy) / 2 + 1.0), (hx - 0.5, hy)], 5.8, 5.4)
    cv.add(farm2, "scale", off=1, line=True, cap=2.8)
    fist = Mask().ell(hx + 1.2, hy, 3.8, 3.5)
    cv.add(fist, "scale", off=1, line=True, cap=2.8)
    for k in range(3):
        cl = Mask().poly([(hx + 3.6, hy - 2.4 + k * 2.2), (hx + 3.6, hy - 0.8 + k * 2.2), (hx + 6.6, hy - 1.0 + k * 2.2 + 0.9)])
        cv.add(cl, "horn", off=1, line=False, cap=1.2)
    # ombreira
    sp = Mask().poly([(35.5, 33.3 + top), (40, 32.5 + top), (43.5, 29 + top), (42.5, 34.5 + top), (39.5, 38 + top), (36, 38 + top)])
    cv.add(sp, "plate", off=0, line=True, cap=2)

    # ---------- cabeça
    hx0, hy0 = 39.5, 21.0 + top
    h1 = Mask().taper([(37, hy0 - 4), (32, hy0 - 9), (26, hy0 - 11), (21.5, hy0 - 8)], 5.2, 1.0)
    cv.add(h1, "horn", off=0, line=True, cap=2.4)
    ht = Mask().taper([(26, hy0 - 11), (21.5, hy0 - 8), (19.5, hy0 - 4.8)], 2.0, 0.5, curve=False)
    cv.add(ht, "horn", off=2, line=False, cap=1)
    h2 = Mask().taper([(41.5, hy0 - 5), (39.5, hy0 - 10), (35.5, hy0 - 13.5), (31, hy0 - 14)], 4.2, 0.9)
    cv.add(h2, "horn", off=1, line=True, cap=2.0)
    fin = Mask().poly([(35, hy0 - 1.5), (29, hy0 - 3), (31.5, hy0 + 0.5), (28.5, hy0 + 3.5), (35.5, hy0 + 5)])
    cv.add(fin, "wing", off=1, line=True, cap=2)
    if jaw:
        mo = Mask().ell(49.5, hy0 + 8.0 + jaw * 0.6, 5.6, 2.2 + jaw * 0.6)
        cv.add(mo, "mouth", off=0, line=False, cap=2)
    jw = Mask().ell(48.5, hy0 + 8.4 + jaw * 1.6, 6.0, 2.6, 4)
    cv.add(jw, "scale2", off=0, line=True, cap=2.2)
    sk = Mask().ell(hx0, hy0, 8.8, 8.0, 0)
    cv.add(sk, "scale", off=1, line=True, cap=4.6, rough=0.55)
    sn = Mask().ell(49.5, hy0 + 2.6, 7.2, 4.7, 4)
    cv.add(sn, "scale", off=1, line=True, cap=3.4, rough=0.55)
    brow = Mask().taper([(41.5, hy0 - 4.8), (46, hy0 - 4.6), (51, hy0 - 1.6)], 2.4, 1.8, curve=False)
    cv.add(brow, "scale2", off=1, line=True, cap=1.4)
    cv.emit([(55, int(hy0 + 1)), (55, int(hy0 + 2))], mix(RAMPS["scale"][0], INDIGO, .6))
    if jaw:
        cv.emit([(47, int(hy0 + 7.0)), (52, int(hy0 + 7.0))], WHITE)
    ex0, ey0 = 44, int(hy0 - 2)
    if eye == "open":
        rows = [
            [None, CYAN, INDIGO, CYAN_D],
            [CYAN_L, CYAN, INDIGO, CYAN],
            [CYAN, CYAN, INDIGO, CYAN],
            [None, CYAN_D, INDIGO, None],
        ]
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c:
                    cv.emis.append((ex0 + i, ey0 + j, c))
    elif eye == "blink":
        cv.emit([(ex0, ey0 + 2), (ex0 + 1, ey0 + 2), (ex0 + 2, ey0 + 2), (ex0 + 3, ey0 + 2)], INDIGO)
        cv.emit([(ex0, ey0 + 3), (ex0 + 3, ey0 + 3)], CYAN_D)
    else:
        cv.emit([(ex0, ey0 + 3), (ex0 + 1, ey0 + 2), (ex0 + 2, ey0 + 2), (ex0 + 3, ey0 + 3)], INDIGO)
        cv.emit([(ex0 + 1, ey0 + 3), (ex0 + 2, ey0 + 3)], CYAN)
    # rachaduras de energia
    cv.emit([(26, 40 + bot), (27, 41 + bot), (27, 42 + bot), (28, 43 + bot)], PURP_G)
    cv.emit([(24, 50 + bot), (25, 51 + bot)], CYAN_D)
    cv.emit([(12, 54 + bot), (13, 54 + bot)], CYAN_D)

    cv.outline()
    cv.rim()
    cv.cleanup()
    return cv.finish()


# ---------------------------------------------------------------- animações
def clip_idle():
    fr = []
    seq_b = [0, 0, 0, 1, 1, 1, 1, 0]
    seq_flap = [0.0, 0.0, 0.05, 0.1, 0.1, 0.05, 0.0, 0.0]
    seq_eye = ["open"] * 8
    seq_eye[6] = "blink"
    seq_tail = [0, 0, 1, 1, 1, 0, 0, 0]
    for i in range(8):
        fr.append(dict(b=seq_b[i], flap=seq_flap[i], eye=seq_eye[i], tail=seq_tail[i]))
    return fr


def clip_feliz():
    js = [0, 0, -1, -2, -3, -3, -2, -1, 0, 0]
    flaps = [0.0, -0.1, -0.12, 0.12, 0.2, 0.1, -0.05, -0.12, -0.05, 0.0]
    eyes = ["open", "happy", "happy", "happy", "happy", "happy", "happy", "happy", "happy", "open"]
    jaw = [0, 1, 2, 2, 2, 2, 2, 1, 1, 0]
    arms = [0, 0, 1, 1, 1, 1, 1, 0, 0, 0]
    bs = [0, 1, 0, 0, 0, 0, 0, 0, 1, 0]
    tail = [0, 0, 1, 2, 2, 1, 0, 0, 0, 0]
    return [dict(j=js[i], flap=flaps[i], eye=eyes[i], jaw=jaw[i], arms=arms[i], b=bs[i], tail=tail[i]) for i in range(10)]


def strip(frames):
    w = len(frames)
    im = Image.new("RGBA", (192 * w, 192), (0, 0, 0, 0))
    for i, p in enumerate(frames):
        a = build(p)
        sp = Image.fromarray(a, "RGBA").resize((192, 192), Image.NEAREST)
        im.paste(sp, (192 * i, 0))
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    idle, feliz = clip_idle(), clip_feliz()
    strip(idle).save(os.path.join(OUT, "idle.png"))
    strip(feliz).save(os.path.join(OUT, "feliz.png"))
    with open(os.path.join(OUT, "meta.json"), "w") as f:
        json.dump({"cel": 192, "fps": 10, "clipes": {"idle": {"quadros": len(idle)}, "feliz": {"quadros": len(feliz)}}}, f)
    # folha de depuração (não faz parte do contrato)
    a = build(idle[0])
    Image.fromarray(a, "RGBA").resize((512, 512), Image.NEAREST).save("/tmp/op1_dbg.png")
    print("ok", OUT)


if __name__ == "__main__":
    main()
