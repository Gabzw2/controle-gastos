#!/usr/bin/env python3
"""Gera as 5 camadas PNG (longe, fundo, chao, meio, frente) dos MUNDOS 1024x448 do Dragao Negro.

Uso: /usr/bin/python3 tools/cenarios2d/gerar.py [ambiente ...]   (padrao: todos)
Saida: app/src/main/assets/cenarios2d/dragao/<ambiente>/{longe,fundo,chao,meio,frente}.png
Previa estatica (janela de 320x320 em 3 posicoes + panorama): /tmp/piloto/mundo/prev/<ambiente>_*.png
Ordem de desenho no app: longe -> fundo -> chao -> meio -> [dragao] -> frente. x_tela = x_camada - camera.x * fator.
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from PIL import Image

import mundo

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "app/src/main/assets/cenarios2d/dragao")
PREV = "/tmp/piloto/mundo/prev"
AMBIENTES = ["trabalho", "lazer", "casa", "comer"]
ORDEM = ["longe", "fundo", "chao", "meio", "frente"]


def janela(layers, camx, camy, dragon=None):
    """Composicao de uma janela 320x320 da camera (para conferir a arte)."""
    base = Image.new("RGBA", (320, 320), (0, 0, 0, 255))
    for k in ORDEM:
        f = mundo.FATOR[k]
        fy = 0.5 if k == "longe" else 1.0
        ox = int(round(camx * f)); oy = int(round(camy * fy))
        im = layers[k]
        crop = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
        crop.paste(im, (-ox, -oy))
        if k == "frente" and dragon is not None:
            base.alpha_composite(dragon)
        base.alpha_composite(crop)
    return base


def dragao(camx, camy, alt=0, esc=0.55, wx=None):
    p = os.path.join(ROOT, "app/src/main/assets/mascotes/sprites/dragao/negro.png")
    d = Image.open(p).convert("RGBA")
    lado = int(320 * esc)
    d = d.resize((lado, lado), Image.LANCZOS)
    wx = camx + 160 if wx is None else wx
    out = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
    out.paste(d, (int(wx - camx - 160 * esc), int(mundo.Y_CHAO - alt - 300 * esc - camy)), d)
    return out


def main():
    alvo = sys.argv[1:] or AMBIENTES
    os.makedirs(PREV, exist_ok=True)
    for nome in alvo:
        mod = importlib.import_module("amb_" + nome)
        layers = {}
        for k in ORDEM:
            layers[k] = mundo.build_layer(mod, k)
        d = os.path.join(OUT, nome)
        os.makedirs(d, exist_ok=True)
        for k, im in layers.items():
            im.save(os.path.join(d, k + ".png"), optimize=True)
        for i, cx in enumerate((0, 352, 704)):
            janela(layers, cx, 128, dragao(cx, 128, wx=cx + 160)).resize((640, 640), Image.NEAREST).convert("RGB").save(os.path.join(PREV, f"{nome}_j{i}.png"))
        janela(layers, 352, 0, dragao(352, 0, alt=230)).resize((640, 640), Image.NEAREST).convert("RGB").save(os.path.join(PREV, f"{nome}_voo.png"))
        # panorama (camera em y=0..448 inteiro, fator 1 para tudo, so conferencia)
        pan = Image.new("RGBA", (mundo.MW, mundo.MH), (0, 0, 0, 255))
        for k in ORDEM:
            f = mundo.FATOR[k]
            im = layers[k]
            if k in ("longe", "fundo", "frente"):
                sx = (mundo.MW - 0) / max(1, im.width)  # esticado so para a conferencia
                im = im.resize((mundo.MW, mundo.MH), Image.LANCZOS)
            pan.alpha_composite(im)
        pan.convert("RGB").save(os.path.join(PREV, f"{nome}_pan.png"))
        print("ok", nome)


if __name__ == "__main__":
    main()
