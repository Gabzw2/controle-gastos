#!/usr/bin/env python3
"""Renderiza prévias (GIFs por clipe, folha de contato e pôster) de .glb animados, com o próprio Blender (Cycles CPU).

Uso: python previa_animacoes.py ARQUIVO.glb [ARQUIVO2.glb ...] -o PASTA [--clipes idle,feliz] [--gif] [--folha] [--poster]
                                [--tam 384] [--amostras 16] [--passo 1]
Gera, para cada glb: <nome>_<clipe>.gif, <nome>_<clipe>_folha.png (8 quadros) e <nome>_poster.png.
Precisa de `bpy` (Python 3.13) e Pillow. EEVEE/Workbench exigem GPU/GL, por isso usa Cycles em CPU.
"""
import argparse
import math
import pathlib
import sys
import tempfile

import bpy
from mathutils import Vector
from PIL import Image

CLIPES = ["idle", "feliz", "acenar", "triste", "atencao", "andar"]


def montar_cena(glb, tam, amostras):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    for o in list(bpy.data.objects):
        if o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = amostras
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.max_bounces = 4
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.denoising_prefilter = "FAST"
    sc.cycles.denoising_quality = "FAST"
    sc.render.resolution_x = sc.render.resolution_y = tam
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.render.use_persistent_data = True
    # câmera levemente de cima
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 60
    alvo = Vector((0, 0.0, 0.56))
    el = math.radians(13)
    d = 3.0
    cam.location = alvo + Vector((0, -d * math.cos(el), d * math.sin(el)))
    direc = alvo - cam.location
    cam.rotation_euler = direc.to_track_quat("-Z", "Y").to_euler()

    def luz(nome, tipo, loc, cor, pot, tamanho):
        l = bpy.data.lights.new(nome, tipo)
        l.color = cor
        l.energy = pot
        if tipo == "AREA":
            l.size = tamanho
        o = bpy.data.objects.new(nome, l)
        sc.collection.objects.link(o)
        o.location = loc
        o.rotation_euler = (alvo - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return o

    luz("key", "AREA", (-1.2, -2.0, 3.2), (1.0, 0.88, 0.74), 140, 3.2)
    luz("topo", "AREA", (0.0, -0.3, 4.0), (1.0, 0.98, 0.95), 120, 4.0)       # quente, de cima/frente-esquerda
    luz("fill", "AREA", (2.4, -2.0, 1.1), (0.80, 0.88, 1.0), 55, 3.0)         # frio suave
    luz("rim", "AREA", (1.4, 2.2, 2.2), (1.0, 0.93, 0.85), 220, 0.9)          # contraluz
    luz("rim2", "AREA", (-2.2, 1.6, 1.6), (0.9, 0.95, 1.0), 120, 0.9)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.92, 0.9, 0.95, 1)
    bg.inputs[1].default_value = 0.8
    # chão que só recebe sombra
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=3.0, fill_type="NGON")
    ch = bpy.context.active_object
    ch.is_shadow_catcher = True
    return arm


def aplicar_clipe(arm, nome):
    acao = bpy.data.actions[nome]
    ad = arm.animation_data
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    ad.action = acao
    try:
        ad.action_slot = acao.slots[0]
    except Exception:
        pass
    return int(acao.frame_range[0]), int(acao.frame_range[1])


def fundo(tam):
    img = Image.new("RGB", (tam, tam))
    px = img.load()
    for y in range(tam):
        t = y / (tam - 1)
        c = (int(250 - 18 * t), int(246 - 20 * t), int(252 - 14 * t))
        for x in range(tam):
            dx = (x / (tam - 1) - 0.5)
            k = 1 - 0.10 * (dx * dx * 4)
            px[x, y] = (int(c[0] * k), int(c[1] * k), int(c[2] * k))
    return img


