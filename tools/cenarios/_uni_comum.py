"""Peças comuns das áreas de lazer do UNICÓRNIO (nuvem, estrela, borboleta, ciclos de animação, bandeirinhas...).
Usado por lazer_unicornio_<skin>.py. Só usa a API pública do kit.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, lerp  # noqa: E402


def ciclo(c, g, P, off, fn, passo=8):
    """Animação repetida a cada P quadros (P divide LOOP). fn(f) -> {(tipo,eixo): valor}, f=fase 0..1.
    Põe chaves extras ao redor do salto (f volta a 0) para o 'teletransporte' durar 1 quadro."""
    assert LOOP % P == 0
    qs = set(range(0, LOOP + 1, passo))
    for q in range(0, LOOP + 1):
        if (q + off) % P == 0:
            qs.add(q)
            if q > 0:
                qs.add(q - 1)
    tr = {}
    for q in sorted(qs):
        f = ((q + off) % P) / P
        for k, v in fn(f).items():
            tr.setdefault(k, []).append((q, v))
    c.chaves_multi(g, tr, interp="LINEAR")


def pulso(f, a=0.15):
    """0 nas pontas, 1 no meio (com subida/descida de largura a)."""
    return max(0.001, min(1.0, f / a, (1 - f) / a))


def estrela_pts(r, ri=None, n=5):
    ri = r * 0.45 if ri is None else ri
    return [((r if i % 2 == 0 else ri) * math.cos(math.radians(90 + i * 180 / n)),
             (r if i % 2 == 0 else ri) * math.sin(math.radians(90 + i * 180 / n))) for i in range(2 * n)]


def estrela(c, g, pos, r, linha, luz=False, prof=0.03, cont=0.006, n=5, ri=None, rot=0, plano_=False):
    ob = c.extrudar(estrela_pts(r, ri, n), prof, linha, origem=pos, rot=(0, 0, rot))
    c.peca(g, ob, 0 if luz else cont, luz=luz)
    return ob


def brilho4(c, g, pos, r, linha="branco_luz"):
    """Cintilação de 4 pontas (luz)."""
    x, y, z = pos
    pts = [(0, r), (r * 0.18, r * 0.18), (r, 0), (r * 0.18, -r * 0.18), (0, -r), (-r * 0.18, -r * 0.18), (-r, 0),
           (-r * 0.18, r * 0.18)]
    ob = c.extrudar(pts, 0.01, linha, origem=pos)
    c.peca(g, ob, 0, luz=True)
    return ob


def coracao_pts(r):
    pts = []
    for i in range(24):
        t = 2 * math.pi * i / 24
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x * r / 17.0, y * r / 17.0))
    return pts


def nuvem(c, g, pos, esc, linha, luz=False, cont=0.010, segs=10, aneis=6, achatar=0.8, prof=0.55):
    x, y, z = pos
    bolas = []
    for dx, dy, r in ((0, 0, 0.30), (0.34, -0.04, 0.23), (-0.36, -0.05, 0.22), (0.14, 0.17, 0.24), (-0.14, 0.12, 0.2),
                      (0.58, -0.08, 0.15), (-0.58, -0.09, 0.14)):
        bolas.append(c.esfera((x + dx * esc, y + dy * esc * achatar, z), r * esc, linha, segs=segs, aneis=aneis,
                              escala=(1, achatar, prof)))
    ob = c.juntar_obs(bolas)
    c.peca(g, ob, 0 if luz else cont, luz=luz)
    return ob


def borboleta(c, nome, centro, esc, cor_a, cor_b, rx=0.5, ry=0.25, rz=0.2, P=240, fase=0, bater=12, luz=False,
              pai=None, periodo=None, corpo="preto"):
    """Borboleta que voa numa curva fechada (lissajous) batendo as asas. Cria 2 grupos (corpo e asas)."""
    x, y, z = centro
    g = c.grupo(nome, pivo=centro, pai=pai, periodo=periodo)
    c.peca(g, c.esfera((x, y, z), 0.022 * esc, corpo, segs=6, aneis=4, escala=(0.6, 1.6, 0.6)), 0 if luz else 0.004,
           luz=luz)
    for s in (-1, 1):
        c.peca(g, c.tubo([(x, y + 0.03 * esc, z), (x + s * 0.035 * esc, y + 0.08 * esc, z)], 0.003 * esc, segs=3,
                         linhas=corpo, tampa0=False, tampa1=False), 0, luz=luz)
    a = c.grupo(nome + "_asas", pivo=centro, pai=g)
    e = esc
    sup = [(0.012, 0.0), (0.06, -0.005), (0.105, 0.045), (0.09, 0.085), (0.04, 0.07)]
    inf = [(0.012, -0.008), (0.065, -0.01), (0.07, -0.05), (0.035, -0.075), (0.012, -0.04)]
    for s in (-1, 1):
        for pts, cor, zz in ((sup, cor_a, 0.0), (inf, cor_b, 0.002)):
            P2 = [(s * px_ * e, py_ * e) for px_, py_ in pts]
            if s < 0:
                P2 = P2[::-1]
            c.peca(a, c.extrudar(P2, 0.006, cor, origem=(x, y + 0.01 * e, z + zz)), 0 if luz else 0.003, luz=luz)
    c.oscilar(a, "esc", "x", 0.6, ciclos=bater, fase=fase)

    def rota(f):
        t = 2 * math.pi * f
        return {("pos", "x"): rx * math.sin(t + fase * 6.28), ("pos", "y"): ry * math.sin(2 * t + fase * 3),
                ("pos", "z"): rz * math.cos(t + fase * 6.28)}
    ciclo(c, g, P, 0, rota, passo=8)
    return g


def flor(c, g, pos, r, petala, miolo, n=5, cont=0.004, segs=6):
    """Flor plana (pétalas extrudadas) virada para +z."""
    x, y, z = pos
    pts = []
    for i in range(n * 2):
        a = math.pi / 2 + math.pi * i / n
        pts.append(((r if i % 2 == 0 else r * 0.55) * math.cos(a), (r if i % 2 == 0 else r * 0.55) * math.sin(a)))
    c.peca(g, c.extrudar(pts, 0.02, petala, origem=(x, y, z)), cont)
    c.peca(g, c.cilindro((x, y, z + 0.008), 0.02, r * 0.38, miolo, eixo="z", segs=segs), 0)


def nuvem_plana(c, g, pos, esc, linha, luz=False, cont=0.012, larg=1.0, prof=0.12, bolas=None):
    """Nuvem achatada barata (silhueta de bolas unidas, base reta) extrudada: boa para o fundo."""
    x, y, z = pos
    bolas = bolas or ((-0.55, 0.20), (-0.25, 0.30), (0.10, 0.38), (0.45, 0.28), (0.72, 0.17))
    xs = [i / 14.0 * 2.0 - 1.0 for i in range(15)]
    topo = []
    for u in xs:
        px_ = u * 0.95 * larg
        h = 0.0
        for cx, r in bolas:
            d = px_ - cx * larg
            if abs(d) < r:
                h = max(h, math.sqrt(r * r - d * d))
        topo.append((px_ * esc, (h + 0.02) * esc))
    pts = [(-0.95 * larg * esc, 0.0), (0.95 * larg * esc, 0.0)] + topo[::-1][1:-1]
    ob = c.extrudar(pts, prof * esc, linha, origem=(x, y, z))
    c.peca(g, ob, 0 if luz else cont, luz=luz)
    return ob


def bandeirinhas(c, g, p0, p1, n, cores, queda=0.18, tam=0.11, cont=0.004, z_extra=0.0):
    """Fio com bandeirinhas triangulares entre p0 e p1 (curva)."""
    pts = []
    for i in range(n * 3 + 1):
        t = i / (n * 3)
        pts.append((lerp(p0[0], p1[0], t), lerp(p0[1], p1[1], t) - queda * 4 * t * (1 - t), lerp(p0[2], p1[2], t)))
    c.peca(g, c.tubo(pts, 0.007, segs=4, linhas="preto"), 0)
    for i in range(n):
        t = (i + 0.5) / n
        x = lerp(p0[0], p1[0], t)
        y = lerp(p0[1], p1[1], t) - queda * 4 * t * (1 - t)
        z = lerp(p0[2], p1[2], t) + z_extra
        c.peca(g, c.extrudar([(-tam * 0.5, 0), (tam * 0.5, 0), (0, -tam * 1.1)], 0.012, cores[i % len(cores)],
                             origem=(x, y - 0.005, z)), cont)


def piscadas(f_fases, n):
    return [(a, a + 6) for a in f_fases]


def estrela_cadente(c, nome, ini, dx, dy, q0, dur, cabeca, cauda, esc=1.0, periodo=None, z_off=0.0):
    """Evento: estrela cadente cruza o céu de ini para ini+(dx,dy) entre os quadros q0 e q0+dur."""
    g = c.grupo(nome, pivo=ini, periodo=periodo)
    x, y, z = ini
    estrela(c, g, ini, 0.10 * esc, cabeca, luz=True, prof=0.02)
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px_, py_ = -uy, ux
    w = 0.07 * esc
    comp = 0.9 * esc
    c.peca(g, c.poligonos([[(x - ux * comp, y - uy * comp, z), (x - px_ * w, y - py_ * w, z), (x + px_ * w, y + py_ * w, z)]],
                          cauda), 0, luz=True)
    for k in range(4):
        t = 0.25 + 0.2 * k
        c.peca(g, c.esfera((x - ux * comp * t, y - uy * comp * t + 0.05 * esc * (-1) ** k, z), 0.022 * esc, cabeca, segs=5,
                           aneis=3), 0, luz=True)
    c.chaves_multi(g, {("pos", "x"): [(0, 0), (q0, 0), (q0 + dur, dx), (LOOP, dx)],
                       ("pos", "y"): [(0, 0), (q0, 0), (q0 + dur, dy), (LOOP, dy)],
                       ("vis", "xyz"): [(0, 0), (q0, 1), (q0 + dur, 0), (LOOP, 0)]}, interp="LINEAR")
    return g


def fogos(c, nome, pos, q0, cores, r=0.55, n=12, periodo=None, subida=1.2, tam=0.07):
    """Evento: um foguete sobe e explode em estrelinhas coloridas que se abrem e caem (2 grupos)."""
    x, y, z = pos
    foguete = c.grupo(nome + "_foguete", pivo=(x, y - subida, z), periodo=periodo)
    c.peca(foguete, c.esfera((x, y - subida, z), 0.04, cores[0], segs=6, aneis=4, escala=(1, 1.6, 1)), 0, luz=True)
    c.peca(foguete, c.tubo([(x, y - subida - 0.04, z), (x, y - subida - 0.25, z)], [0.02, 0.003], segs=4, linhas=cores[1 % len(cores)]),
           0, luz=True)
    c.chaves_multi(foguete, {("pos", "y"): [(0, 0), (q0 - 14, 0), (q0, subida), (LOOP, subida)],
                             ("vis", "xyz"): [(0, 0), (q0 - 14, 1), (q0, 0), (LOOP, 0)]}, interp="LINEAR")
    g = c.grupo(nome, pivo=pos, periodo=periodo)
    for k in range(n):
        a = 2 * math.pi * k / n
        cor = cores[k % len(cores)]
        if k % 2 == 0:
            estrela(c, g, (x + math.cos(a) * r, y + math.sin(a) * r, z), tam, cor, luz=True, prof=0.02)
        else:
            c.peca(g, c.esfera((x + math.cos(a) * r * 0.78, y + math.sin(a) * r * 0.78, z), 0.032, cor, segs=6,
                               aneis=4), 0, luz=True)
    c.chaves_multi(g, {("esc", "xyz"): [(0, 0.01), (q0, 0.01), (q0 + 2, 0.25), (q0 + 16, 1.0), (q0 + 34, 1.25),
                                        (q0 + 38, 0.01), (LOOP, 0.01)],
                       ("pos", "y"): [(0, 0), (q0 + 14, 0), (q0 + 38, -0.25), (LOOP, -0.25)],
                       ("rot", "z"): [(0, 0), (q0, 0), (q0 + 38, 25), (LOOP, 25)]}, interp="LINEAR")
    return g


def exportar_leve(c, saida, max_kb=700, max_tris=45000):
    """Igual a Cena.exportar, mas SEM amostrar a animação quadro a quadro (export_force_sampling=False): as chaves
    ficam como foram criadas (muito menores). O clipe continua 'loop' de 10 s. (O kit amostra 241 quadros por canal,
    o que estoura os 700 KB.)"""
    import bpy
    from kit import ANCORAS, FPS, consertar_glb, verificar
    saida = pathlib.Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    c._montar()
    tem_anim = bool(c.anims)
    bpy.context.view_layer.update()
    for ob in bpy.context.scene.objects:
        ob.select_set(True)
    bpy.context.scene.name = "loop"
    bpy.ops.export_scene.gltf(
        filepath=str(saida), export_format="GLB", use_selection=True, export_yup=True, export_apply=False,
        export_materials="EXPORT", export_normals=False, export_texcoords=True, export_vertex_color="NONE",
        export_cameras=False, export_lights=False, export_skins=False,
        export_animations=tem_anim, export_animation_mode="SCENE", export_frame_range=True,
        export_force_sampling=False, export_optimize_animation_size=True,
        export_image_format="AUTO", export_extras=False)
    consertar_glb(saida)
    afinar_animacao(saida)
    info = verificar(saida)
    print({k: v for k, v in info.items() if k != "nos"}, "nos:", len(info["nos"]))
    erros = []
    if info["kb"] > max_kb:
        erros.append(f"glb com {info['kb']} KB (máx {max_kb})")
    if info["tris"] > max_tris:
        erros.append(f"{info['tris']} triângulos (máx {max_tris})")
    if not all(m[1] for m in info["materiais"]):
        erros.append("material sem KHR_materials_unlit")
    if any(m[2] for m in info["materiais"]):
        erros.append("material doubleSided")
    if tem_anim and abs(info["duracao_s"] - LOOP / FPS) > 0.05:
        erros.append(f"clipe com {info['duracao_s']} s")
    faltam = [a for a in ANCORAS if f"ancora_{a}" not in info["nos"]]
    if faltam:
        erros.append(f"faltam âncoras: {faltam}")
    if erros:
        print("ERROS:", "; ".join(erros), file=sys.stderr)
        sys.exit(2)
    return info


def afinar_animacao(caminho, tol=0.012):
    """Pós-processo do glb: o kit amostra TODO canal em 241 quadros (±4 KB por canal). Aqui as curvas são
    simplificadas (Douglas-Peucker, interpolação linear, erro máx `tol`) e os dados antigos saem do binário."""
    import array
    import struct
    from kit import _ler_glb, _escrever_glb
    j, resto = _ler_glb(caminho)
    n = struct.unpack("<I", resto[:4])[0]
    dados = resto[8:8 + n]
    acc, bvs = j["accessors"], j["bufferViews"]
    anim_acc = set()
    for a in j.get("animations", []):
        for s in a["samplers"]:
            anim_acc |= {s["input"], s["output"]}
    if not anim_acc:
        return
    nc = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}

    def ler(i):
        a = acc[i]
        bv = bvs[a["bufferView"]]
        assert "byteStride" not in bv
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        k = nc[a["type"]]
        arr = array.array("f")
        arr.frombytes(dados[off:off + a["count"] * k * 4])
        return [tuple(arr[x * k:(x + 1) * k]) for x in range(a["count"])]

    def simplificar(t, v):
        m = len(t)
        manter = {0, m - 1}
        pilha = [(0, m - 1)]
        while pilha:
            a, b = pilha.pop()
            pior, idx = 0.0, -1
            for i in range(a + 1, b):
                u = (t[i] - t[a]) / (t[b] - t[a]) if t[b] > t[a] else 0
                d = max(abs(v[i][k] - (v[a][k] + (v[b][k] - v[a][k]) * u)) for k in range(len(v[i])))
                if d > pior:
                    pior, idx = d, i
            if pior > tol and idx >= 0:
                manter.add(idx)
                pilha += [(a, idx), (idx, b)]
        return sorted(manter)

    # bufferViews que continuam (não-animação)
    usados_ok = {acc[i]["bufferView"] for i in range(len(acc)) if i not in anim_acc and "bufferView" in acc[i]}
    usados_ok |= {im["bufferView"] for im in j.get("images", []) if "bufferView" in im}
    novo_bin = bytearray()
    novos_bvs, mapa_bv = [], {}

    def add_bv(blob, extra=None):
        while len(novo_bin) % 4:
            novo_bin.append(0)
        bv = {"buffer": 0, "byteOffset": len(novo_bin), "byteLength": len(blob)}
        if extra:
            bv.update(extra)
        novo_bin.extend(blob)
        novos_bvs.append(bv)
        return len(novos_bvs) - 1

    for i, bv in enumerate(bvs):
        if i in usados_ok:
            off = bv.get("byteOffset", 0)
            extra = {k: v for k, v in bv.items() if k not in ("buffer", "byteOffset", "byteLength")}
            mapa_bv[i] = add_bv(dados[off:off + bv["byteLength"]], extra)
    novos_acc, mapa_acc = [], {}
    for i, a in enumerate(acc):
        if i not in anim_acc:
            a2 = dict(a)
            if "bufferView" in a2:
                a2["bufferView"] = mapa_bv[a2["bufferView"]]
            mapa_acc[i] = len(novos_acc)
            novos_acc.append(a2)
    blob_anim = bytearray()
    pend = []  # (accessor dict sem bufferView, offset)
    cache_t = {}

    def add_blob(b):
        while len(blob_anim) % 4:
            blob_anim.append(0)
        off = len(blob_anim)
        blob_anim.extend(b)
        return off
    for an in j["animations"]:
        for s in an["samplers"]:
            t = [x[0] for x in ler(s["input"])]
            v = ler(s["output"])
            ks = simplificar(t, v)
            t2 = tuple(round(t[k], 5) for k in ks)
            v2 = [v[k] for k in ks]
            if t2 not in cache_t:
                novos_acc.append({"_off": add_blob(array.array("f", t2).tobytes()), "componentType": 5126,
                                  "count": len(t2), "type": "SCALAR", "min": [min(t2)], "max": [max(t2)]})
                cache_t[t2] = len(novos_acc) - 1
            s["input"] = cache_t[t2]
            novos_acc.append({"_off": add_blob(array.array("f", [x for vv in v2 for x in vv]).tobytes()),
                              "componentType": 5126, "count": len(v2), "type": acc[s["output"]]["type"]})
            s["output"] = len(novos_acc) - 1
            s["interpolation"] = "LINEAR"
    ibv = add_bv(bytes(blob_anim))
    for a in novos_acc:
        if "_off" in a:
            a["bufferView"] = ibv
            a["byteOffset"] = a.pop("_off")
    import math as _m
    for a in novos_acc:
        if a.get("type") == "VEC3" and "min" in a:
            a["min"] = [_m.floor(x * 1000) / 1000 for x in a["min"]]
            a["max"] = [_m.ceil(x * 1000) / 1000 for x in a["max"]]
    for m in j["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: mapa_acc[x] for k, x in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = mapa_acc[p["indices"]]
    for im in j.get("images", []):
        if "bufferView" in im:
            im["bufferView"] = mapa_bv[im["bufferView"]]
    j["accessors"], j["bufferViews"] = novos_acc, novos_bvs
    while len(novo_bin) % 4:
        novo_bin.append(0)
    j["buffers"] = [{"byteLength": len(novo_bin)}]
    resto2 = struct.pack("<II", len(novo_bin), 0x004E4942) + bytes(novo_bin)
    _escrever_glb(caminho, j, resto2)


def ceus(c, nomes, z=-9.0):
    """Céu em 2 faixas por período. nomes = {'dia': (topo, base), 'tarde': (...), 'noite': (...)} (linhas planas)."""
    for per, (a, b) in nomes.items():
        g = c.grupo(f"ceu_{per}", periodo=per)
        c.peca(g, c.caixa((0, 11.0, z), (70, 16, 0.1), a), 0, luz=True)
        c.peca(g, c.caixa((0, -3.0, z + 0.05), (70, 11.4, 0.1), b), 0, luz=True)
        c.peca(g, c.caixa((0, 3.3, z + 0.03), (70, 1.6, 0.1), b), 0, luz=True)


def estrelas_ceu(c, pos, linhas, z=-8.3, periodo="noite", r=0.12, pref="ceu_estrela"):
    for k, (x, y) in enumerate(pos):
        g = c.grupo(f"{pref}{k}", pivo=(x, y, z), periodo=periodo)
        brilho4(c, g, (x, y, z), r + 0.05 * (k % 3), linhas[k % len(linhas)])
        c.oscilar(g, "esc", "xyz", 0.55, ciclos=[2, 3, 4, 2, 3, 5][k % 6], fase=k * 0.11)


def crescente_pts(R, r, dx, dy, n=28):
    """Lua crescente = círculo R menos círculo r deslocado (dx,dy)."""
    ext = []
    for i in range(n * 2):
        a = 2 * math.pi * i / (n * 2)
        p = (R * math.cos(a), R * math.sin(a))
        if math.hypot(p[0] - dx, p[1] - dy) >= r:
            ext.append((i, p))
    # run contíguo (reordena para começar após o buraco)
    idx = [i for i, _ in ext]
    tot = n * 2
    inicio = next(k for k in range(len(idx)) if (idx[k] - 1) % tot not in idx)
    ext = ext[inicio:] + ext[:inicio]
    pts = [p for _, p in ext]
    inn = []
    for i in range(n * 2):
        a = 2 * math.pi * i / (n * 2)
        p = (dx + r * math.cos(a), dy + r * math.sin(a))
        if math.hypot(*p) <= R:
            inn.append((i, p))
    idx = [i for i, _ in inn]
    inicio = next(k for k in range(len(idx)) if (idx[k] - 1) % tot not in idx)
    inn = inn[inicio:] + inn[:inicio]
    ip = [p for _, p in inn]
    d1 = math.hypot(ip[0][0] - pts[-1][0], ip[0][1] - pts[-1][1])
    d2 = math.hypot(ip[-1][0] - pts[-1][0], ip[-1][1] - pts[-1][1])
    if d2 < d1:
        ip = ip[::-1]
    return pts + ip
