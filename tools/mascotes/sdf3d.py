"""Motor de modelagem por SDF ("massinha"/vinil) para os mascotes 3D.

- Primitivas com distância assinada + cor + suavidade, união/subtração suaves.
- Corpo inteiro = UMA malha orgânica (marching cubes + decimação + normais pela SDF).
- Acessórios = peças separadas com material PBR próprio; olhos = peças "olho_e"/"olho_d".
- Exporta .glb (Y para cima, frente +Z, pés em y=0, altura 1.0) e renderiza prévias bonitas
  (PNG/GIF) por software com numpy. Veja GUIA_SDF.md.
"""
from __future__ import annotations

import json
import math
import multiprocessing as mp
import struct
import time

import numpy as np

# =====================================================================
# Cores
# =====================================================================


def hexc(c):
    """'#RRGGBB' / tupla 0-255 / tupla 0-1 -> np.array float32 (3,) em sRGB 0-1."""
    if isinstance(c, str):
        s = c.lstrip("#")
        return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0
    a = np.array(c[:3], np.float32)
    return a / 255.0 if a.max() > 1.0 else a


def mix(a, b, t):
    return hexc(a) * (1 - t) + hexc(b) * t


def vgrad(y0, c0, y1, c1, axis=1):
    """Cor em gradiente ao longo de um eixo (default Y): c0 em y0, c1 em y1."""
    c0, c1 = hexc(c0), hexc(c1)

    def f(p):
        t = np.clip((p[:, axis] - y0) / (y1 - y0), 0, 1)[:, None]
        t = t * t * (3 - 2 * t)
        return c0 * (1 - t) + c1 * t
    return f


def _srgb_to_lin(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


# =====================================================================
# SDF: base e operadores
# =====================================================================


def _rotmat(rot):
    """Euler em graus (X, depois Y, depois Z) -> matriz 3x3 (local->mundo)."""
    rx, ry, rz = [math.radians(a) for a in rot]
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return (Rz @ Ry @ Rx).astype(np.float32)


def _smin(a, b, k):
    if k <= 1e-9:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def _smax(a, b, k):
    return -_smin(-a, -b, k)


class Shape:
    soft = 0.03

    def ev(self, p, col=True):  # -> (d, c|None)
        raise NotImplementedError

    def bounds(self):
        raise NotImplementedError

    # açúcar sintático
    def __or__(self, o):
        return union(self, o)

    def __sub__(self, o):
        return subtract(self, o)

    def __and__(self, o):
        return intersect(self, o)

    def union(self, *o, k=None, kc=None):
        return union(self, *o, k=k, kc=kc)

    def sub(self, o, k=0.02, inside=None, kc=None):
        return subtract(self, o, k=k, inside=inside)

    def offset(self, t):
        return Offset(self, t)

    def shell(self, t):
        return Shell(self, t)

    def move(self, x=0, y=0, z=0):
        return Xform(self, (x, y, z))

    def rotate(self, rx=0, ry=0, rz=0, pivot=(0, 0, 0)):
        return Xform(self, (0, 0, 0), (rx, ry, rz), pivot=pivot)

    def tint(self, region, color, soft=0.01, amount=1.0):
        return Tint(self, region, color, soft, amount)

    def recolor(self, fn):
        return Recolor(self, fn)

    def mirror_x(self, k=0.0):
        return MirrorX(self, k)

    def with_color(self, color):
        return Recolor(self, lambda p, c: _const(color, len(p)))


def _const(color, n):
    return np.broadcast_to(hexc(color), (n, 3)).copy()


class Prim(Shape):
    def __init__(self, color="#cccccc", soft=0.03, center=(0, 0, 0), rot=(0, 0, 0)):
        self.color = color
        self.soft = soft
        self.c = np.array(center, np.float32)
        self.R = _rotmat(rot) if any(rot) else None

    def _q(self, p):
        q = p - self.c
        return q @ self.R if self.R is not None else q  # (R^T applied: p_local = R^T q)

    def _color(self, p):
        if callable(self.color):
            return self.color(p).astype(np.float32)
        return _const(self.color, len(p))

    def _ext(self, half):
        half = np.asarray(half, np.float32)
        if self.R is None:
            e = half
        else:
            e = np.abs(self.R) @ half
        return self.c - e, self.c + e


class Sphere(Prim):
    def __init__(self, c, r, color, soft=0.03):
        super().__init__(color, soft, c)
        self.r = r

    def ev(self, p, col=True):
        d = np.linalg.norm(p - self.c, axis=1) - self.r
        return d, (self._color(p) if col else None)

    def bounds(self):
        return self._ext([self.r] * 3)


class Ellipsoid(Prim):
    def __init__(self, c, radii, color, soft=0.03, rot=(0, 0, 0)):
        super().__init__(color, soft, c, rot)
        self.r = np.array(radii, np.float32)

    def ev(self, p, col=True):
        q = self._q(p)
        k0 = np.linalg.norm(q / self.r, axis=1)
        k1 = np.linalg.norm(q / (self.r * self.r), axis=1)
        d = k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)
        return d, (self._color(p) if col else None)

    def bounds(self):
        return self._ext(self.r)


class RoundCone(Prim):
    """Cone arredondado entre a e b (raio r1 em a, r2 em b). r1==r2 => cápsula."""

    def __init__(self, a, b, r1, r2, color, soft=0.03):
        super().__init__(color, soft)
        self.a, self.b = np.array(a, np.float32), np.array(b, np.float32)
        self.r1, self.r2 = float(r1), float(r2)

    def ev(self, p, col=True):
        a, b, r1, r2 = self.a, self.b, self.r1, self.r2
        ba = b - a
        l2 = float(ba @ ba)
        rr = r1 - r2
        a2 = l2 - rr * rr
        il2 = 1.0 / l2
        pa = p - a
        y = pa @ ba
        z = y - l2
        w = pa * l2 - np.outer(y, ba)
        x2 = np.einsum("ij,ij->i", w, w)
        y2 = y * y * l2
        z2 = z * z * l2
        k = np.sign(rr) * rr * rr * x2
        c1 = np.sign(z) * a2 * z2 > k
        c2 = (np.sign(y) * a2 * y2 < k) & ~c1
        d = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
        d = np.where(c1, np.sqrt(x2 + z2) * il2 - r2, d)
        d = np.where(c2, np.sqrt(x2 + y2) * il2 - r1, d)
        return d, (self._color(p) if col else None)

    def bounds(self):
        lo = np.minimum(self.a - self.r1, self.b - self.r2)
        hi = np.maximum(self.a + self.r1, self.b + self.r2)
        return lo, hi


class RoundBox(Prim):
    def __init__(self, c, size, radius, color, soft=0.03, rot=(0, 0, 0)):
        super().__init__(color, soft, c, rot)
        self.h = np.array(size, np.float32) / 2
        self.rad = float(min(radius, *self.h))

    def ev(self, p, col=True):
        q = np.abs(self._q(p)) - (self.h - self.rad)
        d = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - self.rad
        return d, (self._color(p) if col else None)

    def bounds(self):
        return self._ext(self.h)


class Torus(Prim):
    """Toro com eixo em Y local (deitado em XZ); gire com rot."""

    def __init__(self, c, R, r, color, soft=0.02, rot=(0, 0, 0)):
        super().__init__(color, soft, c, rot)
        self.Rr, self.r = R, r

    def ev(self, p, col=True):
        q = self._q(p)
        t = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2) - self.Rr
        d = np.sqrt(t * t + q[:, 1] ** 2) - self.r
        return d, (self._color(p) if col else None)

    def bounds(self):
        e = self.Rr + self.r
        return self._ext([e, self.r, e])


