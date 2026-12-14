#!/usr/bin/env python3
"""Monta pagina/piloto/ da prévia (rodada 4) a partir dos clipes webm gerados pelo harness (VizR4Kt, modo "clipes").

uso: python3 -I converter_piloto.py --src /tmp/r4/clips [--dst pagina/piloto]
 src/<cenario>/<estacao>/<estado>_<d|e>.webm   estados parados (no lugar), um clipe por direção
 src/<cenario>/<estacao>/andar.webm | voar.webm  percurso completo, ida e volta em laço fechado (a direção "e" só começa na metade)
 src/sem/padrao/<estado>_<d|e>.webm            sem cenário (aura sobre fundo escuro; Andar/Voar com piso rolante)
 src/manifest_*.json                           {"chave": {"n": quadros, "fps": taxa}}
Copia os clipes, junta os manifests em dst/manifest.json ({"clips": {...}}) e apaga do destino o que não está no manifest.
"""
import argparse
import glob
import json
import os
import shutil


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "pagina", "piloto"))
    a = ap.parse_args()
    clips = {}
    for f in sorted(glob.glob(os.path.join(a.src, "manifest_*.json"))):
        clips.update(json.load(open(f)))
    os.makedirs(a.dst, exist_ok=True)
    for chave in sorted(clips):
        s = os.path.join(a.src, chave + ".webm")
        d = os.path.join(a.dst, chave + ".webm")
        if not os.path.exists(s):
            print("falta", s)
            continue
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(s, d)
    with open(os.path.join(a.dst, "manifest.json"), "w") as f:
        json.dump({"clips": clips, "formato": "webm vp9 400x400"}, f, indent=0)
    tot = sum(os.path.getsize(os.path.join(r, n)) for r, _, fs in os.walk(a.dst) for n in fs)
    print(len(clips), "clipes;", round(tot / 1024 / 1024, 1), "MB em", a.dst, "(meta: ~120 MB)")


if __name__ == "__main__":
    main()
