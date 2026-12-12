"""Ajudantes compartilhados pelas áreas de lazer do DRAGÃO (classico, fogo, gelo, tesouro).
Só funções de apoio em cima do kit (não mexe no kit.py)."""
import math
import random

import bmesh

from mathutils import Vector

from kit import LOOP


def blob(c, centro, raio, linha, seed=0, esc=(1, 1, 1), segs=7, aneis=5, jit=0.16):
    """Esfera irregular (rocha, moita, monte)."""
    ob = c.esfera(centro, raio, linha, segs=segs, aneis=aneis, escala=esc)
    rng = random.Random(seed)
    for v in ob.data.vertices:
        v.co += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * raio * jit
    ob.data.update()
    return ob


def cone(c, base, alt, r, linha, segs=6, r_topo=0.0, eixo="y"):
    return c.cilindro(base, alt, r, linha, segs=segs, r_topo=max(r_topo, 0.003), eixo=eixo)


def cristal(c, base, alt, r, linha, rot=(0, 0, 0), segs=6, ponta=0.72):
    """Cristal hexagonal com ponta; sai de `base` e aponta para +y (gire com rot, graus glTF)."""
    ob = c.tubo([(0, 0, 0), (0, alt * ponta, 0), (0, alt, 0)], [r, r * 0.92, 0.004], segs=segs, linhas=linha,
                tampa1=False)
    c._transformar(ob, base, rot)
    return ob


def estrela4(c, cx, cy, z, s, linha):
    """Brilhozinho de 4 pontas virado para +z (anti-horário)."""
    k = 0.24
    pts = [(cx, cy + s), (cx - s * k, cy + s * k), (cx - s, cy), (cx - s * k, cy - s * k), (cx, cy - s),
           (cx + s * k, cy - s * k), (cx + s, cy), (cx + s * k, cy + s * k)]
    return c.poligonos([[(x, y, z) for x, y in pts]], linha)


def brilho(c, nome, cx, cy, z, s, linha, quando, periodo=None, pai=None, dur=7):
    """Estrelinha que dá um brilho (cresce e some) nos quadros de `quando`."""
    g = c.grupo(nome, pivo=(cx, cy, z), pai=pai, periodo=periodo)
    c.peca(g, estrela4(c, cx, cy, z, s, linha), 0, luz=True)
    ks = [(0, 0.01)]
    for q in sorted(quando):
        ks += [(max(1, q - dur), 0.01), (q, 1.0), (q + dur, 0.01)]
    ks.append((LOOP, 0.01))
    out = []
    for q, v in ks:
        if out and q <= out[-1][0]:
            continue
        out.append((min(q, LOOP), v))
    c.chaves_multi(g, {("esc", "xyz"): out, ("rot", "z"): [(0, 0), (LOOP, 0)]}, interp="LINEAR")
    return g


