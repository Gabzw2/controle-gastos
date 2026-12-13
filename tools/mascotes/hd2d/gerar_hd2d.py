#!/usr/bin/env python3
"""Gera os sprites HD-2D de uma ou mais skins, conforme o contrato (CEL 224, peY 204, sprite.json v2).

Uso:
  python3 gerar_hd2d.py app/src/main/assets/mascotes/pato_psicopato.glb app/.../dragao_negro.glb
  python3 gerar_hd2d.py --especie dragao --skin negro            (acha o glb em app/src/main/assets/mascotes/)
  python3 gerar_hd2d.py --especie dragao                         (todas as skins da espécie)
Opções:
  -j N          processos em paralelo (padrão 1). Cada processo Blender renderiza um subconjunto de clipes.
  --clipes a,b  só estes clipes (teste rápido; a escala continua medida em TODOS os clipes)
  --saida DIR   raiz de saída (padrão app/src/main/assets/mascotes/hd2d)
  --trabalho DIR  arquivos intermediários (padrão /tmp/hd2d_work)
Saída: <saida>/<especie>/<skin>/{<clipe>.png,<clipe>_rim.png,sprite.json}. A escala vem de especies_hd2d.json (altura do corpo
por espécie); se algum pulo/asa passar da margem, a escala é reduzida o mínimo necessário e o aviso aparece no resumo.
"""
import argparse, json, pathlib, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
ASSETS = RAIZ / "app/src/main/assets/mascotes"
BPY = "/tmp/bvenv/bin/python"
CFG = json.loads((AQUI / "especies_hd2d.json").read_text())


def achar_glbs(a):
    glbs = [pathlib.Path(g) for g in a.glb]
    if a.especie:
        pad = f"{a.especie}_{a.skin or '*'}.glb"
        glbs += sorted(ASSETS.glob(pad))
    if not glbs:
        sys.exit("nenhum glb (passe caminhos ou --especie/--skin)")
    return glbs


def dividir(clipes, n):
    gr = [[] for _ in range(max(1, min(n, len(clipes))))]
    for i, c in enumerate(clipes):
        gr[i % len(gr)].append(c)
    return [g for g in gr if g]


def rodar(cmd, log):
    with open(log, "w") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode:
        sys.exit(f"falhou ({r.returncode}): {' '.join(map(str, cmd))}\nlog: {log}")


def gerar(glb, a):
    esp, _, skin = glb.stem.partition("_")
    trab = pathlib.Path(a.trabalho) / f"{esp}_{skin}"
    passes = trab / "passes"; passes.mkdir(parents=True, exist_ok=True)
    saida = pathlib.Path(a.saida) / esp / skin; saida.mkdir(parents=True, exist_ok=True)
    clipes = a.clipes.split(",") if a.clipes else list(CFG["clipes"])
    t0 = time.time()
    # 1) medição + render (cada processo Blender mede todos os clipes -> mesma escala -> renderiza só o seu grupo)
    grupos = dividir(clipes, a.j)
    cmds = [[BPY, str(AQUI / "render_passes.py"), str(glb), str(passes), "--especie", esp, "--render", ",".join(g)]
            for g in grupos]
    with ThreadPoolExecutor(a.j) as ex:
        list(ex.map(lambda ic: rodar(ic[1], trab / f"render_{ic[0]}.log"), enumerate(cmds)))
    t1 = time.time()
    # 2) pixel art
    cmd = ["python3", str(AQUI / "pixelar.py"), str(passes), str(saida), "--j", str(a.j), "--clipes", ",".join(clipes)]
    rodar(cmd, trab / "pixelar.log")
    t2 = time.time()
    meta = json.loads((passes / "meta.json").read_text())
    sys.path.insert(0, str(AQUI))
    import validar_hd2d
    falhas, _ = validar_hd2d.validar(saida, verboso=False)
    return {"skin": f"{esp}/{skin}", "render_s": round(t1 - t0, 1), "pixelar_s": round(t2 - t1, 1), "total_s": round(t2 - t0, 1),
            "alturaPx": json.loads((saida / "sprite.json").read_text())["alturaPx"], "reducao": round(meta["reducao"], 3),
            "falhas": falhas, "saida": str(saida)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("glb", nargs="*")
    ap.add_argument("--especie", default=""); ap.add_argument("--skin", default="")
    ap.add_argument("-j", type=int, default=1)
    ap.add_argument("--clipes", default="")
    ap.add_argument("--saida", default=str(ASSETS / "hd2d"))
    ap.add_argument("--trabalho", default="/tmp/hd2d_work")
    a = ap.parse_args()
    rel = []
    for g in achar_glbs(a):
        print(f"== {g.name}", flush=True)
        r = gerar(g, a)
        rel.append(r)
        print(f"   render {r['render_s']}s + pixelar {r['pixelar_s']}s = {r['total_s']}s | corpo {r['alturaPx']}px | "
              f"reducao de escala {r['reducao']} | falhas: {len(r['falhas'])}", flush=True)
        for f in r["falhas"][:10]:
            print("   FALHA:", f)
        if r["reducao"] < 0.999:
            print(f"   AVISO: escala reduzida para {r['reducao']} para nao cortar asa/pulo")
    (pathlib.Path(a.trabalho) / "relatorio.json").write_text(json.dumps(rel, indent=1, ensure_ascii=False))
    sys.exit(1 if any(r["falhas"] for r in rel) else 0)


if __name__ == "__main__":
    main()