class RoundCylinder(Prim):
    """Cilindro arredondado com eixo Y local: raio r, altura h, arredondamento rr."""

    def __init__(self, c, r, h, rr, color, soft=0.02, rot=(0, 0, 0)):
        super().__init__(color, soft, c, rot)
        self.r, self.h, self.rr = r, h, min(rr, r, h / 2)

    def ev(self, p, col=True):
        q = self._q(p)
        dx = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2) - (self.r - self.rr)
        dy = np.abs(q[:, 1]) - (self.h / 2 - self.rr)
        d = np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2) + np.minimum(np.maximum(dx, dy), 0) - self.rr
        return d, (self._color(p) if col else None)

    def bounds(self):
        return self._ext([self.r, self.h / 2, self.r])


class HalfSpace(Prim):
    """Tudo onde dot(p - ponto, n) < 0 é interior. Bounds enormes: use só em intersect/subtract."""

    def __init__(self, normal, point=(0, 0, 0), color="#ffffff"):
        super().__init__(color, 0.0)
        n = np.array(normal, np.float32)
        self.n = n / np.linalg.norm(n)
        self.pt = np.array(point, np.float32)

    def ev(self, p, col=True):
        return (p - self.pt) @ self.n, (self._color(p) if col else None)

    def bounds(self):
        return np.full(3, -1e3, np.float32), np.full(3, 1e3, np.float32)


class Union(Shape):
    def __init__(self, a, b, k, kc):
        self.a, self.b, self.k = a, b, k
        self.kc = kc if kc is not None else max(k * 1.2, 0.004)
        self.soft = max(a.soft, b.soft)

    def ev(self, p, col=True):
        da, ca = self.a.ev(p, col)
        db, cb = self.b.ev(p, col)
        d = _smin(da, db, self.k)
        c = None
        if col:
            h = np.clip(0.5 + 0.5 * (db - da) / self.kc, 0, 1)[:, None]
            c = cb * (1 - h) + ca * h
        return d, c

    def bounds(self):
        la, ha = self.a.bounds()
        lb, hb = self.b.bounds()
        return np.minimum(la, lb) - self.k * 0.25, np.maximum(ha, hb) + self.k * 0.25


class Subtract(Shape):
    def __init__(self, a, b, k, inside):
        self.a, self.b, self.k, self.inside = a, b, k, inside
        self.soft = k

    def ev(self, p, col=True):
        da, ca = self.a.ev(p, col)
        db, _ = self.b.ev(p, False)
        d = _smax(da, -db, self.k)
        c = None
        if col:
            c = ca
            if self.inside is not None:
                # perto da superfície do corte, mostra a cor interna
                m = np.clip(0.5 - (da + db) / max(self.k * 2, 1e-4) * 0.0 - (np.abs(d) - 0.0) * 0, 0, 1)
                m = np.clip(1.0 - np.abs(db) / max(self.k * 1.5, 1e-3), 0, 1)[:, None] * (da < self.k * 2)[:, None]
                c = ca * (1 - m) + hexc(self.inside) * m
        return d, c

    def bounds(self):
        return self.a.bounds()


class Intersect(Shape):
    def __init__(self, a, b, k=0.0):
        self.a, self.b, self.k = a, b, k
        self.soft = k

    def ev(self, p, col=True):
        da, ca = self.a.ev(p, col)
        db, _ = self.b.ev(p, False)
        return _smax(da, db, self.k), ca

    def bounds(self):
        la, ha = self.a.bounds()
        lb, hb = self.b.bounds()
        return np.maximum(la, lb), np.minimum(ha, hb)


class Offset(Shape):
    def __init__(self, a, t):
        self.a, self.t = a, t
        self.soft = a.soft

    def ev(self, p, col=True):
        d, c = self.a.ev(p, col)
        return d - self.t, c

    def bounds(self):
        lo, hi = self.a.bounds()
        return lo - max(self.t, 0), hi + max(self.t, 0)


class Shell(Shape):
    def __init__(self, a, t):
        self.a, self.t = a, t
        self.soft = a.soft

    def ev(self, p, col=True):
        d, c = self.a.ev(p, col)
        return np.abs(d) - self.t, c

    def bounds(self):
        lo, hi = self.a.bounds()
        return lo - self.t, hi + self.t


class Xform(Shape):
    def __init__(self, a, t=(0, 0, 0), rot=(0, 0, 0), pivot=(0, 0, 0), scale=1.0):
        self.a, self.soft = a, a.soft
        self.t = np.array(t, np.float32)
        self.piv = np.array(pivot, np.float32)
        self.R = _rotmat(rot)
        self.s = float(scale)

    def _inv(self, p):
        q = (p - self.t - self.piv) @ self.R / self.s  # R^T aplicado
        return q + self.piv

    def ev(self, p, col=True):
        d, c = self.a.ev(self._inv(p), col)
        return d * self.s, c

    def bounds(self):
        lo, hi = self.a.bounds()
        corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], np.float32)
        w = ((corners - self.piv) * self.s) @ self.R.T + self.piv + self.t
        return w.min(0), w.max(0)


class MirrorX(Shape):
    def __init__(self, a, k=0.0):
        self.a, self.k, self.soft = a, k, a.soft

    def ev(self, p, col=True):
        d1, c1 = self.a.ev(p, col)
        q = p.copy()
        q[:, 0] = -q[:, 0]
        d2, c2 = self.a.ev(q, col)
        d = _smin(d1, d2, self.k)
        c = None
        if col:
            c = np.where((d1 <= d2)[:, None], c1, c2)
        return d, c

    def bounds(self):
        lo, hi = self.a.bounds()
        return np.array([-hi[0], lo[1], lo[2]], np.float32).clip(max=None) if False else (
            np.array([min(lo[0], -hi[0]), lo[1], lo[2]], np.float32), np.array([max(hi[0], -lo[0]), hi[1], hi[2]], np.float32))


class Tint(Shape):
    """Pinta a cor onde a região (qualquer Shape, só a distância importa) cobre a superfície."""

    def __init__(self, a, region, color, soft, amount):
        self.a, self.region, self.color, self.sf, self.amount = a, region, color, max(soft, 1e-4), amount
        self.soft = a.soft

    def ev(self, p, col=True):
        d, c = self.a.ev(p, col)
        if col:
            dr, _ = self.region.ev(p, False)
            m = np.clip(0.5 - dr / (2 * self.sf), 0, 1)
            m = (m * m * (3 - 2 * m) * self.amount)[:, None]
            tc = self.color(p) if callable(self.color) else hexc(self.color)
            c = c * (1 - m) + tc * m
        return d, c

    def bounds(self):
        return self.a.bounds()


class Recolor(Shape):
    def __init__(self, a, fn):
        self.a, self.fn, self.soft = a, fn, a.soft

    def ev(self, p, col=True):
        d, c = self.a.ev(p, col)
        if col:
            c = self.fn(p, c).astype(np.float32)
        return d, c

    def bounds(self):
        return self.a.bounds()


class Warp(Shape):
    """Deforma o espaço: fn(p)->p' (ex.: curvar, afunilar). pad = folga nos bounds."""

    def __init__(self, a, fn, pad=0.05):
        self.a, self.fn, self.pad, self.soft = a, fn, pad, a.soft

    def ev(self, p, col=True):
        return self.a.ev(self.fn(p.copy()), col)

    def bounds(self):
        lo, hi = self.a.bounds()
        return lo - self.pad, hi + self.pad


# --- construtores públicos ---

def sphere(c, r, color="#ffffff", soft=0.03):
    return Sphere(c, r, color, soft)


def ellipsoid(c, radii, color="#ffffff", soft=0.03, rot=(0, 0, 0)):
    return Ellipsoid(c, radii, color, soft, rot)


def capsule(a, b, r, color="#ffffff", soft=0.03, r2=None):
    return RoundCone(a, b, r, r if r2 is None else r2, color, soft)


