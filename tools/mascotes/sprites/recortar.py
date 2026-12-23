#!/usr/bin/env python3
"""Transforma uma ilustracao com fundo branco nos arquivos de sprite (ver LEIAME.md)."""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

PADRAO_SAIDA = "app/src/main/assets/mascotes/sprites"


# ---------------------------------------------------------------- grade
def _divisao(brancos, centro_n):
    """brancos: bool por linha/coluna (True = toda branca). Devolve o corte."""
    n = len(brancos)
    lo, hi = int(n * 0.3), int(n * 0.7)
    melhor, ini = None, None
    runs = []
    for i in range(lo, hi + 1):
        if i < hi and brancos[i]:
            if ini is None:
                ini = i
        else:
            if ini is not None:
                runs.append((ini, i))
                ini = None
    if runs:
        # corrida mais larga; empate -> a mais proxima do centro
        melhor = max(runs, key=lambda r: ((r[1] - r[0]), -abs((r[0] + r[1]) / 2 - n / 2)))
        return (melhor[0] + melhor[1]) // 2
    return centro_n // 2


def recortar_quadrante(img, q):
    a = np.asarray(img.convert("RGB")).astype(int)
    branco = (a.min(axis=2) >= 240)
    cx = _divisao(branco.all(axis=0), img.width)
    cy = _divisao(branco.all(axis=1), img.height)
    caixas = [(0, 0, cx, cy), (cx, 0, img.width, cy), (0, cy, cx, img.height), (cx, cy, img.width, img.height)]
    return img.crop(caixas[q]), (cx, cy)


# ---------------------------------------------------------------- fundo
def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def remover_fundo(rgb, tol=26, sombra=False):
    """Devolve (alfa float 0..1, rgb descontaminado float)."""
    a = rgb.astype(np.float32)
    mx = (255 - a).max(axis=2)
    cand = mx <= tol
    if sombra:  # cinza claro pouco saturado tambem conta como fundo (sombra de chao)
        sat = a.max(axis=2) - a.min(axis=2)
        cand |= (sat < 14) & (a.min(axis=2) > 170)
    lab, n = ndi.label(cand)
    borda = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fundo = np.isin(lab, list(borda)) if borda else np.zeros_like(cand)
    fg = ~fundo
    # buracos de fundo cercados pela silhueta (ex.: dentro da curva da cauda): so os grandes;
    # brancos pequenos (dentes, brilho dos olhos) ficam
    lim_buraco = max(120, int(0.0015 * fg.sum()))
    labc, nc = ndi.label(cand)
    for i in range(1, nc + 1):
        if i in borda:
            continue
        m = labc == i
        if m.sum() >= lim_buraco:
            fg[ndi.binary_dilation(m, iterations=0 + 1) & cand] = False
    # ilhas pequenas
    lab, n = ndi.label(fg, structure=np.ones((3, 3)))
    if n > 1:
        areas = ndi.sum(fg, lab, range(1, n + 1))
        lim = max(20, 0.0015 * areas.max())
        for i, ar in enumerate(areas, 1):
            if ar < lim:
                fg[lab == i] = False
    # a borda antialiasada ja vem misturada com branco: erode 1 px e suaviza o alfa
    er = ndi.binary_erosion(fg, iterations=1, border_value=0)
    alfa = ndi.gaussian_filter(er.astype(np.float32), 0.7)
    alfa = np.where(fg, np.clip(alfa * 1.15, 0, 1), 0)
    alfa[~fg] = 0
    # cor: descontamina com a formula e, onde a mistura e forte, usa a cor do interior mais proximo
    interior = ndi.binary_erosion(er, iterations=2, border_value=1)
    idx = ndi.distance_transform_edt(~interior, return_distances=False, return_indices=True)
    viz = a[idx[0], idx[1]]
    af = np.maximum(alfa, 1e-3)[..., None]
    des = np.clip((a - (1 - af) * 255.0) / af, 0, 255)
    banda = (~interior)[..., None]
    cor = np.where(banda, viz, a)
    # na banda, usa a formula mas nunca mais clara que a cor do interior vizinho +12
    cor = np.where(banda, np.minimum(des, viz + 12) * 0.5 + viz * 0.5, cor)
    return alfa, cor


# ---------------------------------------------------------------- recorte/escala
def pe_linha(alfa, minpx=3):
    cont = (alfa > 0.5).sum(axis=1)
    ys = np.where(cont >= minpx)[0]
    return int(ys.max())


