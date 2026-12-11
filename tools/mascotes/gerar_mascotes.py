"""Gera todos os mascotes (.glb) e o catálogo do app.

Uso: python3 tools/mascotes/gerar_mascotes.py [--preview DIR] [--especie ID]
Cada módulo em especies/ expõe ESPECIE = {"id", "nome"} e SKINS = [
  {"id", "nome", "descricao", "personalidade", "build": fn(Mascot)} ].
"""
import argparse
import importlib
import json
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from lib3d import Mascot  # noqa: E402

ORDEM = ["pato", "pinguim", "dragao", "slime", "unicornio", "gato", "cachorro", "coruja"]
SAIDA = AQUI.parents[1] / "app" / "src" / "main" / "assets" / "mascotes"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", help="pasta para salvar PNGs de conferência")
    ap.add_argument("--especie", help="gera só esta espécie (não reescreve o catálogo)")
    args = ap.parse_args()
    SAIDA.mkdir(parents=True, exist_ok=True)
    catalogo = {"especies": []}
    ids = [args.especie] if args.especie else ORDEM
    for eid in ids:
        try:
            mod = importlib.import_module(f"especies.{eid}")
        except ModuleNotFoundError:
            print(f"[aviso] especie {eid} ainda não existe")
            continue
        esp = {"id": mod.ESPECIE["id"], "nome": mod.ESPECIE["nome"], "skins": []}
        for skin in mod.SKINS:
            m = Mascot(f"{esp['id']}_{skin['id']}")
            skin["build"](m)
            arquivo = f"mascotes/{esp['id']}_{skin['id']}.glb"
            tamanho = m.export_glb(SAIDA / f"{esp['id']}_{skin['id']}.glb")
            print(f"{arquivo}: {m.triangle_count()} triângulos, {tamanho // 1024} KB")
            if args.preview:
                pathlib.Path(args.preview).mkdir(parents=True, exist_ok=True)
                m.preview_png(pathlib.Path(args.preview) / f"{esp['id']}_{skin['id']}.png")
            esp["skins"].append({k: skin[k] for k in ("id", "nome", "descricao", "personalidade")} | {"arquivo": arquivo})
        catalogo["especies"].append(esp)
    if not args.especie:
        (SAIDA / "catalogo.json").write_text(json.dumps(catalogo, ensure_ascii=False, indent=2), encoding="utf-8")
        print("catalogo.json escrito")


if __name__ == "__main__":
    main()