rounded_cone = lambda a, b, r1, r2, color="#ffffff", soft=0.03: RoundCone(a, b, r1, r2, color, soft)  # noqa: E731


def rounded_box(c, size, radius=0.02, color="#ffffff", soft=0.02, rot=(0, 0, 0)):
    return RoundBox(c, size, radius, color, soft, rot)


def torus(c, R, r, color="#ffffff", soft=0.02, rot=(0, 0, 0)):
    return Torus(c, R, r, color, soft, rot)


def rounded_cylinder(c, r, h, rr=0.01, color="#ffffff", soft=0.02, rot=(0, 0, 0)):
    return RoundCylinder(c, r, h, rr, color, soft, rot)


def half_space(normal, point=(0, 0, 0)):
    return HalfSpace(normal, point)


def tube(points, radii, color="#ffffff", soft=0.02):
    """Polilinha grossa (rabo, cauda, cordas): raio interpolado ponto a ponto."""
    if np.isscalar(radii):
        radii = [radii] * len(points)
    s = None
    for i in range(len(points) - 1):
        seg = RoundCone(points[i], points[i + 1], radii[i], radii[i + 1], color, soft)
        s = seg if s is None else Union(s, seg, 0.0, 0.01)
    return s


def curve_tube(p0, p1, p2, r0, r1, color="#ffffff", soft=0.02, n=8):
    """Tubo ao longo de uma bézier quadrática suave."""
    t = np.linspace(0, 1, n)[:, None]
    P = (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)
    R = np.linspace(r0, r1, n)
    return tube(P, R, color, soft)


def union(*shapes, k=None, kc=None):
    shapes = [s for s in shapes if s is not None]
    out = shapes[0]
    for s in shapes[1:]:
        kk = min(out.soft, s.soft) if k is None else k
        out = Union(out, s, kk, kc)
    return out


def subtract(a, b, k=0.02, inside=None):
    return Subtract(a, b, k, inside)


def intersect(a, b, k=0.0):
    return Intersect(a, b, k)


# =====================================================================
# Malha: marching cubes + decimação
# =====================================================================

def _eval_grid(shape, lo, n, voxel, col=False):
    xs = lo[0] + np.arange(n[0], dtype=np.float32) * voxel
    ys = lo[1] + np.arange(n[1], dtype=np.float32) * voxel
    zs = lo[2] + np.arange(n[2], dtype=np.float32) * voxel
    vol = np.empty(n, np.float32)
    YY, ZZ = np.meshgrid(ys, zs, indexing="ij")
    step = max(1, 400000 // (n[1] * n[2]))
    for i in range(0, n[0], step):
        xi = xs[i:i + step]
        P = np.empty((len(xi), n[1], n[2], 3), np.float32)
        P[..., 0] = xi[:, None, None]
        P[..., 1] = YY
        P[..., 2] = ZZ
        d, _ = shape.ev(P.reshape(-1, 3), False)
        vol[i:i + step] = d.reshape(len(xi), n[1], n[2])
    return vol


def _grad(shape, p, eps):
    g = np.empty_like(p)
    for a in range(3):
        o = np.zeros(3, np.float32)
        o[a] = eps
        dp, _ = shape.ev(p + o, False)
        dm, _ = shape.ev(p - o, False)
        g[:, a] = dp - dm
    return g / (2 * eps)


def mesh_shape(shape, res=128, voxel=None, tris=10000, bounds=None, pad_vox=3, project=True, normal_eps=None, agg=4):
    """Retorna dict(v, n, c, f) em coordenadas do modelo. c em sRGB 0-1."""
    from skimage import measure
    import fast_simplification

    lo, hi = bounds if bounds is not None else shape.bounds()
    lo, hi = np.array(lo, np.float32), np.array(hi, np.float32)
    ext = float((hi - lo).max())
    voxel = voxel or ext / res
    lo = lo - voxel * pad_vox
    hi = hi + voxel * pad_vox
    n = tuple(int(math.ceil((hi[i] - lo[i]) / voxel)) + 1 for i in range(3))
    vol = _eval_grid(shape, lo, n, voxel)
    v, f, _, _ = measure.marching_cubes(vol, 0.0, spacing=(voxel, voxel, voxel))
    v = (v + lo).astype(np.float32)
    f = f.astype(np.int64)
    # orientação: normais de face devem concordar com o gradiente
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    cen = v[f].mean(axis=1)
    sample = np.random.RandomState(0).choice(len(f), min(len(f), 2000), replace=False)
    g = _grad(shape, cen[sample], voxel * 0.7)
    if float(np.einsum("ij,ij->i", fn[sample], g).sum()) < 0:
        f = f[:, ::-1]
    if tris and len(f) > tris:
        v64, f64 = fast_simplification.simplify(v.astype(np.float64), f.astype(np.int64), target_reduction=1.0 - tris / len(f), agg=agg)
        v, f = v64.astype(np.float32), f64.astype(np.int64)
    eps = normal_eps or voxel * 0.8
    if project:
        for _ in range(2):
            d, _ = shape.ev(v, False)
            g = _grad(shape, v, eps)
            gl = np.maximum(np.einsum("ij,ij->i", g, g), 1e-8)
            step = (d / gl)[:, None] * g
            v = v - np.clip(step, -voxel, voxel)
    g = _grad(shape, v, eps)
    nrm = g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-8)
    _, c = shape.ev(v, True)
    # remove triângulos degenerados
    a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    keep = np.linalg.norm(a, axis=1) > 1e-10
    f = f[keep]
    return dict(v=v.astype(np.float32), n=nrm.astype(np.float32), c=np.clip(c, 0, 1).astype(np.float32), f=f.astype(np.int32))


# =====================================================================
# Cena / peças / materiais
# =====================================================================

def material(base=(1, 1, 1), alpha=1.0, metallic=0.0, roughness=0.5, emissive=None):
    return dict(base=tuple(hexc(base)), alpha=alpha, metallic=metallic, roughness=roughness, emissive=emissive)


M_VINIL = material(roughness=0.42)
M_TECIDO = material(roughness=0.92)
M_COURO = material(roughness=0.6)
M_OURO = material(metallic=1.0, roughness=0.28)
M_PRATA = material(metallic=1.0, roughness=0.32)
M_VIDRO = material(alpha=0.32, roughness=0.05)
M_PLASTICO = material(roughness=0.3)
M_BRILHO = material(roughness=0.08)


class Part:
    def __init__(self, name, v, n, c, f, mat, pivot=None):
        self.name, self.v, self.n, self.c, self.f, self.mat = name, v, n, c, f, mat
        self.pivot = np.zeros(3, np.float32) if pivot is None else np.array(pivot, np.float32)


class Scene:
    def __init__(self, parts, name="mascote"):
        self.parts, self.name = parts, name

    def triangles(self):
        return int(sum(len(p.f) for p in self.parts))


