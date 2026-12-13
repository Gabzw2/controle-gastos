#!/usr/bin/env python3
"""HD-2D, etapa 1 (Blender/bpy): renderiza os quadros de um mascote glb em passes "dados" para virar pixel art.

Para cada quadro de cada clipe gera, em resolução SUPER x a do sprite e SEM antialias (1 amostra):
  <saida>/<clipe>/<k>_a.png  albedo (cor base da rampa; magenta = fita de tinta preta do toon; alfa = cobertura)
  <saida>/<clipe>/<k>_n.png  normal em espaço de câmera (rgb = n*0.5+0.5)
  <saida>/<clipe>/<k>_z.png  profundidade (16 bits, perto = claro)
Câmera ortográfica 3/4 (sprites não têm perspectiva). Os contornos invertidos do toon (contorno_*) ficam ocultos.
No clipe "falar" a mandíbula abre e fecha como o lip-sync do app.

Uso: /tmp/bvenv/bin/python render_passes.py ARQ.glb SAIDA --cel 96 --super 6 --fps 10 [--clipes idle,falar] [--escala 1.25]
"""
import argparse, json, math, pathlib, sys
import bpy
from mathutils import Matrix, Vector

U_BASE = 0.78       # coluna da faixa "base" nas rampas toon
LIM_TINTA = 31 / 32  # última linha da rampa = fitas pretas das linhas internas

FRASE = "Oi! Vamos economizar juntos hoje? Olha o saldo do mes!"


def abertura(c):
    c = c.lower()
    for letras, v in (("aáàâã", 1.0), ("oóôõ", 0.8), ("eéê", 0.65), ("uú", 0.5), ("ií", 0.4), ("bmp", 0.0), ("fv", 0.12)):
        if c in letras:
            return v
    return 0.25 if c.isalpha() else 0.0


