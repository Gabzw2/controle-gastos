"""Infra comum dos MUNDOS 1024x448 do tema Dragao Negro (5 camadas por ambiente).

Contrato (ver cenario/MascotEnvironment.kt, object Mundo): mundo 1024x448, chao (pes) em y=392, faixa andavel x 96..928.
Camadas (altura 448): longe (512 de largura, fator 0.25), fundo (768, 0.6), chao (1024, 1.0), meio (1024, 1.0), frente (1280, 1.35).
Na tela: x_tela = x_camada - camera.x * fator (a camera mostra 320x320 do mundo).
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

import pix
from pix import hx, ramp, rect, poly, ell, line, noise

MW, MH = 1024, 448
LAYER_W = {"longe": 512, "fundo": 768, "chao": 1024, "meio": 1024, "frente": 1280}
FATOR = {"longe": 0.25, "fundo": 0.6, "chao": 1.0, "meio": 1.0, "frente": 1.35}
Y_CHAO = 392
YH = 300  # topo do piso (horizonte do palco)


def floor_tiles(L, y0, base, nrows=8, tile=88, seed=0, power=1.55, joint=0.62, hi=1.0, haze=None, x0=0, x1=None):
    """Piso de lajes: linhas horizontais (perspectiva so na altura/largura da laje), juntas escalonadas, sem ponto de fuga."""
    x1 = pix.W if x1 is None else x1
    rp = np.array(ramp(hx(base), 5), np.float32)
    ys = [y0 + (pix.H - y0) * (k / nrows) ** power for k in range(nrows + 1)]
    nz = noise(seed, 7, 3)
    for k in range(nrows):
        ya, yb = int(round(ys[k])), int(round(ys[k + 1]))
        if yb <= ya:
            continue
        tw = tile * (0.5 + 0.95 * (k + 0.5) / nrows)
        off = (k * 0.37 * tw + seed * 13) % tw
        X = pix.XX[ya:yb, x0:x1]; Y = pix.YY[ya:yb, x0:x1]
        tid = np.floor((X + off) / tw).astype(int)
        fx = ((X + off) % tw) / tw
        fy = (Y - ya) / max(1, yb - ya)
        hsh = (np.sin(tid * 127.1 + k * 311.7 + seed) * 43758.5453) % 1.0
        tone = hsh * 1.5 + 0.9 + (nz[ya:yb, x0:x1] - 0.5) * 1.4
        idx = np.clip(np.floor(tone + (pix.BAYER[ya:yb, x0:x1] - 0.5) * 0.8), 0, 3).astype(int)
        img = rp[idx]
        jn = (np.minimum(fx, 1 - fx) < 0.5 / tw * 1.2) | (fy > 1 - 1.4 / max(1, yb - ya))
        bev = ((fx < 2.2 / tw) | (fy < 1.6 / max(1, yb - ya))) & ~jn
        img[bev] = rp[np.minimum(idx + 1, 4)][bev] * hi
        img[jn] = rp[0] * joint
        L.rgb[ya:yb, x0:x1] = img; L.a[ya:yb, x0:x1] = 255; L.solid[ya:yb, x0:x1] = True
    if haze is not None:
        col, strength, depth = haze
        d = np.clip(1 - (pix.YY - y0) / depth, 0, 1) ** 1.4
        band = np.zeros((pix.H, pix.W), bool); band[int(y0):, x0:x1] = True
        k = (d * strength)[..., None]
        L.rgb = np.where(band[..., None], L.rgb * (1 - k) + np.array(hx(col), np.float32) * k, L.rgb)


def vgrad(L, m, stops):
    """Degrade vertical por paradas [(y, '#hex')...] com dither, dentro da mascara m."""
    t = pix.YY
    col = np.zeros((pix.H, pix.W, 3), np.float32)
    for (ya, ca), (yb, cb) in zip(stops[:-1], stops[1:]):
        k = np.clip((t - ya) / (yb - ya), 0, 1)
        k = np.clip(np.floor(k * 9 + (pix.BAYER - 0.5) * 0.9 + 0.5) / 9, 0, 1)
        sel = (t >= ya) & (t < yb)
        c = np.array(hx(ca), np.float32) + (np.array(hx(cb), np.float32) - np.array(hx(ca), np.float32)) * k[..., None]
        col = np.where(sel[..., None], c, col)
    col = np.where((t >= stops[-1][0])[..., None], np.array(hx(stops[-1][1]), np.float32), col)
    col = np.where((t < stops[0][0])[..., None], np.array(hx(stops[0][1]), np.float32), col)
    L.rgb[m] = col[m]; L.a[m] = 255; L.solid |= m


def build_layer(mod, nome):
    w = LAYER_W[nome]
    pix.init(w, MH)
    L = getattr(mod, nome)()
    p = mod.post()[nome]
    sig = p["blur"]
    if any(sig(y) > 0 for y in range(pix.H)):
        pix.tiltshift(L, sig)
    return pix.finalize(L, bloom=p["bloom"], vignette=p.get("vignette", 0.0))
