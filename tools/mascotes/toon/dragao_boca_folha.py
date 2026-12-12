#!/usr/bin/env python3
"""Folha de conferência dos dragões: por skin, 3/4 e frente com a boca fechada, 3/4 e frente com a mandibula a 25 graus,
e dois close-ups da cabeça com a boca aberta (perfil e 3/4).

Uso: /tmp/bvenv/bin/python dragao_boca_folha.py A.glb B.glb -o folha.png [--tam 300] [--abrir 25] [--dist 2.75]
"""
import argparse
import math
import os
import pathlib
import sys

import bpy
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import previa_toon as pt  # noqa: E402


def skin(glb, tam, abrir, amostras, cab, dist, tmp):
    sc = pt.cena(glb, tam, amostras)
    img = next(i for i in bpy.data.images if i.size[0] == 256)
    pt.ligar_texturas(img)
    mand = bpy.data.objects.get("mandibula")
    if mand is None:
        print("AVISO: sem mandibula em", glb)
    else:
        mand.rotation_mode = "XYZ"
    quadros = []
    for az, ab, cl in ((38, 0, False), (0, 0, False), (38, abrir, False), (0, abrir, False), (90, abrir, True),
                       (38, abrir, True)):
        if mand is not None:
            mand.rotation_euler.x = math.radians(ab)
        if cl:
            cam = pt.camera(sc, az, dist=1.7, alvo=(0.03, 0, cab))
        else:
            cam = pt.camera(sc, az, dist=dist, alvo=(0.0, 0, 0.50))
        arq = pathlib.Path(tmp) / f"_q_{os.getpid()}.png"
        pt.render(arq)
        quadros.append(Image.open(arq).convert("RGB").copy())
        bpy.data.objects.remove(cam)
    return quadros


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glbs", nargs="+")
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--tam", type=int, default=300)
    ap.add_argument("--abrir", type=float, default=25)
    ap.add_argument("--amostras", type=int, default=10)
    ap.add_argument("--cab", type=float, default=0.78, help="altura (y) do alvo do close-up")
    ap.add_argument("--dist", type=float, default=2.75)
    a = ap.parse_args()
    tmp = pathlib.Path(a.saida).parent
    tmp.mkdir(parents=True, exist_ok=True)
    linhas = []
    for g in a.glbs:
        q = skin(g, a.tam, a.abrir, a.amostras, a.cab, a.dist, tmp)
        bloco = Image.new("RGB", (a.tam * len(q), a.tam), (158, 173, 199))
        for i, im in enumerate(q):
            bloco.paste(im, (i * a.tam, 0))
        ImageDraw.Draw(bloco).text((6, 4), pathlib.Path(g).stem, fill=(0, 0, 0))
        linhas.append(bloco)
    folha = Image.new("RGB", (linhas[0].width, a.tam * len(linhas)))
    for i, b in enumerate(linhas):
        folha.paste(b, (0, i * a.tam))
    folha.save(a.saida)
    print("folha", a.saida, folha.size)


if __name__ == "__main__":
    main()