def uv_sphere_eye(radius, look=(0, 0, 1), layers=(), highlights=(), base="#15151c", rings=20, segs=28, squash=1.0):
    """Olho: esfera com malha em anéis ao redor do eixo 'look' (bordas duras de cor sem perder normais lisas).

    layers: [(angulo_graus, cor)] do centro para fora (pupila, íris...). base = cor do resto.
    highlights: [(dx, dy, tamanho)] pontos de brilho (offsets angulares em unidades de raio, tamanho em raio).
    Retorna dict(v,n,c,f) centrado na origem.
    """
    look = np.array(look, np.float32)
    look /= np.linalg.norm(look)
    up = np.array([0, 1, 0], np.float32) if abs(look[1]) < 0.95 else np.array([1, 0, 0], np.float32)
    ux = np.cross(up, look)
    ux /= np.linalg.norm(ux)
    uy = np.cross(look, ux)
    angs = sorted(set([0.0, 180.0] + [a for a, _ in layers]))
    # anéis: subdivide entre ângulos de camada para continuar liso
    ring_angles = []
    for a0, a1 in zip(angs[:-1], angs[1:]):
        cnt = max(2, int(round(rings * (a1 - a0) / 180.0)) + 1)
        for i in range(cnt):
            ring_angles.append((a0 + (a1 - a0) * i / cnt, a0, a1))
    ring_angles.append((180.0, angs[-2], 180.0))
    V, N, C, F = [], [], [], []

    def color_at(a):
        col = hexc(base)
        for ang, cc in reversed(layers):
            pass
        for ang, cc in sorted(layers, key=lambda t: -t[0]):
            if a <= ang + 1e-6:
                col = hexc(cc)
        return col

    def add_ring(a_deg, col):
        a = math.radians(a_deg)
        base_i = len(V)
        for s in range(segs + 1 if a_deg not in (0.0, 180.0) else 1):
            t = 2 * math.pi * s / segs
            d = math.cos(a) * look + math.sin(a) * (math.cos(t) * ux + math.sin(t) * uy)
            V.append(d * radius)
            N.append(d)
            C.append(col)
        return base_i

    # constrói faixas entre anéis consecutivos (duplicando anéis nos limites de camada para cor dura)
    seq = []
    for i, (a, a0, a1) in enumerate(ring_angles):
        seq.append(a)
    seq = sorted(set(round(a, 4) for a in seq))
    bounds_a = sorted(a for a, _ in layers)
    strips = []
    for a_lo, a_hi in zip(seq[:-1], seq[1:]):
        mid = (a_lo + a_hi) / 2
        strips.append((a_lo, a_hi, color_at(mid)))
    for a_lo, a_hi, col in strips:
        i0 = add_ring(a_lo, col)
        i1 = add_ring(a_hi, col)
        n0 = 1 if a_lo in (0.0, 180.0) else segs + 1
        n1 = 1 if a_hi in (0.0, 180.0) else segs + 1
        for s in range(segs):
            a = i0 + (0 if n0 == 1 else s)
            b = i0 + (0 if n0 == 1 else s + 1)
            c = i1 + (0 if n1 == 1 else s)
            d = i1 + (0 if n1 == 1 else s + 1)
            if n0 == 1:
                F.append((a, c, d))
            elif n1 == 1:
                F.append((a, c, b))
            else:
                F.append((a, c, b))
                F.append((b, c, d))
    V = np.array(V, np.float32)
    N = np.array(N, np.float32)
    C = np.array(C, np.float32)
    F = np.array(F, np.int32)
    # garante orientação para fora
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    cen = V[F].mean(axis=1)
    if float((fn * cen).sum()) < 0:
        F = F[:, ::-1]
    parts = [dict(v=V, n=N, c=C, f=F)]
    for dx, dy, size in highlights:
        d = look + dx * ux + dy * uy
        d /= np.linalg.norm(d)
        hv, hn, hf = _small_ball(d * radius * 0.985, size * radius, d)
        parts.append(dict(v=hv, n=hn, c=np.ones_like(hv), f=hf))
    out = _merge(parts)
    out["v"] = out["v"] * np.array([1, squash, 1], np.float32)
    return out


def _small_ball(center, r, outward, sub=0):
    """Disco/bolinha achatada para brilho de olho: elipsoide fino orientado para fora."""
    # icosfera simples
    t = (1 + 5 ** 0.5) / 2
    v = np.array([[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t],
                  [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]], np.float32)
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    f = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
                  [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]], np.int32)
    for _ in range(sub + 1):
        cache = {}
        nf = []
        vl = list(v)

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                m = (vl[a] + vl[b]) / 2
                vl.append(m / np.linalg.norm(m))
                cache[key] = len(vl) - 1
            return cache[key]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        v, f = np.array(vl, np.float32), np.array(nf, np.int32)
    o = outward / np.linalg.norm(outward)
    ax = np.cross([0, 0, 1], o)
    ang = math.acos(np.clip(o[2], -1, 1))
    if np.linalg.norm(ax) < 1e-6:
        R = np.eye(3, dtype=np.float32)
    else:
        ax /= np.linalg.norm(ax)
        K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        R = (np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K).astype(np.float32)
    local = v * np.array([1, 1, 0.45], np.float32)
    nl = v * np.array([1, 1, 1 / 0.45], np.float32)
    nl /= np.linalg.norm(nl, axis=1, keepdims=True)
    return (local * r) @ R.T + center, nl @ R.T, f


def _merge(parts):
    v, n, c, f, off = [], [], [], [], 0
    for p in parts:
        v.append(p["v"]); n.append(p["n"]); c.append(p["c"]); f.append(p["f"] + off)
        off += len(p["v"])
    return dict(v=np.concatenate(v), n=np.concatenate(n), c=np.concatenate(c), f=np.concatenate(f))


class Mascote:
    """Objeto recebido por build(m) nos módulos que usam SDF (USA_SDF = True)."""

    def __init__(self, name, budget=13800):
        self.name = name
        self.parts: list[Part] = []
        self._jobs = []
        self.budget = budget

    # --- corpo orgânico ---
    # As malhas são geradas de forma preguiçosa (em _build) para distribuir o orçamento de triângulos
    # da skin: o corpo mantém o que pediu; as demais peças encolhem proporcionalmente se passar do total.
    def corpo(self, shape, name="corpo", res=140, tris=7000, mat=M_VINIL, **kw):
        self._jobs.append(dict(name=name, shape=shape, res=res, tris=tris, mat=mat, kw=kw, corpo=True))
        return shape

    # --- acessório por SDF ---
    def peca(self, name, shape, mat=M_VINIL, res=72, tris=1500, **kw):
        self._jobs.append(dict(name=name, shape=shape, res=res, tris=tris, mat=mat, kw=kw, corpo=False))
        return shape

    def _build(self):
        if not self._jobs:
            return
        jobs, self._jobs = self._jobs, []
        fixo = sum(len(p.f) for p in self.parts)
        corpo = sum(j["tris"] for j in jobs if j["corpo"])
        resto = sum(j["tris"] for j in jobs if not j["corpo"])
        disp = max(self.budget - fixo - corpo, 400)
        esc = min(1.0, disp / max(resto, 1))
        for j in jobs:
            t = j["tris"] if j["corpo"] else max(120, int(j["tris"] * esc))
            res = j["res"]
            r = mesh_shape(j["shape"], res=res, tris=t, **j["kw"])
            # peças finas não decimam bem: se passou muito do pedido, refaz com grade mais grossa
            for _ in range(3):
                if len(r["f"]) <= t * 1.35 or res <= 28:
                    break
                res = int(res * 0.75)
                r = mesh_shape(j["shape"], res=res, tris=t, **j["kw"])
            self.parts.append(Part(j["name"], r["v"], r["n"], r["c"], r["f"], j["mat"]))

    # --- olho (nome de nó olho_e / olho_d) ---
    def olho(self, lado, pos, r, look=(0, 0, 1), layers=(), highlights=((-0.32, 0.36, 0.2), (0.28, -0.3, 0.09)),
             base="#14141b", squash=1.0, mat=M_BRILHO, rings=12, segs=22):
        """lado: 'e' (esquerda do personagem = +X) ou 'd' (direita = -X)."""
        e = uv_sphere_eye(r, look, layers, highlights, base, rings=rings, segs=segs, squash=squash)
        pos = np.array(pos, np.float32)
        self.parts.append(Part("olho_" + lado, e["v"] + pos, e["n"], e["c"], e["f"], mat, pivot=pos))

    def olhos(self, x, y, z, r, **kw):
        """Par de olhos simétricos; x>0. Olhar levemente para fora (divergência) para ficar fofo."""
        div = kw.pop("diverge", 0.12)
        hl = kw.pop("highlights", ((-0.32, 0.36, 0.2), (0.28, -0.3, 0.09)))
        self.olho("e", (x, y, z), r, look=(div, 0, 1), highlights=hl, **kw)
        hl_r = tuple((-dx, dy, s) for dx, dy, s in hl)
        self.olho("d", (-x, y, z), r, look=(-div, 0, 1), highlights=hl_r, **kw)

    # --- malha crua ---
    def malha(self, name, v, n, c, f, mat=M_VINIL):
        self.parts.append(Part(name, np.asarray(v, np.float32), np.asarray(n, np.float32), np.asarray(c, np.float32),
                               np.asarray(f, np.int32), mat))

    # --- saída ---
    def triangle_count(self):
        self._build()
        return sum(len(p.f) for p in self.parts)

    def _normalizada(self):
        self._build()
        allv = np.concatenate([p.v for p in self.parts])
        lo, hi = allv.min(0), allv.max(0)
        s = 1.0 / (hi[1] - lo[1])
        corpo = next((p for p in self.parts if p.name == "corpo"), self.parts[0])
        cl, ch = corpo.v.min(0), corpo.v.max(0)
        off = np.array([-(cl[0] + ch[0]) / 2, -lo[1], -(cl[2] + ch[2]) / 2], np.float32)
        parts = []
        for p in self.parts:
            q = Part(p.name, (p.v + off) * s, p.n.copy(), p.c.copy(), p.f.copy(), p.mat, (p.pivot + off) * s)
            parts.append(q)
        return Scene(parts, self.name)

    def cena(self):
        return self._normalizada()

    def export_glb(self, path):
        data = write_glb(self.cena())
        with open(path, "wb") as fh:
            fh.write(data)
        return len(data)


