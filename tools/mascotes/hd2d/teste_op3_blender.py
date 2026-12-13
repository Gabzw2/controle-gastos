#!/usr/bin/env python3
"""Comparativo, abordagem 3: Blender 3D polido (Subdivision Surface + Principled BSDF + luz suave de 3 pontos) -> pixel art.

Parte do glb final do Dragão Negro (/tmp/lote1/besta2/final/dragao_negro.glb, com esqueleto e 13 clipes). NÃO altera o
pipeline existente: tudo acontece em memória no Blender.
  1. importa o glb; apaga contornos (contorno_*), a forma de osso (Icosphere) e as fitas de linha interna (linha 31 da rampa);
  2. troca o material toon por um Principled por "linha" da rampa (a coordenada V de cada face diz a peça: pele, escama
     do dorso, placas ventrais, membrana, veios...), com emissão ciano nos veios/gemas/pontas e olho emissivo;
  3. Shade Smooth + Subdivision Surface (render nível 3; creases em chifres/garras/espinhos para manter a ponta);
  4. 3 pontos: key quente suave, fill frio, rim ciano forte atrás; Cycles CPU com denoise; fundo transparente;
     câmera ortográfica 3/4 virada para a direita (az -28, elev 12, igual ao render_passes.py);
  5. renderiza em alta (768), reduz com média de área para 96, alfa binário, limpa pixels soltos, contorno índigo de 1 px
     só na silhueta, escala 2x NEAREST (192x192) e grava idle.png / feliz.png (tiras) + meta.json.

Uso: /tmp/bvenv/bin/python teste_op3_blender.py [--saida DIR] [--res 768] [--amostras 32] [--nivel 3] [--so-pos]
"""
import argparse, json, math, pathlib, sys, time
import numpy as np
import bpy
from mathutils import Matrix, Vector

GLB = "/tmp/lote1/besta2/final/dragao_negro.glb"
AQUI = pathlib.Path(__file__).resolve().parent
SAIDA = AQUI / "pagina" / "comparativo" / "op3"
TRAB = pathlib.Path("/tmp/op3_trab")
AZ, ELEV, DIST = -28.0, 12.0, 4.0
CEL, PE_Y = 96, 88          # arte 96x96 (depois 2x -> 192); pés em y=88 (=176 de 192)
MARG = 3

LINHAS = ["pele", "barriga", "barriga2", "focinho", "chifre", "asa", "osso", "espinho", "rubor", "preto", "branco", "iris",
          "boca", "lingua", "pele2", "mem2", "garra", "metal", "metal2", "gema", "gema2", "veio", "veio2", "chama", "chama2",
          "lamina", "lamina2", "fogo_a", "fogo_b", "cristal", "cristal2", "tinta"]
