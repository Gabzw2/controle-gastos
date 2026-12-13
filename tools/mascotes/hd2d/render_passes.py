#!/usr/bin/env python3
"""HD-2D v2, etapa 1 (Blender/bpy): renderiza os quadros de um mascote glb em passes "dados" para o pixelar.py.

Por quadro de cada clipe (CEL = 224, SUPER = 4 => 896 px de lado, 1 amostra, SEM antialias):
  <saida>/<clipe>/<kk>_a.png  albedo da rampa (magenta = fita de tinta do toon; alfa = cobertura)
  <saida>/<clipe>/<kk>_n.png  R,G = normal em espaço de câmera (x direita, y cima); B = id de material (classe, ver especies_hd2d.json)
  <saida>/<clipe>/<kk>_z.png  profundidade (R, 8 bits, perto = claro)
  <saida>/<clipe>/<kk>_o.png  oclusão ambiental (Cycles, 16x4 amostras, resolução 2 px por pixel de arte)
O pixelar.py faz a iluminação (luz principal cima/frente-esquerda, rim do lado oposto, especular) a partir disso.

Escala AUTOMÁTICA: a escala do render sai de especies_hd2d.json (altura do CORPO em px; asas/caudas não contam, a altura é
medida na faixa central da silhueta do quadro 0 do idle). Antes de renderizar, varre TODOS os quadros de TODOS os clipes (só
geometria, sem render) e, se algum pulo/asa passar da margem de 4 px, reduz a escala o mínimo necessário e avisa.
Câmera ortográfica 3/4 de frente com o personagem virado para a DIREITA da tela. Contornos contorno_* ficam ocultos.
No "falar" a mandíbula abre; no "dormir" os olhos fecham; o "idle" tem uma piscada de 2 quadros.
Grava meta.json com lift (px) por quadro, alturaPx, cabeça, escala usada e a rampa (rampa.png) extraída do glb.

Uso: /tmp/bvenv/bin/python render_passes.py ARQ.glb SAIDA --especie pato [--clipes idle,falar] [--fps 10]
"""
import argparse, json, math, pathlib, sys, time
import numpy as np
import bpy
from mathutils import Matrix, Vector

AQUI = pathlib.Path(__file__).resolve().parent
U_BASE = 0.78        # coluna da faixa "base" nas rampas toon
LIM_TINTA = 31 / 32  # última linha da rampa = fitas pretas das linhas internas
FRASE = "Oi! Vamos economizar juntos hoje? Olha o saldo do mes!"
AZ, ELEV, DIST = -28.0, 12.0, 4.0   # azimute negativo = personagem virado para a direita da tela
SUPER = 4
AO_RES = 2           # pixels de render por pixel de arte no passe de AO


def abertura(c):
    c = c.lower()
    for letras, v in (("aáàâã", 1.0), ("oóôõ", 0.8), ("eéê", 0.65), ("uú", 0.5), ("ií", 0.4), ("bmp", 0.0), ("fv", 0.12)):
        if c in letras:
            return v
    return 0.25 if c.isalpha() else 0.0