# =====================================================================
# GLB (escrita e leitura próprias: COLOR_0, normais, PBR, nomes de nós)
# =====================================================================

def write_glb(scene: Scene):
    bin_chunks, views, accessors, meshes, materials, nodes = [], [], [], [], [], []
    mat_index = {}
    offset = 0

    def add_view(arr, target):
        nonlocal offset
        b = arr.tobytes()
        pad = (-len(b)) % 4
        views.append(dict(buffer=0, byteOffset=offset, byteLength=len(b), target=target))
        bin_chunks.append(b + b"\0" * pad)
        offset += len(b) + pad
        return len(views) - 1

    for p in scene.parts:
        v = p.v - p.pivot
        v = v.astype(np.float32)
        n = p.n.astype(np.float32)
        col = np.concatenate([_srgb_to_lin(p.c), np.ones((len(p.c), 1), np.float32)], axis=1)
        col = np.clip(np.round(col * 255), 0, 255).astype(np.uint8)
        idx = p.f.astype(np.uint16 if len(v) < 65535 else np.uint32).reshape(-1)
        acc = {}
        for key, arr, ctype, typ, tgt, norm in (("POSITION", v, 5126, "VEC3", 34962, False), ("NORMAL", n, 5126, "VEC3", 34962, False),
                                                 ("COLOR_0", col, 5121, "VEC4", 34962, True)):
            vi = add_view(arr, tgt)
            a = dict(bufferView=vi, componentType=ctype, count=len(arr), type=typ)
            if norm:
                a["normalized"] = True
            if key == "POSITION":
                a["min"] = [float(x) for x in v.min(0)]
                a["max"] = [float(x) for x in v.max(0)]
            accessors.append(a)
            acc[key] = len(accessors) - 1
        vi = add_view(idx, 34963)
        accessors.append(dict(bufferView=vi, componentType=5125 if idx.dtype == np.uint32 else 5123, count=len(idx), type="SCALAR"))
        ia = len(accessors) - 1
        m = p.mat
        key = repr((tuple(round(float(x), 4) for x in m['base']), round(float(m['alpha']), 3), round(float(m['metallic']), 3), round(float(m['roughness']), 3), str(m.get('emissive'))))
        if key not in mat_index:
            mm = dict(name=f"mat{len(materials)}", pbrMetallicRoughness=dict(
                baseColorFactor=[*[float(x) for x in _srgb_to_lin(np.array(m["base"]))], float(m["alpha"])],
                metallicFactor=float(m["metallic"]), roughnessFactor=float(m["roughness"])))
            if m["alpha"] < 1.0:
                mm["alphaMode"] = "BLEND"
            if m.get("emissive") is not None:
                mm["emissiveFactor"] = [float(x) for x in _srgb_to_lin(hexc(m["emissive"]))]
            materials.append(mm)
            mat_index[key] = len(materials) - 1
        meshes.append(dict(name=p.name, primitives=[dict(attributes=acc, indices=ia, material=mat_index[key], mode=4)]))
        node = dict(name=p.name, mesh=len(meshes) - 1)
        if np.any(p.pivot):
            node["translation"] = [float(x) for x in p.pivot]
        nodes.append(node)
    root = dict(name=scene.name, children=list(range(len(nodes))))
    nodes.append(root)
    gltf = dict(asset=dict(version="2.0", generator="sdf3d"), scene=0, scenes=[dict(nodes=[len(nodes) - 1])], nodes=nodes,
                meshes=meshes, materials=materials, accessors=accessors, bufferViews=views, buffers=[dict(byteLength=offset)])
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    binb = b"".join(bin_chunks)
    total = 12 + 8 + len(js) + 8 + len(binb)
    return struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(binb), 0x004E4942) + binb


def _load_glb_trimesh(path):
    """Fallback para .glb antigos (lib3d): cor única por peça, normais do trimesh."""
    import trimesh
    sc = trimesh.load(path, force="scene")
    parts = []
    for node in sc.graph.nodes_geometry:
        T, gname = sc.graph[node]
        g = sc.geometry[gname].copy()
        g.apply_transform(T)
        try:
            col = np.array(g.visual.material.baseColorFactor[:3], np.float32)
            col = col / 255.0 if col.max() > 1 else col
            col = _lin_to_srgb(col)
            met = float(g.visual.material.metallicFactor or 0)
            rou = float(g.visual.material.roughnessFactor if g.visual.material.roughnessFactor is not None else 0.6)
        except Exception:
            col, met, rou = np.array([0.8, 0.8, 0.8], np.float32), 0.0, 0.6
        v = np.asarray(g.vertices, np.float32)
        parts.append(Part(str(node), v, np.asarray(g.vertex_normals, np.float32), np.tile(col, (len(v), 1)).astype(np.float32),
                          np.asarray(g.faces, np.int32), dict(base=(1, 1, 1), alpha=1.0, metallic=met, roughness=rou, emissive=None)))
    return Scene(parts, "legado")


def load_glb(path):
    raw = open(path, "rb").read()
    if b"COLOR_0" not in raw[:20000]:
        return _load_glb_trimesh(path)
    jl, _ = struct.unpack_from("<II", raw, 12)
    g = json.loads(raw[20:20 + jl])
    bl = struct.unpack_from("<I", raw, 20 + jl)[0]
    binb = raw[28 + jl:28 + jl + bl]

    def acc(i):
        a = g["accessors"][i]
        bv = g["bufferViews"][a["bufferView"]]
        dt = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[a["componentType"]]
        nc = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        arr = np.frombuffer(binb, dt, a["count"] * nc, bv["byteOffset"] + a.get("byteOffset", 0))
        return arr.reshape(-1, nc) if nc > 1 else arr

    parts = []
    for nd in g["nodes"]:
        if "mesh" not in nd:
            continue
        pr = g["meshes"][nd["mesh"]]["primitives"][0]
        at = pr["attributes"]
        piv = np.array(nd.get("translation", [0, 0, 0]), np.float32)
        v = acc(at["POSITION"]).astype(np.float32) + piv
        n = acc(at["NORMAL"]).astype(np.float32)
        c = acc(at["COLOR_0"]).astype(np.float32) / 255.0
        c = _lin_to_srgb(c[:, :3])
        f = acc(pr["indices"]).astype(np.int32).reshape(-1, 3)
        mm = g["materials"][pr["material"]]
        pm = mm["pbrMetallicRoughness"]
        bc = pm["baseColorFactor"]
        mat = dict(base=tuple(_lin_to_srgb(np.array(bc[:3]))), alpha=bc[3], metallic=pm["metallicFactor"], roughness=pm["roughnessFactor"], emissive=None)
        parts.append(Part(nd["name"], v, n, c.astype(np.float32), f, mat, piv))
    return Scene(parts, g["nodes"][-1].get("name", "mascote"))


