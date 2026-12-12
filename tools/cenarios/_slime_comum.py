"""Ajudantes compartilhados pelas áreas de lazer do Slime (só açúcar sobre o kit; não altera o kit)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, lerp  # noqa: E402


def estrela4(c, g, x, y, z, s, linha, luz=True, fino=0.28):
    """Brilho de 4 pontas (polígono plano de frente)."""
    pts = []
    for k in range(8):
        a = math.pi / 2 - k * math.pi / 4
        r = s if k % 2 == 0 else s * fino
        pts.append((x + r * math.cos(a), y + r * math.sin(a), z))
    pts = pts[::-1]  # anti-horário visto de +z
    c.peca(g, c.poligonos([pts], linha), 0, luz=luz)


def pulsar(c, g, amp=0.4, ciclos=2, fase=0.0):
    c.oscilar(g, "esc", "xyz", amp, ciclos=ciclos, fase=fase)


def orbita(c, g, rx, ry, ciclos=1, fase=0.0, rz=0.0):
    """Percurso elíptico fechado (posição relativa ao pivô)."""
    t = [("pos", "x", rx, ciclos, fase + 0.25), ("pos", "y", ry, ciclos, fase)]
    if rz:
        t.append(("pos", "z", rz, ciclos, fase))
    c.oscilar_multi(g, t)


def caminho(c, g, pts, interp="LINEAR", extra=None):
    """pts: [(quadro, (dx,dy,dz))] deslocamentos; fecha em LOOP sozinho se o último não for LOOP."""
    pts = list(pts)
    if pts[-1][0] != LOOP:
        pts.append((LOOP, pts[0][1]))
    tr = {("pos", "x"): [(q, p[0]) for q, p in pts], ("pos", "y"): [(q, p[1]) for q, p in pts],
          ("pos", "z"): [(q, p[2]) for q, p in pts]}
    if extra:
        tr.update(extra)
    c.chaves_multi(g, tr, interp=interp)


def tuft(c, g, x, z, h, linha, n=3, aberto=0.07, y0=0.0, r=0.012):
    for k in range(n):
        a = (k - (n - 1) / 2) * aberto * 3
        cam = [(x, y0, z), (x + a * 0.5, y0 + h * 0.6, z), (x + a, y0 + h, z)]
        yield c.tubo(cam, [r, r * 0.8, r * 0.2], segs=4, linhas=linha, tampa0=False, tampa1=False)


def gaussiana(q, centro, larg):
    return math.exp(-((q - centro) / larg) ** 2)


def salto(q0, dur, altura, n=12):
    """Parábola entre q0 e q0+dur: lista [(q, y)] (y=0 fora)."""
    out = [(q0, 0.0)]
    for i in range(1, n):
        t = i / n
        out.append((q0 + dur * t, altura * 4 * t * (1 - t)))
    out.append((q0 + dur, 0.0))
    return out


def cena_caixa(c, g, centro, tam, linha, **kw):
    c.peca(g, c.caixa(centro, tam, linha, **kw), kw.get("contorno", 0.0))


# ---------------------------------------------------------------- compactação do clipe (contorna o limite de KB)
def _compactar_glb(caminho, passo=2):
    """Reamostra o clipe a cada `passo` quadros (LINEAR) e compartilha o acessor de tempo entre todos os
    samplers. O exportador do kit grava 241 amostras por canal (~3,4 KB cada); com 100+ canais isso estoura os 700 KB."""
    import struct
    from kit import _ler_glb, _escrever_glb
    j, resto = _ler_glb(caminho)
    if not j.get("animations"):
        return
    A = j["animations"][0]
    acc, bvs = j["accessors"], j["bufferViews"]
    ncomp = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}

    def ler(i):
        a = acc[i]
        bv = bvs[a["bufferView"]]
        off = 8 + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        k = ncomp[a["type"]]
        v = struct.unpack_from("<%df" % (a["count"] * k), resto, off)
        return [v[m:m + k] for m in range(0, len(v), k)]
    usados = set()
    for s in A["samplers"]:
        usados |= {s["input"], s["output"]}
    tempos = ler(A["samplers"][0]["input"])
    n = len(tempos)
    idx = list(range(0, n, passo))
    if idx[-1] != n - 1:
        idx.append(n - 1)
    novos = []  # (tipo, bytes, count, extra)
    t_bytes = struct.pack("<%df" % len(idx), *[tempos[i][0] for i in idx])
    novos.append(("SCALAR", t_bytes, len(idx), {"min": [tempos[0][0]], "max": [tempos[-1][0]]}))
    saidas = {}
    for s in A["samplers"]:
        o = s["output"]
        if o in saidas:
            continue
        dados = ler(o)
        tipo = acc[o]["type"]
        flat = [x for i in idx for x in dados[i]]
        saidas[o] = len(novos)
        novos.append((tipo, struct.pack("<%df" % len(flat), *flat), len(idx), {}))
    # reconstrói acessores e bufferViews
    manter_acc = [i for i in range(len(acc)) if i not in usados]
    refs_bv = {acc[i]["bufferView"] for i in manter_acc if "bufferView" in acc[i]}
    refs_bv |= {im["bufferView"] for im in j.get("images", []) if "bufferView" in im}
    manter_bv = [i for i in range(len(bvs)) if i in refs_bv]
    mapa_bv = {}
    binario = bytearray()
    novos_bvs = []
    for i in manter_bv:
        bv = bvs[i]
        o0 = 8 + bv.get("byteOffset", 0)
        dados = resto[o0:o0 + bv["byteLength"]]
        while len(binario) % 4:
            binario.append(0)
        nb = dict(bv); nb["byteOffset"] = len(binario)
        mapa_bv[i] = len(novos_bvs)
        novos_bvs.append(nb)
        binario += dados
    novos_acc = []
    mapa_acc = {}
    for i in manter_acc:
        a = dict(acc[i])
        if "bufferView" in a:
            a["bufferView"] = mapa_bv[a["bufferView"]]
        mapa_acc[i] = len(novos_acc)
        novos_acc.append(a)
    base = len(novos_acc)
    for tipo, dados, count, extra in novos:
        while len(binario) % 4:
            binario.append(0)
        novos_bvs.append({"buffer": 0, "byteLength": len(dados), "byteOffset": len(binario)})
        novos_acc.append({"bufferView": len(novos_bvs) - 1, "componentType": 5126, "count": count, "type": tipo, **extra})
        binario += dados
    for s in A["samplers"]:
        s["input"] = base
        s["output"] = base + saidas[s["output"]]
    for m in j["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: mapa_acc[v] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = mapa_acc[p["indices"]]
    for im in j.get("images", []):
        if "bufferView" in im:
            im["bufferView"] = mapa_bv[im["bufferView"]]
    j["accessors"], j["bufferViews"] = novos_acc, novos_bvs
    while len(binario) % 4:
        binario.append(0)
    j["buffers"] = [{"byteLength": len(binario)}]
    _escrever_glb(caminho, j, struct.pack("<II", len(binario), 0x004E4942) + bytes(binario))


def instalar_compactador(passo=2):
    """Faz o exportar() do kit compactar o clipe antes de checar o limite de KB (sem editar o kit)."""
    import kit
    orig = kit.consertar_glb

    def novo(caminho):
        orig(caminho)
        _compactar_glb(caminho, passo)
    kit.consertar_glb = novo


def instalar_casco_leve(limiar=90):
    """Decima também os contornos (cascos) de peças médias (o kit só decima acima de 300 polígonos)."""
    import bmesh
    import kit

    def _casco(self, ob, esp, ratio):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.normal_update()
        for v in bm.verts:
            v.co += v.normal * esp
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        uv = bm.loops.layers.uv.verify()
        vp = (self.row["preto"] + 0.5) / kit.NLIN
        for f in bm.faces:
            f.material_index = 0
            for l in f.loops:
                l[uv].uv = (0.5, vp)
        h = self._obj("casco", bm)
        if ratio < 1 and len(h.data.polygons) > limiar:
            self.mod(h, "DECIMATE", decimate_type="COLLAPSE", ratio=ratio, use_collapse_triangulate=True)
            self.aplicar(h, recalc=False)
        return h
    kit.Cena._casco = _casco
