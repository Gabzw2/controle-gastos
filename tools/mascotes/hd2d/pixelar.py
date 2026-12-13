#!/usr/bin/env python3
"""HD-2D, etapa 2 (numpy/Pillow): transforma os passes de render_passes.py em pixel art estilo 16/32 bits.

- cor: moda do albedo em cada bloco SUPERxSUPER (não mistura cores; as fitas de tinta do toon somem)
- sombreado em 4 tons por cor com mudança de matiz (luz quente, sombra fria arroxeada) a partir da normal
- pontilhado (dithering) Bayer só na faixa de transição entre tons
- contorno escuro SELETIVO: tom mais escuro da própria cor (nunca preto chapado), mais claro do lado da luz;
  linhas internas só onde uma peça passa na frente de outra (salto de profundidade)
- máscara de luz de recorte (rim) separada: o app/pagina pinta de dourado ou ciano e aplica brilho
- limpeza: pixels órfãos e buracos de 1 pixel

Uso: python3 pixelar.py PASSES_DIR RAMPA.png SAIDA_DIR [--super 6]
Saída: SAIDA/<clipe>.png (tira horizontal de quadros), SAIDA/<clipe>_rim.png, SAIDA/sprite.json
"""
import argparse, colorsys, json, pathlib
import numpy as np
from PIL import Image

L = np.array([-0.66, 0.55, 0.50]); L = L / np.linalg.norm(L)
BAYER = np.array([[0, 2], [3, 1]]) / 4.0
TONS = (0.66, 0.36, 0.02)  # limites n·L: realce | base | sombra | sombra funda


def hls_mix(h, alvo, t):
    d = ((alvo - h + 0.5) % 1.0) - 0.5
    return (h + d * t) % 1.0


def rampa_tons(rgb):
    r, g, b = (np.array(rgb) / 255.0)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    s = min(1.0, s * 1.18 + 0.03) if s > 0.05 else s  # HD-2D: cores um pouco mais vivas
    out = []
    for dl, alvo, th, ds in ((+0.13, 0.14, 0.10, -0.04), (0, h, 0, 0), (-0.13, 0.70, 0.12, +0.06), (-0.24, 0.74, 0.20, +0.10)):
        l2 = min(0.97, max(0.04, l + dl * (0.75 + 0.5 * (1 - abs(l - 0.5) * 2)) if dl else l))
        if dl > 0 and l < 0.25:
            l2 = l + 0.10  # cores muito escuras ainda ganham realce visível
        h2 = hls_mix(h, alvo, th) if s > 0.06 or dl < 0 else h
        s2 = min(1.0, max(0.0, s + ds + (0.10 if dl < 0 and s < 0.08 else 0)))  # branco/cinza: sombra lavanda
        out.append(tuple(int(round(c * 255)) for c in colorsys.hls_to_rgb(h2, l2, s2)))
    return out


def ler_rampa(caminho):
    im = np.asarray(Image.open(caminho).convert("RGB"))
    H = im.shape[0]
    linhas = {}
    for r in range(32):
        y = H - 1 - (r * (H // 32) + (H // 64))
        base = tuple(int(v) for v in im[y, 200])
        plano = tuple(im[y, 40]) == tuple(im[y, 250])
        linhas[base] = plano
    return linhas


def quadro(pa, pn, pz, S, planos):
    a = np.asarray(Image.open(pa).convert("RGBA"))
    n = np.asarray(Image.open(pn).convert("RGB")).astype(np.float32) / 255 * 2 - 1
    z = np.asarray(Image.open(pz)).astype(np.float32)
    if z.ndim == 3:
        z = z[..., 0]
    z = z / z.max() if z.max() > 0 else z
    R = a.shape[0]; C = R // S
    cheio = a[..., 3] > 127
    mag = (a[..., 0] > 240) & (a[..., 1] < 20) & (a[..., 2] > 240)
    blk = lambda x: x.reshape(C, S, C, S, *x.shape[2:]).swapaxes(1, 2).reshape(C, C, S * S, *x.shape[2:])
    cb, mb = blk(cheio), blk(mag)
    cov = cb.mean(-1)
    op = cov >= 0.45
    code = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]
    kb = blk(code)
    alb = np.zeros((C, C), np.int64); tinta = np.zeros((C, C), bool)
    for y, x in zip(*np.nonzero(op)):
        v = kb[y, x][cb[y, x] & ~mb[y, x]]
        if v.size == 0:
            tinta[y, x] = True; continue
        u, c = np.unique(v, return_counts=True); alb[y, x] = u[c.argmax()]
    nb = blk(n); zb = blk(z)
    w = cb[..., None].astype(np.float32)
    nm = (nb * w).sum(2) / np.maximum(w.sum(2), 1)
    nm /= np.maximum(np.linalg.norm(nm, axis=-1, keepdims=True), 1e-6)
    zm = np.where(cb, zb, 0).max(-1)
    # tinta pura: herda a cor do vizinho mais comum
    for y, x in zip(*np.nonzero(tinta)):
        viz = [alb[y + dy, x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
               if 0 <= y + dy < C and 0 <= x + dx < C and op[y + dy, x + dx] and not tinta[y + dy, x + dx]]
        if viz:
            u, c = np.unique(viz, return_counts=True); alb[y, x] = u[c.argmax()]
        else:
            op[y, x] = False
    # limpeza: órfãos fora, buracos dentro
    P = np.pad(op, 1)
    vz = sum(np.roll(np.roll(P, dy, 0), dx, 1) for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)))[1:-1, 1:-1]
    op &= vz >= 2
    return op, alb, nm, zm


