#!/usr/bin/env python3
"""Prévia do glb toon como o celular mostra: reimporta o .glb, material unlit (sem luzes), backface culling
emulado (Cycles não tem), Cycles CPU. Gera 3/4 + frente lado a lado (e, opcional, comparação com a referência).

Uso: python previa_toon.py ARQ.glb -o /tmp/toon/psicopato.png [--ref /tmp/ref_psicopato.png --comparacao /tmp/toon/comparacao.png]
"""
import argparse
import math
import pathlib

import bpy
from mathutils import Vector
from PIL import Image

BG = (0.62, 0.68, 0.78)  # cinza-azulado claro (sRGB aprox.)


def srgb2lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def cena(glb, tam, amostras):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = amostras
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 2
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = sc.render.resolution_y = tam
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = bpy.data.worlds.new("w"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*srgb2lin(BG), 1)
    sc.world = w
    # materiais: emissivo puro (unlit) + descarte das faces de trás (= backface culling do glTF)
    for m in bpy.data.materials:
        nt = m.node_tree
        tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
        cor = (0, 0, 0, 1)
        nt.nodes.clear()
        em = nt.nodes.new("ShaderNodeEmission")
        if tex_img := getattr(m, "_img", None):
            pass
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        m["_tex"] = None
        nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
        nt.links.new(em.outputs[0], mix.inputs[1])
        nt.links.new(tr.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        m.use_backface_culling = False
        em.inputs["Color"].default_value = (0, 0, 0, 1)
        m["_em"] = em.name
    return sc


def ligar_texturas(glb_img):
    # cada material com UV usa a imagem toon (a importação do glTF já trouxe a imagem)
    for m in bpy.data.materials:
        if m.name.startswith("toon"):
            nt = m.node_tree
            em = nt.nodes[m["_em"]]
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = glb_img; t.interpolation = "Closest"
            nt.links.new(t.outputs["Color"], em.inputs["Color"])


def camera(sc, az_deg, alt=0.50, dist=2.25, foco=70, alvo=(0, 0, 0.50), escala_ortho=None):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = foco
    cam.data.sensor_width = 36
    a = math.radians(az_deg)
    # Blender: frente do personagem = -Y
    cam.location = Vector((alvo[0] + dist * math.sin(a), alvo[1] - dist * math.cos(a), alvo[2] + 0.05))
    d = Vector(alvo) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return cam


def render(arq):
    bpy.context.scene.render.filepath = str(arq)
    bpy.ops.render.render(write_still=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb")
    ap.add_argument("-o", "--saida", default="/tmp/toon/psicopato.png")
    ap.add_argument("--tam", type=int, default=512)
    ap.add_argument("--amostras", type=int, default=24)
    ap.add_argument("--cabeca", action="store_true")
    ap.add_argument("--ref")
    ap.add_argument("--comparacao")
    a = ap.parse_args()
    sc = cena(a.glb, a.tam, a.amostras)
    img = next((i for i in bpy.data.images if i.size[0] == 256), None)
    ligar_texturas(img)
    tmp = pathlib.Path(a.saida).parent
    quadros = []
    for nome, az in (("tq", 38), ("fr", 0)):
        cam = camera(sc, az)
        arq = tmp / f"_{nome}.png"
        render(arq)
        quadros.append(Image.open(arq).convert("RGB"))
        bpy.data.objects.remove(cam)
    if a.cabeca:
        cam = camera(sc, 25, dist=1.0, alvo=(0, 0, 0.80))
        render(tmp / "_cabeca.png")
        bpy.data.objects.remove(cam)
    W = a.tam
    folha = Image.new("RGB", (2 * W, W))
    folha.paste(quadros[0], (0, 0)); folha.paste(quadros[1], (W, 0))
    folha.save(a.saida)
    if a.ref and a.comparacao:
        ref = Image.open(a.ref).convert("RGB")
        h = W
        ref = ref.resize((round(ref.width * h / ref.height), h), Image.LANCZOS)
        comp = Image.new("RGB", (ref.width + 2 * W, h))
        comp.paste(ref, (0, 0)); comp.paste(quadros[0], (ref.width, 0)); comp.paste(quadros[1], (ref.width + W, 0))
        comp.save(a.comparacao)


if __name__ == "__main__":
    main()