def montar(alfa, cor, tam, pe_y, margem=8):
    ys, xs = np.where(alfa > 0.02)
    y1 = pe_linha(alfa) + 1
    y0, x0, x1 = ys.min(), xs.min(), xs.max() + 1
    rgba = np.dstack([cor, alfa * 255.0]).astype(np.float32)[y0:y1, x0:x1]
    h, w = rgba.shape[:2]
    esc = min((tam - 2 * margem) / w, (pe_y - margem) / h)
    nw, nh = max(1, round(w * esc)), max(1, round(h * esc))
    pm = rgba.copy()
    pm[..., :3] *= pm[..., 3:4] / 255.0
    canais = []
    for c in range(4):
        canais.append(np.asarray(Image.fromarray(pm[..., c], "F").resize((nw, nh), Image.LANCZOS)))
    pm = np.dstack(canais)
    al = np.clip(pm[..., 3], 0, 255)
    col = np.where(al[..., None] > 0.5, pm[..., :3] / np.maximum(al[..., None] / 255.0, 1e-3), 0)
    col = np.clip(col, 0, 255)
    pm = np.dstack([col, al])
    tela = np.zeros((tam, tam, 4), np.float32)
    ox = (tam - nw) // 2
    oy = pe_y + 1 - nh
    sy0, sx0 = max(0, -oy), max(0, -ox)
    dy0, dx0 = max(0, oy), max(0, ox)
    hh, ww = min(nh - sy0, tam - dy0), min(nw - sx0, tam - dx0)
    tela[dy0:dy0 + hh, dx0:dx0 + ww] = pm[sy0:sy0 + hh, sx0:sx0 + ww]
    # garante pes exatamente em pe_y: remove ruido abaixo
    tela[pe_y + 1:] = 0
    return tela


# ---------------------------------------------------------------- rim
def gerar_rim(alfa, faixa=5.0):
    """alfa 0..1 (tam x tam) -> RGBA branco com alfa = intensidade da borda interna."""
    s = ndi.gaussian_filter(alfa, 1.5)
    gy, gx = np.gradient(s)
    n = np.hypot(gx, gy) + 1e-6
    nx, ny = -gx / n, -gy / n  # normal para fora
    luz = np.array([-0.45, -0.89])  # de cima e de tras (personagem olha para a direita)
    dot = np.clip(nx * luz[0] + ny * luz[1], 0, 1)
    peso = 0.35 + 0.65 * dot
    # a normal so vale na borda: propaga o peso do pixel de borda mais proximo
    dist = ndi.distance_transform_edt(alfa > 0.5)
    borda = (dist > 0) & (dist <= 1.5)
    idx = ndi.distance_transform_edt(~borda, return_distances=False, return_indices=True)
    peso = peso[idx[0], idx[1]]
    inten = np.clip(1 - (dist - 0.5) / faixa, 0, 1) ** 1.3
    inten = np.where(alfa > 0.5, inten, 0) * peso
    inten = np.clip(inten * 1.1, 0, 1) * np.clip(alfa * 1.0, 0, 1)
    out = np.zeros(alfa.shape + (4,), np.uint8)
    out[..., :3] = 255
    out[..., 3] = (inten * 255).astype(np.uint8)
    return out


