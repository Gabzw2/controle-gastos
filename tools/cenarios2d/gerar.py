#!/usr/bin/env python3
"""Gera as camadas PNG dos cenarios HD-2D (320x320) do tema Dragao Negro.

Uso: /usr/bin/python3 tools/cenarios2d/gerar.py [ambiente ...]   (padrao: todos)
Saida: app/src/main/assets/cenarios2d/dragao/<ambiente>/{bg,chao,meio,frente}.png
Ordem de desenho no app: bg -> chao -> meio -> [mascote] -> frente.
Previa estatica (com a silhueta do dragao): /tmp/piloto/cenarios/prev_<ambiente>.png
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np
from PIL import Image

import pix

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "app/src/main/assets/cenarios2d/dragao")
PREV = "/tmp/piloto/cenarios"
SPRITE = os.path.join(ROOT, "app/src/main/assets/mascotes/sprites/dragao/negro.png")
AMBIENTES = ["trabalho", "lazer", "casa", "comer"]
ORDEM = ["bg", "chao", "meio", "frente"]


def build(nome):
    mod = importlib.import_module("amb_" + nome)
    params = mod.post()
    out = {}
    for key in ORDEM:
        L = getattr(mod, {"bg": "bg", "chao": "chao", "meio": "meio", "frente": "frente"}[key])()
        p = params[key]
        if key in ("meio",) and hasattr(mod, "OUTLINE_MEIO"):
            pass
        sig = p["blur"]
        if any(sig(y) > 0 for y in range(pix.H)):
            pix.tiltshift(L, sig)
        img = pix.finalize(L, bloom=p["bloom"], vignette=p.get("vignette", 0.0))
        out[key] = img
    return out


def composite(layers, dragon=True):
    base = Image.new("RGBA", (pix.W, pix.H), (0, 0, 0, 255))
    for k in ("bg", "chao", "meio"):
        base.alpha_composite(layers[k])
    if dragon and os.path.exists(SPRITE):
        d = Image.open(SPRITE).convert("RGBA")
        s = 0.72
        d = d.resize((int(320 * s), int(320 * s)), Image.LANCZOS)
        # pes do sprite em (160, 300) -> pes do cenario (160, 280)
        base.alpha_composite(d, (int(160 - 160 * s), int(280 - 300 * s)))
    base.alpha_composite(layers["frente"])
    return base


def main():
    alvo = sys.argv[1:] or AMBIENTES
    os.makedirs(PREV, exist_ok=True)
    for nome in alvo:
        layers = build(nome)
        d = os.path.join(OUT, nome)
        os.makedirs(d, exist_ok=True)
        for k, im in layers.items():
            im.save(os.path.join(d, k + ".png"), optimize=True)
        composite(layers, dragon=False).resize((640, 640), Image.NEAREST).convert("RGB").save(os.path.join(PREV, f"prev_{nome}_sem.png"))
        comp = composite(layers)
        comp.resize((640, 640), Image.NEAREST).convert("RGB").save(os.path.join(PREV, f"prev_{nome}.png"))
        print("ok", nome)


if __name__ == "__main__":
    main()
