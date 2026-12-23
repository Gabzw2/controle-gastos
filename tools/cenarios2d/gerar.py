#!/usr/bin/env python3
"""Gera as 5 camadas WebP (longe, fundo, chao, meio, frente) dos 4 ambientes de um TEMA + metadados json.

Uso:
  /usr/bin/python3 tools/cenarios2d/gerar.py --tema dragao_fogo            # os 4 ambientes
  /usr/bin/python3 tools/cenarios2d/gerar.py --tema dragao_fogo --amb lazer [--amb casa ...]
  /usr/bin/python3 tools/cenarios2d/gerar.py --tema dragao_fogo --so-panorama   # so remonta os previews dos webp ja gerados
  /usr/bin/python3 tools/cenarios2d/gerar.py --lista                       # temas disponiveis

Saida:
  app/src/main/assets/cenarios2d/<tema>/<amb>/{longe,fundo,chao,meio,frente}.webp
  tools/cenarios2d/meta/<tema>.json   (luzes, fontes de luz, emissores, vivos: gerar_kotlin.py converte para CenarioTemas.kt)
  /tmp/fase2/cenas/<tema>/<amb>_{j0,j1,j2,voo}.png  e  /tmp/fase2/cenas/panorama_<tema>.png (4 ambientes empilhados + silhueta)
Ordem de desenho no app: longe -> fundo -> chao -> meio -> [mascote] -> frente.  x_tela = x_camada - camera.x * fator.
O tema dragao_negro (piloto) tem codigo proprio (amb_*.py) e e tratado como legado: gerar.py --tema dragao_negro
regera os webp dele (os metadados dele estao escritos a mao em MascotEnvironment.kt).
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np
from PIL import Image

import kit
import mundo

PREV = os.environ.get("CENAS_OUT", "/tmp/fase2/cenas")
SPRITE = os.path.join(kit.ROOT, "app/src/main/assets/mascotes/sprites/dragao/negro.webp")


def carregar_tema(tema):
    return importlib.import_module("temas." + tema)


def _construir_negro(amb):
    mod = importlib.import_module("amb_" + amb)
    out = {}
    for k in kit.ORDEM:
        out[k] = mundo.build_layer(mod, k)
    return out


def janela(layers, camx, camy, dragon=None):
    base = Image.new("RGBA", (320, 320), (0, 0, 0, 255))
    for k in kit.ORDEM:
        f = mundo.FATOR[k]
        fy = 0.5 if k == "longe" else 1.0
        ox = int(round(camx * f)); oy = int(round(camy * fy))
        crop = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
        crop.paste(layers[k], (-ox, -oy))
        if k == "frente" and dragon is not None:
            base.alpha_composite(dragon)
        base.alpha_composite(crop)
    return base


def silhueta(esc=0.55, cor=(8, 6, 16), alfa=0.78):
    d = Image.open(SPRITE).convert("RGBA")
    d = d.resize((int(320 * esc), int(320 * esc)), Image.LANCZOS)
    a = np.asarray(d)[..., 3].astype(np.float32) * alfa
    out = np.zeros((d.height, d.width, 4), np.uint8)
    out[..., 0], out[..., 1], out[..., 2] = cor
    out[..., 3] = a.astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def dragao_em(camx, camy, wx, alt=0, esc=0.55, real=False):
    p = silhueta(esc) if not real else Image.open(SPRITE).convert("RGBA").resize((int(320 * esc), int(320 * esc)), Image.LANCZOS)
    out = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
    out.alpha_composite(p, (int(wx - camx - 160 * esc), int(mundo.Y_CHAO - alt - 300 * esc - camy)))
    return out


def panorama_amb(layers):
    pan = Image.new("RGBA", (mundo.MW, mundo.MH), (0, 0, 0, 255))
    for k in kit.ORDEM:
        im = layers[k]
        if k in ("longe", "fundo", "frente"):
            im = im.resize((mundo.MW, mundo.MH), Image.LANCZOS)
        pan.alpha_composite(im)
    return pan


def ler_webp(tema, amb):
    d = os.path.join(kit.ASSETS, tema, amb)
    return {k: Image.open(os.path.join(d, k + ".webp")).convert("RGBA") for k in kit.ORDEM}


def previews(tema, amb, layers):
    os.makedirs(os.path.join(PREV, tema), exist_ok=True)
    for i, cx in enumerate((0, 352, 704)):
        janela(layers, cx, 128, dragao_em(cx, 128, cx + 160, real=True)).resize((640, 640), Image.NEAREST).convert("RGB").save(os.path.join(PREV, tema, f"{amb}_j{i}.png"))
    pan = panorama_amb(layers)
    pan.alpha_composite(silhueta(), (int(512 - 160 * 0.55), int(mundo.Y_CHAO - 300 * 0.55)))
    pan.convert("RGB").save(os.path.join(PREV, tema, f"{amb}_pan.png"))
    janela(layers, 352, 0, dragao_em(352, 0, 512, alt=230, real=True)).resize((640, 640), Image.NEAREST).convert("RGB").save(os.path.join(PREV, tema, f"{amb}_voo.png"))


def montar_panorama(tema, ambs=None):
    ambs = ambs or kit.AMBIENTES
    faltam = [a for a in ambs if not os.path.exists(os.path.join(kit.ASSETS, tema, a, "meio.webp"))]
    if faltam:
        return None
    H = mundo.MH
    out = Image.new("RGB", (mundo.MW, H * len(ambs)), (0, 0, 0))
    for i, a in enumerate(ambs):
        pan = panorama_amb(ler_webp(tema, a))
        # mascote (silhueta) em pe no centro + outro voando a direita, para escala
        s = silhueta()
        pan.alpha_composite(s, (int(512 - 160 * 0.55), int(mundo.Y_CHAO - 300 * 0.55)))
        pan.alpha_composite(s, (int(790 - 160 * 0.55), int(mundo.Y_CHAO - 300 * 0.55 - 150)))
        out.paste(pan.convert("RGB"), (0, i * H))
    os.makedirs(PREV, exist_ok=True)
    p = os.path.join(PREV, f"panorama_{tema}.png")
    out.save(p)
    return p


def gerar_ambiente(tema, mod, amb, meta_all):
    spec = mod.AMBIENTES[amb]
    meta = kit.meta_vazia()
    layers = {}
    tam = {}
    for k in kit.ORDEM:
        im = kit.construir_camada(tema, amb, k, spec, mod.PAL, meta)
        layers[k] = im
        tam[k] = kit.salvar_webp(im, os.path.join(kit.ASSETS, tema, amb, k + ".webp"), k)
    meta["emissores"] = list(spec.emissores)
    meta["vivos"] = list(spec.vivos)
    meta["reserva"] = [kit.para_hex(spec.reserva[0]), kit.para_hex(spec.reserva[1])]
    meta["luz"] = dict(cor=kit.para_hex(spec.luz[0]), sombra=kit.para_hex(spec.luz[1]))
    meta_all["ambientes"][amb] = meta
    # previews a partir dos webp salvos (o que o app realmente ve)
    previews(tema, amb, ler_webp(tema, amb))
    return tam


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tema")
    ap.add_argument("--amb", action="append")
    ap.add_argument("--so-panorama", action="store_true")
    ap.add_argument("--lista", action="store_true")
    a = ap.parse_args()
    if a.lista:
        d = os.path.join(HERE, "temas")
        print(" ".join(sorted(f[:-3] for f in os.listdir(d) if f.endswith(".py") and not f.startswith("_"))))
        return
    tema = a.tema
    if not tema:
        ap.error("--tema obrigatorio")
    ambs = a.amb or kit.AMBIENTES
    if a.so_panorama:
        print(montar_panorama(tema)); return
    if tema == "dragao_negro":
        for amb in ambs:
            layers = _construir_negro(amb)
            tot = 0
            for k, im in layers.items():
                tot += kit.salvar_webp(im, os.path.join(kit.ASSETS, tema, amb, k + ".webp"), k)
            previews(tema, amb, ler_webp(tema, amb))
            print(f"ok {tema}/{amb}: {tot / 1024:.0f} KB")
        print(montar_panorama(tema)); return
    mod = carregar_tema(tema)
    os.makedirs(kit.META, exist_ok=True)
    mp = os.path.join(kit.META, tema + ".json")
    meta_all = json.load(open(mp)) if os.path.exists(mp) else {"tema": tema, "ambientes": {}}
    meta_all["tema"] = tema
    meta_all["nome"] = getattr(mod, "NOME", tema)
    pal = [kit.para_hex(v) for v in list(mod.PAL.values()) if isinstance(v, (str, tuple)) and (not isinstance(v, str) or v.startswith("#"))][:10]
    meta_all["paleta"] = pal
    total = 0
    for amb in ambs:
        tam = gerar_ambiente(tema, mod, amb, meta_all)
        s = sum(tam.values()); total += s
        print(f"ok {tema}/{amb}: {s / 1024:.0f} KB  ({', '.join(f'{k} {v // 1024}' for k, v in tam.items())})  luzes={len(meta_all['ambientes'][amb]['luzes'])} fontes={len(meta_all['ambientes'][amb]['fontes'])}")
    json.dump(meta_all, open(mp, "w"), indent=1, ensure_ascii=False)
    print(f"total {tema}: {total / 1024:.0f} KB nesta execucao")
    print(montar_panorama(tema))


if __name__ == "__main__":
    main()
