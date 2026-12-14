"""Ferramentas de pixel art para os MUNDOS HD-2D (camadas RGBA de tamanho variavel).

Formas viram mascaras booleanas; `paint` pinta cada mascara com rampa de 5 tons (sombra fria -> luz quente) escolhida
pela direcao da luz + dither de Bayer (so dentro da caixa da mascara: rapido em telas grandes). Depois vem o pos
(contorno seletivo, luzes/bloom assados, tilt-shift, posterizacao).  `init(w, h)` define o tamanho da camada corrente.
"""
from __future__ import annotations

import colorsys
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

W = H = 0
XX = YY = BAYER = None
_B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16.0
_NOISE = {}


def init(w, h):
    global W, H, XX, YY, BAYER
    W, H = int(w), int(h)
    BAYER = np.tile(_B4, (H // 4 + 1, W // 4 + 1))[:H, :W]
    YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
    _NOISE.clear()


init(320, 320)


def hx(s: str):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def ramp(base, n=5):
    r, g, b = [c / 255 for c in base]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    out = []
    for i in range(n):
        t = (i - (n - 1) / 2) / ((n - 1) / 2)
        if t < 0:
            dh = ((0.70 - h + 0.5) % 1.0 - 0.5) * (-t) * 0.22
            hh = (h + dh) % 1.0
            ss = min(1, s * (1 + 0.15 * -t))
            vv = v * (1 + 0.62 * t)
        else:
            dh = ((0.12 - h + 0.5) % 1.0 - 0.5) * t * 0.18
            hh = (h + dh) % 1.0
            ss = s * (1 - 0.28 * t)
            vv = min(1, v * (1 + 0.42 * t))
        rr, gg, bb = colorsys.hsv_to_rgb(hh, max(0, min(1, ss)), max(0, min(1, vv)))
        out.append((rr * 255, gg * 255, bb * 255))
    return out


# ---------------------------------------------------------------- mascaras
def _m():
    return Image.new("L", (W, H), 0)


def _arr(im):
    return np.asarray(im) > 127


def rect(x0, y0, x1, y1):
    im = _m(); ImageDraw.Draw(im).rectangle([x0, y0, x1, y1], fill=255); return _arr(im)


def rrect(x0, y0, x1, y1, r=3):
    im = _m(); ImageDraw.Draw(im).rounded_rectangle([x0, y0, x1, y1], radius=r, fill=255); return _arr(im)


def ell(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    im = _m(); ImageDraw.Draw(im).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255); return _arr(im)


def poly(pts):
    im = _m(); ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255); return _arr(im)


def line(pts, w=1):
    im = _m(); ImageDraw.Draw(im).line([tuple(p) for p in pts], fill=255, width=w); return _arr(im)


def arc_band(cx, cy, r_out, r_in, a0=180, a1=360, sy=1.0):
    x0 = int(max(0, cx - r_out - 2)); x1 = int(min(W, cx + r_out + 3))
    y0 = int(max(0, cy - r_out * sy - 2)); y1 = int(min(H, cy + r_out * sy + 3))
    out = np.zeros((H, W), bool)
    X = XX[y0:y1, x0:x1]; Y = YY[y0:y1, x0:x1]
    d = np.hypot(X - cx, (Y - cy) / sy)
    ang = (np.degrees(np.arctan2((Y - cy) / sy, X - cx)) + 360) % 360
    out[y0:y1, x0:x1] = (d <= r_out) & (d >= r_in) & (ang >= a0) & (ang <= a1)
    return out


def noise(seed, scale=8, octaves=2):
    key = (seed, scale, octaves)
    if key in _NOISE:
        return _NOISE[key]
    rng = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    amp = 1.0; tot = 0
    for o in range(octaves):
        s = max(2, int(scale / (2 ** o)))
        g = rng.random((H // s + 2, W // s + 2)).astype(np.float32)
        z = ndi.zoom(g, s, order=1)[:H, :W]
        out += z * amp; tot += amp; amp *= 0.5
    _NOISE[key] = out / tot
    return _NOISE[key]


def _bbox(m, pad=0):
    ys = np.nonzero(m.any(1))[0]
    if len(ys) == 0:
        return None
    xs = np.nonzero(m.any(0))[0]
    return slice(max(0, ys[0] - pad), min(H, ys[-1] + 1 + pad)), slice(max(0, xs[0] - pad), min(W, xs[-1] + 1 + pad))


class Layer:
    def __init__(self, opaque=False, bg=(0, 0, 0)):
        self.rgb = np.zeros((H, W, 3), np.float32)
        self.a = np.full((H, W), 255.0 if opaque else 0.0, np.float32)
        self.rgb[:] = bg
        self.light = np.zeros((H, W, 3), np.float32)
        self.solid = np.zeros((H, W), bool)
        self.opaque = opaque

    def fill(self, m, color, alpha=255):
        self.rgb[m] = color; self.a[m] = alpha; self.solid |= m

    def paint(self, m, base, ld=(-0.55, -0.8), tones=4, grain=0.0, seed=0, spread=1.0, bias=0.0, outline=False):
        bb = _bbox(m)
        if bb is None:
            return
        sy, sx = bb
        mm = m[sy, sx]
        X = XX[sy, sx]; Y = YY[sy, sx]
        ys, xs = np.nonzero(m[sy, sx])
        cx = (xs.min() + xs.max()) / 2 + sx.start; cy = (ys.min() + ys.max()) / 2 + sy.start
        ext = 0.5 * (abs(ld[0]) * (xs.max() - xs.min() + 1) + abs(ld[1]) * (ys.max() - ys.min() + 1)) + 1e-6
        u = ((X - cx) * ld[0] + (Y - cy) * ld[1]) / ext * spread
        t = np.clip(u * 0.5 + 0.5 + bias, 0, 1)
        if grain:
            t = t + (noise(seed + 7, 5)[sy, sx] - 0.5) * grain
        rp = np.array(ramp(base, 5), np.float32)
        n = tones
        v = t * n + (BAYER[sy, sx] - 0.5) * 0.85
        idx = np.clip(np.floor(v), 0, n - 1).astype(int)
        sel = np.clip(idx + (5 - n) // 2, 0, 4)
        rgb = self.rgb[sy, sx]; rgb[mm] = rp[sel][mm]
        self.a[sy, sx][mm] = 255
        self.solid[sy, sx] |= mm

    def paint_v(self, m, c_top, c_bot, dither=True, y0=None, y1=None):
        ys = np.nonzero(m.any(1))[0]
        if len(ys) == 0:
            return
        y0 = ys.min() if y0 is None else y0; y1 = ys.max() if y1 is None else y1
        t = np.clip((YY - y0) / max(1, y1 - y0), 0, 1)
        if dither:
            q = 7
            t = np.clip(np.floor(t * q + (BAYER - 0.5) * 0.9 + 0.5) / q, 0, 1)
        c0 = np.array(c_top, np.float32); c1 = np.array(c_bot, np.float32)
        col = c0 + (c1 - c0) * t[..., None]
        self.rgb[m] = col[m]; self.a[m] = 255; self.solid |= m

    def speckle(self, m, color, density, seed=0, alpha=255):
        rng = np.random.default_rng(seed)
        r = rng.random((H, W)) < density
        r &= m
        self.rgb[r] = color; self.a[r] = np.maximum(self.a[r], alpha)

    def shade_add(self, m, color, k):
        k = np.asarray(k, np.float32)
        if k.ndim == 0:
            self.rgb[m] = self.rgb[m] * (1 - k) + np.array(color, np.float32) * k
        else:
            kk = k[m][:, None]
            self.rgb[m] = self.rgb[m] * (1 - kk) + np.array(color, np.float32) * kk

    def glow(self, x, y, r, color, k=1.0, ry=None):
        ry = r if ry is None else ry
        x0 = int(max(0, x - r * 1.6)); x1 = int(min(W, x + r * 1.6 + 1))
        y0 = int(max(0, y - ry * 1.6)); y1 = int(min(H, y + ry * 1.6 + 1))
        if x1 <= x0 or y1 <= y0:
            return
        d2 = ((XX[y0:y1, x0:x1] - x) / r) ** 2 + ((YY[y0:y1, x0:x1] - y) / ry) ** 2
        f = np.exp(-d2 * 2.2) * k
        self.light[y0:y1, x0:x1] += f[..., None] * (np.array(color, np.float32) / 255.0)

    def shaft(self, pts, color, k=0.25, soft=3):
        m = poly(pts).astype(np.float32)
        m = ndi.gaussian_filter(m, soft)
        ys = [p[1] for p in pts]; y0, y1 = min(ys), max(ys)
        fade = np.clip(1 - (YY - y0) / max(1, y1 - y0), 0.15, 1)
        self.light += (m * fade * k)[..., None] * (np.array(color, np.float32) / 255.0)

    def cut(self, m):
        """Fura a camada (alfa 0) na mascara: janelas/aberturas que deixam ver as camadas de tras."""
        self.a[m] = 0; self.solid &= ~m


def outline(layer: Layer, strength=0.38, sel=None, only_bottom=False):
    solid = layer.a > 128 if sel is None else sel
    dil = ndi.binary_dilation(solid, structure=ndi.generate_binary_structure(2, 1))
    ring = dil & ~solid
    if layer.opaque and sel is None:
        return
    if only_bottom:
        up = np.roll(solid, 1, axis=0); ring &= up
    pm = layer.rgb * solid[..., None]
    w = ndi.uniform_filter(solid.astype(np.float32), 3) + 1e-4
    avg = np.stack([ndi.uniform_filter(pm[..., c], 3) for c in range(3)], -1) / w[..., None]
    dark = avg * strength + np.array([6, 6, 14], np.float32) * 0.5
    layer.rgb[ring] = dark[ring]
    layer.a[ring] = 255


def _blur_pm(rgb, a, s):
    pm = rgb * (a[..., None] / 255.0)
    pmb = np.stack([ndi.gaussian_filter(pm[..., c], s) for c in range(3)], -1)
    ab = ndi.gaussian_filter(a, s)
    return pmb, ab


def tiltshift(layer: Layer, rows_sigma):
    sig = np.array([rows_sigma(y) for y in range(H)], np.float32)
    levels = [0.0, 0.8, 1.8, 3.2, 5.0]
    pm0 = layer.rgb * (layer.a[..., None] / 255.0)
    stack = [(pm0, layer.a.copy())]
    for s in levels[1:]:
        stack.append(_blur_pm(layer.rgb, layer.a, s))
    out_pm = np.zeros_like(pm0); out_a = np.zeros_like(layer.a)
    for y in range(H):
        s = sig[y]
        i = int(np.clip(np.searchsorted(levels, s) - 1, 0, len(levels) - 2))
        t = (s - levels[i]) / (levels[i + 1] - levels[i]); t = min(max(t, 0), 1)
        out_pm[y] = stack[i][0][y] * (1 - t) + stack[i + 1][0][y] * t
        out_a[y] = stack[i][1][y] * (1 - t) + stack[i + 1][1][y] * t
    safe = np.maximum(out_a, 1e-3)[..., None] / 255.0
    layer.rgb = np.where(out_a[..., None] > 0.5, out_pm / safe, layer.rgb)
    layer.a = out_a
    layer.light = np.stack([ndi.gaussian_filter(layer.light[..., c], max(0.5, float(np.median(sig)) * 0.8)) for c in range(3)], -1)


def finalize(layer: Layer, bloom=0.6, bloom_thr=0.78, posterize=48, vignette=0.0) -> Image.Image:
    rgb = layer.rgb.copy(); a = layer.a.copy()
    lum = rgb.max(-1) / 255.0
    em = np.clip((lum - bloom_thr) / (1 - bloom_thr), 0, 1) * (a / 255.0)
    emc = rgb / 255.0 * em[..., None]
    bl = np.zeros_like(emc)
    for s, w in ((2.0, 0.55), (5.0, 0.35), (11.0, 0.25)):
        bl += np.stack([ndi.gaussian_filter(emc[..., c], s) for c in range(3)], -1) * w
    L = layer.light + bl * bloom
    pm = rgb / 255.0 * (a[..., None] / 255.0) + L
    la = np.clip(L.max(-1) * 0.95, 0, 1)
    a2 = np.clip(a / 255.0 + la * (1 - a / 255.0), 0, 1)
    out = np.where(a2[..., None] > 1e-4, pm / np.maximum(a2, 1e-4)[..., None], 0)
    out = np.clip(out, 0, 1)
    if vignette:
        d = np.hypot((XX - W / 2) / (W / 2), (YY - H * 0.55) / (H / 2))
        v = 1 - vignette * np.clip(d - 0.55, 0, 1) ** 1.5
        out = out * v[..., None]
    if posterize:
        out = np.round(out * (posterize - 1)) / (posterize - 1)
    img = np.dstack([out * 255, a2 * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(img, "RGBA")


def floor_coords(yh, vx=None, depth=1.0, scale=1.0):
    vx = W / 2 if vx is None else vx
    dy = np.maximum(YY - yh, 0.6)
    wz = depth * 40.0 / dy
    wx = (XX - vx) / dy * scale * 2.2
    return wx, wz