# nome -> (cor sRGB hex, rugosidade, metálico, emissão (força), cor da emissão ou None, subsurface)
MAT = {
    "pele":     ("3C4968", 0.42, 0.10, 0, None),
    "pele2":    ("1B2133", 0.34, 0.20, 0, None),     # escama do dorso: obsidiana polida
    "barriga":  ("7E8CAA", 0.50, 0.00, 0, None),     # placas ventrais cinza-azuladas
    "barriga2": ("5A6788", 0.50, 0.00, 0, None),
    "focinho":  ("485775", 0.45, 0.05, 0, None),
    "chifre":   ("6C7996", 0.42, 0.00, 0, None),
    "asa":      ("3A2E8C", 0.55, 0.00, 0.0, None),   # membrana índigo
    "mem2":     ("6657D6", 0.55, 0.00, 0.25, "6657D6"),
    "osso":     ("12162A", 0.38, 0.15, 0, None),
    "espinho":  ("58647F", 0.42, 0.00, 0, None),
    "rubor":    ("000000", 0.6, 0, 0, None),
    "preto":    ("050509", 0.2, 0, 0, None),
    "branco":   ("8FF2FF", 0.3, 0, 1.4, "7FEFFF"),
    "iris":     ("12B4EA", 0.3, 0, 1.3, "36E6FF"),
    "boca":     ("2A0E1C", 0.6, 0, 0, None),
    "lingua":   ("C0506A", 0.5, 0, 0, None),
    "garra":    ("E4ECF6", 0.30, 0.00, 0, None),
    "metal":    ("AEBBD0", 0.28, 0.80, 0, None),
    "metal2":   ("55668A", 0.35, 0.70, 0, None),
    "gema":     ("19D4F2", 0.2, 0, 2.5, "19D4F2"),
    "gema2":    ("7AF0FF", 0.2, 0, 3.0, "7AF0FF"),
    "veio":     ("27D9FF", 0.3, 0, 2.6, "27D9FF"),   # energia ciano nos veios
    "veio2":    ("D2FBFF", 0.3, 0, 3.2, "BFF6FF"),
    "chama":    ("1FB4E8", 0.3, 0, 2.6, "1FB4E8"),
    "chama2":   ("BFF4FF", 0.3, 0, 3.2, "BFF4FF"),
    "lamina":   ("1593C8", 0.3, 0, 1.0, "1D9FD0"),
    "lamina2":  ("4FD0FA", 0.3, 0, 1.5, "8DEBFF"),
    "fogo_a":   ("B070FF", 0.3, 0, 2.6, "B070FF"),   # energia roxa na ponta da cauda
    "fogo_b":   ("F0D8FF", 0.3, 0, 3.2, "F0D8FF"),
    "cristal":  ("29C7F0", 0.2, 0, 2.4, "29C7F0"),
    "cristal2": ("BFF4FF", 0.2, 0, 3.0, "BFF4FF"),
}
CREASE = {"chifre": 0.8, "garra": 0.8, "espinho": 0.7, "lamina": 0.7, "lamina2": 0.7, "osso": 0.0}
CONTORNO = (0x1C, 0x17, 0x4A)


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c] + [1.0]


def criar_materiais():
    mats = {}
    for nome, (hexa, rug, met, em, ecor) in MAT.items():
        m = bpy.data.materials.new("p_" + nome)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = srgb(hexa)
        b.inputs["Roughness"].default_value = rug
        b.inputs["Metallic"].default_value = met
        if "Specular IOR Level" in b.inputs:
            b.inputs["Specular IOR Level"].default_value = 0.55
        if em > 0:
            b.inputs["Emission Color"].default_value = srgb(ecor or hexa)
            b.inputs["Emission Strength"].default_value = em
        mats[nome] = m
    return mats


def preparar_cena(nivel):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    sc = bpy.context.scene
    mats = criar_materiais()
    nomes_mat = list(MAT)
    visiveis = []
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            continue
        if o.name.startswith("contorno") or o.parent is None:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        me = o.data
        uv = me.uv_layers.active.data
        # linha da rampa de cada face (V da UV: linha r ocupa [r/32, (r+1)/32])
        linha = np.array([min(31, int(sum(uv[l].uv[1] for l in p.loop_indices) / p.loop_total * 32)) for p in me.polygons])
        # fitas de linha interna (linha 31) saem
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        apagar = [bm.faces[i] for i in np.nonzero(linha == 31)[0]]
        if apagar:
            bmesh.ops.delete(bm, geom=apagar, context="FACES")
        bm.to_mesh(me); bm.free()
        # recalcula linhas das faces que restaram
        uv = me.uv_layers.active.data
        linha = np.array([min(31, int(sum(uv[l].uv[1] for l in p.loop_indices) / p.loop_total * 32)) for p in me.polygons])
        me.materials.clear()
        usados = sorted(set(linha.tolist()))
        idx = {}
        for r in usados:
            nm = LINHAS[r]
            me.materials.append(mats[nm]); idx[r] = len(me.materials) - 1
        mi = np.array([idx[r] for r in linha], np.int32)
        me.polygons.foreach_set("material_index", mi)
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        if "sharp_face" in me.attributes:
            me.attributes.remove(me.attributes["sharp_face"])
        # creases: arestas de chifres/garras/espinhos seguram a ponta
        if "crease_edge" not in me.attributes:
            me.attributes.new("crease_edge", "FLOAT", "EDGE")
        cr = np.zeros(len(me.edges), np.float32)
        ev = {}
        for p, r in zip(me.polygons, linha):
            c = CREASE.get(LINHAS[r], 0.0)
            if c > 0:
                for ek in p.edge_keys:
                    pass
        edge_idx = {tuple(sorted(e.vertices)): e.index for e in me.edges}
        for p, r in zip(me.polygons, linha):
            c = CREASE.get(LINHAS[r], 0.0)
            if c > 0:
                for k in p.edge_keys:
                    i = edge_idx[tuple(sorted(k))]
                    cr[i] = max(cr[i], c)
        me.attributes["crease_edge"].data.foreach_set("value", cr)
        me.update()
        # olhos ficam menos subdivididos (já são lisos)
        sub = o.modifiers.new("sub", "SUBSURF")
        sub.levels = 0; sub.render_levels = nivel if o.name not in ("olho_d", "olho_e") else 2
        sub.use_limit_surface = True
        sub.quality = 3
        visiveis.append(o)
    return sc, visiveis