def render_poster(frame, tam, bg, tmp):
    """Render de pôster: 2x supersampling, mais amostras e denoise de alta qualidade."""
    sc = bpy.context.scene
    ant = (sc.cycles.samples, sc.render.resolution_x, sc.cycles.denoising_prefilter, sc.cycles.denoising_quality)
    sc.cycles.samples, sc.render.resolution_x, sc.render.resolution_y = 96, tam * 2, tam * 2
    sc.cycles.denoising_prefilter, sc.cycles.denoising_quality = "ACCURATE", "HIGH"
    sc.frame_set(frame)
    sc.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True)
    sc.cycles.samples, sc.render.resolution_x, sc.render.resolution_y = ant[0], ant[1], ant[1]
    sc.cycles.denoising_prefilter, sc.cycles.denoising_quality = ant[2], ant[3]
    im = Image.open(tmp).convert("RGBA").resize((tam, tam), Image.LANCZOS)
    out = bg.copy().convert("RGBA")
    out.alpha_composite(im)
    return out.convert("RGB")


def render_quadro(frame, tam, bg, tmp):
    sc = bpy.context.scene
    sc.frame_set(frame)
    sc.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True)
    im = Image.open(tmp).convert("RGBA").resize((tam, tam), Image.LANCZOS)
    out = bg.copy().convert("RGBA")
    out.alpha_composite(im)
    return out.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb", nargs="+")
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--clipes", default=",".join(CLIPES))
    ap.add_argument("--gif", action="store_true")
    ap.add_argument("--folha", action="store_true")
    ap.add_argument("--poster", action="store_true")
    ap.add_argument("--tam", type=int, default=384)
    ap.add_argument("--amostras", type=int, default=16)
    ap.add_argument("--passo", type=int, default=1, help="renderiza 1 a cada N quadros (GIF mais rápido)")
    a = ap.parse_args()
    out = pathlib.Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp()) / "f.png"
    bg = fundo(a.tam)
    for g in a.glb:
        g = pathlib.Path(g)
        nome = g.stem
        arm = montar_cena(g, a.tam, a.amostras)
        if a.poster:
            f0, f1 = aplicar_clipe(arm, "idle")
            # quadro de "pôster": pose do idle com a cabeça levemente inclinada
            fr = f0 + int((f1 - f0) * 0.30)
            render_poster(fr, a.tam, bg, tmp).save(out / f"{nome}_poster.png")
            print("poster", nome, flush=True)
        for c in a.clipes.split(","):
            if not (a.gif or a.folha):
                break
            f0, f1 = aplicar_clipe(arm, c)
            frames = list(range(f0, f1 + 1, a.passo))
            if a.folha:
                n = 8
                idx = [frames[min(len(frames) - 1, round(i * (len(frames) - 1) / (n - 1)))] for i in range(n)]
                tiles = [render_quadro(f, a.tam, bg, tmp).resize((a.tam // 2, a.tam // 2), Image.LANCZOS) for f in idx]
                folha = Image.new("RGB", (a.tam // 2 * 4, a.tam // 2 * 2))
                for i, t in enumerate(tiles):
                    folha.paste(t, ((i % 4) * (a.tam // 2), (i // 4) * (a.tam // 2)))
                folha.save(out / f"{nome}_{c}_folha.png")
            if a.gif:
                ims = [render_quadro(f, a.tam, bg, tmp) for f in frames]
                # uma paleta única (amostrada de vários quadros) evita tremida de cor entre quadros
                amostra = ims[:: max(1, len(ims) // 6)][:6]
                tira = Image.new("RGB", (a.tam * len(amostra), a.tam))
                for i, im in enumerate(amostra):
                    tira.paste(im, (i * a.tam, 0))
                base = tira.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
                pal = [im.quantize(palette=base, dither=Image.Dither.FLOYDSTEINBERG) for im in ims]
                fps = bpy.context.scene.render.fps
                durs, acc = [], 0.0
                for i in range(len(pal)):  # atrasos em múltiplos de 10 ms com erro acumulado ~0
                    alvo = (i + 1) * 1000.0 * a.passo / fps
                    d = int(round((alvo - acc) / 10.0) * 10)
                    durs.append(max(d, 20))
                    acc += durs[-1]
                pal[0].save(out / f"{nome}_{c}.gif", save_all=True, append_images=pal[1:], duration=durs, loop=0, disposal=2)
            print("clipe", nome, c, len(frames), "quadros", flush=True)


if __name__ == "__main__":
    main()