def sombrear(op, alb, nm, zm, planos, rampas, cache):
    C = op.shape[0]
    img = np.zeros((C, C, 4), np.uint8)
    ndl = (nm @ L)
    ndl = ndl * 0.85 + 0.15 * nm[..., 1]  # um pouco de luz de cima (céu)
    tom = np.zeros((C, C), int)
    for i, lim in enumerate(TONS):
        tom += (ndl < lim)
    # pontilhado na faixa de transição
    yy, xx = np.mgrid[0:C, 0:C]
    bay = BAYER[yy % 2, xx % 2]
    for i, lim in enumerate(TONS):
        faixa = np.abs(ndl - lim) < 0.045
        tom = np.where(faixa & (ndl < lim) & (bay < 0.5), i, tom)
    for y, x in zip(*np.nonzero(op)):
        c = int(alb[y, x]); rgb = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
        if planos.get(rgb, False) or max(rgb) < 12:
            img[y, x] = (*rgb, 255); continue
        if rgb not in cache:
            cache[rgb] = rampa_tons(rgb)
        img[y, x] = (*cache[rgb][tom[y, x]], 255)
    # linhas internas: atrás de um salto de profundidade (outra peça na frente)
    dz = 0.035
    lin = np.zeros_like(op)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        q = np.roll(np.roll(zm, -dy, 0), -dx, 1); qo = np.roll(np.roll(op, -dy, 0), -dx, 1)
        lin |= op & qo & (q - zm > dz)
    for y, x in zip(*np.nonzero(lin)):
        c = int(alb[y, x]); rgb = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
        if planos.get(rgb, False):
            continue
        t = cache.setdefault(rgb, rampa_tons(rgb))[3]
        img[y, x, :3] = [int(v * 0.72) for v in t]
    # contorno externo seletivo
    out = img.copy()
    luz_lado = {(-1, 0): 0.80, (0, -1): 0.85, (1, 0): 0.55, (0, 1): 0.55}  # vizinho acima/esquerda = lado da luz
    for y, x in zip(*np.nonzero(~op)):
        best = None
        for (dy, dx), f in luz_lado.items():
            yy2, xx2 = y + dy, x + dx
            if 0 <= yy2 < C and 0 <= xx2 < C and op[yy2, xx2]:
                c = int(alb[yy2, xx2]); rgb = ((c >> 16) & 255, (c >> 8) & 255, c & 255)
                fundo = cache.setdefault(rgb, rampa_tons(rgb))[3] if not planos.get(rgb, False) else rgb
                cor = tuple(int(v * f * 0.62 + k * (1 - f * 0.62)) for v, k in zip(fundo, (14, 10, 24)))
                if best is None or sum(cor) < sum(best):
                    best = cor
        if best is not None:
            out[y, x] = (*best, 255)
    # máscara de luz de recorte: borda do lado oposto à luz principal (direita / costas)
    rim = np.zeros((C, C), np.uint8)
    for y, x in zip(*np.nonzero(op)):
        if x + 1 < C and not op[y, x + 1] and nm[y, x, 0] > 0.15:
            rim[y, x] = 255
            if x + 2 < C and nm[y, x, 0] > 0.55 and op[y, x - 1]:
                rim[y, x - 1] = 120
        elif y - 1 >= 0 and not op[y - 1, x] and nm[y, x, 0] > 0.35:
            rim[y, x] = 170
    return out, rim


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("passes"); ap.add_argument("rampa"); ap.add_argument("saida")
    ap.add_argument("--super", type=int, default=6)
    a = ap.parse_args()
    P, O = pathlib.Path(a.passes), pathlib.Path(a.saida); O.mkdir(parents=True, exist_ok=True)
    meta = json.loads((P / "meta.json").read_text())
    planos = ler_rampa(a.rampa)
    cache = {}
    info = {"cel": meta["cel"], "fps": meta["fps"], "clipes": {}}
    for nome, m in meta["clipes"].items():
        quadros, rims = [], []
        for k in range(m["quadros"]):
            op, alb, nm, zm = quadro(P / nome / f"{k:02d}_a.png", P / nome / f"{k:02d}_n.png", P / nome / f"{k:02d}_z.png", a.super, planos)
            img, rim = sombrear(op, alb, nm, zm, planos, None or {}, cache)
            quadros.append(img); rims.append(rim)
        C = meta["cel"]
        Image.fromarray(np.concatenate(quadros, 1)).save(O / f"{nome}.png")
        Image.fromarray(np.concatenate(rims, 1), "L").save(O / f"{nome}_rim.png")
        info["clipes"][nome] = {"quadros": m["quadros"], "dur": m["dur"]}
        print(nome, m["quadros"])
    (O / "sprite.json").write_text(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
