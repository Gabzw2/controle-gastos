"""Auxiliares compartilhados pelas áreas de lazer do PATO (lazer_pato_<skin>.py).

Só funções pequenas que criam grupos/peças/animações no padrão do kit (sem editar o kit).
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, NLIN, Cena, lerp  # noqa: E402
import bmesh  # noqa: E402



# ------------------------------------------------------------------ envelopes de animação
def pulso(off, dur, pico=1.0, base=0.01):
    """Trilha de escala: nada, sobe a `pico` e some (evento em [off, off+dur])."""
    off = int(off) % LOOP
    fim = min(off + dur, LOOP)
    meio = (off + fim) // 2
    pts = [(0, base)]
    if off > 0:
        pts.append((off, base))
    pts += [(meio, pico), (fim, base)]
    if fim < LOOP:
        pts.append((LOOP, base))
    return pts


def vaivem(c, g, tipo, eixo, amp, ciclos=1, fase=0.0):
    c.oscilar(g, tipo, eixo, amp, ciclos=ciclos, fase=fase)


# ------------------------------------------------------------------ pequenas formas
def estrela_pts(cx, cy, cz, s, pontas=4, fino=0.34):
    n = pontas * 2
    return [(cx + (s if i % 2 == 0 else s * fino) * math.cos(math.pi * 2 * i / n + math.pi / 2),
             cy + (s if i % 2 == 0 else s * fino) * math.sin(math.pi * 2 * i / n + math.pi / 2), cz)
            for i in range(n)]


def estrela(c, cx, cy, cz, s, linha, pontas=4, fino=0.34):
    return c.poligonos([estrela_pts(cx, cy, cz, s, pontas, fino)], linha)


def nuvem_ob(c, cx, cy, cz, esc, linha, achatar=0.25):
    bolas = [c.esfera((cx + dx * esc, cy + dy * esc, cz), r * esc, linha, segs=8, aneis=5, escala=(1, 0.85, achatar))
             for dx, dy, r in ((0, 0, 0.45), (0.5, -0.06, 0.34), (-0.5, -0.08, 0.32), (0.2, 0.2, 0.32))]
    return c.juntar_obs(bolas)


def nuvem_deriva(c, nome, cx, cy, cz, esc, linha, fase, largura=18.0, pai=None, periodo=None, vel=1.0):
    """Nuvem que atravessa o céu em loop (x de -largura/2 a +largura/2). Pivô no centro dela."""
    g = c.grupo(nome, pivo=(0, cy, cz), pai=pai, periodo=periodo)
    c.peca(g, nuvem_ob(c, 0, cy, cz, esc, linha), 0, luz=True)
    x0, x1 = -largura / 2, largura / 2
    xa = lerp(x0, x1, fase)
    q0 = int(round(LOOP * (1 - fase)))
    if 0 < q0 < LOOP:
        tr = [(0, xa), (q0 - 1, x1), (q0, x0), (LOOP, xa)]
    else:
        tr = [(0, x0), (LOOP, x1)]
    c.chaves_multi(g, {("pos", "x"): tr}, interp="LINEAR")
    return g


def estrelas_piscando(c, nome, pontos, z, linha, s=0.03, periodo="noite", pai=None, grupos=3, luz=True):
    """Estrelinhas de 4 pontas em `grupos` grupos que somem/aparecem em fases diferentes (cintilar)."""
    for k in range(grupos):
        g = c.grupo(f"{nome}{k}", pivo=(0, 0, z), pai=pai, periodo=None if pai else periodo)
        obs = [estrela(c, x, y, z, s * (0.7 + 0.5 * ((i * 7 + k) % 3) / 2), linha)
               for i, (x, y) in enumerate(pontos) if i % grupos == k]
        if not obs:
            continue
        c.peca(g, c.juntar_obs(obs), 0, luz=luz)
        per = [40, 60, 48][k % 3]
        ini = k * 13
        c.piscar(g, [(a, a + per - 10) for a in range(ini, LOOP, per) if a + per - 10 <= LOOP] +
                 ([(0, ini - 0)] if False else []))


def brilho_estrela(c, nome, pos, s, linha, off, dur=18, pai=None, periodo=None, rot=90, pico=1.0, contorno=0):
    """Estrelinha que dá um brilho (cresce, gira e some) uma vez por loop, em `off`."""
    g = c.grupo(nome, pivo=pos, pai=pai, periodo=periodo)
    c.peca(g, estrela(c, pos[0], pos[1], pos[2], s, linha), contorno, luz=True)
    fim = min(off + dur, LOOP)
    c.chaves_multi(g, {("esc", "xyz"): pulso(off, dur, pico),
                       ("rot", "z"): [(0, 0), (off, 0), (fim, rot), (LOOP, rot)]}, interp="LINEAR")
    return g


def pisca_estrela(c, nome, pos, s, linha, ciclos=2, fase=0.0, pai=None, periodo=None, luz=True):
    g = c.grupo(nome, pivo=pos, pai=pai, periodo=periodo)
    c.peca(g, estrela(c, pos[0], pos[1], pos[2], s, linha), 0, luz=luz)
    c.oscilar(g, "esc", "xyz", 0.5, ciclos=ciclos, fase=fase)
    return g


def subir(c, nome, pivo, linha, raio, altura, off=0, sway=0.05, luz=True, pai=None, periodo=None, ciclo=240,
          segs=8, achatar=1.0, contorno=0, pico=1.0):
    """Partícula que sobe (fumaça, bolha, brasa, vapor): sobe, balança e cresce/some. `ciclo` divide LOOP."""
    g = c.grupo(nome, pivo=pivo, pai=pai, periodo=periodo)
    c.peca(g, c.esfera(pivo, raio, linha, segs=segs, aneis=max(4, segs // 2), escala=(1, achatar, 1)), contorno,
           luz=luz)
    tr = {("pos", "y"): [], ("pos", "x"): [], ("esc", "xyz"): []}
    passo = max(6, ciclo // 16)
    for q in range(0, LOOP + 1, passo):
        f = ((q + off) % ciclo) / float(ciclo)
        tr[("pos", "y")].append((q, altura * f))
        tr[("pos", "x")].append((q, sway * math.sin(f * 2 * math.pi * 2 + off)))
        tr[("esc", "xyz")].append((q, max(0.02, math.sin(math.pi * f) * pico)))
    c.chaves_multi(g, tr, interp="LINEAR")
    return g


def cair(c, nome, pivo, linha, raio, altura, off=0, luz=True, pai=None, periodo=None, ciclo=60, sway=0.0,
         segs=6, comprido=1.0, contorno=0):
    """Gotinha/folha/pétala que cai e some no fim (ciclo divide LOOP)."""
    g = c.grupo(nome, pivo=pivo, pai=pai, periodo=periodo)
    c.peca(g, c.esfera(pivo, raio, linha, segs=segs, aneis=4, escala=(1, comprido, 1)), contorno, luz=luz)
    tr = {("pos", "y"): [], ("pos", "x"): [], ("esc", "xyz"): []}
    passo = max(4, ciclo // 10)
    for q in range(0, LOOP + 1, passo):
        f = ((q + off) % ciclo) / float(ciclo)
        tr[("pos", "y")].append((q, -altura * f))
        tr[("pos", "x")].append((q, sway * math.sin(f * 2 * math.pi)))
        tr[("esc", "xyz")].append((q, 1.0 if 0.08 < f < 0.92 else 0.02))
    c.chaves_multi(g, tr, interp="LINEAR")
    return g


def chuva(c, nome, x0, x1, y_alto, y_baixo, z, n, linha, periodo=None, pai=None, inclina=0.07, comp=0.20,
          larg=0.008, passo_q=20, seed=1):
    """Chuva: 2 grupos com riscos finos repetidos em 3 faixas verticais; descem 1 faixa por ciclo (emenda perfeita)."""
    import random
    rnd = random.Random(seed)
    alt = y_alto - y_baixo
    for k in range(2):
        g = c.grupo(f"{nome}{k}", pivo=(0, y_alto, z), pai=pai, periodo=periodo)
        todas = []
        for i in range(n // 2):
            x = rnd.uniform(x0, x1)
            y = y_baixo + rnd.uniform(0, 1) * alt
            zz = z + rnd.uniform(-0.05, 0.05)
            dx = comp * inclina
            for rep in range(-1, 2):
                yy = y + rep * alt
                todas.append([(x - larg, yy, zz), (x - larg + dx, yy - comp, zz), (x + larg + dx, yy - comp, zz),
                              (x + larg, yy, zz)])
        c.peca(g, c.poligonos(todas, linha), 0, luz=True)
        off = k * passo_q // 2
        tr = [(q, -alt * (((q + off) % passo_q) / passo_q)) for q in range(0, LOOP + 1)]
        c.chaves_multi(g, {("pos", "y"): tr}, interp="LINEAR")


def bandeira(c, nome, pivo, comp, alt, linha, linha2=None, segs=4, direcao=1, pai=None, periodo=None, amp=14.0,
             ciclos=2, mastro=False):
    """Bandeira flamulando: `segs` pedaços encadeados (cada um num grupo filho) balançando defasados."""
    anterior = pai
    seg = comp / segs
    for i in range(segs):
        x0 = pivo[0] + direcao * seg * i
        g = c.grupo(f"{nome}{i}", pivo=(x0, pivo[1], pivo[2]), pai=anterior, periodo=periodo if anterior is None else None)
        lin = linha if (linha2 is None or i % 2 == 0) else linha2
        pts = [(x0, pivo[1] + alt / 2, pivo[2]), (x0 + direcao * seg, pivo[1] + alt / 2, pivo[2]),
               (x0 + direcao * seg, pivo[1] - alt / 2, pivo[2]), (x0, pivo[1] - alt / 2, pivo[2])]
        if direcao < 0:
            pts = pts[::-1]
        ob = c.solidify(c.poligonos([pts], lin), 0.012)
        c.peca(g, ob, 0.006)
        c.oscilar(g, "rot", "y", amp, ciclos=ciclos, fase=-0.18 * i)
        anterior = g
    return anterior


def ondas_faixa(c, nome, cx, y, z, largura, n, linha, esp=0.025, amp=0.18, fase0=0.0, pai=None, periodo=None,
                luz=False, ciclos=1):
    """Cristas de onda (lentes finas) que deslizam e sobem/descem; um grupo por crista."""
    out = []
    for i in range(n):
        x = cx - largura / 2 + (i + 0.5) * largura / n
        w = largura / n * 0.55
        g = c.grupo(f"{nome}{i}", pivo=(x, y, z), pai=pai, periodo=periodo)
        pts = [(x - w, y, z), (x - w * 0.4, y + esp * 1.6, z), (x + w * 0.4, y + esp * 1.6, z), (x + w, y, z),
               (x + w * 0.4, y + esp * 0.2, z), (x - w * 0.4, y + esp * 0.2, z)]
        c.peca(g, c.poligonos([pts], linha), 0, luz=luz)
        c.oscilar_multi(g, [("pos", "x", amp, ciclos, fase0 + i * 0.21), ("pos", "y", esp * 1.2, 2 * ciclos, i * 0.17)])
        out.append(g)
    return out


def tabuas_x(c, g, x0, x1, y, z0, z1, n, linha_tinta="preto", larg=0.01):
    """Divisórias de tábuas (linhas ao longo de z) sobre um piso horizontal."""
    for i in range(n + 1):
        x = lerp(x0, x1, i / n)
        c.peca(g, c.tinta([(x, y, z0), (x, y, z1)], larg, normal=(0, 1, 0)), 0)


# ------------------------------------------------------------------ pós-processo: encolhe as animações do glb
def _rdp(ts, vs, tol, idx0, idx1, keep):
    """Seleciona quadros (Ramer-Douglas-Peucker) para que a interpolação linear erre menos que `tol`."""
    pilha = [(idx0, idx1)]
    while pilha:
        a, b = pilha.pop()
        if b - a < 2:
            continue
        pior, ip = -1.0, None
        for i in range(a + 1, b):
            t = (ts[i] - ts[a]) / (ts[b] - ts[a])
            e = max(abs(vs[i][k] - (vs[a][k] + (vs[b][k] - vs[a][k]) * t)) for k in range(len(vs[i])))
            if e > pior:
                pior, ip = e, i
        if pior > tol:
            keep.add(ip)
            pilha.append((a, ip))
            pilha.append((ip, b))


def otimizar_anim(caminho):
    """Reamostra os canais do clipe com poucos quadros (interpolação linear). Reescreve o glb compactado."""
    import json
    import struct
    from kit import _ler_glb, _escrever_glb
    j, resto = _ler_glb(caminho)
    # o bloco BIN começa com 8 bytes de cabeçalho de chunk
    binario = resto[8:]
    bvs, acs = j["bufferViews"], j["accessors"]
    comps = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}

    def ler(ai):
        a = acs[ai]
        bv = bvs[a["bufferView"]]
        n, k = a["count"], comps[a["type"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        flat = struct.unpack_from("<%df" % (n * k), binario, off)
        return [flat[i * k:(i + 1) * k] for i in range(n)]
    novos = []  # (bytes, accessor json) a anexar

    def novo(vals, tipo, minmax=False):
        flat = [x for v in vals for x in v]
        data = struct.pack("<%df" % len(flat), *flat)
        a = {"componentType": 5126, "count": len(vals), "type": tipo}
        if minmax:
            a["min"] = [min(v[0] for v in vals)]
            a["max"] = [max(v[0] for v in vals)]
        novos.append((data, a))
        return len(acs) + len(novos) - 1
    cache_t = {}
    tols = {"translation": 0.003, "rotation": 0.003, "scale": 0.006}
    for anim in j.get("animations", []):
        canais_path = {}
        for ch in anim["channels"]:
            canais_path[ch["sampler"]] = ch["target"]["path"]
        for si, s in enumerate(anim["samplers"]):
            path = canais_path.get(si, "translation")
            ts = [t[0] for t in ler(s["input"])]
            vs = ler(s["output"])
            if len(ts) < 4:
                continue
            keep = {0, len(ts) - 1}
            if s.get("interpolation", "LINEAR") == "STEP":
                for i in range(1, len(ts)):
                    if max(abs(vs[i][k] - vs[i - 1][k]) for k in range(len(vs[i]))) > 1e-6:
                        keep.add(i)
                        keep.add(i - 1)
            else:
                _rdp(ts, vs, tols.get(path, 0.001), 0, len(ts) - 1, keep)
            ordem = sorted(keep)
            if len(ordem) == len(ts):
                continue
            chave = tuple(ts[i] for i in ordem)
            tipo = acs[s["output"]]["type"]
            if chave not in cache_t:
                cache_t[chave] = novo([(ts[i],) for i in ordem], "SCALAR", True)
            ent = cache_t[chave]
            sai = novo([vs[i] for i in ordem], tipo)
            s["input"], s["output"] = ent, sai
    # índices uint32 -> uint16 quando couber
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            ia = acs[p["indices"]]
            if ia["componentType"] == 5125:
                bv = bvs[ia["bufferView"]]
                off = bv.get("byteOffset", 0) + ia.get("byteOffset", 0)
                vals = struct.unpack_from("<%dI" % ia["count"], binario, off)
                if max(vals) < 65536:
                    data = struct.pack("<%dH" % len(vals), *vals)
                    novos.append((data, {"componentType": 5123, "count": len(vals), "type": "SCALAR"}))
                    p["indices"] = len(acs) + len(novos) - 1
    acs.extend(a for _, a in novos)
    # reconstroi o buffer só com o que é usado
    usados_bv = set()
    for ai in range(len(acs)):
        pass
    refs = set()
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            refs.update(p["attributes"].values())
            if "indices" in p:
                refs.add(p["indices"])
    for anim in j.get("animations", []):
        for s in anim["samplers"]:
            refs.add(s["input"]); refs.add(s["output"])
    # mapa de novos acessores -> dados proprios
    dados_novos = {len(acs) - len(novos) + i: d for i, (d, _) in enumerate(novos)}
    saida = bytearray()
    novos_bvs = []
    mapa_bv = {}
    novo_acs = []
    mapa_ac = {}
    for ai in sorted(refs):
        a = dict(acs[ai])
        if ai in dados_novos:
            d = dados_novos[ai]
            off = len(saida)
            saida += d
            while len(saida) % 4:
                saida += b"\0"
            nb = {"buffer": 0, "byteOffset": off, "byteLength": len(d)}
            if a["type"] == "SCALAR" and a["componentType"] == 5123:
                nb["target"] = 34963
            novos_bvs.append(nb)
            a["bufferView"] = len(novos_bvs) - 1
            a.pop("byteOffset", None)
        else:
            bi = a["bufferView"]
            if bi not in mapa_bv:
                bv = bvs[bi]
                d = binario[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
                off = len(saida)
                saida += d
                while len(saida) % 4:
                    saida += b"\0"
                nb = {k: v for k, v in bv.items() if k != "byteOffset"}
                nb["byteOffset"] = off
                novos_bvs.append(nb)
                mapa_bv[bi] = len(novos_bvs) - 1
            a["bufferView"] = mapa_bv[bi]
        novo_acs.append(a)
        mapa_ac[ai] = len(novo_acs) - 1
    # imagens (textura) usam bufferView direto
    for im in j.get("images", []):
        if "bufferView" in im:
            bv = bvs[im["bufferView"]]
            d = binario[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
            off = len(saida)
            saida += d
            while len(saida) % 4:
                saida += b"\0"
            novos_bvs.append({"buffer": 0, "byteOffset": off, "byteLength": len(d)})
            im["bufferView"] = len(novos_bvs) - 1
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            p["attributes"] = {k: mapa_ac[v] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = mapa_ac[p["indices"]]
    for anim in j.get("animations", []):
        for s in anim["samplers"]:
            s["input"] = mapa_ac[s["input"]]; s["output"] = mapa_ac[s["output"]]
    j["accessors"] = novo_acs
    j["bufferViews"] = novos_bvs
    j["buffers"] = [{"byteLength": len(saida)}]
    resto2 = struct.pack("<II", len(saida), 0x004E4942) + bytes(saida)

    def arred(o):
        if isinstance(o, float):
            return round(o, 5)
        if isinstance(o, list):
            return [arred(x) for x in o]
        if isinstance(o, dict):
            return {k: arred(v) for k, v in o.items()}
        return o
    _escrever_glb(caminho, arred(j), resto2)


def exportar(c, saida, max_kb=700, max_tris=45000):
    """Exporta com o kit (sem limite de kb), encolhe as animações e confere os limites de verdade."""
    import sys as _sys
    from kit import verificar
    c.exportar(saida, max_kb=10 ** 7, max_tris=max_tris)
    otimizar_anim(saida)
    info = verificar(saida)
    anim = sum(n for _, n in info["animacoes"])
    print("FINAL kb=%s tris=%s canais=%s dur=%s" % (info["kb"], info["tris"], anim, info["duracao_s"]))
    if info["kb"] > max_kb:
        print("ERROS: glb com %s KB (máx %s)" % (info["kb"], max_kb), file=_sys.stderr)
        _sys.exit(2)
    return info


class CenaLeve(Cena):
    """Cena com contorno (casco) mais econômico: decima o casco de peças médias/grandes (o kit só decima >300)."""

    def _casco(self, ob, esp, ratio):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.normal_update()
        for v in bm.verts:
            v.co += v.normal * esp
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        uv = bm.loops.layers.uv.verify()
        vp = (self.row["preto"] + 0.5) / NLIN
        for f in bm.faces:
            f.material_index = 0
            for l in f.loops:
                l[uv].uv = (0.5, vp)
        h = self._obj("casco", bm)
        n = len(h.data.polygons)
        r = ratio
        if n > 300:
            r = min(ratio, 0.4)
        elif n > 90:
            r = min(ratio, 0.6)
        if r < 1 and n > 90:
            self.mod(h, "DECIMATE", decimate_type="COLLAPSE", ratio=r, use_collapse_triangulate=True)
            self.aplicar(h, recalc=False)
        return h


def parede_furo(c, g, x0, x1, y0, y1, zc, furo, linha, esp=0.1, contorno=0.0):
    """Parede de caixas com um buraco (cx, cy, w, h): deixa ver o que está atrás (céu, chuva)."""
    cx, cy, w, h = furo
    fx0, fx1, fy0, fy1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    partes = [((x0 + fx0) / 2, (y0 + y1) / 2, fx0 - x0, y1 - y0), ((fx1 + x1) / 2, (y0 + y1) / 2, x1 - fx1, y1 - y0),
              (cx, (y0 + fy0) / 2, w, fy0 - y0), (cx, (fy1 + y1) / 2, w, y1 - fy1)]
    for px, py, pw, ph in partes:
        if pw > 1e-3 and ph > 1e-3:
            c.peca(g, c.caixa((px, py, zc), (pw, ph, esp), linha), contorno, plano=True)


def ligado_menos(desligados):
    """[(ini, fim)] em que ficou DESLIGADO -> lista de intervalos LIGADO para c.piscar."""
    cur, res = 0, []
    for a, b in sorted(desligados):
        if a > cur:
            res.append((cur, a))
        cur = max(cur, b)
    if cur < LOOP:
        res.append((cur, LOOP))
    return res


def letra(c, ch, x, y, z, w, h, larg, linha, normal=(0, 0, 1)):
    """Letra (H O T E L) feita de traços de tinta; devolve lista de objetos para juntar."""
    tr = {
        "H": [[(0, 0), (0, h)], [(w, 0), (w, h)], [(0, h / 2), (w, h / 2)]],
        "T": [[(0, h), (w, h)], [(w / 2, h), (w / 2, 0)]],
        "E": [[(w, h), (0, h), (0, 0), (w, 0)], [(0, h / 2), (w * 0.8, h / 2)]],
        "L": [[(0, h), (0, 0), (w, 0)]],
        "O": [[(w / 2 + w / 2 * math.cos(a), h / 2 + h / 2 * math.sin(a)) for a in
               [2 * math.pi * k / 10 for k in range(10)]]],
        "?": [[(0, h * 0.75), (w * 0.2, h), (w * 0.8, h), (w, h * 0.75), (w * 0.5, h * 0.45), (w * 0.5, h * 0.25)]],
    }[ch]
    obs = []
    for pl in tr:
        pts = [(x + a, y + b, z) for a, b in pl]
        obs.append(c.tinta(pts, larg, normal=normal, afasta=0.0, linha=linha, fechado=(ch == "O")))
    return obs