# =====================================================================
# Renderizador de prévia (numpy, z-buffer, shading por pixel)
# =====================================================================
EXPOSICAO = 0.88
FOV = 26.0
CAM_DIST = 3.1
TARGET_ = np.array([0, 0.5, 0], np.float32)
KEY_DIR = np.array([-0.55, 0.65, 0.62], np.float32)
KEY_DIR /= np.linalg.norm(KEY_DIR)
FILL_DIR = np.array([0.75, 0.15, 0.55], np.float32)
FILL_DIR /= np.linalg.norm(FILL_DIR)
RIM_DIR = np.array([0.35, 0.55, -0.75], np.float32)
RIM_DIR /= np.linalg.norm(RIM_DIR)
BG_TOP = np.array([0.99, 0.982, 0.958], np.float32)
BG_BOT = np.array([244, 241, 234], np.float32) / 255.0


def _cam_rot(yaw, pitch):
    y, p = math.radians(yaw), math.radians(pitch)
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]], np.float32)
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]], np.float32)
    return Rx @ Ry


def pose_idle(t):
    """t em [0,1): respira, balança e dá um pulinho. Retorna (sy, sxz, tilt_graus, dy, blink)."""
    two = 2 * math.pi
    sy = 1 + 0.022 * math.sin(two * t)
    sxz = 1 - 0.011 * math.sin(two * t)
    tilt = 3.2 * math.sin(two * t + 0.6)
    dy = 0.0
    blink = 1.0
    # pulinho entre 0.55 e 0.9: antecipação, voo, aterrissagem
    if 0.50 <= t < 0.58:
        u = (t - 0.50) / 0.08
        k = math.sin(u * math.pi / 2)
        sy *= 1 - 0.09 * k
        sxz *= 1 + 0.05 * k
    elif 0.58 <= t < 0.80:
        u = (t - 0.58) / 0.22
        dy = 0.20 * math.sin(math.pi * u)
        stretch = 0.06 * math.sin(math.pi * u)
        sy *= 1 + stretch
        sxz *= 1 - stretch * 0.5
        tilt += 5 * math.sin(math.pi * u)
    elif 0.80 <= t < 0.90:
        u = (t - 0.80) / 0.10
        k = math.sin(u * math.pi)
        sy *= 1 - 0.10 * k
        sxz *= 1 + 0.06 * k
    if 0.20 <= t < 0.27:
        u = (t - 0.20) / 0.07
        blink = 1 - 0.92 * math.sin(math.pi * u)
    return sy, sxz, tilt, dy, blink


def _apply_pose(scene, pose):
    sy, sxz, tilt, dy, blink = pose
    a = math.radians(tilt)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]], np.float32)
    S = np.diag([sxz, sy, sxz]).astype(np.float32)
    M = Rz @ S
    Mn = np.linalg.inv(M).T
    parts = []
    for p in scene.parts:
        v = p.v
        if p.name.startswith("olho_") and blink < 0.999:
            v = (v - p.pivot) * np.array([1, blink, 1], np.float32) + p.pivot
        v = v @ M.T + np.array([0, dy, 0], np.float32)
        n = p.n @ Mn.T
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
        parts.append(Part(p.name, v, n, p.c, p.f, p.mat, p.pivot))
    return Scene(parts, scene.name)


