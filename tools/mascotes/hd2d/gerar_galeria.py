#!/usr/bin/python3
"""Monta tools/mascotes/hd2d/pagina/galeria.html + galeria/ (miniaturas dos cenarios) a partir do catalogo.json e dos webp.
Os clipes galeria/<esp>_<skin>.webm vem do harness (VizFase2Kt clipe, ver tools/mascotes/harness_jvm/LEIAME.md).
Uso: /usr/bin/python3 tools/mascotes/hd2d/gerar_galeria.py"""
import json, os
from PIL import Image
RAIZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
ASS = f"{RAIZ}/app/src/main/assets"
PAG = f"{RAIZ}/tools/mascotes/hd2d/pagina"
GAL = f"{PAG}/galeria"
os.makedirs(GAL, exist_ok=True)
AMBS = ["trabalho", "lazer", "casa", "comer"]
ROT = {"trabalho": "Trabalho", "lazer": "Lazer", "casa": "Casa", "comer": "Comer"}
W, H = 1024, 448

def camada(d, n):
    for ext in ("webp", "png"):
        p = f"{d}/{n}.{ext}"
        if os.path.exists(p):
            return Image.open(p).convert("RGBA")
    raise FileNotFoundError(f"{d}/{n}")

def miniatura(tema, amb, saida):
    d = f"{ASS}/cenarios2d/{tema}/{amb}"
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for n, larg in (("longe", 512), ("fundo", 768), ("chao", 1024), ("meio", 1024), ("frente", 1280)):
        im = camada(d, n)
        if n in ("longe", "fundo"):
            im = im.resize((W, H), Image.LANCZOS)          # paralaxe: esticadas ao mundo (visao geral)
        elif n == "frente":
            im = im.resize((W, H), Image.LANCZOS)
        base.alpha_composite(im, (0, 0))
    base.convert("RGB").resize((320, 140), Image.LANCZOS).save(saida, "WEBP", quality=72)

esp = []
for e in json.load(open(f"{ASS}/mascotes/catalogo.json"))["especies"]:
    sk = []
    for s in e["skins"]:
        t = s["tema"]
        th = {}
        for a in AMBS:
            f = f"{GAL}/{t}_{a}.webp"
            if os.environ.get("GAL_CACHE") != "1" or not os.path.exists(f):   # sempre refaz (os cenarios mudam na rodada de capricho)
                miniatura(t, a, f)
            th[a] = f"galeria/{t}_{a}.webp"
        clip = f"galeria/{e['id']}_{s['id']}.webm"
        sk.append({"id": s["id"], "nome": s["nome"], "desc": s["descricao"], "voa": s["voa"], "perfil": s["perfil"], "tema": t,
                   "thumbs": th, "clip": clip if os.path.exists(f"{PAG}/{clip}") else None, "png": f"../../../../app/src/main/assets/{s['sprite']}.png"})
    esp.append({"id": e["id"], "nome": e["nome"], "skins": sk})

html = open(f"{os.path.dirname(os.path.abspath(__file__))}/galeria_modelo.html").read().replace("/*DADOS*/[]", json.dumps(esp, ensure_ascii=False))
open(f"{PAG}/galeria.html", "w").write(html)
print("ok", sum(len(e["skins"]) for e in esp), "skins")