def ciclo(c, g, T=240, off=0, dy=0.0, dx=0.0, dz=0.0, onda=(0.0, 1), gira=0.0, modo="sino", base=1.0, eixo_onda="x"):
    """Partícula que repete a cada T quadros: sobe/cai (dy), deriva (dx, dz), balança, gira e some nas pontas."""
    qs = set(range(0, LOOP + 1, 10))
    for k in range(0, LOOP // T + 2):
        qw = k * T - off
        if 0 < qw < LOOP:
            qs.update((qw - 1, qw))
    tr = {("pos", "y"): [], ("pos", "x"): [], ("pos", "z"): [], ("esc", "xyz"): [], ("rot", "z"): []}
    for q in sorted(qs):
        f = ((q + off) % T) / T
        tr[("pos", "y")].append((q, dy * f))
        tr[("pos", "x")].append((q, dx * f + (onda[0] * math.sin(2 * math.pi * f * onda[1]) if eixo_onda == "x" else 0)))
        tr[("pos", "z")].append((q, dz * f + (onda[0] * math.sin(2 * math.pi * f * onda[1]) if eixo_onda == "z" else 0)))
        if modo == "sino":
            e = max(0.001, math.sin(math.pi * f)) * base
        elif modo == "sai":
            e = max(0.001, 1 - f) * base
        elif modo == "cresce":
            e = max(0.001, f) * base
        elif modo == "anel":
            e = max(0.001, (0.2 + 0.9 * f) * (1.0 if f < 0.75 else (1 - f) / 0.25)) * base
        else:
            e = base
        tr[("esc", "xyz")].append((q, e))
        tr[("rot", "z")].append((q, gira * f))
    c.chaves_multi(g, {k: v for k, v in tr.items() if any(abs(a[1]) > 1e-9 for a in v) or k[0] == "esc"},
                   interp="LINEAR")


def particula(c, nome, pos, raio, linha, dy=0.6, dx=0.0, dz=0.0, off=0, T=240, onda=(0.0, 1), periodo=None, pai=None,
              luz=True, forma="esfera", contorno=0.0, modo="sino", gira=0.0, base=1.0, eixo_onda="x"):
    g = c.grupo(nome, pivo=pos, pai=pai, periodo=periodo)
    if forma == "esfera":
        ob = c.esfera(pos, raio, linha, segs=6, aneis=4)
    elif forma == "flor":  # floco/pétala achatada virada para +z
        ob = c.cilindro((pos[0], pos[1], pos[2] - raio * 0.2), raio * 0.4, raio, linha, eixo="z", segs=5)
    elif forma == "estrela":
        ob = estrela4(c, pos[0], pos[1], pos[2], raio, linha)
    elif forma == "gota":
        ob = c.esfera(pos, raio, linha, segs=6, aneis=4, escala=(0.7, 1.4, 0.7))
    else:
        ob = c.caixa(pos, (raio * 2, raio * 2, raio * 0.3), linha, rot=(0, 0, 25))
    c.peca(g, ob, contorno, luz=luz)
    ciclo(c, g, T=T, off=off, dy=dy, dx=dx, dz=dz, onda=onda, modo=modo, gira=gira, base=base, eixo_onda=eixo_onda)
    return g


def chama(c, nome, base, alt, r, linhas, periodo=None, pai=None, fase=0.0, ciclos=6):
    """Chama de 3 camadas (externa, meio, miolo), tremendo. linhas = (ext, meio, miolo) da paleta (luz)."""
    g = c.grupo(nome, pivo=base, pai=pai, periodo=periodo)
    x, y, z = base
    for i, (ln, k) in enumerate(zip(linhas, (1.0, 0.68, 0.42))):
        ob = c.tubo([(x, y, z), (x, y + alt * 0.40 * k, z), (x, y + alt * k, z)], [r * k, r * k * 0.8, 0.003], segs=7,
                    linhas=ln, tampa1=False)
        c.mover(ob, rot=(0, 0, 0))
        c.peca(g, ob, 0, luz=True)
    for sgn in (-1, 1):  # línguas laterais da chama externa
        ob = c.tubo([(x + sgn * r * 0.55, y, z), (x + sgn * r * 0.75, y + alt * 0.30, z), (x + sgn * r * 1.05, y + alt * 0.62, z)],
                    [r * 0.42, r * 0.34, 0.003], segs=6, linhas=linhas[0], tampa1=False)
        c.peca(g, ob, 0, luz=True)
    c.oscilar_multi(g, [("esc", "y", 0.20, ciclos, fase), ("esc", "x", -0.10, ciclos, fase + 0.25),
                        ("rot", "z", 4, max(1, ciclos // 2), fase)])
    return g


def disco(c, centro, r, linha, esp=0.01, eixo="z", segs=20):
    p = (centro[0], centro[1], centro[2] - (esp / 2 if eixo == "z" else 0))
    return c.cilindro(p, esp, r, linha, eixo=eixo, segs=segs)


def halo(c, nome, centro, r, linha, ciclos=3, amp=0.12, periodo=None, pai=None, fase=0.0):
    """Disco de luz atrás de uma chama/lâmpada (pulsa)."""
    g = c.grupo(nome, pivo=centro, pai=pai, periodo=periodo)
    c.peca(g, disco(c, centro, r, linha), 0, luz=True)
    c.oscilar(g, "esc", "xyz", amp, ciclos=ciclos, fase=fase)
    return g


def poligono_xy(c, pts, z, linha):
    """Polígono (lista (x,y) anti-horário visto de +z) na profundidade z."""
    return c.poligonos([[(x, y, z) for x, y in pts]], linha)


def montanha(c, cx, base_y, larg, alt, z, linha, picos=5, seed=0, topo=None, topo_k=0.0):
    """Silhueta de montanha (polígono vertical de frente) com picos irregulares. Retorna (peças)."""
    rng = random.Random(seed)
    n = picos
    xs = [cx - larg / 2 + larg * i / (n * 2) for i in range(n * 2 + 1)]
    pts = [(xs[0], base_y)]
    for i, x in enumerate(xs):
        h = alt * (rng.uniform(0.75, 1.0) if i % 2 == 1 else rng.uniform(0.25, 0.5))
        # envelope em sino para o conjunto ficar com um pico mais alto no meio
        env = 0.55 + 0.45 * math.sin(math.pi * i / (len(xs) - 1))
        pts.append((x, base_y + h * env))
    pts.append((xs[-1], base_y))
    # polígono (côncavo) -> triangulado por leque: usa tiras verticais para garantir convexidade
    polis = []
    top = pts[1:-1]
    for (xa, ya), (xb, yb) in zip(top, top[1:]):
        polis.append([(xa, base_y, z), (xb, base_y, z), (xb, yb, z), (xa, ya, z)])
    ob = c.poligonos(polis, linha)
    return ob


def onda_x(c, g, amp, ciclos=1, fase=0.0):
    c.oscilar(g, "pos", "x", amp, ciclos=ciclos, fase=fase)


def meia_esfera(c, centro, raio, linha, esc=(1, 1, 1), cima=True, segs=10, aneis=8, corte=0.0):
    """Metade (de cima ou de baixo) de uma esfera, aberta. corte em fração do raio (-1..1)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=aneis, radius=1.0)
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, corte), plane_no=(0, 0, 1),
                           clear_inner=cima, clear_outer=not cima)
    for f in bm.faces:
        f.material_index = c.L(linha)
    bmesh.ops.scale(bm, vec=Vector((raio * esc[0], raio * esc[2], raio * esc[1])), verts=bm.verts)
    ob = c._obj("meia", bm)
    c._transformar(ob, centro, (0, 0, 0))
    return ob


# ---------------------------------------------------------------- pós-processo da animação (contorna o tamanho do kit)
def _simplificar(ts, vs, eps):
    """Douglas-Peucker em (tempo, valor vetorial): devolve os índices a manter."""
    n = len(ts)
    manter = {0, n - 1}
    pilha = [(0, n - 1)]
    while pilha:
        a, b = pilha.pop()
        if b - a < 2:
            continue
        pior, ip = 0.0, -1
        for i in range(a + 1, b):
            u = (ts[i] - ts[a]) / ((ts[b] - ts[a]) or 1.0)
            err = max(abs(vs[i][k] - (vs[a][k] + (vs[b][k] - vs[a][k]) * u)) for k in range(len(vs[i])))
            if err > pior:
                pior, ip = err, i
        if pior > eps:
            manter.add(ip)
            pilha.append((a, ip))
            pilha.append((ip, b))
    return sorted(manter)


def _arredondar(o):
    if isinstance(o, float):
        return round(o, 5)
    if isinstance(o, list):
        return [_arredondar(x) for x in o]
    if isinstance(o, dict):
        return {k: _arredondar(v) for k, v in o.items()}
    return o


def otimizar_anim(caminho, eps_pos=0.0025, eps_rot=0.0015, eps_esc=0.0025):
    """Reamostra os canais (remove amostras redundantes e canais constantes iguais ao repouso do nó)."""
    import struct

    from kit import _escrever_glb, _ler_glb
    j, binario = _ler_glb(caminho)
    binario = binario[8:]
    if not j.get("animations"):
        return
    anim = j["animations"][0]
    acc, bvs = j["accessors"], j["bufferViews"]

    def ler(i):
        a = acc[i]
        bv = bvs[a["bufferView"]]
        n = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        vals = struct.unpack("<%df" % (a["count"] * n), binario[off:off + a["count"] * n * 4])
        return [list(vals[k * n:(k + 1) * n]) for k in range(a["count"])]
    usados_anim = set()
    for s in anim["samplers"]:
        usados_anim.add(s["input"]); usados_anim.add(s["output"])
    novos = []  # (canal alvo, tempos, valores)
    padrao = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1]}
    for ch in anim["channels"]:
        s = anim["samplers"][ch["sampler"]]
        ts = [x[0] for x in ler(s["input"])]
        vs = ler(s["output"])
        caminho_ = ch["target"]["path"]
        eps = {"translation": eps_pos, "rotation": eps_rot, "scale": eps_esc}[caminho_]
        no = j["nodes"][ch["target"]["node"]]
        rep = no.get(caminho_, padrao[caminho_])
        const = all(max(abs(v[k] - vs[0][k]) for k in range(len(v))) <= eps * 0.5 for v in vs)
        if const and max(abs(vs[0][k] - rep[k]) for k in range(len(rep))) <= eps:
            continue
        idx = [0, len(ts) - 1] if const else _simplificar(ts, vs, eps)
        novos.append((ch, [ts[i] for i in idx], [vs[i] for i in idx]))
    # remonta buffer: copia bufferViews que não são da animação
    acc_anim = {i for i in usados_anim}
    bv_anim = {acc[i]["bufferView"] for i in acc_anim}
    bv_outros = {a["bufferView"] for i, a in enumerate(acc) if i not in acc_anim and "bufferView" in a}
    bv_outros |= {im["bufferView"] for im in j.get("images", []) if "bufferView" in im}
    if bv_anim & bv_outros:
        return  # compartilham bufferView: não mexe
    nb = bytearray()
    mapa_bv = {}
    novos_bvs = []
    for i, bv in enumerate(bvs):
        if i in bv_anim:
            continue
        while len(nb) % 4:
            nb.append(0)
        off = bv.get("byteOffset", 0)
        d = binario[off:off + bv["byteLength"]]
        nbv = dict(bv); nbv["byteOffset"] = len(nb); nbv.pop("buffer", None); nbv["buffer"] = 0; nbv.pop("target", None)
        nb += d
        mapa_bv[i] = len(novos_bvs)
        novos_bvs.append(nbv)
    mapa_acc = {}
    novos_acc = []
    for i, a in enumerate(acc):
        if i in acc_anim:
            continue
        na = dict(a)
        if "bufferView" in na:
            na["bufferView"] = mapa_bv[na["bufferView"]]
        mapa_acc[i] = len(novos_acc)
        novos_acc.append(na)
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            p["attributes"] = {k: mapa_acc[v] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = mapa_acc[p["indices"]]
    for im in j.get("images", []):
        if "bufferView" in im:
            im["bufferView"] = mapa_bv[im["bufferView"]]

    def escrever(dados, tipo, extra=None):
        while len(nb) % 4:
            nb.append(0)
        n = len(dados[0]) if tipo != "SCALAR" else 1
        plano_ = [x for d in dados for x in d]
        off = len(nb)
        nb.extend(struct.pack("<%df" % len(plano_), *plano_))
        novos_bvs.append({"buffer": 0, "byteOffset": off, "byteLength": len(plano_) * 4})
        a = {"bufferView": len(novos_bvs) - 1, "componentType": 5126, "count": len(dados), "type": tipo}
        if extra:
            a.update(extra)
        novos_acc.append(a)
        return len(novos_acc) - 1
    samplers, canais = [], []
    for ch, ts, vs in novos:
        i_in = escrever([[t] for t in ts], "SCALAR", {"min": [min(ts)], "max": [max(ts)]})
        i_out = escrever(vs, "VEC4" if len(vs[0]) == 4 else "VEC3")
        samplers.append({"input": i_in, "output": i_out, "interpolation": "LINEAR"})
        canais.append({"sampler": len(samplers) - 1, "target": ch["target"]})
    anim["samplers"], anim["channels"] = samplers, canais
    j["accessors"], j["bufferViews"] = novos_acc, novos_bvs
    j["buffers"] = [{"byteLength": len(nb)}]
    j = _arredondar(j)
    _escrever_glb(caminho, j, struct.pack("<II", len(nb) + ((4 - len(nb) % 4) % 4), 0x004E4942) + bytes(nb) +
                  b"\0" * ((4 - len(nb) % 4) % 4))


def exportar(c, saida, max_kb=700, max_tris=45000):
    """c.exportar sem os limites, otimiza a animação, depois confere os limites reais."""
    import sys

    from kit import verificar
    c.exportar(saida, max_kb=10 ** 6, max_tris=10 ** 6)
    otimizar_anim(saida)
    info = verificar(saida)
    print("FINAL", info["kb"], "KB", info["tris"], "tris", len(info["animacoes"]) and info["animacoes"], info["duracao_s"], "s")
    erros = []
    if info["kb"] > max_kb:
        erros.append(f"glb com {info['kb']} KB (máx {max_kb})")
    if info["tris"] > max_tris:
        erros.append(f"{info['tris']} triângulos (máx {max_tris})")
    if erros:
        print("ERROS:", "; ".join(erros), file=sys.stderr)
        sys.exit(2)
    return info


# ---------------------------------------------------------------- acúmulo de peças estáticas (menos nós, contorno decimado)
ACUM = {}


def pb(g, ob, esp):
    ACUM.setdefault((g, esp), []).append(ob)


def descarregar(c, ratio=0.4):
    for (g, esp), lst in ACUM.items():
        c.peca(g, c.juntar_obs(lst), esp, ratio=ratio)
    ACUM.clear()


def parabola(p0, p1, apice, n_ini, n_fim, passo=3):
    """Chaves (pos x,y,z) de um arco de p0 a p1 com `apice` de altura extra, entre os quadros n_ini..n_fim."""
    tx, ty, tz = [], [], []
    for q in list(range(n_ini, n_fim, passo)) + [n_fim]:
        u = (q - n_ini) / (n_fim - n_ini)
        tx.append((q, p1[0] - p0[0] if False else (p1[0] - p0[0]) * u))
        tz.append((q, (p1[2] - p0[2]) * u))
        ty.append((q, (p1[1] - p0[1]) * u + 4 * apice * u * (1 - u)))
    return tx, ty, tz