# ---------------------------------------------------------------- olhos
def detectar_olhos(spr, cor_hex=None, caixa=None):
    """spr: RGBA uint8. Devolve (mascara bool, bbox ou None)."""
    rgb = spr[..., :3].astype(np.float32)
    al = spr[..., 3] > 200
    tam = spr.shape[0]
    if caixa:
        x0, y0, x1, y1 = caixa
        m = np.zeros(al.shape, bool)
        m[y0:y1 + 1, x0:x1 + 1] = al[y0:y1 + 1, x0:x1 + 1]
        # na caixa forcada, so pixels claros/saturados (nao a pele escura em volta)
        mx, mn = rgb.max(axis=2), rgb.min(axis=2)
        sat = (mx - mn) / np.maximum(mx, 1)
        m &= (sat > 0.35) & (mx > 110) | (mx > 200)
        return m, bbox(m)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    if cor_hex:
        alvo = np.array(hex_rgb(cor_hex), np.float32)
        d = np.sqrt(((rgb - alvo) ** 2).sum(axis=2))
        cand = (d < 95) & (sat > 0.3) & (mx > 120)
    else:
        # sem cor de referencia: muito saturado e brilhante, fora de roxo/violeta (asas, runas)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        d = np.maximum(mx - mn, 1e-3)
        h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
        violeta = (h > 225) & (h < 345)
        cand = (sat > 0.6) & (mx > 190) & ~violeta
    cand &= al
    ys, xs = np.where(al)
    topo, base = ys.min(), ys.max()
    cand[topo + int((base - topo) * 0.55):] = False  # so metade de cima
    lab, n = ndi.label(cand, structure=np.ones((3, 3)))
    if n == 0:
        return np.zeros(al.shape, bool), None
    areas = ndi.sum(cand, lab, range(1, n + 1))
    comps = []
    for i, ar in enumerate(areas, 1):
        if ar < 6 or ar > 0.01 * tam * tam:
            continue
        cy, cx = ndi.center_of_mass(lab == i)
        # preferencia pelas manchas que tem "miolo": pixels brilhantes e saturados + escuro em volta
        comps.append((i, ar, cy, cx))
    if not comps:
        return np.zeros(al.shape, bool), None
    maior = max(comps, key=lambda c: c[1])
    ids = [maior[0]]
    for c in comps:
        if c[0] != maior[0] and c[1] >= 0.35 * maior[1] and np.hypot(c[2] - maior[2], c[3] - maior[3]) < 70:
            ids.append(c[0])
    m = np.isin(lab, ids)
    m = ndi.binary_dilation(m, iterations=1) & al
    m = ndi.binary_fill_holes(m)
    # casco convexo de cada olho (cobre a pupila escura e recortes do contorno)
    from scipy.spatial import ConvexHull
    out = Image.new("L", (al.shape[1], al.shape[0]), 0)
    lab2, n2 = ndi.label(m)
    for i in range(1, n2 + 1):
        ys, xs = np.where(lab2 == i)
        pts = np.stack([xs, ys], 1)
        if len(pts) >= 3:
            try:
                h = pts[ConvexHull(pts).vertices]
                ImageDraw.Draw(out).polygon([tuple(map(int, q)) for q in h], fill=255)
            except Exception:
                pass
    m = (np.asarray(out) > 0) & al
    return m, bbox(m)


def bbox(m):
    ys, xs = np.where(m)
    if len(ys) == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


# ---------------------------------------------------------------- cabeca
def estimar_cabeca(alfa_u8, caixa):
    x0, y0, x1, y1 = caixa
    h = y1 - y0 + 1
    larg = (alfa_u8[y0:y1 + 1] > 128).sum(axis=1).astype(np.float32)
    larg = ndi.uniform_filter1d(larg, 5)
    a, b = int(h * 0.25), int(h * 0.55)
    return int(y0 + a + np.argmin(larg[a:b + 1]))


