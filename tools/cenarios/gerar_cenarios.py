#!/usr/bin/env python3
"""Gera todos os cenários em app/src/main/assets/cenarios/ (escritório, casa, lazer de cada skin e pacotes sazonais).

  python3 tools/cenarios/gerar_cenarios.py [--so lazer_pato,casa] [--destino PASTA] [-j 3]

Cada cena é um script `<nome>.py` nesta pasta (arquivos que começam com "_" são módulos de apoio). Roda com o
Blender como módulo (/tmp/bvenv, veja LEIAME.md), até `-j` processos ao mesmo tempo.
"""
import argparse
import pathlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
PY = "/tmp/bvenv/bin/python"


def cenas():
    return ["escritorio", "casa"] + sorted(p.stem for p in AQUI.glob("lazer_*.py"))


def rodar(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=RAIZ)
    linhas = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith("{") or "ERRO" in l or "Error" in l]
    return r.returncode, linhas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", help="lista de prefixos separados por vírgula")
    ap.add_argument("--destino", default=str(RAIZ / "app/src/main/assets/cenarios"))
    ap.add_argument("-j", type=int, default=3)
    ap.add_argument("--sem-sazonal", action="store_true")
    a = ap.parse_args()
    dest = pathlib.Path(a.destino)
    dest.mkdir(parents=True, exist_ok=True)
    filtro = [s for s in (a.so or "").split(",") if s]
    trabalhos = []
    for n in cenas():
        if filtro and not any(n.startswith(f) for f in filtro):
            continue
        trabalhos.append((n, [PY, str(AQUI / f"{n}.py"), "-o", str(dest / f"{n}.glb")]))
    if not a.sem_sazonal and (not filtro or any(f.startswith("sazonal") for f in filtro)):
        trabalhos.append(("sazonal", [PY, str(AQUI / "sazonal.py"), "-o", str(dest), "--evento", "todos"]))
    falhas = []
    with ThreadPoolExecutor(a.j) as ex:
        for (n, _), (rc, linhas) in zip(trabalhos, ex.map(lambda t: rodar(t[1]), trabalhos)):
            print(f"{'ok ' if rc == 0 else 'ERRO'} {n}")
            if rc != 0:
                falhas.append(n)
                for l in linhas[-5:]:
                    print("    ", l[:300])
    glbs = list(dest.glob("*.glb"))
    print(f"{len(glbs)} glbs, {sum(p.stat().st_size for p in glbs) / 1024 / 1024:.1f} MB em {dest}")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
