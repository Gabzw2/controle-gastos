#!/usr/bin/env python3
"""Peças reutilizáveis das áreas de lazer da CORUJA (céu por período, estrelas, vaga-lumes, queda de neve/folhas,
fumaça, chamas, árvores, cogumelos...). Só funções: cada lazer_coruja_<skin>.py importa daqui."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import LOOP, Cena, lerp, plano, tons  # noqa: E402,F401

PER = ("dia", "tarde", "noite")


def ceu_bandas(c, cfg, z=-7.5, x0=-16, x1=16):
    """cfg[periodo] = [(linha, y0, y1), ...] faixas horizontais do céu. Cria grupos ceu_<periodo>."""
    for per in PER:
        g = c.grupo(f"ceu_{per}", periodo=per)
        for lin, y0, y1 in cfg[per]:
            c.peca(g, c.caixa(((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, y1 - y0, 0.05), lin), 0, luz=True)


def disco(c, g, x, y, z, r, lin, segs=28, esp=0.02, luz=True, contorno=0):
    c.peca(g, c.cilindro((x, y, z), esp, r, lin, eixo="z", segs=segs), contorno, luz=luz)


def estrela4(c, g, x, y, z, s, lin="lua", interno=0.28, luz=True):
    pts = []
    for k in range(8):
        a = math.pi / 2 + math.pi / 4 * k
        r = s if k % 2 == 0 else s * interno
        pts.append((x + r * math.cos(a), y + r * math.sin(a), z))
    c.peca(g, c.poligonos([pts], lin), 0, luz=luz)


def estrelas_ceu(c, pai, pts, z, lin="lua", prefixo="estr", n_grupos=4, indiv=6):
    """pts = [(x, y, s)]. As primeiras `indiv` pulsam sozinhas (escala); o resto pisca em n_grupos fases."""
    for k, (x, y, s) in enumerate(pts[:indiv]):
        g = c.grupo(f"{prefixo}{k}", pivo=(x, y, z), pai=pai)
        estrela4(c, g, x, y, z, s, lin)
        c.oscilar(g, "esc", "xyz", 0.5, ciclos=[1, 2, 3, 2, 4, 3][k % 6], fase=k * 0.17)
    resto = pts[indiv:]
    gs = []
    for j in range(n_grupos):
        gs.append(c.grupo(f"{prefixo}_p{j}", pai=pai))
    for k, (x, y, s) in enumerate(resto):
        estrela4(c, gs[k % n_grupos], x, y, z, s, lin)
    for j, g in enumerate(gs):
        a = 30 + j * 53
        c.piscar(g, [(0, a), (a + 14, a + 90), (a + 104, LOOP)] if a + 104 < LOOP else [(0, a), (a + 14, LOOP)])


def nuvem_obj(c, x, y, z, esc, lin="nuvem", chato=0.15):
    bolas = [c.esfera((x + dx * esc, y + dy * esc, z), r * esc, lin, segs=8, aneis=5, escala=(1, 1, chato))
             for dx, dy, r in ((0, 0, 0.30), (0.30, 0.04, 0.23), (-0.30, 0.0, 0.22), (0.13, 0.17, 0.24),
                               (0.52, -0.04, 0.15))]
    return c.juntar_obs(bolas)


def nuvem_vaga(c, nome, pai, y, z, esc, lin, x_ini, x_fim, fase, luz=True, periodo=None, contorno=0):
    """Nuvem que cruza de x_ini a x_fim num loop (some nas pontas, onde está fora da tela)."""
    g = c.grupo(nome, pivo=(0, y, z), pai=pai, periodo=periodo)
    c.peca(g, nuvem_obj(c, 0, y, z, esc, lin), contorno, luz=luz)
    xa = lerp(x_ini, x_fim, fase)
    q0 = int(LOOP * (1 - fase))
    if 0 < q0 < LOOP:
        tr = [(0, xa - 0), (q0 - 1, x_fim), (q0, x_ini), (LOOP, xa)]
    else:
        tr = [(0, x_ini), (LOOP, x_fim)]
    c.chaves_multi(g, {("pos", "x"): [(q, v) for q, v in tr]}, interp="LINEAR")
    return g


def vagalume(c, nome, pai, cx, cy, cz, rx, ry, rz, fase, lin="vaga", kx=1, ky=2, kz=1, tam=0.026, periodo=None,
             piscar=2, raio_luz=None):
    g = c.grupo(nome, pivo=(cx, cy, cz), pai=pai, periodo=periodo)
    c.peca(g, c.esfera((cx, cy, cz), tam, lin, segs=6, aneis=4), 0, luz=True)
    tr = {("pos", "x"): [], ("pos", "y"): [], ("pos", "z"): [], ("esc", "xyz"): []}
    for q in range(0, LOOP + 1, 10):
        t = q / LOOP
        tr[("pos", "x")].append((q, rx * math.sin(2 * math.pi * (kx * t + fase))))
        tr[("pos", "y")].append((q, ry * math.sin(2 * math.pi * (ky * t + fase * 1.7))))
        tr[("pos", "z")].append((q, rz * math.cos(2 * math.pi * (kz * t + fase))))
        tr[("esc", "xyz")].append((q, 0.25 + 0.95 * max(0.0, math.sin(2 * math.pi * (piscar * t + fase * 3))) ** 2))
    c.chaves_multi(g, tr, interp="LINEAR")
    return g


def queda(c, nome, pai, x0, larg, z, y_topo, altura, D, n, forma, lin, seed=1, sway=0.12, ciclos_sway=2, tam=0.02,
          periodo=None, luz=True, contorno=0):
    """Partículas que caem em laço perfeito: padrão periódico em y (período D); o grupo desce D em LOOP quadros."""
    rng = random.Random(seed)
    g = c.grupo(nome, pivo=(x0, y_topo, z), pai=pai, periodo=periodo)
    base = [(rng.uniform(-larg / 2, larg / 2), rng.uniform(0, D), rng.uniform(-0.25, 0.25),
             rng.uniform(0.7, 1.3) * tam, rng.uniform(0, math.pi)) for _ in range(n)]
    polis = []
    m = int(altura / D) + 2
    for j in range(-1, m):
        for (dx, off, dz, s, rot) in base:
            x, y, zz = x0 + dx, y_topo - (j * D + off), z + dz
            if forma == "flocos":
                pts = [(x, y + s, zz), (x - s * 0.8, y, zz), (x, y - s, zz), (x + s * 0.8, y, zz)]
                pts = pts[::-1]
            else:  # folha: losango inclinado
                ca, sa = math.cos(rot), math.sin(rot)
                pts = [(x + ca * s * 1.6, y + sa * s * 1.6, zz), (x - sa * s * 0.8, y + ca * s * 0.8, zz),
                       (x - ca * s * 1.6, y - sa * s * 1.6, zz), (x + sa * s * 0.8, y - ca * s * 0.8, zz)]
            polis.append(pts)
    c.peca(g, c.poligonos(polis, lin), contorno, luz=luz)
    tr = {("pos", "y"): [], ("pos", "x"): []}
    for q in range(0, LOOP + 1, 8):
        tr[("pos", "y")].append((q, -D * q / LOOP))
        tr[("pos", "x")].append((q, sway * math.sin(2 * math.pi * ciclos_sway * q / LOOP)))
    c.chaves_multi(g, tr, interp="LINEAR")
    return g


def fumaca(c, prefixo, pai, x, y, z, n=3, altura=0.5, r=0.04, lin="vapor", luz=True, deriva=0.04, periodo=None,
           cresce=1.3):
    gs = []
    for k in range(n):
        g = c.grupo(f"{prefixo}{k}", pivo=(x, y, z), pai=pai, periodo=periodo)
        c.peca(g, c.esfera((x, y, z), r, lin, segs=8, aneis=5), 0, luz=luz)
        off = k * (LOOP // n)
        tr = {("pos", "y"): [], ("pos", "x"): [], ("esc", "xyz"): []}
        for q in range(0, LOOP + 1, 10):
            f = ((q + off) % LOOP) / LOOP
            tr[("pos", "y")].append((q, altura * f))
            tr[("pos", "x")].append((q, deriva * math.sin(f * 2 * math.pi * 2) + deriva * f))
            tr[("esc", "xyz")].append((q, max(0.02, math.sin(math.pi * f) * cresce)))
        c.chaves_multi(g, tr, interp="LINEAR")
        gs.append(g)
    return gs


def chama(c, nome, pai, x, y, z, h, lin_ext, lin_int=None, periodo=None, ciclos=4, fase=0.0, contorno=0.004):
    """Chama de cone + bulbo. Pulsa/estica (luz)."""
    g = c.grupo(nome, pivo=(x, y, z), pai=pai, periodo=periodo)
    r = h * 0.32
    c.peca(g, c.esfera((x, y + r * 0.8, z), r, lin_ext, segs=8, aneis=5), contorno, luz=True)
    c.peca(g, c.cilindro((x, y + r * 0.8, z), h - r * 0.8, r * 0.95, lin_ext, segs=8, r_topo=0.0, tampa=False),
           contorno, luz=True)
    if lin_int:
        c.peca(g, c.esfera((x, y + r * 0.7, z + r * 0.35), r * 0.55, lin_int, segs=6, aneis=4, escala=(1, 1.3, 0.6)),
               0, luz=True)
    c.oscilar_multi(g, [("esc", "y", 0.14, ciclos, fase), ("esc", "x", -0.07, ciclos, fase)])
    return g


def cogumelo(c, x, y, z, r, h, chapeu, haste="cogu_haste", pintas=None, segs=10):
    """Lista de objetos: haste + chapéu (semi-esfera achatada). Pintas opcionais: nome de linha."""
    obs = [c.cilindro((x, y, z), h, r * 0.30, haste, segs=segs - 2, r_topo=r * 0.24)]
    ch = c.esfera((x, y + h, z), r, chapeu, segs=segs, aneis=6, escala=(1, 0.62, 1))
    obs.append(ch)
    if pintas:
        for k in range(3):
            a = k * 2.1 + x * 7
            obs.append(c.esfera((x + 0.55 * r * math.cos(a), y + h + 0.50 * r, z + 0.55 * r * math.sin(a)), r * 0.13,
                                pintas, segs=6, aneis=4, escala=(1, 0.5, 1)))
    return obs


def tufos(c, g, x0, x1, z0, z1, n, lin, seed=3, h=0.12, y=0.0):
    """Tufos de grama/neve como pequenos cones (um objeto)."""
    rng = random.Random(seed)
    obs = []
    for _ in range(n):
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        hh = h * rng.uniform(0.6, 1.4)
        for k in range(3):
            dx = (k - 1) * 0.025
            obs.append(c.cilindro((x + dx, y, z), hh * (1 - 0.2 * abs(k - 1)), 0.014, lin, segs=4, r_topo=0.0,
                                  tampa=False))
    c.peca(g, c.juntar_obs(obs), 0)


def arvore_folhosa(c, g, x, z, h, rt, tronco, folha, folha2=None, copas=5, seed=1, base=0.0, lean=0.0, contorno=0.012):
    """Tronco curvo + copa de esferas. Retorna topo (x,y,z)."""
    rng = random.Random(seed)
    cam = [(x, base, z), (x + lean * 0.4, base + h * 0.35, z), (x + lean, base + h * 0.7, z), (x + lean * 1.4, base + h, z)]
    c.peca(g, c.tubo(cam, [rt * 1.35, rt, rt * 0.8, rt * 0.6], segs=8, linhas=tronco), contorno)
    cx, cy = x + lean * 1.3, base + h
    obs = []
    for k in range(copas):
        a = 2 * math.pi * k / copas + seed
        rr = rt * 5.5 * rng.uniform(0.9, 1.2)
        obs.append(c.esfera((cx + math.cos(a) * rr * 0.9, cy + rng.uniform(-0.05, 0.25) * h + 0.08 * h,
                             z + math.sin(a) * rr * 0.4), rr, folha if k % 2 == 0 or not folha2 else folha2,
                            segs=9, aneis=6))
    obs.append(c.esfera((cx, cy + 0.2 * h, z), rt * 6.0, folha, segs=9, aneis=6))
    c.peca(g, c.juntar_obs(obs), contorno)
    return (cx, cy, z)


def pinheiro(c, g, x, z, h, r, folha, tronco, neve=None, camadas=4, contorno=0.010, base=0.0):
    """Pinheiro de cones empilhados (neve opcional = cones menores brancos sobrepostos no topo de cada camada)."""
    c.peca(g, c.cilindro((x, base, z), h * 0.25, r * 0.14, tronco, segs=7), contorno)
    obs, obn = [], []
    for k in range(camadas):
        t = k / max(1, camadas - 1)
        y0 = base + h * (0.16 + 0.60 * t * 0.9)
        rr = r * (1.0 - 0.62 * t)
        alt = h * (0.40 - 0.10 * t)
        obs.append(c.cilindro((x, y0, z), alt, rr, folha, segs=9, r_topo=0.02, chanfro=0.0))
        if neve:
            obn.append(c.cilindro((x, y0 + alt * 0.30, z), alt * 0.72, rr * 0.72, neve, segs=9, r_topo=0.02))
    c.peca(g, c.juntar_obs(obs), contorno)
    if neve:
        c.peca(g, c.juntar_obs(obn), 0.006)


# ---------------------------------------------------------------- pós-processo: afinar as chaves da animação
def _dp(ts, vs, tol, dist):
    """Douglas-Peucker em (tempo, vetor): devolve índices das chaves que ficam."""
    n = len(ts)
    keep = {0, n - 1}
    pilha = [(0, n - 1)]
    while pilha:
        a, b = pilha.pop()
        if b <= a + 1:
            continue
        worst, wi = 0.0, -1
        for i in range(a + 1, b):
            u = (ts[i] - ts[a]) / (ts[b] - ts[a])
            interp = [va + (vb - va) * u for va, vb in zip(vs[a], vs[b])]
            d = dist(interp, vs[i])
            if d > worst:
                worst, wi = d, i
        if worst > tol:
            keep.add(wi)
            pilha.append((a, wi))
            pilha.append((wi, b))
    return sorted(keep)


def reduzir_animacao(caminho, tol_pos=0.0025, tol_rot=0.0012, tol_esc=0.003):
    """O exportador do kit amostra TODOS os quadros (241 chaves por canal, ~3-4 KB/canal). Aqui as chaves redundantes
    são removidas (interpolação LINEAR, erro máx. = tolerância), o que corta ~90% do peso da animação sem mudar o
    movimento. Mantém o primeiro e o último quadro (duração do loop intacta)."""
    import json
    import struct
    from kit import _ler_glb, _escrever_glb
    j, resto = _ler_glb(caminho)
    bin_ = resto[8:]  # sem o cabeçalho do chunk BIN
    if not j.get("animations"):
        return
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    acc_anim = set()
    for a in j["animations"]:
        for s in a["samplers"]:
            acc_anim.add(s["input"]); acc_anim.add(s["output"])

    def ler(ai):
        ac = j["accessors"][ai]
        bv = j["bufferViews"][ac["bufferView"]]
        off = bv.get("byteOffset", 0) + ac.get("byteOffset", 0)
        n = ac["count"] * ncomp[ac["type"]]
        return list(struct.unpack_from("<%df" % n, bin_, off)), ncomp[ac["type"]]

    novos = []  # (canal, ts, vs)
    for a in j["animations"]:
        for ch in a["channels"]:
            s = a["samplers"][ch["sampler"]]
            ts, _ = ler(s["input"])
            flat, nc = ler(s["output"])
            vs = [flat[i * nc:(i + 1) * nc] for i in range(len(ts))]
            path = ch["target"]["path"]
            if path == "rotation":
                for i in range(1, len(vs)):
                    if sum(x * y for x, y in zip(vs[i], vs[i - 1])) < 0:
                        vs[i] = [-x for x in vs[i]]
                tol = tol_rot
            elif path == "scale":
                tol = tol_esc
            else:
                tol = tol_pos
            dist = lambda p, q: max(abs(x - y) for x, y in zip(p, q))  # noqa: E731
            idx = _dp(ts, vs, tol, dist)
            novos.append((ch, [ts[i] for i in idx], [vs[i] for i in idx], nc))
    # reconstrói o bin: bufferViews que não são só de animação + novas chaves
    bv_anim_only = set()
    usados_fora = {ac["bufferView"] for i, ac in enumerate(j["accessors"]) if i not in acc_anim and "bufferView" in ac}
    for i, ac in enumerate(j["accessors"]):
        if i in acc_anim and ac["bufferView"] not in usados_fora:
            bv_anim_only.add(ac["bufferView"])
    # imagens/outros bufferViews não-accessor também precisam ficar
    ref_img = {im["bufferView"] for im in j.get("images", []) if "bufferView" in im}
    bv_anim_only -= ref_img
    novo_bin = bytearray()
    bvmap = {}
    novos_bv = []
    for i, bv in enumerate(j["bufferViews"]):
        if i in bv_anim_only:
            continue
        while len(novo_bin) % 4:
            novo_bin.append(0)
        off = bv.get("byteOffset", 0)
        dados = bin_[off:off + bv["byteLength"]]
        nbv = {k: v for k, v in bv.items() if k != "byteOffset"}
        nbv["byteOffset"] = len(novo_bin)
        novo_bin += dados
        bvmap[i] = len(novos_bv)
        novos_bv.append(nbv)
    accmap = {}
    novos_acc = []
    for i, ac in enumerate(j["accessors"]):
        if i in acc_anim:
            continue
        nac = dict(ac)
        if "bufferView" in nac:
            nac["bufferView"] = bvmap[nac["bufferView"]]
        accmap[i] = len(novos_acc)
        novos_acc.append(nac)
    for m in j["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: accmap[v] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = accmap[p["indices"]]
    for im in j.get("images", []):
        if "bufferView" in im:
            im["bufferView"] = bvmap[im["bufferView"]]
    base = j["animations"][0]
    base["samplers"], base["channels"] = [], []

    def add_acc(valores, tipo, minmax=False):
        while len(novo_bin) % 4:
            novo_bin.append(0)
        off = len(novo_bin)
        flat = [x for v in valores for x in (v if isinstance(v, (list, tuple)) else [v])]
        novo_bin.extend(struct.pack("<%df" % len(flat), *flat))
        novos_bv.append({"buffer": 0, "byteOffset": off, "byteLength": len(flat) * 4})
        ac = {"bufferView": len(novos_bv) - 1, "componentType": 5126, "count": len(valores), "type": tipo}
        if minmax:
            ac["min"] = [min(flat)]
            ac["max"] = [max(flat)]
        novos_acc.append(ac)
        return len(novos_acc) - 1
    for ch, ts, vs, nc in novos:
        ai = add_acc(ts, "SCALAR", minmax=True)
        ao = add_acc(vs, {3: "VEC3", 4: "VEC4"}[nc])
        base["samplers"].append({"input": ai, "output": ao, "interpolation": "LINEAR"})
        ch["sampler"] = len(base["samplers"]) - 1
        base["channels"].append(ch)
    j["animations"] = [base]
    j["bufferViews"] = novos_bv
    j["accessors"] = novos_acc
    while len(novo_bin) % 4:
        novo_bin.append(0)
    j["buffers"] = [{"byteLength": len(novo_bin)}]
    _escrever_glb(caminho, j, struct.pack("<II", len(novo_bin), 0x004E4942) + bytes(novo_bin))


def exportar(c, saida, max_kb=700, max_tris=45000):
    """c.exportar() + afinamento das chaves de animação + checagem dos limites (o kit exporta 241 chaves/canal)."""
    import sys
    from kit import verificar
    c.exportar(saida, max_kb=10 ** 7, max_tris=10 ** 7)
    reduzir_animacao(saida)
    info = verificar(saida)
    print("DEPOIS DO AFINAMENTO:", info["kb"], "KB", info["tris"], "tris", info["animacoes"], info["duracao_s"], "s")
    erros = []
    if info["kb"] > max_kb:
        erros.append(f"glb com {info['kb']} KB (máx {max_kb})")
    if info["tris"] > max_tris:
        erros.append(f"{info['tris']} triângulos (máx {max_tris})")
    if erros:
        print("ERROS:", "; ".join(erros), file=sys.stderr)
        sys.exit(2)
    return info


def caixas_retas(c, minimo=0.03):
    """Economiza triângulos: ignora chanfros menores que `minimo` nas caixas (cada chanfro custa ~40 tris + contorno)."""
    orig = c.caixa

    def caixa(centro, tam, linha, chanfro=0.0, seg=1, linhas_faces=None, rot=(0, 0, 0)):
        return orig(centro, tam, linha, chanfro if chanfro >= minimo else 0.0, seg, linhas_faces, rot)
    c.caixa = caixa


def morcego(c, nome, pai, y, z, k, fase, lin, largura=6.0, sentido=1, tam=0.07, pulos=3):
    """Morcego que cruza a cena (de um lado ao outro, fora da tela nas pontas) batendo asas (escala y)."""
    x_ini = -largura * sentido
    g = c.grupo(nome, pivo=(x_ini, y, z), pai=pai)
    c.peca(g, c.esfera((x_ini, y, z), tam, lin, segs=6, aneis=4), 0.005)
    for s_ in (-1, 1):
        c.peca(g, c.extrudar([(0, 0), (s_ * tam * 3, tam * 1.1), (s_ * tam * 2.5, -tam * 0.3), (s_ * tam * 1.6, 0.0),
                              (s_ * tam * 0.9, -tam * 0.7)], 0.01, lin, origem=(x_ini, y, z)), 0.003)
    tx, ty, te = [], [], []
    for q in range(0, LOOP + 1, 2):
        u = ((q / LOOP) + fase) % 1.0
        tx.append((q, 2 * largura * u * sentido))
        ty.append((q, 0.2 * math.sin(2 * math.pi * pulos * q / LOOP + k)))
        te.append((q, 0.75 + 0.35 * math.sin(2 * math.pi * 20 * q / LOOP)))
    c.chaves_multi(g, {("pos", "x"): tx, ("pos", "y"): ty, ("esc", "y"): te}, interp="LINEAR")
    return g


def cristal(c, x, z, h, r, lin, incl=(0.0, 0.0), segs=6, y=0.0):
    """Cristal: prisma + ponta. incl = (dx, dz) inclinação do eixo."""
    e = (incl[0], 1.0, incl[1])
    n = math.sqrt(incl[0] ** 2 + 1 + incl[1] ** 2)
    corpo = c.cilindro((x, y, z), h * 0.7, r, lin, segs=segs, eixo=e, r_topo=r * 0.85)
    topo = (x + incl[0] / n * h * 0.7, y + h * 0.7 / n, z + incl[1] / n * h * 0.7)
    ponta = c.cilindro(topo, h * 0.3 + h * 0.0, r * 0.85, lin, segs=segs, eixo=e, r_topo=0.0)
    return [corpo, ponta]
