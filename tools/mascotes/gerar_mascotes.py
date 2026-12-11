"""Gera todos os mascotes (.glb) e o catálogo do app.

Uso: python3 tools/mascotes/gerar_mascotes.py [--preview DIR] [--especie ID] [--skin ID] [--saida DIR]
Cada módulo em especies/ expõe ESPECIE = {"id", "nome"} e SKINS = [
  {"id", "nome", "descricao", "personalidade", "build": fn(m)} ].
- Módulos antigos (lib3d): build(m) recebe lib3d.Mascot.
- Módulos novos: USA_SDF = True e build(m) recebe sdf3d.Mascote (modelagem por SDF).
Requer: pip install -r tools/mascotes/requirements.txt
"""
import argparse
import importlib
import json
import pathlib
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

ORDEM = ["pato", "pinguim", "dragao", "slime", "unicornio", "gato", "cachorro", "coruja"]
SAIDA = AQUI.parents[1] / "app" / "src" / "main" / "assets" / "mascotes"


def novo_mascote(usa_sdf, nome):
    if usa_sdf:
        from sdf3d import Mascote
        return Mascote(nome)
    from lib3d import Mascot
    return Mascot(nome)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", help="pasta para salvar PNGs de conferência (um por skin)")
    ap.add_argument("--especie", help="gera só esta espécie (não reescreve o catálogo)")
    ap.add_argument("--skin", help="gera só esta skin (com --especie)")
    ap.add_argument("--saida", help="pasta de saída dos .glb (padrão: assets do app)")
    args = ap.parse_args()
    saida = pathlib.Path(args.saida) if args.saida else SAIDA
    saida.mkdir(parents=True, exist_ok=True)
    catalogo = {"especies": []}
    ids = [args.especie] if args.especie else ORDEM
    for eid in ids:
        try:
            mod = importlib.import_module(f"especies.{eid}")
        except ModuleNotFoundError:
            print(f"[aviso] especie {eid} ainda não existe")
            continue
        usa_sdf = getattr(mod, "USA_SDF", False)
        esp = {"id": mod.ESPECIE["id"], "nome": mod.ESPECIE["nome"], "skins": []}
        for skin in mod.SKINS:
            if args.skin and skin["id"] != args.skin:
                continue
            t0 = time.time()
            m = novo_mascote(usa_sdf, f"{esp['id']}_{skin['id']}")
            skin["build"](m)
            arquivo = f"mascotes/{esp['id']}_{skin['id']}.glb"
            tamanho = m.export_glb(saida / f"{esp['id']}_{skin['id']}.glb")
            print(f"{arquivo}: {m.triangle_count()} triângulos, {tamanho // 1024} KB, {time.time() - t0:.1f}s")
            if args.preview:
                pathlib.Path(args.preview).mkdir(parents=True, exist_ok=True)
                alvo = pathlib.Path(args.preview) / f"{esp['id']}_{skin['id']}.png"
                if usa_sdf:
                    from sdf3d import render_png
                    render_png(m, alvo)
                else:
                    m.preview_png(alvo)
            esp["skins"].append({k: skin[k] for k in ("id", "nome", "descricao", "personalidade")} | {"arquivo": arquivo})
        catalogo["especies"].append(esp)
    if not args.especie:
        (saida / "catalogo.json").write_text(json.dumps(catalogo, ensure_ascii=False, indent=2), encoding="utf-8")
        print("catalogo.json escrito")


if __name__ == "__main__":
    main()
