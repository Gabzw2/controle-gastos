#!/usr/bin/env python3
"""Confere o rig: desenha regioes, pivos, ossos e o mapa de pesos por cima da imagem.

uso: python3 tools/mascotes/sprites/ver_rig.py [--rig negro_rig.json] [--png negro.webp] [--saida /tmp/partes]
Gera: rig_regioes.png (poligonos + pivos + pes do IK), rig_patas.png (recorte ampliado das patas), rig_pesos.png (osso dominante colorido), rig_folha.png (peso de cada osso).
"""
import argparse
import colorsys
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig_pesos as rp

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
DIR = os.path.join(RAIZ, "app/src/main/assets/mascotes/sprites/dragao")


def cor(i, n):
    r, g, b = colorsys.hsv_to_rgb(i / n, 0.85, 1.0)
    return int(r * 255), int(g * 255), int(b * 255)


def fundo(png, S):
    im = Image.open(png).convert("RGBA")
    bg = Image.new("RGBA", im.size, (200, 200, 205, 255))
    bg.alpha_composite(im)
    return bg.resize((im.width * S, im.height * S), Image.LANCZOS).convert("RGB"), im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rig", default=os.path.join(DIR, "negro_rig.json"))
    ap.add_argument("--png", default=os.path.join(DIR, "negro.webp"))
    ap.add_argument("--saida", default="/tmp/partes")
    ap.add_argument("--patas", default="80,200,310,310", help="recorte x0,y0,x1,y1 (px de arte) de rig_patas.png")
    a = ap.parse_args()
    a.patas = [int(v) for v in a.patas.split(",")]
    os.makedirs(a.saida, exist_ok=True)
    rig = rp.carregar(a.rig)
    ossos = rig["ossos"]
    n = len(ossos)
    idx = {o["nome"]: i for i, o in enumerate(ossos)}
    S = 3
    W, g = rp.pesos(rig)

    # 1) regioes e pivos
    img, _ = fundo(a.png, S)
    d = ImageDraw.Draw(img)
    for reg in rig["regioes"]:
        c = cor(idx[reg["osso"]], n)
        for poly in reg.get("poligonos", []):
            pts = [(x * S, y * S) for x, y in poly]
            d.line(pts + [pts[0]], fill=c, width=2)
        eixo = reg.get("eixo")
        if eixo:
            d.line([(x * S, y * S) for x, y in eixo], fill=c, width=2)
            for x, y in eixo:
                r = reg["raio"] * S
                d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], outline=c)
        pt = eixo[0] if eixo else reg["poligonos"][0][0]
        d.text((pt[0] * S + 4, pt[1] * S + 4), reg["osso"], fill=c)
    for i, o in enumerate(ossos):
        x, y = o["pivo"]
        c = cor(i, n)
        d.ellipse([x * S - 6, y * S - 6, x * S + 6, y * S + 6], fill=c, outline=(0, 0, 0))
        d.text((x * S + 8, y * S - 5), o["nome"], fill=(0, 0, 0))
        if o["pai"]:
            px, py = ossos[idx[o["pai"]]]["pivo"]
            d.line([(x * S, y * S), (px * S, py * S)], fill=(0, 0, 0), width=1)
        if "ponta" in o:  # pe (efetuador do IK): cruz + segmento joelho -> pe
            qx, qy = o["ponta"]
            d.line([(x * S, y * S), (qx * S, qy * S)], fill=c, width=2)
            d.line([(qx * S - 7, qy * S), (qx * S + 7, qy * S)], fill=(255, 0, 0), width=2)
            d.line([(qx * S, qy * S - 7), (qx * S, qy * S + 7)], fill=(255, 0, 0), width=2)
    img.save(os.path.join(a.saida, "rig_regioes.png"))
    # recorte ampliado das patas (conferir pivos, joelhos e pes): grade a cada 10 px de arte
    x0, y0, x1, y1 = a.patas
    z = 6
    crop = img.crop((x0 * S, y0 * S, x1 * S, y1 * S)).resize(((x1 - x0) * z, (y1 - y0) * z), Image.LANCZOS)
    dz = ImageDraw.Draw(crop)
    for v in range((x0 // 10) * 10, x1, 10):
        if v >= x0:
            dz.line([((v - x0) * z, 0), ((v - x0) * z, crop.height)], fill=(255, 255, 0), width=1)
            dz.text(((v - x0) * z + 2, 2), str(v), fill=(0, 0, 0))
    for v in range((y0 // 10) * 10, y1, 10):
        if v >= y0:
            dz.line([(0, (v - y0) * z), (crop.width, (v - y0) * z)], fill=(255, 255, 0), width=1)
            dz.text((2, (v - y0) * z + 2), str(v), fill=(0, 0, 0))
    crop.save(os.path.join(a.saida, "rig_patas.png"))

    # 2) osso dominante colorido (so onde ha alfa), mistura com a arte
    img2, im = fundo(a.png, S)
    dom = rp.dominante(W)
    alpha = np.array(im.split()[3].resize((W.shape[2], W.shape[1]), Image.BILINEAR)) > 40
    col = np.zeros((W.shape[1], W.shape[2], 3))
    for b in range(n):
        c = np.array(cor(b, n), float)
        # mistura de cores ponderada pelos pesos (mostra transicoes)
        col += W[b][..., None] * c
    cim = Image.fromarray(col.astype(np.uint8)).resize(img2.size, Image.NEAREST)
    am = Image.fromarray((alpha * 150).astype(np.uint8)).resize(img2.size, Image.NEAREST)
    img2.paste(cim, (0, 0), am)
    d = ImageDraw.Draw(img2)
    for i, o in enumerate(ossos):
        x, y = o["pivo"]
        d.ellipse([x * S - 4, y * S - 4, x * S + 4, y * S + 4], fill=(255, 255, 255), outline=(0, 0, 0))
        d.text((x * S + 6, y * S - 5), o["nome"], fill=(0, 0, 0))
    img2.save(os.path.join(a.saida, "rig_pesos.png"))

    # 3) folha: peso de cada osso (esc. de cinza) por cima da arte esmaecida
    cols = 5
    rows = (n + cols - 1) // cols
    s2 = 2
    folha = Image.new("RGB", (cols * 320 * s2 // 2, rows * 320 * s2 // 2), (30, 30, 30))
    base = Image.open(a.png).convert("RGBA")
    for b in range(n):
        tile = Image.new("RGB", (320, 320), (40, 40, 48))
        sh = Image.fromarray((W[b] * 255).astype(np.uint8)).resize((320, 320), Image.BILINEAR)
        heat = Image.merge("RGB", [sh, Image.new("L", (320, 320), 0), Image.new("L", (320, 320), 0)])
        heat = Image.merge("RGB", [sh, sh.point(lambda v: v // 3), sh.point(lambda v: v // 6)])
        tile.paste(base, (0, 0), base.split()[3].point(lambda v: v // 3))
        tile = Image.blend(tile, heat, 0.0)
        tile = Image.composite(heat, tile, sh.point(lambda v: 160 if v > 8 else 0))
        ImageDraw.Draw(tile).text((6, 6), ossos[b]["nome"], fill=(255, 255, 0))
        tile = tile.resize((320 * s2 // 2, 320 * s2 // 2))
        folha.paste(tile, ((b % cols) * 320 * s2 // 2, (b // cols) * 320 * s2 // 2))
    folha.save(os.path.join(a.saida, "rig_folha.png"))
    print("ok:", a.saida, "soma min/max:", W.sum(0).min(), W.sum(0).max())


if __name__ == "__main__":
    main()
