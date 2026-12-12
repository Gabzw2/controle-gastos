#!/usr/bin/env python3
"""Prévia dos clipes de um glb toon animado (saída de esqueleto_toon.py), como o celular mostra: emissão pura +
descarte das faces de trás (veja previa_toon.py), Cycles CPU, poucas amostras.

Uso: /tmp/bvenv/bin/python previa_anim_toon.py ARQ_ANIM.glb -o /tmp/toon_anim [--clipes idle,feliz] [--tam 320] [--fps 20]
         [--amostras 6] [--az 30] [--gif] [--folha N]
 --gif      grava <nome>_<clipe>.gif
 --folha N  grava <nome>_<clipe>_folha.png com N quadros lado a lado (para olhar com Read)
Um processo por vez (a máquina é pequena).
"""
import argparse
import math
import pathlib
import sys

import bpy
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import previa_toon as pt  # noqa: E402

CLIPES = ["idle", "feliz", "acenar", "triste", "atencao", "andar",
          "falar", "pensar", "surpreso", "comemorar", "dormir", "bravo", "timido"]


def preparar(glb, tam, amostras, az, dist, alvo_z):
    sc = pt.cena(glb, tam, amostras)
    img = next((i for i in bpy.data.images if i.size[0] == 256), None)
    pt.ligar_texturas(img)
    sc.render.film_transparent = False
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 1
    sc.cycles.transparent_max_bounces = 6
    sc.render.use_persistent_data = True
    sc.cycles.use_adaptive_sampling = False
    pt.camera(sc, az, dist=dist, alvo=(0, 0, alvo_z))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    return sc, arm


def acao_do_clipe(arm, nome):
    act = next((a for a in bpy.data.actions if a.name == nome or a.name.startswith(nome + "|") or a.name.endswith("|" + nome)), None)
    if act is None:
        raise SystemExit(f"clipe '{nome}' não encontrado: {[a.name for a in bpy.data.actions]}")
    ad = arm.animation_data_create()
    for tr in list(ad.nla_tracks):
        ad.nla_tracks.remove(tr)
    ad.action = act
    if hasattr(ad, "action_slot") and getattr(act, "slots", None):
        try:
            ad.action_slot = act.slots[0]
        except Exception:
            pass
    return act


FRASE = "Oi! Vamos economizar juntos hoje? Olha o saldo do mes!"


def abertura(c):
    """Mesma tabela do app (MascotTalk.kt / LipSync.openingFor), simplificada."""
    c = c.lower()
    for letras, v in (("aáàâã", 1.0), ("oóôõ", 0.8), ("eéê", 0.65), ("uú", 0.5), ("ií", 0.4), ("bmp", 0.0), ("fv", 0.12)):
        if c in letras:
            return v
    return 0.25 if c.isalpha() else 0.0


def curva_boca(n, fps, cps=14.0):
    """Abertura da boca (0..1) por quadro, com a suavização ataque/soltura do app."""
    v, out = 0.0, []
    for k in range(n):
        t = k / fps
        alvo = abertura(FRASE[int(t * cps) % len(FRASE)])
        taxa = 32.0 if alvo > v else 18.0
        v += (alvo - v) * (1 - math.exp(-taxa / fps))
        out.append(v)
    return out


def boca_obj():
    return bpy.data.objects.get("mandibula") or bpy.data.objects.get("boca")


def renderizar(sc, arm, nome, saida_dir, base, fps, gif, folha, falar=False):
    act = acao_do_clipe(arm, nome)
    f0, f1 = act.frame_range
    fps_cena = sc.render.fps / sc.render.fps_base
    dur = (f1 - f0) / fps_cena
    n = max(2, int(round(dur * fps)))
    quadros = []
    tmp = pathlib.Path(saida_dir) / "_q.png"
    bo = boca_obj() if falar else None
    repouso = bo.matrix_basis.copy() if bo else None
    curva = curva_boca(n, fps) if bo else None
    for k in range(n):
        if bo:
            from mathutils import Matrix
            if bo.name == "mandibula":
                bo.matrix_basis = repouso @ Matrix.Rotation(math.radians(25 * curva[k]), 4, "X")
            else:
                bo.matrix_basis = repouso @ Matrix.Diagonal((1, 1, (0.05 + 0.95 * curva[k]) / 0.05, 1))
        t = dur * k / n
        sc.frame_set(int(math.floor(f0 + t * fps_cena)), subframe=(f0 + t * fps_cena) % 1)
        sc.render.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        quadros.append(Image.open(tmp).convert("RGB").copy())
    if bo:
        bo.matrix_basis = repouso
    if gif:
        arq = pathlib.Path(saida_dir) / f"{base}_{nome}.gif"
        q = [im.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for im in quadros]
        q[0].save(arq, save_all=True, append_images=q[1:], duration=int(1000 / fps), loop=0, disposal=1)
        print("gif", arq, f"{arq.stat().st_size // 1024} KB", n, "quadros")
    if folha:
        idx = [round(i * (n - 1) / (folha - 1)) for i in range(folha)]
        W, Hh = quadros[0].size
        im = Image.new("RGB", (W * folha, Hh))
        for i, j in enumerate(idx):
            im.paste(quadros[j], (i * W, 0))
        arq = pathlib.Path(saida_dir) / f"{base}_{nome}_folha.png"
        im.save(arq)
        print("folha", arq, "quadros", idx, "de", n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb")
    ap.add_argument("-o", "--saida", default="/tmp/toon_anim")
    ap.add_argument("--clipes", default=",".join(CLIPES))
    ap.add_argument("--tam", type=int, default=320)
    ap.add_argument("--fps", type=int, default=20)
    ap.add_argument("--amostras", type=int, default=6)
    ap.add_argument("--az", type=float, default=30)
    ap.add_argument("--dist", type=float, default=3.0)
    ap.add_argument("--alvo-z", type=float, default=0.52)
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--folha", type=int, default=0)
    ap.add_argument("--base", default=None)
    ap.add_argument("--falar", action="store_true", help="mexe a boca (mandibula/boca) como o lip-sync do app")
    a = ap.parse_args()
    pathlib.Path(a.saida).mkdir(parents=True, exist_ok=True)
    sc, arm = preparar(a.glb, a.tam, a.amostras, a.az, a.dist, a.alvo_z)
    base = a.base or pathlib.Path(a.glb).stem
    for c in a.clipes.split(","):
        renderizar(sc, arm, c, a.saida, base, a.fps, a.gif, a.folha, a.falar)


if __name__ == "__main__":
    main()
