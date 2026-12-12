#!/usr/bin/env python3
"""Prévia de um cenário como o app mostra: importa o glb do cenário (+ mascote em pé na origem, + decoração
sazonal opcional pendurada nas âncoras), material unlit com backface culling emulado, câmera do app (kit.CAMERA),
período do dia escolhido (esconde os outros periodo_*) e tinta da tarde/noite emulada no material "toon".

Uso:
  /tmp/bvenv/bin/python tools/cenarios/previa_cenario.py CENA.glb -o /tmp/p.png [--mascote M.glb]
        [--periodo dia|tarde|noite] [--deco PACOTE.glb] [--quadro 0] [--gif N] [--tam 432] [--aspecto 1.6]
  --gif N  -> também grava um .gif com N quadros espaçados no loop (mesmo nome, extensão .gif).
"""
import argparse
import pathlib
import sys

import bpy
from mathutils import Vector
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import CAMERA, LOOP, V  # noqa: E402

# multiplicador de cor do material "toon" por período (o app faz o mesmo com baseColorFactor)
TINTA = {"dia": (1.0, 1.0, 1.0), "tarde": (1.0, 0.86, 0.74), "noite": (0.46, 0.50, 0.74)}


def srgb2lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def importar(glb):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    return [o for o in bpy.data.objects if o not in antes]


def materiais_unlit(periodo):
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
        img = tex.image if tex else None
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        if img is not None:
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Closest"
            t.extension = "EXTEND"
            cor_out = t.outputs["Color"]
            luz = m.name.startswith("toon_luz")
            tinta = None if luz else TINTA[periodo]
            if tinta and tinta != (1.0, 1.0, 1.0):
                mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
                mul.inputs["Factor"].default_value = 1.0
                nt.links.new(cor_out, mul.inputs[6])
                mul.inputs[7].default_value = (*srgb2lin(tinta), 1)
                cor_out = mul.outputs[2]
            nt.links.new(cor_out, em.inputs["Color"])
        else:
            em.inputs["Color"].default_value = (0, 0, 0, 1)
        nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
        nt.links.new(em.outputs[0], mix.inputs[1])
        nt.links.new(tr.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        m.use_backface_culling = False


def montar(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    cena = importar(a.cena)
    for o in cena:
        if o.name.startswith("periodo_"):
            esconder = o.name != f"periodo_{a.periodo}"
            for d in [o] + list(o.children_recursive):
                d.hide_render = esconder
    if a.mascote:
        ms = importar(a.mascote)
        for o in list(ms):
            if o.animation_data:
                o.animation_data.action = None
            if o.name.startswith("Icosphere"):  # forma de osso criada pelo importador
                o.hide_render = True
                ms.remove(o)
        raiz = [o for o in ms if o.parent is None]
        bpy.context.view_layer.update()
        mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
        for o in ms:
            if o.type == "MESH":
                for c in o.bound_box:
                    w = o.matrix_world @ Vector(c)
                    mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        # igual ao app (MascotView): maior dimensão = 1
        ext = max(mx.x - mn.x, mx.y - mn.y, mx.z - mn.z)
        s = 1.0 / ext if ext > 0 else 1
        piv = bpy.data.objects.new("mascote_pivo", None); sc.collection.objects.link(piv)
        for o in raiz:
            o.parent = piv
        piv.scale = (s, s, s)
        piv.location = (-(mn.x + mx.x) / 2 * s, -(mn.y + mx.y) / 2 * s, -mn.z * s)
    if a.deco:
        deco = importar(a.deco)
        ancoras = {o.name[len("ancora_"):]: o for o in cena if o.name.startswith("ancora_")}
        for o in deco:
            if o.name.startswith("deco_"):
                chave = o.name[len("deco_"):].split(".")[0]
                anc = ancoras.get(chave)
                if anc is None:
                    for d in [o] + list(o.children_recursive):
                        d.hide_render = True
                    continue
                o.parent = anc
                o.matrix_parent_inverse.identity()
                o.location = (0, 0, 0)
                o.rotation_euler = (0, 0, 0)
                o.scale = (1, 1, 1)
    materiais_unlit(a.periodo)
    w = bpy.data.worlds.new("w"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*srgb2lin((0.55, 0.62, 0.72)), 1)
    sc.world = w
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.amostras
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = 12
    if a.aspecto >= 1:
        sc.render.resolution_x, sc.render.resolution_y = int(a.tam * a.aspecto), a.tam
    else:
        sc.render.resolution_x, sc.render.resolution_y = a.tam, int(a.tam / a.aspecto)
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = CAMERA["foco_mm"]
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = CAMERA["sensor_altura_mm"]
    cam.data.clip_end = 100
    cam.location = V(CAMERA["pos"])
    d = V(CAMERA["alvo"]) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return sc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cena")
    ap.add_argument("-o", "--saida", required=True)
    ap.add_argument("--mascote")
    ap.add_argument("--periodo", default="dia", choices=list(TINTA))
    ap.add_argument("--deco")
    ap.add_argument("--quadro", type=int, default=0)
    ap.add_argument("--gif", type=int, default=0)
    ap.add_argument("--tam", type=int, default=432)
    ap.add_argument("--aspecto", type=float, default=1.6, help="largura/altura (1.6 = cartão largo; 0.8 = retrato)")
    ap.add_argument("--amostras", type=int, default=4)
    a = ap.parse_args()
    sc = montar(a)
    saida = pathlib.Path(a.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    sc.frame_set(a.quadro)
    sc.render.filepath = str(saida)
    bpy.ops.render.render(write_still=True)
    if a.gif:
        quadros = []
        for k in range(a.gif):
            sc.frame_set(round(LOOP * k / a.gif))
            arq = saida.with_name(f"_{saida.stem}_{k:03d}.png")
            sc.render.filepath = str(arq)
            bpy.ops.render.render(write_still=True)
            quadros.append(Image.open(arq).convert("RGB"))
            arq.unlink()
        dur = round(1000 * LOOP / 24 / a.gif)
        quadros[0].save(saida.with_suffix(".gif"), save_all=True, append_images=quadros[1:], duration=dur, loop=0,
                        optimize=True)


if __name__ == "__main__":
    main()