def _fragments(sx, sy, depth_v, tri, w, h, mask_tris):
    """Rasteriza triângulos (índices mask_tris) -> fragmentos (pix, depth, tri, l0,l1,l2 perspectiva-corretas)."""
    t = tri[mask_tris]
    x0, y0, x1, y1, x2, y2 = (sx[t[:, 0]], sy[t[:, 0]], sx[t[:, 1]], sy[t[:, 1]], sx[t[:, 2]], sy[t[:, 2]])
    d0, d1, d2 = depth_v[t[:, 0]], depth_v[t[:, 1]], depth_v[t[:, 2]]
    minx = np.maximum(np.floor(np.minimum(np.minimum(x0, x1), x2) - 0.5).astype(np.int64), 0)
    maxx = np.minimum(np.ceil(np.maximum(np.maximum(x0, x1), x2) - 0.5).astype(np.int64), w - 1)
    miny = np.maximum(np.floor(np.minimum(np.minimum(y0, y1), y2) - 0.5).astype(np.int64), 0)
    maxy = np.minimum(np.ceil(np.maximum(np.maximum(y0, y1), y2) - 0.5).astype(np.int64), h - 1)
    area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
    ok = (maxx >= minx) & (maxy >= miny) & (np.abs(area) > 1e-9)
    size = np.maximum(maxx - minx, maxy - miny) + 1
    out = []
    B = 2
    sel_all = np.where(ok)[0]
    lo = 0
    while lo < size[sel_all].max() if len(sel_all) else False:
        sel = sel_all[(size[sel_all] > lo) & (size[sel_all] <= B)]
        lo = B
        if len(sel):
            chunk = max(1, 3_000_000 // (B * B))
            for s0 in range(0, len(sel), chunk):
                s = sel[s0:s0 + chunk]
                ox, oy = np.meshgrid(np.arange(B), np.arange(B))
                px = minx[s][:, None] + ox.reshape(-1)[None, :]
                py = miny[s][:, None] + oy.reshape(-1)[None, :]
                fx, fy = px + 0.5, py + 0.5
                ar = area[s][:, None]
                w0 = ((x1[s][:, None] - fx) * (y2[s][:, None] - fy) - (x2[s][:, None] - fx) * (y1[s][:, None] - fy)) / ar
                w1 = ((x2[s][:, None] - fx) * (y0[s][:, None] - fy) - (x0[s][:, None] - fx) * (y2[s][:, None] - fy)) / ar
                w2 = 1.0 - w0 - w1
                inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (px <= maxx[s][:, None]) & (py <= maxy[s][:, None])
                ti, pi = np.nonzero(inside)
                if len(ti) == 0:
                    continue
                a0, a1, a2 = w0[ti, pi], w1[ti, pi], w2[ti, pi]
                dd0, dd1, dd2 = d0[s][ti], d1[s][ti], d2[s][ti]
                iw = a0 / dd0 + a1 / dd1 + a2 / dd2
                depth = 1.0 / iw
                out.append((py[ti, pi] * w + px[ti, pi], depth.astype(np.float32), mask_tris[s][ti],
                            (a0 / dd0 * depth).astype(np.float32), (a1 / dd1 * depth).astype(np.float32), (a2 / dd2 * depth).astype(np.float32)))
        B *= 2
    if not out:
        return None
    return [np.concatenate([o[i] for o in out]) for i in range(6)]


def _nearest(frag, npix):
    pix, depth, tri, l0, l1, l2 = frag
    order = np.lexsort((depth, pix))
    pix_s = pix[order]
    first = np.ones(len(order), bool)
    first[1:] = pix_s[1:] != pix_s[:-1]
    sel = order[first]
    return pix[sel], depth[sel], tri[sel], l0[sel], l1[sel], l2[sel]


def _shadow_maps(scene, res=256, half=1.0):
    """Mapas de oclusão no chão (contato forte + difuso amplo)."""
    from scipy.ndimage import gaussian_filter
    allv, alln, allf, parts_h = [], [], [], []
    cont = np.zeros((res, res), np.float32)
    broad = np.zeros((res, res), np.float32)
    cell = 2 * half / res
    for p in scene.parts:
        tri = p.v[p.f]
        cen = tri.mean(axis=1)
        e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
        cr = np.cross(e1, e2)
        foot = np.abs(cr[:, 1]) * 0.5  # área projetada no chão
        ix = np.clip(((cen[:, 0] + half) / cell).astype(int), 0, res - 1)
        iz = np.clip(((cen[:, 2] + half) / cell).astype(int), 0, res - 1)
        wc = foot * np.exp(-np.maximum(cen[:, 1], 0) / 0.05)
        np.add.at(cont, (iz, ix), wc / (cell * cell))
        np.add.at(broad, (iz, ix), foot / (cell * cell) * np.exp(-np.maximum(cen[:, 1], 0) / 0.6))
    cont = gaussian_filter(cont, 0.028 / cell)
    broad = gaussian_filter(np.roll(broad, (int(0.02 / cell), int(0.035 / cell)), axis=(0, 1)), 0.11 / cell)
    return cont, broad, half, res


def _bilinear(img, u, v):
    h, w = img.shape
    u = np.clip(u, 0, w - 1.001)
    v = np.clip(v, 0, h - 1.001)
    u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - u0, v - v0
    return (img[v0, u0] * (1 - fu) * (1 - fv) + img[v0, u0 + 1] * fu * (1 - fv) + img[v0 + 1, u0] * (1 - fu) * fv + img[v0 + 1, u0 + 1] * fu * fv)


def _env(r, rough):
    """Ambiente de estúdio fictício: céu/chão + softboxes."""
    up = np.clip(r[:, 1:2] * 0.5 + 0.5, 0, 1)
    sky = np.array([0.92, 0.96, 1.0], np.float32) * 0.95
    hor = np.array([0.80, 0.77, 0.72], np.float32) * 0.65
    gnd = np.array([0.30, 0.25, 0.21], np.float32) * 0.5
    c = np.where(up > 0.5, hor + (sky - hor) * (np.clip(up - 0.5, 0, 1) * 2) ** 0.8, gnd + (hor - gnd) * (np.clip(up, 0, 1) * 2) ** 0.8)
    sb = np.clip(((r @ KEY_DIR)[:, None] - (0.80 + 0.12 * rough)) / (0.12 + 0.3 * rough), 0, 1)
    c = c + sb * np.array([3.4, 3.2, 2.8], np.float32) * (1 - 0.5 * rough)
    sf = np.clip(((r @ FILL_DIR)[:, None] - (0.86 + 0.08 * rough)) / (0.1 + 0.3 * rough), 0, 1)
    c = c + sf * np.array([0.7, 0.9, 1.4], np.float32)
    avg = np.array([0.62, 0.62, 0.62], np.float32)
    return c * (1 - rough) + avg * rough


def render_array(scene, yaw=25, pitch=11, size=512, ss=2, pose=None, bg=True, transparent_bg=False, dist=None, ty=None):
    if pose is not None:
        scene = _apply_pose(scene, pose)
    W = H = size * ss
    R = _cam_rot(yaw, pitch)
    CAM_DIST = dist or globals()['CAM_DIST']
    TARGET = TARGET_ if ty is None else np.array([0, ty, 0], np.float32)
    # concatena
    V = np.concatenate([p.v for p in scene.parts])
    N = np.concatenate([p.n for p in scene.parts])
    C = np.concatenate([p.c for p in scene.parts])
    F, part_of, off = [], [], 0
    for i, p in enumerate(scene.parts):
        F.append(p.f + off)
        part_of.append(np.full(len(p.f), i, np.int32))
        off += len(p.v)
    F = np.concatenate(F)
    part_of = np.concatenate(part_of)
    # propriedades por peça
    mb = np.array([p.mat["base"] for p in scene.parts], np.float32)
    mm = np.array([p.mat["metallic"] for p in scene.parts], np.float32)
    mr = np.array([p.mat["roughness"] for p in scene.parts], np.float32)
    ma = np.array([p.mat["alpha"] for p in scene.parts], np.float32)

    q = (V - TARGET) @ R.T
    nq = N @ R.T
    depth_v = CAM_DIST - q[:, 2]
    f = (W / 2) / math.tan(math.radians(FOV) / 2)
    sx = W / 2 + f * q[:, 0] / depth_v
    sy = H / 2 - f * q[:, 1] / depth_v
    # culling de faces traseiras
    p0, p1, p2 = q[F[:, 0]], q[F[:, 1]], q[F[:, 2]]
    fnrm = np.cross(p1 - p0, p2 - p0)
    toward = np.array([0, 0, CAM_DIST], np.float32) - (p0 + p1 + p2) / 3
    front = np.einsum("ij,ij->i", fnrm, toward) > 0
    opaque_idx = np.where(front & (ma[part_of] >= 0.999))[0]
    trans_idx = np.where(front & (ma[part_of] < 0.999))[0]
    npix = W * H
    fr = _fragments(sx, sy, depth_v, F, W, H, opaque_idx)

    # fundo
    yy = (np.arange(H, dtype=np.float32) + 0.5) / H
    xx = (np.arange(W, dtype=np.float32) + 0.5) / W
    X, Y = np.meshgrid(xx, yy)
    rad = np.sqrt(((X - 0.5) * 1.0) ** 2 + ((Y - 0.42) * 1.0) ** 2)
    t = np.clip(rad / 0.52, 0, 1)[..., None]
    t = t * t * (3 - 2 * t)
    img = (BG_TOP * (1 - t) + BG_BOT * t).astype(np.float32)
    img = img.reshape(-1, 3)
    if not bg:
        img = np.ones_like(img) * 0.0

    # sombra no chão
    if bg:
        cont, broad, half, res = _shadow_maps(scene)
        ray = np.stack([(X.reshape(-1) * W - W / 2) / f, -(Y.reshape(-1) * H - H / 2) / f, -np.ones(npix, np.float32)], 1)
        ray /= np.linalg.norm(ray, axis=1, keepdims=True)
        Ow = TARGET + np.array([0, 0, CAM_DIST], np.float32) @ R
        Dw = ray @ R
        hit = Dw[:, 1] < -1e-4
        s = np.where(hit, -Ow[1] / np.where(hit, Dw[:, 1], -1), 0)
        gx = Ow[0] + s * Dw[:, 0]
        gz = Ow[2] + s * Dw[:, 2]
        cell = 2 * half / res
        u = (gx + half) / cell - 0.5
        v = (gz + half) / cell - 0.5
        inb = hit & (np.abs(gx) < half) & (np.abs(gz) < half)
        cs = _bilinear(cont, u, v)
        bs = _bilinear(broad, u, v)
        occ = 1 - np.exp(-(cs * 1.9 + bs * 0.55))
        occ = np.where(inb, occ, 0)
        tint = np.array([0.42, 0.36, 0.40], np.float32)
        img = img * (1 - occ[:, None] * 0.62 * (1 - tint * 0.0)) + img * tint * occ[:, None] * 0.0
        img = img * (1 - 0.0)
        # leve tom frio/quente na sombra
        img = img * (1 - occ[:, None] * 0.12 * np.array([0.0, 0.3, 1.0], np.float32)[None, :] * 0)

    def shade(pix, depth, tri, l0, l1, l2, alpha_only=False):
        vi = F[tri]
        n = nq[vi[:, 0]] * l0[:, None] + nq[vi[:, 1]] * l1[:, None] + nq[vi[:, 2]] * l2[:, None]
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
        col = _srgb_to_lin(C[vi[:, 0]] * l0[:, None] + C[vi[:, 1]] * l1[:, None] + C[vi[:, 2]] * l2[:, None])
        pi = part_of[tri]
        base = col * _srgb_to_lin(mb[pi])
        met, rou = mm[pi][:, None], mr[pi][:, None]
        # posição em câmera para vetor de visão
        pos = (q[vi[:, 0]] * l0[:, None] + q[vi[:, 1]] * l1[:, None] + q[vi[:, 2]] * l2[:, None])
        vvec = np.array([0, 0, CAM_DIST], np.float32) - pos
        vvec /= np.linalg.norm(vvec, axis=1, keepdims=True)
        ndv = np.clip(np.einsum("ij,ij->i", n, vvec), 0, 1)[:, None]
        albedo = base * (1 - met)
        f0 = 0.04 * (1 - met) + base * met
        # difuso (wrap suave) + sombra tingida (subsurface falso)
        def wrap(L, w):
            return np.clip((n @ L + w) / (1 + w), 0, 1)[:, None]
        key = wrap(KEY_DIR, 0.35) * np.array([1.0, 0.92, 0.80], np.float32) * 2.35
        fill = wrap(FILL_DIR, 0.3) * np.array([0.52, 0.62, 0.9], np.float32) * 0.62
        rim = wrap(RIM_DIR, 0.0) * np.array([0.9, 0.95, 1.0], np.float32) * 0.55
        hemi = np.clip(n[:, 1:2] * 0.5 + 0.5, 0, 1)
        amb = (np.array([0.50, 0.58, 0.72], np.float32) * hemi + np.array([0.50, 0.40, 0.32], np.float32) * (1 - hemi)) * 0.58
        lit = key + fill + rim * 0.6 + amb
        sat = albedo ** 0.75
        shadow_tint = np.clip(1 - np.clip(key.mean(axis=1, keepdims=True) / 1.6, 0, 1), 0, 1)
        diff = albedo * lit + sat * albedo * 0.25 * shadow_tint * np.array([1.0, 0.7, 0.5], np.float32)
        # especular
        s = np.clip(2.0 / np.maximum(rou ** 4, 1e-4) - 2.0, 4, 3000)
        spec = np.zeros_like(diff)
        for L, cl, wgt in ((KEY_DIR, np.array([1.0, 0.95, 0.85], np.float32), 1.0), (FILL_DIR, np.array([0.7, 0.8, 1.0], np.float32), 0.3)):
            h = L[None, :] + vvec
            h /= np.linalg.norm(h, axis=1, keepdims=True)
            nh = np.clip(np.einsum("ij,ij->i", n, h), 0, 1)[:, None]
            vh = np.clip(np.einsum("ij,ij->i", vvec, h), 0, 1)[:, None]
            Fr = f0 + (1 - f0) * (1 - vh) ** 5
            ndl = np.clip(n @ L, 0, 1)[:, None]
            spec += cl * wgt * Fr * ((s + 8) / (8 * math.pi)) * nh ** s * ndl * 0.9
        r = 2 * ndv * n - vvec
        Fe = f0 + (np.maximum(1 - rou, f0) - f0) * (1 - ndv) ** 5
        envc = _env(r, rou) * Fe * (0.35 + 0.65 * met) * (1.0 + 0.0 * ndv)
        # brilho de borda (rim sheen) suave
        sheen = (1 - ndv) ** 3 * 0.20 * np.array([0.85, 0.92, 1.0], np.float32) * np.clip(n @ RIM_DIR * 0.7 + 0.5, 0, 1)[:, None]
        out = diff + spec + envc + sheen * (0.4 + 0.6 * albedo.mean(axis=1, keepdims=True))
        return out

    def tonemap(c):
        c = np.maximum(c * EXPOSICAO, 0)
        c = c * (1 + c / 6.0) / (1 + c)
        return _lin_to_srgb(c)

    alpha_map = np.zeros(npix, np.float32)
    zbuf = np.full(npix, np.inf, np.float32)
    if fr is not None:
        pix, depth, tri, l0, l1, l2 = _nearest(fr, npix)
        zbuf[pix] = depth
        col = tonemap(shade(pix, depth, tri, l0, l1, l2))
        img[pix] = col
        alpha_map[pix] = 1.0
    if len(trans_idx):
        ft = _fragments(sx, sy, depth_v, F, W, H, trans_idx)
        if ft is not None:
            pix, depth, tri, l0, l1, l2 = _nearest(ft, npix)
            vis = depth < zbuf[pix]
            pix, depth, tri, l0, l1, l2 = pix[vis], depth[vis], tri[vis], l0[vis], l1[vis], l2[vis]
            col = tonemap(shade(pix, depth, tri, l0, l1, l2))
            a = ma[part_of[tri]][:, None]
            # vidro: reflexo mais forte nas bordas
            img[pix] = img[pix] * (1 - a) + col * a
            alpha_map[pix] = np.maximum(alpha_map[pix], a[:, 0])
    # AO barato por profundidade (SSAO simples)
    if fr is not None:
        from scipy.ndimage import gaussian_filter
        zb = np.where(np.isfinite(zbuf), zbuf, np.nan).reshape(H, W)
        valid = np.isfinite(zb)
        z0 = np.where(valid, zb, 0.0)
        wv = valid.astype(np.float32)
        rr = 7.0 * ss
        zs = gaussian_filter(z0, rr) / np.maximum(gaussian_filter(wv, rr), 1e-3)
        diffz = np.clip((zb - zs), 0, None)  # pixel atrás da média local => cavidade
        diffz = np.nan_to_num(diffz)
        ao = np.clip(diffz * 5.5, 0, 0.5)
        ao = ao.reshape(-1)
        covered = np.isfinite(zbuf)
        img[covered] = img[covered] * (1 - ao[covered])[:, None]
    img = img.reshape(H, W, 3)
    if ss > 1:
        img = img.reshape(size, ss, size, ss, 3).mean(axis=(1, 3))
        alpha_map = alpha_map.reshape(size, ss, size, ss).mean(axis=(1, 3))
    else:
        alpha_map = alpha_map.reshape(H, W)
    out = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    if transparent_bg:
        return np.dstack([out, (alpha_map * 255).astype(np.uint8)])
    return out


def _as_scene(src):
    if isinstance(src, Scene):
        return src
    if isinstance(src, Mascote):
        return src.cena()
    return load_glb(str(src))


def render_png(src, path, yaw=25, size=512, pitch=11, ss=2):
    from PIL import Image
    arr = render_array(_as_scene(src), yaw=yaw, pitch=pitch, size=size, ss=ss)
    Image.fromarray(arr).save(path)
    return path


def _gif_frame(args):
    scene, i, frames, yaw, size, ss = args
    t = i / frames
    wob = 6 * math.sin(2 * math.pi * t)
    return render_array(scene, yaw=yaw + wob, pitch=11, size=size, ss=ss, pose=pose_idle(t), dist=3.45, ty=0.56)


def render_gif(src, path, frames=24, size=360, yaw=25, ss=2, fps=24, workers=None):
    from PIL import Image
    scene = _as_scene(src)
    ctx = mp.get_context("fork")
    args = [(scene, i, frames, yaw, size, ss) for i in range(frames)]
    with ctx.Pool(workers or min(4, mp.cpu_count())) as pool:
        arrs = pool.map(_gif_frame, args)
    ims = [Image.fromarray(a) for a in arrs]
    pal = ims[0].quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    qs = [im.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for im in ims]
    qs[0].save(path, save_all=True, append_images=qs[1:], duration=int(1000 / fps), loop=0, disposal=1, optimize=False)
    return path
