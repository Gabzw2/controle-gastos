#!/usr/bin/env python3
"""Converte os quadros PNG do harness (Viz.kt) em webp para a prévia do piloto e escreve pagina/piloto/manifest.json.

uso: python3 -I converter_piloto.py --src /tmp/piloto_av2 [--dst pagina/piloto] [--q-est 40] [--q-cen 40] [--q-gait 50] [--limpa-gait]
 src/estados/<estado>/NNN.png      -> dst/estados/...   (20 fps, os 12 estados que não andam nem voam)
 src/cenarios/<amb>_<estado>/...   -> dst/cenarios/...  (20 fps)
 src/gait/<est>_<dir>_<cen>/...    -> dst/gait/...      (30 fps, loop fechado de Andar/Voar; feet.json = posição dos pés por quadro)
 src/virada/<est>_<dir>_<cen>_v<k>/... -> dst/virada/... (clipes do flip, começam no quadro k do loop)
O manifest ganha "gait" e "virada" (quadros por pasta). Limite da pasta: 70 MB.
"""
import argparse
import glob
import json
import os
import shutil
from multiprocessing import Pool

from PIL import Image


def conv(a):
    s, d, q = a
    os.makedirs(os.path.dirname(d), exist_ok=True)
    Image.open(s).convert("RGB").save(d, "WEBP", quality=q, method=4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--dst", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "pagina", "piloto"))
    ap.add_argument("--q-est", type=int, default=40)
    ap.add_argument("--q-cen", type=int, default=40)
    ap.add_argument("--q-gait", type=int, default=50)
    ap.add_argument("--so", default="", help="só estes tipos (estados,cenarios,gait,virada), separados por vírgula")
    ap.add_argument("--limpa", default="", help="apaga antes estes tipos no destino (ex.: gait,virada)")
    a = ap.parse_args()
    for k in [x for x in a.limpa.split(",") if x]:
        shutil.rmtree(os.path.join(a.dst, k), ignore_errors=True)
    so = [x for x in a.so.split(",") if x]
    jobs = []
    for kind, q in (("estados", a.q_est), ("cenarios", a.q_cen), ("gait", a.q_gait), ("virada", a.q_gait)):
        if so and kind not in so:
            continue
        for d in sorted(glob.glob(f"{a.src}/{kind}/*")):
            for p in sorted(glob.glob(d + "/*.png")):
                jobs.append((p, f"{a.dst}/{kind}/{os.path.basename(d)}/{os.path.basename(p)[:-4]}.webp", q))
            fj = os.path.join(d, "feet.json")
            if os.path.exists(fj):
                os.makedirs(f"{a.dst}/{kind}/{os.path.basename(d)}", exist_ok=True)
                shutil.copy(fj, f"{a.dst}/{kind}/{os.path.basename(d)}/feet.json")
    with Pool(int(os.environ.get("NP", "2"))) as pool:
        pool.map(conv, jobs, chunksize=8)
    man = {}
    for kind in ("estados", "cenarios", "gait", "virada"):
        man[kind] = {os.path.basename(d): len(glob.glob(d + "/*.webp")) for d in sorted(glob.glob(f"{a.dst}/{kind}/*"))}
    man["fps"] = {"padrao": 20, "gait": 30}
    with open(os.path.join(a.dst, "manifest.json"), "w") as f:
        json.dump(man, f, indent=1)
    tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(a.dst) for f in fs)
    print(len(jobs), "quadros convertidos;", tot // 1024 // 1024, "MB na pasta (limite 70)")


if __name__ == "__main__":
    main()
