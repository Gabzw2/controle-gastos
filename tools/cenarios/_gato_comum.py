#!/usr/bin/env python3
"""Ajudantes comuns das áreas de lazer do GATO (lazer_gato_<skin>.py). Só arte original, nada de kit.py alterado."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, lerp, plano, tons  # noqa: E402,F401


def ceu(c, faixas, x0=-16, x1=16, z=-9.0):
    """Céu por período. faixas = {periodo: [(linha, y0, y1), ...]} (planos luz=True, não escurecem)."""
    for per, lst in faixas.items():
        g = c.grupo(f"ceu_{per}", periodo=per)
        for lin, y0, y1 in lst:
            c.peca(g, c.caixa(((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, y1 - y0, 0.05), lin), 0, luz=True)


def diamante(c, x, y, z, s, linha, sy=None):
    sy = s if sy is None else sy
    return c.poligonos([[(x - s, y, z), (x, y - sy, z), (x + s, y, z), (x, y + sy, z)]], linha)


def estrela4(c, x, y, z, s, linha):
    """Estrela de 4 pontas (8 vértices) virada para +z."""
    pts = []
    for k in range(8):
        a = math.pi / 4 * k
        r = s if k % 2 == 0 else s * 0.35
        pts.append((x + r * math.cos(a), y + r * math.sin(a), z))
    return c.poligonos([pts], linha)


def estrelas_piscando(c, pts, z, linha, per="noite", ngrupos=4, s=0.035, prefixo="estrelas"):
    """Estrelas pequenas estáticas divididas em ngrupos que piscam fora de fase (visibilidade em degrau)."""
    periodos = [40, 48, 60, 80]
    for gi in range(ngrupos):
        g = c.grupo(f"{prefixo}{gi}", periodo=per)
        sub = [p for i, p in enumerate(pts) if i % ngrupos == gi]
        if not sub:
            continue
        c.peca(g, c.juntar_obs([diamante(c, x, y, z, s, linha, s * 1.4) for x, y in sub]), 0, luz=True)
        T = periodos[gi % 4]
        c.piscar(g, pisca_intervalos(T, T - 8, off=gi * 13))


def estrela_grande(c, nome, x, y, z, s, linha, ciclos, fase, per="noite"):
    g = c.grupo(nome, pivo=(x, y, z), periodo=per)
    c.peca(g, estrela4(c, x, y, z, s, linha), 0, luz=True)
    c.oscilar(g, "esc", "xyz", 0.4, ciclos=ciclos, fase=fase)
    return g


def nuvem(c, nome, cx, cy, cz, esc, linha, per=None, deriva=0.4, ciclos=1, fase=0.0, luz=True, contorno=0.0,
          flat=0.35):
    g = c.grupo(nome, pivo=(cx, cy, cz), periodo=per)
    bolas = [c.esfera((cx + dx * esc, cy + dy * esc, cz), r * esc, linha, segs=8, aneis=4, escala=(1, 0.8, flat))
             for dx, dy, r in ((0, 0, 0.30), (0.32, -0.03, 0.24), (-0.32, -0.04, 0.22), (0.14, 0.14, 0.24),
                               (0.55, -0.08, 0.15), (-0.55, -0.08, 0.14))]
    c.peca(g, c.juntar_obs(bolas), contorno, luz=luz)
    c.oscilar(g, "pos", "x", deriva, ciclos=ciclos, fase=fase)
    return g


def queda(c, nome, x0, x1, z, y_ini, y_fim, per_h, n_por_celula, ncel, linha, tam=0.03, seed=1, vezes=1,
          sway=0.05, sway_ciclos=3, fase=0.0, periodo=None, luz=False, subindo=False, forma="diamante",
          zjit=0.3):
    """Camada de partículas (neve, pétalas, brasas) que cai (ou sobe) em laço perfeito: padrão periódico em per_h,
    deslocado vezes*per_h no loop. O espaço y_ini..y_fim deve estar fora da vista nas pontas (chão cobre embaixo)."""
    rng = random.Random(seed)
    modelo = []
    for i in range(ncel):
        for _ in range(n_por_celula):
            xx = lerp(x0, x1, (i + rng.random()) / ncel)
            modelo.append((xx, rng.random(), (rng.random() - 0.5) * zjit, tam * (0.7 + 0.6 * rng.random())))
    K = int(math.ceil((y_fim - y_ini) / per_h)) + 1 + vezes
    polis = []
    for k in range(K):
        for xx, fy, dz, s in modelo:
            y = y_ini + (k + fy) * per_h
            if forma == "diamante":
                polis.append([(xx - s, y, z + dz), (xx, y - s * 1.3, z + dz), (xx + s, y, z + dz), (xx, y + s * 1.3, z + dz)])
            elif forma == "petala":
                polis.append([(xx - s * 0.6, y - s * 0.3, z + dz), (xx + s * 0.8, y - s * 0.6, z + dz),
                              (xx + s * 0.6, y + s * 0.5, z + dz), (xx - s * 0.5, y + s * 0.2, z + dz)])
            else:
                polis.append([(xx - s, y - s, z + dz), (xx + s, y - s, z + dz), (xx + s, y + s, z + dz),
                              (xx - s, y + s, z + dz)])
    g = c.grupo(nome, pivo=(0, 0, z), periodo=periodo)
    c.peca(g, c.poligonos(polis, linha), 0, luz=luz)
    sg = 1 if subindo else -1
    tr = {("pos", "y"): [(0, sg * per_h * vezes * fase), (LOOP, sg * per_h * vezes * (fase + 1))]}
    if sway:
        tr[("pos", "x")] = [(q, sway * math.sin(2 * math.pi * sway_ciclos * q / LOOP + fase * 6)) for q in range(0, LOOP + 1, 10)]
    c.chaves_multi(g, tr, interp="LINEAR")
    return g


def fumaca(c, nome, base, altura, r, linha, n=3, deriva=0.05, luz=False, periodo=None, contorno=0.0, segs=8,
           pai=None, subir_x=0.0):
    """n bolhas/vapor subindo e crescendo (fases defasadas), fechando o loop."""
    gs = []
    for k in range(n):
        g = c.grupo(f"{nome}{k}", pivo=tuple(base), periodo=periodo)
        c.peca(g, c.esfera(base, r, linha, segs=segs, aneis=max(4, segs // 2)), contorno, luz=luz)
        off = k * LOOP // n
        tr = {("pos", "y"): [], ("pos", "x"): [], ("esc", "xyz"): []}
        for q in range(0, LOOP + 1, 10):
            f = ((q + off) % LOOP) / LOOP
            tr[("pos", "y")].append((q, altura * f))
            tr[("pos", "x")].append((q, deriva * math.sin(f * 2 * math.pi * 2) + subir_x * f))
            tr[("esc", "xyz")].append((q, max(0.03, math.sin(math.pi * f) * 1.2)))
        c.chaves_multi(g, tr, interp="LINEAR")
        gs.append(g)
    return gs


def vaga_lume(c, nome, centro, raio, linha="luz_amarela", per="noite", ciclos=1, fase=0.0, s=0.025):
    cx, cy, cz = centro
    g = c.grupo(nome, pivo=centro, periodo=per)
    c.peca(g, c.esfera(centro, s, linha, segs=6, aneis=4), 0, luz=True)
    c.oscilar_multi(g, [("pos", "x", raio, ciclos, fase), ("pos", "y", raio * 0.6, ciclos * 2, fase + 0.25),
                        ("pos", "z", raio * 0.5, ciclos, fase + 0.5), ("esc", "xyz", 0.5, 3, fase)])
    return g


def pisca_intervalos(periodo, aceso, off=0):
    """Intervalos (a,b) dentro de 0..LOOP: aceso `aceso` quadros a cada `periodo` (fase off)."""
    iv = []
    a = (off % periodo) - periodo
    while a < LOOP:
        ini, fim = max(0, a), min(LOOP, a + aceso)
        if fim > ini:
            iv.append((ini, fim))
        a += periodo
    return iv


def economizar(c, seg_pequeno=10, seg_grande=18, esf=(8, 5), esf_grande=(12, 7)):
    """Limita segmentos de cilindros/esferas/toros (o orçamento de 700 KB é o gargalo: ~29 B por triângulo +
    ~3 KB por canal animado). Peças com raio > 0,25 podem ter mais segmentos."""
    cil, esfera, toro = c.cilindro, c.esfera, c.toro

    def _cil(base, altura, r, linha, segs=20, **kw):
        return cil(base, altura, r, linha, segs=min(segs, seg_grande if max(r, kw.get("r_topo") or 0) > 0.25 else seg_pequeno), **kw)

    def _esf(centro, raio, linha, segs=16, aneis=10, escala=(1, 1, 1)):
        a, b = esf_grande if raio * max(escala) > 0.25 else esf
        return esfera(centro, raio, linha, segs=min(segs, a), aneis=min(aneis, b), escala=escala)

    def _toro(centro, r_maior, r_menor, linha, segs=24, segs_tubo=10, rot=(0, 0, 0)):
        return toro(centro, r_maior, r_menor, linha, segs=min(segs, seg_grande if r_maior > 0.25 else seg_pequeno),
                    segs_tubo=min(segs_tubo, 5), rot=rot)
    c.cilindro, c.esfera, c.toro = _cil, _esf, _toro


# ---------------------------------------------------------------- exportação com compactação da animação
def compactar_glb(caminho, eps_t=0.0006, eps_r=0.0015, eps_s=0.003):
    """O kit amostra TODOS os 241 quadros de cada canal (~3 KB por canal). Aqui removemos as chaves redundantes
    (interpolação linear, erro < eps), o que corta ~80% da animação sem mudar o movimento. Reescreve o glb."""
    import numpy as np
    from kit import _ler_glb, _escrever_glb
    j, resto = _ler_glb(caminho)
    binb = resto[8:]   # pula o cabeçalho do chunk BIN
    comp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def ler(i):
        ac = j["accessors"][i]
        bv = j["bufferViews"][ac["bufferView"]]
        n, d = ac["count"], comp[ac["type"]]
        off = bv.get("byteOffset", 0) + ac.get("byteOffset", 0)
        return np.frombuffer(binb, dtype="<f4", count=n * d, offset=off).reshape(n, d).copy()

    def simplificar(t, v, eps):
        n = len(t)
        keep = np.zeros(n, bool)
        keep[0] = keep[-1] = True
        pilha = [(0, n - 1)]
        while pilha:
            a, b = pilha.pop()
            if b <= a + 1:
                continue
            w = (t[a + 1:b] - t[a]) / (t[b] - t[a])
            ip = v[a] + (v[b] - v[a]) * w[:, None]
            err = np.abs(v[a + 1:b] - ip).max(axis=1)
            k = int(err.argmax())
            if err[k] > eps:
                m = a + 1 + k
                keep[m] = True
                pilha += [(a, m), (m, b)]
        return np.nonzero(keep)[0]

    anim_acc = set()
    novas = []  # (canal, sampler) -> arrays
    for a in j.get("animations", []):
        for s in a["samplers"]:
            anim_acc.add(s["input"]); anim_acc.add(s["output"])
    # novo buffer
    nb = bytearray()
    bvs, accs = [], []
    mapa_bv, mapa_acc = {}, {}

    def add_bv(dados, extra=None):
        while len(nb) % 4:
            nb.append(0)
        bv = {"buffer": 0, "byteOffset": len(nb), "byteLength": len(dados)}
        if extra:
            bv.update(extra)
        nb.extend(dados)
        bvs.append(bv)
        return len(bvs) - 1

    for i, ac in enumerate(j["accessors"]):
        if i in anim_acc:
            continue
        ob = ac["bufferView"]
        if ob not in mapa_bv:
            old = j["bufferViews"][ob]
            ini = old.get("byteOffset", 0)
            extra = {k: v for k, v in old.items() if k not in ("buffer", "byteOffset", "byteLength")}
            mapa_bv[ob] = add_bv(binb[ini:ini + old["byteLength"]], extra)
        n = dict(ac)
        n["bufferView"] = mapa_bv[ob]
        accs.append(n)
        mapa_acc[i] = len(accs) - 1
    for im in j.get("images", []):
        if "bufferView" in im:
            ob = im["bufferView"]
            if ob not in mapa_bv:
                old = j["bufferViews"][ob]
                ini = old.get("byteOffset", 0)
                mapa_bv[ob] = add_bv(binb[ini:ini + old["byteLength"]], {k: v for k, v in old.items() if k not in (
                    "buffer", "byteOffset", "byteLength")})
            im["bufferView"] = mapa_bv[ob]
    for m in j["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: mapa_acc[v] for k, v in p["attributes"].items()}
            p["indices"] = mapa_acc[p["indices"]]
    for a in j.get("animations", []):
        cache = {}
        for s in a["samplers"]:
            t = ler(s["input"])[:, 0]
            v = ler(s["output"])
            d = v.shape[1]
            eps = eps_r if d == 4 else eps_t
            # canal de escala (vec3) usa eps maior; distingue pelo caminho do canal que usa este sampler
            s["_d"] = d
            s["_t"], s["_v"] = t, v
        # eps por caminho
        path = {}
        for ch in a["channels"]:
            path[ch["sampler"]] = ch["target"]["path"]
        for si, s in enumerate(a["samplers"]):
            eps = {"rotation": eps_r, "scale": eps_s}.get(path.get(si), eps_t)
            idx = simplificar(s["_t"], s["_v"], eps)
            tt, vv = s["_t"][idx].astype("<f4"), s["_v"][idx].astype("<f4")
            bi = add_bv(tt.tobytes())
            accs.append({"bufferView": bi, "componentType": 5126, "count": len(idx), "type": "SCALAR",
                         "min": [float(tt.min())], "max": [float(tt.max())]})
            s["input"] = len(accs) - 1
            bo = add_bv(vv.tobytes())
            accs.append({"bufferView": bo, "componentType": 5126, "count": len(idx),
                         "type": "VEC4" if s["_d"] == 4 else "VEC3"})
            s["output"] = len(accs) - 1
            for k in ("_d", "_t", "_v"):
                del s[k]
    j["accessors"], j["bufferViews"] = accs, bvs
    j["buffers"] = [{"byteLength": len(nb)}]
    while len(nb) % 4:
        nb.append(0)
    import struct
    _escrever_glb(caminho, j, struct.pack("<II", len(nb), 0x004E4942) + bytes(nb))


def exportar(c, saida, max_kb=700, max_tris=45000):
    """c.exportar() + compactação da animação + checagem dos limites (700 KB / 45 mil triângulos)."""
    import json
    from kit import verificar
    c.exportar(saida, max_kb=10 ** 7, max_tris=max_tris)
    compactar_glb(saida)
    info = verificar(saida)
    ncan = sum(n for _, n in info["animacoes"])
    print(json.dumps({k: info[k] for k in ("kb", "tris", "duracao_s")}, ensure_ascii=False),
          "nós animados:", ncan, "canais")
    import os
    if (info["kb"] > max_kb or info["tris"] > max_tris) and not os.environ.get("LG_SEM_LIMITE"):
        print(f"ERROS: {info['kb']} KB / {info['tris']} tris (máx {max_kb} KB / {max_tris})", file=sys.stderr)
        sys.exit(2)
    return info


def estante(c, grupo, ex, ew, zp, cores, y_prateleiras=(0.0, 0.62, 1.22, 1.80), madeira="madeira", fundo=None,
            sem_livros=(), contorno=0.008):
    """Estante de madeira encostada na parede (z=zp) com livros de cores variadas. Retorna as alturas dos andares."""
    est = [c.caixa((ex, y + 0.03, zp + 0.24), (ew, 0.06, 0.42), madeira) for y in y_prateleiras]
    est += [c.caixa((x, (y_prateleiras[-1] + 0.06) / 2, zp + 0.24), (0.06, y_prateleiras[-1] + 0.06, 0.42), madeira)
            for x in (ex - ew / 2, ex + ew / 2)]
    est.append(c.caixa((ex, (y_prateleiras[-1] + 0.06) / 2, zp + 0.04), (ew, y_prateleiras[-1] + 0.06, 0.03), fundo or madeira))
    c.peca(grupo, c.juntar_obs(est), contorno, plano=True)
    i = 0
    for k, y0 in enumerate(y_prateleiras[:-1]):
        if k in sem_livros:
            continue
        x = ex - ew / 2 + 0.07
        while x < ex + ew / 2 - 0.12:
            w = 0.05 + 0.03 * ((i * 7) % 3) / 2
            h = 0.28 + 0.12 * ((i * 5) % 4) / 3
            c.peca(grupo, c.caixa((x + w / 2, y0 + 0.06 + h / 2, zp + 0.26), (w, h, 0.28), cores[i % len(cores)],
                                  rot=(0, 0, -(12 if i % 6 == 5 else 0))), 0.005, plano=True)
            x += w + 0.008
            i += 1