def luzes_e_camera(sc):
    el, az = math.radians(ELEV), math.radians(AZ)
    dirc = Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
    quat = (-dirc).to_track_quat("-Z", "Y")
    Rm = quat.to_matrix()
    right = Rm @ Vector((1, 0, 0)); up = Rm @ Vector((0, 1, 0))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = "ORTHO"; cam.data.clip_start = 0.1; cam.data.clip_end = 30
    cam.rotation_euler = quat.to_euler()

    def area(nome, pos, alvo, cor, w, tam):
        d = bpy.data.lights.new(nome, "AREA"); d.color = cor; d.energy = w; d.size = tam; d.shape = "DISK"
        o = bpy.data.objects.new(nome, d); sc.collection.objects.link(o)
        o.location = pos
        o.rotation_euler = (alvo - pos).to_track_quat("-Z", "Y").to_euler()
        return o
    c0 = Vector((0, 0, 0.4))
    L = {}
    # key: quente, suave, de cima/frente-esquerda
    L["key"] = area("key", c0 + dirc * 3 - right * 2.6 + up * 3.0, c0, (1.0, 0.82, 0.62), 330, 3.0)
    # fill: frio, do lado oposto, mais baixo e fraco
    L["fill"] = area("fill", c0 + dirc * 3 + right * 3.4 + up * 0.2, c0, (0.55, 0.70, 1.0), 120, 3.5)
    # rim: ciano forte por trás (dois lados)
    L["rim1"] = area("rim1", c0 - dirc * 3 - right * 2.0 + up * 1.6, c0, (0.15, 0.85, 1.0), 900, 1.6)
    L["rim2"] = area("rim2", c0 - dirc * 3 + right * 2.6 + up * 2.0, c0, (0.25, 0.75, 1.0), 700, 1.6)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.10, 0.13, 0.22, 1); bg.inputs["Strength"].default_value = 0.38
    return cam, dirc, right, up


def verts_mundo(deps, objs):
    pts = []
    for o in objs:
        oe = o.evaluated_get(deps)
        me = oe.to_mesh()
        n = len(me.vertices)
        if n:
            a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a)
            M = np.array(oe.matrix_world, np.float32)
            pts.append(a.reshape(n, 3) @ M[:3, :3].T + M[:3, 3])
        oe.to_mesh_clear()
    return np.concatenate(pts)


# ------------------------------------------------------------------------------------------------ pós-processo
def componentes(mask, minimo):
    from collections import deque
    h, w = mask.shape
    vis = np.zeros_like(mask, bool)
    out = mask.copy()
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not vis[y, x]:
                q = deque([(y, x)]); vis[y, x] = True; comp = [(y, x)]
                while q:
                    cy, cx = q.popleft()
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True; q.append((ny, nx)); comp.append((ny, nx))
                if len(comp) < minimo:
                    for (cy, cx) in comp:
                        out[cy, cx] = False
    return out