# ---------------------------------------------------------------- previa
def previa(path, spr, rim, olhos, info):
    tam = spr.width
    def sobre(cor, img=spr):
        f = Image.new("RGBA", (tam, tam), cor)
        f.alpha_composite(img)
        return f.convert("RGB")
    p_preto, p_mag, p_branco = sobre((0, 0, 0, 255)), sobre((255, 0, 255, 255)), sobre((255, 255, 255, 255))
    d = ImageDraw.Draw(p_branco)
    x0, y0, x1, y1 = info["caixa"]
    d.rectangle([x0, y0, x1, y1], outline=(255, 0, 0))
    d.line([0, info["peY"], tam, info["peY"]], fill=(0, 160, 0))
    d.line([0, info["cabecaY"], tam, info["cabecaY"]], fill=(0, 0, 255))
    if info["olhos"]:
        d.rectangle(info["olhos"], outline=(255, 128, 0))
    cinza = Image.new("RGBA", (tam, tam), (40, 40, 40, 255))
    p_rim = sobre((0, 0, 0, 255), rim)
    p_olhos = sobre((60, 60, 60, 255), olhos)
    # rim sobre o sprite
    comb = sobre((20, 20, 40, 255))
    r = rim.copy()
    r.putalpha(r.getchannel("A").point(lambda v: int(v * 0.9)))
    c2 = Image.new("RGBA", (tam, tam), (20, 20, 40, 255))
    c2.alpha_composite(spr)
    c2.alpha_composite(r)
    painel = [p_preto, p_mag, p_branco, p_rim, p_olhos, c2.convert("RGB")]
    nomes = ["preto", "magenta", "branco+caixa/pe/cabeca/olhos", "rim", "olhos", "sprite+rim"]
    W = tam * 2
    tela = Image.new("RGB", (W * 3, W * 2), (90, 90, 90))
    dt = ImageDraw.Draw(tela)
    for i, (im, nm) in enumerate(zip(painel, nomes)):
        x, y = (i % 3) * W, (i // 3) * W
        tela.paste(im.resize((W, W), Image.NEAREST), (x, y))
        dt.text((x + 6, y + 4), nm, fill=(255, 255, 0))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tela.save(path)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--grade")
    ap.add_argument("--quadrante", type=int, choices=[0, 1, 2, 3])
    ap.add_argument("--imagem")
    ap.add_argument("--especie", required=True)
    ap.add_argument("--skin", required=True)
    ap.add_argument("--saida", default=PADRAO_SAIDA)
    ap.add_argument("--espelhar", action="store_true", help="o personagem olha para a esquerda")
    ap.add_argument("--pe-y", type=int, default=300)
    ap.add_argument("--tam", type=int, default=320)
    ap.add_argument("--provisorio", action="store_true")
    ap.add_argument("--tolerancia", type=int, default=26, help="tolerancia do branco (0-255)")
    ap.add_argument("--sem-sombra", action="store_true", help="remove sombra de chao cinza claro")
    ap.add_argument("--olhos-cor")
    ap.add_argument("--olhos-caixa", help="x0,y0,x1,y1 no sprite final")
    ap.add_argument("--cabeca-y", type=int)
    ap.add_argument("--previa", default="/tmp/piloto/recorte")
    a = ap.parse_args()

    if bool(a.grade) == bool(a.imagem):
        ap.error("use --grade com --quadrante OU --imagem")
    if a.grade:
        if a.quadrante is None:
            ap.error("--grade exige --quadrante")
        img, cortes = recortar_quadrante(Image.open(a.grade), a.quadrante)
        print("grade: cortes em", cortes)
    else:
        img = Image.open(a.imagem)
    if img.mode == "RGBA":  # compoe sobre branco
        f = Image.new("RGBA", img.size, (255, 255, 255, 255))
        f.alpha_composite(img)
        img = f
    rgb = np.asarray(img.convert("RGB"))
    if a.espelhar:
        rgb = rgb[:, ::-1]
    alfa, cor = remover_fundo(rgb, a.tolerancia, a.sem_sombra)
    tela = montar(alfa, cor, a.tam, a.pe_y)
    spr = np.clip(tela + 0.5, 0, 255).astype(np.uint8)
    spr[..., :3][spr[..., 3] == 0] = 0
    al_u8 = spr[..., 3]
    caixa = bbox(al_u8 > 8)
    rim = gerar_rim(al_u8.astype(np.float32) / 255.0)
    caixa_o = [int(v) for v in a.olhos_caixa.split(",")] if a.olhos_caixa else None
    mo, bo = detectar_olhos(spr, a.olhos_cor, caixa_o)
    olhos = np.zeros_like(spr)
    olhos[mo] = spr[mo]
    cab = a.cabeca_y if a.cabeca_y is not None else estimar_cabeca(al_u8, caixa)
    info = {"versao": 3, "tam": a.tam, "peY": a.pe_y, "caixa": caixa, "olhos": bo,
            "cabecaY": cab, "provisorio": bool(a.provisorio)}

    d = os.path.join(a.saida, a.especie)
    os.makedirs(d, exist_ok=True)
    S = Image.fromarray(spr, "RGBA")
    R = Image.fromarray(rim, "RGBA")
    O = Image.fromarray(olhos, "RGBA")
    S.save(os.path.join(d, a.skin + ".webp"), "WEBP", lossless=True, quality=100, method=6, exact=True)
    R.save(os.path.join(d, a.skin + "_rim.webp"), "WEBP", lossless=True, quality=100, method=6, exact=True)
    O.save(os.path.join(d, a.skin + "_olhos.webp"), "WEBP", lossless=True, quality=100, method=6, exact=True)
    with open(os.path.join(d, a.skin + ".json"), "w") as fh:
        json.dump(info, fh, separators=(",", ":"))
    previa(os.path.join(a.previa, "check_%s.png" % a.skin), S, R, O, info)
    print(json.dumps(info))
    if bo is None:
        print("AVISO: olhos nao detectados; use --olhos-cor ou --olhos-caixa", file=sys.stderr)


if __name__ == "__main__":
    main()
