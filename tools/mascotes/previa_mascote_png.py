#!/usr/bin/env python3
"""Renderiza glb de mascote em PNG transparente, com o enquadramento do app (MascotStage):
focal 28 mm, sensor 24 mm (vertical), camera a 2.0, elevacao 10 graus, alvo y=0.08, chao y=-0.45, modelo normalizado a 1.
Usa o material toon de previa_toon.py. Rode com o python do Blender (bpy):
  /tmp/bvenv/bin/python previa_mascote_png.py SAIDA_DIR TAM nome1 nome2 ...   (nomes = glb em assets/mascotes)
Saida: SAIDA_DIR/<nome>.png quadrado TAM x TAM (mesma area visivel do Canvas da aura).
"""
import math
import pathlib
import sys

import bpy
from mathutils import Vector

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / "toon"))
import previa_toon as pt  # noqa: E402

ASSETS = AQUI.parent.parent / "app/src/main/assets/mascotes"
GROUND_Y, TARGET_Y, DIST, ELEV = -0.45, 0.08, 2.0, 10.0


def renderizar(nome, saida, tam, az=22.0):
    sc = pt.cena(ASSETS / f"{nome}.glb", tam, 24)
    img = next((i for i in bpy.data.images if i.size[0] == 256), None)
    pt.ligar_texturas(img)
    sc.render.film_transparent = True
    # normaliza: maior extensao = 1, centro em x/y, pe no chao (app y -> blender z)
    for o in list(bpy.context.scene.objects):  # forma de osso "Icosphere" criada pelo importador glTF
        if o.type == "MESH" and o.parent is None:
            bpy.data.objects.remove(o)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector((min(p[i] for p in pts) for i in range(3)))
    mx = Vector((max(p[i] for p in pts) for i in range(3)))
    ext = max(mx - mn)
    raiz = bpy.data.objects.new("raiz", None)
    sc.collection.objects.link(raiz)
    for o in bpy.context.scene.objects:
        if o.parent is None and o is not raiz:
            o.parent = raiz
    s = 1.0 / ext
    raiz.scale = (s, s, s)
    c = (mn + mx) / 2
    raiz.location = (-c.x * s, -c.y * s, GROUND_Y - mn.z * s)
    # camera do app. Blender: frente do personagem = -Y; az gira a camera em torno do alvo
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 28
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 24
    cy = DIST * math.sin(math.radians(ELEV))
    cz = DIST * math.cos(math.radians(ELEV))
    a = math.radians(az)
    cam.location = Vector((cz * math.sin(a), -cz * math.cos(a), cy))
    d = Vector((0, 0, TARGET_Y)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(saida)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    tam = int(sys.argv[2])
    for nome in sys.argv[3:]:
        renderizar(nome, out / f"{nome}.png", tam)