def montar_materiais():
    """Um material de dados: Value 'modo' (0 albedo, 1 normal+id, 2 profundidade, 3 AO) escolhe o que sai na emissão."""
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
        # normal de câmera (x,y) + id de material no azul
        vt = nt.nodes.new("ShaderNodeVectorTransform"); vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "CAMERA"
        nt.links.new(geo.outputs["Normal"], vt.inputs[0])
        sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(vt.outputs[0], sp.inputs[0])
        nx = nt.nodes.new("ShaderNodeMath"); nx.operation = "MULTIPLY_ADD"; nx.inputs[1].default_value = 0.5; nx.inputs[2].default_value = 0.5
        ny = nt.nodes.new("ShaderNodeMath"); ny.operation = "MULTIPLY_ADD"; ny.inputs[1].default_value = 0.5; ny.inputs[2].default_value = 0.5
        nt.links.new(sp.outputs[0], nx.inputs[0]); nt.links.new(sp.outputs[1], ny.inputs[0])
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        idn = nt.nodes.new("ShaderNodeMath"); idn.operation = "DIVIDE"; idn.inputs[1].default_value = 255.0
        nt.links.new(oi.outputs["Object Index"], idn.inputs[0])
        nmid = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(nx.outputs[0], nmid.inputs[0]); nt.links.new(ny.outputs[0], nmid.inputs[1]); nt.links.new(idn.outputs[0], nmid.inputs[2])
        # profundidade
        cd = nt.nodes.new("ShaderNodeCameraData")
        zm = nt.nodes.new("ShaderNodeMapRange"); zm.inputs["From Min"].default_value = DIST - 2.0; zm.inputs["From Max"].default_value = DIST + 2.0
        zm.inputs["To Min"].default_value = 1.0; zm.inputs["To Max"].default_value = 0.0
        nt.links.new(cd.outputs["View Z Depth"], zm.inputs["Value"])
        # oclusão ambiental
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.samples = 16; ao.inside = False; ao.only_local = False
        ad = nt.nodes.new("ShaderNodeValue"); ad.name = "aodist"; ad.outputs[0].default_value = 0.1
        nt.links.new(ad.outputs[0], ao.inputs["Distance"])
        aoc = nt.nodes.new("ShaderNodeCombineXYZ")
        for i in range(3):
            nt.links.new(ao.outputs["AO"], aoc.inputs[i])
        # seletor encadeado
        modo = nt.nodes.new("ShaderNodeValue"); modo.name = "modo"; modo.label = "modo"
        cor = alb.outputs["Result"]
        for k, src in ((1, nmid.outputs[0]), (2, zm.outputs[0]), (3, aoc.outputs[0])):
            isk = nt.nodes.new("ShaderNodeMath"); isk.operation = "COMPARE"; isk.inputs[1].default_value = k; isk.inputs[2].default_value = 0.1
            nt.links.new(modo.outputs[0], isk.inputs[0])
            mk = nt.nodes.new("ShaderNodeMix"); mk.data_type = "RGBA"
            nt.links.new(isk.outputs[0], mk.inputs["Factor"]); nt.links.new(cor, mk.inputs["A"]); nt.links.new(src, mk.inputs["B"])
            cor = mk.outputs["Result"]
        nt.links.new(cor, em.inputs["Color"])


def por_modo(v):
    for m in bpy.data.materials:
        if m.use_nodes and "modo" in m.node_tree.nodes:
            m.node_tree.nodes["modo"].outputs[0].default_value = v


def ao_dist(v):
    for m in bpy.data.materials:
        if m.use_nodes and "aodist" in m.node_tree.nodes:
            m.node_tree.nodes["aodist"].outputs[0].default_value = v


def classe_objeto(nome, cfg, esp):
    n = nome.lower()
    ids = cfg["classeId"]
    for cls in ("olho", "gema", "metal", "tecido"):
        if any(p in n for p in cfg["palavrasObjeto"][cls]):
            return ids[cls]
    return ids[cfg["especies"][esp]["classeCorpo"]]


