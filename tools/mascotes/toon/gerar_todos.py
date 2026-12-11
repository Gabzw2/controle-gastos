#!/usr/bin/env python3
"""Pipeline final dos mascotes toon: modelo estático -> linhas internas -> esqueleto/animações -> assets do app.

Uso: /tmp/bvenv/bin/python gerar_todos.py [--especie pato ...] [--trabalho /tmp/toon_final/pipe] [--sem-copiar] [-j 3]

Para cada espécie/skin:
  1. `<especie>.py -o TRAB/estatico/<especie>`          (Blender/bpy: malha toon + contornos, sampler Blender)
  2. `linhas_internas.py` -> TRAB/tinta/<especie>        (fitas pretas nas fronteiras de cor; sampler NEAREST sem mipmap)
  3. `esqueleto_toon.py` -> TRAB/final/<especie>         (esqueleto + 6 clipes; fitas deformam com o corpo)
  4. copia para app/src/main/assets/mascotes/<especie>_<skin>.glb, atualiza catalogo.json (mesmos ids/nomes/descrições/
     personalidades; `arquivo` apontando para o glb) e remove dos assets qualquer .glb fora do catálogo.
Orçamento: < 650 KB por skin (o script avisa e sai com erro se passar). No máximo 3 processos Blender ao mesmo tempo.
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
ASSETS = RAIZ / "app/src/main/assets/mascotes"
ESPECIES = ["pato", "pinguim", "dragao", "slime", "unicornio", "gato", "cachorro", "coruja"]
ORCAMENTO = 650 * 1024


def rodar(cmd, log):
    with open(log, "w") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=RAIZ)
    if r.returncode:
        raise SystemExit(f"falhou ({r.returncode}): {' '.join(map(str, cmd))} (veja {log})")


def especie(esp, trab):
    py = sys.executable
    est, tin, fin = (trab / d / esp for d in ("estatico", "tinta", "final"))
    for d in (est, tin, fin):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    logs = trab / "logs"
    logs.mkdir(exist_ok=True)
    rodar([py, AQUI / f"{esp}.py", "-o", est], logs / f"{esp}_1_estatico.log")
    rodar([py, AQUI / "linhas_internas.py", est, "-o", tin], logs / f"{esp}_2_tinta.log")
    rodar([py, AQUI / "esqueleto_toon.py", tin, "-o", fin], logs / f"{esp}_3_esqueleto.log")
    stats = {}
    for linha in (logs / f"{esp}_2_tinta.log").read_text().splitlines():
        if ".glb:" in linha:
            nome, resto = linha.split(": ", 1)
            d = eval(resto.split(" KB ", 1)[1])  # dicts simples gerados por nós
            stats[nome[:-4]] = {k: sum(v.get(k, 0) for v in d.values()) for k in ("arestas", "cadeias", "tris")}
    return esp, stats


def atualizar_catalogo(finais):
    cat_p = ASSETS / "catalogo.json"
    cat = json.loads(cat_p.read_text(encoding="utf-8"))
    no_catalogo = set()
    for e in cat["especies"]:
        for s in e["skins"]:
            nome = f"{e['id']}_{s['id']}.glb"
            if nome not in finais:
                raise SystemExit(f"skin do catálogo sem glb gerado: {nome}")
            s["arquivo"] = f"mascotes/{nome}"
            no_catalogo.add(nome)
    cat_p.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for f in ASSETS.glob("*.glb"):
        if f.name not in no_catalogo:
            print("removendo do assets (fora do catálogo):", f.name)
            f.unlink()
    return no_catalogo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--especie", nargs="*", default=ESPECIES)
    ap.add_argument("--trabalho", default="/tmp/toon_final/pipe")
    ap.add_argument("--sem-copiar", action="store_true")
    ap.add_argument("-j", type=int, default=3)
    a = ap.parse_args()
    trab = pathlib.Path(a.trabalho)
    trab.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=max(1, min(a.j, 3))) as ex:
        res = list(ex.map(lambda e: especie(e, trab), a.especie))
    finais = {}
    for esp, _ in res:
        for f in sorted((trab / "final" / esp).glob("*.glb")):
            finais[f.name] = f
    print(f"{'skin':26s} {'KB':>5s}  arestas de linha / polilinhas / tris de tinta")
    ruim = []
    for esp, stats in res:
        for f in sorted((trab / "final" / esp).glob("*.glb")):
            kb = f.stat().st_size / 1024
            s = stats.get(f.stem, {})
            print(f"{f.stem:26s} {kb:5.0f}  {s.get('arestas', '-')} / {s.get('cadeias', '-')} / {s.get('tris', '-')}")
            if f.stat().st_size > ORCAMENTO:
                ruim.append(f.name)
    if ruim:
        raise SystemExit(f"acima de 650 KB: {ruim}")
    if not a.sem_copiar:
        if set(a.especie) == set(ESPECIES):
            atualizar_catalogo(finais)
        for n, f in finais.items():
            shutil.copy2(f, ASSETS / n)
        print(f"{len(finais)} glb copiados para {ASSETS}")


if __name__ == "__main__":
    main()
