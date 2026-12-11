#!/usr/bin/env python3
"""Folha de contato de uma espécie (todas as skins), como o celular mostra (emissão pura + culling emulado).

Uso: /tmp/bvenv/bin/python folha_toon.py ARQ1.glb ARQ2.glb ... -o /tmp/toon_final/folhas/pato.png [--tam 384] [--celular 160]
                                         [--mip N] [--colunas K]
Cada skin vira uma linha: 3/4 e frente em --tam px e 3/4 e frente em --celular px (tamanho pequeno do app, amostragem
NEAREST). --mip N troca a rampa pelo N-ésimo nível de mipmap (filtro de caixa), para reproduzir o vazamento de cor do
sampler antigo (minFilter 9984) no tamanho de celular. Um processo Blender por vez.
"""
import argparse
import os
import pathlib
import sys

import bpy
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import previa_toon as pt  # noqa: E402


DIST = 2.75
ALVO_X = 0.05


def mip_da_imagem(img, nivel):
    w, h = img.size
    px = list(img.pixels)
    im = Image.new("RGBA", (w, h))
    # pixels do Blender: origem embaixo-esquerda, float 0..1 (linear -> usa os valores crus)
    dados = [tuple(int(round(px[(y * w + x) * 4 + c] * 255)) for c in range(4)) for y in range(h) for x in range(w)]
    im.putdata(dados)
    im = im.transpose(Image.FLIP_TOP_BOTTOM)
    pequeno = im.resize((max(1, w >> nivel), max(1, h >> nivel)), Image.BOX)
    grande = pequeno.resize((w, h), Image.BILINEAR)  # ~ amostragem entre texels do nível
    grande = grande.transpose(Image.FLIP_TOP_BOTTOM)
    img.pixels = [c / 255 for p in grande.getdata() for c in p]


def renderizar_skin(glb, tam, cel, amostras, mip):
    quadros = []
    for t in (tam, cel):
        sc = pt.cena(glb, t, amostras)
        img = next((i for i in bpy.data.images if i.size[0] == 256), None)
        if mip:
            mip_da_imagem(img, mip)
        pt.ligar_texturas(img)
        for az in (38, 0):
            cam = pt.camera(sc, az, dist=DIST, alvo=(ALVO_X, 0, 0.50))
            arq = pathlib.Path("/tmp/toon_final") / f"_q_{os.getpid()}_{t}_{az}.png"
            pt.render(arq)
            quadros.append(Image.open(arq).convert("RGB").copy())
            bpy.data.objects.remove(cam)
    return quadros


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glbs", nargs="+")
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--tam", type=int, default=384)
    ap.add_argument("--celular", type=int, default=160)
    ap.add_argument("--amostras", type=int, default=16)
    ap.add_argument("--mip", type=int, default=0)
    ap.add_argument("--colunas", type=int, default=1, help="skins por linha de folha")
    a = ap.parse_args()
    pathlib.Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    bloco_w = 2 * a.tam + 2 * a.celular
    linhas = []
    for g in a.glbs:
        q = renderizar_skin(g, a.tam, a.celular, a.amostras, a.mip)
        bloco = Image.new("RGB", (bloco_w, a.tam), pt.srgb2lin and (158, 173, 199))
        x = 0
        for im in q[:2]:
            bloco.paste(im, (x, 0)); x += a.tam
        for im in q[2:]:
            bloco.paste(im, (x, a.tam - a.celular - 4)); x += a.celular
        d = ImageDraw.Draw(bloco)
        d.text((6, 4), pathlib.Path(g).stem, fill=(0, 0, 0))
        linhas.append(bloco)
    c = a.colunas
    nl = (len(linhas) + c - 1) // c
    folha = Image.new("RGB", (bloco_w * c, a.tam * nl), (158, 173, 199))
    for i, b in enumerate(linhas):
        folha.paste(b, ((i % c) * bloco_w, (i // c) * a.tam))
    folha.save(a.saida)
    print("folha", a.saida, folha.size)


if __name__ == "__main__":
    main()