def vertices_mundo(deps, objs):
    """Vértices (mundo) de todas as malhas visíveis no quadro atual, avaliadas com o esqueleto."""
    pts = []
    for o in objs:
        oe = o.evaluated_get(deps)
        me = oe.to_mesh()
        n = len(me.vertices)
        if n:
            a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a)
            a = a.reshape(n, 3)
            M = np.array(oe.matrix_world, np.float32)
            pts.append(a @ M[:3, :3].T + M[:3, 3])
        oe.to_mesh_clear()
    return np.concatenate(pts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("glb"); ap.add_argument("saida")
    ap.add_argument("--especie", default="")
    ap.add_argument("--fps", type=float, default=10)
    ap.add_argument("--clipes", default="")
    ap.add_argument("--super", type=int, default=SUPER)
    ap.add_argument("--render", default="", help="renderiza só estes clipes (a medição de escala varre todos os de --clipes)")
    ap.add_argument("--so-medir", action="store_true", help="só mede e grava meta.json (sem renderizar)")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
    cfg = json.loads((AQUI / "especies_hd2d.json").read_text())
    esp = a.especie or pathlib.Path(a.glb).stem.split("_")[0]
    CEL, PEY, MARG = cfg["cel"], cfg["peY"], cfg["margem"]
    alvo_px = cfg["especies"][esp]["alturaCorpoPx"]
    out = pathlib.Path(a.saida); out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=a.glb)
    sc = bpy.context.scene
    visiveis = []
    for o in list(sc.objects):
        if o.type != "MESH":
            continue
        if o.name.startswith("contorno") or o.parent is None:
            o.hide_render = True  # contornos invertidos e a forma de osso "Icosphere" do importador
        else:
            visiveis.append(o)
            o.pass_index = classe_objeto(o.name, cfg, esp)
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1
    sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 8
    sc.cycles.filter_width = 0.01; sc.cycles.pixel_filter_type = "BOX"
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.use_persistent_data = True
    img = next((i for i in bpy.data.images if i.size[0] == 256), None)
    if img is not None:
        img.save_render(str(out / "rampa.png"))
    montar_materiais()
    # ---- câmera (orientação fixa; posição calculada depois da medição)
    el, az = math.radians(ELEV), math.radians(AZ)
    dirc = Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
    quat = (-dirc).to_track_quat("-Z", "Y")
    Rm = quat.to_matrix()
    right = np.array(Rm @ Vector((1, 0, 0))); up = np.array(Rm @ Vector((0, 1, 0)))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.clip_start = 0.1; cam.data.clip_end = 20
    cam.rotation_euler = quat.to_euler()
    arm = next(o for o in sc.objects if o.type == "ARMATURE")
    ad = arm.animation_data_create()
    jaw = bpy.data.objects.get("mandibula") or bpy.data.objects.get("boca")
    olhos = [o for o in (bpy.data.objects.get("olho_e"), bpy.data.objects.get("olho_d")) if o is not None]
    olhos_rep = [o.matrix_basis.copy() for o in olhos]
    jaw_rep = jaw.matrix_basis.copy() if jaw else None
    nomes = a.clipes.split(",") if a.clipes else [c for c in cfg["clipes"] if any(x.name.split("|")[-1] == c for x in bpy.data.actions)]
    fps_cena = sc.render.fps / sc.render.fps_base
    deps = bpy.context.evaluated_depsgraph_get()

    def preparar(nome):
        act = next((x for x in bpy.data.actions if x.name == nome or x.name.split("|")[-1] == nome), None)
        if act is None:
            return None
        for tr in list(ad.nla_tracks):
            ad.nla_tracks.remove(tr)
        ad.action = act
        if getattr(act, "slots", None):
            try: ad.action_slot = act.slots[0]
            except Exception: pass
        f0, f1 = act.frame_range
        dur = (f1 - f0) / fps_cena
        n = max(2, int(round(dur * a.fps)))
        return act, f0, dur, n

    estado = {"boca": 0.0}

    def pose(nome, k, n, f0, dur):
        t = dur * k / n
        f = f0 + t * fps_cena
        sc.frame_set(int(math.floor(f)), subframe=f % 1)
        if jaw is not None:
            if nome == "falar":
                alvo_b = abertura(FRASE[int(t * 14) % len(FRASE)])
                estado["boca"] += (alvo_b - estado["boca"]) * (1 - math.exp(-(32 if alvo_b > estado["boca"] else 18) / a.fps))
            else:
                estado["boca"] = 0.0
            if jaw.name == "mandibula":
                jaw.matrix_basis = jaw_rep @ Matrix.Rotation(math.radians(22 * estado["boca"]), 4, "X")
            else:
                jaw.matrix_basis = jaw_rep @ Matrix.Diagonal((1, 1, (0.05 + 0.95 * estado["boca"]) / 0.05, 1))
        pisca = nome == "idle" and int(n * 0.6) <= k < int(n * 0.6) + 2   # piscada embutida: 2 quadros
        for o, rep in zip(olhos, olhos_rep):
            o.matrix_basis = rep @ Matrix.Diagonal((1, 1, 0.12, 1)) if (nome == "dormir" or pisca) else rep

    # ---- medição: quadro 0 do idle define o corpo; varredura de todos os quadros define a margem
    base = preparar("idle") or preparar(nomes[0])
    _, f0, dur, n = base
    estado["boca"] = 0.0
    pose("idle", 0, n, f0, dur)
    P0 = vertices_mundo(deps, visiveis)
    r0, u0 = P0 @ right, P0 @ up
    q1, q3 = np.percentile(r0, [25, 75])
    banda = (r0 >= q1) & (r0 <= q3)
    h_corpo = float(u0[banda].max() - u0[banda].min())
    ancora_r = float((q1 + q3) / 2)
    if cfg["especies"][esp].get("ancora") == "caixa":   # corpo assimétrico (cabeça de um lado, cauda do outro): centra pela caixa
        ancora_r = float((r0.min() + r0.max()) / 2)
    ancora_v = float(u0.min())
    zmin0 = float(P0[:, 2].min())
    ppm = alvo_px / h_corpo
    cabeca_i = int(np.argmax(np.where(banda, u0, -1e9)))
    cab_r, cab_v = float(r0[cabeca_i]), float(u0[cabeca_i])
    ext = {}
    esq = dire = topo = 0.0
    for nome in nomes:
        pr = preparar(nome)
        if pr is None:
            print("sem clipe", nome); continue
        _, f0c, durc, nc = pr
        estado["boca"] = 0.0
        lifts = []; 
        for k in range(nc):
            pose(nome, k, nc, f0c, durc)
            P = vertices_mundo(deps, visiveis)
            rr, uu = P @ right - ancora_r, P @ up - ancora_v
            esq = max(esq, -float(rr.min())); dire = max(dire, float(rr.max()))
            topo = max(topo, float(uu.max()))
            lifts.append(float(P[:, 2].min() - zmin0))
        ext[nome] = (durc, nc, lifts)
    # escala final: tudo dentro de [MARG+1, CEL-MARG-1] (o contorno de 1 px ocupa a última casa)
    ccx = CEL / 2
    lim = [1.0]
    if esq > 0: lim.append((ccx - (MARG + 1)) / (esq * ppm))
    if dire > 0: lim.append((CEL - MARG - 1 - ccx) / (dire * ppm))
    if topo > 0: lim.append((PEY - (MARG + 1)) / (topo * ppm))
    reducao = min(lim)
    print(f"extensao (px, sem reducao): esquerda {esq * ppm:.0f} direita {dire * ppm:.0f} topo {topo * ppm:.0f}; limites de escala {[round(x, 3) for x in lim]}")
    if reducao < 0.999:
        print(f"AVISO: escala reduzida para {reducao:.3f}x (asa/pulo passaria da margem de {MARG}px); corpo final {alvo_px * reducao:.1f}px")
    ppm *= min(1.0, reducao)
    # ---- posiciona a câmera: âncora (centro da faixa, ponto mais baixo) em (CEL/2, PEY)
    vC = ancora_v + (PEY - CEL / 2) / ppm
    centro = ancora_r * right + vC * up
    cam.data.ortho_scale = CEL / ppm
    cam.location = Vector(centro) + dirc * DIST
    ao_dist(min(0.35, 10.0 / ppm))   # ~10 px de arte
    meta = {"cel": CEL, "peY": PEY, "fps": a.fps, "especie": esp, "ppm": ppm, "reducao": min(1.0, reducao),
            "alturaPx": round(h_corpo * ppm, 1),
            "cabeca": [round(CEL / 2 + (cab_r - ancora_r) * ppm), round(PEY - (cab_v - ancora_v) * ppm)],
            "super": a.super, "clipes": {}}
    for nome, (durc, nc, lifts) in ext.items():
        meta["clipes"][nome] = {"quadros": nc, "dur": durc,
                                "lift": [max(0, int(round(l * math.cos(el) * ppm))) for l in lifts]}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print(f"corpo {h_corpo:.3f} m -> {meta['alturaPx']} px (ppm {ppm:.1f})")
    if a.so_medir:
        return
    # ---- render
    renderizar = a.render.split(",") if a.render else list(ext)
    for nome, (durc, nc, _) in ext.items():
        if nome not in renderizar:
            continue
        pr = preparar(nome); _, f0c, durc, nc = pr
        estado["boca"] = 0.0
        d = out / nome; d.mkdir(exist_ok=True)
        t0 = time.time()
        for k in range(nc):
            pose(nome, k, nc, f0c, durc)
            for modo, suf in ((0, "a"), (1, "n"), (2, "z"), (3, "o")):
                por_modo(modo)
                sc.cycles.samples = 4 if modo == 3 else 1
                R = CEL * (AO_RES if modo == 3 else a.super)
                sc.render.resolution_x = sc.render.resolution_y = R
                sc.view_settings.view_transform = "Standard" if modo == 0 else "Raw"
                sc.render.filepath = str(d / f"{k:02d}_{suf}.png")
                bpy.ops.render.render(write_still=True)
        print(f"clipe {nome} {nc} quadros {time.time() - t0:.1f}s", flush=True)
    if jaw is not None:
        jaw.matrix_basis = jaw_rep


if __name__ == "__main__":
    main()