def montar_materiais():
    """Um material de dados: Value 'modo' (0 albedo, 1 normal, 2 profundidade) escolhe o que sai na emissão."""
    img = next((i for i in bpy.data.images if i.size[0] == 256), None)
    for m in bpy.data.materials:
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
        nt.links.new(em.outputs[0], mix.inputs[1])
        nt.links.new(tr.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        texturizado = m.name.startswith("toon") and img is not None
        # albedo: textura na coluna base, linha do UV; tinta -> magenta. Material sem rampa (olhos) = preto chapado
        uv = nt.nodes.new("ShaderNodeUVMap")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sep.inputs[0])
        comb = nt.nodes.new("ShaderNodeCombineXYZ"); comb.inputs[0].default_value = U_BASE
        nt.links.new(sep.outputs[1], comb.inputs[1])
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = "Closest"
        nt.links.new(comb.outputs[0], tex.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = LIM_TINTA
        nt.links.new(sep.outputs[1], gt.inputs[0])
        alb = nt.nodes.new("ShaderNodeMix"); alb.data_type = "RGBA"; alb.inputs["B"].default_value = (1, 0, 1, 1)
        nt.links.new(gt.outputs[0], alb.inputs["Factor"])
        if texturizado:
            nt.links.new(tex.outputs[0], alb.inputs["A"])
        else:
            alb.inputs["Factor"].default_value = 0.0
            nt.links.remove(alb.inputs["Factor"].links[0])
            alb.inputs["A"].default_value = (0.006, 0.005, 0.009, 1)
        # normal de câmera
        vt = nt.nodes.new("ShaderNodeVectorTransform"); vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "CAMERA"
        nt.links.new(geo.outputs["Normal"], vt.inputs[0])
        nm = nt.nodes.new("ShaderNodeVectorMath"); nm.operation = "MULTIPLY_ADD"
        nm.inputs[1].default_value = (0.5, 0.5, -0.5); nm.inputs[2].default_value = (0.5, 0.5, 0.5)  # câmera olha -Z: z para fora = +
        nt.links.new(vt.outputs[0], nm.inputs[0])
        # profundidade
        cd = nt.nodes.new("ShaderNodeCameraData")
        zm = nt.nodes.new("ShaderNodeMapRange"); zm.inputs["From Min"].default_value = 1.0; zm.inputs["From Max"].default_value = 5.0
        zm.inputs["To Min"].default_value = 1.0; zm.inputs["To Max"].default_value = 0.0
        nt.links.new(cd.outputs["View Z Depth"], zm.inputs["Value"])
        # seletor
        modo = nt.nodes.new("ShaderNodeValue"); modo.name = "modo"; modo.label = "modo"
        is1 = nt.nodes.new("ShaderNodeMath"); is1.operation = "COMPARE"; is1.inputs[1].default_value = 1; is1.inputs[2].default_value = 0.1
        is2 = nt.nodes.new("ShaderNodeMath"); is2.operation = "COMPARE"; is2.inputs[1].default_value = 2; is2.inputs[2].default_value = 0.1
        nt.links.new(modo.outputs[0], is1.inputs[0]); nt.links.new(modo.outputs[0], is2.inputs[0])
        m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = "RGBA"
        nt.links.new(is1.outputs[0], m1.inputs["Factor"]); nt.links.new(alb.outputs["Result"], m1.inputs["A"]); nt.links.new(nm.outputs[0], m1.inputs["B"])
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"
        nt.links.new(is2.outputs[0], m2.inputs["Factor"]); nt.links.new(m1.outputs["Result"], m2.inputs["A"]); nt.links.new(zm.outputs[0], m2.inputs["B"])
        nt.links.new(m2.outputs["Result"], em.inputs["Color"])


def por_modo(v):
    for m in bpy.data.materials:
        if m.use_nodes and "modo" in m.node_tree.nodes:
            m.node_tree.nodes["modo"].outputs[0].default_value = v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb"); ap.add_argument("saida")
    ap.add_argument("--cel", type=int, default=96, help="lado do quadro do sprite em pixels de arte")
    ap.add_argument("--super", type=int, default=6)
    ap.add_argument("--fps", type=float, default=10)
    ap.add_argument("--clipes", default="")
    ap.add_argument("--escala", type=float, default=1.25, help="metros visíveis na altura do quadro (ortho)")
    ap.add_argument("--alvo-z", type=float, default=0.5)
    ap.add_argument("--az", type=float, default=28)
    ap.add_argument("--elev", type=float, default=12)
    a = ap.parse_args()
    out = pathlib.Path(a.saida); out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=a.glb)
    sc = bpy.context.scene
    for o in list(sc.objects):
        if o.type == "MESH" and (o.name.startswith("contorno") or o.parent is None):
            o.hide_render = True  # contornos invertidos e a forma de osso "Icosphere" do importador
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1
    sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 8
    sc.cycles.filter_width = 0.01; sc.cycles.pixel_filter_type = "BOX"
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.image_settings.color_mode = "RGBA"
    R = a.cel * a.super
    sc.render.resolution_x = sc.render.resolution_y = R
    montar_materiais()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = a.escala; cam.data.clip_start = 0.1; cam.data.clip_end = 20
    az, el = math.radians(a.az), math.radians(a.elev); D = 3.0
    alvo = Vector((0, 0, a.alvo_z))
    cam.location = alvo + Vector((D * math.cos(el) * math.sin(az), -D * math.cos(el) * math.cos(az), D * math.sin(el)))
    cam.rotation_euler = (alvo - cam.location).to_track_quat("-Z", "Y").to_euler()
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    ad = arm.animation_data_create()
    jaw = bpy.data.objects.get("mandibula") or bpy.data.objects.get("boca")
    olhos = [o for o in (bpy.data.objects.get("olho_e"), bpy.data.objects.get("olho_d")) if o is not None]
    olhos_rep = [o.matrix_basis.copy() for o in olhos]
    jaw_rep = jaw.matrix_basis.copy() if jaw else None
    nomes = a.clipes.split(",") if a.clipes else [x.name for x in bpy.data.actions]
    meta = {"cel": a.cel, "fps": a.fps, "clipes": {}}
    fps_cena = sc.render.fps / sc.render.fps_base
    for nome in nomes:
        act = next((x for x in bpy.data.actions if x.name == nome or x.name.split("|")[-1] == nome), None)
        if act is None:
            print("sem clipe", nome); continue
        for tr in list(ad.nla_tracks):
            ad.nla_tracks.remove(tr)
        ad.action = act
        if getattr(act, "slots", None):
            try: ad.action_slot = act.slots[0]
            except Exception: pass
        f0, f1 = act.frame_range
        dur = (f1 - f0) / fps_cena
        n = max(2, int(round(dur * a.fps)))
        d = out / nome; d.mkdir(exist_ok=True)
        boca_v = 0.0
        for k in range(n):
            t = dur * k / n
            f = f0 + t * fps_cena
            sc.frame_set(int(math.floor(f)), subframe=f % 1)
            if jaw is not None:
                if nome == "falar":
                    alvo_b = abertura(FRASE[int(t * 14) % len(FRASE)])
                    boca_v += (alvo_b - boca_v) * (1 - math.exp(-(32 if alvo_b > boca_v else 18) / a.fps))
                else:
                    boca_v = 0.0
                if jaw.name == "mandibula":
                    jaw.matrix_basis = jaw_rep @ Matrix.Rotation(math.radians(22 * boca_v), 4, "X")
                else:
                    jaw.matrix_basis = jaw_rep @ Matrix.Diagonal((1, 1, (0.05 + 0.95 * boca_v) / 0.05, 1))
            for o, rep in zip(olhos, olhos_rep):  # dormindo: olhos fechados (viram um traço)
                o.matrix_basis = rep @ Matrix.Diagonal((1, 1, 0.12, 1)) if nome == "dormir" else rep
            for modo, suf, prof in ((0, "a", "8"), (1, "n", "8"), (2, "z", "16")):
                por_modo(modo)
                sc.view_settings.view_transform = "Standard" if modo == 0 else "Raw"
                sc.render.image_settings.color_depth = prof
                sc.render.filepath = str(d / f"{k:02d}_{suf}.png")
                bpy.ops.render.render(write_still=True)
        meta["clipes"][nome] = {"quadros": n, "dur": dur}
        print("clipe", nome, n, "quadros")
    if jaw is not None:
        jaw.matrix_basis = jaw_rep
    (out / "meta.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