def pos_quadro(png_alta, res):
    from PIL import Image
    im = np.asarray(Image.open(png_alta).convert("RGBA"), np.float32) / 255.0
    f = res // CEL
    a = im[..., 3:4]
    pm = im[..., :3] * a
    h, w = im.shape[:2]
    pm = pm.reshape(CEL, f, CEL, f, 3).mean((1, 3)); aa = a.reshape(CEL, f, CEL, f, 1).mean((1, 3))
    rgb = np.where(aa > 1e-4, pm / np.maximum(aa, 1e-4), 0)
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    rgb = np.clip(lum[..., None] + (rgb - lum[..., None]) * 1.18, 0, 1)      # um pouco mais de saturação
    rgb = np.clip((rgb - 0.5) * 1.12 + 0.5, 0, 1)                            # e de contraste para ler em 96 px
    mask = aa[..., 0] >= 0.5
    mask = componentes(mask, 6)
    out = np.zeros((CEL, CEL, 4), np.uint8)
    out[..., :3] = (np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)
    out[~mask, :3] = 0
    out[..., 3] = np.where(mask, 255, 0)
    # contorno fino índigo (1 px) só fora da silhueta (vizinhança de 4)
    viz = np.zeros_like(mask)
    viz[1:, :] |= mask[:-1, :]; viz[:-1, :] |= mask[1:, :]; viz[:, 1:] |= mask[:, :-1]; viz[:, :-1] |= mask[:, 1:]
    anel = viz & ~mask
    out[anel] = (*CONTORNO, 255)
    return Image.fromarray(out, "RGBA")


