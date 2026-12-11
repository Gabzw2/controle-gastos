"""Gera folhas de prévia (PNG) e GIFs idle dos mascotes, com o renderizador do sdf3d.

Uso: python3 tools/mascotes/previa.py PASTA_SAIDA [--especie ID] [--glb-dir DIR] [--gif] [--yaw 25]
- Lê os .glb de --glb-dir (padrão: assets do app) e nomes/descrições de especies/<id>.py.
- Uma folha PNG por espécie (todas as skins lado a lado) e, com --gif, um GIF animado por skin.
Funciona com .glb novos (sdf3d) e antigos (lib3d).
"""
import argparse
import importlib
import multiprocessing as mp
import pathlib
import sys
import textwrap

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
ASSETS = AQUI.parents[1] / "app" / "src" / "main" / "assets" / "mascotes"
ORDEM = ["pato", "pinguim", "dragao", "slime", "unicornio", "gato", "cachorro", "coruja"]
BG = (244, 241, 234)


def _tile(args):
    from sdf3d import render_array
    glb, yaw, size = args
    from sdf3d import load_glb
    return render_array(load_glb(glb), yaw=yaw, size=size)


def _fonte(tam, negrito=False):
    from PIL import ImageFont
    nomes = ["/usr/share/fonts/opentype/inter/Inter-Bold.otf" if negrito else "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for n in nomes:
        try:
            return ImageFont.truetype(n, tam)
        except OSError:
            continue
    return ImageFont.load_default()


def folha(esp_id, mod, glb_dir, saida, yaw=25, tile=380, gif=False):
    from PIL import Image, ImageDraw
    skins = mod.SKINS
    glbs = [str(glb_dir / f"{esp_id}_{s['id']}.glb") for s in skins]
    glbs_ok = [(s, g) for s, g in zip(skins, glbs) if pathlib.Path(g).exists()]
    if not glbs_ok:
        print(f"[aviso] sem .glb para {esp_id} em {glb_dir}")
        return None
    with mp.get_context("fork").Pool(min(4, len(glbs_ok))) as pool:
        imgs = pool.map(_tile, [(g, yaw, tile) for _, g in glbs_ok])
    n = len(glbs_ok)
    topo, rodape = 78, 70
    W = Image.new("RGB", (tile * n, topo + tile + rodape), BG)
    d = ImageDraw.Draw(W)
    ft, fn, fd = _fonte(34, True), _fonte(20, True), _fonte(14)
    d.text((tile * n // 2, 20), mod.ESPECIE["nome"], font=ft, fill=(40, 36, 30), anchor="mt")
    for i, ((s, g), im) in enumerate(zip(glbs_ok, imgs)):
        W.paste(Image.fromarray(im), (i * tile, topo))
        d.text((i * tile + tile // 2, topo + tile - 4), s["nome"], font=fn, fill=(40, 36, 30), anchor="mt")
        linhas = textwrap.wrap(s["descricao"], 40)[:2]
        for k, ln in enumerate(linhas):
            d.text((i * tile + tile // 2, topo + tile + 26 + k * 18), ln, font=fd, fill=(95, 88, 78), anchor="mt")
    out = pathlib.Path(saida) / f"{esp_id}.png"
    W.save(out)
    print(out)
    if gif:
        from sdf3d import render_gif
        for s, g in glbs_ok:
            p = pathlib.Path(saida) / f"{esp_id}_{s['id']}.gif"
            render_gif(g, p, frames=24, size=360, yaw=yaw)
            print(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("saida", nargs="?", default="previas")
    ap.add_argument("--especie")
    ap.add_argument("--glb-dir", default=str(ASSETS))
    ap.add_argument("--gif", action="store_true", help="também gera um GIF idle por skin")
    ap.add_argument("--yaw", type=float, default=25)
    a = ap.parse_args()
    pathlib.Path(a.saida).mkdir(parents=True, exist_ok=True)
    for eid in ([a.especie] if a.especie else ORDEM):
        try:
            mod = importlib.import_module(f"especies.{eid}")
        except ModuleNotFoundError:
            continue
        folha(eid, mod, pathlib.Path(a.glb_dir), a.saida, a.yaw, gif=a.gif)


if __name__ == "__main__":
    main()
