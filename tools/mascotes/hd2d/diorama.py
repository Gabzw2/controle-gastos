#!/usr/bin/env python3
"""HD-2D, cenário: pátio de pedra antigo numa floresta enevoada (diorama 3D) renderizado no Blender (Cycles CPU).
Saída: SAIDA/fundo.png (beleza, com profundidade de campo) e SAIDA/profundidade.png (para névoa em pós) e
SAIDA/palco.json (onde ficam os pés dos personagens em pixels, e a escala px/metro no foco).
Uso: /tmp/bvenv/bin/python diorama.py SAIDA [--larg 1280 --alt 720 --amostras 64]
"""
import argparse, json, math, pathlib, random
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

random.seed(11)


def material(nome, cor, rug=0.85, ruido=0.0, escala=6.0, emis=None, forca=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rug
    if ruido:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = escala; nz.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].color = (*[c * (1 - ruido) for c in cor], 1)
        rp.color_ramp.elements[1].color = (*[min(1, c * (1 + ruido * 0.6)) for c in cor], 1)
        nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
        bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.35
        nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    else:
        b.inputs["Base Color"].default_value = (*cor, 1)
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = forca
    return m


def caixa(loc, esc, mat, rot=0.0, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = esc; o.rotation_euler.z = rot
    if bevel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 2
    o.data.materials.append(mat); return o


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("saida")
    ap.add_argument("--larg", type=int, default=1280); ap.add_argument("--alt", type=int, default=720)
    ap.add_argument("--amostras", type=int, default=64)
    a = ap.parse_args(); out = pathlib.Path(a.saida); out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    pedra = material("pedra", (0.20, 0.23, 0.29), ruido=0.35, escala=4)
    pedra2 = material("pedra2", (0.15, 0.17, 0.22), ruido=0.4, escala=3)
    musgo = material("musgo", (0.10, 0.20, 0.11), ruido=0.5, escala=9)
    grama = material("grama", (0.12, 0.26, 0.12), ruido=0.4, escala=12)
    folha = material("folha", (0.05, 0.12, 0.10), ruido=0.4, escala=5)
    tronco = material("tronco", (0.10, 0.08, 0.07), ruido=0.3)
    cristal = material("cristal", (0.3, 0.8, 1.0), rug=0.2, emis=(0.15, 0.65, 1.0), forca=3.5)
    chama = material("chama", (1, 0.6, 0.2), emis=(1.0, 0.55, 0.18), forca=25)
    # chão: grama + piso de lajes
    caixa((0, 0, -0.55), (40, 40, 1), grama)
    for i in range(-6, 7):
        for j in range(-3, 5):
            if abs(i) + max(0, j - 2) * 2 > 6 + random.random() * 1.5:
                continue
            w = 0.96
            caixa((i * 1.0 + random.uniform(-.02, .02), j * 1.0 + random.uniform(-.02, .02), random.uniform(-0.035, 0.0)),
                  (w, w, 0.12), pedra if (i + j) % 3 else pedra2, rot=random.uniform(-.03, .03), bevel=0.04)
    # degraus ao fundo
    for k in range(3):
        caixa((0, 5.2 + k * 0.6, 0.12 + k * 0.24), (9 - k * 1.4, 0.6, 0.24 + k * 0.48), pedra2, bevel=0.03)
    # colunas antigas
    for x, y, h in ((-5.2, 3.6, 3.4), (5.2, 3.6, 3.0), (-3.4, 6.4, 4.2), (3.4, 6.4, 2.2), (-6.5, 0.4, 1.4)):
        caixa((x, y, 0.15), (1.1, 1.1, 0.3), pedra2, bevel=0.05)
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.36, depth=h, location=(x, y, 0.3 + h / 2)); c = bpy.context.object
        c.data.materials.append(pedra); md = c.modifiers.new("b", "BEVEL"); md.width = 0.03
        for t in (0.35, h - 0.15):
            bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.44, depth=0.16, location=(x, y, 0.3 + t)); bpy.context.object.data.materials.append(pedra2)
        caixa((x, y, 0.3 + h + 0.12), (1.0, 1.0, 0.24), pedra2, bevel=0.04)
    # cristal guardião atrás do palco + braseiros
    caixa((0, 4.1, 0.5), (1.4, 1.4, 1.0), pedra2, bevel=0.06)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.42, radius2=0.0, depth=1.6, location=(0, 4.1, 1.8)); bpy.context.object.data.materials.append(cristal)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.42, radius2=0.0, depth=0.6, location=(0, 4.1, 0.75), rotation=(math.pi, 0, 0)); bpy.context.object.data.materials.append(cristal)
    bpy.ops.object.light_add(type="POINT", location=(0, 3.8, 1.8)); l = bpy.context.object; l.data.energy = 600; l.data.color = (0.4, 0.85, 1.0); l.data.shadow_soft_size = 0.6
    for x in (-2.8, 2.8):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.22, depth=0.9, location=(x, 1.6, 0.45)); bpy.context.object.data.materials.append(pedra2)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.17, location=(x, 1.6, 1.02)); bpy.context.object.data.materials.append(chama)
        bpy.ops.object.light_add(type="POINT", location=(x, 1.4, 1.25)); l = bpy.context.object; l.data.energy = 260; l.data.color = (1, 0.62, 0.28); l.data.shadow_soft_size = 0.2
    # floresta de fundo e arbustos
    for _ in range(46):
        x = random.uniform(-14, 14); y = random.uniform(7.5, 16)
        h = random.uniform(4, 8)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.18, depth=h, location=(x, y, h / 2)); bpy.context.object.data.materials.append(tronco)
        for k in range(3):
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.6 - k * 0.4, depth=2.4, location=(x, y, h * 0.55 + k * 1.1)); bpy.context.object.data.materials.append(folha)
    for _ in range(70):
        x = random.uniform(-11, 11); y = random.uniform(-6, 6)
        if abs(x) < 7.2 and -3.3 < y < 5.0:
            continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.25, 0.6), location=(x, y, 0.1)); bpy.context.object.data.materials.append(musgo if random.random() < .5 else folha)
    # tufos de grama em primeiro plano (desfocados pela câmera)
    for _ in range(140):
        x = random.uniform(-9, 9); y = random.uniform(-6.5, -3.4)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.05, depth=random.uniform(0.3, 0.7), location=(x, y, 0.15),
                                        rotation=(random.uniform(-.4, .4), random.uniform(-.4, .4), 0)); bpy.context.object.data.materials.append(grama)
    # luz: lua fria por trás (recorte) + preenchimento azul do céu
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(62), 0, math.radians(160))); s = bpy.context.object
    s.data.energy = 1.1; s.data.color = (0.62, 0.78, 1.0); s.data.angle = math.radians(4)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.06, 0.10, 0.20, 1); bg.inputs[1].default_value = 0.35
    # câmera de diorama
    bpy.ops.object.camera_add(location=(0, -9.6, 2.9)); cam = bpy.context.object; sc.camera = cam
    alvo = Vector((0, 0.6, 0.85)); d = alvo - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 40; cam.data.dof.use_dof = True; cam.data.dof.focus_distance = d.length; cam.data.dof.aperture_fstop = 0.9
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.amostras; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3
    sc.render.resolution_x, sc.render.resolution_y = a.larg, a.alt
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.filepath = str(out / "fundo.png"); bpy.ops.render.render(write_still=True)
    # profundidade (override de material, sem DOF)
    zmat = bpy.data.materials.new("z"); zmat.use_nodes = True; nt = zmat.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); cd = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 5; mr.inputs["From Max"].default_value = 26
    nt.links.new(cd.outputs["View Z Depth"], mr.inputs["Value"]); nt.links.new(mr.outputs[0], e.inputs["Color"]); nt.links.new(e.outputs[0], o.inputs["Surface"])
    sc.view_layers[0].material_override = zmat
    bg.inputs[0].default_value = (1, 1, 1, 1); cam.data.dof.use_dof = False
    sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"
    for ob in sc.objects:
        if ob.type == "LIGHT":
            ob.hide_render = True
    sc.render.filepath = str(out / "profundidade.png"); bpy.ops.render.render(write_still=True)
    # palco: posições dos pés e escala
    def px(p):
        v = world_to_camera_view(sc, cam, Vector(p)); return [round(v.x * a.larg, 1), round((1 - v.y) * a.alt, 1)]
    palco = {"larg": a.larg, "alt": a.alt, "pes": {"esq": px((-1.0, 0.0, 0.0)), "centro": px((0, 0.0, 0)), "dir": px((1.0, 0.0, 0.0))},
             "px_por_metro": round(px((0, 0, 1))[1] * -1 + px((0, 0, 0))[1], 1),
             "luzes": {"cristal": px((0, 4.1, 1.8)), "braseiro_e": px((-2.8, 1.6, 1.02)), "braseiro_d": px((2.8, 1.6, 1.02))}}
    (out / "palco.json").write_text(json.dumps(palco, indent=1)); print("PALCO", palco)


if __name__ == "__main__":
    main()