def paleta_global(imgs, ncores):
    from PIL import Image
    px = np.concatenate([np.asarray(i)[np.asarray(i)[..., 3] > 0][:, :3] for i in imgs])
    lado = int(math.ceil(math.sqrt(len(px))))
    base = np.zeros((lado * lado, 3), np.uint8); base[:len(px)] = px; base[len(px):] = px[0]
    return Image.fromarray(base.reshape(lado, lado, 3), "RGB").quantize(ncores, Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def aplicar_paleta(img, pal):
    from PIL import Image
    arr = np.asarray(img).copy()
    q = np.asarray(img.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB"))
    m = arr[..., 3] > 0
    arr[..., :3][m] = q[m]
    return Image.fromarray(arr, "RGBA")


def tira(quadros, caminho):
    from PIL import Image
    n = len(quadros)
    t = Image.new("RGBA", (CEL * 2 * n, CEL * 2), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        t.paste(q.resize((CEL * 2, CEL * 2), Image.NEAREST), (i * CEL * 2, 0))
    t.save(caminho)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=str(SAIDA)); ap.add_argument("--res", type=int, default=768)
    ap.add_argument("--amostras", type=int, default=32); ap.add_argument("--nivel", type=int, default=3)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--idle", type=int, default=8); ap.add_argument("--feliz", type=int, default=12)
    ap.add_argument("--so-pos", action="store_true", help="refaz só a redução/limpeza a partir dos PNG de alta")
    ap.add_argument("--teste", action="store_true", help="renderiza só 2 quadros por clipe")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
    out = pathlib.Path(a.saida); out.mkdir(parents=True, exist_ok=True)
    TRAB.mkdir(exist_ok=True)
    clipes = {"idle": a.idle, "feliz": a.feliz}
    if a.teste:
        clipes = {"idle": 2, "feliz": 2}
    if not a.so_pos:
        sc, visiveis = preparar_cena(a.nivel)
        cam, dirc, right_v, up_v = luzes_e_camera(sc)
        right = np.array(right_v); up = np.array(up_v)
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
        sc.cycles.samples = a.amostras; sc.cycles.use_denoising = True
        try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception: pass
        sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
        sc.cycles.transparent_max_bounces = 4; sc.cycles.sample_clamp_indirect = 8
        sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
        sc.render.film_transparent = True
        sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast" if False else "None"
        sc.render.image_settings.color_mode = "RGBA"
        sc.render.resolution_x = sc.render.resolution_y = a.res
        arm = next(o for o in sc.objects if o.type == "ARMATURE")
        ad = arm.animation_data_create()
        olhos = [o for o in (bpy.data.objects.get("olho_e"), bpy.data.objects.get("olho_d")) if o]
        olhos_rep = [o.matrix_basis.copy() for o in olhos]
        fps_cena = sc.render.fps / sc.render.fps_base
        deps = bpy.context.evaluated_depsgraph_get()

        def preparar(nome):
            act = next(x for x in bpy.data.actions if x.name == nome or x.name.split("|")[-1] == nome)
            for tr in list(ad.nla_tracks):
                ad.nla_tracks.remove(tr)
            ad.action = act
            if getattr(act, "slots", None):
                try: ad.action_slot = act.slots[0]
                except Exception: pass
            f0, f1 = act.frame_range
            return f0, (f1 - f0) / fps_cena

        def lift_do_quadro():
            bpy.context.view_layer.update()
            P = verts_mundo(bpy.context.evaluated_depsgraph_get(), visiveis)
            return float(P[:, 2].min())

        def pose(nome, k, n, f0, dur):
            f = f0 + dur * k / n * fps_cena
            sc.frame_set(int(math.floor(f)), subframe=f % 1)
            arm.location.z = 0.0
            if nome == "feliz":   # o pulo sobe só 55% do original para a asa/cabeça caberem no quadro sem encolher o dragão
                arm.location.z = -0.45 * max(0.0, lift_do_quadro())
            pisca = nome == "idle" and int(n * 0.6) <= k < int(n * 0.6) + 2
            for o, rep in zip(olhos, olhos_rep):
                o.matrix_basis = rep @ Matrix.Diagonal((1, 1, 0.12, 1)) if pisca else rep

        # medição (malha sem subdivisão): âncora no quadro 0 do idle; extensões em todos os quadros
        f0, dur = preparar("idle"); pose("idle", 0, clipes["idle"], f0, dur)
        P0 = verts_mundo(deps, visiveis)
        r0, u0 = P0 @ right, P0 @ up
        ancora_r = float((r0.min() + r0.max()) / 2); ancora_v = float(u0.min())
        esq = dire = topo = 0.0
        h_corpo = None
        for nome, n in clipes.items():
            f0, dur = preparar(nome)
            for k in range(n):
                pose(nome, k, n, f0, dur)
                P = verts_mundo(deps, visiveis)
                rr, uu = P @ right - ancora_r, P @ up - ancora_v
                esq = max(esq, -float(rr.min())); dire = max(dire, float(rr.max())); topo = max(topo, float(uu.max()))
        meio = (dire - esq) / 2                      # recentra pela caixa de todos os quadros (esq/dir medidos de ancora_r)
        ancora_r += meio; esq += meio; dire -= meio
        lims = [(CEL / 2 - MARG - 1) / max(esq, 1e-6), (CEL / 2 - MARG - 1) / max(dire, 1e-6), (PE_Y - MARG - 1) / topo]
        ppm = min(lims)
        print(f"extensoes m: esq {esq:.2f} dir {dire:.2f} topo {topo:.2f}; ppm {ppm:.1f} (limites {[round(x,1) for x in lims]})")
        vC = ancora_v + (PE_Y - CEL / 2) / ppm
        cam.data.ortho_scale = CEL / ppm
        cam.location = Vector(ancora_r * right + vC * up) + dirc * DIST
        tempos = {}
        for nome, n in clipes.items():
            f0, dur = preparar(nome)
            t0 = time.time()
            for k in range(n):
                pose(nome, k, n, f0, dur)
                sc.render.filepath = str(TRAB / f"{nome}_{k:02d}.png")
                t1 = time.time()
                bpy.ops.render.render(write_still=True)
                print(f"  {nome} {k + 1}/{n}: {time.time() - t1:.1f}s", flush=True)
            tempos[nome] = (time.time() - t0) / n
        print("tempo medio por quadro (s):", {k: round(v, 1) for k, v in tempos.items()})
    # ---- pós
    todos = {}
    meta = {"cel": CEL * 2, "fps": 10, "clipes": {}}
    for nome, n in clipes.items():
        todos[nome] = [pos_quadro(TRAB / f"{nome}_{k:02d}.png", a.res) for k in range(n)]
    pal = paleta_global([q for qs in todos.values() for q in qs], 56)
    for nome, n in clipes.items():
        tira([aplicar_paleta(q, pal) for q in todos[nome]], out / f"{nome}.png")
        meta["clipes"][nome] = {"quadros": n}
    (out / "meta.json").write_text(json.dumps(meta))
    print("ok ->", out)


if __name__ == "__main__":
    main()
